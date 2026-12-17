"""cabin_builder.py — cabañas de madera BLACKISLE (CAB_1_tablones, CAB_2_pilotes, CAB_3_ladrillo), con interior completo.

Sistema: planta w (X) x d (Y) centrada; fachada principal hacia -Y; cumbrera en X (hastiales en x = ±w/2).
Estructura: base (dados, pilotes con cruces de San Andrés o PB de ladrillo), plataforma de vigas + duela, muros de bastidor con el
revestimiento del kit (tablón y junquillo / tabla traslapada / ladrillo), entrepiso de vigas y duela con hueco de escalera,
escalera interior recta de madera, divisiones de tabla, hastiales de tabla cortados al faldón, cubierta del kit (estructura de
cabios con colas + lámina ondulada o tablones escalonados) y los elementos propios de cada concepto.

Pasada AAA (2026-11-19, regla R-AAA): toda la madera es madera aserrada con su construcción real (kit.cladding.lumber: cantos
redondeados, vetas y fendas, alabeo, puntas rotas con astilla, clavos y tornillos), nada de cajas:
  · CAB_1: dados de concreto prefabricado troncopiramidales con cuñas de madera bajo los durmientes; estufa de leña de hierro
    con patas, puerta con bisagras, tapa de hornilla y regulador; tubo de 6" (Ø152) en tramos engargolados con costura, llave
    de tiro, collarín de piso, tapajuntas de techo (bota + collar de tormenta) y sombrerete; tonel de duelas con aros; leñero
    de leña partida (sectores con corteza) sobre durmientes.
  · CAB_2: pilotes 8x8 aserrados (0,20) sobre dados de concreto con base de acero (placa, anclas y orejas atornilladas),
    vigas madre 8x10 apoyadas en el pilote con cachetes atornillados, tornapuntas, cruces de San Andrés de 2x6 una por cada
    cara del pilote con tornillos de carruaje; cisterna de lámina soldada con atiesadores de ángulo, registro atornillado,
    tubo de salida con brida y válvula de compuerta, sobre durmientes.
  · CAB_3: chimenea de ladrillo a soga con trabazón en las esquinas, corona de concreto con gotero, tubo de barro, tapajuntas
    de lámina contra el techo, dedal de barro en el cuarto; sillares de piedra con aristas gastadas.
  · Porches/veranda: dados, bases de acero, postes 6x6 con fendas, viga doble atornillada con tornapuntas, viga de amarre en la
    casa (ledger) con pijas, vigas de piso perpendiculares a la casa, duela de 5/4x6 con holgura y clavos, faldón de tablas.
  · Interiores: duela con juntas sobre las vigas y dos clavos por cruce, vigas con fendas, divisiones de tablones verticales
    sobre largueros (con muesca bajo las vigas del entrepiso), escalera de mano con largueros 2x3 y peldaños redondos.
Fuentes de medidas: ver ESTADO.md (pasada AAA de cabañas) y el reporte del agente.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402,F401
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import apt_common as ac  # noqa: E402
from kit import cladding as cl  # noqa: E402
from kit.cladding import _lathe, axis_m, bolt_head, knot, lbox, lbox_m, lumber, nail  # noqa: E402
from kit.common import MB, rng  # noqa: E402

T = lambda x=0.0, y=0.0, z=0.0: Matrix.Translation((x, y, z))  # noqa: E731
RZ = ac._rot_z
RX = lambda deg: Matrix.Rotation(math.radians(deg), 4, "X")  # noqa: E731
RY = lambda deg: Matrix.Rotation(math.radians(deg), 4, "Y")  # noqa: E731
PI = math.pi
WALL_T = {"board_and_batten": 0.125, "clapboard": 0.13, "brick": 0.14}
FLOOR_T = 0.0303                    # duela 1x6 en bruto (1 1/8"): su cara inferior asienta 0,3 mm en las vigas (cara sup. a z - 0,03)


def cfg_cab(bid):
    if bid == "CAB_1_tablones":
        return dict(id=bid, w=9.0, d=6.0, levels=2, floor_h=2.8, base="piers", z0=0.40, siding="board_and_batten", pitch=35.0,
                    ovh=0.5, roof="corrugated_rust", seed=5, porch=dict(side="west", depth=2.4), stove_pipe=True,
                    stair=dict(x=-3.9, along="+x", y_side="back"), split_x=1.2)
    if bid == "CAB_2_pilotes":
        return dict(id=bid, w=7.0, d=6.0, levels=1, floor_h=2.6, base="stilts", z0=2.0, siding="clapboard", pitch=28.0, ovh=0.45,
                    roof="corrugated_light", seed=9, veranda=1.2, ext_stair=True, cistern=True, torn=True, loft=True, split_x=0.0)
    if bid == "CAB_3_ladrillo":
        return dict(id=bid, w=8.0, d=6.5, levels=2, floor_h=2.8, base="slab", z0=0.45, siding="clapboard", ground="brick", pitch=30.0,
                    ovh=0.45, roof="boards", seed=14, porch=dict(side="front", depth=2.4, x0=-0.6, x1=3.4, stair_x=(1.3, 2.5)), chimney=True,
                    stair=dict(x=-3.6, along="+x", y_side="back"), split_x=0.4, gutter=True)
    raise KeyError(bid)


STOVE_XY = (-1.8, 1.1)                 # CAB_1: estufa de leña y su tubo
CHIMNEY = (2.6, 1.2, 0.6, 0.52)        # CAB_3: centro (x, y) y sección de la chimenea de ladrillo


# ----------------------------------------------------------------------------------------------
# utilidades
# ----------------------------------------------------------------------------------------------
def wall_m(cfg, side, z0, t):
    """Matriz del muro (u a lo largo, cara exterior hacia afuera). Frente y fondo de esquina a esquina; testeros entre ellos."""
    w, d = cfg["w"], cfg["d"]
    yf = cfg.get("front_y", -d / 2)
    if side == "front":
        return T(-w / 2, yf, z0), w
    if side == "back":
        return T(w / 2, d / 2, z0) @ RZ(180), w
    L = (d / 2 - t) - (yf + t)
    if side == "west":
        return T(-w / 2, d / 2 - t, z0) @ RZ(-90), L
    return T(w / 2, yf + t, z0) @ RZ(90), L


def siding(kind, L, H, seed, ops, rot=0.08, stones=()):
    o = [x for _, x in ops]
    if kind == "board_and_batten":
        return cl.board_and_batten(L, H, seed=seed, openings=o, rot=rot, end_clear=0.16)          # esquineros encima
    if kind == "clapboard":
        return cl.clapboard(L, H, seed=seed, openings=o, loose=0.08, corners=(False, False))   # los esquineros los pone la cabaña
    return cl.brick_wall(L, H, seed=seed, openings=o, missing=0.03, detail="aaa", fallen=False, keep_ends=0.45, stones=stones)


def place_ops(L, H, spec):
    """spec: [(tipo, u_centro, ancho, alto, antepecho)] -> [(tipo, (u0, u1, v0, v1))] recortados al muro."""
    out = []
    for kind, uc, w, h, sill in spec:
        u0 = min(max(uc - w / 2, 0.25), L - 0.25 - w)
        out.append((kind, (round(u0, 4), round(u0 + w, 4), round(sill, 4), round(min(sill + h, H - 0.12), 4))))
    return out


def dress_ops(det, M, ops, t, r):
    from kit import openings as op
    n = 0
    for kind, (u0, u1, v0, v1) in ops:
        w, h = u1 - u0, v1 - v0
        Mi = M @ T(u0, 0, v0)
        s = int(r.integers(1e6))
        if kind == "win":
            k = "shutter" if r.random() < 0.6 else ("boarded" if r.random() < 0.3 else "casement")
            cur = r.random() < 0.35 and v0 < 1.5                          # ventana alta (sobre escalera): sin cortina
            # sin alféizar de concreto: la repisa de madera la pone el revestimiento (antes había dos repisas encimadas);
            # las esquirlas sueltas van sobre el travesaño inferior del marco (el fondo del vano no es plano: flotaban)
            det.join(op.window(k, w, h, t, seed=s, broken=float(r.uniform(0.5, 1.0)), curtain=cur, sill=False,
                               glass_rest="frame"), Mi)
        elif kind == "door":
            det.join(op.door("plank", w, h, t, seed=s, open_angle=max(60.0, float(r.uniform(10, 70)))), Mi)
        else:
            continue
        n += 1
    return n


def _rrect(sx, sy, rad, n=4):
    """Contorno de rectángulo sx x sy centrado, esquinas de radio rad (antihorario)."""
    rad = min(rad, sx / 2 - 1e-4, sy / 2 - 1e-4)
    pts = []
    for (cx, cy, a0) in ((sx / 2 - rad, -sy / 2 + rad, -PI / 2), (sx / 2 - rad, sy / 2 - rad, 0.0),
                         (-sx / 2 + rad, sy / 2 - rad, PI / 2), (-sx / 2 + rad, -sy / 2 + rad, PI)):
        for k in range(n + 1):
            a = a0 + PI / 2 * k / n
            pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


def _loft_rr(mb, cx, cy, prof, mat, rad=0.012, n=4, top=True, bottom=True, M=None):
    """Sólido de contornos redondeados apilados: prof = [(sx, sy, z)] de abajo hacia arriba (dados, coronas, cuerpos)."""
    rings = []
    for (sx, sy, z) in prof:
        rr = rad if isinstance(rad, (int, float)) else rad
        pts = [Vector((cx + x, cy + y, z)) for x, y in _rrect(sx, sy, rr, n)]
        rings.append([mb.bm.verts.new(M @ p if M is not None else p) for p in pts])
    k = len(rings[0])
    for i in range(len(rings) - 1):
        for j in range(k):
            jj = (j + 1) % k
            mb.face([rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]], mat)
    if bottom:
        mb.face(list(reversed(rings[0])), mat)
    if top:
        mb.face(rings[-1], mat)
    return rings


def _pier_block(mb, x, y, z_top, s_bot=0.36, s_top=0.27, z_bot=-0.10, r=None):
    """Dado de concreto prefabricado troncopiramidal (como los 'pier blocks' de 12"–14"): base enterrada, aristas de 1 cm,
    corona achaflanada. z_top = cara superior."""
    h = z_top - z_bot
    prof = [(s_bot, s_bot, z_bot), (s_bot - 0.004, s_bot - 0.004, z_bot + 0.12 * h), (s_top + 0.012, s_top + 0.012, z_top - 0.012),
            (s_top, s_top, z_top)]
    _loft_rr(mb, x, y, prof, "concrete", rad=0.012, n=4)


def _shims(mb, x, y, z, r, n=2, span=0.16):
    """Cuñas de cedro (tejamanil) que calzan el durmiente sobre el dado: asoman por los dos lados."""
    for k in range(n):
        sg = 1 if k % 2 == 0 else -1
        L = r.uniform(0.17, 0.24)
        th = r.uniform(0.010, 0.015)
        out = [(-L / 2, 0.0), (L / 2, 0.0), (L / 2, 0.0015), (-L / 2, th)]
        if sg < 0:
            out = [(-L / 2, 0.0), (L / 2, 0.0), (L / 2, th), (-L / 2, 0.0015)]
        wd = r.uniform(0.04, 0.06)
        M = T(x + sg * r.uniform(0.0, 0.03), y + r.uniform(-0.06, 0.06) - wd / 2, z) @ RZ(r.uniform(-8, 8)) @ \
            Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        mb.plate(out, wd, "wood", m=M)


def _post_base(mb, x, y, z, s, r, straps="x", h=0.13):
    """Base de poste de acero (placa 6 mm con 4 anclas y dos orejas atornilladas al poste). s = lado del poste."""
    P = s + 0.06
    out = _rrect(P, P, 0.008, 3)
    mb.plate([(x + a, y + b) for a, b in out], 0.006, "metal_rust", m=T(0, 0, z))
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt_head(mb, (x + sx * (P / 2 - 0.018), y + sy * (P / 2 - 0.018), z + 0.006), (0, 0, 1), d=0.012, kind="nut")
    for sg in (-1, 1):
        if straps == "x":
            mn, mx = (x + sg * s / 2 + (0.0 if sg > 0 else -0.006), y - 0.04, z + 0.006), (x + sg * s / 2 + (0.006 if sg > 0 else 0.0), y + 0.04, z + h)
        else:
            mn, mx = (x - 0.04, y + sg * s / 2 + (0.0 if sg > 0 else -0.006), z + 0.006), (x + 0.04, y + sg * s / 2 + (0.006 if sg > 0 else 0.0), z + h)
        mb.box(mn, mx, "metal_rust", bevel=0.0015, seg=2)
        for zz in (z + 0.045, z + h - 0.03):
            p = Vector(((mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, zz))
            ax = Vector((sg, 0, 0)) if straps == "x" else Vector((0, sg, 0))
            bolt_head(mb, p + ax * 0.003, ax, d=0.012, kind="carriage" if sg > 0 else "nut")


def boards_floor(mb, x0, x1, y0, y1, z, r, holes=(), board=0.14, t=FLOOR_T, missing=0.05, mat="wood", nail_xs=None, nails=True):
    """Duela: tablas 1x6 en bruto (0,14 x 0,0295) a lo largo de X con holgura de secado de 3–6 mm, cantos redondeados, vetas,
    fendas, abarquillado (cantos arriba) y alabeo; juntas a tope desfasadas sobre las vigas (nail_xs = ejes de las vigas) y dos
    clavos por cruce (alguno botado). Las faltantes son tablas rotas con astillas (queda el hueco) o arrancadas.
    Respeta huecos (x0, x1, y0, y1). Cara superior en z."""
    nx = sorted(nail_xs) if nail_xs else []
    y = y0
    row = 0
    while y < y1 - 0.02:
        gap = r.uniform(0.003, 0.006)
        yb = min(y + board - gap, y1)
        if yb - y < 0.03:
            break
        segs = [(x0, x1)]
        for (hx0, hx1, hy0, hy1) in holes:
            if yb > hy0 and y < hy1:
                nxt = []
                for a, b in segs:
                    if hx1 <= a or hx0 >= b:
                        nxt.append((a, b))
                    else:
                        if hx0 > a:
                            nxt.append((a, hx0))
                        if hx1 < b:
                            nxt.append((hx1, b))
                segs = nxt
        for a, b in segs:
            if b - a < 0.05:
                continue
            xs = [a]
            xx = a + (0.9 if row % 2 else 1.7) + r.uniform(-0.15, 0.15)
            while xx < b - 0.4:
                if nx:                                           # la junta cae al centro de una viga
                    cand = [q for q in nx if xs[-1] + 0.4 < q < b - 0.4]
                    if cand:
                        xx = min(cand, key=lambda q: abs(q - xx))
                xs.append(xx)
                xx += 2.6 + r.uniform(-0.3, 0.3)
            xs.append(b)
            for p, q in zip(xs, xs[1:]):
                pieces = [(p, q, 0.0, 0.0)]
                if r.random() < missing:
                    if q - p > 1.0 and r.random() < 0.65:
                        g0 = r.uniform(p + 0.3, q - 0.7)
                        g1 = g0 + r.uniform(0.18, 0.45)
                        pieces = [(p, g0, 0.0, r.uniform(0.02, 0.05)), (g1, q, r.uniform(0.02, 0.05), 0.0)]
                    else:
                        continue
                for (pa, pb, j0, j1) in pieces:
                    if pb - pa < 0.06:
                        continue
                    wd = yb - y
                    yc = (y + yb) / 2
                    dz = r.uniform(-0.0012, 0.0002)
                    cup = -r.uniform(0.0, 0.0018)
                    lumber(mb, (pa + 0.0015, yc, z - t / 2 + dz), (pb - 0.0015, yc, z - t / 2 + dz), wd, t, mat, up=(0, 0, 1), r=r,
                           rc=0.003, step=0.6, grain=1.0, check=0.6 if r.random() < 0.18 else 0.0, cup=cup,
                           twist=r.uniform(-0.008, 0.008), jag0=j0, jag1=j1)
                    if not nails:
                        continue
                    for xn in nx:
                        if pa + 0.035 < xn < pb - 0.035:
                            for sg in (-1, 1):
                                off = wd / 2 - 0.024
                                zz = z + dz + cup * (1.0 - (2 * off / wd) ** 2)
                                pop = r.uniform(0.002, 0.006) if r.random() < 0.03 else 0.0
                                nail(mb, (xn + r.uniform(-0.007, 0.007), yc + sg * off, zz), (0, 0, 1), r=0.0042, h=0.0018, seg=6,
                                     pop=pop)
        y += board
        row += 1


def joists(mb, x0, x1, y0, y1, z_top, step=0.45, h=0.20, b=0.05, skip=(), mat="wood", r=None, xs_out=None, boxes_out=None):
    """Vigas de entrepiso (2x8 en bruto, 0,05 x 0,20) a lo largo de Y cada `step`, con fendas y vetas; `skip` = huecos
    (x0, x1, y0, y1): las vigas se cortan contra un brochal doble en los cuatro bordes. xs_out: ejes x de las vigas (para
    clavar la duela encima); boxes_out: cajas (x0, x1, y0, y1, z_inf) de cada pieza (para recortar divisiones bajo ellas)."""
    r = r if r is not None else rng(int(abs(x0 * 1000 + y0 * 37 + z_top * 101)) % 100000)

    def piece(xa, xb, ya, yb_, along):
        if along == "y":
            xc = (xa + xb) / 2
            lumber(mb, (xc, ya, z_top - h / 2), (xc, yb_, z_top - h / 2), xb - xa, h, mat, up=(0, 0, 1), r=r, rc=0.004, step=0.6,
                   grain=0.8, check=0.8 if r.random() < 0.45 else 0.0)
        else:
            yc = (ya + yb_) / 2
            lumber(mb, (xa, yc, z_top - h / 2), (xb, yc, z_top - h / 2), yb_ - ya, h, mat, up=(0, 0, 1), r=r, rc=0.004, step=0.6,
                   grain=0.8, check=0.6 if r.random() < 0.3 else 0.0)
        if boxes_out is not None:
            boxes_out.append((xa, xb, ya, yb_, z_top - h))

    n = 0
    x = x0 + b / 2
    while x < x1:
        # en la franja de un hueco: las vigas a < 1,6 b del borde las sustituye la viga de borde (trimmer); las de dentro se
        # cortan contra los cabezales
        zone = [s_ for s_ in skip if s_[0] - 1.6 * b <= x <= s_[1] + 1.6 * b]
        if zone:
            hx0, hx1, hy0, hy1 = zone[0]
            if hx0 + b / 2 + 0.002 < x < hx1 - b / 2 - 0.002:
                if hy0 - b - y0 > 0.1:
                    piece(x - b / 2, x + b / 2, y0 + 0.001, hy0 - b - 0.001, "y")
                if y1 - hy1 - b > 0.1:
                    piece(x - b / 2, x + b / 2, hy1 + b + 0.001, y1 - 0.001, "y")
        else:
            piece(x - b / 2, x + b / 2, y0 + 0.001, y1 - 0.001, "y")
            if xs_out is not None:
                xs_out.append(x)
        x += step
        n += 1
    for (hx0, hx1, hy0, hy1) in skip:                      # vigas de borde (trimmers) a todo lo largo y cabezales entre ellas
        for xx in (hx0 - b, hx1):
            piece(xx, xx + b, y0 + 0.001, y1 - 0.001, "y")
            if xs_out is not None:
                xs_out.append(xx + b / 2)
        if hy0 - b > y0 + 0.01:
            piece(hx0 + 0.001, hx1 - 0.001, hy0 - b, hy0, "x")
        if hy1 + b < y1 - 0.01:
            piece(hx0 + 0.001, hx1 - 0.001, hy1, hy1 + b, "x")
    return n


def _gable_frame(cfg, side, z_crown):
    w, d = cfg["w"], cfg["d"]
    sx = -1 if side == "west" else 1
    x_out = sx * w / 2
    if side == "west":
        return T(x_out, d / 2, z_crown) @ RZ(-90), (lambda u: d / 2 - u), x_out
    return T(x_out, -d / 2, z_crown) @ RZ(90), (lambda u: -d / 2 + u), x_out


def gable(mb, cfg, side, z_crown, t, r, top_fn, rbvh=None):
    """Hastial (toda la profundidad del techo) en el marco local del muro (u a lo largo, y hacia dentro, v desde la solera):
    tablón y junquillo con la punta de cada tabla cortada al sesgo del faldón, o tabla traslapada de perfil cuña cuyas puntas
    siguen la línea del faldón; bastidor de pies derechos cortados a la pendiente y travesaños detrás.
    rbvh (BVH de la cubierta ya colocada): cada pie derecho que queda bajo el cabio de remate a menos de 8 mm se alarga hasta
    asentar en él (0,2 mm de apriete; antes quedaban 0,9–2 mm al aire en CAB_3)."""
    d = cfg["d"]
    Mg, yw, x_out = _gable_frame(cfg, side, z_crown)
    pitch = math.radians(cfg["pitch"])
    margin = 0.15 / math.cos(pitch) + 0.004                 # canto vertical del cabio de remate + 4 mm

    def vt(u):
        return top_fn(x_out, yw(u)) - margin
    ur = d / 2
    vr = vt(ur)
    s = (vr - vt(ur - 1.0))                                  # pendiente del corte (dv/du) en la mitad u < ur
    sub = MB()

    def cut_at(uc):
        sg = 1.0 if uc < ur else -1.0
        n = Vector((-sg * s, 0.0, 1.0)).normalized()
        return (Vector((uc, 0.0, vt(uc))), n)
    if cfg["siding"] == "board_and_batten":
        BT = 0.022
        u = 0.02
        cols = []
        while u < d - 0.06:
            wdt = min(0.22 + r.uniform(-0.025, 0.02), d - 0.004 - u)
            cols.append((u, u + wdt))
            u += wdt + 0.022 + r.uniform(-0.006, 0.006)
        for (a, b) in cols:
            uc = (a + b) / 2
            top = min(vt(a), vt(b)) if a < ur < b else vt(uc)
            if top < 0.12:
                continue
            broken = r.random() < 0.12
            cl._vboard(sub, uc, b - a, BT, 0.0, top - (r.uniform(0.05, 0.35) if broken else 0.0), r, jag1=0.03 if broken else 0.0,
                       mat="wood", cut1=None if (broken or a < ur < b) else cut_at(uc))
        for (c0, c1) in zip(cols[:-1], cols[1:]):
            um = (c0[1] + c1[0]) / 2
            top = vt(um)
            if top < 0.15 or r.random() < 0.15:
                continue
            lumber(sub, (um, -0.0095, 0.0), (um, -0.0095, top), 0.064, 0.020, "wood_dark", up=(0, 1, 0), r=r, rc=0.004, grain=0.8,
                   cut1=cut_at(um))
            for vv in (0.35, 1.0, 1.65):
                if vv < top - 0.1:
                    nail(sub, (um, -0.0195, vv), (0, -1, 0), r=0.0046, h=0.0025)
        y_fr = (0.074, 0.174)                         # pies derechos detrás de los travesaños de clavar (0,024..0,072)
    else:
        ybb, ytb = cl._clap_y()
        ex, wb = cl.CLAP_EXP, cl.CLAP_W
        H = cfg["floor_h"]
        K = max(k for k in range(60) if 0.03 + ex * k < H - 0.04)
        last_top = min(0.03 + ex * K + wb, H - 0.003)
        v0g = (0.03 + ex * (K + 1)) - H
        if 0.03 + ex * (K + 1) > last_top - 0.012:
            v0g = (last_top - 0.015) - H

        def yb_(f):
            return ybb + (ytb - ybb) * f

        def th_(f):
            return cl.CLAP_TB + (cl.CLAP_TT - cl.CLAP_TB) * f
        k = 0
        while True:
            vk = v0g + ex * k
            if vt(ur) - (vk + 0.03) < 0.0:
                break
            f1 = 1.0
            if vk + wb > vr:
                f1 = max(0.25, (vr - vk) / wb)
            v0, v1 = vk, vk + wb * f1
            rb = 0.0035
            yf0 = yb_(0) - th_(0)
            arc = [(yf0 + rb * (1 - math.sin(PI / 2 * q / 4)), v0 + rb * (1 - math.cos(PI / 2 * q / 4))) for q in range(5)]
            prof = [(yb_(0), v0), (yb_(f1), v1), (yb_(f1) - th_(f1), v1)] + arc[::-1]

            def uL(vv):
                return max(0.002, ur - (vr - vv) / s)

            def uR(vv):
                return min(d - 0.002, ur + (vr - vv) / s)
            wmin = min(uR(vv) - uL(vv) for _, vv in prof)
            if wmin < 0.06:
                break
            loose = k > 0 and r.random() < 0.05
            ns = max(2, int(math.ceil((uR(v0) - uL(v0)) / 0.35)) + 1)
            rings = []
            for i in range(ns):
                fq = i / (ns - 1)
                kick = (0.03 * fq ** 2) if loose else r.uniform(0.0, 0.0015)
                rg = []
                for (yy, vv) in prof:
                    uu = uL(vv) + (uR(vv) - uL(vv)) * fq
                    rg.append(Vector((uu, yy - (kick if vv < v0 + 0.02 else 0.0), vv)))
                rings.append(rg)
            cl._cap_loft(sub, rings, "wood_grey")
            if not loose:
                for us in [0.3 + 0.6 * j for j in range(int(d / 0.6) + 1)]:
                    if uL(v0) + 0.05 < us < uR(v0) - 0.05 and r.random() > 0.15:
                        fv = 0.025 / wb
                        yface = yb_(fv) - th_(fv)
                        nail(sub, (us + r.uniform(-0.006, 0.006), yface, vk + 0.025), (0, -1, -0.11), r=0.0045, h=0.0024)
            k += 1
        y_fr = (cl.CLAP_YS, cl.CLAP_YS + 0.10)
    # bastidor del hastial: pies derechos cada 0,60 (cortados a la pendiente) y travesaños
    u = 0.3
    ym = (y_fr[0] + y_fr[1]) / 2
    while u < d - 0.3:
        top = vt(u) - 0.01
        if top > 0.15 and abs(u - ur) > 0.06:
            cut = cut_at(u) if abs(u - ur) > 0.03 else None
            if rbvh is not None and cut is not None:
                sg_ = 1.0 if u < ur else -1.0
                gaps = []
                for du in (-0.018, 0.0, 0.018):
                    for yy in (y_fr[0] + 0.005, ym, y_fr[1] - 0.005):
                        q = Mg @ Vector((u + du, yy, vt(u) + sg_ * s * du))
                        # desde dentro del cabio hacia abajo: da la cara de abajo aunque el pie ya se meta en él
                        hit = rbvh.ray_cast(q + Vector((0, 0, 0.03)), Vector((0, 0, -1)), 0.045)
                        if hit[0] is not None and -0.012 < 0.03 - hit[3] < 0.009:
                            gaps.append(0.03 - hit[3])
                if gaps:
                    dz = min(gaps) - 0.0001                         # asienta en el punto más bajo del cabio, sin meterse
                    cut = (cut[0] + Vector((0.0, 0.0, dz)), cut[1])
                    top += dz
            lumber(sub, (u, ym, 0.002), (u, ym, top), 0.05, y_fr[1] - y_fr[0], "wood", up=(0, 1, 0), r=r, rc=0.003, grain=0.5,
                   cut1=cut)
        u += 0.6
    for vv in ((0.45, 1.05, 1.65) if cfg["siding"] == "board_and_batten" else ()):
        a, b = max(0.02, ur - (vr - vv - 0.08) / s), min(d - 0.02, ur + (vr - vv - 0.08) / s)
        if b - a > 0.6:
            lumber(sub, (a, 0.0475, vv), (b, 0.0475, vv), 0.09, 0.048, "wood", up=(0, 1, 0), r=r, rc=0.003, grain=0.4)
    mb.join(sub, Mg)
    sub.bm.free()


def partition_wood(mb, p0, p1, z0, H, doors=(), t=0.05, out=None, r=None, ceil=()):
    """División de tablones verticales (1x6–1x8 en bruto, 0,13–0,20 x 0,022, holgura de 3–8 mm) clavados por la otra cara a
    soleras y travesaño de 2x4 de plano (0,089 x 0,027); vanos de puerta con pies derechos de jamba y cabezal. Espesor total t.
    ceil = [(x0, x1, y0, y1, z_inf)]: obstáculos de arriba (vigas y duela del entrepiso): cada tablón sube hasta el más bajo
    que cruza su ancho (muesca entre vigas), sin meterse en ellos."""
    r = r if r is not None else rng(int(abs(p0[0] * 977 + p0[1] * 313 + z0 * 71)) % 100000)
    (xa, ya), (xb, yb) = p0, p1
    along_x = abs(yb - ya) < 1e-6
    a0 = min(xa, xb) if along_x else min(ya, yb)
    L = abs(xb - xa) + abs(yb - ya)
    ops = []
    for c, w in doors:
        u0, u1 = max(c - w / 2 - a0, 0.05), min(c + w / 2 - a0, L - 0.05)
        if u1 - u0 > 0.3:
            ops.append((round(u0, 4), round(u1, 4), 0.0, min(2.0, H - 0.1)))
    if along_x:
        m = Matrix(((1, 0, 0, a0), (0, 1, 0, ya - t / 2), (0, 0, 1, z0), (0, 0, 0, 1)))
    else:
        m = Matrix(((0, -1, 0, xa + t / 2), (1, 0, 0, a0), (0, 0, 1, z0), (0, 0, 0, 1)))

    def world_fp(ua, ub):
        if along_x:
            return (a0 + ua, a0 + ub, ya - t / 2, ya + t / 2)
        return (xa - t / 2, xa + t / 2, a0 + ua, a0 + ub)

    def top_at(ua, ub):
        x0_, x1_, y0_, y1_ = world_fp(ua, ub)
        tp = H
        for (cx0, cx1, cy0, cy1, cz) in ceil:
            if cx0 < x1_ - 0.001 and cx1 > x0_ + 0.001 and cy0 < y1_ - 0.001 and cy1 > y0_ + 0.001:
                tp = min(tp, cz - z0 - 0.003)
        return tp
    sub = MB()
    BT = 0.022
    u = 0.0
    tops = []
    boards = []
    while u < L - 0.03:
        bw = min(r.uniform(0.13, 0.20), L - u)
        if L - (u + bw) < 0.06:
            bw = L - u
        pcs = [(u, u + bw, 0.0, H)]
        for (o0, o1, v0, v1) in ops:
            pcs = [q for p in pcs for q in cl._rect_sub(p, (o0, o1, -1.0, v1 + 0.002), min_w=0.03)]
        for (pa, pb, pc, pd) in pcs:
            # tramos de tablón bajo las vigas: se parte el tablón en franjas si una viga cruza solo parte de su ancho
            top = min(pd, top_at(pa, pb))
            tops.append(top)
            if top - pc < 0.08:
                continue
            if r.random() < 0.05 and pc < 0.01:
                continue                                                  # tablón arrancado
            jag1 = 0.0
            tt = top - 0.002
            if r.random() < 0.06 and top - pc > 0.6:                     # tablón roto arriba (nunca colgando dentro de un vano)
                tt = max(pc + 0.25, top - r.uniform(0.3, 0.9))
                jag1 = 0.03
            boards.append((pa, pb, pc, tt))
            cup = r.uniform(0.0, 0.002)
            lumber(sub, ((pa + pb) / 2, BT / 2, pc + 0.003), ((pa + pb) / 2, BT / 2, tt), pb - pa - 0.002, BT, "wood_grey",
                   up=(0, 1, 0), r=r, rc=0.003, step=0.5, grain=1.0, check=0.5 if r.random() < 0.25 else 0.0,
                   bow=0.0, cup=cup, jag1=jag1)
            if pb - pa > 0.12 and r.random() < 0.5 and tt - pc > 0.8:
                kv = r.uniform(pc + 0.3, tt - 0.3)
                dk = r.uniform(-0.03, 0.03)
                knot(sub, ((pa + pb) / 2 + dk, cup * (1.0 - (2 * dk / (pb - pa - 0.002)) ** 2), kv), (0, -1, 0), (0, 0, 1),
                     r.uniform(0.01, 0.02), r.uniform(0.007, 0.012))
        u += bw + r.uniform(0.003, 0.008)
    # soleras, travesaño y cabezales por la cara de atrás (y = BT .. t)
    Hm = min([H] + [top_at(0.0, L)])
    ym = (BT - 0.0003 + t) / 2
    dd = t - BT + 0.0003
    rails = [0.0445, 1.0, Hm - 0.0445] if Hm > 1.3 else [0.0445, Hm - 0.0445]
    for vv in rails:
        segs = [(0.0, L)]
        for (o0, o1, v0, v1) in ops:
            if vv - 0.045 < v1 + 0.09:
                nxt = []
                for a, b in segs:
                    if o1 + 0.05 <= a or o0 - 0.05 >= b:
                        nxt.append((a, b))
                    else:
                        if o0 - 0.05 > a:
                            nxt.append((a, o0 - 0.05))
                        if o1 + 0.05 < b:
                            nxt.append((o1 + 0.05, b))
                segs = nxt
        for a, b in segs:
            if b - a > 0.1:
                lumber(sub, (a + 0.002, ym, vv), (b - 0.002, ym, vv), 0.089, dd, "wood", up=(0, 1, 0), r=r, rc=0.003, grain=0.6)
                q = a + 0.08
                while q < b - 0.05:
                    for dv in (-0.025, 0.025):
                        if any(ba + 0.015 < q < bb - 0.015 and bc + 0.02 < vv + dv < bt_ - 0.02 for (ba, bb, bc, bt_) in boards):
                            nail(sub, (q, 0.0, vv + dv), (0, -1, 0), r=0.0042, h=0.0018, seg=6)
                    q += r.uniform(0.15, 0.2)
    for (o0, o1, v0, v1) in ops:                                       # pies derechos de jamba y cabezal
        for uu in (o0 - 0.046, o1 + 0.001):
            lumber(sub, (uu + 0.0225, ym, 0.003), (uu + 0.0225, ym, v1), 0.045, dd, "wood", up=(0, 1, 0), r=r, rc=0.003, grain=0.5)
        hv = v1 + 0.0445 + 0.001
        if hv + 0.045 < Hm:
            lumber(sub, (o0 - 0.05, ym, hv), (o1 + 0.05, ym, hv), 0.089, dd, "wood", up=(0, 1, 0), r=r, rc=0.003, grain=0.5)
    mb.join(sub, m)
    sub.bm.free()
    if out is not None:
        for (u0, u1, v0, v1) in ops:
            out.append(dict(m=m, u0=u0, w=u1 - u0, h=v1, t=t))


# ----------------------------------------------------------------------------------------------
# constructor
# ----------------------------------------------------------------------------------------------
def build_cabin(bid, collection_root=None, dress_all=True):
    from kit import circulation as circ
    from kit import openings as op
    from kit import roofing as rf
    from kit.common import get_collection
    cfg = cfg_cab(bid)
    cid = cfg["id"]
    root = collection_root or get_collection(cid)
    cols = {k: get_collection(f"{cid}_{k}", root) for k in ("Shell", "Details", "Interior", "Skirt", "Roof")}
    out = {k: [] for k in cols}
    r = rng(cfg["seed"])
    rw = rng(cfg["seed"] + 4242)                         # madera de estructura (no altera la serie de r de vanos y puertas)
    w, d = cfg["w"], cfg["d"]
    if cfg.get("veranda"):
        cfg["front_y"] = -d / 2 + cfg["veranda"]
    yf = cfg.get("front_y", -d / 2)
    shell, det, inter, roof, sk = MB(), MB(), MB(), MB(), MB()
    t = WALL_T[cfg["siding"]]
    z0 = cfg["z0"]
    fh = cfg["floor_h"]
    nl = cfg["levels"]
    z_crown = z0 + nl * fh
    stats = {}
    # ---------------- base ----------------
    if cfg["base"] == "piers":
        for x in (-w / 2 + 0.15, -w / 2 + w / 3, w / 2 - w / 3, w / 2 - 0.15):
            for y in (yf + 0.15, 0.0, d / 2 - 0.15):
                _pier_block(shell, x, y, z0 - 0.365, r=rw)
                _shims(shell, x, y, z0 - 0.365, rw)
        for y in (yf + 0.15, 0.0, d / 2 - 0.15):                                   # durmientes 6x5 bajo las vigas
            lbox(shell, (-w / 2, y - 0.08, z0 - 0.35), (w / 2, y + 0.08, z0 - 0.232), "wood_dark", r=rw, axis=0, rc=0.006,
                 check=1.0, grain=1.0, step=0.6)
    elif cfg["base"] == "stilts":
        _stilts(cfg, shell, rw, r)
    else:                                                                          # losa
        _slab(shell, -w / 2 - 0.05, w / 2 + 0.05, yf - 0.05, d / 2 + 0.05, -0.1, z0, rng(7310))      # rng propio: no mueve los demás
    # ---------------- plataforma de PB (vigas + duela) ----------------
    jx0 = []
    if cfg["base"] == "piers":
        # vigas de cierre (rim) bajo los muros, detrás del pie del revestimiento: cierran la cámara de aire bajo el piso
        zr0, zr1 = z0 - 0.23, z0 - 0.0305
        for (a, b, ax_) in (((-w / 2 + 0.024, yf + 0.024), (w / 2 - 0.024, yf + 0.074), 0), ((-w / 2 + 0.024, d / 2 - 0.074), (w / 2 - 0.024, d / 2 - 0.024), 0),
                            ((-w / 2 + 0.024, yf + 0.075), (-w / 2 + 0.074, d / 2 - 0.075), 1), ((w / 2 - 0.074, yf + 0.075), (w / 2 - 0.024, d / 2 - 0.075), 1)):
            lbox(shell, (a[0], a[1], zr0), (b[0], b[1], zr1), "wood_dark", r=rw, axis=ax_, rc=0.005, check=0.8, grain=1.0, step=0.6)
        joists(shell, -w / 2 + 0.075, w / 2 - 0.075, yf + 0.0755, d / 2 - 0.0755, z0 - 0.03, mat="wood_dark", r=rw, xs_out=jx0)
    elif cfg["base"] != "slab":
        joists(shell, -w / 2 + t, w / 2 - t, yf + t, d / 2 - t, z0 - 0.03, mat="wood_dark", r=rw, xs_out=jx0)
    st = cfg.get("stair")
    sw, going = 0.85, 0.24
    hole = None
    if st and nl > 1:
        N = max(14, int(round(fh / 0.18)))
        run = (N - 1) * going
        y_st = d / 2 - t - sw - 0.02
        hole = (st["x"] + 0.6, st["x"] + run, y_st - 0.05, d / 2 - t)
    zb0 = z0 + (0.028 if cfg["base"] == "slab" else 0.0)                      # sobre la losa: sin caras coplanares
    holes0 = []
    if cfg.get("chimney"):
        chx, chy, chw, chd = CHIMNEY
        holes0.append((chx - chw / 2 - 0.004, chx + chw / 2 + 0.004, chy - chd / 2 - 0.004, chy + chd / 2 + 0.004))
    if cfg["base"] == "slab":                       # duela de 1" sobre la losa, clavada a rastreles ahogados en el firme
        jx0 = [x for x in [-w / 2 + t + 0.2 + 0.45 * k for k in range(40)] if x < w / 2 - t - 0.1]
    tg = WALL_T[cfg.get("ground", cfg["siding"])]                     # PB de ladrillo: muro de 0,14 (la duela no se mete en él)
    eg = 0.02 if tg == t else -0.002
    boards_floor(inter, -w / 2 + tg - eg, w / 2 - tg + eg, yf + tg - eg, d / 2 - tg + eg, zb0, rw, missing=0.03, holes=holes0,
                 nail_xs=jx0, t=0.0283 if cfg["base"] == "slab" else FLOOR_T)
    # ---------------- muros ----------------
    P = []
    spec = SPECS[bid]
    qplan, qstones = [], {}
    if cfg.get("ground") == "brick":
        qplan, qstones = _quoin_plan(cfg, spec, z0, fh, nl, t)
    for lv in range(nl):
        zl = z0 + lv * fh
        H = fh
        kind = cfg.get("ground", cfg["siding"]) if lv == 0 else cfg["siding"]
        tk = WALL_T[kind]
        for side in ("front", "back", "west", "east"):
            M, L = wall_m(cfg, side, zl, t)
            ops = place_ops(L, H, spec.get((side, lv), []))
            shell.join(siding(kind, L, H, int(r.integers(1e6)), ops, stones=qstones.get(side, ()) if lv == 0 else ()), M)
            P.append(dict(side=side, level=lv, m=M, L=L, H=H, ops=ops, t=tk))
        if lv > 0:
            # cinta de entrepiso: tabla de 1x8 (0,18 x 0,03) clavada sobre la junta de niveles
            bm_ = "wood_dark" if bid == "CAB_1_tablones" else "wood_grey"
            o0, o1 = (0.026, 0.05) if cfg["siding"] == "board_and_batten" else (0.005, 0.035)   # por delante de los junquillos
            for (a, b) in (((-w / 2 - o1, yf - o1), (w / 2 + o1, yf - o0)), ((-w / 2 - o1, d / 2 + o0), (w / 2 + o1, d / 2 + o1)),
                           ((-w / 2 - o1, yf - o0 + 0.0005), (-w / 2 - o0, d / 2 + o0 - 0.0005)),
                           ((w / 2 + o0, yf - o0 + 0.0005), (w / 2 + o1, d / 2 + o0 - 0.0005))):
                ax_ = 0 if abs(b[0] - a[0]) > abs(b[1] - a[1]) else 1
                lbox(shell, (a[0], a[1], zl - 0.12), (b[0], b[1], zl + 0.06), bm_, r=rw, axis=ax_, rc=0.004, grain=1.0, check=0.5,
                     sag=-0.004)
                for k in range(int(abs(b[ax_] - a[ax_]) / 0.6)):
                    c = min(a[ax_], b[ax_]) + 0.3 + 0.6 * k
                    face = (a[1 - ax_] if (a[1 - ax_] < 0) else b[1 - ax_])
                    nrm = [0.0, 0.0, 0.0]
                    nrm[1 - ax_] = -1.0 if face < 0 else 1.0
                    for dz in (-0.07, 0.01):
                        p = [0.0, 0.0, zl + dz]
                        p[ax_] = c
                        p[1 - ax_] = face
                        nail(shell, p, nrm, r=0.0046, h=0.0024)
    # ---------------- esquineros (y sillares en la PB de ladrillo) ----------------
    trim_mat = "wood_dark" if bid == "CAB_1_tablones" else "wood_grey"
    for sx in (-1, 1):
        for (yc, sy) in ((yf, -1), (d / 2, 1)):
            xo = sx * w / 2
            for lv in range(nl):
                zl, zh = z0 + lv * fh, z0 + (lv + 1) * fh
                if lv == 0 and cfg.get("ground") == "brick":
                    qs = [q for q in qplan if q[0] == (sx, sy)]
                    rq = rng(5101 + 7 * sx + 3 * sy)                      # rng propio de los sillares
                    for i, (_c, k, z, hq, lqA, lqB) in enumerate(qs):  # sillares en L de 0,28 (4 hiladas), largo y corto alternos
                        _quoin_stone(shell, xo, yc, sx, sy, z + 0.005, z + hq - 0.005, lqA, lqB, tg, rq)
                        zn = qs[i + 1] if i + 1 < len(qs) else None
                        if zn:                                                # tendel entre dos sillares
                            _quoin_beds(shell, xo, yc, sx, sy, z + hq - 0.005, z + hq + 0.005, min(lqA, zn[4]), min(lqB, zn[5]))
                        if i == 0:
                            _quoin_beds(shell, xo, yc, sx, sy, z, z + 0.005, lqA, lqB)
                    continue
                # tabla en la cara del testero (cubre el canto del muro de frente/fondo) y tabla en la cara de frente/fondo
                xo2 = xo + sx * 0.0015                                    # 1,5 mm por delante de la testa de la tabla traslapada
                lbox(shell, (min(xo2, xo2 + sx * 0.026), min(yc + sy * 0.0275, yc - sy * (t + 0.12)), zl),
                     (max(xo2, xo2 + sx * 0.026), max(yc + sy * 0.0275, yc - sy * (t + 0.12)), zh), trim_mat, r=rw, axis=2, rc=0.004,
                     grain=1.0, check=0.6, bow=rw.uniform(-0.002, 0.002))
                lbox(shell, (min(xo - sx * 0.001, xo - sx * 0.15), min(yc + sy * 0.0015, yc + sy * 0.0275), zl),
                     (max(xo - sx * 0.001, xo - sx * 0.15), max(yc + sy * 0.0015, yc + sy * 0.0275), zh), trim_mat, r=rw, axis=2, rc=0.004,
                     grain=1.0, check=0.6, bow=rw.uniform(-0.002, 0.002))
                for zz in [zl + 0.25 + 0.6 * k for k in range(int(fh / 0.6))]:
                    nail(shell, (xo + sx * 0.0275, yc - sy * (t + 0.05), zz), (sx, 0, 0), r=0.0046, h=0.0024)
                    nail(shell, (xo - sx * 0.075, yc + sy * 0.0275, zz + 0.05), (0, sy, 0), r=0.0046, h=0.0024)
    # ---------------- entrepiso ----------------
    ceil0 = []                                     # vigas y duela del nivel superior (las divisiones de PB suben hasta ellas)
    if nl > 1:
        z1 = z0 + fh
        skip = [hole] if hole else []
        holes1 = [hole] if hole else []
        if cfg.get("chimney"):
            chx, chy, chw, chd = CHIMNEY
            ch_hole = (chx - chw / 2 - 0.05, chx + chw / 2 + 0.05, chy - chd / 2 - 0.05, chy + chd / 2 + 0.05)
            skip.append(ch_hole)
            holes1.append((chx - chw / 2 - 0.004, chx + chw / 2 + 0.004, chy - chd / 2 - 0.004, chy + chd / 2 + 0.004))
        if cfg.get("stove_pipe"):
            sx_, sy_ = STOVE_XY
            holes1.append((sx_ - 0.14, sx_ + 0.14, sy_ - 0.14, sy_ + 0.14))
        jx1 = []
        tb = max(t, tg) + (0.002 if tg > t else 0.0)                    # sobre PB de ladrillo: la duela no se mete en el muro
        joists(inter, -w / 2 + tb, w / 2 - tb, yf + t, d / 2 - t, z1 - 0.03, skip=skip, r=rw, xs_out=jx1, boxes_out=ceil0)
        boards_floor(inter, -w / 2 + tb, w / 2 - tb, yf + tb, d / 2 - tb, z1, rw, holes=holes1, missing=0.06, nail_xs=jx1)
        ceil0.append((-w / 2 + tb, w / 2 - tb, yf + tb, d / 2 - tb, z1 - FLOOR_T))
    if cfg.get("loft"):                                                            # tapanco sobre la mitad trasera
        zl = z0 + fh
        jxl = []
        joists(inter, -w / 2 + t, w / 2 - t, 0.2, d / 2 - t, zl - 0.03, r=rw, xs_out=jxl, boxes_out=ceil0)
        boards_floor(inter, -w / 2 + t, w / 2 - t, 0.2, d / 2 - t, zl, rw, missing=0.08, nail_xs=jxl)
        ceil0.append((-w / 2 + t, w / 2 - t, 0.2, d / 2 - t, zl - FLOOR_T))
        det.join(circ.railing("wood", 2.40 - (-w / 2 + t + 0.1), h=0.9, seed=cfg["seed"] + 3, missing=0.15),   # libre sobre la escalera de mano
                 T(-w / 2 + t + 0.1, 0.25, zl))
    # ---------------- escalera interior ----------------
    if hole:
        # zancas recortadas bajo las huellas: las tres primeras se pisan desde el cuarto (caída lateral < 0,6 m);
        # el barandal del lado del cuarto arranca en la 4.ª huella
        # dentro de la casa la escalera apoya en la duela: sin el dado de concreto del pie ni las zapatas de exterior del kit
        s = circ.stair_straight(width=sw, rise_total=fh - (zb0 - z0), seed=cfg["seed"] + 1, kind="wood", going=going, broken=0.08,
                                rail=None, stringers=False, footing=False)
        N_, rr, gg = s.meta["N"], s.meta["riser"], s.meta["going"]
        ks = [4] + [k for k in sorted(set(list(range(1, N_, 4)) + [N_ - 1])) if k > 4]
        s.join(circ.stair_railing([((k - 1) * gg + 0.07, 0.045, k * rr) for k in ks], h=0.9, kind="wood", seed=cfg["seed"] + 2))
        inter.join(s, T(st["x"], d / 2 - t - sw - 0.02, zb0))
        stats["stair_N"] = getattr(s, "meta", {}).get("N")
    if cfg.get("loft"):                                                            # escalera de mano al tapanco
        lad = _ladder(fh + 0.9, rw)
        y_pie = 0.2 - fh * math.tan(math.radians(14)) - 0.036            # los largueros apoyan en el canto del tapanco
        inter.join(lad, T(w / 2 - t - 0.6, y_pie, z0) @ Matrix.Rotation(math.radians(-14), 4, "X"))
    # ---------------- divisiones ----------------
    idoors = []
    for lv in range(nl):
        zl = z0 + lv * fh + (zb0 - z0 if lv == 0 else 0.0)                  # sobre la duela (en la losa de CAB_3, 2,8 cm arriba)
        cl_ = ceil0 if lv == 0 else []
        Hp = (fh - 0.005 if cl_ else fh - 0.05) - (zb0 - z0 if lv == 0 else 0.0)
        xs_ = cfg["split_x"]
        tl = tg if lv == 0 else t
        partition_wood(inter, (xs_, yf + tl), (xs_, d / 2 - tl), zl, Hp, doors=[(-0.6, 0.85)] if lv == 0 else [(-0.6, 0.85), (2.4, 0.85)],
                       out=idoors, r=rw, ceil=cl_)
        if lv == 0:
            partition_wood(inter, (xs_ + 0.026, 0.9), (w / 2 - tl, 0.9), zl, Hp, doors=[(xs_ + 1.0, 0.8)], out=idoors, r=rw, ceil=cl_)
        elif hole:
            partition_wood(inter, (-w / 2 + t, hole[2] - 0.15), (xs_ - 0.026, hole[2] - 0.15), zl, Hp, doors=[(hole[1] + 0.6, 0.85)], out=idoors,
                           r=rw, ceil=cl_)
    n_id = 0
    for dd in idoors:
        if r.random() < 0.35:
            inter.join(op.door("plank", dd["w"], dd["h"], dd["t"], seed=int(r.integers(1e6)), open_angle=max(80.0, float(r.uniform(0, 90)))),
                       dd["m"] @ T(dd["u0"], 0, 0))
            n_id += 1
        else:                                                                     # vano sin hoja: forro de jambas y cabezal
            _door_lining(inter, dd, rw)
    stats["interior_doors"] = n_id
    # ---------------- cubierta ----------------
    D = d                                   # la cubierta abarca toda la planta (en CAB_2 también la veranda)
    yc = 0.0
    seed = cfg["seed"] + 404
    P_, O_ = cfg["pitch"], cfg["ovh"]
    top = lambda x, y: rf.roof_top("gable", w, D, P_, O_, x=x, y=y - yc)  # noqa: E731
    cover = "boards" if cfg["roof"] == "boards" else "sheet"
    spot = None
    if cfg.get("torn"):
        spot = rf.damage_spot("gable", w, D, P_, O_, seed=seed, damage=0.4)
        spot = (w / 2 - 1.6, -0.95, 0.45)             # junto al hastial este, entre la faja del muro y la cumbrera
    # sin losa a la altura de la solera: ni pendolones ni escombro en z = 0; en CAB_2 tampoco tirantes (los ata el tapanco)
    # hueco de chimenea en la estructura: cabios cortados a escuadra contra brochales dobles, 5 cm libres al ladrillo
    opens = [(CHIMNEY[0], CHIMNEY[1] - yc, CHIMNEY[2] / 2 + 0.05, CHIMNEY[3] / 2 + 0.05)] if cfg.get("chimney") else None
    fr = rf.roof_frame("gable", w, D, P_, O_, seed=seed, cover=cover, tails=cfg["roof"] != "boards", damage=0.4 if spot else 0.0, spot=spot,
                       ties=not cfg.get("loft"), kingposts=False, debris=False, openings=opens)
    if cfg["roof"] == "boards":
        # hueco de la chimenea: tablones cortados a escuadra a 6,5 cm del ladrillo (bajo el tapajuntas) y sin clavos ahí
        holes = [(CHIMNEY[0], CHIMNEY[1] - yc, CHIMNEY[2] / 2 + 0.065, CHIMNEY[3] / 2 + 0.065)] if cfg.get("chimney") else None
        cv = rf.board_roof_stepped(w, D, P_, O_, seed=seed, missing=0.04, holes=holes)
    else:
        cv = rf.corrugated_roof(w, D, P_, O_, seed=seed, light=cfg["roof"] == "corrugated_light", torn=spot, detail="mid")
    MR = T(0, yc, z_crown)
    finfo = None
    if cfg.get("chimney") and cfg["roof"] == "boards":
        finfo = _flash_info(cv, w, D, P_, O_, yc, z_crown)
    if cfg.get("chimney"):
        chx, chy, chw, chd = CHIMNEY
        ac.cull_pred(cv, lambda c: abs(c.x - chx) < chw / 2 + 0.06 and abs(c.y - (chy - yc)) < chd / 2 + 0.06)
        # la estructura ya trae el hueco enmarcado: solo se quita lo que de verdad cruzaría el ladrillo
        ac.cull_pred(fr, lambda c: abs(c.x - chx) < chw / 2 + 0.004 and abs(c.y - (chy - yc)) < chd / 2 + 0.004 and c.z > 0.2)
    roof.join(fr, MR)
    roof.join(cv, MR)
    rbvh_g = BVHTree.FromBMesh(roof.bm)
    for side in ("west", "east"):
        gable(shell, cfg, side, z_crown, t, rw, top, rbvh=rbvh_g)
    # ---------------- detalles propios ----------------
    stats["openings"] = sum(dress_ops(det, p["m"], p["ops"], p["t"], r) for p in P)
    if cfg.get("porch"):
        stats["porch"] = build_porch(cfg, shell, det, roof, r)
    if cfg.get("veranda"):
        stats["veranda"] = build_veranda(cfg, shell, det, r, top, z_crown)
    if cfg.get("stove_pipe"):
        x, y = STOVE_XY
        ac.cull_pred(roof, lambda c: math.hypot(c.x - x, c.y - y) < 0.095 and c.z > z_crown)
        bvh = BVHTree.FromBMesh(roof.bm)
        sp = MB()
        wood_stove(sp, x, y, z0, rw)
        stove_pipe(sp, x, y, z0 + 0.86, z0 + fh, z_crown + top(x, y) + 1.25, bvh, rw)
        det.join(sp)
    if cfg.get("chimney"):
        chx, chy, chw, chd = CHIMNEY
        ztop = z_crown + rf.ridge_height("gable", w, D, P_, O_) + 0.75
        ch = MB()
        nc_ = brick_chimney(ch, chx, chy, chw, chd, z0, ztop, rw, thimble=("+y", z0 + 1.55))
        if finfo is not None:
            chimney_flashing(ch, chx, chy, chw, chd, z0, nc_, finfo, rw)
        det.join(ch)
    if cfg.get("cistern"):
        det.join(cistern(rw), T(-0.3, 1.02, 0.0))
    if cfg.get("torn"):                                                          # trozos de cabio y correa caídos al piso
        rd = rng(cfg["seed"] + 77)
        for k in range(5):
            L = float(rd.uniform(0.5, 0.9))
            a = float(rd.uniform(-12, 12))
            px, py = float(rd.uniform(1.2, 1.9)), -1.45 + 0.28 * k                  # una franja por trozo, bajo el desgarro
            wd, ht = (0.05, 0.12) if k % 2 else (0.06, 0.04)
            pl = MB()
            lumber(pl, (-L / 2, 0.0, ht / 2), (L / 2, 0.0, ht / 2), wd, ht, "wood", up=(0, 0, 1), r=rd, rc=0.004, grain=1.0,
                   check=0.6, jag0=rd.uniform(0.02, 0.05), jag1=rd.uniform(0.02, 0.06))
            if k % 2:
                nail(pl, (-L / 2 + 0.06, 0.0, ht), (0, 0, 1), pop=0.03, bend=0.5)
            inter.join(pl, T(px, py, z0 - 0.003) @ RZ(a))                          # asentado en la duela (tope 1,994..2,004)
    back_steps = []
    if cfg["base"] == "slab" and z0 > 0.25:                                      # escalón de madera en las puertas traseras
        for kind, uc, dw, dh, sill in SPECS[bid].get(("back", 0), []):
            if kind != "door":
                continue
            xc = w / 2 - uc
            stb = circ.stair_straight(width=1.0, rise_total=z0, seed=cfg["seed"] + 25, kind="wood", going=0.28, broken=0.1)
            runb = (stb.meta["N"] - 1) * 0.28 if hasattr(stb, "meta") and "N" in stb.meta else 0.56
            det.join(stb, T(xc - 0.5, d / 2 + 0.05 + runb, 0.0) @ RZ(-90))
            back_steps.append((xc - 0.55, xc + 0.55, d / 2, d / 2 + 0.1 + runb))
    if cfg.get("gutter"):
        stats["gutters"] = build_gutters(cfg, roof, det, top, z_crown, yf, yc, D)
    if bid == "CAB_1_tablones":
        det.join(barrel(int(r.integers(1e6))), T(1.6, yf - 0.55, 0.0))
        det.join(woodpile(int(r.integers(1e6)), 2.4, 1.0), T(2.8, yf - 0.9, 0.0))
    # ---------------- base de arena y hierba ----------------
    acfg = dict(id=cid, xs=[-w / 2, w / 2], ys=[yf if not cfg.get("veranda") else -d / 2, d / 2], seed=cfg["seed"],
                footprint=[(-w / 2, w / 2, (yf if not cfg.get("veranda") else -d / 2), d / 2)])
    keep = [(-1.0, -d / 2 - 3.0, 1.0, -d / 2)]
    caps = [(a - 0.05, b + 0.05, c0 - 0.05, c1, 0.08) for (a, b, c0, c1) in back_steps]
    keep += [(a - 0.3, c0, b + 0.3, c1 + 1.0) for (a, b, c0, c1) in back_steps]
    for kind, uc, dw, dh, sill in SPECS[bid].get(("back", 0), []):               # puertas traseras: umbral sin hierba
        if kind == "door":
            keep.append((w / 2 - uc - dw / 2 - 0.35, d / 2, w / 2 - uc + dw / 2 + 0.35, d / 2 + 1.6))
    if cfg.get("cistern"):
        keep.append((-1.55, -0.03, 0.95, 2.07))
    if cfg["base"] == "stilts":                                                 # cruces de San Andrés de los pilotes
        keep += [(sx * (w / 2 - 0.24) - 0.4, -d / 2, sx * (w / 2 - 0.24) + 0.4, d / 2) for sx in (-1, 1)]
        keep += [(-w / 2, sy * (d / 2 - 0.24) - 0.4, w / 2, sy * (d / 2 - 0.24) + 0.4) for sy in (-1, 1)]
    sr = stats.get("porch", {}).get("stair_rect")
    if sr:                                                                       # la arena no tapa los escalones del porche
        caps.append((sr[0] - 0.05, sr[1] + 0.05, sr[2] - 0.05, sr[3] + 0.05, 0.03))
    if cfg.get("porch") and cfg["porch"]["side"] == "west":
        acfg["footprint"].append((-w / 2 - cfg["porch"]["depth"], -w / 2, yf + 0.3, d / 2 - 0.3))
        keep.append((-w / 2 - cfg["porch"]["depth"] - 1.2, 1.2, -w / 2 - cfg["porch"]["depth"], 2.7))
    if cfg.get("porch") and cfg["porch"]["side"] == "front":
        pc = cfg["porch"]
        acfg["footprint"].append((pc["x0"], pc["x1"], yf - pc["depth"], yf))
        sx0, sx1 = pc["stair_x"]
        keep.append((sx0 - 0.3, yf - pc["depth"] - 1.6, sx1 + 0.3, yf - pc["depth"]))
    if cfg.get("veranda"):                                                       # pie de la escalera exterior
        keep.append((-w / 2 - 0.2, -d / 2 - stats["veranda"]["stair_run"] - 1.0, -w / 2 + 1.5, -d / 2))
    if bid == "CAB_1_tablones":                                                  # tonel y leñero: sin hierba encima
        keep.append((1.2, yf - 1.0, 2.0, yf - 0.1))
        keep.append((2.6, yf - 1.35, 5.4, yf - 0.4))
    import apt_builder as ab
    if cfg["base"] == "stilts":
        acfg["footprint"] = [(-w / 2 + 0.12 + dx - 0.3, -w / 2 + 0.12 + dx + 0.3, y - 0.3, y + 0.3) for dx in (0, w / 3 - 0.12, 2 * w / 3 - 0.12, w - 0.24)
                             for y in (-d / 2 + 0.12, 0.0, d / 2 - 0.12)]
    stats["tufts"] = ab.build_skirt(acfg, sk, margin=3.0, keep_clear=keep, inset=0.05, fill_inside=True, tuft_clear=0.35, caps=caps,
                                     cap_inside=0.15)
    for nm, mb in (("Shell", shell), ("Details", det), ("Interior", inter), ("Roof", roof), ("Skirt", sk)):
        if len(mb.bm.faces):
            out[nm].append(mb.finish(f"{cid}_{nm}", cols[nm], uv_size=2.0, merge=0))
    out["stats"] = stats
    out["cfg"] = cfg
    out["placed"] = [dict(p, side=p["side"], level=p["level"]) for p in P]
    return out


# ----------------------------------------------------------------------------------------------
# piezas de construcción
# ----------------------------------------------------------------------------------------------
def _ring_solid(mb, rings, mats, cap_mat):
    """Sólido de anillos apilados con la misma cantidad de puntos: tramo j de la pared con mats[j], tapas con cap_mat."""
    vs = [[mb.bm.verts.new(tuple(p)) for p in rg] for rg in rings]
    k = len(rings[0])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        for j in range(k):
            jj = (j + 1) % k
            mb.face([a[j], a[jj], b[jj], b[j]], mats[j])
    mb.face(list(reversed(vs[0])), cap_mat)
    mb.face(vs[-1], cap_mat)


def _arris_round(dz, ra):
    """Retranqueo de una arista gastada en cuarto de círculo de radio ra a la distancia dz del lecho."""
    if dz >= ra:
        return 0.0
    return ra - math.sqrt(max(0.0, ra * ra - (ra - dz) ** 2))


def _chips(cands, r, n, d_rng, r_rng):
    """Despostillados (conchas de piedra o concreto que saltaron de la arista): centro sobre una arista, radio y hondo."""
    out = []
    for _ in range(n):
        p = cands[int(r.integers(len(cands)))]()
        out.append((Vector(p), r.uniform(*r_rng), r.uniform(*d_rng), Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))))
    return out


def _chip_depth(q, chips):
    from mathutils import noise as mn
    d = 0.0
    for (c, R, D, off) in chips:
        dist = (q - c).length
        if dist < R:
            f = 1.0 - (dist / R) ** 2
            # concha: hondo máximo junto a la arista, borde vivo y estrías radiales de la fractura
            d = max(d, D * f ** 1.4 * (1.0 + 0.22 * mn.noise((q - c) * (60.0 / R ** 0.5) + off)))
    return d


def quoin_courses(zl, zq):
    """Hiladas de sillares de esquina: 0,28 (4 hiladas de ladrillo) y la última recortada a hiladas enteras (>= 2)."""
    out, z, k = [], zl, 0
    while z < zq - 0.05:
        hq = 0.28 if z + 0.28 <= zq + 1e-6 else math.floor((zq - z) / 0.07 + 1e-6) * 0.07
        if hq < 0.135:
            break
        out.append((k, z, hq))
        z += hq
        k += 1
    return out


def _quoin_stone(mb, xo, yc, sx, sy, z_b, z_t, lqA, lqB, t, r, p=0.02):
    """Sillar de esquina labrado de una pieza en L (asienta en todo el grueso del muro de 0,14 y vuelve a los dos paramentos):
    cara de punta (rock face: abombada hasta 16 mm y cubierta de lascas de ~4,5 cm con crestas vivas) dentro de un marco de
    labra a cincel (drafted margin) de ~2 cm; sobresale 2 cm del ladrillo (Ref.: almohadillado 1/2"–1 1/2" en sillería
    rock-faced), aristas gastadas (r 5 mm) y despostillados de 1,5–3,5 cm. Marco local:
    esquina exterior en el origen, X a lo largo del frente (cara en Y=-p), Y a lo largo del testero (cara en X=-p).
    Ref.: sillares de esquina de piedra almohadillada con marco a cincel (rock-faced ashlar with drafted margins)."""
    from mathutils import noise as mn
    rc, re_, hs = 0.006, 0.004, 0.0065
    O = []                                                      # (X, Y, nX, nY, cara, s, Lf, visible, interior)

    def seg(a, b, n, face, s0, s1, Lf, step, vis=True, inner=False):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        m = max(1, int(math.ceil(L / step)))
        for i in range(m):
            f = i / m
            O.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, n[0], n[1], face, s0 + (s1 - s0) * f, Lf, vis, inner))

    def arc(c, R, a0, a1, m, face):
        for i in range(m):
            an = math.radians(a0 + (a1 - a0) * i / m)
            O.append((c[0] + R * math.cos(an), c[1] + R * math.sin(an), math.cos(an), math.sin(an), face, 0.0, 1.0, True, False))
    LA, LB = lqA + p, lqB + p
    seg((-p, lqB - re_), (-p, -p + rc), (-1, 0), "B", LB - re_, rc, LB, hs)
    arc((-p + rc, -p + rc), rc, 180, 270, 4, "C")
    seg((-p + rc, -p), (lqA - re_, -p), (0, -1), "A", rc, LA - re_, LA, hs)
    arc((lqA - re_, -p + re_), re_, 270, 360, 3, "E")
    seg((lqA, -p + re_), (lqA, 0.012), (1, 0), "E", 0, 0, 1, 0.005)
    O.append((lqA, 0.012, 1, 0, "H", 0, 1, False, False))
    O.append((lqA, t, 0, 1, "H", 0, 1, False, True))
    O.append((t, t, 0, 1, "H", 0, 1, False, True))
    O.append((t, lqB, 0, 1, "H", 0, 1, False, True))
    seg((0.012, lqB), (-p + re_, lqB), (0, 1), "E", 0, 0, 1, 0.005)
    arc((-p + re_, lqB - re_), re_, 90, 180, 3, "E")
    # hiladas horizontales: finas junto a los lechos (arista gastada), ~1 cm en el centro
    H = z_t - z_b
    zr = [0.0, 0.0012, 0.003, 0.0055, 0.009, 0.014, 0.02]
    nm_ = max(1, int(round((H - 0.04) / 0.0075)))
    mid = [0.02 + (H - 0.04) * i / nm_ for i in range(1, nm_)]
    zs = sorted(set([z_b + q for q in zr] + [z_b + q for q in mid] + [z_t - q for q in zr]))
    off = Vector((r.uniform(-90, 90), r.uniform(-90, 90), r.uniform(-90, 90)))
    cand = [lambda: (-p, -p, r.uniform(z_b, z_t)),
            lambda: (r.uniform(0.02, lqA - 0.02), -p, z_t if r.uniform() < 0.6 else z_b),
            lambda: (-p, r.uniform(0.02, lqB - 0.02), z_t if r.uniform() < 0.6 else z_b),
            lambda: (lqA, -p, r.uniform(z_b, z_t)), lambda: (-p, lqB, r.uniform(z_b, z_t))]
    nch = int(r.choice([1, 1, 2, 2, 3]))
    chips = _chips(cand, r, nch, (0.004, 0.012), (0.015, 0.035))
    rings = []
    for z in zs:
        dz = min(z - z_b, z_t - z)
        ring = []
        for (X, Y, nX, nY, face, s, Lf, vis, inner) in O:
            d = 0.0
            if vis:
                q = Vector((X, Y, z))
                if face in ("A", "B"):
                    e = min(s, Lf - s, dz)
                    mw = 0.021 + 0.006 * mn.noise(q * 9.0 + off)                    # línea de golpe irregular del marco
                    w_ = min(1.0, max(0.0, (e - mw) / 0.009))
                    w_ = w_ * w_ * (3 - 2 * w_)
                    # cara de punta: abombada hacia el centro y llena de conchas (lascas) de ~4,5 cm que dejó el puntero;
                    # entre concha y concha queda una cresta viva
                    vd = mn.voronoi(q * 22.0 + off)[0]
                    shell_ = 0.0075 * min(1.0, (vd[1] - vd[0]) * 2.4) ** 0.8
                    bul = 0.008 + 0.008 * min(1.0, max(0.0, e - mw) / 0.06)
                    d += w_ * max(0.0015, bul - shell_ + 0.0015 * mn.noise(q * 60.0 + off * 1.7))
                    d += 0.00035 * mn.noise(q * 70.0 + off)                          # marco a cincel: casi plano
                d -= _arris_round(dz, 0.005)
                d -= _chip_depth(q, chips)
            Xw, Yw = X + nX * d, Y + nY * d
            ring.append((xo - sx * Xw, yc - sy * Yw, z))
        rings.append(ring)
    mats = []
    for j in range(len(O)):
        a, b = O[j], O[(j + 1) % len(O)]
        mats.append("plaster" if (a[8] and b[8]) else "concrete")
    _ring_solid(mb, rings, mats, "concrete")


def _quoin_beds(mb, xo, yc, sx, sy, z0_, z1_, lqA, lqB, p=0.02):
    """Tendel de mortero entre sillares en la parte que vuela del ladrillo (4 mm rehundido del paramento del sillar)."""
    def W(X, Y):
        return xo - sx * X, yc - sy * Y
    for (a, b) in (((-p + 0.004, -p + 0.004), (lqA - 0.004, 0.0079)), ((-p + 0.004, 0.0079), (0.0079, lqB - 0.004))):
        pa, pb = W(*a), W(*b)
        mb.box((min(pa[0], pb[0]), min(pa[1], pb[1]), z0_ + 0.0003), (max(pa[0], pb[0]), max(pa[1], pb[1]), z1_ - 0.0003), "mortar")


def _slab(mb, x0, x1, y0, y1, z_b, z_t, r):
    """Losa / murete de cimentación de concreto colado en cimbra de tablas de 1x8 (18,4 cm): tablas marcadas con escalón de
    0–1,5 mm y aleta de lechada en cada junta, juntas verticales de la cimbra cada 2,44 m (largo de tabla/triplay), chaflán
    de 15 mm en las esquinas verticales (tira de chaflán de 3/4"), canto superior boleado con volteador (r 8 mm) y
    despostillados de 2–5,5 cm en aristas. Todo el relieve va hacia dentro de la caja nominal (nada choca con el porche)."""
    from mathutils import noise as mn
    ch, step, BW, PW = 0.015, 0.016, 0.184, 2.44
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    O = []                                                      # (x, y, nx, ny, lado, s)
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = uy, -ux                                        # recorrido antihorario: la normal exterior queda a la derecha
        m = int(math.ceil((L - 2 * ch) / step))
        ss = {round(ch + (L - 2 * ch) * i / m, 5) for i in range(m + 1)}
        ss |= {round(q * PW + dq, 5) for q in range(1, int(L / PW) + 1) for dq in (-0.004, 0.0, 0.004) if ch + 0.02 < q * PW < L - ch - 0.02}
        for s in sorted(ss):                                    # del fin de un lado al inicio del siguiente: la cara del chaflán
            O.append((a[0] + ux * s, a[1] + uy * s, nx, ny, k, s))
    joints = [z_t - BW * q for q in range(1, 6) if z_t - BW * q > 0.02]
    zl = [z_b, -0.02, 0.0]
    zl += [z_t - q for q in (0.0, 0.0008, 0.002, 0.0035, 0.0055, 0.008, 0.012, 0.017)]
    for jz in joints:
        zl += [jz - 0.003, jz, jz + 0.003]
    zl += [(z_t - 0.02) * i / 24 for i in range(1, 24)]
    zs = sorted(set(round(z, 5) for z in zl if z_b <= z <= z_t))
    zs = [z for i, z in enumerate(zs) if i == 0 or z - zs[i - 1] > 0.0007]
    rr = r
    boff = {(k, q, c): rr.uniform(-0.0015, 0.0) for k in range(4) for q in range(8) for c in range(8)}
    per = 2 * ((x1 - x0) + (y1 - y0))

    def c_top():
        k, f = int(rr.integers(4)), rr.uniform(0.03, 0.97)
        a, b = corners[k], corners[(k + 1) % 4]
        return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, z_t)

    def c_cor():
        k = int(rr.integers(4))
        return (corners[k][0], corners[k][1], rr.uniform(0.02, z_t))
    chips = _chips([c_top, c_top, c_top, c_cor], rr, int(per / 1.1), (0.006, 0.018), (0.02, 0.055))
    off = Vector((rr.uniform(-90, 90), rr.uniform(-90, 90), rr.uniform(-90, 90)))
    near = [[c for c in chips if math.hypot(x - c[0].x, y - c[0].y) < c[1]] for (x, y, *_q) in O]
    rings = []
    for z in zs:
        dz = z_t - z
        isj = any(abs(z - jz) < 1e-4 for jz in joints)
        ring = []
        for i, (x, y, nx, ny, k, s) in enumerate(O):
            d = -0.0025
            if z > 0.0:
                q = min(int((z_t - z) / BW), 7)
                c = min(int(s / PW), 7)
                fb = ((z_t - z) / BW) % 1.0
                if isj:
                    d += max(boff[(k, q, c)], boff[(k, max(q - 1, 0), c)]) + 0.0011         # aleta de lechada en la junta
                else:
                    d += boff[(k, q, c)] + 0.0007 * math.sin(math.pi * fb)               # tabla: escalón y pandeo
                if any(abs(s - q2 * PW) < 1e-4 for q2 in range(1, 8)):
                    d += 0.0009                                                          # junta vertical de la cimbra
                d += 0.0004 * mn.noise(Vector((x, y, z)) * 6.0 + off)
                d = min(d, 0.0)
                d -= _arris_round(dz, 0.008)
                if near[i]:
                    d -= _chip_depth(Vector((x, y, z)), near[i])
            ring.append((x + nx * d, y + ny * d, z))
        rings.append(ring)
    _ring_solid(mb, rings, ["concrete"] * len(O), "concrete")


def _quoin_plan(cfg, spec, z0, fh, nl, t):
    """Sillares de esquina de la PB de ladrillo: por esquina e hilada (esquina, k, z, alto, largo en frente/fondo, largo en
    testero medido desde el paramento del frente) y, por muro, los tramos (u0, u1, v0, v1) que ocupan (sin ladrillo ahí).
    Largos 0,42 / 0,26 alternos; se acortan si chocan con el vano, el dintel o el alféizar de una ventana cercana."""
    w, d = cfg["w"], cfg["d"]
    yf = cfg.get("front_y", -d / 2)
    zq = z0 + fh - (0.125 if nl > 1 else 0.0)                      # bajo la cinta de entrepiso
    ops, Ls = {}, {}
    for side in ("front", "back", "west", "east"):
        _M, L = wall_m(cfg, side, z0, t)
        ops[side] = [x for _, x in place_ops(L, fh, spec.get((side, 0), []))]
        Ls[side] = L

    def free(side, end, v0, v1):
        lim = 9.0
        for (u0, u1, a, b) in ops[side]:
            zones = [(u0, u1, a, b)]
            if b < fh - 0.05:
                zones.append((u0 - 0.12, u1 + 0.12, b, b + 3 * cl.COURSE))
            if a > 0.05:
                zones.append((u0 - 0.06, u1 + 0.06, a - 0.075, a))
            for (za, zb, va, vb) in zones:
                if va < v1 + 0.011 and vb > v0 - 0.011:
                    lim = min(lim, (za if end == 0 else Ls[side] - zb) - cl.JOINT - 0.012)
        return lim
    plan, stones = [], {s_: [] for s_ in ops}
    for sx in (-1, 1):
        for (yc, sy) in ((yf, -1), (d / 2, 1)):
            fb = "front" if sy < 0 else "back"
            e_fb = 0 if (sx < 0) == (sy < 0) else 1
            sd = "west" if sx < 0 else "east"
            e_sd = 1 if (sx < 0) == (sy < 0) else 0
            for (k, z, hq) in quoin_courses(z0, zq):
                v0, v1 = z - z0 + 0.005, z - z0 + hq - 0.005
                lqA = max(0.2, min(0.26 if k % 2 == 0 else 0.42, free(fb, e_fb, v0, v1)))
                lqB = max(t + 0.1, min(0.42 if k % 2 == 0 else 0.26, t + free(sd, e_sd, v0, v1)))
                plan.append(((sx, sy), k, z, hq, lqA, lqB))
                L1, L2 = Ls[fb], Ls[sd]
                stones[fb].append((0.0, lqA, v0, v1) if e_fb == 0 else (L1 - lqA, L1, v0, v1))
                stones[sd].append((0.0, lqB - t, v0, v1) if e_sd == 0 else (L2 - (lqB - t), L2, v0, v1))
    return plan, stones


def _door_lining(mb, dd, r):
    """Forro de un vano de puerta interior sin hoja: jambas y cabezal de tabla de 1x6 (0,14 x 0,02) a todo el grueso de la
    división, clavados; uno de cada tres con la jamba rajada."""
    m, u0, w, h, t = dd["m"], dd["u0"], dd["w"], dd["h"], dd["t"]
    sub = MB()
    for uu in (u0 + 0.011, u0 + w - 0.011):
        lumber(sub, (uu, t / 2, 0.003), (uu, t / 2, h - 0.002), 0.02, t + 0.012, "wood_grey", up=(0, 1, 0), r=r, rc=0.003, grain=1.0,
               check=0.7 if r.random() < 0.33 else 0.0)
    lumber(sub, (u0 + 0.0215, t / 2, h - 0.011), (u0 + w - 0.0215, t / 2, h - 0.011), 0.02, t + 0.012, "wood_grey", up=(0, 1, 0),
           r=r, rc=0.003, grain=1.0)
    mb.join(sub, m)
    sub.bm.free()


def _ladder(Lr, r):
    """Escalera de mano de carpintero: largueros 2x3 de canto (0,045 x 0,07) y peldaños redondos de Ø35 (24 lados) metidos
    2 cm en los largueros cada 0,27 m (OSHA 1910.23: 25–36 cm); un peldaño roto. Origen al pie, sube en +Z."""
    lad = MB()
    for sx in (-0.22, 0.22):
        lumber(lad, (sx, 0.0, 0.0), (sx, 0.0, Lr), 0.045, 0.07, "wood", up=(0, 1, 0), r=r, rc=0.004, grain=1.0, check=0.6,
               bow=r.uniform(-0.004, 0.004))
    broken = int(r.integers(3, 8))
    for k in range(1, 11):
        z = k * 0.27 + 0.0175
        if k == broken:
            for sx, sg in ((-0.2225, 1), (0.2225, -1)):
                lad.cyl((sx, 0.0, z), (sx + sg * r.uniform(0.06, 0.12), 0.0, z - 0.01), 0.0175, seg=24, mat="wood")
            continue
        lad.cyl((-0.2445, 0.0, z), (0.2445, 0.0, z), 0.0175, seg=24, mat="wood")      # espiga pasada, 2 mm saliente
        for sx in (-0.22, 0.22):
            nail(lad, (sx, -0.035, z), (0, -1, 0), r=0.0042, h=0.0018, seg=6)
    return lad


def _stilts(cfg, shell, rw, r):
    """Pilotes de CAB_2: dados de concreto 0,60 con corona achaflanada, base de acero, pilote 8x8 aserrado (0,20) con fendas,
    viga madre 8x10 (0,20 x 0,25) apoyada en el pilote con cachetes de 2x6 atornillados por ambos lados, tornapuntas de 4x4 en
    los pilotes interiores, cruces de San Andrés de 2x6 (una diagonal por cada cara) con tornillos de carruaje de 1/2"."""
    w, d = cfg["w"], cfg["d"]
    z0 = cfg["z0"]
    yf = cfg.get("front_y", -d / 2)
    t = WALL_T[cfg["siding"]]
    xs = [-w / 2 + 0.12, -w / 6, w / 6, w / 2 - 0.12]
    ys = [-d / 2 + 0.12, 0.0, d / 2 - 0.12]
    zg0, zg1 = z0 - 0.48, z0 - 0.23                                          # viga madre
    zb = 0.25                                                                  # corona del dado
    for x in xs:
        for y in ys:
            _loft_rr(shell, x, y, [(0.6, 0.6, -0.15), (0.6, 0.6, zb - 0.03), (0.55, 0.55, zb)], "concrete", rad=0.02, n=4)
            _post_base(shell, x, y, zb, 0.20, rw, straps="x", h=0.13)
            tilt = float(rw.uniform(-0.25, 0.25))
            pm = MB()
            lumber(pm, (0, 0, 0.0), (0, 0, zg0 - zb - 0.006 - 0.001), 0.2, 0.2, "wood_dark", up=(0, 1, 0), r=rw, rc=0.008, grain=1.0,
                   check=1.0, step=0.4, fenda=2)                       # dos fendas de secado que se abren hacia una testa
            shell.join(pm, T(x, y, zb + 0.006) @ Matrix.Rotation(math.radians(tilt), 4, "X"))
            # cachetes (2x6 de 0,55) en las caras ±y: abrazan pilote y viga madre, 2 tornillos en cada uno
            for sg in (-1, 1):
                yy = y + sg * (0.1 + 0.019 + 0.0005)
                lumber(shell, (x, yy, zg0 - 0.28), (x, yy, zg1 - 0.006), 0.14, 0.038, "wood_grey", up=(0, 1, 0), r=rw, rc=0.004, grain=1.0,
                       check=0.5)
            for zz in (zg0 - 0.2, zg0 - 0.08, zg0 + 0.07, zg0 + 0.19):
                for dx in (-0.035, 0.035):
                    bolt_head(shell, (x + dx, y + 0.1385, zz), (0, 1, 0), d=0.013, kind="carriage")
                    bolt_head(shell, (x + dx, y - 0.1385, zz), (0, -1, 0), d=0.013, kind="nut")
        # tornapuntas 4x4 a 45° bajo la viga madre (solo pilotes interiores: en los de orilla van las cruces)
    for x in xs[1:-1]:
        for y in ys:
            for sg in (-1, 1):
                a = Vector((x + sg * 0.1, y, zg0 - 0.42))
                b = Vector((x + sg * 0.52, y, zg0))
                dvec = (b - a).normalized()
                lumber(shell, a - dvec * 0.03, b + dvec * 0.03, 0.09, 0.09, "wood_grey", up=(0, 1, 0), r=rw, rc=0.005, grain=1.0,
                       check=0.5, cut0=(a, (-sg, 0, 0)), cut1=(b, (0, 0, 1)))
                for p in (a + dvec * 0.11, b - dvec * 0.11):
                    bolt_head(shell, p + Vector((0, 0.045, 0)), (0, 1, 0), d=0.012, kind="carriage")
                    bolt_head(shell, p - Vector((0, 0.045, 0)), (0, -1, 0), d=0.012, kind="nut")
    for y in ys:                                                               # vigas madre (las viguetas apoyan en ellas)
        lbox(shell, (-w / 2, y - 0.1, zg0), (w / 2, y + 0.1, zg1), "wood_dark", r=rw, axis=0, rc=0.008, check=1.0, grain=1.0, step=0.6)
    for (a, b) in (((-w / 2, yf), (w / 2, yf + t)), ((-w / 2, d / 2 - t), (w / 2, d / 2)),       # vigas de borde bajo los muros
                   ((-w / 2, yf + t), (-w / 2 + t, d / 2 - t)), ((w / 2 - t, yf + t), (w / 2, d / 2 - t))):
        lbox(shell, (a[0], a[1], zg1 + 0.001), (b[0], b[1], z0 - 0.0305), "wood_dark", r=rw, rc=0.006, check=0.7, grain=1.0)
    # soleras bajo los muros (sobre las vigas de borde, fuera de la duela): cierran los 3 cm entre viga y muro
    for (a, b) in (((-w / 2, yf), (w / 2, yf + t - 0.021)), ((-w / 2, d / 2 - t + 0.021), (w / 2, d / 2)),
                   ((-w / 2, yf + t - 0.0205), (-w / 2 + t - 0.021, d / 2 - t + 0.0205)), ((w / 2 - t + 0.021, yf + t - 0.0205), (w / 2, d / 2 - t + 0.0205))):
        lbox(shell, (a[0], a[1], z0 - 0.0303), (b[0], b[1], z0 - 0.0005), "wood_dark", r=rw, rc=0.004, grain=0.8)
    # cruces de San Andrés: en frente y fondo, una diagonal por la cara exterior y la otra por la interior del pilote
    zl_, zh_ = 0.5, 1.1
    for i in range(len(xs) - 1):
        for y in (ys[0], ys[-1]):
            out_s = -1 if y < 0 else 1
            for kd, (a, b) in enumerate((((xs[i], zl_), (xs[i + 1], zh_)), ((xs[i], zh_), (xs[i + 1], zl_)))):
                face = out_s if kd == 0 else -out_s
                yy = y + face * (0.1 + 0.02)
                p0, p1 = Vector((a[0], yy, a[1])), Vector((b[0], yy, b[1]))
                _brace(shell, p0, p1, Vector((0, face, 0)), rw)
    for j in range(len(ys) - 1):
        for x in (xs[0], xs[-1]):
            face = -1 if x < 0 else 1                         # cara exterior del pilote de orilla (no cruza la diagonal interior)
            xx = x + face * (0.1 + 0.02)
            p0, p1 = Vector((xx, ys[j], zl_)), Vector((xx, ys[j + 1], zh_))
            _brace(shell, p0, p1, Vector((face, 0, 0)), rw)


def _brace(mb, p0, p1, nrm, r):
    """Diagonal de 2x6 (0,14 x 0,04) de p0 a p1 (centros de pilote) prolongada 8 cm, con la cara ancha contra el pilote
    (normal nrm hacia afuera) y un tornillo de carruaje en cada pilote (tuerca y arandela del otro lado)."""
    dvec = (p1 - p0).normalized()
    a, b = p0 - dvec * 0.08, p1 + dvec * 0.08
    lumber(mb, a, b, 0.14, 0.04, "wood_grey", up=tuple(nrm), r=r, rc=0.004, grain=1.0, check=0.6 if r.random() < 0.4 else 0.0,
           jag0=0.0, jag1=0.0)
    for p in (p0, p1):
        bolt_head(mb, p + nrm * 0.02, nrm, d=0.013, kind="carriage")
        nail(mb, p + nrm * 0.02 + dvec * 0.05 + Vector((0, 0, 0.03)), nrm, r=0.0046, h=0.0024)


def _rib(mb, axis_pt, along, out, up, L, mat="metal_rust"):
    """Nervio de fundición sobre una placa: perfil de trapecio con chaflán de desmoldeo y acuerdo (filete) en la raíz,
    metido 1 mm en la placa; los extremos se cierran en cuarto de círculo. axis_pt: inicio del nervio sobre la cara."""
    prof = [(-0.013, -0.001), (-0.0085, 0.0012), (-0.0062, 0.0045), (-0.0052, 0.010), (-0.0035, 0.0128), (0.0, 0.0135),
            (0.0035, 0.0128), (0.0052, 0.010), (0.0062, 0.0045), (0.0085, 0.0012), (0.013, -0.001)]
    ss = [0.0, 0.002, 0.005, 0.009, 0.014] + [L * i / 8 for i in range(1, 8)] + [L - 0.014, L - 0.009, L - 0.005, L - 0.002, L]
    ss = sorted(set(round(s, 5) for s in ss if 0 <= s <= L))
    rings = []
    for s in ss:
        e = min(s, L - s) / 0.014
        f = max(0.18, math.sqrt(max(0.0, 1.0 - (1.0 - min(e, 1.0)) ** 2)))
        c = axis_pt + along * s
        rings.append([c + up * (u * (0.55 + 0.45 * f)) + out * (h * f if h > 0 else h) for (u, h) in prof])
    _ring_solid(mb, rings, [mat] * len(prof), mat)


def _char_log(mb, p0, p1, R, r, flat=0.0):
    """Leño a medio quemar: sección con la cara del hacha (flat) y la corteza, carbón cuarteado en piel de cocodrilo
    (grietas entre celdas de ~2 cm) y las puntas consumidas en cono irregular."""
    from mathutils import noise as mn
    ax = (Vector(p1) - Vector(p0))
    L = ax.length
    ax.normalize()
    a1 = ax.orthogonal().normalized()
    a2 = ax.cross(a1).normalized()
    off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))
    nseg = 40
    nr = max(8, int(L / 0.0065))
    ss = [L * i / nr for i in range(nr + 1)]
    rings = []
    for s in ss:
        e = min(s, L - s) / L
        taper = min(1.0, 0.25 + 3.2 * e) ** 0.7                                          # puntas consumidas
        ring = []
        for k in range(nseg):
            an = 2 * PI * k / nseg
            dr = Vector((math.cos(an), math.sin(an), 0.0))
            rr = R * taper * (1.0 + 0.06 * mn.noise(Vector((an * 1.3, s * 9.0, 0.0)) + off))
            q = Vector(p0) + ax * s + a1 * (dr.x * rr) + a2 * (dr.y * rr)
            vd = mn.voronoi(q * 55.0 + off)[0]
            rr -= 0.004 * max(0.0, 1.0 - (vd[1] - vd[0]) * 14.0) ** 0.7                    # grietas del carbón (piel de cocodrilo)
            rr += 0.0012 * mn.noise(q * 140.0 + off)
            y_ = dr.y * rr
            if flat and y_ > R * (1 - flat):
                y_ = R * (1 - flat) + 0.15 * (y_ - R * (1 - flat))                       # cara rajada a hacha
            ring.append(Vector(p0) + ax * s + a1 * (dr.x * rr) + a2 * y_)
        rings.append(ring)
    _ring_solid(mb, rings, ["wood_dark"] * nseg, "wood_dark")


