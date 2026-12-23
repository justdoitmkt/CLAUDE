"""esc_builder.py — ESC_1_escuela: escuela pública abandonada y tomada por una banda de saqueadores.

Planta aprobada por el usuario (refs_higgsfield/ESC_1_escuela/ESC_1_planta_propuesta.png), en metros:
  - módulo de 3,24 x 8,00 m (criterios de la SEP), pasillos y galerías de 2,50 m; frente de 14 módulos (45,36 m), dos alas de 8.
  - patio de 24,36 x 25,92 m con dos escaleras; gimnasio de 29,16 x 18,00 m al fondo, hastial hacia el patio.
Coordenadas de trabajo ("planta"): x 0..W, y 0 = paño de la fachada principal, z 0 = terreno. Al terminar todo se centra (ORG).
Estructura: marcos de concreto aparente cada 3,24 m, muros de tabique aplanado entre columnas, losas de 14 cm.
"""
import math
import os

import numpy as np
from mathutils import Matrix, Vector

from kit import escuela as es
from kit.common import MB, get_collection, rng
from kit.escuela import _Rx, _Ry, _Rz, _T, bx

B, F, G = 3.24, 8.00, 2.50
W, L = 14 * B, 8 * B
YA, YP = F + G, F + G + L                       # patio: y YA..YP, x YA..W-YA
YG = YP + G                                     # paño posterior de la escuela = hastial del gimnasio
GX0, GX1 = (W - 9 * B) / 2, (W + 9 * B) / 2
GD = 18.0
YE = YG + GD
Z1, H, ZY = 0.45, 3.60, 0.30                    # piso terminado, entrepiso, patio
Z2, ZR = Z1 + H, Z1 + 2 * H
SL, BM = 0.14, 0.50                             # losa y peralte de trabe (losa incluida)
TW = 0.15                                       # muros de tabique de 12 cm aplanados por las dos caras
CC = YA - 0.17                                  # eje de las columnas del patio (primera crujía)
YJ = [CC] + [YA + j * B for j in range(1, 8)] + [YP + 0.17]
XI = [i * B for i in range(15)]
XC = [CC] + [XI[i] for i in range(4, 11)] + [W - CC]     # columnas del lado del patio en las galerías frontal y posterior
EAVE, SLOPE = 6.60, 0.24                        # gimnasio: alero (acero) y pendiente
ORG = Vector((W / 2, 28.5, 0.0))
FZ = {1: Z1, 2: Z2}

ROOMS = {   # nombre: (nivel, ala 'f'|'w'|'e', primer módulo, último módulo + 1)
    "enfermeria": (1, "f", 0, 3), "guardia": (1, "f", 3, 5), "vestibulo": (1, "f", 5, 9), "herramienta": (1, "f", 9, 11), "colapsada": (1, "f", 11, 14),
    "comedor": (1, "w", 0, 5), "cocina": (1, "w", 5, 8), "armeria": (1, "e", 0, 3), "taller": (1, "e", 3, 6), "banos_pb": (1, "e", 6, 8),
    "dormitorio_1": (2, "f", 0, 5), "mando": (2, "f", 5, 8), "dormitorio_2": (2, "f", 8, 11), "nido": (2, "f", 11, 14),
    "dormitorio_3": (2, "w", 0, 3), "dormitorio_4": (2, "w", 3, 6), "banos_pa": (2, "w", 6, 8),
    "aula": (2, "e", 0, 3), "municiones": (2, "e", 3, 6), "celda": (2, "e", 6, 8),
}
TILED = ("banos_pb", "banos_pa", "cocina")

# vanos por módulo. Exterior: W ventanal, H ventila alta, - ciego, P puerta de servicio, X derrumbado, S sin muro
EXT_F = {1: "-WWWW-OO-WWWW-", 2: "-WWWWWWWWWWWXX"}
EXT_W = {1: "WWP" + "WWWWWWHW" + "w", 2: "WWw" + "WWWWWWHH" + "w"}
EXT_E = {1: "XWP" + "WWWWWWHH" + "w", 2: "XXw" + "WWWWWWHH" + "w"}
# hacia el pasillo: D puerta con montante y ventila, V ventilas corridas, O paso abierto, - ciego
COR_F = {1: "DVV" + "VD" + "-OO-" + "DV" + "DVV", 2: "DVVVD" + "DVV" + "VVD" + "DVV"}
COR_W = {1: "DVVVD" + "VVD", 2: "DVV" + "VVD" + "D-"}
COR_E = {1: "DVV" + "VVD" + "D-", 2: "DVV" + "VVD" + "D-"}

DOORS, OPS_EXT, LIGHTS, PROXIES = [], [], [], []


BARE = []                                    # desconchones de fachada (para los cascotes al pie)


def cfg_esc(bid="ESC_1_escuela"):
    x0, x1, y0, y1 = -W / 2, W / 2, -ORG.y, YG - ORG.y
    gx0, gx1, ge = GX0 - ORG.x, GX1 - ORG.x, YE - ORG.y
    c0, c1 = YA - ORG.x, W - YA - ORG.x
    return dict(id=bid, seed=109, xs=[x0, x1], ys=[y0, ge], h=[Z2], band_top=3.6,
                graffiti_bounds=(x0 - 0.5, x1 + 0.5, y0 - 0.5, ge + 0.5), graffiti_px_per_m=110.0,
                exterior_footprint=[(x0, x1, y0, YA - ORG.y), (x0, c0, y0, y1), (c1, x1, y0, y1), (x0, x1, YP - ORG.y, y1), (gx0, gx1, y1, ge)],
                lookdev=dict(base_z=0.0, graffiti_mats=("plaster", "concrete"), paint_tint=(0.92, 0.86, 0.70), wear=0.75,
                             band=(1.45, (0.30, 0.075, 0.045)), paint_sat=1.0))


# ------------------------------------------------------------------------------------------------------------- derrumbe
def _nz(u, v, s=0.0):
    """Ruido suave determinista para los bordes rotos."""
    return (math.sin(u * 2.3 + s) + math.sin(v * 2.9 + 1.7 * s) + 0.6 * math.sin(u * 5.9 - v * 4.3 + s) + 0.35 * math.sin(u * 13.1 + v * 11.7)) / 2.95


def hole_slab(x, y):
    """Hueco de la losa del piso alto en la esquina derrumbada."""
    return math.hypot((x - (W - 1.2)) / 3.7, (y - 2.6) / 3.3) < 1.0 + 0.13 * _nz(x, y, 0.4)


def hole_roof(x, y):
    return math.hypot((x - (W + 0.2)) / 4.9, (y + 0.1) / 4.4) < 1.0 + 0.12 * _nz(x, y, 2.1)


def front_gone(x, z):
    """Fachada principal del piso alto: queda un murete que baja hacia la esquina."""
    t = (x - 11.95 * B) / (W - 0.35 - 11.95 * B)
    if t < 0:
        return False
    line = Z2 + 1.05 - 0.75 * t + 0.28 * _nz(x * 2.1, z, 3.0)
    left = 11.98 * B + 0.30 + 0.35 * _nz(z * 2.0, x, 1.2) + max(0.0, (Z2 + 3.1 - z)) * 0.10
    return z > line and x > left


