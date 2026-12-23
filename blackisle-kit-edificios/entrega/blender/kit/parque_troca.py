"""parque_troca.py — taller de la cancha de PAR_1: camioneta desvalijada sobre bloques, motor V8 en su grúa de tripié y gabinete rodante.

Medidas (fuentes en ESTADO.md, PAR_1): camioneta de caja corta de los setenta, 4,9 m de largo, 2,0 m de ancho y 1,75 m de alto con llantas;
batalla de 3,0 m; largueros de canal de 150 mm.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import clinic_equipo as ce
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts
from .escuela_campo import cinder_block, wood
from .escuela_mob import fillet, pipe, surf
from .parque import lathe, nz, perfil, rasga, solera, suaviza

PI = math.pi
V = Vector
PT, OX, IN = "paint_mint", "metal_rust", "metal_rust"

# sección del costado: medio ancho según la altura (z sobre el piso con llantas puestas)
_SZ = np.array([0.40, 0.46, 0.56, 0.70, 0.83, 0.90, 0.955, 1.00, 1.05, 1.085, 1.10])
_SX = np.array([0.905, 0.945, 0.972, 0.985, 0.990, 0.986, 0.968, 0.972, 0.964, 0.945, 0.925])


def lado(z, y=0.0):
    x = float(np.interp(z, _SZ, _SX))
    return x - 0.035 * max(0.0, (-1.65 - y) / 0.75) ** 2 - 0.012 * max(0.0, (y - 1.9) / 0.6) ** 2


def _ys(y0, y1, arch=None, step=0.045):
    S = list(np.linspace(y0, y1, max(2, int((y1 - y0) / step) + 1)))
    if arch:
        c, r = arch
        S = [y for y in S if abs(y - c) > r + 0.012] + [c + r * math.cos(a) for a in np.linspace(0, PI, 40)]
        S += [c - r - 0.001, c + r + 0.001]
    return sorted(y for y in S if y0 - 1e-6 <= y <= y1 + 1e-6)


def costado(mb, s, y0, y1, z0, z1, arch=None, dents=(), mat=PT, nv=26, t=0.0016, corr=None):
    """Hoja del costado (s = -1 izquierda, 1 derecha) entre y0 y y1 con paso de rueda recortado, abolladuras y corrosión pasada al pie."""
    Y = _ys(y0, y1, arch)
    top = z1 if callable(z1) else (lambda y: z1)

    def zb(y):
        if arch and abs(y - arch[0]) < arch[1]:
            return max(z0, 0.40 + math.sqrt(max(0.0, arch[1] ** 2 - (y - arch[0]) ** 2)))
        return z0
    q = MB()
    A, B = [], []
    Vv = np.linspace(0, 1, nv)
    for y in Y:
        a, b = [], []
        for v in Vv:
            z = zb(y) + (top(y) - zb(y)) * v
            x = lado(z, y)
            for (cy, cz, r, d) in dents:
                x -= d * math.exp(-((y - cy) ** 2 + (z - cz) ** 2) / r ** 2)
            x += 0.0012 * nz(y * 3, z * 3, s)
            a.append(q.bm.verts.new((s * x, y, z)))
            b.append(q.bm.verts.new((s * (x - t), y, z)))
        A.append(a)
        B.append(b)
    gone = lambda y, z: corr is not None and z < z0 + 0.17 and nz(y * 5.0 + corr, z * 7, corr) > 0.25 + (z - z0) * 5  # noqa: E731
    n = len(Y)
    keep = [[not gone((Y[i] + Y[i + 1]) / 2, (A[i][j].co.z + A[i][j + 1].co.z) / 2) for j in range(nv - 1)] for i in range(n - 1)]
    k = lambda i, j: 0 <= i < n - 1 and 0 <= j < nv - 1 and keep[i][j]  # noqa: E731
    with q.soft():
        for i in range(n - 1):
            for j in range(nv - 1):
                if not keep[i][j]:
                    continue
                q.face([A[i][j], A[i + 1][j], A[i + 1][j + 1], A[i][j + 1]], mat)
                q.face([B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]], OX)
    for i in range(n - 1):
        for j in range(nv - 1):
            if not keep[i][j]:
                continue
            for (ii, jj, p, r) in ((i - 1, j, (i, j + 1), (i, j)), (i + 1, j, (i + 1, j), (i + 1, j + 1)), (i, j - 1, (i, j), (i + 1, j)), (i, j + 1, (i + 1, j + 1), (i, j + 1))):
                if not k(ii, jj):
                    q.face([A[p[0]][p[1]], A[r[0]][r[1]], B[r[0]][r[1]], B[p[0]][p[1]]], OX)
    for v in [v for v in q.bm.verts if not v.link_faces]:
        q.bm.verts.remove(v)
    mb.join(q)
    q.bm.free()
    if arch:                                                 # ceja rolada del paso de rueda
        c, r = arch
        P = [V((s * (lado(0.40 + (r + 0.004) * math.sin(a), c + r * math.cos(a)) + 0.004), c + (r + 0.004) * math.cos(a), 0.40 + (r + 0.004) * math.sin(a))) for a in np.linspace(0.02, PI - 0.02, 48)]
        w = MB()
        w.tube(P, 0.0075, seg=14, mat=mat)
        mb.join(w)
        w.bm.free()


def hoja(mb, fn, nu, nv, mat=PT, t=0.0016, back=OX, skip=None):
    rasga(mb, fn, nu, nv, mat, None, thick=t, back=back, skip=skip)


def _tapa_x(mb, s, x0, x1, P, mat):
    """Prisma de contorno P (y, z) entre x0 y x1."""
    loft(mb, [[(s * x, y, z) for (y, z) in P] for x in (x0, x1)], mat)


def camioneta(seed=0):
    """Camioneta desvalijada: sin llantas, cofre, motor, parrilla ni puerta izquierda; montada en bloques. Frente a -Y; centrada en el origen."""
    mb = MB()
    rr = rng(seed)
    dz = -0.115                                              # baja respecto de la altura con llantas
    b = MB()
    AF, AR = (-1.50, 0.435), (1.50, 0.425)
    # ---- bastidor
    for s in (-1, 1):
        P = suaviza([(-2.28, 0.47), (-1.9, 0.47), (-1.2, 0.475), (-0.6, 0.42), (0.7, 0.42), (1.05, 0.47), (1.35, 0.60), (1.75, 0.60), (2.05, 0.52), (2.40, 0.52)], 5, 170)
        R = []
        for i, (y, z) in enumerate(P):
            x = 0.40 if y < -0.9 else 0.46
            x = 0.40 + 0.06 * max(0, min(1, (y + 1.1) / 0.6))
            R.append([(s * (x + a), y, z + c) for (a, c) in ((0.03, -0.075), (0.03, 0.075), (-0.035, 0.075), (-0.035, 0.069), (0.024, 0.069), (0.024, -0.069), (-0.035, -0.069), (-0.035, -0.075))])
        loft(b, R, OX)
        for y in np.linspace(-2.1, 2.2, 13):                 # remaches del larguero
            z = float(np.interp(y, [p[0] for p in P], [p[1] for p in P]))
            x = 0.43 + 0.06 * max(0, min(1, (y + 1.1) / 0.6))
            disc(b, (s * x, y, z + 0.03), (s, 0, 0), 0.009, 0.006, OX, 18, 0.002)
    for (y, z, w) in ((-2.20, 0.46, 0.40), (-1.30, 0.40, 0.41), (0.05, 0.40, 0.46), (1.02, 0.45, 0.46), (2.02, 0.52, 0.46), (2.36, 0.52, 0.46)):
        loft(b, [[(x, y + a, z + c) for (a, c) in ((-0.035, -0.04), (0.035, -0.04), (0.035, -0.034), (-0.029, -0.034), (-0.029, 0.034), (0.035, 0.034), (0.035, 0.04), (-0.035, 0.04))] for x in (-w, w)], OX)
    # ---- eje trasero con muelles y tambores
    lathe(b, [(0.0, -0.70), (0.040, -0.70), (0.040, -0.20), (0.055, -0.15), (0.055, 0.15), (0.040, 0.20), (0.040, 0.70), (0.0, 0.70)], OX, _T(0, 1.50, 0.40) @ _Ry(90), 32)
    lathe(b, [(0.0, -0.115), (0.07, -0.11), (0.125, -0.085), (0.150, -0.035), (0.155, 0.0), (0.155, 0.02), (0.145, 0.035), (0.10, 0.10), (0.0, 0.125)], OX, _T(0, 1.50, 0.40) @ _Rx(-90), 40)
    for k in range(10):
        a = 2 * PI * k / 10
        hexbolt(b, (0.135 * math.cos(a), 1.50 + 0.062, 0.40 + 0.135 * math.sin(a)), (0, 1, 0), 0.008)
    for (yc, w) in ((1.50, 0.70), (-1.50, 0.70)):
        for s in (-1, 1):
            M = _T(s * w, yc, 0.40) @ _Ry(90 * s)
            lathe(b, [(0.0, -0.02), (0.150, -0.02), (0.158, -0.012), (0.158, 0.0), (0.150, 0.004), (0.150, 0.055), (0.144, 0.064), (0.10, 0.070), (0.085, 0.082), (0.045, 0.086), (0.040, 0.12), (0.034, 0.128), (0.0, 0.130)], OX, M, 56)
            for k in range(5):
                a = 2 * PI * k / 5 + 0.3 * s
                p = M @ V((0.0635 * math.cos(a), 0.0635 * math.sin(a), 0.08))
                pipe(b, [p, p + V((s * 0.038, 0, 0))], 0.0065, "steel", 0.0, 14)
    for s in (-1, 1):
        for k in range(5):                                   # hojas de muelle
            L = 0.64 - 0.105 * k
            P = [V((s * 0.52, 1.50 + y, 0.47 - 0.0085 * k + 0.10 * (y / 0.64) ** 2)) for y in np.linspace(-L, L, 15)]
            solera(b, P, 0.060, 0.0075, OX, normal=(1, 0, 0))
        for y in (-0.05, 0.05):
            t = MB()
            t.tube(fillet([V((s * 0.475, 1.50 + y, 0.40)), V((s * 0.475, 1.50 + y, 0.500)), V((s * 0.565, 1.50 + y, 0.500)), V((s * 0.565, 1.50 + y, 0.40))], 0.03, 5), 0.0065, seg=14, mat="steel")
            b.join(t)
            t.bm.free()
        pipe(b, [(s * 0.38, 1.36, 0.43), (s * 0.34, 1.20, 0.80)], 0.026, "metal_paint", 0.0, 24)     # amortiguador
        pipe(b, [(s * 0.385, 1.375, 0.40), (s * 0.38, 1.36, 0.45)], 0.011, "steel", 0.0, 16)
        # suspensión delantera: horquillas y resorte
        for (z, q) in ((0.33, 0.16), (0.56, 0.10)):
            for y in (-q, q):
                pipe(b, [(s * 0.40, -1.50 + y, z + 0.01), (s * 0.56, -1.50 + y * 0.5, z), (s * 0.645, -1.50, z)], 0.017, OX, 0.05, 18)
        t = MB()
        t.tube([(s * 0.50 + 0.055 * math.cos(a), -1.50 + 0.055 * math.sin(a), 0.345 + 0.27 * a / (12 * PI)) for a in np.linspace(0, 12 * PI, 220)], 0.0075, seg=12, mat=OX)
        b.join(t)
        t.bm.free()
        loft(b, [[(s * (0.645 + x), -1.50 + y, z) for (x, y) in rr_pts(0.05, 0.05, 0.012, 3)] for z in (0.315, 0.575)], OX)
    pipe(b, [(0, 1.38, 0.41), (0, 0.40, 0.42)], 0.040, OX, 0.0, 28)                 # flecha cardán, zafada
    pipe(b, [(0, 0.40, 0.42), (0, 0.33, 0.42)], 0.028, "steel", 0.0, 24)
    # ---- caja
    bz, bx0, y0, y1 = 0.70, 0.80, 0.76, 2.46
    n = 9
    for k in range(n):                                       # piso de costillas
        xa, xb = -bx0 + 2 * bx0 * k / n, -bx0 + 2 * bx0 * (k + 1) / n
        w = xb - xa
        prof = [(xa, 0.0), (xa + w * 0.12, 0.0), (xa + w * 0.20, 0.016), (xa + w * 0.80, 0.016), (xa + w * 0.88, 0.0), (xb, 0.0)]
        hoja(b, lambda u, v, prof=prof: (float(np.interp(u, np.linspace(0, 1, 6), [p[0] for p in prof])), y0 + (y1 - y0) * v, bz + float(np.interp(u, np.linspace(0, 1, 6), [p[1] for p in prof])) - 0.006 * nz(k + u, v * 3, 2)), 10, 18, OX,
             skip=(lambda u, v, k=k: math.hypot((k + u - 6.3) / 0.9, (v - 0.72) / 0.10) < 1 + 0.4 * nz(k * 2 + u * 2, v * 14, 3)))
    for y in (0.95, 1.95, 2.35):
        bx(b, (-0.80, y - 0.03, bz - 0.055), (0.80, y + 0.03, bz - 0.004), OX, r=0.006)
    for s in (-1, 1):
        costado(b, s, y0, y1, 0.47, 1.10, AR, dents=((2.15, 0.82, 0.16, 0.05 if s > 0 else 0.012), (1.0, 0.75, 0.12, 0.018)), corr=3.0 + s)
        # cara interior, riel superior y tolva
        hoja(b, lambda u, v: (s * (0.80 + 0.012 * math.sin(PI * v)), y0 + (y1 - y0) * u, bz + 0.375 * v), 20, 8, PT)
        for (ya, yb) in ((y0 + 0.02, y1 - 0.02),):
            loft(b, [[(s * (0.80 + 0.066 + x), y, 1.088 + z) for (x, z) in rr_pts(0.142, 0.030, 0.011, 4)] for y in (ya, (ya + yb) / 2, yb)], PT)
        for y in (0.98, 1.60, 2.22):                         # huecos para estacas
            bx(b, (s * 0.866 - 0.028, y - 0.035, 1.1032), (s * 0.866 + 0.028, y + 0.035, 1.1045), "cable", r=0.0005)
        R = []                                                # guardafango interior
        for a in np.linspace(0, PI, 25):
            q = 0.445
            R.append((1.50 + q * math.cos(a), max(bz, 0.40 + q * math.sin(a))))
        hoja(b, lambda u, v, R=R: (s * (0.58 + 0.40 * v), R[int(round(u * 24))][0], R[int(round(u * 24))][1] + 0.012 * (1 - (2 * v - 1) ** 2) * 0), 24, 5, OX)
        _tapa_x(b, s, 0.578, 0.5795, [(p[0], p[1]) for p in R] + [(1.50 - 0.445, bz - 0.01), (1.50 + 0.445, bz - 0.01)], OX)
        # poste trasero y calavera vacía
        loft(b, [[(s * (0.895 + x), y1 + 0.004 + y, z) for (x, y) in rr_pts(0.165, 0.045, 0.012, 3)] for z in (0.50, 1.10)], PT)
        solera(b, [V((s * 0.895 + 0.045 * math.cos(a), y1 + 0.028, 0.86 + 0.105 * math.sin(a))) for a in np.linspace(0, 2 * PI, 41)[:-1]], 0.014, 0.006, "aluminium", closed=True)
        disc(b, (s * 0.895, y1 + 0.024, 0.86), (0, 1, 0), 0.040, 0.003, "cable", 28)
        if s > 0:
            disc(b, (s * 0.895, y1 + 0.027, 0.86), (0, 1, 0), 0.038, 0.012, "sign_red", 28, 0.005)
    hoja(b, lambda u, v: (-0.80 + 1.6 * u, y0 + 0.006 * math.sin(u * PI * 8), bz + 0.40 * v), 64, 10, PT)
    loft(b, [[(x, y0 + y, 1.090 + z) for (y, z) in rr_pts(0.05, 0.032, 0.010, 3)] for x in (-0.80, 0.80)], PT)
    # tapa trasera, caída a 98° y colgada de un solo cable
    g = MB()
    hoja(g, lambda u, v: (-0.785 + 1.57 * u, 0.0 - (0.012 if 0.16 < v < 0.82 and 0.05 < u < 0.95 else 0.0), 0.40 * v), 40, 24, PT)
    for (z0, z1) in ((0.0, 0.05), (0.35, 0.40)):
        loft(g, [[(x, 0.016 + y, (z0 + z1) / 2 + z) for (y, z) in rr_pts(0.032, z1 - z0, 0.010, 3)] for x in (-0.785, 0.785)], PT)
    for x in (-0.765, 0.765):
        loft(g, [[(x + a, 0.016 + y, z) for (a, y) in rr_pts(0.04, 0.032, 0.010, 3)] for z in (0.03, 0.37)], PT)
    pipe(g, [(-0.12, 0.034, 0.33), (-0.12, 0.060, 0.33), (0.12, 0.060, 0.33), (0.12, 0.034, 0.33)], 0.007, "steel", 0.012, 14)
    b.join(g, _T(0, y1 + 0.030, bz + 0.0) @ _Rx(-98))
    g.bm.free()
    t = MB()
    t.tube(fillet([V((-0.80, y1 - 0.02, 1.02)), V((-0.80, y1 + 0.16, 0.90)), V((-0.775, y1 + 0.33, 0.69))], 0.12, 6), 0.004, seg=12, mat="steel")
    t.tube(fillet([V((0.80, y1 - 0.02, 1.02)), V((0.815, y1 + 0.035, 0.94)), V((0.82, y1 + 0.050, 0.62))], 0.05, 6), 0.004, seg=12, mat="steel")
    b.join(t)
    t.bm.free()
    # ---- cabina
    yf, yb = -0.80, 0.70
    costado(b, -1, 0.44, yb, 0.47, 1.10, dents=((0.6, 0.7, 0.1, 0.02),), corr=1.0, nv=20)
    costado(b, 1, 0.44, yb, 0.47, 1.10, corr=2.0, nv=20)
    XB = lambda z: 0.925 - (z - 1.10) * 0.335  # noqa: E731    costado de la cabina arriba de la cintura
    YB = lambda z: yb - (z - 1.10) * 0.11  # noqa: E731
    YA = lambda z: yf + (z - 1.08) * 0.66  # noqa: E731
    zr = 1.655
    for s in (-1, 1):
        # estribo, poste trasero (cierra con el tablero), poste de parabrisas y marco de puerta
        loft(b, [[(s * (0.875 + x), y, 0.455 + z) for (x, z) in rr_pts(0.13, 0.085, 0.02, 4)] for y in (-0.80, -0.2, 0.44)], PT)
        R = []
        for z in np.linspace(1.095, zr, 9):
            x = XB(z)
            w = 0.215 - 0.05 * (z - 1.1) / 0.55
            R.append([(s * x, YB(z) - w), (s * x, YB(z) - 0.05), (s * (x - 0.014), YB(z) - 0.012), (s * (x - 0.055), YB(z)), (s * (x - 0.15), YB(z)), (s * (x - 0.15), YB(z) - 0.022), (s * (x - 0.066), YB(z) - 0.03), (s * (x - 0.032), YB(z) - 0.06), (s * (x - 0.03), YB(z) - w)])
            R[-1] = [(p[0], p[1], z) for p in R[-1]]
        loft(b, R, PT)
        R = []
        for z in np.linspace(1.075, zr, 9):
            x = XB(z) - 0.004
            R.append([(s * x, YA(z) + 0.062, z), (s * (x - 0.010), YA(z) + 0.012, z), (s * (x - 0.032), YA(z), z), (s * (x - 0.070), YA(z) - 0.002, z), (s * (x - 0.072), YA(z) + 0.012, z), (s * (x - 0.050), YA(z) + 0.062, z)])
        loft(b, R, PT)
        loft(b, [[(s * (lado(z) - 0.02 + x), yf + 0.022 + y, z) for (x, y) in rr_pts(0.05, 0.055, 0.012, 3)] for z in (0.47, 0.80, 1.09)], PT)                # poste de bisagras
        loft(b, [[(s * (lado(z) - 0.055 + x), 0.435 + y, z) for (x, y) in rr_pts(0.075, 0.030, 0.010, 3)] for z in (0.47, 0.80, 1.09)], PT)                  # cerradura
        for z in (0.62, 0.95):
            bx(b, (s * 0.93 - 0.02, yf - 0.012, z - 0.035), (s * 0.93 + 0.02, yf + 0.02, z + 0.035), OX, r=0.004)
        # canaleta
        P = [V((s * (XB(zr) + 0.012), YA(zr) + 0.03, zr - 0.012)), V((s * (XB(zr) + 0.016), 0.1, zr + 0.004)), V((s * (XB(zr) + 0.012), YB(zr) - 0.05, zr - 0.006))]
        solera(b, fillet(P, 0.2, 5), 0.016, 0.018, PT, normal=(0, 0, 1))
    ya, yc = YA(zr) - 0.01, YB(zr)
    xr = XB(zr)

    def techo(u, v):
        x = (2 * u - 1)
        y = ya + (yc - ya) * v
        e = max(abs(x), abs(2 * v - 1))
        z = zr + 0.052 * (1 - abs(x) ** 3.2) * (1 - abs(2 * v - 1) ** 4.5 * 0.85) + 0.006
        z -= 0.045 * math.exp(-((x - 0.25) ** 2 / 0.06 + (v - 0.45) ** 2 / 0.05))      # hundido: le pisaron el techo
        return (x * (xr + 0.004), y - 0.03 * (1 - abs(x) ** 2) * (1 - v) * (v < 0.5), z)
    hoja(b, techo, 40, 30, PT)
    for (y, z) in ((YA(zr) + 0.012, zr - 0.006), (YB(zr) - 0.022, zr - 0.006)):        # cabeceros
        loft(b, [[(x, y + a, z + c) for (a, c) in rr_pts(0.055, 0.040, 0.012, 3)] for x in (-xr + 0.02, xr - 0.02)], PT)
    # respaldo de la cabina: lámina con ventana
    q = [(-0.70, 0.47), (0.70, 0.47)]
    hoja(b, lambda u, v: (-0.90 + 1.8 * u, yb - 0.004 - 0.008 * (0.06 < u < 0.94 and int(u * 14) % 2 == 0 and 0.12 < v < 0.8), 0.47 + 0.66 * v), 70, 16, PT)
    P = [V((x, YB(z) - 0.012, z)) for (x, z) in [(p[0], 1.365 + p[1]) for p in rr_pts(1.26, 0.40, 0.075, 8)]]
    t = MB()
    t.tube(P + [P[0]], 0.013, seg=14, mat="rubber", caps=False)
    b.join(t)
    t.bm.free()
    rs = [(p[0], 1.365 + p[1]) for p in rr_pts(1.26, 0.40, 0.075, 8)]
    rs2 = [(max(-0.80, min(0.80, p[0] * 1.45)), max(1.125, min(zr - 0.01, 1.365 + p[1] * 1.6))) for p in rr_pts(1.26, 0.40, 0.075, 8)]
    q = MB()                                                 # marco de la ventana trasera
    for dy, fl in ((0.0, 1), (-0.0016, -1)):
        A, B_ = [q.bm.verts.new((x, YB(z) - 0.010 + dy, z)) for (x, z) in rs], [q.bm.verts.new((x, YB(z) - 0.010 + dy, z)) for (x, z) in rs2]
        for i in range(len(A)):
            j = (i + 1) % len(A)
            q.face([A[i], A[j], B_[j], B_[i]][::fl], PT if fl > 0 else OX)
    b.join(q)
    q.bm.free()
    # piso, túnel, pared de fuego y torpedo
    hoja(b, lambda u, v: (-0.86 + 1.72 * u, yf - 0.02 + (yb - yf) * v, 0.485 + 0.13 * math.exp(-((u - 0.5) / 0.115) ** 4) * (1 - 0.6 * v) + 0.006 * (int(u * 26) % 2) * (0.15 < v < 0.9)), 78, 20, OX,
         skip=lambda u, v: math.hypot((u - 0.17) / 0.07, (v - 0.30) / 0.10) < 1 + 0.4 * nz(u * 30, v * 14, 1))
    hoja(b, lambda u, v: (-0.86 + 1.72 * u, yf - 0.03 - 0.10 * v ** 2 + 0.006 * (abs(u - 0.5) > 0.2 and int(v * 9) % 2 == 0), 0.485 + 0.575 * v), 44, 18, PT,
         skip=lambda u, v: math.hypot((u - 0.70) / 0.045, (v - 0.62) / 0.11) < 1 or math.hypot((u - 0.30) / 0.03, (v - 0.55) / 0.08) < 1 or math.hypot((u - 0.5) / 0.10, (v - 0.05) / 0.20) < 1)
    hoja(b, lambda u, v: (-0.93 + 1.86 * u, yf - 0.215 + 0.215 * v, 1.062 + 0.018 * v + 0.012 * (1 - (2 * u - 1) ** 2)), 60, 8, PT, skip=lambda u, v: 0.3 < v < 0.72 and 0.10 < u < 0.90 and int(u * 60) % 2 == 0)
    # tablero de instrumentos
    pr = suaviza([(yf + 0.10, 1.085), (yf + 0.17, 1.075), (yf + 0.215, 1.045), (yf + 0.225, 0.98), (yf + 0.205, 0.90), (yf + 0.150, 0.865), (yf + 0.10, 0.862)], 4, 100)
    hoja(b, lambda u, v: (-0.885 + 1.77 * u, *[float(np.interp(v, np.linspace(0, 1, len(pr)), [p[k] for p in pr])) for k in (0, 1)]), 60, 24, PT,
         skip=lambda u, v: (0.18 < u < 0.42 and 0.38 < v < 0.62) or (0.52 < u < 0.61 and 0.42 < v < 0.60) or (0.70 < u < 0.92 and 0.36 < v < 0.70))
    for (x, w) in ((-0.50, 0.050), (-0.38, 0.062), (-0.25, 0.050)):                    # huecos de relojes: queda uno
        lathe(b, [(w, 0.0), (w + 0.006, 0.0), (w + 0.006, 0.05), (w, 0.05), (w, 0.0)], OX, _T(x, yf + 0.222, 0.972) @ _Rx(90), 36)
    disc(b, (-0.38, yf + 0.185, 0.972), (0, 1, 0), 0.058, 0.012, "cable", 36, 0.002)
    t = MB()
    for k in range(9):                                       # cables arrancados
        x = rr.uniform(-0.5, 0.05)
        P = [V((x, yf + 0.13, 0.93)), V((x + rr.uniform(-0.05, 0.05), yf + 0.20 + rr.uniform(0, 0.05), 0.86)), V((x + rr.uniform(-0.1, 0.1), yf + 0.19 + rr.uniform(0, 0.10), 0.72 - rr.uniform(0, 0.12)))]
        t.tube(fillet(P, 0.05, 5), 0.0018, seg=12, mat=("cable", "sign_red", "sign_blue", "paint_yellow")[k % 4])
    b.join(t)
    t.bm.free()
    pipe(b, [(-0.40, yf + 0.02, 0.84), (-0.40, yf + 0.44, 1.075)], 0.021, "metal_paint", 0.0, 24)
    M = frame((-0.40, yf + 0.47, 1.092), (1, 0, 0), V((0, -0.50, 0.866)), V((0, 0.866, 0.50)))
    t = MB()
    t.tube([M @ V((0.200 * math.cos(a), 0.200 * math.sin(a), 0.03)) for a in np.linspace(0, 2 * PI, 61)], 0.0115, seg=16, mat="polymer", caps=False)
    b.join(t)
    t.bm.free()
    for a in (200, 340, 90):
        a = math.radians(a)
        pipe(b, [M @ V((0.03 * math.cos(a), 0.03 * math.sin(a), 0.0)), M @ V((0.192 * math.cos(a), 0.192 * math.sin(a), 0.028))], 0.0085, "steel", 0.0, 16)
    lathe(b, [(0.0, -0.03), (0.030, -0.03), (0.034, 0.0), (0.030, 0.014), (0.0, 0.020)], "polymer", M, 32)
    # asiento corrido: armazón con resortes y lo que queda de la tapicería
    for (y, z) in ((-0.14, 0.60), (0.36, 0.60), (0.40, 1.08)):
        pipe(b, [(-0.72, y, z), (0.72, y, z)], 0.0125, OX, 0.0, 18)
    for x in (-0.72, 0.0, 0.72):
        pipe(b, [(x, -0.14, 0.60), (x, 0.36, 0.60), (x, 0.42, 1.08)], 0.0125, OX, 0.05, 18)
        for y in (-0.10, 0.34):
            pipe(b, [(x, y, 0.60), (x, y, 0.49)], 0.0125, OX, 0.0, 16)
    t = MB()
    for i in range(10):
        for j in range(4):
            cx, cy = -0.63 + 0.14 * i, -0.07 + 0.125 * j
            if rr.random() < 0.12:
                continue
            t.tube([(cx + (0.030 + 0.012 * abs(2 * f - 1)) * math.cos(9 * PI * f), cy + (0.030 + 0.012 * abs(2 * f - 1)) * math.sin(9 * PI * f), 0.605 + 0.125 * f) for f in np.linspace(0, 1, 70)], 0.0019, seg=8, mat="steel")
    b.join(t)
    t.bm.free()

    def cojin(u, v):
        x, y = 0.02 + 0.68 * u, -0.16 + 0.54 * v
        e = min(u, 1 - u, v, 1 - v)
        return (x, y, 0.735 + 0.030 * min(1, e / 0.12) ** 0.6 - 0.012 * abs(math.sin(u * PI * 5)) ** 0.4 * 0 + 0.006 * nz(u * 5, v * 5, 2) - 0.05 * max(0, 0.05 - e) / 0.05)
    hoja(b, cojin, 80, 40, "vinyl", 0.045, "burlap", skip=lambda u, v: u < 0.10 + 0.07 * nz(v * 5, 0, 1) or math.hypot((u - 0.62) / 0.12, (v - 0.4) / 0.10) < 1 + 0.3 * nz(u * 20, v * 20, 1))
    hoja(b, lambda u, v: (-0.70 + 1.40 * u, 0.345 + 0.055 * v - 0.012 * math.sin(PI * v) + 0.005 * nz(u * 9, v * 5, 1), 0.70 + 0.40 * v), 90, 32, "vinyl", 0.050, "burlap",
         skip=lambda u, v: math.hypot((u - 0.28) / 0.13, (v - 0.55) / 0.30) < 1 + 0.35 * nz(u * 17, v * 9, 4))
    # ---- frente: salpicaderas, tolvas, marco de radiador, faros y defensa
    ztop = lambda y: 1.085 - 0.055 * max(0.0, (-y - 0.9) / 1.4) ** 1.6  # noqa: E731
    for s in (-1, 1):
        costado(b, s, -2.30, -0.83, 0.47, ztop, AF, dents=((-2.08, 0.85, 0.15, 0.045 if s < 0 else 0.01), (-1.0, 0.72, 0.10, 0.02)), corr=5.0 + s, nv=30)
        hoja(b, lambda u, v: ((s * (lado(ztop(-2.30 + 1.47 * u), -2.30 + 1.47 * u) - 0.003 - 0.205 * v)), -2.30 + 1.47 * u, ztop(-2.30 + 1.47 * u) + 0.020 * math.sin(PI * min(1, v * 1.3) / 2) - 0.045 * max(0, v - 0.86) / 0.14), 34, 14, PT)
        hoja(b, lambda u, v: (s * (0.50 + 0.30 * v ** 1.3), -1.50 + 0.47 * math.cos(PI * u) * -1, 0.44 + 0.47 * math.sin(PI * u) ** 0.8 * (1 - 0.05 * v)), 30, 12, OX)      # tolva
        # faro redondo en su cuenco
        c = V((s * 0.735, -2.315, 0.80))
        lathe(b, [(0.050, 0.10), (0.085, 0.065), (0.096, 0.012), (0.098, 0.0), (0.110, -0.004), (0.118, -0.002), (0.120, 0.006), (0.112, 0.010), (0.098, 0.014), (0.088, 0.068), (0.052, 0.104)], "aluminium" if s > 0 else OX, _T(*c) @ _Rx(-90), 56)
        if s > 0:
            t = MB()
            lathe(t, [(0.0, -0.022), (0.03, -0.021), (0.065, -0.014), (0.086, -0.003), (0.090, 0.004), (0.0, 0.03)], "glass", _T(*c) @ _Rx(-90), 48)
            b.join(t)
            t.bm.free()
        q = MB()                                             # panel del faro con su recorte redondo
        N = 48
        A = [(0.735 + 0.112 * math.cos(2 * PI * k / N), 0.80 + 0.112 * math.sin(2 * PI * k / N)) for k in range(N)]
        B_ = [(max(0.575, min(lado(z_, -2.30), x_)), max(0.60, min(1.035, z_))) for (x_, z_) in [(0.735 + 0.30 * math.cos(2 * PI * k / N), 0.80 + 0.36 * math.sin(2 * PI * k / N)) for k in range(N)]]
        for dy, fl in ((0.0, 1), (0.0016, -1)):
            va, vb = [q.bm.verts.new((s * x, -2.305 + dy, z)) for (x, z) in A], [q.bm.verts.new((s * x, -2.305 + dy, z)) for (x, z) in B_]
            for i in range(N):
                j = (i + 1) % N
                q.face([va[i], va[j], vb[j], vb[i]][::fl], PT if fl > 0 else OX)
        b.join(q)
        q.bm.free()
    for (z0, z1) in ((0.56, 0.615), (0.985, 1.045)):          # marco del radiador
        loft(b, [[(x, -2.27 + y, (z0 + z1) / 2 + z) for (y, z) in rr_pts(0.055, z1 - z0, 0.010, 3)] for x in (-0.90, 0.90)], PT)
    for x in (-0.555, 0.555, 0.0):
        if x:
            loft(b, [[(x + a, -2.27 + y, z) for (a, y) in rr_pts(0.05, 0.05, 0.010, 3)] for z in (0.60, 1.0)], PT)
    for k in range(5):                                       # parrilla: quedan barras vencidas de un lado
        z = 0.655 + 0.068 * k
        x1 = (0.54, 0.54, 0.12, -0.05, 0.54)[k]
        bend = 0.05 * (k in (2, 3))
        solera(b, [V((x, -2.312 - bend * max(0, (x + 0.54) / 1.1) ** 2, z - bend * 0.8 * max(0, (x + 0.54) / 1.1) ** 2)) for x in np.linspace(-0.545, x1, 14)], 0.020, 0.005, "aluminium")
    pr = [(0.0, -0.075), (0.030, -0.085), (0.034, -0.080), (0.010, -0.066), (0.006, 0.0), (0.010, 0.066), (0.034, 0.080), (0.030, 0.085), (0.0, 0.075), (-0.010, 0.04), (-0.013, 0.0), (-0.010, -0.04)]
    X = np.linspace(-0.98, 0.98, 41)                          # defensa delantera, golpeada
    loft(b, [[V((x, -2.40 + 0.13 * abs(x) ** 3.2 + 0.055 * math.exp(-((x + 0.45) / 0.16) ** 2) + y, 0.545 + z + 0.02 * x)) for (y, z) in pr] for x in X], "aluminium")
    for s in (-1, 1):
        solera(b, fillet([V((s * 0.42, -2.20, 0.49)), V((s * 0.42, -2.31, 0.50)), V((s * 0.43, -2.383, 0.54))], 0.03, 4), 0.05, 0.007, OX, normal=(1, 0, 0))
    # puerta derecha abierta
    d = MB()
    X0 = lambda z: lado(z) - lado(0.8)  # noqa: E731
    hoja(d, lambda u, v: (X0(0.49 + 0.605 * v) + 0.0012 * nz(u * 4, v * 3, 3) - 0.018 * math.exp(-((u - 0.6) ** 2 / 0.02 + (v - 0.35) ** 2 / 0.03)), 0.012 + 1.205 * u, 0.49 + 0.605 * v), 40, 26, PT)
    hoja(d, lambda u, v: (-0.062, 0.02 + 1.19 * u, 0.50 + 0.59 * v), 44, 20, PT, skip=lambda u, v: (0.14 < u < 0.42 and 0.22 < v < 0.72) or (0.52 < u < 0.84 and 0.22 < v < 0.72))
    for (P) in ([(0.012, 0.49), (1.217, 0.49)], [(0.012, 1.092), (1.217, 1.092)]):
        loft(d, [[(X0(z) * 0.5 - 0.031 + x, y, z + c) for (x, c) in rr_pts(0.062 + abs(X0(z)), 0.010, 0.003, 2)] for (y, z) in P], PT)
    for y in (0.016, 1.213):
        loft(d, [[(-0.031 + x + X0(z) * 0.5, y + a, z) for (x, a) in rr_pts(0.060, 0.010, 0.003, 2)] for z in np.linspace(0.492, 1.09, 6)], PT)
    fr = [V((0.925 - 0.985 - 0.02 - (z - 1.10) * 0.335, y, z)) for (y, z) in ((0.10, 1.09), (0.105 + (zr - 0.06 - 1.08) * 0.66, zr - 0.045), (1.17, zr - 0.045), (1.215, 1.09))]
    t = MB()
    t.tube(fillet(fr, 0.06, 6), 0.013, seg=14, mat=PT)
    d.join(t)
    t.bm.free()
    pipe(d, [(0.014, 1.02, 1.0), (0.036, 1.03, 1.0), (0.036, 1.15, 1.0), (0.014, 1.16, 1.0)], 0.007, "aluminium", 0.012, 14)
    b.join(d, _T(lado(0.8), yf + 0.02, 0.0) @ _Rz(-58) @ _T(0, 0, -0.012))
    d.bm.free()
    mb.join(b, _T(0, 0, dz))
    b.bm.free()
    # ---- apoyos: bloques, polines y un tocón de viga
    for (x, y, zt) in ((-0.44, -1.95, 0.47 - 0.075 + dz), (0.44, -1.95, 0.47 - 0.075 + dz), (-0.52, 1.95, 0.55 - 0.075 + dz), (0.52, 1.95, 0.55 - 0.075 + dz)):
        z = 0.0
        a = float(rr.uniform(-8, 8))
        t = MB()
        cinder_block(t, _T(0, 0, 0), int(rr.integers(99)))
        co = np.array([v.co[:] for v in t.bm.verts])
        lo, hi = co.min(0), co.max(0)
        if zt - z > hi[2] - lo[2]:
            mb.join(t, _T(x, y, -lo[2]) @ _Rz(a))
            z = hi[2] - lo[2]
        t.bm.free()
        k = 0
        while zt - z > 0.012:                                 # se calza con polines hasta el larguero
            h = min(0.089, zt - z)
            wood(mb, (x - 0.20, y, z + h / 2) if k % 2 == 0 else (x, y - 0.20, z + h / 2), (x + 0.20, y, z + h / 2) if k % 2 == 0 else (x, y + 0.20, z + h / 2), 0.13, h, "wood_grey", seed=seed + k + abs(int(10 * x + 3 * y)))
            z += h
            k += 1
    return mb


# ============================================================================================================ motor en tripié
def motor(seed=0):
    """Motor V8 de carburador: monoblock, cabezas, tapas de punterías, múltiple y carburador, múltiples de escape, cárter, polea y campana.
    Eje del cigüeñal a lo largo de Y (frente a -Y), z = 0 en el fondo del cárter."""
    mb, m = MB(), "metal_rust"
    r = rng(seed)
    zc = 0.24
    L = 0.27
    P = [(-0.15, -0.075), (0.15, -0.075), (0.165, 0.02), (0.150, 0.06), (0.265, 0.185), (0.150, 0.30), (0.075, 0.235), (-0.075, 0.235), (-0.150, 0.30), (-0.265, 0.185), (-0.150, 0.06), (-0.165, 0.02)]
    R = []
    for (y, k) in ((-L, 0.97), (-L + 0.010, 1.0), (L - 0.010, 1.0), (L, 0.97)):
        R.append([(x * k, y, zc + z * k) for (x, z) in P])
    loft(mb, R, m)
    # cárter
    R = []
    for (z, kx, y0, y1) in ((zc - 0.070, 0.155, -L, L), (zc - 0.080, 0.158, -L - 0.004, L + 0.004), (zc - 0.086, 0.158, -L - 0.004, L + 0.004), (zc - 0.090, 0.138, -L + 0.012, L - 0.012), (zc - 0.150, 0.130, -L + 0.018, L - 0.016), (zc - 0.17, 0.127, -0.02, L - 0.018), (zc - 0.228, 0.118, 0.02, L - 0.022), (zc - 0.24, 0.105, 0.032, L - 0.034)):
        R.append([(x, (y0 + y1) / 2 + y, z) for (x, y) in rr_pts(2 * kx, y1 - y0, 0.028, 5)])
    loft(mb, R, m)
    for s in (-1, 1):
        for y in np.linspace(-L + 0.03, L - 0.03, 9):
            hexbolt(mb, (s * 0.148, y, zc - 0.0865), (0, 0, -1), 0.006)
        M = _T(0, 0, zc) @ _Ry(45 * s) @ _T(0, 0, 0.29)
        q = MB()                                             # cabeza y tapa de punterías (local: x a lo ancho, z hacia afuera del banco)
        loft(q, [[(x * k, y, z) for (x, y) in rr_pts(0.215, 2 * L - 0.02, 0.012, 3)] for (z, k) in ((-0.045, 0.99), (-0.040, 1.0), (0.055, 1.0), (0.060, 0.985))], m)
        R = []
        for (z, w, l) in ((0.060, 0.150, 2 * L - 0.05), (0.068, 0.152, 2 * L - 0.048), (0.070, 0.136, 2 * L - 0.066), (0.105, 0.130, 2 * L - 0.074), (0.122, 0.118, 2 * L - 0.088), (0.130, 0.095, 2 * L - 0.112)):
            R.append([(x - s * 0.018, y, z) for (x, y) in rr_pts(w, l, 0.030, 6)])
        loft(q, R, "sign_blue")
        for k in range(5):
            bx(q, (-s * 0.018 - 0.040, -0.17 + 0.085 * k - 0.004, 0.128), (-s * 0.018 + 0.040, -0.17 + 0.085 * k + 0.004, 0.134), "sign_blue", r=0.002)
        for y in (-0.21, -0.07, 0.07, 0.21):
            for e in (-1, 1):
                hexbolt(q, (-s * 0.018 + e * 0.071, y, 0.068), (0, 0, 1), 0.006)
        if s > 0:
            lathe(q, [(0.0, 0.0), (0.026, 0.0), (0.028, 0.010), (0.024, 0.024), (0.0, 0.026)], "steel", _T(-0.018, -0.17, 0.128), 28)
        mb.join(q, M)
        q.bm.free()
        for k in range(4):                                   # bujías, cables y múltiple de escape
            y = -0.195 + 0.13 * k
            a = V((s * 0.292, y, zc + 0.215))
            d = V((s * 0.88, 0, -0.05)).normalized()
            pipe(mb, [a, a + d * 0.050], 0.0085, "enamel", 0.0, 16)
            pipe(mb, [a + d * 0.030, a + d * 0.068], 0.0115, "rubber", 0.0, 16)
            pts = fillet([V((s * 0.305, y + 0.030, zc + 0.165)), V((s * 0.365, y + 0.030, zc + 0.150)), V((s * 0.375, y * 0.7 + 0.05, zc + 0.075))], 0.03, 5)
            t = MB()
            t.tube(pts, 0.021, seg=20, mat=m)
            mb.join(t)
            t.bm.free()
            bx(mb, (s * 0.300 - 0.008, y - 0.005, zc + 0.125), (s * 0.300 + 0.008, y + 0.065, zc + 0.205), m, r=0.003)
        t = MB()
        t.tube([(s * 0.375, y, zc + 0.070 - 0.01 * abs(y)) for y in np.linspace(-0.12, 0.22, 12)], 0.029, seg=24, mat=m, radii=[0.022, 0.026] + [0.030] * 10)
        mb.join(t)
        t.bm.free()
        pipe(mb, [(s * 0.375, 0.20, zc + 0.07), (s * 0.372, 0.235, zc + 0.0), (s * 0.350, 0.25, zc - 0.05)], 0.028, m, 0.04, 24)
    # múltiple de admisión y carburador
    zi = zc + 0.30
    loft(mb, [[(x, y, z) for (x, y) in rr_pts(w, 0.44, 0.02, 4)] for (z, w) in ((zc + 0.225, 0.16), (zi - 0.02, 0.27), (zi, 0.26), (zi + 0.006, 0.20))], "aluminium")
    for s in (-1, 1):
        for k in range(4):
            y = -0.17 + 0.113 * k
            pipe(mb, [(s * 0.05, y * 0.45, zi + 0.030), (s * 0.115, y, zi + 0.022), (s * 0.175, y, zi - 0.030)], 0.019, "aluminium", 0.05, 20)
    bx(mb, (-0.062, -0.075, zi + 0.0), (0.062, 0.075, zi + 0.062), "aluminium", r=0.010, seg=3)
    bx(mb, (-0.055, -0.068, zi + 0.066), (0.055, 0.068, zi + 0.115), "steel", r=0.007, seg=3)
    for x in (-0.026, 0.026):
        for y in (-0.030, 0.030):
            lathe(mb, [(0.0, 0.0), (0.017, 0.0), (0.017, 0.030), (0.024, 0.044), (0.0215, 0.046), (0.0145, 0.030), (0.0145, 0.004), (0.0, 0.004)], "steel", _T(x, y, zi + 0.112), 28)
    pipe(mb, [(0.062, -0.02, zi + 0.09), (0.085, -0.02, zi + 0.09), (0.095, 0.03, zi + 0.07)], 0.004, "steel", 0.01, 12)
    lathe(mb, [(0.0, 0.0), (0.030, 0.0), (0.030, 0.045), (0.045, 0.055), (0.048, 0.080), (0.044, 0.098), (0.030, 0.108), (0.0, 0.110)], "polymer", _T(0.01, 0.215, zi - 0.005) @ _Rx(-8), 32)     # distribuidor
    t = MB()
    for s in (-1, 1):
        for k in range(4):
            y = -0.195 + 0.13 * k
            a = V((0.01 + 0.03 * math.cos(k + s), 0.205 + 0.03 * math.sin(k + s), zi + 0.105))
            e = V((s * 0.350, y, zc + 0.212))
            t.tube(fillet([a, a + V((s * 0.02, 0, 0.045)), V((s * 0.17, 0.12 * 0 + (y + 0.2) / 2, zi + 0.115)), V((s * 0.315, y, zc + 0.36)), e + V((s * 0.012, 0, 0.012))], 0.05, 5), 0.0036, seg=12, mat="cable")
    mb.join(t)
    t.bm.free()
    # frente: tapa de distribución, bomba, polea y ventilador roto
    loft(mb, [[(x, -L - y, zc + z) for (x, z) in ((-0.085, -0.08), (0.085, -0.08), (0.095, 0.02), (0.07, 0.12), (0.03, 0.18), (-0.03, 0.18), (-0.07, 0.12), (-0.095, 0.02))] for y in (0.0, 0.028)], "aluminium")
    lathe(mb, [(0.0, 0.0), (0.030, 0.0), (0.030, 0.03), (0.078, 0.032), (0.080, 0.036), (0.066, 0.044), (0.080, 0.052), (0.080, 0.056), (0.066, 0.064), (0.080, 0.072), (0.078, 0.076), (0.040, 0.078), (0.030, 0.066), (0.0, 0.066)], m, _T(0, -L - 0.026, zc) @ _Rx(90), 48)
    lathe(mb, [(0.0, 0.0), (0.055, 0.0), (0.060, 0.03), (0.035, 0.05), (0.018, 0.055), (0.018, 0.075), (0.058, 0.078), (0.060, 0.082), (0.049, 0.089), (0.060, 0.096), (0.058, 0.100), (0.0, 0.102)], m, _T(0, -L - 0.02, zc + 0.17) @ _Rx(90), 44)
    for k in range(4):
        a = PI / 2 * k + 0.4
        hexbolt(mb, (0.022 * math.cos(a), -L - 0.122, zc + 0.17 + 0.022 * math.sin(a)), (0, -1, 0), 0.007)
    pipe(mb, [(-0.05, -L - 0.03, zc + 0.19), (-0.10, -L - 0.05, zc + 0.20), (-0.13, -L - 0.09, zc + 0.15)], 0.019, m, 0.03, 24)
    lathe(mb, [(0.0, 0.0), (0.046, 0.0), (0.047, 0.095), (0.041, 0.104), (0.0, 0.106)], "sign_white", _T(-0.165, 0.16, zc - 0.01) @ _Ry(-118), 36)      # filtro de aceite
    pipe(mb, [(0.175, 0.04, zc - 0.045), (0.175, 0.24, zc - 0.045)], 0.040, m, 0.0, 32)                    # marcha
    pipe(mb, [(0.190, 0.10, zc + 0.012), (0.190, 0.22, zc + 0.012)], 0.022, m, 0.0, 24)
    # campana y volante
    R = []
    for (y, k) in ((L - 0.002, 1.0), (L + 0.018, 1.0), (L + 0.024, 0.96)):
        R.append([(0.205 * k * math.cos(a), y, zc + 0.02 + 0.205 * k * math.sin(a) * (1.0 if math.sin(a) > 0 else 0.92)) for a in np.linspace(0, 2 * PI, 57)[:-1]])
    loft(mb, R, m)
    N = 120
    loft(mb, [[((0.172 + 0.005 * (k % 2)) * math.cos(2 * PI * k / N), y, zc + (0.172 + 0.005 * (k % 2)) * math.sin(2 * PI * k / N)) for k in range(N)] for y in (L + 0.022, L + 0.034)], "steel")
    for k in range(6):
        a = PI / 3 * k
        hexbolt(mb, (0.042 * math.cos(a), L + 0.034, zc + 0.042 * math.sin(a)), (0, 1, 0), 0.010)
    return mb


def motor_en_tripie(seed=0, H=2.35):
    """Tripié de tubo con polipasto de cadena y el motor colgado a 45 cm del piso, con su cadena de izaje en Y."""
    from . import farm as fa
    mb = MB()
    z0 = 0.42
    e = motor(seed)
    mb.join(e, _T(0, 0, z0) @ _Rz(18) @ _Rx(3))
    e.bm.free()
    top = V((0, 0, H))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        f = V((1.18 * math.cos(a), 1.18 * math.sin(a), 0.0))
        d = (f - top).normalized()
        pipe(mb, [top + d * 0.03 + V((0.03 * math.cos(a), 0.03 * math.sin(a), 0.03)), f], 0.0302, "galvanized", 0.0, 28)
        lathe(mb, [(0.0, 0.0), (0.060, 0.0), (0.062, 0.006), (0.036, 0.016), (0.034, 0.05), (0.0, 0.05)], "metal_rust", _T(*f), 32)
        p, q = f.lerp(top, 0.16), V((1.18 * math.cos(a + 2 * PI / 3), 1.18 * math.sin(a + 2 * PI / 3), 0)).lerp(top, 0.16)
        t = MB()
        ce.chain(t, [p.lerp(q, u) - V((0, 0, 0.05 * math.sin(PI * u))) for u in np.linspace(0, 1, 10)], 0.034, 0.003, "galvanized")
        mb.join(t)
        t.bm.free()
    lathe(mb, [(0.0, -0.05), (0.050, -0.05), (0.075, -0.02), (0.080, 0.02), (0.060, 0.06), (0.0, 0.065)], "metal_rust", _T(*top), 36)
    ho = MB()                                                # polipasto compacto: cuerpo, volante y ganchos
    lathe(ho, [(0.0, -0.055), (0.060, -0.055), (0.070, -0.045), (0.070, 0.045), (0.060, 0.055), (0.0, 0.055)], "sign_red", _Rx(90), 40)
    lathe(ho, [(0.050, 0.060), (0.082, 0.058), (0.086, 0.066), (0.074, 0.074), (0.086, 0.082), (0.082, 0.090), (0.050, 0.088)], "steel", _Rx(90), 44)
    for s in (-1, 1):
        for k in range(3):
            hexbolt(ho, (0.052 * math.cos(2.1 * k), s * 0.055, 0.052 * math.sin(2.1 * k)), (0, s, 0), 0.006)
    pipe(ho, [(0, 0, 0.065), (0, 0, 0.10), (0.028, 0, 0.125), (0.030, 0, 0.155), (0.0, 0, 0.180), (-0.028, 0, 0.155)], 0.0085, "steel", 0.018, 18)
    zh = H - 0.235
    mb.join(ho, _T(0, 0, zh))
    ho.bm.free()
    zy = z0 + 0.98
    t = MB()
    for s in (-1, 1):
        ce.chain(t, [V((s * 0.012, 0, zh - 0.06)), V((s * 0.012, 0, zy + 0.10))], 0.026, 0.0026, "steel")
        ce.chain(t, [V((s * 0.080, -0.074, zh + 0.0)), V((s * 0.082, -0.074, 0.95 + 0.06 * s))], 0.026, 0.0022, "galvanized")
    ce.chain(t, [V((-0.082, -0.074, 0.89)), V((-0.04, -0.074, 0.82)), V((0.04, -0.074, 0.82)), V((0.082, -0.074, 1.01))], 0.026, 0.0022, "galvanized")
    M = _T(0, 0, z0) @ _Rz(18) @ _Rx(3)
    for (x, y) in ((-0.13, -0.20), (0.13, 0.20)):             # cadena en Y a dos orejas del múltiple
        p = M @ V((x, y, 0.555))
        ce.chain(t, [V((0, 0, zy + 0.01)), p + V((0, 0, 0.02))], 0.036, 0.004, "steel")
        bx(t, (-0.018, -0.004, -0.030), (0.018, 0.004, 0.034), "steel", r=0.002, m=_T(*p) @ _Rz(18))
        hexbolt(t, p + V((0, -0.005, -0.012)), (0, -1, 0), 0.010, "steel")
    mb.join(t)
    t.bm.free()
    pipe(mb, [(0, 0, zy + 0.12), (0, 0, zy + 0.075), (0.026, 0, zy + 0.045), (0.024, 0, zy + 0.005), (-0.004, 0, zy - 0.012), (-0.026, 0, zy + 0.010)], 0.0085, "steel", 0.018, 18)
    del fa
    return mb


def gabinete(seed=0):
    """Gabinete rodante de herramienta de siete cajones: lámina doblada, jaladeras corridas, un cajón abierto con llaves y charola superior."""
    from . import clinic as cl
    mb, m = MB(), "sign_red"
    r = rng(seed)
    W, D, H, z0 = 0.68, 0.46, 0.80, 0.135
    for s in (-1, 1):
        bx(mb, (s * W / 2 - 0.006, -D / 2 + 0.004, z0), (s * W / 2 + 0.006, D / 2, z0 + H), m, r=0.004, seg=3)
    bx(mb, (-W / 2 + 0.004, D / 2 - 0.010, z0), (W / 2 - 0.004, D / 2 - 0.002, z0 + H), m, r=0.003)
    bx(mb, (-W / 2 + 0.004, -D / 2 + 0.010, z0), (W / 2 - 0.004, D / 2 - 0.004, z0 + 0.012), m, r=0.003)
    q = MB()                                                 # tapa-charola con borde
    loft(q, [[(x, y, z) for (x, y) in rr_pts(W + a, D + a, 0.022, 5)] for (z, a) in ((z0 + H - 0.004, 0.0), (z0 + H + 0.034, 0.012), (z0 + H + 0.040, 0.008), (z0 + H + 0.040, 0.0), (z0 + H + 0.034, -0.004), (z0 + H + 0.008, -0.012), (z0 + H + 0.006, -0.03))], m)
    mb.join(q)
    q.bm.free()
    bx(mb, (-W / 2 + 0.025, -D / 2 + 0.025, z0 + H + 0.0062), (W / 2 - 0.025, D / 2 - 0.025, z0 + H + 0.0095), "rubber", r=0.001)
    hs = [0.075, 0.075, 0.075, 0.10, 0.10, 0.145, 0.175]
    z = z0 + H - 0.012
    for k, h in enumerate(hs):
        z -= h + 0.0035
        out = {2: 0.27, 5: 0.03}.get(k, float(r.uniform(0, 0.004)))
        y = -D / 2 - 0.004 - out
        bx(mb, (-W / 2 + 0.012, y, z), (W / 2 - 0.012, y + 0.014, z + h), m, r=0.004, seg=3)
        pr = [(0.0, 0.0), (-0.010, 0.002), (-0.018, 0.010), (-0.019, 0.018), (-0.016, 0.0185), (-0.015, 0.011), (-0.009, 0.005), (0.0, 0.003)]
        loft(mb, [[(x, y + a, z + h - 0.022 + b) for (a, b) in pr] for x in (-W / 2 + 0.03, W / 2 - 0.03)], "aluminium")
        if out > 0.02:                                       # caja del cajón
            for s in (-1, 1):
                bx(mb, (s * (W / 2 - 0.030) - 0.0015, y + 0.012, z + 0.006), (s * (W / 2 - 0.030) + 0.0015, y + 0.42, z + h - 0.012), "locker_grey", r=0.0005)
                bx(mb, (s * (W / 2 - 0.019) - 0.005, y + 0.03, z + h * 0.4), (s * (W / 2 - 0.019) + 0.005, y + 0.40, z + h * 0.4 + 0.022), "steel", r=0.001)
            bx(mb, (-W / 2 + 0.030, y + 0.012, z + 0.005), (W / 2 - 0.030, y + 0.42, z + 0.0075), "locker_grey", r=0.0005)
            if k == 2:
                x = -0.27
                for i in range(11):                          # llaves españolas
                    L = 0.115 + 0.012 * i
                    a = 0.0045 + 0.0008 * i
                    M = _T(x, y + 0.035, z + 0.0098) @ _Rz(float(r.uniform(-4, 4)))
                    P = [(-a * 0.8, 0.02), (-a * 0.8, L - 0.02), (-a * 2.1, L - 0.008), (-a * 2.3, L + a * 2), (-a * 1.3, L + a * 3.2), (-a * 1.15, L + a * 1.1), (a * 1.15, L + a * 1.1), (a * 1.3, L + a * 3.2), (a * 2.3, L + a * 2), (a * 2.1, L - 0.008), (a * 0.8, L - 0.02), (a * 0.8, 0.02)]
                    loft(mb, [[M @ V((p[0] * kk, p[1], zz)) for p in P] for (zz, kk) in ((-0.0022, 0.92), (-0.0014, 1.0), (0.0014, 1.0), (0.0022, 0.92))], "steel")
                    lathe(mb, [(a * 1.15, -0.0032), (a * 2.1, -0.0032), (a * 2.25, -0.002), (a * 2.25, 0.002), (a * 2.1, 0.0032), (a * 1.15, 0.0032), (a * 1.15, -0.0032)], "steel", M @ _T(0, 0.014, 0), 24)
                    x += 0.030 + 0.0022 * i
    lathe(mb, [(0.0, 0.0), (0.0085, 0.0), (0.009, 0.003), (0.006, 0.005), (0.0, 0.0055)], "steel", _T(W / 2 - 0.05, -D / 2 - 0.004, z0 + H + 0.014) @ _Rx(90), 24)
    pipe(mb, [(W / 2 + 0.004, -0.15, z0 + H - 0.08), (W / 2 + 0.055, -0.15, z0 + H - 0.08), (W / 2 + 0.055, 0.15, z0 + H - 0.08), (W / 2 + 0.004, 0.15, z0 + H - 0.08)], 0.010, "steel", 0.03, 18)
    for (x, y, sw) in ((-0.27, -0.17, 20), (0.27, -0.17, -35), (-0.27, 0.17, 0), (0.27, 0.17, 0)):
        cl.caster_pro(mb, _T(x, y, 0), 0.10, y < 0 and x < 0, sw)
    return mb
