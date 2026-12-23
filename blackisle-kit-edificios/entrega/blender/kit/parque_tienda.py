"""parque_tienda.py — tienda de cumbrera del campamento del parque (PAR_1): lona de paños cosidos con caída simulada.

La tela se resuelve con dinámica de posiciones (malla de 4 cm; hilos, sesgo y doblez como restricciones de distancia): cuelga de la cumbrera, jala hacia los
amarres y se apoya en el piso. Sobre esa superficie van costuras, refuerzos, ojillos y remiendos. Entrada a -Y; largo en Y; z = 0 en el piso."""
import math

import numpy as np
from mathutils import Matrix, Vector

from .common import MB, rng
from .escuela import _Ry, _Rz, _T, frame
from .escuela_campo import _guy, cinder_block
from .escuela_mob import surf
from .escuela_ruina import brick
from .farm import log_post
from .parque import lathe, nz

PI = math.pi


def _par(P, W, a, b, L, k=1.0, kc=None):
    """Una tanda de restricciones de distancia entre las rebanadas a y b (sin vértices repetidos). kc: rigidez a la compresión."""
    A, B = P[a], P[b]
    d = B - A
    n = np.sqrt((d * d).sum(-1)) + 1e-9
    wa, wb = W[a], W[b]
    e = (n - L) / n / np.maximum(wa + wb, 1e-9)
    e = np.where(n > L, e * k, e * (k if kc is None else kc))[..., None] * d
    P[a] = A + e * wa[..., None]
    P[b] = B - e * wb[..., None]


def simula(P, W, R, fuerza=(0, 0, -9.8), pasos=150, sub=14, piso=None, doblez=0.22, viento=None, clamp=None, frena=0.965, topes=()):
    """P: posiciones iniciales (nu, nv, 3). W: 0 = fijo, 1 = libre. R: malla de reposo (define los largos de los hilos).
    topes: [(anclas (nu, nv, 3), largo máximo (nu, nv))]: la tela no se aleja de un amarre más de lo que mide (evita que se estire en paños largos)."""
    P = P.copy()
    S = slice
    J = []
    for (di, dj, k, kc) in ((1, 0, 1.0, 0.8), (0, 1, 1.0, 0.8), (1, 1, 0.45, 0.25), (1, -1, 0.45, 0.25), (3, 0, 0.0, doblez), (0, 3, 0.0, doblez)):
        nu, nv = P.shape[:2]
        for f in range(2 * max(di, 1)) if di else (0,):
            for g in range(2 * abs(dj)) if (dj and not di) else (0,):
                if di:
                    m = 2 * di
                    ia = np.arange(f, nu - di, m) if di == 1 else np.arange(f, nu - di, m)
                    ja = np.arange(0, nv) if dj == 0 else (np.arange(0, nv - 1) if dj > 0 else np.arange(1, nv))
                else:
                    ia, ja = np.arange(0, nu), np.arange(g, nv - dj, 2 * dj)
                if len(ia) == 0 or len(ja) == 0:
                    continue
                a, b = np.ix_(ia, ja), np.ix_(ia + di, ja + dj)
                L = np.sqrt(((R[a] - R[b]) ** 2).sum(-1))
                J.append((a, b, L * (1.0 if di < 3 and dj < 3 else 0.97), k, kc))
    V = np.zeros_like(P)
    F = np.array(fuerza, float)
    dt = 1 / 60
    libre = W[..., None] > 0
    for t in range(pasos):
        V *= frena if t < pasos - 30 else 0.80
        a = F if viento is None else F + viento
        X = P + np.where(libre, V * dt + a * dt * dt, 0)
        for _ in range(sub):
            for (p, q, L, k, kc) in J:
                _par(X, W, p, q, L, k, kc)
            for (A, L) in topes:
                d = X - A
                n = np.sqrt((d * d).sum(-1)) + 1e-9
                X = np.where(((n > L) & (W > 0))[..., None], A + d * (L / n)[..., None], X)
            if piso is not None:
                X[..., 2] = np.maximum(X[..., 2], piso)
            if clamp is not None:
                clamp(X)
        V = (X - P) / dt
        P = X
    return P


