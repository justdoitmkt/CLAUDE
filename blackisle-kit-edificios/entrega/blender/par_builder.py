"""par_builder.py — PAR_1_parque: parque público abandonado y tomado por una banda de saqueadores.

Planta aprobada por el usuario (refs_higgsfield/PAR_1_parque/PAR_1_planta_propuesta.png), en metros: predio de 72 x 62, entrada al sur.
Coordenadas de trabajo ("planta"): x 0..72 (este), y 0..62 (norte), z 0 = terreno (lo pone el nivel de Unreal). Al terminar todo se centra (ORG).
Obra que sí se modela: losas de la plaza, adoquín, cancha, pisos, edificio de servicios con portal, quiosco, concha acústica con gradas y barda.
Mismo sistema que esc_builder: grupos de malla + piezas repetidas como instancias (par_dress).
"""
import math

import numpy as np
from mathutils import Matrix, Vector

import esc_builder as EB
from kit import escuela as es
from kit import escuela_campo as ec
from kit.common import MB, get_collection, rng
from kit.escuela import _Rx, _Ry, _Rz, _T, bx

PI = math.pi
W, D = 72.0, 62.0
ORG = Vector((W / 2, D / 2, 0.0))
ZP, ZC = 0.06, 0.08                              # plaza y cancha sobre el terreno
# edificio de servicios
BX0, BX1, PX1, BY0, BY1 = 3.0, 11.0, 13.975, 14.0, 44.0
FL, HR, SL, BM = 0.21, 3.55, 0.14, 0.50          # piso terminado, cara superior de la losa, espesor, peralte de trabe con losa
HP, PSL, PBM = 3.03, 0.12, 0.42                  # losa del portal
TW = 0.15
YC = [14.175, 19.0, 24.0, 29.0, 34.0, 39.0, 43.825]
YJ = [19.0, 29.0, 34.0, 39.0]                    # divisiones
XPC = 13.80                                      # eje de las columnas del portal
PAR = 0.42                                       # pretil
# concha
SX, SY, SZ, SR, ST = 33.0, 52.0, 1.20, 6.40, 0.26   # centro, piso del escenario, radio interior, espesor
GC, GR0, GDR, GDZ, GN = (33.0, 54.0), 8.5, 0.85, 0.45, 6
WINGS = {"jefe": (21.0, 26.0, 53.5, 59.0), "municion": (40.0, 45.0, 53.5, 59.0)}
WZ, WH = 0.15, 3.30
# quiosco y fuente
QX, QY, QA, QZ = 36.0, 31.2, 4.5, 1.27           # centro, apotema de la base, altura
FX, FY = 36.0, 16.5
GATE, GATE2 = (33.2, 38.8), (31.0, 36.0)

DOORS, OPS, VENTANAS = [], [], []
LIGHTS, PROXIES = EB.LIGHTS, EB.PROXIES          # las mismas listas que usa esc_dress.Zone
_nz = EB._nz


def cfg_par(bid="PAR_1_parque"):
    return dict(id=bid, seed=211, xs=[-W / 2, W / 2], ys=[-D / 2, D / 2], h=[HR], band_top=3.6, graffiti_bounds=(-W / 2, W / 2, -D / 2, D / 2),
                graffiti_px_per_m=110.0, exterior_footprint=[(-W / 2, W / 2, -D / 2, D / 2)], lookdev=dict(base_z=0.0, wear=0.75, paint_sat=1.0))


# ------------------------------------------------------------------------------------------------------------- pavimentos
def _parte(poly, s0, s1, rr, amp=0.07, step=0.15, gap=0.007):
    """Parte un polígono (antihorario) con una grieta quebrada entre los puntos s0 y s1 de su perímetro (fracciones). Devuelve dos polígonos."""
    P = [Vector(p) for p in poly]
    n = len(P)
    seg = [(P[(i + 1) % n] - P[i]).length for i in range(n)]
    cum = np.r_[0, np.cumsum(seg)]

    def pt(s):
        d = (s % 1.0) * cum[-1]
        i = min(int(np.searchsorted(cum, d, "right")) - 1, n - 1)
        return i, P[i].lerp(P[(i + 1) % n], (d - cum[i]) / seg[i])
    if s0 > s1:
        s0, s1 = s1, s0
    (i0, a), (i1, b) = pt(s0), pt(s1)
    d = b - a
    L = d.length
    m = max(3, int(L / step))
    nv = Vector((-d.y, d.x)) / max(L, 1e-6)
    ph = rr.uniform(0, 6.28, 3)
    k = []
    for j in range(1, m):
        f = j / m
        o = (math.sin(f * L * 1.1 + ph[0]) + 0.6 * math.sin(f * L * 3.3 + ph[1]) + 0.35 * math.sin(f * L * 9.0 + ph[2])) / 1.6
        k.append(a + d * (f + rr.uniform(-0.25, 0.25) / m) + nv * (amp * o * math.sin(PI * f) ** 0.6 + rr.normal(0, amp * 0.16)))
    line = [a] + k + [b]
    g = nv * (gap / 2)
    A = [p + g for p in line] + [P[(i1 + 1 + j) % n] for j in range((i0 - i1) % n if i0 != i1 else n)]
    B = [p - g for p in reversed(line)] + [P[(i0 + 1 + j) % n] for j in range(i1 - i0)]
    return [[tuple(p) for p in A], [tuple(p) for p in B]]


def _area(P):
    return 0.5 * sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))


def _mete(P, d):
    """Contorno desplazado d hacia adentro (polígono antihorario)."""
    n = len(P)
    out = []
    for i in range(n):
        a, p, b = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n])
        u, v = (p - a), (b - p)
        u = u.normalized() if u.length > 1e-6 else Vector((1, 0))
        v = v.normalized() if v.length > 1e-6 else u
        q = Vector((-u.y - v.y, u.x + v.x))
        q = q.normalized() if q.length > 1e-3 else Vector((-u.y, u.x))
        c = max(0.45, q.dot(Vector((-u.y, u.x))))
        out.append((p.x + q.x * d / c, p.y + q.y * d / c))
    return out


def losa(mb, P, zf, t=0.13, top="slab_worn", side="concrete", r=0.011):
    """Pieza colada de contorno P: canto redondeado con volteador, hilera de apoyo en la cara de arriba (sombreado plano) y costados."""
    w = MB()
    zz = zf if callable(zf) else (lambda x, y: zf)
    R = []
    for (d, dz) in ((0.0, -t), (0.0, -r), (r * 0.13, -r * 0.5), (r * 0.5, -r * 0.13), (r, 0.0), (r * 1.7, 0.0)):
        Q = _mete(P, d) if d else P
        R.append([w.bm.verts.new((x, y, zz(x, y) + dz)) for (x, y) in Q])
    n = len(P)
    for k, (A, B) in enumerate(zip(R[:-1], R[1:])):
        ctx = w.soft() if 1 <= k <= 3 else None
        if ctx:
            ctx.__enter__()
        for i in range(n):
            j = (i + 1) % n
            w.face([A[i], A[j], B[j], B[i]], side if k == 0 else top)
        if ctx:
            ctx.__exit__()
    w.face(R[-1], top)
    mb.join(w)
    w.bm.free()


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def tablero(mb, x0, y0, x1, y1, z, rr, p_crack=0.6, move=1.0, corner=0.18, top="slab_worn", gap=0.010, t=0.13):
    """Un tablero colado: puede estar agrietado, con una esquina rota o faltante, y cada pedazo asentado a su modo."""
    g = gap / 2
    ps = [_rect(x0 + g, y0 + g, x1 - g, y1 - g)]
    q = rr.random()
    if q < p_crack:
        s = rr.uniform(0, 1)
        ps = _parte(ps[0], s, s + rr.uniform(0.34, 0.62) - (1 if s > 0.5 else 0), rr) if False else _parte(ps[0], *sorted((s, (s + rr.uniform(0.36, 0.60)) % 1.0)), rr)
        if rr.random() < 0.45:
            k = int(np.argmax([_area(p) for p in ps]))
            b = ps.pop(k)
            s = rr.uniform(0, 1)
            ps += _parte(b, *sorted((s, (s + rr.uniform(0.38, 0.58)) % 1.0)), rr)
    if rr.random() < corner:                                  # esquina tronada: a veces el pedazo ya no está
        k = int(np.argmax([_area(p) for p in ps]))
        b = ps[k]
        c = min(range(len(b)), key=lambda i: min(math.hypot(b[i][0] - X, b[i][1] - Y) for (X, Y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))))
        n = len(b)
        L = [math.hypot(b[(i + 1) % n][0] - b[i][0], b[(i + 1) % n][1] - b[i][1]) for i in range(n)]
        tot, at = sum(L), sum(L[:c])
        a_, b_ = rr.uniform(0.25, 0.7), rr.uniform(0.25, 0.7)
        qs = _parte(b, *sorted((((at - a_) / tot) % 1.0, ((at + b_) / tot) % 1.0)), rr, amp=0.05, step=0.08)
        qs.sort(key=_area)
        ps[k] = qs[1]
        if rr.random() < 0.5 and _area(qs[0]) > 0.01:
            ps.append(qs[0])
    for P in ps:
        if _area(P) < 0.004:
            continue
        cx, cy = np.mean([p[0] for p in P]), np.mean([p[1] for p in P])
        dz, ax, ay = rr.normal(0, 0.0035) * move, rr.normal(0, 0.0022) * move, rr.normal(0, 0.0022) * move
        losa(mb, P, lambda x, y: z + dz + ax * (x - cx) + ay * (y - cy), t=t, top=top)


