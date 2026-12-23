"""kit/parque_base.py — PAR_1: obra de la banda. Torre de vigía de troncos, bomba de tambo, escalera marina, borde de llantas, mapa en la mesa y
telas colgadas entre columnas. Metros; origen al piso y al centro salvo que se diga otra cosa."""
import math

import numpy as np
from mathutils import Vector

from . import escuela as es
from . import escuela_campo as ec
from . import escuela_mob as em
from . import farm as fa
from . import fortif as fo
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx
from .parque import lathe
from .parque_campo import amarre, soga

PI = math.pi
V = Vector

TZ = 4.60                                        # piso de la torre
TX, TY = 1.22, 1.22                              # medio claro entre postes


def torre_vigia(seed=0):
    """Torre de vigía de 2,9 x 2,9 m y piso a 4,60: cuatro troncos, cruces de madera atornilladas y amarradas con mecate, viguetas, duela, parapeto
    de lámina, tabla y costales, techo de lona sobre horcones y escalera de mano por el lado norte (+Y). El frente vigilado es -Y."""
    mb = MB()
    rr = rng(seed)
    H = 7.05
    C = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    base = [V((sx * (TX + 0.20), sy * (TY + 0.20), -0.35)) for sx, sy in C]
    top = [V((sx * (TX - 0.02), sy * (TY - 0.02), H + (0.16 if sy > 0 else -0.04))) for sx, sy in C]
    eje = lambda k, z: base[k].lerp(top[k], (z - base[k].z) / (top[k].z - base[k].z))  # noqa: E731
    for k in range(4):
        fa.log_post(mb, base[k], top[k], 0.105, 0.082, "wood_grey", rng(seed + 10 + k), crook=0.010, checks=2)
    # largueros horizontales y cruces por cara (la cara norte lleva la escalera: solo travesaños)
    for f in range(4):
        i, j = f, (f + 1) % 4
        a0, b0 = eje(i, 0), eje(j, 0)
        o = V(((a0.y + b0.y) * 0, 0, 0))
        m = (a0 + b0) / 2
        o = V((m.x, m.y, 0)).normalized()
        for z in (0.85, 2.72):
            p, q = eje(i, z) + o * 0.118, eje(j, z + rr.uniform(-0.03, 0.03)) + o * 0.118
            d = (q - p).normalized()
            ec.wood(mb, p - d * 0.16, q + d * 0.16, 0.14, 0.042, "wood_worn", up=tuple(o), seed=seed + 20 + f * 3 + int(z))
            for e, k in ((p, i), (q, j)):
                es.hexbolt(mb, e + o * 0.021, o, 0.022, "galvanized")
        if f != 2:
            for (za, zb, off, s) in ((0.95, 2.62, 0.139, 0), (0.95, 2.62, 0.180, 1), (2.82, 4.30, 0.139, 1), (2.82, 4.30, 0.180, 0)):
                p, q = (eje(i, za), eje(j, zb)) if s == 0 else (eje(j, za), eje(i, zb))
                p, q = p + o * off, q + o * off
                d = (q - p).normalized()
                ec.wood(mb, p - d * 0.10, q + d * 0.10, 0.115, 0.036, "wood_grey" if s else "wood_worn", up=tuple(o), seed=seed + 40 + f * 5 + int(za * 2) + s)
                for e in (p, q):
                    es.hexbolt(mb, e + o * 0.018, o, 0.018, "galvanized")
    for k in range(4):                                       # mecate en los nudos
        for z in (0.98, 2.60, 4.18):
            c = eje(k, z)
            amarre(mb, c, (top[k] - base[k]).normalized(), 0.105 - 0.023 * (z + 0.35) / 7.4 + 0.010, w=0.085, r=0.0065, mat="burlap", seed=seed + k * 3 + int(z))
    # madrinas, viguetas y duela
    hx, hy = TX + 0.32, TY + 0.32
    for s in (-1, 1):
        y = s * (TY + 0.02 + 0.128)
        ec.wood(mb, (-hx, y, TZ - 0.040 - 0.14 - 0.095), (hx, y, TZ - 0.040 - 0.14 - 0.095), 0.055, 0.19, "wood_worn", up=(0, 0, 1), seed=seed + 60 + s)
    for k in range(5):
        x = -hx + 0.06 + (2 * hx - 0.12) * k / 4
        ec.wood(mb, (x, -hy, TZ - 0.040 - 0.07), (x, hy, TZ - 0.040 - 0.07), 0.05, 0.14, "wood_grey", up=(0, 0, 1), seed=seed + 70 + k)
    n = 15
    w = 2 * hy / n
    for k in range(n):
        y = -hy + w * (k + 0.5)
        xs = [(-hx, hx)]
        if y > hy - 0.86:                                    # hueco de la escalera, al norte
            xs = [(-hx, -0.34), (0.42, hx)]
        for a, b in xs:
            if any(abs(y - s * TY) < 0.17 for s in (-1, 1)):  # las duelas junto a los troncos llegan recortadas
                a, b = max(a, -TX + 0.125) if a < -1 else a, min(b, TX - 0.125) if b > 1 else b
            ec.wood(mb, (a + rr.uniform(-0.02, 0.02) * (a < -1), y, TZ - 0.020), (b + rr.uniform(-0.02, 0.02) * (b > 1), y, TZ - 0.020), w - 0.008, 0.038, ("wood_grey", "wood_worn")[int(rr.random() < 0.4)], up=(0, 0, 1), seed=seed + 90 + k)
    # parapeto: largueros por dentro de los troncos, tablas al frente y lámina en los costados
    ri = TX - 0.115
    for (a, b, o) in (((-ri, -TY + 0.10), (ri, -TY + 0.10), (0, 1)), ((-TX + 0.10, -ri), (-TX + 0.10, ri), (1, 0)), ((TX - 0.10, -ri), (TX - 0.10, ri), (-1, 0))):
        for z in (0.42, 1.02):
            ec.wood(mb, (a[0], a[1], TZ + z), (b[0], b[1], TZ + z), 0.09, 0.040, "wood_grey", up=(o[0], o[1], 0), seed=seed + 120 + int(z * 9 + a[0] * 5 + a[1] * 3 + 40))
    for k in range(9):
        x = -ri + 0.10 + (2 * ri - 0.2) * k / 8
        ec.wood(mb, (x, -TY + 0.063, TZ + 0.012 + rr.uniform(0, 0.05)), (x + rr.uniform(-0.01, 0.01), -TY + 0.063, TZ + rr.uniform(1.04, 1.22)), rr.uniform(0.17, 0.225), 0.024, ("wood_worn", "wood_grey", "wood_od")[k % 3], up=(0, 1, 0), seed=seed + 140 + k)
    for s in (-1, 1):
        for k, y0 in enumerate((-1.10, -0.38, 0.32)):
            M = _T(s * (TX - 0.064 + 0.010 * (k % 2)), y0 if s > 0 else y0 + 0.80, 0) @ _Rz(90 if s > 0 else -90) @ _Ry(float(rr.uniform(-1.5, 1.5)))
            es.sheet(mb, M, 0.80, TZ + 0.03, TZ + float(rr.uniform(1.02, 1.24)), ("roof_metal", "galvanized", "roof_metal_light")[(k + (s > 0)) % 3], bend=0.012, seed=seed + 160 + k + 5 * s, screws=(0.12, 0.88))
    # costales al frente y en los costados, sobre la duela
    mb.join(fo.sandbag_wall(2.05, 5, seed=seed + 2), _T(-1.025, -TY + 0.33, TZ))
    for s in (-1, 1):
        mb.join(fo.sandbag_wall(1.35, 4, seed=seed + 4 + s), _T(s * (TX - 0.33), -TY + 0.56, TZ) @ _Rz(90))
    # techo de lona
    P = [top[0] + V((-0.34, -0.40, 0.02)), top[1] + V((0.34, -0.40, 0.0)), top[2] + V((0.34, 0.36, 0.02)), top[3] + V((-0.34, 0.36, 0.0))]
    for a, b in ((0, 1), (3, 2)):
        d = (top[b] - top[a]).normalized()
        fa.log_post(mb, top[a] - d * 0.36 + V((0, 0, 0.045)), top[b] + d * 0.36 + V((0, 0, 0.045)), 0.040, 0.034, "wood_grey", rng(seed + 180 + a), top=False)
        for k in (a, b):
            amarre(mb, top[k] + V((0, 0, -0.03)), (0, 0, 1), 0.088, w=0.07, r=0.006, seed=seed + 190 + k)
    ec.tarp(mb, [p + V((0, 0, 0.085)) for p in P], sag=0.17, mat="lona", seed=seed + 5, guys=(None,) * 4, patches=3)
    # escalera de mano por el hueco
    ang = 11.0
    L = (TZ + 0.95) / math.cos(math.radians(ang))
    y1 = hy - 0.30
    lad = fa.ladder(round(L, 2), 1)
    mb.join(lad, _T(0.04, y1 + math.tan(math.radians(ang)) * (TZ + 0.95) - 0.0, 0.0) @ _Rx(ang))
    lad.bm.free()
    return mb