def east_gone_2(y, z):
    line = Z2 + 0.45 + 0.42 * max(0.0, y - 3.2) + 0.30 * _nz(y * 2.0, z, 5.0)
    return z > line and y < 6.35 + 0.35 * _nz(z * 2.2, y, 0.9) - 0.12 * (Z2 + 3.1 - z)


def east_gone_1(y, z):
    c = (y - 2.05) / (1.18 + 0.12 * (z - Z1))
    return abs(c) < 1.0 + 0.16 * _nz(y * 1.6, z * 1.8, 7.0) and z > 0.35 + 0.22 * _nz(y * 3.0, z, 8.0)


# ------------------------------------------------------------------------------------------------------------- estructura
def slabs(inter, roof):
    yard = (YA, W - YA, YA, YP)
    es.slab(inter, TW, W - TW, TW, YG, Z1, Z1, top="terrazzo", bottom="concrete", edge="concrete", holes=[yard])
    es.slab(inter, YA, W - YA, YA, YP, ZY, ZY, top="slab_worn", bottom="concrete", edge="concrete")
    fx = [x for x in np.arange(12 * B - 0.3, W - 0.3, 0.08)]
    fy = [y for y in np.arange(0.3, 6.4, 0.08)]
    es.slab(inter, 0.25, W - 0.25, 0.25, YG, Z2, SL, top="terrazzo", bottom="wall_cream", edge="concrete", holes=[yard], cut=hole_slab, cut_xs=fx,
            cut_ys=fy, seed=5, jitter=0.028)
    e = 0.35
    hatch = (*HATCH,)
    es.slab(roof, -e, W + e, -e, YG, ZR, SL, top="slab_worn", bottom="wall_cream", edge="concrete", holes=[(YA - 0.26, W - YA + 0.26, YA - 0.30 + 0.60, YP - 0.30), hatch],
            cut=lambda x, y: hole_roof(x, y), cut_xs=[x for x in np.arange(12 * B, W + e, 0.08)], cut_ys=[y for y in np.arange(-e, 5.2, 0.08)],
            seed=6, jitter=0.028)


HATCH = (7.5 * B - 0.45, 7.5 * B + 0.45, F + 0.80, F + 1.70)  # registro de azotea en el pasillo alto, entre dos trabes


# columnas con el recubrimiento reventado por la corrosión: (esquina (±x, ±y), arranque, largo, profundidad)
SPALL_F = {2: [((1, -1), 0.35, 1.05, 0.085)], 4: [((-1, -1), 4.10, 0.80, 0.070)], 9: [((-1, -1), 0.15, 0.75, 0.080), ((1, -1), 2.05, 0.90, 0.070)],
           11: [((1, -1), 0.55, 1.35, 0.095)], 12: [((1, -1), 4.35, 1.60, 0.100), ((-1, -1), 0.20, 0.70, 0.070)]}
SPALL_S = {("e", 4.0): [((1, -1), 2.60, 1.70, 0.100)], ("e", 13.74): [((1, 1), 0.25, 1.10, 0.080)], ("e", 26.70): [((1, -1), 3.95, 0.90, 0.075)],
           ("w", 10.33): [((-1, 1), 0.20, 1.25, 0.085)], ("w", 20.22): [((-1, -1), 0.50, 0.85, 0.075)], ("w", 29.94): [((-1, 1), 4.20, 1.00, 0.080)]}


def _spalled(mb, cx, cy, w, d, sp):
    import bmesh
    from kit import damage as dm
    t = MB()
    dm.spalled_box(t, (cx - w / 2, cy - d / 2, 0.0), (cx + w / 2, cy + d / 2, ZR - SL),
                   [dict(axis="z", sides=q[0], start=q[1], length=q[2], depth=q[3], seed=int(cx * 7 + cy * 11 + k)) for k, q in enumerate(sp)], mat="concrete", bevel=0.018)
    bmesh.ops.bisect_plane(t.bm, geom=t.bm.verts[:] + t.bm.edges[:] + t.bm.faces[:], plane_co=(0, 0, 1.45), plane_no=(0, 0, 1), dist=1e-5)
    k = t.mi("wall_brick")
    for f in t.bm.faces:                                      # guardapolvo pintado: solo las caras sanas, no lo reventado
        c = f.calc_center_median()
        if c.z < 1.45 and min(abs(abs(c.x - cx) - w / 2), abs(abs(c.y - cy) - d / 2)) < 0.006 and abs(f.normal.z) < 0.1:
            f.material_index = k
    mb.join(t)
    t.bm.free()


def columns(shell, inter):
    """Columnas de 30 x 40 en fachada (salientes 5 cm) y de 30 x 30 en pasillos y patio, pintadas a dos tonos."""
    st_in = [(Z1 + 1.2, "wall_teal"), (Z2 - SL, "wall_cream"), (Z2 + 1.2, "wall_teal"), (ZR - SL, "wall_cream")]
    st_gal = [(Z1 + 1.2, "wall_brick"), (Z2 - SL, "wall_cream"), (Z2 + 1.2, "wall_brick"), (ZR - SL, "wall_cream")]
    ext = [(1.45, "wall_brick"), (ZR - SL, "concrete")]
    for i, x in enumerate(XI):                                # fachada principal (la 13 llega solo al primer piso)
        if i in (0, 14):
            continue
        top = [(1.45, "wall_brick"), (Z2 + 0.9, "concrete")] if i == 13 else ext
        if i in SPALL_F:
            _spalled(shell, x, 0.15, 0.30, 0.40, SPALL_F[i])
        else:
            es.pillar(shell, x, 0.15, 0.30, 0.40, 0.0, top)
    for (cx, cy) in ((0.15, 0.15), (W - 0.15, 0.15), (0.15, YG - 0.15), (W - 0.15, YG - 0.15)):
        es.pillar(shell, cx, cy, 0.40, 0.40, 0.0, [(1.45, "wall_brick"), (Z2 + 2.05, "concrete")] if (cx > 1 and cy < 1) else ext)
    for y in [4.0, F] + YJ:
        for x in (0.15, W - 0.15):
            k = ("w" if x < 1 else "e", round(y, 2))
            sp = next((v for (sd, yy), v in SPALL_S.items() if sd == k[0] and abs(yy - y) < 0.05), None)
            if sp:
                _spalled(shell, x, y, 0.40, 0.30, sp)
            else:
                es.pillar(shell, x, y, 0.40, 0.30, 0.0, ext)
    for x in (XI[1], XI[2], XI[12], XI[13]):
        es.pillar(shell, x, YG - 0.15, 0.30, 0.40, 0.0, ext)
    for i in range(1, 14):                                    # línea salón-pasillo
        es.pillar(inter, XI[i], F, 0.30, 0.30, 0.0, st_gal)
    for y in YJ:
        for x in (F, W - F):
            es.pillar(inter, x, y, 0.30, 0.30, 0.0, st_gal)
    for x in XC:                                              # patio: frente y fondo
        for y in (CC, YP + 0.17):
            es.pillar(inter, x, y, 0.30, 0.30, 0.0, st_gal)
    for y in YJ[1:-1]:                                        # patio: costados
        for x in (CC, W - CC):
            es.pillar(inter, x, y, 0.30, 0.30, 0.0, st_gal)


