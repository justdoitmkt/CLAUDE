"""escuela_campo.py — lo que la banda construyó o arrastró: estufa de tambo, gradas, escenario, andamio, mesas de puertas,
barricadas de lámina, toldos, tiendas remendadas, fogata, tapiado de ventanas, rejas.

Cada función devuelve un MB en metros, apoyado en z = 0 y con el frente a -Y, salvo que se indique otra cosa.
Medidas (fuentes en ESTADO.md, ESC_1): gradas 8 in de contrahuella y 24 in de huella, asiento de 10 in a 17 in del piso; tablero de
72 x 42 in, aro de 18 in a 10 ft, recuadro de 24 x 18 in; andamio de 5 ft x 6 ft 4 in, tubo de 1.69 in; estufa de tambo con tiro
de 6 in y puerta de 10 x 11 in.
"""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils import noise as mnoise

from . import cladding as cl
from .common import MB, rng
from .escuela import _Rx, _Ry, _Rz, _T, bx, disc, frame, hexbolt, loft, rr_pts, sheet
from .escuela_mob import cloth_over, fillet, padlock, pipe, surf

PI = math.pi


def wood(mb, p0, p1, w, h, mat="wood", up=(0, 0, 1), seed=0, **k):
    """Madera aserrada con veta, cantos gastados y testa; w = ancho lateral, h = grueso en la dirección `up`."""
    a = dict(n=3, step=0.45, grain=0.8, rc=min(0.004, h * 0.2))
    a.update(k)
    cl.lumber(mb, p0, p1, w, h, mat, up, r=rng(seed), **a)


def nz_(o):
    return lambda x, y=0.0, z=0.0: mnoise.noise(Vector((x, y, z)) + o)


def off_(rr):
    return Vector((rr.uniform(0, 90), rr.uniform(0, 90), rr.uniform(0, 90)))


