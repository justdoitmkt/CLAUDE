"""escuela_ruina.py — derrumbe y obra improvisada de ESC_1: varilla que cuelga de las losas rotas, muñones de trabe y columna, tabiques
partidos, losas caídas, escombro de tabique, rampa de tablones, puntales, tapancos y herrajes de azotea. Metros; z hacia arriba."""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import cladding as cl
from . import clinic_equipo as ce
from . import damage as dm
from . import escuela as es
from . import escuela_campo as ec
from . import escuela_piel as ep
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx

PI = math.pi


# ------------------------------------------------------------------------------------------------------------- tabique
def brick(mb, M, L=0.24, W=0.12, H=0.06, cut=(False, False), seed=0, mat="brick"):
    """Tabique rojo recocido centrado en x, y; apoyado en z = 0. cut: extremos rotos (fractura irregular en cada punta)."""
    rr = rng(seed)
    r, hw = 0.006, W / 2
    sec = []
    for (cx, cz, a0) in ((hw - r, r, -90), (hw - r, H - r, 0), (-hw + r, H - r, 90), (-hw + r, r, 180)):
        c0, c1 = [(math.cos(math.radians(a0 + e)), math.sin(math.radians(a0 + e))) for e in (0, 90)]
        g = 0.0035                                            # vértice de apoyo en la cara plana: la arista queda viva con sombreado suave
        sec.append((cx + r * c0[0] - g * c1[0], cz + r * c0[1] - g * c1[1]))
        for k in range(3):
            a = math.radians(a0 + 45 * k)
            sec.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        sec.append((cx + r * c1[0] - g * c0[0], cz + r * c1[1] - g * c0[1]))
    n = len(sec)
    t = MB()
    rows = []

    def ring(x, s=1.0, jit=0.0):
        rows.append([t.bm.verts.new(M @ Vector((x + (rr.normal(0, jit) if jit else 0.0), y * s, H / 2 + (z - H / 2) * s))) for (y, z) in sec])
    hx = L / 2
    for side in (0, 1):
        sg = -1 if side == 0 else 1
        seq = []
        if cut[side]:
            sl = rr.uniform(-0.25, 0.25)
            for (s, d, j) in ((0.45, 0.004, 0.006), (0.80, 0.002, 0.005), (1.0, -0.003, 0.0045)):
                seq.append((s, d, j, sl))
        else:
            seq = [(0.80, 0.0, 0.0, 0.0), (0.88, 0.0, 0.0, 0.0), (0.985, -r * 0.35, 0.0, 0.0), (1.0, -r, 0.0, 0.0), (1.0, -r - 0.0035, 0.0, 0.0)]
        if side:
            seq = seq[::-1]
        for (s, d, j, sl) in seq:
            base = [(y * s, H / 2 + (z - H / 2) * s) for (y, z) in sec]
            rows.append([t.bm.verts.new(M @ Vector((sg * (hx + d) + sl * y + (rr.normal(0, j) if j else 0.0), y, z))) for (y, z) in base])
    with t.soft():
        for a, b in zip(rows[:-1], rows[1:]):
            for i in range(n):
                t.face([a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]], mat)
        for R, rev in ((rows[0], True), (rows[-1], False)):
            c = t.bm.verts.new(sum((v.co for v in R), Vector()) / n)
            for i in range(n):
                q = [R[i], R[(i + 1) % n], c]
                t.face(q[::-1] if rev else q, mat)
    mb.join(t)
    t.bm.free()


def loose_bricks(w=2.0, l=1.4, n=26, seed=0):
    """Tabiques y medios tabiques tirados en el piso (planos, de canto o recargados), con pedazos de aplanado y mezcla pegada."""
    rr = rng(seed)
    mb = MB()
    pts = []
    k = 0
    while len(pts) < n and k < 4000:
        k += 1
        x, y = rr.normal(0, w * 0.27), rr.normal(0, l * 0.27)
        L = 0.24 if rr.random() < 0.4 else rr.uniform(0.08, 0.17)
        if abs(x) > w / 2 or abs(y) > l / 2 or any(math.hypot(x - a, y - b) < 0.5 * (L + c) + 0.03 for (a, b, c) in pts):
            continue
        pts.append((x, y, L))
        whole = L > 0.2
        M = _T(x, y, 0) @ _Rz(rr.uniform(0, 360))
        if rr.random() < 0.25:
            M = M @ _T(0, 0, 0.060) @ _Rx(90) @ _T(0, -0.0, -0.03)
        c = (not whole and rr.random() < 0.4, not whole)
        brick(mb, M, L=L, cut=c, seed=seed * 97 + len(pts))
        if rr.random() < 0.35 and whole:                      # costra de mezcla sobre la cara
            bx(mb, (-0.09, -0.045, 0.0595), (rr.uniform(0.0, 0.09), 0.045, 0.071), "mortar", r=0.004, seg=1, m=M)
    for j in range(int(n * 0.8)):                             # aplanado en laja y cascajo
        x, y = rr.normal(0, w * 0.34), rr.normal(0, l * 0.34)
        s = rr.uniform(0.03, 0.09)
        c = dm.chunk((s, s * rr.uniform(0.5, 0.9), s * rr.uniform(0.18, 0.5)), seed=seed * 31 + j, detail="mid")
        z0 = min(v.co.z for v in c.bm.verts)
        mb.join(c, _T(x, y, -z0 - 0.002) @ _Rz(rr.uniform(0, 360)))
    return ep.remap(mb, {"mortar": "debris_fine", "plaster": "wall_cream", "sand": "debris_fine", "rubble": "debris_fine"})