def wood_stove(mb, x, y, z, r):
    """Estufa de leña de caja de hierro colado (0,56 x 0,44 x 0,86 con patas; tipo US Stove 1269E: hogar de ~10 x 11 x 18 in,
    collarín de 6 in): cuerpo de placas fundidas de 9 mm (frente con la boca, costados con nervios de fundición con chaflán y
    filete, fondo) unidas en las esquinas con costura sellada y tornillos de cabeza hexagonal; placa superior con hornilla y
    tapa de levantar; puerta abierta (~105°) con marco de fundición, moldura, cordón de junta de fibra y manija de resorte.
    Dentro: forro de ladrillo refractario de 9 x 4 1/2 x 1 1/4 in (0,229 x 0,114 x 0,032, «splits») en costados, fondo y piso,
    parrilla de barras sobre el cenicero, deflector de acero arriba, cama de ceniza y dos leños a medio quemar.
    Ref.: sylvane.com (US Stove US1269E: 21,9 x 33 x 25,6 in, hogar 10 x 10,9 x 18,2 in, collarín de 6 in)."""
    zb = z + 0.17
    th = 0.009
    X0, X1, Y0, Y1, Z0, Z1 = x - 0.28, x + 0.28, y - 0.22, y + 0.22, zb + 0.004, zb + 0.5
    yd = Y0
    mb.box((x - 0.30, y - 0.24, zb + 0.5), (x + 0.30, y + 0.24, zb + 0.528), "metal_rust", bevel=0.006, seg=4)        # placa superior
    mb.box((x - 0.29, y - 0.23, zb - 0.02), (x + 0.29, y + 0.23, zb + 0.004), "metal_rust", bevel=0.006, seg=4)       # zócalo
    # costados y fondo (placas separadas: la costura de 0,5 mm se lee en la esquina) y frente con la boca
    for sg in (-1, 1):
        xa, xb_ = (X1 - th, X1) if sg > 0 else (X0, X0 + th)
        mb.box((xa, Y0 + th + 0.0005, Z0), (xb_, Y1 - th - 0.0005, Z1), "metal_rust", bevel=0.003, seg=3)
        for k in range(5):                                                       # nervios de fundición
            _rib(mb, Vector((x + sg * 0.28, y - 0.17, zb + 0.087 + 0.085 * k)), Vector((0, 1, 0)), Vector((sg, 0, 0)),
                 Vector((0, 0, 1)), 0.34)
        for yy in (Y0 + 0.016, Y1 - 0.016):                                       # tornillos de las esquinas
            for zz in (zb + 0.05, zb + 0.25, zb + 0.45):
                bolt_head(mb, (x + sg * 0.28, yy, zz), (sg, 0, 0), d=0.008, kind="nut", seg=12)
    mb.box((X0, Y1 - th, Z0), (X1, Y1, Z1), "metal_rust", bevel=0.003, seg=3)
    fp = MB()
    cl._strip_wall(fp, 0.56, Z1 - Z0, 0.0, th, [(0.13, 0.43, 0.116, 0.356)], "metal_rust", "metal_rust", "metal_rust")
    mb.join(fp, T(X0, yd, Z0))
    fp.bm.free()
    # canto boleado alrededor del frente y marco de fundición de la boca (moldura de 12 mm)
    bead = [(0.006 * math.cos(2 * PI * i / 12), 0.006 * math.sin(2 * PI * i / 12)) for i in range(12)]
    mb.sweep(bead, [(X0 + 0.002, yd, Z0 + 0.002), (X1 - 0.002, yd, Z0 + 0.002), (X1 - 0.002, yd, Z1 - 0.002), (X0 + 0.002, yd, Z1 - 0.002)],
             mat="metal_rust", closed_path=True, normal=(0, -1, 0))
    rim = [(0.0, -0.003), (0.0, 0.007), (0.003, 0.011), (0.013, 0.012), (0.019, 0.006), (0.022, 0.0), (0.022, -0.003)]
    ox0, ox1, oz0, oz1 = X0 + 0.13, X0 + 0.43, Z0 + 0.116, Z0 + 0.356
    mb.sweep(rim, [(ox0, yd, oz0), (ox1, yd, oz0), (ox1, yd, oz1), (ox0, yd, oz1)], mat="metal_rust", closed_path=True,
             normal=(0, -1, 0))
    # pestillo (uña fija en el frente) y bisagras de pernio (nudos fijos al frente)
    mb.box((x + 0.178, yd - 0.022, zb + 0.228), (x + 0.2, yd + 0.001, zb + 0.252), "metal_rust", bevel=0.003, seg=2)
    hx, hy = x - 0.185, yd - 0.024
    for zz in (zb + 0.14, zb + 0.34):
        mb.cyl((hx, hy, zz - 0.028), (hx, hy, zz - 0.0005), 0.011, seg=24, mat="metal_rust")
        mb.cyl((hx, hy, zz - 0.004), (hx, hy, zz + 0.034), 0.0045, seg=16, mat="metal_rust")         # perno
        mb.box((hx - 0.02, hy - 0.004, zz - 0.026), (hx - 0.006, yd + 0.002, zz - 0.004), "metal_rust", bevel=0.002, seg=2)
    # ---- puerta (armada cerrada y girada 105° sobre el eje de las bisagras) ----
    dp = MB()
    dp.box((x - 0.17, yd - 0.026, zb + 0.1), (x + 0.17, yd - 0.012, zb + 0.38), "metal_rust", bevel=0.004, seg=3)
    mold = [(-0.006, -0.002), (-0.006, 0.002), (-0.003, 0.005), (0.003, 0.005), (0.006, 0.002), (0.006, -0.002)]
    dp.sweep(mold, [(x - 0.15, yd - 0.026, zb + 0.12), (x + 0.15, yd - 0.026, zb + 0.12), (x + 0.15, yd - 0.026, zb + 0.36),
                    (x - 0.15, yd - 0.026, zb + 0.36)], mat="metal_rust", closed_path=True, normal=(0, -1, 0))
    _lathe(dp, [(0.0, -0.002), (0.045, -0.002), (0.045, 0.002), (0.038, 0.006), (0.0, 0.007)], 32, "metal_rust",
           axis_m(Vector((x, yd - 0.026, zb + 0.24)), (0, -1, 0)))                                  # medallón de fundición
    gp = [Vector((x - 0.161, yd - 0.0105, zb + 0.109)), Vector((x + 0.161, yd - 0.0105, zb + 0.109)),
          Vector((x + 0.161, yd - 0.0105, zb + 0.371)), Vector((x - 0.161, yd - 0.0105, zb + 0.371))]
    rope = []
    for i in range(4):                                                            # cordón de fibra en su canal (esquinas curvas)
        a_, b_ = gp[i], gp[(i + 1) % 4]
        for k in range(12):
            rope.append(a_ + (b_ - a_) * (0.06 + 0.88 * k / 11))
    rope.append(rope[0])
    dp.tube(rope, 0.0055, seg=12, mat="fabric", caps=False)
    for zz in (zb + 0.14, zb + 0.34):                                             # pernios de la hoja
        dp.cyl((hx, hy, zz), (hx, hy, zz + 0.026), 0.011, seg=24, mat="metal_rust")
        dp.box((hx + 0.006, yd - 0.031, zz + 0.002), (x - 0.12, yd - 0.025, zz + 0.024), "metal_rust", bevel=0.002, seg=2)
    hp = [Vector((x + 0.13 + 0.008 * math.cos(a), yd - 0.035 - 0.05 * a / (12 * PI), zb + 0.24 + 0.008 * math.sin(a)))
          for a in [k * PI / 6 for k in range(73)]]
    with dp.soft():
        dp.tube([Vector((x + 0.13, yd - 0.02, zb + 0.24))] + hp, 0.0022, seg=8, mat="metal_rust")
    dp.cyl((x + 0.13, yd - 0.032, zb + 0.24), (x + 0.13, yd - 0.024, zb + 0.24), 0.006, seg=16, mat="metal_rust")
    dp.box((x + 0.155, yd - 0.022, zb + 0.232), (x + 0.19, yd - 0.016, zb + 0.248), "metal_rust", bevel=0.002, seg=2)   # lengüeta
    mb.join(dp, T(hx, hy, 0) @ RZ(-105) @ T(-hx, -hy, 0))
    dp.bm.free()
    # ---- hogar: forro refractario, parrilla, deflector, ceniza y leños ----
    rb = rng(8821)                                                                # rng propio: no mueve la serie de rw
    fz = Z0 + 0.032                                                               # cara del piso de ladrillo
    gx = 0.105                                                                    # media anchura de la parrilla

    def fb(mn, mx):
        j = [rb.uniform(-0.0008, 0.0008), rb.uniform(-0.0008, 0.0008), rb.uniform(-0.0008, 0.0)]
        mb.box((mn[0] + j[0], mn[1] + j[1], mn[2]), (mx[0] + j[0], mx[1] + j[1], mx[2] + j[2]), "brick", bevel=0.0025, seg=2)
    ix0, ix1, iy0, iy1 = X0 + th + 0.001, X1 - th - 0.001, Y0 + th + 0.001, Y1 - th - 0.001
    lx0, lx1, ly1 = ix0 + 0.032, ix1 - 0.032, iy1 - 0.032
    for sg in (-1, 1):                                                            # costados: de canto, dos hiladas
        xa, xb_ = (ix0, ix0 + 0.031) if sg < 0 else (ix1 - 0.031, ix1)
        for row in range(2):
            za = Z0 + 0.0005 + row * 0.1165
            for (ya, yb) in ((iy0 + 0.004, iy0 + 0.004 + 0.229), (iy0 + 0.236, ly1 - 0.0015)):
                fb((xa, ya, za), (xb_, yb, za + 0.114))
    for row in range(2):                                                          # fondo
        za = Z0 + 0.0005 + row * 0.1165
        for (xa, xb_) in ((lx0 + 0.0015, x - 0.0015), (x + 0.0015, lx1 - 0.0015)):
            fb((xa, ly1, za), (xb_, iy1, za + 0.114))
    for sg in (-1, 1):                                                            # piso a los lados de la parrilla
        xa, xb_ = (lx0 + 0.0015, x - gx - 0.004) if sg < 0 else (x + gx + 0.004, lx1 - 0.0015)
        for (ya, yb) in ((iy0 + 0.004, iy0 + 0.004 + 0.229), (iy0 + 0.236, ly1 - 0.0015)):
            fb((xa, ya, Z0 + 0.0003), (xb_, yb, fz))
    # parrilla de barras (fundición) sobre el cenicero
    gy0, gy1 = iy0 + 0.02, ly1 - 0.004
    for sg in (-1, 1):
        mb.box((x + sg * gx - 0.008 * (sg > 0), gy0, Z0 + 0.0003), (x + sg * gx + 0.008 * (sg < 0), gy1, fz), "metal_rust", bevel=0.002, seg=2)
    for yy in (gy0, gy1 - 0.014):
        mb.box((x - gx + 0.008, yy, fz - 0.02), (x + gx - 0.008, yy + 0.014, fz), "metal_rust", bevel=0.002, seg=2)
    nb = 8
    for i in range(nb):
        cx_ = x - gx + 0.008 + (2 * gx - 0.016) * (i + 0.5) / nb
        mb.box((cx_ - 0.005, gy0 + 0.014, fz - 0.022), (cx_ + 0.005, gy1 - 0.014, fz - 0.001), "metal_rust", bevel=0.0025, seg=2)
    mb.box((x - gx + 0.0085, gy0 + 0.0145, Z0 + 0.0003), (x + gx - 0.0085, gy1 - 0.0145, Z0 + 0.0085), "rubble", bevel=0.004, seg=2)   # ceniza caída
    mb.box((ix0 + 0.033, iy0 + 0.06, Z1 - 0.07), (ix1 - 0.033, iy1, Z1 - 0.062), "metal_rust", bevel=0.002, seg=2)       # deflector
    for sg in (-1, 1):                                                            # ménsulas fundidas en los costados
        xa, xb_ = (X0 + th, ix0 + 0.045) if sg < 0 else (ix1 - 0.045, X1 - th)
        mb.box((xa, iy0 + 0.08, Z1 - 0.078), (xb_, iy1 - 0.04, Z1 - 0.07), "metal_rust", bevel=0.002, seg=2)
    # cama de ceniza: montón bajo de bordes finos sobre la parrilla y los ladrillos del piso
    from mathutils import noise as mn
    ofs = Vector((rb.uniform(-40, 40), rb.uniform(-40, 40), 0.0))
    ax0, ax1, ay0, ay1 = lx0 + 0.01, lx1 - 0.01, iy0 + 0.03, ly1 - 0.01
    nx_, ny_ = 60, 48
    top_, bot_ = [], []
    for i in range(nx_ + 1):
        for j in range(ny_ + 1):
            u, v = i / nx_, j / ny_
            px, py = ax0 + (ax1 - ax0) * u, ay0 + (ay1 - ay0) * v
            edge = min(u, 1 - u, v, 1 - v) * 2
            hh = 0.0008 + 0.022 * min(1.0, edge * 1.6) ** 1.5 * (0.6 + 0.4 * mn.noise(Vector((px * 14, py * 14, 0)) + ofs)
                                                                  + 0.12 * mn.noise(Vector((px * 60, py * 60, 0)) + ofs))
            if i in (0, nx_) or j in (0, ny_):
                hh = 0.0006
            top_.append(mb.bm.verts.new((px, py, fz + 0.0006 + hh)))
            bot_.append(mb.bm.verts.new((px, py, fz + 0.0004)))
    for i in range(nx_):
        for j in range(ny_):
            a_, b_, c_, d_ = i * (ny_ + 1) + j, (i + 1) * (ny_ + 1) + j, (i + 1) * (ny_ + 1) + j + 1, i * (ny_ + 1) + j + 1
            mb.face([top_[a_], top_[b_], top_[c_], top_[d_]], "rubble")
            mb.face([bot_[d_], bot_[c_], bot_[b_], bot_[a_]], "rubble")
    for (seq) in ([(i, 0) for i in range(nx_)] + [(nx_, j) for j in range(ny_)] + [(i, ny_) for i in range(nx_, 0, -1)]
                  + [(0, j) for j in range(ny_, 0, -1)],):
        for k in range(len(seq)):
            (i0, j0), (i1, j1) = seq[k], seq[(k + 1) % len(seq)]
            a_, b_ = i0 * (ny_ + 1) + j0, i1 * (ny_ + 1) + j1
            mb.face([bot_[a_], bot_[b_], top_[b_], top_[a_]], "rubble")
    _char_log(mb, (x - 0.16, y - 0.10, fz + 0.045), (x + 0.15, y + 0.05, fz + 0.045), 0.042, rb, flat=0.25)
    _char_log(mb, (x - 0.14, y + 0.13, fz + 0.037), (x + 0.06, y + 0.09, fz + 0.037), 0.034, rb)
    # tizones y carbones sueltos medio hundidos en la ceniza
    for _i in range(14):
        cx_, cy_ = rb.uniform(ax0 + 0.03, ax1 - 0.03), rb.uniform(ay0 + 0.02, ay1 - 0.02)
        if abs(cy_ - (y - 0.10 + (cx_ - x + 0.16) * 0.15 / 0.31)) < 0.06 or abs(cy_ - (y + 0.13 - (cx_ - x + 0.14) * 0.2)) < 0.05:
            continue
        sz = rb.uniform(0.009, 0.02)
        zc = fz + 0.008 + 0.012 * min(1.0, min(cx_ - ax0, ax1 - cx_, cy_ - ay0, ay1 - cy_) / 0.05)
        rings = []
        for (hz, sc) in ((-0.55, 0.55), (-0.1, 1.0), (0.35, 0.85), (0.6, 0.3)):
            rings.append([(cx_ + sz * sc * rb.uniform(0.75, 1.2) * math.cos(2 * PI * k / 7 + 0.3 * _i),
                           cy_ + sz * sc * rb.uniform(0.75, 1.2) * math.sin(2 * PI * k / 7 + 0.3 * _i), zc + sz * hz) for k in range(7)])
        _ring_solid(mb, rings, ["wood_dark"] * 7, "wood_dark")
    # regulador de tiro bajo la boca y bandeja de cenizas
    _lathe(mb, [(0.0, -0.004), (0.038, -0.004), (0.038, 0.004), (0.03, 0.008), (0.0, 0.009)], 32, "metal_rust",
           axis_m(Vector((x, yd - 0.004, zb + 0.055)), (0, -1, 0)))
    mb.box((x - 0.2, yd - 0.09, zb - 0.012), (x + 0.2, yd + 0.002, zb + 0.0), "metal_rust", bevel=0.003, seg=3)
    # patas torneadas
    for lx in (-0.24, 0.24):
        for ly in (-0.18, 0.18):
            _lathe(mb, [(0.0, z), (0.034, z), (0.036, z + 0.012), (0.022, z + 0.03), (0.018, z + 0.08), (0.026, z + 0.13),
                        (0.03, zb - 0.02), (0.0, zb - 0.02)], 20, "metal_rust", T(x + lx, y + ly, 0))
    # hornilla con tapa (de levantar, con la ranura) y su aro; collarín del tubo
    _lathe(mb, [(0.105, zb + 0.527), (0.105, zb + 0.534), (0.098, zb + 0.538), (0.0, zb + 0.538)], 32, "metal_rust", T(x - 0.08, y, 0))
    mb.box((x - 0.08 - 0.03, y - 0.008, zb + 0.537), (x - 0.08 + 0.03, y + 0.008, zb + 0.546), "metal_rust", bevel=0.002, seg=2)
    _lathe(mb, [(0.06, zb + 0.52), (0.083, zb + 0.528), (0.083, zb + 0.545), (0.0795, zb + 0.55), (0.0795, z + 0.86),
                (0.07, z + 0.86)], 32, "metal_rust", T(x, y, 0))


