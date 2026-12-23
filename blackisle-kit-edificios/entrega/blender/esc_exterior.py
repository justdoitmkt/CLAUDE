"""esc_exterior.py — ESC_1: esquina derrumbada, fachada tapiada, pórtico fortificado, azotea y cerca de chatarra.

Usa el mismo Ctx / Zone de esc_dress (choques, instancias). Coordenadas de planta: x 0..45,36, y = 0 en la fachada principal."""
import math

import numpy as np
from mathutils import Vector

import esc_builder as E
import esc_dress as D
from kit import cladding as cl
from kit import escuela_ruina as er
from kit.common import MB, rng
from kit.escuela import _Rx, _Ry, _Rz, _T

PI = math.pi
W, B, F, Z1, Z2, ZR, YG = E.W, E.B, E.F, E.Z1, E.Z2, E.ZR, E.YG
PX = (E.PX0 + 0.20, 6 * B, 7 * B, 8 * B, E.PX1 - 0.20)       # columnas del pórtico


# ------------------------------------------------------------------------------------------------------------- derrumbe
def derrumbe(cx):
    z = D.Zone(cx, "derrumbe", _T(0, 0, 0), group="Damage")
    # varilla en todo el contorno de las dos losas
    z.raw(lambda t: er.slab_rebar(t, E.hole_slab, 12 * B - 0.3, W - 0.32, 0.32, 6.6, Z2, E.SL, seed=3, hang=0.26,
                                  keep=lambda x, y: x < W - 0.33 and y > 0.33 and not E.hole_slab(x, y), chunks=2))
    z.raw(lambda t: er.slab_rebar(t, E.hole_roof, 12 * B, W + 0.33, -0.33, 5.4, ZR, E.SL, seed=8, hang=0.42,
                                  keep=lambda x, y: x < W + 0.33 and y > -0.33 and not E.hole_roof(x, y), chunks=3))
    # columnas y trabes que tronaron
    z.p("er.stub(0.399,0.399,0.52,8,0.95,2,'concrete')", W - 0.15, 0.15, 0, Z2 + 2.03, solid=False)
    z.p("er.stub(0.299,0.399,0.36,8,0.75,5,'concrete')", 13 * B, 0.15, 0, Z2 + 0.88, solid=False)
    z.p("er.stub(0.249,0.359,0.34,6,0.75,3)", 13 * B, 5.58, 0, Z2 - E.SL - 0.18, solid=False, tilt=_Rx(90))
    z.p("er.stub(0.249,0.359,0.34,6,0.85,7)", 13 * B, 4.38, 0, ZR - E.SL - 0.18, solid=False, tilt=_Rx(90))
    # la losa cayó en dos pedazos y quedó de rampa: tablones con travesaños encima y puntales debajo
    ys = np.arange(1.9, 3.95, 0.1)
    xh = min(next(x for x in np.arange(12 * B, W, 0.02) if E.hole_slab(x, y)) for y in ys) + 0.10
    yr = 2.92
    a1, a2 = math.radians(37), math.radians(33)
    z.p("er.slab_panel(2.6,2.1,seed=1)", xh, yr, 0, Z2 - 0.03, solid=False, tilt=_Ry(37))
    x2, z2 = xh + 2.6 * math.cos(a1) - 0.02, Z2 - 0.03 - 2.6 * math.sin(a1) - 0.09
    z.p("er.slab_panel(2.6,2.0,seed=2)", x2, yr + 0.06, 3, z2, solid=False, tilt=_Ry(33))
    x3, z3 = x2 + 2.6 * math.cos(a2), z2 - 2.6 * math.sin(a2)
    p0, p1 = Vector((xh - 0.06, 0, Z2 + 0.012)), Vector((x3 - 0.10, 0, z3 + 0.075))
    L = (p1 - p0).length
    an = math.degrees(math.atan2(p0.z - p1.z, p1.x - p0.x))
    z.p(f"er.plank_ramp({L:.2f},0.66,0.36,1)", p0.x, yr - 0.42, 0, p0.z, solid=False, tilt=_Ry(an))
    xp = xh + 1.05
    hp = Z2 - 0.03 - (xp - xh) * math.tan(a1) - 0.14 / math.cos(a1) - 0.036 - Z1
    for k, y in enumerate((yr - 0.56, yr + 0.54)):
        z.p(f"er.prop({hp:.3f},{k + 1},0.95)", xp, y, 90, Z1, solid=False)
    cx.solids.append(("derrumbe/rampa", [(xp - 0.5, yr - 1.1), (W - 0.2, yr - 1.1), (W - 0.2, yr + 1.1), (xp - 0.5, yr + 1.1)], Z1, Z2 - 0.4))
    z.p("er.rubble(1.45,80,3,22)", x2 + 0.75, yr + 0.05, 40, Z1, solid=False)
    z.p("er.rubble(1.0,44,4,16)", W - 1.35, 5.0, 100, Z1, solid=False)
    z.p("er.fallen_beam(2.3,seed=1)", W - 2.9, 5.15, 24, Z1 + 0.02, solid=False)
    # afuera: el talud de la esquina, con trabe, pretil y ventana encima
    z.p("er.rubble(2.35,165,1,64)", W + 1.35, 1.7, 0, 0, solid=False)
    z.p("er.rubble(1.45,80,2,34)", W - 1.9, -1.25, 200, 0, solid=False)
    z.p("er.fallen_beam(1.9,seed=2)", W + 2.7, 0.2, -38, 0.42, solid=False, tilt=_Ry(17) @ _Rx(12))
    z.p("er.slab_panel(1.7,1.25,0.14,4,'slab_worn','wall_cream')", W + 0.75, 3.3, 24, 1.25, solid=False, tilt=_Ry(33) @ _Rx(-6))
    z.p("er.slab_panel(1.35,0.95,0.14,5,'slab_worn','wall_cream')", W - 1.6, -0.75, 250, 0.98, solid=False, tilt=_Ry(36) @ _Rx(5))
    z.p("es.steel_window(2.3,1.6,6,4,seed=31,broken=0.95,sheet=0.0,sill=False)", W + 2.2, 3.6, 62, 0.40, solid=False, tilt=_Rx(-66))
    for (x, y, a, k) in ((W + 4.3, 3.4, 30, 1), (W + 3.9, -1.4, 100, 2), (W - 4.6, -1.8, 10, 3), (W + 2.6, 5.4, 70, 1), (W - 0.4, -3.4, 160, 2)):
        z.p(f"er.loose_bricks(2.2,1.6,30,{k})", x, y, a, 0, solid=False)
    z.p("er.loose_bricks(1.5,0.8,16,4)", 39.9, 0.80, 0, Z2 + 0.001, solid=False, g="Upper")
    z.p("er.loose_bricks(1.6,1.2,18,5)", 39.7, 4.9, 60, Z1 + 0.001, solid=False)


