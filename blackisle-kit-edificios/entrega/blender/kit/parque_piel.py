"""parque_piel.py — segunda pasada de PAR_1: lo que rompe las superficies lisas (grietas, rejillas, letreros, registros) y lo que la banda dejó en la
cancha (autopartes sobre una lona, banco de pesas y costal de box).

Cada función devuelve un MB en metros. Las piezas de muro van en el plano XZ con la cara del muro en y = 0 y salen hacia -Y.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import clinic as cl
from . import clinic_servicios as cs
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, hexbolt, loft, rr_pts
from .escuela_campo import cinder_block, wood
from .escuela_mob import pipe, surf
from .parque import canal, lathe, nz, perfil
from .parque_juegos import cadena

PI = math.pi
V = Vector


# ============================================================================================================ muros
def grieta(L=1.6, seed=0, mat="wall_cream", ramas=2):
    """Grieta de aplanado: rendija de 1,5 a 5 mm con los labios levantados, que baja en zigzag desde (0, 0) y se ramifica."""
    rr = rng(seed + 60)
    mb = MB()

    def traza(p, ang, largo, w0, nivel):
        P, a, s = [V(p)], ang, 0.0
        while s < largo:
            d = rr.uniform(0.008, 0.028)
            a += rr.normal(0, 0.42) + 0.30 * (ang - a)
            P.append(P[-1] + V((math.sin(a) * d, 0, -math.cos(a) * d)))
            s += d
        n = len(P)
        R = []
        for i, q in enumerate(P):
            t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
            m = V((-t.z, 0, t.x))
            f = min(1.0, (n - 1 - i) / (0.55 * n)) * min(1.0, 0.25 + i / 3 if nivel == 0 else 1.0)
            w = max(0.0003, w0 * f * rr.uniform(0.6, 1.25))
            row = []
            for sgn in (-1, 1):
                h, b = (0.0005 + 0.0013 * rr.random() ** 2) * (0.3 + 0.7 * f), rr.uniform(0.002, 0.009)
                row.append([q + m * sgn * (w + b) + V((0, 0.0010, 0)), q + m * sgn * (w + 0.0022) + V((0, -h, 0)), q + m * sgn * w + V((0, -h * 0.8, 0)), q + m * sgn * w * 0.7 + V((0, -0.0006, 0))])
            R.append([mb.bm.verts.new(c) for c in row[0]] + [mb.bm.verts.new(c) for c in reversed(row[1])])
        for A, B in zip(R[:-1], R[1:]):
            for j in range(7):
                mb.face([A[j], A[j + 1], B[j + 1], B[j]], "cable" if j in (2, 3, 4) else mat)
        return P
    P = traza((0, 0, 0), rr.uniform(-0.5, 0.5), L, 0.0024, 0)
    for k in range(ramas):
        i = int(len(P) * rr.uniform(0.2, 0.7))
        traza(P[i], rr.choice([-1, 1]) * rr.uniform(0.7, 1.3), L * rr.uniform(0.2, 0.42), 0.0014, 1)
    return mb


def rejilla(w=0.42, h=0.30, seed=0, mat="metal_rust"):
    """Rejilla de ventilación de lámina con persianas reales, cuatro pijas y una hoja vencida. Origen al centro."""
    rr = rng(seed)
    mb = MB()
    M = _Rx(90)
    cs.louver_grille(mb, M, w, h, max(5, int(h / 0.035)), mat, "cable", 0.010, 0.026, 32.0, 0.002, 120)
    for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        if rr.random() < 0.85:
            hexbolt(mb, (sx * (w / 2 - 0.016), -0.0098, sz * (h / 2 - 0.016)), (0, -1, 0), 0.006, "metal_rust")
    z = rr.uniform(-0.25, 0.25) * h
    surf(mb, lambda u, v: ((u - 0.5) * (w - 0.07), -0.014 - 0.030 * math.sin(PI * u) ** 2 - 0.010 * v, z + 0.026 * (v - 0.5) - 0.012 * math.sin(PI * u)), 24, 4, mat, None, 0.0012)
    return mb


def letrero(lineas=(("PARK RULES", 0.085),), w=0.75, h=1.0, seed=0, bg="sign_green", fg="sign_white", postes=2, alto=2.15, tiros=3):
    """Letrero de lámina esmaltada con filete, esquina doblada e impactos; sobre dos postes de canal perforado o atornillado al muro (postes = 0).
    Con postes la placa va arriba de `alto` - h y el conjunto se apoya en z = 0; sin postes el origen es el centro inferior de la placa."""
    rr = rng(seed + 9)
    mb = MB()
    z0 = alto - h if postes else 0.0
    yp = -0.032 if postes else -0.004
    r, t = 0.035, 0.0022
    C = z0 + h / 2
    ring = lambda k, y, dr=0.0: [(x, y, C + z) for (x, z) in rr_pts(w - 2 * dr, h - 2 * dr, r - dr, 8)]  # noqa: E731
    loft(mb, [ring(0, yp), ring(0, yp - t + 0.0004), ring(0, yp - t, 0.0005)], [bg, bg])
    a, b = MB(), []
    for dr in (0.018, 0.027):                                 # filete pintado
        b.append([a.bm.verts.new((x, yp - t - 0.0007, z)) for (x, _, z) in ring(0, 0, dr)])
    n = len(b[0])
    for i in range(n):
        a.face([b[0][i], b[0][(i + 1) % n], b[1][(i + 1) % n], b[1][i]], fg)
    mb.join(a)
    a.bm.free()
    tot = sum(s * 1.55 for (_, s) in lineas)
    z = C + tot / 2
    for (txt, s) in lineas:
        z -= s * 1.55
        q = MB()
        cl.text(q, txt, s, 0.0012, fg, Matrix.Identity(4))
        x = [v.co.x for v in q.bm.verts] or [0]
        k = min(1.0, (w - 0.10) / max(1e-6, max(x) - min(x)))
        mb.join(q, _T(0, yp - t, z + s * 0.42) @ _Rx(90) @ Matrix.Diagonal((k, 1, 1, 1)))
        q.bm.free()
    for k in range(tiros):                                    # impactos: esmalte botado y cráter con reborde
        x, zz, q = rr.uniform(-0.42, 0.42) * w, C + rr.uniform(-0.44, 0.44) * h, rr.uniform(0.0045, 0.0065)
        lathe(mb, [(0.0, 0.0004), (q * 0.6, 0.0006), (q, 0.0026), (q * 1.4, 0.0022), (q * 2.4, 0.0010), (q * 3.4, 0.0)], "metal_rust", _T(x, yp - t - 0.0002, zz) @ _Rx(90), 24)
    if postes:
        for s in (-1, 1):
            x = s * (w / 2 - 0.12)
            perfil(mb, (x, 0.0, -0.05), (x, 0.0, alto + 0.03), [(c, d + 0.006) for (c, d) in [(-0.040, 0.012), (-0.040, 0.016), (-0.020, 0.016), (-0.014, -0.012), (0.014, -0.012), (0.020, 0.016), (0.040, 0.016), (0.040, 0.012),
                                                                                              (0.024, 0.012), (0.017, -0.016), (-0.017, -0.016), (-0.024, 0.012)]], "metal_paint", up=(0, 1, 0))
            for z in (z0 + 0.10, alto - 0.10):
                hexbolt(mb, (x, yp - t, z), (0, -1, 0), 0.010, "galvanized")
                pipe(mb, [(x, yp - t, z), (x, 0.012, z)], 0.0045, "galvanized", 0.0, 14)
            for z in np.arange(0.12, z0 - 0.04, 0.10):        # perforaciones del canal
                disc(mb, (x, -0.0098, z), (0, -1, 0), 0.0055, 0.0009, "cable", seg=20, ch=0.0002)
    else:
        for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            hexbolt(mb, (sx * (w / 2 - 0.045), yp - t, C + sz * (h / 2 - 0.045)), (0, -1, 0), 0.008, "galvanized")
            disc(mb, (sx * (w / 2 - 0.045), 0.0, C + sz * (h / 2 - 0.045)), (0, -1, 0), 0.010, 0.0042, "rubber", seg=20)
    return mb


# ============================================================================================================ piso
def registro(R=0.31, seed=0):
    """Tapa de registro de fierro fundido con su aro: grabado de rombos radiales, dos ojos para el gancho y tierra en la junta. z = 0 es el piso."""
    mb = MB()
    m = "metal_rust"
    lathe(mb, [(R + 0.075, -0.05), (R + 0.075, 0.003), (R + 0.070, 0.007), (R + 0.012, 0.007), (R + 0.009, 0.004), (R + 0.009, -0.05)], m, None, 72)
    lathe(mb, [(R + 0.010, -0.012), (R + 0.004, -0.010), (R, -0.014)], "debris_fine", None, 72)
    lathe(mb, [(R, -0.05), (R, 0.003), (R - 0.004, 0.0055), (R - 0.022, 0.0055), (R - 0.026, 0.001), (0.055, 0.001), (0.052, 0.0055), (0.0, 0.0055)], m, None, 72)
    for k, r in enumerate(np.arange(0.085, R - 0.035, 0.034)):
        n = int(2 * PI * r / 0.044)
        for j in range(n):
            a = 2 * PI * (j + 0.5 * (k % 2)) / n
            if abs(r - 0.7 * R) < 0.03 and (abs(a % PI) < 0.12 or abs(a % PI - PI) < 0.12):
                continue
            q = 0.0135
            M = _T(r * math.cos(a), r * math.sin(a), 0.0008) @ _Rz(math.degrees(a))
            loft(mb, [[tuple((M @ V((x * e, y * e, z)))) for (x, y) in ((q, 0), (0, q), (-q, 0), (0, -q))] for (e, z) in ((1.0, 0.0), (0.92, 0.0036), (0.80, 0.0044))], m)
    for s in (-1, 1):
        lathe(mb, [(0.021, 0.001), (0.021, 0.0050), (0.012, 0.0050), (0.011, 0.0012), (0.0, 0.0011)], m, _T(s * 0.7 * R, 0, 0), 28, None)
        disc(mb, (s * 0.7 * R, 0, 0.0011), (0, 0, 1), 0.0105, 0.0006, "cable", seg=24, ch=0.0002)
    return mb


def manguera(seed=0, R=0.27, vueltas=5):
    """Manguera de jardín enrollada en el piso, con la punta suelta y su conector."""
    rr = rng(seed)
    mb = MB()
    P = []
    n = 44
    for k in range(vueltas * n + 1):
        a = 2 * PI * k / n
        r = R * (1 + 0.10 * nz(a * 0.31, 0.0, seed) + 0.03 * math.sin(3 * a + seed))
        P.append((r * math.cos(a) + 0.02 * nz(a * 0.2, 3), 0.92 * r * math.sin(a), 0.011 + 0.020 * (k / n) * 0.72 + 0.004 * nz(a * 0.9, 1)))
    x, y, z = P[-1]
    P += [(x + 0.02 * k, y + 0.055 * k, max(0.011, z - 0.013 * k)) for k in range(1, 15)]
    t = MB()
    with t.soft():
        t.tube(P, 0.0105, seg=14, mat="paint_green")
    mb.join(t)
    t.bm.free()
    e = V(P[-1])
    d = (e - V(P[-2])).normalized()
    disc(mb, e - d * 0.012, d, 0.0145, 0.034, "brass", seg=28, ch=0.002)
    del rr
    return mb


# ============================================================================================================ cancha
def rin(mb, M, R=0.205, W=0.165):
    """Rin de acero de 15": cejas, asiento de llanta, centro prensado con ventanas y birlos."""
    m = "metal_paint"
    q = MB()
    lathe(q, [(R - 0.012, 0.0), (R, 0.002), (R + 0.004, 0.010), (R - 0.006, 0.020), (R - 0.020, 0.028), (R - 0.022, 0.055), (R - 0.045, 0.066), (R - 0.045, 0.098), (R - 0.022, 0.110), (R - 0.020, W - 0.028),
              (R - 0.006, W - 0.020), (R + 0.004, W - 0.010), (R, W - 0.002), (R - 0.012, W), (R - 0.016, W - 0.012), (R - 0.030, W - 0.030), (R - 0.032, 0.112), (R - 0.052, 0.100), (R - 0.052, 0.064), (R - 0.032, 0.052),
              (R - 0.030, 0.030), (R - 0.016, 0.012), (R - 0.012, 0.0)], m, None, 64)
    lathe(q, [(R - 0.050, 0.070), (R - 0.075, 0.100), (0.095, 0.118), (0.080, 0.112), (0.062, 0.112), (0.056, 0.106), (0.056, 0.100), (0.078, 0.106), (0.095, 0.112), (R - 0.078, 0.094), (R - 0.050, 0.064)], m, None, 64)
    for k in range(5):
        a = 2 * PI * k / 5
        disc(q, (0.070 * math.cos(a), 0.070 * math.sin(a), 0.1122), (0, 0, 1), 0.0085, 0.0007, "cable", seg=20, ch=0.0002)
    for k in range(8):
        a = 2 * PI * (k + 0.5) / 8
        disc(q, (0.122 * math.cos(a), 0.122 * math.sin(a), 0.1080), (0.06 * math.cos(a), 0.06 * math.sin(a), 1), 0.0125, 0.0030, "cable", seg=24, ch=0.0004)
    mb.join(q, M)
    q.bm.free()


