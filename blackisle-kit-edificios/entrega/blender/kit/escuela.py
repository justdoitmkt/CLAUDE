"""escuela.py — arquitectura de la escuela pública (ESC_1): muros a dos tonos, losas que se rompen, ventanales de herrería, puertas
de salón, columnas pintadas y barandal de tubo.

Convenciones del kit: metros, Z arriba, exterior de cada vano hacia -Y local (u = X, v = Z, y = 0..espesor hacia adentro).
Cada pieza pequeña se arma en su propio MB y se une (`mb.join`): biselar sobre la malla destino recorre el modelo entero.
Medidas: criterios normativos de secundaria de la SEP (módulo 3,24 x 8,00 m, pasillo volado >= 2,25 m); herrería de ángulo y
T de 1 1/4" x 1/8" (32 x 3,2 mm), vidrio de 3 mm con mastique; tubo de barandal de 1 1/2" (Ø 48,3 mm) y 1" (Ø 33,4 mm).
"""
import math

import bpy  # noqa: F401
import bmesh
import numpy as np
from mathutils import Matrix, Vector

from .common import MB, rng

PI = math.pi
INF = 1e9


def _T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def _Rx(d):
    return Matrix.Rotation(math.radians(d), 4, "X")


def _Ry(d):
    return Matrix.Rotation(math.radians(d), 4, "Y")


def _Rz(d):
    return Matrix.Rotation(math.radians(d), 4, "Z")


def frame(o, x, y, z):
    """Matriz con origen o y ejes locales x, y, z (vectores)."""
    m = Matrix.Identity(4)
    for c, v in enumerate((x, y, z)):
        for r in range(3):
            m[r][c] = v[r]
    for r in range(3):
        m[r][3] = o[r]
    return m


def bx(mb, mn, mx, mat, r=0.004, seg=2, m=None, soft=False):
    """Caja de aristas redondeadas armada aparte y unida."""
    t = MB()
    if soft:
        with t.soft():
            t.box(mn, mx, mat, bevel=r, seg=seg, m=m)
    else:
        t.box(mn, mx, mat, bevel=r, seg=seg, m=m)
    mb.join(t)
    t.bm.free()


def rr_pts(w, d, r, n=4, cx=0.0, cy=0.0):
    """Rectángulo de esquinas redondeadas (antihorario), n tramos por esquina."""
    r = min(r, 0.499 * w, 0.499 * d)
    out = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            out.append((cx + sx * (w / 2 - r) + r * math.cos(a), cy + sy * (d / 2 - r) + r * math.sin(a)))
    return out


def loft(mb, rings, mats, m=None, cap0=True, cap1=True, soft=False):
    """Une anillos (listas de puntos 3D con el mismo número de vértices). mats: str o lista por tramo entre anillos."""
    t = MB()
    V = [t._verts(r, m) for r in rings]
    k = len(V[0])
    ctx = t.soft() if soft else None
    if ctx:
        ctx.__enter__()
    for i in range(len(V) - 1):
        mt = mats if isinstance(mats, str) else mats[i]
        for j in range(k):
            jj = (j + 1) % k
            t.face([V[i][j], V[i][jj], V[i + 1][jj], V[i + 1][j]], mt)
    if ctx:
        ctx.__exit__()
    m0 = mats if isinstance(mats, str) else mats[0]
    m1 = mats if isinstance(mats, str) else mats[-1]
    if cap0:
        t.face(list(reversed(V[0])), m0)
    if cap1:
        t.face(V[-1], m1)
    mb.join(t)
    t.bm.free()


def disc(mb, c, axis, r, h, mat, seg=24, ch=0.0015):
    """Cilindro corto con canto matado: base en c, alto h a lo largo de axis."""
    c, a = Vector(c), Vector(axis).normalized()
    q = a.to_track_quat("Z", "Y").to_matrix()
    ch = min(ch, 0.45 * h, 0.3 * r)

    def ring(rad, z):
        return [c + q @ Vector((rad * math.cos(2 * PI * k / seg), rad * math.sin(2 * PI * k / seg), z)) for k in range(seg)]
    loft(mb, [ring(r, 0.0), ring(r, h - ch), ring(r - ch, h)], mat)


def hexbolt(mb, p, axis, d=0.010, mat="metal_rust", washer=True):
    """Cabeza hexagonal con arandela sobre una cara (d = diámetro nominal del tornillo)."""
    p, a = Vector(p), Vector(axis).normalized()
    q = a.to_track_quat("Z", "Y").to_matrix()
    z = 0.0
    if washer:
        disc(mb, p - a * 0.0005, a, d * 1.05, 0.0021, mat, seg=20, ch=0.0004)
        z = 0.0015
    R, H = d * 0.98, d * 0.62

    def ring(rad, h):
        return [p + q @ Vector((rad * math.cos(PI * k / 3), rad * math.sin(PI * k / 3), h)) for k in range(6)]
    loft(mb, [ring(R, z), ring(R, z + H * 0.8), ring(R * 0.88, z + H)], mat)


# ---------------------------------------------------------------------------------------------------------- muros y losas
FIN = {   # acabado de una cara: [(altura superior sobre el piso, material)]
    "ext": [(1.45, "wall_brick"), (INF, "wall_cream")], "concrete": [(INF, "concrete")], "block": [(INF, "block")],
    "room": [(1.20, "wall_teal"), (INF, "wall_cream")], "gal": [(1.20, "wall_brick"), (INF, "wall_cream")],
    "cream": [(INF, "wall_cream")], "tile": [(1.80, "tile_white"), (INF, "wall_cream")], "gym": [(1.80, "wall_teal"), (INF, "wall_cream")],
}


def fin(name, dz):
    """Acabado `name` para un muro cuyo desplante queda dz m por debajo del piso terminado."""
    return [(t if t == INF else t + dz, m) for (t, m) in FIN[name]]


def _fin(spec, v):
    for (top, mat) in FIN[spec] if isinstance(spec, str) else spec:
        if v < top:
            return mat
    return "wall_cream"