# --------------------------------------------------------------------------------------------------------------- fachada
def _tapia(kind, w, h):
    w, h = round(w, 2), round(h, 2)
    k, sd = kind[0], int(kind[1:])
    if k == "t":
        return f"ec.window_boards({w},{h},{sd})"
    if k == "r":                                              # con aspillera
        return f"ec.window_boards({w},{h},{sd},slit=(0.62,0.80))"
    if k == "l":
        return f"er.sheet_boards({w},{h},{sd})"
    return f"ec.steel_plates({w},{h},{sd},(0.66,0.80))"


# tapiado por módulo: t tablas, r tablas con aspillera, l lámina, p placa de acero con mirilla, . herrería a la vista
TAP = {
    (1, "f"): {1: "l2", 2: "r1", 3: "l1", 4: "t2", 9: "r2", 10: "p1", 11: "l1", 12: "."},
    (2, "f"): {1: ".", 2: "t1", 3: ".", 4: ".", 5: "p1", 6: ".", 7: "p2", 8: ".", 9: "t2", 10: ".", 11: "r1"},
    (1, "w"): {0: "t1", 1: "l1", 3: "r1", 4: ".", 5: "l2", 6: "t2", 7: "p1", 8: "l1", 11: "."},
    (2, "w"): {0: ".", 1: "t1", 3: ".", 4: "t2", 5: ".", 6: ".", 7: "l1", 8: "."},
    (1, "e"): {1: "l1", 3: "p1", 4: "p2", 5: "r1", 6: "t1", 7: "l2", 8: "t2"},
    (2, "e"): {1: ".", 3: ".", 4: "t1", 5: ".", 6: "p1", 7: "p2", 8: "l1"},
    (1, "b"): {0: "t1", 1: "l1", 12: "t2", 13: "l2"},
    (2, "b"): {0: ".", 1: "t1", 12: ".", 13: "."},
}