PLAZA_X = [14.33] + [14.0 + 3.0 * i for i in range(1, 13)]
PLAZA_Y = [8.5 + 3.05 * j for j in range(11)]
ARRIATES = [(0, 9), (5, 9), (11, 3), (5, 4)]     # tableros que son jardinera (columna, renglón)


def arriate(i, j):
    return PLAZA_X[i], PLAZA_Y[j], PLAZA_X[i + 1], PLAZA_Y[j + 1]


def plaza(mb):
    rr = rng(5)
    for i in range(12):
        for j in range(10):
            x0, y0, x1, y1 = arriate(i, j)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            if (i, j) in ARRIATES:
                continue
            if max(abs(cx - QX), abs(cy - QY)) < 2.0:         # bajo el quiosco macizo
                continue
            tablero(mb, x0, y0, x1, y1, ZP, rr)
    for i in range(4):
        for j in range(2):
            tablero(mb, PLAZA_X[i], 4.0 + 2.25 * j, 26.0 if i == 3 else PLAZA_X[i + 1], 6.25 + 2.25 * j, ZP, rr)
    for (x0, y0, x1, y1) in ((29.0, 39.0, 32.0, 40.42), (32.0, 39.0, 35.0, 40.36), (35.0, 39.0, 38.0, 40.62), (50.0, 35.2, 52.25, 38.6)):
        tablero(mb, x0, y0, x1, y1, ZP, rr)
    for (i, j) in ARRIATES:                                   # brocal de la jardinera
        x0, y0, x1, y1 = arriate(i, j)
        e = 0.16
        for (a, b, c, d) in ((x0, y0, x1, y0 + e), (x0, y1 - e, x1, y1), (x0, y0 + e, x0 + e, y1 - e), (x1 - e, y0 + e, x1, y1 - e)):
            n = max(1, int(round(max(c - a, d - b) / 1.0)))
            for k in range(n):
                q = _rect(a + (c - a) * k / n + 0.003, b, a + (c - a) * (k + 1) / n - 0.003, d) if c - a > d - b else _rect(a, b + (d - b) * k / n + 0.003, c, b + (d - b) * (k + 1) / n - 0.003)
                if rr.random() < 0.07:
                    continue
                h = rr.normal(0, 0.006)
                losa(mb, q, ZP + 0.15 + h, t=0.30, top="concrete", r=0.016)
    adoquin(mb, rr)


def en_adoquin(x, y):
    return (26.0 <= x <= 51.5 and 4.0 <= y <= 8.5) or (32.5 <= x <= 39.5 and -0.9 <= y <= 4.0)


def adoquin(mb, rr, F=0.40):
    """Adoquín hexagonal de concreto de 40 cm entre caras con junta de 8 mm; algunos hundidos, girados o faltantes."""
    s = F / math.sqrt(3)
    px, py = 1.5 * s, F
    w = MB()
    hx = [(math.cos(PI * k / 3), math.sin(PI * k / 3)) for k in range(6)]
    n = 0
    for i in range(int(25.5 / px) + 2):
        for j in range(-3, int(9.6 / py) + 1):
            x, y = 26.0 + i * px, 0.0 + j * py + (py / 2 if i % 2 else 0.0)
            if not en_adoquin(x, y):
                continue
            sink = 0.010 * max(0.0, _nz(x * 0.55, y * 0.6, 4.0)) + 0.006 * max(0.0, _nz(x * 0.2, y * 0.3, 9.0))
            if rr.random() < 0.018 + (0.10 if _nz(x * 0.5, y * 0.5, 2.0) > 0.62 else 0.0):
                continue
            z = ZP - sink + rr.normal(0, 0.0016)
            tx, ty, a = rr.normal(0, 0.009), rr.normal(0, 0.009), rr.normal(0, 0.012)
            R = (F / 2 - 0.004) / math.cos(PI / 6)
            ca, sa = math.cos(a), math.sin(a)
            chip = int(rr.integers(6)) if rr.random() < 0.14 else -1
            rings = []
            for (ins, dz) in ((0.0, -0.085), (0.0, -0.007), (0.0022, -0.0022), (0.008, 0.0), (0.016, 0.0)):
                ring = []
                for k, (c, q) in enumerate(hx):
                    r_ = R - ins * 1.155 - (rr.uniform(0.012, 0.03) if k == chip and ins > 0 else 0.0)
                    lx, ly = r_ * (c * ca - q * sa), r_ * (c * sa + q * ca)
                    ring.append(w.bm.verts.new((x + lx, y + ly, z + dz + tx * lx + ty * ly)))
                rings.append(ring)
            for k, (A, B) in enumerate(zip(rings[:-1], rings[1:])):
                for q in range(6):
                    w.face([A[q], A[(q + 1) % 6], B[(q + 1) % 6], B[q]], "concrete")
            w.face(rings[-1], "concrete")
            n += 1
    mb.join(w)
    w.bm.free()
    # guarnición de remate
    for (a, b) in (((26.0, 3.86), (32.36, 3.86)), ((39.64, 3.86), (51.6, 3.86)), ((32.36, -0.9), (32.36, 4.0)), ((39.64, -0.9), (39.64, 4.0)), ((51.65, 3.8), (51.65, 8.6)), ((50.1, 8.62), (51.7, 8.62))):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, int(round(L / 0.9)))
        for k in range(m):
            if rr.random() < 0.05:
                continue
            p, q = [(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f) for f in (k / m + 0.003, (k + 1) / m - 0.003)]
            r_ = _rect(p[0], p[1] - 0.055, q[0], q[1] + 0.055) if abs(a[1] - b[1]) < 0.01 else _rect(p[0] - 0.055, p[1], q[0] + 0.055, q[1])
            losa(mb, r_, ZP + 0.02 + rr.normal(0, 0.004), t=0.17, top="concrete", r=0.014)
    return n


COURT = (52.3, 28.3, 69.7, 58.7)
CB = (53.5, 29.5, 68.5, 57.5)                    # líneas de la cancha (28 x 15 m)


def cancha(mb, det):
    rr = rng(17)
    x0, y0, x1, y1 = COURT
    nx, ny = 3, 6
    for i in range(nx):
        for j in range(ny):
            tablero(mb, x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, x0 + (x1 - x0) * (i + 1) / nx, y0 + (y1 - y0) * (j + 1) / ny, ZC, rr, p_crack=0.75, move=0.0,
                    corner=0.10, gap=0.008, t=0.15)
    # pintura: franjas de 5 cm, comidas por el uso
    a0, b0, a1, b1 = CB
    xm, ym = (a0 + a1) / 2, (b0 + b1) / 2
    arc = lambda cx, cy, r, d0, d1: [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * k / 72)), cy + r * math.sin(math.radians(d0 + (d1 - d0) * k / 72))) for k in range(73)]  # noqa: E731
    L = [[(a0, b0), (a1, b0)], [(a0, b1), (a1, b1)], [(a0, b0), (a0, b1)], [(a1, b0), (a1, b1)], [(a0, ym), (a1, ym)], arc(xm, ym, 1.8, 0, 360)]
    for s in (1, -1):
        e = b0 if s > 0 else b1
        cy = e + s * 1.575
        L += [[(xm - 2.45, e), (xm - 2.45, e + s * 5.8)], [(xm + 2.45, e), (xm + 2.45, e + s * 5.8)], [(xm - 2.45, e + s * 5.8), (xm + 2.45, e + s * 5.8)], arc(xm, e + s * 5.8, 1.8, 0, 180 * s)]
        x3 = (a1 - a0) / 2 - 0.90
        an = math.degrees(math.acos(x3 / 6.75))
        L += [[(xm - x3, e), (xm - x3, cy + s * math.sin(math.radians(an)) * 6.75)], [(xm + x3, e), (xm + x3, cy + s * math.sin(math.radians(an)) * 6.75)], arc(xm, cy, 6.75, s * an, s * (180 - an))]
    w = MB()
    for P in L:
        Q = [Vector(p) for p in P]
        S = []
        for a, b in zip(Q[:-1], Q[1:]):
            m = max(1, int((b - a).length / 0.055))
            S += [a.lerp(b, k / m) for k in range(m)]
        S.append(Q[-1])
        prev = None
        for k, p in enumerate(S):
            t = (S[min(k + 1, len(S) - 1)] - S[max(k - 1, 0)]).normalized()
            n = Vector((-t.y, t.x))
            keep = _nz(p.x * 1.3, p.y * 1.1, 6.0) + 0.7 * _nz(p.x * 6.1, p.y * 5.3, 1.0) < 0.72
            if not keep:
                prev = None
                continue
            e0, e1 = 0.025 - abs(rr.normal(0, 0.0025)), 0.025 - abs(rr.normal(0, 0.0025))
            cur = [w.bm.verts.new((p.x + n.x * d, p.y + n.y * d, ZC + 0.0022)) for d in (-e0, e1)]
            if prev:
                w.face([prev[0], cur[0], cur[1], prev[1]], "paint_white")
            prev = cur
    det.join(w)
    w.bm.free()