def grid_solid(us, vs, keep, t, M, front, back, edge, frac=None, frac_mat="concrete", jitter=0.0, seed=0, arris=0.0, reveal=None, skin=None):
    """Placa de espesor t sobre la rejilla us x vs (celdas donde keep(cu, cv)). Local: u = X, v = Z, y = 0 (cara `front`) .. t (`back`).
    front/back: función(cu, cv) -> material. edge: material de los cantos rectos.
    frac(u, v) -> True marca los vértices del borde roto: se desordenan (`jitter`) y su canto lleva dos hileras intermedias
    con entrantes y salientes (material frac_mat): concreto o tabique quebrado en lugar de un corte limpio.
    arris: radio con que se bolean las aristas de los vanos (reveal(u, v) -> True en el borde de un vano).
    skin(cu, cv) -> True: ahí no falta el muro, solo se cayó el aplanado de la cara `front` (24 mm): canto del aplanado, fondo de mezcla y
    cara `back` intacta."""
    r = np.random.default_rng(seed)
    w = MB()
    us, vs = [round(float(x), 5) for x in us], [round(float(x), 5) for x in vs]
    nu, nv = len(us) - 1, len(vs) - 1
    K = np.zeros((nu, nv), dtype=bool)
    for i in range(nu):
        for j in range(nv):
            K[i, j] = bool(keep((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2))
    if frac is not None:                                   # sin celdas que solo se toquen por una esquina
        for _ in range(4):
            ch = False
            for i in range(nu - 1):
                for j in range(nv - 1):
                    a, b, c, d = K[i, j], K[i + 1, j], K[i, j + 1], K[i + 1, j + 1]
                    if a and d and not b and not c:
                        K[i + 1, j] = ch = True
                    elif b and c and not a and not d:
                        K[i, j] = ch = True
            if not ch:
                break

    if frac is not None and K.any():                         # solo la pieza sostenida: se quitan pedazos que quedarían flotando
        lab = np.zeros((nu, nv), dtype=int)
        n_l, best, size = 0, 0, 0
        for i in range(nu):
            for j in range(nv):
                if not K[i, j] or lab[i, j]:
                    continue
                n_l += 1
                st, area = [(i, j)], 0.0
                lab[i, j] = n_l
                while st:
                    a, b = st.pop()
                    area += (us[a + 1] - us[a]) * (vs[b + 1] - vs[b])
                    for (c, d) in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= c < nu and 0 <= d < nv and K[c, d] and not lab[c, d]:
                            lab[c, d] = n_l
                            st.append((c, d))
                if area > size:
                    best, size = n_l, area
        K &= lab == best

    def k_at(i, j):
        return int(0 <= i < nu and 0 <= j < nv and bool(K[i, j]))

    def sk_at(i, j):
        return bool(skin is not None and 0 <= i < nu and 0 <= j < nv and not K[i, j] and skin((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2))
    cols, fr = {}, {}

    def on_border(i, j):
        c = [k_at(i - 1, j - 1), k_at(i, j - 1), k_at(i - 1, j), k_at(i, j)]
        return any(c) and not all(c)

    soft_uv = {}
    if frac is not None:                                     # el borde sigue la curva de la rotura, no los escalones de la rejilla
        bd = {(i, j) for i in range(nu + 1) for j in range(nv + 1) if on_border(i, j)}
        free = {(i, j) for (i, j) in bd if 0 < i < nu and 0 < j < nv and frac(us[i], vs[j])}
        P = {q: (us[q[0]], vs[q[1]]) for q in bd}

        def nb(i, j):
            for (a, b, c0, c1) in ((i + 1, j, (i, j), (i, j - 1)), (i - 1, j, (i - 1, j), (i - 1, j - 1)),
                                   (i, j + 1, (i, j), (i - 1, j)), (i, j - 1, (i, j - 1), (i - 1, j - 1))):
                if (a, b) in bd and k_at(*c0) != k_at(*c1):
                    yield (a, b)
        adj = {q: list(nb(*q)) for q in free}
        for _ in range(2):
            N2 = dict(P)
            for q, ns in adj.items():
                if len(ns) == 2:
                    N2[q] = tuple(0.40 * P[q][c] + 0.30 * (P[ns[0]][c] + P[ns[1]][c]) for c in (0, 1))
            P = N2
        soft_uv = {q: P[q] for q in free}

    def col(i, j):
        if (i, j) in cols:
            return cols[(i, j)]
        u, v = us[i], vs[j]
        broken = frac is not None and 0 < i < nu and 0 < j < nv and on_border(i, j) and frac(u, v)
        if broken:
            u, v = soft_uv.get((i, j), (u, v))
        if broken and jitter:
            u += r.uniform(-jitter, jitter)
            v += r.uniform(-jitter, jitter)
        pts = [(u, 0.0, v)]
        if skin is not None and any(sk_at(a, b) for a in (i - 1, i) for b in (j - 1, j)):
            d = 0.010 if broken else 0.0
            pts += [(u + r.uniform(-d, d), 0.012, v + r.uniform(-d, d)), (u, 0.024 + r.uniform(-0.0015, 0.0015), v)]
        elif broken:
            gx = (k_at(i, j) + k_at(i, j - 1)) - (k_at(i - 1, j) + k_at(i - 1, j - 1))
            gy = (k_at(i, j) + k_at(i - 1, j)) - (k_at(i, j - 1) + k_at(i - 1, j - 1))
            n = Vector((-gx, 0, -gy))
            n = n.normalized() if n.length > 0 else Vector((0, 0, 0))
            for f in (0.33, 0.68):
                d = r.uniform(-0.35, 0.75) * min(0.045, jitter if jitter else 0.03)
                pts.append((u + n.x * d, t * (f + r.uniform(-0.1, 0.1)), v + n.z * d))
        pts.append((u, t, v))
        cols[(i, j)] = [w.bm.verts.new(M @ Vector(p)) for p in pts]
        fr[(i, j)] = broken
        return cols[(i, j)]
    rev, faces = set(), []
    for i in range(nu):
        for j in range(nv):
            cu, cv = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            if sk_at(i, j):
                a, b, c, d = col(i, j), col(i + 1, j), col(i + 1, j + 1), col(i, j + 1)
                w.face([a[2], b[2], c[2], d[2]], frac_mat)
                w.face([a[-1], d[-1], c[-1], b[-1]], back(cu, cv))
                for (di, dj, A, B) in ((0, -1, a, b), (1, 0, b, c), (0, 1, c, d), (-1, 0, d, a)):
                    if not k_at(i + di, j + dj) and not sk_at(i + di, j + dj):       # el manchón llega al piso o a la columna
                        w.face([A[2], A[-1], B[-1], B[2]], frac_mat)
                continue
            if not K[i, j]:
                continue
            a, b, c, d = col(i, j), col(i + 1, j), col(i + 1, j + 1), col(i, j + 1)
            w.face([a[0], b[0], c[0], d[0]], front(cu, cv))
            w.face([a[-1], d[-1], c[-1], b[-1]], back(cu, cv))
            for (di, dj, p, q) in ((0, -1, (i, j), (i + 1, j)), (1, 0, (i + 1, j), (i + 1, j + 1)),
                                   (0, 1, (i + 1, j + 1), (i, j + 1)), (-1, 0, (i, j + 1), (i, j))):
                if k_at(i + di, j + dj):
                    continue
                A, B = cols[p], cols[q]
                mt = frac_mat if (fr[p] and fr[q]) else edge
                if sk_at(i + di, j + dj):                    # solo el canto del aplanado
                    for s in range(2):
                        w.face([A[s], A[s + 1], B[s + 1], B[s]], edge if s == 0 else frac_mat)
                    continue
                if len(A) == 4 and len(B) == 4 and skin is not None:
                    w.face([A[0], A[-1], B[-1], B[0]], mt)
                    continue
                if len(A) == 4 and len(B) == 4:
                    for s in range(3):
                        w.face([A[s], A[s + 1], B[s + 1], B[s]], mt)
                else:
                    f = w.face(list(A) + list(reversed(B)), mt)
                    if reveal is not None and len(A) == 2 and len(B) == 2:
                        mu, mv = (us[p[0]] + us[q[0]]) / 2, (vs[p[1]] + vs[q[1]]) / 2
                        if reveal(mu, mv):
                            rev.add(f)
    if arris > 0 and rev:
        edges = [e for e in w.bm.edges if len(e.link_faces) == 2 and sum(1 for f in e.link_faces if f in rev) == 1]
        if edges:
            res = bmesh.ops.bevel(w.bm, geom=edges, offset=arris, offset_type="OFFSET", segments=2, profile=0.5, affect="EDGES",
                                  clamp_overlap=True)
            sl = w._soft_layer()
            for f in res.get("faces", []):
                f[sl] = 1
    return w


def wall(mb, p0, p1, z0, H, t=0.15, ops=(), right="room", left="room", edge="wall_cream", arris=0.008, axis=0.5, cut=None, cut_us=(),
         cut_vs=(), frac_mat="brick", seed=0, jitter=0.05, skin=None):
    """Muro recto de p0 a p1 (x, y), desplante z0, alto H. Caminando de p0 a p1, `right` es el acabado de la cara derecha y `left`
    el de la izquierda (nombre de FIN). axis: fracción del espesor a la derecha del eje. ops: [(u0, u1, v0, v1)].
    cut(u, v) -> True quita material (muro derrumbado): el borde sale quebrado, con la rejilla fina cut_us / cut_vs.
    Devuelve la matriz local (u = X, hacia adentro/izquierda = Y, v = Z) con origen en la cara derecha."""
    a, b = Vector((*p0, z0)), Vector((*p1, z0))
    U = (b - a)
    L = U.length
    U.normalize()
    V = Vector((0, 0, 1))
    W = V.cross(U)
    M = frame(a - W * (t * axis), U, W, V)
    ops = [(max(o[0], 0.0), min(o[1], L), max(o[2], 0.0), min(o[3], H)) for o in ops]
    split = {s for sp in (right, left) for (s, _) in (FIN[sp] if isinstance(sp, str) else sp) if s < H}
    us = sorted({0.0, L} | {round(o[i], 5) for o in ops for i in (0, 1)} | {u for u in cut_us if 0 < u < L})
    vs = sorted({0.0, H} | split | {round(o[i], 5) for o in ops for i in (2, 3)} | {v for v in cut_vs if 0 < v < H})
    us = [u for k, u in enumerate(us) if k == 0 or u - us[k - 1] > 1e-4]
    vs = [v for k, v in enumerate(vs) if k == 0 or v - vs[k - 1] > 1e-4]

    def hole(u, v):
        return any(o[0] < u < o[1] and o[2] < v < o[3] for o in ops)

    def on_op(u, v):
        e = 1e-3
        return any(o[0] - e <= u <= o[1] + e and o[2] - e <= v <= o[3] + e for o in ops)
    keep = (lambda u, v: not hole(u, v)) if cut is None else (lambda u, v: not hole(u, v) and not cut(u, v))
    fr = None if cut is None else (lambda u, v: not on_op(u, v))
    w = grid_solid(us, vs, keep, t, M, lambda u, v: _fin(right, v), lambda u, v: _fin(left, v), edge, frac=fr, frac_mat=frac_mat,
                   jitter=jitter, seed=seed, arris=arris if ops else 0.0, reveal=on_op, skin=(lambda u, v: not hole(u, v)) if skin else None)
    mb.join(w)
    w.bm.free()
    return M


def slab(mb, x0, x1, y0, y1, zt, t, top="concrete", bottom="wall_cream", edge="concrete", holes=(), cut=None, cut_xs=(), cut_ys=(),
         seed=0, jitter=0.06):
    """Losa horizontal con huecos rectangulares holes [(x0, x1, y0, y1)] y borde roto opcional cut(x, y). zt = cota de la cara superior."""
    M = frame(Vector((0, 0, zt)), Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)))
    xs = sorted({x0, x1} | {h[i] for h in holes for i in (0, 1)} | {x for x in cut_xs if x0 < x < x1})
    ys = sorted({y0, y1} | {h[i] for h in holes for i in (2, 3)} | {y for y in cut_ys if y0 < y < y1})

    def hole(x, y):
        return any(h[0] < x < h[1] and h[2] < y < h[3] for h in holes)
    keep = (lambda x, y: not hole(x, y)) if cut is None else (lambda x, y: not hole(x, y) and not cut(x, y))
    tf = top if callable(top) else (lambda x, y: top)
    def broken(x, y):                                         # solo el borde de la rotura; los huecos de obra quedan rectos
        return not any(h[0] - 1e-3 <= x <= h[1] + 1e-3 and h[2] - 1e-3 <= y <= h[3] + 1e-3 for h in holes)
    w = grid_solid(xs, ys, keep, t, M, tf, lambda x, y: bottom, edge, frac=None if cut is None else broken,
                   frac_mat="concrete", jitter=jitter, seed=seed)
    mb.join(w)
    w.bm.free()


