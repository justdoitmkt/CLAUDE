"""Grafiti de PAR_1: SOLO piezas de la biblioteca existente (R-GRAF, orden del 2026-11-13), con el mismo atlas de la escuela (G_ESC_1_atlas).

Los muros planos usan el colocador de esc_graffiti sin cambiarlo; aquí se agregan las superficies curvas: el fondo de la concha, el frente del
escenario y el muro de las gradas, con la pieza proyectada sobre la curva."""
import json
import math
import os

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import esc_graffiti as EG
import par_builder as P
from esc_graffiti import E_, N_, PINTABLE, S_, W_

V = Vector
AJ, AM = P.WINGS["jefe"], P.WINGS["municion"]
PIEZAS = [
    # edificio: portal, cabeceras y espalda
    ("t2", 11.0, 24.05, 1.60, E_, 0.8, -3), ("sparky", 11.0, 38.95, 1.60, E_, 1.0, 3), ("roll", 11.0, 43.3, 1.45, E_, 0.8, 0), ("t6", 11.0, 28.2, 0.70, E_, 1.0, 4), ("g3", 11.0, 19.0, 1.75, E_, 0.40, 0),
    ("statik", 6.9, 44.0, 1.55, N_, 2.3, 0), ("t4", 9.6, 44.0, 0.75, N_, 1.0, -3), ("vidaloca", 7.0, 14.0, 2.10, S_, 1.5, 0), ("t1", 5.1, 14.0, 0.62, S_, 1.1, 3), ("topo", 9.0, 14.0, 0.62, S_, 1.1, -3),
    ("kaos", 3.0, 36.4, 1.15, W_, 3.0, 0), ("zoro", 3.0, 41.3, 1.10, W_, 2.6, 0), ("t3", 3.0, 26.6, 1.7, W_, 1.0, 3), ("familia", 3.0, 24.3, 1.6, W_, 1.2, 0), ("t5", 3.0, 16.0, 0.60, W_, 1.1, -2),
    # cuartos de la concha
    ("nova", AJ[0], 55.0, 1.75, W_, 1.5, 0), ("t6", AJ[0], 57.9, 1.45, W_, 1.1, 3), ("respeto", 23.4, AJ[3], 1.75, N_, 2.2, 0), ("t2", 24.6, AJ[2], 1.55, S_, 1.2, -3),
    ("miedo", 42.5, AM[3], 1.75, N_, 2.3, 0), ("safos", AM[1], 57.6, 1.80, E_, 1.6, 0), ("chispa", 44.1, AM[2], 1.45, S_, 0.8, 4), ("t4", 41.0, AM[2], 1.0, S_, 1.1, 0),
    # quiosco
    ("rexo", P.QX + 4.16, P.QY, 0.62, E_, 0.9, 0), ("t1", P.QX - 4.16, P.QY, 0.62, W_, 1.0, -3),
    # cuartos por dentro
    ("isla", 6.0, 14.15, 2.2, N_, 1.5, 0), ("t3", 7.0, 18.93, 2.3, S_, 1.4, 3), ("statik", 3.15, 24.0, 2.3, E_, 1.3, 0), ("porvida", 5.4, 28.93, 2.2, S_, 1.7, 0), ("calavera", 5.2, 19.07, 2.2, N_, 1.0, 0), ("t5", 8.0, 28.93, 2.2, S_, 1.2, -4),
    ("t2", 6.4, 33.93, 2.3, S_, 1.3, 3), ("nene", 5.0, 34.07, 2.3, N_, 1.2, -3), ("t6", 8.4, 39.07, 2.3, N_, 1.3, 2), ("ojo", 3.15, 41.5, 1.6, E_, 0.8, 0), ("g6", 10.85, 41.6, 1.3, W_, 0.45, 0),
    ("corazon", 23.5, AJ[3] - 0.18, 2.5, S_, 1.5, 0), ("mascaras", AJ[1] - 0.18, 57.0, 2.4, W_, 1.1, 0), ("t1", 42.5, AM[2] + 0.18, 2.4, N_, 1.3, 3), ("topo", AM[0] + 0.18, 57.4, 2.4, E_, 1.2, -3),
    # chatarra de la barda, hacia el parque
    ("statik", 46.7, 0.6, 1.2, N_, 1.9, 0, "cerca"), ("t4", 42.9, 0.6, 1.2, N_, 1.4, -3, "cerca"), ("kaos", 9.9, 0.6, 1.2, N_, 2.1, 0, "cerca"), ("nova", 69.8, 0.6, 1.2, N_, 1.7, 0, "cerca"),
    ("t2", 13.4, 61.4, 1.2, S_, 1.5, 3, "cerca"), ("zoro", 54.8, 61.4, 1.0, S_, 2.0, 0, "cerca"), ("t5", 24.7, 61.4, 1.2, S_, 1.4, 3, "cerca"),
    ("t6", 0.6, 13.7, 1.2, E_, 1.5, -3, "cerca"), ("vidaloca", 0.6, 52.1, 1.2, E_, 1.8, 0, "cerca"), ("t3", 0.6, 36.8, 1.1, E_, 1.4, 3, "cerca"),
]
# (pieza, modo, ángulo °, altura o elevación, ancho m, giro °): "esfera" = fondo de la concha; "frente" = escenario; "gradas" = muro de atrás del graderío
CURVAS = [("statik", "esfera", 108.0, 28.0, 4.4, 0), ("calavera", "esfera", 146.0, 23.0, 1.3, 0), ("familia", "esfera", 66.0, 30.0, 2.1, 0), ("t3", "esfera", 160.0, 40.0, 1.3, 4), ("t1", "esfera", 74.0, 13.0, 1.2, -3),
          ("respeto", "frente", 264.0, 0.60, 2.1, 0), ("t5", "frente", 280.0, 0.55, 1.2, -3),
          ("kaos", "gradas", 253.0, 1.35, 3.6, 0), ("miedo", "gradas", 291.0, 1.35, 2.8, 0), ("t6", "gradas", 262.0, 1.0, 1.4, 4), ("sparky", "gradas", 279.5, 1.5, 1.2, -3), ("nova", "gradas", 302.0, 1.5, 2.6, 0), ("t2", "gradas", 241.0, 1.3, 1.5, 2)]


