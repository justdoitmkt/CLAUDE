"""escuela_mando.py — cuarto de mando del jefe: escritorio de madera de dos cajoneras, estación de radio HF con baterías, sofá
vencido con cobija, librero con libros y trofeos, caja fuerte, mapa ficticio con chinches e hilo, alfombra.

Metros, z = 0 en el piso, frente hacia -Y. Medidas de mueble corriente: escritorio 1,52 x 0,76 x 0,76; sofá de tres plazas 2,00 x
0,88 x 0,82 con asiento a 0,43; librero 0,90 x 0,30 x 1,90; equipo HF de base 330 x 330 x 120.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts
from .escuela_campo import lathe, mug, nz_, off_, wood
from .escuela_mob import cloth_over, pipe, surf

PI = math.pi


def _pull(mb, M, w=0.10, mat="brass"):
    """Jaladera de concha: media copa estampada con dos tornillos."""
    def f(u, v):
        a = PI * u
        return (-w / 2 * math.cos(a) * (1 - 0.15 * v), -0.022 * math.sin(a) ** 0.6 * math.cos(v * PI / 2) - 0.001, 0.026 * v)
    surf(mb, f, 18, 7, mat, M=M, thick=-0.0012)
    for s in (-1, 1):
        disc(mb, M @ Vector((s * (w / 2 + 0.006), -0.0005, 0.006)), M.to_3x3() @ Vector((0, -1, 0)), 0.0042, 0.0016, "steel", seg=14, ch=0.0008)


def wood_desk(seed=0, w=1.52, d=0.76, h=0.76, mat="wood_worn", open_drawer=(0, 1)):
    """Escritorio de madera de dos cajoneras: cubierta con canto boleado y despostillado, costados entablerados, zoclo, cajones con
    frente rebajado y jaladera de concha, faldón. Quien se sienta queda en -Y (cajones hacia -Y)."""
    rr = rng(seed)
    mb = MB()
    bx(mb, (-w / 2, -d / 2, h - 0.034), (w / 2, d / 2, h), mat, r=0.010, seg=4)
    bx(mb, (-w / 2 + 0.030, -d / 2 + 0.030, h - 0.062), (w / 2 - 0.030, d / 2 - 0.030, h - 0.0342), mat, r=0.003, seg=2)
    pw = 0.41
    for s in (-1, 1):
        x0, x1 = sorted((s * (w / 2 - 0.040), s * (w / 2 - 0.040 - pw)))
        yf, yb = -d / 2 + 0.045, d / 2 - 0.045
        for x in (x0, x1 - 0.020):                            # costados con marco y tablero
            q = MB()
            q.box((x + 0.004, yf + 0.0002, 0.05), (x + 0.016, yb - 0.0002, h - 0.0622), mat)
            for (a, b, c, e) in ((yf, yf + 0.06, 0.05, h - 0.0622), (yb - 0.06, yb, 0.05, h - 0.0622), (yf + 0.0603, yb - 0.0603, 0.05, 0.12), (yf + 0.0603, yb - 0.0603, h - 0.125, h - 0.0622)):
                q.box((x, a, c), (x + 0.020, b, e), mat, bevel=0.0022, seg=2)
            mb.join(q)
            q.bm.free()
        bx(mb, (x0 + 0.0202, yb - 0.018, 0.05), (x1 - 0.0202, yb - 0.004, h - 0.0622), mat, r=0.001, seg=1)
        bx(mb, (x0 + 0.018, yf + 0.030, 0.0), (x1 - 0.018, yb - 0.030, 0.0498), mat, r=0.002, seg=1)
        zs = [0.072, 0.375, 0.530, h - 0.070]
        for k in range(3):
            z0, z1 = zs[k] + 0.004, zs[k + 1] - 0.004
            pull = 0.0
            if (k, s) == (open_drawer[1], -1 if open_drawer[0] == 0 else 1):
                pull = 0.22
            M = _T(0, -pull, 0)
            bx(mb, (x0 + 0.024, yf - 0.004, z0), (x1 - 0.024, yf + 0.015, z1), mat, r=0.004, seg=3, m=M)
            bx(mb, (x0 + 0.024 + 0.022, yf - 0.0075, z0 + 0.022), (x1 - 0.046, yf - 0.0041, z1 - 0.022), mat, r=0.0028, seg=2, m=M)
            _pull(mb, M @ _T((x0 + x1) / 2, yf - 0.0075, (z0 + z1) / 2 - 0.012), 0.095)
            q = MB()                                          # caja del cajón
            y1 = yb - 0.05
            for (a, b, c, e) in ((x0 + 0.034, x0 + 0.046, yf + 0.0152, y1), (x1 - 0.046, x1 - 0.034, yf + 0.0152, y1), (x0 + 0.0463, x1 - 0.0463, y1 - 0.012, y1)):
                q.box((a, c, z0 + 0.012), (b, e, z1 - 0.03), "plywood", bevel=0.001, seg=1)
            q.box((x0 + 0.0463, yf + 0.0152, z0 + 0.016), (x1 - 0.0463, y1 - 0.0123, z0 + 0.022), "plywood")
            mb.join(q, M)
            q.bm.free()
            bx(mb, (x0 + 0.0203, yf + 0.002, zs[k + 1] - 0.0035), (x1 - 0.0203, yf + 0.03, zs[k + 1] + 0.0035), mat, r=0.001, seg=1)
    bx(mb, (-w / 2 + 0.040 + pw + 0.0005, d / 2 - 0.075, 0.18), (w / 2 - 0.040 - pw - 0.0005, d / 2 - 0.060, h - 0.0622), mat, r=0.002, seg=1)
    bx(mb, (-w / 2 + 0.040 + pw + 0.0005, -d / 2 + 0.050, h - 0.150), (w / 2 - 0.040 - pw - 0.0005, -d / 2 + 0.068, h - 0.0622), mat, r=0.003, seg=2)
    return mb


# ------------------------------------------------------------------------------------------------------------ radio
def _knob(mb, M, r, h, mat="rubber", ribs=18):
    t = MB()
    n = ribs * 4
    P = []
    for (rad, z, k) in ((r, 0.0, 1), (r, h * 0.82, 1), (r * 0.94, h * 0.95, 0.5), (r * 0.84, h, 0.0)):
        P.append([M @ Vector(((rad - k * 0.0007 * (i % 4 < 2)) * math.cos(2 * PI * i / n), (rad - k * 0.0007 * (i % 4 < 2)) * math.sin(2 * PI * i / n), z)) for i in range(n)])
    loft(t, P, mat, cap0=True, cap1=True)
    mb.join(t)
    t.bm.free()
    bx(mb, (r * 0.35, -0.0007, h - 0.0002), (r * 0.80, 0.0007, h + 0.0004), "sign_white", r=0.0002, seg=1, m=M)


def transceiver(seed=0, w=0.33, h=0.125, d=0.32, mat="gunmetal", lit=True):
    """Equipo HF de base: gabinete con rejillas, frente con marco, carátula, medidor de aguja, perilla de sintonía grande con hueco
    para el dedo, nueve perillas, botonera, conector de micrófono, asas y patas de goma."""
    from .clinic_equipo import text
    rr = rng(seed)
    mb = MB()
    z0 = 0.012
    bx(mb, (-w / 2, -d / 2 + 0.012, z0), (w / 2, d / 2, z0 + h), mat, r=0.003, seg=2)
    for k in range(11):                                       # ranuras de la tapa
        for s in (-1, 1):
            bx(mb, (s * 0.075 - 0.052, 0.0 + k * 0.011, z0 + h - 0.0004), (s * 0.075 + 0.052, 0.0045 + k * 0.011, z0 + h + 0.0009), "rubber", r=0.0004, seg=1)
    yf = -d / 2 + 0.012
    bx(mb, (-w / 2 + 0.004, yf - 0.010, z0 + 0.004), (w / 2 - 0.004, yf - 0.0002, z0 + h - 0.004), "metal_paint", r=0.004, seg=3)
    F = lambda x, z, y=0.0: frame(Vector((x, yf - 0.010 - y, z0 + z)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))
    bx(mb, (-0.030, h * 0.60, -0.001), (0.085, h * 0.86, 0.0016), "rubber", r=0.0008, seg=1, m=F(0, 0))
    bx(mb, (-0.026, h * 0.63, 0.0017), (0.081, h * 0.83, 0.0021), "amber" if lit else "glass", r=0.0002, seg=1, m=F(0, 0))
    text(mb, f"{rr.integers(3, 29)}.{rr.integers(100, 999)}.{rr.integers(0, 9)}", 0.0125, 0.0004, "rubber", F(0.027, h * 0.73, 0.0021))
    bx(mb, (-0.135, h * 0.55, -0.001), (-0.060, h * 0.88, 0.0022), "rubber", r=0.0015, seg=2, m=F(0, 0))      # medidor
    bx(mb, (-0.131, h * 0.585, 0.0023), (-0.064, h * 0.85, 0.0026), "sign_white", r=0.0002, seg=1, m=F(0, 0))
    t = MB()
    a0 = rr.uniform(0.7, 1.7)
    c = Vector((-0.0975, h * 0.57, 0.0030))
    t.tube([F(0, 0) @ c, F(0, 0) @ (c + Vector((0.027 * math.cos(a0), 0.027 * math.sin(a0), 0)))], 0.0005, seg=6, mat="sign_red")
    for k in range(11):
        a = PI * (0.18 + 0.64 * k / 10)
        q = c + Vector((0.026 * math.cos(a), 0.026 * math.sin(a), -0.0002))
        t.tube([F(0, 0) @ q, F(0, 0) @ (q + Vector((0.0035 * math.cos(a), 0.0035 * math.sin(a), 0)))], 0.0003, seg=5, mat="rubber")
    mb.join(t)
    t.bm.free()
    _knob(mb, F(0.018, h * 0.30), 0.027, 0.020, ribs=24)      # sintonía
    lathe(mb, [(0.0, 0.0206), (0.0045, 0.0206), (0.0065, 0.0212), (0.0075, 0.0203)], "gunmetal", F(0.018, h * 0.30) @ _T(0.015, 0, 0), seg=18)
    for (x, z, r) in ((0.125, 0.76, 0.011), (0.125, 0.48, 0.011), (0.125, 0.20, 0.011), (0.088, 0.20, 0.008), (0.088, 0.42, 0.008), (-0.045, 0.33, 0.009), (-0.045, 0.13, 0.009), (-0.080, 0.33, 0.009), (-0.080, 0.13, 0.009)):
        _knob(mb, F(x, h * z) @ _Rz(rr.uniform(-140, 140)), r, 0.013, ribs=14)
    lathe(mb, [(0.0, 0.004), (0.006, 0.004), (0.0065, 0.006), (0.0095, 0.006), (0.0105, 0.0)], "steel", F(-0.130, h * 0.18), seg=28)
    for k in range(6):
        bx(mb, (-0.145 + k * 0.0125, h * 0.445, 0.0), (-0.1355 + k * 0.0125, h * 0.495, 0.0035), "plastic", r=0.001, seg=1, m=F(0, 0))
    for s in (-1, 1):
        x = s * (w / 2 + 0.0005)
        pipe(mb, [(x + s * 0.002, yf - 0.006, z0 + 0.018), (x + s * 0.002, yf - 0.040, z0 + 0.018), (x + s * 0.002, yf - 0.040, z0 + h - 0.018), (x + s * 0.002, yf - 0.006, z0 + h - 0.018)], 0.0045, "steel", bend=0.012, seg=16)
        for y in (-d / 2 + 0.05, d / 2 - 0.05):
            lathe(mb, [(0.0, 0.0), (0.011, 0.0), (0.0125, 0.003), (0.0115, z0 + 0.001), (0.0, z0 + 0.001)], "rubber", _T(s * (w / 2 - 0.035), y, 0), seg=20)
    return mb


def car_battery(seed=0):
    """Batería de auto grupo 24: caja con costillas, tapa, seis tapones, bornes de plomo con terminales y asa de cordón."""
    mb = MB()
    L, W, H = 0.26, 0.173, 0.20
    bx(mb, (-L / 2, -W / 2, 0), (L / 2, W / 2, H - 0.030), "rubber", r=0.006, seg=3)
    for k in range(13):
        for s in (-1, 1):
            x = -L / 2 + 0.022 + k * 0.018
            bx(mb, (x, s * W / 2 - 0.0015, 0.02), (x + 0.006, s * W / 2 + 0.0015, H - 0.045), "rubber", r=0.0012, seg=2)
    bx(mb, (-L / 2 - 0.003, -W / 2 - 0.003, H - 0.0298), (L / 2 + 0.003, W / 2 + 0.003, H - 0.004), "plastic", r=0.005, seg=3)
    bx(mb, (-L / 2 + 0.012, -0.045, H - 0.006), (L / 2 - 0.012, 0.028, H + 0.006), "plastic", r=0.004, seg=3)
    for k in range(6):
        lathe(mb, [(0.0, H + 0.009), (0.009, H + 0.009), (0.0105, H + 0.0075), (0.0105, H + 0.005), (0.0, H + 0.005)], "sign_red" if k % 6 == 0 else "plastic", _T(-L / 2 + 0.032 + k * 0.0392, -0.010, 0), seg=20)
    bx(mb, (-0.075, -W / 2 - 0.0022, 0.05), (0.075, -W / 2 - 0.0008, 0.13), "sign_red", r=0.0004, seg=1)
    for (s, m) in ((-1, "sign_red"), (1, "rubber")):
        x = s * (L / 2 - 0.030)
        lathe(mb, [(0.0095, H - 0.004), (0.0088, H + 0.015), (0.0075, H + 0.017), (0.0, H + 0.017)], "steel", _T(x, 0.058, 0), seg=24)
        lathe(mb, [(0.0092, H + 0.002), (0.0150, H + 0.002), (0.0155, H + 0.004), (0.0155, H + 0.012), (0.0150, H + 0.0135), (0.0092, H + 0.0135)], "brass", _T(x, 0.058, 0), seg=24)
        bx(mb, (x - 0.007, 0.030, H + 0.003), (x + 0.007, 0.046, H + 0.0125), "brass", r=0.0015, seg=2)
        hexbolt(mb, (x + 0.007, 0.036, H + 0.008), (1, 0, 0), 0.006, "steel")
    mb.posts = [Vector((-(L / 2 - 0.030), 0.030, H + 0.008)), Vector((L / 2 - 0.030, 0.030, H + 0.008))]
    return mb


def _desk_mic(mb, M):
    lathe(mb, [(0.0, 0.0), (0.050, 0.0), (0.054, 0.004), (0.052, 0.014), (0.036, 0.024), (0.014, 0.030), (0.008, 0.036), (0.0065, 0.05), (0.0065, 0.15), (0.0, 0.15)], "gunmetal", M, seg=40)
    Q = M @ _T(0, -0.006, 0.165) @ _Rx(62)
    lathe(mb, [(0.0, -0.050), (0.010, -0.049), (0.014, -0.044), (0.0165, -0.01), (0.0205, 0.0), (0.0215, 0.004), (0.0215, 0.030), (0.019, 0.044), (0.012, 0.052), (0.0, 0.0545)], "steel", Q, seg=32)
    for k in range(5):
        lathe(mb, [(0.0216, 0.006 + k * 0.0055), (0.0226, 0.0075 + k * 0.0055), (0.0216, 0.009 + k * 0.0055)], "gunmetal", Q, seg=32)
    bx(mb, (-0.016, -0.046, 0.018), (0.016, -0.026, 0.026), "sign_red", r=0.003, seg=2, m=M)


def _headset(mb, M):
    pts = [(0.078 * math.cos(a), 0.0, 0.055 + 0.092 * math.sin(a)) for a in np.linspace(-0.25, PI + 0.25, 25)]
    pipe(mb, [M @ Vector(p) for p in pts], 0.0045, "steel", bend=0.02, seg=14)
    pts = [(0.079 * math.cos(a), 0.0, 0.0555 + 0.095 * math.sin(a)) for a in np.linspace(0.7, PI - 0.7, 17)]
    pipe(mb, [M @ Vector(p) for p in pts], 0.0095, "vinyl", bend=0.02, seg=16)
    for s in (-1, 1):
        Q = M @ _T(s * 0.076, 0, 0.034) @ _Ry(-90 * s)
        lathe(mb, [(0.0, -0.016), (0.026, -0.015), (0.034, -0.010), (0.036, 0.0), (0.036, 0.004)], "gunmetal", Q, seg=32)
        lathe(mb, [(0.020, 0.018), (0.028, 0.0225), (0.036, 0.018), (0.040, 0.011), (0.037, 0.004), (0.034, 0.003), (0.018, 0.008), (0.0, 0.009)], "vinyl", Q, seg=32)


def radio_station(seed=0, w=1.70, d=0.70, h=0.75):
    """Mesa de radio: bastidor de ángulo con cubierta de tablón, dos equipos HF apilados, uno chico, fuente, micrófono de pedestal,
    audífonos, bitácoras, tres baterías abajo con cables a los bornes, cableado que baja y coaxial que sube por el muro (y = +d/2)."""
    from .escuela_mob import _angle
    from .municion import wire
    rr = rng(seed)
    mb = MB()
    for s in (-1, 1):
        for sy in (-1, 1):
            _angle(mb, (s * (w / 2 - 0.02), sy * (d / 2 - 0.02), 0.0), (s * (w / 2 - 0.02), sy * (d / 2 - 0.02), h - 0.034), 0.038, 0.004, "metal_paint", (-s, 0, 0), (0, -sy, 0))
        _angle(mb, (s * (w / 2 - 0.0205), -d / 2 + 0.025, 0.14), (s * (w / 2 - 0.0205), d / 2 - 0.025, 0.14), 0.038, 0.004, "metal_paint", (-s, 0, 0), (0, 0, 1))
    for sy in (-1, 1):
        _angle(mb, (-w / 2 + 0.025, sy * (d / 2 - 0.0205), h - 0.0345), (w / 2 - 0.025, sy * (d / 2 - 0.0205), h - 0.0345), 0.038, 0.004, "metal_paint", (0, -sy, 0), (0, 0, -1))
    for k in range(3):
        y = -d / 2 + d * (k + 0.5) / 3
        wood(mb, (-w / 2 - 0.01, y, h - 0.017), (w / 2 + 0.01, y, h - 0.017), d / 3 - 0.003, 0.033, "wood", seed=seed + k)
    for k in range(3):
        y = -d / 2 + 0.06 + (d - 0.12) * k / 2
        wood(mb, (-w / 2 + 0.01, y, 0.1535), (w / 2 - 0.01, y, 0.1535), 0.19, 0.019, "wood_grey", seed=seed + 20 + k)
    gear = [(transceiver(seed + 1), -0.52, 0.10, h, 4), (transceiver(seed + 2, 0.33, 0.115, 0.30, "metal_paint"), -0.515, 0.11, h + 0.138, 2), (transceiver(seed + 3, 0.27, 0.095, 0.26, "gunmetal", False), -0.10, 0.12, h, -5),
            (transceiver(seed + 4, 0.27, 0.075, 0.24, "metal_paint", False), -0.10, 0.12, h + 0.108, -3)]
    for (g, x, y, z, a) in gear:
        mb.join(g, _T(x, y, z) @ _Rz(a))
        g.bm.free()
    _desk_mic(mb, _T(0.20, -0.14, h) @ _Rz(20))
    _headset(mb, _T(0.45, -0.10, h + 0.010) @ _Rz(35) @ _Rx(-82) @ _T(0, 0.0, -0.05))
    for k in range(5):                                        # bitácoras apiladas
        bx(mb, (-0.105, -0.145, k * 0.017), (0.105, 0.145, k * 0.017 + 0.0162), str(rr.choice(["paper", "cardboard", "sign_blue", "metal_paint"])), r=0.002, seg=2, m=_T(0.62, 0.14, h) @ _Rz(rr.uniform(-9, 9)))
    bx(mb, (-0.10, -0.14, 0), (0.10, 0.14, 0.004), "paper", r=0.0008, seg=1, m=_T(0.02, -0.20, h) @ _Rz(-6))
    t = MB()
    t.cyl((0.09, -0.27, h + 0.0085), (0.24, -0.24, h + 0.0085), 0.0036, seg=6, mat="paint_yellow")
    mb.join(t)
    t.bm.free()
    mug(mb, _T(0.70, -0.20, h) @ _Rz(200))
    P = []
    for k, x in enumerate((-0.55, -0.18, 0.34)):
        b = car_battery(seed + k)
        M = _T(x, 0.0, 0.1635) @ _Rz(rr.uniform(-6, 6))
        P += [M @ p for p in b.posts]
        mb.join(b, M)
        b.bm.free()
    for (a, b, m) in ((P[1], P[3], "rubber"), (P[3], P[5], "rubber"), (P[0], P[2], "sign_red"), (P[2], P[4], "sign_red")):
        c = (a + b) / 2 + Vector((0, -0.05, 0.085))
        wire(mb, [a, a + Vector((0, -0.035, 0.045)), c, b + Vector((0, -0.035, 0.045)), b], 0.0042, m, seg=12)
    for (a, x, m) in ((P[0], -0.60, "sign_red"), (P[1], -0.50, "rubber"), (P[4], -0.12, "sign_red"), (P[5], -0.02, "rubber")):
        wire(mb, [a, a + Vector((0, 0.05, 0.05)), Vector(((a.x + x) / 2, d / 2 + 0.018, 0.42)), Vector((x, d / 2 + 0.020, h + 0.02)), Vector((x, d / 2 - 0.055, h + 0.055)), Vector((x, d / 2 - 0.078, h + 0.055))], 0.0036, m, seg=12)
    for (x, dx, r) in ((-0.46, -0.10, 0.0052), (-0.08, 0.06, 0.0045)):         # coaxiales al muro
        wire(mb, [(x, d / 2 - 0.085, h + 0.08), (x, d / 2 - 0.02, h + 0.085), (x + dx * 0.5, d / 2 + 0.022, h + 0.30), (x + dx, d / 2 + 0.028, h + 0.9), (x + dx * 0.9, d / 2 + 0.028, h + 1.9)], r, "rubber", seg=14)
    wire(mb, [(0.20, -0.09, h + 0.008), (0.19, 0.02, h + 0.006), (0.10, 0.02, h + 0.005), (0.075, -0.03, h + 0.02), (0.062, -0.048, h + 0.024)], 0.0026, "rubber", seg=10)
    return mb


# ------------------------------------------------------------------------------------------------------------ sofá
def _pad(mb, M, w, d, h, mat, seed=0, crown=0.03, dip=0.02, r=0.045, piping=True, nu=34, nv=30):
    """Cojín de hule espuma: superelipse blanda, corona arriba, hundido al centro por el uso, arrugas y ribete en las dos orillas."""
    rr = rng(seed)
    o = nz_(off_(rr))

    def out(a):
        c, s = math.cos(a), math.sin(a)
        n = 5.5
        k = (abs(c) ** n + abs(s) ** n) ** (-1 / n)
        return k * c, k * s

    def z_top(x, y):
        u, v = 2 * x / w, 2 * y / d
        b = max(0.0, 1 - u ** 4) * max(0.0, 1 - v ** 4)
        return h + crown * b - dip * math.exp(-(u / 0.5) ** 2 - (v / 0.55) ** 2) + 0.010 * o(x * 6, y * 6) * b + 0.0035 * o(x * 22, y * 22, 4) * b

    def fn(u, v):                                             # u = ángulo, v: 0 centro abajo .. 1 centro arriba
        c, s = out(2 * PI * u)
        if v < 0.25:
            k = v / 0.25
            return (c * k * (w / 2 - r * 0.6), s * k * (d / 2 - r * 0.6), 0.0)
        if v < 0.62:
            k = (v - 0.25) / 0.37
            b = 0.012 * math.sin(PI * k)
            e = r * 0.6 * (1 - math.sin(min(1, k * 4) * PI / 2)) + r * 0.6 * (1 - math.sin(min(1, (1 - k) * 4) * PI / 2))
            wr = 0.004 * o(u * 26, k * 3, 9)
            return (c * (w / 2 - e + b + wr), s * (d / 2 - e + b + wr), (h) * k)
        k = 1 - (v - 0.62) / 0.38
        x, y = c * k * (w / 2 - r * 0.6), s * k * (d / 2 - r * 0.6)
        zt = z_top(x, y) - 0.0
        e = min(1.0, (1 - k) / 0.12)
        return (x, y, h * (1 - e) + zt * e if e < 1 else zt)
    surf(mb, fn, nu * 3, nv, mat, M=M)
    if piping:
        t = MB()
        with t.soft():
            for z in (h * 0.055, h * 0.985):
                P = []
                for k in range(97):
                    c, s = out(2 * PI * k / 96)
                    P.append(M @ Vector((c * (w / 2 - r * 0.22), s * (d / 2 - r * 0.22), z)))
                t.tube(P, 0.0048, seg=8, mat=mat, caps=False)
        mb.join(t)
        t.bm.free()


def sofa(seed=0, w=2.0, mat="fabric", blanket=True, missing=None):
    """Sofá de tres plazas vencido: base tapizada con faldón, brazos de rollo, respaldo, tres asientos hundidos, tres respaldos
    flojos, patas torneadas y cobija encima. Frente a -Y."""
    rr = rng(seed)
    mb = MB()
    D, aw = 0.88, 0.22
    iw = w - 2 * aw
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe(mb, [(0.0, 0.0), (0.017, 0.0), (0.020, 0.006), (0.024, 0.05), (0.030, 0.085), (0.030, 0.10), (0.0, 0.10)], "wood_worn", _T(sx * (w / 2 - 0.10), sy * (D / 2 - 0.09), 0), seg=24)
    q = MB()
    with q.soft():
        q.box((-w / 2 + 0.03, -D / 2 + 0.035, 0.095), (w / 2 - 0.03, D / 2 - 0.02, 0.275), mat, bevel=0.022, seg=4)
    mb.join(q)
    q.bm.free()
    o = nz_(off_(rr))
    for s in (-1, 1):                                        # brazos: costado recto y rollo
        prof = []
        for a in np.linspace(-0.55 * PI, 1.05 * PI, 26):
            prof.append((0.105 * math.cos(a), 0.525 + 0.095 * math.sin(a)))
        prof = [(0.062, 0.10), (0.070, 0.20), (0.066, 0.34)] + [(max(x, 0.066) if z < 0.45 and x > 0 else x, z) for (x, z) in prof] + [(-0.072, 0.42), (-0.075, 0.25), (-0.070, 0.10)]
        P = [Vector((x, z, 0)) for (x, z) in prof]
        n = len(P)

        def fn(u, v, s=s):
            k = u * n
            i = int(k) % n
            p = P[i].lerp(P[(i + 1) % n], k - int(k))
            y = -D / 2 + 0.02 + (D - 0.04) * v
            e = min(1.0, min(v, 1 - v) / 0.035)
            sc = 0.90 + 0.10 * math.sin(e * PI / 2)
            w_ = 0.005 * o(v * 5, p.y * 9, s) + 0.0025 * o(v * 17, p.y * 26, s + 3)
            sag_ = -0.018 * math.exp(-((v - 0.45) / 0.22) ** 2) * (1 if p.y > 0.5 else 0)
            return (s * (w / 2 - aw / 2 - 0.004) + p.x * sc + w_, y, 0.36 + (p.y - 0.36) * sc + sag_)
        surf(mb, fn, 76, 40, mat)
        for v, sy in ((0.0, -1), (1.0, 1)):
            pts = [Vector(fn(k / 76, v)) for k in range(76)]
            q = MB()
            c = sum(pts, Vector()) / 76
            with q.soft():
                cv = q.bm.verts.new(c + Vector((0, sy * 0.012, 0)))
                vs = [q.bm.verts.new(p) for p in pts]
                mid = [q.bm.verts.new(p.lerp(c, 0.25) + Vector((0, sy * 0.010, 0))) for p in pts]
                for k in range(76):
                    j = (k + 1) % 76
                    q.face([vs[k], vs[j], mid[j], mid[k]], mat)
                    q.face([mid[k], mid[j], cv], mat)
            mb.join(q)
            q.bm.free()
            q = MB()
            with q.soft():
                q.tube(pts + [pts[0]], 0.0050, seg=10, mat=mat, caps=False)
            mb.join(q)
            q.bm.free()

    def back(u, v):                                           # respaldo tapizado con caída hacia atrás
        k = v * 4
        x = (u - 0.5) * (iw + 0.10)
        if k < 1:
            y, z = D / 2 - 0.26, 0.24 + 0.50 * k
        elif k < 2:
            a = (k - 1) * PI
            y, z = D / 2 - 0.26 + 0.115 * (1 - math.cos(a)), 0.74 + 0.075 * math.sin(a)
        else:
            y, z = D / 2 - 0.03, 0.74 - 0.63 * (k - 2) / 2
        y += 0.05 * (z - 0.24) * (1 if k < 1.5 else 0.5) + 0.006 * o(x * 5, z * 6, 40)
        return (x, y, z + 0.008 * o(x * 4, k, 42) * (1 if 1 <= k <= 2 else 0))
    surf(mb, back, 50, 56, mat)
    for u in (0.0, 1.0):                                      # costados del respaldo: tapa tapizada con vivo
        pts = [Vector(back(u, k / 56)) for k in range(57)]
        c = sum(pts, Vector()) / 57
        q = MB()
        with q.soft():
            vs = [q.bm.verts.new(p) for p in pts]
            cv = q.bm.verts.new(c + Vector((0.006 if u else -0.006, 0, 0)))
            for k in range(57):
                q.face([vs[k], vs[(k + 1) % 57], cv], mat)
            q.tube(pts, 0.0048, seg=10, mat=mat, caps=False)
        mb.join(q)
        q.bm.free()
    cw = iw / 3
    for k in range(3):
        x = -iw / 2 + cw * (k + 0.5)
        if missing != k:
            _pad(mb, _T(x, -0.115, 0.272) @ _Rz(rr.uniform(-1.6, 1.6)) @ _Rx(rr.uniform(-1, 1.5)), cw - 0.010, 0.63, 0.135, mat, seed + k, crown=0.026, dip=rr.uniform(0.018, 0.045))
        _pad(mb, _T(x + rr.uniform(-0.01, 0.01), 0.170, 0.425) @ _Rx(74 + rr.uniform(-4, 4)) @ _Rz(rr.uniform(-4, 4)) @ _T(0, 0.21, 0), cw - 0.014, 0.42, 0.10, mat, seed + 10 + k, crown=0.045, dip=0.012)
    if blanket:
        cloth_over(mb, _T(-iw / 2 + 0.42, -0.115, 0.0) @ _Rz(-90), 0.66, 1.0, 0.445, -0.36, 0.42, -0.24, 0.20, "wool_blue", seed=seed + 3, gather=0.55, amp=0.024, skew=0.5)
    return mb


# ------------------------------------------------------------------------------------------------------------ librero, trofeos, caja, mapa
def book(mb, M, w, h, t, mat, seed=0):
    """Libro de pie: lomo redondeado con cejas, tapas y bloque de hojas remetido. Lomo hacia -Y; w = fondo."""
    n = 8
    sp = [(t / 2 * math.sin(a), -0.004 * math.cos(a)) for a in np.linspace(-PI / 2, PI / 2, n)]
    q = MB()
    prof = [(-t / 2, w)] + [(x, y) for (x, y) in sp] + [(t / 2, w)] + [(t / 2 - 0.0022, w)] + [(x * (1 - 0.0044 / t), y + 0.0022) for (x, y) in reversed(sp)] + [(-t / 2 + 0.0022, w)]
    loft(q, [[(x, y, z) for (x, y) in prof] for z in (0.0, h)], mat)
    q.box((-t / 2 + 0.0023, 0.0030, 0.003), (t / 2 - 0.0023, w - 0.004, h - 0.003), "paper")
    for z in (h * 0.18, h * 0.80):
        q.box((-t / 2 * 0.92, -0.0046, z), (t / 2 * 0.92, -0.0020, z + 0.004), "brass" if seed % 3 else "sign_white")
    mb.join(q, M)
    q.bm.free()


def trophy(mb, M, H=0.34, seed=0, mat="brass"):
    """Copa: base de madera de dos cuerpos con placa, fuste torneado, copa con labio y dos asas."""
    k = H / 0.34
    bx(mb, (-0.050 * k, -0.050 * k, 0), (0.050 * k, 0.050 * k, 0.030 * k), "wood_worn", r=0.004 * k, seg=2, m=M)
    bx(mb, (-0.038 * k, -0.038 * k, 0.0302 * k), (0.038 * k, 0.038 * k, 0.062 * k), "wood_worn", r=0.003 * k, seg=2, m=M)
    bx(mb, (-0.024 * k, -0.0392 * k, 0.038 * k), (0.024 * k, -0.0378 * k, 0.055 * k), mat, r=0.0004, seg=1, m=M)
    pr = [(0.0, 0.062), (0.030, 0.062), (0.031, 0.066), (0.022, 0.073), (0.011, 0.082), (0.008, 0.100), (0.012, 0.112), (0.017, 0.118), (0.012, 0.124), (0.009, 0.136), (0.014, 0.152), (0.034, 0.170), (0.050, 0.200), (0.058, 0.240),
          (0.060, 0.290), (0.064, 0.325), (0.0665, 0.334), (0.0650, 0.336), (0.0620, 0.328), (0.0575, 0.290), (0.0555, 0.240), (0.047, 0.203), (0.030, 0.176), (0.0, 0.166)]
    lathe(mb, [(r * k, z * k) for (r, z) in pr], mat, M, seg=44)
    for s in (-1, 1):
        pipe(mb, [M @ (Vector(p) * k) for p in ((s * 0.0605, 0, 0.300), (s * 0.095, 0, 0.318), (s * 0.102, 0, 0.260), (s * 0.075, 0, 0.225), (s * 0.052, 0, 0.206))], 0.0042 * k, mat, bend=0.022 * k, seg=14)


def bookcase(seed=0, w=0.90, d=0.30, h=1.90, shelves=5, fill=0.8, trophies=3, mat="wood_worn"):
    """Librero de madera: costados, entrepaños pandeados, cornisa, zoclo, respaldo; libros parados, caídos y apilados, trofeos arriba."""
    rr = rng(seed)
    mb = MB()
    T = 0.020
    for s in (-1, 1):
        bx(mb, (min(s * w / 2, s * (w / 2 - T)), -d / 2, 0.0), (max(s * w / 2, s * (w / 2 - T)), d / 2, h - 0.0002), mat, r=0.0025, seg=2)
    bx(mb, (-w / 2 + T + 0.0002, d / 2 - 0.007, 0.06), (w / 2 - T - 0.0002, d / 2 - 0.001, h - 0.0002), "plywood", r=0.0008, seg=1)
    bx(mb, (-w / 2 - 0.018, -d / 2 - 0.018, h), (w / 2 + 0.018, d / 2 + 0.002, h + 0.024), mat, r=0.008, seg=3)
    bx(mb, (-w / 2 + T + 0.0002, -d / 2 + 0.012, 0.0), (w / 2 - T - 0.0002, -d / 2 + 0.030, 0.0598), mat, r=0.002, seg=1)
    iw = w - 2 * T - 0.0006
    zs = [0.06 + (h - 0.08) * k / shelves for k in range(shelves)]
    mats = ["sign_red", "sign_blue", "sign_green", "gunmetal", "wool_blue", "canvas", "vinyl", "cardboard", "fabric"]
    for i, z in enumerate(zs):
        sag = rr.uniform(0.001, 0.008) if i else 0.0
        zf = lambda x, sag=sag, z=z: z + T - sag * (1 - (2 * x / iw) ** 2)
        prof = lambda x, zf=zf: [(x, -d / 2 + 0.004, zf(x) - T), (x, d / 2 - 0.0072, zf(x) - T), (x, d / 2 - 0.0072, zf(x)), (x, -d / 2 + 0.006, zf(x)), (x, -d / 2 + 0.004, zf(x) - 0.002)]
        loft(mb, [prof(-iw / 2 + iw * k / 12) for k in range(13)], mat)
        H = (h - 0.08) / shelves - T - 0.03
        x = -iw / 2 + 0.004
        end = iw / 2 * rr.uniform(-0.3, 1.0) if rr.random() < fill else -iw / 2
        lean = 0.0
        while x < end - 0.05:
            t_, hh, ww = rr.uniform(0.018, 0.052), min(H, rr.uniform(0.19, 0.29)), rr.uniform(0.145, 0.205)
            y0 = -d / 2 + rr.uniform(0.02, 0.05)
            book(mb, _T(x + t_ / 2, y0, zf(x) + 0.0008), ww, hh, t_, str(rr.choice(mats)), int(rr.integers(99)))
            x += t_ + 0.0008
        if x > -iw / 2 + 0.03 and x < iw / 2 - 0.16:          # último libro recargado
            t_, hh = 0.030, min(H - 0.01, 0.23)
            a = rr.uniform(12, 20)
            book(mb, _T(x + math.sin(math.radians(a)) * hh + 0.002, -d / 2 + 0.03, zf(x) + 0.0012) @ _Ry(-a) @ _T(t_ / 2, 0, 0), 0.17, hh, t_, str(rr.choice(mats)), 1)
            x += math.sin(math.radians(a)) * hh + t_ + 0.02
        if x < iw / 2 - 0.27 and rr.random() < 0.75:          # pila acostada
            z1 = zf(iw / 2 - 0.13) + 0.0008
            for k in range(int(rr.integers(2, 5))):
                t_ = rr.uniform(0.02, 0.045)
                book(mb, _T(iw / 2 - 0.02, -d / 2 + 0.03, z1 + t_ / 2) @ _Rz(rr.uniform(0, 4)) @ _Ry(-90), 0.18, 0.225, t_, str(rr.choice(mats)), k)
                z1 += t_ + 0.0012
    for k in range(trophies):
        x = -w / 2 + 0.14 + (w - 0.28) * k / max(1, trophies - 1)
        trophy(mb, _T(x, rr.uniform(-0.03, 0.03), h + 0.0242) @ _Rz(rr.uniform(-20, 20)), rr.uniform(0.22, 0.36), k, "brass" if k % 2 == 0 else "steel")
    return mb


def safe(seed=0, w=0.50, d=0.48, h=0.62, open_deg=62):
    """Caja fuerte de piso forzada: cuerpo de placa con marco, puerta gruesa con pernos, disco de combinación, manija de tres brazos,
    repisa adentro con fajillas y cajas de munición. Puerta hacia -Y."""
    from .municion import cardboard_ammo_box
    mb = MB()
    t = 0.045
    z0 = 0.045
    for (a, b) in (((-w / 2, -d / 2 + 0.0, z0), (-w / 2 + t, d / 2, z0 + h)), ((w / 2 - t, -d / 2, z0), (w / 2, d / 2, z0 + h)), ((-w / 2 + t + 0.0002, -d / 2 + 0.0004, z0), (w / 2 - t - 0.0002, d / 2, z0 + t)),
                   ((-w / 2 + t + 0.0002, -d / 2 + 0.0004, z0 + h - t), (w / 2 - t - 0.0002, d / 2, z0 + h)), ((-w / 2 + t + 0.0002, d / 2 - t, z0 + t + 0.0002), (w / 2 - t - 0.0002, d / 2 - 0.0004, z0 + h - t - 0.0002))):
        bx(mb, a, b, "gunmetal", r=0.005, seg=3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe(mb, [(0.0, 0.0), (0.026, 0.0), (0.030, 0.004), (0.030, 0.030), (0.022, 0.0445), (0.0, 0.0445)], "rubber", _T(sx * (w / 2 - 0.06), sy * (d / 2 - 0.06), 0), seg=28)
    bx(mb, (-w / 2 + t + 0.0005, -d / 2 + 0.07, z0 + 0.30), (w / 2 - t - 0.0005, d / 2 - t - 0.0005, z0 + 0.306), "gunmetal", r=0.001, seg=1)
    dw, dh = w - 2 * t - 0.004, h - 2 * t - 0.004
    hx = -w / 2 + t + 0.002
    M = _T(hx, -d / 2 + 0.004, z0 + t + 0.002) @ _Rz(-open_deg)
    bx(mb, (0, 0, 0), (dw, 0.055, dh), "gunmetal", r=0.004, seg=3, m=M)
    bx(mb, (0.03, -0.004, 0.03), (dw - 0.03, -0.0002, dh - 0.03), "metal_paint", r=0.003, seg=2, m=M)
    F = lambda x, z: M @ frame(Vector((x, -0.004, z)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0)))
    lathe(mb, [(0.034, 0.0), (0.034, 0.004), (0.031, 0.006), (0.024, 0.007), (0.022, 0.020), (0.019, 0.022), (0.0, 0.022)], "steel", F(dw * 0.62, dh * 0.66), seg=48)
    for k in range(20):
        bx(mb, (0.0255, -0.0004, 0.0066), (0.030, 0.0004, 0.0073), "rubber", r=0.0001, seg=1, m=F(dw * 0.62, dh * 0.66) @ _Rz(18 * k))
    c = F(dw * 0.62, dh * 0.38)
    lathe(mb, [(0.0, 0.034), (0.014, 0.034), (0.017, 0.030), (0.017, 0.014), (0.024, 0.006), (0.026, 0.0)], "steel", c, seg=32)
    for k in range(3):
        a = 2 * PI * k / 3 + 0.4
        pipe(mb, [c @ Vector((0.010 * math.cos(a), 0.010 * math.sin(a), 0.024)), c @ Vector((0.070 * math.cos(a), 0.070 * math.sin(a), 0.030))], 0.0058, "steel", seg=18)
        lathe(mb, [(0.0, 0.0095), (0.0070, 0.0065), (0.0095, 0.0), (0.0070, -0.0065), (0.0, -0.0095)], "steel", c @ _T(0.073 * math.cos(a), 0.073 * math.sin(a), 0.0303), seg=20)
    for z in (0.08, dh / 2, dh - 0.08):                       # pernos corridos
        t_ = MB()
        t_.cyl(M @ Vector((dw - 0.002, 0.034, z)), M @ Vector((dw + 0.024, 0.034, z)), 0.0105, seg=26, mat="steel")
        t_.cyl(Vector((hx - 0.004, -d / 2 - 0.004, z0 + t + z - 0.03)), Vector((hx - 0.004, -d / 2 - 0.004, z0 + t + z + 0.03)), 0.0085, seg=22, mat="gunmetal")
        mb.join(t_)
        t_.bm.free()
    for k in range(3):
        b = cardboard_ammo_box(seed=seed + k)
        zz = min(v.co.z for v in b.bm.verts)
        mb.join(b, _T(-0.10 + 0.10 * k, 0.05, z0 + 0.3065 - zz) @ _Rz(90 + 5 * k))
        b.bm.free()
    for k in range(6):
        bx(mb, (-0.078, -0.033, 0), (0.078, 0.033, 0.011), "paper", r=0.001, seg=1, m=_T(-0.06 + 0.10 * (k % 2), 0.02, z0 + t + 0.0005 + 0.0115 * (k // 2)) @ _Rz(4 * k - 9))
    return mb


def wall_map(w=1.50, h=1.05, seed=0, pins=9):
    """Mapa topográfico ficticio de una isla (curvas de nivel, costa, caminos y cuadrícula impresos), papel con dobleces y esquinas
    levantadas, chinches y estambre rojo entre puntos. Respaldo en y = 0, frente a -Y, z = 0 abajo."""
    rr = rng(seed)
    o = nz_(off_(rr))
    mb = MB()

    def elev(x, z):
        u, v = 2 * x / w, 2 * (z - h / 2) / h
        return 1.05 - (u / 0.80) ** 2 - (v / 0.74) ** 2 + 0.95 * o(u * 1.3, v * 1.1) + 0.42 * o(u * 3.1, v * 2.7, 4) + 0.14 * o(u * 8, v * 7, 8)

    def pap(x, z, k=0.0):
        d = 0.0035 + 0.0035 * abs(math.sin(PI * 4 * (x / w + 0.5))) ** 0.35 * 0.6 + 0.002 * abs(math.sin(PI * 2 * z / h)) ** 0.35
        c = max(0.0, (x / (w / 2) * 0.5 + (1 - z / h) * 0.5) - 0.86) / 0.14
        return -(d + 0.06 * c * c + k)
    surf(mb, lambda u, v: ((u - 0.5) * w, pap((u - 0.5) * w, v * h), v * h), 60, 44, "paper", thick=-0.0006)
    NX, NZ = 116, 82
    m = 0.045
    gx, gz = np.linspace(-w / 2 + m, w / 2 - m, NX), np.linspace(m, h - m, NZ)
    E = np.array([[elev(x, z) for z in gz] for x in gx])
    t = MB()

    def stroke(a, b, wd, mat, k):
        d = Vector((b[0] - a[0], b[1] - a[1]))
        if d.length < 1e-5:
            return
        n = Vector((-d.y, d.x)).normalized() * wd / 2
        e = d.normalized() * wd * 0.35
        P = [(a[0] - e.x - n.x, a[1] - e.y - n.y), (b[0] + e.x - n.x, b[1] + e.y - n.y), (b[0] + e.x + n.x, b[1] + e.y + n.y), (a[0] - e.x + n.x, a[1] - e.y + n.y)]
        t.poly([(x, pap(x, z, k), z) for (x, z) in P], mat)
    for lev, wd, mat in [(0.0, 0.0030, "sign_blue")] + [(0.16 * k, 0.0018 if k % 4 == 0 else 0.0010, "metal_rust") for k in range(1, 10)]:
        for i in range(NX - 1):
            for j in range(NZ - 1):
                c = [(gx[i], gz[j], E[i, j]), (gx[i + 1], gz[j], E[i + 1, j]), (gx[i + 1], gz[j + 1], E[i + 1, j + 1]), (gx[i], gz[j + 1], E[i, j + 1])]
                pts = []
                for q in range(4):
                    a, b = c[q], c[(q + 1) % 4]
                    if (a[2] - lev) * (b[2] - lev) < 0:
                        f = (lev - a[2]) / (b[2] - a[2])
                        pts.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
                if len(pts) >= 2:
                    stroke(pts[0], pts[1], wd, mat, 0.0006)
                if len(pts) == 4:
                    stroke(pts[2], pts[3], wd, mat, 0.0006)
    for k in range(9):
        x = -w / 2 + m + (w - 2 * m) * k / 8
        for j in range(20):
            z = m + (h - 2 * m) * j / 20
            stroke((x, z), (x, z + (h - 2 * m) / 20), 0.0007, "gunmetal", 0.0004)
    for k in range(7):
        z = m + (h - 2 * m) * k / 6
        for j in range(28):
            x = -w / 2 + m + (w - 2 * m) * j / 28
            stroke((x, z), (x + (w - 2 * m) / 28, z), 0.0007, "gunmetal", 0.0004)
    land = [(gx[i], gz[j]) for i in range(8, NX - 8, 3) for j in range(8, NZ - 8, 3) if E[i, j] > 0.12]
    P = []
    while len(P) < pins and land:
        c = land[int(rr.integers(len(land)))]
        if all(math.hypot(c[0] - q[0], c[1] - q[1]) > 0.11 for q in P) or rr.random() < 0.004:
            P.append(c)
    for a, b in zip(P[:-1], P[1:]):                            # caminos sobre el terreno
        L = [(a[0] + (b[0] - a[0]) * s + 0.035 * o(s * 3, a[0] * 9, 60) * math.sin(PI * s), a[1] + (b[1] - a[1]) * s + 0.035 * o(s * 3, a[1] * 9, 61) * math.sin(PI * s)) for s in np.linspace(0, 1, 15)]
        for q, r_ in zip(L[:-1], L[1:]):
            stroke(q, r_, 0.0022, "sign_red", 0.0008)
    mb.join(t)
    t.bm.free()
    tips = []
    for (x, z) in P:
        y = pap(x, z)
        F = frame(Vector((x, y, z)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((rr.uniform(-0.15, 0.15), -1, rr.uniform(0, 0.25))).normalized())
        lathe(mb, [(0.0006, 0.0), (0.0006, 0.007), (0.0042, 0.0075), (0.0045, 0.009), (0.0026, 0.011), (0.0024, 0.017), (0.0044, 0.0185), (0.0040, 0.0205), (0.0, 0.0208)], str(rr.choice(["sign_red", "sign_green", "paint_yellow"])), F, seg=20)
        tips.append(F @ Vector((0, 0, 0.0095)))
    from .municion import rope
    for a, b in zip(tips[:-1], tips[1:]):
        rope(mb, [a.lerp(b, k / 8) - Vector((0, 0, 0.004 * math.sin(PI * k / 8))) for k in range(9)], 0.0011, mat="sign_red")
    for (x, z) in ((-w / 2 + 0.015, h - 0.015), (w / 2 - 0.015, h - 0.015), (-w / 2 + 0.015, 0.015), (0.0, h - 0.012)):
        lathe(mb, [(0.0, 0.0062), (0.0040, 0.0050), (0.0052, 0.0030), (0.0052, 0.0022), (0.0, 0.0022)], "brass", frame(Vector((x, pap(x, z) + 0.0018, z)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))), seg=18)
    return mb


def rug(w=2.2, d=1.5, seed=0, mat="wool_red"):
    """Tapete de lana de telar gastado: rombos escalonados al centro, cenefa, ondas de piso, orilla levantada y flecos en los extremos
    cortos. El dibujo va por celda de la malla (25 mm): no se debe reducir (ver ALIGERA)."""
    rr = rng(seed)
    o = nz_(off_(rr))
    mb = MB()

    def z(x, y):
        e = max(0.0, (x / (w / 2) + y / (d / 2)) / 2 - 0.86) / 0.14
        k = 0.007 * max(0.0, o(x * 1.4, y * 1.8)) + 0.016 * math.exp(-(((x - 0.3) + 0.35 * y) / 0.05) ** 2) * max(0.0, 0.6 + o(y * 2, 3))
        return 0.0075 + k + 0.045 * e ** 1.6
    # la retícula cae justo en los cantos de la cenefa: franjas rectas, con el desgaste en las ondas y no en el dibujo
    def ejes(L, m0):
        K = [0.0, m0, m0 + 0.012, m0 + 0.024, m0 + 0.082, m0 + 0.094, m0 + 0.106]
        K = K + [L - k for k in reversed(K)]
        out = [0.0]
        for a, b in zip(K[:-1], K[1:]):
            q = max(1, int(round((b - a) / 0.025)))
            out += [a + (b - a) * (i + 1) / q for i in range(q)]
        return out
    X, Y, m0, nr = ejes(w, 0.085), ejes(d, 0.085), 0.085, max(2, int(round(w / d * 2)))

    def banda(x, y):
        e = min(x, w - x, y, d - y) - m0
        if e < 0.106:
            return "wool_blue" if 0.024 < e < 0.082 else ("linen" if (0.0 < e < 0.012 or e > 0.094) else mat)
        P = (w - 2 * m0 - 0.212) / nr                         # rombos escalonados a lo largo del campo
        px = (x - m0 - 0.106) % P - P / 2
        a = abs(px) / (P * 0.5) + abs(y - d / 2) / (d / 2 - m0 - 0.106)
        if a > 1.18:
            return "wool_blue" if a > 1.62 else mat
        return next(m for t, m in ((0.16, "linen"), (0.40, "wool_blue"), (0.50, "linen"), (0.86, mat), (0.98, "linen"), (9.0, "wool_blue")) if a <= t)
    nu, nv = len(X) - 1, len(Y) - 1
    surf(mb, lambda u, v: (X[int(round(u * nu))] - w / 2, Y[int(round(v * nv))] - d / 2, z(X[int(round(u * nu))] - w / 2, Y[int(round(v * nv))] - d / 2)), nu, nv, mat, thick=0.0065,
         matf=lambda u, v: banda((X[int(u * nu)] + X[int(u * nu) + 1]) / 2, (Y[int(v * nv)] + Y[int(v * nv) + 1]) / 2))
    t = MB()
    n = int(d / 0.011)
    for s in (-1, 1):
        for k in range(n):
            y = -d / 2 + 0.005 + (d - 0.01) * k / (n - 1)
            if rr.random() < 0.13:
                continue
            L = rr.uniform(0.045, 0.075)
            x = s * (w / 2 - 0.003)
            zz = z(x, y) - 0.003
            t.tube([(x, y, zz), (x + s * L * 0.5, y + rr.uniform(-0.006, 0.006), max(zz * 0.4, 0.003)), (x + s * L, y + rr.uniform(-0.012, 0.012), 0.0022)], 0.0016, seg=6, mat="linen")
    mb.join(t)
    t.bm.free()
    return mb