# ------------------------------------------------------------------------------------------------------------- muros
def _bare(n, L_, hh, dens=0.85, lo=0.0):
    """Manchones de aplanado caído del paño n (salitre al pie, golpes, junto a la trabe)."""
    r = rng(4200 + n)
    if r.random() > dens:
        return None
    B_ = []
    if r.random() < 0.8:
        B_.append((r.uniform(0.2, L_ - 0.2), r.uniform(0.0, 0.25), r.uniform(0.5, 1.3), r.uniform(0.35, 0.85)))
    if r.random() < 0.7 or not B_:
        B_.append((r.uniform(0.2, L_ - 0.2), r.uniform(min(0.5, hh * 0.35), hh * 0.6), r.uniform(0.3, 0.85), r.uniform(0.22, 0.5) * min(1.0, hh / 1.6)))
    if r.random() < 0.45:
        B_.append((r.choice([0.25, L_ - 0.25]), hh - 0.15, r.uniform(0.3, 0.6), r.uniform(0.25, 0.5)))
    s = r.uniform(0, 50)
    return lambda u, v: any(math.hypot((u - a) / c, (v - b) / d) < 1.0 + 0.55 * _nz(u * 2.1 + s, v * 2.4, s) + 0.16 * _nz(u * 7.3, v * 8.1 + s, s) for (a, b, c, d) in B_)


def _recorta_vanos(t, M, ops):
    """Los tabiques a la vista que cruzan una jamba se cortan a 6 mm de ella: el aplanado de la mocheta los tapa."""
    import bmesh
    Mi, m = M.inverted(), 0.006
    visto, islas = set(), []
    for v in t.bm.verts:
        if v in visto:
            continue
        visto.add(v)
        I = [v]
        for w in I:
            for e in w.link_edges:
                x = e.other_vert(w)
                if x not in visto:
                    visto.add(x)
                    I.append(x)
        islas.append(I)
    for o in ops:
        for I in islas:
            Q = [Mi @ v.co for v in I]
            D = [q for q in Q if o[0] - m < q.x < o[1] + m and o[2] - m < q.z < o[3] + m]
            if not D:
                continue
            a, b = min(q.x for q in Q), max(q.x for q in Q)
            if a < o[0] - m or b > o[1] + m:                 # cruza una jamba
                eje, val = (0, o[0] - m) if a < o[0] - m else (0, o[1] + m)
            else:                                             # cruza el dintel o el antepecho, o cayó entero en el vano
                c = sum(q.z for q in Q) / len(Q)
                eje, val = (2, o[2] - m) if c - o[2] < o[3] - c else (2, o[3] + m)
            for v, q in zip(I, Q):
                if o[0] - m < q.x < o[1] + m and o[2] - m < q.z < o[3] + m:
                    q[eje] = val
                    v.co = M @ q
    for f in t.bm.faces:
        f.normal_update()
    bmesh.ops.delete(t.bm, geom=[f for f in t.bm.faces if f.calc_area() < 1e-8], context="FACES")


NM = [0]
BARE = []


def muro(mb, a, b, z0, hh, ops=(), right="ext", left="room", t=TW, bare=True, dens=0.85, axis=0.0, cut=None, brick="brick", edge="wall_cream"):
    """Muro de tabique aplanado de a -> b con el exterior a la derecha, con sus manchones de tabique a la vista. cut(u, v): boquete."""
    NM[0] += 1
    n = NM[0]
    L_ = (Vector(b) - Vector(a)).length
    kw = {}
    fn = _bare(n, L_, hh, dens) if bare else None
    if cut is not None:
        def br(u, v):
            k = 0.16 + 0.30 * max(0.0, 0.5 + 0.9 * _nz(u * 1.9 + a[0], v * 2.3 + a[1], 2.2))
            return any(cut(u + du * k, v + dv * k) for du, dv in ((0, 0), (0.6, 0), (-0.6, 0), (0, 0.6), (0, -0.6), (0.4, 0.4), (-0.4, 0.4)))
        kw = dict(cut=br, cut_us=np.arange(0.05, L_, 0.05), cut_vs=np.arange(0.05, hh, 0.05), jitter=0.018, frac_mat="mortar", seed=n)
    elif fn is not None:
        bb = lambda u, v: fn(u, v) and all(u < o[0] - 0.13 or u > o[1] + 0.13 or v < o[2] - 0.13 or v > o[3] + 0.13 for o in ops)  # noqa: E731
        U, V = np.arange(0.12, L_ - 0.05, 0.06), np.arange(0.06, hh - 0.08, 0.06)
        hit = [(u, v) for u in U for v in V if bb(u, v)]
        if hit:
            (ua, ub), (va, vb) = [(min(h[i] for h in hit) - 0.13, max(h[i] for h in hit) + 0.13) for i in (0, 1)]
            kw = dict(cut=bb, cut_us=[u for u in U if ua < u < ub], cut_vs=[v for v in V if va < v < vb], jitter=0.018, frac_mat="mortar", skin=True, seed=n)
        else:
            fn = None
    M = es.wall(mb, a, b, z0, hh, t, ops, right=right, left=left, edge=edge, axis=axis, **kw)
    if cut is not None:
        es.brick_edge(mb, M, L_, hh, t, cut, kw["cut"], seed=n)
    elif fn is not None:
        t_ = MB()
        es.brick_face(t_, M, L_, hh, bb, seed=n, mat=brick)
        _recorta_vanos(t_, M, ops)
        mb.join(t_)
        t_.bm.free()
        BARE.append(dict(M=M, u0=ua, u1=ub, v0=va, z0=z0))
    return M


# ------------------------------------------------------------------------------------------------------------- edificio de servicios
CUARTOS = {"guardia": (14.0, 19.0, "room"), "dormitorio": (19.0, 29.0, "room"), "cocina": (29.0, 34.0, "tile"), "despensa": (34.0, 39.0, "room"), "banos": (39.0, 44.0, "tile")}
EXT = [(1.32, "wall_brick"), (es.INF, "wall_cream")]
# por crujía (entre columnas YC): vanos hacia el poniente y hacia el portal, medidos desde la cara de la columna sur
OP_W = [[("W", 1.25, 3.25, 0.95, 2.30)], [("W", 1.00, 3.50, 0.95, 2.30)], [("W", 1.10, 3.60, 0.95, 2.30)], [("W", 1.60, 3.10, 1.05, 2.20)], [("H", 0.80, 1.70, 1.85, 2.45), ("H", 2.90, 3.80, 1.85, 2.45)],
        [("H", 0.70, 1.60, 1.85, 2.45), ("H", 2.80, 3.70, 1.85, 2.45)]]
OP_E = [[("D", 0.45, 1.40, 0.0, 2.12), ("W", 2.10, 3.90, 0.95, 2.30)], [("W", 0.45, 2.45, 0.95, 2.30), ("D", 3.25, 4.20, 0.0, 2.12)], [("W", 0.50, 2.10, 0.95, 2.30), ("W", 2.75, 4.15, 0.95, 2.30)],
        [("C", 0.45, 2.85, 1.02, 2.32), ("D", 3.35, 4.25, 0.0, 2.12)], [("D", 0.45, 1.45, 0.0, 2.12), ("W", 2.25, 3.95, 0.95, 2.30)], [("D", 0.50, 1.40, 0.0, 2.12), ("H", 2.50, 3.90, 1.75, 2.35)]]


def _cuarto(y):
    return next(n for n, (a, b, f) in CUARTOS.items() if a <= y <= b)


def hueco_portal(x, y):
    """Colado reventado de la losa del portal: solo queda la parrilla."""
    return math.hypot((x - 12.55) / 0.86, (y - 26.4) / 1.15) < 1.0 + 0.14 * _nz(x * 2.0, y * 1.8, 3.0)


def _trabe(mb, a, b, zt, w=0.25, h=0.36, mat="wall_cream"):
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    if x1 - x0 < y1 - y0:
        bx(mb, (x0 - w / 2, y0, zt - h), (x1 + w / 2, y1, zt + 0.004), mat, r=0.012, seg=2)
    else:
        bx(mb, (x0, y0 - w / 2, zt - h), (x1, y1 + w / 2, zt + 0.004), mat, r=0.012, seg=2)


def _columna(mb, cx, cy, w, d, h, sp=(), z_paint=1.32 + 0.0):
    if sp:
        import bmesh
        from kit import damage as dm
        t = MB()
        dm.spalled_box(t, (cx - w / 2, cy - d / 2, 0.0), (cx + w / 2, cy + d / 2, h),
                       [dict(axis="z", sides=q[0], start=q[1], length=q[2], depth=q[3], seed=int(cx * 7 + cy * 11 + k)) for k, q in enumerate(sp)], mat="concrete", bevel=0.018)
        bmesh.ops.bisect_plane(t.bm, geom=t.bm.verts[:] + t.bm.edges[:] + t.bm.faces[:], plane_co=(0, 0, z_paint), plane_no=(0, 0, 1), dist=1e-5)
        k = t.mi("wall_brick")
        for f in t.bm.faces:
            c = f.calc_center_median()
            if c.z < z_paint and min(abs(abs(c.x - cx) - w / 2), abs(abs(c.y - cy) - d / 2)) < 0.006 and abs(f.normal.z) < 0.1:
                f.material_index = k
        mb.join(t)
        t.bm.free()
    else:
        es.pillar(mb, cx, cy, w, d, 0.0, [(z_paint, "wall_brick"), (h, "concrete")])


