"""parque_juegos.py — juegos infantiles y deportivos del parque PAR_1, ya acondicionados por la banda: columpio, resbaladilla, domo trepador con
su forro de cobijas, volantín, resorte, tablero de básquet, blancos de tiro.

Cada función devuelve un MB en metros, apoyado en z = 0 y con el frente a -Y, salvo que se indique otra cosa.
Medidas (fuentes en ESTADO.md, PAR_1): columpio de tripiés de 2,44 m con tubo de 2-3/8"; resbaladilla de piso a 2,44 m con canal de 0,51 m; volantín de
2,44 m con cubierta a 0,30 m y asideros de 1-5/8"; domo de 4,6 m; tablero de 1,80 x 1,05 m con el aro a 3,05 m.
"""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

from . import clinic_equipo as ce
from . import port as po
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts
from .escuela_campo import wood
from .escuela_mob import fillet, pipe, surf
from .parque import angulo, lathe, nz, perfil, rasga, solera, suaviza

PI = math.pi
V = Vector


def cadena(mb, a, b, link=0.034, wire=0.0025, sag=0.0, mat="galvanized"):
    a, b = V(a), V(b)
    n = 12 if sag else 1
    ce.chain(mb, [a.lerp(b, k / n) - V((0, 0, sag * math.sin(PI * k / n))) for k in range(n + 1)], link, wire, mat)


# ============================================================================================================ columpio
def columpio(seed=0, bays=2, L=2.45, H=2.44, asientos=((0, 0, "ok"), (0, 1, "colgado"))):
    """Columpio de tripiés: cabezal y patas de 2-3/8", coples, colgadores con buje, cadena galvanizada y asientos de banda de hule.
    asientos: (claro, lugar, estado); estado ok | colgado (solo una cadena) ."""
    mb = MB()
    r = rng(seed)
    R, m = 0.0302, "paint_yellow"
    W = bays * L
    z = H - R
    pipe(mb, [(-W / 2 - 0.10, 0, z), (W / 2 + 0.10, 0, z)], R, m, 0.0, 28)
    for s in (-1, 1):
        lathe(mb, [(0.0, 0.0), (R, 0.0), (R + 0.002, 0.004), (R * 0.7, 0.016), (0.0, 0.021)], m, _T(s * (W / 2 + 0.10), 0, z) @ _Ry(90 * s), 28)
    for k in range(bays + 1):
        x = -W / 2 + L * k
        bx(mb, (x - 0.075, -0.046, z - 0.046), (x + 0.075, 0.046, z + 0.046), m, r=0.018, seg=4)       # cople fundido
        for q in (-0.05, 0.05):
            hexbolt(mb, (x + q, -0.046, z), (0, -1, 0), 0.010)
        out = -1 if k == 0 else (1 if k == bays else 0)
        F = [(x + out * 0.0, -1.02), (x + out * 0.0, 1.02)] + ([(x + out * 0.95, 0.0)] if out else [])
        for (fx, fy) in F:
            d = (V((fx, fy, -0.02)) - V((x, 0, z))).normalized()
            p0 = V((x, 0, z)) + d * 0.03
            pipe(mb, [p0, V((fx, fy, -0.02))], R * 0.985, m, 0.0, 28)
            q = V((x, 0, z)) + d * 0.065                     # boquilla del cople
            ax = frame(q, *(lambda e: (e, d.cross(e), d))(d.orthogonal().normalized()))
            lathe(mb, [(0.0, -0.02), (0.039, -0.02), (0.041, 0.0), (0.041, 0.085), (0.037, 0.092), (0.0, 0.092)], m, ax, 28)
            lathe(mb, [(0.0, -0.03), (0.17, -0.03), (0.17, 0.004), (0.15, 0.018), (0.06, 0.034), (0.0, 0.036)], "concrete", _T(fx, fy, 0) @ _Rz(float(r.uniform(0, 90))), 40)
    for (b, j, st) in asientos:
        cx = -W / 2 + L * (b + 0.5) + (-0.55 + 1.10 * j)
        P = []
        for s in (-1, 1):
            x = cx + s * 0.24
            t = MB()                                          # abrazadera del colgador
            solera(t, [(0.0, 0, 0)] and [((R + 0.003) * math.cos(a), 0, (R + 0.003) * math.sin(a)) for a in np.linspace(-PI * 0.45, PI * 1.45, 34)], 0.038, 0.005, "galvanized")
            mb.join(t, _T(x, 0, z) @ _Rz(90))
            t.bm.free()
            bx(mb, (x - 0.019, -0.006, z - R - 0.052), (x + 0.019, 0.006, z - R - 0.002), "galvanized", r=0.003)
            pipe(mb, [(x, -0.013, z - R - 0.036), (x, 0.013, z - R - 0.036)], 0.007, "steel", 0.0, 16)
            P.append(V((x, 0, z - R - 0.044)))
        if st == "ok":
            sw = V((0, 0.03, 0))
            Q = [V((cx - 0.215, 0, 0.60)) + sw, V((cx + 0.215, 0, 0.60)) + sw]
            for p, q in zip(P, Q):
                cadena(mb, p, q)
            c = 0.60 - 0.02
            fn = lambda u, v: ((u - 0.5) * 0.43, (v - 0.5) * 0.150 * (1 - 0.25 * abs(2 * u - 1) ** 4), -0.105 * (1 - (2 * u - 1) ** 2) ** 0.8 + 0.006 * (2 * v - 1) ** 2)  # noqa: E731
            surf(mb, fn, 30, 10, "rubber", _T(cx, 0.03, c), thick=0.010)
            for s in (-1, 1):                                # triángulos y remaches
                x = cx + s * 0.215
                ce.loop_tube(mb, fillet([V((x, 0.03, 0.612)), V((x, -0.025, 0.572)), V((x, 0.085, 0.572))], 0.008, 4), 0.0035, 12, "galvanized")
        else:
            i = int(r.integers(2))
            p = P[i]
            q = p - V((0, 0, p.z - 0.66))
            cadena(mb, p, q)
            fn = lambda u, v: ((v - 0.5) * 0.15, 0.030 * math.sin(u * 5) - 0.01, -0.43 * u)  # noqa: E731
            surf(mb, fn, 30, 10, "rubber", _T(q.x, 0, 0.635) @ _Rz(float(r.uniform(20, 70))), thick=0.010)
            cadena(mb, V((q.x + 0.004, 0.02, 0.21)), V((q.x + 0.10, 0.05, 0.03)), sag=0.05)
            p = P[1 - i]
            cadena(mb, p, p - V((0, 0, 0.42)))
    return mb