def _lado(o):
    (ax, ay), (bx_, by) = o["a"], o["b"]
    if ay == by:
        return ("f", int((ax + bx_) / 2 / B)) if ay == 0 else ("b", int((ax + bx_) / 2 / B))
    ys = [0.0, 4.0, F] + E.YJ + [YG]
    y = (ay + by) / 2
    return ("w" if ax == 0 else "e"), next(k for k in range(len(ys) - 1) if ys[k] < y < ys[k + 1])


def fachada(cx):
    z = D.Zone(cx, "fachada", _T(0, 0, 0), group="Fence")
    for o in E.OPS_EXT:
        if o["code"] not in ("W", "w", "H"):
            continue
        side, k = _lado(o)
        kind = TAP.get((o["lv"], side), {}).get(k, ".")
        if kind == ".":
            continue
        u0, u1, v0, v1 = o["op"]
        spec = _tapia(kind, u1 - u0, v1 - v0)
        cx.put(spec, cx.mk(spec), o["M"] @ _T((u0 + u1) / 2, -0.001, v0 + (0.10 if kind[0] in "trl" else 0.0)), "Fence")
        cx.n += 1
    for k, q in enumerate(E.BARE):                            # cascotes de aplanado al pie de cada desconchón
        c = q["M"] @ Vector(((q["u0"] + q["u1"]) / 2, 0, 0))
        out = q["M"].to_3x3() @ Vector((0, -1, 0))
        n = q["lv"] == 1
        if (not n and k % 2) or (abs(c.y) < 0.3 and PX[0] - 0.6 < c.x < PX[4] + 0.6) or (c.y > E.YG - 0.5 and not n):
            continue
        z.p(f"er.plaster_crumbs({1.7 if n else 1.2},{0.5 if n else 0.8},{40 if n else 26},{k % 3 + (0 if n else 3)},'{'wall_brick' if n else 'wall_cream'}')",
            c.x + out.x * 0.02, c.y + out.y * 0.02, math.degrees(math.atan2(out.x, -out.y)), 0.0, solid=False, g="Damage")
    # letras de la escuela sobre el pretil, encima del pórtico
    z.p("er.sign_letters('PUBLIC SCHOOL',0.72,0.04,0.17,(8,),(10,))", 7 * B, 0.0, 0, ZR + 0.34, solid=False, g="Shell")
    # bajadas pluviales con su gárgola
    for k, (x, y, a) in enumerate(((0.62, 0.0, 0), (10 * B - 0.36, 0.0, 0), (0.0, 7.55, -90), (0.0, 23.0, -90), (0.0, YG - 0.75, -90),
                                   (W, 7.55, 90), (W, 23.0, 90), (W, YG - 0.75, 90))):
        z.p("er.scupper()", x, y, a, ZR + 0.012, solid=False, g="Roof")
        z.p(f"cc.downpipe((0,-0.078,{ZR - 0.29:.2f}),(0,-0.066,0.0),wall_offset=0.066,seed={k % 2 + 1},mat='metal_paint',fault='{('none', 'missing')[k % 3 == 1]}')",
            x, y, a, 0, solid=False, g="Shell")
    # instalación improvisada: cable de columna a columna, bajando a la planta de luz
    pts = [(i * B, -0.075, 3.86) for i in range(9, 14)]
    z.raw(lambda t: t.join(D.ut.cable_run(pts, 3, 0.22, 21)), "Shell")
    pts2 = [(i * B, -0.075, 3.86) for i in range(1, 6)]
    z.raw(lambda t: t.join(D.ut.cable_run(pts2, 2, 0.20, 22)), "Shell")
    portico(cx)


