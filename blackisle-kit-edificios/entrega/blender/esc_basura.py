"""esc_basura.py — segunda pasada de ESC_1: lo que cae y se junta en un edificio abandonado, encima de lo que ya vistió cada cuarto.
Vidrio de las ventanas rotas, aplanado caído del plafón (con su hueco y la varilla a la vista), cascotes al pie de los muros y hojarasca que metió
el viento. Todo son piezas compartidas; se colocan solo donde el piso o el plafón está plano y libre (rayo contra la estructura)."""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import esc_builder as E
from kit import escuela as es
from kit.common import MB, rng
from kit.escuela import _Rx, _Ry, _Rz, _T

PI = math.pi
ZC = {1: E.Z1 + E.H - E.SL, 2: E.Z2 + E.H - E.SL}


# ----------------------------------------------------------------------------------------------------------------- piezas
def glass_fall(w=2.2, n=70, seed=0):
    """Vidrio de 4 mm al pie de una ventana rota: esquirlas largas y pedacería. Cae contra el muro (y = 0) y salta hacia -y."""
    rr = rng(seed + 700)
    mb = MB()
    for k in range(n):
        a = rr.uniform(0.05, 0.13) if k < n * 0.22 else rr.uniform(0.012, 0.05)
        b = a * rr.uniform(0.28, 0.75)
        m = int(rr.integers(3, 6))
        A = np.sort(rr.random(m) * 2 * PI)
        if m == 3 or np.diff(np.append(A, A[0] + 2 * PI)).max() > 2.7:
            A = np.array([2 * PI * (i + rr.uniform(-0.28, 0.28)) / m for i in range(m)])
        P = [(a * math.cos(t), b * math.sin(t)) for t in A]
        y = -0.03 - abs(rr.normal(0, 0.34)) - a * 0.6
        M = _T(rr.uniform(-w / 2, w / 2) * 0.96, y, 0.0025 + 0.05 * a) @ _Rz(rr.uniform(0, 360)) @ _Rx(rr.normal(0, 2.2)) @ _Ry(rr.normal(0, 2.2))
        lo, hi = mb._verts([(x, q, 0.0) for x, q in P], M), mb._verts([(x, q, 0.0038) for x, q in P], M)
        mb.face(list(reversed(lo)), "glass")
        mb.face(hi, "glass")
        for i in range(m):
            j = (i + 1) % m
            mb.face([lo[i], lo[j], hi[j], hi[i]], "glass")
    return mb


def leaf_drift(w=1.4, d=0.5, n=80, seed=0, wall=True):
    """Hojarasca seca: hojas ovaladas de 4 a 9 cm, dobladas por la nervadura y enroscadas; más tupida contra el muro."""
    rr = rng(seed + 900)
    mb = MB()
    S = (0.0, 0.16, 0.40, 0.68, 0.90, 1.0)                              # a lo largo de la hoja
    Wd = (0.04, 0.62, 1.0, 0.72, 0.28, 0.02)
    with mb.soft():
        for k in range(n):
            L = rr.uniform(0.04, 0.09)
            hw, fold, curl, tw = L * rr.uniform(0.22, 0.34), rr.uniform(0.15, 0.75), rr.uniform(-1.3, 1.6), rr.uniform(-0.5, 0.5)
            y = (-abs(rr.normal(0, d * 0.5)) - 0.04) if wall else rr.normal(0, d * 0.5)
            pile = math.exp(-abs(y) / (d * 0.5)) * 0.035
            M = _T(rr.normal(0, w * 0.27), y, 0.004 + rr.random() * pile) @ _Rz(rr.uniform(0, 360)) @ _Rx(rr.normal(0, 13)) @ _Ry(rr.normal(0, 13))
            mt = ("cardboard", "burlap", "hay", "cardboard", "wood_dark")[int(rr.integers(5))]
            up, dn = [], []
            zmin = 0.0
            for s, q in zip(S, Wd):
                t = curl * (s - 0.4)
                cx, cz = L * (s - 0.4) * (1 - 0.12 * t * t), L * 0.42 * t * (s - 0.4)
                ww, rt = hw * q * (1 + rr.normal(0, 0.06)), tw * (s - 0.4)
                row = [(cx, sg * ww * math.cos(fold) - 0.2 * rt * abs(sg) * ww, cz + abs(sg) * ww * math.sin(fold) + sg * ww * rt) for sg in (-1, 0, 1)]
                up.append(row)
                dn.append([(x_, y_, z_ - 0.0006) for x_, y_, z_ in row])
                zmin = min(zmin, min(z_ for _, _, z_ in row))
            M = M @ _T(0, 0, -zmin)
            U, D = [mb._verts(r_, M) for r_ in up], [mb._verts(r_, M) for r_ in dn]
            for i in range(5):
                for j in range(2):
                    mb.face([U[i][j], U[i + 1][j], U[i + 1][j + 1], U[i][j + 1]], mt)
                    mb.face([D[i][j], D[i][j + 1], D[i + 1][j + 1], D[i + 1][j]], mt)
            mb.tube([M @ Vector((L * -0.40, 0, up[0][1][2])), M @ Vector((L * -0.55, hw * 0.1, up[0][1][2] + 0.002)), M @ Vector((L * -0.72, hw * 0.3, up[0][1][2] + 0.001))],
                    0.0006, 5, mt)
    return mb


