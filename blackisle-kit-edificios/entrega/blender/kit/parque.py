"""parque.py — mobiliario y obra ligera del parque PAR_1: quiosco (columnas, encaje, barandal, techo), reja y pilares de la barda, arco de
entrada, fuente, faroles, bancas, mesas y botes.

Cada función devuelve un MB en metros, apoyado en z = 0 y con el frente a -Y, salvo que se indique otra cosa.
Medidas (fuentes en ESTADO.md, PAR_1): quiosco municipal de basamento 1,27 m, barandal 0,94 m, columnas de 4" y 3,50 m; banca de 1,80 m con
asiento a 0,43 m; farol de fierro fundido y tubo de 3,20 m; aro de básquet a 3,05 m.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import clinic_equipo as ce
from . import damage as dm
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts, sheet
from .escuela_campo import lathe as _lathe
from .escuela_campo import wood
from .escuela_mob import fillet, pipe, surf

PI = math.pi
V = Vector


def nz(u, v=0.0, s=0.0):
    return (math.sin(u * 2.3 + s) + math.sin(v * 2.9 + 1.7 * s) + 0.6 * math.sin(u * 5.9 - v * 4.3 + s) + 0.35 * math.sin(u * 13.1 + v * 11.7)) / 2.95


def solera(mb, P, w, t, mat, normal=(0, 1, 0), closed=False, e=None):
    """Solera (w de ancho en `normal`, t de grueso en el plano del dibujo) doblada a lo largo de P, con cantos matados."""
    e = min(0.0012, t * 0.25) if e is None else e
    a, b = t / 2, w / 2
    prof = [(-a + e, -b), (a - e, -b), (a, -b + e), (a, b - e), (a - e, b), (-a + e, b), (-a, b - e), (-a, -b + e)]
    q = MB()
    q.sweep(prof, [tuple(p) for p in P], mat, closed_profile=True, closed_path=closed, normal=normal)
    if not closed:                                            # testas
        pass
    mb.join(q)
    q.bm.free()


def suaviza(P, sub=4, corte=48.0):
    """Curva suave (Hermite) por los puntos de P, conservando las aristas donde el quiebre pasa de `corte` grados."""
    Q = [np.array(p, float) for p in P]
    n = len(Q)
    if n < 3:
        return [tuple(q) for q in Q]
    D = [Q[i + 1] - Q[i] for i in range(n - 1)]
    L = [max(1e-9, np.linalg.norm(d)) for d in D]
    T = [None] * n
    for i in range(1, n - 1):
        a, b = D[i - 1] / L[i - 1], D[i] / L[i]
        if math.degrees(math.acos(max(-1, min(1, float(a @ b))))) < corte:
            t = a * L[i] + b * L[i - 1]
            T[i] = t / max(1e-9, np.linalg.norm(t))
    out = [Q[0]]
    for i in range(n - 1):
        t0 = T[i] if T[i] is not None else D[i] / L[i]
        t1 = T[i + 1] if T[i + 1] is not None else D[i] / L[i]
        if len(Q[0]) == 2 and max(L[i - 1] if i else 0, L[i + 1] if i < n - 2 else 0) < 0.22 * L[i]:    # tramo largo entre molduras: recto
            out.append(Q[i + 1])
            continue
        m = sub if (T[i] is not None or T[i + 1] is not None) and L[i] > 0.004 else 1
        for k in range(1, m + 1):
            f = k / m
            h = (2 * f ** 3 - 3 * f ** 2 + 1, f ** 3 - 2 * f ** 2 + f, -2 * f ** 3 + 3 * f ** 2, f ** 3 - f ** 2)
            l0 = min(L[i], 2.2 * L[i - 1]) if i else L[i]
            l1 = min(L[i], 2.2 * L[i + 1]) if i < n - 2 else L[i]
            out.append(h[0] * Q[i] + h[1] * t0 * l0 + h[2] * Q[i + 1] + h[3] * t1 * l1)
    return [tuple(float(x) for x in q) for q in out]


def lathe(mb, prof, mat, M=None, seg=40, matf=None):
    """Torno con el perfil suavizado (las aristas vivas se respetan)."""
    P = [(max(0.0, r), z) for (r, z) in suaviza(prof)]
    _lathe(mb, P, mat, M, seg, matf)


def rasga(mb, fn, nu, nv, mat, M=None, thick=0.0, back=None, rim=None, skip=None, matf=None, it=5):
    """surf() con el borde de las rasgaduras relajado: el corte sigue una línea continua y no la escalera de las celdas."""
    if skip is None:
        return surf(mb, fn, nu, nv, mat, M, thick, back, rim, None, matf)
    K = [[not skip((i + 0.5) / nu, (j + 0.5) / nv) for j in range(nv)] for i in range(nu)]
    k = lambda i, j: 0 <= i < nu and 0 <= j < nv and K[i][j]  # noqa: E731
    E = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            for (di, dj, a, b) in ((1, 0, k(i, j), k(i, j - 1)), (0, 1, k(i, j), k(i - 1, j))):
                if i + di <= nu and j + dj <= nv and a != b:
                    E.setdefault((i, j), []).append((i + di, j + dj))
                    E.setdefault((i + di, j + dj), []).append((i, j))
    U = {q: np.array(q, float) for q in E}
    for _ in range(it):
        W = {}
        for q, N in E.items():
            i, j = q
            t = (U[q] + sum(U[n] for n in N)) / (1 + len(N))
            if i in (0, nu):
                t[0] = i
            if j in (0, nv):
                t[1] = j
            W[q] = t
        U = W
    g = lambda u, v: fn(*((U[q][0] / nu, U[q][1] / nv) if (q := (int(round(u * nu)), int(round(v * nv)))) in U else (u, v)))  # noqa: E731
    surf(mb, g, nu, nv, mat, M, thick, back, rim, skip, matf)


def voluta(c, r0, r1, a0, turns, n=40, s=1):
    """Espiral en el plano XZ: de radio r0 a r1 en `turns` vueltas desde el ángulo a0 (grados); s = sentido."""
    P = []
    for k in range(n + 1):
        f = k / n
        r = r0 * (r1 / r0) ** f
        a = math.radians(a0) + s * 2 * PI * turns * f
        P.append((c[0] + r * math.cos(a), 0.0, c[1] + r * math.sin(a)))
    return P


def perfil(mb, a, b, pts, mat, up=(0, 0, 1)):
    """Perfil laminado de sección pts [(lado, alto)] de a a b."""
    a, b = V(a), V(b)
    t = (b - a).normalized()
    s = t.cross(V(up)).normalized()
    u = s.cross(t)
    loft(mb, [[p + s * x + u * y for (x, y) in pts] for p in (a, b)], mat)


def angulo(L=0.05, t=0.005, r=0.002):
    return [(0, 0), (L - r, 0), (L, r), (L, t - r / 2), (L - r / 2, t), (t + r, t), (t, t + r), (t, L - r / 2), (t - r / 2, L), (r, L), (0, L - r)]


def canal(h=0.10, b=0.045, t=0.005):
    return [(0, -h / 2), (b, -h / 2), (b, -h / 2 + t), (t * 1.6, -h / 2 + t), (t, -h / 2 + t * 1.6), (t, h / 2 - t * 1.6), (t * 1.6, h / 2 - t), (b, h / 2 - t), (b, h / 2), (0, h / 2)]


def estriada(mb, z0, z1, r0, r1, n, d, mat, M=None, seg=6, ends=0.05):
    """Fuste estriado: n estrías de fondo d, rematadas en media caña a `ends` de cada extremo."""
    t = MB()
    N = n * seg
    zs = [z0, z0 + ends * 0.45, z0 + ends * 0.7, z0 + ends] + list(np.linspace(z0 + ends, z1 - ends, 5)[1:-1]) + [z1 - ends, z1 - ends * 0.7, z1 - ends * 0.45, z1]
    R = []
    for z in zs:
        f = (z - z0) / (z1 - z0)
        k = min(1.0, max(0.0, min(z - z0, z1 - z) / ends - 0.45) / 0.55)
        r = r0 + (r1 - r0) * f
        ring = []
        for j in range(N):
            a = 2 * PI * j / N
            q = r - d * k ** 0.5 * abs(math.sin(n * a / 2)) ** 0.75
            ring.append((q * math.cos(a), q * math.sin(a), z))
        R.append(ring)
    with t.soft():
        loft(t, R, mat)
    mb.join(t, M or Matrix.Identity(4))
    t.bm.free()


# ============================================================================================================ quiosco
QR = 4.60                                        # circunradio del anillo de columnas
QH = 3.50
QL = 2 * QR * math.sin(PI / 8)                   # claro entre ejes de columnas


def columna_quiosco(seed=0):
    """Columna de fierro fundido: pedestal ochavado, basa, fuste estriado de 11,5 cm, anillo y capitel de hojas con ábaco."""
    mb, m = MB(), "locker_grey"
    r = rng(seed)
    for (a0, a1, z0, z1, e) in ((0.135, 0.135, 0.0, 0.05, 0.006), (0.118, 0.112, 0.05, 0.52, 0.004), (0.130, 0.130, 0.52, 0.56, 0.008)):
        R = []
        for (z, k, d) in ((z0, a0, e), (z0 + e, a0, 0), (z1 - e, a1, 0), (z1, a1, e)):
            q = k - d
            c = q * 0.30
            R.append([(q, -c * 1.2, z), (q, c * 1.2, z), (c * 1.2, q, z), (-c * 1.2, q, z), (-q, c * 1.2, z), (-q, -c * 1.2, z), (-c * 1.2, -q, z), (c * 1.2, -q, z)])
        loft(mb, R, m)
    for k in range(4):                                       # tablero rehundido con rosetón en cada cara del pedestal
        M = _Rz(90 * k) @ _T(0.1155, 0, 0.285)
        t = MB()
        P = [(0, y, z) for (y, z) in rr_pts(0.050, 0.34, 0.012, 4)]
        t.sweep([(-0.005, 0.0), (-0.003, 0.0035), (0.0, 0.0048), (0.003, 0.0035), (0.005, 0.0)], P, m, closed_profile=False, closed_path=True, normal=(1, 0, 0))
        mb.join(t, M)
        t.bm.free()
        for z in (-0.10, 0.0, 0.10):
            lathe(mb, [(0.0, 0.007), (0.004, 0.0066), (0.007, 0.0045), (0.009, 0.004), (0.012, 0.0055), (0.0145, 0.004), (0.0155, 0.0), (0.0, -0.001)], m, M @ _T(0, 0, z) @ _Ry(90), 24)
    lathe(mb, [(0.0, 0.558), (0.100, 0.558), (0.104, 0.565), (0.104, 0.580), (0.098, 0.588), (0.088, 0.592), (0.084, 0.600), (0.090, 0.612), (0.092, 0.622), (0.088, 0.632), (0.076, 0.638), (0.068, 0.655), (0.064, 0.670), (0.0, 0.670)], m, None, 48)
    estriada(mb, 0.665, 2.93, 0.0625, 0.0545, 14, 0.0075, m)
    lathe(mb, [(0.0, 2.925), (0.056, 2.925), (0.066, 2.932), (0.069, 2.942), (0.066, 2.952), (0.056, 2.958), (0.054, 2.985), (0.058, 3.02), (0.070, 3.075), (0.086, 3.11), (0.090, 3.118), (0.0, 3.118)], m, None, 48)
    for ring, (z0, z1, rb, rt, n, a0) in enumerate(((2.965, 3.075, 0.056, 0.098, 8, 0.0), (2.985, 3.112, 0.058, 0.118, 8, 22.5))):    # hojas del capitel
        for k in range(n):
            def hoja(u, v, z0=z0, z1=z1, rb=rb, rt=rt):
                w = 0.020 * (math.sin(PI * min(1, v * 0.62 + 0.22)) ** 0.8) * (1 - 0.16 * abs(math.sin(v * 13)))
                y = (u - 0.5) * 2 * w
                q = rb + (rt - rb) * v ** 2.4 + 0.004 * (1 - (2 * u - 1) ** 2)
                z = z0 + (z1 - z0) * (v - 0.22 * max(0, v - 0.72) ** 2 * 6)
                return (q, y, z)
            surf(mb, hoja, 8, 12, m, _Rz(a0 + 360 / n * k), thick=0.0035)
    R = []
    for (z, q) in ((3.112, 0.098), (3.120, 0.112), (3.150, 0.118), (3.156, 0.112)):
        R.append([(q * x, q * y, z) for (x, y) in rr_pts(2, 2, 0.12, 4)])
    loft(mb, R, m)
    q = MB()                                                 # caña superior hasta la viga, con placa y tornillos
    lathe(q, [(0.0, 3.15), (0.052, 3.15), (0.052, 3.485), (0.0, 3.485)], m, None, 32)
    bx(q, (-0.11, -0.085, 3.485), (0.11, 0.085, 3.499), "metal_rust", r=0.003)
    for (x, y) in ((-0.085, -0.06), (0.085, -0.06), (0.085, 0.06), (-0.085, 0.06)):
        hexbolt(q, (x, y, 3.485), (0, 0, -1), 0.012)
    mb.join(q)
    q.bm.free()
    for k in range(4):                                       # anclas del pedestal
        a = math.radians(45 + 90 * k + r.uniform(-1, 1))
        hexbolt(mb, (0.123 * math.cos(a), 0.123 * math.sin(a), 0.048), (0, 0, 1), 0.012)
    return mb


def _ce_doble(mb, cx, cz, h, w, t, mat, s=1):
    """Motivo en C: dos volutas encontradas unidas por un lomo; h alto total."""
    r = h * 0.27
    A = voluta((cx, cz + h / 2 - r), r, r * 0.26, 180 if s > 0 else 0, 1.12, 34, -s)
    B = voluta((cx, cz - h / 2 + r), r, r * 0.26, 180 if s > 0 else 0, 1.12, 34, s)
    solera(mb, list(reversed(A)) + B, w, t, mat)
    for P in (A[-1], B[-1]):                                 # ojo de la voluta
        disc(mb, (P[0], -w / 2 - 0.001, P[2]), (0, 1, 0), t * 1.7, w + 0.002, mat, 20, 0.001)


def encaje_quiosco(L=None, seed=0):
    """Friso calado bajo la viga, de columna a columna (x = 0..L, z = 0 arriba, cuelga 0,42 m): soleras, círculos y volutas en C, y ménsulas en
    las esquinas."""
    mb, m = MB(), "locker_grey"
    L = L or QL - 0.12
    H = 0.34
    for z in (-0.006, -H):
        bx(mb, (0.0, -0.019, z - 0.006), (L, 0.019, z + 0.006), m, r=0.0025)
    bx(mb, (0.0, -0.013, -H + 0.055), (L, 0.013, -H + 0.063), m, r=0.002)
    n = int(round(L / 0.30))
    p = L / n
    h = H - 0.063 - 0.012
    zc = -0.012 - h / 2
    for k in range(n):
        x = p * (k + 0.5)
        ro = h / 2 - 0.0035
        solera(mb, [(x + ro * math.cos(2 * PI * j / 48), 0, zc + ro * math.sin(2 * PI * j / 48)) for j in range(48)], 0.022, 0.006, m, closed=True)
        for s in (-1, 1):
            _ce_doble(mb, x + s * ro * 0.42, zc, ro * 1.52, 0.018, 0.005, m, s)
        lathe(mb, [(0.0, 0.012), (0.008, 0.011), (0.013, 0.007), (0.016, 0.0), (0.013, -0.007), (0.008, -0.011), (0.0, -0.012)], m, _T(x, 0, zc) @ _Rx(90), 24)
    nb = int(round(L / 0.075))
    for k in range(nb):                                      # cenefa baja de bolitas
        x = L * (k + 0.5) / nb
        lathe(mb, [(0.0, -0.022), (0.006, -0.020), (0.0105, -0.012), (0.012, 0.0), (0.0105, 0.012), (0.006, 0.020), (0.0, 0.022)], m, _T(x, 0, -H + 0.030), 20)
    for s, x0 in ((1, 0.0), (-1, L)):                        # ménsula de esquina
        R = 0.52
        q = [(x0 + s * (R - R * math.cos(t)), 0, -H - R + R * math.sin(t)) for t in np.linspace(0, PI / 2, 26)]
        solera(mb, q, 0.026, 0.007, m)
        solera(mb, [(x0 + s * 0.004, 0, -H), (x0 + s * 0.004, 0, -H - R - 0.05)], 0.026, 0.007, m)
        c = (x0 + s * 0.135, -H - 0.130)
        solera(mb, voluta(c, 0.122, 0.030, 200 if s > 0 else -20, 1.35, 48, -s), 0.020, 0.006, m)
        solera(mb, voluta((x0 + s * 0.052, -H - 0.315), 0.046, 0.013, 100 if s > 0 else 80, 1.25, 30, s), 0.018, 0.005, m)
        for (x, z) in ((x0 + s * 0.02, -H - 0.42), (x0 + s * 0.40, -H - 0.018)):
            lathe(mb, [(0.0, -0.011), (0.006, -0.009), (0.009, 0.0), (0.006, 0.009), (0.0, 0.011)], m, _T(x, 0, z), 16)
    return mb


def barandal_quiosco(L=None, seed=0, missing=()):
    """Barandal de 0,94 m: pasamanos de media caña, largueros, balaustres fundidos cada 11 cm y tablero central de volutas."""
    mb, m = MB(), "locker_grey"
    L = L or QL - 0.24
    r = rng(seed)
    # pasamanos moldurado
    pr = [(-0.030, 0.0), (0.030, 0.0), (0.032, 0.006), (0.031, 0.014), (0.026, 0.024), (0.016, 0.031), (0.0, 0.034), (-0.016, 0.031), (-0.026, 0.024), (-0.031, 0.014), (-0.032, 0.006)]
    t = MB()
    with t.soft():
        loft(t, [[(x, y, 0.906 + z) for (y, z) in pr] for x in (0.0, L)], m)
    mb.join(t)
    t.bm.free()
    for (z, h) in ((0.892, 0.012), (0.115, 0.012)):
        bx(mb, (0.0, -0.016, z), (L, 0.016, z + h), m, r=0.002)
    for x in (0.0, L):                                       # orejas con tornillo a la columna
        s = 1 if x == 0 else -1
        for z in (0.121, 0.898):
            bx(mb, (min(x, x - s * 0.030), -0.022, z - 0.03), (max(x, x - s * 0.030) + 0.0, 0.022, z + 0.03), m, r=0.003)
            hexbolt(mb, (x - s * 0.012, -0.022, z + 0.012), (0, -1, 0), 0.009)
    half = 0.36
    n = int((L / 2 - half) / 0.112)
    xs = [0.056 + (L / 2 - half - 0.056) * k / n for k in range(n + 1)]
    xs = xs + [L - x for x in reversed(xs)]
    z0, z1 = 0.127, 0.892
    zm = (z0 + z1) / 2
    B = [(0.0, z0), (0.0125, z0), (0.0125, z0 + 0.018), (0.008, z0 + 0.026), (0.0075, zm - 0.085), (0.009, zm - 0.070), (0.0135, zm - 0.052), (0.0095, zm - 0.036), (0.013, zm - 0.018), (0.0185, zm),
         (0.013, zm + 0.018), (0.0095, zm + 0.036), (0.0135, zm + 0.052), (0.009, zm + 0.070), (0.0075, zm + 0.085), (0.008, z1 - 0.026), (0.0125, z1 - 0.018), (0.0125, z1), (0.0, z1)]
    for k, x in enumerate(xs):
        if k in missing:
            continue
        M = _T(x, 0, 0)
        if r.random() < 0.10:
            M = _T(x, 0, z1) @ _Rx(float(r.uniform(-3, 3))) @ _T(0, 0, -z1)
        lathe(mb, B, m, M, 20)
    # tablero central
    x = L / 2
    for s in (-1, 1):
        bx(mb, (x + s * (half - 0.05) - 0.008, -0.010, z0), (x + s * (half - 0.05) + 0.008, 0.010, z1), m, r=0.002)
    ro = 0.165
    solera(mb, [(x + ro * math.cos(2 * PI * j / 60), 0, zm + ro * math.sin(2 * PI * j / 60)) for j in range(60)], 0.022, 0.010, m, closed=True)
    for k in range(8):                                       # ocho rayos ondulados del rosetón
        a = math.radians(45 * k)
        solera(mb, [(x + q * math.cos(a) - 0.016 * math.sin(2 * PI * q / 0.165) * math.sin(a), 0, zm + q * math.sin(a) + 0.016 * math.sin(2 * PI * q / 0.165) * math.cos(a)) for q in np.linspace(0.024, ro - 0.004, 16)], 0.016, 0.008, m)
    disc(mb, (x, -0.014, zm), (0, 1, 0), 0.032, 0.028, m, 32, 0.004)
    w2 = half - 0.058
    for sz in (-1, 1):                                       # volutas que atan el rosetón a los largueros y a los costados
        zr = (z1 if sz > 0 else z0)
        for s in (-1, 1):
            c = (x + s * (w2 - 0.098), zr - sz * 0.100)
            P = voluta(c, 0.096, 0.022, 90 * sz, 1.35, 46, -s * sz)
            solera(mb, P, 0.020, 0.009, m)
            solera(mb, suaviza([(x, 0, zm + sz * (ro + 0.004)), (x + s * 0.050, 0, zm + sz * (ro + 0.026)), (x + s * 0.085, 0, zr - sz * 0.075), (x + s * 0.125, 0, zr - sz * 0.018), (c[0], 0, zr - sz * 0.0045)], 6, 90), 0.020, 0.008, m)
            disc(mb, (P[-1][0], -0.011, P[-1][2]), (0, 1, 0), 0.014, 0.022, m, 20, 0.002)
        lathe(mb, [(0.0, -0.05), (0.008, -0.045), (0.011, -0.02), (0.017, 0.0), (0.011, 0.02), (0.008, 0.045), (0.0, 0.05)], m, _T(x, 0, zm + sz * (ro + 0.045)), 24)
    return mb


Q_EAVE, Q_SLOPE = 5.46, math.radians(27.5)       # circunradio del alero y pendiente


def techo_quiosco(seed=0, falta=(2, 3)):
    """Techo octagonal de lámina ondulada: viga de anillo, limas y cabios de canal a un aro de compresión, largueros de ángulo, ocho faldones de
    hojas traslapadas, caballetes y linternilla con mástil. Origen: centro del quiosco a nivel de su piso. falta = (faldón, hoja) que ya no está."""
    mb = MB()
    rr = rng(seed)
    ap = math.cos(PI / 8)
    zr = QH + 0.16                                            # cara superior de la viga
    C = lambda R, k, z: V((R * math.cos(PI / 8 + PI / 4 * k), R * math.sin(PI / 8 + PI / 4 * k), z))  # noqa: E731
    zs = lambda R: zr + 0.115 + (QR - R) * ap * math.tan(Q_SLOPE)  # noqa: E731   cara superior de limas a circunradio R
    rc = 0.34
    for k in range(8):
        a, b = C(QR + 0.03, k, QH + 0.08), C(QR + 0.03, k + 1, QH + 0.08)
        u = (b - a).normalized()
        # viga: dos canales espalda con espalda, a inglete en la columna
        for s in (1, -1):
            n = u.cross(V((0, 0, 1))) * s
            P = canal(0.16, 0.050, 0.006)
            R = []
            for (p, d) in ((a, -1), (b, 1)):
                R.append([p + n * (x + 0.001) + V((0, 0, z)) + u * d * ((x + 0.001) * s * math.tan(PI / 8)) for (x, z) in P])
            loft(mb, R, "metal_paint")
        # lima
        p0, p1 = C(QR + 0.62, k, zs(QR + 0.62) - 0.055), C(rc, k, zs(rc) - 0.055)
        for s in (1, -1):
            perfil(mb, p0, p1, [(s * x, y) for (x, y) in canal(0.10, 0.040, 0.005)], "metal_paint")
        hexbolt(mb, C(QR - 0.03, k, zs(QR) - 0.05) + V((math.sin(PI / 8 + PI / 4 * k), -math.cos(PI / 8 + PI / 4 * k), 0)) * 0.041, (math.sin(PI / 8 + PI / 4 * k), -math.cos(PI / 8 + PI / 4 * k), 0), 0.016)
        bx(mb, (-0.07, -0.05, QH + 0.158), (0.07, 0.05, QH + 0.170), "metal_rust", r=0.002, m=_T(*C(QR + 0.02, k, 0)) @ _Rz(22.5 + 45 * k))
        # cabio intermedio
        mid = lambda R, z: V((R * ap * math.cos(PI / 4 * (k + 1)), R * ap * math.sin(PI / 4 * (k + 1)), z))  # noqa: E731
        perfil(mb, mid(QR + 0.60, zs(QR + 0.60) - 0.055), mid(rc + 0.02, zs(rc + 0.02) - 0.055), canal(0.10, 0.040, 0.005), "metal_paint")
        # largueros de ángulo
        for R_ in (QR + 0.52, 3.95, 2.75, 1.55):
            q0, q1 = C(R_, k, zs(R_) + 0.002), C(R_, k + 1, zs(R_) + 0.002)
            e = (q1 - q0).normalized()
            perfil(mb, q0 + e * 0.03, q1 - e * 0.03, [(x, -y) for (x, y) in angulo(0.044, 0.005)][::-1], "metal_rust", up=(-math.sin(Q_SLOPE) * math.cos(PI / 4 * (k + 1)) * -1, 0, 1) if False else (0, 0, 1))
        _faldon(mb, k, rr, zs, falta[1] if k == falta[0] else None)
    # aro de compresión
    z = zs(rc) - 0.055
    t = MB()
    t.sweep([(-0.005, -0.075), (0.005, -0.075), (0.005, 0.075), (-0.005, 0.075)], [(rc * math.cos(2 * PI * j / 64), rc * math.sin(2 * PI * j / 64), z) for j in range(64)], "metal_paint", closed_path=True)
    mb.join(t)
    t.bm.free()
    # linternilla: faldón cónico, tapa, pinaculo y tubo del mástil
    zt = zs(rc) + 0.02
    lathe(mb, [(0.52, zt - 0.075), (0.515, zt - 0.070), (0.36, zt + 0.035), (0.20, zt + 0.17), (0.105, zt + 0.32), (0.075, zt + 0.42), (0.082, zt + 0.44), (0.110, zt + 0.47), (0.118, zt + 0.52), (0.100, zt + 0.57), (0.060, zt + 0.60),
               (0.044, zt + 0.63), (0.044, zt + 0.70), (0.0, zt + 0.70)], "metal_rust", None, 64)
    zt += 0.62
    pipe(mb, [(0, 0, zt), (0, 0, zt + 2.6)], 0.024, "galvanized", 0.0, 24)
    pipe(mb, [(0, 0, zt + 2.5), (0, 0, zt + 4.3)], 0.017, "galvanized", 0.0, 20)
    disc(mb, (0, 0, zt + 2.56), (0, 0, 1), 0.031, 0.07, "steel", 24, 0.004)
    for (hz, n, w) in ((3.95, 5, 0.62), (3.05, 3, 0.95)):     # antenas: yagi y dipolo con sus abrazaderas
        M = _T(0, 0, zt + hz) @ _Rz(35 + hz * 40)
        pipe(mb, [M @ V((-0.35, 0.034, 0)), M @ V((0.95, 0.034, 0))], 0.0095, "aluminium", 0.0, 16)
        for j in range(n):
            x = -0.30 + 1.20 * j / max(1, n - 1)
            pipe(mb, [M @ V((x, 0.050, -w * (0.55 - 0.04 * j))), M @ V((x, 0.050, w * (0.55 - 0.04 * j)))], 0.0045, "aluminium", 0.0, 12)
        for s in (-1, 1):
            pipe(mb, [M @ V((s * 0.024, 0.045, 0)), M @ V((s * 0.024, -0.026, 0)), M @ V((s * 0.010, -0.030, 0))], 0.004, "galvanized", 0.01, 12)
    for k in range(3):                                       # vientos del mástil
        a = math.radians(22.5 + 135 * k if k < 2 else 22.5 + 270 - 0)
        P0, P1 = V((0.026 * math.cos(a), 0.026 * math.sin(a), zt + 2.45)), V(((QR - 0.4) * math.cos(a), (QR - 0.4) * math.sin(a), zs(QR - 0.4) + 0.085))
        t = MB()
        t.tube([P0.lerp(P1, f) - V((0, 0, 0.05 * math.sin(PI * f))) for f in np.linspace(0, 1, 14)], 0.0024, seg=12, mat="galvanized")
        mb.join(t)
        t.bm.free()
        ce.loop_tube(mb, [P1 + V((0.022 * math.cos(q), 0, 0.022 * math.sin(q))) for q in np.linspace(0, 2 * PI, 17)[:-1]], 0.004, 12, "galvanized")
    t = MB()                                                 # bajada del cable de antena por la lima hasta la columna 6
    a = math.radians(22.5 + 45 * 6)
    P = [V((0.03, 0, zt + 3.0)), V((0.03, 0, zt + 0.2)), V((0.14 * math.cos(a), 0.14 * math.sin(a), zt - 0.25))] + [V((R * math.cos(a), R * math.sin(a), zs(R) + 0.095 + 0.012 * math.sin(R * 5))) for R in np.linspace(0.7, QR + 0.72, 14)]
    P += [V(((QR + 0.76) * math.cos(a), (QR + 0.76) * math.sin(a), zs(QR + 0.7) - 0.05)), V(((QR + 0.10) * math.cos(a), (QR + 0.10) * math.sin(a), QH - 0.12)), V(((QR + 0.075) * math.cos(a), (QR + 0.075) * math.sin(a), 0.7))]
    t.tube(fillet(P, 0.05, 5), 0.0045, seg=12, mat="cable")
    mb.join(t)
    t.bm.free()
    return mb


def _faldon(mb, k, rr, zs, gone):
    """Un faldón: hojas de lámina de 13 ondas, cada una con su asiento, abolladuras y tornillos sobre los largueros."""
    ap = math.cos(PI / 8)
    M = _Rz(45 * (k + 1))                                    # local: x' = hacia afuera (radial), y' = a lo largo del alero
    re = Q_EAVE * ap
    half = Q_EAVE * math.sin(PI / 8)
    ri = 0.30
    zl = lambda r: zs(r / ap) + 0.018  # noqa: E731
    n = 5
    pitch, amp = 0.076, 0.0088
    w = 2 * half / n
    for j in range(n):
        if j == gone:
            continue
        y0, y1 = -half + w * j - (0.045 if j else 0.0), -half + w * (j + 1)
        lift = 0.0032 * (j % 2) + 0.0015
        nu = int(round((y1 - y0) / pitch * 8))
        ph, d0, dv = rr.uniform(0, 6), rr.uniform(0.0, 0.010), rr.uniform(0.2, 0.8)
        curl = rr.uniform(0.02, 0.07) if rr.random() < 0.35 else 0.0
        side = 1 if rr.random() < 0.5 else 0

        def fn(u, v, y0=y0, y1=y1):
            y = y0 + (y1 - y0) * u
            rt = max(ri, abs(y) / math.tan(PI / 8) - 0.015)      # llega a la lima
            r_ = rt + (re - 0.006 * math.sin(j * 5.1) - rt) * v
            z = zl(r_) + amp * math.sin(2 * PI * y / pitch) + lift
            z += d0 * math.sin(3.1 * v * (1 + dv) + ph) * math.sin(PI * u) * 0.6
            q = max(0.0, v - 0.80) / 0.20 * max(0.0, (u if side else 1 - u) - 0.45) / 0.55
            z += curl * q ** 1.8
            return (r_ * 1.0, y, z)
        surf(mb, fn, nu, 16, "roof_metal" if (j * 7 + k * 3) % 5 else "metal_rust", M)
        for R_ in (QR + 0.52, 3.95, 2.75, 1.55):             # tornillo con arandela en cresta
            rp = R_ * ap - 0.02
            for c in range(int(y0 / pitch) - 1, int(y1 / pitch) + 2, 3):
                y = (c + 0.25) * pitch
                if y0 + 0.02 < y < y1 - 0.02 and abs(y) < rp * math.tan(PI / 8) - 0.06 and rr.random() < 0.93:
                    p = M @ V((rp, y, zl(rp) + amp + lift + 0.001))
                    hexbolt(mb, p, M.to_3x3() @ V((math.sin(Q_SLOPE), 0, math.cos(Q_SLOPE))), 0.0065)
    # caballete sobre la lima k+1 (entre este faldón y el siguiente)
    a = PI / 8 + PI / 4 * (k + 1)
    rad, tan = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
    sl = math.atan(math.tan(Q_SLOPE) * ap)
    dn = math.tan(Q_SLOPE) * math.sin(PI / 8)
    P = [(-0.125, 0.008 - 0.125 * dn - 0.006), (-0.120, 0.012 - 0.120 * dn), (-0.03, 0.020 - 0.03 * dn), (-0.018, 0.030), (0.0, 0.038), (0.018, 0.030), (0.03, 0.020 - 0.03 * dn), (0.120, 0.012 - 0.120 * dn), (0.125, 0.008 - 0.125 * dn - 0.006)]
    m = 3
    L = Q_EAVE + 0.05 - 0.36
    for q in range(m):
        r0, r1 = Q_EAVE + 0.05 - L * q / m, Q_EAVE + 0.05 - L * (q + 1) / m - (0.07 if q < m - 1 else 0.0)

        def cab(u, v, r0=r0, r1=r1, q=q):
            f = u * (len(P) - 1)
            i = min(int(f), len(P) - 2)
            x, z = P[i][0] + (P[i + 1][0] - P[i][0]) * (f - i), P[i][1] + (P[i + 1][1] - P[i][1]) * (f - i)
            r_ = r0 + (r1 - r0) * v
            p = rad * r_ + tan * x + V((0, 0, zs(r_) + 0.030 + z + 0.003 * q + 0.003 * math.sin(v * 9 + q)))
            return tuple(p)
        surf(mb, cab, 32, 6, "metal_rust", None, thick=0.0012)
        for v_ in (0.12, 0.5, 0.88):
            for s in (-1, 1):
                r_ = r0 + (r1 - r0) * v_
                hexbolt(mb, rad * r_ + tan * (0.085 * s) + V((0, 0, zs(r_) + 0.030 + 0.0165 - 0.085 * dn + 0.003 * q)), V((0, 0, 1)) + rad * math.tan(sl), 0.0065)


# ============================================================================================================ barda: reja y pilares
def reja_tramo(L=3.43, seed=0, kind="ok"):
    """Tramo de reja de 1,30 m sobre el murete (x = 0..L, z = 0 en el remate): cuadrados de 5/8" con punta de lanza forjada, tres largueros de
    solera y volutas; kind: ok, doblada (golpe hacia adentro), rota (faltan cuadrados), caida (vencida hacia afuera)."""
    mb, m = MB(), "metal_rust"
    r = rng(seed)
    H = 1.28
    c, amp = L * r.uniform(0.35, 0.65), {"ok": 0.012, "rota": 0.05, "doblada": 0.32, "caida": 0.10}[kind]
    lean = {"caida": -0.30}.get(kind, 0.0)
    dy = lambda x, z: amp * math.exp(-((x - c) / 0.62) ** 2) * (z / H) ** 1.5 + lean * (z / H) + 0.004 * math.sin(x * 3)  # noqa: E731
    dz = lambda x: (-0.10 if kind == "doblada" else -0.01) * math.exp(-((x - c) / 0.7) ** 2)  # noqa: E731
    S = [L * k / 40 for k in range(41)]
    for (z, w, t) in ((0.085, 0.034, 0.010), (0.96, 0.034, 0.010), (1.085, 0.034, 0.010)):
        R = []
        for x in S:
            y, zz = dy(x, z), z + dz(x) * z / H
            R.append([(x, y - w / 2 + 0.001, zz - t / 2), (x, y + w / 2 - 0.001, zz - t / 2), (x, y + w / 2, zz - t / 2 + 0.001), (x, y + w / 2, zz + t / 2 - 0.001), (x, y + w / 2 - 0.001, zz + t / 2), (x, y - w / 2 + 0.001, zz + t / 2),
                      (x, y - w / 2, zz + t / 2 - 0.001), (x, y - w / 2, zz - t / 2 + 0.001)])
        loft(mb, R, m)
    n = int(round(L / 0.128))
    a = 0.0079
    gone = set()
    if kind == "rota":
        k0 = int(c / L * n)
        gone = set(range(k0 - 2, k0 + 2))
    for k in range(n):
        x = L * (k + 0.5) / n
        if k in gone or (kind != "ok" and r.random() < 0.05):
            if r.random() < 0.6:                             # muñón cortado a segueta
                h = r.uniform(0.10, 0.30)
                loft(mb, [[(x + sx * a, dy(x, z) + sy * a, z) for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0.004, h, h + 0.004)], m)
            continue
        tw = r.normal(0, 0.012)
        top = 1.155 + (0.045 if k % 2 else 0.0)
        R = []
        e = 0.0014
        sq = [(-1, -1 + e / a), (-1 + e / a, -1), (1 - e / a, -1), (1, -1 + e / a), (1, 1 - e / a), (1 - e / a, 1), (-1 + e / a, 1), (-1, 1 - e / a)]
        for z in [0.002, 0.10, 0.35, 0.60, 0.85, 1.0, top]:
            y, zz = dy(x, z), z + dz(x) * z / H
            R.append([(x + sx * a + tw * z * 0.4, y + sy * a, zz) for (sx, sy) in sq])
        y1, z1 = dy(x, top), top + dz(x)
        for (h, wx, wy) in ((0.004, 1.5, 1.4), (0.012, 1.55, 1.45), (0.018, 0.95, 0.9), (0.030, 1.5, 0.8), (0.052, 2.15, 0.62), (0.075, 1.6, 0.5), (0.105, 0.55, 0.32), (0.118, 0.12, 0.12)):    # punta de lanza
            R.append([(x + sx * a * wx + tw * top * 0.4, y1 + sy * a * wy + lean * h, z1 + h) for (sx, sy) in sq])
        loft(mb, R, m)
    ns = max(2, int(round(L / 0.60)))
    for k in range(ns):                                      # pares de volutas entre los dos largueros altos
        x = L * (k + 0.5) / ns
        if any(abs(x - L * (g + 0.5) / n) < 0.10 for g in gone):
            continue
        for s in (-1, 1):
            t = MB()
            solera(t, voluta((x + s * 0.066, 1.0225), 0.052, 0.013, 90, 1.2, 30, s), 0.014, 0.005, m)
            mb.join(t, _T(0, dy(x, 1.02) + 0.012, dz(x) * 0.8))
            t.bm.free()
    for x in (0.0, L):                                       # anclas al pilar
        for z in (0.085, 1.085):
            s = 1 if x == 0 else -1
            bx(mb, (min(x, x - s * 0.02), dy(x, z) - 0.024, z - 0.024), (max(x, x - s * 0.02), dy(x, z) + 0.024, z + 0.024), m, r=0.002)
    return mb


def _tabicon(mb, w, d, z0, z1, seed=0, L=0.24, B=0.12, H=0.062, j=0.010, mat="brick", recess=0.0, bare=None):
    """Núcleo de tabique cuatrapeado w x d. bare(s, z): con él solo se modelan los tabiques que asoman por los manchones."""
    r = rng(seed)
    ref = rr_pts(w, d, 0.016, 4)
    ref = [(p[0] + (q[0] - p[0]) * f / 12, p[1] + (q[1] - p[1]) * f / 12) for p, q in zip(ref, ref[1:] + ref[:1]) for f in range(12)]
    arc = np.r_[0, np.cumsum([math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(ref, ref[1:])])]

    def asoma(M, l, z):
        if bare is None:
            return True
        for (x, y) in ((-l / 2, -B / 2), (0, -B / 2), (l / 2, -B / 2), (-l / 2, B / 2), (0, B / 2), (l / 2, B / 2)):
            p = M @ V((x, y, 0))
            k = min(range(len(ref)), key=lambda i: (ref[i][0] - p.x) ** 2 + (ref[i][1] - p.y) ** 2)
            if math.hypot(ref[k][0] - p.x, ref[k][1] - p.y) < 0.03 and any(bare(arc[k] + a, z + b) for a in (-0.06, 0, 0.06) for b in (-0.05, 0.03, 0.10)):
                return True
        return False
    from .escuela_ruina import brick
    n = int((z1 - z0) / (H + j))
    for k in range(n):
        z = z0 + (H + j) * k + j / 2
        a, b = (w, d) if k % 2 == 0 else (d, w)
        R = _Rz(0 if k % 2 == 0 else 90)
        for s in (-1, 1):                                    # dos sogas corridas y dos tizones al centro
            m = max(1, int(round(a / (L + j))))
            q = a / m
            for i in range(m):
                if not asoma(R @ _T(-a / 2 + q * (i + 0.5), s * (b / 2 - B / 2 - recess), 0), q - j, z):
                    continue
                brick(mb, R @ _T(-a / 2 + q * (i + 0.5), s * (b / 2 - B / 2 - recess), z) @ _Rz(r.uniform(-0.6, 0.6)) @ _T(0, r.uniform(-0.002, 0.002), 0), q - j, B, H, seed=int(r.integers(9999)), mat=mat)
    bx(mb, (-w / 2 + 0.018 + recess, -d / 2 + 0.018 + recess, z0), (w / 2 - 0.018 - recess, d / 2 - 0.018 - recess, z1), "mortar", r=0.002)


def piel(mb, w, d, z0, z1, t, bare, mats, seed=0, r=0.016, du=0.035):
    """Aplanado continuo alrededor de un pilar w x d, con los manchones de `bare(s, z)` caídos hasta el tabique (s = recorrido en planta).
    mats: [(altura, material)]."""
    base = rr_pts(w, d, r, 4)
    P = []
    for i, p in enumerate(base):
        q = base[(i + 1) % len(base)]
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        m = max(1, int(round(L / du)))
        P += [(p[0] + (q[0] - p[0]) * k / m, p[1] + (q[1] - p[1]) * k / m) for k in range(m)]
    n = len(P)
    S = np.r_[0, np.cumsum([math.hypot(P[(i + 1) % n][0] - P[i][0], P[(i + 1) % n][1] - P[i][1]) for i in range(n)])]
    Z = sorted(set(np.round(np.r_[np.linspace(z0, z1, int((z1 - z0) / du) + 1), [m[0] for m in mats[:-1] if z0 < m[0] < z1]], 4)))
    rr = rng(seed)
    g = MB()
    kx, ky = (w - 2 * t) / w, (d - 2 * t) / d
    keep = [[not bare((S[i] + S[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2) for i in range(n)] for j in range(len(Z) - 1)]
    on_edge = lambda i, j: 0 < j < len(Z) - 1 and len({keep[jj][ii % n] for jj in (j - 1, j) for ii in (i - 1, i)}) > 1  # noqa: E731
    out, inn = {}, {}
    for j, z in enumerate(Z):
        for i in range(n):
            e = on_edge(i, j)
            js, jz = (rr.uniform(-0.35, 0.35) * du, rr.uniform(-0.35, 0.35) * du) if e else (0.0, 0.0)
            p, q = V((*P[i], 0)), V((*P[(i + 1) % n], 0))
            u = (q - p).normalized()
            w_ = 0.0016 * nz(S[i] * 3, z * 3, seed)
            o = p + u * js + p.normalized() * w_
            out[j, i] = g.bm.verts.new((o.x, o.y, z + jz))
            e2 = rr.uniform(-0.2, 0.5) * t if e else 0.0
            inn[j, i] = g.bm.verts.new((p.x * kx + u.x * (js + e2), p.y * ky + u.y * (js + e2), z + jz + e2))
    for j in range(len(Z) - 1):
        mt = next(m for (h, m) in mats if (Z[j] + Z[j + 1]) / 2 < h)
        for i in range(n):
            if not keep[j][i]:
                continue
            k = (i + 1) % n
            g.face([out[j, i], out[j, k], out[j + 1, k], out[j + 1, i]], mt)
            for (jj, ii, a, b) in ((j - 1, i, (j, k), (j, i)), (j + 1, i, (j + 1, i), (j + 1, k)), (j, (i - 1) % n, (j, i), (j + 1, i)), (j, k, (j + 1, k), (j, k))):
                if jj < 0 or jj >= len(keep) or not keep[jj][ii]:
                    g.face([out[a], out[b], inn[b], inn[a]], "mortar")
    for q in [v for v in g.bm.verts if not v.link_faces]:
        g.bm.verts.remove(q)
    mb.join(g)
    g.bm.free()


def _capa(mb, w, d, z, h, mat="concrete", over=0.05, seed=0):
    """Remate de pilar en punta de diamante con goterón."""
    a, b = w + 2 * over, d + 2 * over
    R = []
    for (k, zz) in ((-0.030, 0.0), (-0.018, 0.0), (-0.016, 0.006), (-0.008, 0.006), (-0.006, 0.0), (0.0, 0.002), (0.0, h * 0.42), (-0.004, h * 0.47), (-0.012, h * 0.50)):
        R.append([(x, y, z + zz) for (x, y) in rr_pts(a + 2 * k, b + 2 * k, 0.012, 3)])
    R.append([(x * 0.10, y * 0.10, z + h) for (x, y) in rr_pts(a, b, 0.012, 3)])
    loft(mb, R, mat)


def _manchas(w, d, H, seed, n):
    r = rng(seed)
    P = 2 * (w + d)
    B = [(r.uniform(0, P), (0.12 if k == 0 else r.uniform(0.3, H - 0.1)), r.uniform(0.14, 0.42), r.uniform(0.18, 0.55)) for k in range(n)]
    s = r.uniform(0, 40)

    def f(u, z):
        for (a, b, c, e) in B:
            du = min(abs(u - a), P - abs(u - a))
            if math.hypot(du / c, (z - b) / e) < 1 + 0.5 * nz(u * 2.6 + s, z * 2.8, s) + 0.18 * nz(u * 9, z * 8 + s, 1):
                return True
        return False
    return f


def pilar_barda(kind=0, H=2.22):
    """Pilar de 45 x 45 cm de la barda: tabique cuatrapeado, aplanado en dos tonos caído a manchones y remate de concreto. 6 variantes."""
    mb = MB()
    w = 0.45
    n = (1, 2, 3, 2, 1, 4)[kind % 6]
    f = _manchas(w, w, H, 40 + kind, n)
    _tabicon(mb, w - 0.032, w - 0.032, -0.05, H, 60 + kind, bare=f)
    piel(mb, w, w, -0.05, H, 0.020, f, [(0.62, "wall_brick"), (9, "wall_cream")], kind)
    if kind % 6 != 5:
        _capa(mb, w, w, H, 0.15, seed=kind)
    else:                                                    # al más dañado ya le falta el remate
        from .escuela_ruina import brick
        r = rng(kind)
        for k in range(3):
            brick(mb, _T(r.uniform(-0.08, 0.08), r.uniform(-0.1, 0.1), H + 0.001) @ _Rz(r.uniform(0, 180)), cut=(True, k % 2 == 0), seed=k) if k == 0 else None
    return mb


GPX, GPH = 3.28, 3.35                            # eje de los pilares de la entrada (desde el centro) y altura


def pilar_entrada(s=1):
    """Pilar de la entrada, 0,95 x 0,95 x 3,35 m, con zócalo, entrecalle, remate y hombro curvo hacia la barda (s = 1 hacia +X)."""
    mb = MB()
    w, H = 0.95, GPH
    f = _manchas(w, w, H, 71 + s, 6)
    _tabicon(mb, w - 0.044, w - 0.044, -0.05, H, 9 + s, bare=f)
    piel(mb, w, w, -0.05, H, 0.026, f, [(0.95, "wall_brick"), (9, "wall_cream")], 5 + s)
    R = []                                                    # zócalo de piedra artificial
    for (k, z) in ((0.05, -0.05), (0.05, 0.30), (0.042, 0.325), (0.015, 0.345), (0.0, 0.36)):
        R.append([(x, y, z) for (x, y) in rr_pts(w + 2 * k, w + 2 * k, 0.015, 3)])
    loft(mb, R, "concrete")
    for (z, h, k) in ((2.62, 0.055, 0.028), (2.72, 0.03, 0.016)):    # entrecalle
        loft(mb, [[(x, y, zz) for (x, y) in rr_pts(w + 2 * q, w + 2 * q, 0.012, 3)] for (q, zz) in ((k * 0.4, z), (k, z + h * 0.25), (k, z + h * 0.8), (k * 0.5, z + h))], "concrete")
    _capa(mb, w, w, H, 0.24, over=0.075)
    # hombro: muro de 30 cm que baja en cuarto de círculo de 2,45 a 0,95 m
    x0, x1 = w / 2 - 0.03, w / 2 + 1.42
    zt = lambda x: 0.95 + 1.50 * (1 - math.sin(PI / 2 * min(1, (x - x0) / (x1 - x0)))) ** 1.05 if x < x1 else 0.95  # noqa: E731
    X = np.linspace(x0, x1, 34)
    e = 0.012
    ring = lambda x: [(s * x, -0.15 + e, -0.05), (s * x, 0.15 - e, -0.05), (s * x, 0.15, -0.05 + e), (s * x, 0.15, zt(x)), (s * x, -0.15, zt(x)), (s * x, -0.15, -0.05 + e)]  # noqa: E731
    q = MB()
    loft(q, [ring(x) for x in X], "wall_cream")
    lo = q.mi("wall_brick")
    import bmesh
    bmesh.ops.bisect_plane(q.bm, geom=q.bm.verts[:] + q.bm.edges[:] + q.bm.faces[:], plane_co=(0, 0, 0.70), plane_no=(0, 0, 1), dist=1e-5)
    for g in q.bm.faces:
        if g.calc_center_median().z < 0.70:
            g.material_index = lo
    mb.join(q)
    q.bm.free()
    P = [V((s * x, 0, zt(x))) for x in X] + [V((s * (x1 + 0.02), 0, zt(x1)))]
    prof = [(-0.185, 0.0), (0.185, 0.0), (0.186, 0.045), (0.172, 0.062), (0.0, 0.075), (-0.172, 0.062), (-0.186, 0.045)]
    R = []
    for k, p in enumerate(P):
        t = (P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)]).normalized() * s
        n = V((-t.z, 0, t.x)) * (1 if t.x > 0 else -1)
        R.append([p + V((0, 1, 0)) * y + n * z for (y, z) in prof])
    loft(mb, R, "concrete")
    return mb


def arco_entrada(text="CITY PARK", seed=2):
    """Arco de herrería entre los pilares de la entrada (centrado en x = 0; z = 0 en el piso): dos soleras curvas de ángulo, celosía de aros y
    volutas, letras de lámina siguiendo la curva y placas de anclaje; una letra cuelga de un solo perno."""
    mb, m = MB(), "metal_rust"
    a = GPX - 0.46
    rise = 0.92
    R = (a * a + rise * rise) / (2 * rise)
    zc = 3.02 + rise - R
    th = math.asin(a / R)
    H = 0.50
    P = lambda t, r_, y=0.0: V((r_ * math.sin(t), y, zc + r_ * math.cos(t)))  # noqa: E731
    fin = lambda r_: math.asin(a / r_)  # noqa: E731
    for (r0, w) in ((R, 0.050), (R + H, 0.050), (R + H + 0.115, 0.036)):
        for y in ((-0.055, 0.055) if r0 < R + H + 0.1 else (0.0,)):
            solera(mb, [P(t, r0, y) for t in np.linspace(-fin(r0), fin(r0), 72)], w * 0.7, 0.010, m)
    n = 26
    for k in range(n):                                       # travesaños entre las dos caras
        for r0 in (R, R + H):
            t = fin(r0) * (2 * (k + 0.5) / n - 1)
            pipe(mb, [P(t, r0, -0.055), P(t, r0, 0.055)], 0.005, m, 0.0, 12)
        t = fin(R + H + 0.115) * (2 * (k + 0.5) / n - 1)
        c = P(t, R + H + 0.057)
        solera(mb, [c + V((0.049 * math.cos(q), 0, 0.049 * math.sin(q))) for q in np.linspace(0, 2 * PI, 33)[:-1]], 0.016, 0.005, m, closed=True)
    for s in (-1, 1):                                        # remates con voluta y placas al pilar
        for r0 in (R, R + H):
            p = P(s * fin(r0), r0)
            bx(mb, (p.x + s * 0.0 - 0.006, -0.10, p.z - 0.09), (p.x + s * 0.0 + 0.006, 0.10, p.z + 0.09), m, r=0.002)
            for (y, z) in ((-0.075, -0.06), (0.075, -0.06), (0.075, 0.06), (-0.075, 0.06)):
                hexbolt(mb, (p.x - s * 0.006, y, p.z + z), (-s, 0, 0), 0.012)
        bx(mb, (s * a - 0.012, -0.055, P(th, R).z - 0.02), (s * a + 0.012, 0.055, P(fin(R + H), R + H).z + 0.02), m, r=0.003)
    c = P(0, R + H + 0.115)                                  # remate central
    for s in (-1, 1):
        t = MB()
        solera(t, voluta((s * 0.17, 0.115), 0.112, 0.026, -90, 1.35, 44, s), 0.026, 0.007, m)
        mb.join(t, _T(c.x, 0, c.z))
        t.bm.free()
    lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.034, 0.02), (0.018, 0.05), (0.016, 0.09), (0.034, 0.13), (0.040, 0.17), (0.030, 0.22), (0.012, 0.27), (0.004, 0.33), (0.0, 0.335)], m, _T(c.x, 0, c.z - 0.005), 28)
    # letras
    r = rng(seed)
    size = 0.42
    W = []
    for ch in text:
        if ch == " ":
            W.append((None, 0.24))
            continue
        q = MB()
        ce.text(q, ch, size, 0.020, "paint_white", None, align="LEFT", bold=True, res=10)
        co = np.array([v.co[:] for v in q.bm.verts])
        lo, hi = co.min(0), co.max(0)
        W.append((q, hi[0] - lo[0], lo, hi))
    gap = 0.085
    tot = sum(w[1] for w in W) + gap * (len(W) - 1)
    x = -tot / 2
    for k, w in enumerate(W):
        if w[0] is not None:
            q, wd, lo, hi = w
            t = (x + wd / 2) / (R + H / 2)
            drop = k == len(W) - 2
            c = P(t, R + H / 2)
            M = _T(c.x, -0.075, c.z) @ _Ry(math.degrees(t))
            if drop:
                M = M @ _T(wd * 0.3 - 0.012, 0, 0.115) @ _Ry(-7) @ _T(-wd * 0.3, 0, -0.13)
            mb.join(q, M @ _Rx(90) @ _T(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -hi[2] + 0.010) if hi[1] - lo[1] > hi[2] - lo[2] else M @ _T(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -(lo[2] + hi[2]) / 2))
            q.bm.free()
            for sx in (-0.3, 0.3):                           # dos separadores a las soleras
                for (r0) in (R + 0.02, R + H - 0.02):
                    if drop and not (sx > 0 and r0 > R + H / 2):
                        continue
                    p = P(t + sx * wd / R, r0, 0.0)
                    pipe(mb, [p + V((0, -0.060, 0)), p + V((0, -0.066, 0)), P(t + sx * wd / R, R + H / 2 + (0.10 if r0 > R + H / 2 else -0.10), -0.066)], 0.005, m, 0.01, 12)
        x += w[1] + gap
    return mb


# ============================================================================================================ fuente
FR, FB = 3.50, 2.92                              # radio exterior del brocal y radio interior del vaso


def fuente(seed=0):
    """Fuente seca: brocal moldurado de 7 m con golpes, vaso con azulejo y fondo de concreto hundido, y pedestal de dos tazones (el alto, roto)."""
    mb = MB()
    rr = rng(seed)
    hits = []
    for _ in range(30):                                      # cada golpe es un hueco convexo de caras planas centrado en la arista
        hw, dep = rr.uniform(0.09, 0.36), rr.uniform(0.018, 0.075)
        pl = [(math.cos(f), math.sin(f), rr.uniform(0.7, 1.0), rr.uniform(0.28, 0.62)) for f in np.linspace(0, 2 * PI, 9)[:-1] + rr.uniform(-0.3, 0.3, 8)]
        hits.append((rr.uniform(0, 360), hw, dep, rr.uniform(-0.12, 0.12), rr.uniform(-0.25, 0.25), pl, 1 if rr.random() < 0.65 else -1))
    prof = [(FR + 0.10, -0.08), (FR + 0.10, 0.10), (FR + 0.092, 0.118), (FR + 0.02, 0.128), (FR, 0.145), (FR - 0.02, 0.36), (FR - 0.012, 0.385), (FR + 0.02, 0.405), (FR + 0.045, 0.418), (FR + 0.055, 0.44), (FR + 0.055, 0.500), (FR + 0.045, 0.522),
            (FR + 0.02, 0.530), (FR - 0.24, 0.5328), (FB + 0.02, 0.536), (FB - 0.025, 0.528), (FB - 0.036, 0.510), (FB - 0.036, 0.462), (FB - 0.025, 0.445), (FB, 0.440), (FB, 0.02), (FB - 0.03, 0.0)]
    mats = ["concrete"] * 4 + ["wall_brick"] * 1 + ["concrete"] * 14 + ["tile"] + ["concrete"]
    N = 1320
    p2, m2 = [prof[0]], []
    for (p0, p1, mt) in zip(prof[:-1], prof[1:], mats):       # perfil denso donde hay golpes
        n = max(1, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / (0.014 if min(p0[1], p1[1]) > 0.40 and (p0[0] > FR - 0.30 or p0[0] < FB + 0.05) else 0.10)))
        p2 += [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(1, n + 1)]
        m2 += [mt] * n
    prof, mats = p2, m2
    S = [0.0]
    for p0, p1 in zip(prof[:-1], prof[1:]):
        S.append(S[-1] + math.hypot(p1[0] - p0[0], p1[1] - p0[1]))
    aris = {1: min(range(len(prof)), key=lambda i: math.hypot(prof[i][0] - FR - 0.05, prof[i][1] - 0.515)), -1: min(range(len(prof)), key=lambda i: math.hypot(prof[i][0] - FB + 0.03, prof[i][1] - 0.520))}
    t = MB()
    R = []
    for ip, (r, z) in enumerate(prof):
        ring = []
        for k in range(N):
            a = 2 * PI * k / N
            dr = dz = 0.0
            if z > 0.40:
                for (c, hw, dep, gx, gh, pl, la) in hits:
                    x_ = ((math.degrees(a) - c + 180) % 360 - 180) * math.radians(1) * FR
                    h_ = (S[ip] - S[aris[la]]) * 2.2
                    if abs(x_) < hw * 1.3 and abs(h_) < hw * 1.3:
                        x_, h_ = x_ + 0.018 * nz(a * 30, S[ip] * 11, c), h_ + 0.018 * nz(a * 34, S[ip] * 12, c + 5)
                        d = min([dep + gx * x_ + gh * h_ * 0.3] + [e * (hw * ro - (x_ * ca + h_ * sa)) for (ca, sa, ro, e) in pl])
                        if d > 0:
                            d += min(d, 0.012) * 0.4 * nz(a * 110, S[ip] * 34, c)
                            dz -= d * 0.75
                            dr -= la * d * 0.65
            q = r + dr + 0.003 * nz(a * 6, z * 3, 2)
            ring.append((q * math.cos(a), q * math.sin(a), z + dz + 0.002 * nz(a * 4, r, 1)))
        R.append(ring)
    loft(t, R, mats, cap0=False, cap1=False)
    # fondo: hoja radial con pendiente a la coladera
    last = R[-1]
    prev = last
    for f in (0.82, 0.6, 0.38, 0.165):
        ring = [(p[0] * f, p[1] * f, -0.055 * (1 - f) + 0.006 * nz(p[0] * f * 1.3, p[1] * f * 1.3, 4)) for p in last]
        loft(t, [prev, ring], "slab_worn", cap0=False, cap1=False)
        prev = ring
    t.poly(prev, "slab_worn")
    mb.join(t)
    t.bm.free()
    # pedestal
    lathe(mb, [(0.62, -0.06), (0.62, 0.06), (0.605, 0.08), (0.52, 0.09), (0.50, 0.11), (0.47, 0.16), (0.36, 0.21), (0.30, 0.24), (0.285, 0.27), (0.31, 0.29), (0.31, 0.32), (0.27, 0.34), (0.215, 0.40), (0.19, 0.50), (0.20, 0.60),
               (0.235, 0.70), (0.25, 0.74), (0.235, 0.78), (0.21, 0.80), (0.0, 0.80)], "concrete", None, 64)
    for k in range(12):                                      # gajos del balaustre
        a = 2 * PI * k / 12
        P = [V((q * math.cos(a), q * math.sin(a), z)) for (q, z) in ((0.268, 0.345), (0.217, 0.40), (0.193, 0.50), (0.203, 0.60), (0.236, 0.69))]
        t = MB()
        t.tube(P, 0.030, seg=16, mat="concrete", radii=[0.020, 0.030, 0.028, 0.032, 0.022])
        mb.join(t)
        t.bm.free()

    def tazon(rad, z, M, bite=None, seg=144, mat="concrete"):
        """Tazón gallonado con labio; bite = (ángulo, medio ancho, fondo) del pedazo que se desprendió."""
        P = [(0.0, -0.02), (0.20, 0.0), (rad * 0.55, 0.045), (rad * 0.85, 0.115), (rad * 0.98, 0.185), (rad * 1.0, 0.205), (rad * 1.005, 0.222), (rad * 0.985, 0.236), (rad * 0.94, 0.238), (rad * 0.915, 0.225), (rad * 0.80, 0.150), (rad * 0.5, 0.085),
             (0.16, 0.055), (0.0, 0.050)]
        t = MB()
        Rr = []
        for i, (q, zz) in enumerate(P):
            if q == 0.0:
                Rr.append([V((0, 0, z + zz))] * seg)
                continue
            ring = []
            for k in range(seg):
                a = 2 * PI * k / seg
                g = 0.0
                if 1 < i < 5:
                    g = 0.018 * abs(math.sin(a * 12)) ** 0.6 * (q / rad)
                r_, z_ = q - g, z + zz
                if bite:
                    u = abs((math.degrees(a) - bite[0] + 180) % 360 - 180) / bite[1]
                    if u < 1:
                        lim = rad * (1 - bite[2] * (1 - u * u) ** 0.5 * (1 + 0.16 * nz(a * 9, 0, 3) + 0.05 * nz(a * 31, 0, 3)))
                        if r_ > lim:
                            r_ = lim + (0.012 - 0.005 * abs(i - 5)) * (0.5 + nz(a * 22, i * 0.7, 1)) - 0.012 * (i > 7)
                            z_ = z + min(zz, 0.045 + 0.19 * (lim / rad - 0.5) + (0.05 if i > 6 else 0.0)) + 0.004 * nz(a * 26, 0, 5)
                ring.append(V((r_ * math.cos(a), r_ * math.sin(a), z_)))
            Rr.append(ring)
        for i in range(len(Rr) - 1):
            for k in range(seg):
                kk = (k + 1) % seg
                q = [Rr[i][k], Rr[i][kk], Rr[i + 1][kk], Rr[i + 1][k]]
                if i == 0:
                    q = [Rr[0][0], Rr[1][kk], Rr[1][k]]
                elif i == len(Rr) - 2:
                    q = [Rr[i][k], Rr[i][kk], Rr[-1][0]]
                t.poly(q, mat)
        import bmesh
        bmesh.ops.remove_doubles(t.bm, verts=t.bm.verts[:], dist=1e-5)
        mb.join(t, M)
        t.bm.free()
    tazon(1.02, 0.80, Matrix.Identity(4), (205, 38, 0.34))
    lathe(mb, [(0.0, 0.84), (0.20, 0.845), (0.20, 0.885), (0.185, 0.90), (0.12, 0.93), (0.095, 0.99), (0.10, 1.10), (0.135, 1.20), (0.145, 1.235), (0.125, 1.262), (0.105, 1.29), (0.0, 1.29)], "concrete", None, 48)
    for (x, y) in ((0.045, 0.02), (-0.035, 0.03), (0.0, -0.045)):    # del segundo tazón quedan las varillas y el tubo del chorro
        pipe(mb, [(x, y, 1.27), (x * 1.3, y * 1.3, 1.42), (x * 2.6, y * 2.4 + 0.02, 1.53)], 0.0048, "metal_rust", 0.04, 12)
    pipe(mb, [(0, 0, 1.25), (0.004, 0, 1.44)], 0.0135, "galvanized", 0.0, 20)
    tazon(0.52, 0.0, _T(-1.62, 1.22, 0.015) @ _Rz(40) @ _Rx(204) @ _T(0, 0, -0.238), (100, 60, 0.45), 96)     # el tazón alto, volcado en el fondo
    return mb


# ============================================================================================================ farol, banca, mesa, bote
def farol(seed=0, state="ok"):
    """Farol de parque de 3,45 m: basa fundida con registro, fuste estriado, travesaño para escalera y linterna de seis vidrios.
    state: ok | roto (sin vidrios ni foco) | chueco (linterna vencida)."""
    mb, m = MB(), "locker_green"
    r = rng(seed)
    lathe(mb, [(0.0, 0.0), (0.215, 0.0), (0.218, 0.012), (0.218, 0.045), (0.205, 0.058), (0.175, 0.064), (0.170, 0.085), (0.176, 0.105), (0.170, 0.125), (0.150, 0.135), (0.140, 0.150), (0.118, 0.156), (0.110, 0.600), (0.130, 0.606), (0.142, 0.635),
               (0.142, 0.655), (0.128, 0.672), (0.095, 0.685), (0.078, 0.72), (0.070, 0.78), (0.0, 0.78)], m, None, 56)
    estriada(mb, 0.150, 0.605, 0.139, 0.121, 16, 0.010, m, ends=0.05)      # tambor acanalado de la basa
    q = MB()                                                 # registro con marco, bisagra y tornillo
    loft(q, [[(x * w, -y, 0.31 + z * h) for (x, z) in rr_pts(1, 1, 0.16, 5)] for (y, w, h) in ((0.112, 0.110, 0.255), (0.1470, 0.110, 0.255), (0.1505, 0.103, 0.248), (0.1505, 0.088, 0.233), (0.1465, 0.086, 0.231))], m, cap1=False)
    loft(q, [[(x * w, -y, 0.31 + z * h) for (x, z) in rr_pts(1, 1, 0.14, 5)] for (y, w, h) in ((0.140, 0.083, 0.228), (0.1478, 0.083, 0.228), (0.1490, 0.080, 0.225))], "metal_rust")
    mb.join(q)
    q.bm.free()
    for z in (0.235, 0.385):
        pipe(mb, [(-0.047, -0.1505, z - 0.018), (-0.047, -0.1505, z + 0.018)], 0.0055, m, 0.0, 16)
    hexbolt(mb, (0.026, -0.149, 0.31), (0, -1, 0), 0.007)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        hexbolt(mb, (0.193 * math.cos(a), 0.193 * math.sin(a), 0.052), (0, 0, 1), 0.014)
    estriada(mb, 0.775, 2.62, 0.060, 0.043, 12, 0.007, m, ends=0.06)
    lathe(mb, [(0.0, 2.615), (0.045, 2.615), (0.060, 2.63), (0.064, 2.645), (0.060, 2.66), (0.045, 2.67), (0.040, 2.70), (0.038, 2.80), (0.055, 2.815), (0.055, 2.835), (0.038, 2.85), (0.036, 2.90), (0.0, 2.90)], m, None, 40)
    for s in (-1, 1):                                        # travesaño
        lathe(mb, [(0.0, 0.0), (0.011, 0.0), (0.011, 0.20), (0.014, 0.205), (0.022, 0.222), (0.024, 0.236), (0.020, 0.250), (0.010, 0.260), (0.0, 0.262)], m, _T(s * 0.03, 0, 2.74) @ _Ry(90 * s), 24)
    top = MB()
    q = MB()
    lathe(top, [(0.0, 0.0), (0.040, 0.0), (0.050, 0.015), (0.050, 0.03), (0.075, 0.05), (0.105, 0.06), (0.110, 0.07), (0.0, 0.07)], m, None, 36)
    hx = lambda R, z: [(R * math.cos(PI / 3 * k), R * math.sin(PI / 3 * k), z) for k in range(6)]  # noqa: E731
    z0, z1, r0, r1 = 0.075, 0.44, 0.108, 0.180
    loft(top, [hx(r0 + 0.012, z0 - 0.012), hx(r0 + 0.016, z0 - 0.006), hx(r0 + 0.016, z0 + 0.008), hx(r0 + 0.010, z0 + 0.012)], m)
    for (z, w) in ((z1, 0.012),):
        A, B = [V(p) for p in hx(r1 + 0.004, z)], [V(p) for p in hx(r1 + 0.004, z)]
        for k in range(6):
            perfil(top, A[k], B[(k + 1) % 6], [(-0.005, -0.008), (0.005, -0.008), (0.005, 0.008), (-0.005, 0.008)], m)
    for k in range(6):
        a, b = V(hx(r0 + 0.006, z0)[k]), V(hx(r1 + 0.004, z1)[k])
        out = V((math.cos(PI / 3 * k), math.sin(PI / 3 * k), 0))
        perfil(top, a, b, [(-0.006, -0.005), (0.006, -0.005), (0.007, 0.0), (0.004, 0.005), (-0.004, 0.005), (-0.007, 0.0)], m, up=out)
        if state != "roto" and r.random() < 0.62:            # vidrios que quedan
            c = [V(hx(r0 + 0.002, z0 + 0.012)[k]), V(hx(r0 + 0.002, z0 + 0.012)[(k + 1) % 6]), V(hx(r1 - 0.001, z1 - 0.008)[(k + 1) % 6]), V(hx(r1 - 0.001, z1 - 0.008)[k])]
            n = (c[1] - c[0]).cross(c[3] - c[0]).normalized() * 0.003
            loft(top, [[p for p in c], [p - n for p in c]], "glass")
    lathe(top, [(0.196, z1 + 0.004), (0.232, z1 - 0.004), (0.236, z1 + 0.004), (0.225, z1 + 0.018), (0.170, z1 + 0.060), (0.110, z1 + 0.115), (0.072, z1 + 0.165), (0.066, z1 + 0.175), (0.074, z1 + 0.185), (0.074, z1 + 0.200), (0.050, z1 + 0.215), (0.030, z1 + 0.235),
                (0.020, z1 + 0.262), (0.026, z1 + 0.280), (0.022, z1 + 0.298), (0.008, z1 + 0.318), (0.0, z1 + 0.320)], m, None, 48)
    lathe(top, [(0.0, 0.068), (0.022, 0.068), (0.022, 0.12), (0.018, 0.125), (0.0, 0.125)], "enamel", None, 24)
    if state == "ok":
        lathe(top, [(0.0, 0.12), (0.013, 0.12), (0.014, 0.145), (0.028, 0.175), (0.033, 0.200), (0.030, 0.222), (0.018, 0.238), (0.0, 0.243)], "glass", None, 24)
    mb.join(top, _T(0, 0, 2.895) @ (_T(0.02, 0, 0.01) @ _Rx(-9) @ _Ry(24) if state == "chueco" else _Rx(float(r.uniform(-1.5, 1.5)))))
    top.bm.free()
    q.bm.free()
    return mb


def banca(seed=0, L=1.80, missing=()):
    """Banca de parque: dos costados de fierro fundido con descansabrazos de voluta y nueve tablillas de madera con tornillo de carro."""
    mb, m = MB(), "metal_rust"
    r = rng(seed)
    X = (0.16, L / 2, L - 0.16)
    # línea de asiento y respaldo (y, z), y = 0 al frente
    ST = [(0.045, 0.425), (0.125, 0.432), (0.205, 0.428), (0.285, 0.420), (0.365, 0.415), (0.440, 0.500), (0.462, 0.590), (0.484, 0.680), (0.506, 0.770)]
    AN = [18, 3, -4, -5, -8, 76, 76, 76, 76]
    for x in X:
        lat = x != L / 2
        w = 0.042
        seat = fillet([V((x, -0.005, 0.385)), V((x, 0.06, 0.412)), V((x, 0.20, 0.413)), V((x, 0.385, 0.398)), V((x, 0.425, 0.470)), V((x, 0.525, 0.830))], 0.05, 6)
        solera(mb, seat, w, 0.013, m, normal=(1, 0, 0))
        front = [V((x, 0.012, 0.398)), V((x, 0.020, 0.33)), V((x, -0.010, 0.22)), V((x, 0.015, 0.10)), V((x, -0.018, 0.012))]
        back = [V((x, 0.375, 0.398)), V((x, 0.385, 0.30)), V((x, 0.430, 0.17)), V((x, 0.490, 0.06)), V((x, 0.520, 0.012))]
        for P in (front, back):
            t = MB()
            Q = fillet(P, 0.06, 5)
            t.tube(Q, 0.017, seg=16, mat=m, radii=[0.021 - 0.006 * math.sin(PI * k / (len(Q) - 1)) for k in range(len(Q))])
            mb.join(t)
            t.bm.free()
            p = P[-1]
            bx(mb, (x - 0.045, p.y - 0.040, 0.0), (x + 0.045, p.y + 0.040, 0.014), m, r=0.004)
            for s in (-1, 1):
                hexbolt(mb, (x + s * 0.030, p.y, 0.014), (0, 0, 1), 0.009)
        solera(mb, [V((x, 0.012, 0.215)), V((x, 0.10, 0.275)), V((x, 0.20, 0.292)), V((x, 0.30, 0.275)), V((x, 0.418, 0.195))], 0.026, 0.010, m, normal=(1, 0, 0))
        for s in (-1, 1):                                    # volutas entre patas
            P = [V((x, 0.20 + p[0], 0.345 + p[2])) for p in voluta((s * 0.092, 0.0), 0.048, 0.012, 90, 1.2, 30, s)]
            solera(mb, P, 0.020, 0.008, m, normal=(1, 0, 0))
        if lat:                                              # descansabrazos
            P = [V((x, 0.505, 0.655)), V((x, 0.40, 0.668)), V((x, 0.22, 0.655)), V((x, 0.075, 0.640))]
            sp = [V((x, 0.075 + p[0], 0.590 + p[2])) for p in voluta((0.0, 0.0), 0.050, 0.013, 90, 1.15, 30, 1)]
            Q = fillet(P, 0.10, 6) + sp[1:]
            t = MB()
            t.tube(Q, 0.013, seg=14, mat=m, radii=[0.016 - 0.007 * k / (len(Q) - 1) for k in range(len(Q))])
            mb.join(t)
            t.bm.free()
            pipe(mb, [V((x, 0.040, 0.560)), V((x, 0.020, 0.50)), V((x, 0.014, 0.405))], 0.011, m, 0.03, 16)
    for k, ((y, z), a) in enumerate(zip(ST, AN)):
        if k in missing:
            continue
        sag = r.uniform(0.002, 0.008)
        an = math.radians(a)
        n = V((0, -math.sin(an), math.cos(an)))
        wood(mb, (r.uniform(-0.006, 0.006), y, z + 0.004 - sag * 0.3), (L + r.uniform(-0.006, 0.006), y, z + 0.004), 0.066, 0.026, "wood_worn" if r.random() < 0.7 else "wood_grey", up=tuple(n), seed=seed * 20 + k)
        for x in X:
            p = V((x, y, z + 0.004)) + n * 0.0135
            lathe(mb, [(0.0, 0.0038), (0.005, 0.0034), (0.0085, 0.0018), (0.0098, 0.0), (0.0, -0.001)], "metal_rust", frame(p, *(lambda e: (V((1, 0, 0)), n.cross(V((1, 0, 0))), n))(0)), 20)
    return mb


def mesa_picnic(seed=0, L=1.83):
    """Mesa de día de campo: cubierta de cinco tablones y dos bancas corridas sobre dos caballetes en A atornillados."""
    mb = MB()
    r = rng(seed)
    for k in range(5):
        y = -0.305 + 0.1525 * k
        wood(mb, (-L / 2 + r.uniform(-0.012, 0.012), y, 0.740), (L / 2 + r.uniform(-0.012, 0.012), y, 0.740 + r.uniform(-0.003, 0.003)), 0.139, 0.038, "wood_grey" if k % 3 else "wood_worn", seed=seed * 30 + k)
    for s in (-1, 1):
        for k in range(2):
            y = s * (0.600 + 0.1525 * k)
            wood(mb, (-L / 2 + r.uniform(-0.012, 0.012), y, 0.425), (L / 2 + r.uniform(-0.012, 0.012), y, 0.425), 0.139, 0.038, "wood_grey", seed=seed * 30 + 10 + k + (s > 0) * 3)
    for sx in (-1, 1):
        x = sx * (L / 2 - 0.30)
        wood(mb, (x, -0.355, 0.677), (x, 0.355, 0.677), 0.038, 0.089, "wood_grey", seed=seed * 30 + 21)
        xo = x + sx * 0.0385
        wood(mb, (xo, -0.745, 0.3615), (xo, 0.745, 0.3615), 0.038, 0.089, "wood_grey", seed=seed * 30 + 22)
        for s in (-1, 1):
            wood(mb, (x, s * 0.665, 0.016), (x, s * 0.235, 0.632), 0.038, 0.089, "wood_grey", up=(0, s * 0.82, 0.57), seed=seed * 30 + 24 + s)
            for (y, z, xx) in ((s * 0.425, 0.362, xo + sx * 0.019), (s * 0.250, 0.668, x + sx * 0.019)):
                hexbolt(mb, (xx, y, z), (sx, 0, 0), 0.010, "galvanized")
        wood(mb, (x - sx * 0.035, 0.0, 0.42), (x - sx * 0.42, 0.0, 0.700), 0.089, 0.038, "wood_grey", up=(sx * 0.6, 0, 0.8), seed=seed * 30 + 27)
    for sx in (-1, 0, 1):                                    # clavos
        for k in range(5):
            for d in (-0.035, 0.035):
                disc(mb, (sx * (L / 2 - 0.30) + r.uniform(-0.008, 0.008), -0.305 + 0.1525 * k + d, 0.7588), (0, 0, 1), 0.0045, 0.0012, "metal_rust", 14, 0.0005) if sx else None
    return mb


def bote(seed=0, state="ok"):
    """Bote de basura de parque: canasta de soleras rolada sobre poste, con aro, forro de lámina y tapa de domo. state: ok | tirado (sin tapa)."""
    mb, m = MB(), "locker_green"
    r = rng(seed)
    n = 26
    for k in range(n):
        a = 2 * PI * k / n
        if state != "ok" and k in (4, 5, 11):
            continue
        q = lambda R, z: V((R * math.cos(a), R * math.sin(a), z))  # noqa: E731,B023
        P = [q(0.10, 0.092), q(0.20, 0.095), q(0.232, 0.13), q(0.240, 0.45), q(0.255, 0.74), q(0.285, 0.82), q(0.300, 0.83)]
        solera(mb, fillet(P, 0.03, 4), 0.026, 0.005, m, normal=(-math.sin(a), math.cos(a), 0))
    for (R, z, w) in ((0.2445, 0.30, 0.025), (0.2535, 0.62, 0.025), (0.302, 0.835, 0.03)):
        t = MB()
        t.sweep([(-0.003, -w / 2), (0.003, -w / 2), (0.003, w / 2), (-0.003, w / 2)], [(R * math.cos(2 * PI * k / 64), R * math.sin(2 * PI * k / 64), z) for k in range(64)], m, closed_path=True)
        mb.join(t)
        t.bm.free()
    disc(mb, (0, 0, 0.082), (0, 0, 1), 0.13, 0.008, m, 32)
    disc(mb, (0, 0, 0.0), (0, 0, 1), 0.10, 0.010, m, 32)
    pipe(mb, [(0, 0, 0.008), (0, 0, 0.084)], 0.030, m, 0.0, 24)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        hexbolt(mb, (0.078 * math.cos(a), 0.078 * math.sin(a), 0.010), (0, 0, 1), 0.009)
    lathe(mb, [(0.0, 0.105), (0.205, 0.105), (0.210, 0.115), (0.228, 0.74), (0.232, 0.745), (0.226, 0.745), (0.206, 0.12), (0.0, 0.112)], "metal_rust", None, 48)    # forro
    if state == "ok":
        lathe(mb, [(0.315, 1.02), (0.322, 1.015), (0.326, 1.025), (0.318, 1.050), (0.27, 1.095), (0.17, 1.135), (0.05, 1.150), (0.022, 1.155), (0.030, 1.175), (0.020, 1.192), (0.0, 1.196)], m, None, 56)
        for k in range(3):
            a = 2 * PI * k / 3 + 0.3
            pipe(mb, [V((0.300 * math.cos(a), 0.300 * math.sin(a), 0.80)), V((0.300 * math.cos(a), 0.300 * math.sin(a), 1.045))], 0.008, m, 0.0, 16)
    return mb