def lathe(mb, prof, mat, M=None, seg=40, matf=None):
    """Sólido de revolución: prof = [(r, z)]; r = 0 cierra en punto."""
    t = MB()
    rings = []
    for (r, z) in prof:
        if r < 1e-6:
            rings.append([t.bm.verts.new(M @ Vector((0, 0, z)) if M else (0, 0, z))])
        else:
            rings.append([t.bm.verts.new((M @ Vector((r * math.cos(2 * PI * k / seg), r * math.sin(2 * PI * k / seg), z))) if M else
                                         (r * math.cos(2 * PI * k / seg), r * math.sin(2 * PI * k / seg), z)) for k in range(seg)])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        m = matf(i) if matf else mat
        for k in range(seg):
            q = (k + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                t.face([a[0], b[q], b[k]], m)
            elif len(b) == 1:
                t.face([a[k], a[q], b[0]], m)
            else:
                t.face([a[k], a[q], b[q], b[k]], m)
    mb.join(t)
    t.bm.free()


# ------------------------------------------------------------------------------------------------------------ fuego
DR, DH = 0.286, 0.876


def _drum_r(z):
    """Radio del tambo con sus dos aros de rodadura."""
    return DR + sum(0.0105 * math.exp(-((z - c) / 0.011) ** 2) for c in (0.292, 0.584))


def drum_shell(mb, holes=(), mat="metal_rust", seed=0, dent=0.012, z0=0.0, top=False, H=DH):
    """Cuerpo de tambo de 200 L de lámina de 1,2 mm con las dos caras, con huecos cortados a soplete holes = [(a0, a1, z0, z1)] en
    grados y metros. top: tapa superior puesta."""
    rr = rng(seed)
    o = nz_(off_(rr))
    na, nz = 96, 58
    A = [360 * i / na for i in range(na)]
    zs = set(np.round(np.linspace(0.0, H, nz + 1), 4))
    for c in (0.292, 0.584):
        zs |= {round(c + d, 4) for d in (-0.016, -0.008, 0.0, 0.008, 0.016)}
    for h in holes:
        zs |= {round(h[2], 4), round(h[3], 4)}
    Z = [z for z in sorted(zs) if z <= H + 1e-6]
    D = [(rr.uniform(0, 360), rr.uniform(0.1, 0.8), rr.uniform(0.4, 1.0) * dent, rr.uniform(14, 30), rr.uniform(0.06, 0.13)) for _ in range(5)]

    def inh(a, z):
        return any((a - h[0]) % 360 < (h[1] - h[0]) and h[2] < z < h[3] for h in holes)

    def R(a, z):
        r = _drum_r(z)
        for (da, dz, k, wa, wz) in D:
            d = (a - da + 180) % 360 - 180
            r -= k * math.exp(-(d / wa) ** 2 - ((z - dz) / wz) ** 2)
        return r + 0.0010 * o(a * 0.09, z * 7)
    t = MB()
    vo, vi = {}, {}

    def v(d, i, j, off):
        if (i, j) not in d:
            a, z = A[i], Z[j]
            jx = 0.0
            r = R(a, z) - off
            d[i, j] = t.bm.verts.new((r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z0 + z + jx))
        return d[i, j]
    ed = {}
    with t.soft():
        for i in range(na):
            i2 = (i + 1) % na
            for j in range(len(Z) - 1):
                if inh(A[i] + 180 / na, (Z[j] + Z[j + 1]) / 2):
                    continue
                t.face([v(vo, i, j, 0), v(vo, i2, j, 0), v(vo, i2, j + 1, 0), v(vo, i, j + 1, 0)], mat)
                t.face([v(vi, i, j, 0.0014), v(vi, i, j + 1, 0.0014), v(vi, i2, j + 1, 0.0014), v(vi, i2, j, 0.0014)], mat)
                c = [(i, j), (i2, j), (i2, j + 1), (i, j + 1)]
                for k in range(4):
                    e, f = c[k], c[(k + 1) % 4]
                    if (f, e) in ed:
                        del ed[f, e]
                    else:
                        ed[e, f] = 1
    for (e, f) in ed:
        t.face([vo[f], vo[e], vi[e], vi[f]], mat)
    mb.join(t)
    t.bm.free()
    t = MB()                                                  # chimbas rebordeadas y fondo
    with t.soft():
        for z in (0.004, H - 0.002):
            t.tube([((DR + 0.0035) * math.cos(2 * PI * k / 72), (DR + 0.0035) * math.sin(2 * PI * k / 72), z0 + z) for k in range(73)], 0.0052, seg=10, mat=mat, caps=False)
    mb.join(t)
    t.bm.free()
    lathe(mb, [(0.0, z0 + 0.014), (0.18, z0 + 0.012), (DR - 0.003, z0 + 0.014), (DR - 0.003, z0 + 0.016), (0.18, z0 + 0.0135), (0.0, z0 + 0.0155)], mat, seg=48)
    if top:
        zt = z0 + H - 0.016
        lathe(mb, [(0.0, zt - 0.002), (0.18, zt - 0.003), (DR - 0.003, zt - 0.002), (DR - 0.003, zt), (0.20, zt - 0.0005), (0.0, zt + 0.003)], mat, seg=48)


def flue(mb, pts, r=0.076, mat="metal_rust", joints=0.61, bend=0.13, cap=False):
    """Tiro de lámina de 6 in: tramos engargolados de 24 in, codos, abrazaderas y sombrerete opcional."""
    P = fillet(pts, bend, n=8) if len(pts) > 2 else [Vector(p) for p in pts]
    pipe(mb, P, r, mat, seg=36, caps=False)
    pipe(mb, [p for p in P], r - 0.0015, mat, seg=24, caps=False)
    acc, nxt = 0.0, 0.10
    for a, b in zip(P[:-1], P[1:]):
        L = (b - a).length
        while nxt < acc + L and L > 1e-6:
            p = a + (b - a) * ((nxt - acc) / L)
            d = (b - a).normalized()
            t = MB()
            with t.soft():
                t.cyl(p - d * 0.020, p + d * 0.020, r + 0.0022, seg=36, mat=mat)
            mb.join(t)
            t.bm.free()
            pp = d.orthogonal().normalized()
            for k in range(3):
                q = Matrix.Rotation(k * 2 * PI / 3 + 0.4, 3, d) @ pp
                disc(mb, p + q * (r + 0.0015), q, 0.004, 0.003, "steel", seg=10, ch=0.001)
            nxt += joints
        acc += L
    if cap:
        p = P[-1]
        lathe(mb, [(0.0, p.z + 0.150), (0.05, p.z + 0.135), (0.135, p.z + 0.095), (0.137, p.z + 0.092), (0.05, p.z + 0.131), (0.0, p.z + 0.146)], mat, _T(p.x, p.y, 0), seg=36)
        for k in range(3):
            a = 2 * PI * k / 3
            c, s = math.cos(a), math.sin(a)
            pipe(mb, [(p.x + (r + 0.002) * c, p.y + (r + 0.002) * s, p.z - 0.05), (p.x + (r + 0.002) * c, p.y + (r + 0.002) * s, p.z + 0.03), (p.x + 0.11 * c, p.y + 0.11 * s, p.z + 0.104)], 0.0035, mat, bend=0.02, seg=10)


def firewood(mb, M, L=0.34, r=0.045, seed=0, mat="bark", split=True, core="wood"):
    """Leño con corteza: rollizo, o rajado en cuarto (corteza por fuera, dos caras de raja al corazón); testas aserradas. Largo en X."""
    rr = rng(seed)
    o = nz_(off_(rr))
    if split:                                                 # cuarto de tronco: arco de corteza de 100 grados y dos caras planas
        R = r * 1.32
        a0, a1 = math.radians(-140), math.radians(-40)
        arc = [(R * math.cos(a0 + (a1 - a0) * k / 13), R * math.sin(a0 + (a1 - a0) * k / 13) + R * 0.62) for k in range(14)]
        ap = (rr.uniform(-0.1, 0.1) * r, R * 0.62)
        f1 = [(arc[-1][0] + (ap[0] - arc[-1][0]) * k / 7, arc[-1][1] + (ap[1] - arc[-1][1]) * k / 7) for k in range(1, 8)]
        f2 = [(ap[0] + (arc[0][0] - ap[0]) * k / 7, ap[1] + (arc[0][1] - ap[1]) * k / 7) for k in range(1, 7)]
        prof, nb = arc + f1 + f2, 13
    else:
        prof, nb = [(r * math.cos(2 * PI * k / 24), r * math.sin(2 * PI * k / 24)) for k in range(24)], 24
    n, ns = len(prof), 14
    bow = rr.uniform(-0.012, 0.012)
    rows = []
    for i in range(ns + 1):
        t = i / ns
        x = L * (t - 0.5)
        row = []
        for k, (y, z) in enumerate(prof):
            bark = k <= nb if split else True
            g = 1 + ((0.055 * o(x * 9, y * 45, z * 45) + 0.045 * o(x * 22, y * 150, z * 150)) if bark else 0.0)
            s = 0.0 if bark else 0.0035 * o(x * 5, y * 160, z * 160)      # raja fibrosa
            row.append(Vector((x + (0.003 * o(y * 50, z * 50, i) if i in (0, ns) else 0.0), y * g + s, z * g + s + bow * math.sin(PI * t))))
        rows.append(row)
    t = MB()
    V = [[t.bm.verts.new(M @ p) for p in row] for row in rows]
    with t.soft():
        for i in range(ns):
            for k in range(n):
                kk = (k + 1) % n
                t.face([V[i][k], V[i][kk], V[i + 1][kk], V[i + 1][k]], mat if (not split or k < nb) else core)
    for i, rev in ((0, True), (ns, False)):                   # testa: anillo de corteza y corazón aserrado
        c = sum((p for p in rows[i]), Vector()) / n
        c.z = c.z if not split else c.z * 1.0
        e = [[t.bm.verts.new(M @ (c + (p - c) * q + Vector(((-1 if rev else 1) * h, 0, 0)))) for p in rows[i]] for (q, h) in ((1.0, 0.0), (0.90, 0.0012), (0.45, 0.0016))]
        for a in range(2):
            for k in range(n):
                kk = (k + 1) % n
                f = [e[a][k], e[a][kk], e[a + 1][kk], e[a + 1][k]]
                t.face(f if not rev else f[::-1], mat if a == 0 and (not split or k < nb) else core)
        t.face(e[2] if not rev else e[2][::-1], core)
    # sentido de las caras: hacia afuera
    import bmesh
    bmesh.ops.remove_doubles(t.bm, verts=list(t.bm.verts), dist=1e-7)
    bmesh.ops.recalc_face_normals(t.bm, faces=list(t.bm.faces))
    mb.join(t)
    t.bm.free()


def drum_stove(seed=0, flue_to=None, legs=0.14, fire=True):
    """Estufa de tambo: tambo de pie con patas de ángulo, puerta cortada de 10 x 11 in con bisagras y pasador de varilla, toma de
    aire abajo, tapa con collarín y tiro de 6 in (flue_to = puntos relativos al collarín) y leña adentro. Puerta hacia -Y."""
    rr = rng(seed)
    mb = MB()
    door = (270 - 28, 270 + 28, 0.33, 0.60)
    vent = (270 - 15, 270 + 15, 0.07, 0.15)
    drum_shell(mb, [door, vent], "metal_rust", seed, 0.009, z0=legs, top=True)
    for k in range(3):
        a = PI / 2 + k * 2 * PI / 3
        c, s = math.cos(a), math.sin(a)
        M = _T(0.262 * c, 0.262 * s, 0) @ _Rz(math.degrees(a))
        bx(mb, (0.020, -0.019, 0.0), (0.0232, 0.019, legs + 0.10), "metal_rust", r=0.0006, seg=1, m=M @ _T(0.0065, 0, 0))
        bx(mb, (-0.020, 0.0158, 0.0), (0.020, 0.019, legs - 0.002), "metal_rust", r=0.0006, seg=1, m=M @ _T(0.0065, 0, 0))
        bx(mb, (-0.030, -0.030, 0.0), (0.040, 0.030, 0.005), "metal_rust", r=0.001, seg=1, m=M)
    # puerta curva entreabierta: mismo radio que el cuerpo, bisagra a la izquierda
    ang = 38
    aL = math.radians(door[0] - 1)
    hinge = Vector(((DR + 0.010) * math.cos(aL), (DR + 0.010) * math.sin(aL), 0))
    Md = _T(*hinge) @ _Rz(-ang) @ _T(*(-hinge))
    d0, d1 = math.radians(door[0] - 2), math.radians(door[1] + 2.5)
    zb, zt = legs + door[2] - 0.012, legs + door[3] + 0.012
    surf(mb, lambda u, v: ((DR + 0.0125) * math.cos(d0 + (d1 - d0) * u), (DR + 0.0125) * math.sin(d0 + (d1 - d0) * u), zb + (zt - zb) * v), 24, 4, "metal_rust", M=Md, thick=0.0016)
    for z in (zb + 0.05, zt - 0.05):
        t = MB()
        t.cyl(hinge + Vector((0, 0, z - 0.03)), hinge + Vector((0, 0, z + 0.03)), 0.007, seg=18, mat="metal_rust")
        mb.join(t)
        t.bm.free()
        for (da, mm) in ((-7.5, None), (8.5, Md)):
            a = math.radians(door[0] + da)
            R2 = DR + (0.0035 if mm is None else 0.0155)
            M = frame(Vector((R2 * math.cos(a), R2 * math.sin(a), z)), Vector((-math.sin(a), math.cos(a), 0)), Vector((-math.cos(a), -math.sin(a), 0)), Vector((0, 0, 1)))
            M = mm @ M if mm else M
            bx(mb, (-0.034, -0.0015, -0.016), (0.034, 0.0015, 0.016), "metal_rust", r=0.0008, seg=1, m=M)
            for x in (-0.018, 0.012):
                hexbolt(mb, M @ Vector((x, -0.0015, 0)), (M.to_3x3() @ Vector((0, -1, 0))), 0.006, "steel")
    a = d1 - 0.09
    p = Vector(((DR + 0.0135) * math.cos(a), (DR + 0.0135) * math.sin(a), (zb + zt) / 2))
    rad = Vector((math.cos(a), math.sin(a), 0))
    pts = [p + Vector((0, 0, -0.05)), p + rad * 0.045 + Vector((0, 0, -0.05)), p + rad * 0.045 + Vector((0, 0, 0.05)), p + Vector((0, 0, 0.05))]
    pipe(mb, [Md @ q for q in pts], 0.0055, "steel", bend=0.018, seg=14)
    zc = legs + DH - 0.014
    lathe(mb, [(0.0765, zc), (0.105, zc), (0.105, zc + 0.003), (0.0805, zc + 0.004), (0.0800, zc + 0.045), (0.0765, zc + 0.045)], "metal_rust", _T(0, 0.10, 0), seg=36)
    if flue_to:
        flue(mb, [Vector((0, 0.10, zc + 0.01))] + [Vector((0, 0.10, zc)) + Vector(q) for q in flue_to])
    if fire:
        lathe(mb, [(0.0, legs + 0.10), (0.10, legs + 0.095), (0.20, legs + 0.075), (0.278, legs + 0.03)], "rubble", seg=40)
        for k in range(6):
            firewood(mb, _T(rr.uniform(-0.05, 0.05), rr.uniform(-0.08, 0.10), legs + 0.13 + 0.035 * k) @ _Rz(rr.uniform(-70, 70)) @ _Ry(rr.uniform(-12, 12)) @ _Rx(rr.uniform(0, 360)), 0.32, 0.036, seed + k, *(("rubber", True, "rubber") if k < 3 else ("bark", True, "wood")))
    return mb


def burn_barrel(seed=0):
    """Tambo quemador abierto: respiraderos perforados a pico en la base, boca con reborde, ceniza y leños quemados que asoman."""
    rr = rng(seed)
    mb = MB()
    holes = [(a, a + 11.25, 0.10 + 0.09 * (k % 2), 0.145 + 0.09 * (k % 2)) for k, a in enumerate(np.arange(0, 360, 37.5))]
    drum_shell(mb, holes, "metal_rust", seed, 0.020)
    lathe(mb, [(0.0, 0.60), (0.12, 0.59), (0.22, 0.565), (0.282, 0.55)], "rubble", seg=48)
    for k in range(9):
        a = 40 * k + rr.uniform(-12, 12)
        L = rr.uniform(0.40, 0.58)
        lean = rr.uniform(8, 20)
        x0 = 0.215 - (L * math.sin(math.radians(lean))) / 2 if k < 6 else rr.uniform(-0.03, 0.03)
        firewood(mb, _Rz(a) @ _T(x0, 0, 0.56 + L * math.cos(math.radians(lean)) / 2) @ _Ry(lean + 90) @ _Rx(rr.uniform(0, 360)), L, rr.uniform(0.026, 0.038),
                 seed * 7 + k, "rubber" if k % 3 else "bark", split=k % 2 == 0, core="rubber" if k % 3 else "wood")
    return mb


def _pot(mb, M, R=0.15, H=0.18, mat="aluminium", lid=False, handle=True):
    """Olla de aluminio: pared de 3 mm, borde vuelto, fondo redondeado, asas remachadas."""
    lathe(mb, [(0.0, 0.0), (R * 0.80, 0.0), (R * 0.93, 0.008), (R * 0.99, 0.030), (R, 0.06), (R, H - 0.004), (R + 0.005, H - 0.001), (R + 0.005, H + 0.002), (R - 0.001, H + 0.002), (R - 0.003, H - 0.004),
               (R - 0.003, 0.06), (R * 0.97, 0.032), (R * 0.90, 0.011), (0.0, 0.004)], mat, M, seg=48)
    if handle:
        for s in (-1, 1):
            pts = [(s * (R - 0.001), -0.045, H * 0.74), (s * (R + 0.032), -0.040, H * 0.78), (s * (R + 0.032), 0.040, H * 0.78), (s * (R - 0.001), 0.045, H * 0.74)]
            pipe(mb, [M @ Vector(p) for p in pts], 0.0045, mat, bend=0.02, seg=14)
    if lid:
        lathe(mb, [(0.0, H + 0.026), (R * 0.4, H + 0.022), (R * 0.85, H + 0.010), (R + 0.004, H + 0.0035), (R + 0.004, H + 0.0022), (0.0, H + 0.0022)], mat, M, seg=48)
        lathe(mb, [(0.0, H + 0.058), (0.012, H + 0.056), (0.018, H + 0.048), (0.010, H + 0.036), (0.012, H + 0.025), (0.0, H + 0.025)], "plastic", M, seg=24)


def mug(mb, M, mat="enamel", R=0.041, H=0.08):
    lathe(mb, [(0.0, 0.002), (R - 0.004, 0.0), (R, 0.005), (R, H - 0.002), (R + 0.0015, H), (R - 0.001, H + 0.0008), (R - 0.0022, H - 0.002), (R - 0.0022, 0.007), (0.0, 0.0045)], mat, M, seg=32)
    pipe(mb, [M @ Vector(p) for p in ((R - 0.001, 0, H * 0.82), (R + 0.027, 0, H * 0.82), (R + 0.027, 0, H * 0.24), (R - 0.001, 0, H * 0.24))], 0.0038, mat, bend=0.016, seg=14)


def fire_pit(seed=0, tripod=True):
    """Fogata del patio: círculo de pedazos de concreto y tabique, cama de ceniza, leños quemados en cono, trípode de varilla con
    cadena y olla tiznada."""
    from .damage import chunk
    from .port import chain
    rr = rng(seed)
    mb = MB()
    o = nz_(off_(rr))
    surf(mb, lambda u, v: ((0.02 + 0.50 * v) * math.cos(2 * PI * u), (0.02 + 0.50 * v) * math.sin(2 * PI * u), 0.006 + 0.075 * (1 - v ** 2) + 0.012 * o(5 * v * math.cos(2 * PI * u), 5 * v * math.sin(2 * PI * u))), 64, 16, "rubble")
    n = 13
    for k in range(n):
        a = 2 * PI * k / n + rr.uniform(-0.05, 0.05)
        c = chunk(rr.uniform(0.17, 0.24), seed=int(rr.integers(1e5)), kind="concrete") if k % 4 else chunk(0.20, seed=int(rr.integers(1e5)), kind="brick")
        zmin = min(v.co.z for v in c.bm.verts)
        mb.join(c, _T(0.60 * math.cos(a), 0.60 * math.sin(a), -zmin - 0.008) @ _Rz(rr.uniform(0, 360)))
        c.bm.free()
    for k in range(8):
        a = 360 * k / 8 + rr.uniform(-15, 15)
        firewood(mb, _Rz(a) @ _T(0.17, 0, 0.17) @ _Ry(rr.uniform(38, 50)) @ _Rx(rr.uniform(0, 360)), rr.uniform(0.38, 0.52), rr.uniform(0.028, 0.042), seed + 31 * k, "rubber" if k % 3 else "bark", split=k % 2 == 0, core="rubber" if k % 3 else "wood")
    if tripod:
        top = Vector((0, 0, 1.45))
        for k in range(3):
            a = 2 * PI * k / 3 + 0.5
            f = Vector((0.74 * math.cos(a), 0.74 * math.sin(a), 0.0))
            d = (top - f).normalized()
            t = MB()
            from .damage import rebar_nest  # noqa: F401  (misma varilla corrugada del derrumbe)
            with t.soft():
                t.tube([f, top + d * 0.10 + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0))], 0.0080, seg=16, mat="metal_rust")
            L = (top - f).length
            for q in np.arange(0.02, L, 0.018):                # corrugas
                c = f + d * q
                t.cyl(c, c + d * 0.004, 0.0091, seg=16, mat="metal_rust")
            mb.join(t)
            t.bm.free()
        from .municion import rope
        rope(mb, [(0.020 * math.cos(k * 0.7), 0.020 * math.sin(k * 0.7), 1.425 + k * 0.0021) for k in range(28)], 0.0032, mat="galvanized")
        chain(mb, [(0, 0, 1.43), (0, 0, 0.78)], link=0.034, wire=0.0042, mat="metal_rust")
        pipe(mb, [(-0.148, 0, 0.64), (-0.10, 0, 0.745), (0, 0, 0.782), (0.10, 0, 0.745), (0.148, 0, 0.64)], 0.0040, "metal_rust", bend=0.09, seg=12)
        _pot(mb, _T(0, 0, 0.46), 0.15, 0.19, "gunmetal", handle=False)
        for s in (-1, 1):
            disc(mb, (s * 0.1485, 0, 0.632), (s, 0, 0), 0.010, 0.006, "steel", seg=16, ch=0.002)
    return mb