def tasajo(seed=0, L=2.0, n=13, cuerda=True):
    """Mecate con carne puesta a secar: tiras colgadas con gancho de alambre, torcidas y de distinto largo (x = 0..L, z = 0 en el mecate)."""
    mb = MB()
    r = rng(seed)
    sg = lambda x: -0.05 * math.sin(PI * x / L)  # noqa: E731
    if cuerda:
        t = MB()
        t.tube([(x, 0, sg(x)) for x in np.linspace(0, L, 26)], 0.0042, seg=12, mat="burlap")
        mb.join(t)
        t.bm.free()
    for k in range(n):
        x = L * (k + 0.5 + r.uniform(-0.2, 0.2)) / n
        h, w, e = r.uniform(0.20, 0.44), r.uniform(0.045, 0.085), r.uniform(0.008, 0.014)
        a0, tw, ph, bw = r.uniform(0, 180), r.uniform(-75, 75), r.uniform(0, 60), r.uniform(0.01, 0.035)

        def pt(f, j, m=22):
            """Sección de la tira: orillas desgarradas, fibras a lo largo y enroscado al secarse."""
            q = 2 * PI * j / m
            c, s_ = math.cos(q), math.sin(q)
            lado_ = 1 if c > 0 else -1
            ww = w / 2 * min(1.0, 0.45 + 5 * f, 0.35 + 6 * (1 - f)) * (1 + 0.30 * nz(f * 7, lado_ * 3, ph) + 0.16 * nz(f * 23, lado_ * 5, ph))
            u = ww * math.copysign(abs(c) ** 0.55, c)
            v = e / 2 * math.copysign(abs(s_) ** 0.75, s_) * (1 + 0.45 * nz(u * 160, f * 5, ph)) + 14 * bw * u * u * math.sin(f * 5 + ph) + 0.10 * u * math.sin(f * 11 + ph)
            a = math.radians(a0 + tw * f)
            return (x + u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a) + bw * math.sin(f * 3 + ph) * f, sg(x) - 0.045 - h * f - 0.010 * nz(u * 60, 0, ph) * (f > 0.9))
        t = MB()
        with t.soft():
            loft(t, [[pt(i / 34, j) for j in range(22)] for i in range(35)], "wood_red")
        mb.join(t)
        t.bm.free()
        t = MB()
        z0 = sg(x)
        t.tube(suaviza([(x, 0.006, z0 - 0.008), (x, 0.007, z0 + 0.004), (x, 0.0, z0 + 0.010), (x, -0.007, z0 + 0.003), (x, -0.004, z0 - 0.025), (x, 0.0, z0 - 0.045), (x, 0.008, z0 - 0.066), (x, 0.014, z0 - 0.056)], 4, 170), 0.0014, seg=12, mat="steel")
        mb.join(t)
        t.bm.free()
    return mb


