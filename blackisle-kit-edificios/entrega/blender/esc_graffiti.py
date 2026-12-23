"""Grafiti de la escuela ESC_1: SOLO piezas de la biblioteca existente (R-GRAF, orden del 2026-11-13), colocadas como calcas de malla.

Por qué calcas y no atlas de muros: el edificio mide 45 x 57 m; un atlas daría ~70 px/m. La calca sigue el relieve del muro a 1,5 mm,
conserva la resolución de cada pieza (240-900 px/m) y se recorta donde se cayó el aplanado (la pintura se fue con él).
Quedan fuera la corona y la estrella de la hoja de iconos: se parecen a símbolos de pandillas reales (R4).
  python esc_graffiti.py       -> compone texturas/graffiti/G_ESC_1_atlas.png (RGBA) y G_ESC_1_atlas.json (rectángulos)
  decals(cx, mbs)              -> objeto de Blender con las calcas (lo llama esc_builder.build_esc)"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENT = os.path.abspath(os.path.join(HERE, ".."))
LET, OUT = os.path.join(ENT, "lettering"), os.path.join(ENT, "texturas", "graffiti")
ATLAS = 4096
LIB = {   # clave -> (archivo, escala en el atlas)
    "statik": ("com/cutouts/G01_STATIK_placa.png", 1.0), "roll": ("com/cutouts/G02_STATIK_rollcall.png", 1.0), "chispa": ("com/cutouts/G03_Chispa_firma.png", 1.0),
    "nene": ("com/cutouts/G04_Nene_firma.png", 1.0), "sparky": ("gra/cutouts/G02_Sparky_firma.png", 1.0), "topo": ("gra/cutouts/G04_Topo_firma.png", 1.0),
    "vidaloca": ("cutouts/C01_mi_vida_loca.png", 0.85), "isla": ("cutouts/C02_isla_negra.png", 0.85), "safos": ("cutouts/C03_con_safos.png", 0.85),
    "porvida": ("cutouts/C04_por_vida.png", 0.85), "familia": ("cutouts/C05_familia.png", 0.85), "respeto": ("cutouts/C06_respeto.png", 0.85),
    "miedo": ("cutouts/C07_sin_miedo.png", 0.85), "corazon": ("cutouts/C08_puro_corazon.png", 0.80), "kaos": ("cutouts/S01_kaos.png", 1.0),
    "zoro": ("cutouts/S02_zoro.png", 0.95), "nova": ("cutouts/S03_nova.png", 0.95), "rexo": ("cutouts/S04_rexo.png", 0.70),
    "t1": ("cutouts/S05_hoja_tags_01.png", 1.0), "t2": ("cutouts/S05_hoja_tags_02.png", 1.0), "t3": ("cutouts/S05_hoja_tags_03.png", 1.0),
    "t4": ("cutouts/S05_hoja_tags_04.png", 1.0), "t5": ("cutouts/S05_hoja_tags_05.png", 1.0), "t6": ("cutouts/S05_hoja_tags_06.png", 1.0),
    "calavera": ("cutouts/S06_hoja_iconos_01.png", 1.0), "ojo": ("cutouts/S06_hoja_iconos_05.png", 1.0), "mascaras": ("cutouts/S06_hoja_iconos_06.png", 1.0),
    "g1": ("cutouts/S07_hoja_goteos_01.png", 0.8), "g3": ("cutouts/S07_hoja_goteos_03.png", 0.8), "g6": ("cutouts/S07_hoja_goteos_06.png", 0.8),
}
N_, S_, E_, W_ = (0, 1, 0), (0, -1, 0), (1, 0, 0), (-1, 0, 0)
# (pieza, x, y, z del centro, hacia dónde mira el muro, ancho m, giro °[, "cerca"])
PIEZAS = [
    # fachada principal
    ("respeto", 1.75, 0, 1.75, S_, 2.1, 2), ("t1", 1.2, 0, 0.62, S_, 1.0, -3), ("t5", 8.1, 0, 0.80, S_, 1.15, 3), ("t2", 14.4, 0, 0.75, S_, 1.2, -2),
    ("chispa", 30.8, 0, 0.80, S_, 1.3, 4), ("t3", 37.2, 0, 0.80, S_, 1.25, -4), ("kaos", 40.5, 0, 0.74, S_, 1.9, 0), ("t6", 41.2, 0, 0.45, S_, 0.9, 5),
    ("isla", 21.0, 0, 4.72, S_, 1.7, 1), ("t4", 17.8, -0.1, 1.9, S_, 1.5, -3), ("nene", 27.5, -0.1, 1.9, S_, 1.4, 5),
    # costados del edificio
    ("zoro", 0, 31.56, 1.05, W_, 2.4, 0), ("t4", 0, 15.3, 0.75, W_, 1.2, 3), ("sparky", 0, 25.0, 0.80, W_, 1.1, -3), ("nova", 0, 34.9, 5.15, W_, 2.4, 0), ("t2", 0, 21.8, 0.75, W_, 1.0, 2),
    ("familia", 45.36, 31.56, 1.05, E_, 2.3, 0), ("t6", 45.36, 18.6, 0.75, E_, 1.2, -4), ("topo", 45.36, 28.0, 0.85, E_, 1.2, 3),
    ("t5", 45.36, 24.8, 0.70, E_, 1.1, 0),
    # gimnasio por fuera
    ("kaos", 8.1, 52.6, 2.1, W_, 4.0, 0), ("miedo", 8.1, 46.0, 2.0, W_, 3.4, 1), ("t3", 8.1, 42.0, 1.4, W_, 1.5, -5), ("safos", 13.4, 56.92, 2.1, N_, 3.2, 0),
    ("t1", 18.2, 56.92, 1.3, N_, 1.5, 4), ("zoro", 26.0, 56.92, 2.2, N_, 4.2, 0), ("t4", 30.3, 56.92, 1.2, N_, 1.4, -3), ("nova", 37.26, 51.0, 2.1, E_, 3.8, 0),
    ("statik", 37.26, 45.2, 1.9, E_, 2.8, -2),
    # galerías del patio, planta baja
    ("corazon", 8.08, 15.4, 1.45, E_, 1.7, 0), ("t1", 8.08, 18.5, 1.6, E_, 1.4, 3), ("roll", 8.08, 21.8, 1.55, E_, 1.0, 0), ("g3", 8.08, 31.5, 1.6, E_, 0.5, 0),
    ("vidaloca", 37.28, 15.4, 1.6, W_, 2.1, 1), ("t2", 37.28, 25.0, 1.55, W_, 1.5, -2), ("porvida", 37.28, 34.9, 1.7, W_, 2.0, 0),
    # galerías, planta alta
    ("t6", 8.08, 15.4, 5.1, E_, 1.5, 3), ("statik", 8.08, 21.8, 5.15, E_, 2.0, 0), ("sparky", 8.08, 25.0, 5.1, E_, 1.2, -3), ("familia", 8.08, 34.9, 5.4, E_, 2.0, 0),
    ("t3", 37.28, 15.4, 5.1, W_, 1.5, -3), ("topo", 37.28, 18.6, 5.1, W_, 1.3, 4), ("rexo", 37.28, 25.0, 5.15, W_, 1.8, 0), ("calavera", 37.28, 34.9, 5.35, W_, 1.3, 0),
    # pasillo del frente (casilleros), planta baja y alta
    ("respeto", 17.8, 8.08, 2.0, N_, 2.2, 0), ("isla", 27.5, 8.08, 2.1, N_, 2.2, 0),
    ("nene", 14.6, 10.25, 1.5, S_, 1.3, 4), ("t2", 30.8, 10.25, 1.5, S_, 1.4, -2), ("t6", 17.8, 10.41, 1.35, N_, 1.4, 2), ("g1", 27.6, 10.41, 1.3, N_, 0.5, 0),
    ("miedo", 11.3, 8.08, 5.15, N_, 2.0, 0), ("nova", 27.5, 8.08, 5.15, N_, 2.0, 0),
    # pasillo del gimnasio
    ("zoro", 12.4, 38.92, 2.0, S_, 3.0, 0), ("mascaras", 17.6, 38.92, 1.95, S_, 1.25, 0), ("safos", 29.2, 38.92, 2.0, S_, 2.7, 0), ("g6", 33.8, 38.92, 2.0, S_, 0.6, 0), ("ojo", 34.8, 38.92, 1.9, S_, 1.0, 0),
    ("corazon", 13.0, 38.92, 5.6, S_, 2.0, 0), ("kaos", 30.0, 38.92, 5.6, S_, 2.8, 0),
    # gimnasio por dentro: la placa de la banda arriba del escenario
    ("statik", 22.68, 56.7, 4.35, S_, 5.2, 0), ("calavera", 17.6, 56.7, 3.6, S_, 1.5, 0), ("mascaras", 27.8, 56.7, 3.7, S_, 1.6, 0),
    ("kaos", 8.3, 45.0, 2.9, E_, 3.4, 0), ("porvida", 8.3, 51.6, 2.9, E_, 2.6, 0), ("zoro", 37.06, 45.0, 2.9, W_, 3.2, 0), ("familia", 37.06, 51.6, 2.9, W_, 2.8, 0),
    ("vidaloca", 31.6, 39.12, 2.9, N_, 3.0, 0), ("t5", 11.6, 39.12, 2.7, N_, 1.8, -3),
    # salones y dormitorios
    ("topo", 9.64, 4.0, 2.2, W_, 1.3, 3), ("t2", 9.80, 5.0, 2.2, E_, 1.4, -3), ("t4", 16.12, 3.4, 2.2, W_, 1.4, 3), ("rexo", 29.24, 4.2, 2.3, E_, 1.6, 0), ("t3", 35.56, 4.0, 2.2, W_, 1.4, -2),
    ("nova", 35.72, 4.0, 2.2, E_, 2.0, 0), ("t6", 4.2, 10.41, 2.2, N_, 1.4, 2), ("sparky", 41.0, 20.14, 2.3, S_, 1.3, -3), ("t1", 41.0, 20.30, 2.2, N_, 1.4, 3), ("t5", 4.0, 36.51, 2.2, S_, 1.3, -4),
    ("vidaloca", 16.12, 4.0, 5.9, W_, 2.0, 0), ("t4", 16.28, 4.4, 5.9, E_, 1.4, 3), ("porvida", 25.84, 4.0, 5.9, W_, 1.7, 0), ("t2", 26.00, 4.4, 5.9, E_, 1.4, -3),
    ("miedo", 35.56, 4.0, 6.72, W_, 1.9, 0), ("respeto", 4.0, 20.14, 5.9, S_, 2.0, 0), ("chispa", 4.0, 20.30, 5.9, N_, 1.4, 4), ("roll", 41.2, 20.14, 5.8, S_, 1.0, 0), ("t3", 41.2, 20.30, 5.9, N_, 1.4, -2),
    ("nene", 41.2, 29.86, 5.9, S_, 1.2, 4), ("t6", 41.0, 30.02, 5.8, N_, 1.3, 0), ("topo", 41.0, 36.51, 5.8, S_, 1.2, -3), ("t5", 4.0, 10.41, 5.9, N_, 1.4, 3), ("corazon", 41.2, 10.41, 5.9, N_, 1.6, 0),
    # cerca de lámina, por fuera
    ("statik", 14.6, -12.4, 1.2, S_, 2.5, 0, "cerca"), ("kaos", -4.7, -12.4, 1.15, S_, 2.2, 0, "cerca"), ("t2", 36.5, -12.4, 1.2, S_, 1.5, 3, "cerca"), ("t5", 7.0, -12.4, 1.2, S_, 1.5, -3, "cerca"),
]
PINTABLE = {"wall_cream", "wall_teal", "wall_brick", "concrete", "plaster", "tile_white", "block", "roof_metal", "metal_rust", "galvanized", "roof_metal_light"}


# ------------------------------------------------------------------------------------------------------------------ atlas
def _ruido(h, w, seed, cell):
    """Ruido de valor suave 0..1 con celda `cell` px."""
    r = np.random.default_rng(seed)
    gh, gw = h // cell + 3, w // cell + 3
    g = r.random((gh, gw))
    y, x = np.arange(h) / cell, np.arange(w) / cell
    yi, xi = y.astype(int), x.astype(int)
    fy, fx = (y - yi)[:, None], (x - xi)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b, c, d = g[yi][:, xi], g[yi][:, xi + 1], g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def compone():
    from PIL import Image
    ims = {}
    for k, (fn, sc) in LIB.items():
        im = Image.open(os.path.join(LET, fn)).convert("RGBA")
        bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        im = im.crop(bb)
        ims[k] = im.resize((int(im.size[0] * sc), int(im.size[1] * sc)), Image.LANCZOS)
    cv = np.zeros((ATLAS, ATLAS, 4), np.float32)
    rects, x, y, row, pad = {}, 0, 0, 0, 10
    for n, (k, im) in enumerate(sorted(ims.items(), key=lambda q: -q[1].size[1])):
        w, h = im.size
        if x + w + 2 * pad > ATLAS:
            x, y, row = 0, y + row, 0
        assert y + h + 2 * pad <= ATLAS, "no caben en el atlas"
        a = np.asarray(im, np.float32) / 255
        rgb, al = a[..., :3].copy(), a[..., 3].copy()
        lum = rgb.mean(-1, keepdims=True)
        rgb = (lum + (rgb - lum) * 0.80) * 0.90 + 0.025              # pintura asoleada: menos saturada y sin negro puro
        # desgaste: se levantó en hojuelas (fino) y se deslavó por zonas (grueso)
        fino = 0.55 * _ruido(h, w, 10 + n, 7) + 0.45 * _ruido(h, w, 60 + n, 3)
        zona = _ruido(h, w, 110 + n, 90)
        al *= np.clip((fino - (0.17 + 0.20 * zona)) / 0.06, 0, 1) * (0.86 + 0.14 * _ruido(h, w, 160 + n, 40))
        # color hacia afuera del borde (evita orilla clara al filtrar)
        m = al > 0.02
        fill = rgb[m].mean(0) if m.any() else np.zeros(3)
        rgb = np.where(al[..., None] > 0.004, rgb, fill)
        cell = cv[y:y + h + 2 * pad, x:x + w + 2 * pad]
        cell[..., :3] = fill
        cell[pad:pad + h, pad:pad + w, :3] = rgb
        cell[pad:pad + h, pad:pad + w, 3] = al
        rects[k] = [x + pad, y + pad, w, h]
        x, row = x + w + 2 * pad, max(row, h + 2 * pad)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "G_ESC_1_atlas.png"), optimize=True)
    json.dump(dict(size=ATLAS, rects=rects), open(os.path.join(OUT, "G_ESC_1_atlas.json"), "w"), indent=1)
    print("atlas", len(rects), "piezas; alto usado", y + row, "de", ATLAS)


# ----------------------------------------------------------------------------------------------------------------- calcas
def decals(cx, mbs, log=print, name="ESC_1_escuela_Graffiti"):
    import bmesh
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    at = json.load(open(os.path.join(OUT, "G_ESC_1_atlas.json")))
    T, used, rep = [], [], []
    for g in ("Shell", "Interior", "Roof"):
        b = mbs[g].bm
        b.faces.ensure_lookup_table()
        T.append((BVHTree.FromBMesh(b), b, mbs[g].mats))
    fence = []
    for (key, M, g) in cx.place:
        if str(key).startswith(("ec.scrap_wall(3.0", "pb.barricada(3.0")):
            fence.append((M, M.inverted(), key))
    fb = {}

    def cast(p, d, L, cerca):
        best = None
        if cerca:
            for (M, Mi, key) in fence:
                if (M.translation.xy - p.xy).length > 3.4:
                    continue
                if key not in fb:
                    b = cx.cache[key].bm
                    b.faces.ensure_lookup_table()
                    fb[key] = (BVHTree.FromBMesh(b), b, cx.cache[key].mats)
                t, b, mats = fb[key]
                h = t.ray_cast(Mi @ p, (Mi.to_3x3() @ d).normalized(), L)
                if h[0] is not None and (best is None or h[3] < best[1]):
                    best = (M @ h[0], h[3], mats[b.faces[h[2]].material_index])
            return best
        for (t, b, mats) in T:
            h = t.ray_cast(p, d, L)
            if h[0] is not None and (best is None or h[3] < best[1]):
                best = (h[0], h[3], mats[b.faces[h[2]].material_index])
        return best

    def inside(poly, x, y):
        c, k = False, len(poly) - 1
        for i in range(len(poly)):
            (x1, y1), (x2, y2) = poly[i][:2], poly[k][:2]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
            k = i
        return c
    # cajas de todas las piezas puestas: lo que cuelga pegado al muro (pizarrones, tableros, repisas) también tapa la pinta
    loc, cajas = {}, []
    for (key, M, g) in cx.place:
        if key not in loc:
            vs = [v.co for v in cx.cache[key].bm.verts]
            loc[key] = [(min(v[i] for v in vs), max(v[i] for v in vs)) for i in range(3)] if vs else None
        if loc[key] is None:
            continue
        (xa, xb), (ya, yb), (za, zb) = loc[key]
        C = [M @ Vector((x, y, z)) for x in (xa, xb) for y in (ya, yb) for z in (za, zb)]
        cajas.append([(min(q[i] for q in C), max(q[i] for q in C)) for i in range(3)])
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    up = Vector((0, 0, 1))
    for q in PIEZAS:
        k, x, y, z, n, w, rot = q[:7]
        cerca = len(q) > 7
        rx, ry, rw, rh = at["rects"][k]
        h = w * rh / rw
        n = Vector(n)
        U = up.cross(n)                                              # derecha de quien mira el muro
        c0 = Vector((x, y, z))
        near = [s for s in cx.solids if min(math.hypot(a[0] - x, a[1] - y) for a in s[1]) < 7]
        en, eu, sg = (0, 1, n.x) if abs(n.x) > 0.5 else (1, 0, n.y)      # eje normal y eje a lo largo del muro
        colg = [B for B in cajas if B[2][0] < z + 1.5 and B[2][1] > z - 1.5 and B[eu][0] < c0[eu] + 6 and B[eu][1] > c0[eu] - 6
                and -0.03 < (B[en][0] - c0[en] if sg > 0 else c0[en] - B[en][1]) < 0.10] if not cerca else []
        best = None
        for dv in (0.0, 0.18, -0.18, 0.38):
            for i in range(0, 33):
                du = (i + 1) // 2 * 0.22 * (1 if i % 2 else -1)
                c = c0 + U * du + up * dv
                r0 = cast(c + n * 0.45, -n, 0.9, cerca)
                if r0 is None:
                    continue
                pl = (r0[0] - c0).dot(n)
                ok = hid = 0
                for a in np.linspace(-0.5, 0.5, 9):
                    for b in np.linspace(-0.5, 0.5, 6):
                        p = c + U * (a * w) + up * (b * h)
                        r = cast(p + n * 0.45, -n, 0.9, cerca)
                        if r is not None and abs((r[0] - c0).dot(n) - pl) < (0.09 if cerca else 0.012) and r[2] in PINTABLE:
                            ok += 1
                        f = c0 + n * (pl + 0.13) + (p - c0) - n * (p - c0).dot(n)
                        hid += any(B[eu][0] < f[eu] < B[eu][1] and B[2][0] < f.z < B[2][1] for B in colg) or any(s[2] < f.z < s[3] and inside(s[1], f.x, f.y) for s in near)
                R_ = (c, w, h)
                over = any(uu[0] == tuple(n) and abs(uu[1].dot(n) - (c0 + n * pl).dot(n)) < 0.3 and abs((uu[1] - c).dot(U)) < (uu[2] + w) / 2 * 0.96
                           and abs(uu[1].z - c.z) < (uu[3] + h) / 2 * 0.96 for uu in used)
                s = ok / 54 - hid / 54 - (0.8 if over else 0) - abs(du) * 0.02 - abs(dv) * 0.05
                if best is None or s > best[0]:
                    best = (s, c, pl, ok / 54, hid / 54, over)
                if ok >= 52 and hid <= 3 and not over:
                    break
            else:
                continue
            break
        if best is None or best[0] < 0.62 or best[3] < 0.86 or best[4] > 0.22:
            rep.append(f"SIN LUGAR {k} ({x:.1f},{y:.1f},{z:.1f}) {None if best is None else [round(v, 2) for v in (best[0], best[3], best[4])]}")
            continue
        _, c, pl, cov, hid, _ = best
        used.append((tuple(n), c + n * ((c0 - c).dot(n) + pl), w, h))
        a = math.radians(rot)
        A, B = U * math.cos(a) + up * math.sin(a), up * math.cos(a) - U * math.sin(a)
        cell = 0.019 if cerca else 0.026
        nu, nv = max(8, int(w / cell)), max(6, int(h / cell))
        P = {}
        for i in range(nu + 1):
            for j in range(nv + 1):
                p = c + A * ((i / nu - 0.5) * w) + B * ((j / nv - 0.5) * h)
                r = cast(p + n * 0.45, -n, 0.9, cerca)
                if r is not None and r[2] in PINTABLE and abs((r[0] - c0).dot(n) - pl) < 0.09:
                    P[i, j] = r[0] + n * 0.0015
        V = {}

        def vert(e):
            if e not in V:
                V[e] = bm.verts.new(P[e])
            return V[e]

        def cara(i0, j0, i1, j1):
            ks = ((i0, j0), (i1, j0), (i1, j1), (i0, j1))
            f = bm.faces.new([vert(e) for e in ks])
            for lp, e in zip(f.loops, ks):
                lp[uvl].uv = ((rx + e[0] / nu * rw) / at["size"], 1 - (ry + (1 - e[1] / nv) * rh) / at["size"])
        plano = {}                                                    # celda plana -> cota (mm); las demás van sueltas
        for i in range(nu):
            for j in range(nv):
                ks = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                if any(e not in P for e in ks):
                    continue
                ds = [P[e].dot(n) for e in ks]
                if max(ds) - min(ds) < 0.0006:
                    plano[i, j] = round(ds[0] * 1000)
                elif max(ds) - min(ds) < (0.022 if cerca else 0.008):
                    cara(i, j, i + 1, j + 1)
        libre = dict(plano)
        for j in range(nv):                                           # rectángulos máximos de celdas coplanares
            for i in range(nu):
                k0 = libre.get((i, j))
                if k0 is None:
                    continue
                i1 = i
                while abs(libre.get((i1 + 1, j), -1e9) - k0) <= 1:
                    i1 += 1
                j1 = j
                while all(abs(libre.get((q_, j1 + 1), -1e9) - k0) <= 1 for q_ in range(i, i1 + 1)):
                    j1 += 1
                for a_ in range(i, i1 + 1):
                    for b_ in range(j, j1 + 1):
                        del libre[a_, b_]
                cara(i, j, i1 + 1, j1 + 1)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.get("graffiti") or bpy.data.materials.new("graffiti")
    m.diffuse_color = (0.05, 0.05, 0.08, 1)
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    for t in rep:
        log("  !", t)
    log(f"  grafiti: {len(used)} de {len(PIEZAS)} piezas, {len(me.polygons)} tris")
    ob["colocadas"] = len(used)
    return ob, used


if __name__ == "__main__":
    compone()