# ------------------------------------------------------------------------------------------------------------ gimnasio
def bleachers(L=6.4, rows=5, seed=0, missing=(), mat="wood_worn", fr="metal_paint", rail=True):
    """Gradas de tubo y tablón: contrahuella 203 y huella 610, asiento de 240 x 38 a 432 del piso, estribo corrido, marcos a cada
    1,83 m con base, diagonal y cruces traseras. Sube hacia +Y; la primera fila queda en y = 0. missing: {(fila, 's'|'f')} sin tablón."""
    rr = rng(seed)
    mb = MB()
    r = 0.0211
    n = max(2, int(round((L - 0.5) / 1.83)) + 1)
    X = [-L / 2 + 0.25 + (L - 0.5) * k / (n - 1) for k in range(n)]
    ys = [0.16 + 0.61 * k for k in range(rows)]
    zs = [0.432 + 0.203 * k for k in range(rows)]
    ye = ys[-1] + 0.16
    for x in X:
        pipe(mb, [(x, 0.0, r + 0.004), (x, ye, r + 0.004)], r, fr, seg=24)
        for y in (0.04, ye * 0.5, ye - 0.04):
            bx(mb, (x - 0.045, y - 0.045, 0.0), (x + 0.045, y + 0.045, 0.005), fr, r=0.0015, seg=1)
        for k in range(rows):
            zt = zs[k] - 0.038 - 0.0065
            pipe(mb, [(x, ys[k], 2 * r), (x, ys[k], zt)], r, fr, seg=24)
            bx(mb, (x - 0.025, ys[k] - 0.115, zt), (x + 0.025, ys[k] + 0.115, zt + 0.006), fr, r=0.0015, seg=1)
            if k:
                zf = 0.203 * k - 0.038 - 0.0065
                bx(mb, (x - 0.025, ys[k] - 0.47, zf), (x + 0.025, ys[k] - 0.0212, zf + 0.006), fr, r=0.0015, seg=1)
                pipe(mb, [(x, ys[k] - 0.0212, zf - 0.13), (x, ys[k] - 0.40, zf - 0.004)], 0.0127, fr, seg=18)
        a, b = Vector((x + 0.043, 0.10, 0.10)), Vector((x + 0.043, ys[-1], zs[-1] - 0.16))
        pipe(mb, [a, b], 0.0167, fr, seg=20)
        for k in range(rows):
            f = (ys[k] - a.y) / (b.y - a.y)
            hexbolt(mb, (x + 0.043 + 0.0165, ys[k], a.z + (b.z - a.z) * f), (1, 0, 0), 0.010, "steel")
    for k in range(rows):
        for (kind, y, z) in (("s", ys[k], zs[k]), ("f", ys[k] - 0.335, 0.203 * k)):
            if (kind == "f" and k == 0) or (k, kind) in missing:
                continue
            wood(mb, (-L / 2, y, z - 0.019), (L / 2, y, z - 0.019), 0.240, 0.038, mat, seed=seed + 17 * k + (kind == "f"), rc=0.006, sag=0.0, bow=rr.uniform(-0.003, 0.003))
            for x in X:
                for dy in (-0.075, 0.075):
                    disc(mb, (x, y + dy, z - 0.0004), (0, 0, 1), 0.0095, 0.0030, "steel", seg=20, ch=0.0018)
    y = ys[-1] + 0.0435
    for a, b in zip(X[:-1], X[1:]):
        for s in (0, 1):
            pipe(mb, [(a, y + 0.03 * s, 0.12 if s else zs[-1] - 0.14), (b, y + 0.03 * s, zs[-1] - 0.14 if s else 0.12)], 0.0134, fr, seg=18)
    if rail:
        y = ys[-1] + 0.165
        for x in X:
            pipe(mb, [(x, y, 0.35), (x, y, zs[-1] + 1.03)], r, fr, seg=24)
            for z in (0.40, zs[-1] - 0.06):
                bx(mb, (x - 0.024, ys[-1] + 0.02, z - 0.02), (x + 0.024, y + 0.003, z + 0.02), fr, r=0.0015, seg=1)
        for z in (zs[-1] + 0.35, zs[-1] + 0.69, zs[-1] + 1.05):
            pipe(mb, [(-L / 2 + 0.05, y, z), (L / 2 - 0.05, y, z)], r * 0.9, fr, seg=24)
    return mb


def basket(seed=0, reach=1.20, net=0.7):
    """Tablero de básquet de muro: 1830 x 1070 con marco de ángulo, líneas pintadas, aro de 457 con placa y soportes, red rota y
    estructura de tubo hacia el muro (y = 0). Aro a 3,05 m."""
    rr = rng(seed)
    mb = MB()
    y = -reach
    W, H, z0 = 1.83, 1.07, 2.90
    bx(mb, (-W / 2, y, z0), (W / 2, y + 0.022, z0 + H), "sign_white", r=0.004, seg=2)
    for (a, b, c, d) in ((-W / 2, W / 2, z0, z0 + 0.05), (-W / 2, W / 2, z0 + H - 0.05, z0 + H), (-W / 2, -W / 2 + 0.05, z0 + 0.0502, z0 + H - 0.0502), (W / 2 - 0.05, W / 2, z0 + 0.0502, z0 + H - 0.0502),
                         (-0.305, 0.305, z0 + 0.15, z0 + 0.20), (-0.305, 0.305, z0 + 0.557, z0 + 0.607), (-0.305, -0.255, z0 + 0.2002, z0 + 0.5568), (0.255, 0.305, z0 + 0.2002, z0 + 0.5568)):
        bx(mb, (a + 0.004, y - 0.0007, c + 0.004), (b - 0.004, y + 0.001, d - 0.004), "sign_red", r=0.0003, seg=1)
    for (p, q) in (((-W / 2, z0), (W / 2, z0)), ((-W / 2, z0 + H - 0.038), (W / 2, z0 + H - 0.038)), ((-W / 2, z0 + 0.35), (W / 2, z0 + 0.35))):
        bx(mb, (p[0], y + 0.0225, p[1]), (q[0], y + 0.0265, p[1] + 0.038), "metal_paint", r=0.0012, seg=1)
        bx(mb, (p[0], y + 0.0266, p[1]), (q[0], y + 0.0605, p[1] + 0.004), "metal_paint", r=0.0012, seg=1)
    R, zr = 0.2365, 3.05
    cy = y - 0.151 - R
    tilt = _T(0, y, zr) @ _Rx(5) @ _T(0, -y, -zr)               # vencido por los que se cuelgan
    t = MB()
    with t.soft():
        t.tube([tilt @ Vector((R * math.cos(a), cy + R * math.sin(a), zr)) for a in np.linspace(0, 2 * PI, 73)], 0.0080, seg=16, mat="sign_red", caps=False)
    mb.join(t)
    t.bm.free()
    bx(mb, (-0.11, y - 0.0075, zr - 0.09), (0.11, y - 0.0015, zr + 0.03), "sign_red", r=0.0015, seg=1)
    for s in (-1, 1):
        for z in (zr - 0.07, zr + 0.012):
            hexbolt(mb, (s * 0.085, y - 0.0075, z), (0, -1, 0), 0.012, "steel")
        pipe(mb, [tilt @ Vector(p) for p in ((s * 0.07, y - 0.004, zr - 0.002), (s * 0.085, y - 0.10, zr - 0.004), (s * 0.13, cy + math.sqrt(R * R - 0.13 ** 2), zr))], 0.0080, "sign_red", bend=0.05, seg=14)
        pipe(mb, [tilt @ Vector(p) for p in ((s * 0.03, y - 0.004, zr - 0.08), (s * 0.05, cy + math.sqrt(R * R - 0.05 ** 2) + 0.006, zr - 0.006))], 0.0060, "sign_red", seg=14)
    # red: rombos anudados; se rompe del lado derecho
    n, lv = 12, 5
    nod = {}
    for j in range(lv + 1):
        rj = R * (1.0, 0.86, 0.75, 0.68, 0.66, 0.70)[j]
        for k in range(n):
            a = 2 * PI * (k + 0.5 * (j % 2)) / n
            nod[j, k] = tilt @ Vector((rj * math.cos(a), cy + rj * math.sin(a), zr - 0.012 - 0.085 * j - 0.01 * rr.uniform(0, 1) * j))
    t = MB()
    for j in range(lv):
        for k in range(n):
            for q in ((k, (k - 1) % n) if j % 2 == 0 else (k, (k + 1) % n)):
                broken = j >= 1 and (k in (0, 1, 2, 11)) and rr.random() < net
                a, b = nod[j, k], nod[j + 1, q]
                if broken:
                    if rr.random() < 0.5:
                        t.tube([a, a + (b - a) * 0.3 + Vector((0, 0, -0.03)), a + Vector((rr.uniform(-0.02, 0.02), 0, -0.13))], 0.0021, seg=8, mat="linen")
                    continue
                t.tube([a, (a + b) / 2 + Vector((0, 0, -0.006)), b], 0.0021, seg=8, mat="linen")
    mb.join(t)
    t.bm.free()
    for (x, z) in ((-0.55, z0 + 0.19), (0.55, z0 + 0.19), (-0.55, z0 + 0.90), (0.55, z0 + 0.90)):
        pipe(mb, [(x, y + 0.030, z), (x, -0.006, z)], 0.0241, "metal_paint", seg=24)
        bx(mb, (x - 0.07, -0.008, z - 0.07), (x + 0.07, 0.0, z + 0.07), "metal_paint", r=0.002, seg=1)
        for sx in (-1, 1):
            for sz in (-1, 1):
                hexbolt(mb, (x + sx * 0.05, -0.008, z + sz * 0.05), (0, -1, 0), 0.010, "steel")
        bx(mb, (x - 0.04, y + 0.0268, z - 0.03), (x + 0.04, y + 0.033, z + 0.03), "metal_paint", r=0.002, seg=1)
    for s in (-1, 1):
        pipe(mb, [(s * 0.55, y + 0.06, z0 + 0.89), (s * 0.55, -0.05, z0 + 0.21)], 0.0167, "metal_paint", seg=20)
    pipe(mb, [(-0.55, -0.35, z0 + 0.19), (0.55, -0.35, z0 + 0.90)], 0.0134, "metal_paint", seg=18)
    pipe(mb, [(-0.55, -0.32, z0 + 0.90), (0.55, -0.32, z0 + 0.19)], 0.0134, "metal_paint", seg=18)
    return mb