# ---------------------------------------------------------------------------------------------------------- bomba de tambo
def bomba_tambo(seed=0):
    """Bomba rotativa de manivela para tambo: niple roscado, tubo de succión, cuerpo de fierro con tapa atornillada, manivela con puño de
    madera, pico curvo y manguera con pistola colgada. Origen: tapón de 2" de la tapa del tambo (z = 0 sobre la tapa)."""
    mb = MB()
    lathe(mb, [(0.030, -0.42), (0.030, 0.0), (0.045, 0.004), (0.045, 0.030), (0.034, 0.034), (0.034, 0.060), (0.044, 0.064), (0.044, 0.088), (0.030, 0.092), (0.030, 0.15), (0.0, 0.15)], "galvanized", None, 40)
    c = V((0, 0, 0.235))
    M = _T(0, 0, 0.235) @ _Rx(90)
    lathe(mb, [(0.0, -0.045), (0.088, -0.045), (0.098, -0.040), (0.098, -0.024), (0.090, -0.020), (0.090, 0.020), (0.098, 0.024), (0.098, 0.040), (0.088, 0.045), (0.040, 0.047), (0.034, 0.062), (0.022, 0.064), (0.0, 0.064)], "metal_paint", M, 64)
    for k in range(6):
        a = PI / 3 * k + 0.3
        es.hexbolt(mb, c + V((0.082 * math.cos(a), -0.045, 0.082 * math.sin(a))), (0, -1, 0), 0.010, "steel")
        es.hexbolt(mb, c + V((0.082 * math.cos(a), 0.045, 0.082 * math.sin(a))), (0, 1, 0), 0.010, "steel")
    # manivela
    em.pipe(mb, [tuple(c + V((0, -0.064, 0))), tuple(c + V((0, -0.095, 0)))], 0.010, "steel", seg=24)
    q = c + V((0.05, -0.090, 0.185))
    ec.wood(mb, c + V((0, -0.088, 0)), q, 0.026, 0.009, "steel", up=(0, 1, 0), seed=3)
    lathe(mb, [(0.0, 0.0), (0.011, 0.0), (0.015, 0.02), (0.017, 0.05), (0.015, 0.085), (0.010, 0.100), (0.0, 0.102)], "wood_varnish", _T(*(q + V((0, -0.004, 0)))) @ _Rx(90), 28)
    # descarga
    em.pipe(mb, [tuple(c + V((0.085, 0, 0.02))), tuple(c + V((0.175, 0, 0.05))), tuple(c + V((0.215, 0, -0.03)))], 0.017, "galvanized", bend=0.05, seg=24)
    es.disc(mb, c + V((0.092, 0, 0.022)), (0.95, 0, 0.31), 0.028, 0.024, "galvanized", seg=6, ch=0.002)
    P = [c + V((0.215, 0, -0.03)), c + V((0.245, 0.01, -0.22)), c + V((0.30, 0.03, -0.62)), c + V((0.26, 0.10, -0.98)), c + V((0.15, 0.24, -1.08)), c + V((0.05, 0.30, -0.92)), c + V((0.00, 0.31, -0.55)), c + V((-0.02, 0.24, -0.20)), c + V((-0.03, 0.10, -0.115))]
    Q = []
    for i in range(len(P) - 1):                               # manguera: Catmull-Rom
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for j in range(12):
            t = j / 12
            Q.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    soga(mb, Q + [P[-1]], 0.0145, "rubber", 20)
    ec.wood(mb, P[-1] + V((0, 0.02, 0)), P[-1] + V((-0.02, -0.12, -0.035)), 0.030, 0.036, "steel", seed=5)
    em.pipe(mb, [tuple(P[-1] + V((-0.018, -0.11, -0.03))), tuple(P[-1] + V((-0.022, -0.20, -0.045))), tuple(P[-1] + V((-0.024, -0.235, -0.09)))], 0.0095, "steel", bend=0.03, seg=20)
    return mb


