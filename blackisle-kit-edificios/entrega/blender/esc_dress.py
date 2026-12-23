"""esc_dress.py — vestido de ESC_1_escuela: lo que quedó de la escuela y lo que metió la banda, cuarto por cuarto.

Zona: marco local de un cuarto visto desde su puerta del pasillo: u = a la derecha, v = hacia adentro (muro exterior al fondo), z desde el
piso terminado. Una pieza con giro 0 mira hacia el pasillo; 90 mira a +u (contra el muro izquierdo); -90 mira a -u; 180 mira al fondo.
Cada pieza sólida se registra con su caja orientada: al final `report()` lista choques contra piezas, columnas, muros y barridos de puerta.
"""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import esc_builder as E
import hos_builder as hb  # noqa: F401
import interior_dress as idr  # noqa: F401
from kit import armory as ar  # noqa: F401
from kit import campaign as cam  # noqa: F401
from kit import clinic as cl  # noqa: F401
from kit import clinic_equipo as ce  # noqa: F401
from kit import clinic_oficina as co  # noqa: F401
from kit import clinic_servicios as cs  # noqa: F401
from kit import damage as dm  # noqa: F401
from kit import escuela as es
from kit import escuela_campo as ec
from kit import escuela_mando as ek  # noqa: F401
from kit import circulation as cc  # noqa: F401
from kit import escuela_mob as em
from kit import escuela_piel as ep  # noqa: F401
from kit import escuela_ruina as er  # noqa: F401
from kit import escuela_utileria as ut
from kit import farm as fa  # noqa: F401
from kit import fortif as fo  # noqa: F401
from kit import municion as mu  # noqa: F401
from kit import port as po  # noqa: F401
from kit import services as sv  # noqa: F401
from kit import store as st  # noqa: F401
from kit import tienda_mobiliario as _tm
from kit.common import MB, rng
from kit.escuela import _Rx, _Ry, _Rz, _T, bx

PI = math.pi


class _Cp:
    """Muebles de campaña: la versión de la segunda pasada (tienda_mobiliario) y, si no la hay, la de campaign."""

    def __getattr__(s, k):
        return getattr(_tm, k) if hasattr(_tm, k) else getattr(cam, k)


cp = _Cp()
CEIL, BEAM = E.H - E.SL, E.H - E.BM            # lecho de losa y de trabe sobre el piso terminado
FLUE = 0.14 + 0.876 - 0.014 + 1.18              # eje del tramo horizontal del tiro de las estufas de tambo
# lo que se pone encima de otra cosa: baja solo hasta tocar la geometría que tenga debajo (Zone.caida)
ENCIMA = ("ut.lantern", "tray_set", "ut.desk_lamp", "ut.camp_stove", "ut.radio_set", "ut.handset", "ut.tote", "mu.", "ar.hard_case", "ar.rifle", "ar.pistol", "ar.magazine", "ek.car_battery", "papers",
          "ec.steel_plates(0.9", "em.sleeping_bag", "FB(", "st.first", "st.gauze", "st.bandage", "st.syringe", "st.machete", "st.battery_box", "st.rope_coil", "st.bottle_crate", "st.carton")