def portico(cx):
    z = D.Zone(cx, "portico", _T(0, 0, 0), group="Fence")
    yc = E.PY + 0.20
    z.p("fo.sandbag_wall(2.80,7,seed=3)", PX[0] + 0.19, yc, 0, Z1)
    z.p("ec.bar_gate(2.86,2.30,2,2,(96,86))", (PX[1] + PX[2]) / 2, yc - 0.02, 0, Z1, solid=False)
    z.p("ec.scrap_wall(2.90,2.30,4,False,front='plate')", (PX[2] + PX[3]) / 2, yc, 0, Z1)
    z.p("fo.sandbag_wall(2.95,5,seed=6)", PX[3] + 0.20, yc, 0, Z1)
    for (x, a) in ((E.PX0 + 0.02, 90), (E.PX1 - 0.02, 90)):   # costados del pórtico
        z.p("ec.scrap_wall(2.55,1.75,2,False,front='low')", x + (0.05 if x < 20 else -0.05), -1.50, a if x > 20 else -a, Z1, solid=False)
    # pupitres volcados y encimados de barricada, como en la referencia: giro = (rx, ry); dz > 0: patas arriba sobre otro
    M = {k: cx.mk(f"em.school_desk({k})") for k in range(3)}
    M.update({f"s{k}": cx.mk(f"em.school_chair({k})") for k in range(2)})
    for (k, x, y, a, rx, ry, dz) in (
            (0, 13.2, -4.35, 14, 0, 90, 0), (1, 14.15, -4.55, -38, 96, 0, 0), (2, 15.05, -4.30, 62, 0, -88, 0), (0, 14.0, -5.45, 25, 0, 0, 0), (1, 15.0, -5.55, -12, 0, 90, 0),
            (2, 15.95, -5.20, 40, -84, 0, 0), (1, 14.03, -5.42, 34, 180, 0, 1.0), ("s0", 16.35, -4.45, 70, 88, 0, 0), ("s1", 13.15, -5.40, 210, 0, 92, 0),
            (0, 24.5, -4.60, -20, 0, -90, 0), (2, 25.45, -4.75, 48, 94, 0, 0), (1, 26.35, -4.55, -70, 0, 0, 0), (0, 25.05, -5.75, 18, -88, 0, 0), (2, 26.0, -5.60, -35, 0, 90, 0),
            (0, 26.32, -4.58, -84, 180, 0, 1.0), ("s0", 27.2, -5.35, 200, 0, 88, 0), ("s1", 24.1, -5.65, 120, -90, 0, 0)):
        R = _Rx(rx) @ _Ry(ry)
        kind = f"em.school_chair({k[1]})" if isinstance(k, str) else f"em.school_desk({k})"
        if not dz:
            z.p(kind, x, y, a, 0.0, solid=False, tilt=cx.tumba(kind, R), g="Camp")
        else:                                                 # el de encima cae hasta trabarse con los de abajo
            z.p(kind, x, y, a, dz - min((R @ v.co).z for v in M[k].bm.verts), solid=False, tilt=R, g="Camp", cae=dz)
    for (u0, u1, v) in ((12.75, 16.7, -4.9), (23.85, 27.6, -5.15)):
        cx.solids.append(("portico/barricada", [(u0, v - 0.95), (u1, v - 0.95), (u1, v + 0.95), (u0, v + 0.95)], 0.0, 0.9))
    z.p("fo.sandbag_wall(2.4,4,seed=12)", 23.6, -6.7, 4, 0)
    z.p("fo.sandbag_wall(2.4,4,seed=2)", 16.4, -6.9, -5, 0)
    # planta de luz y combustible, junto a la entrada
    g = D.Zone(cx, "planta", _T(0, 0, 0), group="Camp")
    g.p("fo.tactical_generator(seed=2)", 31.0, -1.45, 0)
    for k, (x, y) in enumerate(((33.30, -0.70), (33.98, -0.74), (33.62, -1.42))):
        g.p(f"po.drum(seed={(2, 3, 6)[k]})", x, y, 0)
    g.p("st.crate_stack(seed=1)", 35.2, -0.85, 0)
    g.p("tire_stack(3,5)", 36.4, -0.9)
    g.p("tire_stack(1,2)", 35.6, -2.0)
    g.p("tire_stack(1,4)", 11.7, -4.9)
    for k in range(3):
        g.p(f"fo.jerry_can(seed={k % 2 + 1})", 32.35 + 0.02 * k, -1.9 - 0.36 * k, 90 + 6 * k)
    g.p("wood_pile(1.6,0.75,3)", 11.2, -0.62, 180)
    g.p("st.crate_stack(seed=1)", 8.6, -0.8, 10)
    g.p("po.drum(seed=3)", 7.6, -0.75)
    g.p("fo.light_tower(seed=1)", 9.2, -7.4, 20)
    # sobre la losa del pórtico: reflectores y cajas
    t = D.Zone(cx, "losa_portico", _T(0, 0, 3.74), group="Camp")
    t.p("fo.floodlight_tripod(seed=2)", 18.0, -2.2, 10)
    t.p("fo.floodlight_tripod(seed=2)", 27.6, -2.2, -12)
    t.p("st.wood_crate(seed=2)", 22.4, -2.4, 6, tilt=D.BURO)
    t.p("st.wood_crate(seed=1)", 23.0, -2.35, -8, tilt=D.BURO)
    t.p("st.wood_crate(seed=3)", 22.7, -2.38, 3, 0.304, solid=False, cae=True)
    t.p("tire_stack(1,3)", 24.1, -2.1)


