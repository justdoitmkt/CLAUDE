"""par_dress.py — vestido de PAR_1_parque, zona por zona: lo que quedó del parque y lo que metió la banda.

Usa el sistema de esc_dress (Ctx, Zone: choques, apoyos, instancias) con las reglas de este predio. Convención de giros: una pieza con giro 0 mira a
-v (o al sur en las zonas a cielo abierto); 90 mira al oriente (+x), 180 al norte y -90 al poniente. Las zonas exteriores usan coordenadas de planta."""
import math
import re

import numpy as np
from mathutils import Matrix, Vector

import esc_dress as D
import par_builder as P
from esc_dress import *  # noqa: F401,F403
from esc_dress import _at, _sat, BURO, em, ec, es, ek, ut, st, po, fa, fo, cp, sv, rng, MB
from kit import escuela_ruina as er
from kit import parque as pq
from kit import parque_base as pb
from kit import parque_campo as pc  # noqa: F401
from kit import parque_juegos as pj  # noqa: F401
from kit import parque_troca as pt  # noqa: F401
from kit.escuela import _Rx, _Ry, _Rz, _T

PI = math.pi
FL, ZP, ZC, HR = P.FL, P.ZP, P.ZC, P.HR
CEIL, BEAM = P.HR - P.SL - P.FL, P.HR - P.BM - P.FL     # 3,20 y 2,84 sobre el piso del edificio
FLUE = 1.002 + 1.18
V = Vector


def G(n, r0, r1, z):
    return n, r0, r1, z


KEEP = [("boquete guardia-dormitorio", 8.75, 18.2, 10.15, 19.8, FL, FL + 1.9), ("paso cocina-despensa", 8.85, 33.3, 9.80, 34.8, FL, FL + 2.1), ("lado de la ventanilla", 10.0, 29.7, 10.85, 32.0, FL, FL + 1.9),
        ("corredor del portal", 11.98, 14.4, 13.10, 43.6, FL, FL + 2.1), ("entrada del parque", 34.0, -2.5, 36.4, 7.5, 0.0, 2.2),
        ("escalinata sur del quiosco", 34.8, 23.2, 37.2, 26.8, 0.0, 2.6), ("escalinata norte del quiosco", 34.8, 35.6, 37.2, 39.1, 0.0, 2.6), ("llegada sur del quiosco", 35.0, 26.8, 37.0, 28.4, P.QZ, P.QZ + 2.1),
        ("llegada norte del quiosco", 35.0, 34.0, 37.0, 35.6, P.QZ, P.QZ + 2.1), ("subida al escenario", 37.2, 47.2, 38.8, 51.4, 0.0, 3.3), ("escalera de atrás", 32.42, 57.0, 33.58, 61.2, 0.0, 3.3),
        ("bodega de las gradas", 32.35, 38.6, 33.65, 41.9, 0.0, 2.1), ("entrada a la cancha", 50.2, 35.5, 54.6, 38.3, 0.0, 2.2), ("portón de la cancha", 66.0, 31.3, 74.0, 35.7, 0.0, 2.3),
        ("escalera de la torre", 44.9, 32.4, 47.0, 33.4, 0.0, 2.1), ("escalera de la azotea", 4.2, 44.05, 5.3, 45.6, 0.0, 2.2)]


def _anillo(a0, a1, r0, r1, z, paso=6.0):
    out = []
    n = max(1, int(round((a1 - a0) / paso)))
    for k in range(n):
        q = [math.radians(a0 + (a1 - a0) * (k + e) / n) for e in (0, 1)]
        out.append(("gradas", [(P.GC[0] + r * math.cos(a), P.GC[1] + r * math.sin(a)) for (r, a) in ((r0, q[0]), (r1, q[0]), (r1, q[1]), (r0, q[1]))], 0.0, z))
    return out


def _caja(nm, x0, y0, x1, y1, z0, z1):
    return nm, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1


_oct = [(P.QX + 4.57 / math.cos(PI / 8) * math.cos(PI / 8 + PI / 4 * k), P.QY + 4.57 / math.cos(PI / 8) * math.sin(PI / 8 + PI / 4 * k)) for k in range(8)]
OBRA = [_caja("edificio", P.BX0, P.BY0, P.BX1, P.BY1, 0.0, HR), ("quiosco", _oct, 0.0, P.QZ - 0.01), _caja("escenario", 26.0, 50.6, 40.0, 59.0, 0.0, P.SZ - 0.01), _caja("concha", 26.2, 52.3, 27.0, 58.6, 1.2, 4.0),
        _caja("ala jefe", 21.0, 53.5, 26.0, 59.0, 0.0, 3.7), _caja("ala munición", 40.0, 53.5, 45.0, 59.0, 0.0, 3.7)]
for _k in range(P.GN):                                       # escalones de las gradas
    OBRA += _anillo(210, 330, P.GR0 + P.GDR * _k, P.GR0 + P.GDR * (_k + 1), P.GDZ * (_k + 1) - 0.01)


class Ctx(D.Ctx):
    def __init__(s, mbs, inst=False):
        super().__init__(mbs, inst)
        s.pillars = [(x, y, w, 0.35) for y in P.YC for (x, w) in ((P.BX0 + 0.135, 0.33), (P.BX1 - 0.135, 0.33), (P.XPC, 0.35))]

    def mk(s, spec):
        if isinstance(spec, MB) or hasattr(spec, "bm"):
            return spec
        if spec not in s.cache:
            m = eval(spec, globals())
            s.cache[spec] = m[0] if isinstance(m, tuple) else m
        return s.cache[spec]