def _beam(mb, a, b, zt, w=0.25, h=BM - SL, mat="wall_cream", r=0.012):
    """Trabe recta entre dos puntos (x, y) alineados a un eje; zt = cara superior (fondo de losa)."""
    (x0, y0), (x1, y1) = a, b
    if abs(x1 - x0) > abs(y1 - y0):
        x0, x1 = min(x0, x1), max(x0, x1)
        bx(mb, (x0, y0 - w / 2, zt - h), (x1, y0 + w / 2, zt), mat, r=r, seg=2)
    else:
        y0, y1 = min(y0, y1), max(y0, y1)
        bx(mb, (x0 - w / 2, y0, zt - h), (x0 + w / 2, y1, zt), mat, r=r, seg=2)


def beams(shell, inter):
    for lv in (1, 2):
        zt = FZ[lv] + H - SL
        # frente: transversales sobre cada eje (la 13 del piso alto se partió con la losa)
        for i in range(1, 14):
            y0 = 0.35
            if lv == 2 and i in (13,):
                y0 = 4.35
            elif lv == 1 and i == 13:
                y0 = 5.55
            _beam(inter, (XI[i], y0), (XI[i], F - 0.15), zt)
        for x0, x1 in zip(XI[:-1], XI[1:]):                   # longitudinal del pasillo
            _beam(inter, (x0 + (0.35 if x0 == 0 else 0.15), F), (x1 - (0.35 if x1 == W else 0.15), F), zt)
        for sx in (0, 1):
            m = (lambda x: W - x) if sx else (lambda x: x)
            for j, y in enumerate(YJ):
                _beam(inter, (m(0.35), y), (m(F - 0.15), y), zt)
                _beam(inter, (m(F + 0.15), y), (m(CC - 0.15), y), zt)
            ys = [F] + YJ
            for a, b in zip(ys[:-1], ys[1:]):
                _beam(inter, (m(F), a + 0.15), (m(F), b - 0.15), zt)
            for a, b in zip(YJ[:-1], YJ[1:]):
                _beam(inter, (m(CC), a + 0.15), (m(CC), b - 0.15), zt)
            for i in (1, 2):                                  # pasillo frontal junto a las alas
                _beam(inter, (m(XI[i]), F + 0.15), (m(XI[i]), YJ[0] - 0.125), zt)
                _beam(inter, (m(XI[i]), YJ[-1] + 0.125), (m(XI[i]), YG - 0.35), zt)
        for x in XC:
            if XI[4] - 0.1 < x < XI[10] + 0.1:
                _beam(inter, (x, F + 0.15), (x, CC - 0.15), zt)
            _beam(inter, (x, YP + 0.32), (x, YG - 0.25), zt)
        for a, b in zip(XC[:-1], XC[1:]):
            _beam(inter, (a + 0.15, CC), (b - 0.15, CC), zt)
            _beam(inter, (a + 0.15, YP + 0.17), (b - 0.15, YP + 0.17), zt)
        # perimetral aparente: 3 cm saliente del paño
        z0, z1 = FZ[lv] + H - BM, FZ[lv] + H - (0.0 if lv == 1 else SL)

        def band(x0, x1, y0, y1):
            bx(shell, (x0, y0, z0), (x1, y1, z1), "concrete", r=0.012, seg=2)
        for i in range(14):
            if lv == 2 and i >= 12:
                continue
            band(XI[i] + (0.35 if i == 0 else 0.15), XI[i + 1] - (0.35 if i == 13 else 0.15), -0.03, 0.25)
        ys = [0.0, 4.0, F] + YJ + [YG]
        for k, (a, b) in enumerate(zip(ys[:-1], ys[1:])):
            a0, b0 = a + (0.35 if a == 0 else 0.15), b - (0.35 if b == YG else 0.15)
            band(-0.03, 0.25, a0, b0)
            if not (lv == 2 and k == 0):
                band(W - 0.25, W + 0.03, a0, b0)
        for a, b in ((XI[0], XI[1]), (XI[1], XI[2]), (XI[12], XI[13]), (XI[13], XI[14])):
            band(a + (0.35 if a == 0 else 0.15), b - (0.35 if b == W else 0.15), YG - 0.25, YG + 0.03)
        band(XI[2] + 0.15, GX0 - 0.02, YG - 0.25, YG + 0.03)
        band(GX1 + 0.02, XI[12] - 0.15, YG - 0.25, YG + 0.03)
        _beam(inter, (GX0 - 0.02, YG - 0.125), (GX1 + 0.02, YG - 0.125), zt)
        if lv == 2:                                           # trabe de liga: cierra entre el muro del gimnasio (alero más bajo) y la losa
            bx(inter, (GX0 - 0.02, YG - 0.24, ZR - BM - 0.62), (GX1 + 0.02, YG, ZR - BM + 0.01), "wall_cream", r=0.012, seg=2)


# ------------------------------------------------------------------------------------------------------------- muros
def _room_fin(lv, wing, k):
    for nm, (l_, w_, a, b) in ROOMS.items():
        if l_ == lv and w_ == wing and a <= k < b:
            return "tile" if nm in TILED else "room"
    return "gal"


def _win_ops(code, L_, dz):
    """Vanos de un tramo exterior de largo L_: [(u0, u1, v0, v1)] y tipo de pieza."""
    if code == "W":
        w = min(2.50, L_ - 0.44)
        return [((L_ - w) / 2, (L_ + w) / 2, dz + 0.95, dz + 2.50)]
    if code == "w":
        w = min(1.20, L_ - 0.44)
        return [((L_ - w) / 2, (L_ + w) / 2, dz + 0.95, dz + 2.50)]
    if code == "H":
        return [(0.45, 1.35, dz + 1.80, dz + 2.50), (L_ - 1.35, L_ - 0.45, dz + 1.80, dz + 2.50)]
    if code == "P":
        return [((L_ - 1.10) / 2, (L_ + 1.10) / 2, dz, dz + 2.45)]
    if code == "O":
        return [(0.0, L_, dz, dz + 2.80)]
    return []