def tambo_bomba(seed=0):
    """Tambo de combustible con su bomba puesta."""
    from . import port as po
    mb = MB()
    d = po.drum(seed=seed)
    mb.join(d)
    z = max(v.co.z for v in d.bm.verts)
    b = bomba_tambo(seed)
    mb.join(b, _T(0.0, -0.17, z - 0.008) @ _Rz(20))
    return mb


# ---------------------------------------------------------------------------------------------------------- escalera marina
def escalera_marina(H=3.55, sep=0.47, seed=0, w=0.42):
    """Escalera marina de azotea: largueros de solera, peldaños de varilla de 3/4" cada 30 cm, ménsulas ancladas al muro que libran el alero (sep) y
    pasamanos de tubo que rebasa y baja a la losa. Muro en y = 0, la escalera sale hacia -Y; z = 0 el piso, H = cara de la losa de azotea."""
    mb = MB()
    y = -sep
    for s in (-1, 1):
        x = s * w / 2
        bx(mb, (x - 0.005, y - 0.030, 0.32), (x + 0.005, y + 0.030, H + 0.10), "metal_rust", r=0.0015, seg=1)
        em.pipe(mb, [(x, y, H + 0.02), (x, y, H + 0.98), (x, 0.32, H + 0.98), (x, 0.32, H + 0.004)], 0.0168, "metal_rust", bend=0.12, seg=24)
        es.disc(mb, (x, 0.32, H + 0.0005), (0, 0, 1), 0.045, 0.006, "metal_rust", seg=32, ch=0.0015)
        for z in (0.62, 1.75, 2.88):
            bx(mb, (x - 0.004, y, z), (x + 0.004, -0.006, z + 0.05), "metal_rust", r=0.001, seg=1)
            bx(mb, (x - 0.045, -0.0075, z - 0.035), (x + 0.045, 0.0, z + 0.085), "metal_rust", r=0.0015, seg=1)
            for dz in (-0.012, 0.062):
                es.hexbolt(mb, (x + 0.024, -0.0075, z + dz), (0, -1, 0), 0.013, "steel")
    n = int((H + 0.02 - 0.45) / 0.30) + 1
    for k in range(n):
        z = 0.45 + 0.30 * k
        if k == 3:                                            # un peldaño vencido
            em.pipe(mb, [(-w / 2 - 0.008, y, z), (0.0, y - 0.008, z - 0.018), (w / 2 + 0.008, y, z)], 0.0095, "metal_rust", bend=0.02, seg=20)
        else:
            em.pipe(mb, [(-w / 2 - 0.008, y, z), (w / 2 + 0.008, y, z)], 0.0095, "metal_rust", seg=20)
    return mb