class Zone(D.Zone):
    """techo: lecho de losa sobre el piso de la zona (focos). obra: revisa contra la obra (zonas a cielo abierto)."""

    def __init__(s, cx, name, M, LU=None, LV=None, group="Furniture", techo=CEIL, trabe=BEAM, obra=False):
        super().__init__(cx, name, M, LU, LV, group)
        s.techo, s.trabe, s.obra = techo, trabe, obra

    def clash(s, nm, C, poly, z0, z1):
        W = []
        if s.LU is not None:
            Mi = s.M.inverted()
            L = [Mi @ c for c in C]
            o = max(-min(c.x for c in L), max(c.x for c in L) - s.LU, -min(c.y for c in L), max(c.y for c in L) - s.LV)
            if o > 0.012:
                W.append(f"MURO  {nm} se sale {o * 100:.0f} cm")
        for (nm2, poly2, a, b) in s.cx.solids + (OBRA if s.obra else []):
            if min(z1, b) - max(z0, a) > 0.018 and _sat(poly, poly2):
                W.append(f"PIEZA {nm}  x  {nm2}")
        if z0 < HR - 0.6:
            for (px, py, wx, wy) in s.cx.pillars:
                if abs(px - poly[0][0]) < 6 and abs(py - poly[0][1]) < 6 and _sat(poly, [(px - wx / 2, py - wy / 2), (px + wx / 2, py - wy / 2), (px + wx / 2, py + wy / 2), (px - wx / 2, py + wy / 2)]):
                    W.append(f"COL   {nm} con columna ({px:.1f},{py:.1f})")
        for (nm2, x0, y0, x1, y1, a, b) in KEEP:
            if min(z1, b) - max(z0, a) > 0.02 and _sat(poly, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
                W.append(f"PASO  {nm} estorba en {nm2}")
        for d in P.DOORS:
            dz = d["M"].translation.z
            if min(z1, dz + 2.1) - max(z0, dz) > 0.02 and _sat(poly, [tuple((d["M"] @ V(c))[:2]) for c in ((0, -0.7, 0), (d["w"], -0.7, 0), (d["w"], 1.0, 0), (0, 1.0, 0))]):
                W.append(f"PUERTA {nm} en {d['nm']}")
        return W

    def bulb(s, u, v, drop=0.75):
        s.raw(lambda t: _at(t, _T(u, v, s.techo), lambda q: idr.ceiling_bulb(q, s.r, drop)))
        P.LIGHTS.append(tuple(s.M @ V((u, v, s.techo - drop - 0.12))))

    def tubes(s, us, vs, off=0.25):
        for u in us:
            for v in vs:
                if s.r.random() < off:
                    continue
                t = _Ry(float(s.r.uniform(12, 24))) if s.r.random() < 0.25 else None
                s.p("ce.fluorescent()", u, v, 0, s.techo - (0.26 if t else 0.0), solid=False, tilt=t)

    def lights(s, pts, n, seed=0, hook=None):
        s.raw(lambda t: t.join(cp.string_lights(points=tuple(pts), n=n, seed=seed, hook_z=hook)), "Wire")
        for a, b in zip(pts[:-1], pts[1:]):
            P.LIGHTS.append(tuple(s.M @ ((V(a) + V(b)) / 2 - V((0, 0, 0.35)))))

    def sw(s, u, v, rot, L=2.4, n=7, seed=1, g="Fence", z=0.0, solid=True):
        """Muro de costales centrado en (u, v)."""
        c, q = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        return s.p(f"fo.sandbag_wall({L},{n},seed={seed})", u - c * L / 2, v - q * L / 2, rot, z, g=g, solid=solid)

    def lig(s, x, y, z):
        P.LIGHTS.append(tuple(s.M @ V((x, y, z))))


RM = {"guardia": (14.15, 18.925), "dormitorio": (19.075, 28.925), "cocina": (29.075, 33.925), "despensa": (34.075, 38.925), "banos": (39.075, 43.85)}


def cuarto(cx, nm):
    """Cuarto del edificio visto desde su puerta del portal: u hacia el norte, v hacia el poniente."""
    y0, y1 = RM[nm]
    return Zone(cx, nm, _T(10.85, y0, FL) @ _Rz(90), y1 - y0, 7.70)


def campo(cx, nm, z=0.0, group="Camp"):
    return Zone(cx, nm, _T(0, 0, z), group=group, obra=True)


def tiro(z, u, v, seed, fuera, alto=3.1):
    """Estufa de tambo con su tiro por el muro del fondo: sale a 2,18 m, libra el alero y rebasa el pretil."""
    z.p(f"ec.drum_stove({seed},[(0,0,1.18),(0,{fuera:.3f},1.18),(0,{fuera:.3f},{alto})])", u, v, 0, foot=(-0.33, 0.33, -0.36, 0.40))
    z.p(f"ep.pasamuro({seed % 3 + 1})", u, z.LV + 0.024, 0, FLUE, solid=False)


# =========================================================================================================== edificio de servicios
def guardia(cx):
    z = cuarto(cx, "guardia")
    L = z.LU
    z.p("ek.wood_desk(2)", 3.25, 3.55, 180)
    z.p("co.office_chair(seed=2)", 3.15, 4.52, 14)
    z.p("papers(3,6,0.7,0.4)", 3.35, 3.50, 10, 0.761, solid=False)
    z.p("ek.transceiver(5,0.27,0.09,0.25)", 2.72, 3.40, 170, 0.761, solid=False)
    z.p("ar.pistol(seed=1)", 3.12, 3.72, 160, 0.777, solid=False, g="Cargo", tilt=_Rx(90))
    z.p("mu.ammo_can(seed=2)", 3.82, 3.42, 40, 0.761, solid=False, g="Cargo")
    z.p("ut.desk_lamp(1)", 2.62, 3.78, 200, 0.761, solid=False)
    z.p("ut.radio_set(2,3)", 3.70, 3.78, 185, 0.761, solid=False)
    z.rack(L - 0.265, 3.55, -90, 6, 5, 1)
    z.rack(L - 0.265, 4.40, -90, 6, 3, 2)
    z.p("LK(5,1,'ammo')", 0.012, 3.85, 90)
    z.sw(2.45, 7.42, 0, 2.2, 9, 3)                            # tras la ventana del poniente
    z.p("em.field_cot(3,bag=True)", 0.44, 6.58, 0)
    tiro(z, 4.16, 6.50, 4, 1.80)
    z.p("wood_pile(0.9,0.5,3)", L - 0.26, 5.38, -90)
    z.crates(1.35, 5.05, 90, 2, 1)
    z.cans([(2.05, 6.98, 4, 0), (2.43, 6.96, -8, 0), (2.23, 6.96, 88, 0.203), (2.95, 6.98, 12, 0)])
    z.p("co.notice_board(seed=2)", 1.55, z.LV - 0.006, 0, 1.25, solid=False)
    z.p("co.clock(seed=1)", 0.006, 3.0, 90, 2.25)
    z.p("ar.vest(seed=1)", L - 0.004, 2.60, -90, 1.80)
    z.p("ar.vest(seed=2)", L - 0.004, 2.98, -90, 1.80)
    z.p("cp.folding_chair(seed=2)", 2.45, 2.15, 35)
    z.p("ep.archivero(1)", 0.36, 2.55, 90)
    z.p("fo.jerry_can(seed=1)", 0.36, 2.02, 95)
    z.p("ut.lantern(1)", 0.36, 2.55, 0, 1.362, solid=False)
    z.p("ut.boots(2,True)", 1.02, 6.05, 30, auto=0.9)
    z.p("ut.tote(1)", 3.45, 6.05, 5, auto=0.9)
    z.p("ut.duffel(1)", 0.44, 5.25, 80, auto=0.6)
    z.board(0.004, 1.95, 90, 1.5, 0.9, 1.15, [("GATE WATCH", 0.075, -0.62, 0.74), ("DAWN  MARLOW", 0.06, -0.62, 0.54), ("DUSK  TESS", 0.06, -0.62, 0.38), ("NIGHT  OTIS", 0.06, -0.62, 0.22)], seed=2)
    z.tubes((1.4,), (2.2, 5.6), 0.0)
    z.bulb(3.1, 4.0)
    z.trash(2.7, 5.3, 5, 3)
    z.debris(0.9, 4.6, 6)
    z.paper(2.0, 1.4, 1.6, 1.0, 10, 3)


def dormitorio(cx):
    z = cuarto(cx, "dormitorio")
    L, W = z.LU, z.LV
    # enfermería al fondo a la izquierda, tras una cortina
    z.p("cl.hospital_bed(seed=1)", 0.66, 6.45)
    z.p("cl.iv_stand(seed=1)", 1.42, 7.10)
    z.p("st.medical_shelf(seed=1)", 0.012, 4.55, 90)
    z.p("st.medical_shelf(seed=2)", 0.012, 3.55, 90)
    z.p("cl.kitchen_table(seed=1)", 1.72, 4.35, 90)
    for (u, v, a, s) in ((1.70, 3.85, 8, "st.first_aid_kit()"), (1.85, 4.10, -20, "st.gauze_pack(1)"), (1.62, 4.35, 30, "st.bandage_roll()"), (1.70, 4.52, 0, "st.bandage_roll()"), (1.88, 4.75, 0, "st.syringe_pack()")):
        z.p(s, u, v, a, 0.862, solid=False)
    z.p("fa.bucket(seed=2)", 1.45, 5.55)
    z.raw(lambda t: (em.pipe(t, [(2.32, 4.95, 2.26), (2.32, W, 2.26)], 0.0085, "steel", seg=16), em.pipe(t, [(2.32, 5.0, 2.27), (2.32, 5.0, CEIL)], 0.004, "galvanized", seg=12),
                     ec.drape_panel(t, _T(2.32, 6.35, 0.12) @ _Rz(90), 2.35, 2.13, folds=13, depth=0.045, mat="linen", seed=4)))
    # catres y literas con la cabecera al poniente
    z.p("em.field_cot(1,bag=True)", 2.95, 6.62, 2)
    z.p("em.field_cot(2)", 3.86, 6.58, -3)
    tiro(z, 4.60, 5.25, 5, 3.05)
    z.p("wood_pile(1.1,0.55,5)", 5.42, 7.38, 0)
    for k, (u, b) in enumerate(((6.60, "('blanket','bag')"), (8.02, "('blanket','bare')"), (9.32, "('bag','blanket')"))):
        z.p(f"em.bunk_bed({k + 2},bedding={b})", u, 6.62, 180)
    z.p("LK(9,2)", L - 0.012, 3.65, -90)
    z.p("ek.rug(3.0,2.0,7)", 5.6, 3.55, 0, solid=False)
    z.p("cl.kitchen_table(seed=3)", 5.6, 3.55, 0, 0.008)
    z.p("tray_set(21,6,1.3,0.6)", 5.6, 3.55, 0, 0.872, solid=False)
    z.p("ut.lantern(2)", 5.95, 3.70, 0, 0.872, solid=False)
    for (u, v, a) in ((5.2, 2.78, 176), (6.1, 2.82, 190), (5.45, 4.30, -6), (6.62, 3.6, 92)):
        z.p("em.school_chair(1)" if u < 6 else "cp.folding_chair(seed=2)", u, v, a)
    z.p("sv.laundry_line(3.0,seed=3)", 6.2, 4.82, 0, 2.32, solid=False)
    z.raw(lambda t: [em.pipe(t, [(x, 4.82, 2.33), (x, 4.82, CEIL)], 0.0028, "galvanized", seg=10) for x in (6.2, 9.2)])
    z.p("ep.archivero(2)", 5.55, 0.36, 180)
    z.p("ut.radio_set(4,2)", 5.55, 0.36, 170, 1.362, solid=False)
    z.p("ut.duffel(2)", 6.3, 0.45, 8, auto=0.9)
    z.p("st.crate_stack(seed=1)", 7.45, 0.32, 180)
    z.p("ek.bookcase(4,1.2,0.34,1.9,4,0.0,5)", 8.9, 0.20, 180)
    z.p("ut.boots(1)", 7.35, 5.42, 170, auto=0.9)
    z.p("ut.boots(0)", 2.95, 5.35, 190, auto=0.9)
    z.p("ut.boots(2,True)", 3.70, 5.36, 175, auto=0.9)
    z.p("ut.boots(1)", 8.55, 5.40, 160, auto=0.9)
    z.p("ut.backpack(1,'paint_od')", 7.32, 7.35, 10, auto=0.7)
    z.p("ut.backpack(0,'canvas')", 8.70, 7.30, -14, auto=0.7)
    z.p("st.wood_crate(seed=2)", 3.40, 7.40, 4, tilt=BURO)
    z.p("ut.lantern(1)", 3.40, 7.40, 0, 0.303, solid=False)
    z.p("ar.vest(seed=3)", L - 0.004, 5.35, -90, 1.80)
    z.tubes((1.4, 4.0, 7.2), (2.2, 5.6), 0.15)
    z.bulb(5.6, 3.55)
    z.bulb(1.3, 5.2)
    z.bulb(8.0, 5.2)
    z.trash(4.0, 3.6, 5, 2)
    z.trash(7.9, 3.0, 5, 3)
    z.debris(7.6, 1.6, 6)
    z.paper(2.2, 2.4, 1.8, 1.1, 12, 1)


def cocina(cx):
    z = cuarto(cx, "cocina")
    L, W = z.LU, z.LV
    z.p("cs.stove(seed=1)", 0.36, 3.05, 90)
    z.p("cs.stove(seed=2)", 0.36, 3.86, 90)
    z.p("ce.cylinder_rack(2,seed=2,medical=False)", 0.24, 4.62, 90)
    z.p("ut.wall_shelf(1.2,3,2)", 0.004, 3.45, 90, 1.55)
    z.p("st.chest_freezer(seed=1)", 0.42, 5.85, 90)
    z.p("cs.sink(seed=3,mirror=False)", 2.15, W - 0.012, 0)
    z.p("cs.sink(seed=1,mirror=False)", 2.75, W - 0.012, 0)
    z.p("po.drum(seed=6)", 0.45, 7.25)
    z.p("fa.bucket(seed=2)", 1.55, 7.35)
    z.p("cs.trash_bin(seed=2)", 3.45, 7.35)
    z.p("cs.fridge(seed=1)", L - 0.375, 7.15, -90)
    z.p("st.grocery_shelving(seed=1)", L - 0.012, 6.05, -90)
    z.p("st.grocery_shelving(seed=2)", L - 0.012, 4.72, -90)
    z.p("cs.fridge(seed=2)", L - 0.375, 3.55, -90)
    z.p("cl.kitchen_table(seed=2)", 2.35, 4.75, 90)
    z.p("tray_set(11,4,0.55,0.5)", 2.35, 4.20, 90, 0.862, solid=False)
    z.p("st.machete(1)", 2.42, 5.02, 30, 0.862, solid=False)
    z.p("tray_set(13,3,0.30,0.35)", 2.30, 5.35, 90, 0.862, solid=False)
    z.p("pot_rail(1.8,1)", 2.35, 4.75, 90, CEIL - 0.001, solid=False)
    z.p("fa.feed_sack(seed=2)", 1.45, 6.55, 170)
    z.p("fa.feed_sack(seed=3)", 0.42, 1.95, 80)
    z.p("fa.feed_sack(seed=1)", 0.42, 1.30, 95)
    # barra: lo servido y la fila de platos del lado de la cocina
    z.p("tray_set(12,6,1.7,0.30)", 1.75, 0.08, 0, 1.024, solid=False)
    z.p("ut.camp_stove(1)", 2.55, 0.06, 0, 1.024, solid=False)
    z.p("em.school_chair(0)", 3.55, 1.55, 200)
    z.board(L - 0.004, 2.55, -90, 0.95, 0.9, 1.15, [("STEW", 0.085, -0.36, 0.66), ("RICE", 0.085, -0.36, 0.48), ("NO SECONDS", 0.06, -0.40, 0.26)], seed=6)
    z.p("pj.tasajo(3,2.0)", 1.4, 6.35, 0, 2.55, solid=False)
    z.raw(lambda t: [em.pipe(t, [(x, 6.35, 2.55), (x, 6.35, CEIL)], 0.0025, "galvanized", seg=10) for x in (1.4, 3.4)])
    z.tubes((1.4, 3.4), (2.2,), 0.0)
    z.tubes((3.4,), (5.8,), 0.0)
    z.bulb(2.35, 4.1, 0.60)
    z.bulb(2.4, 6.9)
    z.trash(3.3, 5.6, 5, 3)
    z.trash(1.6, 1.8, 4, 2)


def despensa(cx):
    z = cuarto(cx, "despensa")
    L, W = z.LU, z.LV
    for k, v in enumerate((1.75, 3.00, 4.25, 5.50)):
        z.p(f"st.grocery_shelving(seed={k % 3 + 1}" + (",stock='dry')" if k == 1 else ",stock='household')" if k == 3 else ")"), L - 0.012, v, -90)
    z.p("cp.shelving(1.8,seed=1)", 1.10, W - 0.012, 0)
    z.p("cp.shelving(1.8,seed=2)", 2.98, W - 0.012, 0)
    z.p("fa.sack_pile(8,seed=1)", 0.66, 3.30, 90)
    z.p("fa.sack_pile(8,seed=2)", 0.66, 4.62, 90)
    z.p("st.bottle_crate(seed=1)", 0.30, 5.55, 90)
    z.p("st.bottle_crate(seed=2)", 0.30, 5.55, 86, 0.252)
    z.p("st.bottle_crate(seed=3)", 0.31, 6.02, 93)
    z.p("fa.pallet(seed=1)", 2.45, 4.35, 90)
    for k, (u, v, a, zz, s) in enumerate(((2.20, 4.12, 4, 0.122, 1), (2.72, 4.10, -3, 0.122, 2), (2.22, 4.58, 90, 0.122, 3), (2.70, 4.60, 86, 0.122, 1), (2.42, 4.33, 12, 0.424, 2))):
        z.p(f"st.wood_crate(seed={s})", u, v, a, zz, solid=False)
    cx.solids.append(("despensa/tarima", [tuple((z.M @ V(q))[:2]) for q in ((1.9, 3.8, 0), (3.02, 3.8, 0), (3.02, 4.95, 0), (1.9, 4.95, 0))], FL, FL + 0.75))
    z.p("st.carton(0.45,0.32,0.30,seed=3)", 2.55, 2.85, 12)
    z.p("st.carton(0.40,0.30,0.28,seed=2)", 2.62, 2.84, -8, 0.302, solid=False)
    z.p("po.drum(seed=2)", 0.40, 6.75)
    for k in range(3):
        z.p("st.jug()", 1.05 + 0.18 * k, 6.62 + 0.05 * (k % 2), 40 * k)
    z.board(0.004, 2.46, 90, 0.72, 0.9, 1.30, [("COUNT", 0.075, -0.28, 0.70), ("CANS 214", 0.052, -0.30, 0.52), ("RICE 9", 0.052, -0.30, 0.38), ("SALT 2", 0.052, -0.30, 0.24)], seed=8)
    z.p("cs.trash_bin(seed=1)", 1.85, 0.30, 0)
    z.p("ut.tote(1)", 2.75, 0.42, 0, auto=0.9)
    z.p("ut.tote(2)", 2.75, 0.42, 4, 0.372)
    z.p("ut.tote(2)", 3.50, 0.42, -3, auto=0.9)
    z.tubes((2.4,), (2.4, 5.6), 0.0)
    z.bulb(2.3, 3.2)
    z.trash(1.9, 5.9, 4, 1)
    z.debris(3.4, 6.7, 6)


def banos(cx):
    z = cuarto(cx, "banos")
    L, W = z.LU, z.LV
    z.p(stall_row(3, 0.95, 1.5, 1.75, 5, [(1, "p")]), L - 0.004, 5.05, -90, solid=False, tag="privados")
    cx.solids.append(("banos/privados", [tuple((z.M @ V(q))[:2]) for q in ((L - 1.52, 2.13, 0), (L, 2.13, 0), (L, 5.13, 0), (L - 1.52, 5.13, 0))], FL, FL + 2.0))
    for k in range(3):
        if k != 1:
            z.p(f"cs.toilet(seed={k % 2 + 1})", L - 0.38, 5.05 - 0.95 * (k + 0.5), -90, solid=False)
        else:
            z.p("cs.toilet(seed=1)", L - 0.38, 5.05 - 0.95 * 1.5, -84, 0.02, solid=False, tilt=_Rx(6))
    for k in range(3):
        z.p(f"cs.sink(seed={k % 3 + 1},mirror={k != 1})", 0.012, 2.25 + 0.80 * k, 90)
    # regaderas: ahora lavadero y tendedero
    for k, u in enumerate((0.70, 1.75)):
        z.raw(lambda t, u=u: (em.pipe(t, [(u, W - 0.035, 0.98), (u, W - 0.035, 2.10), (u, W - 0.24, 2.10), (u, W - 0.27, 2.02)], 0.0095, "steel", bend=0.045, seg=18),
                              ec.lathe(t, [(0.010, 0.022), (0.016, 0.010), (0.036, 0.0), (0.036, -0.006), (0.0, -0.006)], "steel", _T(u, W - 0.272, 2.005) @ _Rx(-14), seg=32),
                              es.disc(t, (u - 0.09, W - 0.002, 1.05), (0, -1, 0), 0.032, 0.040, "steel", seg=32, ch=0.004), es.disc(t, (u + 0.09, W - 0.002, 1.05), (0, -1, 0), 0.032, 0.040, "steel", seg=32, ch=0.004)))
    z.p("po.drum(seed=4)", 0.42, 6.05)
    z.p("fa.water_trough(1.8,1)", 1.25, 6.95, 0) if hasattr(fa, "water_trough") else None
    z.p("fa.bucket(seed=1)", 2.30, 6.0)
    z.p("fa.bucket(seed=3)", 1.05, 5.75)
    z.p("sv.laundry_line(3.0,seed=1)", 0.9, 4.72, 0, 2.30, solid=False)
    z.raw(lambda t: [em.pipe(t, [(x, 4.72, 2.31), (x, 4.72, CEIL)], 0.0028, "galvanized", seg=10) for x in (0.9, 3.9)])
    z.p("cs.mop_bucket(seed=1)", 2.95, 7.30, 0)
    z.p("st.bench(1.6,seed=1)", 3.75, 6.35, -90)
    z.p("LK(3,1)", L - 0.012, 1.20, -90)
    z.p("st.jug()", 0.35, 1.45)
    z.p("st.jug()", 0.55, 1.62, 60)
    z.tubes((2.0,), (3.0, 6.4), 0.0)
    z.bulb(2.4, 3.8)
    z.debris(2.2, 3.4, 9, 0.8)
    z.debris(3.6, 7.0, 6, 0.6)
    z.trash(1.7, 2.6, 6, 3)


def portal(cx):
    """Corredor techado: guardia, comensales de la ventanilla, tilichero y el tramo donde se cayó el colado."""
    z = Zone(cx, "portal", _T(0, 0, FL), group="Camp", techo=P.HP - P.PSL - FL)
    z.sw(13.80, 16.6, 90, 2.4, 8, 12)
    z.p("cp.folding_chair(seed=2)", 13.42, 17.15, -70, solid=False)
    z.p("st.bench(1.6,seed=1)", 11.34, 17.15, 90)
    z.p("fo.jerry_can(seed=2)", 11.28, 18.35, 90)
    z.p("po.drum(seed=3)", 13.52, 19.95)
    z.p("ec.tin_alarm((-1.2,0,0.40),(1.2,0,0.40),6,2)", 12.45, 14.55, 0, solid=False)
    z.p("co.potted_plant(1)", 13.45, 21.4)
    z.p("co.potted_plant(1)", 11.36, 22.0, 140)
    z.p("er.loose_bricks(1.4,1.0,16,3)", 12.75, 26.3, 20, solid=False)
    z.p("er.plaster_crumbs(1.7,0.8,40,1)", 12.4, 26.5, 80, solid=False)
    z.p("er.plaster_crumbs(1.2,0.5,26,2)", 12.6, 25.7, 10, solid=False)
    z.p("em.school_chair(2)", 11.42, 27.35, 60, 0.0, tilt=cx.tumba("em.school_chair(2)", _Rx(-94)), solid=False)
    # frente de la ventanilla: bancos altos hechos con huacales
    for k, y in enumerate((29.95, 30.75, 31.55)):
        z.p(f"st.wood_crate(seed={k + 1})", 11.68, y, 90 + 8 * (k - 1), tilt=BURO)
    z.p("tray_set(14,5,1.7,0.24)", 11.22, 30.75, 90, 1.024, solid=False)
    z.p("st.bench(1.6,seed=2)", 13.52, 31.5, -90)
    z.p("st.bottle_crate(seed=1)", 11.30, 35.95, 90)
    z.p("st.bottle_crate(seed=2)", 11.31, 35.96, 86, 0.252)
    z.p("fa.feed_sack(seed=1)", 11.38, 36.65, 80)
    z.p("fa.feed_sack(seed=2)", 11.36, 37.25, 95)
    z.p("po.drum(seed=5)", 13.50, 35.2)
    z.p("po.drum(seed=2)", 13.52, 37.9)
    z.p("cs.mop_bucket(seed=2)", 11.32, 38.55, 0)
    for k, (y, w, m) in enumerate(((21.5, 2.9, "canvas"), (36.5, 2.9, "wool_blue"), (41.4, 2.6, "geotextile"))):
        z.p(f"pb.tela_columna({w},2.05,{k + 1},'{m}')", 13.80, y, 90, P.HP - P.PBM - FL - 0.05, solid=False)
    z.lights([(13.45, 14.6, 2.48), (13.45, 19.0, 2.55), (13.45, 24.0, 2.55), (13.45, 29.0, 2.55), (13.45, 34.0, 2.55), (13.45, 39.0, 2.55), (13.45, 43.4, 2.48)], 20, 3, P.HP - P.PBM - FL)
    z.debris(12.5, 41.5, 8, 0.7)
    z.trash(12.6, 33.2, 6, 3)
    z.trash(12.3, 20.4, 6, 2)


def azotea(cx):
    """Azotea del edificio: vigía hacia la entrada, agua, paneles y antena."""
    z = Zone(cx, "azotea", _T(0, 0, HR), group="Roof")
    e = campo(cx, "escalera marina")
    e.p("pb.escalera_marina()", 4.75, 44.0, 180, 0.0, solid=False)
    z.sw(8.9, 14.55, 0, 2.4, 8, 5)
    z.sw(10.45, 16.1, 90, 2.4, 8, 6)
    z.p("em.school_chair(1)", 8.9, 15.55, 185)
    z.p("fa.pallet(seed=1)", 9.0, 16.75, 0)
    z.p("st.wood_crate(seed=1)", 8.0, 15.15, 8, tilt=BURO)
    z.p("ut.radio_set(1,1)", 8.0, 15.15, 170, 0.303, solid=False)
    z.p("ar.rifle(seed=302,kind='dmr')", 9.45, 14.55, -90, 0.86, solid=False, g="Cargo", cae=True)
    z.cans([(9.55, 15.25, 80, 0), (9.80, 15.25, 95, 0)], solid=False)
    for k in range(5):
        z.p(f"ec.solar_panel({k % 2},24,{k == 3})", 4.6 + 1.22 * (k % 3), 21.2 + 2.4 * (k // 3), 0)
    z.p("sv.water_tank(1,'high','service')", 8.6, 35.6, 0)
    z.raw(lambda t: hb._mast(t, 7.0, 30.0, 0.0, H=5.6, ring=3.9, guy_r=1.7))
    z.p("er.felt_patch(2.4,1.0,1)", 6.3, 39.6, 20, solid=False)
    z.p("er.felt_patch(2.4,1.0,2)", 5.1, 17.6, -30, solid=False)
    z.p("er.felt_patch(2.4,1.0,0)", 9.2, 25.6, 80, solid=False)
    z.p("er.loose_bricks(1.4,1.0,16,3)", 5.0, 33.2, 0, solid=False)
    z.p("ut.duffel(2)", 9.0, 16.75, 20, 0.123, solid=False)
    z.p("em.sleeping_bag(9)", 6.4, 16.2, 88, 0.002)
    z.trash(7.2, 17.5, 4, 4)
    for u in (4.5, 12.0, 19.5, 27.0):
        z.p("er.scupper()", P.BX1, P.BY0 + 0.15 + u, 90, 0.012, solid=False)
        z.p("er.scupper()", P.BX0, P.BY1 - 0.15 - u, -90, 0.012, solid=False)


# =========================================================================================================== quiosco: mando y radio
def _polar(a, r, cx=P.QX, cy=P.QY):
    return cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))


def quiosco(cx):
    z = Zone(cx, "quiosco", _T(0, 0, P.QZ), group="Camp", techo=3.4)
    for k in range(8):
        a = 22.5 + 45 * k
        z.p(f"pq.columna_quiosco({k % 4})", *_polar(a, pq.QR), a, solid=False)
        x, y = _polar(a, pq.QR)
        cx.pillars.append((x, y, 0.27, 0.27))
        j = 45 * k + 45                                       # cara entre esta columna y la siguiente
        t = V((-math.sin(math.radians(j)), math.cos(math.radians(j))))
        x, y = _polar(j - 22.5, pq.QR)
        z.p(f"pq.encaje_quiosco(seed={k % 3})", x + t.x * 0.06, y + t.y * 0.06, j + 90, pq.QH, solid=False)
        if j not in (90, 270):
            z.p(f"pq.barandal_quiosco(seed={k % 3},missing={((), (7, 8, 19), (22, 23, 24))[k % 3]})", x + t.x * 0.12, y + t.y * 0.12, j + 90, solid=False)
    z.p("pq.techo_quiosco(1)", P.QX, P.QY, 0, solid=False)
    # costales por dentro del barandal, de cara a los cuatro rumbos sin escalera
    for k, j in enumerate((0, 45, 135, 180, 225, 315)):
        z.sw(*_polar(j, 3.86), j + 90, 2.4, (7, 6, 5, 7, 6, 7)[k], 20 + k % 3)
    # mesa de mapa al centro
    z.p("ec.door_table(3,'drums')", 36.0, 31.25, 4)
    z.p("pb.mapa_mesa(1.35,0.62,3)", 35.95, 31.27, 4, 0.921, solid=False)
    z.p("ut.lantern(1)", 36.80, 31.45, 30, 0.921, solid=False)
    z.p("ut.radio_set(1,3)", 36.72, 31.08, 170, 0.921, solid=False)
    z.p("tray_set(103,2,0.18,0.12)", 35.12, 31.05, 0, 0.921, solid=False)
    for (x, y, a) in ((35.55, 30.42, 172), (36.55, 32.12, -8), (34.62, 31.35, -96)):
        z.p("cp.folding_chair(seed=2)", x, y, a)
    # radio contra el costado poniente, armas al oriente
    z.p("ek.radio_station(1)", 33.02, 31.2, 90)
    z.p("em.school_chair(1)", 33.86, 31.0, -78)
    z.p("ek.car_battery(3)", 33.0, 32.35, 85)
    z.p("ek.car_battery(3)", 33.05, 32.62, 95)
    z.rack(39.05, 31.65, -90, 6, 5, 1)
    z.rack(39.05, 30.78, -90, 6, 4, 0)
    z.crates(38.15, 33.35, 132, 3, 0)
    z.crates(33.95, 33.55, 48, 2, 1)
    z.cans([(38.55, 32.72, 130, 0), (38.38, 32.62, 122, 0), (33.75, 28.72, 40, 0), (33.95, 28.55, 48, 0), (33.86, 28.64, 44, 0.203)])
    z.p("fo.jerry_can(seed=1)", 38.45, 29.05, 40)
    z.p("cs.trash_bin(seed=1)", 38.10, 28.70, 0)
    z.p("ut.tote(1)", 34.55, 28.15, 20, auto=0.9)
    z.p("ut.backpack(0,'paint_od')", 37.6, 33.9, 160, auto=0.6)
    # telas colgadas de columna a columna por el lado del sol
    for k, (j, w, h, m) in enumerate(((180, 2.7, 1.75, "canvas"), (225, 2.4, 1.55, "wool_red"), (0, 2.6, 1.70, "geotextile"), (315, 2.3, 1.50, "burlap"))):
        x, y = _polar(j, 4.05)
        z.p(f"pb.tela_columna({w},{h},{k + 5},'{m}')", x, y, j + 90, 2.92, solid=False)
    z.lig(36.0, 31.2, 2.4)
    z.paper(35.4, 29.6, 1.6, 1.0, 9, 2)
    z.trash(37.2, 30.2, 3, 2)
    e = campo(cx, "al pie del quiosco", ZP)
    e.sw(31.05, 27.85, -45 + 90 + 180, 2.4, 6, 9)
    e.p("fo.tactical_generator(seed=2)", 41.75, 29.35, 90) if not hasattr(P, "SIN_GEN") else None
    e.p("st.crate_stack(seed=1)", 31.1, 33.6, 100)
    e.p("fa.pallet(seed=2)", 41.6, 33.4, 85)
    e.p("mu.shell_pallet(seed=1)", 41.55, 33.3, 85, 0.122, solid=False, g="Cargo")


# =========================================================================================================== entrada
def entrada(cx):
    z = campo(cx, "entrada", ZP, "Fence")
    for s in (-1, 1):
        z.p(f"pq.pilar_entrada({s})", 36.0 + s * pq.GPX, 0.25, 0, solid=False)
        cx.solids.append(("entrada/pilar", [(36 + s * pq.GPX - 0.48, -0.23), (36 + s * pq.GPX + 0.48, -0.23), (36 + s * pq.GPX + 0.48, 0.73), (36 + s * pq.GPX - 0.48, 0.73)], 0, 3.4))
    z.p("pq.arco_entrada()", 36.0, 0.25, 0, solid=False)
    z.p("pc.hoja_porton(2.75,2.45,1,1)", 33.27, 0.42, 82, 0.0, solid=False)
    z.p("pc.hoja_porton(2.75,2.45,2,-1)", 38.73, 0.42, -14, 0.0, solid=False)
    # nido de ametralladora: arma, tarimas y costales de cara al claro del portón
    a, gx, gy = -50.0, 31.55, 4.45
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    z.sw(gx + 1.50 * ca, gy + 1.50 * sa, a + 90, 2.2, 7, 5)
    for k in range(3):
        for d in (0.50, -0.52):
            z.p(f"fa.pallet(seed={(k + (d < 0)) % 3})", gx + d * ca, gy + d * sa, a + 90, 0.122 * k)
    z.p("ar.machine_gun_tripod(seed=1)", gx, gy, a, 0.40, g="Cargo", solid=False, cae=True)
    z.cans([(30.15, 4.0, 10, 0), (30.17, 4.25, 4, 0), (30.16, 4.12, 7, 0.203)])
    # retén del otro lado, abierto hacia adentro
    z.p("fo.sandbag_ring(1.15,7,seed=4,opening_deg=95)", 40.85, 2.55, 180)
    z.p("em.school_chair(1)", 40.85, 2.75, 10, solid=False, g="Camp")
    z.p("ec.burn_barrel(3)", 43.1, 3.4, 0, g="Camp")
    z.p("st.wood_crate(seed=2)", 43.0, 2.25, 12, g="Camp", tilt=BURO)
    z.p("ut.lantern(2)", 43.0, 2.25, 0, 0.303, solid=False, g="Camp")
    f = campo(cx, "calle", 0.0, "Wire")
    f.p("fo.concertina(8.0,0.75,1)", 23.6, -1.15, 0, -0.008, solid=False)
    f.p("fo.concertina(8.0,0.75,1)", 40.6, -1.15, 0, -0.008, solid=False)
    g = campo(cx, "reten de la calle", 0.0, "Fence")
    g.p("po.drum(seed=3)", 38.4, -2.35)
    g.p("po.drum(seed=2)", 39.05, -2.2)
    g.p("tire_stack(3,2)", 33.0, -3.1)
    g.p("tire_stack(2,3)", 32.2, -2.95)
    g.p("ec.scrap_wall(3.0,1.5,3,True,front='boards')", 40.3, -4.2, -12)


# =========================================================================================================== barda
def perimetro(cx):
    z = campo(cx, "barda", 0.0, "Fence")
    r = rng(77)
    for k, (x, y, rot, lado, i) in enumerate(P.PILARES):
        z.p(f"pq.pilar_barda({(k * 5 + k // 6) % 6})", x, y, rot, solid=False)
    zr = P.HB + 0.065
    for k, t in enumerate(P.TRAMOS):
        a, b, L, rot = V(t["a"]), V(t["b"]), t["L"], t["rot"]
        u = (b - a).normalized()
        o = V((u.y, -u.x))                                    # hacia afuera
        sd = 1 + (k * 7 + k // 5) % 3
        if t["caido"]:
            c = (a + b) / 2 - o * 0.42
            z.p(f"ec.scrap_wall(3.0,2.3,{4 + k % 3},True,front='boards')", c.x, c.y, rot, 0, solid=False)
            q = a + o * 0.42
            z.p(f"pq.reja_tramo({L:.3f},{sd},'doblada')", q.x, q.y, rot, 0.10, solid=False, tilt=_Rx(84))
            c = (a + b) / 2 + o * 0.9
            z.p("er.loose_bricks(2.2,1.6,30,1)", c.x, c.y, rot, solid=False)
            c = (a + b) / 2 - o * 0.75
            z.p("er.loose_bricks(1.4,1.0,16,3)", c.x, c.y, rot + 90, solid=False)
            continue
        q = r.random()
        kind = "ok" if q < 0.55 else "doblada" if q < 0.72 else "rota" if q < 0.92 else "caida"
        z.p(f"pq.reja_tramo({L:.3f},{sd},'{kind}')", a.x, a.y, rot, zr, solid=False)
        # lámina y tablas por dentro en más de la mitad de los tramos: nadie ve el campamento desde la calle
        if (kind == "caida" or r.random() < 0.55) and not (t["lado"] == "oeste" and 1.0 < (a.y + b.y) / 2 < 7) and max(abs((a + b).x / 2 - 1.7) + abs((a + b).y / 2 - 1.7), 0) > 3:
            v = (k * 5 + k // 9) % 9
            c = (a + b) / 2 - o * 0.34
            z.p(f"ec.scrap_wall(3.0,{(2.2, 2.35, 2.05, 2.3, 2.15, 2.4, 2.1, 2.25, 2.0)[v]},{v + 1},{v % 2 == 0},front='{('pallet', 'none', 'boards', 'plate', 'none', 'door', 'boards', 'low', 'bare')[v]}')", c.x, c.y, rot, 0, solid=False)
    # portón de carga al oriente: postes y reja
    y0, y1 = P.GATE2
    for y in (y0 - 0.06, y1 + 0.06):
        z.raw(lambda t, y=y: ec.wood(t, (71.75, y, -0.3), (71.75, y, 2.95), 0.20, 0.20, "wood_grey", up=(0, 1, 0), seed=int(y)))
    z.raw(lambda t: [ec.wood(t, (71.75 - 0.10 - 0.012, ya, zz), (71.75 - 0.10 - 0.012, yb, zz + 0.01), 0.19, 0.022, "wood_worn", up=(1, 0, 0), seed=int(zz * 9 + ya)) for (ya, yb) in ((30.50, 31.0), (36.0, 36.50)) for zz in (0.35, 0.80, 1.25, 1.70)])
    z.p("ec.bar_gate(4.76,2.35,3,2,(74,8))", 71.75, (y0 + y1) / 2, 90, 0, solid=False)
    z.p("fo.sandbag_ring(1.15,7,seed=4,opening_deg=95)", 70.75, 29.0 - 0.2, 0) if False else None
    # retenes de las esquinas, abiertos hacia el parque
    for k, (x, y, a) in enumerate(((1.95, 1.95, 135), (70.05, 1.95, 225), (1.95, 60.05, 45))):
        z.p("fo.sandbag_ring(1.15,7,seed=4,opening_deg=95)", x, y, a)
        z.p("em.school_chair(%d)" % (k % 2), x, y, a + 10, solid=False, g="Camp")
        q = math.radians(a - 90)
        z.p("st.wood_crate(seed=%d)" % (k + 1), x + 1.75 * math.cos(q + 0.5), y + 1.75 * math.sin(q + 0.5), a + 20, g="Camp", tilt=BURO)
        z.p("ut.lantern(%d)" % k, x + 1.75 * math.cos(q + 0.5), y + 1.75 * math.sin(q + 0.5), a, 0.303, solid=False, g="Camp")


# =========================================================================================================== fuente: la fogata
def fogata(cx):
    z = campo(cx, "fogata", ZP)
    fx, fy = P.FX, P.FY
    z.p("pq.fuente(1)", fx, fy, 0, solid=False)
    cx.solids.append(("fogata/fuente", [(fx + 3.6 * math.cos(PI / 8 * k + PI / 16), fy + 3.6 * math.sin(PI / 8 * k + PI / 16)) for k in range(16)], 0.0, ZP + 0.54))
    z.p("ec.fire_pit(1)", fx + 1.62, fy - 0.62, 20, -0.035, solid=False)
    z.p("wood_pile(1.4,0.6,7)", fx - 0.2, fy - 2.05, 6, -0.03, solid=False)
    z.p("st.wood_crate(seed=1)", fx + 0.45, fy - 1.75, 30, -0.03, solid=False, tilt=_T(0, 0, 0.33) @ BURO) if False else None
    # asientos alrededor
    for (s, a, r, g) in (("pq.banca(1,1.80)", 200, 4.75, 0), ("pq.banca(2,1.80,(3,))", 330, 4.75, 0), ("pc.asiento_camion(1)", 25, 4.70, 6), ("ec.block_bench(1.9,1)", 295, 4.55, -4), ("ec.block_bench(1.9,2)", 60, 4.6, 5), ("pc.asiento_camion(2)", 240, 4.70, -5), ("ek.sofa(6,2.0,'canvas')", 160, 4.95, 4)):
        q = math.radians(a)
        x, y = fx + r * math.cos(q), fy + r * math.sin(q)
        rot = a - 90 + g                                      # el frente (-Y) ve a la fuente
        if s.startswith("pq.banca"):
            c = math.radians(rot)
            x, y = x - 0.9 * math.cos(c), y - 0.9 * math.sin(c)
        z.p(s, x, y, rot)
    for k, (a, r) in enumerate(((183, 4.45), (312, 4.35), (43, 4.6), (277, 4.75), (0, 4.45))):
        q = math.radians(a)
        x, y = fx + r * math.cos(q), fy + r * math.sin(q)
        if k % 2 == 0:
            z.p(f"st.wood_crate(seed={k % 3 + 1})", x, y, a, tilt=BURO)
            z.p(f"tray_set({103 + k % 2},2,0.18,0.12)", x, y, a, 0.303, solid=False)
        else:
            z.p(f"tire_stack(1,{k})", x, y, 0)
    z.p("wood_pile(1.8,0.8,9)", fx + 5.9, fy + 2.6, 80)
    z.p("po.drum(seed=4)", fx - 5.6, fy + 3.1)
    z.p("po.drum(seed=5)", fx - 6.25, fy + 3.0)
    z.p("fo.jerry_can(seed=2)", fx - 5.4, fy + 3.75, 30)
    z.p("fa.bucket(seed=1)", fx + 4.0, fy - 1.0)
    z.trash(fx + 4.4, fy + 1.3, 6, 6)
    z.trash(fx - 4.2, fy - 2.7, 7, 5)
    z.trash(fx - 1.6, fy + 4.6, 5, 4)
    # serie de focos de farol a farol
    H = 3.25
    F = [(29.6, 11.0), (42.4, 11.0), (42.4, 22.4), (29.6, 22.4)]
    for k in range(4):
        a, b = F[k], F[(k + 1) % 4]
        m = ((a[0] + b[0]) / 2 * 0.86 + fx * 0.14, (a[1] + b[1]) / 2 * 0.86 + fy * 0.14)
        del m
        z.lights([(a[0], a[1], H - 0.45), (b[0], b[1], H - 0.45)], 9, 20 + k)


# =========================================================================================================== carpa comedor
def comedor(cx):
    ex = campo(cx, "carpa", ZP)
    ex.p("pc.carpa_comedor(1)", 21.0, 28.5, 90, solid=False)
    for y in (-pc.CL / 2 + 0.25, -pc.CL / 6, pc.CL / 6, pc.CL / 2 - 0.25):       # horcones
        for x in (-pc.CW / 2, 0, pc.CW / 2):
            cx.solids.append(("carpa/horcón", [(21 + x - 0.09, 28.5 + y - 0.09), (21 + x + 0.09, 28.5 + y - 0.09), (21 + x + 0.09, 28.5 + y + 0.09), (21 + x - 0.09, 28.5 + y + 0.09)], ZP, 2.2))
    z = Zone(cx, "comedor", _T(0, 0, ZP), group="Camp", obra=True)
    T = [(19.55, 25.0, 1, "ec.door_table(1,'trestle')", 0.776), (22.45, 25.1, -1, "cp.folding_table(1.8,seed=1)", 0.742), (19.55, 27.9, -1, "cp.folding_table(1.8,seed=2)", 0.742), (22.45, 28.1, 2, "ec.door_table(2,'trestle')", 0.776)]
    for k, (x, y, a, s, zt) in enumerate(T):
        z.p(s, x, y, 90 + a)
        z.p(f"tray_set({41 + k},{5 + k % 3},1.6,0.5)", x, y, 90 + a, zt, solid=False)
        for s_ in (-1, 1):
            if (k + (s_ > 0)) % 3 == 2:
                for d in (-0.45, 0.45):
                    z.p(f"em.school_chair({(k + (d > 0)) % 2})", x + s_ * 0.80, y + d, 90 * s_ + z.r.uniform(-12, 12))
            else:
                z.p(f"ec.block_bench(1.9,{k % 3})", x + s_ * 0.76, y, 90 + z.r.uniform(-1.5, 1.5))
    # cocina de campaña en la cabecera norte
    z.p("ec.door_table(3,'drums')", 19.65, 31.9, 0)
    z.p("tray_set(51,8,1.8,0.6)", 19.65, 31.9, 0, 0.919, solid=False)
    z.p("cp.folding_table(1.8,seed=3)", 22.6, 32.0, 0)
    z.p("ut.camp_stove(1)", 22.2, 32.0, 10, 0.742, solid=False)
    z.p("ut.camp_stove(2)", 22.95, 32.05, -5, 0.742, solid=False)
    z.p("cs.water_dispenser()", 23.55, 30.6, -90)
    z.p("fa.sack_pile(8,seed=1)", 19.0, 33.3, 0)
    z.p("st.crate_stack(seed=1)", 20.55, 33.2, 6)
    z.p("st.bottle_crate(seed=1)", 23.3, 33.1, 5)
    z.p("st.bottle_crate(seed=2)", 23.3, 33.1, -4, 0.252)
    z.p("st.bottle_crate(seed=3)", 22.75, 33.2, 10)
    z.p("fa.bucket(seed=3)", 21.6, 33.0)
    z.p("cs.trash_bin(seed=2)", 18.55, 23.4)
    z.p("ut.backpack(0,'canvas')", 23.45, 26.6, -80, auto=0.9)
    z.p("ut.duffel(1)", 18.5, 30.2, 80, auto=0.9)
    z.lights([(21.0, 23.2, 2.75), (21.0, 26.6, 2.80), (21.0, 30.4, 2.80), (21.0, 33.8, 2.75)], 10, 7)
    z.trash(21.0, 29.7, 6, 3)
    z.trash(20.6, 24.0, 4, 3)
    # corte de leña y fogón por fuera
    z.p("wood_pile(1.6,0.75,1)", 16.35, 30.6, 90)
    z.p("ec.burn_barrel(2)", 16.0, 27.0)
    z.p("fa.wheelbarrow(seed=2)", 15.9, 24.6, 100)


# =========================================================================================================== tiendas de dormir
TIENDAS = [(19.6, 13.6, 98, 1, "canvas"), (25.9, 9.9, 124, 2, "geotextile"), (45.9, 14.6, -98, 3, "canvas"), (45.2, 8.2, -132, 4, "wool_blue"), (47.0, 42.6, -40, 5, "canvas"), (17.6, 7.6, 110, 6, "burlap")]


def tiendas(cx):
    for k, (x, y, a, sd, m) in enumerate(TIENDAS):
        ZB = ZP if not (k == 4 or k == 5) else 0.0
        z = Zone(cx, f"tienda {k + 1}", _T(x, y, ZB) @ _Rz(a), group="Camp", obra=True)
        z.p(f"ec.patched_tent(4.0,3.0,2.2,{sd},mat='{m}')", 0, 0, 0, solid=False)
        z.p("ek.rug(2.6,1.9,%d)" % (sd % 3 + 1), 0, -0.2, 90, 0.001, solid=False) if k % 2 == 0 else None
        if k % 3 == 0:
            z.p(f"em.field_cot({k % 3 + 1},bag=True)", -0.78, 0.45, 2)
            z.p(f"em.field_cot({k % 3 + 2})", 0.78, 0.45, -3)
        else:
            z.p(f"em.sleeping_bag({k + 3})", -0.72, 0.35, 4, 0.055 if k % 2 == 0 else 0.002)
            z.p(f"em.field_cot({k % 3 + 1},bag=True)", 0.78, 0.45, -2)
        z.p(f"st.wood_crate(seed={k % 3 + 1})", 0.0, 1.45, 4, tilt=BURO)
        z.p(f"ut.lantern({k % 3})", 0.0, 1.45, 0, 0.303, solid=False)
        cx.solids.append((f"tienda {k + 1}/lona", [tuple((z.M @ V(q))[:2]) for q in ((-1.95, -2.0, 0), (1.95, -2.0, 0), (1.95, 2.6, 0), (-1.95, 2.6, 0))], ZB, 2.2))
        z.kit(1.0, -2.75, 0, k)
        z.lig(0, 0, 1.3)
        if k in (0, 3):
            z.p("cp.folding_chair(seed=2)", -1.25, -2.8, 150)
        z.trash(0.2, -3.4, 4, 2)


# =========================================================================================================== concha: el jefe
def escenario(cx):
    z = Zone(cx, "escenario", _T(0, 0, P.SZ), group="Camp")
    z.p("ek.rug(3.0,2.0,7)", 33.0, 53.4, 0, solid=False)
    z.p("ek.sofa(3)", 33.0, 55.0, 0)
    z.p("ek.sofa(4,2.0,'vinyl',False)", 30.35, 54.1, 56)
    z.p("pc.asiento_camion(1)", 35.45, 54.2, -52)
    z.p("st.wood_crate(seed=2)", 33.0, 53.3, 8, 0.008, tilt=BURO)
    z.p("tray_set(82,3,0.3,0.2)", 33.0, 53.3, 0, 0.312, solid=False)
    z.p("ek.wood_desk(3)", 36.6, 55.9, -28)
    z.p("tray_set(81,5,1.0,0.4)", 36.6, 55.9, -28, 0.761, solid=False)
    z.p("co.office_chair(seed=1)", 37.05, 56.7, 150) if False else None
    z.p("ut.radio_set(4,2)", 36.95, 55.75, 140, 0.761, solid=False)
    z.rack(30.0, 56.9, 32, 6, 5, 1)
    z.crates(31.25, 57.45, 14, 3, 0)
    z.p("ek.safe(2)", 35.05, 57.25, -12)
    z.p("ec.burn_barrel(2)", 28.75, 51.6)
    z.p("ec.burn_barrel(3)", 36.35, 50.85)
    z.p("wood_pile(0.9,0.5,3)", 28.1, 52.9, 80)
    z.p("fo.floodlight_tripod(seed=1)", 27.6, 54.4, 60)
    z.sw(30.6, 50.55, -8, 2.4, 5, 14)
    z.sw(35.0, 50.45, 5, 1.8, 4, 15)
    z.p("em.school_chair(2)", 31.6, 51.9, 170) if False else None
    z.p("tire_stack(3,2)", 38.85, 54.4)
    z.p("tire_stack(2,1)", 38.75, 53.4)
    z.p("ut.duffel(2)", 34.5, 56.0, 30, auto=0.9)
    z.p("ut.tote(1)", 37.7, 53.8, 80, auto=0.9)
    r, a0 = 6.05, 22
    z.lights([(33 + r * math.cos(math.radians(a)), 51.75, r * math.sin(math.radians(a))) for a in (180 - a0, 150, 120, 90)], 12, 31)
    z.lights([(33 + r * math.cos(math.radians(a)), 51.75, r * math.sin(math.radians(a))) for a in (90, 72)], 3, 32)
    z.lig(33, 53.5, 3.0)
    z.trash(34.6, 52.2, 6, 6)
    z.trash(29.6, 53.0, 5, 5)
    z.debris(36.8, 52.6, 14, 0.9)
    z.p("er.loose_bricks(1.4,1.0,16,3)", 37.9, 51.9, 30, solid=False) if False else None
    z.p("er.plaster_crumbs(1.7,0.8,40,1)", 37.2, 53.0, 30, solid=False)
    z.paper(32.2, 51.5, 2.0, 1.2, 12, 4)
    # telón de cobijas en la boca, del lado roto
    for k, (x, w, h, m, zz) in enumerate(((27.95, 1.5, 2.1, "wool_red", 2.55), (37.75, 1.6, 2.3, "canvas", 2.65))):
        z.p(f"pb.tela_columna({w},{h},{k + 12},'{m}')", x, 52.0, 0, zz, solid=False)


def ala_jefe(cx):
    x0, x1, y0, y1 = P.WINGS["jefe"]
    z = Zone(cx, "cuarto del jefe", _T(x0 + 0.18, y0 + 0.18, P.WZ), x1 - x0 - 0.36, y1 - y0 - 0.36, techo=P.WH - 0.14 - P.WZ)
    L, W = z.LU, z.LV
    z.p("ek.rug(3.0,2.0,7)", 2.0, 2.85, 90, solid=False)
    z.p("pallet_bed(2,1)", 1.02, W - 1.08, 0)
    z.p("ek.wood_desk(1)", L - 0.62, 2.55, -90)
    z.p("co.office_chair(seed=1)", L - 1.62, 2.50, 80) if False else None
    z.p("cp.folding_chair(seed=2)", L - 1.55, 2.6, 82)
    z.p("papers(9,5,0.5,0.35)", L - 0.62, 2.35, -90, 0.770, solid=False)
    z.p("ut.desk_lamp(1)", L - 0.40, 3.05, 200, 0.770, solid=False)
    z.p("ar.pistol(seed=2)", L - 0.72, 2.85, 200, 0.786, solid=False, g="Cargo", tilt=_Rx(90))
    z.p("ek.wall_map(1.5,1.05,3)", L - 0.003, 2.6, -90, 1.22, solid=False)
    z.p("ek.bookcase(1)", L - 0.175, 4.35, -90)
    z.p("ep.armario(1)", 3.25, W - 0.012, 0)
    z.p("ek.safe(2)", 0.32, 2.45, 90)
    z.p("LK(3,2,'ammo')", 0.012, 1.25, 90)
    z.p("ek.sofa(5,2.0,'fabric')", 2.35, W - 0.50, 0) if False else None
    z.p("ar.vest(seed=3)", 2.75, 0.004, 180, 1.80)
    z.p("ut.boots(1)", 2.10, 4.30, 160, auto=0.6)
    z.p("ut.duffel(1)", 0.42, 3.05 + 0.1, 84, auto=0.6)
    z.bulb(2.3, 2.6, 0.62)
    z.trash(2.6, 1.9, 3, 2)
    z.p("ut.lantern(1)", 0.32, 2.45, 0, 0.68, solid=False)
    z.gun(L - 0.66, 1.95, 75, 0.768, "carbine", 302)


def ala_municion(cx):
    x0, x1, y0, y1 = P.WINGS["municion"]
    z = Zone(cx, "bodega de munición", _T(x0 + 0.18, y0 + 0.18, P.WZ), x1 - x0 - 0.36, y1 - y0 - 0.36, techo=P.WH - 0.14 - P.WZ, group="Cargo")
    L, W = z.LU, z.LV
    z.p("mu.crate_pallet(6,seed=1)", 0.70, 4.45, 90)
    z.p("mu.crate_pallet(6,seed=2)", 0.70, 3.00, 90)
    for k in range(3):
        z.p(f"mu.shell_pallet(seed={k + 1})", 1.75 + 0.85 * k, W - 0.24, 0)
    z.crates(L - 0.28, 3.95, 90, 5, 0)
    z.crates(L - 0.72, 3.95, 90, 4, 1)
    z.p("LK(6,3,'ammo')", L - 0.012, 2.35, -90, g="Furniture")
    z.p("cp.shelving(1.8,seed=2)", 0.012, 1.20, 90, g="Furniture")
    z.p("fa.workbench(seed=2)", 2.45, 2.95, 90, g="Furniture") if False else None
    z.p("cl.kitchen_table(seed=3)", 2.30, 3.05, 90, g="Furniture")
    for k in range(6):
        z.p(f"mu.cardboard_ammo_box(seed={k % 3})", 2.12 + 0.085 * (k % 3), 3.42 + 0.122 * (k // 3), 90 + (k * 37 % 5) - 2, 0.862, solid=False)
    for k in range(5):
        z.p("ar.magazine(seed=1)", 2.12 + 0.095 * k, 2.78, (k * 29 % 9) - 4, 0.874, solid=False, tilt=_Rx(90))
    z.cans([(1.42, 2.25, 85, 0), (1.42, 2.02, 92, 0), (1.42, 2.14, 88, 0.203), (3.25, 4.35, 0, 0), (3.25, 4.15, 6, 0)])
    z.p("ar.hard_case(seed=1)", 1.75, 0.95, 90, 0.0)
    z.p("ar.hard_case(seed=2)", 1.74, 0.95, 86, 0.17, solid=False)
    z.board(1.30, 0.004, 180, 1.5, 0.9, 1.15, [("AMMO LEDGER", 0.075, -0.62, 0.74), ("RIFLE  1420", 0.06, -0.62, 0.54), ("SHOT  310", 0.06, -0.62, 0.38), ("NO SMOKING", 0.07, -0.62, 0.16)], seed=9)
    z.p("cp.extinguisher_station(seed=1)", 3.95, 0.012, 180, solid=False, g="Furniture")
    z.bulb(2.4, 2.6, 0.60)
    z.trash(2.9, 1.7, 3, 1)


def bodega_gradas(cx):
    """Bodega curva bajo las gradas: el pasillo va por el lado alto, lo pesado se mete bajo los peldaños."""
    z = Zone(cx, "bodega de gradas", _T(0, 0, 0.055), group="Cargo")

    def q(a, r):
        return P.GC[0] + r * math.cos(math.radians(a)), P.GC[1] + r * math.sin(math.radians(a))
    z.p("ec.bar_gate(1.24,2.02,3,leaves=1,open_deg=(76,))", P.GC[0], P.GC[1] - 13.42, 0, 0.0, solid=False, g="Fence")
    for k, a in enumerate((246.0, 250.0, 254.0, 258.0, 262.0)):
        z.crates(*q(a, 10.86), a + 90, 3, k)
    for k, a in enumerate((277.5, 281.5)):
        z.p(f"fa.sack_pile(8,seed={k + 1})", *q(a + 1.2 * k, 11.0), a + 1.2 * k + 90, g="Camp")
    for k, a in enumerate((288.0, 291.2, 294.4)):
        z.p(f"po.drum(seed={k + 2})", *q(a, 11.55), 30 * k, g="Camp")
    for k in range(5):
        z.p(f"fo.jerry_can(seed={k % 2 + 1})", *q(244.6 + 0.9 * k + 0.0, 11.85), 244.6 + 0.9 * k + 180, g="Camp")
    z.p("cp.shelving(1.8,seed=1)" if False else "ec.block_bench(1.9,1)", *q(254, 13.05), 254 - 90, g="Camp")
    z.p("st.crate_stack(seed=1)", *q(283.5, 13.05), 283.5 - 90, g="Camp")
    z.p("cp.folding_chair(seed=2)", *q(262.5, 12.9), 262.5 - 70, g="Camp")
    z.p("ut.lantern(2)", *q(254, 13.05), 0, 0.42, solid=False, g="Camp")
    z.p("ut.tote(1)", *q(290.5, 12.95), 290.5 - 90, g="Camp")
    z.p("ut.tote(2)", *q(290.5, 12.95), 290.5 - 86, 0.372, solid=False, g="Camp")
    z.p("fa.ladder(3.0,seed=1)", *q(296.8, 12.3), 20, 0.0, solid=False, g="Camp", tilt=_Rx(90) @ _T(0, 0, 0)) if False else None
    for a in (250, 270, 290):
        z.lig(*q(a, 12.6), 1.9)
    pts = [q(a, 13.28) for a in np.linspace(243, 297, 9)]
    z.p(f"ut.cable_run({[(round(x, 3), round(y, 3), 2.34) for (x, y) in pts]}, 2, 0.05, 22)", 0, 0, 0, solid=False, g="Wire")
    for a in (250, 262, 278, 290):
        x, y = q(a, 12.75)
        z.raw(lambda t, x=x, y=y: _at(t, _T(x, y, 2.34), lambda m: idr.ceiling_bulb(m, z.r, 0.28)))
    z.trash(*q(268, 12.4), 4, 2)


def gradas(cx):
    """Lo que hay en las gradas: tirador arriba, cobijas, botellas y sillas."""
    def zona(k):
        return Zone(cx, f"grada {k + 1}", _T(0, 0, P.GDZ * (k + 1)), group="Camp")

    def q(a, r):
        return P.GC[0] + r * math.cos(math.radians(a)), P.GC[1] + r * math.sin(math.radians(a))
    top = zona(5)
    for k, a in enumerate((250.5, 289.5)):
        top.sw(*q(a, 13.30), a + 90, 2.4, 6, 30 + k)
    top.p("em.school_chair(1)", *q(251, 12.55), 251 + 90 + 180, solid=False) if False else None
    top.p("ar.rifle(seed=302,kind='dmr')", *q(250, 13.22), 250, 0.62, solid=False, g="Cargo", cae=True)
    for (k, a, sd) in ((1, 244, 1), (2, 262, 2), (3, 283, 3), (1, 296, 4), (4, 256, 5), (3, 236, 2), (0, 281, 1)):
        zona(k).p(f"FB({sd})", *q(a, P.GR0 + P.GDR * (k + 0.55)), a + 90, 0.0, solid=False)
    zona(2).p("ut.backpack(1,'paint_od')", *q(266, P.GR0 + P.GDR * 2.65), 266 - 90)
    zona(1).p("st.wood_crate(seed=3)", *q(251, P.GR0 + P.GDR * 1.5), 251 + 90, tilt=BURO)
    zona(1).p("tray_set(104,2,0.18,0.12)", *q(251, P.GR0 + P.GDR * 1.5), 251, 0.303, solid=False)
    zona(0).p("ut.duffel(2)", *q(288, P.GR0 + P.GDR * 0.55), 288 + 90)
    zona(3).p("tire_stack(1,2)", *q(300, P.GR0 + P.GDR * 3.45), 0)
    for (k, a) in ((0, 262), (2, 274), (4, 286), (3, 249)):
        zona(k).trash(*q(a, P.GR0 + P.GDR * (k + 0.5)), 2, 2)
