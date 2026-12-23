"""par_detalle.py — segunda pasada de PAR_1: instalaciones y grietas en los muros, letreros, y lo que cae y se junta en un parque abandonado (vidrio,
aplanado, hojarasca, yerba en las juntas). Todo se coloca con rayos contra la obra: solo donde el muro o el piso es plano y está libre."""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import par_builder as P
import par_dress as D
from esc_basura import _dentro
from kit.common import rng
from kit.escuela import _Rx, _Ry, _Rz, _T

PI = math.pi
V = Vector
FL, ZP, ZC, WZ, HR = P.FL, P.ZP, P.ZC, P.WZ, P.HR


class Obra:
    """Rayos contra la estructura ya armada."""

    def __init__(s, cx):
        s.cx, s.cnt, s.T = cx, {}, []
        for g in ("Skirt", "Interior", "Shell", "Roof"):
            b = cx.mbs[g].bm
            if len(b.faces):
                b.faces.ensure_lookup_table()
                s.T.append(BVHTree.FromBMesh(b))

    def rayo(s, o, d, L):
        h = [q for q in (t.ray_cast(V(o), V(d), L) for t in s.T) if q[0] is not None]
        return min(h, key=lambda q: q[3]) if h else None

    def suelo(s, x, y, z=1.0, L=2.0):
        q = s.rayo((x, y, z), (0, 0, -1), L)
        return q[0].z if q else 0.0

    def ocupado(s, x, y, z, h=0.12):
        return any(q[2] < z + h and q[3] > z + 0.01 and _dentro(q[1], x, y) for q in s.cx.solids)

    def plano(s, M, w, d, z, abajo=True, tol=0.012, cy=-0.5, libre=True):
        """Fracción del rectángulo w x d que cae sobre la cota z y sin muebles encima. z = 0 cuenta como terreno."""
        ok = 0
        for a in np.linspace(-0.45, 0.45, 5):
            for b in np.linspace(-0.45, 0.45, 3):
                q = M @ V((a * w, (cy + b) * d, 0))
                h = s.rayo((q.x, q.y, z + (0.9 if abajo else -0.9)), (0, 0, -1 if abajo else 1), 1.6)
                zz = h[0].z if h else (0.0 if abajo else None)
                if zz is None or abs(max(zz, 0.0) - z) > tol or (abajo and libre and s.ocupado(q.x, q.y, z)):
                    continue
                ok += 1
        return ok / 15

    def muro(s, x, y, z, a, w=0.4, h=0.4, L=1.2, tol=0.004):
        """Muro plano detrás del punto (x, y, z) mirando en dirección contraria a la pieza con giro `a`. Devuelve la matriz de la pieza en la cara, o None."""
        R = _Rz(a)
        d = R.to_3x3() @ V((0, 1, 0))
        u = R.to_3x3() @ V((1, 0, 0))
        S = []
        for (i, k) in ((0, 0), (-1, -1), (1, -1), (1, 1), (-1, 1), (0, 1), (0, -1), (1, 0), (-1, 0)):
            q = s.rayo(V((x, y, z)) + u * (i * w / 2) + V((0, 0, k * h / 2)) - d * 0.05, d, L)
            if q is None:
                return None
            S.append(q[3])
        if max(S) - min(S) > tol:
            return None
        p = V((x, y, z)) + d * (min(S) - 0.05)
        return _T(p.x, p.y, p.z) @ R

    def pon(s, spec, M, g, k):
        s.cx.put(spec, s.cx.mk(spec), M, g)
        s.cx.n += 1
        s.cnt[k] = s.cnt.get(k, 0) + 1