# ---------------------------------------------------------------------------------------------------------- telas
def tela_columna(w=2.6, h=2.2, seed=0, mat="canvas", torn=0.0):
    """Tela remendada colgada de un mecate entre dos columnas: paño en pliegues, con el mecate a la vista. x = -w/2..w/2, cuelga de z = 0."""
    mb = MB()
    P = [V((-w / 2 - 0.12, 0, 0.035)), V((-w / 4, 0, 0.012)), V((0, 0, 0.004)), V((w / 4, 0, 0.012)), V((w / 2 + 0.12, 0, 0.035))]
    soga(mb, P, 0.006, "burlap", 12)
    ec.drape_panel(mb, _T(0, 0, -h), w * 0.94, h, folds=max(5, int(w * 4)), depth=0.045, mat=mat, seed=seed, torn=torn)
    return mb


def mapa_mesa(w=1.35, d=0.62, seed=0):
    """Mapa ficticio de la zona extendido en la mesa, con piedras y casquillos en las esquinas."""
    from . import escuela_mando as ek
    mb = MB()
    t = ek.wall_map(w, d, seed)
    co = np.array([v.co[:] for v in t.bm.verts])
    c = (co.min(0) + co.max(0)) / 2
    mb.join(t, _T(0, 0, -co[:, 1].min() * 0 + (co[:, 1].max())) @ _Rx(-90) @ _T(-c[0], 0, -c[2]))
    t.bm.free()
    lo = min(v.co.z for v in mb.bm.verts)
    for v in mb.bm.verts:
        v.co.z -= lo
    return mb


