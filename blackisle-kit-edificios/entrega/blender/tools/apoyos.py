"""Prueba de apoyo: ninguna pieza flota, ninguna pata queda en el aire y el centro de cada pieza cae dentro de su apoyo.
Uso: python tools/apoyos.py escena.blend [salida.json]

La prueba de choques (esc_dress.Zone.clash) dice si dos piezas se atraviesan, pero no si una está en el aire. Aquí se toma el punto
más bajo de cada celda de 3 cm de la planta de la pieza y desde cada uno se lanza un rayo hacia abajo con la propia pieza apartada:
  FLOTA   ningún punto queda a menos de 8 mm de lo que hay debajo
  SE CAE  toca, pero la vertical de su centro de masa cae fuera de los puntos de apoyo (recargadas y colgadas se revisan a ojo)
  HUNDE   más del 10 % de su planta queda más de 12 mm dentro de una losa"""
import sys, json, math, time
import bpy
import numpy as np
from mathutils import Vector

TOCA, ARRIBA, CELDA = 0.008, 0.030, 0.03
# van fijas a muro, techo o estructura: no se apoyan en nada por debajo
COLGADAS = ("ce.fluorescent", "ce.ceiling_fan", "cs.sink", "pizarron", "co.notice_board", "co.clock", "ar.vest", "ut.wall_shelf", "cp.pegboard", "ep.pasamuro", "ep.colgante", "cp.hanging_sign",
            "ec.bar_gate", "ec.tin_alarm", "ek.wall_map", "sv.laundry_line", "sv.satellite_dish", "er.sheet_boards", "er.scupper", "er.sign_letters", "er.gallery", "er.felt_patch",
            "ec.window_boards", "ec.steel_plates(2.", "cc.downpipe", "cables", "cp.extinguisher", "ec.basket", "heavy_bag", "pot_rail", "ep.weed", "ep.joint", "eb.", "shackles")


def lado_de_abajo(ob, cache):
    """Punto más bajo de cada celda de CELDA x CELDA de la planta de la pieza, y su centro de masa (caras pesadas por área)."""
    me = ob.data
    if me.name not in cache:
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        ar, ce = np.empty(len(me.polygons), np.float32), np.empty(len(me.polygons) * 3, np.float32)
        me.polygons.foreach_get("area", ar)
        me.polygons.foreach_get("center", ce)
        cache[me.name] = co.reshape(-1, 3), (ce.reshape(-1, 3) * ar[:, None]).sum(0) / max(ar.sum(), 1e-9)
    co, cm = cache[me.name]
    M = np.array(ob.matrix_world, np.float64)
    w = co @ M[:3, :3].T + M[:3, 3]
    k = np.floor((w[:, 0] + 100) / CELDA).astype(np.int64) * 100000 + np.floor((w[:, 1] + 100) / CELDA).astype(np.int64)
    o = np.lexsort((w[:, 2], k))
    P = w[o[np.r_[True, k[o][1:] != k[o][:-1]]]]
    P = P[np.argsort(P[:, 2])]
    return float(P[0, 2]), np.r_[P[:120], P[120:][:: max(1, len(P) // 100)]], M[:3, :3] @ cm + M[:3, 3]          # los 120 más bajos y una muestra del resto


def dentro(c, P):
    """¿El punto c cae en la envolvente convexa de P (con 2 cm de margen)?"""
    P = np.array(P)[:, :2]
    for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
        d = np.array((math.cos(a), math.sin(a)))
        if c[:2] @ d > (P @ d).max() + 0.02:
            return False
    return True


def main():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
    sc = bpy.context.scene
    me = bpy.data.meshes.new("_suelo")                        # el terreno lo pone el nivel de Unreal: aquí, un plano en z = 0
    me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
    sc.collection.objects.link(bpy.data.objects.new("_suelo", me))
    dg = bpy.context.evaluated_depsgraph_get()
    cache, R, n = {}, [], 0
    for ob in sc.objects:
        if ob.type != "MESH" or not ob.get("pieza"):
            continue
        n += 1
        if str(ob["pieza"]).startswith(COLGADAS):
            continue
        zm, P, c = lado_de_abajo(ob, cache)
        ob.location.z += 500.0                                # se aparta para que el rayo no choque con ella misma
        dg.update()
        H = []
        for q in P:
            ok, p, _n, _i, hit, _m = sc.ray_cast(dg, Vector((q[0], q[1], q[2] + ARRIBA)), Vector((0, 0, -1)), distance=3.0)
            H.append((q[2] - p.z, str(hit.get("pieza", hit.name))) if ok else (9.0, ""))
        ob.location.z -= 500.0
        g = np.array([h[0] for h in H])
        firme = np.array([h[1].startswith(("ESC_1_escuela_Int", "ESC_1_escuela_Roof", "PAR_1_parque_Int", "PAR_1_parque_Roof", "PAR_1_parque_Skirt")) for h in H])
        con = (g < TOCA) & (g > -ARRIBA + 0.002)
        tipo, hueco = None, float(g[g > -0.004].min()) if (g > -0.004).any() else 0.0
        if not con.any():
            tipo = "FLOTA"
        elif (firme & (g < -0.012)).sum() > 0.10 * len(g):
            tipo, hueco = "HUNDE", float(g[firme].min())
        elif not dentro(c, P[con]):
            tipo = "SE CAE"
        if tipo:
            R.append(dict(tipo=tipo, pieza=str(ob["pieza"]), c=[round(float(v), 2) for v in c], z=round(zm, 3), mm=round(hueco * 1000), con=int(con.sum()), de=len(P),
                          sobre=sorted({h[1] for h, k in zip(H, con) if k})[:3]))
    R.sort(key=lambda r: (r["tipo"], r["pieza"]))
    print(f"piezas {n}  avisos {len(R)}  {time.time() - t0:.0f} s")
    for r in R:
        print(f"{r['tipo']:7s} {r['pieza'][:58]:58s} centro {r['c']} z {r['z']} hueco {r['mm']} mm con {r['con']}/{r['de']} sobre {r['sobre']}")
    if len(sys.argv) > 2:
        json.dump(R, open(sys.argv[2], "w"), indent=1, ensure_ascii=False)


main()