# --------------------------------------------------------------------------------------------------------------- azotea
def vigia(seed=1):
    """Puesto de vigía: dos módulos de andamio, plataforma con parapeto de sacos en tres lados, postes, lona y lámina al costado."""
    mb = MB()
    for y in (-0.80, 0.80):
        mb.join(D.ec.scaffold(1, seed=seed + (y > 0), rail=False, ladder=y > 0), _T(0, y, 0))
    zt = 2.09 + 0.024
    hx, hy = 1.12, 1.52
    fo = D.fo
    mb.join(fo.sandbag_wall(2.24, 5, seed=5), _T(-hx, -hy + 0.17, zt))
    mb.join(fo.sandbag_wall(2.45, 5, seed=7), _T(-hx + 0.17, -hy + 0.36, zt) @ _Rz(90))
    mb.join(fo.sandbag_wall(2.45, 5, seed=9), _T(hx - 0.17, -hy + 0.36, zt) @ _Rz(90))
    P = []
    for k, (x, y, h) in enumerate(((-hx - 0.05, -hy - 0.05, 4.15), (hx + 0.05, -hy - 0.05, 4.05), (hx + 0.05, hy + 0.05, 4.45), (-hx - 0.05, hy + 0.05, 4.50))):
        D.ec.wood(mb, (x, y, 0.0), (x, y, h), 0.085, 0.085, "wood_grey", up=(0, 1, 0), seed=seed + 40 + k)
        P.append(Vector((x * 1.10, y * 1.08, h + 0.01)))
        for zz in (0.62, 1.75):                               # amarre de alambre al marco
            mb.tube([(x + 0.052 * math.cos(a), y + 0.052 * math.sin(a), zz + 0.004 * a) for a in np.linspace(0, 6 * PI, 60)], 0.0016, seg=8, mat="galvanized", caps=False)
    D.ec.tarp(mb, P, sag=0.20, seed=seed + 3, guys=(None,) * 4)
    # costado: dos largueros clavados por fuera de los postes y la lámina atornillada a ellos
    xr = hx + 0.05 + 0.0425 + 0.019
    for k, zz in enumerate((zt + 0.80, zt + 1.62)):
        D.ec.wood(mb, (xr, -hy - 0.16, zz), (xr, hy + 0.16, zz + 0.02), 0.089, 0.038, "wood_grey", up=(1, 0, 0), seed=seed + 60 + k)
        for y in (-hy - 0.05, hy + 0.05):
            for q in (-0.018, 0.018):
                cl.nail(mb, (xr + 0.019, y + q, zz + 0.01 + q), (1, 0, 0), r=0.0046, seg=12)
    for k, y0 in enumerate((-1.52, -0.77, 0.0)):
        D.es.sheet(mb, _T(xr + 0.0295 + 0.0105 * (k % 2), y0, 0) @ _Rz(90) @ _Ry((-1.2, 0.8, 1.6)[k]), 0.82, zt + 0.66 + 0.04 * k, zt + (1.86, 1.95, 1.80)[k],
                   ("roof_metal", "galvanized", "roof_metal")[k], bend=0.012, seed=4 + k, screws=(0.16, 0.97))
    return mb