# =========================================================================================================== muros: instalaciones y letreros
def instalaciones(cx):
    O = Obra(cx)
    r = rng(808)
    # bajadas pluviales: cruzan el alero y bajan pegadas al muro
    BJ = [(P.BX0, 18.40, -90, HR - P.SL - 0.002), (P.BX0, 28.25, -90, HR - P.SL - 0.002), (P.BX0, 38.35, -90, HR - P.SL - 0.002), (3.62, P.BY0, 0, HR - P.SL - 0.002), (10.30, P.BY1, 180, HR - P.SL - 0.002)]
    for x0, x1, y0, y1 in P.WINGS.values():
        BJ.append((x0 + 0.61, y1, 180, P.WH - 0.02))
    for k, (x, y, a, zt) in enumerate(BJ):
        O.pon(f"cc.downpipe((0,-0.142,{zt:.3f}),(0,-0.142,0.0),wall_offset=0.142,seed={k % 2 + 1},mat='metal_paint',fault='{('none', 'missing', 'none')[k % 3]}')", _T(x, y, 0) @ _Rz(a), "Shell", "bajadas")
    # acometida: medidor y tubería al norte del edificio y en el cuarto de munición
    for (x, y, z, a, sd) in ((8.6, P.BY1 + 0.6, 1.25, 180, 1), (P.WINGS["municion"][1] + 0.6, 54.45, 1.25, 90, 2)):
        M = O.muro(x, y, z + 0.25, a, 0.36, 0.50)
        if M:
            Mz = M @ _T(0, 0, -0.25)
            O.pon(f"sv.meter_box({sd},True)", Mz, "Shell", "medidores")
            O.pon(f"sv.conduit([(0,0,0),(0,0,{(1.05, 0.95)[sd - 1]}),({(-1.15, 0.9)[sd - 1]},0,{(1.05, 0.95)[sd - 1]})],{sd})", Mz @ _T(0, 0, 0.64), "Shell", "tuberías")
    # tubería vista por dentro: del apagador junto a cada puerta al techo y a lo largo del muro
    for k, (y, d0, d1) in enumerate(((15.98, 1.3, -1.55), (22.00, 2.2, -2.2), (32.26, 1.2, -1.9), (35.98, 1.4, -2.2), (41.10, 1.25, -2.1))):
        M = O.muro(P.BX1 - 0.8, y, FL + 1.35, 90 + 180, 0.10, 0.10)
        if M:
            O.pon(f"sv.conduit([(0,0,0),(0,0,1.28),({d0},0,1.28)],{k + 3})", _T(P.BX1 - 0.15, y, FL + 1.25) @ _Rz(-90), "Interior", "tuberías")
            O.pon(f"sv.conduit([(0,0,0),({d1},0,0)],{k + 9})", _T(P.BX1 - 0.15, y, FL + 2.53) @ _Rz(-90), "Interior", "tuberías") if k % 2 == 0 else None
    # arbotantes rotos
    for k, (x, y, z, a) in enumerate(((P.BX1 + 0.6, 24.15, 2.35, 90), (P.BX1 + 0.6, 38.85, 2.45, 90), (7.0, P.BY0 - 0.6, 2.72, 0), (6.6, P.BY1 + 0.6, 2.62, 180), (P.BX0 - 0.6, 26.0, 2.75, -90), (P.BX0 - 0.6, 41.2, 2.80, -90),
                                      (24.1, 52.9, 2.86, 0), (41.3, 52.9, 2.86, 0), (43.9, 59.6, 2.6, 180))):
        M = O.muro(x, y, z, a, 0.26, 0.26)
        if M:
            O.pon(f"sv.light_fixture('{('wall', 'bracket')[k in (2, 4)]}',{k % 3 + 1})", M, "Shell", "arbotantes")
    # rejillas de ventilación
    for k, (x, y, z, a) in enumerate(((5.9, P.BY1 + 0.6, 2.55, 180), (7.6, P.BY1 + 0.6, 2.55, 180), (P.BX0 - 0.6, 30.1, 2.72, -90), (P.BX0 - 0.6, 33.2, 2.72, -90), (P.BX0 - 0.6, 35.6, 0.52, -90), (22.4, 59.6, 2.55, 180), (24.9, 59.6, 2.55, 180),
                                      (41.6, 59.6, 2.55, 180), (45.6, 58.0, 0.72, 90), (20.4, 54.6, 0.72, -90))):
        M = O.muro(x, y, z, a, 0.44, 0.32)
        if M:
            O.pon(f"pp.rejilla(0.42,0.30,{k % 3})", M, "Shell", "rejillas")
    # letreros del parque
    L = [((("RESTROOMS", 0.13),), 1.10, 0.26, "sign_green", P.BX1 + 0.6, 40.9, FL + 2.30, 90), ((("SNACK BAR", 0.15),), 1.50, 0.26, "sign_red", P.PX1 + 0.6, 31.5, P.HP - P.PBM + 0.02, 90),
         ((("PARK OFFICE", 0.10),), 1.00, 0.22, "sign_green", P.BX1 + 0.6, 15.30, FL + 2.24, 90), ((("STORAGE", 0.075), ("STAFF ONLY", 0.05)), 0.60, 0.24, "sign_white", P.BX1 + 0.6, 36.05, FL + 1.75, 90),
         ((("NO SMOKING", 0.055),), 0.52, 0.14, "sign_white", 41.15, 52.9, 1.50, 0),
         ((("DRESSING ROOM", 0.075),), 0.90, 0.18, "sign_green", 21.72, 52.9, 1.80, 0), ((("STAGE EQUIPMENT", 0.07), ("KEEP CLEAR", 0.05)), 0.95, 0.24, "sign_white", 41.15, 52.9, 1.75, 0)]
    for (lin, w, h, bg, x, y, z, a) in L:
        M = O.muro(x, y, z + h / 2, a, w, h, tol=0.03)
        if M:
            fg = {"sign_white": "sign_red"}.get(bg, "sign_white")
            O.pon(f"pp.letrero({lin!r},{w},{h},{len(lin[0][0]) % 5},'{bg}','{fg}',0,2.15,{1 + len(lin[0][0]) % 3})", M @ _T(0, 0, -h / 2), "Shell", "letreros")
        else:
            cx.warn.append(f"LETRERO {lin[0][0]} sin muro plano")
    z = D.campo(cx, "letreros", 0.0, "Furniture")
    R1 = (("CITY PARK", 0.10), ("OPEN DAWN TO DUSK", 0.052), ("NO GLASS BOTTLES", 0.052), ("KEEP PETS ON LEASH", 0.052), ("NO OPEN FIRES", 0.052), ("NO OVERNIGHT CAMPING", 0.052))
    R2 = (("PLAYGROUND", 0.09), ("AGES 5 TO 12", 0.055), ("ADULT SUPERVISION", 0.05), ("REQUIRED", 0.05))
    R3 = (("COURT RULES", 0.09), ("RUBBER SOLES ONLY", 0.05), ("NO BIKES OR SKATES", 0.05), ("LIGHTS OUT AT 10 PM", 0.05))
    R4 = (("COMMUNITY", 0.08), ("GARDEN", 0.10), ("PLEASE CLOSE GATE", 0.045))
    for (lin, w, h, sd, x, y, a, zz, bg) in ((R1, 0.80, 0.80, 1, 30.6, 7.2, 12, ZP, "sign_green"), (R2, 0.75, 0.62, 2, 52.6, 9.6, -80, 0.0, "sign_blue"), (R3, 0.75, 0.62, 3, 51.35, 40.95, -84, 0.0, "sign_green"),
                                             (R4, 0.72, 0.55, 4, 12.05, 46.9, 8, 0.0, "sign_green")):
        z.p(f"pp.letrero({lin!r},{w},{h},{sd},'{bg}','sign_white',2,2.1,{sd + 1})", x, y, a, zz)
    # grietas del aplanado
    n = 0
    F = [(P.BX0 - 0.6, -90, P.BY0 + 0.6, P.BY1 - 0.6, 2.95, "x"), (P.BX1 + 0.6, 90, P.BY0 + 0.6, P.BY1 - 0.6, 2.85, "x"), (P.BY1 + 0.6, 180, 3.6, 10.6, 2.9, "y"), (P.BY0 - 0.6, 0, 3.6, 10.6, 2.9, "y")]
    for (x0, x1, y0, y1) in P.WINGS.values():
        F += [(y0 - 0.6, 0, x0 + 0.5, x1 - 0.5, 2.9, "y"), (y1 + 0.6, 180, x0 + 0.5, x1 - 0.5, 2.9, "y")]
    F += [(P.WINGS["jefe"][0] - 0.6, -90, 54.2, 58.5, 2.9, "x"), (P.WINGS["municion"][1] + 0.6, 90, 54.2, 58.5, 2.9, "x")]
    for (c, a, q0, q1, zt, eje) in F:
        for _ in range(max(2, int((q1 - q0) / 2.6))):
            q, zz = r.uniform(q0, q1), r.uniform(1.2, zt)
            sd = int(r.integers(6))
            x, y = (c, q) if eje == "x" else (q, c)
            M = O.muro(x, y, zz - 0.45, a, 0.36, 0.95, tol=0.003)
            if M:
                O.pon(f"pp.grieta(1.0,{sd},'{'wall_cream' if zz > 1.75 or eje == 'y' and c > 50 else 'wall_brick'}')", M @ _T(0, -0.0004, 0.45), "Shell", "grietas")
                n += 1
    for nm, (y0, y1) in D.RM.items():                         # y por dentro
        for k in range(3 if y1 - y0 > 6 else 2):
            x, zz = r.uniform(3.8, 10.2), r.uniform(1.9, 2.9)
            s = k % 2
            M = O.muro(x, (y0 + 0.7) if s else (y1 - 0.7), FL + zz - 0.4, 180 if s else 0, 0.30, 0.80, tol=0.003)
            if M:
                O.pon(f"pp.grieta(1.0,{int(r.integers(6))},'wall_cream')", M @ _T(0, -0.0004, 0.4), "Interior", "grietas")
    print("   instalaciones:", O.cnt, flush=True)