def stove_pipe(mb, x, y, z_a, z_floor, z_top, bvh, r):
    """Tubo de estufa de 6" (Ø152) en tramos de 0,61 m (24") engargolados: costura longitudinal saliente, extremo
    corrugado que entra en el tramo de abajo, 3 pijas por unión, llave de tiro con manija de resorte; collarín y placa de
    piso en el entrepiso; en el techo, bota de lámina con base sobre las crestas (plano ajustado con rayos), collar de
    tormenta y sombrerete chino con 3 patas."""
    R = 0.0762
    z = z_a
    k = 0
    while z < z_top - 0.02:
        z2 = min(z + 0.61, z_top)
        mb.cyl((x, y, z), (x, y, z2), R, seg=32, mat="metal_rust", caps=False)
        if z2 < z_top - 0.01:                                                   # boca engargolada del tramo
            _lathe(mb, [(R - 0.002, z2 - 0.035), (R + 0.0012, z2 - 0.03), (R + 0.0012, z2 + 0.0), (R - 0.002, z2 + 0.004)], 32,
                   "metal_rust", T(x, y, 0), caps=False)
        mb.box((x - 0.003, y + R - 0.002, z + 0.01), (x + 0.003, y + R + 0.0025, z2 - 0.01), "metal_rust", bevel=0.001, seg=2)  # costura
        if z2 < z_top - 0.01:
            for a in (0.4, 2.5, 4.6):
                p = Vector((x + (R + 0.0012) * math.cos(a), y + (R + 0.0012) * math.sin(a), z2 - 0.015))
                nail(mb, p, (math.cos(a), math.sin(a), 0), r=0.0042, h=0.002, mat="metal_rust", seg=8)
        z = z2
        k += 1
    # llave de tiro a 0,30 sobre el collarín
    zd = z_a + 0.3
    with mb.soft():
        mb.cyl((x - R - 0.06, y, zd), (x + R + 0.01, y, zd), 0.0032, seg=12, mat="metal_rust")
        hp = [Vector((x - R - 0.06 - 0.05 * k / 60, y + 0.009 * math.cos(k * PI / 5), zd + 0.009 * math.sin(k * PI / 5))) for k in range(61)]
        mb.tube(hp, 0.0022, seg=8, mat="metal_rust")
    # collarín y placas de techo-piso en el entrepiso (arriba y abajo de la duela)
    for (zz, sg) in ((z_floor + 0.0005, 1), ):
        pl = [(x + a, y + b) for a, b in _rrect(0.34, 0.34, 0.01, 3)]
        mb.plate(pl, 0.003, "metal_rust", m=T(0, 0, zz))
        if sg > 0:
            _lathe(mb, [(R + 0.002, zz + 0.003), (R + 0.025, zz + 0.003), (R + 0.004, zz + 0.04), (R + 0.002, zz + 0.04),
                        (R + 0.002, zz + 0.003)], 32, "metal_rust", T(x, y, 0), caps=False)
        for (a, b) in ((-0.14, -0.14), (0.14, -0.14), (0.14, 0.14), (-0.14, 0.14)):
            nail(mb, (x + a, y + b, zz + (0.003 if sg > 0 else 0.0)), (0, 0, sg), r=0.0042, h=0.002, seg=6)
    # techo: bota con base sobre las crestas de la lámina
    pts = []
    for (dx, dy) in ((-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3), (0.0, -0.32), (0.0, 0.32), (-0.32, 0.0), (0.32, 0.0)):
        hit = bvh.ray_cast(Vector((x + dx, y + dy, z_top + 3.0)), Vector((0, 0, -1)), 10.0)
        if hit[0] is not None:
            pts.append(hit[0])
    if len(pts) >= 4:
        import numpy as np
        A = np.array([[1.0, p.x - x, p.y - y] for p in pts])
        bz = np.array([p.z for p in pts])
        c0, cx_, cy_ = np.linalg.lstsq(A, bz, rcond=None)[0]
        res = max(p.z - (c0 + cx_ * (p.x - x) + cy_ * (p.y - y)) for p in pts)
        c0 += max(res, 0.0) + 0.002
        nrm = Vector((-cx_, -cy_, 1.0)).normalized()
        ux = Vector((1.0, 0.0, cx_)).normalized()
        uy = nrm.cross(ux)
        M = Matrix(((ux.x, uy.x, nrm.x, x), (ux.y, uy.y, nrm.y, y), (ux.z, uy.z, nrm.z, c0), (0, 0, 0, 1)))
        mb.plate(_rrect(0.56, 0.62, 0.015, 3), 0.0015, "metal_rust", m=M)

        def pz(px, py):
            return c0 + cx_ * (px - x) + cy_ * (py - y)
        # bota: el pie sigue el plano de la placa, la boca es horizontal y abraza el tubo
        zc = max(pz(x + 0.15 * math.cos(a), y + 0.15 * math.sin(a)) for a in [2 * PI * k / 32 for k in range(32)])
        rings = []
        for (rr, mode, dz) in ((0.15, "p", -0.004), (0.148, "p", 0.03), (R + 0.006, "h", 0.13), (R + 0.0015, "h", 0.135)):
            rg = []
            for k in range(32):
                a = 2 * PI * k / 32
                px, py = x + rr * math.cos(a), y + rr * math.sin(a)
                rg.append(Vector((px, py, (pz(px, py) if mode == "p" else zc) + dz)))
            rings.append(rg)
        cl._cap_loft(mb, rings, "metal_rust", caps=False)
        _lathe(mb, [(R + 0.001, zc + 0.17), (R + 0.045, zc + 0.155), (R + 0.045, zc + 0.162), (R + 0.001, zc + 0.185),
                    (R + 0.001, zc + 0.17)], 32, "metal_rust", T(x, y, 0), caps=False)                # collar de tormenta
        for k in range(10):
            a = 2 * PI * k / 10
            nail(mb, M @ Vector((0.25 * math.cos(a), 0.28 * math.sin(a), 0.0015)), nrm, r=0.0042, h=0.002, seg=6)
    # sombrerete chino con 3 patas
    zt = z_top
    _lathe(mb, [(0.0, zt + 0.16), (0.17, zt + 0.085), (0.175, zt + 0.078), (0.168, zt + 0.076), (0.0, zt + 0.15)], 32, "metal_rust", T(x, y, 0))
    for k in range(3):
        a = 2 * PI * k / 3 + 0.3
        p0 = Vector((x + (R + 0.002) * math.cos(a), y + (R + 0.002) * math.sin(a), zt - 0.06))
        p1 = Vector((x + 0.12 * math.cos(a), y + 0.12 * math.sin(a), zt + 0.1))
        lbox_m(mb, (0.0, -0.009, -0.0008), ((p1 - p0).length, 0.009, 0.0008), "metal_rust",
               T(*p0) @ (Vector((1, 0, 0)).rotation_difference((p1 - p0).normalized())).to_matrix().to_4x4(), r=r, axis=0, rc=0.0006,
               grain=0.0)