# ---------------------------------------------------------------------------------------------------------- cerca de la cancha
def valla(L=2.85, ini="l", fin="", seed=0):
    """Tramo de malla ciclónica para armar por piezas. ini / fin: "t" terminal, "l" poste de línea, "c" remata en el terminal del lado vecino,
    "" = sin poste (lo pone el tramo que sigue). Exterior a -Y."""
    from . import telecom as tel
    K = {"t": True, "l": False, "c": "corner", "": False}
    q = tel.fence_run(L, h=2.4, seed=seed, end_posts=(K[ini], K[fin]), fabric="lite", base="curb", lite_hq=True)
    mb = MB()
    mb.join(q)
    q.bm.free()
    if fin == "":                                            # quita el poste repetido y sus herrajes
        import bmesh
        seen, kill = set(), []
        for v in mb.bm.verts:
            if v in seen:
                continue
            st, comp = [v], []
            seen.add(v)
            while st:
                a = st.pop()
                comp.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in seen:
                        seen.add(b)
                        st.append(b)
            x0, x1 = min(c.co.x for c in comp), max(c.co.x for c in comp)
            if x1 - x0 < 0.40 and (x0 + x1) / 2 > L - 0.13:
                kill += comp
        bmesh.ops.delete(mb.bm, geom=kill, context="VERTS")
    return mb


# ------------------------------------------------------------------------------------------------------------ mesa de radio del quiosco
def curva(P, n=10):
    """Cable suelto por los puntos P: Catmull-Rom centrípeta, sin quiebres."""
    P = [Vector(p) for p in P]
    E = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for a, b, c, d in zip(E, E[1:], E[2:], E[3:]):
        t0, t1 = 0.0, max((b - a).length, 1e-6) ** 0.5
        t2 = t1 + max((c - b).length, 1e-6) ** 0.5
        t3 = t2 + max((d - c).length, 1e-6) ** 0.5
        for k in range(n):
            t = t1 + (t2 - t1) * k / n
            A1 = a * ((t1 - t) / (t1 - t0)) + b * ((t - t0) / (t1 - t0))
            A2 = b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1))
            A3 = c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2))
            B1 = A1 * ((t2 - t) / (t2 - t0)) + A2 * ((t - t0) / (t2 - t0))
            B2 = A2 * ((t3 - t) / (t3 - t1)) + A3 * ((t - t1) / (t3 - t1))
            out.append(B1 * ((t2 - t) / (t2 - t1)) + B2 * ((t - t1) / (t2 - t1)))
    return out + [P[-1]]