# =========================================================================================================== cancha, plaza y azotea
def rincones(cx):
    c = D.campo(cx, "cancha (detalle)", ZC, "Camp")
    c.p("pp.autopartes(1)", 63.6, 41.3, 78)
    c.p("pp.pesas(1)", 55.7, 32.0, 24)
    c.p("pp.costal_box(1)", 58.0, 30.62, 15, 3.02, solid=False)
    c.p("st.jug()", 56.9, 33.1)
    c.p("tire_stack(1,2)", 54.0, 30.3)
    c.p("st.wood_crate(seed=3)", 62.0, 44.0, 20)
    c.p("fa.bucket(seed=2)", 65.6, 39.6)
    c.trash(63.0, 44.2, 5, 4)
    c.trash(57.6, 32.6, 4, 2)
    c.trash(64.0, 36.6, 6, 5)
    O = Obra(cx)
    p = D.campo(cx, "registros", 0.0, "Shell")
    for k, (x, y, z) in enumerate(((18.6, 13.1, ZP), (42.6, 34.6, ZP), (24.5, 35.4, ZP), (55.0, 51.6, ZC), (48.4, 13.3, ZP))):
        if O.plano(_T(x, y, z), 0.8, 0.8, z, tol=0.02, cy=0.0) > 0.7:
            p.p(f"pp.registro(0.31,{k})", x, y, 37 * k, O.suelo(x, y) + 0.001, solid=False)
    h = D.campo(cx, "manguera", 0.0, "Camp")
    h.p("pp.manguera(1)", 12.9, 55.3, 20, 0.0, solid=False)
    # azotea del edificio: respiraderos, más parches, cable de los paneles al tablero y lo que arrastró el viento
    a = D.Zone(cx, "azotea (detalle)", _T(0, 0, HR), group="Roof")
    for k, (x, y) in enumerate(((9.4, 41.2), (9.4, 42.6), (4.4, 40.2))):
        a.raw(lambda t, x=x, y=y, k=k: (D.em.pipe(t, [(x, y, -0.01), (x, y, 0.52 + 0.08 * k)], 0.055, "metal_rust", 0.0, 32),
                                        D.ec.lathe(t, [(0.15, 0.0), (0.148, 0.006), (0.080, 0.022), (0.060, 0.075), (0.056, 0.080)], "rubber", _T(x, y, 0.0), 40),
                                        D.ec.lathe(t, [(0.0, 0.10), (0.030, 0.092), (0.100, 0.040), (0.112, 0.030), (0.112, 0.026), (0.098, 0.034), (0.0, 0.088)], "metal_rust", _T(x, y, 0.52 + 0.08 * k), 40)))
        cx.solids.append(("azotea/respiradero", [(x - 0.12, y - 0.12), (x + 0.12, y - 0.12), (x + 0.12, y + 0.12), (x - 0.12, y + 0.12)], HR, HR + 0.7))
    for k, (x, y, g) in enumerate(((7.4, 27.8, 100), (4.6, 28.6, 5), (6.0, 37.0, 60), (9.0, 32.0, 15), (4.8, 42.0, 85))):
        a.p(f"er.felt_patch(2.4,1.0,{k % 3})", x, y, g, 0.0, solid=False)
    a.p("ut.cable_run([(7.2,23.4,0.03),(7.8,20.0,0.02),(8.3,17.2,0.02),(8.05,15.6,0.03)],3,0.0,41,hook=False)", 0, 0, 0, solid=False)
    a.p("tire_stack(1,2)", 8.9, 36.6)
    a.p("fa.pallet(seed=2)", 6.6, 33.8, 14)
    a.p("plank_pile(2.6,9,2)", 5.0, 30.6, 84)
    a.trash(6.8, 40.6, 5, 5)
    a.trash(8.6, 28.6, 4, 4)