def edificio(shell, inter, det, roof):
    # firme corrido de cuartos y portal, con canto boleado hacia la plaza
    P = _rect(BX0 + 0.02, BY0 + 0.02, PX1 + 0.36, BY1 - 0.02)
    losa(inter, P, FL, t=FL + 0.10, top="terrazzo", side="concrete", r=0.014)
    zb = HR - BM
    # columnas
    for k, y in enumerate(YC):
        for x in (BX0 + 0.135, BX1 - 0.135):
            _columna(shell, x, y, 0.33, 0.35, zb + 0.02)
        S = {0: [((1, -1), 0.02, 0.85, 0.07)], 2: [((1, 1), 0.35, 1.05, 0.09), ((-1, 1), 1.6, 0.5, 0.05)], 3: [((1, -1), 1.85, 0.60, 0.06)], 5: [((1, 1), 0.02, 0.62, 0.08)], 6: [((1, 1), 0.7, 0.8, 0.07)]}.get(k, [])
        _columna(shell, XPC, y, 0.35, 0.35, HP - PBM + 0.02, S)
    # trabes
    zl = HR - SL
    for y in YC[1:-1]:
        _trabe(inter, (BX0 + 0.30, y), (BX1 - 0.30, y), zl)
    for (xa, xb) in ((BX0 - 0.03, BX0 + 0.27), (BX1 - 0.27, BX1 + 0.03)):
        bx(shell, (xa, BY0 - 0.03, zb), (xb, BY1 + 0.03, zl + 0.004), "concrete", r=0.012)
    for (ya, yb) in ((BY0 - 0.03, BY0 + 0.27), (BY1 - 0.27, BY1 + 0.03)):
        bx(shell, (BX0 + 0.27, ya, zb), (BX1 - 0.27, yb, zl + 0.004), "concrete", r=0.012)
    # losa y pretil
    e = 0.28
    es.slab(roof, BX0 - e, BX1 + e, BY0 - e, BY1 + e, HR, SL, top="slab_worn", bottom="wall_cream", edge="concrete")
    for (a, b) in (((BX0, BY0 + 0.075), (BX1, BY0 + 0.075)), ((BX1 - 0.075, BY0 + 0.15), (BX1 - 0.075, BY1 - 0.15)), ((BX1, BY1 - 0.075), (BX0, BY1 - 0.075)), ((BX0 + 0.075, BY1 - 0.15), (BX0 + 0.075, BY0 + 0.15))):
        L_ = (Vector(b) - Vector(a)).length
        gap = [] if abs(a[1] - b[1]) > 1 or a[1] < 20 else [(L_ - 2.15, L_ - 1.35, 0.0, PAR)]        # paso de la escalera marina, al norte
        gd = [(u - 0.06, u + 0.06, 0.0, 0.10) for u in ((4.5, 12.0, 19.5, 27.0) if abs(a[1] - b[1]) > 1 else ())]
        es.wall(roof, a, b, HR, PAR, 0.15, gap + gd, right="concrete", left="concrete", edge="concrete", axis=0.5)
        for (s0, s1) in ([(0.0, L_)] if not gap else [(0.0, gap[0][0]), (gap[0][1], L_)]):
            u = (Vector(b) - Vector(a)).normalized()
            p, q = Vector(a) + u * s0, Vector(a) + u * s1
            es.coping(roof, tuple(p), tuple(q), HR + PAR, seed=int(a[0] + b[1]))
    # losa del portal con su trabe corrida y transversales
    fx, fy = list(np.arange(11.5, 13.6, 0.07)), list(np.arange(25.0, 27.8, 0.07))
    es.slab(roof, BX1 + 0.031, PX1 + 0.42, BY0 - 0.25, BY1 + 0.25, HP, PSL, top="slab_worn", bottom="wall_cream", edge="concrete", cut=hueco_portal, cut_xs=fx, cut_ys=fy, seed=9, jitter=0.024)
    from kit import escuela_ruina as er
    er.slab_rebar(inter, hueco_portal, 11.5, 13.6, 24.9, 27.9, HP, PSL, sp=0.18, seed=5, hang=0.34)
    zt = HP - PSL
    ys = [BY0 - 0.03] + YC[1:-1] + [BY1 + 0.03]
    for a, b in zip(YC[:-1], YC[1:]):
        _trabe(inter, (XPC, a + 0.17), (XPC, b - 0.17), zt, w=0.27, h=PBM - PSL, mat="concrete")
    for y in YC:
        _trabe(inter, (BX1 + 0.03, y), (XPC - 0.17, y), zt, w=0.25, h=PBM - PSL, mat="concrete")
        _trabe(inter, (XPC - 0.17, y), (XPC + 0.175, y), zt, w=0.35, h=PBM - PSL, mat="concrete")
    del ys
    # muros exteriores
    dz = FL
    for k in range(6):
        y0, y1 = YC[k] + 0.175, YC[k + 1] - 0.175
        nm = _cuarto((y0 + y1) / 2)
        f = es.fin(CUARTOS[nm][2], dz)
        L_ = y1 - y0
        o = [(L_ - u1, L_ - u0, v0 + dz, v1 + dz) for (_, u0, u1, v0, v1) in OP_W[k]]
        M = muro(shell, (BX0, y1), (BX0, y0), 0.0, zb, o, right=EXT, left=f)
        OPS.extend(dict(M=M, op=q, code=c[0], side="w", k=k, nm=nm) for q, c in zip(o, OP_W[k]))
        o = [(u0, u1, v0 + dz, v1 + dz) for (_, u0, u1, v0, v1) in OP_E[k]]
        M = muro(shell, (BX1, y0), (BX1, y1), 0.0, zb, o, right=EXT, left=f, dens=0.7)
        OPS.extend(dict(M=M, op=q, code=c[0], side="e", k=k, nm=nm) for q, c in zip(o, OP_E[k]))
    a, b = BX0 + 0.30, BX1 - 0.30
    o = [(0.80, 2.80, 0.95 + dz, 2.30 + dz), (4.60, 6.60, 0.95 + dz, 2.30 + dz)]
    M = muro(shell, (a, BY0), (b, BY0), 0.0, zb, o, right=EXT, left=es.fin("room", dz))
    OPS.extend(dict(M=M, op=q, code="W", side="s", k=0, nm="guardia") for q in o)
    muro(shell, (b, BY1), (a, BY1), 0.0, zb, (), right=EXT, left=es.fin("tile", dz), dens=1.0)
    # divisiones (de -y a +y: derecha = cuarto del sur si se camina de este a oeste)
    fins = {y: (next(f for (p, q, f) in CUARTOS.values() if q == y), next(f for (p, q, f) in CUARTOS.values() if p == y)) for y in YJ}
    for y in YJ:
        ops, cut = [], None
        if y == 34.0:
            ops = [(5.55, 6.50, 0.0, 2.12)]                   # cocina - despensa
        if y == 19.0:                                         # boquete que la banda abrió de la guardia al dormitorio
            cut = lambda u, v: math.hypot((u - 6.15) / 0.62, (v - 0.92) / 1.02) < 1.0 + 0.13 * _nz(u * 3.0, v * 2.6, 4.0) and v > 0.10 + 0.05 * _nz(u * 5, v, 1)  # noqa: E731
        s, n = fins[y]
        # el muro se dibuja de oeste a este: a su derecha queda el cuarto del sur
        M = muro(inter, (BX0 + 0.30, y), (BX1 - 0.30, y), FL, zb - FL, ops, right=s, left=n, bare=False, axis=0.5, cut=cut)
        for q in ops:
            DOORS.append(dict(M=M @ _T(q[0], 0, q[2]), w=q[1] - q[0], nm="paso_cocina", leaf=False))
    # medio muro de las regaderas
    es.wall(inter, (5.55, 39.10), (5.55, 41.70), FL, 1.95, 0.12, right="tile", left="tile", edge="tile_white", axis=0.5)
    carpinteria(det, shell)