def pillar(mb, cx, cy, w, d, z0, stops, r=0.018):
    """Columna de concreto de esquinas boleadas, pintada por alturas: stops = [(z superior, material)]."""
    pts = rr_pts(w, d, r, 3, cx, cy)
    rings, mats, z = [[(x, y, z0) for x, y in pts]], [], z0
    for (zt, mat) in stops:
        if zt > z + 1e-4:
            rings.append([(x, y, zt) for x, y in pts])
            mats.append(mat)
            z = zt
    loft(mb, rings, mats)


# ---------------------------------------------------------------------------------------------------------- herrería y vidrio
def _bar(mb, p0, p1, prof, mat, normal=(0, 1, 0)):
    t = MB()
    t.sweep(prof, [p0, p1], mat, normal=normal)
    mb.join(t)
    t.bm.free()


def _tee(b=0.032, h=0.032, t=0.0034):
    """Perfil T (patín al exterior): x = ancho, y = fondo. Cantos con un chaflán de 0,6 mm."""
    c = 0.0006
    return [(-b / 2 + c, 0), (b / 2 - c, 0), (b / 2, c), (b / 2, t), (t / 2, t), (t / 2, h - c), (t / 2 - c, h), (-t / 2 + c, h),
            (-t / 2, h - c), (-t / 2, t), (-b / 2, t), (-b / 2, c)]


def _ell(b=0.032, h=0.034, t=0.0034):
    """Ángulo del marco: x hacia dentro del vano, y = fondo; patín visible al exterior."""
    c = 0.0006
    return [(0, 0), (b - c, 0), (b, c), (b, t), (t, t), (t, h - c), (t - c, h), (0, h)]


def shards(mb, x0, x1, z0, z1, y, t, rr, keep=0.62):
    """Vidrio estrellado: sectores radiales desde el golpe; los que quedan están agarrados del mastique."""
    cx, cz = x0 + (x1 - x0) * rr.uniform(0.28, 0.72), z0 + (z1 - z0) * rr.uniform(0.28, 0.72)
    n = int(rr.integers(7, 12))
    ang = list((np.sort(rr.random(n)) + rr.random()) % 1.0 * 2 * PI)
    ang += [math.atan2(z - cz, x - cx) % (2 * PI) for x in (x0, x1) for z in (z0, z1)]
    ang = sorted(ang)
    ang = [a for k, a in enumerate(ang) if k == 0 or a - ang[k - 1] > 0.05]

    def edge(a):
        dx, dz = math.cos(a), math.sin(a)
        s = min((x1 - cx) / dx if dx > 1e-9 else INF, (x0 - cx) / dx if dx < -1e-9 else INF,
                (z1 - cz) / dz if dz > 1e-9 else INF, (z0 - cz) / dz if dz < -1e-9 else INF)
        return s
    m = len(ang)
    f = [rr.uniform(0.30, 0.95) if rr.random() < 0.75 else rr.uniform(0.08, 0.3) for _ in range(m)]
    tb = MB()
    for k in range(m):
        if rr.random() > keep:
            continue
        a0, a1 = ang[k], ang[(k + 1) % m]
        s0, s1 = edge(a0), edge(a1)
        g0, g1 = f[k], min(f[(k + 1) % m] * rr.uniform(0.9, 1.1), 0.96)
        P = [(cx + math.cos(a) * s, cz + math.sin(a) * s) for (a, s) in ((a0, s0 * g0), (a0, s0), (a1, s1), (a1, s1 * g1))]
        mx, mz = sum(p[0] for p in P) / 4, sum(p[1] for p in P) / 4
        P = [(mx + (px - mx) * 0.992, mz + (pz - mz) * 0.992) for px, pz in P]
        area = abs(sum(P[i][0] * P[(i + 1) % 4][1] - P[(i + 1) % 4][0] * P[i][1] for i in range(4))) / 2
        if area < 2e-4:
            continue
        A = tb._verts([(px, y, pz) for px, pz in P])
        B = tb._verts([(px, y + t, pz) for px, pz in P])
        tb.face(A, "glass")
        tb.face(list(reversed(B)), "glass")
        for i in range(4):
            j = (i + 1) % 4
            tb.face([A[j], A[i], B[i], B[j]], "glass")
    mb.join(tb)
    tb.bm.free()


def _pane(mb, x0, x1, z0, z1, y, state, rr):
    """Un cuadro de vidrio con su mastique (cordón triangular por dentro del ángulo). state: whole | broken | none | sheet."""
    e = 0.0022
    X0, X1, Z0, Z1 = x0 + e, x1 - e, z0 + e, z1 - e
    if state == "whole":
        t = MB()
        t.box((X0, y, Z0), (X1, y + 0.003, Z1), "glass")
        mb.join(t)
        t.bm.free()
    elif state == "broken":
        shards(mb, X0, X1, Z0, Z1, y, 0.003, rr, keep=rr.uniform(0.35, 0.8))
    elif state == "sheet":                                   # cuadro tapado con cartón o lámina
        bx(mb, (X0, y, Z0), (X1, y + 0.004, Z1), "cardboard" if rr.random() < 0.6 else "plywood", r=0.001, seg=1)
    if state != "none" or rr.random() < 0.5:
        t = MB()
        t.sweep([(0.0, 0.0), (0.009, 0.0), (0.0, 0.010)], [(X0, y + 0.0036, Z0), (X1, y + 0.0036, Z0), (X1, y + 0.0036, Z1), (X0, y + 0.0036, Z1)],
                "mortar", closed_path=True, normal=(0, 1, 0))
        mb.join(t)
        t.bm.free()