# -------------------------------------------------------------------------------------------------------- varilla y muñones
def slab_rebar(mb, hole, x0, x1, y0, y1, zt, t=0.14, sp=0.20, seed=0, hang=0.30, keep=lambda x, y: True, chunks=5):
    """Parrilla de 3/8" @ 20 cm que asoma en todo el contorno roto de una losa: recorre cada varilla, busca dónde entra al hueco y la
    deja salir doblada; `hang` = fracción de puntas largas que cuelgan. En los claros cortos la varilla cruza completa y vencida."""
    rr = rng(seed)
    nz = dm._Nz(rr)
    st = 0.03
    ends = []
    with dm._detail("high", aaa=True):
        for ax in (0, 1):
            a0, a1, b0, b1 = (x0, x1, y0, y1) if ax == 0 else (y0, y1, x0, x1)
            z = zt - t + (0.034 if ax == 0 else 0.045)
            r = 0.0048
            c = b0 + sp * rr.uniform(0.3, 0.7)
            while c < b1:
                P = (lambda s: (s, c)) if ax == 0 else (lambda s: (c, s))
                ss = np.arange(a0, a1 + st / 2, st)
                g = [bool(hole(*P(s))) for s in ss]
                cuts = []
                for i in range(1, len(ss)):
                    if g[i] != g[i - 1]:
                        cuts.append((ss[i], 1 if g[i] else -1))   # +1 el hueco sigue hacia adelante
                if len(cuts) == 2 and cuts[0][1] == 1 and cuts[1][0] - cuts[0][0] < 2.6 and rr.random() < 0.55:
                    s0, s1 = cuts[0][0] - 0.12, cuts[1][0] + 0.12
                    if keep(*P(s0)) and keep(*P(s1)):
                        sg, side = rr.uniform(0.05, 0.13) * (s1 - s0), rr.normal(0, 0.05)
                        pts = []
                        for j in range(41):
                            f = j / 40
                            e = max(0.0, math.sin(PI * min(1, max(0, (f * (s1 - s0) - 0.12) / (s1 - s0 - 0.24)))))
                            q = P(s0 + f * (s1 - s0))
                            off = side * e
                            pts.append(Vector((q[0] + (off if ax else 0), q[1] + (0 if ax else off), z - sg * e)))
                        dm._rebar(mb, pts, r, seg=10)
                    c += sp * rr.uniform(0.9, 1.1)
                    continue
                for (s, d) in cuts:
                    p = P(s - d * 0.12)
                    if not keep(*p) or rr.random() < 0.10:
                        continue
                    dv = Vector((d, 0, 0)) if ax == 0 else Vector((0, d, 0))
                    long = rr.random() < hang
                    L = rr.uniform(0.75, 1.45) if long else rr.uniform(0.22, 0.58)
                    down = Vector((rr.normal(0, 0.35), rr.normal(0, 0.35), -1.0 if rr.random() < 0.88 else 0.7))
                    kind = str(rr.choice(["bent", "bent", "bent", "kink", "hook", "straight"])) if not long else "bent"
                    pts = [Vector((p[0], p[1], z)) + dv * 0.12 * k / 3 for k in range(3)]
                    pts += dm._rebar_path(rr, pts[-1] + dv * 0.04, dv, L, down, kind)
                    dm._rebar(mb, pts, r, seg=10)
                    ends.append((pts[-1], pts[-6], long))
                c += sp * rr.uniform(0.9, 1.1)
        L = [e for e in ends if e[0].z < zt - t - 0.12]
        for k in range(min(chunks, len(L))):              # cascos de concreto que siguen agarrados a la varilla
            p, q, _ = L[int(k * len(L) / max(1, chunks))]
            s = rr.uniform(0.10, 0.19)
            M = Matrix.Translation(p) @ Matrix.Rotation(rr.uniform(0, 6.28), 4, "Z")
            c = dm.chunk((s, s * 0.8, s * 0.55), seed=seed * 13 + k)
            zc = sum(v.co.z for v in c.bm.verts) / len(c.bm.verts)
            mb.join(c, M @ _T(0, 0, -zc))
    return len(ends)