def scaffold(levels=2, bay=2.13, seed=0, mat="metal_paint", deck=True, rail=True, ladder=True):
    """Andamio de marcos (5 ft x 6 ft 4 in, tubo de 1.69 in): marcos con travesaños-escalera, crucetas con seguros, husillos con
    placa, plataforma de tablones y barandal. Largo (claro) en X, marcos en ±X, ancho 1,52 en Y."""
    rr = rng(seed)
    mb = MB()
    W, H, r, z0 = 1.524, 1.93, 0.0215, 0.16
    for s in (-1, 1):
        x = s * bay / 2
        for sy in (-1, 1):
            y = sy * W / 2
            bx(mb, (x - 0.075, y - 0.075, 0.0), (x + 0.075, y + 0.075, 0.006), mat, r=0.002, seg=1)
            t = MB()
            with t.soft():
                t.cyl((x, y, 0.006), (x, y, z0 + 0.03), 0.0165, seg=24, mat="galvanized")
            for q in np.arange(0.02, z0 - 0.045, 0.0085):
                t.cyl((x, y, q), (x, y, q + 0.0042), 0.0185, seg=24, mat="galvanized")
            t.cyl((x, y, z0 - 0.032), (x, y, z0 - 0.002), 0.030, seg=8, mat="galvanized")
            for a in (0, PI):
                t.tube([(x, y, z0 - 0.017), (x + 0.085 * math.cos(a + 0.6), y + 0.085 * math.sin(a + 0.6), z0 - 0.017)], 0.007, seg=14, mat="galvanized")
            mb.join(t)
            t.bm.free()
        for lv in range(levels):
            zb = z0 + lv * H
            for sy in (-1, 1):
                pipe(mb, [(x, sy * W / 2, zb), (x, sy * W / 2, zb + H - 0.004)], r, mat, seg=24)
                if lv < levels - 1:
                    pipe(mb, [(x, sy * W / 2, zb + H - 0.06), (x, sy * W / 2, zb + H + 0.06)], r + 0.0022, "galvanized", seg=24)
                pipe(mb, [(x, sy * (W / 2 - 0.30), zb + 0.12), (x, sy * (W / 2 - 0.30), zb + H - 0.045)], 0.0134, mat, seg=18)
                for zz in (zb + 0.45, zb + H - 0.45):          # seguros de cruceta
                    t = MB()
                    t.cyl((x, sy * W / 2, zz), (x - s * 0.040, sy * W / 2, zz), 0.0075, seg=16, mat="galvanized")
                    mb.join(t)
                    t.bm.free()
                for k in range(5):                            # peldaños soldados entre poste y montante interior
                    z = zb + 0.22 + k * 0.34
                    pipe(mb, [(x, sy * W / 2, z), (x, sy * (W / 2 - 0.30), z)], 0.0134, mat, seg=18, caps=False)
            for z in (zb + 0.12, zb + H - 0.045):
                pipe(mb, [(x, -W / 2, z), (x, W / 2, z)], r * 0.9, mat, seg=24, caps=False)
    for lv in range(levels):
        zb = z0 + lv * H
        for sy in (-1, 1):
            for k, (za, zc) in enumerate(((0.45, H - 0.45), (H - 0.45, 0.45))):
                o = 0.008 * (k * 2 - 1) + sy * 0.028
                a, b = Vector((-bay / 2 + 0.032, sy * W / 2 + o * 0, zb + za)), Vector((bay / 2 - 0.032, sy * W / 2 + o * 0, zb + zc))
                dy = Vector((0, sy * (0.004 + 0.018 * k), 0))
                pipe(mb, [a, (a + b) / 2 + dy, b], 0.0105, "galvanized", bend=0.5, seg=16)
            disc(mb, (0, sy * (W / 2 + 0.028), zb + H / 2), (0, sy, 0), 0.010, 0.006, "steel", seg=16, ch=0.002)
    zt = z0 + levels * H
    if deck:
        n = 6
        for k in range(n):
            y = -W / 2 + 0.135 + (W - 0.27) * k / (n - 1)
            if k == n - 1 and ladder:
                continue
            e = rr.uniform(0.10, 0.22)
            wood(mb, (-bay / 2 - e, y, zt + 0.0 - 0.0035), (bay / 2 + rr.uniform(0.10, 0.22), y, zt - 0.0035 + rr.uniform(-0.002, 0.002)), 0.225, 0.045, "wood_grey", seed=seed + k, sag=-0.006, center=True)
    if rail:
        for sx in (-1, 1):
            for sy in (-1, 1):
                pipe(mb, [(sx * bay / 2, sy * W / 2, zt - 0.05), (sx * bay / 2, sy * W / 2, zt + 1.08)], r, mat, seg=24)
        for z in (0.55, 1.05):
            for sy in (-1, 1):
                pipe(mb, [(-bay / 2 - 0.05, sy * (W / 2 + 0.035), zt + z), (bay / 2 + 0.05, sy * (W / 2 + 0.035), zt + z)], 0.0167, "galvanized", seg=20)
            pipe(mb, [(-bay / 2 - 0.035, -W / 2 - 0.05, zt + z + 0.035), (-bay / 2 - 0.035, W / 2 + 0.05, zt + z + 0.035)], 0.0167, "galvanized", seg=20)
        for sx in (-1, 1):
            for sy in (-1, 1):
                for z in (0.55, 1.05):                         # abrazaderas
                    bx(mb, (sx * bay / 2 - 0.028, sy * W / 2 + min(0, sy * 0.05) - 0.004, zt + z - 0.028), (sx * bay / 2 + 0.028, sy * W / 2 + max(0, sy * 0.05) + 0.004, zt + z + 0.028), "galvanized", r=0.008, seg=2)
                    hexbolt(mb, (sx * bay / 2, sy * (W / 2 + 0.054), zt + z), (0, sy, 0), 0.010, "steel")
    return mb


def drape_panel(mb, M, w, h, folds=9, depth=0.075, mat="fabric", seed=0, torn=0.0, hem=0.02, nv=60, thick=0.003, flare=1.12):
    """Paño colgado en pliegues (telón, cortina): w x h, z = h arriba; frunce parejo arriba y pliegues que se abren y se tuercen al
    bajar. torn 0..1: jirones en el borde inferior y rasgadura larga."""
    rr = rng(seed)
    o = nz_(off_(rr))
    nu = int(folds * 12)
    rip = rr.uniform(0.25, 0.75)

    def fn(u, v):
        z = h * (1 - v)
        k = 0.45 + 0.55 * v ** 0.6
        ph = 2 * PI * folds * (u + 0.05 * o(u * 4, 40) + 0.018 * o(u * 13, 44)) + 2.4 * o(u * 3, v * 1.6) * v + 1.1 * o(u * 9, v * 3, 4) * v
        y = depth * k * (math.sin(ph) + 0.28 * math.sin(2.3 * ph + 4 * v)) * (0.70 + 0.9 * o(u * 7, v * 0.8)) + 0.05 * o(u * 2, v * 2, 7) * v + 0.006 * o(u * 40, v * 16, 17)
        x = (u - 0.5) * w * (1 + (flare - 1) * v) + 0.35 * depth * k * math.cos(ph) * 0.9
        return (x, y, z - hem * abs(math.sin(ph * 0.5)) * v * 0.3)

    def skip(u, v):
        if torn <= 0:
            return False
        edge = 1 - torn * (0.10 + 0.26 * max(0.0, o(u * 5, 9)) + 0.10 * abs(o(u * 24, 3)))
        if v > edge:
            return True
        c = rip + 0.03 * o(v * 5, 11)
        return v > 1 - 0.75 * torn and abs(u - c) < 0.012 + 0.05 * torn * (v - (1 - 0.75 * torn)) * (1 + o(v * 14, 13))
    surf(mb, fn, nu, nv, mat, M=M, thick=thick, skip=skip)


