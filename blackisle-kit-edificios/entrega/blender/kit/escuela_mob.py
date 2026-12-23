"""escuela_mob.py — mobiliario escolar y de campamento de la escuela tomada (ESC_1).

Cada función devuelve un MB en metros, apoyado en z = 0, con el frente hacia -Y (el lado desde el que se usa o se mira).
Medidas verificadas (fuentes en ESTADO.md, sección ESC_1):
  - casillero de dos niveles 12 x 12 x 60 in sobre patas de 6 in (305 x 305 x 1676 mm), puerta calibre 16, persianas de 6 in.
  - mesa y silla talla 6 de la EN 1729-1: cubierta a 760 mm, asiento a 460 mm.
  - litera de ángulo de 1 1/2 in, 30 x 75 in (762 x 1905 mm), 381 mm al piso, 787 mm entre camas, malla de eslabón de 2 x 4 in.
  - catre de campaña 77 x 25 x 17 in (1956 x 635 x 432 mm).
"""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils import noise as mnoise

from . import softgoods as sg
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts

PI = math.pi


def fillet(pts, r, n=6):
    """Polilínea con las esquinas dobladas a radio r (tubo doblado en dobladora)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for a, b, c in zip(P[:-2], P[1:-1], P[2:]):
        u, v = (a - b), (c - b)
        lu, lv = u.length, v.length
        u.normalize()
        v.normalize()
        ang = u.angle(v)
        if ang > PI - 0.02:
            out.append(b)
            continue
        d = min(r / math.tan(ang / 2), lu * 0.48, lv * 0.48)
        rr = d * math.tan(ang / 2)
        cen = b + (u + v).normalized() * (rr / math.sin(ang / 2))
        s, e = b + u * d - cen, b + v * d - cen
        th = s.angle(e)
        ax = s.cross(e).normalized()
        for k in range(n + 1):
            out.append(cen + Matrix.Rotation(th * k / n, 3, ax) @ s)
    out.append(P[-1])
    return out


def pipe(mb, pts, r, mat, bend=0.05, seg=20, caps=True):
    t = MB()
    with t.soft():
        t.tube(fillet(pts, bend) if len(pts) > 2 else pts, r, seg=seg, mat=mat, caps=caps)
    mb.join(t)
    t.bm.free()


def surf(mb, fn, nu, nv, mat, M=None, thick=0.0, back=None, rim=None, skip=None, matf=None):
    """Superficie fn(u, v) -> (x, y, z), u y v en 0..1, de sombreado continuo; thick > 0 la cierra como sólido de ese grueso.
    skip(u, v) -> True quita la celda (rasgaduras); matf(u, v) da el material por celda (parches, franjas)."""
    t = MB()
    P = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    A, B = {}, {}

    def va(i, j):
        if (i, j) not in A:
            A[i, j] = t.bm.verts.new(M @ P[i][j] if M else P[i][j])
        return A[i, j]

    def vb(i, j):
        if (i, j) not in B:
            du = P[min(i + 1, nu)][j] - P[max(i - 1, 0)][j]
            dv = P[i][min(j + 1, nv)] - P[i][max(j - 1, 0)]
            n = du.cross(dv)
            n = n.normalized() if n.length > 1e-12 else Vector((0, 0, 1))
            q = P[i][j] - n * thick
            B[i, j] = t.bm.verts.new(M @ q if M else q)
        return B[i, j]
    edges = {}
    with t.soft():
        for i in range(nu):
            for j in range(nv):
                uc, vc = (i + 0.5) / nu, (j + 0.5) / nv
                if skip and skip(uc, vc):
                    continue
                mt = matf(uc, vc) if matf else mat
                t.face([va(i, j), va(i + 1, j), va(i + 1, j + 1), va(i, j + 1)], mt)
                if thick:
                    t.face([vb(i, j), vb(i, j + 1), vb(i + 1, j + 1), vb(i + 1, j)], back or mt)
                    c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    for k in range(4):
                        e, f = c[k], c[(k + 1) % 4]
                        if (f, e) in edges:
                            del edges[f, e]
                        else:
                            edges[e, f] = mt
    for (e, f), mt in edges.items():
        t.face([va(*f), va(*e), vb(*e), vb(*f)], rim or mt)
    mb.join(t)
    t.bm.free()


# ------------------------------------------------------------------------------------------------------------ casilleros
LK_W, LK_D, LK_LEG, LK_H = 0.305, 0.305, 0.152, 1.676


def _louver(mb, x0, x1, z, mat, h=0.013, out=0.0075):
    """Persiana troquelada: lengüeta abombada, abierta hacia abajo, con puntas cerradas en rampa."""
    prof = [(0.0, h), (-out * 0.55, h * 0.72), (-out * 0.93, h * 0.36), (-out, 0.0)]
    n = 9
    t = MB()
    rows = []
    for i in range(n + 1):
        s = i / n
        k = min(1.0, min(s, 1 - s) / 0.12) ** 0.6 if 0 < s < 1 else 0.0
        rows.append([t.bm.verts.new((x0 + (x1 - x0) * s, py * k - 0.0002, z + pz)) for (py, pz) in prof])
    with t.soft():
        for i in range(n):
            for j in range(3):
                t.face([rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j], rows[i][j]], mat)
    # ranura en sombra bajo la persiana y su cara interior
    t.face([t.bm.verts.new(p) for p in ((x0 + 0.012, -0.0004, z - 0.0005), (x1 - 0.012, -0.0004, z - 0.0005), (x1 - 0.012, -out * 0.9, z + 0.0012),
                                       (x0 + 0.012, -out * 0.9, z + 0.0012))], "rubber")
    mb.join(t)
    t.bm.free()


def locker_door(w, h, seed=0, mat="locker_grey", dent=0.3, pry=False, plate=True):
    """Puerta de casillero calibre 16: charola con ceja perimetral de 17 mm, dos grupos de persianas de 6 in, jaladera embutida con
    gatillo y aldaba, placa de número con remaches y tres nudillos de bisagra. Local: bisagra en u = 0, 0..w x 0..h, frente y = 0."""
    rr = rng(seed)
    mb = MB()
    hx0, hx1, hz0, hz1 = w - 0.080, w - 0.026, h * 0.47, h * 0.47 + 0.105
    gx = sorted({0.0, round(hx0, 4), round(hx1, 4), w} | {round(w * i / 14, 4) for i in range(1, 14)})
    gz = sorted({0.0, round(hz0, 4), round(hz1, 4), h} | {round(h * i / 36, 4) for i in range(1, 36)})

    def thin(g, keep, d):
        out = [g[0]]
        for v in g[1:]:
            if v - out[-1] < d:
                if v in keep:
                    out[-1] = v
                continue
            out.append(v)
        return out
    gx = thin(gx, {round(hx0, 4), round(hx1, 4), w}, 0.006)
    gz = thin(gz, {round(hz0, 4), round(hz1, 4), h}, 0.008)
    D = [(w * rr.uniform(0.2, 0.75), h * rr.uniform(0.08, 0.92), rr.uniform(0.03, 0.09), rr.uniform(0.3, 1.0) * 0.016 * dent) for _ in range(int(2 + 6 * dent))]

    def y(x, z):
        k = min(1.0, min(x, w - x, z, h - z) / 0.03)
        hk = max(0.0, 1 - max(0.0, max(hx0 - x, x - hx1, hz0 - z, z - hz1)) / 0.02)
        d = sum(a * math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (2 * (s * 0.6) ** 2)) for (cx, cz, s, a) in D) * k * (1 - hk)
        if pry:                                              # canto de la cerradura vencido con palanca
            d -= 0.034 * math.exp(-((x - w) ** 2 / 0.0030 + (z - hz1 - 0.075) ** 2 / 0.0042)) * (1 - hk)
        return d
    t = MB()
    V = [[t.bm.verts.new((x, y(x, z), z)) for z in gz] for x in gx]
    nx, nz = len(gx) - 1, len(gz) - 1
    ih0, ih1 = gx.index(round(hx0, 4)), gx.index(round(hx1, 4))
    jh0, jh1 = gz.index(round(hz0, 4)), gz.index(round(hz1, 4))
    with t.soft():
        for i in range(nx):
            for j in range(nz):
                if ih0 <= i < ih1 and jh0 <= j < jh1:
                    continue
                t.face([V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]], mat)
    # ceja perimetral y respaldo de lámina
    ring = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, j) for j in range(nz, 0, -1)]
    Bk = {q: t.bm.verts.new((gx[q[0]], y(gx[q[0]], gz[q[1]]) + 0.017, gz[q[1]])) for q in ring}
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        t.face([V[b[0]][b[1]], V[a[0]][a[1]], Bk[a], Bk[b]], mat)
    mb.join(t)
    t.bm.free()
    t = MB()                                                  # cara interior: 1,5 mm atrás, con la misma forma
    V2 = [[t.bm.verts.new((min(max(x, 0.0016), w - 0.0016), y(x, z) + 0.0015, min(max(z, 0.0016), h - 0.0016))) for z in gz] for x in gx]
    for i in range(nx):
        for j in range(nz):
            if ih0 <= i < ih1 and jh0 <= j < jh1:
                continue
            t.face([V2[i][j], V2[i][j + 1], V2[i + 1][j + 1], V2[i + 1][j]], mat)
    mb.join(t)
    t.bm.free()
    # jaladera embutida: copa estampada de 16 mm, gatillo y aldaba para candado
    a, b, c, d = hx0, hx1, hz0, hz1
    cup = [[(a, 0, c), (b, 0, c), (b, 0, d), (a, 0, d)], [(a + 0.002, 0.0012, c + 0.002), (b - 0.002, 0.0012, c + 0.002), (b - 0.002, 0.0012, d - 0.002), (a + 0.002, 0.0012, d - 0.002)],
           [(a + 0.006, 0.0135, c + 0.007), (b - 0.006, 0.0135, c + 0.007), (b - 0.006, 0.0135, d - 0.007), (a + 0.006, 0.0135, d - 0.007)]]
    t = MB()
    R = [[t.bm.verts.new(p) for p in q] for q in cup]
    for i in range(2):
        for j in range(4):
            jj = (j + 1) % 4
            t.face([R[i][jj], R[i][j], R[i + 1][j], R[i + 1][jj]], "steel")
    t.face(R[2], "steel")
    mb.join(t)
    t.bm.free()
    bx(mb, (a + 0.013, -0.0015, c + 0.030), (b - 0.013, 0.0095, c + 0.066), "steel", r=0.003, seg=3)
    bx(mb, (a + 0.017, -0.0060, c + 0.073), (b - 0.017, 0.0120, c + 0.0765), "steel", r=0.0012, seg=2)
    for (z0, z1) in ((h * 0.80, h * 0.80 + 0.13), (h * 0.09, h * 0.09 + 0.13)):
        for k in range(6):
            _louver(mb, w / 2 - 0.076, w / 2 + 0.076, z0 + k * 0.0254, mat)
    if not plate:
        return mb
    zp = h * 0.70
    bx(mb, (w / 2 - 0.032, -0.0012, zp), (w / 2 + 0.032, 0.0004, zp + 0.024), "aluminium", r=0.0005, seg=1)
    from .fonts import text_font
    text_font(mb, str(int(rr.integers(101, 499))), 0.014, 0.0006, "gunmetal", _T(w / 2, -0.0012, zp + 0.012) @ _Rx(90), font="stencil")
    for sx in (-1, 1):
        disc(mb, (w / 2 + sx * 0.028, -0.0010, zp + 0.012), (0, -1, 0), 0.0019, 0.0011, "steel", seg=12, ch=0.0006)
    return mb


def padlock(mb, M, s=1.0):
    from hos_builder import _padlock
    _padlock(mb, M, s)


def locker_bank(n=6, seed=0, states=None, fill=None, mat="locker_grey", base="legs"):
    """Hilera de n casilleros de dos niveles. states: por casillero y nivel, 'c' cerrado, 'k' cerrado con candado, 'p' forzado con
    palanca, 'o' abierto, 'x' sin puerta; por omisión al azar. fill: {(columna, nivel): 'ammo' | 'cans' | 'mags' | 'gear'}.
    Origen: esquina frontal izquierda del piso; el cuerpo va hacia +Y y las puertas miran a -Y."""
    rr = rng(seed)
    mb = MB()
    W, D, z0, top = n * LK_W, LK_D, LK_LEG, LK_H
    zm = (z0 + top) / 2
    t = MB()
    for i in range(n + 1):                                    # costados
        x = min(max(i * LK_W, 0.0008), W - 0.0008)
        t.box((x - 0.0008, 0.018, z0), (x + 0.0008, D, top), mat)
    t.box((0, D - 0.0012, z0), (W, D, top), mat)
    for z in (z0, zm - 0.0008, top - 0.0016):
        t.box((0.0009, 0.016, z), (W - 0.0009, D - 0.0013, z + 0.0016), mat)
    for i in range(n):                                        # repisa portasombreros y ganchos
        for zb in (z0, zm):
            t.box((i * LK_W + 0.001, 0.03, zb + 0.565), ((i + 1) * LK_W - 0.001, D - 0.002, zb + 0.5662), mat)
    mb.join(t)
    t.bm.free()
    fr = MB()                                                 # marco frontal de canal
    for i in range(n + 1):
        x0, x1 = max(i * LK_W - 0.0125, 0.0), min(i * LK_W + 0.0125, W)
        fr.box((x0, 0.0, z0), (x1, 0.0175, top), mat)
    for i in range(n):
        for (za, zb) in ((z0, z0 + 0.0125), (zm - 0.0125, zm + 0.0125), (top - 0.0125, top)):
            fr.box((i * LK_W + 0.0126, 0.0004, za), ((i + 1) * LK_W - 0.0126, 0.0172, zb), mat)
    mb.join(fr)
    fr.bm.free()
    if base == "legs":
        for i in range(n + 1):
            for y in (0.004, D - 0.034):
                x = min(max(i * LK_W, 0.016), W - 0.016)
                bx(mb, (x - 0.015, y, 0.0), (x + 0.015, y + 0.0025, z0), mat, r=0.0006, seg=1)
                bx(mb, (x - 0.0012, y + 0.0025, 0.0), (x + 0.0012, y + 0.030, z0), mat, r=0.0005, seg=1)
                bx(mb, (x - 0.018, y - 0.003, 0.0), (x + 0.018, y + 0.033, 0.003), mat, r=0.0008, seg=1)
    dw, dh = LK_W - 0.0265, (top - z0) / 2 - 0.0265
    meta = {}
    for i in range(n):
        for lv in (0, 1):
            zb = (z0, zm)[lv] + 0.01325
            st = (states or {}).get((i, lv)) or str(rr.choice(list("ccckkpox"), p=[0.24, 0.16, 0.12, 0.12, 0.10, 0.08, 0.12, 0.06]))
            meta[(i, lv)] = st
            xl = i * LK_W + 0.01325
            for k in range(3):                                # nudillos de bisagra a la izquierda
                zk = zb + dh * (0.12 + 0.38 * k)
                q = MB()
                for g in range(3):
                    q.cyl((xl - 0.0015, -0.0030, zk + g * 0.0172), (xl - 0.0015, -0.0030, zk + g * 0.0172 + 0.0164), 0.0036, seg=14, mat=mat)
                mb.join(q)
                q.bm.free()
            if st != "x":
                ld = locker_door(dw, dh, seed=int(rr.integers(1e6)), mat=mat, dent=float(rr.uniform(0.1, 0.9)), pry=st == "p")
                ang = 0.0
                if st == "o":
                    ang = float(rr.uniform(70, 125)) if i else float(rr.uniform(70, 90))
                elif st == "p":
                    ang = float(rr.uniform(4, 16))
                M = _T(xl, -0.0008, zb) @ _T(-0.0015, -0.0022, 0) @ _Rz(-ang) @ _T(0.0015, 0.0022, 0)
                mb.join(ld, M)
                ld.bm.free()
                if st == "k":
                    padlock(mb, _T(xl + dw - 0.053, -0.013, zb + dh * 0.47 + 0.040), 0.62)
            for hx in (0.09, 0.21):                           # ganchos al fondo
                q = MB()
                q.tube([(i * LK_W + hx, D - 0.002, zb + 0.51), (i * LK_W + hx, D - 0.022, zb + 0.505), (i * LK_W + hx, D - 0.030, zb + 0.515), (i * LK_W + hx, D - 0.030, zb + 0.53)],
                       0.0022, seg=10, mat="steel")
                mb.join(q)
                q.bm.free()
            kind = (fill or {}).get((i, lv))
            if kind:
                _stow(mb, _T(i * LK_W + LK_W / 2, D / 2 + 0.012, zb - 0.0115), kind, rr)
                _stow(mb, _T(i * LK_W + LK_W / 2, D / 2 + 0.012, zb - 0.01325 + 0.5663), "cans" if kind != "cans" else "gear", rr, shelf=True)
    mb.meta = dict(states=meta, w=W)
    return mb


def _stow(mb, M, kind, rr, shelf=False):
    """Contenido de un hueco de 27 x 26 cm: latas de munición, conservas, cargadores o equipo."""
    from . import municion as mu
    from . import store as sr
    if kind == "ammo" and not shelf:
        z = 0.0
        for k in range(int(rr.integers(1, 3))):
            c = mu.ammo_can(seed=int(rr.integers(1e5)))
            zs = [v.co.z for v in c.bm.verts]
            xs = [v.co.x for v in c.bm.verts]
            ys = [v.co.y for v in c.bm.verts]
            q = _Rz(90) if max(xs) - min(xs) > 0.25 else Matrix.Identity(4)
            mb.join(c, M @ _T(rr.uniform(-0.02, 0.02), 0, z) @ _Rz(rr.uniform(-4, 4)) @ q @ _T(-(max(xs) + min(xs)) / 2, -(max(ys) + min(ys)) / 2, -min(zs)))
            z += max(zs) - min(zs) + 0.001
    else:
        labs = ["sign_red", "sign_green", "sign_blue", "paint_yellow"]
        n = 0
        for (x, y) in ((-0.085, -0.06), (0.0, -0.07), (0.085, -0.05), (-0.08, 0.04), (0.01, 0.03), (0.09, 0.045)):
            if rr.random() < 0.25:
                continue
            H = 0.108
            for q in range(1 if shelf or rr.random() < 0.6 else 2):
                mb.join(sr.can(R=0.0365, H=H, label=str(rr.choice(labs)), seg=24), M @ _T(x + rr.uniform(-0.004, 0.004), y + rr.uniform(-0.004, 0.004), q * H) @ _Rz(rr.uniform(0, 360)))
            n += 1


# ------------------------------------------------------------------------------------------------------------ pupitres
def _foot(mb, p, r, mat="rubber"):
    t = MB()
    with t.soft():
        t.cyl((p[0], p[1], 0.0), (p[0], p[1], 0.022), r * 1.28, seg=20, mat=mat, r1=r * 1.18)
    mb.join(t)
    t.bm.free()


def _slab_top(mb, w, d, t, z, mat, edge, r=0.028, sag=0.0, M=None):
    """Cubierta de esquinas redondeadas con canto de moldura: aristas boleadas de 3 mm."""
    c = 0.003
    rings, mats = [], []
    for (ins, dz) in ((c, 0.0), (c * 0.3, c * 0.3), (0.0, c), (0.0, t - c), (c * 0.3, t - c * 0.3), (c, t)):
        rings.append([(x, y, z + dz) for (x, y) in rr_pts(w - 2 * ins, d - 2 * ins, max(r - ins, 0.002), 6)])
    mats = [edge] * 5
    q = MB()
    loft(q, rings, mats, m=M, cap0=False, cap1=False)
    q.poly([M @ Vector(p) if M else p for p in rings[-1]], mat)
    q.poly([M @ Vector(p) if M else p for p in reversed(rings[0])], mat)
    mb.join(q)
    q.bm.free()


def school_desk(seed=0, w=0.60, d=0.50, frame_mat="locker_green", top_mat="wood_worn", rack=True):
    """Mesa individual de secundaria: dos marcos en U de tubo de 1 in (25,4 mm) doblado, largueros, travesaño trasero, cubierta de
    triplay barnizado de 18 mm con canto de moldura, parrilla portalibros de varilla y regatones. El alumno se sienta en +Y."""
    rr = rng(seed)
    mb = MB()
    r, H = 0.0127, 0.76
    tz = H - 0.018
    xs, yf, yb = w / 2 - 0.045, -d / 2 + 0.05, d / 2 - 0.05
    for s in (-1, 1):
        pipe(mb, [(s * (xs + 0.012), yf - 0.018, 0.012), (s * xs, yf, tz - r), (s * xs, yb, tz - r), (s * (xs + 0.012), yb + 0.018, 0.012)], r, frame_mat, bend=0.055, seg=20)
        for y in (yf - 0.018, yb + 0.018):
            _foot(mb, (s * (xs + 0.012), y), r)
    for y in (yf + 0.07, yb - 0.07):
        pipe(mb, [(-xs, y, tz - r - 0.002), (xs, y, tz - r - 0.002)], r * 0.8, frame_mat, seg=16, caps=False)
    pipe(mb, [(-xs - 0.009, yf - 0.013, 0.20), (xs + 0.009, yf - 0.013, 0.20)], r * 0.8, frame_mat, seg=16, caps=False)
    _slab_top(mb, w, d, 0.018, tz, top_mat, "wood_worn")
    for sx in (-1, 1):                                        # orejas de solera atornilladas a la cubierta
        for y in (yf + 0.045, yb - 0.045):
            x0, x1 = sorted((sx * (xs - 0.034), sx * (xs + 0.004)))
            bx(mb, (x0, y - 0.011, tz - 0.0030), (x1, y + 0.011, tz - 0.0003), frame_mat, r=0.0008, seg=1)
            hexbolt(mb, (sx * (xs - 0.025), y, tz - 0.0030), (0, 0, -1), 0.005, "steel")
    if rack:                                                 # parrilla: marco de varilla Ø 6 y transversales Ø 4 soldadas
        z = tz - 0.125
        for y in (yf + 0.05, yb - 0.09):
            pipe(mb, [(-xs + 0.004, y, tz - 0.035), (-xs + 0.030, y, z), (xs - 0.030, y, z), (xs - 0.004, y, tz - 0.035)], 0.003, frame_mat, bend=0.02, seg=12)
        t = MB()
        for k in range(9):
            x = -xs + 0.045 + (2 * xs - 0.09) * k / 8
            t.tube([(x, yf + 0.030, z + 0.030), (x, yf + 0.036, z + 0.0055), (x, yb - 0.085, z + 0.0055)], 0.002, seg=10, mat=frame_mat)
        mb.join(t)
        t.bm.free()
    return mb


def school_chair(seed=0, frame_mat="locker_green", shell="wood_worn", missing_back=False):
    """Silla escolar de tubo de 7/8 in (22 mm) con asiento y respaldo de triplay moldeado de 9 mm, remaches y regatones.
    Asiento a 460 mm. Quien se sienta mira hacia -Y."""
    mb = MB()
    r, hs = 0.011, 0.448
    for s in (-1, 1):
        x = s * 0.175
        pipe(mb, [(s * 0.205, -0.225, 0.012), (x, -0.165, hs - r), (x, 0.165, hs - r), (x * 0.99, 0.262, 0.815)], r, frame_mat, bend=0.055, seg=18)
        pipe(mb, [(x, 0.070, hs - 2 * r + 0.004), (s * 0.205, 0.245, 0.012)], r, frame_mat, seg=18)
        _foot(mb, (s * 0.205, -0.225), r)
        _foot(mb, (s * 0.205, 0.245), r)
        p = Vector((x * 0.99, 0.262, 0.815))
        disc(mb, p - Vector((0, 0.002, 0.004)), Vector((0, 0.097, 0.36)), r * 1.08, 0.010, "rubber", seg=20, ch=0.004)
    for (y, z) in ((-0.115, hs - 2 * r + 0.002), (0.095, hs - 2 * r + 0.002)):
        pipe(mb, [(-0.175, y, z), (0.175, y, z)], r * 0.82, frame_mat, seg=16, caps=False)

    def edge_r(u, v, w, d, rc=0.045):
        """Contorno de esquinas redondeadas: encoge x cerca de las esquinas."""
        y = (v - 0.5) * d
        e = max(0.0, abs(y) - (d / 2 - rc))
        k = 1 - (rc - math.sqrt(max(rc * rc - e * e, 0.0))) / (w / 2)
        return (u - 0.5) * w * k, y

    def seat(u, v):
        x, y = edge_r(u, v, 0.40, 0.385)
        z = hs + 0.0125
        z -= 0.011 * math.exp(-((x / 0.13) ** 2 + ((y - 0.03) / 0.12) ** 2))
        f = max(0.0, (-y - 0.115) / 0.0775)
        z -= 0.020 * f * f
        b = max(0.0, (y - 0.13) / 0.0625)
        z += 0.007 * b * b
        return (x, y - 0.01, z)
    ease = lambda v: 0.5 - 0.5 * math.cos(PI * v)              # filas apretadas en los extremos: esquinas redondas, no ochavadas
    surf(mb, lambda u, v: seat(u, ease(v)), 24, 40, shell, thick=0.009, rim="wood")
    for (x, y) in ((-0.175, -0.13), (0.175, -0.13), (-0.175, 0.12), (0.175, 0.12)):
        disc(mb, (x, y, seat(0.5 + x / 0.40, 0.5 + (y + 0.01) / 0.385)[2] - 0.0006), (0, 0, 1), 0.0060, 0.0022, "aluminium", seg=16, ch=0.0014)
    if not missing_back:
        a = math.atan2(0.262 - 0.165, 0.815 - hs)

        def back(u, v):
            x, s = edge_r(u, v, 0.395, 0.185, 0.04)
            zc = 0.735 + s * math.cos(a)
            yc = 0.165 + (zc - hs) * math.tan(a) - 0.0125
            return (x, yc + 0.020 * ((0.175 / 0.2) ** 2 - (x / 0.2) ** 2), zc)     # curvado a la espalda, tangente a los tubos
        surf(mb, lambda u, v: back(u, ease(v)), 24, 30, shell, thick=-0.009, rim="wood")
        for sx in (-1, 1):
            for v in (0.3, 0.7):
                p = Vector(back(0.5 + sx * 0.175 / 0.395, v))
                disc(mb, p + Vector((0, 0.0004, 0)), (0, -1, 0.1), 0.0060, 0.0022, "aluminium", seg=16, ch=0.0014)
    return mb


# ------------------------------------------------------------------------------------------------------------ pizarrón
def chalkboard(w=3.60, h=1.20, seed=0, lines=(), tally=0, mat="chalkboard"):
    """Pizarrón mural: tablero, marco de aluminio de 45 mm a inglete, junta entre hojas, portagis con tapas, gises, borrador,
    grapas al muro. lines: [(texto, tamaño, x, z)] con gis; tally: días contados en grupos de cinco.
    Local: respaldo en y = 0 contra el muro, frente a -Y, centrado en x, base del marco en z = 0."""
    from .store import chalk_text
    rr = rng(seed)
    mb = MB()
    y = -0.018
    n = max(1, int(round(w / 1.8)))
    for k in range(n):
        bx(mb, (-w / 2 + 0.02 + (w - 0.04) * k / n + (0.0006 if k else 0), y + 0.004, 0.02), (-w / 2 + 0.02 + (w - 0.04) * (k + 1) / n - (0.0006 if k < n - 1 else 0), 0.0, h - 0.02), mat,
           r=0.0008, seg=1)
    t = MB()
    pr = [(0.0, 0.0), (0.0, -0.024), (0.004, -0.028), (0.040, -0.028), (0.044, -0.025), (0.0445, -0.0145), (0.030, -0.0135), (0.030, 0.0)]
    t.sweep([(a, b) for (a, b) in pr], [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], "aluminium", closed_path=True, normal=(0, 1, 0))
    mb.join(t)
    t.bm.free()
    tr = [(-0.027, 0.030), (-0.100, 0.021), (-0.104, 0.024), (-0.104, 0.036), (-0.1065, 0.036), (-0.1065, 0.0215), (-0.101, 0.0175), (-0.027, 0.004)]
    loft(mb, [[(x, a, b) for (a, b) in tr] for x in (-w * 0.42, w * 0.42)], "aluminium")
    for sx in (-1, 1):
        x = sx * w * 0.42
        bx(mb, (min(x, x + sx * 0.003), -0.108, 0.001), (max(x, x + sx * 0.003), -0.027, 0.040), "plastic", r=0.001, seg=1)
    for k in range(5):
        x = rr.uniform(-w * 0.38, w * 0.38)
        L = rr.uniform(0.025, 0.075)
        yy = rr.uniform(-0.085, -0.055)
        zt = 0.021 + (yy + 0.100) / 0.073 * 0.009 + 0.0052
        q = MB()
        q.cyl((x, yy, zt), (x + L, yy + rr.uniform(-0.004, 0.004), zt), 0.005, seg=18, mat="linen", r1=0.0046)
        mb.join(q)
        q.bm.free()
    x = w * 0.27
    M = _T(x, -0.064, 0.0262) @ _Rx(-7) @ _Rz(rr.uniform(-8, 8))
    bx(mb, (-0.062, -0.024, 0.0), (0.062, 0.024, 0.022), "wool_blue", r=0.004, seg=2, m=M)
    bx(mb, (-0.064, -0.026, 0.0222), (0.064, 0.026, 0.040), "wood_worn", r=0.005, seg=3, m=M)
    Mt = _T(0, y + 0.0036, 0)
    for (txt, size, px, pz) in lines:
        chalk_text(mb, txt, size, Mt @ _T(px, 0, pz), rr)
    if tally:
        from .store import chalk_stroke
        px, pz, s = -w / 2 + 0.22, h - 0.30, 0.095
        for k in range(tally):
            g, m_ = divmod(k, 5)
            cx = px + (g % 6) * 0.185
            cz = pz - (g // 6) * 0.15
            if m_ < 4:
                p = [(cx + m_ * 0.026 + rr.normal(0, 0.002), cz), (cx + m_ * 0.026 + rr.normal(0, 0.003), cz + s * 0.5), (cx + m_ * 0.026 + rr.normal(0, 0.003), cz + s)]
            else:
                p = [(cx - 0.022, cz + 0.012), (cx + 0.04, cz + s * 0.5), (cx + 0.104, cz + s * 0.93)]
            chalk_stroke(mb, [(a, b) for (a, b) in p], 0.006, Mt, rr, mat="sign_white")
    for sx in (-1, 1):
        for zz in (0.10, h - 0.10):                            # tornillos del marco
            disc(mb, (sx * (w / 2 - 0.022), -0.0279, zz), (0, -1, 0), 0.0042, 0.0018, "steel", seg=14, ch=0.0009)
    return mb


# ------------------------------------------------------------------------------------------------------------ camas
def _angle(mb, a, b, leg, t, mat, y, z):
    """Ángulo laminado de a a b; alas hacia `y` y `z` (vectores)."""
    a, b, y, z = Vector(a), Vector(b), Vector(y), Vector(z)
    c = 0.002
    p = [(0, 0), (leg - c, 0), (leg, c), (leg, t), (t + c, t), (t, t + c), (t, leg), (c, leg), (0, leg - c)]
    loft(mb, [[q + y * u + z * v for (u, v) in p] for q in (a, b)], mat)


def _spring_deck(mb, L, W, z, mat="galvanized", sag=0.0):
    """Tambor de eslabón de 2 x 4 in: alambres longitudinales Ø 3 con ganchos y resortes helicoidales en las cabeceras."""
    nx, ny = int(W / 0.051), int(L / 0.102)
    x0, y0 = -W / 2 + 0.045, -L / 2 + 0.085
    dx, dy = (W - 0.09) / nx, (L - 0.17) / ny
    f = lambda x, y: z - sag * max(0.0, 1 - (2 * x / W) ** 2) * max(0.0, 1 - (2 * y / L) ** 2)
    t = MB()
    for i in range(nx + 1):
        x = x0 + i * dx
        t.tube([(x, y0 + j * dy, f(x, y0 + j * dy)) for j in range(ny + 1)], 0.0014, seg=6, mat=mat, caps=False)
    for j in range(ny + 1):
        y = y0 + j * dy
        t.tube([(x0 + i * dx, y, f(x0 + i * dx, y) + 0.0024) for i in range(nx + 1)], 0.0014, seg=6, mat=mat, caps=False)
    for i in range(0, nx + 1, 2):
        for s in (-1, 1):
            x = x0 + i * dx
            pts = [(x + 0.0062 * math.cos(a), s * (L / 2 - 0.012) - s * (0.073) * k / 60, z + 0.0062 * math.sin(a)) for k in range(61) for a in (k * 2 * PI / 6.0,)]
            t.tube(pts, 0.0012, seg=5, mat=mat, caps=False)
    mb.join(t)
    t.bm.free()


def cloth_over(mb, M, W, L, H, y0, y1, x_in, hang, mat, seed=0, gather=0.5, amp=0.020, skew=0.0, thick=0.0035, r=0.035, floor=None, nu=74, nv=96):
    """Cobija aventada sobre un cuerpo W x L x H (cama, sofá, mesa). Sigue el contorno por longitud de arco: arriba desde `x_in` hasta
    el canto +X, dobla con radio r y cuelga `hang`. Los pliegues nacen arriba, corren hacia el canto y crecen al colgar; hacia y0 la
    tela está recogida (`gather`). Con `floor` (z del piso) el sobrante se acuesta sobre el piso."""
    rr = rng(seed)
    o = Vector((rr.uniform(0, 90), rr.uniform(0, 90), rr.uniform(0, 90)))
    nz = lambda x, y, z=0.0: mnoise.noise(Vector((x, y, z)) + o)
    ph = rr.uniform(0, 6, 6)
    top = W / 2 - r - x_in

    def fn(u, v):
        y = y0 + (y1 - y0) * v
        y += 0.035 * nz(u * 2.2, 3.1, 1) * (1 - abs(2 * v - 1)) + 0.05 * nz(u * 1.9, v * 1.2, 9) * (abs(2 * v - 1) ** 3)          # orillas que no van rectas
        total = top + r * PI / 2 + hang * (1 + 0.22 * nz(v * 2.4, 7.7, 2) + skew * (v - 0.5))
        a0 = 0.07 * nz(v * 2.1, 1.3, 4) + skew * 0.35 * (v - 0.5)
        s = a0 + (total - a0) * u
        g = gather * math.exp(-((v - 0.12) / 0.20) ** 2)
        w = 1.6 * nz(s * 2.3, y * 2.3, 5) + 0.5 * nz(s * 6, y * 6, 6)
        f1 = 0.5 + 0.5 * math.sin((y * 0.92 + s * 0.30) * 2 * PI / 0.21 + w * 2.4 + ph[0])
        f2 = 0.5 + 0.5 * math.sin((y * 0.75 - s * 0.62) * 2 * PI / 0.13 + w * 3.1 + ph[1])
        msk = max(0.0, 0.42 + 1.15 * nz(s * 1.9, y * 1.9, 11))
        d = amp * (f1 ** 1.7 * msk + 0.45 * f2 ** 1.8 * max(0.0, 0.35 + nz(s * 3.1, y * 3.1, 13)))
        d += g * (0.052 * f1 ** 1.2 * (0.75 + 0.5 * nz(s * 2.6, y * 2.6, 23)) + 0.007 * f2)
        d += 0.0016 * nz(s * 30, y * 30, 15) + 0.0030 * nz(s * 13, y * 13, 17) + 0.0045
        rim = min(1.0, min(u, 1 - u, v, 1 - v) / 0.035)
        d = 0.0045 + max(0.0, d - 0.0045) * (0.35 + 0.65 * rim)
        if s <= top:
            return (x_in + s, y, H + d)
        q = s - top
        if q < r * PI / 2:
            t = q / r
            return (W / 2 - r + (r + d) * math.sin(t), y, H - r + (r + d) * math.cos(t))
        q -= r * PI / 2
        k = min(1.0, q / max(hang, 0.05))
        fold = 0.5 + 0.5 * math.sin(y * 2 * PI / 0.17 + 2.2 * nz(y * 2.4, 0.5, 21) + 0.8 * k + ph[2])
        out = d * (1 - k) + 0.006 + k * (0.045 * fold ** 1.2 + 0.018 * f2) + 0.012 * k
        z = H - r - q
        if floor is not None and z < floor + 0.006 + 0.02 * fold:
            e = floor + 0.006 + 0.02 * fold - z
            return (W / 2 + out + e * 0.75, y, floor + 0.006 + 0.02 * fold * math.exp(-e * 4))
        return (W / 2 + out, y, z)
    surf(mb, fn, nu, nv, mat, M=M, thick=thick)


def _blanket(mb, M, W, L, H, mat, var=0, seed=0, floor=None):
    """Cobija aventada: cuatro acomodos distintos (cuelga hacia -X, que es el lado de entrada)."""
    y0, y1, xi, hang, g, sk = ((-0.92, 0.34, -0.26, 0.22, 0.7, 0.35), (-0.90, 0.10, -0.33, 0.12, 1.0, -0.5), (-0.55, 0.46, -0.20, 0.30, 0.5, 0.6),
                               (-0.93, 0.48, -0.30, 0.09, 0.35, 0.2))[var % 4]
    cloth_over(mb, M @ _Rz(180), W, L, H, -y1, -y0, xi, hang, mat,
               seed=seed + var, gather=g, skew=sk, floor=floor)


def used_mattress(mb, M, L, W, H, seed=0, mat="linen", sag=0.022, dip=None):
    """Colchón de hule espuma vencido: cuerpo con ribete del kit, hundido donde se duerme, con bultos y bordes caídos."""
    rr = rng(seed)
    o = Vector((rr.uniform(0, 50), rr.uniform(0, 50), rr.uniform(0, 50)))
    t = MB()
    sg.mattress(t, Matrix.Identity(4), L=L, W=W, H=H, seed=seed, mat=mat, piping="canvas")
    for v in t.bm.verts:
        x, y, z = v.co
        k = max(0.0, min(1.0, z / H))
        body = math.exp(-((x / (W * 0.27)) ** 2) - ((y - 0.12) / (L * 0.36)) ** 4)
        n = mnoise.noise(Vector((x * 5.5, y * 5.5, 0)) + o) + 0.5 * mnoise.noise(Vector((x * 13, y * 13, 3)) + o)
        edge = max(0.0, abs(x) / (W / 2) - 0.72) / 0.28
        d = -0.026 * body + 0.0085 * n - 0.012 * edge ** 2 - 0.010 * max(0.0, abs(y) / (L / 2) - 0.85) / 0.15
        base = dip(x, y) if dip else 0.0
        v.co = (x * (1 + 0.012 * n * k), y, z + min(d, 0.0) * k + base)
    mb.join(t, M)
    t.bm.free()


def bunk_bed(seed=0, frame_mat="metal_paint", bedding=("blanket", "bare")):
    """Litera de cuartel: 4 postes de tubo Ø 28,6 con remates, bastidores de ángulo de 1 1/2 in con tambor de eslabón y resortes,
    cabeceras de tubo, barandal de seguridad, escalerilla y colchones. Largo en Y, cabecera en +Y; entrada por -X/+X."""
    rr = rng(seed)
    mb = MB()
    W, L, r = 0.762, 1.905, 0.0143
    zb = (0.381, 0.381 + 0.787 + 0.038)
    HT = zb[1] + 0.36
    lean = rr.uniform(-0.004, 0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (W / 2 + r + 0.001), sy * (L / 2 + r + 0.001)
            pipe(mb, [(x, y, 0.010), (x + lean, y, HT - 0.012)], r, frame_mat, seg=20)
            disc(mb, (x + lean, y, HT - 0.0125), (0, 0, 1), r * 1.06, 0.012, frame_mat, seg=20, ch=0.005)
            _foot(mb, (x, y), r)
            disc(mb, (x, y, zb[0] + 0.46), (0, 0, 1), r * 1.22, 0.06, frame_mat, seg=20, ch=0.002)    # cople de apilado
    for z in zb:
        for sx in (-1, 1):
            _angle(mb, (sx * W / 2, -L / 2, z), (sx * W / 2, L / 2, z), 0.038, 0.0032, frame_mat, (-sx, 0, 0), (0, 0, 1))
        for sy in (-1, 1):
            _angle(mb, (-W / 2 + 0.0034, sy * L / 2, z), (W / 2 - 0.0034, sy * L / 2, z), 0.038, 0.0032, frame_mat, (0, -sy, 0), (0, 0, 1))
        for yy in (-L / 6, L / 6):
            pipe(mb, [(-W / 2 + 0.004, yy, z - 0.006), (W / 2 - 0.004, yy, z - 0.006)], 0.008, frame_mat, seg=14, caps=False)
        _spring_deck(mb, L, W, z + 0.020, sag=0.012)
    for sy in (-1, 1):                                        # cabeceras: dos travesaños y tres barrotes
        y = sy * (L / 2 + r + 0.001)
        for (z0, z1) in ((zb[0] + 0.09, zb[0] + 0.33), (zb[1] + 0.09, HT - 0.05)):
            for z in (z0, z1):
                pipe(mb, [(-W / 2 - r, y, z), (W / 2 + r, y, z)], 0.0095, frame_mat, seg=16, caps=False)
            for k in range(1, 4):
                x = -W / 2 + W * k / 4
                pipe(mb, [(x, y, z0), (x, y, z1)], 0.0063, frame_mat, seg=14, caps=False)
    x = W / 2 + r                                             # barandal del lado del muro y escalerilla
    pipe(mb, [(x, -L * 0.32, zb[1] + 0.02), (x, -L * 0.32, zb[1] + 0.27), (x, L * 0.32, zb[1] + 0.27), (x, L * 0.32, zb[1] + 0.02)], 0.0095, frame_mat, bend=0.06, seg=16)
    pipe(mb, [(x, -L * 0.32, zb[1] + 0.15), (x, L * 0.32, zb[1] + 0.15)], 0.0075, frame_mat, seg=14, caps=False)
    xl = -W / 2 - 0.030
    for y in (-L * 0.42, -L * 0.42 + 0.30):
        pipe(mb, [(xl - 0.13, y, 0.010), (xl, y, zb[1] + 0.045), (xl + 0.034, y, zb[1] + 0.052), (xl + 0.034, y, zb[1] + 0.015)], 0.0095, frame_mat, bend=0.02, seg=16)
    for k in range(1, 5):
        q = k * 0.25
        xx = xl - 0.13 * (1 - q / (zb[1] + 0.045))
        pipe(mb, [(xx, -L * 0.42, q), (xx, -L * 0.42 + 0.30, q)], 0.0085, frame_mat, seg=16, caps=False)
    for k, z in enumerate(zb):
        kind = bedding[k]
        if kind is None:
            continue
        zt = z + 0.0235
        Mk = _T(rr.uniform(-0.01, 0.01), rr.uniform(-0.01, 0.01), zt) @ _Rz(rr.uniform(-0.8, 0.8))
        used_mattress(mb, Mk, 1.86, 0.72, 0.10, seed=int(rr.integers(1e5)), mat=str(rr.choice(["linen", "canvas"])),
                      dip=lambda x, y: -0.010 * max(0.0, 1 - (2 * x / W) ** 2) * max(0.0, 1 - (2 * y / L) ** 2))
        if kind != "bare":
            sg.pillow(mb, Mk @ _T(rr.uniform(-0.05, 0.05), 0.70, 0.088) @ _Rz(rr.uniform(-14, 14)), seed=int(rr.integers(5)), w=0.58, d=0.38, mat="linen")
        if kind == "blanket":
            _blanket(mb, Mk, 0.72, 1.86, 0.0985, str(rr.choice(["wool_blue", "canvas", "fabric"])), var=int(rr.integers(4)), seed=int(rr.integers(1e4)))
        elif kind == "bag":
            mb.join(sleeping_bag(seed=int(rr.integers(1e5)), L=1.80, W=0.66), Mk @ _T(0, 0.02, 0.100))
    return mb


def field_cot(seed=0, mat="canvas", tube="aluminium", bag=False):
    """Catre de campaña: largueros de aluminio de 1 1/4 in, tres juegos de patas en X con perno y tensores, travesaños de cabecera y
    lona tensada con dobladillo sobre los largueros. Largo en Y."""
    rr = rng(seed)
    mb = MB()
    L, W, H = 1.956, 0.635, 0.432
    for s in (-1, 1):
        t = MB()
        with t.soft():
            loft(t, [[(s * (W / 2 - 0.016) + px, y, H - 0.018 + pz) for (px, pz) in rr_pts(0.030, 0.030, 0.007, 4)] for y in (-L / 2, L / 2)], tube)
        mb.join(t)
        t.bm.free()
        for sy in (-1, 1):
            bx(mb, (s * (W / 2 - 0.016) - 0.016, sy * L / 2 - 0.006, H - 0.034), (s * (W / 2 - 0.016) + 0.016, sy * L / 2 + 0.006, H - 0.002), "plastic", r=0.004, seg=2)
    for y in (-L * 0.36, 0.0, L * 0.36):
        for s in (-1, 1):
            o = s * 0.0135
            a, b = Vector((s * (W / 2 - 0.018), y + o, H - 0.034)), Vector((-s * (W / 2 - 0.055), y + o, 0.012))
            ax = (b - a).normalized()
            nrm = Vector((0, 1, 0)).cross(ax)
            loft(mb, [[p + nrm * u + Vector((0, 1, 0)) * v for (u, v) in rr_pts(0.026, 0.020, 0.005, 4)] for p in (a, b)], tube)
            c = MB()
            with c.soft():
                c.cyl((b.x, b.y - 0.019, 0.011), (b.x, b.y + 0.019, 0.011), 0.011, seg=18, mat="rubber")
            mb.join(c)
            c.bm.free()
        zc = 0.012 + (H - 0.046) * (W / 2 - 0.055) / (W - 0.073)
        for s in (-1, 1):
            disc(mb, (0, y + s * 0.0235, zc), (0, s, 0), 0.0085, 0.004, "steel", seg=18, ch=0.0015)
    sag = 0.035

    def deck(u, v):
        x = (u - 0.5) * W
        y = (v - 0.5) * (L - 0.05)
        k = max(0.0, 1 - (2 * abs(x) / (W - 0.05)) ** 2.4)
        z = H + 0.0005 - sag * k * (0.75 + 0.25 * math.cos(2 * PI * v * 3)) + 0.0025 * math.sin(v * 95 + 8 * u) * k * (abs(2 * v - 1) ** 3)
        e = max(0.0, abs(x) - (W / 2 - 0.022)) / 0.022
        if e > 0:                                             # la lona abraza el larguero
            a = e * PI * 0.9
            return (math.copysign(W / 2 - 0.016 + 0.0185 * math.sin(a), x), y, H - 0.018 + 0.0185 * math.cos(a))
        return (x, y, z)
    surf(mb, deck, 40, 60, mat, thick=0.0016)
    t = MB()
    for s in (-1, 1):                                        # pespunte del dobladillo
        for k in range(120):
            y = -L / 2 + 0.03 + (L - 0.06) * k / 120
            x = s * (W / 2 - 0.040)
            z = deck(0.5 + x / W, 0.5 + y / (L - 0.05))[2]
            t.tube([(x, y, z + 0.0004), (x, y + 0.004, z + 0.0011), (x, y + 0.009, z + 0.0004)], 0.0005, seg=5, mat="linen", caps=False)
    mb.join(t)
    t.bm.free()
    if bag:
        mb.join(sleeping_bag(seed=seed + 5, L=1.84, W=0.62, sag=0.026), _T(0, 0.02, H - 0.026))
    return mb


def sleeping_bag(seed=0, L=1.95, W=0.74, H=0.085, mat="wool_blue", lining="canvas", sag=0.0):
    """Bolsa de dormir usada: canales acolchados transversales, cuerpo hundido por el uso, costados que se angostan hacia el piso,
    capucha abierta con forro a la vista y cierre lateral. Largo en Y, capucha en +Y, apoyada en z = 0."""
    rr = rng(seed)
    mb = MB()
    ph = rr.uniform(0, 6, 8)
    nb = 11
    o = Vector((rr.uniform(0, 90), rr.uniform(0, 90), rr.uniform(0, 90)))
    cuts = np.cumsum(np.r_[0.0, rr.uniform(0.78, 1.25, nb)])
    cuts = cuts / cuts[-1]
    fold = [(rr.uniform(0.15, 0.75), rr.uniform(-0.6, 0.6), rr.uniform(-0.8, 0.8), rr.uniform(0.012, 0.024)) for _ in range(4)]
    bend = rr.uniform(-0.05, 0.05)

    def half(v):
        return W / 2 * (0.70 + 0.30 * min(1.0, v / 0.55) ** 0.8) * (1 - 0.10 * max(0.0, (v - 0.86) / 0.14) ** 2) * (min(1.0, v / 0.035) ** 0.5 * 0.12 + 0.88)

    def h(u, v):
        s = 2 * u - 1
        env = max(0.0, 1 - abs(s) ** 3.0) ** 0.5
        vv = v + 0.012 * mnoise.noise(Vector((s * 2.2, v * 4, 0)) + o)   # costuras que no van perfectamente rectas
        k = int(np.clip(np.searchsorted(cuts, vv) - 1, 0, nb - 1))
        f = min(max((vv - cuts[k]) / (cuts[k + 1] - cuts[k]), 0.0), 1.0)
        q = (4 * f * (1 - f)) ** 0.42
        fill = 0.74 + 0.60 * mnoise.noise(Vector((s * 1.7, k * 1.9, 7)) + o)              # relleno corrido dentro de cada canal
        wr = 0.0075 * mnoise.noise(Vector((s * 11, v * 9, 1)) + o) + 0.0045 * mnoise.noise(Vector((s * 26, v * 34, 2)) + o)
        pucker = -0.004 * (1 - q) * abs(math.sin(23 * s + ph[0] + 3 * k))                 # frunce de la costura
        fd = sum(a * math.exp(-(((v - fv) * 6 + (s - fs) * sl) / 0.16) ** 2 - ((s - fs) / 0.55) ** 2) for (fv, fs, sl, a) in fold)
        end = min(1.0, v / 0.05) ** 0.5
        return max((0.014 + (H - 0.014) * (0.30 + 0.70 * q) * fill * end + wr * q + pucker + fd) * env, 0.0) + 0.004

    def base(x):
        return sag * (2 * x / W) ** 2 * 0.9

    def top(u, v):
        x = (2 * u - 1) * half(v)
        return (x + bend * math.sin(PI * v), (v - 0.5) * L, h(u, v) + base(x))

    def bot(u, v):
        x = (2 * u - 1) * half(v)
        return (x + bend * math.sin(PI * v), (v - 0.5) * L, 0.001 + base(x))
    surf(mb, lambda u, v: top(u, v * 0.80), 64, 190, mat)
    surf(mb, lambda u, v: bot(1 - u, v), 44, 60, mat)
    # capucha: forro abierto, borde enrollado
    surf(mb, lambda u, v: (top(u, 0.80 + 0.20 * v)[0], top(u, 0.80 + 0.20 * v)[1], base(top(u, 0.8)[0]) + 0.010 + 0.022 * abs(2 * u - 1) ** 2.0 + 0.004 * math.sin(20 * v + 6 * u)
                           + 0.010 * max(0.0, 1 - v / 0.08)), 44, 30, lining)
    t = MB()
    with t.soft():
        P = []
        for k in range(33):                                   # rollo del borde de la capucha y de la boca
            v = 0.80 + 0.195 * min(1.0, k / 11) if k <= 11 else (0.995 if k < 22 else 0.995 - 0.195 * (k - 21) / 11)
            u = 0.0 if k <= 11 else ((k - 11) / 10 if k < 22 else 1.0)
            x = (2 * u - 1) * half(v) * 0.985
            P.append((x + bend * math.sin(PI * v), (v - 0.5) * L, base(x) + 0.026 + 0.004 * math.sin(k * 1.3 + ph[6])))
        t.tube(P, 0.020, seg=14, mat=mat, radii=[0.020 + 0.003 * math.sin(k * 2.1 + ph[7]) for k in range(33)])
        P = [((2 * k / 30 - 1) * half(0.8) * 0.97 + bend * math.sin(PI * 0.8), 0.30 * L + 0.012 * math.sin(k * 0.8 + ph[2]), h(k / 30, 0.80) * 0.72 + base((2 * k / 30 - 1) * half(0.8)) + 0.006) for k in range(31)]
        t.tube(P, 0.016, seg=14, mat=lining, radii=[0.016 * (0.55 + 0.45 * math.sin(PI * k / 30)) + 0.002 for k in range(31)])
    mb.join(t)
    t.bm.free()
    t = MB()                                                 # cierre del costado
    Z = [(half(v) * 0.995 + bend * math.sin(PI * v), (v - 0.5) * L, 0.013 + base(half(v))) for v in np.linspace(0.04, 0.80, 60)]
    t.tube(Z, 0.0028, seg=8, mat="brass")
    mb.join(t)
    t.bm.free()
    return mb