def carpinteria(det, shell):
    """Ventanales de herrería, puertas de lámina y cortina de la ventanilla."""
    from kit import openings as op
    r = rng(31)
    for o in OPS:
        M, (u0, u1, v0, v1), c = o["M"], o["op"], o["code"]
        w, h = u1 - u0, v1 - v0
        if c == "W":
            det.join(es.steel_window(w, h, max(3, int(round(w / 0.42))), 4, seed=int(r.integers(1e6)), broken=0.62, sheet=0.06), M @ _T(u0, 0, v0))
        elif c == "H":
            det.join(es.steel_window(w, h, max(2, int(round(w / 0.42))), 2, seed=int(r.integers(1e6)), broken=0.5, sheet=0.1, vent=False), M @ _T(u0, 0, v0))
        elif c == "D":
            nm = o["nm"]
            st, an = {"guardia": ("ok", 72.0), "dormitorio": ("dented", 80.0), "cocina": ("ok", 76.0), "despensa": ("dented", 38.0), "banos": ("dented", 64.0)}[nm]
            det.join(es.school_door(w, h, seed=int(r.integers(1e6)), angle=an, vision=False, state=st, paint="locker_grey" if nm != "despensa" else "metal_paint"), M @ _T(u0, 0, v0))
            DOORS.append(dict(M=M @ _T(u0, 0, v0), w=w, nm=nm, leaf=True))
        elif c == "C":                                        # ventanilla de la cocina: cortina a medio subir y barra de azulejo
            det.join(op.rolling_shutter(w, h, seed=3, dent=0.8, open_frac=0.62), M @ _T(u0, 0, v0))
            q = M @ _T(u0, 0, v0)
            bx(shell, (-0.12, -0.42, -0.085), (w + 0.12, TW + 0.24, 0.0), "tile_white", r=0.010, seg=3, m=q)
            for x in (0.12, w - 0.12):                        # ménsulas de concreto
                es.loft(shell, [[(x + s * 0.045, 0.004, -0.40), (x + s * 0.045, 0.004, -0.084), (x + s * 0.045, -0.36, -0.084), (x + s * 0.045, -0.36, -0.13)] for s in (-1, 1)], "concrete", q)


# ------------------------------------------------------------------------------------------------------------- concha acústica
def frente(x):
    """Borde curvo del escenario."""
    R = (49 + 2.25) / 3.0
    return 50.0 + R - math.sqrt(R * R - (x - SX) ** 2)


def roto_concha(a, e):
    """Zona reventada del cascarón (azimut y elevación en grados): junto al arco, del lado derecho."""
    return math.hypot((a - 2.0) / 23.0, (e - 41.0) / 16.0) < 1.0 + 0.17 * _nz(a * 0.16, e * 0.19, 5.0) + 0.05 * _nz(a * 0.7, e * 0.8, 2.0)


def cascaron(mb, inter):
    """Cuarto de esfera de concreto armado con cimbra de tabla: rejilla plana de es.grid_solid enrollada a la esfera."""
    import bmesh
    k = math.radians(1.0) * SR
    door = (90 - math.degrees(0.60 / SR), 90 + math.degrees(0.60 / SR), math.degrees(math.asin(2.12 / SR)))
    A = sorted(set(np.round(np.r_[np.arange(0, 181, 3.0), np.arange(0, 31, 0.6), door[0], door[1]], 4)))
    V = sorted(set(np.round(np.r_[np.arange(0, 91, 3.0), np.arange(20, 63, 0.6), door[2]], 4)))
    keep = lambda u, v: not (door[0] < u / k < door[1] and v / k < door[2]) and not roto_concha(u / k, v / k)  # noqa: E731
    en_puerta = lambda u, v: v / k <= door[2] + 0.01 and door[0] - 0.01 <= u / k <= door[1] + 0.01  # noqa: E731
    w = es.grid_solid([a * k for a in A], [e * k for e in V], keep, ST, Matrix.Identity(4), lambda u, v: "concrete", lambda u, v: "concrete", "concrete",
                      frac=lambda u, v: not en_puerta(u, v), frac_mat="concrete", jitter=0.030, seed=4)
    rr = rng(8)
    for v in w.bm.verts:
        u, y, z = v.co
        a, e = u / SR, z / SR
        # cimbra: hiladas de tabla de 14 cm que se notan 1-2 mm, y barriga leve
        rad = SR + y + (0.004 * _nz(a * 5.0, e * 6.0, 1.0) if y < 0.01 else 0.006 * _nz(a * 4.0, e * 5.0, 7.0))
        v.co = Vector((SX + rad * math.cos(a) * math.cos(e), SY + rad * math.sin(a) * math.cos(e), SZ + rad * math.sin(e)))
    bmesh.ops.remove_doubles(w.bm, verts=[v for v in w.bm.verts if v.co.z > SZ + SR - 0.02], dist=0.004)
    mb.join(w)
    w.bm.free()
    # parrilla a la vista en el boquete: varillas sobre meridianos y paralelos, vencidas
    from kit import damage as dm
    rm = SR + ST * 0.5
    P = lambda a, e, d=0.0: Vector((SX + (rm + d) * math.cos(a) * math.cos(e), SY + (rm + d) * math.sin(a) * math.cos(e), SZ + (rm + d) * math.sin(e)))  # noqa: E731
    with dm._detail("high", aaa=True):
        for e in np.arange(23.0, 61.0, 1.75):                 # paralelos (@ 20 cm)
            S = [a for a in np.arange(-0.5, 30, 0.25) if roto_concha(max(a, 0), e)]
            if len(S) < 6:
                continue
            a0, a1 = -0.5, S[-1] + 1.2
            if rr.random() < 0.3:
                a0 = S[-1] - rr.uniform(3, 8)
            am, bow = rr.uniform(0.02, 0.10), rr.uniform(0.0, 0.3)
            pts = [P(math.radians(a0 + (a1 - a0) * j / 24), math.radians(e + bow * math.sin(PI * j / 24)), -am * math.sin(PI * min(1, j / 20)) * (1.6 if a0 > 0 else 1.0)) for j in range(25)]
            dm._rebar(mb, pts, 0.0048, seg=10)
        for a in np.arange(0.9, 28, 1.8):                     # meridianos
            S = [e for e in np.arange(18, 64, 0.25) if roto_concha(a, e)]
            if len(S) < 6:
                continue
            e0, e1 = S[0] - 1.2, S[-1] + 1.2
            am = rr.uniform(0.02, 0.09)
            pts = [P(math.radians(a + 0.25 * math.sin(j)), math.radians(e0 + (e1 - e0) * j / 24), 0.010 - am * math.sin(PI * j / 24)) for j in range(25)]
            dm._rebar(mb, pts, 0.0048, seg=10)


def nervaduras(mb):
    """Refuerzos del trasdós: cuatro costillas sobre meridianos, anillo de remate y zoclo, colados con el cascarón."""
    R = SR + ST
    P = lambda a, e, r, s=0.0: (SX + r * math.cos(e) * math.cos(a) - s * math.sin(a), SY + r * math.cos(e) * math.sin(a) + s * math.cos(a), SZ + r * math.sin(e))  # noqa: E731
    for a in (36.0, 63.0, 117.0, 144.0):
        a = math.radians(a)
        S = [(-0.115, -0.03), (-0.110, 0.085), (-0.095, 0.105), (0.095, 0.105), (0.110, 0.085), (0.115, -0.03)]
        es.loft(mb, [[P(a, math.radians(e), R + d + 0.004 * _nz(e * 0.11 + a, s * 9, 2.0), s) for (s, d) in S] for e in np.arange(0.0, 79.1, 1.0)], "concrete")
    S = [(-0.13, -0.03), (-0.125, 0.115), (-0.11, 0.135), (0.11, 0.135), (0.125, 0.115), (0.13, -0.03)]
    es.loft(mb, [[P(math.radians(a), math.radians(79.5) + s / R, R + d) for (s, d) in reversed(S)] for a in np.arange(0.5, 179.6, 3.0)], "concrete")
    for (a0, a1) in ((1.0, 83.8), (96.2, 179.0)):
        es.loft(mb, [[P(math.radians(a), max(0.0, h / R), R + d) for (h, d) in ((0.0, -0.03), (0.0, 0.070), (0.30, 0.070), (0.335, 0.050), (0.36, -0.03))] for a in np.linspace(a0, a1, 60)], "concrete")


def molduras(shell, inter):
    """Zoclo, pilastras, faja con goterón y marquesina de los dos cuartos de la concha."""
    for nm, (x0, x1, y0, y1) in WINGS.items():
        west = nm == "jefe"
        do = (1.35, 2.35) if west else (2.35, 3.55)
        L_ = y1 - y0
        xw = x0 if west else x1
        s = -1 if west else 1
        Mo = Matrix(((0, -s, 0, xw), (s, 0, 0, y0 if s > 0 else y1), (0, 0, 1, 0), (0, 0, 0, 1)))         # costado libre: x a lo largo, -y hacia afuera
        C = [(_T(x0, y0, 0), x1 - x0, [do], []), (Mo, L_, [], [(L_ / 2 - 0.65, L_ / 2 + 0.65, WZ + 1.35, WZ + 2.25)]), (_T(x1, y1, 0) @ _Rz(180), x1 - x0, [], [])]
        for M, L2, puertas, vent in C:
            # frente y fondo doblan la esquina; el costado muere contra ellos (sin caras encimadas)
            cost = bool(vent)
            e = (lambda v: -0.021) if cost else (lambda v: v)
            cor = [0.0] + [v for d in puertas for v in (d[0] - 0.10, d[1] + 0.10)] + [L2]
            for a, b in zip(cor[::2], cor[1::2]):
                bx(shell, (a - (e(0.035) if a == 0 else 0), -0.035, 0.0), (b + (e(0.035) if b == L2 else 0), 0.02, 0.40), "concrete", r=0.010, m=M)
            for u in (0.0, L2 - 0.32):
                bx(shell, (u - (e(0.024) if u == 0 else 0), -0.024, 0.385), (u + 0.32 + (e(0.024) if u else 0), 0.02, WH - 0.165), "concrete", r=0.008, m=M)
            es.loft(shell, [[(x, y, z) for (y, z) in ((0.02, WH - 0.18), (-0.060, WH - 0.18), (-0.060, WH - 0.160), (-0.048, WH - 0.160), (-0.048, WH - 0.150), (-0.072, WH - 0.150), (-0.075, WH - 0.146), (-0.075, WH + 0.076),
                                                      (-0.066, WH + 0.088), (0.02, WH + 0.105))] for x in (-e(0.075), L2 + e(0.075))], "concrete", M)
            for (a, b, c, d) in vent:                         # marco colado de la ventana
                for q in ((a - 0.11, c - 0.02, a - 0.005, d + 0.11), (b + 0.005, c - 0.02, b + 0.11, d + 0.11), (a - 0.005, d + 0.005, b + 0.005, d + 0.11)):
                    bx(shell, (q[0], -0.028, q[1]), (q[2], 0.02, q[3]), "concrete", r=0.007, m=M)
            for d in puertas:
                es.loft(shell, [[(x, y, z) for (y, z) in ((0.02, 2.46), (-0.035, 2.46), (-0.70, 2.49), (-0.70, 2.475), (-0.735, 2.475), (-0.74, 2.48), (-0.74, 2.565), (-0.735, 2.572), (0.02, 2.62))] for x in (d[0] - 0.28, d[1] + 0.28)], "concrete", M)
    del inter