def stage(w=11.0, d=4.6, h=0.95, seed=0, curtain_h=3.7):
    """Escenario escolar: tarima de duela sobre bastidor, frente de tableros con marco y zoclo, dos escalinatas laterales de cinco
    peldaños, boca de escena de madera con cenefa y telones rasgados que cuelgan de un riel. Frente a -Y en y = 0; fondo en y = d."""
    rr = rng(seed)
    mb = MB()
    t = MB()
    step = 0.117                                             # duela de 4 1/2 in, tramos escalonados
    n = int((d - 0.10) / step)
    gone = {(int(rr.integers(6, n - 4)), int(rr.integers(1, 4))) for _ in range(4)}
    for i in range(n + 1):
        y0 = 0.055 + i * step
        y1 = min(y0 + step - 0.0016, d)
        if y1 - y0 < 0.02:
            continue
        x, k = -w / 2 + 0.005, 0
        cut = rr.uniform(0.7, 2.2)
        while x < w / 2 - 0.006:
            x1 = min(x + cut, w / 2 - 0.005)
            if (i, k) not in gone:
                t.box((x, y0, h - 0.022 + rr.uniform(-0.0006, 0.0006)), (x1 - 0.0012, y1, h + rr.uniform(-0.0006, 0.0008)), "wood_gym", bevel=0.0012, seg=1)
            x, cut, k = x1, rr.uniform(1.4, 2.6), k + 1
    mb.join(t)
    t.bm.free()
    bx(mb, (-w / 2, d - 0.03, 0.0), (w / 2, d - 0.001, h - 0.030), "wood_grey", r=0.003, seg=1)
    for k in range(int(w / 0.55) + 1):                        # largueros bajo la duela
        x = -w / 2 + 0.05 + (w - 0.10) * k / int(w / 0.55)
        bx(mb, (x - 0.022, 0.062, h - 0.165), (x + 0.022, d - 0.031, h - 0.0235), "wood_grey", r=0.003, seg=1)
    bx(mb, (-w / 2 - 0.02, -0.030, h - 0.040), (w / 2 + 0.02, 0.0545, h + 0.0015), "wood_worn", r=0.012, seg=3)
    m = int(round(w / 1.10))
    for s in (0, 1, 2):                                       # frente (0) y costados (1, 2)
        L = w if s == 0 else d
        mm = m if s == 0 else int(round(d / 1.15))
        M = Matrix.Identity(4) if s == 0 else (_T(-w / 2, 0, 0) @ _Rz(90) @ Matrix.Scale(-1, 4, (0, 1, 0)) if False else (_T(-w / 2, d / 2, 0) @ _Rz(-90) if s == 1 else _T(w / 2, d / 2, 0) @ _Rz(90)))
        x0 = -L / 2
        bx(mb, (x0, 0.012, 0.0), (x0 + L, 0.030, h - 0.041), "wood_worn", r=0.002, seg=1, m=M)
        bx(mb, (x0, -0.006, 0.0), (x0 + L, 0.0118, 0.125), "wood_worn", r=0.004, seg=2, m=M)
        bx(mb, (x0, -0.002, h - 0.135), (x0 + L, 0.0118, h - 0.042), "wood_worn", r=0.003, seg=2, m=M)
        for k in range(mm + 1):
            c = min(max(x0 + L * k / mm, x0 + 0.045), x0 + L - 0.045)
            bx(mb, (c - 0.045, -0.002, 0.1252), (c + 0.045, 0.0118, h - 0.1352), "wood_worn", r=0.003, seg=2, m=M)
    rise = h / 5
    for s in (-1, 1):                                        # escalinatas de madera adosadas al frente
        cx = s * (w / 2 - 0.75)
        for k in range(4):
            z = rise * (k + 1)
            y1 = -0.032 - 0.29 * (3 - k)
            bx(mb, (cx - 0.52, y1 - 0.315, z - 0.030), (cx + 0.52, y1, z), "wood_worn", r=0.008, seg=3)
            bx(mb, (cx - 0.48, y1 - 0.290, z - rise + (0.0002 if k else 0.0)), (cx + 0.48, y1 - 0.270, z - 0.0302), "wood_worn", r=0.002, seg=1)
        for sx in (-1, 1):
            t = MB()
            prof = [(-0.032, 0.0), (-0.032 - 0.29 * 4, 0.0)]
            for k in range(4):
                y1 = -0.032 - 0.29 * (3 - k)
                prof += [(y1 - 0.29, rise * (k + 1) - 0.0305), (y1 - 0.0005, rise * (k + 1) - 0.0305)]
            t.plate([(a, b) for (a, b) in prof], 0.022, "wood_worn", m=frame(Vector((cx + sx * 0.49 - 0.011, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))))
            mb.join(t)
            t.bm.free()
    # boca de escena: pilastras, dintel con moldura, riel con argollas
    H = h + curtain_h
    for s in (-1, 1):
        x = s * (w / 2 - 0.20)
        bx(mb, (x - 0.19, 0.30, h + 0.001), (x + 0.19, 0.42, H + 0.40), "wood_worn", r=0.006, seg=2)
        bx(mb, (x - 0.215, 0.275, h + 0.0012), (x + 0.215, 0.445, h + 0.16), "wood_worn", r=0.008, seg=2)
        for z in (h + 0.20, ):
            bx(mb, (x - 0.13, 0.290, z), (x + 0.13, 0.2995, H + 0.30), "wood_worn", r=0.004, seg=2)
    bx(mb, (-w / 2 + 0.02, 0.29, H + 0.4005), (w / 2 - 0.02, 0.43, H + 0.62), "wood_worn", r=0.006, seg=2)
    bx(mb, (-w / 2 - 0.02, 0.25, H + 0.6205), (w / 2 + 0.02, 0.46, H + 0.68), "wood_worn", r=0.012, seg=3)
    iw = w - 0.80
    pipe(mb, [(-iw / 2, 0.62, H + 0.33), (iw / 2, 0.62, H + 0.33)], 0.021, "steel", seg=24)
    for k in range(6):
        x = -iw / 2 + 0.2 + (iw - 0.4) * k / 5
        pipe(mb, [(x, 0.62, H + 0.345), (x, 0.62, H + 0.47), (x, 0.42, H + 0.47)], 0.008, "steel", bend=0.03, seg=14)
    drape_panel(mb, _T(0, 0.50, H - 0.42), iw, 0.80, folds=int(iw * 3.4), depth=0.045, mat="vinyl", seed=seed + 1, torn=0.22, flare=1.0, nv=22)
    lw, rw = iw * 0.20, iw * 0.25
    drape_panel(mb, _T(-iw / 2 + lw / 2 + 0.04, 0.62, h + 0.02), lw, curtain_h + 0.28, folds=8, depth=0.085, mat="vinyl", seed=seed + 2, torn=0.16, nv=84, flare=1.05)
    drape_panel(mb, _T(iw / 2 - rw / 2 - 0.05, 0.62, h + 0.02), rw, curtain_h + 0.28, folds=10, depth=0.075, mat="vinyl", seed=seed + 5, torn=0.55, nv=84, flare=1.03)
    t = MB()
    for (c, ww, nn) in ((-iw / 2 + lw / 2 + 0.04, lw, 9), (iw / 2 - rw / 2 - 0.05, rw, 11)):
        for k in range(nn):
            x = c - ww / 2 + ww * k / (nn - 1)
            with t.soft():
                t.tube([(x, 0.62 + 0.030 * math.cos(a), H + 0.3255 + 0.030 * math.sin(a)) for a in np.linspace(0, 2 * PI, 25)], 0.0028, seg=8, mat="brass", caps=False)
    mb.join(t)
    t.bm.free()
    return mb


# ------------------------------------------------------------------------------------------------------------ mesas y asientos
def cinder_block(mb, M, seed=0, mat="block"):
    """Block hueco de 390 x 190 x 190 con dos celdas y esquinas despostilladas; largo en X, celdas verticales."""
    rr = rng(seed)
    L, W, H = 0.39, 0.19, 0.19
    out = rr_pts(L, W, 0.006, 3)
    cells = [[(sx * 0.091 + x, y) for (x, y) in rr_pts(0.148, 0.126, 0.014, 5)] for sx in (-1, 1)]
    import bmesh
    from mathutils.geometry import delaunay_2d_cdt
    vs = [Vector(p) for p in out] + [Vector(p) for c in cells for p in c]
    n0, n1 = len(out), len(cells[0])
    loops = [list(range(n0)), list(range(n0, n0 + n1)), list(range(n0 + n1, n0 + 2 * n1))]
    ed = [(l[i], l[(i + 1) % len(l)]) for l in loops for i in range(len(l))]
    v2, _, f2, _, _, _ = delaunay_2d_cdt(vs, ed, [], 0, 1e-7)
    ic = lambda c: any(abs(c.x - sx * 0.091) < 0.070 and abs(c.y) < 0.060 for sx in (-1, 1))
    t = MB()
    j = [(rr.uniform(-1, 1) * 0.0016) for _ in range(len(vs))]
    top = [t.bm.verts.new(M @ Vector((p.x, p.y, H + (j[i] if i < len(j) else 0) * 0.5))) for i, p in enumerate(v2)]
    bot = [t.bm.verts.new(M @ Vector((p.x, p.y, 0.0))) for p in v2]
    for f in f2:
        c = sum((v2[i] for i in f), Vector((0, 0))) / len(f)
        if ic(c) or len(f) < 3:
            continue
        t.face([top[i] for i in f], mat)
        t.face([bot[i] for i in reversed(f)], mat)
    for l in loops:
        for i in range(len(l)):
            a, b = l[i], l[(i + 1) % len(l)]
            t.face([bot[a], bot[b], top[b], top[a]] if l is loops[0] else [bot[b], bot[a], top[a], top[b]], mat)
    bmesh.ops.delete(t.bm, geom=[v for v in t.bm.verts if not v.link_faces], context="VERTS")
    mb.join(t)
    t.bm.free()


def block_bench(L=1.9, seed=0, courses=2, mat="wood_grey"):
    """Banca de campamento: dos tablones sobre pilas de block."""
    rr = rng(seed)
    mb = MB()
    for s in (-1, 1):
        for c in range(courses):
            cinder_block(mb, _T(s * (L / 2 - 0.28) + rr.uniform(-0.012, 0.012), rr.uniform(-0.01, 0.01), 0.191 * c) @ _Rz(90 + rr.uniform(-5, 5)), seed + c)
    z = 0.191 * courses + 0.0195
    for k, y in enumerate((-0.103, 0.103)):
        wood(mb, (-L / 2 + rr.uniform(-0.05, 0.05), y, z), (L / 2 + rr.uniform(-0.05, 0.05), y + rr.uniform(-0.008, 0.008), z), 0.198, 0.038, mat, seed=seed + 5 + k)
    return mb