def azotea(cx):
    z = D.Zone(cx, "azotea", _T(0, 0, ZR), group="Roof")
    hx, hy = (E.HATCH[0] + E.HATCH[1]) / 2, (E.HATCH[2] + E.HATCH[3]) / 2
    z.p("er.hatch_open()", hx, hy, 0)
    p = D.Zone(cx, "subida", _T(0, 0, Z2), group="Upper")
    p.p("fa.ladder(4.62,2)", hx - 0.88, hy, -90, 0.0, solid=False, tilt=_Rx(-15))
    cx.solids.append(("subida/escalera", [(hx - 1.1, hy - 0.26), (hx + 0.45, hy - 0.26), (hx + 0.45, hy + 0.26), (hx - 1.1, hy + 0.26)], Z2, ZR - 0.2))
    # vigía sobre la entrada
    z.p("ex.vigia(1)", 17.9, 2.55, 0)
    v = D.Zone(cx, "vigia", _T(17.9, 2.55, ZR + 2.105), group="Roof")   # cara de arriba de los tablones
    v.p("em.school_chair(1)", 0.35, 0.05, 160, solid=False)
    v.p("ar.rifle(seed=302,kind='dmr')", -0.15, -0.755, -90, -0.0004, solid=False, g="Cargo", tilt=_Ry(-38))      # culata en el tablón, guardamanos en el saco
    v.cans([(-0.55, 0.75, 85, 0), (-0.55, 0.45, 95, 0)], solid=False)
    v.p("ut.handset(1)" if hasattr(D.ut, "handset") else "ut.radio_set(1,1)", 0.60, 0.70, 200, 0.0, solid=False)
    # agua, luz y radio
    z.p("sv.water_tank(1,'high','service')", 21.7, 5.3, 180)
    z.p("sv.water_tank(2,'high','service')", 3.4, 29.6, 90)
    z.p("sv.water_tank(1,'high','service')", 3.4, 32.3, 90)
    z.p("sv.water_tank(3)", 41.6, 33.2, -90)
    for k, (x, y) in enumerate(((30.3, 4.6), (31.45, 4.6), (32.6, 4.6), (30.3, 6.9), (31.45, 6.9))):
        z.p(f"ec.solar_panel({k % 2},24,{k == 3})", x, y, 0)
    z.p("st.wood_crate(seed=2)", 33.7, 6.55, 90, tilt=D.BURO)
    z.p("ek.car_battery(1)", 33.70, 6.42, 90, 0.303, solid=False)
    z.p("ek.car_battery(2)", 33.70, 6.68, 90, 0.303, solid=False)
    z.raw(lambda t: D.hb._mast(t, 28.0, 7.4, 0.0, H=5.6, ring=3.9, guy_r=1.7))
    cx.solids.append(("azotea/mastil", [(27.8, 7.2), (28.2, 7.2), (28.2, 7.6), (27.8, 7.6)], ZR, ZR + 5))
    z.p("sv.satellite_dish(1)", 26.2, 0.151, 180, 0.62)               # ménsula de muro: va en la cara interior del pretil
    z.raw(lambda t: t.join(D.ut.cable_run([(33.4, 6.4, 0.03), (31.0, 8.4, 0.022), (28.1, 8.7, 0.022), (hx + 0.62, hy + 0.1, 0.022)], 3, 0.0, 31, hook=False)))
    # puestos de tiro en las otras esquinas y sobre el patio
    z.p("fo.sandbag_ring(1.15,6,seed=4,opening_deg=95)", 2.2, 2.1, 45)
    z.p("em.school_chair(0)", 2.25, 2.1, 200, solid=False)
    z.p("fo.sandbag_ring(1.15,6,seed=4,opening_deg=95)", 2.2, YG - 2.2, -45)
    z.p("fo.sandbag_ring(1.15,6,seed=4,opening_deg=95)", W - 2.2, YG - 2.2, -135)
    z.p("fo.sandbag_wall(2.4,4,seed=2)", 36.8, 9.45, 180)
    z.p("em.school_chair(2)", 35.4, 8.5, 190)
    # lo que dejaron arriba: parches, tablones sobre las grietas, tendedero, llantas, sillas
    for k, (x, y, a) in enumerate(((8.2, 5.4, 12), (12.4, 7.4, 80), (37.4, 6.2, 60), (4.6, 17.2, 4), (5.4, 23.6, 95), (40.6, 18.4, 10), (41.2, 26.2, 88), (25.2, 3.0, 5))):
        z.p(f"er.felt_patch(2.4,1.0,{k % 3})", x, y, a, 0.0, solid=False)
    z.p("plank_pile(2.6,9,2)", 10.6, 3.0, 8)
    z.p("er.plank_ramp(3.4,0.62,0.42,3)", 38.6, 2.6, 78, 0.002, solid=False)
    z.p("tire_stack(3,1)", 13.4, 1.2)
    z.p("tire_stack(1,2)", 38.2, 8.0)
    z.p("st.crate_stack(seed=1)", 20.0, 1.0, 0)
    z.p("fa.pallet(seed=1)", 6.8, 34.4, 12)
    z.p("fa.pallet(seed=2)", 6.8, 34.4, 9, 0.122, solid=False)
    z.p("em.sleeping_bag(2)", 14.6, 5.4, 30)
    z.p("ut.lantern(1)", 15.6, 5.0, 0, solid=False)
    z.p("ut.boots(1)", 15.5, 5.6, 200)
    z.p("fo.jerry_can(seed=1)", 20.6, 7.0, 10)
    z.p("fo.jerry_can(seed=2)", 21.0, 7.1, -14)
    z.trash(16.0, 6.2, 5, 5)
    z.trash(3.6, 4.4, 4, 5)
    z.debris(39.6, 4.6, 12, 1.0)