def _fino(A, k=2):
    """Remuestreo de Catmull-Rom por k en ambos ejes: quita el facetado de la malla de cálculo."""
    for ax in (0, 1):
        A = np.moveaxis(A, ax, 0)
        n = len(A)
        t = np.linspace(0, n - 1, (n - 1) * k + 1)
        i = np.minimum(t.astype(int), n - 2)
        f = (t - i).reshape((-1,) + (1,) * (A.ndim - 1))
        E = np.concatenate([2 * A[:1] - A[1:2], A, 2 * A[-1:] - A[-2:-1]])
        p0, p1, p2, p3 = E[i], E[i + 1], E[i + 2], E[i + 3]
        A = 0.5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3)
        A = np.moveaxis(A, 0, ax)
    return A


class Tela:
    """Superficie ya simulada: punto(u, v, h) da la posición a h metros por fuera de la cara."""

    def __init__(self, P, fuera):
        self.P = _fino(P)
        du = np.gradient(self.P, axis=0)
        dv = np.gradient(self.P, axis=1)
        n = np.cross(du, dv)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        s = np.sign((n * fuera(self.P)).sum(-1).mean()) or 1.0
        self.N, self.s = n * s, s
        self.nu, self.nv = self.P.shape[0] - 1, self.P.shape[1] - 1

    def punto(self, u, v, h=0.0):
        a, b = min(max(u, 0), 1) * self.nu, min(max(v, 0), 1) * self.nv
        i, j = min(int(a), self.nu - 1), min(int(b), self.nv - 1)
        f, g = a - i, b - j
        q = lambda A: (A[i, j] * (1 - f) + A[i + 1, j] * f) * (1 - g) + (A[i, j + 1] * (1 - f) + A[i + 1, j + 1] * f) * g
        p = q(self.P)
        return Vector(p + q(self.N) * h if h else p)

    def hoja(self, mb, mat, g=0.0022, matf=None):
        surf(mb, lambda u, v: self.punto(u, v), self.nu, self.nv, mat, thick=g * self.s, matf=matf)

    def cinta(self, mb, a, b, w, mat, h=0.0016, n=None, along="v"):
        """Refuerzo cosido entre los parámetros a = (u, v) y b, de ancho w (en parámetro transversal), con sus dos pespuntes."""
        n = n or max(8, int(max(abs(b[0] - a[0]) * self.nu, abs(b[1] - a[1]) * self.nv)))
        per = (w, 0.0) if along == "v" else (0.0, w)

        def f(s, t):
            u, v = a[0] + (b[0] - a[0]) * s + per[0] * (t - 0.5), a[1] + (b[1] - a[1]) * s + per[1] * (t - 0.5)
            return self.punto(u, v, h * (0.35 if t in (0.0, 1.0) else 1.0))
        surf(mb, f, n, 4, mat, thick=0.0010 * self.s * (1 if along == "v" else -1))
        T = MB()
        for t in (0.2, 0.8):
            m = n
            T.tube([self.punto(a[0] + (b[0] - a[0]) * k / m + per[0] * (t - 0.5), a[1] + (b[1] - a[1]) * k / m + per[1] * (t - 0.5), h + (0.0008 if k % 2 else -0.0004)) for k in range(m + 1)],
                   0.0008, seg=4, mat="linen", caps=False)
        mb.join(T)
        T.bm.free()

    def ojillo(self, mb, u, v):
        p = self.punto(u, v, 0.0018)
        n = Vector(self.N[int(u * self.nu), int(v * self.nv)])
        x = n.orthogonal().normalized()
        lathe(mb, [(0.0065, 0.0), (0.0075, 0.0014), (0.0115, 0.0014), (0.0125, 0.0)], "brass", frame(p, x, n.cross(x), n), seg=24)
        return p

    def remiendo(self, mb, cu, cv, a, b, giro, mat, rr, sem):
        """Parche de a x b metros cosido a mano: orilla doblada, abolsado entre puntadas de mecate delgado."""
        Lu = np.linalg.norm(np.diff(self.P[:, self.nv // 2], axis=0), axis=1).sum()
        Lv = np.linalg.norm(np.diff(self.P[self.nu // 2], axis=0), axis=1).sum()
        c, s = math.cos(giro), math.sin(giro)
        npu = [max(5, int(q / 0.032)) for q in (a, b)]
        o = lambda x, y: nz(x * 3 + sem, y * 3, sem * 0.7)

        def f(x, y, h=None):
            X, Y = (x - 0.5) * a * (1 + 0.05 * o(y * 2, 1)), (y - 0.5) * b * (1 + 0.05 * o(x * 2, 5))
            e = min(x * a, (1 - x) * a, y * b, (1 - y) * b)
            if h is None:
                bolsa = 0.0020 * abs(math.sin(PI * (x * npu[0] if min(y, 1 - y) * b < min(x, 1 - x) * a else y * npu[1])))
                h = 0.0020 + bolsa * math.exp(-e / 0.018) + 0.0042 * min(1, e / 0.05) * (0.7 + o(x * 2.2, y * 2.2))
            return self.punto(cu + (X * c - Y * s) / Lu, cv + (X * s + Y * c) / Lv, h)
        nx, ny = max(20, int(a / 0.012)), max(20, int(b / 0.012))
        surf(mb, f, nx, ny, mat, thick=0.0014 * self.s)
        T = MB()
        for (lado, n) in ((0, npu[0]), (1, npu[1]), (2, npu[0]), (3, npu[1])):
            for k in range(n):
                q = (k + 0.5 + rr.uniform(-0.12, 0.12)) / n
                d = 0.011 / (b if lado in (0, 2) else a)
                g = 0.006 / (a if lado in (0, 2) else b)
                p, r = {0: ((q, d), (q + g, -d)), 1: ((1 - d, q), (1 + d, q + g)), 2: ((q, 1 - d), (q + g, 1 + d)), 3: ((d, q), (-d, q + g))}[lado]
                m = ((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)
                T.tube([f(*p, 0.0016), f(*[p[i] * 0.75 + r[i] * 0.25 for i in (0, 1)], 0.0052), f(*m, 0.0050), f(*r, 0.0006)], 0.0010, seg=7, mat="linen", caps=True)
        mb.join(T)
        T.bm.free()


REM = ("geotextile", "burlap", "lona", "linen", "wool_blue")


def tienda(L=4.0, W=3.0, H=2.2, seed=0, mat="lona", media=False):
    """Tienda de cumbrera de L x W x H: dos horcones y cumbrera de palo, paños de 80 cm con costura doble, faldón de lodo detenido con tabiques, fondo cerrado,
    puertas recogidas con cinta y vientos a blocks. media: una puerta a medio cerrar."""
    rr = rng(seed + 900)
    mb = MB()
    fl = 0.17                                                # faldón de lodo
    for y in (-L / 2 + 0.03, L / 2 - 0.03):
        log_post(mb, (0, y, 0.0), (rr.uniform(-0.012, 0.012), y, H - 0.012), 0.026, 0.022, "wood_grey", rng(seed + int(y * 10) + 50), crook=0.006)
    log_post(mb, (0, -L / 2 - 0.13, H + 0.008), (0, L / 2 + 0.13, H + 0.012), 0.022, 0.020, "wood_grey", rng(seed + 77), crook=0.008)
    # ------------------------------------------------------------------ hoja principal: de faldón a faldón pasando por la cumbrera
    c = 0.04
    sl = math.hypot(W / 2, H + 0.03)
    nf, ns, nu = round(fl / c), round(sl / c), round(L / c)
    nv = 2 * (nf + ns)
    t = np.zeros((nv + 1, 2))
    for j in range(nv + 1):
        k = j if j <= nv // 2 else nv - j
        s = -1 if j <= nv // 2 else 1
        t[j] = (s * (W / 2 + fl * (1 - k / nf)), 0.010) if k <= nf else (s * W / 2 * (1 - (k - nf) / ns), 0.010 + (H + 0.026 - 0.010) * (k - nf) / ns)
    y = np.linspace(-L / 2, L / 2, nu + 1)
    P = np.zeros((nu + 1, nv + 1, 3))
    P[..., 0], P[..., 1], P[..., 2] = t[None, :, 0], y[:, None], t[None, :, 1]
    P[..., 2] += (0.030 * (2 * y / L) ** 2 - 0.004)[:, None] * np.clip(P[..., 2] / H, 0, 1) ** 4             # la cumbrera vence al centro
    R = P.copy()
    R[..., 1] *= 1.007
    R[..., 2] = 0
    R[..., 0] = np.arange(nv + 1)[None] * sl / ns * (1.0050 + 0.0030 * rr.random())       # desarrollo plano con 0,5 a 0,8 % de holgura
    Wt = np.ones((nu + 1, nv + 1))
    Wt[:, nv // 2] = 0
    am = [round(q * nu) for q in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)]
    q0 = P.copy()
    for j in (nf, nv - nf):
        s = -1 if j == nf else 1
        for i in am:
            Wt[i, j] = 0
            q0[i, j, 0] += s * rr.uniform(0.0, 0.035)
            q0[i, j, 1] += rr.uniform(-0.02, 0.02) if 0 < i < nu else 0
    med = nf + round(ns * 0.47)
    jal = []
    for (j, s) in ((med, -1), (nv - med, 1)):                 # jalón lateral a media altura
        i = round(nu * (0.5 + rr.uniform(-0.03, 0.03)))
        Wt[i, j] = 0
        q0[i, j] = P[i, j] + np.array([s * 0.045, 0, 0.012])
        jal.append((i, j, s))
    P = q0
    X = P[..., 0].copy()
    vi = np.zeros_like(P)
    for i in range(nu + 1):
        for j in range(nv + 1):
            vi[i, j, 0] = 6.5 * nz(i * 0.045 + seed, j * 0.05, seed * 1.7)
    ext = np.sign(X)

    def libra(Xp):                                           # nada de tela encima de los catres: abajo se mete 5 cm cuando mucho, arriba 15
        z = np.clip(Xp[..., 2], 0, H)
        f = np.clip((z - 0.35) / 0.9, 0, 1)
        lim = np.maximum(W / 2 * (1 - z / H) - 0.055 - 0.135 * f * f * (3 - 2 * f), 0)
        Xp[..., 0] = np.where((np.abs(Xp[..., 0]) < lim) & (Wt > 0), ext * lim, Xp[..., 0])
    P += rng(seed + 5).normal(0, 0.004, P.shape) * Wt[..., None]
    jj = np.arange(nv + 1)
    tp = [(np.repeat(P[:, nv // 2:nv // 2 + 1], nv + 1, 1), np.abs(R[..., 0] - R[:, nv // 2:nv // 2 + 1, 0]) + 1e-4)]
    ia = np.array(am)
    for lado in (0, 1):                                       # los dos amarres vecinos de cada vértice, en el faldón de su lado
        k = np.clip(np.searchsorted(ia, np.arange(nu + 1), side="right") - 1 + lado, 0, len(am) - 1)
        jh = np.where(jj <= nv // 2, nf, nv - nf)
        A = P[ia[k][:, None], jh[None]]
        tp.append((A, np.sqrt(((R - R[ia[k][:, None], jh[None]]) ** 2).sum(-1)) + 1e-4))
    P = simula(P, Wt, R, fuerza=(0, 0, -5.0), piso=0.008, viento=vi, clamp=libra, topes=tp)
    T = Tela(P, lambda p: np.stack([np.sign(p[..., 0]) * 1.0, 0 * p[..., 0], 0 * p[..., 0] + 0.4], -1))
    nV = lambda j: j / nv
    T.hoja(mb, mat)
    for k in range(1, 5):                                    # costuras entre paños
        u = k / 5 + rr.uniform(-0.004, 0.004)
        T.cinta(mb, (u, nV(0.3)), (u, nV(nv - 0.3)), 0.020 / L, mat)
    for j in (nf, nv - nf):                                  # dobladillo de amarre, refuerzo de cumbrera y orillas
        T.cinta(mb, (0.002, nV(j)), (0.998, nV(j)), 0.055 / c / nv, mat, along="u")
    T.cinta(mb, (0.002, 0.5), (0.998, 0.5), 0.26 / c / nv, mat, h=0.0022, along="u")
    for u in (0.007, 0.993):
        T.cinta(mb, (u, nV(0.3)), (u, nV(nv - 0.3)), 0.045 / L, mat)
    # ------------------------------------------------------------------ fondo
    F = T.P
    m = 2
    j0, j1 = nf * m, (nf + ns) * m
    izq, der = F[-1, j0:j1 + 1], F[-1, ::-1][j0:j1 + 1]
    na, nb = 60, 56
    ib = np.linspace(0, (j1 - j0) * 0.985, nb + 1)
    toma = lambda A, k: A[int(k)] * (1 - k % 1) + A[min(int(k) + 1, len(A) - 1)] * (k % 1)
    B = np.zeros((na + 1, nb + 1, 3))
    for j in range(nb + 1):
        a, b = toma(izq, ib[j]), toma(der, ib[j])
        for i in range(na + 1):
            B[i, j] = a + (b - a) * (i / na)
            B[i, j, 1] += 0.012 * math.sin(PI * i / na)
    B[:, 0, 2] = 0.010
    Rb = B.copy()
    Rb[..., 0] *= 1.016
    Rb[..., 2] *= 1.012
    wb = np.ones((na + 1, nb + 1))
    wb[0] = wb[-1] = 0
    wb[:, -1] = 0
    for i in (15, 30, 45):
        wb[i, 0] = 0
    vb = np.zeros_like(B)
    vb[..., 1] = 2.6
    B += rng(seed + 6).normal(0, 0.003, B.shape) * wb[..., None]
    tb = [(np.repeat(B[k:k + 1], na + 1, 0), np.sqrt(((Rb - Rb[k:k + 1]) ** 2).sum(-1)) + 1e-4) for k in (0, na)]
    B = simula(B, wb, Rb, fuerza=(0, 0, -5.0), piso=0.008, viento=vb, pasos=110, topes=tb)
    Tb = Tela(B, lambda p: np.stack([0 * p[..., 0], 0 * p[..., 0] + 1.0, 0 * p[..., 0]], -1))
    Tb.hoja(mb, mat)
    Tb.cinta(mb, (0.5, 0.004), (0.5, 0.975), 0.012, mat)
    Tb.cinta(mb, (0.01, 0.022), (0.99, 0.022), 0.030, mat, along="u")
    # ------------------------------------------------------------------ puertas recogidas con cinta
    frente = []
    for s in (-1, 1):
        borde = F[0, j0:j1 + 1] if s < 0 else F[0, ::-1][j0:j1 + 1]
        ab = media and s > 0
        na, nb, vt = 34, 58, 0.40
        ib = np.linspace(0, (j1 - j0) * 0.97, nb + 1)
        D, Rd = np.zeros((na + 1, nb + 1, 3)), np.zeros((na + 1, nb + 1, 3))
        for j in range(nb + 1):
            e, v = toma(borde, ib[j]), j / nb
            an = abs(e[0]) * 1.02 + 0.05 * (1 - v)             # ancho plano de la puerta a esa altura
            cp = (0.50 + 0.22 * v) if ab else 0.17 + 0.34 * min(1.0, abs(v - vt) / 0.42) ** 1.3 + 0.35 * max(0.0, v - 0.80) / 0.2
            lib = an * cp
            pl = 5
            amp = min(0.075, an / pl / 2 * math.sqrt(max(0.0, 1 - cp * cp)) * 0.55)
            for i in range(na + 1):
                q = i / na
                D[i, j] = (e[0] - s * lib * q, e[1] - 0.010 - amp * (1 - math.cos(2 * PI * pl * q)) * min(1, q * 9) - 0.02 * q, e[2])
                Rd[i, j] = (an * q, 0, e[2] * 1.004)
        D[..., 2] = np.maximum(D[..., 2], 0.02)
        wd = np.ones((na + 1, nb + 1))
        wd[0] = 0
        wd[:, -1] = 0
        jt = round(vt * nb)
        if not ab:
            wd[:, jt] = 0
        D = simula(D, wd, Rd, piso=0.012, pasos=90, sub=10, doblez=0.10)
        Td = Tela(D, lambda p: np.stack([0 * p[..., 0], 0 * p[..., 0] - 1.0, 0 * p[..., 0]], -1))
        Td.hoja(mb, mat)
        frente.append(Td)
        if not ab:                                           # cinta que abraza el bulto a la altura del amarre
            q = Td.P[:, jt * 2]
            x0, x1, y0, y1, z = q[:, 0].min(), q[:, 0].max(), q[:, 1].min(), q[:, 1].max(), float(q[:, 2].mean())
            cx, cy, ax, ay = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + 0.007, (y1 - y0) / 2 + 0.007
            aro = [Vector((cx + ax * math.copysign(abs(math.cos(w)) ** 0.7, math.cos(w)), cy + ay * math.copysign(abs(math.sin(w)) ** 0.7, math.sin(w)), z + 0.010 * math.sin(w + s))) for w in np.linspace(0, 2 * PI, 49)]
            surf(mb, lambda u, v: aro[round(u * 48)] + Vector((0, 0, (v - 0.5) * 0.024)), 48, 2, "linen", thick=0.0016)
            for (dx, lg, sem) in ((-0.012, 0.15, 1), (0.014, 0.12, 2)):                     # puntas del moño
                p0 = Vector((cx + dx, cy - ay - 0.003, z))
                surf(mb, lambda u, v: p0 + Vector((dx * 1.6 * u + (v - 0.5) * 0.020 * math.cos(u * 2), -0.006 - 0.014 * math.sin(PI * u) + 0.003 * math.sin(6 * u + sem), -lg * u)), 14, 2, "linen", thick=0.0014)
    # ------------------------------------------------------------------ remiendos
    usados = []
    for k in range(int(rr.integers(3, 6))):
        for _ in range(30):
            s = int(rr.choice([-1, 1]))
            cu, dv = rr.uniform(0.10, 0.90), rr.uniform(0.20, 0.80)
            cv = nV(nf + ns * dv) if s < 0 else nV(nv - nf - ns * dv)
            a, b = rr.uniform(0.20, 0.52), rr.uniform(0.18, 0.40)
            if all(math.hypot((cu - x) * L, (cv - z) * c * nv) > 0.75 for (x, z) in usados):
                usados.append((cu, cv))
                T.remiendo(mb, cu, cv, a, b, rr.uniform(-0.22, 0.22), str(rr.choice([m_ for m_ in REM if m_ != mat])), rr, seed * 7 + k)
                break
    # ------------------------------------------------------------------ amarres
    for (i, j, s) in jal:
        p = T.ojillo(mb, i / nu, j / nv)
        q = Vector((s * (W / 2 + 0.42), p.y, 0.10))
        _guy(mb, p, q, r=0.0032)
        cinder_block(mb, _T(q.x + s * 0.03, q.y, 0.0) @ _Rz(rr.uniform(-20, 20) + 90), seed + 3)
    for j in (nf, nv - nf):
        s = -1 if j == nf else 1
        for n, i in enumerate(am):
            p = T.ojillo(mb, min(max(i / nu, 0.012), 0.988), j / nv)
            if n in (0, 5):
                q = Vector((s * (W / 2 + 0.40), p.y + (0.18 if n else -0.18), 0.10))
                _guy(mb, p, q, r=0.0030)
                cinder_block(mb, _T(q.x + s * 0.03, q.y, 0.0) @ _Rz(rr.uniform(-25, 25) + 90), seed + n)
            elif rr.random() < 0.9:                           # tabique sobre el faldón
                f = T.punto(i / nu, (nf * 0.42 if s < 0 else nv - nf * 0.42) / nv)
                b = MB()
                brick(b, Matrix.Identity(4), cut=(rr.random() < 0.35, False), seed=seed + n)
                mb.join(b, _T(f.x + s * 0.01, f.y + rr.uniform(-0.05, 0.05), max(f.z, 0.010) + 0.004) @ _Rz(90 + rr.uniform(-18, 18)) @ _Ry(rr.uniform(-1.5, 1.5)))
                b.bm.free()
    for sy in (-1, 1):
        _guy(mb, (0, sy * (L / 2 + 0.10), H + 0.035), (0.0, sy * (L / 2 + 0.95), 0.11), r=0.0032)
        cinder_block(mb, _T(0, sy * (L / 2 + 0.98), 0) @ _Rz(rr.uniform(-15, 15)), seed + 70 + sy)
    return mb