def panel_door_leaf(mb, M, w=0.90, h=2.10, t=0.040, seed=0, mat="wood_worn", knob_hole=True):
    """Hoja de puerta entablerada de salón: largueros, peinazos y seis tableros rehundidos por ambas caras. Local: 0..w x 0..h, y 0..t."""
    rr = rng(seed)
    s, rl = 0.115, [0.0, 0.24, 0.0, 0.0]
    rows = [(0.24, 0.80), (0.92, 1.42), (1.54, h - 0.12)]
    cx = w / 2
    q = MB()
    q.box((0, 0, 0), (s, t, h), mat, bevel=0.003, seg=2)
    q.box((w - s, 0, 0), (w, t, h), mat, bevel=0.003, seg=2)
    z = 0.0
    for (a, b) in rows + [(h, h)]:
        q.box((s + 0.0003, 0.0003, z), (w - s - 0.0003, t - 0.0003, a), mat, bevel=0.003, seg=2)
        z = b
    for (a, b) in rows:
        q.box((cx - 0.05, 0.0005, a + 0.0003), (cx + 0.05, t - 0.0005, b - 0.0003), mat, bevel=0.003, seg=2)
        for (x0, x1) in ((s, cx - 0.05), (cx + 0.05, w - s)):
            q.box((x0 + 0.0003, 0.012, a + 0.0003), (x1 - 0.0003, t - 0.012, b - 0.0003), mat)
            q.box((x0 + 0.030, 0.005, a + 0.030), (x1 - 0.030, t - 0.005, b - 0.030), mat, bevel=0.0065, seg=2)
    mb.join(q, M)
    q.bm.free()
    if knob_hole:
        for (y, sg) in ((-0.0002, -1), (t + 0.0002, 1)):
            disc(mb, M @ Vector((w - 0.058, y, 1.0)), M.to_3x3() @ Vector((0, sg, 0)), 0.029, 0.0025, "brass", seg=28, ch=0.0012)
            disc(mb, M @ Vector((w - 0.058, y + sg * 0.0024, 1.0)), M.to_3x3() @ Vector((0, sg, 0)), 0.013, 0.0006, "rubber", seg=20, ch=0.0002)


def door_table(seed=0, base="trestle", mat="wood_worn"):
    """Mesa de comedor improvisada: una puerta de salón acostada sobre burros de 2 x 4 o sobre dos tambos."""
    rr = rng(seed)
    mb = MB()
    if base == "drums":
        from .port import drum
        for s in (-1, 1):
            d = drum(seed=seed + s + 3)
            mb.join(d, _T(s * 0.62, 0, 0) @ _Rz(rr.uniform(0, 360)))
            d.bm.free()
        z = 0.879
    else:
        z = 0.735
        for s in (-1, 1):
            x = s * 0.68
            wood(mb, (x, -0.43, z - 0.045), (x, 0.43, z - 0.045), 0.038, 0.089, "wood_grey", seed=seed + 1 + s)
            for sy in (-1, 1):
                for sx in (-1, 1):
                    a, b = Vector((x + sx * 0.040, sy * 0.33, z - 0.012)), Vector((x + sx * 0.215, sy * 0.40, 0.0))
                    wood(mb, a, b, 0.089, 0.038, "wood_grey", up=(sx, 0, 0.25), seed=seed + 9 + sx + 3 * sy, cut1=(Vector((0, 0, 0.0)), Vector((0, 0, -1))))
                    cl.nail(mb, a + Vector((sx * 0.022, 0, -0.03)), (sx, 0, 0.2), r=0.0045, mat="steel", seg=14)
                f = 0.62
                yy = sy * (0.33 + 0.07 * f)
                wood(mb, (x - 0.175, yy + sy * 0.066, z * (1 - f)), (x + 0.175, yy + sy * 0.066, z * (1 - f)), 0.019, 0.089, "wood_grey", seed=seed + 40 + sy)
    panel_door_leaf(mb, _T(1.05, -0.45, z) @ _Rz(90) @ _Rx(90) @ _T(0, -0.040, 0) if False else frame(Vector((-1.05, -0.45, z)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))), 0.90, 2.10, 0.040, seed, mat)
    mb.top = z + 0.040
    return mb


# ------------------------------------------------------------------------------------------------------------ cierres y barricadas
def window_boards(w, h, seed=0, gap=0.28, mat="wood_grey", slit=None, over=0.14, frame_t=0.0):
    """Tapiado de una ventana w x h (z = 0 en el antepecho): tablas de distinto ancho clavadas al muro con clavos a la vista,
    chuecas, con huecos; slit = (z0, z1) deja una aspillera. Cara del muro en y = 0, tablas hacia -Y; dos polines verticales detrás."""
    rr = rng(seed)
    mb = MB()
    xs = [-w / 2 - over * 0.45, w / 2 + over * 0.45]
    if w > 1.6:
        xs.insert(1, rr.uniform(-0.15, 0.15))
    for k, x in enumerate(xs):
        wood(mb, (x, -0.020, -over * 0.6), (x, -0.020, h + over * 0.6), 0.089, 0.038, mat, up=(0, -1, 0), seed=seed + 100 + k)
    z = -0.05
    k = 0
    while z < h:
        bw = float(rr.choice([0.14, 0.18, 0.225, 0.24]))
        zc = z + bw / 2
        if slit and z + bw > slit[0]:
            bw = slit[0] - z                                  # tabla cortada al filo de la aspillera
            zc = z + bw / 2
            z_next, slit = slit[1], None
            if bw < 0.07:
                z = z_next
                continue
        else:
            z_next = None
        a = rr.uniform(-1, 1) * 0.022 * (2.5 if rr.random() < 0.18 else 1.0)
        L0, L1 = -w / 2 - over * rr.uniform(0.6, 1.25), w / 2 + over * rr.uniform(0.6, 1.25)
        yb = -0.039 - 0.0135 - (0.026 if rr.random() < 0.12 else 0.0)
        jag = 0.0
        if rr.random() < 0.16:
            L1, jag = rr.uniform(0.1, 0.35) * w, 0.12
        wood(mb, (L0, yb, zc - a), (L1, yb, zc + a), bw, 0.025, mat if rr.random() < 0.75 else "wood", up=(0, -1, 0), seed=seed + k, bow=rr.uniform(-0.004, 0.004), jag1=jag)
        for x in xs:
            if L0 + 0.02 < x < L1 - 0.02:
                for dz in (-bw * 0.28, bw * 0.28):
                    cl.nail(mb, (x + rr.uniform(-0.02, 0.02), yb - 0.0125, zc + a * (2 * x / w) + dz), (0, -1, 0), r=0.0046, mat="metal_rust", seg=12, pop=0.006 if rr.random() < 0.15 else 0.0)
        z = z_next if z_next else z + bw + (rr.uniform(0.004, 0.03) if rr.random() > gap else rr.uniform(0.05, 0.12))
        k += 1
    return mb


def steel_plates(w, h, seed=0, slit=(0.95, 1.10), mat="metal_rust"):
    """Blindaje de ventana: hojas de placa de 5 mm traslapadas, soldadas y atornilladas, con impactos y aspillera. Muro en y = 0."""
    rr = rng(seed)
    mb = MB()
    n = 2 if w < 2.0 else 3
    for k in range(n):
        x0 = -w / 2 - 0.10 + (w + 0.20) * k / n - (0.05 if k else 0)
        x1 = -w / 2 - 0.10 + (w + 0.20) * (k + 1) / n
        y = -0.0055 * (1 + k % 2)
        parts = [(-0.10, h + 0.08)] if not slit else [(-0.10, slit[0]), (slit[1], h + 0.08)]
        for (a, b) in parts:
            bx(mb, (x0, y - 0.005, a + rr.uniform(-0.012, 0.012) * (a < 0)), (x1, y, b + rr.uniform(-0.02, 0.02) * (b > h)), mat, r=0.0012, seg=1)
            for x in (x0 + 0.05, x1 - 0.05):
                for q in np.linspace(a + 0.06, b - 0.06, max(2, int((b - a) / 0.40) + 1)):
                    hexbolt(mb, (x, y - 0.005, q), (0, -1, 0), 0.013, "steel")
            for _ in range(int(rr.integers(1, 5))):            # impactos: cráter con labio
                p = (rr.uniform(x0 + 0.12, x1 - 0.12), y - 0.0048, rr.uniform(a + 0.10, b - 0.10))
                lathe(mb, [(0.0, 0.0004), (0.004, 0.0006), (0.0065, 0.0022), (0.0095, 0.0026), (0.014, 0.0008), (0.019, 0.0)], "steel", frame(Vector(p), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))), seg=20)
    if slit:
        for z in slit:
            bx(mb, (-w / 2 - 0.10, -0.040, z - 0.02), (w / 2 + 0.10, -0.0165, z + 0.02), mat, r=0.002, seg=1)
    return mb


def bar_gate(w=2.4, h=2.3, seed=0, leaves=2, open_deg=(0, 0), plate=0.95, mat="metal_paint", spikes=True, chain=True):
    """Reja de acero soldada: marco de tubo cuadrado de 2 in, barrotes redondos de 3/4 in, travesaños, placa ciega abajo, bisagras de
    gota, pasador con cadena y candado. Vano centrado en x, marco en y = 0..0,05; abre hacia +Y."""
    from .port import chain as _chain
    rr = rng(seed)
    mb = MB()
    T = 0.0508
    lw = w / leaves
    for i in range(leaves):
        s = -1 if i == 0 else 1
        hx = s * (w / 2 - 0.012)
        M = _T(hx, T / 2, 0) @ _Rz(-s * open_deg[i % len(open_deg)]) @ _T(0, -T / 2, 0)
        L = lw - 0.018
        X = (lambda u, s=s: -s * u)
        q = MB()
        for u in (0.0, L - T):
            a, b = sorted((X(u), X(u + T)))
            q.box((a, 0, 0.06), (b, T, h), mat, bevel=0.004, seg=2)
        for z in (0.06, plate, h - T):
            a, b = sorted((X(T), X(L - T)))
            q.box((a, 0.0004, z), (b, T - 0.0004, z + T), mat, bevel=0.004, seg=2)
        mb.join(q, M)
        q.bm.free()
        n = int((L - 2 * T) / 0.115)
        for k in range(1, n + 1):
            x = X(T + (L - 2 * T) * k / (n + 1))
            top = h + 0.16 if spikes else h - 0.01
            bend = rr.uniform(0.02, 0.06) if rr.random() < 0.12 else 0.0
            pts = [M @ Vector((x, T / 2, plate + 0.02)), M @ Vector((x + bend, T / 2 - bend, (plate + h) / 2)), M @ Vector((x, T / 2, top))]
            pipe(mb, pts if bend else [pts[0], pts[2]], 0.0095, mat, bend=0.3, seg=18, caps=not spikes)
            if spikes:
                p = M @ Vector((x, T / 2, top))
                t = MB()
                t.cyl(p, p + Vector((0, 0, 0.055)), 0.0135, seg=18, mat=mat, r1=0.0012)
                mb.join(t)
                t.bm.free()
        a, b = sorted((X(T * 0.6), X(L - T * 0.6)))
        bx(mb, (a, -0.0045, 0.075), (b, -0.0005, plate + 0.03), mat, r=0.001, seg=1, m=M)
        o = nz_(off_(rr))
        for k in range(4):                                    # cordones y tornillos de la placa
            for u in (0.03, L - 0.03):
                hexbolt(mb, M @ Vector((X(u), -0.0045, 0.16 + k * (plate - 0.2) / 3)), M.to_3x3() @ Vector((0, -1, 0)), 0.010, "steel")
        for z in (0.30, h - 0.32):                            # bisagras
            t = MB()
            for k in range(2):
                t.cyl((hx + s * 0.008, T / 2, z + k * 0.062), (hx + s * 0.008, T / 2, z + k * 0.062 + 0.060), 0.0135, seg=24, mat=mat)
            t.cyl((hx + s * 0.008, T / 2, z + 0.122), (hx + s * 0.008, T / 2, z + 0.130), 0.0095, seg=20, mat="steel")
            mb.join(t)
            t.bm.free()
    if chain and leaves == 2:
        pts = [Vector((0.052 * math.cos(a) * 1.25, T / 2 + 0.052 * math.sin(a), 1.12 + 0.03 * math.sin(a + 1.2) * 0.6)) for a in np.linspace(-PI / 2 + 0.25, 1.5 * PI - 0.25, 26)]
        _chain(mb, pts, link=0.036, wire=0.0052, mat="galvanized")
        padlock(mb, _T(0, -0.052, 1.045), 1.0)
    return mb