class Ctx:
    def __init__(s, mbs, inst=False):
        s.inst, s.place = inst, []                            # inst: cada pieza se arma una vez y se coloca como instancia
        s.poses, s.hist, s.bajas = {}, [], []                              # lo colocado (malla, matriz, caja) y lo que bajó hasta su apoyo
        s.mbs, s.cache, s.solids, s.warn, s.n, s.count = mbs, {}, [], [], 0, {}
        s.pillars = []
        ys = [4.0, E.F] + E.YJ
        for x in E.XI[1:14]:
            s.pillars += [(x, 0.15, 0.30, 0.40), (x, E.F, 0.30, 0.30)]
        for y in ys:
            s.pillars += [(0.15, y, 0.40, 0.30), (E.W - 0.15, y, 0.40, 0.30)]
        for y in E.YJ:
            s.pillars += [(E.F, y, 0.30, 0.30), (E.W - E.F, y, 0.30, 0.30), (E.CC, y, 0.30, 0.30), (E.W - E.CC, y, 0.30, 0.30)]
        for x in E.XC:
            s.pillars += [(x, E.CC, 0.30, 0.30), (x, E.YP + 0.17, 0.30, 0.30)]

    def mk(s, spec):
        if isinstance(spec, MB) or hasattr(spec, "bm"):
            return spec
        if spec not in s.cache:
            m = eval(spec, globals())
            s.cache[spec] = m[0] if isinstance(m, tuple) else m
        return s.cache[spec]

    @staticmethod
    def ring(R, st=0.09):
        """Corrimientos en espiral, del más corto al más largo."""
        out = [(0.0, 0.0)]
        for k in range(1, int(R / st) + 1):
            n = 6 + 3 * k
            out += [(k * st * math.cos(2 * PI * j / n + k), k * st * math.sin(2 * PI * j / n + k)) for j in range(n)]
        return out

    def tumba(s, spec, R):
        """Giro de un mueble volcado, asentado en una postura estable (escuela.asienta)."""
        k = ("tumba", spec, tuple(round(v, 4) for r in R.to_3x3() for v in r))
        if k not in s.poses:
            s.poses[k] = es.asienta(s.mk(spec), R)
        return s.poses[k]

    def put(s, key, mb, M, g):
        lo, hi = s.bbox(mb)
        C = np.array([M @ Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        s.hist.append((mb, M.copy(), C.min(0), C.max(0)))
        if s.inst:
            if not isinstance(key, str):
                key = f"{key[0]}#{len(s.cache)}"
                s.cache[key] = mb
            s.place.append((key, M.copy(), g))
        else:
            s.mbs[g].join(mb, M)

    def caida(s, mb, M, piso, lim=0.40):
        """Distancia vertical que `mb`, colocada con M, puede bajar antes de tocar lo ya colocado o el piso de la zona."""
        if not hasattr(mb, "_co"):
            mb._co = np.array([v.co[:] for v in mb.bm.verts])
        W = mb._co @ np.array(M.to_3x3()).T + np.array(M.translation)
        W = W[np.argsort(W[:, 2])]
        _, i = np.unique(np.floor(W[:, :2] / 0.02).astype(np.int64), axis=0, return_index=True)        # el punto más bajo de cada celda de 2 cm
        P = W[i][:: max(1, len(i) // 1500)]
        lo, hi = P.min(0), W.max(0)
        g = min(lim, float((P[:, 2] - piso).min()))
        for (o, Mo, a, b) in s.hist:
            if o is mb and (Mo.translation - M.translation).length < 1e-6 or (a[:2] > hi[:2]).any() or (b[:2] < lo[:2]).any() or b[2] < lo[2] - lim or a[2] > hi[2]:
                continue
            if not hasattr(o, "_bvh"):
                o._bvh = BVHTree.FromBMesh(o.bm)
            Mi = Mo.inverted()
            d = (Mi.to_3x3() @ Vector((0, 0, -1))).normalized()
            for q in P:
                if a[0] <= q[0] <= b[0] and a[1] <= q[1] <= b[1]:
                    h = o._bvh.ray_cast(Mi @ Vector((q[0], q[1], q[2] + 0.02)), d, g + 0.02)
                    if h[0] is not None and h[3] - 0.02 > -0.004:
                        g = min(g, h[3] - 0.02)
        return g

    @staticmethod
    def bbox(mb):
        if not hasattr(mb, "_bb"):
            c = np.array([v.co[:] for v in mb.bm.verts])
            mb._bb = (c.min(0), c.max(0))
        return mb._bb


def _sat(P, Q):
    for A, B in ((P, Q), (Q, P)):
        for i in range(len(A)):
            a, b = A[i], A[(i + 1) % len(A)]
            n = (b[1] - a[1], a[0] - b[0])
            pa = [n[0] * p[0] + n[1] * p[1] for p in A]
            pb = [n[0] * p[0] + n[1] * p[1] for p in B]
            L = math.hypot(*n) or 1
            if min(max(pa), max(pb)) - max(min(pa), min(pb)) < 0.012 * L:
                return False
    return True


_SX = (E.YA + 0.02, E.YA + 1.62)
KEEP = []
for (_a, _b) in (_SX, (E.W - _SX[1], E.W - _SX[0])):          # las dos escaleras del patio: arranque, cuerpo y llegada
    KEEP += [("arranque de escalera", _a, 19.10, _b, E.STAIR_Y0, 0.0, 2.6), ("escalera", _a, E.STAIR_Y0, _b, E.STAIR_Y0 + 9.0, 0.0, 2.0),
             ("llegada de escalera", min(_a, _b) - (2.2 if _a < 20 else 0.0), E.STAIR_Y0 + 7.3, _b + (0.0 if _a < 20 else 2.2), E.STAIR_Y0 + 8.95, E.Z2, E.Z2 + 2.2)]
for (_a, _b) in E.GYM_DOORS:
    KEEP.append(("puerta del gimnasio", _a, E.YP + 0.4, _b, E.YG + 1.6, E.Z1, E.Z1 + 2.5))
KEEP += [("paso al gimnasio alto", E.GYM_DOORS[0][0], E.YP + 0.4, E.GYM_DOORS[0][1], E.YG, E.Z2, E.Z2 + 2.2),
         ("entrada", 6 * E.B + 0.6, -3.0, 7 * E.B - 0.5, 1.75, E.Z1, E.Z1 + 2.2), ("salida al patio", 6 * E.B + 0.3, E.F + 0.2, 8 * E.B - 0.3, E.YA + 1.5, E.ZY, E.Z1 + 2.2)]


class Zone:
    """name: para el reporte; M: marco local -> planta; LU, LV: tamaño libre (None = sin muros)."""

    def __init__(s, cx, name, M, LU=None, LV=None, group="Furniture"):
        s.cx, s.name, s.M, s.LU, s.LV, s.g, s.shift = cx, name, M, LU, LV, group, {}
        s.r = rng(sum(ord(c) * (i + 3) for i, c in enumerate(name)))

    def at(s, u, v, rot=0.0, z=0.0):
        return s.M @ _T(u, v, z) @ _Rz(rot)

    def p(s, spec, u, v, rot=0.0, z=0.0, solid=True, g=None, tilt=None, tag=None, foot=None, auto=0.0, cae=None):
        mb = s.cx.mk(spec)
        if z > 0.25:                                          # lo que va encima sigue a la pieza que se recorrió
            for (a, b), (du, dv) in s.shift.items():
                if math.hypot(a - u, b - v) < 0.20:
                    u, v = u + du, v + dv
                    break
        if auto:
            u0, v0 = u, v
            for (du, dv) in s.cx.ring(auto):
                if not s.clash("", *s.hull(mb, s.at(u0 + du, v0 + dv, rot, z) @ (tilt or Matrix.Identity(4)), tilt, foot)):
                    u, v = u0 + du, v0 + dv
                    break
            else:
                s.cx.warn.append(f"SIN LUGAR {s.name}/{spec} cerca de ({u0:.1f}, {v0:.1f})")
                return None
            s.shift[u0, v0] = (u - u0, v - v0)
        M = s.at(u, v, rot, z) @ (tilt or Matrix.Identity(4))
        if cae or (cae is None and z > 0.02 and isinstance(spec, str) and spec.startswith(ENCIMA)):
            lim = cae if cae and cae is not True else 0.40
            d = s.cx.caida(mb, M, s.M.translation.z, lim)
            if d >= lim - 1e-6:
                s.cx.warn.append(f"SIN APOYO {s.name}/{spec} ({u:.2f}, {v:.2f})")
            elif d > 0.0004:
                M = _T(0, 0, 0.0003 - d) @ M
                if d > 0.008:
                    s.cx.bajas.append((d, f"{s.name}/{spec}"))
        s.cx.put(spec if isinstance(spec, str) else (tag or "pieza",), mb, M, g or s.g)
        s.cx.n += 1
        s.cx.count[spec if isinstance(spec, str) else (tag or "pieza")] = s.cx.count.get(spec if isinstance(spec, str) else (tag or "pieza"), 0) + 1
        C, poly, z0, z1 = s.hull(mb, M, tilt, foot)
        lo, hi = s.cx.bbox(mb)
        nm = f"{s.name}/{tag or (spec if isinstance(spec, str) else 'pieza')}"[:70]
        if solid:
            s.cx.warn += s.clash(nm, C, poly, z0, z1)
            s.cx.solids.append((nm, poly, z0, z1))
            if z1 - z0 > 0.30 and (hi[0] - lo[0]) * (hi[1] - lo[1]) > 0.03:
                E.PROXIES.append([[min(c[0] for c in poly), min(c[1] for c in poly), z0], [max(c[0] for c in poly), max(c[1] for c in poly), z1]])
        return M

    def hull(s, mb, M, tilt=None, foot=None):
        """Esquinas de la caja, huella en planta (orientada) y alturas de una pieza colocada con M."""
        lo, hi = s.cx.bbox(mb)
        if foot:
            lo, hi = np.array([foot[0], foot[2], lo[2]]), np.array([foot[1], foot[3], hi[2]])
        C = [M @ Vector((x, y, zz)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for zz in (lo[2], hi[2])]
        if tilt is None or tilt is BURO:
            poly = [tuple((M @ Vector(q))[:2]) for q in ((lo[0], lo[1], 0), (hi[0], lo[1], 0), (hi[0], hi[1], 0), (lo[0], hi[1], 0))]
        else:
            xs, ys = [c.x for c in C], [c.y for c in C]
            poly = [(min(xs), min(ys)), (max(xs), min(ys)), (max(xs), max(ys)), (min(xs), max(ys))]
        return C, poly, min(c.z for c in C), max(c.z for c in C)

    def clash(s, nm, C, poly, z0, z1):
        W = []
        if s.LU is not None:
            Mi = s.M.inverted()
            L = [Mi @ c for c in C]
            o = max(-min(c.x for c in L), max(c.x for c in L) - s.LU, -min(c.y for c in L), max(c.y for c in L) - s.LV)
            if o > 0.012:
                W.append(f"MURO  {nm} se sale {o * 100:.0f} cm")
        for (nm2, poly2, a, b) in s.cx.solids:
            if min(z1, b) - max(z0, a) > 0.018 and _sat(poly, poly2):
                W.append(f"PIEZA {nm}  x  {nm2}")
        if z0 < E.ZR - 0.6:
            for (px, py, wx, wy) in s.cx.pillars:
                if abs(px - poly[0][0]) < 12 and _sat(poly, [(px - wx / 2, py - wy / 2), (px + wx / 2, py - wy / 2), (px + wx / 2, py + wy / 2), (px - wx / 2, py + wy / 2)]):
                    W.append(f"COL   {nm} con columna ({px:.1f},{py:.1f})")
        for (nm2, x0, y0, x1, y1, a, b) in KEEP:              # pasos que siempre quedan libres
            if min(z1, b) - max(z0, a) > 0.02 and _sat(poly, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]):
                W.append(f"PASO  {nm} estorba en {nm2}")
        for d in E.DOORS:
            dz = E.FZ[d["lv"]]
            if min(z1, dz + 2.1) - max(z0, dz) > 0.02 and _sat(poly, [tuple((d["M"] @ Vector(c))[:2]) for c in ((0, -0.7, 0), (d["w"], -0.7, 0), (d["w"], 1.0, 0), (0, 1.0, 0))]):
                W.append(f"PUERTA {nm}")
        return W

    def raw(s, fn, g=None):
        """fn(mb) dibuja en coordenadas locales de la zona (líneas de luz, telas, cables)."""
        t = MB()
        fn(t)
        s.cx.mbs[g or s.g].join(t, s.M)
        t.bm.free()

    # ---- atajos
    def rack(s, u, v, rot, n=6, guns=4, seed=0):
        M = s.p(f"cp.weapon_rack({n},seed={seed})", u, v, rot)
        S_ = cp.weapon_rack_slots(n)
        kinds = ("assault", "carbine", "dmr")
        for j, k in enumerate(np.linspace(0, n - 1, guns).round().astype(int)):
            key = f"ar.rifle(seed={300 + (j + seed) % 4},kind='{kinds[(j + seed) % 3]}')"
            s.cx.put(key, s.cx.mk(key), M @ S_[int(k)], "Cargo")

    def gun(s, u, v, rot, z, kind="carbine", seed=300):
        s.p(f"ar.rifle(seed={seed},kind='{kind}')", u, v, rot, z + 0.052, solid=False, g="Cargo", tilt=_Rx(90))

    def cans(s, L, seed=0, solid=True):
        """Latas de munición: [(u, v, rot, z)]"""
        for k, (u, v, rot, z) in enumerate(L):
            s.p(f"mu.ammo_can(seed={(seed + k) % 3})", u, v, rot, z, g="Cargo", solid=solid and z < 0.4)

    def crates(s, u, v, rot, n=2, seed=0, kind="rifle"):
        for k in range(n):
            s.p(f"mu.ammo_crate('{kind}',seed={(seed + k) % 3})", u + s.r.uniform(-0.015, 0.015), v + s.r.uniform(-0.015, 0.015), rot + s.r.uniform(-3, 3), 0.302 * k, g="Cargo")

    def lights(s, pts, n, seed=0, hook=BEAM):
        s.raw(lambda t: t.join(cp.string_lights(points=tuple(pts), n=n, seed=seed, hook_z=hook)))
        for a, b in zip(pts[:-1], pts[1:]):
            q = (Vector(a) + Vector(b)) / 2
            E.LIGHTS.append(tuple(s.M @ (q - Vector((0, 0, 0.35)))))

    def bulb(s, u, v, drop=0.75):
        s.raw(lambda t: _at(t, _T(u, v, CEIL), lambda q: idr.ceiling_bulb(q, s.r, drop)))
        E.LIGHTS.append(tuple(s.M @ Vector((u, v, CEIL - drop - 0.12))))

    def tubes(s, us, vs, off=0.25):
        """Luminarias fluorescentes de la escuela; algunas cuelgan de un solo tensor."""
        for u in us:
            for v in vs:
                if s.r.random() < off:
                    continue
                t = _Ry(float(s.r.uniform(12, 24))) if s.r.random() < 0.2 else None
                s.p("ce.fluorescent()", u, v, 0, CEIL - (0.26 if t else 0.0), solid=False, tilt=t)

    def trash(s, u, v, papers=8, bottles=2):
        fits = None
        if s.LU is not None:
            fits = lambda x, y, rad=0.1: 0.05 + rad < u + x < s.LU - 0.05 - rad and 0.05 + rad < v + y < s.LV - 0.05 - rad
        s.raw(lambda t: _at(t, _T(u, v, 0.001), lambda q: idr.trash(q, s.r, papers, bottles, fits)))

    def debris(s, u, v, n=6, spread=0.5):
        s.raw(lambda t: _at(t, _T(u, v, 0.001), lambda q: idr.plaster_debris(q, s.r, n, spread)))

    def kit(s, u, v, rot=0.0, k=0):
        """Equipo de quien duerme aquí: huacal con lámpara y taza, botas y mochila o bolsa. Ocupa 1,1 m de frente por 0,5."""
        A = s.M.inverted() @ s.at(u, v, rot)
        c = A @ Vector((0, 0, 0))
        s.p("st.wood_crate(seed=%d)" % (k % 3 + 1), c.x, c.y, rot + 4, auto=0.8, tilt=BURO)
        for (spec, x, a) in (("ut.lantern(%d)" % (k % 3), -0.10, 30 * k), ("tray_set(%d,2,0.18,0.12)" % (100 + k % 3), 0.12, 0)):
            c = A @ Vector((x, 0.0, 0))
            s.p(spec, c.x, c.y, rot + a, 0.303, solid=False)
        c = A @ Vector((0.42, -0.12, 0))
        s.p("ut.boots(%d,%s)" % (k % 3, k % 3 == 2), c.x, c.y, rot + 12 - 9 * (k % 4), auto=0.8)
        c = A @ Vector((-0.50, 0, 0))
        s.p("ut.backpack(%d,%s)" % (k % 2, ("'canvas'", "'paint_od'")[k % 2]) if k % 3 else "ut.duffel(%d)" % (k % 2 + 1), c.x, c.y, rot + 14 * (k % 3 - 1) + (0 if k % 3 else 78), auto=1.3)

    def paper(s, u, v, w=2.0, d=1.2, n=16, k=1, rot=0.0):
        s.p(f"ut.paper_scatter({w},{d},{n},{k})", u, v, rot, 0.0012, solid=False)

    def board(s, u, v, rot, w=3.6, h=1.2, z=0.92, lines=(), tally=0, seed=0):
        s.p(em.chalkboard(w, h, seed, lines, tally), u, v, rot, z, tag="pizarron")


BURO = _T(0, 0, 0.30) @ _Rx(180)               # huacal boca abajo: el fondo queda de cubierta


def _at(t, M, fn):
    q = MB()
    fn(q)
    t.join(q, M)
    q.bm.free()


def room(cx, nm, group="Furniture"):
    lv, wing, a, b = E.ROOMS[nm]
    z = E.FZ[lv]
    if wing == "f":
        x1 = E.XI[b] - (0.08 if b < 14 else 0.16)
        x0 = E.XI[a] + (0.08 if a else 0.16)
        return Zone(cx, nm, _T(x1, 7.92, z) @ _Rz(180), x1 - x0, 7.76, group)
    L = E.YJ[b] - E.YJ[a] - 0.16
    if wing == "w":
        return Zone(cx, nm, _T(7.92, E.YJ[a] + 0.08, z) @ _Rz(90), L, 7.76, group)
    return Zone(cx, nm, _T(E.W - 7.92, E.YJ[b] - 0.08, z) @ _Rz(-90), L, 7.76, group)


# ------------------------------------------------------------------------------------------------------------ piezas de apoyo
def LK(n, seed, fill="mix", states=None, mat="locker_grey"):
    """Hilera de casilleros centrada en x y con el respaldo en y = 0."""
    rr = rng(seed + 900)
    f, st_ = {}, dict(states or {})
    P = [0.17, 0.09, 0.13, 0.12, 0.40, 0.09] if fill == "ammo" else [0.36, 0.16, 0.12, 0.10, 0.17, 0.09]
    for i in range(n):
        for lv in (0, 1):
            q = rr.random()
            st_.setdefault((i, lv), str(rr.choice(list("cdkpox"), p=P)).replace("d", "c"))
            if st_[i, lv] in "ox":                            # lo guardado en un casillero cerrado no se ve: no se modela
                f[i, lv] = "ammo" if (q < (0.80 if fill == "ammo" else 0.40)) else ("cans" if q < 0.85 else None)
    b = em.locker_bank(n, seed, st_, f, mat)
    t = MB()
    t.join(b, _T(-n * em.LK_W / 2, -em.LK_D - 0.004, 0))
    t.meta = b.meta
    b.bm.free()
    return t


def stall_row(n=4, w=0.95, d=1.50, h=1.75, seed=0, gone=()):
    """Privados de baño: mamparas de lámina pintada sobre patas, pilastras, cabezal y puertas (entreabiertas, vencidas o sin puerta).
    Muro del fondo en y = 0; los privados salen hacia -Y; arranca en x = 0."""
    rr = rng(seed)
    mb = MB()
    m = "locker_green"
    for k in range(n + 1):
        x = k * w
        if (k, "m") not in gone:
            bx(mb, (x - 0.0125, -d + 0.03, 0.22), (x + 0.0125, -0.012, h), m, r=0.003, seg=2)
        bx(mb, (x - 0.075, -d - 0.004, 0.0), (x + 0.075, -d + 0.0285, h + 0.22), m, r=0.003, seg=2)
        bx(mb, (x - 0.078, -d - 0.008, 0.0), (x + 0.078, -d + 0.0325, 0.10), "steel", r=0.002, seg=1)
        for z in (0.45, h - 0.2):
            bx(mb, (x - 0.028, -0.030, z), (x + 0.028, -0.002, z + 0.04), "steel", r=0.002, seg=1)
    bx(mb, (-0.075, -d - 0.006, h + 0.2205), (n * w + 0.075, -d + 0.0305, h + 0.262), "aluminium", r=0.004, seg=2)
    for k in range(n):
        if (k, "p") in gone:
            continue
        a = float(rr.choice([4, 25, 62, 88]))
        dw = w - 0.158
        M = _T(k * w + 0.079, -d + 0.014, 0) @ _Rz(a)
        lean = _Ry(2.5) if rr.random() < 0.3 else Matrix.Identity(4)
        bx(mb, (0.0, -0.0125, 0.25), (dw, 0.0125, h - 0.02), m, r=0.003, seg=2, m=M @ lean)
        es.disc(mb, M @ lean @ Vector((dw - 0.05, -0.0125, 1.0)), (M @ lean).to_3x3() @ Vector((0, -1, 0)), 0.024, 0.012, "steel", seg=28, ch=0.003)
        for z in (0.40, h - 0.22):
            t = MB()
            t.cyl(M @ Vector((-0.004, 0, z)), M @ Vector((-0.004, 0, z + 0.07)), 0.009, seg=20, mat="steel")
            mb.join(t)
            t.bm.free()
    for k in range(n):
        t = MB()
        t.cyl((k * w + w * 0.18, -0.05, 0.70), (k * w + w * 0.18 + 0.115, -0.05, 0.70), 0.045 if rr.random() < 0.4 else 0.021, seg=28, mat="paper")
        mb.join(t)
        t.bm.free()
    return mb


def heavy_bag(drop=2.4, seed=0):
    """Costal de box hecho con lona y cinta, colgado de cadena. Origen: punto de cuelgue."""
    from kit.port import chain
    rr = rng(seed)
    mb = MB()
    o = ec.nz_(ec.off_(rr))
    z1 = -drop + 1.05
    em.surf(mb, lambda u, v: ((0.165 + 0.012 * math.sin(PI * v) + 0.010 * o(math.cos(2 * PI * u) * 2, math.sin(2 * PI * u) * 2, v * 5) + 0.012 * (1 - v) ** 2) * math.cos(2 * PI * u) * min(1.0, 0.25 + min(v, 1 - v) * 16) ** 0.5,
                              (0.165 + 0.012 * math.sin(PI * v) + 0.010 * o(math.cos(2 * PI * u) * 2, math.sin(2 * PI * u) * 2, v * 5) + 0.012 * (1 - v) ** 2) * math.sin(2 * PI * u) * min(1.0, 0.25 + min(v, 1 - v) * 16) ** 0.5, -drop + 1.05 * v), 64, 60, "canvas")
    ec.lathe(mb, [(0.0, -drop + 0.002), (0.082, -drop)], "canvas", seg=40)
    ec.lathe(mb, [(0.0, z1 - 0.002), (0.082, z1)], "canvas", seg=40)
    for z in (-drop + 0.32, -drop + 0.42, -drop + 0.74):
        ec.lathe(mb, [(0.1735, z), (0.1815, z + 0.003), (0.1820, z + 0.045), (0.1740, z + 0.048)], "gunmetal", seg=48)
    for k in range(4):
        a = PI / 2 * k + 0.4
        chain(mb, [(0.085 * math.cos(a), 0.085 * math.sin(a), z1 - 0.01), (0, 0, z1 + 0.30)], link=0.030, wire=0.0038, mat="galvanized")
    chain(mb, [(0, 0, z1 + 0.30), (0, 0, -0.01)], link=0.034, wire=0.0045, mat="galvanized")
    return mb


def wood_pile(L=1.6, h=0.75, seed=0):
    """Leña apilada entre dos estacas."""
    rr = rng(seed)
    mb = MB()
    r = 0.052
    rows = int(h / (r * 1.62))
    for j in range(rows):
        n = int(L / (r * 2.02)) - (j % 2)
        for k in range(n):
            x = -L / 2 + r + (j % 2) * r + k * r * 2.02
            ec.firewood(mb, _T(x, rr.uniform(-0.02, 0.02), r + j * r * 1.70) @ _Rz(90 + rr.uniform(-2, 2)) @ _Rx(rr.uniform(0, 360)), 0.38, r * rr.uniform(0.90, 1.0), int(rr.integers(1e5)), split=rr.random() < 0.45)
    for s in (-1, 1):
        for y in (-0.12, 0.12):
            ec.wood(mb, (s * (L / 2 + 0.035), y, 0.0), (s * (L / 2 + 0.035), y, h + 0.08), 0.045, 0.045, "wood_grey", up=(1, 0, 0), seed=seed + int(9 + s + 30 * y))
    return mb


def plank_pile(L=2.6, n=9, seed=0):
    rr = rng(seed)
    mb = MB()
    for s in (-0.8, 0.8):
        ec.wood(mb, (s, -0.32, 0.022), (s, 0.32, 0.022), 0.07, 0.044, "wood_grey", seed=seed)
    for k in range(n):
        j, i = divmod(k, 3)
        z = 0.044 + 0.0195 + j * 0.0395
        ec.wood(mb, (-L / 2 + rr.uniform(-0.2, 0.1), -0.215 + 0.215 * i, z), (L / 2 + rr.uniform(-0.1, 0.25), -0.215 + 0.215 * i + rr.uniform(-0.01, 0.01), z), 0.195, 0.038, "wood_grey" if rr.random() < 0.6 else "wood", seed=seed + 3 + k)
    return mb


def tire_stack(n=4, seed=0):
    rr = rng(seed)
    mb = MB()
    t = hb._tire_flat(seed=seed)
    for k in range(n):
        mb.join(t, _T(rr.uniform(-0.035, 0.035), rr.uniform(-0.035, 0.035), 0.224 * k) @ _Rz(rr.uniform(0, 360)))
    t.bm.free()
    return mb


def pallet_bed(seed=0, var=0):
    """Cama de tarimas: dos tarimas, colchón vencido, almohada y cobija."""
    mb = MB()
    rr = rng(seed)
    for k, y in enumerate((-0.52, 0.52)):
        p = fa.pallet(seed=seed + k)
        mb.join(p, _T(rr.uniform(-0.02, 0.02), y, 0) @ _Rz(rr.uniform(-2, 2)))
        p.bm.free()
    M = _T(0, 0, 0.127) @ _Rz(rr.uniform(-3, 3))
    em.used_mattress(mb, M, 1.88, 0.94, 0.14, seed, str(rr.choice(["linen", "canvas"])))
    em.sg.pillow(mb, M @ _T(rr.uniform(-0.12, 0.12), 0.70, 0.128) @ _Rz(rr.uniform(-16, 16)), seed=int(rr.integers(5)), w=0.60, d=0.40, mat="linen")
    em._blanket(mb, M, 0.94, 1.88, 0.138, str(rr.choice(["wool_blue", "canvas", "fabric"])), var, seed, floor=-0.126)
    return mb


def tray_set(seed=0, n=6, L=1.5, W=0.6):
    """Restos de comida sobre una mesa: ollas, tazas, latas, frascos, botellas, cuchillo; z = 0 en la cubierta."""
    rr = rng(seed)
    mb = MB()
    P = []
    for k in range(40):
        if len(P) >= n:
            break
        q = (rr.uniform(-L / 2, L / 2), rr.uniform(-W / 2, W / 2))
        kind = str(rr.choice(["pot", "mug", "can", "can2", "jar", "bottle", "mug", "beer", "plate", "plate"] if min(L, W) > 0.3 else ["mug", "can", "jar", "mug", "beer"]))
        R = 0.20 if kind == "pot" else (0.135 if kind == "plate" else 0.07)
        if any(math.hypot(q[0] - p[0], q[1] - p[1]) < R + p[2] for p in P):
            continue
        P.append((*q, R))
        M = _T(q[0], q[1], 0.0006) @ _Rz(rr.uniform(0, 360))
        if kind == "pot":
            ec._pot(mb, M, 0.125, 0.14, "aluminium", lid=rr.random() < 0.4)
        elif kind == "mug":
            ec.mug(mb, M)
        elif kind == "plate":
            mb.join(ut.plates(int(rr.integers(9)), int(rr.integers(1, 4))), M)
        elif kind in ("can", "can2"):
            c = st.can(R=0.0365, H=0.108, label=str(rr.choice(["sign_red", "sign_green", "sign_blue", "paint_yellow"])), seg=28)
            mb.join(c, M)
        elif kind == "jar":
            mb.join(st.glass_jar(0.040, 0.12, "amber", "paper"), M)
        elif kind == "bottle":
            mb.join(st.beer_bottle(), M)
        else:
            mb.join(st.beer_can(), M)
    return mb


def papers(seed=0, n=5, L=0.8, W=0.5):
    """Hojas sueltas sobre una mesa."""
    rr = rng(seed)
    mb = MB()
    for k in range(n):
        co.paper_sheet(mb, _T(rr.uniform(-L / 2, L / 2), rr.uniform(-W / 2, W / 2), 0.0008 + 0.0009 * k) @ _Rz(rr.uniform(-40, 40)), 0.216, 0.279, 0.0004, float(rr.uniform(0, 0.012)), 0.0, 0.0008, int(rr.integers(99)), 10, 12, "paper", 0)
    return mb


def pot_rail(L=1.8, seed=0):
    """Tubo colgado del techo con ganchos, ollas, sartén y cucharón. Origen: lecho de losa, crece hacia abajo."""
    rr = rng(seed)
    mb = MB()
    zr = -1.18
    for s in (-1, 1):
        em.pipe(mb, [(s * (L / 2 - 0.08), 0, 0.0), (s * (L / 2 - 0.08), 0, zr)], 0.004, "galvanized", seg=12)
        es.disc(mb, (s * (L / 2 - 0.08), 0, 0.0), (0, 0, -1), 0.03, 0.004, "steel", seg=24, ch=0.001)
    em.pipe(mb, [(-L / 2, 0, zr), (L / 2, 0, zr)], 0.0134, "steel", seg=20)
    for k in range(6):
        x = -L / 2 + 0.16 + (L - 0.32) * k / 5
        em.pipe(mb, [(x, 0.014, zr - 0.012), (x, 0.016, zr + 0.016), (x, -0.016, zr + 0.016), (x, -0.016, zr - 0.05), (x, 0.004, zr - 0.075), (x, 0.022, zr - 0.055)], 0.0028, "steel", bend=0.012, seg=10)
        if k % 2 == 0:
            q = MB()
            ec._pot(q, Matrix.Identity(4), 0.105 + 0.02 * (k // 2 % 2), 0.12, "aluminium", handle=True)
            mb.join(q, _T(x, 0.0, zr - 0.078 - 0.135) @ _Rx(0) @ _Ry(90) @ _T(-0.0, 0, -0.06))
            q.bm.free()
        else:                                                 # cucharón
            em.pipe(mb, [(x, 0.0, zr - 0.070), (x, 0.004, zr - 0.33), (x, 0.018, zr - 0.36)], 0.0032, "steel", bend=0.02, seg=12)
            ec.lathe(mb, [(0.0, -0.030), (0.022, -0.024), (0.038, -0.006), (0.041, 0.004), (0.0395, 0.004), (0.036, -0.006), (0.021, -0.022), (0.0, -0.028)], "steel", _T(x, 0.052, zr - 0.362), seg=28)
    return mb


def shackles(seed=0):
    """Argolla de muro con cadena y grillete tirado. Muro en y = 0, z = 0 al nivel de la argolla."""
    from kit.port import chain
    mb = MB()
    bx(mb, (-0.05, -0.007, -0.05), (0.05, 0.0, 0.05), "metal_rust", r=0.002, seg=1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            es.hexbolt(mb, (sx * 0.035, -0.007, sz * 0.035), (0, -1, 0), 0.010, "steel")
    t = MB()
    with t.soft():
        t.tube([(0.033 * math.cos(a), -0.018, -0.030 + 0.033 * math.sin(a)) for a in np.linspace(0, 2 * PI, 33)], 0.006, seg=14, mat="metal_rust", caps=False)
    mb.join(t)
    t.bm.free()
    chain(mb, [(0.0, -0.024, -0.062), (0.02, -0.05, -0.35), (0.05, -0.12, -0.62), (0.16, -0.30, -0.705), (0.36, -0.36, -0.708), (0.52, -0.28, -0.708)], link=0.042, wire=0.0058, mat="metal_rust")
    for s in (-1, 1):
        t = MB()
        with t.soft():
            t.tube([(0.58 + s * 0.048 + 0.040 * math.cos(a), -0.26 + 0.040 * math.sin(a), -0.703) for a in np.linspace(0, 2 * PI, 33)], 0.0075, seg=14, mat="steel", caps=False)
        mb.join(t)
        t.bm.free()
    return mb


# ------------------------------------------------------------------------------------------------------------ planta baja
def enfermeria(cx):
    z = room(cx, "enfermeria")
    z.p("em.field_cot(1,bag=True)", 1.45, 6.50, 2)
    z.p("em.field_cot(2)", 2.55, 6.45, -3)
    z.p("cl.hospital_bed(seed=1)", 5.15, 6.35)
    z.p("cl.iv_stand(seed=1)", 5.98, 6.85)
    z.p("cl.iv_stand(seed=2)", 0.55, 5.75, 40)
    z.raw(lambda t: (em.pipe(t, [(3.75, 4.75, 2.28), (3.75, 7.74, 2.28)], 0.0085, "steel", seg=16), em.pipe(t, [(3.75, 4.80, 2.29), (3.75, 4.80, CEIL)], 0.004, "galvanized", seg=12),
                     ec.drape_panel(t, _T(3.75, 6.10, 0.12) @ _Rz(90), 2.35, 2.15, folds=13, depth=0.045, mat="linen", seed=4, torn=0.18)))
    z.p("cl.exam_table(seed=1)", 1.75, 3.05, 90)
    z.p("fo.floodlight_tripod(seed=2)", 3.35, 4.05, 180)
    z.p("st.medical_shelf(seed=1)", 0.012, 1.15, 90)
    z.p("st.medical_shelf(seed=2)", 0.012, 2.12, 90)
    z.p("ep.cabinet(1,'locker_green')", 0.245, 4.35, 90)
    z.p("cl.stretcher(seed=1)", 2.10, 0.48, 90)
    z.p("LK(6,2)", 4.75, 0.012, 180)
    z.p("cs.sink(seed=1)", z.LU - 0.012, 2.10, -90)
    z.p("cs.sink(seed=2)", z.LU - 0.012, 2.85, -90)
    M = z.p("cl.kitchen_table(seed=1)", 6.35, 3.55, 0)
    del M
    for (u, v, a, s) in ((5.80, 3.55, 8, "st.first_aid_kit()"), (6.05, 3.70, -20, "st.gauze_pack(1)"), (6.35, 3.45, 30, "st.bandage_roll()"), (6.55, 3.38, 0, "st.bandage_roll()"), (6.72, 3.60, 0, "st.syringe_pack()")):
        z.p(s, u, v, a, 0.862, solid=False)
    z.board(z.LU - 0.004, 5.30, -90, 2.4, 1.1, 0.95, [("PATIENTS", 0.085, -0.15, 0.86), ("BED 1 FEVER", 0.070, -0.15, 0.68), ("BED 2 LEG", 0.070, -0.15, 0.53), ("MEDS LOW", 0.085, -0.15, 0.32)], seed=3)
    z.p("cl.wheelchair(seed=1)", 7.95, 6.60, 28)
    z.p("ce.cylinder_rack(3,seed=1)", 9.0, 7.20, -90)
    z.p("cs.trash_bin(seed=1)", 0.95, 4.60, 60)
    z.p("cs.mop_bucket(seed=1)", 8.95, 0.60, 90)
    z.p("st.wood_crate(seed=1)", 3.42, 7.30, 88)
    z.p("st.carton(0.40,0.30,0.28,seed=2)", 6.5, 5.6, 15)
    z.trash(4.6, 2.4, 6, 1)
    z.debris(8.6, 4.2, 5)
    z.tubes((1.6, 4.8, 8.0), (2.2, 5.4))
    z.bulb(3.2, 3.1)
    z.kit(3.05, 4.95, 160, 1)
    z.p("ut.backpack(1,'canvas')", 0.40, 7.10, 40, auto=0.9)
    z.p("ut.tote(1)", 0.42, 0.40, 90, auto=0.9)
    z.p("ut.tote(2)", 0.42, 0.40, 87, 0.372)
    z.p("ut.boots(1)", 5.0, 4.95, 170, auto=0.9)
    z.p("ut.lantern(2)", 0.42, 0.42, 20, 0.745, solid=False)
    z.p("fa.bucket(seed=2)", 2.02, 5.45)
    z.paper(6.6, 1.5, 2.2, 1.3, 16, 1)
    z.paper(8.4, 5.4, 1.4, 1.0, 8, 2)


def guardia(cx):
    z = room(cx, "guardia")
    z.p("ek.wood_desk(2)", 3.15, 3.15, 180)
    z.p("co.office_chair(seed=2)", 3.10, 4.10, 14)
    z.p("papers(3,6,0.7,0.4)", 3.3, 3.1, 10, 0.761, solid=False)
    z.p("ek.transceiver(5,0.27,0.09,0.25)", 2.62, 3.00, 170, 0.761, solid=False)
    z.p("ar.pistol(seed=1)", 3.02, 3.32, 160, 0.777, solid=False, g="Cargo", tilt=_Rx(90))
    z.p("mu.ammo_can(seed=2)", 3.72, 3.02, 40, 0.761, solid=False, g="Cargo")
    z.rack(z.LU - 0.245, 2.05, -90, 6, 4, 1)
    z.p("fo.sandbag_wall(2.4,9,seed=3)", 3.55, 7.30, 0, g="Fence")
    z.p("em.field_cot(3,bag=True)", 0.45, 5.75, 0)
    z.p("LK(6,1,'ammo')", 4.78, 0.012, 180)
    z.p("co.notice_board(seed=2)", 0.006, 3.1, 90, 1.25)
    z.p("co.clock(seed=1)", 0.006, 4.2, 90, 2.25)
    z.cans([(4.30, 6.92, 4, 0), (4.68, 6.90, -8, 0), (4.48, 6.90, 88, 0.203), (3.80, 6.93, 12, 0)])
    z.crates(5.85, 5.10, 90, 2, 1)
    z.p("ec.drum_stove(4,[(0,0,1.18),(0,1.75,1.18),(0,1.75,2.3)])", 1.62, 6.45, 0, foot=(-0.33, 0.33, -0.36, 0.40))
    z.p("ep.pasamuro(2)", 1.62, 7.784, 0, FLUE, solid=False)
    z.p("wood_pile(0.9,0.5,3)", 2.45, 7.30, 0)
    z.p("cp.folding_chair(seed=2)", 1.30, 3.4, 60)
    z.p("fo.jerry_can(seed=1)", 5.95, 0.35, 90)
    z.p("ar.vest(seed=1)", z.LU - 0.004, 3.45, -90, 1.80)
    z.p("ar.vest(seed=2)", z.LU - 0.004, 3.95, -90, 1.80)
    z.trash(4.6, 5.0, 5, 3)
    z.tubes((1.6, 4.8), (2.2, 5.4))
    z.bulb(3.2, 3.7)
    z.p("ut.radio_set(2,3)", 3.62, 3.38, 185, 0.761, solid=False)
    z.p("ut.desk_lamp(1)", 2.52, 3.38, 200, 0.761, solid=False)
    z.p("ut.wall_shelf(1.2,1,2,'radio')", 0.004, 1.95, 90, 1.35)
    z.p("ut.tote(1)", 5.90, 6.35, 90, auto=0.9)
    z.p("ut.tote(2)", 5.90, 6.35, 94, 0.372)
    z.p("ut.duffel(1)", 0.42, 4.05, 86, auto=0.9)
    z.p("ut.boots(2,True)", 1.02, 5.30, 30, auto=0.9)
    z.p("ep.archivero(1)", 5.98, 4.35, -90)
    z.p("ut.lantern(1)", 5.98, 4.35, 0, 1.362, solid=False)
    z.paper(2.2, 1.7, 2.0, 1.2, 12, 3)


def vestibulo(cx):
    z = room(cx, "vestibulo")
    # nido de ametralladora: arma, tarimas y costales de cara a la hoja abierta de la reja (8,02; 7,40), no a la barricada
    z.p("fo.sandbag_wall(2.2,7,seed=5)", 4.87, 5.72, -44, g="Fence")
    for k in range(3):                                        # dos estibas a lo largo del arma: el trípode abre 1,45 x 1,06 m
        z.p(f"fa.pallet(seed={k})", 5.159, 4.418, 136, 0.122 * k)
        z.p(f"fa.pallet(seed={(k + 1) % 3})", 4.450, 3.685, 136, 0.122 * k)
    z.p("ar.machine_gun_tripod(seed=1)", 4.810, 4.057, 46, 0.40, g="Cargo", solid=False, cae=True)
    z.cans([(3.90, 5.25, 3, 0), (3.90, 5.00, -4, 0), (3.90, 5.12, 5, 0.203), (5.95, 3.50, 40, 0)])
    z.p("fo.sandbag_wall(1.8,7,seed=6)", 9.90, 5.10, 0, g="Fence")
    z.p("ec.scrap_wall(2.7,2.45,3,front='boards')", 4.80, 7.22, 180, g="Fence")
    z.p("ec.bar_gate(2.86,2.55,2,open_deg=(0,64),chain=False)", 8.02, 7.70, 180, g="Fence", solid=False)
    z.p("LK(9,4)", 0.012, 2.10, 90)
    z.p("LK(9,1)", 0.012, 5.05, 90)
    z.p("LK(9,2)", z.LU - 0.012, 2.60, -90)
    z.p("ek.bookcase(4,1.2,0.34,1.9,4,0.0,5)", z.LU - 0.18, 4.75, -90)
    z.p("em.school_desk(4)", 9.7, 3.6, 180)
    z.p("em.school_chair(4)", 9.7, 3.0, 180)
    z.p("papers(5,3,0.3,0.2)", 9.7, 3.6, 0, 0.761, solid=False)
    z.p("cp.hanging_sign('CHECKPOINT',1.2,seed=2)", 8.0, 5.95, 180, BEAM - 0.004, solid=False)
    z.p("fo.floodlight_tripod(seed=3)", 7.35, 3.05, 90)
    z.p("co.notice_board(seed=3)", 1.6, 0.012, 180, 1.2)
    z.p("co.notice_board(seed=4)", 11.3, 0.012, 180, 1.2)
    z.p("po.drum(seed=2)", 2.7, 7.25)
    z.p("po.drum(seed=3)", 2.05, 7.10)
    z.crates(1.35, 7.10, 90, 3, 0)
    z.p("st.bench(1.6,seed=1)", 11.2, 6.9, 0)
    z.gun(10.8, 6.85, 4, 0.452, "carbine", 301)
    z.p("ec.tin_alarm((-1.3,0,0.42),(1.3,0,0.42),6,2)", 8.02, 6.65, 0, solid=False)
    z.lights([(0.2, 3.9, 2.95), (3.2, 3.9, 3.06), (6.4, 3.9, 3.06), (9.6, 3.9, 3.06), (12.6, 3.9, 2.95)], 12, 3)
    z.trash(7.4, 2.2, 9, 3)
    z.trash(2.0, 3.8, 5, 1)
    z.debris(11.8, 6.4, 6)
    z.p("ep.archivero(1)", 9.0, 5.80, 4)
    z.p("ep.archivero(2)", 9.52, 5.85, -3)
    z.p("ut.tote(2)", 5.20, 2.95, 20, auto=0.9)
    z.p("ut.duffel(2)", 3.45, 4.35, 8, auto=0.9)
    z.p("ut.radio_set(4,2)", 9.88, 3.70, 170, 0.761, solid=False)
    z.p("ut.lantern(1)", 1.35, 7.10, 0, 0.91, solid=False)
    z.p("cl.wheelchair(seed=1)", 4.45, 1.2, 130)
    z.paper(8.9, 1.5, 2.6, 1.5, 20, 4)
    z.paper(3.0, 2.2, 2.0, 1.2, 12, 1, 60)
    z.paper(10.6, 4.6, 1.4, 1.0, 8, 2)


def herramienta(cx):
    z = room(cx, "herramienta")
    z.p("cp.shelving(1.8,seed=1)", 0.012, 1.35, 90)
    z.p("cp.shelving(1.8,seed=2)", 0.012, 3.25, 90)
    z.p("fa.workbench(seed=2)", 2.0, 7.20, 0)
    z.p("fo.tactical_generator(seed=2)", 1.35, 5.45, 90)
    z.p("ep.cabinet(2)", z.LU - 0.245, 1.1, -90)
    z.p("cp.pegboard(2.0,1.2,seed=1)", z.LU - 0.004, 2.9, -90, 0.95)
    for k, (u, v) in enumerate(((5.95, 2.1), (5.95, 2.5), (5.95, 2.9), (5.55, 2.3), (5.55, 2.72))):
        z.p(f"fo.jerry_can(seed={k % 2 + 1})", u, v, 90 + 6 * (k - 2))
    z.p("tire_stack(4,1)", 5.75, 4.45)
    z.p("tire_stack(3,2)", 5.60, 5.30)
    z.p("po.drum(seed=4)", 5.95, 7.15)
    z.p("po.drum(seed=5)", 5.30, 7.25)
    z.p("po.drum(seed=6)", 5.75, 6.50)
    z.p("fa.wheelbarrow(seed=1)", 3.35, 3.0, 25)
    z.p("fa.ladder(3.0,seed=1)", 2.30, 0.62, 180, solid=False, tilt=_Rx(-9))
    z.p("fa.shovel(seed=1)", 1.40, 0.24, 180, solid=False, tilt=_Rx(-6))
    z.p("fa.shovel(seed=2)", 1.15, 0.24, 190, solid=False, tilt=_Rx(-7))
    z.p("plank_pile(2.4,9,2)", 3.9, 5.3, 90)
    z.p("st.rope_coil(seed=1)", 2.9, 6.95, 0, 0.90, solid=False)
    z.p("cs.mop_bucket(seed=2)", 0.55, 6.5, 0)
    z.trash(2.7, 4.6, 5, 2)
    z.tubes((1.6, 4.8), (2.2, 5.4))
    z.bulb(3.0, 5.9)
    z.p("ut.tote(1)", 0.42, 0.42, 90, auto=0.9)
    z.p("ut.desk_lamp(2)", 2.75, 7.22, -30, 0.90, solid=False)
    z.p("ut.duffel(1)", 4.55, 1.35, 20, auto=0.9)
    z.paper(3.2, 1.6, 1.4, 1.0, 7, 2)


def colapsada(cx):
    """Lo que quedó del salón al pie del derrumbe (el escombro y la varilla van con la esquina)."""
    z = room(cx, "colapsada")
    z.board(z.LU - 0.004, 3.4, -90, 3.6, 1.2, 0.92, (), 0, 7)
    for k, (u, v, a, t) in enumerate(((8.1, 2.3, 100, None), (8.3, 4.2, 70, None), (7.2, 3.4, 95, None), (6.6, 5.0, 130, _Rx(92)), (8.6, 6.4, 20, _Ry(88)), (5.6, 2.6, 80, None))):
        z.p(f"em.school_desk({k % 3})", u, v, a, 0.0, tilt=t and cx.tumba(f"em.school_desk({k % 3})", t), solid=t is None)
    for k, (u, v, a, t) in enumerate(((7.4, 2.35, 80, None), (7.6, 4.8, 220, _Rx(-94)), (6.0, 3.6, 30, _Ry(90)), (8.7, 3.4, 120, None))):
        z.p(f"em.school_chair({k % 2})", u, v, a, 0.0, tilt=t and cx.tumba(f"em.school_chair({k % 2})", t), solid=t is None)
    z.debris(7.4, 5.9, 9, 0.9)
    z.debris(6.0, 1.6, 8, 0.8)
    z.trash(7.8, 1.4, 12, 1)
    z.p("ce.fluorescent()", 6.4, 3.2, 14, 1.95, solid=False, tilt=_Ry(58))


def comedor(cx):
    z = room(cx, "comedor")
    T = [(2.9, 2.55, 0, 1), (6.2, 2.55, 1, 2), (9.5, 2.55, -1, 3), (12.4, 2.60, 1, 4), (2.9, 5.55, 1, 5), (6.2, 5.55, 0, 6), (10.6, 5.55, -1, 7)]
    for k, (u, v, a, sd) in enumerate(T):
        if k in (2, 5):
            z.p("cp.folding_table(1.8,seed=1)", u, v, a)
            zt = 0.742
        else:
            z.p(f"ec.door_table({sd % 3 + 1},'{'drums' if k == 4 else 'trestle'}')", u, v, a)
            zt = 0.919 if k == 4 else 0.776
        z.p(f"tray_set({sd},{5 + k % 3},1.6,0.5)", u, v, 0, zt, solid=False)
        for s in (-1, 1):
            if k in (2, 5):
                for du in (-0.5, 0.4):
                    z.p(f"em.school_chair({k % 2})", u + du, v + s * 0.80 + z.r.uniform(-0.05, 0.05), (180 if s < 0 else 0) + z.r.uniform(-14, 14))
            elif k == 4:
                for du in (-0.55, 0.5):
                    z.p("st.beer_crate(0)" if False else "st.wood_crate(seed=2)", u + du, v + s * 0.80, z.r.uniform(-10, 10), tilt=BURO)
            else:
                z.p(f"ec.block_bench(1.9,{k % 3})", u + z.r.uniform(-0.08, 0.08), v + s * 0.76, z.r.uniform(-1.5, 1.5))
    z.p("ec.drum_stove(6,[(0,0,1.18),(0,1.25,1.18),(0,1.25,2.3)])", 8.45, 6.95, 0, foot=(-0.33, 0.33, -0.36, 0.40))
    z.p("ep.pasamuro(3)", 8.45, 7.784, 0, FLUE, solid=False)
    z.p("wood_pile(1.1,0.55,5)", 12.6, 7.35, 0)
    z.board(0.004, 4.3, 90, 3.6, 1.2, 0.92, [("RATIONS", 0.12, -1.45, 0.93), ("2 MEALS PER DAY", 0.085, -1.45, 0.72), ("WATER 3 L EACH", 0.085, -1.45, 0.54), ("COOK: MAC / LENA", 0.085, -1.45, 0.36), ("CLEAN YOUR PLATE", 0.085, 0.25, 0.80), ("OR WASH ALL", 0.085, 0.25, 0.62)], seed=5)
    z.p("cs.water_dispenser()", 15.55, 5.35, -90)
    z.p("po.drum(seed=2)", 15.75, 6.35)
    z.p("po.drum(seed=5)", 15.75, 7.05)
    z.p("fa.sack_pile(8,seed=1)", 14.45, 7.00, 0)
    z.p("st.bottle_crate(seed=1)", 13.55, 7.15, 5)
    z.p("st.bottle_crate(seed=2)", 13.57, 7.13, -4, 0.252)
    z.p("st.bench(1.6,seed=2)", 5.8, 0.40, 180)
    z.p("LK(9,2)", 8.19, 0.012, 180)
    z.p("fa.bucket(seed=1)", 15.7, 4.75)
    z.lights([(0.2, 4.05, 2.95), (3.18, 4.05, 3.06), (6.42, 4.05, 3.06), (9.66, 4.05, 3.06), (12.9, 4.05, 3.06), (16.0, 4.05, 2.95)], 14, 5)
    z.tubes((1.6, 4.8, 8.0, 11.2), (2.2, 5.8), 0.4)
    z.trash(4.6, 4.1, 5, 4)
    z.trash(13.6, 4.4, 7, 3)
    z.debris(0.9, 6.9, 6)
    z.p("ut.camp_stove(1)", 6.9, 5.42, 20, 0.742, solid=False)
    z.p("ut.wall_shelf(1.2,2,2)", z.LU - 0.004, 1.75, -90, 1.35)
    z.p("ut.tote(1)", 15.70, 2.35, 90, auto=0.9)
    z.p("ut.tote(2)", 15.70, 2.35, 84, 0.372)
    z.p("ut.tote(2)", 15.72, 1.70, 92, auto=0.9)
    z.p("ut.backpack(0,'canvas')", 0.32, 2.05, 90, auto=0.9)
    z.p("ut.duffel(2)", 11.6, 0.45, 5, auto=0.9)
    z.p("fa.sack_pile(8,seed=2)", 10.65, 7.15, 0)
    z.p("st.crate_stack(seed=1)", 0.35, 6.25, 90, auto=0.9)
    z.paper(1.6, 4.1, 1.4, 1.0, 8, 2)


def cocina(cx):
    z = room(cx, "cocina")
    z.p("cs.stove(seed=1)", 2.62, 7.34)
    z.p("cs.stove(seed=2)", 3.74, 7.34)
    z.p("cs.sink(seed=3,mirror=False)", 4.45, 7.74)
    z.p("cs.sink(seed=1,mirror=False)", 5.05, 7.74)
    z.p("cl.kitchen_table(seed=2)", 7.70, 7.20)
    z.p("tray_set(11,4,0.55,0.5)", 7.24, 7.18, 0, 0.80, solid=False)       # a los lados de lo que la mesa ya trae
    z.p("tray_set(13,3,0.30,0.35)", 7.98, 7.32, 0, 0.80, solid=False)
    z.p("cs.fridge(seed=1)", z.LU - 0.39, 5.10, -90)
    z.p("cs.fridge(seed=2)", z.LU - 0.39, 5.85, -90)
    z.p("st.grocery_shelving(seed=1)", z.LU - 0.012, 1.55, -90)
    z.p("st.grocery_shelving(seed=2)", z.LU - 0.012, 2.85, -90)
    z.p("st.grocery_shelving(seed=3)", 0.012, 5.35, 90)
    z.p("ec.door_table(3)", 4.75, 4.35, 0)
    z.p("tray_set(12,9,1.8,0.6)", 4.75, 4.35, 0, 0.776, solid=False)
    z.p("st.machete(1)", 5.15, 4.15, 30, 0.777, solid=False)
    z.p("pot_rail(1.8,1)", 4.75, 4.35, 0, CEIL - 0.001, solid=False)
    z.p("st.chest_freezer(seed=1)", 4.05, 0.45, 180)
    z.p("fa.sack_pile(8,seed=2)", 0.95, 7.00, 0)
    z.p("ce.cylinder_rack(2,seed=2,medical=False)", 1.92, 6.10, 90)
    z.p("fa.feed_sack(seed=2)", 2.10, 0.35, 170)
    z.p("fa.feed_sack(seed=3)", 2.75, 0.33, 190)
    z.p("po.drum(seed=6)", 9.25, 7.30)
    z.p("st.bottle_crate(seed=3)", 9.35, 4.35, 92)
    z.p("st.bottle_crate(seed=1)", 9.36, 4.36, 86, 0.252)
    z.p("st.carton(0.45,0.32,0.30,seed=3)", 6.55, 6.55, 12)
    z.p("fa.bucket(seed=2)", 4.75, 7.15)
    z.p("cs.trash_bin(seed=2)", 6.0, 7.40)
    z.p("st.crate_stack(seed=1)", 5.75, 0.30, 180)
    z.trash(6.9, 3.4, 5, 3)
    z.tubes((1.6, 8.0), (2.2, 5.8), 0.2)
    z.bulb(2.9, 5.6)
    z.bulb(7.6, 4.6)
    z.p("ut.wall_shelf(1.2,3,2)", 0.004, 1.95, 90, 1.35)
    z.p("ut.tote(2)", 0.42, 0.70, 90, auto=0.9)
    z.p("ut.tote(1)", 0.42, 2.10, 88, auto=0.9)
    z.p("fa.feed_sack(seed=1)", 0.38, 2.90, 80)
    z.p("ut.camp_stove(2)", 8.15, 7.10, 20, 0.862, solid=False)
    z.p("fa.sack_pile(8,seed=1)", 7.35, 0.62, 0, auto=0.9)


def armeria(cx):
    z = room(cx, "armeria")
    z.p("cp.security_cage(3.0,2.4,2.4,seed=1)", 1.62, 6.28, 0, solid=False)
    z.cx.solids.append(("armeria/jaula", [(z.M @ Vector(q))[:2] for q in ((0.05, 5.0, 0), (3.2, 5.0, 0), (3.2, 5.1, 0), (0.05, 5.1, 0))], E.Z1, E.Z1 + 2.4))
    z.crates(0.62, 7.15, 90, 4, 0)
    z.crates(1.15, 7.12, 90, 3, 1)
    z.crates(1.68, 7.15, 90, 4, 2)
    z.p("ar.mortar(seed=1)", 2.50, 6.45, 0, g="Cargo", solid=False)
    z.p("ar.launcher_tube(seed=1)", 0.55, 5.95, 90, g="Cargo")
    z.p("ar.launcher_tube(seed=2)", 0.80, 5.95, 90, g="Cargo")
    z.rack(0.30, 1.00, 90, 6, 5, 0)
    z.rack(0.30, 1.95, 90, 6, 5, 2)
    z.rack(0.30, 2.90, 90, 6, 2, 1)
    z.p("cp.crate_counter(2.4,seed=2)", 4.35, 2.95, 0)
    z.p("cp.folding_chair(seed=1)", 4.3, 3.80, 10)
    z.p("cp.workbench(seed=2)", 5.00, 7.22, 0)
    z.gun(4.75, 7.05, -5, 0.93, "assault", 301)
    z.p("LK(9,2,'ammo')", z.LU - 0.012, 5.90, -90)
    z.p("cp.pegboard(2.0,1.2,seed=1)", z.LU - 0.004, 2.90, -90, 0.95)
    for k, dv in enumerate((-0.55, -0.05, 0.45)):
        z.p(f"ar.vest(seed={k + 1})", z.LU - 0.145, 2.90 + dv, -90, 1.90, solid=False)
    z.p("ep.armario(1)", z.LU - 0.012, 1.10, -90)
    z.board(4.78, 0.004, 180, 2.85, 1.05, 0.78, [("SIGN OUT EVERY WEAPON", 0.085, -1.25, 0.80), ("CLEAN IT BEFORE RETURN", 0.080, -1.25, 0.60), ("9 MM LOW", 0.090, -1.25, 0.38), ("NO LOADED GUNS INSIDE", 0.080, -1.25, 0.18)], seed=6)
    z.p("cl.kitchen_table(seed=3)", 6.80, 5.10, 90)
    for k in range(6):
        z.p(f"mu.cardboard_ammo_box(seed={k % 3})", 6.95 + 0.085 * (k % 3), 5.36 + 0.122 * (k // 3), 90 + (k * 37 % 5) - 2, 0.862, solid=False, g="Cargo")
    for k in range(4):
        z.p("ar.magazine(seed=1)", 6.45 + 0.115 * k, 5.50, (k * 29 % 9) - 4, 0.874, solid=False, g="Cargo", tilt=_Rx(90))
    for k in range(3):
        z.p("ar.magazine(seed=1)", 6.52 + 0.125 * k, 4.78, (k * 31 % 11) - 5, 0.874, solid=False, g="Cargo", tilt=_Rx(90))
    z.p("ar.hard_case(seed=2)", 7.62, 5.10, 88, 0.0, g="Cargo")         # estuches estibados junto a la mesa, con el fusil encima
    z.p("ar.hard_case(seed=1)", 7.61, 5.12, 93, 0.17, solid=False, g="Cargo")
    z.gun(7.66, 4.62, 90, 0.33, "dmr", 302)
    z.cans([(7.6, 7.25, 0, 0), (7.6, 7.05, -3, 0), (7.6, 7.15, 4, 0.203), (8.05, 7.25, 2, 0), (8.05, 7.05, 5, 0), (3.6, 7.2, 0, 0), (3.6, 7.0, -4, 0)])
    z.p("cp.extinguisher_station(seed=1)", 1.60, 0.012, 180, solid=False)
    z.tubes((1.6, 4.8, 8.0), (2.2, 5.4), 0.2)
    z.bulb(4.4, 4.4)
    z.bulb(1.6, 6.2)
    z.trash(5.6, 1.8, 4, 1)
    z.p("ut.tote(1)", 5.55, 0.42, 0, auto=0.9)
    z.p("ut.radio_set(1,3)", 5.55, 0.42, 180, 0.370, solid=False)
    z.p("ut.tote(2)", 4.85, 0.42, 3, auto=0.9)
    z.p("ut.tote(1)", 4.85, 0.42, -4, 0.372)
    z.p("ut.duffel(1)", 3.85, 0.45, 12, auto=0.9)
    z.p("ut.desk_lamp(1)", 5.62, 7.25, -40, 0.93, solid=False)
    z.p("ut.wall_shelf(1.2,4,2,'radio')", 0.004, 4.05, 90, 1.40)
    z.p("ut.backpack(1,'paint_od')", 0.35, 4.15, 90, auto=0.9)
    z.crates(2.75, 0.55, 0, 3, 1)
    z.crates(8.85, 3.05, 90, 2, 0)
    z.paper(3.4, 5.2, 1.2, 0.9, 6, 2)


def taller(cx):
    z = room(cx, "taller")
    z.p("cp.workbench(seed=3)", 1.85, 7.20, 0)
    z.p("fa.workbench(seed=3)", 4.85, 7.15, 0)
    z.p("fo.tactical_generator(seed=1)", 8.55, 6.35, -90)
    z.p("tire_stack(5,3)", 9.05, 0.55)
    z.p("tire_stack(4,4)", 8.25, 0.55)
    z.p("tire_stack(2,5)", 8.75, 1.40)
    z.p("ce.cylinder_rack(3,seed=3)", z.LU - 0.18, 4.60, -90)
    z.p("ep.cabinet(3)", z.LU - 0.245, 3.40, -90)
    z.p("cp.pegboard(2.0,1.2,seed=1)", 0.004, 3.60, 90, 0.95)
    z.p("cp.pegboard(2.0,1.2,seed=1)", 0.004, 5.70, 90, 0.95)
    z.p("ec.door_table(2)", 4.70, 4.10, 0)
    z.p("ec.steel_plates(0.9,0.5,2,None)", 4.70, 4.05, 0, 0.812, solid=False, tilt=_T(0, -0.25, 0) @ _Rx(-90))
    z.p("cp.folding_chair(seed=3)", 4.2, 3.2, 170)
    z.p("fa.ladder(3.0,seed=2)", 5.10, 0.60, 180, solid=False, tilt=_Rx(-9))
    z.raw(lambda t: [es.sheet(t, _T(1.9 + 0.12 * k, 0.60 - 0.05 * k, 0.0) @ _Rx(-9) @ _Rz(180), 0.80, 0.004, 2.1 + 0.1 * k, "roof_metal" if k % 2 else "metal_rust", bend=0.02, seed=k, nz=14) for k in range(4)])
    z.p("plank_pile(2.6,9,4)", 3.10, 1.90, 0)
    z.p("po.drum(seed=3)", 6.02, 6.55, auto=0.9)
    z.p("po.drum(seed=4)", 6.90, 7.22)
    z.p("fa.wheelbarrow(seed=2)", 6.90, 2.70, -35)
    for k in range(3):
        z.p(f"fo.jerry_can(seed={k % 2 + 1})", 7.52 + 0.42 * k, 7.55, 0)
    z.p("fo.floodlight_tripod(seed=2)", 6.75, 5.55, 200)
    z.p("st.battery_box(seed=1)", 3.95, 4.3, 20, 0.777, solid=False)
    z.p("ek.car_battery(3)", 5.45, 4.2, 14, 0.777, solid=False)
    z.p("st.rope_coil(seed=2)", 5.75, 6.95, 0, 0.90, solid=False)
    z.tubes((1.6, 4.8, 8.0), (2.2, 5.4), 0.3)
    z.bulb(4.7, 4.1)
    z.trash(7.6, 4.0, 5, 2)
    z.p("ut.wall_shelf(1.2,5,2)", 0.004, 1.75, 90, 1.35)
    z.p("ut.tote(1)", 0.42, 1.75, 90, auto=0.9)
    z.p("ut.desk_lamp(1)", 5.55, 7.10, -20, 0.90, solid=False)
    z.p("ut.tote(2)", 9.25, 2.35, 92, auto=0.9)
    z.p("fa.bucket(seed=1)", 5.95, 3.7)
    z.paper(5.6, 2.6, 1.4, 1.0, 7, 3)


def banos(cx, nm, wreck):
    z = room(cx, nm)
    L = z.LU
    gone = [(1, "p")] if not wreck else [(0, "p"), (2, "m"), (3, "p")]
    u0 = 0.25 if not wreck else 2.35
    z.p(stall_row(4, 0.95, 1.5, 1.75, 3 + wreck, gone), u0, 7.745, 0, solid=False, tag="privados")
    for k in range(4):
        if wreck and k == 1:
            continue
        t = _T(0, 0, 0.02) @ _Rx(7) if wreck and k == 3 else None
        z.p(f"cs.toilet(seed={k % 2 + 1})", u0 + 0.95 * (k + 0.5), 7.37, 0, solid=False, tilt=t)
    side = 0.012 if not wreck else L - 0.012
    rot = 90 if not wreck else -90
    for k in range(4):
        if wreck and k == 2:
            continue
        z.p(f"cs.sink(seed={k % 3 + 1},mirror={k != 1})", side, 1.35 + 0.80 * k, rot)
    z.tubes((L * 0.3, L * 0.7), (3.4,), 0.0)
    if not wreck:
        for k, (u, v) in enumerate(((5.95, 6.95), (5.95, 6.25), (5.32, 7.2))):
            z.p(f"po.drum(seed={k + 2})", u, v)
        z.p("cs.mop_bucket(seed=1)", 5.95, 5.35, -90)
        z.p("st.jug()", 5.9, 4.7)
        z.p("st.jug()", 5.7, 4.5, 60)
        z.p("fa.bucket(seed=1)", 5.35, 6.5)
        z.p("sv.laundry_line(3.0,seed=1)", 2.4, 3.1, 0, 2.35, solid=False)
        z.p("st.bench(1.6,seed=1)", 1.9, 0.42, 180)
        z.p("LK(3,1)", 5.55, 0.012, 180)
        z.bulb(3.4, 4.4)
    else:
        # regadera improvisada: tambo sobre torre de tablones con cortina
        def shower(t):
            for (x, y) in ((0.30, 6.30), (1.25, 6.30), (0.30, 7.30), (1.25, 7.30)):
                ec.wood(t, (x, y, 0.0), (x, y, 2.02), 0.089, 0.089, "wood_grey", up=(0, 1, 0), seed=int(x * 9 + y * 3))
            for y in (6.30, 7.30):
                ec.wood(t, (0.20, y, 2.045), (1.35, y, 2.045), 0.089, 0.045, "wood_grey", seed=int(y))
            for k in range(5):
                ec.wood(t, (0.34 + 0.215 * k, 6.20, 2.088), (0.34 + 0.215 * k, 7.40, 2.088), 0.19, 0.038, "wood_grey", seed=k + 60)
            em.pipe(t, [(0.36, 6.24, 1.98), (1.20, 6.24, 1.98)], 0.0085, "steel", seg=16)
            ec.drape_panel(t, _T(0.62, 6.24, 0.10), 0.62, 1.88, folds=6, depth=0.04, mat="plastic", seed=8, torn=0.1)
            em.pipe(t, [(0.78, 6.80, 2.12), (0.78, 6.80, 1.93)], 0.013, "copper", seg=18)
            ec.lathe(t, [(0.013, 1.94), (0.030, 1.915), (0.045, 1.905), (0.045, 1.898), (0.0, 1.898)], "copper", _T(0.78, 6.80, 0), seg=32)
        z.raw(shower)
        z.p("po.drum(seed=3)", 0.78, 6.80, 0, 2.108)
        z.debris(1.8, 3.6, 10, 0.9)
        z.debris(4.6, 4.2, 7, 0.7)
        z.trash(2.9, 5.0, 6, 3)
        z.p("fa.bucket(seed=3)", 1.62, 6.0)


# ------------------------------------------------------------------------------------------------------------ planta alta
def bunk(z, u, v, rot, k):
    kinds = ["('blanket','bag')", "('bag','blanket')", "('blanket','folded')", "('blanket','bare')"]
    z.p(f"em.bunk_bed({k % 4 + 2},bedding={kinds[k % 4]})", u, v, rot, tag=f"litera{k}")


def dormitorio_1(cx):
    z = room(cx, "dormitorio_1", "Upper")
    for k, u in enumerate((1.75, 4.75, 7.95, 11.25, 14.45)):
        bunk(z, u, 6.52, 0, k)
    for k, u in enumerate((5.2, 7.6, 10.0)):
        bunk(z, u, 1.12, 180, k + 1)
    z.p("LK(9,4)", 0.012, 3.70, 90)
    z.p("ek.sofa(2)", 3.55, 2.35, 180)
    z.p("ek.rug(2.2,1.5,1)", 3.55, 3.95, 0, solid=False)
    z.p("ec.drum_stove(7,[(0,0,1.18),(0,4.35,1.18),(0,4.35,1.85)])", 5.76, 3.85, 0, foot=(-0.33, 0.33, -0.36, 0.40))
    z.p("ep.pasamuro(1)", 5.76, 7.784, 0, FLUE, solid=False)
    for v in (5.05, 6.75):                                    # cuatro metros de tiro: colgado de la losa cada 1,7 m
        z.p(f"ep.colgante({CEIL - FLUE:.3f})", 5.76, v, 0, FLUE, solid=False)
    z.p("cp.folding_table(1.8,seed=2)", 8.6, 3.95, 0)
    z.p("tray_set(21,6,1.4,0.5)", 8.6, 3.95, 0, 0.742, solid=False)
    for (u, v, a) in ((8.1, 3.25, 180), (9.1, 3.22, 172), (8.3, 4.65, 8), (9.2, 4.68, -20)):
        z.p("em.school_chair(1)", u, v, a)
    for k, v in enumerate((2.6, 3.6)):
        z.p(f"ek.bookcase({k + 5},0.9,0.30,1.9,5,0.55,0)", z.LU - 0.17, v - 0.4, -90)
    z.p("ek.bookcase(8,0.9,0.30,1.9,5,0.7,0)", 11.75, 3.75, 90)
    z.p("ek.bookcase(9,0.9,0.30,1.9,5,0.4,0)", 12.10, 3.75, -90)
    for k, u in enumerate((2.75, 6.0, 9.25, 12.45)):
        z.crates(u, 7.10 if k != 1 else 6.9, 90, 1, k)
    z.gun(2.55, 7.1, 80, 0.305, "carbine", 300)
    z.p("st.wood_crate(seed=1)", 6.4, 0.45, 90)
    z.cans([(8.85, 0.5, 90, 0), (12.9, 1.2, 40, 0)])
    z.p("sv.laundry_line(3.0,seed=2)", 12.9, 5.05, 0, 2.55, solid=False)
    z.lights([(0.2, 5.1, 2.95), (3.10, 5.1, 3.06), (6.35, 5.1, 3.06), (9.60, 5.1, 3.06), (12.85, 5.1, 3.06), (15.8, 5.1, 2.95)], 14, 8)
    z.tubes((1.6, 4.8, 8.0, 11.2, 14.4), (2.2, 5.6), 0.45)
    z.trash(10.4, 3.2, 8, 4)
    z.trash(2.2, 5.0, 4, 2)
    for k, (u, v, a) in enumerate(((3.35, 7.15, 0), (6.55, 7.15, 0), (9.95, 7.15, 0), (13.0, 7.15, 0), (6.35, 1.05, 90), (8.85, 1.35, 90), (11.35, 0.95, 90))):
        z.kit(u, v, a, k)
    z.p("ut.wall_shelf(1.2,1,2,'radio')", 0.004, 6.65, 90, 1.40)
    z.p("ut.tote(1)", 2.35, 4.30, 70, auto=0.9)
    z.p("ut.camp_stove(1)", 9.15, 4.02, 0, 0.742, solid=False)
    z.paper(12.9, 2.6, 2.4, 1.4, 18, 1)
    z.paper(3.2, 5.2, 1.6, 1.0, 8, 2)


def mando(cx):
    z = room(cx, "mando", "Upper")
    z.p("ek.rug(2.6,1.9,3)", 3.6, 4.65, 0, solid=False)
    z.p("ek.wood_desk(1)", 3.6, 4.35, 180, 0.0085)
    z.p("co.office_chair(seed=1)", 3.55, 5.40, -10)
    z.p("papers(9,5,0.5,0.35)", 3.85, 4.35, 0, 0.770, solid=False)
    z.p("ar.pistol(seed=2)", 3.60, 4.62, 200, 0.786, solid=False, g="Cargo", tilt=_Rx(90))
    z.p("mu.ammo_can(seed=1)", 4.15, 4.20, 30, 0.770, solid=False, g="Cargo")
    z.p("tray_set(31,2,0.3,0.2)", 3.05, 4.25, 0, 0.770, solid=False)
    z.p("ek.radio_station(1)", 0.395, 3.55, 90)
    z.p("cp.folding_chair(seed=2)", 1.15, 3.6, -78)
    z.p("ek.sofa(5,2.0,'fabric')", z.LU - 0.47, 4.55, -90)
    z.p("ek.wall_map(1.5,1.05,3)", z.LU - 0.003, 4.55, -90, 1.22)
    z.p("ek.bookcase(1)", 5.62, 0.175, 180)
    z.p("ep.archivero(1)", 4.74, 0.34, 180)
    z.p("ep.archivero(2)", 4.24, 0.34, 180)
    z.p("ek.safe(2)", 3.66, 0.27, 180)
    z.p("LK(4,2,'ammo')", 2.10, 0.012, 180)
    z.rack(5.70, 7.35, 0, 6, 3, 2)
    z.crates(8.95, 7.20, 90, 3, 1)
    z.crates(8.42, 7.22, 90, 2, 2)
    z.p("fo.jerry_can(seed=2)", 1.55, 7.35, 10)
    z.p("em.field_cot(5,bag=True)", 1.00, 6.05, 90)
    z.p("ar.vest(seed=3)", 0.004, 5.10, 90, 1.85)
    z.p("ce.ceiling_fan(seed=1)", 4.6, 3.3, 20, CEIL, solid=False)
    z.bulb(3.4, 4.5, 1.05)
    z.bulb(1.3, 3.6)
    z.tubes((8.0,), (2.2, 5.8), 0.0)
    z.trash(6.4, 4.6, 4, 2)
    z.p("ut.desk_lamp(1)", 4.22, 4.62, 200, 0.770, solid=False)
    z.p("ut.radio_set(1,3)", 3.17, 4.62, 170, 0.770, solid=False)
    z.p("LK(3,1,'ammo')", z.LU - 0.012, 2.45, -90)
    z.p("LK(3,1)", z.LU - 0.012, 6.10, -90)
    z.p("ut.tote(2)", 0.42, 2.10, 90, auto=0.9)
    z.p("ut.tote(1)", 0.42, 2.10, 87, 0.372)
    z.p("ut.wall_shelf(1.2,6,2,'radio')", 0.004, 6.70, 90, 1.45)
    z.p("ut.duffel(1)", 6.85, 3.05, 25, auto=0.9)
    z.p("ut.backpack(0,'paint_od')", 6.45, 7.10, 10, auto=0.9)
    z.p("ut.boots(1)", 2.25, 6.45, -80, auto=0.9)
    z.p("fo.jerry_can(seed=1)", 1.98, 7.38, 4)
    z.paper(5.9, 1.7, 1.8, 1.1, 14, 3)
    z.paper(1.7, 4.7, 1.2, 0.9, 6, 2)


def dormitorio_2(cx):
    z = room(cx, "dormitorio_2", "Upper")
    for k, (u, v, a) in enumerate(((1.35, 6.45, 2), (2.75, 6.50, -2), (4.75, 6.45, 1), (6.10 - 0.35, 6.50, -3), (8.25, 6.45, 3))):
        z.p(f"em.field_cot({k % 3 + 1},bag={k % 3 != 2})", u, v, a)
    for k, u in enumerate((3.2, 4.6)):
        z.p(f"em.field_cot({k + 1},bag={k == 0})", u, 1.20, 180)
    z.p("LK(9,4)", z.LU - 0.012, 3.30, -90)
    z.board(0.004, 3.95, 90, 3.6, 1.2, 0.92, [("DAYS SINCE LAST RAID", 0.085, -0.1, 0.95), ("LIGHTS OUT 2200", 0.085, -0.1, 0.25)], 38, 9)
    z.p("cp.folding_table(1.8,seed=1)", 5.6, 3.75, 90)
    z.p("tray_set(41,6,1.4,0.5)", 5.6, 3.75, 90, 0.742, solid=False)
    for (u, v, a) in ((4.85, 3.4, 92), (4.88, 4.2, 80), (6.35, 3.3, -84), (6.32, 4.15, -100)):
        z.p("cp.folding_chair(seed=1)", u, v, a)
    z.crates(2.05, 7.2, 90, 1, 1)
    z.crates(6.75, 7.2, 90, 2, 0)
    z.p("st.wood_crate(seed=3)", 3.9, 0.35, 90)
    z.gun(6.6, 7.2, 90, 0.607, "carbine", 303)
    z.p("sv.laundry_line(3.0,seed=3)", 6.6, 1.9, 0, 2.5, solid=False)
    z.p("fa.bucket(seed=1)", 6.6, 0.4)
    z.bulb(5.6, 3.8, 1.0)
    z.tubes((1.6, 8.0), (2.2, 5.4), 0.2)
    z.trash(2.3, 4.2, 6, 4)
    z.debris(8.8, 1.0, 5)
    for k, (u, v, a) in enumerate(((2.05, 6.35, 0), (3.72, 7.00, 0), (7.15, 6.20, 0), (3.90, 1.35, 90))):
        z.kit(u, v, a, k + 1)
    z.p("ut.tote(1)", 0.42, 1.15, 90, auto=0.9)
    z.p("ut.duffel(2)", 5.7, 0.85, 80, auto=0.9)
    z.p("ut.camp_stove(2)", 5.65, 4.35, 0, 0.742, solid=False)
    z.paper(1.7, 2.2, 1.8, 1.2, 14, 1, 80)


def nido(cx):
    z = room(cx, "nido", "Upper")
    z.p("fo.sandbag_ring(1.15,8,seed=4,opening_deg=95)", 7.15, 5.75, -35, g="Fence")
    z.p("em.school_desk(2)", 6.85, 5.95, 150, solid=False)
    z.p("ar.rifle(seed=302,kind='dmr')", 7.35, 5.55, 139, 0.90, solid=False, g="Cargo")
    z.p("em.school_chair(2)", 7.30, 5.45, 145, solid=False)
    z.cans([(7.70, 6.02, 30, 0), (7.62, 6.25, 24, 0)], solid=False)
    z.p("em.sleeping_bag(3)", 8.75, 3.3, 4)
    z.board(z.LU - 0.004, 3.9, -90, 3.6, 1.2, 0.92, [("GATE 60 M", 0.10, -1.3, 0.90), ("ROAD 140 M", 0.10, -1.3, 0.70), ("WATER TOWER 310 M", 0.10, -1.3, 0.50), ("DO NOT SHOOT AT DOGS", 0.09, 0.1, 0.30)], 9, 8)
    for k, (u, v, a, t) in enumerate(((5.9, 1.5, 85, None), (5.2, 2.3, 100, None), (8.6, 1.6, 70, _Rx(92)))):
        z.p(f"em.school_desk({k % 3})", u, v, a, 0, tilt=t and cx.tumba(f"em.school_desk({k % 3})", t), solid=t is None)
    z.p("em.school_chair(1)", 5.35, 1.55, 120, 0, tilt=cx.tumba("em.school_chair(1)", _Rx(-94)), solid=False)
    z.p("fo.jerry_can(seed=1)", 9.1, 5.1, 80)
    z.p("st.wood_crate(seed=2)", 9.05, 6.6, 85, tilt=BURO)
    z.debris(5.4, 3.6, 10, 0.9)
    z.debris(4.0, 1.3, 9, 0.8)
    z.trash(8.0, 2.2, 6, 5)
    z.p("ut.duffel(1)", 8.95, 4.35, 70, auto=0.9)
    z.p("ut.lantern(2)", 9.05, 6.6, 0, 0.303, solid=False)
    z.p("ut.boots(2,True)", 8.1, 3.6, 200, auto=0.9)
    z.p("ut.backpack(1,'paint_od')", 9.20, 2.35, -80, auto=0.9)
    z.paper(6.4, 2.6, 2.2, 1.3, 16, 4)


def dormitorio_3(cx):
    z = room(cx, "dormitorio_3", "Upper")
    for k, (u, v, a) in enumerate(((1.25, 6.45, 0), (3.95 - 0.6, 6.45 - 0.1, 2), (5.05, 6.45, -2), (7.35, 6.45, 1), (8.75, 6.40, 0))):
        z.p(pallet_bed(k + 1, k % 4), u, v, a, tag=f"cama{k}")
    z.p(pallet_bed(8, 1), z.LU - 1.12, 3.2, -90, tag="cama8")
    z.p(pallet_bed(9, 2), z.LU - 1.12, 1.7, -90, tag="cama9")
    z.raw(lambda t: (em.pipe(t, [(4.15, 4.85, 2.2), (4.15, 7.72, 2.2)], 0.0035, "galvanized", seg=10), ec.drape_panel(t, _T(4.15, 6.2, 0.14) @ _Rz(90), 2.5, 2.05, folds=9, depth=0.06, mat="fabric", seed=14, torn=0.25),
                     em.pipe(t, [(6.25, 4.85, 2.2), (6.25, 7.55, 2.2)], 0.0035, "galvanized", seg=10), ec.drape_panel(t, _T(6.25, 6.2, 0.14) @ _Rz(90), 2.3, 2.05, folds=8, depth=0.06, mat="canvas", seed=15, torn=0.3)))
    z.board(0.004, 3.2, 90, 3.6, 1.2, 0.92, (), 24, 12)
    z.p("LK(9,2)", 4.95, 0.012, 180)
    z.p("ek.rug(2.2,1.5,5)", 4.3, 3.2, 4, solid=False)
    z.p("st.wood_crate(seed=1)", 4.2, 3.2, 20, 0.008, tilt=BURO)
    z.p("tray_set(51,3,0.3,0.2)", 4.2, 3.2, 0, 0.312, solid=False)
    for (u, v, a) in ((3.4, 3.4, 80), (5.1, 2.9, -70)):
        z.p("em.school_chair(0)", u, v, a, 0.008)
    z.p("ep.cabinet(2)", 7.35, 0.262, 180)
    z.crates(2.35, 7.2, 90, 1, 2)
    z.bulb(4.3, 3.3)
    z.tubes((1.6, 4.8, 8.0), (2.2, 5.4), 0.4)
    z.trash(6.4, 3.9, 6, 5)
    for k, (u, v, a) in enumerate(((2.32, 6.35, 0), (6.15, 5.95, 90), (6.75, 2.45, -90))):
        z.kit(u, v, a, k + 2)
    z.p("ut.duffel(2)", 8.9, 0.55, 5, auto=0.9)
    z.p("ut.tote(2)", 0.42, 0.75, 90, auto=0.9)
    z.p("ut.backpack(1,'canvas')", 0.34, 4.95, 90, auto=0.9)
    z.p("ut.camp_stove(1)", 5.0, 3.95, 0, solid=False)
    z.p("ut.wall_shelf(1.2,2,2)", z.LU - 0.004, 5.05, -90, 1.40)
    z.paper(2.2, 2.2, 2.0, 1.2, 14, 1)


def dormitorio_4(cx):
    z = room(cx, "dormitorio_4", "Upper")
    for k, u in enumerate((1.05, 4.55, 5.75, 8.55)):
        bunk(z, u, 6.52, 0, k + 2)
    bunk(z, 3.0, 1.12, 180, 0)
    bunk(z, 5.0, 1.12, 180, 3)
    z.p("LK(9,4)", 0.012, 3.55, 90)
    z.p("ec.door_table(1)", 5.2, 3.95, 0)
    z.p("tray_set(61,7,1.7,0.6)", 5.2, 3.95, 0, 0.776, solid=False)
    z.p("ec.block_bench(1.9,1)", 5.2, 4.72, 0)
    z.p("ec.block_bench(1.9,2)", 5.2, 3.18, 0)
    z.crates(2.35, 7.1, 90, 2, 1)
    z.crates(7.35, 7.1, 90, 1, 2)
    z.p("LK(6,1)", z.LU - 0.012, 3.2, -90)
    z.p("sv.laundry_line(3.0,seed=1)", 1.2, 5.2, 0, 2.5, solid=False)
    z.cans([(4.0, 0.5, 90, 0), (7.4, 6.42, 90, 0)])
    z.bulb(5.2, 3.95, 1.0)
    z.tubes((1.6, 8.0), (2.2, 5.4), 0.3)
    z.trash(7.9, 3.0, 6, 3)
    for k, (u, v, a) in enumerate(((2.75, 6.20, 0), (7.15, 5.95, 90), (6.40, 1.15, 90), (1.55, 0.95, 90))):
        z.kit(u, v, a, k)
    z.p("ut.duffel(1)", 7.95, 2.0, 30, auto=0.9)
    z.p("ut.camp_stove(1)", 4.75, 4.05, 0, 0.776, solid=False)
    z.p("ut.wall_shelf(1.2,3,2)", z.LU - 0.004, 5.15, -90, 1.40)
    z.paper(3.0, 5.0, 1.8, 1.1, 12, 3)


def aula(cx):
    z = room(cx, "aula", "Upper")
    r = z.r
    z.board(z.LU - 0.004, 4.1, -90, 3.6, 1.2, 0.92, [("HISTORY TEST FRIDAY", 0.10, -1.45, 0.86), ("PAGES 40 TO 52", 0.085, -1.45, 0.64)], 0, 10)
    z.p("ek.wood_desk(4,1.4,0.70)", 8.35, 5.85, 84)
    z.p("em.school_chair(2)", 9.24, 5.95, 80)
    for i, u in enumerate((1.05, 2.35, 3.65, 4.95, 6.15)):
        for j, v in enumerate((1.60, 2.95, 4.80, 6.10)):              # pasillo de 1 m al centro: los volcados no cierran el paso
            q = r.random()
            if (i, j) in ((4, 0), (0, 3), (2, 2)):
                continue
            du, dv, da = r.uniform(-0.10, 0.10), r.uniform(-0.10, 0.10), r.uniform(-9, 9)
            if q < 0.16:
                z.p(f"em.school_desk({(i + j) % 3})", u + du, v + dv, 90 + da, 0, tilt=cx.tumba(f"em.school_desk({(i + j) % 3})", _Ry(90)))
            else:
                z.p(f"em.school_desk({(i + j) % 3})", u + du, v + dv, 90 + da)
                if q > 0.7:
                    z.p(f"papers({i + j},2,0.2,0.15)", u + du, v + dv, 90, 0.761, solid=False)
            if q < 0.30:
                z.p(f"em.school_chair({j % 2})", u - 0.62, v + dv, 90 + da * 3, 0, tilt=cx.tumba(f"em.school_chair({j % 2})", _Rx(-94)), solid=False)
            elif q < 0.88:
                z.p(f"em.school_chair({j % 2})", u + du - 0.50, v + dv, 90 + da)
    z.p("ek.bookcase(12,0.9,0.30,1.7,4,0.5,0)", 2.0, 0.165, 180)
    z.p("co.clock(seed=2)", z.LU - 0.004, 4.1, -90, 2.55)
    z.p("co.notice_board(seed=6)", 4.2, 0.006, 180, 1.1)
    z.raw(lambda t: _at(t, _T(5.4, 7.0, 0), lambda q: idr.broken_chair(q, r)))
    z.tubes((1.6, 4.8, 8.0), (2.2, 5.4), 0.1)
    z.bulb(5.6, 4.0, 0.55)
    for (u, v) in ((2.9, 2.4), (5.4, 3.8), (7.3, 3.0), (1.6, 6.9), (8.2, 7.1)):
        z.trash(u, v, 9, 0)
    z.debris(0.8, 7.0, 8, 0.6)
    z.debris(6.9, 7.1, 7, 0.6)
    z.p("ut.chair_pile(1)", 2.9, 7.50, 0, auto=0.9)
    for (u, v, a, k) in ((1.9, 2.4, 0, 4), (4.3, 2.4, 40, 1), (4.2, 5.2, 80, 4), (7.4, 2.2, 0, 1), (7.3, 4.6, 90, 4), (1.6, 4.0, 60, 1)):
        z.paper(u, v, 2.2 if k == 1 else 2.6, 1.3 if k == 1 else 1.5, 16 if k == 1 else 20, k, a)


def municiones(cx):
    z = room(cx, "municiones", "Upper")
    z.p("mu.crate_pallet(6,seed=1)", 2.0, 6.95, 0, g="Cargo")
    z.p("mu.shell_pallet(seed=1)", 3.7, 7.15, 0, g="Cargo")
    z.p("mu.shell_pallet(seed=1)", 4.6, 7.15, 4, g="Cargo")
    for k, (u, n) in enumerate(((5.45, 4), (5.92, 3), (7.05, 4), (7.52, 4), (7.99, 2))):
        z.crates(u, 7.10, 90, n, k)
    z.p("ep.armario(2)", z.LU - 0.012, 1.10, -90)
    z.p("ep.armario(3)", z.LU - 0.012, 2.20, -90)
    z.p("LK(9,2,'ammo')", z.LU - 0.012, 4.40, -90)
    z.p("cp.shelving(1.8,seed=2)", 0.012, 5.10, 90)
    z.p("cp.shelving(1.8,seed=1)", 0.012, 3.10, 90)
    z.p("ec.door_table(3)", 4.75, 3.85, 0)
    for k in range(10):
        z.p(f"mu.cardboard_ammo_box(seed={k % 3})", 4.05 + 0.135 * (k % 5), 3.95 + 0.095 * (k // 5), 0, 0.777, solid=False, g="Cargo")
    z.p("mu.ammo_can(seed=0,open=True)", 5.15, 3.8, 20, 0.777, solid=False, g="Cargo")
    z.p("mu.ammo_can(seed=1)", 5.5, 3.95, -10, 0.777, solid=False, g="Cargo")
    z.p("papers(14,3,0.3,0.2)", 4.9, 3.55, 0, 0.777, solid=False)
    z.p("cp.folding_chair(seed=2)", 4.7, 3.05, 175)
    z.board(4.78, 0.004, 180, 2.85, 1.05, 0.78, [("5.56    4200", 0.095, -1.2, 0.78), ("7.62    1150", 0.095, -1.2, 0.56), ("9 MM     300", 0.095, -1.2, 0.34), ("COUNT EVERY SUNDAY", 0.075, 0.05, 0.60)], 0, 11)
    L = []
    for i in range(4):
        for j in range(2):
            L.append((2.3 + 0.36 * i, 0.55 + 0.19 * j, 0, 0))
            if i < 3:
                L.append((2.42 + 0.36 * i, 0.55 + 0.19 * j, 2, 0.203))
    z.cans([(u + 4.2, v - 0.2, a, q) for (u, v, a, q) in L])
    z.p("cp.extinguisher_station(seed=2)", 2.1, 0.012, 180, solid=False)
    z.bulb(4.75, 3.9, 0.9)
    z.tubes((1.6, 8.0), (2.2, 5.4), 0.0)
    z.trash(2.6, 5.2, 4, 1)
    z.p("ut.desk_lamp(1)", 3.98, 3.62, 30, 0.777, solid=False)
    z.p("ut.radio_set(2,2)", 5.55, 3.65, 170, 0.777, solid=False)
    z.p("ut.tote(1)", 0.42, 6.55, 90, auto=0.9)
    z.p("ut.tote(2)", 0.42, 6.55, 86, 0.372)
    z.p("ut.lantern(1)", 0.45, 6.52, 0, 0.745, solid=False)
    z.p("ut.duffel(1)", 7.7, 0.55, 8, auto=0.9)
    z.crates(8.56, 6.90, 90, 4, 2)
    z.crates(9.06, 6.90, 90, 3, 0)
    z.paper(3.2, 2.3, 1.4, 1.0, 7, 2)


def celda(cx):
    z = room(cx, "celda", "Upper")
    v = 4.15
    w = z.LU / 3
    for k in range(3):
        z.p(f"ec.bar_gate({w - 0.012:.3f},{BEAM - 0.02:.2f},{k + 1},leaves=1,open_deg=({[0, 52, 0][k]},),plate=0.16,spikes=False,chain=False)", w * (k + 0.5), v, 0, g="Fence", solid=False, tag="reja")
    z.cx.solids.append(("celda/reja", [(z.M @ Vector(q))[:2] for q in ((0, v, 0), (w, v, 0), (w, v + 0.05, 0), (0, v + 0.05, 0))], E.Z2, E.Z2 + 3))
    z.raw(lambda t: em.used_mattress(t, _T(0.62, 6.45, 0.002) @ _Rz(3), 1.85, 0.78, 0.11, 5, "linen"))
    z.raw(lambda t: em._blanket(t, _T(0.62, 6.45, 0.002) @ _Rz(3), 0.78, 1.85, 0.108, "canvas", 1, 7))
    z.raw(lambda t: em.used_mattress(t, _T(5.75, 6.30, 0.002) @ _Rz(-4), 1.85, 0.78, 0.11, 6, "canvas"))
    z.p("fa.bucket(seed=2)", 2.0, 7.3)
    z.p("shackles(1)", 0.004, 4.95, 90, 0.72, solid=False)
    z.p("shackles(2)", z.LU - 0.004, 4.95, -90, 0.72, solid=False)
    z.p("em.school_desk(1)", 1.35, 2.2, 180)
    z.p("em.school_chair(1)", 1.35, 1.55, 180)
    z.p("tray_set(71,2,0.25,0.2)", 1.35, 2.2, 0, 0.761, solid=False)
    z.p("LK(6,2)", z.LU - 0.012, 1.9, -90)
    z.p("st.bench(1.6,seed=2)", 1.35, 0.55, 180)
    z.gun(0.66, 0.55, 5, 0.452, "assault", 303)
    z.bulb(3.2, 2.4)
    z.debris(3.6, 7.0, 6, 0.5)
    z.trash(4.4, 5.6, 4, 2)
    z.p("ut.lantern(1)", 1.98, 0.55, 0, 0.452, solid=False)
    z.p("ut.boots(2,True)", 1.35, 5.35, 100, auto=0.9)
    z.p("ut.radio_set(1,2)", 1.55, 2.05, 180, 0.761, solid=False)
    z.p("ut.wall_shelf(1.2,1,2,'radio')", 0.004, 2.55, 90, 1.40)
    z.paper(3.6, 2.4, 1.6, 1.1, 10, 3)


# ------------------------------------------------------------------------------------------------------------ pasillos
def pasillos(cx):
    for lv, g, seeds in ((1, "Furniture", 200), (2, "Upper", 240)):
        z = Zone(cx, f"pasillo{lv}", _T(0, 0, E.FZ[lv]), group=g)
        V = {1: (1, 2, 3, 10, 12, 13), 2: (1, 2, 6, 9, 12)}[lv]
        for k, i in enumerate(V):                             # casilleros bajo las ventilas, de espaldas a los salones
            z.p(f"LK({9 if k % 3 else 8},{(k + lv) % (4 if k % 3 else 3) + 1})" if i < 13 else "LK(8,2)", E.XI[i] + E.B / 2 - (0.10 if i == 13 else 0), E.F + 0.082, 180)
        z.trash(5.2, 9.2, 8, 2)
        z.trash(33.0, 9.3, 9, 3)
        z.debris(38.0, 9.0, 8, 0.6)
        z.p("st.bench(1.6,seed=1)" if lv == 1 else "em.school_chair(1)", 9.35, 14.2 if lv == 1 else 13.2, 90 if lv == 1 else -80)
        for x in range(6):
            z.p("ce.fluorescent()", 4.0 + 7.4 * x, 9.1, 0, CEIL, solid=False)
        for k, (i0, i1) in enumerate(((1, 5), (9, 13)) if lv == 1 else ((2, 6), (8, 12))):         # series de focos por debajo de las trabes
            z.lights([(E.XI[i], 9.55, BEAM - 0.01) for i in range(i0, i1 + 1)], 13, 11 + 4 * lv + k)
    z = Zone(cx, "galerias1", _T(0, 0, E.Z1))
    z.p("po.drum(seed=2)", 8.55, 30.65)
    z.p("po.drum(seed=3)", 8.55, 31.30)
    z.p("st.crate_stack(seed=1)", 8.45, 20.0, 90)
    z.p("LK(9,3)", 8.082, 28.32, 90)
    z.p("LK(9,4)", E.W - 8.082, 18.60, -90)
    z.p("fa.wheelbarrow(seed=1)", 36.0, 33.6, 10)
    z.p("tire_stack(3,2)", 36.75, 15.4)
    z.p("st.bench(1.6,seed=2)", 36.95, 24.9, -90)
    z.p("fo.sandbag_wall(1.8,8,seed=8)", 11.4, 37.6, 90, g="Fence")
    z.crates(12.6, 38.45, 0, 2, 1)
    z.p("po.drum(seed=5)", 33.6, 38.4)
    z.p("em.school_desk(1)", 30.6, 38.45, 170)
    z.p("cp.extinguisher_station(seed=1)", 27.4, 38.905, 0, solid=False)
    z.trash(20.0, 37.6, 7, 3)
    z.trash(9.3, 28.2, 6, 2)
    z.trash(36.2, 22.2, 6, 2)
    z = Zone(cx, "galerias2", _T(0, 0, E.Z2), group="Upper")
    z.p("LK(8,3)", 8.082, 18.60, 90)
    z.p("LK(9,2)", E.W - 8.082, 25.08, -90)
    z.p("fo.sandbag_wall(1.8,7,seed=9)", 21.8, 10.62 - 0.72, 0, g="Fence")
    z.p("cp.folding_chair(seed=3)", 22.7, 9.35, 180 + 8)
    z.p("sv.laundry_line(3.0,seed=1)", 10.05, 30.2, 90, 2.45, solid=False)
    z.p("sv.laundry_line(3.0,seed=2)", 35.0, 17.2, 90, 2.45, solid=False)
    z.p("em.school_chair(0)", 9.75, 32.45, 60)
    z.p("st.wood_crate(seed=1)", 9.8, 33.7, 10)
    z.p("po.drum(seed=4)", 36.8, 34.4)
    z.trash(24.0, 37.7, 7, 4)
    z.trash(9.2, 23.0, 5, 3)
    z.debris(36.3, 11.6, 8, 0.7)
    # papeles regados, cables de la planta de luz y bultos en los pasillos
    for lv, g in ((1, "Furniture"), (2, "Upper")):
        q = Zone(cx, f"papeles{lv}", _T(0, 0, E.FZ[lv]), group=g)
        for k, (x, y, a) in enumerate(((6.4, 9.3, 0), (11.2, 9.0, 10), (15.6, 9.4, -8), (28.8, 9.2, 4), (32.4, 9.0, 0), (37.4, 9.4, 12), (42.0, 9.1, 0), (9.3, 16.4, 90), (9.2, 24.0, 85), (36.2, 13.6, 90), (36.1, 30.6, 95), (17.2, 37.7, 0), (32.0, 37.6, 6))):
            q.paper(x, y, (2.6, 2.2, 2.6)[k % 3], (1.5, 1.3, 1.5)[k % 3], (20, 16, 20)[k % 3], (4, 1, 4)[k % 3], a)
        X = [E.XI[i] for i in range(1, 14)]
        zc = E.H - E.BM - 0.061
        q.p(ut.cable_run([(x, E.F + 0.30, zc) for x in X], 5, 0.16, 3 + lv), 0, 0, 0, 0, solid=False, tag="cables")
        q.p(ut.cable_run([(E.F + 0.32, y, zc) for y in E.YJ], 4, 0.16, 5 + lv), 0, 0, 0, 0, solid=False, tag="cables")
        q.p(ut.cable_run([(E.W - E.F - 0.32, y, zc) for y in E.YJ], 4, 0.16, 7 + lv), 0, 0, 0, 0, solid=False, tag="cables")
    z = Zone(cx, "bultos1", _T(0, 0, E.Z1))
    z.p("fo.sandbag_wall(1.8,8,seed=8)", 33.6, 9.42, 90, g="Fence")
    z.p("ep.archivero(1)", 34.05, 10.00, 180)
    z.p("ep.archivero(2)", 34.55, 9.98, 178)
    z.p("ut.duffel(1)", 6.9, 9.95, 6, auto=0.9)
    z.p("cl.wheelchair(seed=1)", 14.1, 9.72, 200)
    z.p("st.wood_crate(seed=1)", 4.45, 10.0, 4, tilt=BURO)
    z.p("ut.lantern(1)", 4.45, 10.0, 0, 0.303, solid=False)
    z.p("ut.tote(1)", 8.42, 24.35, 90, auto=0.9)
    z.p("ut.tote(2)", 36.95, 21.4, 92, auto=0.9)
    z = Zone(cx, "bultos2", _T(0, 0, E.Z2), group="Upper")
    z.p("ut.duffel(2)", 28.2, 9.95, -6, auto=0.9)
    z.p("ep.archivero(1)", 41.2, 10.0, 180)
    z.p("em.school_desk(1)", 6.4, 9.85, 176)
    z.p("ut.backpack(0,'canvas')", 22.0, 9.35, 170, auto=0.9)
    z.p("ut.lantern(2)", 23.35, 9.35, 0, solid=False)
    z.p("ut.tote(1)", 8.42, 24.35, 90, auto=0.9)


# ------------------------------------------------------------------------------------------------------------ gimnasio
def gimnasio(cx):
    z = Zone(cx, "gim", _T(0, 0, E.Z1), group="Camp")
    cxm = E.W / 2
    z.p("ec.stage(11.0,4.4,0.95,3,3.7)", cxm, 52.15, 0, solid=False)
    z.p("er.gallery(3.6,1.55,3.6,-1)", 6.5 * E.B, E.YG + 0.20, 0, solid=False)    # balcón del vano alto, con su escalera
    cx.solids.append(("gim/escalera", [(16.1, E.YG + 0.92), (19.3, E.YG + 0.92), (19.3, E.YG + 1.76), (16.1, E.YG + 1.76)], E.Z1, E.Z2))
    cx.solids.append(("gim/escenario", [(cxm - 5.5, 52.15), (cxm + 5.5, 52.15), (cxm + 5.5, 56.6), (cxm - 5.5, 56.6)], E.Z1, E.Z1 + 0.9))
    s = Zone(cx, "escenario", _T(0, 0, E.Z1 + 0.952), group="Camp")
    s.p("ek.rug(3.0,2.0,7)", cxm, 53.9, 0, solid=False)
    s.p("ek.sofa(3)", cxm - 0.2, 55.35, 0)
    s.p("ek.sofa(4,2.0,'vinyl',False)", cxm - 2.75, 54.6, 52)
    s.p("ek.wood_desk(3)", cxm + 2.6, 54.9, -20)
    s.p("tray_set(81,5,1.0,0.4)", cxm + 2.6, 54.9, -20, 0.761, solid=False)
    s.p("ek.bookcase(3,0.9,0.30,1.9,5,0.3,4)", cxm + 4.1, 56.1, 0)
    s.crates(cxm - 4.4, 55.9, 0, 3, 0)
    s.crates(cxm - 3.6, 56.0, 0, 2, 1)
    s.p("fo.floodlight_tripod(seed=2)", cxm - 4.3, 53.7, -60)
    s.p("st.wood_crate(seed=2)", cxm - 1.2, 54.0, 20, 0.008, tilt=BURO)
    s.p("tray_set(82,3,0.3,0.2)", cxm - 1.2, 54.0, 0, 0.312, solid=False)
    s.gun(cxm - 0.7, 55.25, 12, 0.46, "assault", 300)
    # gradas con ropa y bolsas
    z.p("ec.bleachers(9.0,5,3,missing={(1,'f'),(3,'s')})", 11.75, 46.3, 90)
    for (k, y, sd) in ((0, 43.4, 1), (2, 45.2, 2), (4, 47.6, 3), (1, 49.3, 4)):
        zz = 0.432 + 0.203 * k
        z.p(f"FB({sd})", 11.75 - 0.16 - 0.61 * k, y, 0, zz + 0.03, solid=False)
    z.p("ec.basket(1)", 8.52, 47.9, 90, solid=False)
    z.p("ec.basket(2,1.2,0.9)", 36.84, 47.9, -90, solid=False)
    for k, y in enumerate((42.45, 45.4, 48.35)):
        z.p(f"ec.patched_tent(2.5,1.9,1.45,{k + 1})", 15.6, y, 90)
        if k != 1:
            z.p(f"em.sleeping_bag({k + 5})", 15.5, y - 0.35, 90, 0.004, solid=False)
        z.p(f"mu.ammo_crate('rifle',seed={k})", 15.0, y + 0.50, 90, 0.004, solid=False, g="Cargo")
    for k, y in enumerate((49.6, 46.4)):
        z.p(f"ec.patched_tent(2.5,1.9,1.45,{k + 5})", 31.0, y, -90)
        z.p(f"em.sleeping_bag({k + 8})", 31.1, y + 0.3, -90, 0.004, solid=False)
    # fuego y bancas al centro
    z.p("ec.burn_barrel(2)", cxm, 46.6)
    for k in range(4):
        a = 90 * k + 45
        z.p(f"ec.block_bench(1.9,{k % 3})", cxm + 1.75 * math.cos(math.radians(a)), 46.6 + 1.75 * math.sin(math.radians(a)), a + 90)
    z.p("wood_pile(1.4,0.6,7)", cxm + 3.4, 50.9, 0)
    # mesa de planes y de armas
    z.p("ec.door_table(2)", 27.4, 43.2, 90)
    z.p("papers(17,7,1.3,0.5)", 27.4, 43.2, 90, 0.777, solid=False)
    z.p("tray_set(83,3,1.2,0.4)", 27.4, 43.2, 90, 0.782, solid=False)
    for (x, y, a) in ((26.55, 42.8, 95), (26.5, 43.7, 80), (28.25, 43.3, -88)):
        z.p("em.school_chair(1)", x, y, a)
    z.p("cp.folding_table(1.8,seed=3)", 27.3, 40.6, 0)
    z.gun(26.6, 40.55, 5, 0.742, "carbine", 302)
    z.cans([(27.7, 40.6, 10, 0.742), (28.0, 40.65, -5, 0.742), (26.9, 40.55, 80, 0), (27.3, 40.6, 85, 0)], solid=False)
    # mirador de andamio junto a la entrada
    z.p("ec.scaffold(2,seed=2)", 34.2, 41.4, 90)
    z.p("em.school_chair(0)", 34.1, 41.0, 60, 0.16 + 3.86 + 0.022, solid=False)
    z.p("LK(9,2,'ammo')", 29.9, E.YG + 0.18, 180)
    z.p("LK(9,3)", 16.9, E.YG + 0.18, 180)
    z.rack(18.9, E.YG + 0.48, 180, 6, 3, 0)
    z.p("fo.sandbag_wall(2.4,8,seed=11)", 23.4, 41.9, 0, g="Fence")
    z.p("cp.workbench(seed=2)", 36.15, 45.3, -90)
    z.p("tire_stack(5,1)", 36.05, 50.4)
    z.p("tire_stack(4,2)", 35.2, 50.7)
    z.p("tire_stack(3,3)", 36.05, 51.45)
    z.p("po.drum(seed=2)", 35.9, 54.6)
    z.p("po.drum(seed=3)", 35.2, 55.0)
    z.p("po.drum(seed=6)", 35.95, 55.4)
    z.p("fo.tactical_generator(seed=2)", 33.0, 54.9, 0)
    for k in range(4):
        z.p(f"fo.jerry_can(seed={k % 2 + 1})", 31.7, 54.0 + 0.39 * k, 90)
    z.p("heavy_bag(2.6,1)", 31.0, 52.95, 0, 3.6, solid=False)
    z.raw(lambda t: em.pipe(t, [(31.0, 52.95, 3.6), (31.0, 52.95, 7.4)], 0.004, "galvanized", seg=10))
    z.p("ek.sofa(6,2.0,'canvas')", 12.6, 53.6, 60)
    z.p("cp.folding_table(1.8,seed=2)", 14.9, 53.9, 80)
    z.p("tray_set(84,5,1.4,0.4)", 14.9, 53.9, 80, 0.742, solid=False)
    z.p("fa.pallet(seed=1)", 10.6, 55.9, 0)
    z.p("fa.pallet(seed=2)", 10.6, 55.9, 4, 0.122)
    z.p("sv.laundry_line(3.0,seed=3)", 12.9, 51.6, 0, 2.6, solid=False)
    z.raw(lambda t: [em.pipe(t, [(x, 51.6, 0.0), (x, 51.6, 2.66)], 0.024, "steel", seg=24) for x in (12.86, 15.94)])
    for k, y in enumerate((E.GF[1], E.GF[2], E.GF[3])):
        zz = 5.0
        z.raw(lambda t, y=y: t.join(cp.string_lights(points=((8.75, y, zz), (15.7, y, zz - 0.15), (cxm, y, zz - 0.1), (29.6, y, zz - 0.15), (36.6, y, zz)), n=16, seed=k + 9)))
        for x in (15.7, cxm, 29.6):
            z.raw(lambda t, x=x, y=y: em.pipe(t, [(x, y, zz - (0.10 if x != cxm else 0.05)), (x, y, E.gz(x) - E.Z1 - 0.45)], 0.0016, "galvanized", seg=8))
        E.LIGHTS.extend([(15.7, y, E.Z1 + 4.4), (cxm, y, E.Z1 + 4.4), (29.6, y, E.Z1 + 4.4)])
    for (x, y) in ((20.0, 44.0), (25.0, 48.8), (18.8, 50.2), (33.0, 47.9), (12.6, 41.0)):
        z.trash(x, y, 8, 4)
    for k, (x, y, a) in enumerate(((17.45, 43.35, 90), (17.45, 46.5, 90), (17.4, 49.7, 90), (29.1, 47.95, -90), (29.1, 45.0, -90))):
        z.kit(x, y, a, k)
    for (x, y, a, k) in ((19.6, 41.6, 0, 4), (26.0, 45.2, 60, 1), (31.6, 43.4, 90, 4), (14.0, 40.2, 0, 1)):
        z.paper(x, y, 2.6 if k == 4 else 2.2, 1.5 if k == 4 else 1.3, 20 if k == 4 else 16, k, a)
    z.p("ut.tote(1)", 26.2, 41.35, 6, auto=0.9)
    z.p("ut.tote(2)", 28.7, 41.45, 88, auto=0.9)
    z.p("ut.radio_set(1,3)", 27.45, 42.35, 90, 0.777, solid=False)
    z.p("ut.desk_lamp(1)", 27.25, 44.05, 150, 0.777, solid=False)
    z.p("ut.lantern(1)", 27.5, 43.98, 0, 0.777, solid=False)
    z.p("ut.duffel(1)", 13.6, 41.2, 60, auto=0.9)
    z.p("ut.duffel(2)", 32.6, 44.2, 20, auto=0.9)
    s.p("ut.lantern(2)", cxm + 2.15, 55.1, 0, 0.761, solid=False)
    s.p("ut.tote(1)", cxm + 3.2, 56.15, 4, auto=0.9)
    s.p("ut.backpack(0,'paint_od')", cxm - 1.55, 56.05, 12, auto=0.9)
    s.paper(cxm + 1.0, 53.3, 2.2, 1.3, 16, 1)


def FB(seed=0):
    """Montón de ropa y cobija doblada."""
    mb = MB()
    em.sg.folded_blanket(mb, _T(0, 0, 0), w=0.42, d=0.34, seed=seed, mat=["wool_blue", "canvas", "fabric"][seed % 3])
    return mb


# ------------------------------------------------------------------------------------------------------------ patio
def patio(cx):
    z = Zone(cx, "patio", _T(0, 0, E.ZY), group="Camp")
    # juntas del firme cada 3,24 m, azolvadas, con hierba suelta (piezas aparte: se pueden borrar)
    x0, y0, nx, ny = E.YA, E.YA, int(round((E.W - 2 * E.YA) / E.B)), int((E.YP - E.YA) / E.B)
    r = rng(71)
    for i in range(1, nx):
        for j in range(ny):
            z.p(f"ep.joint(3.2,{(i * 3 + j) % 4})", x0 + i * E.B, y0 + (j + 0.5) * E.B, 90 if (i + j) % 2 else -90, solid=False)
    for j in range(1, ny + 1):
        for i in range(nx):
            z.p(f"ep.joint(3.2,{(i + j * 2) % 4})", x0 + (i + 0.5) * E.B, y0 + j * E.B, 0 if (i + j) % 2 else 180, solid=False)
    for k in range(64):
        i, j, t = int(r.integers(1, nx)), int(r.integers(1, ny + 1)), r.uniform(0.0, 1.0) ** 1.6
        x, y = (x0 + i * E.B, y0 + (j - t) * E.B) if k % 2 else (x0 + (i - t) * E.B, y0 + j * E.B)
        if math.hypot(x - 22.7, y - 21.5) < 3.0:
            continue
        for q in range(1 + int(r.integers(0, 3))):
            z.p(f"ep.weed({int(r.integers(5))})", x + (0 if k % 2 else r.uniform(-0.14, 0.14)), y + (r.uniform(-0.14, 0.14) if k % 2 else 0), r.uniform(0, 30) + (90 if k % 2 else 0), solid=False)
    for (x, y) in ((x0 + 0.05, 14.2), (x0 + 0.05, 19.6), (x0 + 0.05, 27.9), (E.W - x0 - 0.05, 12.3), (E.W - x0 - 0.05, 22.8), (E.W - x0 - 0.05, 30.1), (15.1, y0 + 0.05), (27.4, y0 + 0.05), (20.6, E.YP - 0.05), (31.9, E.YP - 0.05)):
        for q in range(3):                                    # al pie del escalón de las galerías
            h = r.uniform(-0.35, 0.35)
            v = x < x0 + 1 or x > E.W - x0 - 1
            z.p(f"ep.weed({int(r.integers(5))})", x + (0 if v else h), y + (h if v else 0), 90 if v else 0, solid=False)
    z.p("ec.fire_pit(2)", 22.7, 21.5)
    for k in range(4):
        a = 90 * k + 20
        z.p(f"ec.block_bench(1.9,{k % 3})", 22.7 + 2.1 * math.cos(math.radians(a)), 21.5 + 2.1 * math.sin(math.radians(a)), a + 90)
    z.p("wood_pile(1.8,0.8,9)", 26.6, 21.0, 80)
    z.p("ec.patched_tent(2.8,2.1,1.55,7)", 17.7, 31.6, 35)
    z.p("ec.patched_tent(2.5,1.9,1.45,8)", 28.6, 33.2, -20)
    z.p("em.sleeping_bag(9)", 17.7, 31.6, 35, 0.004, solid=False)
    # taller al aire libre bajo lona
    def carpa(t):
        P = [(14.0, 11.9, 2.35), (18.6, 11.9, 2.45), (18.6, 15.7, 2.05), (14.0, 15.7, 1.95)]
        ec.tarp(t, P, 0.30, "canvas", 4, guys=((13.2, 11.2, 0.05), (19.4, 11.2, 0.05), (19.4, 16.6, 0.05), (13.2, 16.6, 0.05)), patches=2)
        for k, (x, y, h) in enumerate(P):
            fa.log_post(t, (x + (0.10 if x < 16 else -0.10), y + (0.10 if y < 13 else -0.10), 0.0), (x + (0.03 if x < 16 else -0.03), y + (0.03 if y < 13 else -0.03), h - 0.06), 0.034, 0.028, "wood_grey", rng(k + 3))
        for (x, y) in ((13.2, 11.2), (19.4, 11.2), (19.4, 16.6), (13.2, 16.6)):
            ec.cinder_block(t, _T(x, y, 0) @ _Rz(20 * x), 1)
    z.raw(carpa)
    z.p("fa.workbench(seed=2)", 16.2, 12.6, 180)
    z.p("cp.folding_table(1.8,seed=1)", 15.6, 14.6, 4)
    z.p("tray_set(91,5,1.4,0.4)", 15.6, 14.6, 4, 0.742, solid=False)
    z.p("tire_stack(3,4)", 17.9, 14.9)
    # comedor de red
    z.p("fo.camo_net(5,4,seed=2)", 28.9, 14.2, 0, solid=False, g="Wire")
    z.p("ec.door_table(1)", 28.4, 14.2, 90)
    z.p("tray_set(92,7,1.8,0.6)", 28.4, 14.2, 90, 0.776, solid=False)
    z.p("ec.block_bench(1.9,1)", 27.6, 14.2, 90)
    z.p("ec.block_bench(1.9,2)", 29.2, 14.2, 90)
    z.crates(30.6, 13.2, 20, 2, 0)
    z.p("ec.burn_barrel(3)", 25.0, 27.6)
    z.p("ec.burn_barrel(4)", 19.4, 26.9)
    z.p("sv.water_tank(seed=1)", 13.2, 34.3, 0)
    for k, (x, y) in enumerate(((15.1, 35.3), (31.2, 35.4), (31.9, 35.3), (20.6, 12.9))):
        z.p(f"po.drum(seed={k + 2})", x, y)
    z.p("fa.wheelbarrow(seed=2)", 25.9, 24.9, 140)
    z.p("plank_pile(2.6,9,5)", 31.6, 19.4, 85)
    z.p("fa.sack_pile(8,seed=1)", 31.6, 16.6, 90)
    z.p("tire_stack(4,3)", 12.95, 17.6)
    z.p("tire_stack(3,5)", 13.75, 17.9)
    z.raw(lambda t: ([em.pipe(t, [(x, 29.6, 0), (x, 29.6, 2.32)], 0.024, "steel", seg=24) for x in (20.94, 24.06)], None)[1])
    z.p("sv.laundry_line(3.0,seed=2)", 21.0, 29.6, 0, 2.25, solid=False)
    z.p("fo.sandbag_wall(2.4,8,seed=12)", 21.5, 13.6, 0, g="Fence")
    z.p("fo.floodlight_tripod(seed=1)", 24.6, 12.6, 90)
    z.trash(24.4, 23.6, 6, 5)
    z.trash(18.6, 20.0, 5, 3)
    z.trash(29.6, 25.6, 7, 3)
    z.kit(19.4, 30.4, 35, 1)
    z.kit(27.2, 31.4, -20, 2)
    for (x, y, a) in ((25.6, 19.6, -50), (25.3, 23.0, -120), (20.0, 23.9, 140)):
        z.p("em.school_chair(1)", x, y, a)
    z.p("em.school_desk(2)", 26.3, 18.6, -40)
    z.p("ut.camp_stove(1)", 28.45, 14.9, 0, 0.776, solid=False)
    z.p("ut.lantern(1)", 28.35, 13.5, 0, 0.776, solid=False)
    z.p("ut.tote(1)", 30.7, 14.4, 90, auto=0.9)
    z.p("ut.tote(2)", 30.7, 15.0, 95, auto=0.9)
    z.p("ut.duffel(1)", 20.4, 15.6, 40, auto=0.9)
    z.p("st.crate_stack(seed=1)", 12.62, 22.4, 90)
    z.crates(12.60, 23.5, 90, 3, 0)
    z.p("fo.jerry_can(seed=1)", 13.05, 23.3, 20)
    z.p("fo.jerry_can(seed=2)", 13.10, 23.8, -10)
    z.p("ut.boots(1)", 19.3, 29.2, 200, auto=1.6)


def _banos(nm, wreck):
    f = lambda c: banos(c, nm, wreck)  # noqa: E731
    f.__name__ = nm
    return f


ALL = [enfermeria, guardia, vestibulo, herramienta, colapsada, comedor, cocina, armeria, taller, _banos("banos_pb", 0), dormitorio_1, mando, dormitorio_2, nido,
       dormitorio_3, dormitorio_4, _banos("banos_pa", 1), aula, municiones, celda, pasillos, gimnasio, patio]


def dress(mbs, only=None, log=print, inst=False):
    import time
    import esc_basura
    import esc_exterior as ex
    globals().update(ex=ex, eb=esc_basura)
    cx = Ctx(mbs, inst)
    for f in ALL + ex.ALL + [esc_basura.basura]:
        if only and getattr(f, "tag", f.__name__) not in only:
            continue
        t, n = time.time(), cx.n
        f(cx)
        if time.time() - t > 4:
            log(f"   {f.__name__}: {cx.n - n} piezas, {time.time() - t:.1f} s")
    for d, w in cx.bajas:
        log(f"   BAJA {d * 1000:4.0f} mm  {w}")
    for w in cx.warn:
        log("  !", w)
    log(f"  vestido: {cx.n} piezas, {len(cx.warn)} avisos")
    return cx