def _state(rr, broken, sheet):
    a = rr.random()
    if a < sheet:
        return "sheet"
    a = rr.random()
    return "none" if a < broken * 0.42 else ("broken" if a < broken else "whole")


def steel_window(w, h, cols, rows, seed=0, broken=0.6, sheet=0.05, vent=True, grille=True, sill=True, depth=0.15, mat="metal_rust",
                 y0=0.045, vent_open=None):
    """Ventanal de herrería: marco de ángulo y retícula de T de 1 1/4", vidrios de 3 mm con mastique (enteros, estrellados,
    faltantes o tapados), ventila abatible con bisagras y jaladera, protección de varilla por dentro y repisón de concreto.
    Local: vano 0..w x 0..h, exterior en y = 0."""
    rr = rng(seed)
    mb = MB()
    t = MB()
    g = 0.004                                                # holgura del marco contra el aplanado (la tapa el mastique)
    t.sweep(_ell(), [(g, y0, g), (w - g, y0, g), (w - g, y0, h - g), (g, y0, h - g)], mat, closed_path=True, normal=(0, 1, 0))
    mb.join(t)
    t.bm.free()
    t = MB()                                                 # sellado perimetral
    t.sweep([(-0.001, 0.0), (0.012, 0.0), (0.004, -0.012), (-0.001, -0.014)], [(0, y0, 0), (w, y0, 0), (w, y0, h), (0, y0, h)], "mortar",
            closed_path=True, normal=(0, 1, 0))
    mb.join(t)
    t.bm.free()
    a, b = g + 0.0034, 0.0017                                # caras interiores de marco y T
    xs = [g + 0.016 + (w - 2 * g - 0.032) * i / cols for i in range(cols + 1)]
    zs = [g + 0.016 + (h - 2 * g - 0.032) * j / rows for j in range(rows + 1)]
    vc = None
    if vent and cols >= 3 and rows >= 2:
        c0 = int(rr.integers(1, max(2, cols - 2))) if cols > 3 else 1
        vc = (c0, min(c0 + 2, cols), rows - 2 if rows > 2 else 0, rows - 1 if rows > 2 else 1)
        vc = (vc[0], vc[1], max(rows - 3, 0), max(rows - 3, 0) + 2 if rows >= 3 else rows)

    def in_vent(i, j):
        return vc is not None and vc[0] <= i < vc[1] and vc[2] <= j < vc[3]
    for i in range(1, cols):                                 # montantes corridos, salvo dentro de la ventila
        segs = [(a, h - a)]
        if vc is not None and vc[0] < i < vc[1]:
            segs = [(a, zs[vc[2]] - b), (zs[vc[3]] + b, h - a)]
        for (s0, s1) in segs:
            if s1 - s0 > 0.03:
                _bar(mb, (xs[i], y0 + 0.0006, s0), (xs[i], y0 + 0.0006, s1), _tee(), mat)
    for j in range(1, rows):                                 # peinazos entre montantes, 0,6 mm detrás de su patín
        for i in range(cols):
            if vc is not None and vc[0] <= i < vc[1] and vc[2] < j < vc[3]:
                continue
            u0 = a if i == 0 else xs[i] + b
            u1 = w - a if i == cols - 1 else xs[i + 1] - b
            _bar(mb, (u0, y0 + 0.0012, zs[j]), (u1, y0 + 0.0012, zs[j]), _tee(h=0.030), mat)
    yg = y0 + 0.0052

    def cell(i, j):
        return (a if i == 0 else xs[i] + b, w - a if i == cols - 1 else xs[i + 1] - b,
                a if j == 0 else zs[j] + b, h - a if j == rows - 1 else zs[j + 1] - b)
    for i in range(cols):
        for j in range(rows):
            if not in_vent(i, j):
                _pane(mb, *cell(i, j), yg, _state(rr, broken, sheet), rr)
    if vc is not None:                                       # hoja abatible: bisagra arriba, abre hacia afuera
        x0, x1 = cell(vc[0], vc[2])[0] + 0.003, cell(vc[1] - 1, vc[2])[1] - 0.003
        z0, z1 = cell(vc[0], vc[2])[2] + 0.003, cell(vc[0], vc[3] - 1)[3] - 0.003
        W, H = x1 - x0, z1 - z0
        s = MB()
        f = MB()
        f.sweep(_ell(0.026, 0.026, 0.0032), [(0, 0, 0), (W, 0, 0), (W, 0, H), (0, 0, H)], mat, closed_path=True, normal=(0, 1, 0))
        s.join(f)
        f.bm.free()
        nc, nr = vc[1] - vc[0], vc[3] - vc[2]
        for i in range(1, nc):
            _bar(s, (W * i / nc, 0.0006, 0.0034), (W * i / nc, 0.0006, H - 0.0034), _tee(0.026, 0.024, 0.003), mat)
        for j in range(1, nr):
            for i in range(nc):
                _bar(s, (0.0034 if i == 0 else W * i / nc + 0.0016, 0.0012, H * j / nr),
                     (W - 0.0034 if i == nc - 1 else W * (i + 1) / nc - 0.0016, 0.0012, H * j / nr), _tee(0.026, 0.022, 0.003), mat)
        for i in range(nc):
            for j in range(nr):
                _pane(s, 0.0034 if i == 0 else W * i / nc + 0.0016, W - 0.0034 if i == nc - 1 else W * (i + 1) / nc - 0.0016,
                      0.0034 if j == 0 else H * j / nr + 0.0016, H - 0.0034 if j == nr - 1 else H * (j + 1) / nr - 0.0016, 0.0048,
                      _state(rr, broken, 0.0), rr)
        hd = MB()                                            # jaladera de solera doblada con su pasador
        hd.tube([(W / 2, 0.026, 0.03), (W / 2, 0.055, 0.03), (W / 2, 0.066, 0.036), (W / 2, 0.070, 0.05), (W / 2, 0.070, 0.12)], 0.005, seg=14, mat=mat)
        s.join(hd)
        hd.bm.free()
        ang = vent_open if vent_open is not None else (rr.uniform(8, 34) if rr.random() < 0.55 else 0.0)
        s.transform(_T(x0, y0 + 0.004, z1) @ _Rx(-ang) @ _T(0, 0, -H))
        mb.join(s)
        s.bm.free()
        for hx in (x0 + 0.09, x1 - 0.09):                    # bisagras tubulares
            t = MB()
            for k in range(3):
                t.cyl((hx - 0.03 + k * 0.0202, y0 - 0.004, z1 + 0.0015), (hx - 0.0105 + k * 0.0202, y0 - 0.004, z1 + 0.0015), 0.0055, seg=16, mat=mat)
            mb.join(t)
            t.bm.free()
    if grille:
        yb = max(y0 + 0.060, depth - 0.030)
        n = max(3, int(round(w / 0.125)))
        t = MB()
        for zf in (0.16, 0.5, 0.84) if h > 1.0 else (0.25, 0.75):
            t.box((0.0, yb + 0.0066, h * zf - 0.0127), (w, yb + 0.0114, h * zf + 0.0127), mat, bevel=0.0008, seg=1)
        for i in range(1, n):
            x = w * i / n
            dx = rr.normal(0, 0.0025)
            if rr.random() < 0.05:                            # barra vencida a la fuerza
                k = rr.uniform(0.03, 0.06) * (1 if rr.random() < 0.5 else -1)
                pts = [(x + k * math.sin(PI * s / 10) ** 2, yb, h * s / 10) for s in range(11)]
            else:
                pts = [(x + dx, yb, 0.0), (x - dx, yb, h)]
            t.tube(pts, 0.0064, seg=14, mat=mat, caps=False)
        mb.join(t)
        t.bm.free()
    if sill:                                                 # repisón colado con pendiente, nariz boleada y goterón
        p = [(0.10, -0.004), (y0 - 0.002, 0.0), (y0 - 0.002, 0.016), (-0.052, 0.006), (-0.058, 0.002), (-0.060, -0.004), (-0.060, -0.040),
             (-0.057, -0.044), (-0.044, -0.044), (-0.042, -0.037), (-0.034, -0.037), (-0.032, -0.044), (0.0, -0.044), (0.10, -0.044)]
        rings = [[(x, py, pz) for (py, pz) in p] for x in (-0.05, w + 0.05)]
        loft(mb, rings, "concrete")
    return mb