def ext_bay(shell, lv, a, b, code, inner, cut=None, bare=None):
    """Muro exterior entre las caras de dos columnas: a -> b con el exterior a la derecha."""
    z0 = 0.0 if lv == 1 else Z2
    dz = FZ[lv] - z0
    hh = FZ[lv] + H - BM - z0
    L_ = (Vector(b) - Vector(a)).length
    ops = _win_ops(code, L_, dz)
    kw = {}
    if cut is not None:
        g = lambda u, v: cut(u, v + z0)
        def br(u, v):                                         # el aplanado se cae en manchones de ancho irregular junto a la grieta
            k = 0.30 + 0.85 * max(0.0, 0.5 + 0.9 * _nz(u * 1.9 + a[0], v * 2.3 + a[1], 2.2))
            return any(g(u + du * k, v + dv * k) for du, dv in ((0, 0), (0.22, 0), (-0.22, 0), (0, 0.20), (0.15, 0.15), (-0.15, 0.15), (0, -0.12)))
        kw = dict(cut=br, cut_us=np.arange(0.06, L_, 0.06), cut_vs=np.arange(0.06, hh, 0.06), jitter=0.020, frac_mat="mortar", seed=int(a[0] * 7 + a[1] * 13 + lv))
    elif bare is not None:                                    # desconchón: se cayó el aplanado y queda el tabique a la vista
        bb = lambda u, v: bare(u, v) and all(u < o[0] - 0.13 or u > o[1] + 0.13 or v < o[2] - 0.13 or v > o[3] + 0.13 for o in ops)
        U, V = np.arange(0.12, L_ - 0.05, 0.06), np.arange(0.06, hh - 0.08, 0.06)
        hit = [(u, v) for u in U for v in V if bb(u, v)]
        if hit:
            (ua, ub), (va, vb) = [(min(h[i] for h in hit) - 0.13, max(h[i] for h in hit) + 0.13) for i in (0, 1)]
            kw = dict(cut=bb, cut_us=[u for u in U if ua < u < ub], cut_vs=[v for v in V if va < v < vb], jitter=0.018, frac_mat="mortar", skin=True, seed=int(a[0] * 7 + a[1] * 13 + lv))
        else:
            bare = None
    M = es.wall(shell, a, b, z0, hh, TW, ops, right="ext" if lv == 1 else "cream", left=es.fin(inner, dz), edge="wall_cream", axis=0.0, **kw)
    if bare is not None and cut is None:
        BARE.append(dict(M=M, lv=lv, u0=ua, u1=ub, v0=va))
        es.brick_face(shell, M, L_, hh, bb, seed=int(a[0] * 3 + a[1] * 5 + lv))
    if cut is not None:
        es.brick_edge(shell, M, L_, hh, TW, g, kw["cut"], seed=int(a[0] * 3 + a[1] * 5 + lv))
    for o in ops:
        OPS_EXT.append(dict(M=M, op=o, code=code, lv=lv, a=a, b=b))
    return M


def _bare(n, L_, lv):
    """Manchón de aplanado caído del módulo n: humedad al pie, grieta bajo el repisón o golpe suelto; None si el paño está sano."""
    r = rng(9000 + n)
    if r.random() > (0.86 if lv == 1 else 0.58):
        return None
    B_ = []
    if lv == 1 and r.random() < 0.75:                         # al pie, por salitre
        B_.append((r.uniform(0.2, L_ - 0.2), r.uniform(0.0, 0.25), r.uniform(0.55, 1.35), r.uniform(0.45, 0.95)))
    if r.random() < 0.7 or not B_:
        B_.append((r.uniform(0.2, L_ - 0.2), r.uniform(0.35, 1.0) if lv == 2 else r.uniform(0.7, 1.35), r.uniform(0.35, 0.95), r.uniform(0.24, 0.52)))
    if r.random() < 0.45:                                     # arriba, junto a la trabe
        B_.append((r.choice([0.25, L_ - 0.25]), 2.85 + (0.4 if lv == 1 else 0.0), r.uniform(0.25, 0.5), r.uniform(0.25, 0.55)))
    s = r.uniform(0, 50)
    return lambda u, v: any(math.hypot((u - a) / c, (v - b) / d) < 1.0 + 0.55 * _nz(u * 2.1 + s, v * 2.4, s) + 0.16 * _nz(u * 7.3, v * 8.1 + s, s) for (a, b, c, d) in B_)


def exterior(shell):
    n = [0]
    ext0 = globals()["ext_bay"]

    def ext_bay(shell, lv, a, b, code, inner, cut=None):      # numera los paños para repartir los desconchones
        n[0] += 1
        return ext0(shell, lv, a, b, code, inner, cut, None if cut is not None else _bare(n[0], (Vector(b) - Vector(a)).length, lv))
    for lv in (1, 2):
        for i, c in enumerate(EXT_F[lv]):
            x0, x1 = XI[i] + (0.35 if i == 0 else 0.15), XI[i + 1] - (0.35 if i == 13 else 0.15)
            cut = None
            if c == "X":
                cut = lambda u, z, x0=x0: front_gone(x0 + u, z)
                if i == 12:
                    c = "-"
            ext_bay(shell, lv, (x0, 0), (x1, 0), c, _room_fin(lv, "f", i), cut)
        ys = [0.0, 4.0, F] + YJ + [YG]
        for k in range(len(ys) - 1):
            y0, y1 = ys[k] + (0.35 if k == 0 else 0.15), ys[k + 1] - (0.35 if k == len(ys) - 2 else 0.15)
            wf, ef = ("gal", "gal") if k == 2 or k == 11 else (_room_fin(lv, "f", 0 if k < 2 else 0), "room")
            if 3 <= k <= 10:
                wf, ef = _room_fin(lv, "w", k - 3), _room_fin(lv, "e", k - 3)
            ext_bay(shell, lv, (0, y1), (0, y0), EXT_W[lv][k], wf)
            c, cut = EXT_E[lv][k], None
            if c == "X":
                fn = east_gone_1 if lv == 1 else east_gone_2
                cut = lambda u, z, y0=y0, fn=fn: fn(y0 + u, z)
            ext_bay(shell, lv, (W, y0), (W, y1), c, ef, cut)
        for (a, b, c) in ((XI[0] + 0.35, XI[1] - 0.15, "W"), (XI[1] + 0.15, XI[2] - 0.15, "W"), (XI[2] + 0.15, GX0 + 0.06, "-"),
                          (GX1 - 0.06, XI[12] - 0.15, "-"), (XI[12] + 0.15, XI[13] - 0.15, "W"), (XI[13] + 0.15, XI[14] - 0.35, "W")):
            ext_bay(shell, lv, (b, YG), (a, YG), c, "gal")


def cor_bay(inter, det, lv, a, b, code, left, r):
    """Muro salón-pasillo entre columnas; el pasillo queda a la derecha de a -> b y las puertas abren hacia el salón."""
    L_ = (Vector(b) - Vector(a)).length
    if code == "O":
        return None
    ops = []
    if code == "D":
        ops = [(0.22, 1.17, 0.0, 2.55), (1.50, L_ - 0.22, 1.90, 2.55)]
    elif code == "V":
        ops = [(0.22, L_ - 0.22, 1.90, 2.55)]
    M = es.wall(inter, a, b, FZ[lv], H - BM, TW, ops, right="gal", left=left, axis=0.5)
    for (u0, u1, v0, v1) in ops:
        if v0 == 0.0:
            DOORS.append(dict(M=M @ _T(u0, 0, 0), w=u1 - u0, lv=lv, a=a, b=b))
        else:
            wd = u1 - u0
            det.join(es.steel_window(wd, v1 - v0, max(3, int(round(wd / 0.42))), 2, seed=int(r.integers(1e6)), broken=0.45, sheet=0.10,
                                     vent=False, grille=False, sill=False, mat="metal_paint"), M @ _T(u0, 0, v0))
    return M