def scrap_wall(L=3.0, h=2.2, seed=0, posts=True, mat="mix", front="pallet"):
    """Barricada de lámina: polines clavados, dos largueros, hojas de lámina ondulada de distinta altura traslapadas y torcidas, una
    refuerzo por el frente, puntales atrás. Frente a -Y.
    front: pallet (tarima recargada) | none | boards (tablas clavadas cruzadas) | plate (placa oxidada atornillada) | door (hoja de puerta
    acostada) | low (lámina acostada al pie) | bare (medio tramo sin lámina, con tablas espaciadas)."""
    rr = rng(seed)
    mb = MB()
    n = max(2, int(round(L / 1.5)) + 1)
    for k in range(n):
        x = -L / 2 + 0.06 + (L - 0.12) * k / (n - 1)
        wood(mb, (x, 0.055, 0.0), (x + rr.uniform(-0.03, 0.03), 0.055, h - rr.uniform(0.0, 0.25)), 0.089, 0.089, "wood_grey", up=(0, -1, 0), seed=seed + k)
        if posts:
            wood(mb, (x, 0.10, h * 0.66), (x + rr.uniform(-0.08, 0.08), 0.10 + h * 0.42, 0.02), 0.089, 0.038, "wood_grey", up=(1, 0, 0), seed=seed + 30 + k)
            wood(mb, (x - 0.02, 0.10 + h * 0.42 + 0.03, 0.03), (x + 0.02 + 0.3, 0.10 + h * 0.42 + 0.03, 0.03), 0.10, 0.06, "wood_grey", seed=seed + 60 + k)
    for z in (0.35, h * 0.72):
        wood(mb, (-L / 2, -0.010, z), (L / 2, -0.010, z + rr.uniform(-0.04, 0.04)), 0.089, 0.038, "wood_grey", up=(0, -1, 0), seed=seed + int(z * 100))
    x, k = -L / 2 - 0.05, 0
    xe = L / 2 - 0.15 if front != "bare" else -0.15
    while x < xe:
        w = min(rr.uniform(0.68, 0.86), L / 2 + 0.08 - x)
        H = h * rr.uniform(0.86, 1.08)
        rot = rr.uniform(-2.2, 2.2)
        sheet(mb, _T(x, -0.044 - 0.012 * (k % 2), 0.0) @ _Ry(rot), w, 0.02 + rr.uniform(0, 0.05), H, mat if mat != "mix" else ("roof_metal", "galvanized", "roof_metal_light", "locker_grey", "metal_rust", "galvanized", "locker_green", "roof_metal")[int(rr.integers(8))], bend=0.022, seed=seed + 11 * k, screws=(0.35, h * 0.72), nz=16)
        x += w - rr.uniform(0.06, 0.11)
        k += 1

    def tabla(a, b, w=0.18, y=-0.082, sd=0, m="wood_grey"):
        wood(mb, (a[0], y, a[1]), (b[0], y, b[1]), w, 0.024, m, up=(0, -1, 0), seed=seed + 200 + sd, jag1=0.10 if rr.random() < 0.3 else 0.0)
        d = (Vector((b[0], 0, b[1])) - Vector((a[0], 0, a[1])))
        for f in (0.05, 0.5, 0.93):
            for o in (-0.22, 0.22):
                cl.nail(mb, (a[0] + d.x * f, y - 0.012, a[1] + d.z * f + o * w), (0, -1, 0), r=0.0046, mat="metal_rust", seg=12, pop=0.0)
    if front == "pallet":
        from .farm import pallet
        p = pallet(seed=seed + 2)
        mb.join(p, _T(rr.uniform(-L / 4, L / 4), -0.085, 0.51) @ _Rx(83))
        p.bm.free()
    elif front == "boards":
        a = rr.uniform(-0.9, 0.0)
        tabla((a, 0.45), (a + 1.25, h * 0.80), sd=1)
        tabla((a + 1.20, 0.42), (a + 0.05, h * 0.78), y=-0.107, sd=2, m="wood")
        tabla((-L / 2 + 0.1, h * 0.52), (a + 0.35, h * 0.50), 0.14, -0.132, sd=3)
    elif front == "plate":
        w, z0, a = rr.uniform(0.9, 1.15), rr.uniform(0.35, 0.6), rr.uniform(-1.2, 0.2)
        M = _T(a, -0.078, z0) @ _Ry(rr.uniform(-4, 4))
        bx(mb, (0, -0.004, 0), (w, 0.0, 0.92), "metal_rust", r=0.0015, seg=1, m=M)
        for u in (0.05, w / 2, w - 0.05):
            for v in (0.05, 0.87):
                hexbolt(mb, M @ Vector((u, -0.004, v)), (0, -1, 0), 0.016)
    elif front == "door":
        panel_door_leaf(mb, _T(-1.05 + rr.uniform(-0.2, 0.2), -0.135, 0.92) @ _Rx(-7) @ _Ry(90), 0.90, 2.05, seed=seed)
        for x in (-0.75, 0.75):
            wood(mb, (x, -0.175, 0.30), (x, -0.075, 1.25), 0.085, 0.022, "wood", up=(0, -1, 0), seed=seed + 300 + int(x > 0))
    elif front == "low":
        sheet(mb, _T(L * 0.42, -0.098, 0.03) @ _Ry(-90 + rr.uniform(-1.5, 1.5)), 0.82, 0.0, L * 0.84, "metal_rust" if seed % 2 else "galvanized", bend=0.018, seed=seed + 77, nz=22, screws=(0.4, L * 0.6))
    elif front == "bare":
        z = 0.12
        q = 0
        while z < h - 0.05:
            w = float(rr.choice([0.14, 0.18, 0.225]))
            tabla((-0.35 + rr.uniform(-0.15, 0.1), z + w / 2), (L / 2 + rr.uniform(0.0, 0.10), z + w / 2 + rr.uniform(-0.05, 0.05)), w, -0.070 if q % 2 else -0.0455, sd=20 + q, m="wood_grey" if rr.random() < 0.7 else "wood")
            z += w + rr.uniform(0.03, 0.11)
            q += 1
    return mb


# ------------------------------------------------------------------------------------------------------------ lonas y tiendas
def _guy(mb, a, b, mat="linen", r=0.0032):
    from .municion import rope
    a, b = Vector(a), Vector(b)
    m = (a + b) / 2 - Vector((0, 0, (a - b).length * 0.012))
    rope(mb, [a.lerp(m, k / 4) for k in range(4)] + [m.lerp(b, k / 4) for k in range(5)], r, mat=mat)