# ---------------------------------------------------------------------------------------------------------- puertas de salón
def _handle(mb, x, z, y_face, sgn, side, mat="aluminium"):
    """Manija de palanca con roseta y cerradura de llave; y_face: cara de la hoja, sgn: hacia afuera de esa cara."""
    disc(mb, (x, y_face, z), (0, sgn, 0), 0.026, 0.007, mat, seg=32)
    disc(mb, (x, y_face, z - 0.075), (0, sgn, 0), 0.018, 0.005, mat, seg=28)
    disc(mb, (x, y_face + sgn * 0.005, z - 0.075), (0, sgn, 0), 0.0085, 0.006, "brass", seg=20)
    t = MB()
    P = [(x, y_face + sgn * 0.006, z), (x, y_face + sgn * 0.034, z), (x + side * 0.004, y_face + sgn * 0.044, z),
         (x + side * 0.014, y_face + sgn * 0.049, z), (x + side * 0.11, y_face + sgn * 0.049, z - 0.002), (x + side * 0.122, y_face + sgn * 0.045, z - 0.003)]
    t.tube(P, 0.0085, seg=18, mat=mat)
    mb.join(t)
    t.bm.free()


def school_door(w=0.95, h=2.10, transom=0.0, depth=0.15, seed=0, angle=0.0, paint="locker_green", vision=True, state="ok", inward=True):
    """Puerta de salón de lámina: marco de perfil con tope, hoja de tambor de 40 mm con charola troquelada, mirilla con junquillo,
    3 bisagras tubulares, manija y placa de patada; montante de vidrio arriba si transom > 0.
    Local: vano 0..w x 0..(h + transom), exterior en y = 0; bisagras en u = 0; angle > 0 abre hacia adentro (+Y) o afuera.
    state: ok | dented (golpeada a patadas) | none (sin hoja: quedan las bisagras)."""
    rr = rng(seed)
    mb = MB()
    H = h + transom
    fw, fd = 0.045, min(0.10, depth - 0.01)
    yf = (depth - fd) / 2
    # marco: perfil con doble rebajo (tope de 12 mm), jambas y cabezal a inglete
    p = [(0.001, 0.002), (0.003, 0.0), (fw - 0.012, 0.0), (fw - 0.010, 0.002), (fw - 0.010, 0.046), (fw - 0.002, 0.046), (fw, 0.048),
         (fw, fd - 0.002), (fw - 0.002, fd), (0.003, fd), (0.001, fd - 0.002)]
    t = MB()
    t.sweep(p, [(w, yf, 0.0), (w, yf, H), (0, yf, H), (0, yf, 0.0)], paint, normal=(0, 1, 0))
    mb.join(t)
    t.bm.free()
    t = MB()                                                 # recibido de mezcla contra el muro
    t.sweep([(0.0, 0.006), (0.008, 0.006), (0.008, fd - 0.006), (0.0, fd - 0.006)], [(w, yf, 0.0), (w, yf, H), (0, yf, H), (0, yf, 0.0)], "mortar", normal=(0, 1, 0))
    mb.join(t)
    t.bm.free()
    lw0, lw1, lh = fw - 0.007, w - fw + 0.007, h - (0.0 if transom else fw) - 0.004
    if transom:                                              # travesaño y vidrio del montante
        bx(mb, (fw - 0.001, yf + 0.004, h - 0.022), (w - fw + 0.001, yf + fd - 0.004, h + 0.022), paint, r=0.003)
        lh = h - 0.022 - 0.004
        n = 2
        for k in range(n):
            x0 = fw + (w - 2 * fw) * k / n + (0.008 if k else 0.0)
            x1 = fw + (w - 2 * fw) * (k + 1) / n - (0.0 if k == n - 1 else 0.008)
            _pane(mb, x0, x1, h + 0.022, H - fw, yf + 0.052, _state(rr, 0.55, 0.08), rr)
        bx(mb, (w / 2 - 0.008, yf + 0.036, h + 0.020), (w / 2 + 0.008, yf + 0.066, H - fw + 0.002), paint, r=0.002)
    # hoja (se arma cerrada y se gira en las bisagras)
    lf = MB()
    yl, tl = yf + 0.003, 0.040
    if not inward:
        yl = yf + 0.003
    X0, X1, Z0, Z1 = lw0 + 0.003, lw1 - 0.003, 0.010, lh
    W, HH = X1 - X0, Z1 - Z0
    if state != "none":
        vx0, vx1, vz0, vz1 = X0 + W * 0.56, X0 + W * 0.84, Z0 + HH * 0.60, Z0 + HH * 0.88
        nx, nz = 26, 52
        gx = sorted(set(np.round(np.linspace(X0, X1, nx + 1), 5)) | ({round(vx0, 5), round(vx1, 5)} if vision else set()))
        gz = sorted(set(np.round(np.linspace(Z0, Z1, nz + 1), 5)) | ({round(vz0, 5), round(vz1, 5)} if vision else set()))
        gx = [x for k, x in enumerate(gx) if k == 0 or x - gx[k - 1] > 0.004 or x in (round(vx0, 5), round(vx1, 5), round(X1, 5))]
        gz = [z for k, z in enumerate(gz) if k == 0 or z - gz[k - 1] > 0.004 or z in (round(vz0, 5), round(vz1, 5), round(Z1, 5))]
        dents = [(X0 + W * rr.uniform(0.2, 0.8), Z0 + HH * (rr.uniform(0.12, 0.35) if state == "dented" else rr.uniform(0.1, 0.9)),
                  rr.uniform(0.07, 0.17), rr.uniform(0.010, 0.022) if state == "dented" else rr.uniform(0.001, 0.004))
                 for _ in range(7 if state == "dented" else 4)]
        pan = [(X0 + 0.11, X1 - 0.11, Z0 + 0.16, Z0 + HH * 0.50)]

        def stamp(x, z):
            d = 0.0
            for (a0, a1, b0, b1) in pan:                      # charola troquelada: hundida 6 mm con pared inclinada de 18 mm
                e = min(x - a0, a1 - x, z - b0, b1 - z)
                s = min(max(e / 0.018, 0.0), 1.0)
                d += 0.006 * s * s * (3 - 2 * s)
            return d

        def dent(x, z):
            return sum(k * math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (2 * (s * 0.55) ** 2)) for (cx, cz, s, k) in dents)
        edge_f = lambda x, z: min(1.0, min(x - X0, X1 - x, z - Z0, Z1 - z) / 0.05)
        t = MB()
        fv, bv = {}, {}
        sg = 1.0
        for i, x in enumerate(gx):
            for j, z in enumerate(gz):
                k = max(edge_f(x, z), 0.0)
                d = dent(x, z) * k
                fv[i, j] = t.bm.verts.new((x, yl + stamp(x, z) + d * sg, z))
                bv[i, j] = t.bm.verts.new((x, yl + tl - stamp(x, z) + d * 0.35, z))
        inv = (lambda i, j: vision and vx0 < (gx[i] + gx[i + 1]) / 2 < vx1 and vz0 < (gz[j] + gz[j + 1]) / 2 < vz1)
        ni, nj = len(gx) - 1, len(gz) - 1
        okc = lambda i, j: 0 <= i < ni and 0 <= j < nj and not inv(i, j)
        with t.soft():
            for i in range(ni):
                for j in range(nj):
                    if inv(i, j):
                        continue
                    t.face([fv[i, j], fv[i + 1, j], fv[i + 1, j + 1], fv[i, j + 1]], paint)
                    t.face([bv[i, j], bv[i, j + 1], bv[i + 1, j + 1], bv[i + 1, j]], paint)
        for i in range(ni):
            for j in range(nj):
                if inv(i, j):
                    continue
                for (di, dj, p_, q_) in ((0, -1, (i, j), (i + 1, j)), (1, 0, (i + 1, j), (i + 1, j + 1)), (0, 1, (i + 1, j + 1), (i, j + 1)), (-1, 0, (i, j + 1), (i, j))):
                    if not okc(i + di, j + dj):
                        t.face([fv[p_], bv[p_], bv[q_], fv[q_]], paint)
        lf.join(t)
        t.bm.free()
        if vision:                                           # junquillo por las dos caras y vidrio
            for (yy, s) in ((yl, -1), (yl + tl, 1)):
                t = MB()
                pr = [(-0.013, 0.0), (0.007, 0.0), (0.007, s * 0.003), (0.004, s * 0.007), (-0.010, s * 0.007), (-0.013, s * 0.004)]
                t.sweep(pr, [(vx0, yy, vz0), (vx1, yy, vz0), (vx1, yy, vz1), (vx0, yy, vz1)], paint, closed_path=True, normal=(0, 1, 0))
                lf.join(t)
                t.bm.free()
            st = _state(rr, 0.7, 0.12)
            if st == "whole":
                bx(lf, (vx0 + 0.001, yl + 0.017, vz0 + 0.001), (vx1 - 0.001, yl + 0.023, vz1 - 0.001), "glass", r=0.0006, seg=1)
            elif st == "broken":
                shards(lf, vx0 + 0.001, vx1 - 0.001, vz0 + 0.001, vz1 - 0.001, yl + 0.017, 0.005, rr, keep=0.55)
            elif st == "sheet":
                bx(lf, (vx0 + 0.001, yl + 0.016, vz0 + 0.001), (vx1 - 0.001, yl + 0.024, vz1 - 0.001), "plywood", r=0.001, seg=1)
        for (yy, s) in ((yl, -1), (yl + tl, 1)):
            _handle(lf, X1 - 0.065, 1.02, yy, s, -1)
            bx(lf, (X0 + 0.03, min(yy, yy + s * 0.0015), Z0 + 0.012), (X1 - 0.03, max(yy, yy + s * 0.0015), Z0 + 0.135), "steel", r=0.0005, seg=1)
            for kx in (X0 + 0.05, X0 + W / 2, X1 - 0.05):
                for kz in (Z0 + 0.03, Z0 + 0.118):
                    disc(lf, (kx, yy + s * 0.0014, kz), (0, s, 0), 0.0045, 0.0016, "steel", seg=14, ch=0.0008)
        bx(lf, (X1 - 0.0005, yl + 0.009, 0.93), (X1 + 0.0015, yl + 0.031, 1.11), "steel", r=0.0005, seg=1)
        bx(lf, (X1 + 0.001, yl + 0.013, 1.005), (X1 + 0.009, yl + 0.027, 1.035), "brass", r=0.002)
    ax, ay = lw0 + 0.001, yl - 0.006                         # eje de las bisagras, del lado al que abre
    s_ang = 1.0
    if inward:
        ay = yl + tl + 0.006
        s_ang = 1.0
    else:
        s_ang = -1.0
    if state != "none":
        lf.transform(_T(ax, ay, 0) @ _Rz(s_ang * angle) @ _T(-ax, -ay, 0))
        mb.join(lf)
    lf.bm.free()
    for z in (0.22, lh * 0.52, lh - 0.22):                   # bisagras de 4": 5 nudillos, perno con botón y libro al marco
        t = MB()
        for k in range(5):
            t.cyl((ax, ay, z - 0.05 + k * 0.0202), (ax, ay, z - 0.0305 + k * 0.0202), 0.0075, seg=20, mat="steel")
        t.cyl((ax, ay, z - 0.056), (ax, ay, z + 0.056), 0.0048, seg=16, mat="steel")
        mb.join(t)
        t.bm.free()
        bx(mb, (lw0 - 0.024, ay - 0.0012, z - 0.05), (ax, ay + 0.0012, z + 0.05), "steel", r=0.0005, seg=1)
    bx(mb, (0.002, yf - 0.004, -0.002), (w - 0.002, yf + fd + 0.004, 0.008), "steel", r=0.003)      # umbral
    return mb