def ceiling_spall(R=0.55, seed=0, bars=True):
    """Aplanado caído del plafón: labio levantado de 9-12 mm, concreto poroso y la parrilla de varilla oxidada asomando. z = 0 es el lecho de losa."""
    rr = rng(seed + 300)
    mb = MB()
    m = 96
    ph = [rr.uniform(0, 6.28) for _ in range(6)]
    el = rr.uniform(0.62, 0.95)

    def ro(a):
        return R * (1 + 0.16 * math.sin(2 * a + ph[0]) + 0.11 * math.sin(3 * a + ph[1]) + 0.07 * math.sin(5 * a + ph[2]) + 0.04 * math.sin(9 * a + ph[3]) + 0.025 * math.sin(17 * a + ph[4]))
    A = [2 * PI * i / m for i in range(m)]
    jg = [1 + rr.normal(0, 0.012) for _ in A]
    lip = [0.0085 + 0.0035 * math.sin(2 * a + ph[5]) + rr.normal(0, 0.0008) for a in A]
    ring = lambda k, z: [(ro(a) * j * k * math.cos(a), ro(a) * j * k * el * math.sin(a), z(i) if callable(z) else z) for i, (a, j) in enumerate(zip(A, jg))]  # noqa: E731
    rings = [ring(1.10, -0.0004), ring(1.045, lambda i: -0.45 * lip[i]), ring(1.004, lambda i: -0.95 * lip[i]), ring(0.988, lambda i: -lip[i]), ring(0.975, -0.0022)]
    for k in (0.90, 0.72, 0.52, 0.32, 0.14):
        rings.append([(x, y, -0.0018 - 0.0030 * rr.random()) for x, y, _ in ring(k * (1 + rr.normal(0, 0.01)), 0)])
    es.loft(mb, list(reversed(rings)), list(reversed(["wall_cream", "wall_cream", "wall_cream", "mortar"] + ["concrete"] * 5)), cap0=True, cap1=False)
    if bars:
        def chord(p, d):                                                # tramo de la recta dentro del 96 % del contorno
            ts = [t for t in np.linspace(-1.6 * R, 1.6 * R, 160) for q in (p + d * t,)
                  if math.hypot(q.x, q.y / el) < 0.97 * ro(math.atan2(q.y / el, q.x) % (2 * PI))]
            return (min(ts), max(ts)) if ts else None
        g = rr.uniform(-0.2, 0.2)
        for ax, (sp, rad, z) in enumerate(((0.20, 0.0048, -0.0050), (0.25, 0.0040, -0.0125))):
            d = Vector((math.cos(g + ax * PI / 2), math.sin(g + ax * PI / 2), 0))
            nn = Vector((-d.y, d.x, 0))
            o0 = rr.uniform(-0.08, 0.08)
            for i in range(-4, 5):
                p = nn * (i * sp + o0)
                c = chord(p, d)
                if c is None or c[1] - c[0] < 0.10:
                    continue
                sag = rr.uniform(0.0, 0.010) if c[1] - c[0] > 0.4 else 0.0
                pts = [p + d * (c[0] + (c[1] - c[0]) * f) + Vector((0, 0, z - sag * 4 * f * (1 - f))) for f in np.linspace(0, 1, 7)]
                mb.tube(pts, rad, 12, "metal_rust")
    return mb


