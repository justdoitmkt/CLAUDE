"""parque_campo.py — lo que la banda construyó en el parque PAR_1: carpa comedor de lona y palos, camas de huerto con cultivo, portón de chatarra
y asiento de camión reusado; y los árboles secos de la plaza.

Cada función devuelve un MB en metros, apoyado en z = 0 y con el frente a -Y, salvo que se indique otra cosa.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import clinic_equipo as ce
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts, sheet
from .escuela_campo import wood
from .escuela_mob import fillet, pipe, surf
from .farm import log_post
from .parque import lathe, nz, perfil, rasga, solera, suaviza

PI = math.pi
V = Vector


def soga(mb, P, r=0.006, mat="burlap", seg=12):
    t = MB()
    with t.soft():
        t.tube([tuple(p) for p in P], r, seg=seg, mat=mat)
    mb.join(t)
    t.bm.free()


def amarre(mb, c, axis, R, w=0.07, r=0.006, mat="burlap", seed=0):
    """Amarre de mecate: vueltas apretadas alrededor de un palo de radio R, con las puntas sueltas."""
    c, a = V(c), V(axis).normalized()
    u = a.orthogonal().normalized()
    v = a.cross(u)
    n = max(3, int(w / (2 * r)))
    P = []
    for k in range(n * 20 + 1):
        t = 2 * PI * k / 20
        P.append(c + u * (R + r * 0.8) * math.cos(t) + v * (R + r * 0.8) * math.sin(t) + a * (-w / 2 + w * k / (n * 20) + 0.004 * math.sin(3 * t + seed)))
    for s in (0, 1):
        e = P[-1] if s else P[0]
        o = (e - c).normalized()
        q = [e + o * 0.012 + V((0, 0, -0.03)), e + o * 0.016 + V((0.008 * (1 - 2 * s), 0, -0.10))]
        P = (P + q) if s else (q[::-1] + P)
    soga(mb, P, r, mat)


# ============================================================================================================ árbol seco
def arbol_seco(seed=0, H=6.8, r0=0.20, rama_rota=True):
    """Árbol muerto de plaza: tronco con costillas y corteza rajada, cuello de raíces, horquetas, muñones de poda y ramaje fino sin hojas."""
    mb = MB()
    rr = rng(seed)
    o1, o2 = float(rr.uniform(0, 80)), float(rr.uniform(0, 80))

    def corteza(P, R, seg, base=False, punta="cerrada"):
        """Ramal con corteza: placas alargadas, grietas longitudinales y cuello de raíz (base)."""
        P = [V(p) for p in P]
        n = len(P)
        T = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
        N = T[0].orthogonal().normalized()
        rings, L = [], 0.0
        for i in range(n):
            if i:
                L += (P[i] - P[i - 1]).length
                N = (N - T[i] * N.dot(T[i])).normalized()
            B = T[i].cross(N)
            ring = []
            for k in range(seg):
                a = 2 * PI * k / seg
                ca, sa = math.cos(a), math.sin(a)
                q = R[i]
                g = nz(ca * 5.5 * (q / 0.1) ** 0.5 + o1, sa * 5.5 * (q / 0.1) ** 0.5, L * 1.7 + o2)          # placas
                f = 1 + 0.07 * nz(ca * 1.3 + o2, sa * 1.3, L * 1.1) - (0.16 * max(0.0, 1 - abs(g) / 0.22) ** 0.8 - 0.05) * min(1, q / 0.06) * (0.45 if punta == "corte" and i > n - 5 else 1.0) + 0.045 * nz(ca * 14 + o1, sa * 14, L * 9)
                if base:
                    e = math.exp(-max(0.0, P[i].z) / 0.22)
                    f += e * (0.22 + 0.75 * max(0.0, math.sin(2.5 * a + o1) * math.cos(1.5 * a + o2)) ** 0.8)
                ring.append(P[i] + (N * ca + B * sa) * q * f)
            rings.append(ring)
        t = MB()
        with t.soft():
            loft(t, rings, "wood_grey", cap0=False, cap1=False)
        if punta == "rota":                                  # astillas del desgaje
            c = P[-1]
            tip = [t.bm.verts.new(p) for p in rings[-1]]
            hi = [t.bm.verts.new(c + (p - c) * 0.62 + T[-1] * R[-1] * (0.9 + 1.5 * abs(nz(k * 1.7, o1, 3)))) for k, p in enumerate(rings[-1])]
            lo = t.bm.verts.new(c - T[-1] * R[-1] * 0.2)
            for k in range(seg):
                j = (k + 1) % seg
                t.face([tip[k], tip[j], hi[j], hi[k]], "wood")
                t.face([hi[k], hi[j], lo], "wood")
        elif punta == "corte":                               # muñón de poda: labio de corteza, corte de sierra con anillos y rajaduras radiales
            c, ax = P[-1], T[-1]
            med = sum((p - c).length for p in rings[-1]) / seg
            raj = [float(x) for x in rr.uniform(0, 2 * PI, 4)]
            prev = [t.bm.verts.new(p) for p in rings[-1]]
            with t.soft():
                for j, f in enumerate((0.955, 0.90, 0.885, 0.80, 0.70, 0.60, 0.50, 0.40, 0.30, 0.20, 0.10)):
                    cur = []
                    for k, p in enumerate(rings[-1]):
                        e = p - c
                        m_ = min(1.0, j / 4)                 # los anillos de adentro ya son casi círculos
                        rad = (e.length * (1 - m_) + med * (1 + 0.05 * nz(2 * PI * k / seg, o1, 2)) * m_) * f
                        an = 2 * PI * k / seg
                        h = (0.004, 0.003, -0.006, -0.006)[j] if j < 4 else -0.006 + 0.0012 * (j % 2)
                        for w in raj:
                            da = abs((an - w + PI) % (2 * PI) - PI)
                            h -= 0.010 * max(0.0, 1 - da / 0.10) * max(0.0, 1 - f) ** 0.4 * (f < 0.88)
                        cur.append(t.bm.verts.new(c + e.normalized() * rad + ax * (h + 0.10 * rad * math.cos(an))))
                    for k in range(seg):
                        t.face([prev[k], prev[(k + 1) % seg], cur[(k + 1) % seg], cur[k]], "wood_grey" if j < 2 else "wood")
                    prev = cur
                t.face(prev, "wood")
        else:
            t.poly(rings[-1], "wood_grey")
        mb.join(t)
        t.bm.free()

    def eje(p, d, L, n, wob, sube):
        """Eje sinuoso de una rama que busca subir."""
        P = [V(p)]
        d = V(d).normalized()
        for _ in range(n):
            d = (d + V((rr.normal(0, wob), rr.normal(0, wob), rr.normal(0, wob) + sube))).normalized()
            P.append(P[-1] + d * L / n)
        return P, d

    def rama(p, d, L, r, lvl):
        n = max(5, int(L / (0.055 if lvl < 2 else 0.12 if lvl == 2 else 0.09)))
        P, dd = eje(p, d, L, n, (0.05, 0.09, 0.13, 0.17)[min(lvl, 3)], (0.02, 0.035, 0.04, 0.02)[min(lvl, 3)])
        re = r * (0.55 if lvl < 2 else 0.35)
        R = [r + (re - r) * (i / n) ** 0.8 for i in range(n + 1)]
        if lvl == 1:                                         # nace dentro del tronco: engrosa ya afuera, sin escalón en la horqueta
            for i in range(min(9, n)):
                R[i] *= 0.45 + 0.55 * math.sin(PI / 2 * i / 9)
        else:
            R[0] *= 1.22
            if len(R) > 2:
                R[1] *= 1.07
        rota = lvl == 1 and rotas[0] > 0 and rr.random() < 0.34
        rotas[0] -= rota
        if r > 0.022:
            if rota:
                m = max(3, int(n * 0.45))
                P, R = P[:m], R[:m]
            corteza(P, R, max(16, min(72, int(r * 520))), punta="rota" if rota else "cerrada")
            if rota:
                return
        else:
            t = MB()
            with t.soft():
                t.tube([tuple(q) for q in P], r, seg=12 if r > 0.010 else 8 if r > 0.005 else 6, mat="wood_grey", radii=R)
            mb.join(t)
            t.bm.free()
        if lvl >= 4 or r < 0.0045:
            return
        k = {0: 0, 1: int(rr.integers(6, 9)), 2: int(rr.integers(5, 8)), 3: int(rr.integers(4, 7))}.get(lvl, 0)
        for j in range(k):
            f = 0.30 + 0.66 * (j + rr.uniform(0.2, 0.8)) / k
            i = min(n - 1, int(f * n))
            t_ = (P[i + 1] - P[i]).normalized()
            u = t_.orthogonal().normalized()
            u = Matrix.Rotation(2.4 * j + rr.uniform(-0.5, 0.5), 3, t_) @ u
            a = math.radians(rr.uniform(36, 66))
            rc = R[i] * rr.uniform(0.42, 0.66)
            rama(P[i] + u * R[i] * 0.45, t_ * math.cos(a) + u * math.sin(a), L * rr.uniform(0.46, 0.74) * (1.12 - 0.35 * f), rc, lvl + 1)
        rama(P[-1], dd, L * 0.55, R[-1] * 0.98 / 1.22, lvl + 1) if lvl < 4 else None

    ht = H * rr.uniform(0.33, 0.40)
    n = int(ht / 0.030)
    P, d = eje((0, 0, -0.12), (rr.uniform(-0.05, 0.05), rr.uniform(-0.05, 0.05), 1), ht + 0.12, n, 0.018, 0.02)
    R = [r0 * (1 - 0.30 * i / n) for i in range(n + 1)]
    for i in range(n - 13, n + 1):                           # la cruz ensancha y remata redonda
        q = (i - n + 13) / 13
        R[i] *= (1 + 0.42 * math.sin(PI / 2 * min(1, q / 0.72)) ** 2) * (1.0 if q < 0.72 else math.sqrt(max(0.05, 1 - ((q - 0.72) / 0.29) ** 2)))
    corteza(P, R, 120, base=True)
    m = int(rr.integers(4, 6))
    rotas = [1 if rama_rota else 0]
    for k in range(m):                                       # horquetas principales
        a = 2 * PI * k / m + rr.uniform(-0.35, 0.35)
        t_ = math.radians(rr.uniform(26, 56) if k else 14)
        rama(P[-1] - V((0, 0, 0.24)) + V((math.cos(a), math.sin(a), 0)) * r0 * 0.22, V((math.sin(t_) * math.cos(a), math.sin(t_) * math.sin(a), math.cos(t_))), H * rr.uniform(0.38, 0.48), r0 * rr.uniform(0.44, 0.58), 1)
    for k in range(2):                                       # muñones de poda
        i = int(n * rr.uniform(0.55, 0.9))
        a = rr.uniform(0, 2 * PI)
        u = V((math.cos(a), math.sin(a), 0.55)).normalized()
        q, _ = eje(P[i] + V((u.x, u.y, 0)) * R[i] * 0.5, u, r0 * rr.uniform(1.0, 1.3), 18, 0.02, 0.0)
        rq = r0 * rr.uniform(0.26, 0.36)
        corteza(q, [rq * (1 + 0.55 * math.exp(-j / 4.5) + 0.07 * max(0, j - 14) / 4) for j in range(19)], 72, punta="corte")      # collar grueso y labio de callo
    return mb


# ============================================================================================================ huerto
def hoja(mb, base, az, el, cae, L, W, forma, nu=8, nv=4, fold=0.25, onda=0.0, twist=0.0, mat="vegetation", ph=0.0, arruga=0.0):
    """Hoja de una cara: forma(u) da el medio ancho relativo; cae = grados que se vence hacia la punta; onda ondula el borde."""
    P, e = V(base), math.radians(el)
    ca, sa = math.cos(az), math.sin(az)
    S = V((-sa, ca, 0))
    rows = []
    for i in range(nu + 1):
        u = i / nu
        a = e - math.radians(cae) * u ** 1.3
        T = V((math.cos(a) * ca, math.cos(a) * sa, math.sin(a)))
        if i:
            P = P + T * (L / nu)
        N = S.cross(T) * -1
        if N.z < 0 and abs(a) < 1.5:
            N = -N
        tw = twist * u
        s, m = S * math.cos(tw) + N * math.sin(tw), N * math.cos(tw) - S * math.sin(tw)
        w = max(0.0012, W / 2 * forma(u))
        rows.append([mb.bm.verts.new(P + s * (w * v) + m * (fold * w * abs(v) + onda * w * abs(v) ** 2 * math.sin(u * 19 + v * 2.2 + ph) + arruga * w * nz(u * 7 + ph, v * 3, ph))) for v in np.linspace(-1, 1, nv + 1)])
    with mb.soft():
        for i in range(nu):
            for j in range(nv):
                mb.face([rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]], mat)
    return P


LANCE = lambda u: math.sin(PI * min(0.999, u) ** 0.75) ** 0.8  # noqa: E731
FOLIO = lambda u: (math.sin(PI * min(0.999, u) ** 0.62) ** 0.75) * (1 + 0.16 * math.sin(u * 26))  # noqa: E731    borde lobulado


def fruto(mb, c, r, mat, gajos=0, achata=0.88, seed=0, seg=20):
    a = np.linspace(-PI / 2, PI / 2, 11)
    R = []
    for q in a:
        ring = []
        for k in range(seg):
            t = 2 * PI * k / seg
            g = 1 - (0.10 * abs(math.cos(gajos * t / 2)) ** 6 if gajos else 0.0)
            h = -0.16 * r * math.exp(-((math.cos(q)) / 0.32) ** 2) * (1 if q > 0 else -0.6)
            ring.append((c[0] + r * math.cos(q) * g * math.cos(t), c[1] + r * math.cos(q) * g * math.sin(t), c[2] + r * achata * math.sin(q) + h))
        R.append(ring)
    t = MB()
    with t.soft():
        loft(t, R, mat)
    mb.join(t)
    t.bm.free()


def jitomate(mb, x, y, z, rr, h=1.25):
    """Mata de jitomate atada a su estaca: tallo enredado, hojas compuestas y racimos verdes y maduros."""
    wood(mb, (x, y, z - 0.10), (x + rr.uniform(-0.03, 0.03), y + rr.uniform(-0.03, 0.03), z + h + 0.12), 0.024, 0.022, "wood", up=(0, 1, 0), seed=int(rr.integers(999)))
    a0 = rr.uniform(0, 6)
    St = [V((x + 0.045 * math.cos(a0 + 5.0 * f) * (1 + 0.6 * f), y + 0.045 * math.sin(a0 + 5.0 * f) * (1 + 0.6 * f), z - 0.02 + (h + 0.02) * f)) for f in np.linspace(0, 1, 24)]
    t = MB()
    with t.soft():
        t.tube([tuple(p) for p in St], 0.007, seg=10, mat="vegetation", radii=[0.0085 - 0.0045 * i / 23 for i in range(24)])
    mb.join(t)
    t.bm.free()
    for f in (0.32, 0.66):
        amarre(mb, St[int(f * 23)].lerp(V((x, y, St[int(f * 23)].z)), 0.5), (0, 0, 1), 0.030, 0.010, 0.0018, "burlap")
    for k in range(15):
        f = 0.14 + 0.86 * k / 14
        p = St[min(23, int(f * 23))]
        az = a0 + 2.4 * k + rr.uniform(-0.3, 0.3)
        L = (0.30 - 0.14 * f) * rr.uniform(0.85, 1.15)
        seco = f < 0.30 or rr.random() < 0.10
        m = "hay" if seco else "vegetation"
        d = V((math.cos(az), math.sin(az), 0))
        q = [p + d * L * s + V((0, 0, (0.10 if not seco else -0.02) * math.sin(PI * s * 0.7) * 1.2 - (0.10 if not seco else 0.22) * s ** 2)) for s in np.linspace(0, 1, 9)]
        t = MB()
        with t.soft():
            t.tube([tuple(c) for c in q], 0.002, seg=8, mat=m, radii=[0.0032 - 0.0018 * i / 8 for i in range(9)])
        mb.join(t)
        t.bm.free()
        for (i, s) in ((3, -1), (3, 1), (5, -1), (5, 1), (7, -1), (7, 1)):
            hoja(mb, q[i], az + s * rr.uniform(0.9, 1.25), rr.uniform(0, 25) - 40 * seco, 50, L * rr.uniform(0.30, 0.42), L * 0.22, FOLIO, 7, 4, 0.3, 0.12, rr.uniform(-0.5, 0.5), m, rr.uniform(0, 6))
        hoja(mb, q[8], az, -5 - 30 * seco, 45, L * 0.45, L * 0.27, FOLIO, 7, 4, 0.3, 0.12, 0, m, rr.uniform(0, 6))
    for k in range(4):
        f = rr.uniform(0.25, 0.8)
        p = St[int(f * 23)]
        az = rr.uniform(0, 6.28)
        d = V((math.cos(az), math.sin(az), 0))
        e = p + d * 0.075 + V((0, 0, -0.045))
        soga(mb, [p, p + d * 0.045 + V((0, 0, 0.004)), e], 0.0019, "vegetation", 8)
        for j in range(int(rr.integers(2, 4))):
            r = rr.uniform(0.018, 0.034)
            c = e + V((rr.normal(0, 0.014), rr.normal(0, 0.014), -0.012 - 0.036 * j))
            fruto(mb, c, r, "sign_red" if rr.random() < 0.55 else "vegetation", 5, 0.85, 0, 18)
            for i in range(5):
                hoja(mb, c + V((0, 0, r * 0.72)), i * 1.257, 18, 50, r * 0.9, r * 0.34, LANCE, 3, 2, 0.1)


def col(mb, x, y, z, rr, R=0.17):
    """Repollo: cogollo cerrado de hojas envueltas y corona de hojas abiertas y rizadas."""
    fruto(mb, (x, y, z + R * 0.52), R * 0.50, "vegetation", 0, 0.92, 0, 28)
    for k in range(20):
        f = k / 19
        az = 2.4 * k + rr.uniform(-0.2, 0.2)
        L = R * (0.95 + 0.75 * f) * rr.uniform(0.9, 1.1)
        el = 84 - 62 * f
        m = "hay" if f > 0.86 and rr.random() < 0.5 else "vegetation"
        b = V((x + math.cos(az) * R * 0.34 * (0.6 + 0.4 * f), y + math.sin(az) * R * 0.34 * (0.6 + 0.4 * f), z + R * 0.10 * (1 - f) + 0.004))
        hoja(mb, b, az, el, -48 + 78 * f, L, L * 0.98, lambda u: (0.30 + 0.70 * math.sin(PI * (0.10 + 0.78 * u)) ** 0.8) * (1 if u < 0.92 else 0.80), 11, 10, 0.30 - 0.25 * f, 0.10 + 0.10 * f, 0, m, rr.uniform(0, 6), 0.10)


def maiz(mb, x, y, z, rr, h=1.85):
    """Mata de maíz: caña con nudos, hojas arqueadas de orilla ondulada, espiga y elote con su totomoxtle."""
    lx, ly = rr.uniform(-0.07, 0.07), rr.uniform(-0.07, 0.07)
    pt = lambda f: V((x + lx * f * f, y + ly * f * f, z - 0.03 + (h + 0.03) * f))  # noqa: E731
    n = 40
    t = MB()
    with t.soft():
        t.tube([tuple(pt(i / n)) for i in range(n + 1)], 0.012, seg=12, mat="vegetation" if rr.random() < 0.6 else "hay", radii=[(0.0135 - 0.0075 * i / n) * (1.22 if i % 5 == 0 else 1.0) for i in range(n + 1)])
    mb.join(t)
    t.bm.free()
    a0 = rr.uniform(0, PI)
    for k in range(11):
        f = 0.10 + 0.075 * k
        az = a0 + PI * k + rr.uniform(-0.3, 0.3)
        seco = k < 3 or rr.random() < 0.15
        L = (0.46 + 0.38 * math.sin(PI * f)) * rr.uniform(0.9, 1.1)
        hoja(mb, pt(f), az, rr.uniform(56, 68), 120 if not seco else 175, L, 0.062, lambda u: min(1.0, 0.55 + u * 4) * (1 - u ** 2.4) ** 0.8, 18, 4, 0.42, 0.30, rr.uniform(-0.9, 0.9), "hay" if seco else "vegetation", rr.uniform(0, 6))
    p = pt(1.0)
    for k in range(9):                                       # espiga
        az, e = 2.4 * k, 1.35 if k == 0 else rr.uniform(0.75, 1.15)
        L = 0.24 if k == 0 else rr.uniform(0.13, 0.19)
        d = V((math.cos(az) * math.cos(e), math.sin(az) * math.cos(e), math.sin(e)))
        t = MB()
        with t.soft():
            q = [p + d * L * s + V((0, 0, -0.05 * s * s * (k > 0))) for s in np.linspace(0, 1, 15)]
            t.tube([tuple(c) for c in q], 0.003, seg=8, mat="hay", radii=[0.0016 + 0.0020 * (i % 2) * (i > 2) for i in range(15)])
        mb.join(t)
        t.bm.free()
    for k in range(int(rr.integers(1, 3))):                   # elotes
        f = 0.44 + 0.09 * k
        az = a0 + PI * k + 0.4
        M = frame(pt(f), *(lambda d: (d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()), d))(V((math.cos(az) * 0.42, math.sin(az) * 0.42, 0.9)).normalized()))
        lathe(mb, [(0.0, 0.0), (0.010, 0.0), (0.012, 0.03), (0.022, 0.06), (0.027, 0.11), (0.025, 0.17), (0.016, 0.22), (0.006, 0.245), (0.0, 0.248)], "vegetation", M, 18)
        for j in range(3):
            b = M @ V((0.016 * math.cos(2.1 * j), 0.016 * math.sin(2.1 * j), 0.05))
            hoja(mb, b, az + 2.1 * j, 70, -10 + 50 * (j == 1), 0.22, 0.05, LANCE, 9, 4, 0.6, 0.06, 0, "vegetation" if j else "hay")
        for j in range(12):
            e = M @ V((0, 0, 0.243))
            soga(mb, [e, e + V((0.012 * math.cos(j), 0.012 * math.sin(j), 0.028)), e + V((0.035 * math.cos(j * 1.3), 0.035 * math.sin(j * 1.3), 0.010 - 0.02 * (j % 3)))], 0.0008, "hay", 6)


def calabaza(mb, x, y, z, rr, L=1.5):
    """Guía de calabaza rastrera: hojas grandes en pecíolos, zarcillos y calabazas acanaladas."""
    a = rr.uniform(-0.3, 0.3)
    P = [V((x + L * f, y + 0.16 * math.sin(5 * f + a * 9), z + 0.018 + 0.03 * abs(math.sin(9 * f)))) for f in np.linspace(0, 1, 40)]
    t = MB()
    with t.soft():
        t.tube([tuple(p) for p in P], 0.006, seg=12, mat="vegetation", radii=[0.0085 - 0.005 * i / 39 for i in range(40)])
    mb.join(t)
    t.bm.free()
    for k in range(13):
        p = P[2 + int(35 * k / 12)]
        az = a + (1.4 if k % 2 else -1.4) + rr.uniform(-0.5, 0.5)
        h = rr.uniform(0.12, 0.25)
        e = p + V((0.07 * math.cos(az), 0.07 * math.sin(az), h))
        soga(mb, suaviza([p, p + V((0.02 * math.cos(az), 0.02 * math.sin(az), h * 0.55)), e], 4, 170), 0.0038, "vegetation", 10)
        W = rr.uniform(0.17, 0.27)
        s = "hay" if rr.random() < 0.12 else "vegetation"
        hoja(mb, e - V((math.cos(az), math.sin(az), 0)) * W * 0.16, az, 8, 45, W, W * 1.12, lambda u: (0.55 + 0.45 * math.sin(PI * min(0.999, u + 0.06) ** 0.7) if u < 0.5 else max(0.02, math.sin(PI * min(0.999, u) ** 0.8) ** 0.7)) * (1 + 0.13 * math.sin(u * 22)), 11, 10, 0.24, 0.13, 0, s, rr.uniform(0, 6), 0.07)
    for k in range(2):
        p = P[int(39 * (0.35 + 0.40 * k))]
        r = rr.uniform(0.10, 0.145)
        c = p + V((0.02, -0.17 if k else 0.17, r * 0.66 - 0.01))
        fruto(mb, c, r, "sign_red" if k else "paint_yellow", 11, 0.74, 0, 66)
        soga(mb, suaviza([c + V((0, 0, r * 0.60)), c + V((0.015, 0, r * 0.60 + 0.04)), p + V((0, 0, 0.05)), p], 4, 170), 0.006, "wood", 10)


HL, HW, HH = 3.60, 1.24, 0.34


def cama_huerto(seed=0, cultivo="jitomate", cajon="tablas"):
    """Cama de cultivo de 3,6 x 1,24 m: cajón de tablas de tarima, lámina con varilla o block; tierra aporcada con terrones, cultivo y letrero."""
    mb = MB()
    rr = rng(seed)
    L, W, H = HL, HW, HH
    if cajon == "tablas":
        for s in (-1, 1):
            for j in range(3):
                z = 0.058 + 0.112 * j
                cut = rr.uniform(-0.6, 0.6)
                for (a, b) in ((-L / 2, cut - 0.003), (cut + 0.003, L / 2)):
                    wood(mb, (a, s * W / 2, z), (b, s * W / 2 + rr.uniform(-0.006, 0.006), z + rr.uniform(-0.004, 0.004)), 0.106, 0.024, "wood_grey", up=(0, s, 0), seed=int(rr.integers(9999)))
            for j in range(3):
                z = 0.058 + 0.112 * j
                wood(mb, (s * (L / 2 + 0.013), -W / 2 - 0.012, z), (s * (L / 2 + 0.013), W / 2 + 0.012, z), 0.106, 0.024, "wood_grey", up=(s, 0, 0), seed=int(rr.integers(9999)))
            for x in (-L / 2 + 0.05, -0.62, 0.66, L / 2 - 0.05):
                wood(mb, (x, s * (W / 2 + 0.035), -0.05), (x + rr.uniform(-0.02, 0.02), s * (W / 2 + 0.035), H + rr.uniform(0.04, 0.14)), 0.055, 0.045, "wood", up=(0, s, 0), seed=int(rr.integers(9999)))
    elif cajon == "lamina":
        for s in (-1, 1):
            for (a, w) in ((-L / 2, 1.27), (-L / 2 + 1.20, 1.27), (-L / 2 + 2.40, 1.20)):
                q = MB()
                sheet(q, _T(0, 0, 0), H + 0.02, 0.0, w, "metal_rust" if rr.random() < 0.5 else "galvanized", bend=0.012, seed=int(rr.integers(9999)), nz=14)
                mb.join(q, _T(a, s * W / 2 + 0.004 * (a > -1), H + 0.02) @ _Ry(90))
                q.bm.free()
            q = MB()
            sheet(q, _T(0, 0, 0), H + 0.02, 0.0, W, "galvanized", bend=0.012, seed=int(rr.integers(9999)), nz=12)
            mb.join(q, _T(s * L / 2, -W / 2, H + 0.02) @ _Rz(90) @ _Ry(90))
            q.bm.free()
            for x in np.linspace(-L / 2 + 0.03, L / 2 - 0.03, 6):
                pipe(mb, [(x, s * (W / 2 + 0.022), -0.05), (x + rr.uniform(-0.02, 0.02), s * (W / 2 + 0.024), H + rr.uniform(0.05, 0.12))], 0.0065, "metal_rust", 0.0, 12)
            loft(mb, [[(x, s * W / 2 + y, H + 0.014 + z) for (y, z) in ((-0.016, -0.02), (-0.013, 0.012), (0.013, 0.012), (0.016, -0.02), (0.012, -0.02), (0.010, 0.008), (-0.010, 0.008), (-0.012, -0.02))] for x in (-L / 2, L / 2)], "rubber")      # manguera partida en el canto
    else:
        from .escuela_campo import cinder_block
        n = 9
        for s in (-1, 1):
            for j in range(2):
                for k in range(n):
                    x = -L / 2 + 0.2 + (L - 0.4) * k / (n - 1)
                    if j == 1 and k == 6 and s < 0:
                        continue
                    q = MB()
                    cinder_block(q, _T(0, 0, 0), int(rr.integers(99)))
                    co = np.array([v.co[:] for v in q.bm.verts])
                    c, lo = (co.min(0) + co.max(0)) / 2, co.min(0)
                    mb.join(q, _T(x, s * (W / 2 - 0.02), j * (co.max(0)[2] - lo[2] + 0.002)) @ _Rz(float(rr.uniform(-2.5, 2.5))) @ _T(-c[0], -c[1], -lo[2]))
                    q.bm.free()
        for s in (-1, 1):                                    # cabeceras
            for j in range(2):
                for y in (-0.205, 0.205):
                    q = MB()
                    cinder_block(q, _T(0, 0, 0), int(rr.integers(99)))
                    co = np.array([v.co[:] for v in q.bm.verts])
                    c, lo = (co.min(0) + co.max(0)) / 2, co.min(0)
                    mb.join(q, _T(s * (L / 2 + 0.105), y, j * (co.max(0)[2] - lo[2] + 0.002)) @ _Rz(90 + float(rr.uniform(-2.5, 2.5))) @ _T(-c[0], -c[1], -lo[2]))
                    q.bm.free()
    zs = {"tablas": H - 0.05, "lamina": H - 0.05, "block": 0.33}[cajon]
    w2, l2 = (W / 2 - 0.013, L / 2 - 0.001) if cajon != "block" else (W / 2 - 0.10, L / 2 - 0.02)
    sur = 2 if cultivo in ("maiz", "jitomate") else 1

    def zt(x, y):
        e = max(0.0, 1 - (w2 - abs(y)) / 0.10)
        return zs + 0.050 * abs(math.cos(PI * (y / w2 * sur + (0.5 if sur == 1 else 0.5) * 0))) ** 1.5 * (1 - e) - 0.03 * e + 0.016 * nz(x * 5 + seed, y * 6, 1) + 0.008 * nz(x * 17, y * 17, seed)
    surf(mb, lambda u, v: (-l2 + 2 * l2 * u, -w2 + 2 * w2 * v, zt(-l2 + 2 * l2 * u, -w2 + 2 * w2 * v)), 110, 40, "debris_fine")
    for (a, b) in (((-l2, -w2), (l2, -w2)), ((l2, w2), (-l2, w2)), ((l2, -w2), (l2, w2)), ((-l2, w2), (-l2, -w2))):          # cara de la tierra contra el cajón
        surf(mb, lambda u, v, a=a, b=b: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 0.002 + (zt(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u) - 0.002) * v), 40, 3, "debris_fine")
    for _ in range(90):                                      # terrones y paja
        x, y, s = rr.uniform(-l2 + 0.05, l2 - 0.05), rr.uniform(-w2 + 0.05, w2 - 0.05), rr.uniform(0.008, 0.024)
        fruto(mb, (x, y, zt(x, y) + s * 0.25), s, "debris_fine", 5, rr.uniform(0.6, 0.9), 0, 10)
    for _ in range(120):
        x, y, a, q = rr.uniform(-l2 + 0.1, l2 - 0.1), rr.uniform(-w2 + 0.06, w2 - 0.06), rr.uniform(0, 6.28), rr.uniform(0.05, 0.14)
        d = V((math.cos(a), math.sin(a), 0)) * q
        soga(mb, [(x, y, zt(x, y) + 0.006), (x + d.x / 2, y + d.y / 2, zt(x + d.x / 2, y + d.y / 2) + 0.014), (x + d.x, y + d.y, zt(x + d.x, y + d.y) + 0.005)], 0.0016, "hay", 6)
    if cultivo == "jitomate":
        for i in range(6):
            for y in (-0.30, 0.30):
                if rr.random() < 0.9:
                    x = -L / 2 + 0.34 + 0.585 * i + rr.uniform(-0.03, 0.03)
                    jitomate(mb, x, y, zt(x, y), rr, rr.uniform(0.95, 1.30))
    elif cultivo == "col":
        for i in range(8):
            for y in (-0.36, 0.02, 0.38):
                if rr.random() < 0.88:
                    x = -L / 2 + 0.28 + 0.435 * i + (0.2 if y == 0.02 else 0) * (i < 7) + rr.uniform(-0.03, 0.03)
                    col(mb, x, y, zt(x, y), rr, rr.uniform(0.11, 0.18))
    elif cultivo == "maiz":
        for i in range(10):
            for y in (-0.30, 0.30):
                if rr.random() < 0.92:
                    x = -L / 2 + 0.22 + 0.35 * i + rr.uniform(-0.03, 0.03)
                    maiz(mb, x, y, zt(x, y), rr, rr.uniform(1.45, 2.0))
    else:
        for (x, y) in ((-L / 2 + 0.15, -0.26), (-L / 2 + 0.25, 0.28), (0.05, -0.05)):
            calabaza(mb, x, y, zt(x, y) - 0.005, rr, rr.uniform(1.4, 1.65))
    # letrero
    x = -L / 2 + 0.10
    wood(mb, (x, -W / 2 + 0.10, zs - 0.05), (x, -W / 2 + 0.10, zs + 0.34), 0.030, 0.018, "wood", up=(0, 1, 0), seed=seed + 5)
    M = _T(x + 0.02, -W / 2 + 0.082, zs + 0.27) @ _Ry(float(rr.uniform(-5, 5)))
    bx(mb, (-0.13, -0.006, -0.055), (0.13, 0.006, 0.055), "wood_worn", r=0.003, m=M)
    q = MB()
    txt = {"jitomate": "TOMATO", "col": "CABBAGE", "maiz": "CORN", "calabaza": "SQUASH"}[cultivo]
    ce.text(q, txt, 0.052, 0.0015, "paint_white", None, align="CENTER", bold=True, res=6)
    co = np.array([v.co[:] for v in q.bm.verts])
    c = (co.min(0) + co.max(0)) / 2
    plano = co[:, 1].max() - co[:, 1].min() > 0.01
    mb.join(q, M @ _T(0, -0.0068, 0) @ (_Rx(90) if plano else _T(0, 0, 0)) @ _T(-c[0], -c[1], -c[2]))
    q.bm.free()
    return mb


# ============================================================================================================ carpa comedor
CL, CW = 11.4, 5.8


def carpa_comedor(seed=0):
    """Carpa comedor: tres paños de lona cosidos y parchados sobre cumbrera de palo rollizo, cuatro pares de horcones, amarres de mecate, vientos a
    estacas, un costado enrollado y otro con cortina. Largo en X (11,4 m), abierta por los dos hastiales; claro interior de 5,8 m."""
    mb = MB()
    rr = rng(seed)
    X = [-CL / 2 + 0.25, -CL / 6, CL / 6, CL / 2 - 0.25]
    HC, HE = 3.40, 2.10
    ej = []
    for x in X:
        a = V((x + rr.uniform(-0.05, 0.05), rr.uniform(-0.04, 0.04), HC - 0.075))
        log_post(mb, (x, 0, -0.06), a, 0.068, 0.054, "wood_grey", rr, top=True, checks=2)
        ej.append(a)
    for a, b in zip(ej[:-1], ej[1:]):                         # cumbrera
        d = (b - a).normalized() * 0.28
        log_post(mb, a - d + V((0, 0.012 if a is ej[1] else -0.012, 0.050)), b + d * 0.6 + V((0, 0.012 if a is ej[1] else -0.012, 0.046)), 0.046, 0.040, "wood_grey", rr, checks=1)
    for a in ej:
        amarre(mb, a + V((0, 0, 0.0)), (0, 0, 1), 0.060, 0.09, 0.0055, seed=1)
        amarre(mb, a + V((0.10, 0, 0.050)), (1, 0, 0), 0.056, 0.06, 0.0055, seed=2)
    ey = {}
    for s in (-1, 1):
        for i, x in enumerate(X):
            p = V((x + rr.uniform(-0.06, 0.06), s * CW / 2 + rr.uniform(-0.04, 0.04), HE - 0.03))
            log_post(mb, (x + rr.uniform(-0.04, 0.04), s * (CW / 2 - 0.02), -0.06), p, 0.052, 0.040, "wood_grey", rr, checks=1)
            ey[s, i] = p

    def nudo(x, s):
        """Altura del alero en x: apoyada en los horcones, colgada entre ellos."""
        for i in range(3):
            if X[i] <= x <= X[i + 1]:
                f = (x - X[i]) / (X[i + 1] - X[i])
                return -0.17 * math.sin(PI * f) ** 1.15
        return -0.05

    def lona(u, v):
        x = -CL / 2 - 0.10 + (CL + 0.20) * u
        y = (v - 0.5) * 2                                     # -1..1
        s = -1 if y < 0 else 1
        t = min(1.0, abs(y) / 0.93)                           # 0 cumbrera, 1 alero
        i = min(range(4), key=lambda k: abs(X[k] - x))
        dp = abs(x - X[i])
        zc, ze = HC + 0.030 - 0.02 * math.sin(3 * x), HE + 0.012 + nudo(x, s)
        yy = s * (CW / 2 + 0.05) * t
        z = zc + (ze - zc) * t - 0.16 * math.sin(PI * t) * (0.35 + 0.65 * min(1, dp / 1.6))
        z += 0.022 * math.sin(PI * t) * nz(x * 1.6, t * 2.5, s + 3) + 0.010 * nz(x * 5, t * 4 + s, 7)
        a = math.atan2(t * 2.6, (x - X[i]) + 1e-6)            # arrugas de tensión que irradian de cada horcón
        z += 0.016 * max(0, 1 - dp / 1.4) * math.sin(a * 17) * (t * (1 - t) * 3.2 + 0.25 * t) * (t > 0.04)
        if abs(y) > 0.93:                                     # faldón que cuelga
            q = (abs(y) - 0.93) / 0.07
            z = ze - 0.26 * q + 0.02 * nz(x * 4, 0, s) * q
            yy = s * (CW / 2 + 0.05 + 0.025 * math.sin(x * 9 + s) * q + 0.03 * q)
        yy += 0.0
        return (x, yy, z)
    rot = [(rr.uniform(0.08, 0.92), rr.choice([0.22, 0.30, 0.68, 0.77]), rr.uniform(0.008, 0.02), rr.uniform(0.02, 0.05)) for _ in range(5)]

    def roto(u, v):
        if (v < 0.012 or v > 0.988) and nz(u * 60, v * 3, 5) > 0.10:      # orilla deshilachada
            return True
        return any(math.hypot((u - a) / p, (v - b) / q) < 1 + 0.5 * nz(u * 90, v * 50, 2) for (a, b, p, q) in rot)
    rasga(mb, lona, 260, 116, "canvas", None, 0.0030, None, None, roto, lambda u, v: "canvas" if u < 0.345 or u > 0.68 else "geotextile")

    def nrm(u, v, e=0.003):
        p = V(lona(u, v))
        n = (V(lona(u + e, v)) - p).cross(V(lona(u, v + e)) - p)
        n = n.normalized() if n.length > 1e-12 else V((0, 0, 1))
        return p, (n if n.z > 0 else -n)

    def parche(u0, u1, v0, v1, mat, k):
        def f(u, v):
            uu = u0 + (u1 - u0) * (u + 0.02 * nz(v * 5, 0, k)) + 0.004 * nz(v * 9, k, 1) * abs(2 * u - 1)
            vv = v0 + (v1 - v0) * v + 0.006 * nz(u * 9, k, 2) * abs(2 * v - 1)
            p, n = nrm(uu, vv)
            return tuple(p + n * (0.0045 + 0.003 * abs(nz(u * 7, v * 7, k))))
        surf(mb, f, 34, 30, mat, None, 0.0022)
        for (a, b) in (((0.03, 0.03), (0.97, 0.03)), ((0.97, 0.03), (0.97, 0.97)), ((0.97, 0.97), (0.03, 0.97)), ((0.03, 0.97), (0.03, 0.03))):          # costura a mano
            t = MB()
            n = 26
            with t.soft():
                for j in range(n):
                    A, B = [f(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g) for g in ((j + 0.15) / n, (j + 0.75) / n)]
                    m = (V(A) + V(B)) / 2 + V((0, 0, 0.0035))
                    t.tube([A, tuple(m), B], 0.0016, seg=6, mat="burlap")
            mb.join(t)
            t.bm.free()
    for k, (u, v, w, h, m) in enumerate(((0.15, 0.20, 0.09, 0.13, "geotextile"), (0.52, 0.28, 0.11, 0.17, "burlap"), (0.80, 0.16, 0.08, 0.11, "wool_blue"), (0.30, 0.72, 0.10, 0.16, "plastic_blue"), (0.60, 0.80, 0.09, 0.10, "canvas"), (0.86, 0.66, 0.08, 0.18, "burlap"))):
        parche(u - w / 2, u + w / 2, v - h / 2, v + h / 2, m, k)
    for u in (0.345, 0.68):                                   # costuras entre paños
        surf(mb, lambda a, v, u=u: tuple(nrm(u + (a - 0.5) * 0.008, 0.02 + 0.96 * v)[0] + nrm(u, 0.02 + 0.96 * v)[1] * (0.004 + 0.002 * math.sin(PI * a))), 4, 150, "canvas", None, 0.003)
    # vientos, ojales y estacas
    for s in (-1, 1):
        for i in range(4):
            p = V((X[i], s * (CW / 2 + 0.05), HE + 0.02))
            q = V((X[i] + rr.uniform(-0.25, 0.25), s * (CW / 2 + rr.uniform(1.25, 1.55)), 0.10))
            soga(mb, [p, p.lerp(q, 0.5) - V((0, 0, 0.05)), q], 0.005)
            amarre(mb, ey[s, i] - V((0, 0, 0.03)), (0, 0, 1), 0.043, 0.045, 0.005, seed=i)
            d = V((0, s * 0.35, 1)).normalized()
            pipe(mb, [q - d * 0.22, q + d * 0.09], 0.0085, "metal_rust", 0.0, 14)
            amarre(mb, q, d, 0.0085, 0.03, 0.005, seed=i + 4)
    # costado enrollado (norte) y cortina corrida (sur)
    for i in (0, 1):
        a, b = X[i] + 0.1, X[i + 1] - 0.1

        def rollo(u, v, a=a, b=b):
            t = 2 * PI * v
            x = a + (b - a) * u
            r = 0.085 * (1 + 0.16 * nz(x * 3, math.cos(t), 2) + 0.05 * math.sin(3 * t + x * 5)) * (1 - 0.22 * math.exp(-((u - 0.25) / 0.02) ** 2) - 0.22 * math.exp(-((u - 0.75) / 0.02) ** 2))
            return (x, CW / 2 - 0.045 + r * math.cos(t) * 0.9, HE - 0.17 + nudo(x, 1) + r * math.sin(t))
        surf(mb, rollo, 90, 24, "canvas")
        for f in (0.25, 0.75):
            x = a + (b - a) * f
            c = V((x, CW / 2 - 0.045, HE - 0.17 + nudo(x, 1)))
            soga(mb, [c + V((0, 0.075 * math.cos(t), 0.078 * math.sin(t))) for t in np.linspace(PI / 2, 2.5 * PI, 26)] + [c + V((0, 0.02, 0.17))], 0.005)
    xa = X[0] + 0.05

    def cortina(u, v):
        w = 1.35
        x = xa + w * u
        z = HE - 0.10 + nudo(x, -1) - (HE - 0.13) * v
        return (x + 0.04 * v * math.sin(u * 9), -CW / 2 + 0.05 * math.sin(u * 34 + 1.2 * math.sin(v * 3)) * (0.35 + 0.65 * v) + 0.015 * nz(u * 7, v * 5, 3), max(0.02, z))
    rasga(mb, cortina, 110, 56, "canvas", None, 0.0028, None, None, lambda u, v: v > 0.96 and nz(u * 25, 0, 1) > 0.05)
    return mb


# ============================================================================================================ portón de chatarra y asiento
def hoja_porton(w=2.75, h=2.45, seed=0, lado=1):
    """Hoja de portón soldada con lo que hubo: bastidor de tubo, láminas y placas de distinto origen, malla de varilla arriba, tornapunta, rueda en la
    punta, goznes al poste y púas. La bisagra queda en x = 0 y la hoja corre hacia +X (lado = 1) o -X (lado = -1)."""
    mb = MB()
    r = rng(seed)
    R, m = 0.0302, "metal_paint"
    z0 = 0.12
    pipe(mb, [(0.05, 0, z0), (0.05, 0, h), (w, 0, h), (w, 0, z0), (0.065, 0, z0)], R, m, 0.012, 24)
    for z in (0.92, 1.72):
        pipe(mb, [(0.05, 0, z), (w, 0, z)], R * 0.8, m, 0.0, 22)
    pipe(mb, [(0.07, 0.036, 0.16), (w - 0.03, 0.036, 1.70)], R * 0.7, "metal_rust", 0.0, 20)
    for (x, z) in ((0.05, z0), (0.05, h), (w, h), (w, z0), (0.05, 0.92), (w, 0.92), (0.05, 1.72), (w, 1.72)):
        t = MB()
        with t.soft():
            t.tube([(x + 0.031 * math.cos(a), -0.012 + 0.028 * math.sin(a) * 0.4 - 0.016, z + 0.031 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)], 0.004, seg=10, mat="metal_rust", caps=False)
        mb.join(t)
        t.bm.free()
    # forro: láminas, un cofre aplanado y placa de señal vieja por detrás
    x, k = 0.02, 0
    mats = ["roof_metal", "metal_rust", "galvanized", "locker_green", "roof_metal_light"]
    while x < w - 0.12:
        a = min(float(r.uniform(0.62, 0.82)), w + 0.06 - x)
        sheet(mb, _T(x, -0.042 - 0.012 * (k % 2), 0) @ _Ry(float(r.uniform(-1.5, 1.5))), a, 0.05 + float(r.uniform(0, 0.05)), 1.72 + float(r.uniform(-0.05, 0.22)), mats[(k + seed) % 5], bend=0.02, seed=seed * 7 + k, screws=(0.14, 0.92, 1.66), nz=16)
        x += a - 0.07
        k += 1
    M = _T(w * 0.52, -0.068, 0.42) @ _Ry(float(r.uniform(-5, 5)))
    pl = [(p[0], p[1]) for p in rr_pts(1.05, 0.72, 0.05, 5)]
    loft(mb, [[M @ V((px, -d, pz + 0.36)) for (px, pz) in pl] for d in (0.0, 0.004)], "metal_rust")
    for (px, pz) in ((-0.46, 0.05), (0.46, 0.05), (-0.46, 0.67), (0.46, 0.67), (0.0, 0.05), (0.0, 0.67)):
        hexbolt(mb, M @ V((px, -0.004, pz)), (0, -1, 0), 0.014)
    for _ in range(9):                                       # impactos de bala con cráter
        px, pz, a = r.uniform(-0.44, 0.44), r.uniform(0.1, 0.62), r.uniform(0.005, 0.009)
        lathe(mb, [(0.0, 0.0006), (a * 0.6, 0.001), (a, 0.0038), (a * 1.4, 0.002), (a * 2.3, 0.0)], "steel", M @ _T(px, -0.004, pz) @ _Rx(90), 18)
    # malla de varilla y púas
    for x in np.arange(0.18, w - 0.05, 0.145):
        p = [V((x, 0.004, 1.70)), V((x + r.uniform(-0.01, 0.01), 0.004, h - 0.01)), V((x + r.uniform(-0.03, 0.03), r.uniform(-0.05, 0.02), h + r.uniform(0.14, 0.24)))]
        pipe(mb, p, 0.0065, "metal_rust", 0.02, 12)
        lathe(mb, [(0.0, 0.0), (0.0065, 0.0), (0.0, 0.035)], "metal_rust", frame(p[2], *(lambda d: (d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()), d))((p[2] - p[1]).normalized())), 12)
    for z in (1.90, 2.08, 2.26):
        pipe(mb, [(0.05, 0.016, z), (w, 0.016, z)], 0.0055, "metal_rust", 0.0, 12)
    # goznes, pasador, rueda
    for z in (0.42, 1.98):
        lathe(mb, [(0.0, -0.06), (0.026, -0.06), (0.026, 0.06), (0.0, 0.06)], "metal_rust", _T(0.0, 0.0, z), 28)
        lathe(mb, [(0.0, -0.10), (0.013, -0.10), (0.013, 0.075), (0.017, 0.080), (0.012, 0.092), (0.0, 0.094)], "steel", _T(0.0, 0.0, z), 20)
        solera(mb, [(0.02, -0.036, z), (0.42, -0.036, z)], 0.055, 0.008, "metal_rust", normal=(0, 0, 1))
        for q in (0.12, 0.24, 0.36):
            hexbolt(mb, (q, -0.040, z), (0, -1, 0), 0.013)
    pipe(mb, [(w - 0.44, -0.090, 1.16), (w + 0.10, -0.090, 1.16)], 0.0135, "steel", 0.0, 20)
    pipe(mb, [(w - 0.36, -0.090, 1.16), (w - 0.36, -0.16, 1.14)], 0.010, "steel", 0.0, 16)
    for q in (w - 0.26, w - 0.06):
        t = MB()
        solera(t, fillet([V((-0.045, 0.030, 0)), V((-0.022, 0.030, 0)), V((-0.022, -0.020, 0)), V((0.022, -0.020, 0)), V((0.022, 0.030, 0)), V((0.045, 0.030, 0))], 0.012, 4), 0.030, 0.005, "metal_rust", normal=(0, 0, 1))
        mb.join(t, _T(q, -0.090, 1.16) @ _Ry(90))
        t.bm.free()
    lathe(mb, [(0.0, -0.022), (0.050, -0.022), (0.060, -0.016), (0.060, 0.016), (0.050, 0.022), (0.0, 0.022)], "rubber", _T(w - 0.10, 0.0, 0.060) @ _Rx(90), 40)
    pipe(mb, [(w - 0.10, -0.034, 0.060), (w - 0.10, 0.034, 0.060)], 0.008, "steel", 0.0, 16)
    for s in (-1, 1):
        solera(mb, [(w - 0.10, s * 0.029, 0.045), (w - 0.10, s * 0.029, 0.150)], 0.030, 0.005, "metal_rust", normal=(1, 0, 0))
    if lado < 0:
        q = MB()
        q.join(mb, Matrix.Scale(-1, 4, (1, 0, 0)))
        import bmesh
        bmesh.ops.reverse_faces(q.bm, faces=q.bm.faces[:])
        mb.bm.free()
        return q
    return mb


def asiento_camion(seed=0, w=1.30):
    """Asiento corrido de camión, desmontado y puesto como sillón: cojín y respaldo de vinil con costuras y ribete, armazón de tubo y ángulo."""
    mb = MB()
    r = rng(seed)

    def cojin(M, w, d, h, n, k):
        """Cojín blando de canales: abombado, con costuras hundidas, ribete en el contorno y una rasgadura."""
        def f(u, v, up=1):
            x, y = (u - 0.5) * w, (v - 0.5) * d
            e = min(min(u, 1 - u) * w, min(v, 1 - v) * d)
            b = min(1.0, e / 0.05)
            z = h * 0.5 * math.sqrt(max(0.0, 1 - (1 - b) ** 2))
            can = abs(math.cos(PI * u * n))
            z += (0.016 * (1 - (1 - can) ** 5) - 0.010) * b if up > 0 else 0
            z -= 0.030 * math.exp(-((u - 0.30) / 0.16) ** 2 - ((v - 0.5) / 0.3) ** 2) * (up > 0)
            z += 0.003 * nz(x * 9, y * 9, k) * b
            return (x, y, z if up > 0 else -z)
        rasga(mb, lambda u, v: f(u, v), 96, 40, "vinyl", M, 0.004, "burlap", None, lambda u, v: math.hypot((u - 0.66) / 0.05, (v - 0.55) / 0.13) < 1 + 0.4 * nz(u * 30, v * 20, k))
        surf(mb, lambda u, v: f(1 - u, v, -1), 48, 20, "vinyl", M)
        surf(mb, lambda u, v: (lambda p: (p[0], p[1], p[2] - 0.014))(f(0.55 + 0.22 * u, 0.30 + 0.5 * v)), 20, 20, "burlap", M)      # borra que asoma
        P = [M @ V((p[0], p[1], 0.0)) for p in rr_pts(w + 0.002, d + 0.002, 0.045, 8)]
        t = MB()
        with t.soft():
            t.tube([tuple(p) for p in P + [P[0]]], 0.0055, seg=12, mat="vinyl", caps=False)
        mb.join(t)
        t.bm.free()
    cojin(_T(0, -0.02, 0.36) @ _Rx(5), w, 0.52, 0.17, 7, seed)
    cojin(_T(0, 0.285, 0.70) @ _Rx(101), w, 0.52, 0.13, 7, seed + 3)
    for s in (-1, 1):
        x = s * (w / 2 - 0.10)
        pipe(mb, [(x, -0.24, 0.27), (x, 0.25, 0.29), (x, 0.345, 0.93)], 0.0125, "metal_rust", 0.05, 18)
        for y in (-0.20, 0.22):
            pipe(mb, [(x, y, 0.28), (x, y + (0.02 if y > 0 else -0.02), 0.012)], 0.0125, "metal_rust", 0.0, 18)
        solera(mb, [(x, -0.27, 0.005), (x, 0.29, 0.005)], 0.045, 0.006, "metal_rust", normal=(1, 0, 0))
    for (y, z) in ((-0.23, 0.27), (0.24, 0.29), (0.345, 0.90)):
        pipe(mb, [(-w / 2 + 0.05, y, z), (w / 2 - 0.05, y, z)], 0.0125, "metal_rust", 0.0, 18)
    del r
    return mb