def corridors(inter, det, r):
    for lv in (1, 2):
        for i, c in enumerate(COR_F[lv]):
            x0, x1 = XI[i] + (0.35 if i == 0 else 0.15), XI[i + 1] - (0.35 if i == 13 else 0.15)
            cor_bay(inter, det, lv, (x1, F), (x0, F), c, _room_fin(lv, "f", i), r)
        for j in range(8):
            y0, y1 = YJ[j] + 0.15, YJ[j + 1] - 0.15
            cor_bay(inter, det, lv, (F, y0), (F, y1), COR_W[lv][j], _room_fin(lv, "w", j), r)
            cor_bay(inter, det, lv, (W - F, y1), (W - F, y0), COR_E[lv][j], _room_fin(lv, "e", j), r)
        # cabeceras de las alas (hacia el pasillo frontal y la galería posterior)
        for (p, q, w, k) in (((XI[2] - 0.0 + 1.37, YJ[0]), (0.35, YJ[0]), "w", 0), ((W - 0.35, YJ[0]), (W - F + 0.15, YJ[0]), "e", 0)):
            es.wall(inter, q, p, FZ[lv], H - BM, TW, right="gal", left=_room_fin(lv, w, k), axis=0.5)
        for (p, q, w) in (((F - 0.15, YJ[-1]), (0.35, YJ[-1]), "w"), ((W - 0.35, YJ[-1]), (W - F + 0.15, YJ[-1]), "e")):
            es.wall(inter, p, q, FZ[lv], H - BM, TW, right="gal", left=_room_fin(lv, w, 7), axis=0.5)
    # planta baja: el pasillo de casilleros va cerrado hacia el patio, con ventilas altas y dos pasos al centro
    for k, (a, b) in enumerate(zip(XC[:-1], XC[1:])):
        if k in (3, 4):
            continue
        cor_bay(inter, det, 1, (b - 0.15, CC), (a + 0.15, CC), "V", "gal", r)


def partitions(inter):
    """Divisiones entre salones: del piso al lecho bajo de la trabe."""
    for nm, (lv, wing, a, b) in ROOMS.items():
        n = 14 if wing == "f" else 8
        if b >= n:
            continue
        lf, rf = _room_fin(lv, wing, b - 1), _room_fin(lv, wing, b)
        z, hh = FZ[lv], H - BM
        if wing == "f":
            ops = []
            es.wall(inter, (XI[b], 0.35), (XI[b], F - 0.15), z, hh, TW, ops, right=rf, left=lf, axis=0.5)
        else:
            m = (lambda x: W - x) if wing == "e" else (lambda x: x)
            p, q = (m(0.35), YJ[b]), (m(F - 0.15), YJ[b])
            ops = [(3.1, 5.3, 1.0, 2.05), (6.2, 7.15, 0.0, 2.1)] if nm == "comedor" else []
            if wing == "w":
                es.wall(inter, p, q, z, hh, TW, ops, right=lf, left=rf, axis=0.5)
            else:
                es.wall(inter, q, p, z, hh, TW, ops, right=lf, left=rf, axis=0.5)


def windows(det, r):
    """Herrería de los vanos exteriores; las puertas de servicio son de lámina. Donde hay tapia la ventila va cerrada."""
    from esc_exterior import TAP, _lado
    for o in OPS_EXT:
        u0, u1, v0, v1 = o["op"]
        M, w, h = o["M"] @ _T(u0, 0, v0), u1 - u0, v1 - v0
        sd = int(r.integers(1e6))
        if o["code"] in ("W", "w"):
            det.join(es.steel_window(w, h, 6 if w > 2 else 3, 4, seed=sd, broken=0.62 if o["lv"] == 2 else 0.8, grille=True,
                                     vent_open=None if TAP.get((o["lv"], _lado(o)[0]), {}).get(_lado(o)[1], ".") == "." else 0.0), M)
        elif o["code"] == "H":
            det.join(es.steel_window(w, h, 3, 2, seed=sd, broken=0.5, grille=True, vent=False), M)
        elif o["code"] == "P":
            det.join(es.school_door(w, 2.10, 0.35, seed=sd, angle=0.0, paint="locker_green", vision=False, state="dented"), M)


def doors(det, r):
    st = ["ok", "dented", "ok", "ok", "dented", "none"]
    for k, d in enumerate(DOORS):
        state = st[int(r.integers(len(st)))]
        ang = float(r.choice([0.0, 18.0, 55.0, 78.0, 88.0], p=[0.12, 0.2, 0.23, 0.25, 0.2]))
        ang = {0.0: 86.0, 18.0: 81.0, 55.0: 76.0}.get(ang, ang)     # todas dejan pasar a un jugador (≥ 0,65 m libres): ver tools/caminable.py
        d["state"], d["ang"] = state, ang
        det.join(es.school_door(d["w"], 2.10, 0.45, seed=int(r.integers(1e6)), angle=ang, state=state), d["M"])


# ------------------------------------------------------------------------------------------------------------- patio
STAIR_Y0 = 20.70


def stairs(det, inter):
    n1, n2, run, land, wd = 11, 11, 0.30, 1.30, 1.60
    rise = (Z2 - ZY) / (n1 + n2)
    for sx in (0, 1):
        x0 = YA + 0.02 if sx == 0 else W - YA - 0.02 - wd
        st, Lt, nose = es.solid_stair(wd, n1, n2, rise, run, land, base=ZY)
        inter.join(st, _T(x0, STAIR_Y0, 0))
        yt = STAIR_Y0 + Lt
        bx(inter, (x0, yt, Z2 - 0.20), (x0 + wd, yt + 1.60, Z2), "concrete", r=0.01)
        out = x0 + wd - 0.13 if sx == 0 else x0
        inn = x0 if sx == 0 else x0 + wd - 0.13
        for (xp, y_end) in ((out + (0.012 if sx == 0 else -0.012), Lt + 1.60), (inn + (-0.012 if sx == 0 else 0.012), Lt - 0.02)):
            es.stair_parapet(inter, _T(xp, STAIR_Y0, 0), 0.0, nose, run, y_end, Z2, ZY, 0.16)
        # remate del descanso superior y su columna
        xa, xb = x0 + (0.0 if sx == 0 else 0.13), x0 + wd - (0.13 if sx == 0 else 0.0)
        bx(inter, (xa, yt + 1.47, Z2 - 0.001), (xb, yt + 1.60, Z2 + 0.92), "wall_cream", r=0.006)
        bx(inter, (xa, yt + 1.445, Z2 + 0.9145), (xb, yt + 1.625, Z2 + 0.9695), "concrete", r=0.016, seg=3)
        es.pillar(inter, out + 0.065, yt + 1.42, 0.26, 0.26, 0.0, [(ZY + 1.2, "wall_brick"), (Z2 - 0.20, "wall_cream")])
        es.pillar(inter, out + 0.065, STAIR_Y0 + 10 * run + land * 0.5, 0.26, 0.26, 0.0, [(ZY + 0.9, "wall_brick"), (ZY + rise * 11 - 0.155, "wall_cream")])


