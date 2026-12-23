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