def arco_concha(mb):
    """Arco de boca: nervadura de 55 x 52 cm con aristas boleadas; reventada donde falta el cascarón."""
    rr = rng(12)
    r0, r1, y0, y1 = SR - 0.02, SR + 0.55, SY - 0.50, SY + 0.03
    A = sorted(set(np.round(np.r_[np.arange(0, 181, 2.0), np.arange(23, 60, 0.3)], 3)))
    base = es.rr_pts(r1 - r0, y1 - y0, 0.035, 4, (r0 + r1) / 2, (y0 + y1) / 2)
    rings = []
    for a in A:
        f = max(0.0, 1 - ((a - 41.5) / 15.5) ** 2) ** 0.5 if 26 < a < 57 else 0.0
        q = []
        for (r, y) in base:
            if f > 0:                                         # se comió la cara de adentro y la de atrás; queda el núcleo irregular
                n1 = min(1.0, max(0.0, 0.5 + 0.55 * _nz(a * 0.21, y * 2.0 + r * 1.3, 3.0) + 0.30 * _nz(a * 0.75, y * 6.0, r * 5.0 + 1.0)))
                dr, dy = f * (0.16 + 0.12 * n1), f * (0.13 + 0.12 * (1 - n1))
                r2 = min(max(r, r0 + dr), r1 - f * 0.05 * n1) + rr.normal(0, 0.010 * min(1, f * 3))
                y2 = min(max(y, y0 + f * 0.07 * n1), y1 - dy) + rr.normal(0, 0.010 * min(1, f * 3))
            else:
                r2, y2 = r, y
            t = math.radians(a)
            q.append((SX + r2 * math.cos(t), y2, SZ + r2 * math.sin(t)))
        rings.append(q)
    es.loft(mb, rings, "concrete")
    from kit import damage as dm
    with dm._detail("high", aaa=True):                        # cuatro varillas de 1/2" y estribos del tramo reventado
        for (r, y) in ((r0 + 0.045, y0 + 0.05), (r0 + 0.045, y1 - 0.05), (r1 - 0.06, y1 - 0.05), ((r0 + r1) / 2, y1 - 0.045)):
            am = rr.uniform(0.0, 0.04)
            pts = [Vector((SX + (r - am * math.sin(PI * j / 30)) * math.cos(math.radians(24 + 35 * j / 30)), y, SZ + (r - am * math.sin(PI * j / 30)) * math.sin(math.radians(24 + 35 * j / 30)))) for j in range(31)]
            dm._rebar(mb, pts, 0.0064, seg=10)
        for a in np.arange(27.5, 57, 1.8):
            t = math.radians(a + rr.normal(0, 0.25))
            c = [(r0 + 0.036, y0 + 0.04), (r1 - 0.05, y0 + 0.04), (r1 - 0.05, y1 - 0.04), (r0 + 0.036, y1 - 0.04), (r0 + 0.036, y0 + 0.04)]
            pts = [Vector((SX + r * math.cos(t), y, SZ + r * math.sin(t))) for (r, y) in c]
            dm._rebar(mb, pts, 0.0035, seg=8)


def escalones(w, n, rise, run, z0, z1):
    """Escalera maciza hasta el piso: n peraltes que suben hacia +Y desde y = 0; la última huella ya es el piso de llegada. (MB, largo)"""
    pts, y = [(0.0, z0)], 0.0
    r = 0.013
    for k in range(n):
        z = z1 - rise * (n - 1 - k)
        pts += [(y, z - r), (y + r * 0.13, z - r * 0.5), (y + r * 0.5, z - r * 0.13), (y + r, z)]
        if k < n - 1:
            y += run
            pts.append((y, z))
    pts += [(y + 0.05, z1), (y + 0.05, z0)]
    mb = MB()
    e = 0.012
    R = []
    for (x, d) in ((0.0, e), (e * 0.3, e * 0.3), (e, 0.0), (w - e, 0.0), (w - e * 0.3, e * 0.3), (w, e)):
        q = _mete(pts[::-1], d) if d else pts[::-1]
        R.append([(x, a, b) for (a, b) in q])
    es.loft(mb, R, "concrete")
    return mb, y


def escenario(inter):
    P = [(26.0 + 14.0 * k / 40, frente(26.0 + 14.0 * k / 40)) for k in range(41)] + [(40.0, 59.0), (26.0, 59.0)]
    t = MB()
    R = [[(x, y, z) for (x, y) in (_mete(P, d) if d else P)] for (z, d) in ((0.0, 0.07), (SZ - 0.16, 0.07), (SZ - 0.148, 0.058), (SZ - 0.146, 0.008), (SZ - 0.14, 0.0), (SZ - 0.014, 0.0), (SZ - 0.004, 0.004), (SZ, 0.014), (SZ, 0.03))]
    es.loft(t, R, ["concrete"] * 5 + ["slab_worn"] * 3)
    k = t.mi("slab_worn")
    for f in t.bm.faces:
        if f.normal.z > 0.9 and f.calc_center_median().z > SZ - 0.01:
            f.material_index = k
    t.bm.normal_update()
    for f in t.bm.faces:
        if abs(f.normal.z) > 0.9 and f.calc_center_median().z > SZ - 0.01:
            f.material_index = k
    inter.join(t)
    t.bm.free()
    b, L = escalones(1.60, 6, 0.20, 0.30, -0.06, SZ)
    inter.join(b, _T(37.2, frente(38.8) + 0.02 - L, 0.0))
    b, L = escalones(1.30, 6, 0.20, 0.27, -0.06, SZ)
    inter.join(b, _T(33.65, 58.985 + L, 0.0) @ _Rz(180))
    # portada de la puerta de atrás
    for (x0, x1, z0, z1) in ((32.20, 32.42, SZ, SZ + 2.40), (33.58, 33.80, SZ, SZ + 2.40), (32.42, 33.58, SZ + 2.12, SZ + 2.40)):
        bx(inter, (x0, 57.92, z0 - 0.002), (x1, 58.90, z1), "concrete", r=0.012, seg=3)


def _sec_grada(hollow, door, chips, a, rr):
    """Perfil radial (r, z) de las gradas en el ángulo a."""
    P = [(GR0, 0.0)]
    for k in range(GN):
        r, z = GR0 + GDR * k, GDZ * (k + 1)
        d = 0.016
        for (kk, a0, half, dep) in chips:
            if kk == k:
                u = abs(a - a0) * math.radians(1) * r / half
                if u < 1:
                    d = max(d, dep * (1 - u * u) ** 0.5)
        j = d * 0.16 if d > 0.02 else 0.0
        n = lambda: rr.normal(0, j) if j else 0.0  # noqa: E731
        P += [(r, z - d), (r + 0.13 * d + abs(n()), z - 0.5 * d + n()), (r + 0.5 * d + n(), z - 0.13 * d - abs(n())), (r + d, z)]
        if k < GN - 1:
            P += [(r + GDR - 0.004, z + 0.004), ]
    re = GR0 + GDR * GN
    P += [(re - 0.014, GDZ * GN), (re - 0.004, GDZ * GN - 0.004), (re, GDZ * GN - 0.014)]
    if door:
        P += [(re, 2.16), (re - 0.20, 2.16)]
    else:
        P += [(re, 0.0), ((re - 0.20) if hollow else (re - 0.01), 0.0)]
    if hollow:
        P.append((re - 0.20, GDZ * GN - 0.15))
        for k in range(GN - 1, 2, -1):
            r = GR0 + GDR * k + 0.15
            P += [(r, GDZ * (k + 1) - 0.15), (r, GDZ * k - 0.15)]
        P += [(GR0 + GDR * 2 + 0.15, GDZ * 3 - 0.15), (GR0 + GDR * 2 + 0.15, 0.0)]
    return P


GH = (241.0, 299.0)                              # tramo hueco: la bodega
GD_ = math.degrees(0.65 / 13.5)
PASILLOS = (231.0, 270.0, 309.0)