# ---------------------------------------------------------------------------------------------------------- barandal
def pipe_rail(p0, p1, heights=(1.05, 0.72, 0.39), post_step=1.62, seed=0, mat="metal_rust", paint=None, r=0.0241, r2=0.0167, ends=(True, True),
              gap=None, curb=0.0):
    """Barandal de tubo entre dos puntos (x, y, z del piso): pasamanos de 1 1/2", largueros de 1" y postes con placa y 4 taquetes.
    ends: extremos con brida atornillada a la columna; gap = (s0, s1) tramo arrancado (tubos doblados hacia afuera)."""
    rr = rng(seed)
    mat = paint or mat
    mb = MB()
    a, b = Vector(p0), Vector(p1)
    d = b - a
    L = d.length
    u = d.normalized()
    side = Vector((0, 0, 1)).cross(u).normalized()
    t = MB()
    for k, h in enumerate(heights):
        rad = r if k == 0 else r2
        z = Vector((0, 0, h + curb))
        if gap and k > 0:
            for (s0, s1, e) in ((0.0, gap[0] * L, 1), (gap[1] * L, L, 0)):
                P = [a + u * (s0 + (s1 - s0) * i / 6) + z for i in range(7)]
                for i, q in enumerate(P):
                    f = (i / 6 if e else 1 - i / 6) ** 4
                    q += -side * 0.28 * f * rr.uniform(0.7, 1.2) - Vector((0, 0, 0.16 * f))
                t.tube(P, rad, seg=24, mat=mat)
        else:
            sag = rr.uniform(0.0, 0.006)
            P = [a + u * (L * i / 6) + z - Vector((0, 0, sag * math.sin(PI * i / 6))) for i in range(7)]
            t.tube(P, rad, seg=24, mat=mat)
    n = max(1, int(round(L / post_step)))
    for i in range(1, n):
        p = a + u * (L * i / n)
        t.tube([p + Vector((0, 0, curb + 0.006)), p + Vector((0, 0, curb + heights[0] - r * 0.6))], r * 0.94, seg=24, mat=mat)
    mb.join(t)
    t.bm.free()
    for i in range(1, n):
        p = a + u * (L * i / n)
        M = frame(p + Vector((0, 0, curb)), u, side, Vector((0, 0, 1)))
        bx(mb, (-0.06, -0.05, 0.0), (0.06, 0.05, 0.008), mat, r=0.0015, seg=1, m=M)
        for sx in (-1, 1):
            for sy in (-1, 1):
                hexbolt(mb, M @ Vector((sx * 0.045, sy * 0.036, 0.008)), (0, 0, 1), 0.008, mat)
        w = MB()                                             # cordón de soldadura
        w.tube([M @ Vector((0.0245 * math.cos(q * PI / 10), 0.0245 * math.sin(q * PI / 10), 0.0095)) for q in range(21)], 0.0032, seg=8, mat=mat, caps=False)
        mb.join(w)
        w.bm.free()
    for (e, p, s) in ((ends[0], a, 1), (ends[1], b, -1)):
        if e:
            for k, h in enumerate(heights):
                disc(mb, p + Vector((0, 0, h + curb)), u * s, 0.045 if k == 0 else 0.034, 0.006, mat, seg=28)
    return mb


def solid_stair(width, n1, n2, rise, run, landing, base=0.0, soffit=0.16, mat="concrete"):
    """Escalera colada de un tramo recto con descanso: n1 peraltes, descanso, n2 peraltes; sube hacia +Y desde y = 0, ancho en X 0..width.
    Perfil lateral corrido con narices boleadas (r 12 mm) y rampa inferior; termina a tope con el canto de la losa.
    Devuelve (MB, largo, cotas) con cotas = [(y, z)] de la línea de narices."""
    pts, nose = [], []
    y, z = 0.0, base
    pts.append((0.0, base))
    N = n1 + n2
    for k in range(N):
        z += rise
        rr = 0.012
        pts += [(y, z - rr), (y - rr * 0.05 + rr * 0.3, z - rr * 0.3), (y + rr, z)]
        nose.append((y, z))
        step = landing if k == n1 - 1 else run
        if k == N - 1:
            break
        y += step
        pts.append((y, z))
    Lt = y + 0.02
    pts.append((Lt, z))
    top = z
    pts.append((Lt, top - 0.20))
    yl0, yl1 = (n1 - 1) * run, (n1 - 1) * run + landing      # panza: tramo 2, descanso, tramo 1
    zl = base + n1 * rise
    pts.append((yl1 + 0.05, zl - soffit))
    pts.append((yl0 + 0.12, zl - soffit))
    pts.append((0.30, base))
    mb = MB()
    clean = [pts[0]]
    for q in pts[1:]:
        if abs(q[0] - clean[-1][0]) + abs(q[1] - clean[-1][1]) > 1e-5:
            clean.append(q)
    A = [(0.0, py, pz) for py, pz in clean]
    B = [(width, py, pz) for py, pz in clean]
    loft(mb, [A, B], mat)
    return mb, Lt, nose