def _flash_info(cv, w, D, P_, O_, yc, z_crown):
    """Datos de la cubierta de tablones junto a la chimenea para su tapajuntas: marco de la vertiente, plano de cabios y BVH
    de cada hilada (por rangos de caras de board_roof_stepped, antes de recortar la cubierta)."""
    from kit import roofing as rf
    chx, chy = CHIMNEY[0], CHIMNEY[1]
    s_ch = "back" if chy > yc else "front"
    Of, Uf, Vf, Nf = rf._Roof("gable", w, D, P_, O_).frame(s_ch)
    off = Vector((0.0, yc, z_crown))
    Ow = Of + off

    def z_raf(x, y):
        return Ow.z - ((x - Ow.x) * Nf.x + (y - Ow.y) * Nf.y) / Nf.z
    cv.bm.faces.ensure_lookup_table()
    ent = [c for c in cv.courses if c[0] == s_ch]
    rng_k, vb = {}, {}
    for e0, e1 in zip(ent, ent[1:]):
        if e0[1] is not None:
            rng_k[e0[1]] = (e0[3], e1[3])
            vb[e0[1]] = e0[2]

    def bvh_of(ranges):
        vs, ps = [], []
        for (f0, f1) in ranges:
            for fi in range(f0, f1):
                f = cv.bm.faces[fi]
                c = f.calc_center_median()
                if abs(c.x - chx) > 0.9 or abs(c.y + yc - chy) > 0.9:
                    continue
                ps.append(list(range(len(vs), len(vs) + len(f.verts))))
                vs += [v.co + off for v in f.verts]
        return BVHTree.FromPolygons(vs, ps) if ps else None
    course = {k: bvh_of([rg]) for k, rg in rng_k.items()}
    course = {k: t for k, t in course.items() if t is not None}
    return dict(s=s_ch, O=Ow, U=Uf, V=Vf, N=Nf, z_raf=z_raf, course=course, vb={k: vb[k] for k in course},
                cover=bvh_of(list(rng_k.values())))


