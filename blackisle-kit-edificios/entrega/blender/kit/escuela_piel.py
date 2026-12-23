"""escuela_piel.py — ajustes de la serie de asentamientos sobre piezas de módulos compartidos (que no se tocan: dan forma a los 13
modelos cerrados) y piezas de patio: juntas con tierra, hierba de junta. Metros; z hacia arriba."""
import math

import numpy as np
from mathutils import Matrix, Vector

from . import escuela_mob as em
from .common import MB, rng
from .escuela import _Rz, _T, bx

PI = math.pi


def remap(mb, d):
    """Cambia materiales por nombre: d = {viejo: nuevo}."""
    k = {i: mb.mi(d[m]) for i, m in enumerate(list(mb.mats)) if m in d}
    for f in mb.bm.faces:
        if f.material_index in k:
            f.material_index = k[f.material_index]
    return mb


def espejo(mb, x=0.0):
    """Refleja en X respecto de x y repone el sentido de las caras."""
    for v in mb.bm.verts:
        v.co.x = 2 * x - v.co.x
    for f in list(mb.bm.faces):
        f.normal_flip()
    return mb


def cabinet(seed=0, mat="locker_grey", w=0.91, d=0.46, h=1.83, ajar=(0, 0)):
    """Gabinete de lámina de dos puertas (36 x 18 x 72 in): cuerpo con cantos doblados, zoclo remetido, cuatro entrepaños con ceja,
    puertas de charola con persianas, jaladera embutida y bisagras. ajar: grados abiertos de cada hoja. Frente a -Y."""
    rr = rng(seed)
    mb = MB()
    t, yf = 0.0012, -d / 2 + 0.020
    z0 = 0.075
    bx(mb, (-w / 2 + 0.03, -d / 2 + 0.05, 0.0), (w / 2 - 0.03, d / 2 - 0.02, z0 - 0.0005), mat, r=0.003, seg=2)
    for s in (-1, 1):
        x = s * w / 2
        a, b = sorted((x, x - s * 0.0024))
        bx(mb, (a, yf, z0), (b, d / 2, h - 0.0245), mat, r=0.0010, seg=2)
        a, b = sorted((x - s * 0.0025, x - s * 0.022))
        bx(mb, (a, yf, z0 + 0.0245), (b, yf + 0.0024, h - 0.0250), mat, r=0.0010, seg=2)
    bx(mb, (-w / 2 + 0.0025, d / 2 - 0.0024, z0 + 0.0245), (w / 2 - 0.0025, d / 2, h - 0.0250), mat, r=0.0008, seg=1)
    bx(mb, (-w / 2, yf, z0), (w / 2, d / 2, z0 + 0.024), mat, r=0.0030, seg=3)
    bx(mb, (-w / 2, yf - 0.004, h - 0.024), (w / 2, d / 2, h), mat, r=0.0045, seg=4)
    for k in range(1, 5):
        z = z0 + (h - z0) * k / 5 + 0.01
        bx(mb, (-w / 2 + 0.0030, yf + 0.030, z), (w / 2 - 0.0030, d / 2 - 0.0030, z + 0.018), mat, r=0.0025, seg=2)
    wd, hd = w / 2 - 0.0045, h - z0 - 0.053
    for s in (-1, 1):
        q = em.locker_door(wd, hd, seed=seed * 7 + s, mat=mat, dent=0.55, pry=False, plate=False)
        if s > 0:
            espejo(q)
        ang = ajar[s > 0] * (-1 if s < 0 else 1)
        mb.join(q, _T(s * (w / 2 - 0.002), yf - 0.0185, z0 + 0.0265) @ _Rz(ang))
        q.bm.free()
        for zc in (0.20, 0.92, 1.62):                         # bisagra de barril de tres nudillos
            for j in range(3):
                za = zc + (j - 1.5) * 0.024
                mb.cyl((s * (w / 2 + 0.0035), yf - 0.004, za + 0.0008), (s * (w / 2 + 0.0035), yf - 0.004, za + 0.0232), 0.0048, seg=20, mat="steel")
    if not any(ajar):
        em.padlock(mb, _T(rr.uniform(-0.002, 0.002) - 0.058, yf - 0.026, z0 + 0.0265 + hd * 0.47 + 0.066), 0.9)
    return mb