# ---------------------------------------------------------------------------------------------------------- tabique y lámina
def brick_edge(mb, M, L, H, t, gone, bare, seed=0, tone="brick"):
    """Hiladas de tabique rojo (24 x 12 x 6 cm, junta de 10 mm, a soga cuatrapeada) a la vista en el canto de un muro roto.
    gone(u, v) -> True donde ya no hay muro; bare(u, v) -> True donde además se cayó el aplanado. La grieta parte casi todos los tabiques
    del borde por donde pasa; unos cuantos se zafaron enteros y otros siguen saliendo de su hilada."""
    from .escuela_ruina import brick
    rr = rng(seed)
    hx, hz = 0.25, 0.07
    n = 0
    for j in range(int(H / hz)):
        v = (j + 0.5) * hz
        off = 0.125 if j % 2 else 0.0
        for i in range(-1, int(L / hx) + 1):
            u0, u1 = max(i * hx + off + 0.005, 0.004), min((i + 1) * hx + off - 0.005, L - 0.004)
            if u1 - u0 < 0.004:
                continue
            S = np.linspace(u0 - 0.012, u1 + 0.012, 13)
            g = [bool(gone(u, v)) for u in S]
            if all(g) or not any(bare(u, q) for u in S for q in (v - 0.034, v, v + 0.034)):
                continue
            if u1 - u0 < 0.05:                                # retacado de mezcla contra la columna
                if not any(g):
                    bx(mb, (u0 - 0.006, t / 2 - 0.055, v - 0.032), (u1 + 0.006, t / 2 + 0.055, v + 0.0405), "mortar", r=0.002, seg=1, m=M)
                continue
            if v > hz and gone((u0 + u1) / 2, v - hz):        # sin apoyo abajo: se cayó
                continue
            cut = [False, False]
            q = rr.random()
            if g[0] != g[-1]:
                k = next(m for m in range(1, 13) if g[m] != g[m - 1])
                x = float(S[k]) + rr.normal(0, 0.012)
                if q < 0.72:                                  # partido por la grieta
                    if g[0]:
                        u0, cut[0] = max(u0, x), True
                    else:
                        u1, cut[1] = min(u1, x), True
                elif q < 0.86:
                    continue
            elif g[0] and q < 0.8:
                continue
            if u1 - u0 < 0.05:
                continue
            uc = (u0 + u1) / 2
            loose = gone(uc, v + hz) or cut[0] or cut[1]
            free = gone(uc, v + hz)
            m = M @ _T(uc, t / 2 + rr.normal(0, 0.010 if free else 0.002), v - 0.03) @ _Rz(rr.normal(0, 4.5 if free else 0.8))
            brick(mb, m, L=u1 - u0, cut=cut, seed=seed * 131 + j * 61 + i, mat=tone)
            w = 0.12
            if not free:                                      # tendel de mezcla sobre la hilada
                e = 0.012 if loose else -0.004
                bx(mb, (-(u1 - u0) / 2 + e, -w / 2 + 0.006, 0.0597), ((u1 - u0) / 2 - e, w / 2 - 0.006, 0.0703), "mortar", r=0.003, seg=1, m=m)
            if not cut[1] and u1 < L - 0.02 and not gone(u1 + 0.02, v) and not gone(u1 + 0.14, v):   # junta vertical llena: no se ve al otro lado
                bx(mb, ((u1 - u0) / 2 - 0.003, -w / 2 + 0.007, -0.002), ((u1 - u0) / 2 + 0.013, w / 2 - 0.007, 0.0605), "mortar", r=0.002, seg=1, m=m)
            n += 1
    return n


def brick_face(mb, M, L, H, bare, seed=0, mat="brick"):
    """Cara de las hiladas (24 x 6 cm, junta de 10 mm) bajo un desconchón hecho con wall(skin=True): cada tabique asoma 8-9 mm de la mezcla
    (a 24 mm de la cara), con canto gastado, leve giro propio y alguna esquina rota o cara saltada."""
    r = np.random.default_rng(seed)
    hx, hz = 0.25, 0.07
    t = MB()
    n = 0
    for j in range(int(H / hz)):
        v = (j + 0.5) * hz
        off = 0.125 if j % 2 else 0.0
        for i in range(-1, int(L / hx) + 1):
            u0, u1 = max(i * hx + off + 0.005, 0.003), min((i + 1) * hx + off - 0.005, L - 0.003)
            if u1 - u0 < 0.03 or not any(bare(u, q) for u in np.linspace(u0 - 0.04, u1 + 0.04, 9) for q in (v - 0.06, v, v + 0.06)):
                continue
            w, h = (u1 - u0) / 2, 0.030
            uc, dy = (u0 + u1) / 2, r.normal(0, 0.0012)
            ty, tz, rz = r.normal(0, 0.006), r.normal(0, 0.012), r.normal(0, 0.006)
            chip = int(r.integers(0, 4)) if r.random() < 0.22 else -1       # esquina rota
            spall = r.random() < 0.10                                        # cara saltada: el tabique quedó hundido y áspero
            out = []                                                         # 12 puntos: esquinas partidas en dos y un punto a media soga
            for q, (sx, sz) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                c = r.uniform(0.014, 0.034) if q == chip else r.uniform(0.0025, 0.0055)
                e = [(sx * (w - c), sz * h), (sx * w, sz * (h - min(c, 0.022)))]
                out += e if sx * sz < 0 else e[::-1]
                if q in (0, 2):
                    out.append((-sx * w * r.uniform(0.1, 0.4), sz * (h - abs(r.normal(0, 0.0012)))))
            # orden antihorario visto desde afuera
            out.sort(key=lambda p: math.atan2(p[1] / h, p[0] / w))

            def ring(ins, y):
                R_ = []
                for (x, z) in out:
                    x2, z2 = x * (1 - ins / w), z * (1 - ins / h)
                    yy = y + dy + ty * x2 + tz * z2 + (r.normal(0, 0.0016) if spall and ins > 0.004 else 0.0)
                    R_.append(t.bm.verts.new(M @ Vector((uc + x2 - rz * z2, yy, v + z2 + rz * x2))))
                return R_
            f = 0.0045 if spall else 0.0
            R3 = [ring(0.0, 0.0255), ring(0.0004, 0.0180 + f), ring(0.0022, 0.0155 + f), ring(0.0060, 0.0150 + f), ring(0.0140, 0.0150 + f + (0.0015 if spall else 0))]
            k = len(out)
            for A, B in zip(R3, R3[1:]):
                for q in range(k):
                    t.face([A[q], A[(q + 1) % k], B[(q + 1) % k], B[q]], mat)
            t.face(R3[-1], mat)
            n += 1
    mb.join(t)
    t.bm.free()
    return n