def brick_chimney(mb, cx, cy, wx, wy, z_bot, z_top, r, thimble=None):
    """Chimenea de ladrillo a soga (24 x 12 x 6 con junta de 1 cm rehundida) con trabazón en las esquinas: en cada hilada dos
    caras corren de esquina a esquina y las otras dos entre ellas (se alternan), ladrillos de aristas gastadas y cara irregular
    (kit.cladding._brick 'round'), núcleo de mortero detrás de las juntas con el tiro forrado de tubo de barro; corona de
    concreto con gotero y lavadero, tubo de barro que asoma 10 cm, dos ladrillos sueltos en la corona, faltantes en las últimas
    hiladas; dedal de barro para el tubo de la estufa (thimble = (cara, z)) en ladrillos cortados y retacado de mortero.
    El tapajuntas contra el techo lo pone chimney_flashing. Devuelve el número de hiladas."""
    from kit.cladding import BRICK_D, BRICK_H, COURSE, JOINT, REC, _bond_pieces, _brick
    crown = 0.09
    zc = z_top - crown
    nc = int((zc - z_bot) / COURSE)
    zc = z_bot + nc * COURSE
    faces = {"-y": (wx, T(cx - wx / 2, cy - wy / 2, z_bot)), "+x": (wy, T(cx + wx / 2, cy - wy / 2, z_bot) @ RZ(90)),
             "+y": (wx, T(cx + wx / 2, cy + wy / 2, z_bot) @ RZ(180)), "-x": (wy, T(cx - wx / 2, cy + wy / 2, z_bot) @ RZ(-90))}
    subs = {k: MB() for k in faces}
    th_u = None
    th_rects = []
    # dedal de barro de 6 in nominal (Capitol City Lumber: clay thimble 6" x 9"; Ø int. 0,162, ext. 0,19), cortado a ras de la
    # cara interior del tubo de barro del tiro
    TH_RO, TH_RI = 0.095, 0.081
    TH_CUT = TH_RO + 0.012
    if thimble:
        th_face, th_z = thimble
        th_u = (faces[th_face][0] / 2, th_z - z_bot)
    for c in range(nc):
        v0 = c * COURSE + JOINT / 2
        v1 = v0 + BRICK_H
        full = ("-y", "+y") if c % 2 == 0 else ("+x", "-x")
        off = r.uniform(0, 0.25)
        for k, (L, _) in faces.items():
            if k in full:
                p, q = 0.0, L
            else:
                p, q = BRICK_D + JOINT, L - BRICK_D - JOINT
            pieces = _bond_pieces(p, q, off + (0.125 if c % 2 else 0.0))
            if th_u and k == th_face:
                # ladrillos cortados a escuadra alrededor del dedal, 12 mm de holgura que se retaca de mortero
                dvc = max(0.0, abs((v0 + v1) / 2 - th_u[1]) - BRICK_H / 2)
                if dvc < TH_CUT:
                    hwc = math.sqrt(TH_CUT ** 2 - dvc ** 2)
                    cut = []
                    for (a, b) in pieces:
                        if b <= th_u[0] - hwc or a >= th_u[0] + hwc:
                            cut.append((a, b))
                            continue
                        if th_u[0] - hwc - a > 0.03:
                            cut.append((a, th_u[0] - hwc))
                        if b - (th_u[0] + hwc) > 0.03:
                            cut.append((th_u[0] + hwc, b))
                    pieces = cut
            for (a, b) in pieces:
                if th_u and k == th_face and abs((a + b) / 2 - th_u[0]) < 0.45:
                    th_rects.append((a, b, v0, v1))
                top_courses = c >= nc - 3
                if top_courses and r.random() < 0.06 and k not in full and c < nc - 1:
                    continue                                                      # ladrillo faltante arriba
                ero = top_courses or r.random() < 0.15
                yf = r.uniform(-0.0015, 0.001) + (r.uniform(0.002, 0.005) if ero else 0.0)
                tilt = (r.uniform(-0.006, 0.006), r.uniform(-0.01, 0.01))
                chip = 1 + int(r.uniform() < 0.25) if r.uniform() < 0.08 else 0
                _brick(subs[k], a + r.uniform(-0.0015, 0.0015) * (a > 0.001), b + r.uniform(-0.0015, 0.0015) * (b < L - 0.001),
                       v0 + r.uniform(-0.001, 0.001), v1 + r.uniform(-0.001, 0.001), yf, BRICK_D - 0.004, r,
                       bev=r.uniform(0.006, 0.011) if ero else 0.004, chip=chip, tilt=tilt, mode="round")
    for k, (L, M) in faces.items():
        mb.join(subs[k], M)
        subs[k].bm.free()
    # núcleo de mortero detrás de las juntas, con el tiro: tubo de barro de 8 x 8 in (20 x 20, pared de 18 mm, el mismo que asoma
    # en la corona) desde 20 cm bajo el dedal (bolsa de hollín) hasta la corona
    FL, FLI = 0.10, 0.082
    zf = z_bot + (th_u[1] - 0.20 if thimble else (zc - z_bot) * 0.5)
    ex, ey = wx / 2 - REC, wy / 2 - REC
    g = FL + 0.001
    for (a0, a1, b0, b1) in ((-ex, -g, -ey, ey), (g, ex, -ey, ey), (-g, g, -ey, -g), (-g, g, g, ey)):
        mb.box((cx + a0, cy + b0, z_bot), (cx + a1, cy + b1, zc + 0.002), "mortar")
    mb.box((cx - g, cy - g, z_bot), (cx + g, cy + g, zf), "mortar")                # fondo macizo bajo el tiro
    zl = zc + crown - 0.0602
    for k, (L, M) in faces.items():
        perp = (wy if k in ("-y", "+y") else wx) / 2
        hu = FL if k in ("-y", "+y") else FLI
        d0, d1 = perp - FL, perp - FLI
        if thimble and k == th_face:
            zt = th_u[1]
            mb.box((L / 2 - hu, d0, zf - z_bot), (L / 2 + hu, d1, zt - FL), "tile_clay", m=M)
            mb.box((L / 2 - hu, d0, zt + FL), (L / 2 + hu, d1, zl - z_bot), "tile_clay", m=M)
            sq = [(L / 2 + FL * _sqr(t)[0], zt + FL * _sqr(t)[1]) for t in range(48)]
            ci = [(L / 2 + (TH_RO + 0.001) * math.cos(2 * PI * t / 48), zt + (TH_RO + 0.001) * math.sin(2 * PI * t / 48)) for t in range(48)]
            _annulus(mb, M, ci, sq, [d0] * 3, d1, "tile_clay")
        else:
            mb.box((L / 2 - hu, d0, zf - z_bot), (L / 2 + hu, d1, zl - z_bot), "tile_clay", m=M)
    # corona de concreto (gotero de 5 cm, lavadero hacia afuera) y tubo de barro
    _loft_rr(mb, cx, cy, [(wx + 0.1, wy + 0.1, zc + 0.002), (wx + 0.1, wy + 0.1, zc + 0.05), (wx + 0.08, wy + 0.08, zc + 0.058),
                          (0.30, 0.30, zc + crown - 0.004), (0.29, 0.29, zc + crown)], "concrete", rad=0.012, n=4)
    for (a, b, c_, d_) in ((-0.1, 0.1, -0.1, -0.082), (-0.1, 0.1, 0.082, 0.1), (-0.1, -0.082, -0.0815, 0.0815), (0.082, 0.1, -0.0815, 0.0815)):
        mb.box((cx + a, cy + c_, zc + crown - 0.06), (cx + b, cy + d_, zc + crown + 0.10), "tile_clay", bevel=0.003, seg=3)
    for k in range(2):                                                          # ladrillos sueltos en la corona
        m = T(cx + r.uniform(-0.2, 0.2), cy - wy / 2 + 0.02 + 0.1 * k, zc + crown - 0.01) @ RZ(r.uniform(-30, 30)) @ RY(r.uniform(-6, 6))
        mb.box((-0.12, -0.06, 0.0), (0.12, 0.06, 0.06), "brick", bevel=0.006, seg=4, m=m)
    if thimble:
        L, M = faces[th_face]
        perp = (wy if th_face in ("-y", "+y") else wx) / 2
        # dedal: atraviesa ladrillo y núcleo hasta la cara interior del tubo del tiro y asoma 2 cm (cantos redondeados)
        Mt = M @ T(th_u[0], 0.0, th_u[1]) @ RX(90)
        dl = perp - FLI
        _lathe(mb, [(TH_RI, -dl), (TH_RO, -dl), (TH_RO, 0.016), (TH_RO - 0.004, 0.02), (TH_RI + 0.004, 0.02), (TH_RI, 0.016),
                    (TH_RI, -dl)], 48, "tile_clay", Mt, caps=False)
        # relleno de mortero entre el dedal y los ladrillos cortados: rayos desde el eje hasta el primer ladrillo (contorno
        # escalonado real), cara rehundida 2–6 mm y alisada contra el dedal, metido 14 mm (se une al núcleo)
        rm = rng(int(th_u[1] * 1000) + 71)
        inner, outer = [], []
        for t in range(64):
            a = 2 * PI * t / 64
            ca, sa = math.cos(a), math.sin(a)
            rr = TH_RO + 0.004
            while rr < 0.26:
                pu, pv = th_u[0] + rr * ca, th_u[1] + rr * sa
                if any(a0 - 0.0005 < pu < b0 + 0.0005 and v0 - 0.0005 < pv < v1 + 0.0005 for (a0, b0, v0, v1) in th_rects):
                    break
                rr += 0.001
            rr = max(rr - 0.0008, TH_RO + 0.004)
            inner.append((th_u[0] + (TH_RO + 0.0004) * ca, th_u[1] + (TH_RO + 0.0004) * sa))
            outer.append((th_u[0] + rr * ca, th_u[1] + rr * sa))
        depth = [0.0015 + rm.uniform(0, 0.0008), 0.0035 + rm.uniform(0, 0.0012), 0.0045 + rm.uniform(0, 0.0015)]
        _annulus(mb, M, inner, outer, depth, 0.014, "mortar", noise=rm)
    return nc


def _sqr(t, n=48):
    """Punto t de n sobre el contorno de un cuadrado de semilado 1 (mismo ángulo que el punto t de un círculo de n)."""
    a = 2 * PI * t / n
    ca, sa = math.cos(a), math.sin(a)
    k = 1.0 / max(abs(ca), abs(sa))
    return ca * k, sa * k


def _annulus(mb, M, inner, outer, d_front, d_back, mat, noise=None):
    """Corona plana con espesor en el marco de una cara (x = u, y = profundidad hacia dentro, z = v): anillo interior y
    exterior (listas de (u, v) del mismo largo), cara vista a profundidad d_front = (interior, medio, exterior) y trasera
    a d_back."""
    n = len(inner)
    R3 = M.to_3x3()
    out_ = R3 @ Vector((0, -1, 0))
    rings = []
    for f, dd in ((0.0, d_front[0]), (0.5, d_front[1]), (1.0, d_front[2])):
        ring = []
        for (pi_, po) in zip(inner, outer):
            u = pi_[0] + (po[0] - pi_[0]) * f
            v = pi_[1] + (po[1] - pi_[1]) * f
            j = noise.uniform(-0.0006, 0.0006) if (noise is not None and 0 < f) else 0.0
            ring.append(mb.bm.verts.new(M @ Vector((u, dd + j, v))))
        rings.append(ring)
    bi = [mb.bm.verts.new(M @ Vector((u, d_back, v))) for (u, v) in inner]
    bo = [mb.bm.verts.new(M @ Vector((u, d_back, v))) for (u, v) in outer]
    for t in range(n):
        t1 = (t + 1) % n
        for a, b in ((0, 1), (1, 2)):
            _oface(mb, [rings[a][t], rings[a][t1], rings[b][t1], rings[b][t]], mat, out_)
        _oface(mb, [bi[t], bi[t1], bo[t1], bo[t]], mat, -out_)
        ci = M @ Vector((inner[t][0], 0, inner[t][1]))
        co = M @ Vector((outer[t][0], 0, outer[t][1]))
        cen = (ci + co) / 2
        _oface(mb, [rings[0][t], rings[0][t1], bi[t1], bi[t]], mat, ci - cen)
        _oface(mb, [rings[2][t], rings[2][t1], bo[t1], bo[t]], mat, co - cen)


def _oface(mb, vs, mat, want):
    """Cara con la normal hacia `want` (las láminas se exportan con culling: la normal tiene que mirar afuera)."""
    f = mb.face(vs, mat)
    f.normal_update()
    if f.normal.dot(want) < 0:
        f.normal_flip()
    return f