def rails(det, r):
    """Barandal de tubo de la planta alta, entre columnas del patio; abierto en las llegadas de las escaleras."""
    yt = STAIR_Y0 + 20 * 0.30 + 1.30 + 0.02
    for sx in (0, 1):
        x = CC if sx == 0 else W - CC
        for j in range(8):
            a, b = YJ[j] + 0.15, YJ[j + 1] - 0.15
            segs = [(a, b)]
            if a < yt + 0.8 < b:
                segs = [(a, yt), (yt + 1.60, b)]
            for (s0, s1) in segs:
                if s1 - s0 > 0.25:
                    gap = (0.42, 0.60) if (sx, j) == (1, 1) else None
                    det.join(es.pipe_rail((x, s0, Z2), (x, s1, Z2), seed=int(r.integers(1e6)), gap=gap, mat="metal_paint",
                                          ends=(s0 == a, s1 == b or s1 == yt)))
    for y in (CC, YP + 0.17):
        for a, b in zip(XC[:-1], XC[1:]):
            det.join(es.pipe_rail((a + 0.15, y, Z2), (b - 0.15, y, Z2), seed=int(r.integers(1e6)), mat="metal_paint"))


def parapets(roof, shell, det):
    hp = 0.95

    def gone_f(u, v):
        return u > 11.0 * B + 0.9 - 1.1 * v + 0.35 * _nz(u * 2, v * 3, 4.0)

    def gone_e(u, v):
        return u < 5.0 + 0.9 * v + 0.35 * _nz(u * 2, v * 3, 6.0)
    hf = 1.15
    us = np.arange(10.4 * B, W, 0.12)
    es.wall(shell, (0, 0), (W, 0), ZR, hf, 0.15, right="concrete", left="concrete", edge="concrete", axis=0.0, cut=gone_f, cut_us=us,
            cut_vs=np.arange(0.1, hf, 0.12), frac_mat="brick", seed=3)
    es.wall(shell, (W, 0.15), (W, YG), ZR, hp, 0.15, right="concrete", left="concrete", edge="concrete", axis=0.0, cut=gone_e,
            cut_us=np.arange(0.12, 7.0, 0.12), cut_vs=np.arange(0.1, hp, 0.12), frac_mat="brick", seed=4)
    es.wall(shell, (0, YG), (0, 0.15), ZR, hp, 0.15, right="concrete", left="concrete", edge="concrete", axis=0.0)
    es.wall(shell, (GX0 - 0.02, YG), (0.15, YG), ZR, hp, 0.15, right="concrete", left="concrete", edge="concrete", axis=0.0)
    es.wall(shell, (W - 0.15, YG), (GX1 + 0.02, YG), ZR, hp, 0.15, right="concrete", left="concrete", edge="concrete", axis=0.0)
    es.coping(shell, (-0.045, 0.075), (10.7 * B, 0.075), ZR + hf, seed=1)
    es.coping(shell, (W - 0.075, 6.6), (W - 0.075, YG + 0.045), ZR + hp, seed=2)
    es.coping(shell, (0.075, YG + 0.045), (0.075, 0.195), ZR + hp, seed=3)
    es.coping(shell, (0.195, YG - 0.075), (GX0 - 0.02, YG - 0.075), ZR + hp, seed=4)
    es.coping(shell, (GX1 + 0.02, YG - 0.075), (W - 0.195, YG - 0.075), ZR + hp, seed=5)
    # murete del patio: 30 cm, corrido sobre el canto de la losa
    x0, x1, y0, y1 = YA - 0.30, W - YA + 0.30, YA + 0.30, YP - 0.30
    for (a, b) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        d = (Vector(b) - Vector(a)).normalized() * 0.06
        es.wall(roof, (a[0] - d.x, a[1] - d.y), (b[0] - d.x, b[1] - d.y), ZR, 0.32, 0.12, right="concrete", left="concrete", edge="concrete", axis=1.0)


# ------------------------------------------------------------------------------------------------------------- pórtico
PX0, PX1, PY = 5 * B - 0.30, 9 * B + 0.30, -3.20


def _cara_superior(mb, n0, mat):
    """Cambia de material las caras horizontales de arriba creadas desde la cara n0 (firme gastado sobre concreto colado)."""
    mb.bm.faces.ensure_lookup_table()
    new = mb.bm.faces[n0:]
    for f in new:
        f.normal_update()
    zt = max(f.calc_center_median().z for f in new)
    for f in new:
        if f.normal.z > 0.99 and abs(f.calc_center_median().z - zt) < 0.002:
            f.material_index = mb.mi(mat)


def portico(shell, inter):
    n0 = len(inter.bm.faces)
    bx(inter, (PX0, PY, 0.0), (PX1, 0.0, Z1), "concrete", r=0.015)
    _cara_superior(inter, n0, "slab_worn")
    zt = 3.74
    n0 = len(shell.bm.faces)
    bx(shell, (PX0 - 0.25, PY - 0.25, zt - 0.16), (PX1 + 0.25, -0.05, zt), "concrete", r=0.012)
    _cara_superior(shell, n0, "slab_worn")
    for z in (zt,):                                           # chaflán perimetral de la losa (retiene el agua, por eso está manchada)
        for (a, b) in (((PX0 - 0.19, PY - 0.19), (PX1 + 0.19, PY - 0.19)), ((PX0 - 0.19, PY - 0.07), (PX0 - 0.19, -0.05)), ((PX1 + 0.19, PY - 0.07), (PX1 + 0.19, -0.05))):
            _beam(shell, a, b, z + 0.08, w=0.12, h=0.085, mat="concrete")
    xs = [PX0 + 0.20, 6 * B, 7 * B, 8 * B, PX1 - 0.20]
    for x in xs:
        es.pillar(shell, x, PY + 0.20, 0.30, 0.30, 0.0, [(Z1 + 1.0, "wall_brick"), (zt - 0.17, "concrete")])
        _beam(shell, (x, PY + 0.35), (x, -0.05), zt - 0.16, h=0.30, mat="concrete")
    for a, b in zip(xs[:-1], xs[1:]):
        _beam(shell, (a + 0.15, PY + 0.20), (b - 0.15, PY + 0.20), zt - 0.16, h=0.30, mat="concrete")
    for k in range(2):                                        # dos escalones corridos al frente
        bx(inter, (6 * B - 0.35, PY - 0.32 * (2 - k), 0.0), (8 * B + 0.35, PY - 0.32 * (1 - k) + 0.002, 0.15 * (k + 1)), "concrete", r=0.014, seg=3)