# ------------------------------------------------------------------------------------------------------------- colocación
def _dentro(poly, x, y):
    c, k = False, len(poly) - 1
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i][:2], poly[k][:2]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
        k = i
    return c


def basura(cx):
    T = []
    for g in ("Interior", "Shell", "Roof"):
        b = cx.mbs[g].bm
        b.faces.ensure_lookup_table()
        T.append(BVHTree.FromBMesh(b))
    rr = rng(4242)
    cnt = {}

    def plano(M, w, d, z, abajo=True, tol=0.012, cy=-0.5):
        """¿El rectángulo w x d (y de cy-0.5 a cy+0.5, en fracciones de d) cae completo sobre la cota z y sin muebles encima?"""
        ok = 0
        for a in np.linspace(-0.45, 0.45, 5):
            for b_ in np.linspace(-0.45, 0.45, 3):
                q = M @ Vector((a * w, (cy + b_) * d, 0))
                o = Vector((q.x, q.y, z + (0.9 if abajo else -0.9)))
                hs = [h[0].z for h in (t.ray_cast(o, Vector((0, 0, -1 if abajo else 1)), 1.6) for t in T) if h[0] is not None]
                if not hs or abs((max(hs) if abajo else min(hs)) - z) > tol:
                    continue
                if abajo and any(s[2] < z + 0.12 and s[3] > z + 0.01 and _dentro(s[1], q.x, q.y) for s in cx.solids):
                    continue
                ok += 1
        return ok / 15

    def pon(spec, M, g, k):
        cx.put(spec, cx.mk(spec), M, g)
        cx.n += 1
        cnt[k] = cnt.get(k, 0) + 1
    G = {1: "Furniture", 2: "Upper"}
    # 1. vidrio bajo las ventanas rotas, por dentro y a ratos por fuera
    from esc_exterior import TAP, _lado
    for i, o in enumerate(E.OPS_EXT):
        if o["code"] not in ("W", "w", "H"):
            continue
        side, k = _lado(o)
        tap = TAP.get((o["lv"], side), {}).get(k, ".") != "."
        u0, u1, v0, v1 = o["op"]
        w = u1 - u0
        zf = E.FZ[o["lv"]]
        if side == "b" and o["lv"] == 1:
            zf = E.Z1
        Mi = o["M"] @ _T((u0 + u1) / 2, E.TW + 0.012, 0)
        Mi = Matrix.Translation((Mi.translation.x, Mi.translation.y, zf)) @ Mi.to_3x3().to_4x4() @ _Rz(180)
        if (not tap or i % 3 == 0) and plano(Mi, w * 0.9, 0.7, zf) > 0.55:
            pon(f"eb.glass_fall({2.4 if w > 2 else 1.1},{74 if w > 2 else 34},{i % 4})", Mi, G[o["lv"]], "vidrio")
        if o["lv"] == 1 and i % 2 == 0:
            q = o["M"] @ _T((u0 + u1) / 2, -0.012, 0)
            Me = Matrix.Translation((q.translation.x, q.translation.y, 0.0)) @ q.to_3x3().to_4x4()
            pon(f"eb.glass_fall({2.4 if w > 2 else 1.1},{74 if w > 2 else 34},{(i + 1) % 4})", Me, "Damage", "vidrio")
    # 2. aplanado caído del plafón y su cascote abajo
    fl = [(M.translation.x, M.translation.y, M.translation.z) for (key, M, _) in cx.place if "fluorescent" in str(key)]
    CU = {1: [(0.3, 0.3, 9.5, 7.8), (9.9, 0.3, 16.0, 7.8), (16.4, 0.3, 29.0, 7.8), (29.3, 0.3, 35.5, 7.8), (0.3, 10.5, 7.8, 26.5), (0.3, 26.9, 7.8, 36.4), (37.5, 10.5, 45.0, 20.0),
              (37.5, 20.4, 45.0, 29.7), (37.5, 30.1, 45.0, 36.4), (0.3, 8.2, 45.0, 10.2), (0.3, 8.2, 45.0, 10.2), (8.2, 10.5, 10.2, 36.3), (35.1, 10.5, 37.2, 36.3)],
          2: [(0.3, 0.3, 16.0, 7.8), (0.3, 0.3, 16.0, 7.8), (16.4, 0.3, 25.7, 7.8), (26.1, 0.3, 35.5, 7.8), (0.3, 10.5, 7.8, 20.0), (0.3, 20.4, 7.8, 29.7), (0.3, 30.1, 7.8, 36.4),
              (37.5, 10.5, 45.0, 20.0), (37.5, 20.4, 45.0, 29.7), (37.5, 30.1, 45.0, 36.4), (0.3, 8.2, 45.0, 10.2), (0.3, 8.2, 45.0, 10.2), (8.2, 10.5, 10.2, 36.3), (35.1, 10.5, 37.2, 36.3)]}
    hechos = []
    for lv in (1, 2):
        for ci, (x0, y0, x1, y1) in enumerate(CU[lv]):
            n = 2 if (x1 - x0) * (y1 - y0) > 40 else 1
            for _ in range(60):
                if n == 0:
                    break
                R_ = float(rr.choice([0.38, 0.55, 0.72] if min(x1 - x0, y1 - y0) > 3 else [0.34, 0.46]))
                if min(x1 - x0, y1 - y0) < 2.4 * R_ + 0.1:
                    continue
                x, y = rr.uniform(x0 + 1.2 * R_, x1 - 1.2 * R_), rr.uniform(y0 + 1.2 * R_, y1 - 1.2 * R_)
                a = float(rr.uniform(0, 360))
                M = _T(x, y, ZC[lv]) @ _Rz(a)
                if plano(M, 2.7 * R_, 2.7 * R_, ZC[lv], abajo=False, tol=0.004, cy=0.0) < 1 or any(math.hypot(x - f[0], y - f[1]) < R_ * 1.4 + 0.65 and abs(f[2] - ZC[lv]) < 0.6 for f in fl) \
                        or any(math.hypot(x - q[0], y - q[1]) < 3.0 and lv == q[2] for q in hechos):
                    continue
                k = len(hechos)
                pon(f"eb.ceiling_spall({R_},{k % 5})", M, G[lv], "plafón")
                hechos.append((x, y, lv))
                n -= 1
                Mf = _T(x, y, E.FZ[lv]) @ _Rz(a + 40)
                if plano(Mf, 1.6 * R_, 1.6 * R_, E.FZ[lv], cy=0.0) > 0.55:
                    pon(f"er.plaster_crumbs({2.2 * R_:.2f},{1.6 * R_:.2f},{int(52 * R_ + 8)},{k % 4},'wall_cream',free=True)", Mf, G[lv], "cascote")
    # 3. cascotes al pie de los muros interiores
    for lv in (1, 2):
        for ci, (x0, y0, x1, y1) in enumerate(CU[lv]):
            for _ in range(2):
                s = int(rr.integers(4))
                x, y, a = [(rr.uniform(x0 + 1, max(x0 + 1.01, x1 - 1)), y1 + 0.10, 0.0), (rr.uniform(x0 + 1, max(x0 + 1.01, x1 - 1)), y0 - 0.12, 180.0),
                           (x1 + 0.12, rr.uniform(y0 + 0.9, max(y0 + 0.91, y1 - 0.9)), -90.0), (x0 - 0.12, rr.uniform(y0 + 0.9, max(y0 + 0.91, y1 - 0.9)), 90.0)][s]
                M0 = _T(x, y, E.FZ[lv]) @ _Rz(a)
                d = M0.to_3x3() @ Vector((0, 1, 0))
                h = [q for q in (t.ray_cast(M0.translation - d * 0.6 + Vector((0, 0, 0.35)), d, 1.2) for t in T) if q[0] is not None]      # el muro real
                if not h:
                    continue
                p = min(h, key=lambda q: q[3])[0]
                M = _T(p.x, p.y, E.FZ[lv]) @ _Rz(a)
                if plano(M @ _T(0, -0.03, 0), 1.1, 0.45, E.FZ[lv]) > 0.75:
                    pon(f"er.plaster_crumbs(1.2,0.4,24,{int(rr.integers(4))},'{'wall_teal' if ci % 3 else 'wall_cream'}')", M @ _T(0, -0.004, 0), G[lv], "pie de muro")
    # 4. hojarasca: contra los muros de galerías, patio, pórtico y pasillos; poca dentro de los salones con ventana rota
    L = []
    for y in np.arange(11.6, 36.0, 3.24):
        L += [(8.08, y + rr.uniform(-0.7, 0.7), 90, 1), (37.28, y + rr.uniform(-0.7, 0.7), -90, 1), (8.08, y + rr.uniform(-0.7, 0.7), 90, 2), (37.28, y + rr.uniform(-0.7, 0.7), -90, 2)]
    for x in np.arange(11.5, 35.0, 3.24):
        L += [(x + rr.uniform(-0.6, 0.6), 38.92, 0, 1), (x + rr.uniform(-0.6, 0.6), 10.41, 180, 0)]
    for x in np.arange(2.0, 44.0, 5.2):
        L += [(x, 8.08, 180, 1), (x + 2.4, 10.25, 0, 1), (x + 1.2, 8.08, 180, 2)]
    L += [(x, 0.0, 0, 3) for x in (1.8, 5.1, 11.2, 14.6, 33.6, 37.0)] + [(0.0, y, -90, 3) for y in (5.6, 14.9, 21.4, 28.2, 35.2, 45.0, 51.0)] + \
         [(45.36, y, 90, 3) for y in (15.0, 21.6, 28.4, 35.0)] + [(17.4, -0.005, 0, 4), (27.8, -0.005, 0, 4)]
    zs = {0: E.ZY, 1: E.Z1, 2: E.Z2, 3: 0.0, 4: E.Z1}
    for i, (x, y, a, q) in enumerate(L):
        z = zs[q]
        M0 = _T(x, y, z) @ _Rz(a)
        d = M0.to_3x3() @ Vector((0, 1, 0))
        h = [e for e in (t.ray_cast(M0.translation - d * 0.7 + Vector((0, 0, 0.12)), d, 1.4) for t in T) if e[0] is not None]
        if not h:
            continue
        p = min(h, key=lambda e: e[3])[0]
        M = _T(p.x, p.y, z) @ _Rz(a)
        if rr.random() < 0.80 and (q == 3 or plano(M @ _T(0, -0.03, 0), 1.0, 0.4, z) > 0.6):
            pon(f"eb.leaf_drift({(1.3, 1.9)[i % 2]},{(0.42, 0.6)[i % 2]},{(70, 120)[i % 2]},{i % 5})", M, "Damage" if q in (0, 3, 4) else G[q], "hojas")
    for k in range(26):                                                 # sueltas a media pieza
        x, y, z = [(rr.uniform(10.8, 34.6), rr.uniform(11, 36), E.ZY), (rr.uniform(8.6, 10.0), rr.uniform(11, 36), E.Z1), (rr.uniform(35.4, 36.8), rr.uniform(11, 36), E.Z2),
                   (rr.uniform(17, 28.5), rr.uniform(-2.6, 6), E.Z1)][k % 4]
        M = _T(x, y, z) @ _Rz(rr.uniform(0, 360))
        if plano(M, 1.6, 1.4, z, cy=0.0) > 0.7:
            pon(f"eb.leaf_drift(2.2,1.6,34,{5 + k % 3},wall=False)", M, "Damage" if z == E.ZY else G[1 if z == E.Z1 else 2], "hojas")
    print("   basura:", cnt, flush=True)