# =========================================================================================================== lo que cae y se junta
def basura(cx):
    O = Obra(cx)
    rr = rng(4343)
    # 1. vidrio al pie de las ventanas rotas, por dentro y por fuera
    for i, o in enumerate(P.OPS):
        if o["code"] not in ("W", "H"):
            continue
        u0, u1, v0, v1 = o["op"]
        w = u1 - u0
        ala = o["nm"] in P.WINGS
        t = 0.18 if ala else 0.15
        zi = WZ if ala else FL
        q = o["M"] @ _T((u0 + u1) / 2, t + 0.012, 0)
        Mi = Matrix.Translation((q.translation.x, q.translation.y, zi)) @ q.to_3x3().to_4x4() @ _Rz(180)
        sp = f"eb.glass_fall({2.4 if w > 1.8 else 1.1},{74 if w > 1.8 else 34},{i % 4})"
        if O.plano(Mi, w * 0.9, 0.7, zi) > 0.5:
            O.pon(sp, Mi, "Furniture", "vidrio")
        q = o["M"] @ _T((u0 + u1) / 2, -0.012, 0)
        ze = FL if o["side"] == "e" and not ala else 0.0
        Me = Matrix.Translation((q.translation.x, q.translation.y, ze)) @ q.to_3x3().to_4x4()
        if i % 2 == 0 and O.plano(Me, w * 0.9, 0.7, ze) > 0.5:
            O.pon(f"eb.glass_fall({2.4 if w > 1.8 else 1.1},{74 if w > 1.8 else 34},{(i + 1) % 4})", Me, "Damage", "vidrio")
    # 2. cascotes al pie de cada desconchón
    for k, q in enumerate(P.BARE):
        c = q["M"] @ V(((q["u0"] + q["u1"]) / 2, 0, 0))
        out = q["M"].to_3x3() @ V((0, -1, 0))
        z = O.suelo(c.x + out.x * 0.25, c.y + out.y * 0.25, 1.0)
        M = _T(c.x + out.x * 0.02, c.y + out.y * 0.02, z) @ _Rz(math.degrees(math.atan2(out.x, -out.y)))
        if O.plano(M, 1.0, 0.45, z, tol=0.02) > 0.6:
            alto = (q["v0"] + q["z0"]) > 0.9
            O.pon(f"er.plaster_crumbs({1.2 if alto else 1.7},{0.8 if alto else 0.5},{26 if alto else 40},{k % 3 + 3 * alto},'{'wall_cream' if alto else 'wall_brick'}')", M, "Damage", "cascotes")
    # 3. aplanado caído de los plafones, con su cascote abajo
    luz = [(M.translation.x, M.translation.y) for (key, M, _) in cx.place if "fluorescent" in str(key)] + [(q[0], q[1]) for q in P.LIGHTS]
    CU = [(3.3, a, 10.7, b, HR - P.SL, FL, "Interior") for (a, b) in D.RM.values()] + [(3.3, 19.2, 10.7, 28.8, HR - P.SL, FL, "Interior")] + \
         [(11.2, a, 13.5, b, P.HP - P.PSL, FL, "Interior") for (a, b) in ((14.4, 18.8), (19.2, 23.8), (29.2, 33.8), (34.2, 38.8), (39.2, 43.6))] + [(x0 + 0.3, y0 + 0.3, x1 - 0.3, y1 - 0.3, P.WH - 0.14, WZ, "Interior") for (x0, x1, y0, y1) in P.WINGS.values()]
    H = []
    for (x0, y0, x1, y1, zc, zf, g) in CU:
        for _ in range(90):
            R = float(rr.choice([0.38, 0.55, 0.72] if min(x1 - x0, y1 - y0) > 3 else [0.34, 0.46]))
            if min(x1 - x0, y1 - y0) < 2.4 * R + 0.1:
                continue
            x, y, a = rr.uniform(x0 + 1.2 * R, x1 - 1.2 * R), rr.uniform(y0 + 1.2 * R, y1 - 1.2 * R), float(rr.uniform(0, 360))
            M = _T(x, y, zc) @ _Rz(a)
            if O.plano(M, 2.7 * R, 2.7 * R, zc, abajo=False, tol=0.004, cy=0.0) < 1 or any(math.hypot(x - f[0], y - f[1]) < 1.4 * R + 0.55 for f in luz) or any(math.hypot(x - q[0], y - q[1]) < 2.6 for q in H):
                continue
            O.pon(f"eb.ceiling_spall({R},{len(H) % 5})", M, g, "plafón")
            H.append((x, y))
            Mf = _T(x, y, zf) @ _Rz(a + 40)
            if O.plano(Mf, 1.6 * R, 1.6 * R, zf, cy=0.0) > 0.55:
                O.pon(f"er.plaster_crumbs({2.2 * R:.2f},{1.6 * R:.2f},{int(52 * R + 8)},{len(H) % 4},'wall_cream',free=True)", Mf, "Furniture", "cascotes")
            break
    # 4. hojarasca contra muros, brocales y guarniciones
    L = []
    for y in np.arange(15.2, 43.5, 2.9):
        L += [(P.BX1 + 0.7, y + rr.uniform(-0.8, 0.8), 90, FL), (P.BX0 - 0.7, y + rr.uniform(-0.9, 0.9), -90, 0.0), (P.BX0 + 0.8, y + rr.uniform(-1, 1), 90, HR), (P.BX1 - 0.8, y + 1.2 + rr.uniform(-1, 1), -90, HR)]
    for x in np.arange(4.4, 10.4, 2.4):
        L += [(x, P.BY0 - 0.7, 0, 0.0), (x, P.BY1 + 0.7, 180, 0.0)]
    for x0, x1, y0, y1 in P.WINGS.values():
        L += [((x0 + x1) / 2 + 0.6 * k, y0 - 0.7, 0, 0.0) for k in (-2.4, 2.4)] + [((x0 + x1) / 2 + 1.5 * k, y1 + 0.7, 180, 0.0) for k in (-1, 1)] + [(x0 - 0.7, y0 + 2.0, -90, 0.0), (x1 + 0.7, y0 + 3.6, 90, 0.0)]
    for k in range(8):                                        # basamento del quiosco
        a = PI / 4 * k + PI / 8
        L.append((P.QX + 5.3 * math.cos(a), P.QY + 5.3 * math.sin(a), 90 + math.degrees(a), ZP)) if k % 4 != 1 else None
        L.append((P.QX + 3.5 * math.cos(a + 0.2), P.QY + 3.5 * math.sin(a + 0.2), 90 + math.degrees(a) + 180, P.QZ))
    for a in np.arange(238, 303, 9.0):                        # escalones de las gradas: contra el peralte de atrás
        for f in range(P.GN - 1):
            if rr.random() < 0.42:
                R = P.GR0 + P.GDR * (f + 0.45)
                q = math.radians(a + rr.uniform(-3, 3))
                L.append((P.GC[0] + R * math.cos(q), P.GC[1] + R * math.sin(q), math.degrees(q) - 90, P.GDZ * (f + 1)))
    for (nm, (p, q, n)) in P.LADOS.items():                   # al pie de la barda, por dentro
        p, q = V(p), V(q)
        u = (q - p).normalized()
        o = V((-u.y, u.x))
        for s in np.arange(2.0, (q - p).length - 1.5, 3.2):
            c = p + u * (s + rr.uniform(-1, 1)) + o * 0.75
            L.append((c.x, c.y, math.degrees(math.atan2(u.y, u.x)) + 180, 0.0))
    for i, x in enumerate(np.arange(27.5, 39.0, 2.6)):        # frente del escenario y rincón del fondo
        L += [(x, P.frente(x) - 0.75, 0, O.suelo(x, P.frente(x) - 0.75)), (x, 55.0, 0, P.SZ)]
    for a in (14, 27, 41, 56, 71, 109, 124, 139, 153, 166):  # andén de atrás del cascarón
        R, q = P.SR + P.ST + 0.75, math.radians(a)
        L.append((P.SX + R * math.cos(q), P.SY + R * math.sin(q), a + 90, P.SZ))
    for (i, j) in P.ARRIATES:
        x0, y0, x1, y1 = P.arriate(i, j)
        L += [((x0 + x1) / 2, y0 + 0.75, 180, 0.0), (x0 + 0.75, (y0 + y1) / 2, -90 + 180, 0.0), ((x0 + x1) / 2, y0 - 0.6, 0, ZP), (x1 + 0.6, (y0 + y1) / 2, 90, ZP)]
    for i, (x, y, a, z) in enumerate(L):
        M0 = _T(x, y, z) @ _Rz(a)
        d = M0.to_3x3() @ V((0, 1, 0))
        h = O.rayo(M0.translation + V((0, 0, 0.11)), d, 1.5)
        if h is None or rr.random() > 0.84:
            continue
        M = _T(h[0].x, h[0].y, z) @ _Rz(a)
        if O.plano(M @ _T(0, -0.03, 0), 0.9, 0.4, z, tol=0.02) > 0.55:
            O.pon(f"eb.leaf_drift({(1.3, 1.9)[i % 2]},{(0.42, 0.6)[i % 2]},{(70, 120)[i % 2]},{i % 5})", M, "Roof" if z == HR else "Damage", "hojas")
    T = [(q[1], q[2]) for q in [(0, 7.4, 9.0), (0, 48.0, 47.0), (0, 62.6, 26.7), (0, 17.0, 43.2), (0, 52.9, 3.2), (0, 49.0, 56.6), (0, 19.8, 49.6)]] + [((P.arriate(i, j)[0] + P.arriate(i, j)[2]) / 2, (P.arriate(i, j)[1] + P.arriate(i, j)[3]) / 2) for (i, j) in P.ARRIATES]
    for k in range(130):                                      # regadas: bajo los árboles y por la plaza, la cancha y el escenario
        if k % 2:
            t = T[int(rr.integers(len(T)))]
            a, R = rr.uniform(0, 2 * PI), 0.9 + 2.6 * rr.random()
            x, y = t[0] + R * math.cos(a), t[1] + R * math.sin(a)
        else:
            x, y = [(rr.uniform(15, 49), rr.uniform(9, 38)), (rr.uniform(27, 50), rr.uniform(4.3, 8.2)), (rr.uniform(53, 69), rr.uniform(29, 58)), (rr.uniform(28.5, 37.5), rr.uniform(51.6, 56)), (rr.uniform(11.6, 13.2), rr.uniform(15, 43))][(k // 2) % 5]
        z = O.suelo(x, y, 2.0, 3.0)
        M = _T(x, y, z) @ _Rz(rr.uniform(0, 360))
        if z < P.SZ + 0.02 and O.plano(M, 1.5, 1.3, z, tol=0.02, cy=0.0) > 0.7:
            O.pon(f"eb.leaf_drift(2.2,1.6,34,{5 + k % 3},wall=False)", M, "Damage", "hojas")
    # 5. yerba en las juntas, en los cruces de tableros, al pie de los muros y donde falta adoquín
    Y = []
    for i in range(1, 12):
        for j in range(1, 10):
            Y += [(P.PLAZA_X[i] + rr.normal(0, 0.02), P.PLAZA_Y[j] + rr.normal(0, 0.02), 0.0, 0.62), (P.PLAZA_X[i], P.PLAZA_Y[j] + rr.uniform(0.4, 2.6), 90.0, 0.42), (P.PLAZA_X[i] + rr.uniform(0.4, 2.6), P.PLAZA_Y[j], 0.0, 0.42)]
    x0, y0, x1, y1 = P.COURT
    for i in range(0, 4):
        for j in range(0, 7):
            Y += [(x0 + (x1 - x0) * i / 3, y0 + (y1 - y0) * j / 6, 0.0, 0.7), (x0 + (x1 - x0) * i / 3, y0 + (y1 - y0) * (j + rr.uniform(0.15, 0.85)) / 6, 90.0, 0.65), (x0 + (x1 - x0) * (i + rr.uniform(0.15, 0.85)) / 3, y0 + (y1 - y0) * j / 6, 0.0, 0.55)]
    for _ in range(46):
        Y.append((rr.uniform(26.3, 51.0), rr.uniform(4.2, 8.3), rr.uniform(0, 180), 0.6))
    for y in np.arange(14.6, 44.0, 0.9):
        Y.append((P.BX0 - 0.03, y + rr.uniform(-0.4, 0.4), 90.0, 0.6))
    for x in np.arange(3.2, 11.0, 0.8):
        Y += [(x + rr.uniform(-0.3, 0.3), P.BY1 + 0.03, 0.0, 0.7), (x + rr.uniform(-0.3, 0.3), P.BY0 - 0.03, 0.0, 0.6)]
    for (a0, a1, b0, b1) in P.WINGS.values():
        for x in np.arange(a0 + 0.2, a1, 0.8):
            Y.append((x + rr.uniform(-0.3, 0.3), b1 + 0.065, 0.0, 0.7))
        for y in np.arange(b0 + 0.3, b1, 0.9):
            Y.append((a0 - 0.065 if a0 < 30 else a1 + 0.065, y + rr.uniform(-0.3, 0.3), 90.0, 0.65))
    for (nm, (p, q, n)) in P.LADOS.items():
        p, q = V(p), V(q)
        u = (q - p).normalized()
        o = V((-u.y, u.x))
        for s in np.arange(1.0, (q - p).length - 1.0, 1.5):
            c = p + u * (s + rr.uniform(-0.6, 0.6)) + o * (P.MU / 2 + 0.05) * (1 if rr.random() < 0.6 else -1)
            Y.append((c.x, c.y, math.degrees(math.atan2(u.y, u.x)), 0.6))
    for (i, j) in P.ARRIATES:
        x0, y0, x1, y1 = P.arriate(i, j)
        Y += [(rr.uniform(x0 + 0.3, x1 - 0.3), rr.uniform(y0 + 0.3, y1 - 0.3), rr.uniform(0, 180), 0.9) for _ in range(12)]
    for i, (x, y, a, pr) in enumerate(Y):
        if rr.random() > pr or O.ocupado(x, y, 0.03, 0.25):
            continue
        if any(b[1] - 0.05 < x < b[3] + 0.05 and b[2] - 0.05 < y < b[4] + 0.05 and b[5] < 0.3 for b in D.KEEP) and rr.random() < 0.6:
            continue
        z = O.suelo(x, y, 1.0)
        if z > 0.13:
            continue
        v = i % 8
        O.pon(f"ep.weed({v},{(26, 34, 44, 20, 38, 30, 52, 24)[v]},{(0.13, 0.20, 0.26, 0.10, 0.17, 0.30, 0.22, 0.15)[v]},{(0.35, 0.6, 0.45, 0.8, 0.5, 0.7, 0.4, 0.55)[v]},{(0.04, 0.06, 0.05, 0.05, 0.09, 0.05, 0.07, 0.10)[v]})",
              _T(x, y, z - (0.004 if z > 0.02 else 0.0)) @ _Rz(a), "Damage", "yerba")
    print("   basura:", O.cnt, flush=True)


PASE = [instalaciones, rincones, basura]