# -------------------------------------------------------------------------------------------------------------- patio
def joint(L=3.2, seed=0, w=0.022):
    """Junta de dilatación azolvada: tierra que desborda la ranura en cordón irregular; a lo largo de X, centrada."""
    from .escuela_campo import nz_, off_
    o = nz_(off_(rng(seed)))
    mb = MB()

    def f(u, v):
        x = (u - 0.5) * L
        k = max(0.0, 0.55 + 0.9 * o(x * 1.3, 2.0) + 0.35 * o(x * 7.0, 4.0))
        hw = w * (0.30 + 0.95 * k) * (1 + 0.35 * o(x * 24.0, 9.0 + (v > 0.5)))
        s = 2 * v - 1
        return (x, s * hw, -0.0015 + (0.0032 + 0.0085 * k * (1 + 0.5 * o(x * 30, s * 2))) * (1 - s * s) ** 0.8)
    em.surf(mb, f, int(L / 0.018), 8, "debris_fine")
    return mb


def weed(seed=0, n=34, h=0.20, dry=0.45, spread=0.05):
    """Mata de zacate de junta: hojas en canal que se arquean, verdes y secas."""
    rr = rng(seed)
    mb = MB()
    for k in range(n):
        a = rr.uniform(0, 2 * PI)
        c = Vector((rr.normal(0, spread), rr.normal(0, spread * 0.45), -0.004))
        L, lean, w = h * rr.uniform(0.45, 1.15), rr.uniform(0.25, 1.25), rr.uniform(0.0022, 0.0046)
        tw = rr.uniform(-0.8, 0.8)
        m = "hay" if rr.random() < dry else "vegetation"
        d = Vector((math.cos(a), math.sin(a), 0))
        rows, p, ns = [], c.copy(), 8
        for i in range(ns + 1):
            t = i / ns
            th = lean * (0.25 + 1.25 * t * t)
            if i:
                p = p + (d * math.sin(th) + Vector((0, 0, 1)) * math.cos(th)) * (L / ns)
            s = Matrix.Rotation(tw * t, 3, "Z") @ Vector((-d.y, d.x, 0))
            hw = w * (1 - t ** 2.2) * (0.6 + 0.4 * min(1, t * 5)) + 0.0002
            up = d * math.cos(th) - Vector((0, 0, 1)) * math.sin(th)
            rows.append([mb.bm.verts.new(p - s * hw), mb.bm.verts.new(p + up * hw * 0.55), mb.bm.verts.new(p + s * hw)])
        with mb.soft():
            for i in range(ns):
                for j in range(2):
                    mb.face([rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]], m)
    return mb


def archivero(seed=1):
    """Archivero de cuatro gavetas del kit con lámina gastada en vez de esmalte limpio."""
    from .clinic_oficina import filing_cabinet
    return remap(filing_cabinet(seed=seed), {"enamel": "locker_grey" if seed % 2 else "locker_green"})


def armario(seed=1):
    """Vitrina de munición del kit con el cuerpo de lámina gastada."""
    from .store import ammo_cabinet
    return remap(ammo_cabinet(seed=seed), {"steel": "locker_green" if seed % 2 else "locker_grey"})


