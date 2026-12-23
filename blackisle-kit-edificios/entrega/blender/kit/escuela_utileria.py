"""kit/escuela_utileria.py — la capa de uso diario del campamento de ESC_1: botas, lámparas, mochilas, papeles, repisas, radios, cables.

Convención: frente a -Y, z = 0 en el piso (o en la cubierta donde se apoya la pieza). Todo en metros.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import escuela_campo as ec
from . import escuela_mob as em
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, hexbolt

PI = math.pi


def _sp(c, e):
    return math.copysign(abs(c) ** e, c)


def _sm(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def softbox(mb, M, w, d, h, mat, seed=0, e1=0.38, e2=0.34, amp=0.006, bulge=0.0, sag=0.0, nu=72, nv=44):
    """Bulto de tela relleno: cajón redondeado y abombado con arrugas; apoyado en z = 0."""
    o = ec.nz_(ec.off_(rng(seed)))

    def f(u, v):
        a, b = 2 * PI * u, -PI / 2 + PI * v
        cb = _sp(math.cos(b), e2)
        x, y, z = _sp(math.cos(a), e1) * cb, _sp(math.sin(a), e1) * cb, 0.5 * (1 + _sp(math.sin(b), e2))
        k = 1 + bulge * math.sin(PI * z)
        n = amp * (o(x * 2.2, y * 2.2, z * 3.0) + 0.55 * o(x * 6 + 3, y * 6, z * 8)) * min(1.0, z * 6)
        s = 1 - sag * (1 - abs(x) ** 2) * (1 - abs(y) ** 2) * _sm(0.5, 1.0, z)
        return (x * w / 2 * k + n * _sp(math.cos(a), 1) * 1.0, y * d / 2 * k + n * math.sin(a), h * z * s + (n * 0.8 if z > 0.6 else 0.0))
    em.surf(mb, f, nu, nv, mat, M)


def ribbon(mb, pts, side, w, t, mat, M=None, n=6, stitch=None):
    """Cinta plana (correa, tirante) que sigue `pts`; `side`: dirección del ancho."""
    P = em.fillet([Vector(p) for p in pts], 0.02, 5) if len(pts) > 2 else [Vector(p) for p in pts]
    acc = [0.0]
    for a, b in zip(P[:-1], P[1:]):
        acc.append(acc[-1] + (b - a).length)
    s = Vector(side).normalized()

    def at(q):
        q *= acc[-1]
        i = next((j for j in range(1, len(acc)) if acc[j] >= q - 1e-9), len(acc) - 1)
        return P[i - 1].lerp(P[i], (q - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-9))
    nu = max(8, int(acc[-1] / 0.012))
    em.surf(mb, lambda u, v: tuple(at(u) + s * (w * (v - 0.5))), nu, n, mat, M, thick=t)


# ------------------------------------------------------------------------------------------------------------ calzado y equipaje
def _boot(mb, M, seed, side=1, lean=0.0):
    """Bota de trabajo talla 27: suela de hule con tacón y tacos, vira cosida, caña con lengüeta, ojillos y agujeta."""
    rr = rng(seed)
    o = ec.nz_(ec.off_(rr))
    L, H = 0.292, 0.205

    def outline(a, grow=0.0):
        """Horma en planta: a = 0 punta, talón en pi."""
        c, s = math.cos(a), math.sin(a)
        x = 0.148 + 0.146 * c
        t = x / L
        w = 0.036 + 0.017 * _sm(0.35, 0.72, t) - 0.006 * _sm(0.30, 0.5, t) * (1 - _sm(0.5, 0.65, t))
        y = w * _sp(s, 0.72) + side * 0.010 * _sm(0.45, 1.0, t)
        return x + grow * c, y + grow * _sp(s, 0.8)

    def upper(u, v):
        a = 2 * PI * u
        z = 0.030 + (H - 0.030) * v
        x, y = outline(a)
        lx = L * (1 - _sm(0.030, 0.115, z)) + 0.152 * _sm(0.030, 0.115, z)      # el empeine sube hacia la caña
        toe = 1.0 - 0.10 * (1 - _sm(0.03, 0.06, z))
        t = x / 0.294
        back = 0.006 * math.sin(PI * min(1.0, v * 1.4))
        xx = back + (lx - back) * t * toe + (1 - toe) * 0.05
        ww = 1.0 - 0.10 * _sm(0.05, 0.12, z) + 0.12 * _sm(0.15, 0.205, z)
        cr = 0.0042 * o(xx * 22, y * 16, z * 26) * (0.3 + _sm(0.05, 0.10, z))
        crease = -0.0035 * math.exp(-((xx - 0.205) / 0.008) ** 2) * (1 if z > 0.045 else 0)
        zz = z + lean * xx * _sm(0.1, 0.2, z) + (0.012 * (1 - t) * _sm(0.6, 1.0, v))
        return xx + cr * math.cos(a) + side * 0.0, y * ww + cr * math.sin(a), zz + crease
    em.surf(mb, upper, 88, 46, "cable", M, thick=0.0042, back="burlap")
    q = MB()                                                  # suela: planta, vira, tacón y tacos

    def ring(z, g):
        return [q.bm.verts.new((*outline(2 * PI * k / 72, g), z)) for k in range(72)]
    R = [ring(0.011, 0.0025), ring(0.013, 0.0045), ring(0.027, 0.0050), ring(0.0305, 0.0040), ring(0.0318, -0.004)]
    with q.soft():
        for A, B in zip(R[:-1], R[1:]):
            for k in range(72):
                q.face([A[k], A[(k + 1) % 72], B[(k + 1) % 72], B[k]], "rubber")
        q.face(R[0][::-1], "rubber")
        q.face(R[-1], "rubber")
    mb.join(q, M)
    q.bm.free()
    for k in range(9):                                        # tacos y tacón
        x = 0.105 + 0.021 * k
        w = 0.030 + 0.016 * _sm(0.12, 0.2, x) - 0.018 * _sm(0.24, 0.29, x)
        for s in (-1, 1):
            bx(mb, (x, (0.004 if s > 0 else -w) + side * 0.010 * _sm(0.13, 0.29, x), 0.0), (x + 0.014, (w if s > 0 else -0.004) + side * 0.010 * _sm(0.13, 0.29, x), 0.0125), "rubber", r=0.0015, seg=2, m=M)
    bx(mb, (0.004, -0.034, 0.0), (0.078, 0.034, 0.0125), "rubber", r=0.004, seg=3, m=M)
    def skin(u, v, h=0.0):
        """Punto sobre la piel de la bota, separado h por la normal."""
        p = Vector(upper(u, v))
        n = (Vector(upper(u + 0.004, v)) - Vector(upper(u - 0.004, v))).cross(Vector(upper(u, min(1.0, v + 0.01))) - Vector(upper(u, max(0.0, v - 0.01))))
        n = n.normalized() if n.length > 1e-12 else Vector((1, 0, 0))
        return p + n * h, n

    def patch(u0, u1, v0, v1, nu, nv, h=0.0026):              # pieza de cuero encimada y cosida
        em.surf(mb, lambda u, v: tuple(skin(u0(v) + (u1(v) - u0(v)) * u, v0 + (v1 - v0) * v, h)[0]), nu, nv, "cable", M, thick=0.0022)
    k_ = lambda c: (lambda v: c)  # noqa: E731
    patch(k_(-0.125), k_(0.125), 0.02, 0.24, 40, 10)          # puntera
    patch(k_(0.39), k_(0.61), 0.02, 0.50, 30, 18)             # contrafuerte
    for s in (-1, 1):                                         # chapetones de los ojillos: abren hacia el empeine
        patch(*((lambda v: 0.034, lambda v: 0.135 - 0.02 * v) if s > 0 else (lambda v: -0.135 + 0.02 * v, lambda v: -0.034)), 0.36, 0.985, 14, 30)
    lace = []
    for k in range(7):                                        # ojillos y agujeta en zigzag
        for s in (-1, 1):
            q, n = skin(s * 0.052, 0.42 + 0.085 * k, 0.0026)
            disc(mb, M @ q, M.to_3x3() @ n, 0.0038, 0.0014, "steel", seg=16, ch=0.0005)
            lace.append((k, s, q + n * 0.0030, n))
    zz = []
    for k in range(7):
        a, b = [q for q in lace if q[0] == k]
        if k % 2:
            a, b = b, a
        mid = (a[2] + b[2]) / 2 + (a[3] + b[3]).normalized() * 0.0045
        zz += [a[2], mid, b[2]]
    em.pipe(mb, [M @ p for p in zz], 0.0019, "canvas", bend=0.004, seg=8)
    e, n = lace[-1][2], (lace[-1][3] + lace[-2][3]).normalized()
    for s in (-1, 1):                                         # moño flojo
        em.pipe(mb, [M @ e, M @ (e + n * 0.010 + Vector((0, s * 0.014, 0.004))), M @ (e + n * 0.016 + Vector((0, s * 0.030, -0.018))), M @ (e + n * 0.012 + Vector((0, s * 0.022, -0.040))), M @ (e + n * 0.007)], 0.0018, "canvas", bend=0.010, seg=8)
        em.pipe(mb, [M @ e, M @ (e + n * 0.012 + Vector((0, s * 0.010, -0.012))), M @ (e + n * 0.018 + Vector((0, s * (0.016 + rr.uniform(0, 0.01)), -0.052)))], 0.0018, "canvas", bend=0.010, seg=8)


def boots(seed=0, fallen=False):
    """Par de botas al pie de la cama; con fallen una queda volcada."""
    rr = rng(seed)
    mb = MB()
    _boot(mb, _T(-0.075, 0.15, 0) @ _Rz(-90 + rr.uniform(-9, 9)), seed, 1, rr.uniform(-0.1, 0.15))
    if fallen:
        _boot(mb, _T(0.12, 0.10, 0.052) @ _Rz(-90 + rr.uniform(10, 40)) @ _Rx(-90), seed + 1, -1, 0.1)
    else:
        _boot(mb, _T(0.055, 0.15 + rr.uniform(-0.03, 0.03), 0) @ _Rz(-90 + rr.uniform(-14, 9)), seed + 1, -1, rr.uniform(-0.1, 0.2))
    return mb


def duffel(seed=0, L=0.72, R=0.165, mat="canvas"):
    """Bolsa de lona cilíndrica, a medio llenar: aplastada por su peso, cierre, dos asas de cinta, refuerzos y correa."""
    rr = rng(seed)
    o = ec.nz_(ec.off_(rr))
    mb = MB()

    def body(u, v):
        a, s = 2 * PI * u, 2 * v - 1
        e = (1 - abs(s) ** 7) ** 0.42 if abs(s) < 1 else 0.0
        k = 0.86 + 0.14 * o(s * 1.6, 0.0, 4.0)
        ry, rz = R * 1.13 * e * k, R * 0.86 * e * k
        c, q = math.cos(a), math.sin(a)
        wr = 0.008 * o(s * 7, c * 1.5, q * 1.5) + 0.0045 * o(s * 17, c * 4, q * 4) * (0.4 + 0.6 * abs(s))
        z = rz * q
        z = max(z, -rz * 0.80) + rz * 0.80                    # se aplana contra el piso
        return s * L / 2, (ry + wr) * c, z + (wr if q > -0.4 else 0.0) * max(q, 0.0)
    em.surf(mb, body, 84, 90, mat)

    def top(x, w=0.0):
        s = 2 * x / L
        u = 0.25 + w
        return Vector(body(u, (s + 1) / 2))
    zs = [top(x) + Vector((0, 0, 0.0012)) for x in np.linspace(-L * 0.40, L * 0.40, 60)]
    ribbon(mb, zs, (0, 1, 0), 0.030, 0.0015, "cable")
    em.pipe(mb, [p + Vector((0, 0, 0.0022)) for p in zs], 0.0024, "gunmetal", seg=8)
    bx(mb, (zs[8].x - 0.006, zs[8].y - 0.005, zs[8].z + 0.002), (zs[8].x + 0.010, zs[8].y + 0.005, zs[8].z + 0.007), "steel", r=0.001, seg=2)
    ribbon(mb, [zs[8] + Vector((0.008, 0, 0.005)), zs[8] + Vector((0.030, 0.006, 0.006)), zs[8] + Vector((0.052, 0.016, 0.002))], (0, 1, 0.1), 0.008, 0.0012, "cable")
    for x in (-L * 0.20, L * 0.20):                           # cintas que rodean el cuerpo
        ring = [Vector(body(u, (2 * x / L + 1) / 2)) for u in np.linspace(0.02, 0.48, 40)]
        c = Vector((x, 0, R * 0.7))
        ribbon(mb, [p + (p - c).normalized() * 0.002 for p in ring], (1, 0, 0), 0.036, 0.0022, "cable")
    for s in (-1, 1):                                         # asas
        u0 = 0.17 if s > 0 else 0.33
        a, b = Vector(body(u0, 0.30)), Vector(body(u0, 0.70))
        dz = 0.085 if s > 0 else 0.03
        pts = [a, a + Vector((0.02, s * 0.03, dz)), a.lerp(b, 0.5) + Vector((0, s * (0.03 if s > 0 else 0.085), dz + 0.012)), b + Vector((-0.02, s * 0.03, dz)), b]
        em.pipe(mb, pts, 0.0085, "cable", bend=0.05, seg=16)
    p0, p1 = Vector(body(0.03, 0.10)), Vector(body(0.03, 0.90))
    ribbon(mb, [p0, p0 + Vector((-0.02, 0.05, -0.05)), Vector((-0.20, R + 0.10, 0.003)), Vector((0.05, R + 0.17, 0.003)), Vector((0.24, R + 0.09, 0.003)), p1 + Vector((0.02, 0.05, -0.05)), p1], (0.0, 0.75, 0.66), 0.036, 0.0022, "cable")
    return mb


def backpack(seed=0, mat="canvas"):
    """Mochila de campaña de pie: cuerpo, tapa con dos correas y hebillas, bolsa frontal, dos laterales, asa, tirantes acolchados."""
    rr = rng(seed)
    mb = MB()
    softbox(mb, Matrix.Identity(4), 0.32, 0.20, 0.44, mat, seed, 0.42, 0.36, 0.011, 0.05)
    softbox(mb, _T(0, -0.012, 0.405), 0.33, 0.235, 0.085, mat, seed + 1, 0.42, 0.6, 0.008, 0.0)
    softbox(mb, _T(0, -0.120, 0.045), 0.235, 0.085, 0.215, mat, seed + 2, 0.40, 0.36, 0.007, 0.04)
    softbox(mb, _T(0, -0.128, 0.225), 0.245, 0.090, 0.045, mat, seed + 3, 0.42, 0.6, 0.004, 0.0)
    for s in (-1, 1):
        softbox(mb, _T(s * 0.185, 0.0, 0.050), 0.075, 0.135, 0.185, mat, seed + 4 + s, 0.42, 0.38, 0.006, 0.03)
        ribbon(mb, [(s * 0.075, -0.105, 0.470), (s * 0.075, -0.142, 0.445), (s * 0.075, -0.168, 0.300), (s * 0.075, -0.172, 0.210)], (1, 0, 0), 0.025, 0.002, "cable")
        for z in (0.335,):                                    # hebilla de escalera
            t = MB()
            c = Vector((s * 0.075, -0.1685, z))
            with t.soft():
                t.tube([c + Vector((0.018 * a, -0.002, 0.012 * b)) for (a, b) in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], 0.0020, seg=10, mat="steel")
                t.tube([c + Vector((-0.018, -0.003, 0)), c + Vector((0.018, -0.003, 0))], 0.0017, seg=10, mat="steel")
            mb.join(t)
            t.bm.free()
        q = MB()                                              # tirante acolchado
        ribbon(q, [(s * 0.060, 0.098, 0.430), (s * 0.075, 0.150, 0.400), (s * 0.095, 0.172, 0.270), (s * 0.115, 0.140, 0.130), (s * 0.130, 0.098, 0.070)], (1, 0, 0.1), 0.055, 0.010, "cable", n=8)
        mb.join(q)
        q.bm.free()
    em.pipe(mb, [(-0.045, 0.085, 0.455), (-0.030, 0.090, 0.500), (0.030, 0.090, 0.500), (0.045, 0.085, 0.455)], 0.007, "cable", bend=0.025, seg=14)
    # cobija enrollada bajo la tapa
    bed = str(rr.choice(["wool_blue", "burlap", "fabric"]))
    o = ec.nz_(ec.off_(rr))
    em.surf(mb, lambda u, v: ((v - 0.5) * 0.40, 0.01 + (0.058 + 0.004 * o(v * 9, math.cos(2 * PI * u), math.sin(2 * PI * u))) * math.cos(2 * PI * u), 0.541 + (0.055 + 0.004 * o(v * 9, math.cos(2 * PI * u), math.sin(2 * PI * u))) * math.sin(2 * PI * u)), 48, 48, bed)
    for s in (-1, 1):
        pts = [(s * 0.199, 0.01 + 0.0055 * a * math.cos(a), 0.541 + 0.0055 * a * math.sin(a)) for a in np.linspace(0.3, 3.0 * PI + 0.3, 70)]
        em.pipe(mb, pts, 0.0034, bed, seg=8)
        em.surf(mb, lambda u, v, s=s: (s * (0.200 - 0.004 * v), 0.01 + 0.057 * v * math.cos(2 * PI * u * -s), 0.541 + 0.054 * v * math.sin(2 * PI * u * -s)), 48, 3, bed)
        ribbon(mb, [(s * 0.10, 0.01 + 0.0615 * math.cos(a), 0.541 + 0.0585 * math.sin(a)) for a in np.linspace(-PI, PI, 50)], (1, 0, 0), 0.022, 0.0018, "cable")
    return mb


# ------------------------------------------------------------------------------------------------------------ luz y radio
def lantern(seed=0, mat="sign_red"):
    """Quinqué de huracán: tanque con tapón, quemador con perilla de mecha, bombilla de vidrio con jaula de alambre, tubos laterales de
    aire que suben al domo, chimenea y asa de alambre."""
    rr = rng(seed)
    mb = MB()
    L = ec.lathe
    L(mb, [(0.0, 0.004), (0.060, 0.004), (0.064, 0.0), (0.072, 0.002), (0.0745, 0.008), (0.0745, 0.036), (0.070, 0.045), (0.050, 0.052), (0.030, 0.055), (0.0, 0.0555)], mat, seg=56)
    L(mb, [(0.0755, 0.018), (0.0765, 0.020), (0.0765, 0.024), (0.0755, 0.026)], mat, seg=56)
    L(mb, [(0.0, 0.066), (0.011, 0.066), (0.0125, 0.064), (0.0125, 0.052), (0.0, 0.050)], "brass", _T(0.044, 0.030, -0.001), seg=28)
    L(mb, [(0.0, 0.054), (0.026, 0.054), (0.027, 0.064), (0.032, 0.066), (0.040, 0.070), (0.041, 0.073), (0.036, 0.0745), (0.021, 0.078), (0.013, 0.092), (0.0085, 0.0935), (0.0, 0.0935)], "brass", seg=48)
    em.pipe(mb, [(0.020, -0.010, 0.060), (0.066, -0.028, 0.060)], 0.0016, "steel", seg=12)
    L(mb, [(0.0, 0.0), (0.0095, 0.0), (0.0105, 0.0015), (0.0095, 0.003), (0.0, 0.003)], "brass", _T(0.066, -0.028, 0.060) @ _Rz(-21) @ _Ry(90), seg=26)
    P = [(0.0365, 0.0745), (0.0415, 0.080), (0.0500, 0.098), (0.0525, 0.115), (0.0505, 0.134), (0.0430, 0.155), (0.0385, 0.170), (0.0380, 0.176)]
    L(mb, P, "glass", seg=56)
    L(mb, [(0.0060, 0.0936), (0.0062, 0.101), (0.0, 0.1015)], "linen", seg=16)
    L(mb, [(0.0365, 0.1755), (0.0430, 0.1755), (0.0445, 0.180), (0.0440, 0.186), (0.0300, 0.198), (0.0245, 0.206), (0.0245, 0.222), (0.0420, 0.2235), (0.0430, 0.226), (0.0390, 0.230), (0.0180, 0.240), (0.0, 0.2425)], mat, seg=56)
    for k in range(12):
        a = 2 * PI * k / 12
        disc(mb, (0.0246 * math.cos(a), 0.0246 * math.sin(a), 0.214), (math.cos(a), math.sin(a), 0), 0.0035, 0.0005, "rubber", seg=14, ch=0.0001)
    for s in (-1, 1):                                         # tubos de aire
        em.pipe(mb, [(s * 0.052, 0, 0.044), (s * 0.082, 0, 0.058), (s * 0.082, 0, 0.196), (s * 0.055, 0, 0.214), (s * 0.026, 0, 0.214)], 0.0082, mat, bend=0.020, seg=22)
        L(mb, [(0.0, 0.0), (0.0050, 0.0), (0.0055, 0.002), (0.0040, 0.004), (0.0, 0.0045)], "steel", _T(s * 0.0900, 0, 0.170) @ _Ry(90 * s), seg=16)
    for z in (0.100, 0.136):                                  # jaula
        t = MB()
        with t.soft():
            t.tube([(0.0565 * math.cos(a), 0.0565 * math.sin(a), z) for a in np.linspace(0, 2 * PI, 49)], 0.0011, seg=10, mat="steel", caps=False)
        mb.join(t)
        t.bm.free()
    for k in range(4):
        a = PI / 4 + PI / 2 * k
        em.pipe(mb, [(0.040 * math.cos(a), 0.040 * math.sin(a), 0.072), (0.0576 * math.cos(a), 0.0576 * math.sin(a), 0.094), (0.0576 * math.cos(a), 0.0576 * math.sin(a), 0.142), (0.0425 * math.cos(a), 0.0425 * math.sin(a), 0.180)], 0.0011, "steel", bend=0.012, seg=10)
    tilt = math.radians(rr.choice([4.0, 62.0, 78.0]))         # asa caída a un lado o de pie
    em.pipe(mb, [Vector((s, math.sin(tilt) * h, 0.170 + math.cos(tilt) * h)) for (s, h) in ((-0.0935, 0.0), (-0.096, 0.055), (-0.055, 0.125), (0.055, 0.125), (0.096, 0.055), (0.0935, 0.0))], 0.0016, "steel", bend=0.045, seg=12)
    return mb


def desk_lamp(seed=0, mat="metal_paint"):
    """Lámpara de brazo articulado: base pesada, dos brazos dobles con resortes, rótulas con mariposa, campana y foco."""
    mb = MB()
    L = ec.lathe
    L(mb, [(0.0, 0.0), (0.085, 0.0), (0.088, 0.003), (0.088, 0.016), (0.083, 0.021), (0.020, 0.027), (0.012, 0.032), (0.012, 0.060), (0.0, 0.060)], mat, seg=56)
    A, B, C = Vector((0, 0, 0.075)), Vector((0.10, 0, 0.42)), Vector((-0.24, 0, 0.60))
    for (p, q) in ((A, B), (B, C)):
        for y in (-0.011, 0.011):
            em.pipe(mb, [p + Vector((0, y, 0)), q + Vector((0, y, 0))], 0.0045, mat, seg=16)
        d = (q - p).normalized()
        n = Vector((-d.z, 0, d.x))
        for y in (-0.019, 0.019):                             # resorte
            a, b = p + d * 0.03 + n * 0.012, p + d * 0.15 + n * 0.010
            ax = (b - a).normalized()
            e1 = Vector((0, 1, 0))
            e2 = ax.cross(e1)
            em.pipe(mb, [a + (b - a) * (k / 104) + Vector((0, y, 0)) + (e1 * math.cos(2 * PI * k / 8) + e2 * math.sin(2 * PI * k / 8)) * 0.0048 for k in range(105)], 0.0008, "steel", seg=6)
    for p in (A, B, C):
        disc(mb, p + Vector((0, -0.021, 0)), (0, 1, 0), 0.014, 0.042, "gunmetal", seg=28, ch=0.002)
        hexbolt(mb, p + Vector((0, -0.021, 0)), (0, -1, 0), 0.008, "steel")
    S = _T(*C) @ _Ry(-150)                                    # campana hacia la mesa
    L(mb, [(0.016, -0.015), (0.020, 0.0), (0.024, 0.040), (0.030, 0.052), (0.062, 0.105), (0.078, 0.150), (0.080, 0.150), (0.0785, 0.147), (0.0630, 0.1035), (0.0310, 0.051), (0.0, 0.050)], mat, S, seg=56)
    L(mb, [(0.013, 0.052), (0.013, 0.075), (0.022, 0.095), (0.030, 0.118), (0.026, 0.138), (0.0, 0.148)], "glass", S, seg=36)
    L(mb, [(0.0, -0.022), (0.013, -0.022), (0.0165, -0.0149), (0.0, -0.0149)], "rubber", S, seg=28)
    em.pipe(mb, [C + Vector((0.01, 0.018, 0.02)), B + Vector((0.0, 0.026, 0.02)), A + Vector((0.01, 0.026, 0.05)), Vector((0.07, 0.07, 0.004)), Vector((0.16, 0.12, 0.004)), Vector((0.22, 0.20, 0.004))], 0.0030, "cable", bend=0.03, seg=12)
    return mb


def handheld(mb, M, seed=0):
    """Radio de mano: caja con rejilla de bocina, perillas, antena de goma, botón lateral, pantalla y clip."""
    rr = rng(seed)
    bx(mb, (-0.028, -0.017, 0.0), (0.028, 0.017, 0.112), "rubber", r=0.004, seg=3, m=M)
    bx(mb, (-0.0255, 0.0171, 0.004), (0.0255, 0.0235, 0.080), "gunmetal", r=0.002, seg=2, m=M)
    for i in range(6):
        for j in range(5):
            disc(mb, M @ Vector((-0.0165 + 0.0066 * i, -0.0170, 0.030 + 0.0062 * j)), M.to_3x3() @ Vector((0, -1, 0)), 0.0017, 0.0004, "gunmetal", seg=10, ch=0.0001)
    bx(mb, (-0.018, -0.0181, 0.074), (0.018, -0.0168, 0.095), "amber" if rr.random() < 0.5 else "glass", r=0.0006, seg=1, m=M)
    ec.lathe(mb, [(0.0065, 0.111), (0.0065, 0.122), (0.0048, 0.126), (0.0042, 0.255), (0.0030, 0.262), (0.0, 0.263)], "rubber", M @ _T(-0.016, 0.004, 0), seg=20)
    for x in (0.004, 0.0195):
        ec.lathe(mb, [(0.0055, 0.111), (0.0055, 0.121), (0.0045, 0.1225), (0.0, 0.1225)], "gunmetal", M @ _T(x, 0.004, 0), seg=18)
    bx(mb, (-0.0305, -0.007, 0.052), (-0.0278, 0.007, 0.088), "cable", r=0.001, seg=2, m=M)
    bx(mb, (-0.008, 0.0236, 0.030), (0.008, 0.0270, 0.078), "steel", r=0.001, seg=2, m=M)


def radio_set(seed=0, n=3):
    """Radios de mano parados en su cargador."""
    rr = rng(seed)
    mb = MB()
    bx(mb, (-0.045 * n, -0.050, 0.0), (0.045 * n, 0.050, 0.034), "rubber", r=0.006, seg=3)
    for k in range(n):
        x = -0.045 * n + 0.045 + 0.09 * k
        if k == 1 and rr.random() < 0.5:
            bx(mb, (x - 0.030, -0.022, 0.0341), (x + 0.030, 0.026, 0.0345), "gunmetal", r=0.0001, seg=1)
            continue
        handheld(mb, _T(x, 0.0, 0.026) @ _Rx(-5), seed + k)
        disc(mb, (x, -0.0502, 0.018), (0, -1, 0), 0.0024, 0.0012, "sign_green" if k % 2 else "sign_red", seg=14, ch=0.0004)
    em.pipe(mb, [(0.045 * n - 0.01, 0.045, 0.012), (0.045 * n + 0.05, 0.075, 0.004), (0.045 * n + 0.12, 0.05, 0.004), (0.045 * n + 0.17, 0.12, 0.004)], 0.0026, "cable", bend=0.03, seg=12)
    return mb


# ------------------------------------------------------------------------------------------------------------ guardado
def tote(seed=0, w=0.60, d=0.40, h=0.36, mat="locker_grey"):
    """Caja de plástico con tapa: paredes en talud con costillas, labio, asas moldeadas y broches."""
    mb = MB()
    n = 64

    def ring(x, y, z, r, k):
        c = [(x / 2 - r, y / 2 - r), (-x / 2 + r, y / 2 - r), (-x / 2 + r, -y / 2 + r), (x / 2 - r, -y / 2 + r)]
        q = n // 4
        i, j = divmod(k, q)
        a = PI / 2 * i + PI / 2 * j / (q - 1)
        return c[i][0] + r * math.cos(a), c[i][1] + r * math.sin(a), z
    prof = [(0.90, 0.88, 0.0), (0.925, 0.915, 0.004), (0.93, 0.92, 0.012), (0.985, 0.98, h * 0.86), (1.0, 1.0, h * 0.87), (1.0, 1.0, h - 0.012)]
    def tight(P):
        """Aristas vivas con sombreado continuo: dos anillos de soporte a 1,2 mm de cada quiebre."""
        Q = [Vector((a * w / 2, b * d / 2, z)) for (a, b, z) in P]
        out = [Q[0]]
        for i in range(1, len(Q) - 1):
            for o_ in (Q[i - 1], Q[i + 1]):
                e = o_ - Q[i]
                out.append(Q[i] + e * min(0.35, 0.0012 / max(e.length, 1e-6)))
        out.append(Q[-1])
        return [(q.x * 2 / w, q.y * 2 / d, q.z) for q in out]
    t = MB()
    prof = tight(prof)
    R = [[t.bm.verts.new(ring(w * a, d * b, z, 0.045, k)) for k in range(n)] for (a, b, z) in prof]
    with t.soft():
        for A, B in zip(R[:-1], R[1:]):
            for k in range(n):
                t.face([A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]], mat)
        t.face(R[0][::-1], mat)
        t.face(R[-1], mat)
    lid = [(1.02, 1.03, h - 0.0145), (1.035, 1.05, h - 0.012), (1.035, 1.05, h + 0.004), (1.02, 1.03, h + 0.009), (0.93, 0.90, h + 0.009), (0.92, 0.885, h + 0.004), (0.60, 0.50, h + 0.004)]
    lid = tight(lid)
    R = [[t.bm.verts.new(ring(w * a, d * b, z, 0.045, k)) for k in range(n)] for (a, b, z) in lid]
    with t.soft():
        for A, B in zip(R[:-1], R[1:]):
            for k in range(n):
                t.face([A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]], "plastic_blue" if seed % 2 else mat)
        t.face(R[0][::-1], mat)
        t.face(R[-1], "plastic_blue" if seed % 2 else mat)
    mb.join(t)
    t.bm.free()
    for k in range(7):
        x = -w * 0.36 + w * 0.12 * k
        for s in (-1, 1):
            q = MB()
            es_n = Vector((0, s, 0))
            bx(q, (x - 0.004, -0.002, 0.03), (x + 0.004, 0.003, h * 0.80), mat, r=0.0015, seg=2)
            mb.join(q, _T(0, s * d * 0.4605, 0) @ _Rx(-4.0 * s) @ (_Rz(180) if s < 0 else Matrix.Identity(4)))
            q.bm.free()
            del es_n
    for s in (-1, 1):
        bx(mb, (s * w * 0.5 - 0.004, -0.060, h * 0.66), (s * w * 0.5 + 0.024 if s > 0 else s * w * 0.5 + 0.004, 0.060, h * 0.70) if s > 0 else (s * w * 0.5 + 0.004, 0.060, h * 0.70), mat, r=0.003, seg=2)
        x = s * w * 0.5175
        bx(mb, (min(x, x + s * 0.007), -0.045, h - 0.060), (max(x, x + s * 0.007), 0.045, h + 0.002), "cable", r=0.002, seg=2)
    return mb


def wall_shelf(w=1.2, seed=0, levels=2, items="mix", gap=0.42):
    """Repisa de tablón sobre escuadras de solera atornilladas, cargada. Muro en y = 0, z = 0 en la cara superior de la tabla baja."""
    from . import store as sr
    rr = rng(seed)
    mb = MB()
    for lv in range(levels):
        z = gap * lv
        ec.wood(mb, (-w / 2, -0.115, z - 0.0125), (w / 2, -0.115, z - 0.0125), 0.215, 0.025, "wood_grey" if rr.random() < 0.5 else "wood", seed=seed + lv)
        for x in (-w / 2 + 0.14, w / 2 - 0.14):               # escuadra en L con tornapunta
            bx(mb, (x - 0.014, -0.0040, z - 0.200), (x + 0.014, 0.0, z - 0.0255), "metal_rust", r=0.0008, seg=1)
            bx(mb, (x - 0.014, -0.200, z - 0.0295), (x + 0.014, -0.0002, z - 0.0255), "metal_rust", r=0.0008, seg=1)
            em.pipe(mb, [(x, -0.006, z - 0.175), (x, -0.165, z - 0.032)], 0.0045, "metal_rust", seg=14)
            for dz in (-0.185, -0.060):
                hexbolt(mb, (x, -0.0040, z + dz), (0, -1, 0), 0.0065, "steel")
        x = -w / 2 + 0.07
        while x < w / 2 - 0.08:
            q = rr.random()
            y = -0.115 + rr.uniform(-0.02, 0.02)
            if items == "radio" and q < 0.4:
                handheld(mb, _T(x, y, z + 0.0004) @ _Rz(rr.uniform(-25, 25)), int(rr.integers(99)))
                x += 0.095
            elif q < 0.45:
                mb.join(sr.can(R=0.0365, H=0.108, label=str(rr.choice(["sign_red", "sign_green", "sign_blue", "paint_yellow"])), seg=28), _T(x, y, z + 0.0004) @ _Rz(rr.uniform(0, 360)))
                if rr.random() < 0.4:
                    mb.join(sr.can(R=0.0365, H=0.108, label="sign_green", seg=28), _T(x + 0.004, y, z + 0.1086) @ _Rz(rr.uniform(0, 360)))
                x += 0.092
            elif q < 0.65:
                mb.join(sr.glass_jar(0.040, 0.13, str(rr.choice(["amber", "cardboard", "hay"])), "paper"), _T(x + 0.005, y, z + 0.0004))
                x += 0.100
            elif q < 0.80:
                x += 0.055
                mb.join(sr.carton(0.15, 0.13, 0.12, seed=int(rr.integers(99))), _T(x, y, z + 0.0004) @ _Rz(rr.uniform(-8, 8)))
                x += 0.125
            elif q < 0.90:
                x += 0.010
                ec.mug(mb, _T(x, y, z + 0.0004) @ _Rz(rr.uniform(0, 360)))
                x += 0.105
            else:
                x += 0.11
    return mb


def paper_scatter(w=2.0, d=1.2, n=16, seed=0):
    """Hojas, cuadernillos y sobres regados en el piso, unos encima de otros, con esquinas levantadas."""
    from .clinic_oficina import paper_sheet
    rr = rng(seed)
    mb = MB()
    P = []
    for k in range(n):
        x, y = float(np.clip(rr.normal(0, w * 0.26), -w / 2, w / 2)), float(np.clip(rr.normal(0, d * 0.26), -d / 2, d / 2))
        z = 0.0008 + max([q[2] + 0.0011 for q in P if math.hypot(q[0] - x, q[1] - y) < 0.36], default=0.0)
        P.append((x, y, z))
        s = rr.random()
        lift = float(rr.choice([0.0, 0.006, 0.018, 0.035]))
        curl = float(rr.choice([0.0, 0.004, 0.022])) if lift < 0.01 else 0.0
        a, b = (0.216, 0.279) if s < 0.8 else (0.148, 0.210)
        paper_sheet(mb, _T(x, y, z) @ _Rz(rr.uniform(0, 360)), a, b, 0.0004, curl, lift, 0.0025, int(rr.integers(1e4)), 9, 11, "paper" if s < 0.9 else "cardboard")
    return mb


def chair_pile(seed=0):
    """Sillas y mesabancos amontonados contra el muro para despejar el salón: dos columnas apiladas y otras aventadas encima."""
    mb = MB()
    C = [em.school_chair(k) for k in range(2)]
    D = em.school_desk(1)
    for (x, n) in ((-0.62, 4), (0.62, 3)):                    # columnas: cada silla encaja 8 cm arriba y 3 cm atrás
        for k in range(n):
            mb.join(C[k % 2], _T(x + 0.012 * (k % 2), -0.42 - 0.030 * k, 0.083 * k) @ _Rz(180 + 2.0 * (-1) ** k))
    mb.join(D, _T(0.0, -0.42, 0.0) @ _Rz(4))
    zt = max(v.co.z for v in D.bm.verts)
    zc = max(v.co.z for v in C[0].bm.verts)
    mb.join(D, _T(0.02, -0.42, zt * 2 + 0.001) @ _Rz(-5) @ _Rx(180))      # mesabanco patas arriba sobre el otro
    lo = [min(v.co.y for v in C[1].bm.verts), max(v.co.y for v in C[1].bm.verts)]
    mb.join(C[1], _T(-1.25, -0.55, -lo[0] * 0 + 0.215) @ _Rz(38) @ _Rx(-94))
    mb.join(C[0], _T(1.28, -0.62, 0.215) @ _Rz(-30) @ _Rx(-94))
    del zc
    for q in (*C, D):
        q.bm.free()
    return mb


def cable_run(pts, n=4, sag=0.10, seed=0, r=0.0055, hook=True, mat="cable"):
    """Haz de cables tendidos de armella en armella: cada cable con su propia flecha; cincho y armella en cada apoyo."""
    rr = rng(seed)
    mb = MB()
    P = [Vector(p) for p in pts]
    for k in range(n):
        path = []
        off = Vector((0.010 * math.cos(2.4 * k), 0.010 * math.cos(2.4 * k + 1.1), 0.011 * math.sin(2.4 * k)))
        for a, b in zip(P[:-1], P[1:]):
            s = sag * rr.uniform(0.35, 1.25) * (b - a).length / 3.2
            m = max(8, int((b - a).length / 0.16))
            path += [a.lerp(b, i / m) + off - Vector((0, 0, s * 4 * (i / m) * (1 - i / m))) for i in range(m)]
        path.append(P[-1] + off)
        em.pipe(mb, path, r * (1.0 if k % 3 else 0.72), mat if k % 4 != 2 else "rubber", seg=12)
    if hook:
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            q = d.cross(Vector((0, 0, 1))).normalized()
            t = MB()
            with t.soft():
                t.tube([p + q * (0.0215 * math.cos(a)) + Vector((0, 0, 0.0215 * math.sin(a))) for a in np.linspace(0, 2 * PI, 33)], 0.0026, seg=12, mat="galvanized", caps=False)
            mb.join(t)
            t.bm.free()
            em.pipe(mb, [p + Vector((0, 0, 0.0215)), p + Vector((0, 0, 0.060))], 0.0026, "galvanized", seg=12)
    return mb


def plates(seed=0, n=3):
    """Platos de peltre apilados con cuchara y tenedor."""
    rr = rng(seed)
    mb = MB()
    for k in range(n):
        ec.lathe(mb, [(0.0, 0.0), (0.070, 0.0), (0.080, 0.0035), (0.098, 0.0165), (0.115, 0.0195), (0.1165, 0.0207), (0.115, 0.0212), (0.097, 0.0185), (0.079, 0.0055), (0.069, 0.0016), (0.0, 0.0014)], "enamel" if k % 2 else "aluminium", _T(rr.uniform(-0.003, 0.003), rr.uniform(-0.003, 0.003), 0.0062 * k), seg=56)
    z = 0.0062 * (n - 1)
    a = rr.uniform(20, 70)
    M = _T(0, 0, z + 0.0142) @ _Rz(a) @ _T(-0.018, 0, 0) @ _Ry(5)
    em.surf(mb, lambda u, v: (-0.10 + 0.13 * u, (0.0045 - 0.0018 * math.sin(PI * u)) * (2 * v - 1), 0.002 * math.sin(PI * u)), 20, 6, "steel", M, thick=0.0014)
    em.surf(mb, lambda u, v: (0.030 + 0.045 * u, 0.0145 * math.sin(PI * min(1, 0.06 + 0.94 * u)) ** 0.6 * (2 * v - 1), -0.006 * math.sin(PI * u) * (1 - (2 * v - 1) ** 2)), 20, 12, "steel", M, thick=0.0012)
    return mb


def camp_stove(seed=0, pot=True):
    """Estufa de campaña de un quemador sobre su cartucho de gas, con parrilla de cuatro brazos y olla."""
    mb = MB()
    L = ec.lathe
    L(mb, [(0.0, 0.006), (0.040, 0.006), (0.047, 0.0), (0.054, 0.004), (0.0545, 0.050), (0.047, 0.072), (0.024, 0.082), (0.016, 0.084), (0.016, 0.094), (0.0, 0.094)], "sign_blue", seg=52)
    L(mb, [(0.0185, 0.090), (0.0185, 0.110), (0.009, 0.114), (0.009, 0.134), (0.030, 0.142), (0.033, 0.147), (0.031, 0.154), (0.0, 0.156)], "brass", seg=40)
    em.pipe(mb, [(0.016, 0, 0.101), (0.055, 0, 0.101)], 0.0022, "steel", seg=12)
    L(mb, [(0.0, 0.0), (0.0085, 0.0), (0.0090, 0.0045), (0.0, 0.0045)], "sign_red", _T(0.055, 0, 0.101) @ _Ry(90), seg=22)
    for k in range(4):
        a = PI / 2 * k + 0.5
        c, s = math.cos(a), math.sin(a)
        em.pipe(mb, [(0.009 * c, 0.009 * s, 0.122), (0.055 * c, 0.055 * s, 0.140), (0.075 * c, 0.075 * s, 0.166), (0.030 * c, 0.030 * s, 0.166)], 0.0024, "steel", bend=0.012, seg=12)
    if pot:
        ec._pot(mb, _T(0, 0, 0.1688), 0.092, 0.105, "aluminium", lid=seed % 2 == 0)
    return mb