def sheet(mb, M, w, z0, z1, mat="roof_metal", pitch=0.076, amp=0.009, nseg=8, nz=None, bend=0.0, seed=0, z0f=None, screws=None):
    """Hoja de lámina ondulada de pie (una cara, material de dos caras): u = 0..w en X, ondas verticales, cara a -Y.
    z1 y z0f: número o función de u (hastial, borde inferior cortado). bend: abolladuras (m). screws: alturas con tornillo."""
    rr = np.random.default_rng(seed)
    n = max(4, int(round(w / pitch * nseg)))
    top = z1 if callable(z1) else (lambda u: z1)
    bot = z0f if z0f is not None else (lambda u: z0)
    hmax = max(top(0.0), top(w), top(w / 2)) - z0
    nz = nz or max(2, int(hmax / (0.12 if bend else 0.6)))
    B = [(rr.uniform(0, w), rr.uniform(0, 1), rr.uniform(0.10, 0.3), rr.uniform(-1, 1) * bend) for _ in range(5 if bend else 0)]
    t = MB()
    rows = []
    for j in range(nz + 1):
        row = []
        for i in range(n + 1):
            u = w * i / n
            z = bot(u) + (top(u) - bot(u)) * j / nz
            y = amp * math.sin(2 * PI * u / pitch)
            for (bu, bz, bs, bk) in B:
                y += bk * math.exp(-((u - bu) ** 2 + (z - z0 - bz * hmax) ** 2) / (2 * bs * bs))
            row.append(t.bm.verts.new(M @ Vector((u, y, z))))
        rows.append(row)
    with t.soft():
        for j in range(nz):
            for i in range(n):
                t.face([rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]], mat)
    mb.join(t)
    t.bm.free()
    R3 = M.to_3x3()
    for zs in screws or ():
        u = pitch * 0.75
        while u < w:
            if bot(u) + 0.02 < zs < top(u) - 0.02:
                disc(mb, M @ Vector((u, -amp + 0.0005, zs)), R3 @ Vector((0, -1, 0)), 0.007, 0.003, "rubber", seg=12, ch=0.001)
                disc(mb, M @ Vector((u, -amp - 0.0025, zs)), R3 @ Vector((0, -1, 0)), 0.0048, 0.005, "steel", seg=6, ch=0.001)
            u += pitch * 4


def coping(mb, p0, p1, z, w=0.24, h=0.07, over=0.035, mat="concrete", seed=0):
    """Remate colado sobre pretil: cara superior con pendiente a dos aguas, goterón y aristas boleadas."""
    a, b = Vector((*p0, z)), Vector((*p1, z))
    u = (b - a).normalized()
    s = Vector((0, 0, 1)).cross(u)
    e = w / 2
    prof = [(-e, 0.0), (-e + 0.010, 0.0), (-e + 0.012, 0.007), (-e + 0.022, 0.007), (-e + 0.024, 0.0), (e - 0.024, 0.0), (e - 0.022, 0.007),
            (e - 0.012, 0.007), (e - 0.010, 0.0), (e, 0.0), (e + 0.001, h - 0.022), (e - 0.004, h - 0.012), (e - 0.013, h - 0.008), (0.0, h),
            (-e + 0.013, h - 0.008), (-e + 0.004, h - 0.012), (-e - 0.001, h - 0.022)]
    n = max(1, int((b - a).length / 2.4))
    rr = rng(seed)
    L = (b - a).length
    for k in range(n):                                       # tramos con junta de 6 mm
        c0, c1 = a + u * (L * k / n + (0.003 if k else 0)), a + u * (L * (k + 1) / n - (0.003 if k < n - 1 else 0))
        dz = Vector((0, 0, rr.uniform(-0.002, 0.003)))
        loft(mb, [[c + s * px + Vector((0, 0, pz)) + dz for (px, pz) in prof] for c in (c0, c1)], mat)


def stair_parapet(mb, M, y0, nose, run, y_top, z_top, z_base, soffit, h=0.92, t=0.13, spec=(("wall_brick", 0.42), ("wall_cream", 9.0))):
    """Antepecho macizo de escalera (local de M: x = 0..t, y = avance, z): sigue la línea de narices a `h`, con guardapolvo de
    dos tonos paralelo a la pendiente y pasamanos colado de canto boleado. nose: [(y, z)] de las narices."""
    ny0, nz0 = nose[0]
    P = []                                                    # línea de narices simplificada: arranque, quiebres y llegada
    for k, (y, z) in enumerate(nose):
        if k in (0, len(nose) - 1):
            P.append((y, z))
        else:
            d0 = y - nose[k - 1][0]
            d1 = nose[k + 1][0] - y
            if abs(d0 - d1) > 1e-3:
                P.append((y, z))
    P = [(ny0 - 0.12, nz0)] + P + [(y_top, z_top)]
    P = [P[0]] + [q for i, q in enumerate(P[1:], 1) if abs(q[0] - P[i - 1][0]) > 1e-4]

    def low(y, z):                                            # canto inferior: panza de la rampa o piso
        return max(z_base, z - 0.30)
    lv = [lambda y, z: low(y, z)] + [lambda y, z, d=d: max(low(y, z) + 0.02, z + d) for (_, d) in spec[:-1]] + [lambda y, z: z + h]
    tm = MB()
    G = [[[tm.bm.verts.new(M @ Vector((x, y, f(y, z)))) for (y, z) in P] for f in lv] for x in (0.0, t)]
    m = len(P)
    for k in range(len(lv) - 1):
        mt = spec[k][0]
        for i in range(m - 1):
            tm.face([G[0][k][i + 1], G[0][k][i], G[0][k + 1][i], G[0][k + 1][i + 1]], mt)
            tm.face([G[1][k][i], G[1][k][i + 1], G[1][k + 1][i + 1], G[1][k + 1][i]], mt)
        for i in (0, m - 1):
            q = [G[0][k][i], G[1][k][i], G[1][k + 1][i], G[0][k + 1][i]]
            tm.face(q if i == 0 else list(reversed(q)), mt)
    for i in range(m - 1):
        tm.face([G[0][0][i], G[0][0][i + 1], G[1][0][i + 1], G[1][0][i]], "concrete")
        tm.face([G[0][-1][i + 1], G[0][-1][i], G[1][-1][i], G[1][-1][i + 1]], "concrete")
    mb.join(tm)
    tm.bm.free()
    pr = [(px * 1.0, pz) for (px, pz) in rr_pts(t + 0.05, 0.055, 0.018, 4)]
    path = [M @ Vector((t / 2, y, z + h + 0.022)) for (y, z) in P]
    tm = MB()
    nrm = M.to_3x3() @ Vector((1, 0, 0))
    tm.sweep([(b, a) for (a, b) in pr], path, "concrete", normal=nrm)
    mb.join(tm)
    tm.bm.free()


def asienta(mb, R):
    """Postura en la que `mb`, girada aproximadamente con R, queda de verdad quieta sobre el piso: busca la cara de su envolvente
    convexa más cercana a «abajo» que contiene la vertical del centro de masa y la acuesta en z = 0. Devuelve el giro completo."""
    from scipy.spatial import ConvexHull
    A = np.array(R.to_3x3())
    V = np.array([v.co[:] for v in mb.bm.verts]) @ A.T
    w, c = 0.0, np.zeros(3)
    for f in mb.bm.faces:                                     # centro de masa: caras pesadas por área
        a = f.calc_area()
        w, c = w + a, c + a * np.array(f.calc_center_median())
    c = A @ (c / w)
    H = ConvexHull(V)
    best = None
    N, D = H.equations[:, :3], H.equations[:, 3]
    seen = np.zeros(len(N), bool)
    for i in np.argsort(N[:, 2]):
        if seen[i] or N[i, 2] > -0.2:
            continue
        g = (N @ N[i] > 0.9998) & (np.abs(D - D[i]) < 0.002)
        seen |= g
        P = V[np.unique(H.simplices[g])]
        n = Vector(N[i])
        Q = n.rotation_difference(Vector((0, 0, -1))).to_matrix()
        q, cq = P @ np.array(Q).T, np.array(Q @ Vector(c))
        if len(P) < 3:
            continue
        dirs = [np.array((math.cos(a), math.sin(a))) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
        m = min((q[:, :2] @ d).max() - cq[:2] @ d for d in dirs)                       # margen antes de volcarse
        if m > 0.012 and (best is None or -N[i, 2] > best[0] + 0.02):
            best = (-N[i, 2], Q)
    Q = best[1] if best else Matrix.Identity(3)
    M = (Q @ R.to_3x3()).to_4x4()
    z = (V @ np.array(Q).T)[:, 2].min()
    return Matrix.Translation((0, 0, -z + 0.0008)) @ M