def mesa_radio(seed=1, col=(-1.96, 1.27)):
    """La mesa de radio de la escuela con los cables de batería en curva suelta y las dos bajadas de antena llevadas a la columna del quiosco (col: su eje, visto
    desde la mesa) y cinchadas a ella."""
    from . import escuela_mando as ek
    from . import municion as mu
    from .parque import lathe
    recto, baj = mu.wire, []

    def suelto(mb, pts, r, mat="steel", **kw):
        P = [Vector(p) for p in pts]
        if max(p.z for p in P) > 1.7:                         # en la escuela sube por el muro
            baj.append((P[0], P[1], r))
        elif r >= 0.0035:
            with mb.soft():
                mb.tube(curva(P, 9), r, seg=16, mat=mat)
        else:
            recto(mb, pts, r, mat, **kw)
    mu.wire = suelto
    try:
        mb = ek.radio_station(seed)
    finally:
        mu.wire = recto
    c = Vector((col[0], col[1], 0))
    for k, (a, b, r) in enumerate(baj):
        d = Vector((0.83, -0.55, 0)).normalized()
        d = Vector((d.x * math.cos(0.20 * k) - d.y * math.sin(0.20 * k), d.x * math.sin(0.20 * k) + d.y * math.cos(0.20 * k), 0))
        q = lambda z, e=0.0660: c + d * (e + r) + Vector((0, 0, z))
        P = [a, b, b + Vector((-0.05, 0.10, -0.10)), Vector((-0.80 - 0.05 * k, 0.485 + 0.012 * k, 0.50 - 0.06 * k)), Vector((-1.22, 0.54 + 0.012 * k, 0.43 - 0.05 * k)), Vector((-1.60, 0.90, 0.72)),
             q(1.12, 0.10), q(1.30), q(1.65), q(2.0), q(2.35), q(2.70), q(2.88, 0.070), q(3.06, 0.135), q(3.30, 0.125), q(3.50, 0.10)]
        with mb.soft():
            mb.tube(curva(P, 9), r, seg=16, mat="rubber")
    for z in (1.30, 1.98, 2.70):                              # cinchos
        e = 0.0660 + 0.0110
        lathe(mb, [(e - 0.0008, z - 0.0035), (e + 0.0008, z - 0.0035), (e + 0.0008, z + 0.0035), (e - 0.0008, z + 0.0035), (e - 0.0008, z - 0.0035)], "rubber", _T(c.x, c.y, 0), 48)
    return mb


# ------------------------------------------------------------------------------------------------------------ barda y azotea
def barricada(L=3.0, h=2.2, seed=0, posts=True, mat="mix", front="pallet"):
    """La barricada de lámina de la escuela con el traslape a la altura real de la onda (las hojas se montan, no se cruzan)."""
    orig, n = ec.sheet, [0]

    def hoja(mb, M, w, z0, H, m, **kw):
        if kw.get("nz") == 16:
            M = M.copy()
            M.translation.y = -0.0385 - 0.0205 * (n[0] % 2)
            n[0] += 1
            kw["bend"] = 0.003
        return orig(mb, M, w, z0, H, m, **kw)
    ec.sheet = hoja
    try:
        return ec.scrap_wall(L, h, seed, posts, mat, front)
    finally:
        ec.sheet = orig