# ------------------------------------------------------------------------------------------------------------- gimnasio
def gz(x):
    """Línea de acero de la cubierta del gimnasio (cara superior de los marcos)."""
    return EAVE + (W / 2 - GX0 - abs(x - W / 2)) * SLOPE


GF = [YG + 0.42 + (GD - 0.84) * k / 4 for k in range(5)]
GYM_DOORS = [(XI[k] + 0.42, XI[k + 1] - 0.42) for k in (6, 7)]     # una puerta doble en cada entre-eje: ninguna columna enfrente


def gym(shell, inter, det, roof, r):
    t = 0.20
    bx(inter, (GX0, YG, 0.0), (GX1, YE, Z1), "wood_gym", r=0.002, seg=1)
    top = EAVE - 0.02
    fin_i = [(Z1 + 1.8, "wall_teal"), (es.INF, "wall_cream")]
    gal = [(Z1 + 1.2, "wall_brick"), (Z2 - 0.02, "wall_cream"), (Z2 + 1.2, "wall_brick"), (es.INF, "wall_cream")]
    # hastial hacia el patio (lo comparten las galerías): puerta doble abajo y paso a la pasarela arriba
    a, b = GX0, GX1
    ops = [(x0 - a, x1 - a, Z1 - 0.03, Z1 + 2.70) for (x0, x1) in GYM_DOORS] + [(GYM_DOORS[0][0] - a, GYM_DOORS[0][1] - a, Z2, Z2 + 2.30)]
    Mf = es.wall(inter, (a, YG), (b, YG), 0.0, top, t, ops, right=gal, left=fin_i, axis=0.0)
    Mb = es.wall(shell, (b, YE), (a, YE), 0.0, top, t, [(3.0, 4.6, Z1 - 0.03, Z1 + 2.2)], right="ext", left=fin_i, edge="wall_cream", axis=0.0)
    ex = []
    for (p, q, side) in (((a, YE - t), (a, YG + t), "w"), ((b, YG + t), (b, YE - t), "e")):
        LL = abs(q[1] - p[1])
        o = []
        for k in range(4):
            y0, y1 = GF[k] + 0.55, GF[k + 1] - 0.55
            u0, u1 = (p[1] - y1, p[1] - y0) if side == "w" else (y0 - p[1], y1 - p[1])
            o.append((max(u0, 0.1), min(u1, LL - 0.1), 4.70, 5.95))
        M = es.wall(shell, p, q, 0.0, top, t, o, right="ext", left=fin_i, edge="wall_cream", axis=0.0)
        ex += [(M, x) for x in o]
    for (M, (u0, u1, v0, v1)) in ex:
        det.join(es.steel_window(u1 - u0, v1 - v0, 8, 3, seed=int(r.integers(1e6)), broken=0.55, sheet=0.12, vent=False, grille=False, depth=t), M @ _T(u0, 0, v0))
    M3 = Mb @ _T(3.0, 0.02, Z1)
    det.join(es.school_door(0.80, 2.20, seed=61, angle=0.0, vision=False, state="dented", depth=t - 0.02), M3)
    det.join(es.school_door(0.80, 2.20, seed=62, angle=34.0, vision=False, state="dented", depth=t - 0.02), M3 @ _T(0.80, 0, 0))
    # contrafuertes, dala de cerramiento
    for y in GF:
        for (x0, x1) in ((GX0 - 0.16, GX0), (GX1, GX1 + 0.16)):
            if y > YG + 1:
                bx(shell, (x0, y - 0.20, 0.0), (x1, y + 0.20, EAVE - 0.30), "concrete", r=0.012)
    for (x0, x1, y0, y1) in ((GX0 - 0.03, GX0 + t + 0.02, YG + 0.21, YE + 0.03), (GX1 - t - 0.02, GX1 + 0.03, YG + 0.21, YE + 0.03), (GX0 + t + 0.02, GX1 - t - 0.02, YE - t - 0.02, YE + 0.03)):
        bx(shell, (x0, y0, EAVE - 0.28), (x1, y1, EAVE), "concrete", r=0.010)
    # marcos de alma variable, largueros Z, contraventeo
    import mil_builder as mil
    cx = W / 2
    st = "metal_paint"
    for y in GF:
        for s in (-1, 1):
            xc = cx + s * (cx - GX0 - 0.42)
            zk = gz(xc) - 0.36
            mil.ibeam(inter, (xc, y, Z1 + 0.02), (xc, y, zk), 0.26, 0.60, bf=0.20, up=(1, 0, 0), mat=st)
            bx(inter, (xc - 0.20, y - 0.17, Z1), (xc + 0.20, y + 0.17, Z1 + 0.022), st, r=0.002, seg=1)
            for ax in (-0.15, 0.15):
                for ay in (-0.12, 0.12):
                    es.hexbolt(inter, (xc + ax, y + ay, Z1 + 0.022), (0, 0, 1), 0.020)
            p0 = (xc - s * 0.28, y, gz(xc - s * 0.28) - 0.36)
            p1 = (cx - s * 0.0 + s * 0.006, y, gz(cx) - 0.24)
            mil.ibeam(inter, p0, p1, 0.70, 0.42, bf=0.20, up=(0, 0, 1), mat=st)
            bx(inter, (xc - 0.30, y - 0.10, zk - 0.004), (xc + 0.30, y + 0.10, zk + 0.012), st, r=0.002, seg=1)
        bx(inter, (cx - 0.012, y - 0.11, gz(cx) - 0.52), (cx + 0.012, y + 0.11, gz(cx) - 0.02), st, r=0.002, seg=1)
        for dz in (0.08, 0.20, 0.32, 0.44):
            for dy in (-0.06, 0.06):
                es.hexbolt(inter, (cx + 0.012, y + dy, gz(cx) - dz), (1, 0, 0), 0.020)
    PUR = [0.35 + k * 1.42 for k in range(11)]                # distancia horizontal al alero
    for s in (-1, 1):
        for d in PUR:
            x = cx + s * (cx - GX0 - d)
            n = Vector((s * SLOPE, 0, 1)).normalized()
            p = Vector((x, 0, gz(x))) + n * 0.10
            mil.zsection(inter, (p.x, YG + 0.02, p.z), (p.x, YE - 0.02, p.z), d=0.20, f=0.065, up=tuple(n), side=(s, 0, 0))
    # lámina: hojas de 0,90 útiles a lo largo de la pendiente; faltan tramos y un par se levantó
    import gra_builder as gra
    off = 0.212
    n_sh = 21
    yy0, yy1 = YG - 0.10, YE + 0.35
    w = (yy1 - yy0) / n_sh
    holes = {(-1, 7): (0.30, 0.62), (-1, 8): (0.30, 0.62), (1, 12): (0.45, 0.80), (1, 13): (0.45, 0.80), (1, 14): (0.45, 0.62), (-1, 16): (0.05, 0.30)}
    for s in (-1, 1):
        xe, xr = cx + s * (cx - GX0 + 0.42), cx + s * 0.02
        nrm = Vector((s * SLOPE, 0, 1)).normalized()
        ze = lambda x: gz(x) + off / nrm.z + 0.009
        for k in range(n_sh):
            y0, y1 = yy0 + k * w, yy0 + (k + 1) * w + 0.076
            segs = [(0.0, 1.0)]
            if (s, k) in holes:
                h0, h1 = holes[(s, k)]
                segs = [(0.0, h0), (h1, 1.0)]
            mt = "roof_metal" if (k * 7 + (s > 0) * 3) % 9 in (0, 4) else "roof_metal_light"
            lift = 0.0022 * (k % 2)
            for (q0, q1) in segs:
                xa, xb = xe + (xr - xe) * q0, xe + (xr - xe) * q1
                gra.corrugated_plane(roof, (xa, y0, ze(xa) + lift), (xb, y0, ze(xb) + lift), y0, y1, mt, screw_rows=1.46)
        # canalón de lámina y fascia del alero
        sg = MB()
        prof = [(0.0, 0.0), (0.12, 0.0), (0.12, 0.11), (0.128, 0.114), (0.1225, 0.1), (0.1225, 0.0025 - 0.005), (-0.0025, -0.0025), (-0.0025, 0.13), (0.0, 0.13)]
        xw = cx + s * (cx - GX0 + 0.20)
        pts = [(xw + s * px, pz) for (px, pz) in prof]
        es.loft(sg, [[(px, yk, EAVE - 0.10 + pz) for (px, pz) in pts] for yk in (YG + 0.35, YE + 0.30)], "roof_metal")
        det.join(sg)
    cap = [(-0.26, -0.26 * SLOPE + 0.015), (-0.05, 0.012), (0.0, 0.040), (0.05, 0.012), (0.26, -0.26 * SLOPE + 0.015)]
    zr = gz(cx) + off + 0.02
    es.loft(roof, [[(cx + px, yk, zr + pz) for (px, pz) in cap] + [(cx + px, yk, zr + pz - 0.0015) for (px, pz) in reversed(cap)] for yk in (yy0 - 0.02, yy1 + 0.02)], "roof_metal_light")
    # hastiales de lámina sobre el muro, con largueros y marco de la hoja
    for (y, face) in ((YG, -1), (YE, 1)):
        nS = 32
        ws = (GX1 - GX0) / nS
        for k in range(nS):
            xa = GX0 + k * ws
            zf = lambda u, xa=xa: gz(xa + min(u, ws) if face < 0 else xa + ws - min(u, ws)) + 0.17
            if face < 0:
                Ms = _T(xa, y - 0.012, 0)
            else:
                Ms = _T(xa + ws, y + 0.012, 0) @ _Rz(180)
            if zf(ws / 2) - top > 0.12:
                es.sheet(roof, Ms, ws + 0.05, top - 0.06, zf, mat="roof_metal_light" if k % 6 else "roof_metal", seed=k + (100 if face > 0 else 0),
                         screws=[top + 0.05, top + 1.25, top + 2.45])
        for zg in (top + 0.05, top + 1.25, top + 2.45):
            hx = (cx - GX0) - max(0.0, (zg + 0.15 - EAVE) / SLOPE)
            if hx > 0.6:
                yy = y + (0.10 if face < 0 else -0.10)
                mil.zsection(inter, (cx - hx, yy, zg), (cx + hx, yy, zg), d=0.20, f=0.065, up=(0, 1, 0), side=(0, 0, 1))
    return Mf