def _sheet(mb, P, Off, mat, mask=None):
    """Lámina con espesor: rejilla de puntos P[i][j] de la cara A y vector de espesor Off[i][j] (de A a la cara B).
    mask[i][j] (opcional) dice qué celdas (i, j)-(i+1, j+1) existen; las paredes de canto se ponen en los bordes."""
    ni, nj = len(P), len(P[0])
    on = (lambda i, j: 0 <= i < ni - 1 and 0 <= j < nj - 1 and (mask is None or mask[i][j]))
    need = set()
    for i in range(ni - 1):
        for j in range(nj - 1):
            if on(i, j):
                need.update(((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))
    A, B = {}, {}
    for (i, j) in need:
        A[i, j] = mb.bm.verts.new(P[i][j])
        B[i, j] = mb.bm.verts.new(P[i][j] + Off[i][j])
    for i in range(ni - 1):
        for j in range(nj - 1):
            if not on(i, j):
                continue
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            w = Off[i][j] + Off[i + 1][j + 1] + Off[i + 1][j] + Off[i][j + 1]
            _oface(mb, [A[k] for k in q], mat, -w)
            _oface(mb, [B[k] for k in q], mat, w)
            cen = sum((P[a][b] for a, b in q), Vector()) / 4
            for e, nb in zip(range(4), ((i, j - 1), (i + 1, j), (i, j + 1), (i - 1, j))):
                if on(*nb):
                    continue
                a, b = q[e], q[(e + 1) % 4]
                _oface(mb, [A[a], A[b], B[b], B[a]], mat, (P[a[0]][a[1]] + P[b[0]][b[1]]) / 2 - cen)


def _drape(xs, ys, ray_z, z_raf, k=0.55, ray_extra=None, slack=(0.0, 0.0)):
    """Altura (sobre el plano de cabios) de una lámina tendida sobre lo que haya debajo: rayos verticales en la rejilla
    xs × ys (ray_z(x, y) -> z o None); en los huecos la lámina sigue a la altura del tablón más cercano (la salva sin
    combarse) y desde cada canto no baja más de k por metro (dobla sobre la testa de la hilada); ray_extra: láminas ya puestas
    sobre las que monta (sólo donde quedan más altas que el tablero). slack = paso de la rejilla: la lámina queda plana un
    paso alrededor de cada canto, así el tramo recto entre dos vértices no corta la arista de la testa.
    Devuelve h(x, y) (escalares o arreglos)."""
    import numpy as np
    pts = np.array([(x, y) for x in xs for y in ys])
    res = np.full(len(pts), np.nan)
    for n, (x, y) in enumerate(pts):
        z = ray_z(float(x), float(y))
        if z is not None:
            res[n] = z - z_raf(float(x), float(y))
    hit = ~np.isnan(res)
    if not hit.any():
        return None
    if (~hit).any():
        miss = np.where(~hit)[0]
        ph = pts[hit]
        rh = res[hit]
        for i0 in range(0, len(miss), 256):
            mm = miss[i0:i0 + 256]
            d = ((pts[mm][:, None, :] - ph[None, :, :]) ** 2).sum(-1)
            res[mm] = rh[d.argmin(1)]
    if ray_extra is not None:
        for n, (x, y) in enumerate(pts):
            z = ray_extra(float(x), float(y))
            if z is not None:
                res[n] = max(res[n], z - z_raf(float(x), float(y)))
    sx, sy = slack

    def h(x, y):
        scalar = np.isscalar(x)
        q = np.stack([np.atleast_1d(np.asarray(x, float)).ravel(), np.atleast_1d(np.asarray(y, float)).ravel()], -1)
        out = np.empty(len(q))
        for i0 in range(0, len(q), 256):
            qq = q[i0:i0 + 256]
            dx = np.maximum(np.abs(qq[:, None, 0] - pts[None, :, 0]) - sx, 0.0)
            dy = np.maximum(np.abs(qq[:, None, 1] - pts[None, :, 1]) - sy, 0.0)
            out[i0:i0 + 256] = (res[None, :] - k * np.sqrt(dx * dx + dy * dy)).max(1)
        return float(out[0]) if scalar else out
    return h


def chimney_flashing(mb, cx, cy, wx, wy, z_bot, nc, info, r):
    """Tapajuntas de la chimenea con su construcción real sobre la cubierta de tablones escalonados (lámina galvanizada de
    0,6 mm, cal. 24–26):
    - delantal abajo: tendido sobre las hiladas (rayos + envolvente que dobla sobre las testas), 20 cm cuesta abajo, orejas de
      10 cm que doblan la esquina y suben 8 cm por los costados, vuelta de 13 cm contra el ladrillo;
    - tapajuntas escalonado en los costados: una pieza en L por hilada (ala de 16 cm sobre la hilada k y bajo la k+1, 20 cm de
      largo, vuelta de 11 cm), cada pieza encima de la de abajo (traslape ≥ 4 cm) -> escalera de lámina junto al ladrillo;
    - bandeja trasera arriba: sobre las hiladas cortadas y metida ≥ 6 cm bajo la primera hilada entera (chimenea de 60 cm:
      no pide cumbrerita, IRC R1003.20 la exige desde 30 in);
    - contratapajuntas: delante y detrás de una pieza; en los costados escalonado, una pieza por hilada de ladrillo que
      solapa 6 cm a la de abajo; el borde superior dobla 90° y entra 25 mm en la junta (rehundida y vuelta a llenar de
      mortero sobre la lámina), el inferior queda paralelo al techo a ~2 cm de las alas.
    Medidas: Copper Development Association, "Chimney flashing" (vuelta del delantal ≥ 4 in, escalonado con traslape de 2 in,
    contratapajuntas que cubre ≥ 4 in de la base y entra en la junta, ningún escalón de más de 3 hiladas); IRC R1003.18
    (holgura de 2 in del ladrillo a la madera, por eso las tablas acaban a 6,5 cm).
    info: s, O, U, V, N (marco de la vertiente, mundo), z_raf(x, y), cover (BVH de los tablones junto a la chimenea),
    course[k] (BVH de cada hilada), vb[k] (arranque de cada hilada)."""
    import numpy as np
    from kit.cladding import COURSE, REC
    th = 0.0006
    MAT = "metal_rust"

    z_raf = info["z_raf"]
    O, V, N = info["O"], info["V"], info["N"]
    chim = BVHTree.FromBMesh(mb.bm)
    X0, X1 = cx - wx / 2, cx + wx / 2
    dsg = 1.0 if info["s"] == "back" else -1.0                         # cuesta abajo hacia +y (vertiente trasera)
    y_dn, y_up = cy + dsg * wy / 2, cy - dsg * wy / 2
    Zup = Vector((0, 0, 1))
    tan_p = abs(V.z / V.y)
    # plano de referencia paralelo a la cara de los tablones (las hiladas van en cuña: su cara sube 0,156 por metro de planta
    # menos que los cabios); las alturas se miden sobre él para que la cara de cada hilada quede plana en la envolvente
    TAPER = 0.156

    def z_ref(x, y):
        return z_raf(x, y) + TAPER * dsg * (y - cy)

    def y_of_s(s):                                                       # s: distancia en planta cuesta arriba desde y_dn
        return y_dn - dsg * s

    def v_to_y(v, n=0.03):
        return O.y + V.y * v + N.y * n

    def ray_on(tree):
        def f(x, y):
            z0 = z_raf(x, y)
            hit = tree.ray_cast(Vector((x, y, z0 + 0.3)), Vector((0, 0, -1)), 0.6)
            return None if hit[0] is None else hit[0].z
        return f

    def ray_any(trees):
        fs = [ray_on(t) for t in trees]

        def f(x, y):
            zs = [z for z in (g(x, y) for g in fs) if z is not None]
            return max(zs) if zs else None
        return f

    def nrm_hf(hf, x, y, e=0.004):
        zx = (z_raf(x + e, y) + hf(x + e, y) - z_raf(x - e, y) - hf(x - e, y)) / (2 * e)
        zy = (z_raf(x, y + e) + hf(x, y + e) - z_raf(x, y - e) - hf(x, y - e)) / (2 * e)
        return Vector((-zx, -zy, 1.0)).normalized()

    # --- cuánto sobresale el ladrillo de su cara nominal en la franja del techo (rayos horizontales) ---
    def protrusion(face):
        best = 0.0
        for a in np.linspace(0.02, 0.98, 13):
            if face in ("+x", "-x"):
                x, y = (X1 if face == "+x" else X0), cy - wy / 2 + wy * a
                d = Vector((1 if face == "+x" else -1, 0, 0))
            else:
                x, y = X0 + wx * a, (cy + wy / 2 if face == "+y" else cy - wy / 2)
                d = Vector((0, 1 if face == "+y" else -1, 0))
            zr = z_raf(x, y)
            for dz in np.linspace(-0.02, 0.34, 19):
                o = Vector((x, y, zr + dz)) + d * 0.03
                hit = chim.ray_cast(o, -d, 0.06)
                if hit[0] is not None:
                    best = max(best, 0.03 - hit[3])
        return best
    face_dn, face_up = ("+y", "-y") if dsg > 0 else ("-y", "+y")
    c_dn = protrusion(face_dn) + 0.0008
    c_up = protrusion(face_up) + 0.0008
    c_sd = {sg: protrusion("+x" if sg > 0 else "-x") + 0.0008 for sg in (-1, 1)}
    vbs = info["vb"]
    ks = sorted(vbs)
    flash = []                                                           # BVH de cada lámina ya puesta (apoyos de las de encima)
    LT = {-1: [], 1: []}                                                 # (s0, s1, z_alto) de las vueltas en cada costado
    n_step = {}

    # --- escalonado: una L por hilada en cada costado ---
    for sg in (-1, 1):
        xf = X1 if sg > 0 else X0
        nrm = Vector((sg, 0, 0))
        idx = 0
        for k in ks:
            if k + 1 not in vbs:
                continue
            ya, yb = v_to_y(vbs[k + 1] + 0.01), v_to_y(vbs[k + 1] + 0.21)
            sa, sb = sorted((dsg * (y_dn - ya), dsg * (y_dn - yb)))
            sa, sb = max(sa, 0.04), min(sb, wy)
            if sb - sa < 0.03:
                continue
            ci = c_sd[sg] + 0.0007 * idx
            # plano de la cara de la hilada k (rayos sólo sobre ella), apoyado en su punto más alto; nunca bajo los cabios
            smp = []
            for s in np.linspace(sa, sb, 6):
                for dx in np.linspace(0.075, 0.155, 5):
                    x, y = xf + sg * dx, y_of_s(s)
                    z = ray_on(info["course"][k])(x, y)
                    if z is not None:
                        smp.append((x, y, z - z_raf(x, y)))
            if len(smp) < 8:
                continue
            S = np.array(smp)
            cf = np.linalg.lstsq(np.c_[np.ones(len(S)), S[:, 0], S[:, 1]], S[:, 2], rcond=None)[0]
            lift = float((S[:, 2] - (cf[0] + cf[1] * S[:, 0] + cf[2] * S[:, 1])).max()) + 0.0003

            def fl(x, y, cf=cf, lift=lift):
                return max(cf[0] + cf[1] * x + cf[2] * y + lift, 0.0004)
            nu = (Vector((0, 0, 1)) + Vector((-(cf[1] + (z_raf(1, 0) - z_raf(0, 0))), -(cf[2] + (z_raf(0, 1) - z_raf(0, 0))), 0))).normalized()
            ths = 0.0005                                             # escalonado: cal. 26 (0,5 mm), cabe en la holgura de 3 mm
            dn_t, up_t = info["course"][k], info["course"].get(k + 1)
            rows_x = [0.16, 0.14, 0.12, 0.10, 0.08, 0.067, 0.063, 0.05, 0.03, 0.012, ci + 0.003]
            GS = 0.006
            s_v = list(np.linspace(sa, sb, max(3, int(math.ceil((sb - sa) / GS)) + 1)))
            s_r = list(np.linspace(sa - GS, sb + GS, max(5, int(math.ceil((sb - sa + 2 * GS) / (GS / 2))) + 1)))
            # piso (hilada k) y techo (cara de abajo de la k+1) muestreados al doble de densidad; cada vértice toma el piso más
            # alto y el techo más bajo a un paso (filas vecinas): el tramo recto entre vértices no corta cantos ni testas
            FLO = np.full((len(rows_x), len(s_r)), -1e9)
            CEI = np.full((len(rows_x), len(s_r)), 1e9)
            for i, dx in enumerate(rows_x):
                x = xf + sg * dx
                for j, s_ in enumerate(s_r):
                    y = y_of_s(float(s_))
                    zf_ = z_raf(x, y) + 0.0004
                    hd = dn_t.ray_cast(Vector((x, y, z_raf(x, y) + 0.08)), -Zup, 0.16)
                    if hd[0] is not None:
                        zf_ = max(zf_, hd[0].z)
                    FLO[i, j] = zf_ - z_ref(x, y)
                    if up_t is not None:
                        hu = up_t.ray_cast(Vector((x, y, zf_ + 0.0001)), Zup, 0.1)
                        if hu[0] is not None:
                            CEI[i, j] = hu[0].z - z_ref(x, y)
            s_r_ = np.array(s_r)

            def zA(i, s_, fl=fl, FLO=FLO, CEI=CEI):
                x, y = xf + sg * rows_x[i], y_of_s(float(s_))
                win = np.abs(s_r_ - s_) <= GS + 1e-9
                ii = slice(max(i - 1, 0), min(i + 2, len(rows_x)))
                flo = FLO[ii][:, win].max()
                cei = CEI[ii][:, win].min()
                zr = z_ref(x, y) - z_raf(x, y)
                z = max(fl(x, y), flo + zr + 0.0002)
                z = max(min(z, cei + zr - ths - 0.0003), flo + zr + 0.0001)
                return z_raf(x, y) + z
            P, Off = [], []
            zc_of = {}
            for s in s_v:
                y = y_of_s(float(s))
                col, oc = [], []
                for i, dx in enumerate(rows_x):
                    x = xf + sg * dx
                    col.append(Vector((x, y, zA(i, s))))
                    oc.append(nu * ths)
                x = xf + sg * ci
                zc = col[-1].z
                zc_of[round(float(s), 6)] = zc
                col += [Vector((x, y, zc)), Vector((x, y, zc + 0.10))]
                oc += [(nu + nrm) * ths, nrm * ths]
                P.append(col)
                Off.append(oc)
            sv_ = np.array(s_v)
            zc_arr = np.array([zc_of[round(float(q), 6)] for q in s_v])
            sub = MB()
            _sheet(sub, P, Off, MAT)
            flash.append(BVHTree.FromBMesh(sub.bm))
            mb.join(sub)
            sub.bm.free()
            LT[sg].append((sa, sb, lambda s, sv_=sv_, zc_arr=zc_arr: float(np.interp(s, sv_, zc_arr)) + 0.10))
            idx += 1
        n_step[sg] = idx
    c_w = max(c_sd[sg] + 0.0007 * n_step[sg] for sg in (-1, 1))         # vueltas del delantal y la bandeja: por fuera
    nxl = lambda a, b, d: list(np.linspace(a, b, max(2, int(math.ceil(abs(b - a) / d)) + 1)))  # noqa: E731

    def pan(y_face, out, c_face, depth, boards, extra, h_up=0.11, ceil=None):
        """Delantal (out = dsg, cuesta abajo) o bandeja (out = -dsg): ala tendida + vuelta contra el ladrillo con orejas."""
        xa, xb = X0 - c_w, X1 + c_w
        GS = 0.006
        xs = nxl(xa - 0.10, xa, GS) + nxl(xa, xb, 0.02)[1:] + nxl(xb, xb + 0.10, GS)[1:]
        y_in = y_face + out * c_face
        ear = y_face - out * 0.08
        ys = sorted(nxl(ear, y_in, GS) + nxl(y_in, y_face + out * depth, GS)[1:])
        # rayos al doble de densidad que los vértices; cada vértice toma lo más alto a un paso de distancia
        xr = nxl(xa - 0.10, xa, GS / 2) + nxl(xa, xb, 0.01)[1:] + nxl(xb, xb + 0.10, GS / 2)[1:]
        yr = sorted(nxl(ear, y_in, GS / 2) + nxl(y_in, y_face + out * depth, GS / 2)[1:])
        h = _drape(xr, yr, ray_any(boards), z_ref, ray_extra=ray_any(extra) if extra else None, slack=(GS, GS))
        mask = [[not (xa - 1e-6 < (xs[i] + xs[i + 1]) / 2 < xb + 1e-6 and out * ((ys[j] + ys[j + 1]) / 2 - y_in) < 0)
                 for j in range(len(ys) - 1)] for i in range(len(xs) - 1)]
        Xg, Yg = np.meshgrid(np.array(xs), np.array(ys), indexing="ij")
        Zr = z_ref(0.0, 0.0) + (z_ref(1.0, 0.0) - z_ref(0.0, 0.0)) * Xg + (z_ref(0.0, 1.0) - z_ref(0.0, 0.0)) * Yg
        Zg = Zr + h(Xg.ravel(), Yg.ravel()).reshape(Xg.shape) + 0.0005
        if ceil:
            # la bandeja pasa bajo la hilada de arriba: techo = cara de abajo de esa hilada (rayo desde el tablero)
            rb, ru = ray_any(boards), [t for t in ceil if t is not None]
            FL_ = np.full(Zg.shape, -1e9)
            CE_ = np.full(Zg.shape, 1e9)
            for i, x in enumerate(xs):
                for j, y in enumerate(ys):
                    zf_ = rb(x, y)
                    if zf_ is None:
                        continue
                    FL_[i, j] = zf_
                    for t in ru:
                        hu = t.ray_cast(Vector((x, y, zf_ + 0.0001)), Zup, 0.1)
                        if hu[0] is not None:
                            CE_[i, j] = min(CE_[i, j], hu[0].z)
            pad = lambda A, f, v: np.pad(A, 1, constant_values=v)  # noqa: E731
            Cp, Fp = pad(CE_, min, 1e9), pad(FL_, max, -1e9)
            CEw = np.min([Cp[1 + a:Cp.shape[0] - 1 + a, 1 + b:Cp.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
            FLw = np.max([Fp[1 + a:Fp.shape[0] - 1 + a, 1 + b:Fp.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], axis=0)
            Zg = np.where(CEw < 1e8, np.maximum(np.minimum(Zg, CEw - th - 0.0002), FLw + 0.0001), Zg)
        gx = np.gradient(Zg, np.array(xs), axis=0)
        gy = np.gradient(Zg, np.array(ys), axis=1)
        P = [[Vector((xs[i], ys[j], float(Zg[i, j]))) for j in range(len(ys))] for i in range(len(xs))]
        Off = [[Vector((-gx[i, j], -gy[i, j], 1.0)).normalized() * th for j in range(len(ys))] for i in range(len(xs))]
        sub = MB()
        _sheet(sub, P, Off, MAT, mask=mask)
        # vuelta contra el ladrillo siguiendo la planta: oreja -> esquina -> cara -> esquina -> oreja (encima del ala)
        path = [(xa, ear, Vector((-1, 0, 0)))] + [(xa, y, Vector((-1, 0, 0))) for y in nxl(ear, y_in, 0.02)[1:-1]]
        path += [(xa, y_in, Vector((-1, out, 0)))] + [(x, y_in, Vector((0, out, 0))) for x in nxl(xa, xb, 0.02)[1:-1]]
        path += [(xb, y_in, Vector((1, out, 0)))] + [(xb, y, Vector((1, 0, 0))) for y in reversed(nxl(ear, y_in, 0.02)[1:-1])]
        path += [(xb, ear, Vector((1, 0, 0)))]
        hp = h(np.array([p_[0] for p_ in path]), np.array([p_[1] for p_ in path]))
        P2, O2 = [], []
        tops = []
        for (x, y, n_), hh in zip(path, hp):
            z = z_ref(x, y) + float(hh) + 0.0005 + th + 0.0002
            P2.append([Vector((x, y, z)), Vector((x, y, z + h_up))])
            O2.append([n_ * th, n_ * th])
            tops.append((x, y, z + h_up))
        _sheet(sub, P2, O2, MAT)
        flash.append(BVHTree.FromBMesh(sub.bm))
        mb.join(sub)
        sub.bm.free()
        return h, tops

    cover = info["cover"]
    # --- bandeja trasera: sobre las hiladas hasta la k2 (la más alta que el hueco corta) y bajo la k2+1 ---
    hv1 = (y_up - dsg * 0.065 - O.y) / V.y                              # borde alto del hueco del tablero
    k_hi = [k for k in ks if vbs[k] - 0.015 < hv1]
    k2 = max(k_hi) if k_hi else ks[-1]
    depth_up = abs(v_to_y(vbs[k2 + 1] + 0.06) - y_up) if k2 + 1 in vbs else 0.25
    below = [info["course"][k] for k in ks if k <= k2]
    h_up_, tops_up = pan(y_up, -dsg, c_up, depth_up, below, list(flash),
                         ceil=[info["course"].get(k2 + 1), info["course"].get(k2 + 2)])
    # --- delantal: sobre las hiladas de abajo (va antes que los escalonados: sus orejas quedan bajo la primera pieza) ---
    h_dn_, tops_dn = pan(y_dn, dsg, c_dn, 0.20, [cover], None)
    for sg in (-1, 1):
        LT[sg].append((0.0, 0.08, lambda s, sg=sg: max(t[2] for t in tops_dn if abs(t[0] - (X1 + c_w if sg > 0 else X0 - c_w)) < 1e-6)))
        LT[sg].append((wy - 0.08, wy, lambda s, sg=sg: max(t[2] for t in tops_up if abs(t[0] - (X1 + c_w if sg > 0 else X0 - c_w)) < 1e-6)))
    allf = [cover] + flash
    top_any = ray_any(allf)

    def joint_at(z_min, c_min=0):
        c = max(int(math.ceil((z_min - z_bot) / COURSE)), c_min)
        return min(c, nc - 1)

    def cap_piece(pts_s, xy_of, nrm, d_out, z_bot_fn, cj, tongue_ok):
        """Contratapajuntas: lámina vertical a d_out de la cara nominal, de z_bot_fn hasta la junta cj, dobla y entra 25 mm."""
        zj = z_bot + cj * COURSE
        P, Off = [], []
        for s in pts_s:
            x, y = xy_of(s, d_out)
            xi, yi = xy_of(s, -0.025 if tongue_ok(s) else d_out - 0.0015)
            zb = z_bot_fn(s)
            # canto inferior con goterón: se abre 4 mm hacia fuera para que el agua no vuelva por dentro
            P.append([Vector((x + nrm.x * 0.004, y + nrm.y * 0.004, zb - 0.005)), Vector((x, y, zb)), Vector((x, y, (zb + zj) / 2)),
                      Vector((x, y, zj - th / 2)), Vector((xi, yi, zj - th / 2))])
            Off.append([nrm * th, nrm * th, nrm * th, (nrm + Zup) * th, Zup * th])
        sub = MB()
        _sheet(sub, P, Off, MAT)
        mb.join(sub)
        sub.bm.free()
        return zj

    def bead(xy_of, s0, s1, zj, nrm):
        """Junta rehundida vuelta a llenar de mortero sobre la lengüeta (de la cara del núcleo a 2 mm de la cara)."""
        a, b = xy_of(s0, 0.0), xy_of(s1, 0.0)
        p0 = Vector((min(a[0], b[0]), min(a[1], b[1]), zj - 0.003))
        p1 = Vector((max(a[0], b[0]), max(a[1], b[1]), zj + 0.003))
        inn = Vector((-nrm.x * REC, -nrm.y * REC, 0))
        out_ = Vector((-nrm.x * 0.002, -nrm.y * 0.002, 0))
        lo = Vector((min(p0.x + inn.x, p0.x + out_.x), min(p0.y + inn.y, p0.y + out_.y), p0.z))
        hi = Vector((max(p1.x + inn.x, p1.x + out_.x), max(p1.y + inn.y, p1.y + out_.y), p1.z))
        mb.box(tuple(lo), tuple(hi), "mortar")

    d_cdn = c_dn + th + 0.0007
    d_cup = c_up + th + 0.0007
    d_cs = c_w + th + 0.0007
    n_cs = {}
    # --- contratapajuntas de los costados, escalonado ---
    for sg in (-1, 1):
        xf = X1 if sg > 0 else X0
        nrm = Vector((sg, 0, 0))
        s0, s_end = -(d_cdn + th + 0.0003), wy + d_cup - 0.0003
        step = COURSE / tan_p
        s, idx, c_prev = s0, 0, -1
        while True:
            e = min(s + step + 0.06, s_end)
            if s_end - e < 0.05:
                e = s_end
            ss = list(np.linspace(s, e, max(3, int(math.ceil((e - s) / 0.02)) + 1)))
            lt = max([fn(q) for (a, b, fn) in LT[sg] for q in ss if a - 0.01 <= q <= b + 0.01] or [z_raf(xf, y_of_s(e)) + 0.14])
            d = d_cs + 0.0007 * idx
            cj = joint_at(lt + 0.012, c_prev + 1)
            bo_off = max((top_any(xf + sg * (d + 0.004), y_of_s(q)) or z_raf(xf, y_of_s(q))) - z_raf(xf, y_of_s(q)) for q in ss) + 0.022

            def xy_of(q, dd, xf=xf, sg=sg):
                return xf + sg * dd, y_of_s(q)
            zj = cap_piece(ss, xy_of, nrm, d, lambda q, xf=xf, d=d, bo_off=bo_off, sg=sg: z_raf(xf + sg * d, y_of_s(q)) + bo_off, cj,
                           lambda q: 0.01 <= q <= wy - 0.01)
            t0, t1 = max(s, 0.01), min(e, wy - 0.01)
            if t1 - t0 > 0.02:
                bead(xy_of, t0, t1, zj, nrm)
            c_prev, idx = cj, idx + 1
            if e >= s_end:
                break
            s += step
        n_cs[sg] = idx
    # --- contratapajuntas de delante y de atrás (una pieza; tapan por dentro las puntas de los escalonados) ---
    for (y_face, out, d_f, tops, hfn, c_face) in ((y_dn, dsg, d_cdn, tops_dn, h_dn_, c_dn), (y_up, -dsg, d_cup, tops_up, h_up_, c_up)):
        nrm = Vector((0, out, 0))
        lt = max(t[2] for t in tops if abs(t[1] - (y_face + out * c_face)) < 1e-6)
        cj = joint_at(lt + 0.012)
        if out * dsg > 0:
            xa, xb = X0 - d_cs + 0.0003, X1 + d_cs - 0.0003                     # delantal: por dentro de los costados
        else:
            xa = X0 - (d_cs + 0.0007 * (n_cs[-1] - 1) + th + 0.0003)          # bandeja: por fuera, tapa las últimas piezas
            xb = X1 + (d_cs + 0.0007 * (n_cs[1] - 1) + th + 0.0003)
        xx = list(np.linspace(xa, xb, max(3, int(math.ceil((xb - xa) / 0.03)) + 1)))
        zb_ = max(z_ref(x, y_face + out * (d_f + 0.004)) + (hfn(x, y_face + out * (d_f + 0.004))) for x in xx) + 0.0005 + th + 0.022

        def xy_of(q, dd, y_face=y_face, out=out):
            return q, y_face + out * dd
        zj = cap_piece(xx, xy_of, nrm, d_f, lambda q, zb_=zb_: zb_, cj, lambda q: X0 + 0.01 <= q <= X1 - 0.01)
        bead(xy_of, X0 + 0.01, X1 - 0.01, zj, nrm)


def _tank_body(mb, W, D_, H, z0, rc=0.022, seed=0):
    """Casco de la cisterna (lámina de 3/16" doblada en esquinas de r 22 mm): malla de anillos cada ~1,5 cm con el combado
    de cada paño entre atiesadores (oil canning, ±1,5–3,5 mm, hacia dentro o hacia fuera), 5 abolladuras de golpe (10–24 mm
    con su pliegue) y una ondulación suave; canto superior boleado. Devuelve wall(cara, u, z) -> (punto, normal) sobre la
    superficie deformada (cara 0 = -y, 1 = +x, 2 = +y, 3 = -x; u = x en 0/2, u = y en 1/3).
    Ref.: tanques rectangulares de lámina bajo carga hidrostática: flecha de paño admisible ~0,5 t en placa plana y 2-3 t en
    diseño de gran flecha (Troitsky), atiesadores cada 0,5-1,0 m (industrialmonitordirect.com, «Rectangular Tank Design Under
    Hydrostatic Pressure»); con lámina de 3/16" (4,8 mm) eso da 2,4-14 mm: el combado de ±1,5-3,5 mm queda dentro y los
    atiesadores a 0,36 m van más juntos por ser lámina delgada."""
    from mathutils import noise as mn
    r = rng(seed)
    zt, zm = z0 + H, z0 + H / 2
    us_long = [-W / 2] + [-W / 2 + 0.18 + 0.36 * k for k in range(5)] + [W / 2]
    us_short = [-D_ / 2] + [-D_ / 2 + 0.25 + 0.45 * k for k in range(3)] + [D_ / 2]
    lines = {0: us_long, 2: us_long, 1: us_short, 3: us_short}
    vz = [z0, zm, zt]
    amp = {(f, i, j): r.uniform(0.0015, 0.0035) * (1 if r.uniform() < 0.6 else -1)
           for f in range(4) for i in range(8) for j in range(2)}
    dents = []
    for f in (0, 1, 2, 2, 3):
        L_ = lines[f]
        i = int(r.integers(1, len(L_) - 2)) if len(L_) > 3 else 0
        a, b = L_[i], L_[i + 1]
        R = r.uniform(0.05, min(0.1, (b - a) / 2 - 0.035))
        j = int(r.integers(0, 2))
        za, zb = (z0 + 0.25, zm - 0.04) if j == 0 else (zm + 0.04, zt - 0.06)
        if f == 0 and j == 0:
            za = z0 + 0.5                                             # no sobre la salida de 2"
        dents.append((f, r.uniform(a + R + 0.03, b - R - 0.03), r.uniform(za + R, zb - R), R, r.uniform(0.010, 0.024),
                      r.uniform(0, PI)))
    off = Vector((r.uniform(-50, 50), r.uniform(-50, 50), r.uniform(-50, 50)))

    def disp(f, u, z):
        L_ = lines[f]
        d = 0.0
        if z0 < z < zt:
            i = max(0, min(len(L_) - 2, sum(1 for q in L_[1:-1] if u > q)))
            a, b = L_[i], L_[i + 1]
            j = 0 if z < zm else 1
            v0, v1 = vz[j], vz[j + 1]
            env = math.sin(PI * min(max((u - a) / (b - a), 0.0), 1.0)) * math.sin(PI * min(max((z - v0) / (v1 - v0), 0.0), 1.0))
            d += amp[(f, i, j)] * env + 0.0005 * env * mn.noise(Vector((u * 3.0, z * 3.0, f * 5.0)) + off)
        for (fd, uc, zc, R, D, an) in dents:
            if fd != f:
                continue
            q2 = ((u - uc) ** 2 + (z - zc) ** 2) / (R * R)
            if q2 < 1.0:
                perp = abs((u - uc) * math.sin(an) - (z - zc) * math.cos(an))
                d -= D * (1.0 - q2) ** 2 * (1.0 + 0.35 * max(0.0, 1.0 - perp / 0.012))       # pliegue del golpe
        return d
    # contorno: 4 caras planas con muestras cada 1,5 cm y esquinas de radio rc
    C = [((W / 2 - rc, -D_ / 2 + rc), -PI / 2), ((W / 2 - rc, D_ / 2 - rc), 0.0), ((-W / 2 + rc, D_ / 2 - rc), PI / 2),
         ((-W / 2 + rc, -D_ / 2 + rc), PI)]
    O = []                                                  # (x, y, nx, ny, cara o -1, u)
    for k in range(4):
        (cx, cy), a0 = C[k]
        f = k                                               # cara que empieza en la esquina k: 0 = -y ... (ver abajo)
        for i in range(6):
            a = a0 + PI / 2 * i / 6
            O.append((cx + rc * math.cos(a), cy + rc * math.sin(a), math.cos(a), math.sin(a), -1, 0.0))
        (cx2, cy2), a2 = C[(k + 1) % 4]
        sx, sy = cx + rc * math.cos(a0 + PI / 2), cy + rc * math.sin(a0 + PI / 2)
        ex, ey = cx2 + rc * math.cos(a2), cy2 + rc * math.sin(a2)
        Lf = math.hypot(ex - sx, ey - sy)
        nn = int(math.ceil(Lf / 0.015))
        nx_, ny_ = math.cos(a0 + PI / 2), math.sin(a0 + PI / 2)
        face = {0: 1, 1: 2, 2: 3, 3: 0}[k]                  # tras la esquina 0 (x+, y-) va la cara +x, etc.
        for i in range(nn):
            t = i / nn
            x, y = sx + (ex - sx) * t, sy + (ey - sy) * t
            O.append((x, y, nx_, ny_, face, y if face in (1, 3) else x))
    zs = [z0 + (zt - 0.03 - z0) * i / int((zt - 0.03 - z0) / 0.015) for i in range(int((zt - 0.03 - z0) / 0.015) + 1)]
    zs += [zt - q for q in (0.024, 0.018, 0.012, 0.007, 0.003, 0.001, 0.0)]
    rings = []
    for z in zs:
        ins = _arris_round(zt - z, 0.02)
        ring = []
        for (x, y, nx_, ny_, f, u) in O:
            d = disp(f, u, z) if f >= 0 else 0.0
            d -= ins
            ring.append((x + nx_ * d, y + ny_ * d, z))
        rings.append(ring)
    _ring_solid(mb, rings, ["metal_rust"] * len(O), "metal_rust")
    nrm = {0: Vector((0, -1, 0)), 1: Vector((1, 0, 0)), 2: Vector((0, 1, 0)), 3: Vector((-1, 0, 0))}

    def wall(f, u, z):
        d = disp(f, u, z)
        if f == 0:
            p = Vector((u, -D_ / 2, z))
        elif f == 2:
            p = Vector((u, D_ / 2, z))
        elif f == 1:
            p = Vector((W / 2, u, z))
        else:
            p = Vector((-W / 2, u, z))
        return p + nrm[f] * d, nrm[f]
    return wall, lines, dents


def _rust_run(mb, wall, f, u0, z_top, length, r):
    """Escurrimiento de óxido: costra de 0,6 mm que baja por la lámina desde el canto, ondulando con la gravedad, se
    ensancha y se angosta y acaba en una gota más gruesa (1,8 mm). Va 0,3 mm sobre la superficie deformada."""
    tang = {0: Vector((1, 0, 0)), 2: Vector((1, 0, 0)), 1: Vector((0, 1, 0)), 3: Vector((0, 1, 0))}[f]
    n = max(6, int(length / 0.01))
    ph = r.uniform(0, 2 * PI)
    w0 = r.uniform(0.018, 0.035)
    rows_t, rows_b = [], []
    for i in range(n + 1):
        s = i / n
        z = z_top - length * s
        uc = u0 + 0.008 * math.sin(ph + s * 7.0) + 0.004 * math.sin(ph * 2 + s * 19.0)
        if s < 0.08:
            w = w0 * (0.3 + 0.7 * s / 0.08)
        elif s < 0.88:
            w = w0 * (1.0 - 0.65 * (s - 0.08) / 0.8) * (0.85 + 0.15 * math.sin(s * 23 + ph))
        else:
            w = w0 * 0.35 * (1.0 + 1.2 * math.sin(PI * (s - 0.88) / 0.12))             # gota
        t = 0.0006 if s < 0.88 else 0.0006 + 0.0012 * math.sin(PI * (s - 0.88) / 0.12)
        rt, rb_ = [], []
        for k in (-1.0, -0.5, 0.0, 0.5, 1.0):
            p, nv = wall(f, uc + k * w / 2, z)
            base = p + nv * 0.0003
            rb_.append(base)
            rt.append(base + nv * (t * math.sqrt(max(0.0, 1.0 - k * k)) + (0.00005 if abs(k) == 1.0 else 0.0)))
        rows_t.append([mb.bm.verts.new(q) for q in rt])
        rows_b.append([mb.bm.verts.new(q) for q in rb_])
    for i in range(n):
        for k in range(4):
            mb.face([rows_t[i][k], rows_t[i][k + 1], rows_t[i + 1][k + 1], rows_t[i + 1][k]], "metal_rust")
            mb.face([rows_b[i + 1][k], rows_b[i + 1][k + 1], rows_b[i][k + 1], rows_b[i][k]], "metal_rust")
        for k in (0, 4):
            mb.face([rows_b[i][k], rows_b[i + 1][k], rows_t[i + 1][k], rows_t[i][k]], "metal_rust")
    for i in (0, n):
        mb.face(rows_t[i] + list(reversed(rows_b[i])), "metal_rust")


def cistern(r):
    """Cisterna de lámina soldada (1,80 x 1,40 x 1,60, CAB_2) semienterrada: casco con paños combados, abolladuras y
    escurrimientos de óxido en relieve (ver _tank_body / _rust_run), atiesadores de
    ángulo de 2" verticales y un cinturón a media altura, registro circular de 0,50 con tapa atornillada, respiradero de cuello
    de ganso, tubo de salida de 2" con brida y válvula de compuerta (volante de 4 rayos), sobre dos durmientes. Origen al centro
    de la base (x -0,90..0,90, y -0,70..0,70; la vieja ocupaba x -1,2..0,6, y 0,32..1,72 colocada en (-0,3, 1,02))."""
    mb = MB()
    W, D_, H = 1.8, 1.4, 1.6
    z0 = -0.05
    wall, lines, dents = _tank_body(mb, W, D_, H, z0, seed=6607)
    # escurrimientos de óxido: bajan del canto superior por los paños (lejos de atiesadores y abolladuras) y bajo la salida
    rr = rng(6608)
    for f in range(4):
        L_ = lines[f]
        for _k in range(2):
            for _try in range(12):
                u = rr.uniform(L_[0] + 0.07, L_[-1] - 0.07)
                ln_ = rr.uniform(0.2, 0.75)
                if min(abs(u - q) for q in L_) < 0.065:
                    continue
                if any(fd == f and abs(u - uc) < R + 0.04 and (z0 + H - 0.022 - ln_) < zc + R for (fd, uc, zc, R, D, an) in dents):
                    continue
                _rust_run(mb, wall, f, u, z0 + H - 0.022, ln_, rr)
                break
    _rust_run(mb, wall, 0, -0.3, z0 + 0.32 - 0.033, 0.21, rr)
    # atiesadores: ángulos 50x50x5 verticales en las caras largas y cinturón a media altura
    for sy in (-1, 1):
        for k in range(5):
            x = -W / 2 + 0.18 + 0.36 * k
            y = sy * D_ / 2
            # ángulo 50x50x5: ala contra el tanque (1 mm metida) y ala saliente
            mb.box((x - 0.025, y + (-0.005 if sy < 0 else -0.001), z0 + 0.04), (x + 0.025, y + (0.001 if sy < 0 else 0.005), z0 + H - 0.04),
                   "metal_rust", bevel=0.0012, seg=2)
            mb.box((x - 0.0025, y + (-0.05 if sy < 0 else 0.0045), z0 + 0.045), (x + 0.0025, y + (-0.0045 if sy < 0 else 0.05), z0 + H - 0.045),
                   "metal_rust", bevel=0.0012, seg=2)
    for sx in (-1, 1):
        for k in range(3):
            y = -D_ / 2 + 0.25 + 0.45 * k
            x = sx * W / 2
            mb.box((x + (-0.005 if sx < 0 else -0.001), y - 0.025, z0 + 0.04), (x + (0.001 if sx < 0 else 0.005), y + 0.025, z0 + H - 0.04),
                   "metal_rust", bevel=0.0012, seg=2)
            mb.box((x + (-0.05 if sx < 0 else 0.0045), y - 0.0025, z0 + 0.045), (x + (-0.0045 if sx < 0 else 0.05), y + 0.0025, z0 + H - 0.045),
                   "metal_rust", bevel=0.0012, seg=2)
    zm = z0 + H / 2
    for (a, b) in (((-W / 2 - 0.062, -D_ / 2 - 0.0555), (W / 2 + 0.062, -D_ / 2 - 0.0495)), ((-W / 2 - 0.062, D_ / 2 + 0.0495), (W / 2 + 0.062, D_ / 2 + 0.0555)),
                   ((-W / 2 - 0.0555, -D_ / 2 - 0.049), (-W / 2 - 0.0495, D_ / 2 + 0.049)), ((W / 2 + 0.0495, -D_ / 2 - 0.049), (W / 2 + 0.0555, D_ / 2 + 0.049))):
        mb.box((a[0], a[1], zm - 0.03), (b[0], b[1], zm + 0.03), "metal_rust", bevel=0.0012, seg=2)     # cinturón de solera
    # registro con tapa atornillada
    zt = z0 + H
    _lathe(mb, [(0.23, zt - 0.01), (0.25, zt - 0.01), (0.25, zt + 0.06), (0.23, zt + 0.06)], 40, "metal_rust", T(0.35, 0.0, 0))
    _lathe(mb, [(0.0, zt + 0.0597), (0.29, zt + 0.0597), (0.29, zt + 0.075), (0.27, zt + 0.08), (0.0, zt + 0.085)], 40, "metal_rust",
           T(0.35, 0.0, 0))
    for k in range(12):
        a = 2 * PI * k / 12
        bolt_head(mb, (0.35 + 0.265 * math.cos(a), 0.265 * math.sin(a), zt + 0.0805), (0, 0, 1), d=0.012, kind="nut")
    mb.box((0.35 - 0.012, -0.12, zt + 0.08), (0.35 + 0.012, 0.12, zt + 0.1), "metal_rust", bevel=0.004, seg=3)          # asa
    # respiradero de cuello de ganso (Ø2")
    pts = [Vector((-0.5, 0.2, zt - 0.01)), Vector((-0.5, 0.2, zt + 0.06))] + \
        [Vector((-0.5 + 0.07 - 0.07 * math.cos(a), 0.2, zt + 0.06 + 0.07 * math.sin(a))) for a in [PI * k / 12 for k in range(1, 13)]] + \
        [Vector((-0.5 + 0.14, 0.2, zt + 0.0))]
    mb.tube(pts, 0.03, seg=24, mat="metal_rust")
    # salida de 2" con brida y válvula de compuerta
    ya = -D_ / 2
    zo = z0 + 0.32
    xo = -0.3
    mb.cyl((xo, ya + 0.01, zo), (xo, ya - 0.12, zo), 0.03, seg=24, mat="metal_rust")
    for yy in (ya - 0.12, ya - 0.136):
        _lathe(mb, [(0.03, 0.0), (0.075, 0.0), (0.075, 0.015), (0.03, 0.015)], 32, "metal_rust", axis_m(Vector((xo, yy, zo)), (0, -1, 0)))
    for k in range(4):
        a = 2 * PI * k / 4 + PI / 4
        bolt_head(mb, (xo + 0.055 * math.cos(a), ya - 0.15, zo + 0.055 * math.sin(a)), (0, -1, 0), d=0.01, kind="nut")
    mb.box((xo - 0.06, ya - 0.33, zo - 0.06), (xo + 0.06, ya - 0.143, zo + 0.06), "metal_rust", bevel=0.012, seg=4)     # cuerpo
    mb.box((xo - 0.035, ya - 0.28, zo + 0.06), (xo + 0.035, ya - 0.2, zo + 0.17), "metal_rust", bevel=0.008, seg=4)     # bonete
    mb.cyl((xo, ya - 0.24, zo + 0.17), (xo, ya - 0.24, zo + 0.26), 0.008, seg=16, mat="metal_rust")
    _lathe(mb, [(0.012, -0.008), (0.012, 0.008), (0.0, 0.009)], 16, "metal_rust", T(xo, ya - 0.24, zo + 0.26))
    with mb.soft():
        rim = [Vector((xo + 0.075 * math.cos(2 * PI * k / 40), ya - 0.24 + 0.075 * math.sin(2 * PI * k / 40), zo + 0.255)) for k in range(41)]
        mb.tube(rim, 0.006, seg=12, mat="metal_rust")
    for k in range(4):
        a = 2 * PI * k / 4
        mb.cyl((xo + 0.011 * math.cos(a), ya - 0.24 + 0.011 * math.sin(a), zo + 0.255),
               (xo + 0.073 * math.cos(a), ya - 0.24 + 0.073 * math.sin(a), zo + 0.255), 0.004, seg=12, mat="metal_rust")
    mb.cyl((xo, ya - 0.33, zo), (xo, ya - 0.5, zo - 0.02), 0.03, seg=24, mat="metal_rust")
    return mb


def barrel(seed):
    """Tonel de duelas (barrica de 200 L, Canton Cooperage: largo 0,881, Ø cabeza 0,553, Ø barriga 0,640, 6 aros de 27 mm):
    26 duelas abombadas de 22 mm con holgura y una corrida, tapa de 3 tablas con una faltante, fondo, aros de fleje oxidado
    (27 x 2 mm) que siguen la barriga con sus remaches; uno de los aros caído en la arena."""
    r = rng(seed)
    mb = MB()
    Hh = 0.881
    Rh, Rb = 0.2765, 0.32
    ns = 26
    t = 0.022

    def rad(z):
        u = (z / Hh) * 2 - 1
        return Rh + (Rb - Rh) * (1 - u * u)
    zs = [Hh * k / 10 for k in range(11)]
    gap = 0.0025
    for i in range(ns):
        a0 = 2 * PI * i / ns + gap / Rb
        a1 = 2 * PI * (i + 1) / ns - gap / Rb
        dz = r.uniform(-0.004, 0.004) + (0.025 if i == 7 else 0.0)
        rings = []
        for z in zs:
            Ro = rad(z)
            zz = z + dz
            ring = []
            for q in range(4):
                a = a0 + (a1 - a0) * q / 3
                ring.append(Vector((Ro * math.cos(a), Ro * math.sin(a), zz)))
            for q in range(3, -1, -1):
                a = a0 + (a1 - a0) * q / 3
                ring.append(Vector(((Ro - t) * math.cos(a), (Ro - t) * math.sin(a), zz)))
            rings.append(ring)
        cl._cap_loft(mb, rings, "wood_dark")
    for zc in (Hh - 0.035,):                                                 # tapa de 3 tablas (falta una)
        Rt = rad(zc) - t + 0.006
        for k, (y0, y1) in enumerate(((-Rt, -Rt / 3 - 0.002), (-Rt / 3 + 0.002, Rt / 3 - 0.002), (Rt / 3 + 0.002, Rt))):
            if k == 2:
                continue
            pts = []
            for q in range(17):
                yy = y0 + (y1 - y0) * q / 16
                pts.append((math.sqrt(max(Rt * Rt - yy * yy, 0.0)), yy))
            for q in range(16, -1, -1):
                yy = y0 + (y1 - y0) * q / 16
                pts.append((-math.sqrt(max(Rt * Rt - yy * yy, 0.0)), yy))
            mb.plate(pts, 0.022, "wood_dark", m=T(0, 0, zc - 0.011 + r.uniform(-0.003, 0.0)))
    Rb0 = rad(0.035) - t + 0.006
    mb.cyl((0, 0, 0.024), (0, 0, 0.046), Rb0, seg=40, mat="wood_dark")                # fondo
    for (z, drop) in ((0.03, 0.0), (0.16, 0.0), (0.33, 0.0), (0.55, 0.0), (0.72, 0.0), (0.85, 0.0)):
        if z == 0.72:
            continue
        rings = []
        for zz in (z - 0.0135, z + 0.0135):
            Ro = rad(zz) + 0.0015
            rings.append([Vector((Ro * math.cos(2 * PI * k / 64), Ro * math.sin(2 * PI * k / 64), zz)) for k in range(64)])
        rings.append([p * ((rad(z + 0.0135) - 0.0005) / (rad(z + 0.0135) + 0.0015)) for p in rings[-1]])
        rings[-1] = [Vector((p.x, p.y, z + 0.0135)) for p in rings[-1]]
        r2 = [Vector((p.x * (rad(z - 0.0135) - 0.0005) / (rad(z - 0.0135) + 0.0015), p.y * (rad(z - 0.0135) - 0.0005) / (rad(z - 0.0135) + 0.0015), z - 0.0135))
              for p in rings[0]]
        rings.append(r2)
        rings.append(rings[0])
        cl._cap_loft(mb, rings, "metal_rust", caps=False)
        for k in range(3):
            a = 2 * PI * k / 3 + z
            nail(mb, (rad(z) * math.cos(a) + 0.002 * math.cos(a), rad(z) * math.sin(a) + 0.002 * math.sin(a), z), (math.cos(a), math.sin(a), 0),
                 r=0.004, h=0.0018, seg=6)
    # aro caído en la arena junto al tonel
    m = T(0.72, -0.25, 0.012) @ RX(4)
    rings = []
    for (rr, zz) in ((Rb + 0.01, -0.015), (Rb + 0.01, 0.015), (Rb + 0.008, 0.015), (Rb + 0.008, -0.015)):
        rings.append([m @ Vector((rr * math.cos(2 * PI * k / 64), rr * math.sin(2 * PI * k / 64) * 0.98, zz * 0.1 + 0.0)) for k in range(64)])
    for i in range(4):
        A, B = rings[i], rings[(i + 1) % 4]
        vA = [mb.bm.verts.new(p) for p in A]
        vB = [mb.bm.verts.new(p) for p in B]
        for k in range(64):
            kk = (k + 1) % 64
            mb.face([vA[k], vA[kk], vB[kk], vB[k]], "metal_rust")
    return mb


def _vspan(prof, xb):
    """(z_min, z_max) donde la vertical x = xb corta el contorno cerrado prof [(x, z)]; None si no lo corta."""
    zs = []
    n = len(prof)
    for i in range(n):
        (ax, az), (bx, bz) = prof[i], prof[(i + 1) % n]
        if (ax - xb) * (bx - xb) <= 0 and abs(bx - ax) > 1e-9:
            zs.append(az + (bz - az) * (xb - ax) / (bx - ax))
    return (min(zs), max(zs)) if zs else None


def _log_piece(mb, ox, oz, ln, R0, a0, a1, full, sk0, sk1, rd):
    """Un leño (rollo entero o sector partido de a0 a a1, médula en el origen del perfil) a lo largo de y, con las dos testas
    en malla polar centrada en la médula (filas cada ~1,7 mm: resuelve anillos de 5–8 mm) que comparte vértices con la
    corteza y las caras de raja (cerrado). Relieve de testa: anillos de crecimiento (madera temprana gastada 0,35 mm bajo
    la tardía, anillos algo excéntricos), médula hundida y, según la pieza, corte de motosierra (ondulación de la espada,
    escalón de 1,2 mm donde se juntaron dos cortes y la «bisagra» de fibras arrancadas en el borde donde el leño se
    desprendió) o corte de hacha (dos facetas en V con los escalones de cada golpe).
    Ref.: leña de 16" (40 cm) de rollo de 6–10" con anillos de 3–8 mm (crecimiento rápido)."""
    from mathutils import noise as mn

    def rad(a):
        return R0 * (1.0 + 0.04 * math.sin(5 * a + R0 * 30))
    span = a1 - a0
    n_arc = max(8, int(math.ceil(span * R0 / 0.012)))
    m = max(12, int(math.ceil(R0 / 0.0017)))
    T_ = [(i + 1) / m for i in range(m)]
    angs = [a0 + span * j / n_arc for j in range(n_arc if full else n_arc + 1)]
    B = [(rad(a) * math.cos(a), rad(a) * math.sin(a)) for a in angs]
    nsp = len(B)
    if full:
        bnd = [(m - 1, j) for j in range(nsp)]
    else:
        bnd = [(m - 1, j) for j in range(nsp)] + [(i, nsp - 1) for i in range(m - 2, -1, -1)] + [None] + [(i, 0) for i in range(m - 1)]
    kinds = ["arc" if (b is not None and b[0] == m - 1) else "split" for b in bnd]

    def P(b):
        return (0.0, 0.0) if b is None else (T_[b[0]] * B[b[1]][0], T_[b[0]] * B[b[1]][1])
    ys_ = (-ln / 2, -ln / 4, 0.0, ln / 4, ln / 2)
    offn = Vector((rd.uniform(-60, 60), rd.uniform(-60, 60), rd.uniform(-60, 60)))

    def W(px, pz, yy, sk):
        return Vector((ox + px + sk * 0.3, yy + sk * pz * 3.0, oz + pz))

    def relief(px, pz, E):
        r_ = math.hypot(px, pz)
        an = math.atan2(pz, px)
        rw = r_ + 0.0035 * mn.noise(Vector((math.cos(an) * 1.5, math.sin(an) * 1.5, 0.0)) + E["o"]) * min(1.0, r_ / R0 + 0.2)
        h = -E["ra"] * (0.5 - 0.5 * math.cos(2 * PI * rw / E["lam"]))                 # anillos: la madera temprana se gasta
        h -= 0.0015 * max(0.0, 1.0 - r_ / 0.006)                                        # médula
        c, s_ = math.cos(E["phi"]), math.sin(E["phi"])
        u, v = px * c + pz * s_, -px * s_ + pz * c
        if E["axe"]:
            d_ = u - E["c0"]
            h += -0.3 * abs(d_) + 0.0016 * ((abs(d_) / 0.022) % 1.0)                  # facetas en V y escalón de cada golpe
        else:
            h += 0.0006 * math.sin(2 * PI * v / 0.03 + E["ps"])                        # ondulación de la espada
            w_ = min(1.0, max(0.0, (u - E["c0"]) / 0.003))
            h += E["step"] * w_ * w_ * (3 - 2 * w_)                                       # escalón entre dos cortes
            if E["tab"] and u > 0.7 * R0:                                                 # bisagra de fibras arrancadas
                h += 0.0035 * (u - 0.7 * R0) / (0.3 * R0) * (0.6 + 0.4 * mn.noise(Vector((px * 90, pz * 90, 0.0)) + E["o"]))
        return h
    ends = []
    for (q, sgn, sk) in ((0, -1.0, sk0), (4, 1.0, sk1)):
        E = dict(o=offn + Vector((q * 7.0, 0, 0)), lam=rd.uniform(0.005, 0.008), ra=0.00035, phi=rd.uniform(0, 2 * PI),
                 axe=rd.uniform() < 0.2, c0=rd.uniform(-0.3, 0.3) * R0, ps=rd.uniform(0, 2 * PI),
                 step=rd.choice([0.0, 0.0012, -0.0012]), tab=rd.uniform() < 0.4)
        if E["axe"]:
            E["ra"] = 0.0002
        G = [[None] * nsp for _ in range(m)]
        for i in range(m):
            for j in range(nsp):
                px, pz = T_[i] * B[j][0], T_[i] * B[j][1]
                G[i][j] = mb.bm.verts.new(W(px, pz, ys_[q], sk) + Vector((0, sgn * relief(px, pz, E), 0)))
        C = mb.bm.verts.new(W(0.0, 0.0, ys_[q], sk) + Vector((0, sgn * relief(0.0, 0.0, E), 0)))
        jr = range(nsp) if full else range(nsp - 1)
        for j in jr:
            jj = (j + 1) % nsp
            mb.face([C, G[0][j], G[0][jj]], "wood")
            for i in range(m - 1):
                mb.face([G[i][j], G[i][jj], G[i + 1][jj], G[i + 1][j]], "wood")
        ends.append([C if b is None else G[b[0]][b[1]] for b in bnd])
    rings = [ends[0]]
    for q in (1, 2, 3):
        rg = []
        for b, kd in zip(bnd, kinds):
            px, pz = P(b)
            if kd == "arc":                                   # corteza nudosa: el radio varía a lo largo
                an = math.atan2(pz, px)
                kf = 1.0 + 0.028 * mn.noise(Vector((math.cos(an) * 4, math.sin(an) * 4, q * 1.7)) + offn) - 0.002
                px, pz = px * kf, pz * kf
            elif b is not None:                               # cara de raja ondulada (fibra arrancada)
                Bj = B[b[1]]
                L_ = math.hypot(*Bj)
                o_ = 0.003 * mn.noise(Vector((T_[b[0]] * 6.0, b[1] * 0.37, q * 1.3)) + offn)
                px, pz = px - Bj[1] / L_ * o_, pz + Bj[0] / L_ * o_
            rg.append(mb.bm.verts.new(W(px, pz, ys_[q], 0.0)))
        rings.append(rg)
    rings.append(ends[1])
    kk = len(bnd)
    for i in range(len(rings) - 1):
        for j in range(kk):
            jj = (j + 1) % kk
            mb.face([rings[i][j], rings[i][jj], rings[i + 1][jj], rings[i + 1][j]],
                    "wood_dark" if (kinds[j] == "arc" and kinds[jj] == "arc") else "wood")


def woodpile(seed, L, H):
    """Leñero: leña partida de 0,40–0,50 (sectores de rollo de Ø 0,14–0,24 con corteza, algunos rollos chicos enteros) en
    hiladas sobre dos durmientes, con estacas en las puntas; testas con anillos de crecimiento en relieve y la huella del
    corte (motosierra u hacha), ver _log_piece."""
    r = rng(seed)
    rd = rng(seed + 31337)                                  # detalle de testas y corteza (no altera la serie r de la pila)
    mb = MB()
    depth = 0.46
    for y in (-0.16, 0.16):                                                   # durmientes
        lumber(mb, (-0.05, y, 0.045), (L + 0.05, y, 0.045), 0.09, 0.09, "wood_dark", up=(0, 0, 1), r=r, rc=0.006, check=1.0)
    for x in (-0.02, L + 0.02):                                               # estacas
        for y in (-0.12, 0.12):
            lumber(mb, (x, y, -0.15), (x + r.uniform(-0.02, 0.02), y, H + 0.12), 0.05, 0.05, "wood", up=(1, 0, 0), r=r, rc=0.006, jag1=0.02)
    import numpy as np
    hm = np.full(int(L / 0.01) + 2, 0.09)               # mapa de alturas a lo largo del leñero: cada leño apoya en lo que tiene debajo
    row = 0
    while hm[3:-3].mean() < H - 0.06 and row < 30:
        x = 0.03 + (0.04 if row % 2 else 0.0)
        while x < L - 0.1:
            R0 = r.uniform(0.07, 0.12)
            kind = r.random()
            if kind < 0.2:
                a0, a1 = 0.0, 2 * PI                                        # rollo entero chico
                R0 *= 0.65
            elif kind < 0.6:                                                  # cuarto, apoyado en una cara de raja
                a0 = PI / 2 * int(r.integers(0, 4)) + r.uniform(-0.15, 0.15)
                a1 = a0 + PI * r.uniform(0.45, 0.6)
            else:                                                             # mitad, casi siempre con la raja abajo
                a0 = (0.0 if r.random() < 0.75 else PI) + r.uniform(-0.12, 0.12)
                a1 = a0 + PI * r.uniform(0.9, 1.05)
            prof = []
            kinds = []
            full = a1 - a0 >= 2 * PI - 1e-6
            nseg = 14 if not full else 18
            for k in range(nseg + 1 if not full else nseg):
                a = a0 + (a1 - a0) * k / nseg
                rr = R0 * (1.0 + 0.04 * math.sin(5 * a + R0 * 30))
                prof.append((rr * math.cos(a), rr * math.sin(a)))
                kinds.append("arc")
            if not full:
                # caras de raja onduladas (fibra arrancada): dos puntos intermedios en cada lado, fuera de la línea recta
                e1, e0 = prof[-1], prof[0]
                for (pa_, pb_) in ((e1, (0.0, 0.0)), ((0.0, 0.0), e0)):
                    for f_ in (0.33, 0.66):
                        if pb_ == (0.0, 0.0) and f_ == 0.66:
                            pass
                        qx, qz = pa_[0] + (pb_[0] - pa_[0]) * f_, pa_[1] + (pb_[1] - pa_[1]) * f_
                        L_ = math.hypot(pb_[0] - pa_[0], pb_[1] - pa_[1]) or 1.0
                        nx_, nz_ = -(pb_[1] - pa_[1]) / L_, (pb_[0] - pa_[0]) / L_
                        o_ = r.uniform(-0.004, 0.004)
                        prof.append((qx + nx_ * o_, qz + nz_ * o_))
                        kinds.append("split")
                    if pb_ == (0.0, 0.0):
                        prof.append((0.0, 0.0))
                        kinds.append("split")
            cxs = [p[0] for p in prof]
            czs = [p[1] for p in prof]
            mx_, mn_ = max(cxs), min(cxs)
            zx, zn = max(czs), min(czs)
            wpc = mx_ - mn_
            if x + wpc > L - 0.03:
                break
            ln = r.uniform(0.40, 0.50)
            i0, i1 = int(x / 0.01), int(math.ceil((x + wpc) / 0.01)) + 1
            # apoyo: la cara inferior del leño baja hasta tocar el primer punto de lo que tiene debajo (sumido 6 mm: asienta)
            z = 0.0
            for ib in range(i0, min(i1, len(hm))):
                sp_ = _vspan(prof, ib * 0.01 - x + mn_)
                if sp_:
                    z = max(z, float(hm[ib]) - (sp_[0] - zn))
            z -= 0.006
            if z + (zx - zn) > H + 0.12:
                x += wpc + 0.01
                continue
            # geometría fina con rng propio (rd); se consumen de r las mismas tiradas que antes: la pila no cambia
            sks = []
            for q in range(5):
                sks.append(r.uniform(-0.012, 0.012) if q in (0, 4) else 0.0)
                if 0 < q < 4:
                    for kd in kinds:
                        if kd == "arc":
                            r.uniform(-0.03, 0.025)
                        else:
                            r.uniform(-0.002, 0.002)
                            r.uniform(-0.002, 0.002)
            _log_piece(mb, x - mn_, z - zn, ln, R0, a0, a1, full, sks[0], sks[4], rd)
            # perfil superior del leño -> mapa de alturas
            for ib in range(i0, min(i1, len(hm))):
                sp_ = _vspan(prof, ib * 0.01 - x + mn_)
                if sp_:
                    hm[ib] = max(hm[ib], z - zn + sp_[1])
            x += wpc + r.uniform(0.004, 0.015)
        row += 1
    return mb


def _half_gable_cull(mb, band=0.03):
    """Media cubierta a dos aguas (cumbrera contra el muro): quita las piezas que quedan enteras del lado +y y, de las que
    cruzan la cumbrera, las caras con centro a más de `band` del eje. Antes se quitaban las caras con centro en y > 0: la tabla
    de cumbrera (0,04, centrada en y = 0) perdía al azar sus cabezas (testas) y tramos de canto, y quedaba hueca (se veía su
    cara de dentro desde arriba: magenta en la revisión del 17-dic). Con `band` > RIDGE_T / 2 queda cerrada."""
    import bmesh
    bm = mb.bm
    bm.verts.index_update()
    seen, kill = set(), []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        stack, isl = [v0], []
        seen.add(v0.index)
        while stack:
            v = stack.pop()
            isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index)
                    stack.append(w)
        if min(v.co.y for v in isl) > -0.001:                      # pieza del faldón de atrás (cabios, clavos): fuera entera
            kill.extend({f for v in isl for f in v.link_faces})
    kill = set(kill) | {f for f in bm.faces if f.calc_center_median().y > band}
    bmesh.ops.delete(bm, geom=list(kill), context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    return len(kill)


def build_porch(cfg, shell, det, roof, r):
    """Porche de madera: dados de concreto con base de acero, postes 6x6 (0,14) con fendas, viga doble de 2x8 atornillada sobre
    los postes con tornapuntas de 4x4, viga de amarre (ledger) a la casa con pijas, vigas de piso 2x6 perpendiculares a la casa
    cada 0,60 sobre una viga de borde, duela de 5/4x6 paralela a la casa con holgura y clavos (con muesca en los postes),
    faldón de tablas verticales, barandal entre postes y escalones de madera; cubierta de un agua (media cubierta del kit)."""
    from kit import circulation as circ
    from kit import roofing as rf
    rw = rng(cfg["seed"] + 9191)
    w, d = cfg["w"], cfg["d"]
    yf = cfg.get("front_y", -d / 2)
    pc = cfg["porch"]
    dep = pc["depth"]
    z0 = cfg["z0"]
    west = pc["side"] == "west"
    if west:
        x0, x1, y0, y1 = -w / 2 - dep, -w / 2, yf + 0.3, d / 2 - 0.3
    else:
        x0, x1, y0, y1 = pc["x0"], pc["x1"], yf - dep, yf
    zdeck = z0 + (0.012 if cfg["base"] == "slab" else 0.0)   # al nivel del piso (sobre el canto de la losa, sin z-fighting)
    zb = cfg["z0"] + cfg["floor_h"] - 0.35 if cfg["levels"] > 1 else cfg["z0"] + cfg["floor_h"] - 0.2
    pitch = 9.0 if cfg["levels"] > 1 else 18.0
    posts = []
    if west:
        for y in (y0 + 0.1, (y0 + y1) / 2, y1 - 0.1):
            posts.append((x0 + 0.1, y))
    else:
        sx0, sx1 = pc["stair_x"]                    # el poste intermedio queda junto al escalón, no frente a él
        for x in (x0 + 0.1, sx0 - 0.08, x1 - 0.1):
            posts.append((x, y0 + 0.1))
    zpost = max(zb - (dep - 0.1) * math.tan(math.radians(pitch)), zdeck + 2.15)
    DT = 0.025                                     # duela de porche 5/4x6 (25 x 140), vigas 2x6 a 0,406 (16")
    zj_top = zdeck - DT + 0.0003
    hj = 0.15
    # ---- dados, bases y postes ----
    for (x, y) in posts:
        _pier_block(shell, x, y, 0.12, s_bot=0.32, s_top=0.26, z_bot=-0.12)
        _post_base(shell, x, y, 0.12, 0.14, rw, straps="y" if west else "x", h=0.12)
        lumber(shell, (x, y, 0.126), (x, y, zpost - 0.001), 0.14, 0.14, "wood_grey", up=(0, 1, 0), r=rw, rc=0.007, grain=1.0,
               check=1.0, step=0.4, bow=rw.uniform(-0.004, 0.004))
    # ---- viga doble sobre los postes + tornapuntas ----
    if west:
        for k, xx in enumerate((x0 + 0.1 - 0.0355, x0 + 0.1 + 0.0355)):
            lbox(shell, (xx - 0.0345, y0, zpost), (xx + 0.0345, y1, zpost + 0.16), "wood_grey", r=rw, axis=1, rc=0.005, check=0.8,
                 grain=1.0)
        for (x, y) in posts:
            for zz in (zpost + 0.05, zpost + 0.11):
                bolt_head(shell, (x0 + 0.1 - 0.07, y, zz), (-1, 0, 0), d=0.013, kind="carriage")
                bolt_head(shell, (x0 + 0.1 + 0.07, y, zz), (1, 0, 0), d=0.013, kind="nut")
            for sg in (-1, 1):
                if not (y0 + 0.6 < y + sg * 0.55 < y1 - 0.05):
                    continue
                a = Vector((x0 + 0.1, y + sg * 0.07, zpost - 0.45))
                b = Vector((x0 + 0.1, y + sg * 0.52, zpost))
                dv = (b - a).normalized()
                lumber(shell, a - dv * 0.02, b + dv * 0.02, 0.09, 0.09, "wood_grey", up=(1, 0, 0), r=rw, rc=0.005, grain=1.0,
                       cut0=(a, (0, -sg, 0)), cut1=(b, (0, 0, 1)), check=0.5)
                for p in (a + dv * 0.11, b - dv * 0.11):
                    bolt_head(shell, p + Vector((-0.045, 0, 0)), (-1, 0, 0), d=0.012, kind="carriage")
    else:
        for xx in (y0 + 0.1 - 0.0355, y0 + 0.1 + 0.0355):
            lbox(shell, (x0, xx - 0.0345, zpost), (x1, xx + 0.0345, zpost + 0.16), "wood_grey", r=rw, axis=0, rc=0.005, check=0.8,
                 grain=1.0)
        for (x, y) in posts:
            for zz in (zpost + 0.05, zpost + 0.11):
                bolt_head(shell, (x, y0 + 0.1 - 0.07, zz), (0, -1, 0), d=0.013, kind="carriage")
                bolt_head(shell, (x, y0 + 0.1 + 0.07, zz), (0, 1, 0), d=0.013, kind="nut")
            for sg in (-1, 1):
                if not (x0 + 0.05 < x + sg * 0.55 < x1 - 0.05):
                    continue
                a = Vector((x + sg * 0.07, y0 + 0.1, zpost - 0.45))
                b = Vector((x + sg * 0.52, y0 + 0.1, zpost))
                dv = (b - a).normalized()
                lumber(shell, a - dv * 0.02, b + dv * 0.02, 0.09, 0.09, "wood_grey", up=(0, 1, 0), r=rw, rc=0.005, grain=1.0,
                       cut0=(a, (-sg, 0, 0)), cut1=(b, (0, 0, 1)), check=0.5)
                for p in (a + dv * 0.11, b - dv * 0.11):
                    bolt_head(shell, p + Vector((0, -0.045, 0)), (0, -1, 0), d=0.012, kind="carriage")
    # ---- estructura del piso: ledger, viga de borde (por dentro de los postes) y vigas perpendiculares a la casa ----
    jpos = []
    holes = [(px - 0.072, px + 0.072, py - 0.072, py + 0.072) for (px, py) in posts]
    if west:
        lbox(shell, (x1 - 0.062, y0, zj_top - hj), (x1 - 0.024, y1, zj_top), "wood_grey", r=rw, axis=1, rc=0.004, check=0.6)   # ledger
        for xx in (x0 + 0.171, x0 + 0.2095):                                   # viga doble bajo las vigas de piso, atornillada a los postes
            lbox(shell, (xx, y0, zj_top - hj - 0.14), (xx + 0.038, y1, zj_top - hj - 0.0003), "wood_grey", r=rw, axis=1, rc=0.004, check=0.6)
        for (px, py) in posts:
            for zz in (zj_top - hj - 0.1, zj_top - hj - 0.04):
                bolt_head(shell, (x0 + 0.2475, py, zz), (1, 0, 0), d=0.012, kind="nut")
        for k in range(int((y1 - y0) / 0.406) + 1):
            yy = min(y0 + 0.03 + 0.406 * k, y1 - 0.03)
            near = [py for (px, py) in posts if abs(py - yy) < 0.07 + 0.021]
            if near:                                                            # la viga pasa junto al poste, no a través
                yy = near[0] + (0.092 if yy >= near[0] else -0.092)
            jpos.append(yy)
            lumber(shell, (x0 + 0.031, yy, zj_top - hj / 2), (x1 - 0.063, yy, zj_top - hj / 2), 0.038, hj, "wood_grey", up=(0, 0, 1),
                   r=rw, rc=0.004, check=0.5 if rw.random() < 0.4 else 0.0)
            if yy + 0.2 < y1:                                                   # pija de la viga de amarre
                bolt_head(shell, (x1 - 0.0625, yy + 0.2, zj_top - hj / 2), (1, 0, 0), d=0.012, kind="nut")
        tmp = MB()                                         # duela paralela a la casa (a lo largo de Y): se arma girada 90°
        lh = [(hy0, hy1, -hx1, -hx0) for (hx0, hx1, hy0, hy1) in holes]
        ys_j = min(jpos, key=lambda q: abs(q - (y1 - 1.4)))                     # junta sobre una viga
        boards_floor(tmp, y0, ys_j, -(x1 - 0.02), -(x0 + 0.02), zdeck, rw, holes=lh, missing=0.08, mat="wood_grey", nail_xs=jpos, t=DT)
        boards_floor(tmp, ys_j, y1, -(x1 - 0.02), -(x0 + 0.02), zdeck, rw, holes=lh, missing=0.0, mat="wood_grey", nail_xs=jpos, t=DT)
        shell.join(tmp, RZ(90))
        tmp.bm.free()
    else:
        lbox(shell, (x0, y1 - 0.062, zj_top - hj), (x1, y1 - 0.024, zj_top), "wood_grey", r=rw, axis=0, rc=0.004, check=0.6)
        for yy_ in (y0 + 0.171, y0 + 0.2095):
            lbox(shell, (x0, yy_, zj_top - hj - 0.14), (x1, yy_ + 0.038, zj_top - hj - 0.0003), "wood_grey", r=rw, axis=0, rc=0.004, check=0.6)
        for (px, py) in posts:
            for zz in (zj_top - hj - 0.1, zj_top - hj - 0.04):
                bolt_head(shell, (px, y0 + 0.2475, zz), (0, 1, 0), d=0.012, kind="nut")
        for k in range(int((x1 - x0) / 0.406) + 1):
            xx = min(x0 + 0.03 + 0.406 * k, x1 - 0.03)
            near = [px for (px, py) in posts if abs(px - xx) < 0.07 + 0.021]
            if near:
                xx = near[0] + (0.092 if xx >= near[0] else -0.092)
            jpos.append(xx)
            lumber(shell, (xx, y0 + 0.031, zj_top - hj / 2), (xx, y1 - 0.063, zj_top - hj / 2), 0.038, hj, "wood_grey", up=(0, 0, 1),
                   r=rw, rc=0.004, check=0.5 if rw.random() < 0.4 else 0.0)
        boards_floor(shell, x0 + 0.02, x1 - 0.02, y0, y0 + 0.42, zdeck, rw, missing=0.0, mat="wood_grey", holes=holes, nail_xs=jpos, t=DT)
        boards_floor(shell, x0 + 0.02, x1 - 0.02, y0 + 0.42, y1, zdeck, rw, missing=0.08, mat="wood_grey", holes=holes, nail_xs=jpos, t=DT)
    # ---- faldón de tablas verticales bajo el borde (sin tapar la escalera) ----
    if west:
        sk_y0, sk_y1 = y1 - 1.25 - 0.05, y1 - 0.25 + 0.05
        yy = y0 + 0.01
        while yy < y1 - 0.12:
            wb = rw.uniform(0.13, 0.19)
            if not (yy + wb > sk_y0 and yy < sk_y1) and rw.random() > 0.12:
                lumber(shell, (x0 + 0.02 - 0.011, yy + wb / 2, -0.02), (x0 + 0.02 - 0.011, yy + wb / 2, zj_top - 0.02 - rw.uniform(0, 0.03)),
                       wb - 0.004, 0.022, "wood_grey", up=(1, 0, 0), r=rw, rc=0.003, grain=1.0, check=0.4, jag1=0.02 if rw.random() < 0.2 else 0.0)
            yy += wb + rw.uniform(0.01, 0.03)
    else:
        sx0, sx1 = pc["stair_x"]
        xx = x0 + 0.01
        while xx < x1 - 0.12:
            wb = rw.uniform(0.13, 0.19)
            if not (xx + wb > sx0 - 0.05 and xx < sx1 + 0.05) and rw.random() > 0.12:
                lumber(shell, (xx + wb / 2, y0 + 0.02 - 0.011, -0.02), (xx + wb / 2, y0 + 0.02 - 0.011, zj_top - 0.02 - rw.uniform(0, 0.03)),
                       wb - 0.004, 0.022, "wood_grey", up=(0, 1, 0), r=rw, rc=0.003, grain=1.0, check=0.4, jag1=0.02 if rw.random() < 0.2 else 0.0)
            xx += wb + rw.uniform(0.01, 0.03)
    # ---- barandal entre postes y escalones ----
    if west:
        xr = x0 + 0.1
        segs = [(y0 + 0.1 + 0.105, (y0 + y1) / 2 - 0.105), ((y0 + y1) / 2 + 0.105, y1 - 1.4)]
        for i, (a, b) in enumerate(segs):
            if b - a > 0.3:
                ac.rail_along(det, "wood", (xr, a), (xr, b), zdeck, "-x", seed=cfg["seed"] + 21 + i, bend=0.2 if i == 0 else 0.0, missing=0.2)
        st = circ.stair_straight(width=1.0, rise_total=zdeck, seed=cfg["seed"] + 24, kind="wood", going=0.28, broken=0.15)
        run = (st.meta["N"] - 1) * 0.28 if hasattr(st, "meta") and "N" in st.meta else 0.56
        det.join(st, T(x0 - run, y1 - 1.25, 0.0))                # escalones a la arena en el claro del barandal
        stair_rect = (x0 - run, x0, y1 - 1.25, y1 - 0.25)
    else:
        yr = y0 + 0.1
        det.join(circ.railing("wood", (sx0 - 0.185) - (x0 + 0.205), h=0.9, seed=cfg["seed"] + 21, missing=0.15), T(x0 + 0.205, yr, zdeck))
        det.join(circ.railing("wood", (x1 - 0.205) - (sx1 + 0.05), h=0.9, seed=cfg["seed"] + 22, missing=0.1, bend=0.2),
                 T(sx1 + 0.05, yr, zdeck))
        st = circ.stair_straight(width=sx1 - sx0, rise_total=zdeck, seed=cfg["seed"] + 23, kind="wood", going=0.28, broken=0.15)
        run = (st.meta["N"] - 1) * 0.28 if hasattr(st, "meta") and "N" in st.meta else 0.56
        det.join(st, T(sx1, y0 - run, 0.0) @ RZ(90))           # centrado en la puerta
        stair_rect = (sx0, sx1, y0 - run, y0)
    # cubierta de un agua: media cubierta a dos aguas del kit (cumbrera contra el muro) + su estructura
    if west:
        Lr, depth = (y1 - y0) + 0.4, dep
        frame = rf.roof_frame("gable", Lr, 2 * depth, pitch, 0.35, seed=cfg["seed"] + 30, cover="sheet", tails=True, ties=False, blocking=False)
        sheet = rf.corrugated_roof(Lr, 2 * depth, pitch, 0.35, seed=cfg["seed"] + 30, detail="low")
        _half_gable_cull(frame)
        ac.cull_pred(sheet, lambda c: c.y > 0.0)
        M = T(-w / 2 - 0.045, (y0 + y1) / 2, zpost + 0.16) @ RZ(-90)          # separada de cinta y esquineros
    else:
        Lr, depth = (x1 - x0) + 0.4, dep
        frame = rf.roof_frame("gable", Lr, 2 * depth, pitch, 0.35, seed=cfg["seed"] + 30, cover="boards", tails=False, ties=False, blocking=False)
        sheet = rf.board_roof_stepped(Lr, 2 * depth, pitch, 0.35, seed=cfg["seed"] + 30)
        _half_gable_cull(frame)
        ac.cull_pred(sheet, lambda c: c.y > 0.0)
        M = T((x0 + x1) / 2, yf - 0.045, zpost + 0.16)                        # separada de cinta, esquineros y sillares
    roof.join(frame, M)
    roof.join(sheet, M)
    return dict(posts=len(posts), stair_rect=stair_rect)


def build_veranda(cfg, shell, det, r, top, z_crown):
    """Veranda bajo el faldón delantero (CAB_2): duela 5/4x6 sobre vigas, postes 5x5 (0,12) con fendas y base de ángulo
    atornillada, barandal entre postes, escalera exterior a la arena y faja de tablas traslapadas bajo el faldón."""
    from kit import circulation as circ
    rw = rng(cfg["seed"] + 5151)
    w, d = cfg["w"], cfg["d"]
    yf = cfg["front_y"]
    z0 = cfg["z0"]
    y0 = -d / 2
    jx = []
    joists(shell, -w / 2 + 0.05, w / 2 - 0.05, y0 + 0.02, yf, z0 - 0.03, step=0.5, h=0.20, r=rw, xs_out=jx)
    xs = [-w / 2 + 0.08, -w / 6, w / 6, w / 2 - 0.08]
    boards_floor(shell, -w / 2, w / 2, y0, yf, z0, rw, missing=0.0, mat="wood_grey", nail_xs=jx)   # sin claros en el paso
    for x in xs:
        lumber(shell, (x, y0 + 0.08, z0 + 0.001), (x, y0 + 0.08, z_crown + 0.02), 0.12, 0.12, "wood_grey", up=(0, 1, 0), r=rw, rc=0.006,
               grain=1.0, check=1.0, step=0.4, bow=rw.uniform(-0.003, 0.003))
        for sg in (-1, 1):                                                     # ángulos de fijación al piso
            yy = y0 + 0.08 + sg * 0.06
            lbox(shell, (x - 0.035, min(yy, yy + sg * 0.005), z0), (x + 0.035, max(yy, yy + sg * 0.005), z0 + 0.09), "metal_rust",
                 r=rw, axis=2, rc=0.001, grain=0.0)
            bolt_head(shell, (x, yy + sg * 0.005, z0 + 0.055), (0, sg, 0), d=0.011, kind="carriage" if sg < 0 else "nut")
    # barandal: tramos entre postes (deja libre el arranque de la escalera en el tramo oeste)
    for i in range(len(xs) - 1):
        a, b = xs[i] + 0.06 + 0.035, xs[i + 1] - 0.06 - 0.035          # el pasamanos vuela 3 cm: no se mete en el poste
        if i == 0:
            a = a + 1.0
        det.join(circ.railing("wood", b - a, h=0.95, seed=int(r.integers(1e6)), missing=0.12, bend=0.2 if i == 2 else 0.0),
                 T(a, y0 + 0.08, z0))
    for sx in (-1, 1):
        x = sx * (w / 2 - 0.04)
        ac.rail_along(det, "wood", (x, y0 + 0.14 + 0.035), (x, yf - 0.09), z0, "-x" if sx < 0 else "+x", seed=int(r.integers(1e6)), h=0.95,
                      missing=0.1)
    st = circ.stair_straight(width=1.0, rise_total=z0, seed=cfg["seed"] + 23, kind="wood", going=0.26, broken=0.12, rail="wood", rail_side="both")
    run = (st.meta["N"] - 1) * 0.26 if hasattr(st, "meta") and "N" in st.meta else 2.6
    det.join(st, T(xs[0] + 1.06, y0 - run, 0.0) @ RZ(90))
    # el muro delantero (retranqueado) sube hasta los cabios: faja de tablas traslapadas que cierra el triángulo bajo el faldón
    zt = top(0.0, yf) - 0.18
    if zt > 0.05:
        v = 0.0
        while v < zt - 0.02:
            hb = min(0.15, zt - v)
            lumber(shell, (-w / 2 + 0.03, yf + 0.011, z_crown + v + hb / 2), (w / 2 - 0.03, yf + 0.011, z_crown + v + hb / 2), hb - 0.004,
                   0.02, "wood_grey", up=(0, -1, 0), r=rw, rc=0.003, grain=1.0, check=0.4)
            for xx in [-w / 2 + 0.3 + 0.6 * k for k in range(int(w / 0.6))]:
                nail(shell, (xx, yf + 0.0005, z_crown + v + 0.03), (0, -1, 0), r=0.0045, h=0.0024)
            v += 0.15
    return dict(posts=len(xs), stair_run=round(run, 2))


def build_gutters(cfg, roof, det, top, z_crown, yf, yc, D):
    from kit import circulation as circ
    w, d = cfg["w"], cfg["d"]
    O_ = cfg["ovh"]
    ey = D / 2 + O_
    ex = w / 2 + min(O_, 0.45)
    ze = top(0.0, yc - ey + 0.01) - 0.06
    off = 0.0865
    g = circ.gutter([Vector((-ex + 0.05, yc - ey - off, ze)), Vector((ex - 0.05, yc - ey - off, ze))], seed=cfg["seed"] + 50, outlets=[0.6],
                    dirt=True, hanger_step=0.9, fault="bent")
    roof.join(g, T(0, 0, z_crown))
    n = 0
    for tpt in (g.meta.get("outlets", []) if hasattr(g, "meta") else []):
        yw = yf - (0.052 if cfg["base"] == "slab" else 0.04)                 # con losa: libra el canto de la losa (5 cm)
        ac.downpipe_on(det, Vector(tpt) + Vector((0, 0, z_crown)), "front", yw, seed=cfg["seed"] + 60)   # fuera de sillares y cinta
        n += 1
    return n


# vanos por muro y nivel: (tipo, u_centro, ancho, alto, antepecho) — u medida mirando el muro desde afuera
SPECS = {
    "CAB_1_tablones": {
        ("front", 0): [("win", 3.4, 0.8, 1.1, 0.9), ("door", 4.9, 0.95, 2.15, 0.0), ("win", 7.6, 0.6, 0.9, 1.0)],   # puerta libre de la partición
        ("front", 1): [("win", 1.6, 0.6, 0.9, 1.0), ("win", 3.4, 0.8, 1.1, 0.9), ("win", 7.0, 0.8, 1.1, 0.9)],
        ("back", 0): [("win", 2.0, 0.8, 1.1, 0.9), ("door", 4.0, 0.9, 2.15, 0.0)],                              # al este de la escalera
        ("back", 1): [("win", 2.5, 0.8, 1.1, 0.9), ("win", 6.5, 0.8, 1.1, 0.9)],
        ("west", 0): [("door", 2.9, 0.9, 2.15, 0.0), ("win", 4.5, 0.7, 1.0, 1.0)],
        ("west", 1): [("win", 2.9, 0.7, 1.0, 1.0)],
        ("east", 0): [("win", 2.9, 0.8, 1.1, 0.9)],
        ("east", 1): [("win", 2.9, 0.8, 1.1, 0.9)],
    },
    "CAB_2_pilotes": {
        ("front", 0): [("win", 1.2, 0.8, 1.1, 0.9), ("door", 2.6, 0.9, 2.12, 0.0), ("door", 4.4, 0.9, 2.12, 0.0), ("win", 5.8, 0.8, 1.1, 0.9)],
        ("back", 0): [("win", 1.8, 0.8, 1.1, 0.9), ("win", 2.95, 0.7, 1.0, 1.0), ("win", 5.4, 0.8, 1.1, 0.9)],  # sin puerta: atrás no hay escalera
        ("west", 0): [("win", 2.4, 0.8, 1.1, 0.9)],
        ("east", 0): [("win", 1.4, 0.8, 1.1, 0.9), ("win", 3.4, 0.8, 1.1, 0.9)],
    },
    "CAB_3_ladrillo": {
        ("front", 0): [("win", 1.2, 0.8, 1.3, 0.85), ("win", 3.8, 0.8, 1.3, 0.85), ("door", 5.9, 0.95, 2.15, 0.0), ("win", 7.2, 0.7, 1.2, 0.9)],
        ("front", 1): [("win", 1.0, 0.75, 1.2, 0.85), ("win", 2.8, 0.75, 1.2, 0.85), ("win", 5.2, 0.75, 1.2, 0.85), ("win", 7.0, 0.75, 1.2, 0.85)],
        ("back", 0): [("win", 1.6, 0.8, 1.2, 0.9), ("door", 4.0, 0.9, 2.15, 0.0), ("win", 6.4, 0.8, 0.6, 1.75)],   # alta: sobre la escalera
        ("back", 1): [("win", 2.0, 0.75, 1.2, 0.85), ("win", 6.0, 0.75, 1.2, 0.85)],
        ("west", 0): [("win", 3.2, 0.8, 1.2, 0.9)],
        ("west", 1): [("win", 2.0, 0.7, 1.1, 0.9), ("win", 4.4, 0.7, 1.1, 0.9)],
        ("east", 0): [("win", 2.0, 0.8, 1.2, 0.9)],
        ("east", 1): [("win", 3.2, 0.75, 1.2, 0.85)],
    },
}