def gradas(inter):
    rr = rng(21)
    chips = [(int(rr.integers(GN)), rr.uniform(212, 328), rr.uniform(0.10, 0.45), rr.uniform(0.04, 0.10)) for _ in range(34)]
    zones = [(210.0, 220.5, 0, 0), (220.5, 231.0, 0, 0), (231.0, GH[0], 0, 0), (GH[0], 255.0, 1, 0), (255.0, 270 - GD_, 1, 0), (270 - GD_, 270 + GD_, 1, 1), (270 + GD_, 285.0, 1, 0),
             (285.0, GH[1], 1, 0), (GH[1], 309.0, 0, 0), (309.0, 319.5, 0, 0), (319.5, 330.0, 0, 0)]
    for (a0, a1, hol, door) in zones:
        joint = 0.018 if not door and a0 not in (270 + GD_,) and a1 not in (270 - GD_,) else 0.0
        S = set(np.round(np.linspace(a0 + (joint if a0 not in GH else 0), a1 - (joint if a1 not in GH else 0), max(2, int((a1 - a0) / 1.5) + 1)), 4))
        for (k, c, half, dep) in chips:
            h = math.degrees(half / (GR0 + GDR * k))
            S |= {round(x, 4) for x in np.linspace(c - h, c + h, max(5, int(2 * half / 0.022))) if a0 + 0.05 < x < a1 - 0.05}
        rings = []
        for a in sorted(S):
            t = math.radians(a)
            rings.append([(GC[0] + r * math.cos(t), GC[1] + r * math.sin(t), z) for (r, z) in _sec_grada(hol, door, chips, a, rr)])
        es.loft(inter, rings, "concrete")
    # piso de la bodega
    ri, re = GR0 + GDR * 2 + 0.15, GR0 + GDR * GN - 0.20
    A = np.radians(np.linspace(GH[0], GH[1], 40))
    P = [(GC[0] + (re + 0.004) * math.cos(a), GC[1] + (re + 0.004) * math.sin(a)) for a in A] + [(GC[0] + (ri - 0.004) * math.cos(a), GC[1] + (ri - 0.004) * math.sin(a)) for a in A[::-1]]
    P = P if _area(P) > 0 else P[::-1]
    t = MB()
    es.loft(t, [[(x, y, z) for (x, y) in P] for z in (0.0, 0.055)], "slab_worn")
    inter.join(t)
    t.bm.free()
    # umbral de la puerta de la bodega
    bx(inter, (GC[0] - 0.65, GC[1] - re - 0.215, 0.0), (GC[0] + 0.65, GC[1] - re + 0.06, 0.056), "concrete", r=0.006)
    # medios peldaños de los tres pasillos
    for a in PASILLOS:
        M = _T(GC[0], GC[1], 0) @ _Rz(a)
        for k in range(GN):
            r = GR0 + GDR * k
            if k and a == 270.0 and False:
                continue
            bx(inter, (r - 0.42, -0.60, GDZ * k - 0.002), (r + 0.005, 0.60, GDZ * k + GDZ / 2), "concrete", r=0.014, seg=3, m=M)


def alas(shell, inter, det, roof):
    """Los dos cuartos de la concha: muros altos lisos hacia el público, piso, losa y puertas."""
    for nm, (x0, x1, y0, y1) in WINGS.items():
        west = nm == "jefe"
        losa(inter, _rect(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02), WZ, t=WZ + 0.08, top="slab_worn", r=0.01)
        f, H_ = es.fin("room" if west else "block", WZ), WH + 0.45
        X = [(es.INF, "concrete")]
        do = (1.35, 2.35, WZ, WZ + 2.12) if west else (2.35, 3.55, WZ, WZ + 2.12)
        M = muro(shell, (x0, y0), (x1, y0), 0.0, H_, [do], right=X, left=f, t=0.18, edge="concrete")
        det.join(es.school_door(do[1] - do[0], 2.12, seed=71 + west, angle=74.0 if west else 58.0, vision=False, state="ok" if west else "dented", paint="metal_paint", depth=0.18), M @ _T(do[0], 0, WZ))
        DOORS.append(dict(M=M @ _T(do[0], 0, WZ), w=do[1] - do[0], nm=nm, leaf=True))
        # costado libre con ventana alta; el costado del escenario va ciego
        L_ = y1 - y0 - 0.36
        wo = (L_ / 2 - 0.65, L_ / 2 + 0.65, WZ + 1.35, WZ + 2.25)
        if west:
            M = muro(shell, (x0, y1 - 0.18), (x0, y0 + 0.18), 0.0, H_, [wo], right=X, left=f, t=0.18, edge="concrete")
            muro(inter, (x1, y0 + 0.18), (x1, y1 - 0.18), 0.0, H_, (), right=X, left=f, t=0.18, bare=False, edge="concrete")
        else:
            M = muro(shell, (x1, y0 + 0.18), (x1, y1 - 0.18), 0.0, H_, [wo], right=X, left=f, t=0.18, edge="concrete")
            muro(inter, (x0, y1 - 0.18), (x0, y0 + 0.18), 0.0, H_, (), right=X, left=f, t=0.18, bare=False, edge="concrete")
        det.join(es.steel_window(1.30, 0.90, 3, 2, seed=81 + west, broken=0.6, vent=False, depth=0.18), M @ _T(wo[0], 0, wo[2]))
        OPS.append(dict(M=M, op=wo, code="W", side="w" if west else "e", k=9, nm=nm))
        muro(shell, (x1, y1), (x0, y1), 0.0, H_, (), right=X, left=f, t=0.18, dens=1.0, edge="concrete")
        es.slab(roof, x0 + 0.17, x1 - 0.17, y0 + 0.17, y1 - 0.17, WH, 0.14, top="slab_worn", bottom="wall_cream", edge="concrete")
        for (a, b) in (((x0 + 0.0, y0 + 0.09), (x1, y0 + 0.09)), ((x1 - 0.09, y0 + 0.21), (x1 - 0.09, y1 - 0.21)), ((x1, y1 - 0.09), (x0, y1 - 0.09)), ((x0 + 0.09, y1 - 0.21), (x0 + 0.09, y0 + 0.21))):
            es.coping(roof, a, b, H_, w=0.26, seed=int(a[0]))
        # desagüe de la azotea
        bx(det, (x0 + 0.55, y1 - 0.02, WH + 0.012), (x0 + 0.67, y1 + 0.16, WH + 0.062), "metal_rust", r=0.004)


# ------------------------------------------------------------------------------------------------------------- quiosco (base)
def octo(ap, z, rot=0.0):
    R = ap / math.cos(PI / 8)
    return [(QX + R * math.cos(PI / 8 + PI / 4 * k + rot), QY + R * math.sin(PI / 8 + PI / 4 * k + rot), z) for k in range(8)]


def quiosco_base(inter, shell):
    """Basamento octagonal de 9 m entre caras: zócalo, paño con tableros rehundidos, cornisa y piso; dos escalinatas de 8 peldaños."""
    prof = [(4.56, 0.0), (4.56, 0.20), (4.53, 0.235), (4.47, 0.25), (4.42, 0.26), (4.42, 1.06), (4.44, 1.075), (4.47, 1.085), (4.50, 1.105), (4.56, 1.125), (4.575, 1.14), (4.575, 1.245), (4.565, 1.262), (4.55, QZ), (4.50, QZ)]
    es.loft(inter, [octo(a, z) for (a, z) in prof], ["wall_brick"] * 5 + ["concrete"] * 9, cap0=False)
    t = MB()                                                  # tableros en relieve del paño
    for k in range(8):
        if k in (1, 5):                                       # caras de las escalinatas (norte y sur)
            continue
        M = _T(QX, QY, 0) @ _Rz(45 * k + 45)
        s = 4.42 * math.tan(PI / 8) - 0.30
        ec_ = [(-s, 0.40), (s, 0.40), (s, 0.94), (-s, 0.94)]
        t2 = MB()
        t2.sweep([(-0.02, 0.0), (-0.012, 0.016), (0.0, 0.022), (0.012, 0.016), (0.02, 0.0)], [(4.419, p, q) for (p, q) in ec_], "wall_brick", closed_profile=False, closed_path=True, normal=(1, 0, 0))
        t.join(t2, M)
        t2.bm.free()
    inter.join(t)
    t.bm.free()
    for s in (-1, 1):
        b, L = escalones(2.40, 8, (QZ - ZP) / 8, 0.30, ZP - 0.03, QZ)
        M = _T(QX, QY, 0) @ (_Rz(180) if s > 0 else Matrix.Identity(4))
        inter.join(b, M @ _T(-1.20, -4.52 - L, 0))
        for x in (-1.20, 1.20):                               # alfardas
            y0, y1 = -4.50 - L - 0.10, -4.45
            pr = [(y0, ZP - 0.06), (y0, 0.42), (y0 + 0.30, 0.46), (y1 - 0.25, QZ + 0.10), (y1, QZ + 0.12), (y1, ZP - 0.06)]
            xs = (x - 0.26, x) if x < 0 else (x, x + 0.26)
            e = 0.014
            R = []
            for (xx, d) in ((xs[0], e), (xs[0] + e * 0.3, e * 0.3), (xs[0] + e, 0.0), (xs[1] - e, 0.0), (xs[1] - e * 0.3, e * 0.3), (xs[1], e)):
                q = _mete([(p, z) for (p, z) in reversed(pr)], d) if d else list(reversed(pr))
                R.append([(xx, p, z) for (p, z) in q])
            es.loft(shell, R, "concrete", M)