def fieltro(w=2.4, l=1.0, seed=0):
    """Parche de cartón asfáltico sobre la losa: orilla rasgada con chapopote embarrado, bolsas, arrugas largas, una esquina levantada y desgarres por los que se
    ve la losa (ahí la hoja baja de z = 0: el contorno del agujero sale del corte con el piso, no de la malla)."""
    from .escuela_mob import surf
    from .parque import nz
    rr = rng(seed + 40)
    a, b, c = rr.uniform(0, 9, 3)
    q = (int(rr.integers(0, 2)), int(rr.integers(0, 2)))
    mb = MB()
    ruido = lambda x, y, k: nz(x * k + a, y * k + b, c)
    suave = lambda t: (lambda k: k * k * (3 - 2 * k))(max(0.0, min(1.0, t)))
    H = [(float(rr.uniform(-0.40, 0.40)) * w, float(rr.uniform(-0.30, 0.30)) * l, float(rr.uniform(0.07, 0.20)), float(rr.uniform(0.5, 1.7)), float(rr.uniform(0, PI))) for _ in range(4)]

    def orilla(u, v, e):                                     # contorno irregular; e: cuánto rebasa
        x, y = (u - 0.5) * w, (v - 0.5) * l
        bx_, by_ = abs(2 * u - 1) ** 12, abs(2 * v - 1) ** 12
        x += math.copysign(e + 0.022 * ruido(0, y, 7) + 0.010 * ruido(3, y, 23), x) * bx_
        y += math.copysign(e + 0.022 * ruido(x, 5, 6) + 0.010 * ruido(x, 8, 21), y) * by_
        return x, y

    def hoyo(x, y):                                          # > 0 dentro de un desgarre; distancia aproximada al borde (m)
        d = -1.0
        for (hx, hy, R, k, g) in H:
            dx, dy = (x - hx) * math.cos(g) + (y - hy) * math.sin(g), -(x - hx) * math.sin(g) + (y - hy) * math.cos(g)
            d = max(d, R - math.hypot(dx / k, dy * k) * (1 + 0.22 * ruido(x, y, 9)) + 0.022 * ruido(x, y, 17) + 0.009 * ruido(x, y, 41))
        return d

    def alto(u, v):
        x, y = orilla(u, v, 0.0)
        f = min(1.0, min(u * w, (1 - u) * w, v * l, (1 - v) * l) / 0.10)
        z = 0.0058 + f * (0.014 * max(0.0, ruido(x, y, 1.6)) ** 1.5 + 0.0030 * abs(ruido(x, y, 7)) + 0.0011 * ruido(x, y, 33))
        for k in range(3):                                   # arrugas de haberlo tendido en frío
            g = 0.35 + 0.25 * k
            d = x - w * (g - 0.5) * 0.9 - 0.10 * math.sin(y * 3 + k * 2 + a)
            z += f * 0.017 * math.exp(-(d / 0.018) ** 2) * max(0.0, 0.35 + ruido(y, k, 2.0))
        du, dv = (u if q[0] == 0 else 1 - u) * w, (v if q[1] == 0 else 1 - v) * l
        z += 0.085 * max(0.0, 1 - (du + dv) / 0.34) ** 1.7    # esquina levantada
        z = max(z, 0.0050)
        h = hoyo(x, y)
        z += 0.010 * suave((h + 0.05) / 0.05) * max(0.0, 0.4 + ruido(x, y, 11))    # la orilla del desgarre se enrosca hacia arriba
        return x, y, z - 0.060 * suave((h + 0.004) / 0.016)

    def brea(u, v):
        x, y = orilla(u, v, 0.055 + 0.030 * ruido(u * w, v * l, 9))
        h = hoyo(x, y)
        return x, y, 0.0022 + 0.0012 * abs(ruido(x, y, 13)) - 0.020 * suave((h - 0.012 - 0.03 * abs(ruido(x, y, 8))) / 0.014)
    surf(mb, brea, int(w / 0.014), int(l / 0.014), "rubber", thick=0.0016)
    surf(mb, alto, int(w / 0.010), int(l / 0.010), "rubber", thick=0.0036)
    return mb
