"""caminable.py — prueba de recorrido de ESC_1 y PAR_1 (se elige por los nombres de la escena): voxeliza TODA la geometría colocada (0,10 m) e inunda desde la calle con una cápsula de jugador
(radio 0,30 m, alto 1,75 m, escalón 0,45 m). Reporta qué porcentaje del piso libre de cada cuarto se alcanza y dibuja el plano por nivel.
Uso: python tools/caminable.py escena.blend salida.png"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy  # noqa: E402
import esc_builder as E  # noqa: E402
import par_builder as PB  # noqa: E402

V, X0, Y0, ZB = 0.10, -9.0, -20.0, -0.3
NX, NY, NZ = 640, 830, 118
CUARTOS = {
    1: {"enfermería/guardia O": (0.4, 0.4, 9.4, 7.6), "guardia": (10.0, 0.4, 16.0, 7.6), "vestíbulo": (16.5, 0.6, 28.9, 7.6), "bodega": (29.4, 0.4, 35.4, 7.6), "aula derrumbada": (35.9, 0.4, 45.0, 7.6),
        "comedor": (0.4, 10.6, 7.6, 26.4), "cocina": (0.4, 27.0, 7.6, 32.8), "baños PB": (0.4, 33.4, 7.6, 36.3), "armería": (37.7, 10.6, 45.0, 20.0), "taller": (37.7, 20.5, 45.0, 32.8), "NE PB": (37.7, 33.4, 45.0, 36.3),
        "pasillo frente": (0.4, 8.3, 45.0, 10.0), "galería O": (8.3, 11, 10.0, 36), "galería E": (35.4, 11, 37.1, 36), "pasillo gimnasio": (0.4, 36.9, 45.0, 38.6),
        "gimnasio": (8.5, 39.5, 36.9, 56.5)},
    2: {"dormitorio 1": (0.4, 0.4, 16.0, 7.6), "mando": (16.4, 0.4, 25.7, 7.6), "dormitorio 2": (26.1, 0.4, 35.4, 7.6), "nido": (35.9, 0.4, 45.0, 7.6), "dormitorio 3": (0.4, 10.6, 7.6, 20.0),
        "dormitorio 4": (0.4, 20.5, 7.6, 29.7), "baños PA": (0.4, 30.2, 7.6, 36.3), "aula": (37.7, 10.6, 45.0, 20.0), "municiones": (37.7, 20.5, 45.0, 29.7), "celda": (37.7, 30.2, 45.0, 36.3),
        "pasillo frente": (0.4, 8.3, 45.0, 10.0), "galería O": (8.3, 11, 10.0, 36), "galería E": (35.4, 11, 37.1, 36), "pasillo gimnasio": (0.4, 36.9, 45.0, 38.6)}}


# PAR_1: cada espacio con su cota de piso, en coordenadas de planta
PARQUE = {
    "guardia": (3.2, 14.2, 10.8, 18.8, PB.FL), "dormitorio": (3.2, 19.2, 10.8, 28.8, PB.FL), "cocina": (3.2, 29.2, 10.8, 33.8, PB.FL), "despensa": (3.2, 34.2, 10.8, 38.8, PB.FL),
    "baños": (3.2, 39.2, 10.8, 43.8, PB.FL), "portal": (11.2, 14.2, 13.8, 43.8, PB.FL), "quiosco": (PB.QX - 3.4, PB.QY - 3.4, PB.QX + 3.4, PB.QY + 3.4, PB.QZ),
    "escenario": (28.0, 51.0, 38.0, 57.0, PB.SZ), "cuarto del jefe": (21.2, 53.7, 25.8, 58.8, PB.WZ), "bodega de munición": (40.2, 53.7, 44.8, 58.8, PB.WZ),
    "bodega de las gradas": (26.0, 40.0, 40.0, 49.0, 0.055, "arco"), "plaza": (14.4, 8.5, 50.0, 39.0, PB.ZP), "cancha": (52.4, 28.4, 69.6, 58.6, PB.ZC),
    "juegos": (52.5, 3.0, 70.0, 25.0, 0.0), "huerto": (2.0, 46.0, 19.0, 60.0, 0.0), "norte": (20.0, 59.5, 50.0, 61.5, 0.0), "jardín sur": (2.0, 2.0, 26.0, 12.0, 0.0),
    "contenedores y tiendas": (45.5, 40.0, 52.0, 60.0, 0.0), "espalda del edificio": (0.4, 14.0, 2.8, 44.0, 0.0)}


def alcanza(libre, s):
    ST = 4
    # componente conexa del vóxel de arranque: vecinos en 4 direcciones con desnivel de hasta ST
    idx = np.full(libre.shape, -1, np.int32)
    nl = int(libre.sum())
    idx[libre] = np.arange(nl)
    ea, eb = [], []
    for ax in (0, 1):
        A, B = (idx[:-1], idx[1:]) if ax == 0 else (idx[:, :-1], idx[:, 1:])
        for q in range(-ST, ST + 1):
            a, b = (A[:, :, :NZ - q], B[:, :, q:]) if q >= 0 else (A[:, :, -q:], B[:, :, :q])
            m = (a >= 0) & (b >= 0)
            ea.append(a[m])
            eb.append(b[m])
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    ea, eb = np.concatenate(ea), np.concatenate(eb)
    _, lab = connected_components(coo_matrix((np.ones(len(ea), np.int8), (ea, eb)), shape=(nl, nl)), directed=False)
    vis = np.zeros_like(libre)
    vis[libre] = lab == lab[idx[s]]
    return vis


def parque(occ, libre, vis, out):
    from PIL import Image
    malos = []
    im = np.full((NX, NY, 3), 40, np.uint8)
    im[occ[:, :, 10:20].any(2)] = (120, 120, 120)
    im[libre[:, :, :40].any(2)] = (220, 90, 60)
    im[vis[:, :, :40].any(2)] = (90, 200, 110)
    for nm, (x0, y0, x1, y1, z, *forma) in PARQUE.items():
        k0, k1 = int((z - 0.20 - ZB) / V), int((z + 0.25 - ZB) / V)
        q = (slice(int((x0 - X0) / V), int((x1 - X0) / V)), slice(int((y0 - Y0) / V), int((y1 - Y0) / V)))
        a, b = libre[:, :, k0:k1].any(2)[q], vis[:, :, k0:k1].any(2)[q]
        if forma:                                             # bodega curva: solo lo que cae dentro del arco
            X, Y = np.meshgrid(X0 + (np.arange(a.shape[0]) + q[0].start + 0.5) * V, Y0 + (np.arange(a.shape[1]) + q[1].start + 0.5) * V, indexing="ij")
            R, A = np.hypot(X - PB.GC[0], Y - PB.GC[1]), np.degrees(np.arctan2(Y - PB.GC[1], X - PB.GC[0])) % 360
            m = (R > 11.0) & (R < 13.3) & (A > PB.GH[0] + 0.5) & (A < PB.GH[1] - 0.5)
            a, b = a & m, b & m
        na, nb = int(a.sum()), int(b.sum())
        if nb < 0.85 * na or na * V * V < 2.0:
            malos.append(nm)
            if os.environ.get("MAPA"):                         # '.' alcanzado, 'o' pisable sin llegar, '#' ocupado a la altura del cuerpo
                oc = occ[:, :, k1 + 3:k1 + 14].any(2)[q]
                for v in range(a.shape[1] - 1, -1, -1):
                    print("   ", "".join("." if b[u, v] else "o" if a[u, v] else "#" if oc[u, v] else " " for u in range(a.shape[0])))
        print(f"  {nm:24s} pisable {na * V * V:7.1f} m²  alcanzado {100 * nb / max(na, 1):5.1f} %", "" if nm not in malos else "  <<<<")
    kr = int((PB.HR - ZB) / V)
    print("  azotea alcanzada:", int(vis[:, :, kr - 2:kr + 3].sum()), "(solo por la escalera marina)")
    Image.fromarray(np.flipud(im.transpose(1, 0, 2))).save(out)
    print("RECORRIDO", "OK" if not malos else f"INCOMPLETO {malos}")
    sys.exit(1 if malos else 0)


def main():
    global X0, Y0, NX, NY, NZ
    src, out = sys.argv[1], sys.argv[2]
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=src)
    par = any(o.name.startswith("PAR_1") for o in bpy.data.objects)
    B, pre = (PB, "PAR_1") if par else (E, "ESC_1")
    if par:
        X0, Y0, NX, NY, NZ = -6.0, -9.0, 840, 780, 118
    occ = np.zeros((NX, NY, NZ), bool)
    off = np.array([B.ORG.x, B.ORG.y, B.ORG.z]) - np.array([X0, Y0, ZB])

    def mete(p):
        i = np.floor((p + off) / V).astype(np.int32)
        ok = ((i >= 0) & (i < (NX, NY, NZ))).all(1)
        i = i[ok]
        occ[i[:, 0], i[:, 1], i[:, 2]] = True
    pts = {}
    for o in bpy.data.objects:
        if o.type != "MESH" or not o.name.startswith(pre) or o.name.endswith("Graffiti"):
            continue
        me = o.data
        if me.name not in pts:                                       # nube de puntos de la malla: vértices + retícula en triángulos grandes
            me.calc_loop_triangles()
            co = np.zeros(len(me.vertices) * 3, np.float32)
            me.vertices.foreach_get("co", co)
            co = co.reshape(-1, 3)
            t = np.zeros(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", t)
            T = co[t.reshape(-1, 3)]
            P = [co]
            while len(T):                                            # se parte por la arista más larga hasta que ninguna pase de 9 cm
                e = np.linalg.norm(T - np.roll(T, -1, axis=1), axis=2)
                T = T[e.max(1) > 0.09]
                if not len(T):
                    break
                k = np.linalg.norm(T - np.roll(T, -1, axis=1), axis=2).argmax(1)
                r = np.arange(len(T))
                a, b, c = T[r, k], T[r, (k + 1) % 3], T[r, (k + 2) % 3]
                m = (a + b) / 2
                P.append(m)
                T = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)])
            p = np.concatenate(P)
            q = np.round(p / 0.04).astype(np.int64) + 2048             # se quitan puntos repetidos a 4 cm (clave entera: rápido)
            _, u = np.unique(q[:, 0] << 40 | q[:, 1] << 20 | q[:, 2], return_index=True)
            pts[me.name] = p[u]
        M = np.array(o.matrix_world)
        mete(pts[me.name] @ M[:3, :3].T + M[:3, 3])
    print(f"nube {time.time() - t0:.0f} s", flush=True)
    kg = int(round((0.0 - ZB) / V))
    occ[:, :, kg - 1] = True                                          # la calle
    print(f"mallas {len(pts)}; vóxeles ocupados {int(occ.sum())}, {time.time() - t0:.0f} s", flush=True)
    R = 3                                                            # 0,30 m
    dil = np.zeros_like(occ)
    for dx in range(-R, R + 1):
        for dy in range(-R, R + 1):
            if dx * dx + dy * dy <= 7.5:                             # disco de ~0,28 m
                sx, tx = slice(max(0, dx), NX + min(0, dx)), slice(max(0, -dx), NX + min(0, -dx))
                sy, ty = slice(max(0, dy), NY + min(0, dy)), slice(max(0, -dy), NY + min(0, -dy))
                dil[tx, ty] |= occ[sx, sy]
    cs = np.concatenate([np.zeros((NX, NY, 1), np.int16), np.cumsum(dil, axis=2, dtype=np.int16)], axis=2)
    cs1 = np.concatenate([np.zeros((NX, NY, 1), np.int16), np.cumsum(occ, axis=2, dtype=np.int16)], axis=2)
    H, ST = 17, 4
    libre = np.zeros_like(occ)                                       # se puede estar de pie sobre el vóxel k
    for k in range(NZ - H - 1):
        libre[:, :, k] = occ[:, :, k] & (cs[:, :, k + 1 + H] - cs[:, :, k + 1 + ST] == 0) & (cs1[:, :, k + 1 + H] - cs1[:, :, k + 1] == 0)
    ini = (36.0, -6.5) if par else (22.7, -17.0)
    s = (int((ini[0] - X0) / V), int((ini[1] - Y0) / V), kg - 1)
    assert libre[s], "la semilla no es pisable"
    vis = alcanza(libre, s)
    print(f"vóxeles pisables {int(libre.sum())}, alcanzados {int(vis.sum())}, {time.time() - t0:.0f} s", flush=True)
    if par:
        return parque(occ, libre, vis, out)
    # cada ruta a la planta alta por separado: se tapan las otras
    ESC = {"escalera O": (E.YA - 0.1, 19.0, E.YA + 1.8, 31.0), "escalera E": (E.W - E.YA - 1.8, 19.0, E.W - E.YA + 0.1, 31.0), "gimnasio": (8.2, 39.2, 37.1, 56.7),
           "esquina derrumbada": (35.7, -8.0, 56.0, 7.7)}
    k2 = int((E.Z2 - 0.35 - ZB) / V)
    p2 = (slice(int((20.0 - X0) / V), int((25.0 - X0) / V)), slice(int((8.6 - Y0) / V), int((9.8 - Y0) / V)), slice(k2, k2 + 7))      # pasillo alto, al centro
    for ruta in ESC:
        L2 = libre.copy()
        for otra, (x0, y0, x1, y1) in ESC.items():
            if otra != ruta:
                q = (slice(int((x0 - X0) / V), int((x1 - X0) / V)), slice(int((y0 - Y0) / V), int((y1 - Y0) / V)), slice(int((1.4 - ZB) / V), int((3.4 - ZB) / V)))
                L2[q] = False
        print(f"  ruta a la planta alta por {ruta}:", "SÍ" if alcanza(L2, s)[p2].any() else "no")
    from PIL import Image
    ims, malos = [], []
    for lv, z in ((1, E.Z1), (2, E.Z2)):
        k0, k1 = int((z - 0.35 - ZB) / V), int((z + 0.30 - ZB) / V)
        a, b = libre[:, :, k0:k1].any(2), vis[:, :, k0:k1].any(2)
        im = np.full((NX, NY, 3), 40, np.uint8)
        im[occ[:, :, k1 + 2:k1 + 14].any(2)] = (120, 120, 120)
        im[a] = (220, 90, 60)
        im[b] = (90, 200, 110)
        ims.append(np.flipud(im.transpose(1, 0, 2)))
        for nm, (x0, y0, x1, y1) in CUARTOS[lv].items():
            q = (slice(int((x0 - X0) / V), int((x1 - X0) / V)), slice(int((y0 - Y0) / V), int((y1 - Y0) / V)))
            na, nb = int(a[q].sum()), int(b[q].sum())
            if nb < 0.85 * na:
                malos.append(f"{lv}:{nm}")
            print(f"  nivel {lv} {nm:22s} pisable {na * V * V:6.1f} m²  alcanzado {100 * nb / max(na, 1):5.1f} %", "" if nb > 0.85 * na else "  <<<<")
    kr = int((E.ZR - ZB) / V)
    print("  azotea alcanzada:", int(vis[:, :, kr - 2:kr + 3].sum()), "(solo por la escalera marina)")
    Image.fromarray(np.concatenate(ims, 1)).save(out)
    print("RECORRIDO", "OK" if not malos else f"INCOMPLETO {malos}")
    sys.exit(1 if malos else 0)


if __name__ == "__main__":
    main()