def pasamuro(seed=1, r=0.076, w=0.44, h=0.42):
    """Placa que tapa el hueco por donde sale el tiro de una estufa: lámina recortada, un poco abollada, con collarín remachado y
    amarrada con alambre a la herrería de la ventana. Eje del tubo en Y; la cara de adentro mira a -Y."""
    from .escuela_campo import lathe, nz_, off_
    rr = rng(seed)
    o = nz_(off_(rr))
    mb = MB()
    n, m = 64, 9
    ang = [2 * PI * (k + 0.5) / n for k in range(n)]

    def orilla(a):
        c, s = math.cos(a), math.sin(a)
        k = min((w / 2) / max(abs(c), 1e-6), (h / 2) / max(abs(s), 1e-6))
        return k * c, k * s
    V = {}
    for cara, dy in ((0, -0.0007), (1, 0.0007)):
        for j in range(m + 1):
            t = j / m
            for k, a in enumerate(ang):
                ex, ez = orilla(a)
                x = (r + 0.006) * math.cos(a) * (1 - t) + ex * t
                z = (r + 0.006) * math.sin(a) * (1 - t) + ez * t
                V[cara, j, k] = mb.bm.verts.new((x, dy - 0.0045 * t * max(0.0, o(x * 7, z * 7)), z))
    with mb.soft():
        for j in range(m):
            for k in range(n):
                q = (k + 1) % n
                mb.face([V[0, j, k], V[0, j + 1, k], V[0, j + 1, q], V[0, j, q]][::-1], "galvanized")
                mb.face([V[1, j, k], V[1, j + 1, k], V[1, j + 1, q], V[1, j, q]], "galvanized")
    for j, f in ((0, 1), (m, -1)):
        for k in range(n):
            q = (k + 1) % n
            mb.face([V[0, j, k], V[0, j, q], V[1, j, q], V[1, j, k]][::f], "galvanized")
    M = _T(0, -0.0012, 0) @ Matrix.Rotation(PI / 2, 4, "X")
    lathe(mb, [(r + 0.0030, 0.0), (r + 0.030, 0.0), (r + 0.030, 0.0014), (r + 0.0050, 0.0016), (r + 0.0044, 0.034), (r + 0.0030, 0.034), (r + 0.0030, 0.0)], "metal_rust", M, seg=48)
    for k in range(6):
        a = PI / 6 + k * PI / 3
        mb.cyl(Vector(((r + 0.019) * math.cos(a), -0.0024, (r + 0.019) * math.sin(a))), Vector(((r + 0.019) * math.cos(a), -0.0052, (r + 0.019) * math.sin(a))), 0.0034, seg=16, mat="steel")
    for sx in (-1, 1):                                        # amarres de alambre recocido, uno por esquina
        for sz in (-1, 1):
            x, z = sx * (w / 2 - 0.03), sz * (h / 2 - 0.03)
            P = [Vector((x + 0.011 * math.sin(t * 2 * PI), -0.004 + 0.009 * math.cos(t * 2 * PI), z + 0.004 * t)) for t in np.linspace(0, 1, 15)]
            P += [Vector((x + 0.0022 * math.cos(t), -0.013 - 0.0016 * t, z + 0.004 + 0.0022 * math.sin(t))) for t in np.linspace(0, 6 * PI, 30)]
            mb.tube(P, 0.0009, seg=12, mat="metal_rust")
    return mb


def colgante(L=0.9, r=0.076):
    """Abrazadera de solera con alambre a la losa para colgar un tramo de tiro (eje del tubo en Y; L = del eje al lecho)."""
    from .escuela_campo import lathe
    mb = MB()
    M = _T(0, 0.0125, 0) @ Matrix.Rotation(PI / 2, 4, "X")
    lathe(mb, [(r + 0.0026, 0.0), (r + 0.0040, 0.0), (r + 0.0040, 0.025), (r + 0.0026, 0.025), (r + 0.0026, 0.0)], "galvanized", M, seg=48)
    for s in (-1, 1):
        bx(mb, (s * 0.0035 - 0.0008, -0.0125, r + 0.002), (s * 0.0035 + 0.0008, 0.0125, r + 0.032), "galvanized", r=0.0004, seg=1)
    mb.cyl(Vector((-0.011, 0, r + 0.020)), Vector((0.011, 0, r + 0.020)), 0.0030, seg=18, mat="steel")
    mb.cyl(Vector((0.0045, 0, r + 0.020)), Vector((0.0085, 0, r + 0.020)), 0.0056, seg=6, mat="steel")
    P = [Vector((0.0075 * math.cos(t), 0.0012 * t / PI, r + 0.0265 + 0.0065 * math.sin(t))) for t in np.linspace(-1.2 * PI, 0.5 * PI, 20)]
    P += [Vector((0.0016 * math.cos(t), 0.0016 * math.sin(t), r + 0.036 + 0.0022 * t)) for t in np.linspace(0, 8 * PI, 44)]
    P += [Vector((0, 0, L - 0.012))]
    mb.tube(P, 0.0012, seg=12, mat="metal_rust")
    mb.cyl(Vector((0, 0, L - 0.004)), Vector((0, 0, L)), 0.017, seg=28, mat="galvanized")
    mb.cyl(Vector((0, 0, L - 0.016)), Vector((0, 0, L - 0.004)), 0.0045, seg=18, mat="steel")
    return mb