# ------------------------------------------------------------------------------------------------------------- armado
ALIGERA = {   # piezas blandas u orgánicas muy tupidas: fracción de triángulos que se conserva (el contorno no cambia a 1 m)
    "fo.sandbag_": 0.42, "tire_stack": 0.50, "ec.patched_tent": 0.45, "ek.sofa": 0.50, "em.sleeping_bag": 0.50, "wood_pile": 0.55,
    "er.rubble": 0.60, "er.slab_panel": 0.55, "fo.camo_net": 0.70, "ut.backpack": 0.7, "ut.boots": 0.7, "mu.crate_pallet": 0.8}


def _aligera(o, key):
    import bpy
    k = next((v for q, v in ALIGERA.items() if str(key).startswith(q)), None)
    if k is None:
        return
    m = o.modifiers.new("dec", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = k, True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    old, o.data = o.data, me
    o.modifiers.clear()
    bpy.data.meshes.remove(old)


def esc_graffiti_atlas():
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texturas", "graffiti", "G_ESC_1_atlas.json")


def build_esc(bid="ESC_1_escuela", collection_root=None, dress=True, only=None, inst=False):
    cfg = cfg_esc(bid)
    cid = cfg["id"]
    for lst in (DOORS, OPS_EXT, LIGHTS, PROXIES, BARE):
        lst.clear()
    keys = ("Shell", "Details", "Interior", "Skirt", "Roof", "Damage", "Furniture", "Upper", "Camp", "Fence", "Cargo", "Wire")
    root = collection_root or get_collection(cid)
    cols = {k: get_collection(f"{cid}_{k}", root) for k in keys}
    out = {k: [] for k in keys}
    mbs = {k: MB() for k in keys}
    shell, det, inter, roof = mbs["Shell"], mbs["Details"], mbs["Interior"], mbs["Roof"]
    r = rng(cfg["seed"])
    slabs(inter, roof)
    columns(shell, inter)
    beams(shell, inter)
    exterior(shell)
    corridors(inter, det, r)
    partitions(inter)
    windows(det, r)
    doors(det, r)
    stairs(det, inter)
    rails(det, r)
    parapets(roof, shell, det)
    portico(shell, inter)
    gym(shell, inter, det, roof, r)
    if dress:
        import esc_dress
        cx = esc_dress.dress(mbs, only, inst=inst)
        if inst and os.path.exists(esc_graffiti_atlas()):
            import esc_graffiti
            gob, _ = esc_graffiti.decals(cx, mbs)
            gob.matrix_world = _T(-ORG.x, -ORG.y, -ORG.z)
            cols["Shell"].objects.link(gob)
            out["Graffiti"] = [gob]
    C = _T(-ORG.x, -ORG.y, -ORG.z)
    for k, mb in mbs.items():
        if len(mb.bm.faces):
            mb.transform(C)
            out[k].append(mb.finish(f"{cid}_{k}", cols[k], uv_size=2.0, merge=0))
    if dress and inst:                                        # piezas repetidas: una malla por pieza y objetos enlazados
        import bpy
        lib = {}
        for n, (key, M, g) in enumerate(cx.place):
            if key not in lib:
                o = cx.cache[key].finish(f"{cid}_p{len(lib):03d}", cols[g], uv_size=2.0, merge=0)
                _aligera(o, key)
                o["pieza"] = key
                lib[key] = o
            else:
                o = bpy.data.objects.new(f"{lib[key].name}_{n}", lib[key].data)
                o["pieza"] = key
                cols[g].objects.link(o)
            o.matrix_world = C @ M
            out[g].append(o)
    out["stats"] = dict(interior_dress=dict(bulb_pos=[list(C @ Vector(p)) for p in LIGHTS]), proxies=PROXIES)
    out["cfg"] = cfg
    return out