def curvas(cx, mbs, log=print):
    """Calcas sobre superficies curvas. Devuelve [(cara: 4 puntos, 4 uv)]."""
    at = json.load(open(os.path.join(EG.OUT, "G_ESC_1_atlas.json")))
    T = []
    for g in ("Shell", "Interior"):
        b = mbs[g].bm
        b.faces.ensure_lookup_table()
        T.append((BVHTree.FromBMesh(b), b, mbs[g].mats))

    def cast(o, d, L):
        best = None
        for (t, b, mats) in T:
            h = t.ray_cast(o, d, L)
            if h[0] is not None and (best is None or h[3] < best[3]):
                best = (h[0], h[1], mats[b.faces[h[2]].material_index], h[3])
        return best
    RF = (49 + 2.25) / 3.0
    out, bien = [], 0
    for (k, modo, a0, z0, w, rot) in CURVAS:
        rx, ry, rw, rh = at["rects"][k]
        h = w * rh / rw
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        cell = 0.035
        nu, nv = max(8, int(w / cell)), max(6, int(h / cell))
        C, cub = {}, 0
        for i in range(nu + 1):
            for j in range(nv + 1):
                x, y = (i / nu - 0.5) * w, (j / nv - 0.5) * h
                x, y = x * cr - y * sr, x * sr + y * cr
                if modo == "esfera":                          # se ve desde adentro: la derecha de quien mira va hacia ángulos menores
                    e = math.radians(z0) + y / P.SR
                    a = math.radians(a0) - x / (P.SR * math.cos(math.radians(z0)))
                    d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
                    r = cast(V((P.SX, P.SY, P.SZ)) + d * (P.SR - 0.5), d, 0.75)
                    if r and abs((r[0] - V((P.SX, P.SY, P.SZ))).length - P.SR) > 0.05:
                        r = None
                else:                                         # se ve desde afuera, mirando al eje
                    c, R = ((P.SX, 50.0 + RF), RF) if modo == "frente" else (P.GC, P.GR0 + P.GDR * P.GN)
                    a = math.radians(a0) + x / R
                    d = V((-math.cos(a), -math.sin(a), 0))
                    r = cast(V((c[0], c[1], z0 + y)) - d * (R + 0.9), d, 1.6)
                if r and r[2] in PINTABLE:
                    C[i, j] = r[0] - d * 0.0018
                    cub += 1
        cub /= (nu + 1) * (nv + 1)
        if cub < 0.80:
            log(f"  ! CURVA {k} {modo} {a0}: cubre {cub:.2f}")
            continue
        bien += 1
        for i in range(nu):
            for j in range(nv):
                ks = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                if any(e not in C for e in ks) or max((C[ks[q]] - C[ks[q - 1]]).length for q in range(4)) > cell * 1.9:
                    continue
                out.append(([C[e] for e in ks], [((rx + e[0] / nu * rw) / at["size"], 1 - (ry + (1 - e[1] / nv) * rh) / at["size"]) for e in ks]))
    log(f"  grafiti en curvas: {bien} de {len(CURVAS)} piezas, {len(out)} caras")
    return out


def decals(cx, mbs, log=print, name="PAR_1_parque_Graffiti"):
    import bmesh
    viejas = EG.PIEZAS
    EG.PIEZAS = PIEZAS
    try:
        ob, used = EG.decals(cx, mbs, log, name)
    finally:
        EG.PIEZAS = viejas
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uvl = bm.loops.layers.uv.active
    vs = {}
    for (Q, U) in curvas(cx, mbs, log):
        f = bm.faces.new([vs.setdefault(tuple(round(c, 5) for c in q) + tuple(round(c, 6) for c in u), None) or bm.verts.new(q) for q, u in zip(Q, U)])
        for lp, u in zip(f.loops, U):
            lp[uvl].uv = u
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts], dist=0.00005)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = True
    bm.normal_update()
    bm.to_mesh(ob.data)
    bm.free()
    return ob