# ============================================================================================================ resbaladilla
def resbaladilla(seed=0, H=2.35):
    """Resbaladilla suelta: canal de lámina con costados rolados y joroba, escalera de peldaños de tubo con zancas dobles, plataforma y arcos de mano.
    La escalera queda en -Y y el canal baja hacia +Y (salida en y = 4,1)."""
    mb = MB()
    r = rng(seed)
    m, ch = "paint_yellow", "metal_rust"
    yp0, yp1 = -0.34, 0.0
    # canal: línea de fondo (y, z)
    C = suaviza([(0.0, H), (0.18, H - 0.03), (0.55, H - 0.30), (1.30, H - 0.93), (1.95, H - 1.34), (2.55, H - 1.70), (3.15, 0.46), (3.60, 0.35), (4.02, 0.33), (4.10, 0.30)], 7, 170)
    S = [0.0]
    for a, b in zip(C[:-1], C[1:]):
        S.append(S[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    w = 0.255
    sec = [(-w - 0.040, 0.150), (-w - 0.046, 0.158), (-w - 0.040, 0.176), (-w - 0.018, 0.182), (-w - 0.003, 0.172), (-w, 0.155), (-w, 0.045), (-w + 0.012, 0.016), (-w + 0.045, 0.0), (0.0, -0.003)]
    sec = sec + [(-x, z) for (x, z) in reversed(sec[:-1])]
    dent = [(r.uniform(0.5, S[-1] - 0.5), r.uniform(-0.16, 0.16), r.uniform(0.07, 0.14), r.uniform(0.004, 0.013)) for _ in range(7)]
    hole = (S[-1] * 0.70, 0.10)                               # picadura de óxido

    def pt(i, x, z, off=0.0):
        a, b = C[max(i - 1, 0)], C[min(i + 1, len(C) - 1)]
        d = V((0, b[0] - a[0], b[1] - a[1])).normalized()
        n = V((0, -d.z, d.y))
        z_ = z + off
        for (s0, x0, q, dp) in dent:
            z_ -= dp * math.exp(-((S[i] - s0) / q) ** 2 - ((x - x0) / q) ** 2) if abs(z) < 0.02 else 0.0
        return V((x, C[i][0], C[i][1])) + n * z_
    # refina
    n = 90
    ss = np.linspace(0, S[-1], n)
    C = [(float(np.interp(s, S, [c[0] for c in C])), float(np.interp(s, S, [c[1] for c in C]))) for s in ss]
    S = list(ss)
    X = []
    for a, b in zip(sec[:-1], sec[1:]):
        k = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.035))
        X += [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in range(k)]
    X.append(sec[-1])
    t = MB()
    up = [[t.bm.verts.new(pt(i, x, z)) for (x, z) in X] for i in range(n)]
    dn = [[t.bm.verts.new(pt(i, x * (1.0 if abs(x) < w - 0.02 else 1.006), z, -0.0022)) for (x, z) in X] for i in range(n)]
    with t.soft():
        for i in range(n - 1):
            for j in range(len(X) - 1):
                if math.hypot((S[i] - hole[0]) / 0.09, (X[j][0] - hole[1]) / 0.05) < 1 + 0.4 * nz(S[i] * 9, X[j][0] * 22) and abs(X[j][1]) < 0.02:
                    continue
                t.face([up[i][j], up[i][j + 1], up[i + 1][j + 1], up[i + 1][j]], ch)
                t.face([dn[i][j], dn[i + 1][j], dn[i + 1][j + 1], dn[i][j + 1]], ch)
    for i in range(n - 1):
        for j in (0, len(X) - 1):
            t.face([up[i][j], up[i + 1][j], dn[i + 1][j], dn[i][j]], ch)
    for i in (0, n - 1):
        for j in range(len(X) - 1):
            t.face([up[i][j], up[i][j + 1], dn[i][j + 1], dn[i][j]], ch)
    for v in [v for v in t.bm.verts if not v.link_faces]:
        t.bm.verts.remove(v)
    mb.join(t)
    t.bm.free()
    # travesaños y patas del canal
    at = lambda s: min(range(n), key=lambda i: abs(S[i] - s))  # noqa: E731
    for s in (0.75, 2.0, 3.1, 4.4):
        i = at(s)
        p = pt(i, 0, 0, -0.020)
        pipe(mb, [p + V((-w - 0.02, 0, 0)), p + V((w + 0.02, 0, 0))], 0.0165, m, 0.0, 20)
    for (s, spread) in ((2.45, 0.10), (S[-1] - 0.42, 0.02)):
        i = at(s)
        p = pt(i, 0, 0, -0.018)
        for q in (-1, 1):
            pipe(mb, [p + V((q * (w - 0.015), 0, 0)), V((q * (w + spread), p.y + 0.02, -0.03))], 0.0211, m, 0.0, 24)
            lathe(mb, [(0.0, -0.03), (0.13, -0.03), (0.13, 0.002), (0.10, 0.014), (0.03, 0.022), (0.0, 0.022)], "concrete", _T(q * (w + spread), p.y + 0.02, 0), 32)
    # plataforma con antiderrapante
    bx(mb, (-0.275, yp0, H - 0.012), (0.275, yp1 + 0.03, H + 0.002), "metal_rust", r=0.003)
    for i in range(9):
        for j in range(5):
            bx(mb, (-0.235 + 0.058 * i - 0.014, yp0 + 0.05 + 0.062 * j - 0.003, H + 0.001), (-0.235 + 0.058 * i + 0.014, yp0 + 0.05 + 0.062 * j + 0.003, H + 0.0035), "metal_rust", r=0.001, m=None if (i + j) % 2 else None)
    for s in (-1, 1):
        perfil(mb, (s * 0.272, yp0, H - 0.013), (s * 0.272, yp1 + 0.03, H - 0.013), [(s * -1 * x, -y) for (x, y) in angulo(0.038, 0.005)], m)
        # zanca-pasamanos en una pieza
        yb = -1.30
        P = [V((s * 0.285, yb, -0.03)), V((s * 0.285, yp0 - 0.02, H)), V((s * 0.285, yp0 + 0.04, H + 0.82)), V((s * 0.285, yp1 + 0.06, H + 0.82)), V((s * 0.285, yp1 + 0.13, H + 0.12))]
        pipe(mb, P, 0.0211, m, 0.16, 24)
        P = [V((s * 0.285, yb - 0.02, 1.02)), V((s * 0.285, yb - 0.135, 1.00)), V((s * 0.285, yb + 0.02 + 0.415 * 1.0, 1.0 + 0.98))]
        lathe(mb, [(0.0, -0.03), (0.13, -0.03), (0.13, 0.002), (0.10, 0.014), (0.03, 0.022), (0.0, 0.022)], "concrete", _T(s * 0.285, yb, 0), 32)
        pipe(mb, [V((s * 0.285, yp0 + 0.03, H - 0.02)), V((s * 0.330, yp0 + 0.05, -0.03))], 0.0211, m, 0.0, 24)     # pata vertical de la plataforma
        lathe(mb, [(0.0, -0.03), (0.13, -0.03), (0.13, 0.002), (0.10, 0.014), (0.03, 0.022), (0.0, 0.022)], "concrete", _T(s * 0.330, yp0 + 0.05, 0), 32)
        pipe(mb, [V((s * 0.285, yp0 + 0.035, H + 0.42)), V((s * 0.285, yp1 + 0.095, H + 0.42))], 0.0135, m, 0.0, 20)
    k = 9
    for j in range(1, k):
        f = j / k
        z = H * f
        y = -1.30 + (yp0 - 0.02 + 1.30) * (z + 0.03) / (H + 0.03)
        if j == 5:                                           # peldaño zafado de un lado
            pipe(mb, [(-0.285, y, z), (0.262, y - 0.03, z - 0.10)], 0.0165, m, 0.0, 20)
            continue
        pipe(mb, [(-0.285, y, z), (0.285, y, z)], 0.0165, m, 0.0, 20)
        for s in (-1, 1):                                    # cordón de soldadura
            ce.weld(mb, _T(s * 0.264, y, z) @ _Ry(90), 0.0175, 0.004, 24, "metal_rust")
    return mb