def tarp(mb, P, sag=0.22, mat="canvas", seed=0, nu=64, nv=64, guys=(), eyelets=True, patches=1, M=None):
    """Lona tendida entre cuatro esquinas P = [a, b, c, d] (a-b borde bajo u, d-c borde opuesto): cuelga en catenaria, las orillas
    se meten entre ojillos y salen pliegues de tensión desde las esquinas. guys: puntos de amarre, uno por esquina (o None)."""
    rr = rng(seed)
    o = nz_(off_(rr))
    P = [Vector(p) for p in P]
    pc = [(rr.uniform(0.2, 0.7), rr.uniform(0.2, 0.7), rr.uniform(0.08, 0.16), rr.uniform(0.08, 0.14)) for _ in range(patches)]

    def fn(u, v):
        p = (P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v
        s = 16 * u * (1 - u) * v * (1 - v)
        c = (P[0] + P[1] + P[2] + P[3]) / 4
        e = (abs(2 * u - 1) ** 6 * 4 * v * (1 - v) + abs(2 * v - 1) ** 6 * 4 * u * (1 - u)) * 0.055      # orilla que se mete
        p = p + (c - p) * e
        z = -sag * (s ** 0.8) * (1 + 0.35 * o(u * 2.2, v * 2.2))
        for (cu, cv) in ((0, 0), (1, 0), (1, 1), (0, 1)):      # pliegues radiales de tensión
            du, dv = abs(u - cu), abs(v - cv)
            r = math.hypot(du, dv)
            if 0.005 < r < 0.75:
                z += 0.017 * math.sin(13 * math.atan2(dv, du) + 2 * o(r * 4, cu * 7 + cv * 3)) * math.exp(-r * 3.2) * min(1, r * 9)
        z += 0.010 * o(u * 9, v * 9, 3) + 0.004 * o(u * 24, v * 24, 5)
        return (p.x, p.y, p.z + z)
    surf(mb, fn, nu, nv, mat, M=M, thick=0.0022)
    for (cu, cv, du, dv) in pc:                               # parche cosido
        def pf(u, v):
            a, b = cu + du * u + 0.01 * o(v * 3, 1), cv + dv * v + 0.01 * o(u * 3, 2)
            q = Vector(fn(a, b))
            k = 0.0016 + 0.0016 * min(1.0, min(u, 1 - u, v, 1 - v) * 14)
            return (q.x, q.y, q.z + k)
        surf(mb, pf, 14, 14, "wool_blue" if rr.random() < 0.5 else "burlap", M=M, thick=0.0012)
    if eyelets:
        for (u, v) in [(a, b) for a in (0.012, 0.25, 0.5, 0.75, 0.988) for b in (0.012, 0.988)] + [(a, b) for a in (0.012, 0.988) for b in (0.25, 0.5, 0.75)]:
            p = Vector(fn(u, v))
            e = 0.01
            n = (Vector(fn(min(u + e, 1), v)) - Vector(fn(max(u - e, 0), v))).cross(Vector(fn(u, min(v + e, 1))) - Vector(fn(u, max(v - e, 0)))).normalized()
            q = frame(p + n * 0.0004, n.orthogonal().normalized(), n.cross(n.orthogonal().normalized()), n)
            lathe(mb, [(0.0065, 0.0), (0.0075, 0.0014), (0.0115, 0.0014), (0.0125, 0.0)], "brass", (M @ q) if M else q, seg=20)
    for k, g in enumerate(guys):
        if g is None:
            continue
        u, v = ((0.012, 0.012), (0.988, 0.012), (0.988, 0.988), (0.012, 0.988))[k % 4]
        a = Vector(fn(u, v))
        g = Vector(g)
        _guy(mb, M @ a if M else a, M @ g if M else g)
    return fn


def patched_tent(L=2.5, W=1.9, H=1.45, seed=0, mat="canvas", floor_anchor="block", open_front=True):
    """Tienda de cumbrera remendada: dos horcones y cumbrera de palo, lona que cuelga entre ellos y se abre abajo, frente con faldones
    recogidos, fondo cerrado, parches cosidos, amarres a blocks (piso de duela) o estacas. Entrada a -Y; largo en Y."""
    from .farm import log_post
    rr = rng(seed)
    o = nz_(off_(rr))
    mb = MB()
    for y in (-L / 2 + 0.02, L / 2 - 0.02):
        log_post(mb, (0, y, 0.0), (rr.uniform(-0.02, 0.02), y, H - 0.010), 0.021, 0.018, "wood_grey", rng(seed + int(y * 10) + 50), crook=0.006)
    log_post(mb, (0, -L / 2 - 0.09, H + 0.006), (0, L / 2 + 0.09, H + 0.010), 0.019, 0.017, "wood_grey", rng(seed + 77), crook=0.008)
    sg = 0.055

    def side(s):
        def fn(u, v):                                         # u a lo largo (Y), v de cumbrera a piso
            y = -L / 2 + L * u
            z = H + 0.0275 - (H + 0.0275 - 0.012) * v
            sagr = sg * 4 * u * (1 - u) * (1 - v)
            belly = 0.105 * math.sin(PI * v) * (0.55 + 0.45 * math.sin(PI * u)) * (1 + 0.6 * o(u * 2.5, v * 2, s))
            x = 0.012 + (W / 2 - 0.012) * v ** 0.93 - belly
            pl = 0.0
            for cu in (0.0, 0.5, 1.0):                         # tensiones hacia los amarres bajos
                d = math.hypot((u - cu) * 1.5, 1 - v)
                pl += 0.026 * math.sin(11 * math.atan2(1 - v, u - cu + 1e-5) + 3 * o(d * 3, cu * 5, s)) * math.exp(-d * 2.6) * min(1, d * 8)
            x += pl + 0.022 * o(u * 6, v * 5, 3 + s) + 0.007 * o(u * 17, v * 15, 5 + s) + 0.012 * math.sin(u * 40 + 5 * o(u * 3, v * 3, 8)) * v ** 2 * max(0.0, 0.3 + o(u * 4, v * 3, 12))
            x = max(x, 0.006)
            if v > 0.93:
                x += (v - 0.93) / 0.07 * 0.045 * (0.6 + o(u * 7, 4 + s))
            return (s * x, y + 0.012 * o(u * 3, v * 4, 9 + s) * (1 - abs(2 * u - 1)), max(z - sagr, 0.010 + 0.004 * o(u * 20, 1, s)))
        return fn
    for s in (-1, 1):
        f = side(s)
        surf(mb, f, 70, 44, mat, thick=0.0022 * -s)
        for _ in range(int(rr.integers(1, 3))):
            cu, cv, du, dv = rr.uniform(0.12, 0.7), rr.uniform(0.2, 0.6), rr.uniform(0.09, 0.17), rr.uniform(0.12, 0.2)

            def pf(u, v, f=f, s=s):
                p = Vector(f(cu + du * u, cv + dv * v))
                k = 0.0022 + 0.0014 * min(1.0, min(u, 1 - u, v, 1 - v) * 12)
                n = Vector((s * 0.80, 0, 0.60))
                return p + n * k
            surf(mb, pf, 14, 14, str(rr.choice(["wool_blue", "burlap", "geotextile"])), thick=0.0012 * -s)
            t = MB()
            for k in range(44):                               # puntadas del parche
                q = k / 44 * 4
                e, g = int(q), q % 1
                uv = ((g, 0.045), (0.955, g), (1 - g, 0.955), (0.045, 1 - g))[e]
                p = pf(*uv)
                pb = pf(min(uv[0] + 0.03, 1.0), min(uv[1] + 0.03, 1.0))
                n = Vector((s * 0.80, 0, 0.60)) * 0.0012
                t.tube([p + n * 0.2, (p + pb) / 2 + n, pb + n * 0.2], 0.0007, seg=5, mat="linen", caps=False)
            mb.join(t)
            t.bm.free()
    A, B = side(-1), side(1)

    def back(u, v):
        a, b = Vector(A(1.0, v)), Vector(B(1.0, v))
        p = a.lerp(b, u)
        return (p.x, L / 2 - 0.004 + 0.035 * math.sin(PI * u) * math.sin(PI * v) * (1 + o(u * 3, v * 3, 21)) + 0.006 * o(u * 12, v * 12, 23), p.z)
    surf(mb, back, 44, 40, mat, thick=-0.0022)
    for s in (-1, 1):                                        # faldón recogido y amarrado al horcón
        f = A if s < 0 else B

        def flap(u, v, f=f, s=s):
            e = Vector(f(0.0, v))
            k = 0.36 if open_front else 0.98
            x = e.x * (1 - (1 - k * (0.35 + 0.65 * v)) * 0 - u * (0.42 + 0.20 * math.sin(PI * min(1, v * 1.1))))
            y = -L / 2 - 0.004 - 0.030 * math.sin(u * PI * 3.5 + 1.2 * o(v * 3, s, 31)) * min(1, u * 4) * (0.4 + 0.6 * v) - 0.02 * u
            return (x, y, e.z)
        surf(mb, flap, 36, 40, mat, thick=0.0022 * s)
    for s in (-1, 1):
        f = A if s < 0 else B
        for u in (0.02, 0.5, 0.98):
            p = Vector(f(u, 0.955))
            q = Vector((s * (W / 2 + 0.32), p.y + (u - 0.5) * 0.25, 0.10 if floor_anchor == "block" else 0.02))
            _guy(mb, p + Vector((s * 0.003, 0, 0.004)), q, r=0.0026)
            if floor_anchor == "block":
                cinder_block(mb, _T(q.x + s * 0.03, q.y, 0.0) @ _Rz(rr.uniform(-20, 20) + 90), seed + int(u * 9), )
            else:
                wood(mb, (q.x + s * 0.03, q.y, 0.13), (q.x - s * 0.03, q.y, -0.10), 0.030, 0.030, "wood_grey", up=(0, 1, 0), seed=seed + int(u * 7))
    for sy in (-1, 1):
        _guy(mb, (0, sy * (L / 2 + 0.07), H + 0.01), (0.0, sy * (L / 2 + 0.95), 0.11), r=0.0030)
        cinder_block(mb, _T(0, sy * (L / 2 + 0.98), 0) @ _Rz(rr.uniform(-15, 15)), seed + 70 + sy)
    return mb


def tin_alarm(p0, p1, n=9, seed=0, sag=0.06):
    """Alarma de latas: cordel con latas vacías perforadas colgadas de alambre."""
    from .municion import rope
    from .store import can
    rr = rng(seed)
    mb = MB()
    a, b = Vector(p0), Vector(p1)
    f = lambda k: a.lerp(b, k) - Vector((0, 0, sag * 4 * k * (1 - k)))
    rope(mb, [f(k / 24) for k in range(25)], 0.0022, mat="linen")
    d = (b - a).normalized()
    yaw = math.degrees(math.atan2(d.y, d.x))
    for k in range(n):
        q = (k + 0.5 + rr.uniform(-0.3, 0.3)) / n
        p = f(q)
        dr = rr.uniform(0.05, 0.13)
        c = can(R=0.0365, H=0.108, label=str(rr.choice(["sign_red", "sign_green", "steel", "sign_blue"])), seg=24)
        mb.join(c, _T(p.x, p.y, p.z - dr - 0.108) @ _Rz(yaw + rr.uniform(-60, 60)) @ _Ry(rr.uniform(-9, 9)))
        c.bm.free()
        t = MB()
        t.tube([p + Vector((0, 0, 0.002)), p - Vector((0.002, 0, dr * 0.5)), p - Vector((0, 0, dr + 0.002))], 0.0009, seg=8, mat="galvanized")
        mb.join(t)
        t.bm.free()
    return mb


def solar_panel(seed=0, tilt=24, cracked=False):
    """Panel solar de 60 celdas (1650 x 992 x 35): marco de aluminio, celdas con buses, vidrio, caja de conexión y bastidor de ángulo
    con dos patas. Mira hacia -Y; apoyado en z = 0."""
    rr = rng(seed)
    mb = MB()
    W, H, T = 0.992, 1.650, 0.035
    M = _T(0, 0, 0.27) @ _Rx(tilt)
    q = MB()
    q.sweep([(0, 0), (0.0, T), (-0.011, T), (-0.011, T - 0.003), (-0.003, T - 0.004), (-0.003, 0.002), (-0.028, 0.002), (-0.028, 0.0)],
            [(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, H, 0), (-W / 2, H, 0)], "aluminium", closed_path=True, normal=(0, 0, 1))
    zg = T - 0.0045
    q.box((-W / 2 + 0.004, 0.004, zg - 0.004), (W / 2 - 0.004, H - 0.004, zg), "sign_white")
    cw, ch = (W - 0.042) / 6, (H - 0.042) / 10
    for i in range(6):
        for j in range(10):
            x0, y0 = -W / 2 + 0.021 + i * cw + 0.0012, 0.021 + j * ch + 0.0012
            x1, y1 = x0 + cw - 0.0024, y0 + ch - 0.0024
            c = 0.009
            q.poly([(a, b, zg + 0.0005) for (a, b) in ((x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c))], "rack_blue")
        for b in (0.25, 0.5, 0.75):
            x = -W / 2 + 0.021 + (i + b) * cw
            q.box((x - 0.0008, 0.022, zg + 0.0006), (x + 0.0008, H - 0.022, zg + 0.0010), "aluminium")
    q.box((-0.055, H * 0.80, zg - 0.030), (0.055, H * 0.80 + 0.09, zg - 0.0045), "plastic", bevel=0.004, seg=2)
    mb.join(q, M)
    q.bm.free()
    for s in (-1, 1):
        x = s * 0.32
        a, b = M @ Vector((x, 0.10, -0.002)), M @ Vector((x, H - 0.12, -0.002))
        from .escuela_mob import _angle
        _angle(mb, a, b, 0.038, 0.004, "galvanized", (s, 0, 0), M.to_3x3() @ Vector((0, 0, -1)))
        _angle(mb, (x, a.y, 0.0), (x, a.y, a.z - 0.002), 0.038, 0.004, "galvanized", (s, 0, 0), (0, 1, 0))
        _angle(mb, (x, b.y, 0.0), (x, b.y, b.z - 0.006), 0.038, 0.004, "galvanized", (s, 0, 0), (0, -1, 0))
        _angle(mb, (x + s * 0.005, a.y - 0.02, 0.03), (x + s * 0.005, b.y + 0.02, 0.03), 0.038, 0.004, "galvanized", (s, 0, 0), (0, 0, 1))
        for y in (a.y, b.y):
            cinder_block(mb, _T(x, y + (0.0), 0.0) @ _Rz(90) @ _T(0, -s * 0.13, 0), seed + int(y * 5))
    return mb