def stub(w=0.25, d=0.36, h=0.30, n=6, length=0.6, seed=0, mat="wall_cream"):
    """Muñón roto de trabe o columna: caras planas pintadas, recubrimiento botado en los cantos, fractura inclinada en lascas con el
    agregado a la vista y su armado (varillas, estribos). Crece hacia +Z, w en X, d en Y."""
    rr = rng(seed)
    o = ec.nz_(ec.off_(rr))
    mb = MB()
    hw, hd = w / 2, d / 2
    nx, ny = max(10, int(w / 0.0115)), max(10, int(d / 0.0115))
    ta = rr.uniform(0, 2 * PI)
    tilt = Vector((math.cos(ta), math.sin(ta))) * rr.uniform(0.30, 0.55)
    C = [(rr.uniform(-hw, hw), rr.uniform(-hd, hd), rr.uniform(-0.030, 0.030), rr.normal(0, 0.42), rr.normal(0, 0.42)) for _ in range(int(w * d / 0.0034) + 6)]
    H0 = h * 0.86

    def top(x, y):                                            # lascas: cada celda es un plano propio
        qx, qy = x + 0.010 * o(x * 28, y * 28), y + 0.010 * o(x * 28, y * 28, 7)
        c = min(C, key=lambda c: (qx - c[0]) ** 2 + (qy - c[1]) ** 2)
        e = max(abs(x) / hw, abs(y) / hd)
        z = H0 + tilt.x * x + tilt.y * y + c[2] + c[3] * (x - c[0]) + c[4] * (y - c[1]) + 0.006 * o(x * 60, y * 60, 3)
        return max(h * 0.42, z - 0.045 * max(0.0, (e - 0.72) / 0.28) ** 1.5 * (1 + o(x * 9, y * 9, 5)))

    def cover(x, y, z, zt):                                   # recubrimiento botado cerca de la fractura
        a = max(0.0, 1 - (zt - z) / (0.075 + 0.055 * o(x * 7, y * 7, 11)))
        return (0.010 + 0.022 * max(0.0, 0.5 + o(x * 11, y * 11, 13))) * a ** 0.55 if a > 0 else 0.0

    def inset(x, y, k):
        e = max(abs(x) / hw, abs(y) / hd)
        f = 1 - k / min(hw, hd) * max(0.0, (e - 0.55) / 0.45)
        return x * f, y * f
    X = [-hw + w * i / nx for i in range(nx + 1)]
    Y = [-hd + d * j / ny for j in range(ny + 1)]
    T = {}
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            zt = top(x, y)
            px, py = inset(x, y, cover(x, y, zt, zt))
            T[i, j] = mb.bm.verts.new((px, py, zt))
    for i in range(nx):
        for j in range(ny):
            mb.face([T[i, j], T[i + 1, j], T[i + 1, j + 1], T[i, j + 1]], "debris_fine")
    ring = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]
    cols, nz_s = [], 14
    for (i, j) in ring:
        x, y, zt = X[i], Y[j], T[i, j].co.z
        ch = 0.0045 if (i in (0, nx) and j in (0, ny)) else 0.0                    # canto de la columna boleado
        col = []
        for q in range(nz_s):
            t = 1 - (1 - q / nz_s) ** 1.9
            z = zt * t
            k = cover(x, y, z, zt)
            px, py = inset(x, y, k)
            col.append(mb.bm.verts.new((px - math.copysign(ch, x) * (ch > 0), py - math.copysign(ch, y) * (ch > 0), z)))
            col[-1].index = 0
        cols.append((col + [T[i, j]], [cover(x, y, zt * (1 - (1 - q / nz_s) ** 1.9), zt) for q in range(nz_s)] + [1.0]))
    for a in range(len(ring)):
        (A, ka), (B_, kb) = cols[a], cols[(a + 1) % len(ring)]
        for q in range(nz_s):
            mb.face([A[q], B_[q], B_[q + 1], A[q + 1]], mat if max(ka[q + 1], kb[q + 1]) < 0.0035 else "concrete")
    # armado: esquinas y medios, a 45 mm del paño
    r = 0.0079
    cx, cy = hw - 0.048, hd - 0.048
    pos = [(-cx, -cy), (cx, -cy), (cx, cy), (-cx, cy), (0, -cy), (0, cy), (cx, 0), (-cx, 0)][:n]
    with dm._detail("high", aaa=True):
        for (bx_, by) in pos:
            out = Vector((bx_, by, 0)).normalized()
            bend = (out * rr.uniform(0.4, 1.0) + Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), 0)) * 0.6).normalized()
            L = length * rr.uniform(0.5, 1.1) * (0.35 if rr.random() < 0.15 else 1.0)
            z = top(bx_, by)
            p = [Vector((bx_, by, z - 0.05)), Vector((bx_, by, z - 0.004))]
            q = dm._rebar_path(rr, p[-1], Vector((rr.uniform(-0.04, 0.04), rr.uniform(-0.04, 0.04), 1)).normalized(), L, bend,
                               kind=("bent", "bent", "kink", "straight", "hook")[int(rr.integers(5))])
            dm._rebar(mb, [p[0]] + q, r)
        zm = max(v.co.z for v in T.values())
        for k, (dz, tl, op) in enumerate(((0.030, 5, 0.0), (0.115, 20, 0.05))):
            dm._stirrup(mb, 0.0, 0.0, zm + dz, cx + r + 0.004, cy + r + 0.004, rr, tilt=(rr.uniform(-tl, tl), rr.uniform(-tl, tl)), open_=op)
    return mb


def fallen_beam(L=2.3, w=0.25, d=0.36, seed=0, mat="wall_cream"):
    """Tramo de trabe caído, con las dos puntas rotas y su varilla; a lo largo de X, apoyado en z = 0."""
    mb = MB()
    n = stub(w - 0.001, d - 0.001, 0.26, 6, 0.45, seed, mat)
    m = stub(w - 0.001, d - 0.001, 0.26, 6, 0.55, seed + 7, mat)
    bx(mb, (-L / 2, -w / 2, 0.0), (L / 2, w / 2, d), mat, r=0.012, seg=2)
    A = _T(0, 0, d / 2)
    mb.join(n, A @ _T(L / 2 - 0.01, 0, 0) @ _Ry(90) @ _Rz(90))
    mb.join(m, A @ _T(-L / 2 + 0.01, 0, 0) @ _Ry(-90) @ _Rz(90))
    return mb


def slab_panel(L=2.6, w=2.1, t=0.14, seed=0, top="terrazzo", bottom="wall_cream", bars=True):
    """Pedazo de losa con contorno de fractura; cara superior en z = 0, x 0..L, y ±w/2. La varilla sale por los cuatro cantos."""
    rr = rng(seed)
    ph = rr.uniform(0, 6, 4)

    def cut(x, y):
        a = 0.10 + 0.07 * math.sin(y * 4.1 + ph[0]) + 0.05 * math.sin(y * 9.7 + ph[1])
        b = 0.10 + 0.07 * math.sin(y * 3.3 + ph[2]) + 0.05 * math.sin(y * 8.9 + ph[3])
        c = 0.09 + 0.06 * math.sin(x * 3.7 + ph[1]) + 0.04 * math.sin(x * 10.3 + ph[2])
        e = 0.09 + 0.06 * math.sin(x * 4.3 + ph[3]) + 0.04 * math.sin(x * 9.1 + ph[0])
        return x < a or x > L - b or y < -w / 2 + c or y > w / 2 - e
    mb = MB()
    es.slab(mb, 0, L, -w / 2, w / 2, 0.0, t, top=top, bottom=bottom, edge="concrete", cut=cut, cut_xs=np.arange(0.07, L, 0.07),
            cut_ys=np.arange(-w / 2 + 0.07, w / 2, 0.07), seed=seed, jitter=0.024)
    if bars:
        out = lambda x, y: cut(x, y) if (0 < x < L and -w / 2 < y < w / 2) else True
        slab_rebar(mb, out, -0.3, L + 0.3, -w / 2 - 0.3, w / 2 + 0.3, 0.0, t, sp=0.24, seed=seed + 3, hang=0.0, chunks=0)
    return mb