# ------------------------------------------------------------------------------------------------------------- perímetro
FX0, FX1, FY0, FY1 = -6.4, W + 7.4, -12.4, E.YE + 5.2
GATE = (19.0, 24.2)


FRONT = ("none", "boards", "pallet", "plate", "bare", "low", "none", "door", "boards")


def perimetro(cx):
    z = D.Zone(cx, "cerca", _T(0, 0, 0), group="Fence")
    r = rng(77)

    def tramo(p, q, k0=0):
        d = Vector(q) - Vector(p)
        n = max(1, int(round(d.length / 3.06)))
        a = math.degrees(math.atan2(d.y, d.x))
        for i in range(n):
            c = Vector(p) + d * ((i + 0.5) / n)
            v = (k0 + i * 5 + i // 9) % 9                     # nueve tramos distintos: ninguno se repite a menos de 25 m
            z.p(f"ec.scrap_wall(3.0,{(2.2, 2.35, 2.05, 2.3, 2.15, 2.4, 2.1, 2.25, 2.0)[v]},{v + 1},{v % 2 == 0},front='{FRONT[v]}')", c.x, c.y, a, 0, solid=False)
            if r.random() < 0.42:                             # llantas recargadas o apiladas al pie, por fuera
                o = Vector((d.y, -d.x)).normalized() * 0.62
                w = d.normalized() * r.uniform(-0.8, 0.8)
                z.p(f"tire_stack({(1, 2, 1, 3)[int(r.integers(4))]},{int(r.integers(1, 4))})", c.x + o.x + w.x, c.y + o.y + w.y, r.uniform(0, 360), solid=False)
    tramo((FX0, FY0), (GATE[0] - 0.12, FY0))
    tramo((GATE[1] + 0.12, FY0), (FX1, FY0), 2)
    tramo((FX1, FY0), (FX1, FY1), 1)
    tramo((FX1, FY1), (FX0, FY1), 3)
    tramo((FX0, FY1), (FX0, FY0), 4)
    gx = (GATE[0] + GATE[1]) / 2
    for x in GATE:                                            # postes del portón
        z.raw(lambda t, x=x: D.ec.wood(t, (x, FY0, 0.0), (x, FY0, 2.95), 0.19, 0.19, "wood_grey", up=(0, 1, 0), seed=int(x)))
    z.p("ec.bar_gate(4.9,2.35,3,2,(78,8))", gx, FY0, 0, 0, solid=False)
    z.p("fo.sandbag_ring(1.15,6,seed=4,opening_deg=95)", GATE[1] + 2.1, FY0 + 2.3, 180)
    z.p("fo.sandbag_wall(3.0,5,seed=3)", GATE[0] - 4.3, FY0 + 1.9, 0)
    z.p("em.school_chair(1)", GATE[1] + 2.1, FY0 + 2.4, 20, solid=False, g="Camp")
    z.p("ec.burn_barrel(3)", GATE[0] - 1.3, FY0 + 3.2, 0, g="Camp")
    z.p("fo.concertina(8.0,0.75,1)", GATE[0] - 9.6, FY0 - 1.4, 0, -0.008, solid=False, g="Wire")
    z.p("fo.concertina(8.0,0.75,1)", GATE[1] + 1.6, FY0 - 1.4, 0, -0.008, solid=False, g="Wire")


ALL = [derrumbe, fachada, azotea, perimetro]