def autopartes(seed=0):
    """Lo que ya le quitaron a la camioneta, ordenado sobre una lona azul: cofre, puerta, radiador, dos rines, escape con mofle, flecha y una lata de
    tornillos. Lona de 3,3 x 2,4 m centrada en el origen."""
    rr = rng(seed)
    mb = MB()
    LX, LY = 3.3, 2.4
    s = seed * 3.1

    def lona(u, v):
        x, y = (u - 0.5) * LX, (v - 0.5) * LY
        e = min(u, 1 - u, v * 1.2, (1 - v) * 1.2)
        z = 0.0040 + 0.010 * max(0.0, nz(x * 1.9 + s, y * 2.3, s)) * min(1, e * 14) + 0.004 * abs(nz(x * 6.0, y * 5.0 + s, 2.0))
        z += 0.05 * max(0.0, 1 - math.hypot(u - 0.02, v - 0.97) / 0.09) ** 1.5             # esquina levantada por el viento
        return (x + 0.03 * nz(v * 4, 1, s) * abs(2 * u - 1), y + 0.03 * nz(u * 5, 2, s) * abs(2 * v - 1), z)
    surf(mb, lona, 150, 110, "plastic_blue", None, 0.0014)
    for k in range(18):                                       # ojillos
        u, v = [((k + 0.5) / 6, 0.012), ((k - 6 + 0.5) / 6, 0.988), (0.010 if k % 2 else 0.990, 0.2 + 0.3 * ((k - 12) // 2))][k // 6]
        p = lona(u, v)
        lathe(mb, [(0.006, 0.0002), (0.006, 0.0022), (0.0085, 0.0030), (0.012, 0.0014), (0.0125, 0.0)], "brass", _T(p[0], p[1], p[2]), 24)
    # cofre boca arriba, con sus dos nervios y la nariz doblada
    W, D = 1.42, 1.08

    def cofre(u, v):
        x, y = (u - 0.5) * W, (v - 0.5) * D
        z = 0.052 * (1 - (2 * u - 1) ** 2) + 0.030 * (1 - (2 * v - 1) ** 2)
        z += 0.016 * math.exp(-((abs(x) - 0.36) / 0.030) ** 2) * min(1, 5 * v * (1 - v) + 0.1)
        e = min(u, 1 - u) * W
        z -= 0.024 * max(0.0, 1 - e / 0.022) ** 1.5 + 0.034 * max(0.0, 1 - (v * D) / 0.05) ** 1.6
        z -= 0.018 * math.exp(-((x + 0.31) ** 2 + (y - 0.12) ** 2) / 0.012)                # abolladura
        return (x, y, z + 0.055)
    q = MB()
    surf(q, cofre, 110, 84, "paint_mint", None, 0.0016, back="metal_rust")
    for sx in (-1, 1):                                        # bisagras de solera
        bx(q, (sx * 0.56 - 0.02, D / 2 - 0.10, 0.030), (sx * 0.56 + 0.02, D / 2 + 0.05, 0.036), "metal_rust", r=0.0015)
        hexbolt(q, (sx * 0.56, D / 2 + 0.03, 0.036), (0, 0, 1), 0.009)
    mb.join(q, _T(-0.78, 0.46, 0.0) @ _Rz(7))
    q.bm.free()
    # puerta con el forro hacia arriba
    q = MB()
    fil = [(x, y + 0.30, 0) for (x, y) in rr_pts(1.0, 0.60, 0.05, 8)]
    esc = lambda k, z: [(x * (1 - k), 0.30 + (y - 0.30) * (1 - k * 1.5), z) for (x, y, _) in fil]  # noqa: E731
    loft(q, [esc(0.020, 0.0), esc(0.0, 0.006), esc(0.0, 0.046), esc(0.006, 0.050), esc(0.020, 0.051)], "paint_mint")
    loft(q, [esc(0.050, 0.0505), esc(0.050, 0.056), esc(0.060, 0.060), esc(0.10, 0.062)], "vinyl")
    pipe(q, [(-0.47, 0.585, 0.028), (-0.40, 1.02, 0.028), (0.30, 1.02, 0.028), (0.47, 0.585, 0.028)], 0.0125, "paint_mint", 0.06, 22)
    pipe(q, [(-0.30, 0.585, 0.028), (-0.285, 1.02, 0.028)], 0.0085, "paint_mint", 0.0, 18)
    pipe(q, [(-0.16, 0.33, 0.064), (-0.16, 0.33, 0.100), (0.18, 0.31, 0.100), (0.18, 0.31, 0.064)], 0.0125, "vinyl", 0.03, 20)      # descansabrazos
    lathe(q, [(0.030, 0.060), (0.030, 0.066), (0.012, 0.074), (0.0, 0.075)], "steel", _T(0.02, 0.44, 0), 32)                       # manivela
    pipe(q, [(0.02, 0.44, 0.074), (0.115, 0.47, 0.082)], 0.0055, "steel", 0.0, 16)
    lathe(q, [(0.0, 0.0), (0.011, 0.002), (0.012, 0.020), (0.0, 0.026)], "plastic", _T(0.115, 0.47, 0.082), 24)
    for (x, y) in ((-0.40, 0.08), (0.40, 0.08), (0.42, 0.50), (-0.42, 0.50), (0.0, 0.07)):
        disc(q, (x, y, 0.061), (0, 0, 1), 0.007, 0.0025, "steel", seg=20)
    mb.join(q, _T(0.86, -0.02, 0.016) @ _Rz(-9))
    q.bm.free()
    # radiador: tanques de latón, tubos y aletas
    q = MB()
    w, h, d = 0.60, 0.40, 0.052
    for y in (0.0, h + 0.05):
        bx(q, (-w / 2 - 0.012, y, 0.0), (w / 2 + 0.012, y + 0.05, d + 0.012), "brass", r=0.014, seg=4)
    for x in (-w / 2 - 0.010, w / 2 + 0.002):
        bx(q, (x, 0.03, 0.004), (x + 0.008, h + 0.07, d + 0.006), "metal_rust", r=0.0015)
    for k in range(30):
        x = -w / 2 + 0.012 + k * (w - 0.024) / 29
        q.box((x - 0.0011, 0.048, 0.008), (x + 0.0011, h + 0.052, d), "copper", bevel=0.0004, seg=1)
    for k in range(84):
        y = 0.053 + k * (h - 0.006) / 83
        b = 0.004 * nz(k * 0.13, 2.0, s)
        q.box((-w / 2, y - 0.0004, 0.010 + b * 0.2), (w / 2, y + 0.0004, d - 0.002 + b * 0.2), "copper", bevel=0.0)
    lathe(q, [(0.022, 0.0), (0.022, 0.018), (0.030, 0.020), (0.031, 0.030), (0.026, 0.034), (0.0, 0.036)], "brass", _T(0.12, h + 0.075, d + 0.010), 32)
    pipe(q, [(-0.20, h + 0.09, 0.03), (-0.20, h + 0.135, 0.03)], 0.019, "brass", 0.0, 24)
    pipe(q, [(0.20, 0.01, 0.03), (0.20, -0.045, 0.03)], 0.019, "brass", 0.0, 24)
    mb.join(q, _T(0.62, -0.96, 0.012) @ _Rz(4))
    q.bm.free()
    rin(mb, _T(-0.18, -0.78, 0.010) @ _Rz(20))
    rin(mb, _T(-0.20, -0.76, 0.176) @ _Rz(75))
    # escape con mofle ovalado
    q = MB()
    pipe(q, [(-0.72, 0.0, 0.025), (-0.30, 0.0, 0.025), (-0.05, 0.10, 0.045), (0.12, 0.10, 0.075)], 0.0225, "metal_rust", 0.09, 26)
    loft(q, [[(x, 0.10 + 0.105 * k * math.cos(a), 0.075 + 0.068 * k * math.sin(a)) for a in np.linspace(0, 2 * PI, 48, endpoint=False)] for (x, k) in ((0.10, 0.45), (0.106, 0.92), (0.112, 1.0), (0.120, 1.03), (0.128, 1.0), (0.30, 1.0),
              (0.302, 1.012), (0.310, 1.012), (0.312, 1.0), (0.512, 1.0), (0.520, 1.03), (0.528, 1.0), (0.534, 0.92), (0.54, 0.45))], "metal_rust")
    pipe(q, [(0.53, 0.10, 0.075), (0.70, 0.10, 0.075), (0.88, 0.02, 0.030)], 0.0205, "metal_rust", 0.08, 26)
    mb.join(q, _T(-1.02, -0.38, 0.008) @ _Rz(3))
    q.bm.free()
    # flecha cardán con sus crucetas
    q = MB()
    pipe(q, [(-0.55, 0, 0.045), (0.55, 0, 0.045)], 0.038, "metal_rust", 0.0, 36)
    for s_ in (-1, 1):
        lathe(q, [(0.038, 0.0), (0.040, 0.004), (0.036, 0.016), (0.026, 0.040), (0.024, 0.060), (0.0, 0.060)], "metal_rust", _T(s_ * 0.548, 0, 0.045) @ _Ry(90 * s_), 36)
        for y in (-1, 1):
            bx(q, (s_ * 0.60 - 0.018, y * 0.030 - 0.006, 0.025), (s_ * 0.60 + 0.040, y * 0.030 + 0.006, 0.065), "metal_rust", r=0.005, seg=3)
        pipe(q, [(s_ * 0.605 + 0.012, -0.040, 0.045), (s_ * 0.605 + 0.012, 0.040, 0.045)], 0.0105, "steel", 0.0, 24)
        pipe(q, [(s_ * 0.605 + 0.012, 0.0, 0.010), (s_ * 0.605 + 0.012, 0.0, 0.080)], 0.0105, "steel", 0.0, 24)
    mb.join(q, _T(-0.86, -0.98, 0.010) @ _Rz(-3))
    q.bm.free()
    # lata de tornillos
    M = _T(0.10, -0.42, 0.012)
    lathe(mb, [(0.0, 0.0), (0.050, 0.0), (0.052, 0.003), (0.0505, 0.006), (0.0505, 0.108), (0.0525, 0.110), (0.0525, 0.113), (0.0495, 0.113), (0.0495, 0.070), (0.0, 0.066)], "metal_rust", M, 48)
    for k in range(34):
        a, r = rr.uniform(0, 2 * PI), 0.040 * math.sqrt(rr.random())
        t = MB()
        hexbolt(t, (0, 0, 0.0), (0, 0, 1), 0.007, "steel", washer=False)
        pipe(t, [(0, 0, 0.001), (0, 0, -0.026)], 0.0034, "steel", 0.0, 12)
        q_ = M @ _T(r * math.cos(a), r * math.sin(a), 0.074 + rr.uniform(0, 0.014)) @ _Rz(rr.uniform(0, 360)) @ _Rx(rr.uniform(60, 120))
        if k > 24:
            q_ = _T(0.10 + rr.uniform(-0.17, 0.15), -0.42 + rr.uniform(-0.15, 0.13), 0.019) @ _Rz(rr.uniform(0, 360)) @ _Rx(92)
        mb.join(t, q_)
        t.bm.free()
    return mb


def _bote_lleno(mb, M, r, h, seed=0):
    """Bote de lámina lleno de concreto, usado como pesa; eje en Z, de 0 a h."""
    q = MB()
    lathe(q, [(0.0, 0.0), (r - 0.004, 0.0), (r + 0.002, 0.002), (r + 0.002, 0.006), (r, 0.009), (r, h * 0.30), (r + 0.0022, h * 0.32), (r, h * 0.34), (r, h * 0.64), (r + 0.0022, h * 0.66), (r, h * 0.68), (r, h - 0.009),
              (r + 0.002, h - 0.006), (r + 0.002, h - 0.002), (r - 0.003, h), (r - 0.005, h - 0.004), (r - 0.005, h - 0.010)], "metal_rust", None, 56)
    R = [[((r - 0.005) * k * math.cos(a), (r - 0.005) * k * math.sin(a), h - 0.012 + 0.006 * nz(k * 3 * math.cos(a), k * 3 * math.sin(a), seed)) for a in np.linspace(0, 2 * PI, 56, endpoint=False)] for k in (1.0, 0.75, 0.5, 0.25, 0.08)]
    loft(q, R, "concrete", cap0=False)
    mb.join(q, M)
    q.bm.free()


def pesas(seed=0):
    """Gimnasio de la banda: banca de tablones sobre bloques, dos horquillas de madera con la barra puesta y botes colados de concreto, y mancuernas."""
    rr = rng(seed)
    mb = MB()
    for y in (-0.52, 0.42):                                   # banca: a lo largo de Y, cabeza hacia +Y
        for k in range(2):
            cinder_block(mb, _T(0, y, 0.19 * k) @ _Rz(rr.uniform(-2, 2)), seed=k + 2)
    for k in range(3):
        wood(mb, (-0.145 + 0.145 * k, -0.80, 0.402), (-0.145 + 0.145 * k + rr.uniform(-0.004, 0.004), 0.70, 0.402), 0.138, 0.040, "wood_worn", seed=seed + k)
    surf(mb, lambda u, v: ((u - 0.5) * 0.47, 0.18 + 0.50 * v, 0.4245 + 0.032 * (1 - abs(2 * u - 1) ** 5) * (1 - abs(2 * v - 1) ** 7) + 0.004 * nz(u * 5, v * 6, 1)), 48, 48, "canvas", None, 0.004)      # cojín de lona
    for s in (-1, 1):                                         # horquillas clavadas a una base
        x = s * 0.62
        wood(mb, (x, 0.18, 0.022), (x, 0.98, 0.022), 0.090, 0.044, "wood_grey", seed=seed + 5 + s)
        wood(mb, (x, 0.58, 0.040), (x, 0.58, 0.96), 0.088, 0.044, "wood_grey", up=(0, 1, 0), seed=seed + 8 + s)
        for d in (-1, 1):
            wood(mb, (x, 0.58 + d * 0.34, 0.050), (x, 0.58 + d * 0.035, 0.52), 0.070, 0.036, "wood_grey", up=(1, 0, 0), seed=seed + 11 + s + d)
        pipe(mb, [(x, 0.515, 0.80), (x, 0.515, 1.06), (x, 0.548, 0.985), (x, 0.612, 0.985), (x, 0.645, 1.02), (x, 0.645, 0.80)], 0.0065, "metal_rust", 0.012, 16)
        for z in (0.84, 0.92):
            hexbolt(mb, (x + s * 0.044, 0.58, z), (s, 0, 0), 0.010)
    zb = 0.985 + 0.0065 + 0.0135
    pipe(mb, [(-1.02, 0.58, zb), (1.02, 0.58, zb)], 0.0135, "steel", 0.0, 24)
    for s in (-1, 1):
        _bote_lleno(mb, _T(s * 0.76, 0.58, zb) @ _Ry(90 * s), 0.115, 0.16, 3 + s)
        lathe(mb, [(0.0135, 0.0), (0.026, 0.0), (0.027, 0.004), (0.027, 0.018), (0.024, 0.022), (0.0135, 0.022)], "metal_rust", _T(s * 0.925, 0.58, zb) @ _Ry(90 * s), 32)
    for k, (x, y, a) in enumerate(((0.62, -0.55, 25), (0.95, -0.30, 70))):    # mancuernas en el piso
        r = 0.076
        M = _T(x, y, r + 0.0022) @ _Rz(a)
        q = MB()
        pipe(q, [(-0.15, 0, 0), (0.15, 0, 0)], 0.0125, "steel", 0.0, 24)
        for s in (-1, 1):
            _bote_lleno(q, _T(s * 0.065, 0, 0) @ _Ry(90 * s), r, 0.11, k + s)
        mb.join(q, M)
        q.bm.free()
    return mb


def costal_box(seed=0, L=1.02, R=0.165):
    """Costal de box hecho con lona de tienda y cinta: cuatro cadenas al gancho, cinchos cosidos, panza vencida y parches. El gancho es el origen."""
    rr = rng(seed)
    mb = MB()
    zt = -0.42

    def saco(u, v):
        a = 2 * PI * u
        f = 1 - v                                             # v = 0 arriba
        z = zt - L * v
        r = R * (0.93 + 0.13 * math.sin(PI * min(1, v * 0.95)) + 0.07 * v)
        r += 0.004 * math.sin(a * 9 + 2.0 * nz(v * 5, 0, seed)) * (0.25 + 1.2 * abs(2 * v - 1) ** 4) + 0.006 * nz(math.cos(a) * 2.2, v * 7 + math.sin(a), seed)
        r -= 0.018 * math.exp(-((v - 0.46) / 0.13) ** 2) * max(0.0, math.cos(a + PI / 2)) ** 2      # hundido por los golpes
        k = min(1.0, min(v, f) / 0.045)
        r *= math.sqrt(max(0.0, 1 - (1 - k) ** 2)) * 0.12 + 0.88 if k < 1 else 1.0
        return (r * math.cos(a), r * math.sin(a), z)
    surf(mb, saco, 96, 90, "canvas")
    for v, s in ((0.0, 1), (1.0, -1)):                        # tapas
        N = 96
        c = [saco(k / N, v) for k in range(N)]
        z = c[0][2]
        loft(mb, [c if s > 0 else list(reversed(c))] + [[(x * k, y * k, z + s * dz) for (x, y, _) in (c if s > 0 else list(reversed(c)))] for (k, dz) in ((0.93, 0.008), (0.75, 0.012), (0.45, 0.013), (0.1, 0.013))], "canvas", cap0=False, soft=True)
    for v0, m in ((0.075, "burlap"), (0.40, "geotextile"), (0.47, "geotextile"), (0.90, "burlap")):        # cinchos y cinta
        hw = 0.022 if m == "burlap" else 0.030

        def banda(u, w, v0=v0, hw=hw):
            x, y, z = saco(u, v0 + (w - 0.5) * 2 * hw / L)
            n = V((x, y, 0)).normalized() * (0.0030 + 0.0008 * nz(u * 20, w * 3, v0 * 9))
            return (x + n.x, y + n.y, z)
        surf(mb, banda, 96, 6, m)
    for k in range(4):                                        # argollas y cadenas
        a = PI / 4 + PI / 2 * k
        x, y, z = saco(a / (2 * PI), 0.075)
        d = V((math.cos(a), math.sin(a), 0))
        t = d.cross(V((0, 0, 1)))
        surf(mb, lambda u, v, a=a: tuple(V(saco((a + (v - 0.5) * 0.24) / (2 * PI), 0.13 - 0.125 * u)) + d * (0.0052 + 0.0006 * math.sin(u * 30))), 14, 4, "burlap", None, 0.002)
        c = V(saco(a / (2 * PI), 0.012)) + d * 0.010 + V((0, 0, 0.012))
        q = MB()
        with q.soft():
            q.tube([tuple(c + t * 0.018 * math.cos(b) + V((0, 0, 0.018 * math.sin(b)))) for b in np.linspace(0, 2 * PI, 25)], 0.0030, seg=12, mat="galvanized")
        mb.join(q)
        q.bm.free()
        cadena(mb, tuple(c + V((0, 0, 0.017))), (0.012 * math.cos(a), 0.012 * math.sin(a), -0.040), 0.030, 0.0025)
    q = MB()
    with q.soft():                                            # argolla central y gancho en S
        q.tube([(0.021 * math.cos(b), 0, -0.030 + 0.021 * math.sin(b)) for b in np.linspace(0, 2 * PI, 33)], 0.0040, seg=14, mat="galvanized")
    mb.join(q)
    q.bm.free()
    del rr
    return mb