def rubble(R=1.8, n=95, seed=0, bricks=30):
    """Montón de derrumbe: cascos de concreto y cascajo con tabiques encima y alrededor."""
    mb = ep.remap(dm.rubble_pile(R, seed=seed, n=n), {"rubble": "debris_fine", "sand": "debris_fine", "mortar": "debris_fine", "plaster": "wall_cream"})
    b = loose_bricks(R * 3.0, R * 3.0, bricks, seed + 5)
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromBMesh(mb.bm)
    # cada tabique se asienta sobre lo que tenga debajo
    seen, comps = set(), []
    b.bm.verts.ensure_lookup_table()
    for v in b.bm.verts:
        if v in seen:
            continue
        st, comp = [v], []
        seen.add(v)
        while st:
            q = st.pop()
            comp.append(q)
            for e in q.link_edges:
                o = e.other_vert(q)
                if o not in seen:
                    seen.add(o)
                    st.append(o)
        comps.append(comp)
    rr = rng(seed + 11)
    for comp in comps:
        c = sum((v.co for v in comp), Vector()) / len(comp)
        zs = []
        for v in comp[:: max(1, len(comp) // 9)]:
            h = bvh.ray_cast(Vector((v.co.x, v.co.y, 5.0)), Vector((0, 0, -1)))
            zs.append(h[0].z if h[0] is not None else 0.0)
        zs.sort()
        dz = max(0.0, zs[int(len(zs) * 0.72)])
        if dz > 0.03:
            Mr = Matrix.Translation(c) @ _Rx(rr.normal(0, 16)) @ _Ry(rr.normal(0, 16)) @ Matrix.Translation(-c)
            for v in comp:
                v.co = Mr @ v.co
        for v in comp:
            v.co.z += dz
    mb.join(b)
    return mb


# ------------------------------------------------------------------------------------------------------- obra improvisada
def plank_ramp(L=4.6, w=0.62, step=0.36, seed=0):
    """Pasarela de dos tablones con travesaños clavados cada 36 cm; sube a lo largo de +X, cara de abajo en z = 0."""
    rr = rng(seed)
    mb = MB()
    for k, y in enumerate((-w / 4 - 0.004, w / 4 + 0.004)):
        ec.wood(mb, (rr.uniform(-0.05, 0.05), y, 0.020), (L + rr.uniform(-0.06, 0.06), y, 0.020), w / 2 - 0.012, 0.038, "wood_grey" if k else "wood", up=(0, 0, 1), seed=seed + k)
    x = 0.22
    k = 0
    while x < L - 0.1:
        ec.wood(mb, (x, -w / 2 - rr.uniform(0.0, 0.03), 0.0555), (x, w / 2 + rr.uniform(0.0, 0.03), 0.0555), 0.042, 0.030, "wood", up=(0, 0, 1), seed=seed + 20 + k)
        for y in (-w * 0.36, -w * 0.12, w * 0.13, w * 0.37):
            cl.nail(mb, (x + rr.uniform(-0.006, 0.006), y, 0.0705), (0, 0, 1), r=0.0042, mat="metal_rust", seg=12, pop=0.004 if rr.random() < 0.2 else 0.0)
        x += step * rr.uniform(0.96, 1.04)
        k += 1
    return mb


def prop(h=2.2, seed=0, head=0.9):
    """Puntal de madera: rollizo cuadrado sobre arrastre y cuñas, con cabezal arriba y dos patas de gallo. Cabezal en X."""
    rr = rng(seed)
    mb = MB()
    ec.wood(mb, (-0.32, 0, 0.022), (0.32, 0, 0.022), 0.19, 0.040, "wood_grey", up=(0, 0, 1), seed=seed)
    bx(mb, (-0.075, -0.05, 0.042), (0.075, 0.05, 0.060), "wood", r=0.003)
    ec.wood(mb, (0, 0, 0.060), (rr.uniform(-0.01, 0.01), 0, h - 0.090), 0.092, 0.092, "wood_grey", up=(0, 1, 0), seed=seed + 1)
    ec.wood(mb, (-head / 2, 0, h - 0.045), (head / 2, 0, h - 0.045), 0.092, 0.088, "wood", up=(0, 0, 1), seed=seed + 2)
    for s in (-1, 1):
        ec.wood(mb, (s * 0.045, -0.060, h - 0.52), (s * 0.36, -0.060, h - 0.105), 0.085, 0.024, "wood", up=(0, 1, 0), seed=seed + 4 + s)
        for (x, z) in ((s * 0.040, h - 0.49), (s * 0.052, h - 0.44), (s * 0.31, h - 0.080), (s * 0.35, h - 0.062)):
            cl.nail(mb, (x, -0.072, z), (0, -1, 0), r=0.0042, mat="metal_rust", seg=12, pop=0.0)
    return mb


def sheet_boards(w=2.4, h=1.6, seed=0):
    """Ventana tapada con lámina: dos o tres hojas onduladas y una placa oxidada, sujetas con fajillas de madera y pijas."""
    rr = rng(seed)
    mb = MB()
    n = 3 if w > 1.8 else 2
    x = -w / 2 - 0.12
    ws = rr.dirichlet([7] * n) * (w + 0.40)
    for k in range(n):
        z0, z1 = -0.02 + rr.uniform(0, 0.08), h + rr.uniform(-0.10, 0.14)
        M = _T(x, -0.052 - 0.014 * (k % 2), 0) @ _Ry(rr.normal(0, 1.1))
        if k == 1 and seed % 2:
            t = MB()
            bx(t, (0, -0.001, z0), (ws[k], 0.001, z1), "metal_rust", r=0.0008, seg=1, m=M)
            mb.join(t)
        else:
            es.sheet(mb, M, float(ws[k]), z0, z1, mat=("roof_metal", "metal_rust", "galvanized")[int(rr.integers(3))], bend=0.012, seed=seed * 7 + k)
        x += ws[k] - 0.10
    for z in (0.16 + rr.uniform(0, 0.05), h - 0.16):
        ec.wood(mb, (-w / 2 - 0.16, -0.090, z), (w / 2 + 0.16, -0.090, z + rr.normal(0, 0.015)), 0.085, 0.022, "wood_grey", up=(0, -1, 0), seed=seed + int(z * 10))
        for s in np.linspace(-w / 2 - 0.10, w / 2 + 0.10, 6):
            cl.nail(mb, (s, -0.101, z), (0, -1, 0), r=0.0046, mat="metal_rust", seg=12, pop=0.0)
    for s in (-1, 1):                                         # polín de respaldo al que se clava la fajilla
        ec.wood(mb, (s * (w / 2 + 0.115), -0.020, 0.0), (s * (w / 2 + 0.115), -0.020, h + 0.05), 0.075, 0.038, "wood", up=(0, -1, 0), seed=seed + 9 + s)
    return mb


def sign_letters(s="PUBLIC SCHOOL", size=0.52, depth=0.035, gap=0.12, drop=(), miss=(), mat="metal_rust", seed=0):
    """Letras sueltas de lámina sobre separadores, atornilladas al pretil (plano XZ, cara a -Y; centradas en x, base en z = 0).
    drop: índices que cuelgan de un solo perno; miss: índices que ya no están (quedan los pernos)."""
    rr = rng(seed)
    mb = MB()
    L = []
    for ch in s:
        if ch == " ":
            L.append((None, size * 0.45))
            continue
        t = MB()
        ce.text(t, ch, size, depth, mat, None, align="LEFT", bold=True, res=10)
        xs = [v.co.x for v in t.bm.verts]
        L.append((t, max(xs) - min(xs), min(xs)))
    W = sum(e[1] for e in L) + gap * (len(L) - 1)
    x = -W / 2
    for i, e in enumerate(L):
        t, w = e[0], e[1]
        if t is not None:
            top = max(v.co.y for v in t.bm.verts)
            B = _T(x, -0.030, 0) @ _Rx(90) @ _T(-e[2], 0, 0)
            if i in drop:
                p = B @ Vector((e[2] + w * 0.16, top * 0.93, 0))
                B = Matrix.Translation(p) @ _Ry(rr.uniform(16, 24)) @ Matrix.Translation(-p) @ B
            if i not in miss:
                mb.join(t, B)
            for (fx, fy) in ((0.16, 0.93), (0.84, 0.07)):     # pernos con separador
                q = Vector((x + w * fx, 0.0, top * fy))
                mb.cyl((q.x, 0.002, q.z), (q.x, -0.032, q.z), 0.0085, seg=16, mat="steel")
            t.bm.free()
        x += w + gap
    return mb


def hatch_open(w=0.90, d=0.90, h=0.32, ang=108, seed=0):
    """Registro de azotea abierto: brocal de concreto con hueco, marco de ángulo, tapa de lámina abatida con bisagras, jaladera y tope de
    cadena. Hueco centrado en el origen, z = 0 en la losa; bisagras hacia +Y."""
    mb = MB()
    t = 0.12
    prof = [(0.0, -0.01), (0.0, h - 0.020), (0.0, h - 0.014), (0.004, h - 0.004), (0.014, h), (0.020, h), (t - 0.024, h), (t - 0.018, h), (t - 0.005, h - 0.005),
            (t, h - 0.018), (t, h - 0.024), (t, 0.0), (t + 0.05, -0.01)]        # brocal colado de una pieza, con chaflán al pie
    rings = [[(x, y, z) for (x, y) in es.rr_pts(w + 2 * o, d + 2 * o, 0.006 + 0.10 * max(0.0, o), 4, 0, 0)] for (o, z) in prof]
    es.loft(mb, rings, "concrete", cap0=False, cap1=False)
    for (x0, x1, y0, y1) in ((-w / 2 - 0.045, w / 2 + 0.045, -d / 2 - 0.045, -d / 2 - 0.004), (-w / 2 - 0.045, w / 2 + 0.045, d / 2 + 0.004, d / 2 + 0.045), (-w / 2 - 0.045, -w / 2 - 0.004, -d / 2, d / 2), (w / 2 + 0.004, w / 2 + 0.045, -d / 2, d / 2)):
        bx(mb, (x0, y0, h - 0.001), (x1, y1, h + 0.005), "metal_rust", r=0.0015, seg=1)
    H = _T(0, d / 2 + 0.075, h + 0.020) @ _Rx(-ang)
    lw, ld = w + 0.16, d + 0.16
    lid = MB()
    bx(lid, (-lw / 2, -ld, 0.012), (lw / 2, 0.0, 0.015), "metal_paint", r=0.001, seg=1)
    for (a, b, c, e) in ((-lw / 2, lw / 2, -ld, -ld + 0.003), (-lw / 2, -lw / 2 + 0.003, -ld, 0), (lw / 2 - 0.003, lw / 2, -ld, 0)):
        bx(lid, (a, c, -0.045), (b, e, 0.0125), "metal_paint", r=0.0008, seg=1)
    for y in (-ld * 0.33, -ld * 0.67):                        # refuerzos de ángulo por dentro
        bx(lid, (-lw / 2 + 0.004, y - 0.015, -0.018), (lw / 2 - 0.004, y + 0.015, 0.0118), "metal_paint", r=0.002, seg=1)
    lid.tube([(-0.09, -ld + 0.10, 0.015), (-0.09, -ld + 0.10, 0.050), (-0.075, -ld + 0.10, 0.062), (0.075, -ld + 0.10, 0.062), (0.09, -ld + 0.10, 0.050), (0.09, -ld + 0.10, 0.015)], 0.006, seg=14, mat="steel")
    mb.join(lid, H)
    for x in (-0.30, 0.30):
        for k in range(3):
            mb.cyl((x - 0.045 + k * 0.0305, d / 2 + 0.075, h + 0.020), (x - 0.016 + k * 0.0305, d / 2 + 0.075, h + 0.020), 0.010, seg=20, mat="steel")
        bx(mb, (x - 0.045, d / 2 + 0.008, h + 0.0045), (x + 0.045, d / 2 + 0.080, h + 0.0095), "steel", r=0.001, seg=1)
        bx(mb, (x - 0.045, -0.080, 0.0145), (x + 0.045, -0.004, 0.0190), "steel", r=0.001, seg=1, m=H)
    a, b = Vector((w / 2 - 0.03, 0.05, h + 0.012)), H @ Vector((w / 2 - 0.03, -ld * 0.52, -0.004))
    ec_chain(mb, a, b, 0.10)
    return mb


def ec_chain(mb, a, b, sag=0.1, pitch=0.026, r=0.0026, mat="steel"):
    """Cadena de eslabón redondo entre dos puntos."""
    L = (b - a).length
    n = max(4, int(L * 1.05 / pitch))
    P = [a.lerp(b, i / n) + Vector((0, 0, -4 * sag * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for i in range(n):
        d = (P[i + 1] - P[i]).normalized()
        u = d.cross(Vector((0, 0, 1)))
        u = u.normalized() if u.length > 1e-3 else Vector((1, 0, 0))
        v = d.cross(u)
        if i % 2:
            u, v = v, u
        c = (P[i] + P[i + 1]) / 2
        q = [c + d * (0.0175 * math.cos(t)) + u * (0.0085 * math.sin(t)) for t in np.linspace(0, 2 * PI, 15)]
        mb.tube(q, r, seg=8, mat=mat, caps=False)


def scupper(seed=0):
    """Gárgola de azotea: caja de lámina que atraviesa el pretil con botaguas y embudo a la bajada (muro en y = 0, sale a -Y)."""
    mb = MB()
    bx(mb, (-0.11, -0.012, 0.0), (0.11, 0.16, 0.004), "galvanized", r=0.001, seg=1)
    for x in (-0.11, 0.108):
        bx(mb, (x, -0.012, 0.0), (x + 0.002, 0.16, 0.11), "galvanized", r=0.0006, seg=1)
    for (x0, x1, z0, z1) in ((-0.15, 0.15, 0.112, 0.15), (-0.15, -0.112, -0.03, 0.112), (0.112, 0.15, -0.03, 0.112)):
        bx(mb, (x0, -0.006, z0), (x1, -0.001, z1), "galvanized", r=0.001, seg=1)
    rows = []
    for (z, hx, y0, y1, k) in ((0.02, 0.115, -0.150, -0.006, 0.0), (-0.13, 0.115, -0.150, -0.006, 0.0), (-0.25, 0.058, -0.118, -0.006, 1.0), (-0.30, 0.056, -0.116, -0.006, 1.0)):
        cy, hy = (y0 + y1) / 2, (y1 - y0) / 2
        ring = []
        for i in range(32):
            a = 2 * PI * (i + 0.5) / 32
            ca, sa = math.cos(a), math.sin(a)
            sq = 1.0 / max(abs(ca), abs(sa))
            f = sq * (1 - k) + k
            ring.append(mb.bm.verts.new((hx * ca * f, cy + hy * sa * f, z)))
        rows.append(ring)
    with mb.soft():
        for a, b in zip(rows[:-1], rows[1:]):
            for i in range(32):
                mb.face([a[i], a[(i + 1) % 32], b[(i + 1) % 32], b[i]], "galvanized")
    return mb


def felt_patch(w=2.2, l=1.0, seed=0, mat="rubber"):
    """Parche de cartón asfáltico sobre la losa: hoja ondulada de orilla irregular con chapopote en el traslape."""
    rr = rng(seed)
    nz = dm._Nz(rr)
    mb = MB()
    nx, ny = int(w / 0.06), int(l / 0.06)
    rows = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            x, y = w * (i / nx - 0.5), l * (j / ny - 0.5)
            e = min(i, nx - i, j, ny - j) / 4.0
            p = Vector((x, y, seed))
            z = 0.004 + 0.007 * max(0.0, nz(p, 2.3)) * min(1, e + 0.35) + (0.030 * max(0.0, nz(p, 1.1)) ** 2 if e < 0.6 else 0.0)
            row.append(mb.bm.verts.new((x + (0.015 * nz(p, 6.0) if i in (0, nx) else 0), y + (0.015 * nz(p + Vector((3, 0, 0)), 6.0) if j in (0, ny) else 0), z)))
        rows.append(row)
    with mb.soft():
        for j in range(ny):
            for i in range(nx):
                mb.face([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]], mat)
        for (A, B) in ((rows[0], False), (rows[-1], True)):
            low = [mb.bm.verts.new((v.co.x, v.co.y, 0.0)) for v in A]
            for i in range(nx):
                q = [A[i], low[i], low[i + 1], A[i + 1]]
                mb.face(q[::-1] if B else q, mat)
        for (k, rev) in ((0, True), (nx, False)):
            A = [r[k] for r in rows]
            low = [mb.bm.verts.new((v.co.x, v.co.y, 0.0)) for v in A]
            for i in range(ny):
                q = [A[i], low[i], low[i + 1], A[i + 1]]
                mb.face(q[::-1] if rev else q, mat)
    return mb


def gallery(w=4.6, d=1.55, h=3.6, stair=1, seed=0, mat="metal_paint"):
    """Balcón de acero del gimnasio con escalera marinera inclinada (barco): plataforma de lámina antiderrapante sobre canales, ménsulas al
    muro (y = 0, sale a +Y), barandal de tubo y escalera a lo largo de X hacia el lado `stair`. z = 0 en la duela; piso a h."""
    mb = MB()
    st = mat
    zt = h
    # plataforma: placa con lágrima, canales perimetrales y travesaños
    bx(mb, (-w / 2, 0.012, zt - 0.006), (w / 2, d, zt), "steel", r=0.001, seg=1)
    t = MB()
    k = 0
    for x in np.arange(-w / 2 + 0.05, w / 2 - 0.02, 0.055):
        for j, y in enumerate(np.arange(0.05, d - 0.03, 0.055)):
            a = 45 if (k + j) % 2 else -45
            t.join(_tear(), _T(x, y, zt) @ _Rz(a))
        k += 1
    mb.join(t)
    t.bm.free()
    for y in (0.030, d - 0.030):
        bx(mb, (-w / 2, y - 0.004, zt - 0.158), (w / 2, y + 0.004, zt - 0.0065), st, r=0.0015, seg=1)
        for z in (zt - 0.158, zt - 0.0145):
            bx(mb, (-w / 2, y - (0.004 if y < d / 2 else 0.048), z), (w / 2, y + (0.048 if y < d / 2 else 0.004), z + 0.008), st, r=0.0015, seg=1)
    n = 6
    for i in range(n):
        x = -w / 2 + 0.03 + (w - 0.06) * i / (n - 1)
        bx(mb, (x - 0.004, 0.035, zt - 0.150), (x + 0.004, d - 0.035, zt - 0.015), st, r=0.0015, seg=1)
    for x in (-w / 2 + 0.25, 0.0, w / 2 - 0.25):              # ménsulas con tornapunta a placa de muro
        bx(mb, (x - 0.09, 0.0, zt - 0.95), (x + 0.09, 0.012, zt - 0.16), st, r=0.002, seg=1)
        for z in (zt - 0.90, zt - 0.74, zt - 0.24):
            for dx in (-0.06, 0.06):
                es.hexbolt(mb, (x + dx, 0.012, z), (0, 1, 0), 0.016)
        mb.tube([(x, 0.012, zt - 0.86), (x, d - 0.10, zt - 0.17)], 0.024, seg=24, mat=st)
        bx(mb, (x - 0.045, d - 0.16, zt - 0.172), (x + 0.045, d - 0.04, zt - 0.158), st, r=0.002, seg=1)
    # escalera: dos gualdras de canal, huellas de rejilla; 45 grados
    s = stair
    run = h / math.tan(math.radians(50))
    x1 = s * w / 2
    sw, y0 = 0.72, d - 0.80
    for y in (y0, y0 + sw):
        a, b = Vector((x1, y, zt - 0.09)), Vector((x1 + s * (run + 0.02), y, 0.02))
        dd = (b - a).normalized()
        up = dd.cross(Vector((0, 1, 0))).normalized()
        if up.z < 0:
            up = -up
        F = Matrix((dd, Vector((0, 1, 0)), up)).transposed().to_4x4()
        if F.determinant() < 0:
            F = Matrix((dd, Vector((0, -1, 0)), up)).transposed().to_4x4()
        F.translation = a
        L = (b - a).length
        bx(mb, (0, -0.004, -0.075), (L, 0.004, 0.075), st, r=0.0015, seg=1, m=F)
        for z in (-0.075, 0.067):
            sg = 1 if y > y0 else -1
            o = sg * (1 if (F.to_3x3() @ Vector((0, 1, 0))).y > 0 else -1)
            bx(mb, (0, min(0.004 * o, 0.040 * o), z), (L, max(0.004 * o, 0.040 * o), z + 0.008), st, r=0.0015, seg=1, m=F)
    nst = int(round(h / 0.20))
    for i in range(1, nst):
        z = h - h * i / nst
        x = x1 + s * run * i / nst
        for dy in np.arange(y0 + 0.03, y0 + sw - 0.02, 0.030):
            bx(mb, (x - 0.115, dy - 0.0016, z - 0.026), (x + 0.115, dy + 0.0016, z), st, r=0.0006, seg=1)
        for dx in (-0.115, -0.04, 0.035, 0.112):
            mb.tube([(x + dx, y0 + 0.005, z - 0.004), (x + dx, y0 + sw - 0.005, z - 0.004)], 0.0032, seg=8, mat=st)
        bx(mb, (x + s * 0.112 - 0.004, y0 + 0.006, z - 0.034), (x + s * 0.112 + 0.004, y0 + sw - 0.006, z + 0.002), "paint_yellow", r=0.001, seg=1)
    for y in (y0 + 0.02, y0 + sw - 0.02):                     # pasamanos de la escalera
        p, q = Vector((x1 + s * 0.05, y, zt + 0.95)), Vector((x1 + s * (run - 0.02), y, 0.92))
        mb.tube(em_fillet([p + Vector((-s * 0.25 if y > d / 2 else -s * 0.04, 0, 0.03)), p, q, q + Vector((s * 0.14, 0, -0.02)), q + Vector((s * 0.14, 0, -0.30))], 0.07), 0.0191, seg=24, mat=st)
        for f in (0.12, 0.5, 0.88):
            c = p.lerp(q, f)
            mb.tube([(c.x, y, c.z - 0.98), (c.x, y, c.z)], 0.0167, seg=24, mat=st)
    # barandal
    y = d - 0.045
    xs = np.linspace(-w / 2 + 0.05, w / 2 - 0.05, 5)
    for z in (1.07, 0.56):
        mb.tube([(-w / 2 + 0.05, y, zt + z), (w / 2 - 0.05, y, zt + z)], 0.0211, seg=24, mat=st)
        xo = -s * (w / 2 - 0.05)
        mb.tube([(xo, y, zt + z), (xo, 0.05, zt + z)], 0.0211, seg=24, mat=st)
    for x in xs:
        mb.tube([(x, y, zt), (x, y, zt + 1.07)], 0.0211, seg=24, mat=st)
        bx(mb, (x - 0.05, y - 0.05, zt), (x + 0.05, y + 0.044, zt + 0.008), st, r=0.0015, seg=1)
    mb.tube([(xo, 0.05, zt), (xo, 0.05, zt + 1.07)], 0.0211, seg=24, mat=st)
    xi = s * (w / 2 - 0.05)                                   # tramo corto entre el muro y el arranque de la escalera
    for z in (1.07, 0.56):
        mb.tube([(xi, 0.05, zt + z), (xi, y0 - 0.02, zt + z)], 0.0211, seg=24, mat=st)
    for q in (0.05, y0 - 0.02):
        mb.tube([(xi, q, zt), (xi, q, zt + 1.07)], 0.0211, seg=24, mat=st)
    bx(mb, (-w / 2, d - 0.004, zt), (w / 2, d + 0.002, zt + 0.10), st, r=0.001, seg=1)
    return mb


def em_fillet(P, r):
    from .escuela_mob import fillet
    return fillet([Vector(p) for p in P], r)


_TEAR = None


def _tear():
    """Lágrima de la placa antiderrapante (30 x 8 x 1,5 mm)."""
    mb = MB()
    n = 10
    top = [mb.bm.verts.new((0.011 * math.cos(2 * PI * i / n), 0.0024 * math.sin(2 * PI * i / n), 0.0015)) for i in range(n)]
    low = [mb.bm.verts.new((0.0145 * math.cos(2 * PI * i / n), 0.0042 * math.sin(2 * PI * i / n), 0.0)) for i in range(n)]
    with mb.soft():
        mb.face(top, "steel")
        for i in range(n):
            mb.face([low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]], "steel")
    return mb


def plaster_crumbs(w=1.6, d=0.5, n=34, seed=0, paint="wall_brick", free=False):
    """Cascotes al pie de un desconchón: lajas de aplanado de 12-20 mm con su pintura por una cara, pedacería de tabique y polvo grueso.
    Se amontonan contra el muro (y = 0) y ralean hacia afuera (-y); free: caído del plafón, regado en redondo y sin tabique."""
    rr = rng(seed)
    mb = MB()
    top = []
    for k in range(3 * n):
        big = k < n * 0.30
        R_ = rr.uniform(0.05, 0.13) if big else (rr.uniform(0.014, 0.05) if k < n else rr.uniform(0.005, 0.014))
        y = rr.normal(0, d * 0.42) if free else -abs(rr.normal(0, d * 0.42)) - R_ * 0.7
        x = rr.normal(0, w * 0.27)
        t = rr.uniform(0.012, 0.020) if k < n else R_ * rr.uniform(0.6, 1.3)
        m = int(rr.integers(15, 21)) if big else int(rr.integers(8, 12)) if k < n else 6
        A = [2 * math.pi * (i + rr.uniform(-0.3, 0.3)) / m for i in range(m)]
        ph, c3, el = rr.uniform(0, 6.28), rr.uniform(0.08, 0.24), rr.uniform(0.55, 0.95)      # contorno: lóbulos grandes + quiebres finos
        P = [(R_ * q * math.cos(a), R_ * q * el * math.sin(a)) for a in A
             for q in (0.82 + c3 * math.sin(2 * a + ph) + 0.10 * math.sin(3 * a + 2 * ph) + rr.normal(0, 0.055),)]
        z = max([0.0] + [h * 0.8 for (a, b, r_, h) in top if math.hypot(a - x, b - y) < r_ * 0.8])
        s_ = 7 if z == 0 else 14
        M = _T(x, y, z + 0.002 + R_ * 0.10) @ _Rz(rr.uniform(0, 360)) @ _Rx(rr.normal(0, s_)) @ _Ry(rr.normal(0, s_))
        up = rr.random() < 0.55
        e = min(0.003, t * 0.2)
        jig = [(1 + rr.normal(0, 0.05), 1 + rr.normal(0, 0.05)) for _ in P]
        rings = [[(px * 0.75, py * 0.75, 0.0) for px, py in P], [(px * 0.95, py * 0.95, 0.0) for px, py in P],
                 [(px * a, py * b, e) for (px, py), (a, b) in zip(P, jig)], [(px * b, py * a, t - e) for (px, py), (a, b) in zip(P, jig)],
                 [(px * 0.96, py * 0.96, t) for px, py in P], [(px * 0.75, py * 0.75, t + 0.0004) for px, py in P]]
        c1, c2 = ("mortar", paint) if up else (paint, "mortar")
        es.loft(mb, rings, [c1, c1, "mortar", c2, c2], m=M)
        top.append((x, y, R_, z + t + R_ * 0.12))
    for k in range(0 if free else 3):
        brick(mb, _T(rr.normal(0, w * 0.25), -rr.uniform(0.10, d), 0.001) @ _Rz(rr.uniform(0, 360)), L=rr.uniform(0.07, 0.15), cut=(True, k == 0), seed=seed * 17 + k)
    return mb