# ============================================================================================================ domo trepador
def _geodesica(R, v=3, corte=0.34):
    """Vértices y aristas de una geodésica de frecuencia v cortada a z >= corte·R del centro (domo). Devuelve (puntos, aristas, caras)."""
    f = (1 + 5 ** 0.5) / 2
    P = [V(p).normalized() for p in ((-1, f, 0), (1, f, 0), (-1, -f, 0), (1, -f, 0), (0, -1, f), (0, 1, f), (0, -1, -f), (0, 1, -f), (f, 0, -1), (f, 0, 1), (-f, 0, -1), (-f, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    q = P[0].rotation_difference(V((0, 0, 1)))
    P = [q @ p for p in P]
    pts, idx, tris = [], {}, []

    def add(p):
        p = p.normalized()
        k = tuple(round(x, 4) for x in p)
        if k not in idx:
            idx[k] = len(pts)
            pts.append(p * R)
        return idx[k]
    for (a, b, c) in F:
        g = {}
        for i in range(v + 1):
            for j in range(v + 1 - i):
                g[i, j] = add(P[a] * (v - i - j) + P[b] * i + P[c] * j)
        for i in range(v):
            for j in range(v - i):
                tris.append((g[i, j], g[i + 1, j], g[i, j + 1]))
                if i + j < v - 1:
                    tris.append((g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    z0 = -R * corte
    keep = [t for t in tris if all(pts[i].z > z0 for i in t)]
    base = min(pts[i].z for t in keep for i in t)
    E = {tuple(sorted(e)) for t in keep for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
    low = {i for t in keep for i in t if pts[i].z < base + 0.12 * R}
    for i in low:                                            # el anillo de apoyo, a nivel
        d = V((pts[i].x, pts[i].y, 0)).normalized()
        pts[i] = V((d.x * R * 0.985, d.y * R * 0.985, base))
    return [p - V((0, 0, base)) for p in pts], E, keep, low


DOMO_R = 2.30


def domo(seed=0, quita=(3, 17)):
    """Domo trepador geodésico de 4,6 m: barras de tubo de 1-5/16" con puntas aplastadas y perno en cada nudo. Dos barras ya no están (la entrada)."""
    mb = MB()
    P, E, F, low = _geodesica(DOMO_R, 2, 0.05)
    rr = rng(seed)
    m = ("sign_red", "sign_blue", "paint_yellow")
    ent = _entrada_domo(P, E)
    for n, (i, j) in enumerate(sorted(E)):
        if (i, j) in ent:
            continue
        a, b = P[i], P[j]
        u = (b - a).normalized()
        out = ((a + b) / 2 - V((0, 0, 0.0))).normalized()
        s = u.cross(out).normalized()
        o = s.cross(u) * -1
        L = (b - a).length
        lay = 0.0035 * ((n * 7) % 3)                          # las puntas se enciman en el nudo
        R = []
        for (d, rx, ry) in ((0.0, 0.021, 0.0022), (0.045, 0.021, 0.0022), (0.075, 0.0195, 0.008), (0.115, 0.0167, 0.0167), (L - 0.115, 0.0167, 0.0167), (L - 0.075, 0.0195, 0.008), (L - 0.045, 0.021, 0.0022), (L, 0.021, 0.0022)):
            c = a + u * (d - 0.018 + 0.036 * d / L) + o * (lay * (1 if min(d, L - d) < 0.08 else 0.5))
            R.append([c + s * rx * math.cos(q) + o * ry * math.sin(q) for q in np.linspace(0, 2 * PI, 25)[:-1]])
        t = MB()
        with t.soft():
            loft(t, R, m[(i + j) % 3])
        mb.join(t)
        t.bm.free()
    for i in sorted({q for e in E for q in e}):
        o = P[i].normalized() if i not in low else V((P[i].x, P[i].y, 0)).normalized()
        hexbolt(mb, P[i] + o * 0.011, o, 0.012, "galvanized")
        hexbolt(mb, P[i] - o * 0.006, -o, 0.012, "galvanized")
        if i in low:                                         # dado de concreto y ancla
            lathe(mb, [(0.0, -0.03), (0.14, -0.03), (0.14, 0.0), (0.11, 0.012), (0.0, 0.016)], "concrete", _T(P[i].x, P[i].y, 0), 32)
            pipe(mb, [P[i] + V((0, 0, 0.03)), P[i] - V((0, 0, 0.03))], 0.0085, "metal_rust", 0.0, 16)
    return mb


def _entrada_domo(P, E):
    """Barras quitadas para entrar: las del triángulo bajo que mira a -Y."""
    c = sorted(E, key=lambda e: (V((0, -1, 0.25)).normalized().dot(((P[e[0]] + P[e[1]]) / 2).normalized())), reverse=True)
    z = lambda e: ((P[e[0]] + P[e[1]]) / 2).z  # noqa: E731
    return {e for e in c[:5] if z(e) < 1.15}


def domo_forro(seed=0):
    """Forro del domo: cobijas, lonas y costales echados sobre la geodésica, encimados como tejas, con caída entre barras, orillas dobladas y
    piedras y cuerdas que los detienen; deja abierta la entrada (-Y) y el respiradero de arriba."""
    mb = MB()
    r = rng(seed)
    P, E, F, low = _geodesica(DOMO_R, 2, 0.05)
    top = max(p.z for p in P)
    B = [(P[i], P[j]) for (i, j) in E]
    mats = ["canvas", "wool_blue", "burlap", "geotextile", "wool_red", "tarp", "canvas", "fabric"]
    mats = [m if m != "tarp" else "plastic_blue" for m in mats]

    def hang(p):
        """Cuánto se hunde la tela entre barras."""
        d = 9.0
        for (a, b) in B:
            u = b - a
            f = max(0.0, min(1.0, (p - a).dot(u) / u.length_squared))
            d = min(d, (p - (a + u * f)).length)
        return d
    k = 0
    for (z0, z1, n, off) in ((-0.02, 0.98, 9, 0.0), (0.66, 1.52, 8, 0.35), (1.22, 1.98, 6, 0.1)):
        for i in range(n):
            az = 2 * PI * (i + off) / n + r.uniform(-0.08, 0.08)
            front = abs((math.degrees(az) - 270 + 180) % 360 - 180)
            if z0 < 1.0 and front < (34 if z0 < 0.5 else 14):
                continue
            wd = 2 * PI / n * r.uniform(1.10, 1.45)
            if z0 < 1.0 and front < 70:                      # los que flanquean la entrada se angostan
                wd = min(wd, 2 * math.radians(front - 21))
            tz0, tz1 = z0 + r.uniform(-0.03, 0.10) * (z0 > 0), z1 + r.uniform(-0.10, 0.12)
            m = mats[k % len(mats)]
            lift = 0.022 + 0.0115 * (k % 4) + (0.03 if z0 > 0.5 else 0) + (0.03 if z0 > 1.2 else 0)
            sk, ph = r.uniform(-0.16, 0.16), r.uniform(0, 6)
            k += 1

            def fn(u, v, az=az, wd=wd, tz0=tz0, tz1=tz1, lift=lift, sk=sk, ph=ph):
                z = tz0 + (tz1 - tz0) * v + 0.06 * math.sin(u * 5 + ph) * (1 - v) + 0.018 * nz(u * 6, 0, ph) * (abs(2 * v - 1) ** 4)
                a = az + (u - 0.5) * wd + sk * (v - 0.5) + 0.030 * math.sin(v * 4 + ph) + 0.012 * nz(v * 7, 0, ph) * (abs(2 * u - 1) ** 4)
                zz = min(max(z, 0.0), top - 0.02)
                rad = math.sqrt(max(0.0, DOMO_R ** 2 - (zz + (DOMO_R - top)) ** 2))
                p = V((rad * math.cos(a), rad * math.sin(a), zz))
                nrm = V((p.x, p.y, zz + (DOMO_R - top))).normalized()
                d = hang(p)
                s = lift - 0.125 * min(1.0, d / 0.34) ** 1.15 + 0.009 * nz(u * 7 + ph, v * 6, ph) + 0.004 * nz(u * 21, v * 17 + ph, 2)
                s += 0.012 * min(1.0, d / 0.12) * abs(math.sin(u * 17 + 5 * math.sin(v * 2.2 + ph) + ph)) ** 2.2      # pliegues de tensión que bajan de las barras
                e = min(u, 1 - u, v * 1.5, (1 - v) * 1.5)
                s += 0.012 * max(0, 1 - e / 0.05) * (0.4 + nz(u * 9, v * 9, ph))
                q = p + nrm * s
                if z < 0.04:
                    q += V((nrm.x, nrm.y, 0)) * (0.10 * (0.04 - z) / 0.06)
                    q.z = max(0.006, q.z)
                return tuple(q)
            surf(mb, fn, 60, 44, m, None, thick=0.004)
    # mecates por encima, con piedras colgadas
    for az in (20, 75, 140, 200, 325):
        a = math.radians(az)
        Q = []
        for f in np.linspace(0.04, 1, 22):
            z = (top - 0.28) * f
            rad = math.sqrt(max(0.0, DOMO_R ** 2 - (z + (DOMO_R - top)) ** 2)) + 0.115
            Q.append(V((rad * math.cos(a + 0.12 * math.sin(f * 4)), rad * math.sin(a + 0.12 * math.sin(f * 4)), z + 0.02)))
        t = MB()
        t.tube(Q, 0.0045, seg=12, mat="burlap")
        mb.join(t)
        t.bm.free()
        bx(mb, (-0.12, -0.075, 0.0), (0.12, 0.075, 0.12), "block", r=0.012, seg=3, m=_T(Q[0].x * 1.02, Q[0].y * 1.02, 0) @ _Rz(az + 80))
    return mb


# ============================================================================================================ volantín
def volantin(seed=0):
    """Volantín de 2,44 m: cuatro cuartos de lámina antiderrapante con faldón rolado, seis largueros de canal, mamelón central y cuatro asideros."""
    mb = MB()
    r = rng(seed)
    R, z = 1.22, 0.30
    m = "sign_red"
    for k in range(4):
        a0, a1 = PI / 2 * k + 0.004, PI / 2 * (k + 1) - 0.004

        def fn(u, v, a0=a0, a1=a1):
            a = a0 + (a1 - a0) * u
            if v < 0.80:
                q = 0.085 + (R - 0.035 - 0.085) * v / 0.80
                return (q * math.cos(a), q * math.sin(a), z + 0.003 * nz(q * 3 * math.cos(a), q * 3 * math.sin(a), 2) - 0.010 * (q / R) ** 3)
            t = (v - 0.80) / 0.20
            q = R - 0.035 + 0.035 * math.sin(min(1, t * 2.2) * PI / 2)
            return (q * math.cos(a), q * math.sin(a), z - 0.010 - 0.035 * (1 - math.cos(min(1, t * 2.2) * PI / 2)) - 0.045 * max(0, t - 0.4545) / 0.5455)
        surf(mb, fn, 36, 30, m, None, thick=0.0027)
        for q in np.arange(0.22, R - 0.08, 0.075):           # realce antiderrapante
            nn = int(q * PI / 2 / 0.085)
            for i in range(nn):
                a = a0 + (a1 - a0) * (i + 0.5) / nn
                M = _T(q * math.cos(a), q * math.sin(a), z - 0.010 * (q / R) ** 3 + 0.0002 + 0.003 * nz(q * 3 * math.cos(a), q * 3 * math.sin(a), 2)) @ _Rz(math.degrees(a) + (45 if (i + int(q * 40)) % 2 else -45))
                lathe(mb, [(0.0, 0.0016), (0.6, 0.0014), (1.0, 0.0)], m, M @ Matrix.Diagonal((0.016, 0.0045, 1, 1)), 14)
    for k in range(8):                                       # largueros inferiores
        a = PI / 4 * k + PI / 8 * 0
        perfil(mb, (0.06 * math.cos(a), 0.06 * math.sin(a), z - 0.032), ((R - 0.045) * math.cos(a), (R - 0.045) * math.sin(a), z - 0.040), [(-0.02, 0.022), (-0.02, -0.022), (-0.016, -0.022), (-0.016, 0.018), (0.016, 0.018), (0.016, -0.022), (0.02, -0.022), (0.02, 0.022)], "metal_rust")
    lathe(mb, [(0.0, z + 0.035), (0.045, z + 0.034), (0.078, z + 0.022), (0.092, z + 0.006), (0.095, z - 0.002), (0.095, z - 0.10), (0.0, z - 0.10)], "metal_paint", None, 48)
    lathe(mb, [(0.0, -0.05), (0.057, -0.05), (0.057, z - 0.09), (0.0, z - 0.09)], "metal_rust", None, 36)
    lathe(mb, [(0.0, -0.05), (0.30, -0.05), (0.30, 0.0), (0.27, 0.014), (0.06, 0.03), (0.0, 0.03)], "concrete", None, 48)
    for k in range(4):
        a = PI / 2 * k + PI / 4
        c, s = math.cos(a), math.sin(a)
        tx, ty = -s, c
        q = lambda rad, t, zz: V((rad * c + t * tx, rad * s + t * ty, zz))  # noqa: E731,B023
        b = 0.012 if k != 2 else 0.10                         # uno está golpeado
        pipe(mb, [q(1.05, -0.33, z - 0.02), q(1.05 + b * 0.4, -0.33, z + 0.76), q(1.05 + b, 0.33, z + 0.76 - b * 0.6), q(1.05, 0.33, z - 0.02)], 0.0206, "paint_yellow", 0.13, 24)
        pipe(mb, [q(1.05 + b * 0.2, -0.33, z + 0.40), q(1.05 + b * 0.5, 0.33, z + 0.40)], 0.0135, "paint_yellow", 0.0, 20)
        pipe(mb, [q(1.05 + b * 0.25, 0.0, z + 0.40), q(0.05, 0.0, z + 0.02)], 0.0165, "paint_yellow", 0.0, 20)
        for t in (-0.33, 0.33):
            disc(mb, q(1.05, t, z - 0.006), (0, 0, 1), 0.040, 0.008, "metal_rust", 28)
            for i in range(3):
                g = 2 * PI * i / 3 + a
                hexbolt(mb, q(1.05, t, z + 0.001) + V((0.031 * math.cos(g), 0.031 * math.sin(g), 0)), (0, 0, 1), 0.006)
    return mb


def caballito(seed=0):
    """Balancín de resorte: dos costados de polietileno de 19 mm recortados en caballo, asiento, asideros, estribos y resorte de acero de 1/2"."""
    mb = MB()
    out = suaviza([(-0.02, 0.0), (0.10, 0.02), (0.17, -0.02), (0.235, 0.00), (0.225, 0.075), (0.195, 0.13), (0.215, 0.205), (0.265, 0.29), (0.335, 0.335), (0.395, 0.325), (0.440, 0.350), (0.445, 0.395), (0.405, 0.445), (0.345, 0.480), (0.305, 0.545), (0.285, 0.505),
                   (0.225, 0.480), (0.165, 0.400), (0.120, 0.315), (0.060, 0.268), (-0.060, 0.262), (-0.170, 0.285), (-0.235, 0.275), (-0.300, 0.300), (-0.365, 0.265), (-0.395, 0.165), (-0.380, 0.075), (-0.350, 0.135), (-0.315, 0.185), (-0.265, 0.170),
                   (-0.225, 0.095), (-0.245, 0.02), (-0.175, 0.00), (-0.115, 0.03), (-0.02, 0.0)][:-1] + [(-0.02, 0.0)], 5, 75)[:-1]
    z0 = 0.375
    for s in (-1, 1):
        y = s * 0.120
        R = []
        for (d, o) in ((-0.0095, 0.004), (-0.0080, 0.0012), (-0.0055, 0.0), (0.0055, 0.0), (0.0080, 0.0012), (0.0095, 0.004)):
            ring = []
            for i, p in enumerate(out):
                a, b = out[i - 1], out[(i + 1) % len(out)]
                n = V((-(b[1] - a[1]), b[0] - a[0]))
                n = n.normalized() if n.length > 1e-6 else V((0, 0))
                ring.append((p[0] + n.x * o, y + d, z0 + p[1] + n.y * o))
            R.append(ring)
        t = MB()
        loft(t, R, "sign_blue", cap0=False, cap1=False)
        for ring, inv in ((R[0], True), (R[-1], False)):      # caras planas, trianguladas aparte para que no se ensucie el sombreado
            vs = [t.bm.verts.new(p) for p in ring]
            for tri in tessellate_polygon([[V((p[0], p[2], 0)) for p in ring]]):
                f = [vs[i] for i in tri]
                n = (f[1].co - f[0].co).cross(f[2].co - f[0].co)
                t.face(f if (n.y > 0) != inv else f[::-1], "sign_blue")
        mb.join(t)
        t.bm.free()
        for (x, z, rad) in ((0.355, 0.408, 0.011),):          # ojo
            disc(mb, (x, y + s * 0.0095, z0 + z), (0, s, 0), rad, 0.003, "sign_white", 24)
            disc(mb, (x + 0.002, y + s * 0.0125, z0 + z), (0, s, 0), rad * 0.5, 0.002, "cable", 20)
        for (x, z) in ((-0.10, 0.225), (0.05, 0.225), (0.0, 0.04), (0.23, 0.395)):
            hexbolt(mb, (x, y + s * 0.0095, z0 + z), (0, s, 0), 0.009, "galvanized")
    bx(mb, (-0.185, -0.1105, z0 + 0.225), (0.085, 0.1105, z0 + 0.245), "sign_red", r=0.005, seg=3)
    bx(mb, (-0.10, -0.1105, z0 + 0.018), (0.10, 0.1105, z0 + 0.036), "metal_rust", r=0.003)
    for (x, z, L) in ((0.23, 0.395, 0.235), (0.115, 0.085, 0.24)):
        pipe(mb, [(x, -L, z0 + z), (x, L, z0 + z)], 0.0135, "galvanized", 0.0, 24)
        for s in (-1, 1):
            lathe(mb, [(0.0, -0.095), (0.0175, -0.095), (0.0185, -0.085), (0.0175, -0.04), (0.0185, -0.005), (0.021, 0.0), (0.019, 0.006), (0.0, 0.009)], "rubber", _T(x, s * L, z0 + z) @ _Rx(-90 * s), 24)
    # resorte
    t = MB()
    n, r0 = 6.5, 0.078
    P = []
    for k in range(int(n * 40) + 1):
        a = 2 * PI * k / 40
        f = k / (n * 40)
        P.append((r0 * math.cos(a), r0 * math.sin(a), 0.030 + 0.335 * (f - 0.018 * math.sin(2 * PI * f))))
    t.tube(P, 0.0098, seg=16, mat="metal_rust")
    mb.join(t)
    t.bm.free()
    for (z, h) in ((0.012, 0.010), (z0 - 0.002, 0.012)):
        disc(mb, (0, 0, z), (0, 0, 1), 0.115, h, "metal_rust", 40)
        for k in range(4):
            a = PI / 4 + PI / 2 * k
            hexbolt(mb, (0.097 * math.cos(a), 0.097 * math.sin(a), z + h), (0, 0, 1), 0.010)
    lathe(mb, [(0.0, -0.04), (0.24, -0.04), (0.24, 0.0), (0.22, 0.012), (0.0, 0.014)], "concrete", None, 48)
    return mb


# ============================================================================================================ básquet y tiro
def tablero_poste(seed=0, reach=1.20):
    """Canasta de cancha: el tablero de escuela_campo.basket montado en un poste de 4-1/2" con brazo curvo, tornapunta y placa anclada.
    El poste queda en el origen; el aro sale hacia -Y."""
    from . import escuela_campo as ec
    mb = MB()
    b = ec.basket(seed, reach)
    mb.join(b, _T(0, -0.07, 0))
    b.bm.free()
    m = "metal_paint"
    pipe(mb, [(0, 0, 0.0), (0, 0, 3.86)], 0.0572, m, 0.0, 36)
    lathe(mb, [(0.0, 0.0), (0.057, 0.0), (0.058, 0.006), (0.045, 0.025), (0.0, 0.034)], m, _T(0, 0, 3.86), 36)
    bx(mb, (-0.19, -0.19, 0.012), (0.19, 0.19, 0.028), "metal_rust", r=0.004)
    lathe(mb, [(0.0, 0.0), (0.21, 0.0), (0.20, 0.010), (0.0, 0.012)], "concrete", _T(0, 0, 0.0015), 40)
    for k in range(4):
        a = 45 + 90 * k
        po.gusset(mb, _Rz(90 * k) @ _T(0.055, 0, 0.027), 0.11, 0.15, 0.010, m)
        po.nutbolt(mb, _T(0.205 * math.cos(math.radians(a)), 0.205 * math.sin(math.radians(a)), 0.028), 0.020, 0.03)
    lo = [(z, x) for z in (2.98, 3.72) for x in (-0.62, 0.62)]
    for z in (2.98, 3.72):                                   # crucetas de canal donde se atornilla la estructura del tablero
        perfil(mb, (-0.74, -0.0605, z), (0.74, -0.0605, z), [(-0.004 - y, x) for (x, y) in [(-0.05, 0), (0.05, 0), (0.05, 0.034), (0.044, 0.034), (0.044, 0.006), (-0.044, 0.006), (-0.044, 0.034), (-0.05, 0.034)]], m)
        t = MB()                                             # abrazadera en U al poste
        for s in (-0.03, 0.03):
            t.tube([(-0.066, -0.075, z + s)] + [(0.0655 * math.cos(q), 0.0655 * math.sin(q), z + s) for q in np.linspace(PI, 0, 20)] + [(0.066, -0.075, z + s)], 0.006, seg=12, mat="galvanized")
        mb.join(t)
        t.bm.free()
    for s in (-1, 1):
        pipe(mb, [(s * 0.62, -0.075, 2.98), (s * 0.06, 0.0, 2.30)], 0.0167, m, 0.0, 20)
    del lo
    return mb


def silueta(mb, M, seed=0, mat="metal_rust", w=0.42, h=0.72, t=0.008, tiros=9):
    """Blanco de placa en silueta con impactos: cráteres con reborde y salpicadura."""
    r = rng(seed)
    P = suaviza([(-w * 0.46, 0.0), (w * 0.46, 0.0), (w * 0.5, h * 0.44), (w * 0.47, h * 0.60), (w * 0.30, h * 0.685), (w * 0.165, h * 0.72), (w * 0.155, h * 0.77), (w * 0.205, h * 0.86), (w * 0.17, h * 0.96), (0.0, h), (-w * 0.17, h * 0.96), (-w * 0.205, h * 0.86),
                 (-w * 0.155, h * 0.77), (-w * 0.165, h * 0.72), (-w * 0.30, h * 0.685), (-w * 0.47, h * 0.60), (-w * 0.5, h * 0.44), (-w * 0.46, 0.0)], 4, 62)[:-1]
    q = MB()
    loft(q, [[(x * k, y, z * (0.998 if k < 1 else 1) + 0.001 * (k < 1)) for (x, z) in P] for (y, k) in ((t / 2, 0.996), (t / 2 - 0.001, 1.0), (-t / 2 + 0.001, 1.0), (-t / 2, 0.996))], mat)
    mb.join(q, M)
    q.bm.free()
    for k in range(tiros):
        x, z = r.normal(0, w * 0.16), h * 0.42 + r.normal(0, h * 0.13)
        if not 0.05 < z < h * 0.62:
            continue
        a = r.uniform(0.005, 0.009)
        lathe(mb, [(0.0, 0.0008), (a * 0.5, 0.0012), (a * 0.85, 0.003), (a, 0.0042), (a * 1.25, 0.0026), (a * 1.8, 0.0008), (a * 2.6, 0.0)], "steel", M @ _T(x, -t / 2, z) @ _Rx(90), 20)


def tiro_blanco(seed=0, L=5.2):
    """Línea de tiro: dos postes de tubo clavados en tambos cortos llenos de concreto, viga de tubo y siluetas de placa colgadas de cadena."""
    mb = MB()
    r = rng(seed)
    H = 1.72
    for s in (-1, 1):
        x = s * L / 2
        lathe(mb, [(0.0, 0.0), (0.286, 0.0), (0.292, 0.006), (0.288, 0.018), (0.286, 0.14), (0.296, 0.150), (0.286, 0.160), (0.286, 0.31), (0.293, 0.318), (0.290, 0.328), (0.280, 0.328), (0.276, 0.30), (0.10, 0.306), (0.0, 0.306)], "metal_rust", _T(x, 0, 0), 56)
        pipe(mb, [(x, 0, 0.20), (x + s * 0.02, 0, H + 0.10)], 0.0302, "galvanized", 0.0, 28)
    pipe(mb, [(-L / 2 - 0.12, 0, H), (L / 2 + 0.12, 0, H - 0.01)], 0.0242, "galvanized", 0.0, 24)
    for s in (-1, 1):                                        # amarre de alambre
        t = MB()
        x = s * (L / 2 + 0.019)
        t.tube([(x + 0.034 * math.cos(a) * 1.0, 0.034 * math.sin(a), H - 0.03 + 0.0036 * a + 0.028 * math.sin(a / 2)) for a in np.linspace(0, 10 * PI, 120)], 0.0018, seg=12, mat="steel")
        mb.join(t)
        t.bm.free()
    n = 5
    for k in range(n):
        x = -L / 2 + L * (k + 0.5) / n
        if k == 3:                                            # cayó: solo quedan las cadenas
            for d in (-0.12, 0.12):
                cadena(mb, (x + d, 0, H - 0.026), (x + d, 0, H - r.uniform(0.2, 0.5)), 0.03, 0.0026)
            continue
        kind = k % 3
        h = (0.72, 0.60, 0.46)[kind]
        z0 = H - 0.30 - h
        M = _T(x, 0, 0) @ _T(0, 0, H) @ _Rx(float(r.uniform(-5, 5))) @ _T(0, 0, -H) @ _T(0, 0, z0) @ _Rz(float(r.uniform(-9, 9)))
        if kind == 2:                                        # gongo redondo
            q = MB()
            lathe(q, [(0.0, 0.0), (0.205, 0.0), (0.21, 0.002), (0.21, 0.010), (0.205, 0.012), (0.0, 0.012)], "metal_rust", _T(0, 0.006, 0.22) @ _Rx(90), 56)
            mb.join(q, M)
            q.bm.free()
            for i in range(11):
                a = r.uniform(0.005, 0.009)
                lathe(mb, [(0.0, 0.0008), (a * 0.5, 0.0012), (a * 0.85, 0.003), (a, 0.0042), (a * 1.25, 0.0026), (a * 1.8, 0.0008), (a * 2.6, 0.0)], "steel", M @ _T(r.normal(0, 0.07), -0.006, 0.22 + r.normal(0, 0.07)) @ _Rx(90), 20)
            tops, zt = (-0.13, 0.13), 0.37
        else:
            silueta(mb, M, seed * 9 + k, "metal_rust" if k % 2 else "locker_grey", (0.44, 0.38)[kind], h)
            tops, zt = ((-0.11, 0.11), h * 0.655)
        for d in tops:
            e = M @ V((d, 0, zt))
            ce.loop_tube(mb, [e + V((0, 0.017 * math.cos(q), 0.012 + 0.020 * math.sin(q))) for q in np.linspace(0, 2 * PI, 21)[:-1]], 0.0035, 12, "steel")
            cadena(mb, e + V((0, 0, 0.030)), (x + d * 1.1, 0, H - 0.026), 0.03, 0.0026)
            t = MB()
            t.tube([(x + d * 1.1 + 0.004 * a / 6, 0.0275 * math.cos(a), H + 0.0275 * math.sin(a)) for a in np.linspace(-PI / 2, 3.5 * PI, 44)], 0.0026, seg=12, mat="steel")
            mb.join(t)
            t.bm.free()
    return mb