# ------------------------------------------------------------------------------------------------------------- barda perimetral
MU, HB = 0.20, 0.80                              # espesor y alto del murete
LADOS = {   # nombre: (inicio, fin, número de tramos); recorrido con el exterior a la derecha
    "sur_o": ((0.25, 0.25), (31.05, 0.25), 8), "sur_e": ((40.95, 0.25), (71.75, 0.25), 8), "este_s": ((71.75, 0.25), (71.75, 30.45), 8),
    "este_n": ((71.75, 36.55), (71.75, 61.75), 7), "norte": ((71.75, 61.75), (0.25, 61.75), 19), "oeste": ((0.25, 61.75), (0.25, 0.25), 16)}
PILARES, TRAMOS = [], []
CAIDOS = {("norte", 3), ("oeste", 5)}            # tramos derrumbados, cerrados después con chatarra


def barda(shell):
    seen = set()
    for nm, (p, q, n) in LADOS.items():
        a, b = Vector(p), Vector(q)
        u = (b - a).normalized()
        for i in range(n + 1):
            c = a + (b - a) * (i / n)
            key = (round(c.x, 1), round(c.y, 1))
            if key not in seen:
                seen.add(key)
                PILARES.append((c.x, c.y, math.degrees(math.atan2(u.y, u.x)), nm, i))
            if i == n:
                break
            s0, s1 = c + u * 0.21, a + (b - a) * ((i + 1) / n) - u * 0.21
            L_ = (s1 - s0).length
            TRAMOS.append(dict(lado=nm, i=i, a=tuple(s0), b=tuple(s1), L=L_, rot=math.degrees(math.atan2(u.y, u.x)), caido=(nm, i) in CAIDOS))
            o = Vector((u.y, -u.x)) * (MU / 2)
            cut = None
            if (nm, i) in CAIDOS:
                cut = lambda uu, v, L_=L_: v > 0.16 + 0.10 * _nz(uu * 3.0, v, 2.0) + 1.1 * abs(uu / L_ - 0.5) ** 2 * 2.6  # noqa: E731
            f = [(HB - 0.16, "wall_brick"), (es.INF, "wall_cream")]
            muro(shell, tuple(s0 + o), tuple(s1 + o), 0.0, HB, (), right=f, left=f, t=MU, dens=0.55, cut=cut, edge="wall_cream")
            if cut is None:
                es.coping(shell, tuple(s0), tuple(s1), HB, w=0.25, h=0.065, seed=i * 7 + n)


# ------------------------------------------------------------------------------------------------------------- armado
ALIGERA = dict(EB.ALIGERA)
GRUPOS = ("Skirt", "Shell", "Details", "Interior", "Roof", "Damage", "Furniture", "Upper", "Camp", "Fence", "Cargo", "Wire")


def _aligera(o, key):
    """Reduce la pieza en una escena propia: evaluar la del parque completo por cada pieza tardaba minutos."""
    import bpy
    k = next((v for q, v in ALIGERA.items() if str(key).startswith(q)), None)
    if k is None:
        return
    sc = bpy.data.scenes.get("_aligera") or bpy.data.scenes.new("_aligera")
    sc.collection.objects.link(o)
    m = o.modifiers.new("dec", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = k, True
    vl = sc.view_layers[0]
    vl.update()
    dg = vl.depsgraph
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    sc.collection.objects.unlink(o)
    old, o.data = o.data, me
    o.modifiers.clear()
    bpy.data.meshes.remove(old)


def cota_piso(p):
    """Cota del piso de cada cuerpo para la suciedad al pie (p: n x 3 en coordenadas de planta)."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    out = np.zeros(len(p))
    ed = (x > BX0 + 0.05) & (x < PX1 + 0.05) & (y > BY0 + 0.05) & (y < BY1 - 0.05)
    out[ed] = np.where(z[ed] > HR - 0.02, HR, FL)
    for (x0, x1, y0, y1) in WINGS.values():
        a = (x > x0 + 0.05) & (x < x1 - 0.05) & (y > y0 + 0.05) & (y < y1 - 0.05)
        out[a] = np.where(z[a] > WH - 0.02, WH, WZ)
    c = (np.hypot(x - SX, y - SY) < SR + 0.02) & (z > SZ - 0.02)
    out[c] = SZ
    q = (np.hypot(x - QX, y - QY) < QA + 0.3) & (z > QZ - 0.02)
    out[q] = QZ
    return out


def cota_azotea(p):
    """Arranque del pretil (ennegrecido): el edificio y los dos cuartos; la concha y el quiosco no llevan."""
    x, y = p[:, 0], p[:, 1]
    out = np.full(len(p), 1e9)
    out[(x > BX0 - 0.4) & (x < PX1 + 0.4) & (y > BY0 - 0.4) & (y < BY1 + 0.4)] = HR
    for (x0, x1, y0, y1) in WINGS.values():
        out[(x > x0 - 0.1) & (x < x1 + 0.1) & (y > y0 - 0.1) & (y < y1 + 0.1)] = WH
    return out


def pisos_colision():
    """Cajas de colisión de los pavimentos (la malla visible lleva miles de cantos que no hacen falta para caminar)."""
    mb = MB()
    B = [(14.33, 4.0, 26.0, 8.5), (14.33, 8.5, 50.0, 39.0), (26.0, 4.0, 51.6, 8.5), (32.4, -0.9, 39.6, 4.0), (29.0, 39.0, 38.0, 40.4), (50.0, 35.2, 52.3, 38.6)]
    for (x0, y0, x1, y1) in B:
        mb.box((x0, y0, -0.05), (x1, y1, ZP), "concrete")
    mb.box((COURT[0], COURT[1], -0.05), (COURT[2], COURT[3], ZC), "concrete")
    return mb


def obra(mbs):
    skirt, shell, det, inter, roof = mbs["Skirt"], mbs["Shell"], mbs["Details"], mbs["Interior"], mbs["Roof"]
    plaza(skirt)
    cancha(skirt, det)
    edificio(shell, inter, det, roof)
    cascaron(shell, inter)
    arco_concha(shell)
    nervaduras(shell)
    escenario(inter)
    gradas(inter)
    alas(shell, inter, det, roof)
    molduras(shell, inter)
    quiosco_base(inter, shell)
    barda(shell)


def build_par(bid="PAR_1_parque", collection_root=None, dress=True, only=None, inst=False, estructura=True):
    import os
    cfg = cfg_par(bid)
    cid = cfg["id"]
    for lst in (DOORS, OPS, LIGHTS, PROXIES, BARE, PILARES, TRAMOS):
        lst.clear()
    NM[0] = 0
    root = collection_root or get_collection(cid)
    cols = {k: get_collection(f"{cid}_{k}", root) for k in GRUPOS}
    out = {k: [] for k in GRUPOS}
    mbs = {k: MB() for k in GRUPOS}
    obra(mbs)
    if not estructura:
        for k in GRUPOS:
            mbs[k].bm.free()
            mbs[k] = MB()
    if dress:
        import par_dress
        cx = par_dress.dress(mbs, only, inst=inst)
        if inst and estructura and not only:
            import par_graffiti
            gob = par_graffiti.decals(cx, mbs)
            gob.matrix_world = _T(-ORG.x, -ORG.y, -ORG.z)
            cols["Shell"].objects.link(gob)
            out["Graffiti"] = [gob]
    C = _T(-ORG.x, -ORG.y, -ORG.z)
    for k, mb in mbs.items():
        if len(mb.bm.faces):
            mb.transform(C)
            out[k].append(mb.finish(f"{cid}_{k}", cols[k], uv_size=2.0, merge=0))
    if dress and inst:
        import bpy
        lib, prev, pc = {}, {}, None
        if os.environ.get("PAR_CACHE"):
            from tools import cache_piezas as pc
            prev = pc.previas()
        cols_ = {k: cols[k] for k in cols}
        for n, (key, M, g) in enumerate(cx.place):
            if key not in lib:
                kk = pc.clave(key, vars(par_dress)) if pc and isinstance(key, str) and "(" in key else None
                if kk in prev:
                    o = bpy.data.objects.new(f"{cid}_p{len(lib):03d}", prev[kk])
                    cols_[g].objects.link(o)
                else:
                    o = cx.cache[key].finish(f"{cid}_p{len(lib):03d}", cols_[g], uv_size=2.0, merge=0)
                    _aligera(o, key)
                    if kk:
                        o.data.name = kk
                o["pieza"] = key
                lib[key] = o
            else:
                o = bpy.data.objects.new(f"{lib[key].name}_{n}", lib[key].data)
                o["pieza"] = key
                cols[g].objects.link(o)
            o.matrix_world = C @ M
            out[g].append(o)
        if pc and only is None:
            pc.guarda_previas({o.data for o in lib.values() if o.data.name.startswith("K")})
    out["stats"] = dict(interior_dress=dict(bulb_pos=[list(C @ Vector(p)) for p in LIGHTS]), proxies=PROXIES)
    out["cfg"] = cfg
    return out
