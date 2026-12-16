"""apt_common.py — piezas compartidas por los constructores APT_B / APT_C / APT_D (APT_A conserva su código aprobado).

- panel(): muro de relleno entre las columnas de CUALQUIER línea de la malla (no solo el perímetro), con varios vanos
  posicionados por fracción del claro. Sirve para galerías (muro de los departamentos en la segunda línea), retornos y
  testeros, y para alas de un plan en L (cada ala con su propia malla).
- dress_panel(): viste los vanos de un panel con las piezas del kit según el tipo de vano.
- rail_along(): barandal entre dos puntos alineados a X o Y con el lado exterior indicado.
- stair_core(): escalera en U girada (tramos a lo largo de X o de Y) con la comprobación de huella.
"""
import math

import bpy  # noqa: F401
from mathutils import Matrix, Vector

import apt_builder as ab
from apt_builder import BEAM_D, COL, INFILL, RECESS, _T, bay_span, col_size, level_z, m_wall_x, m_wall_y
from kit.common import rng, wall_with_openings

OPENING = dict(ab.OPENING)
OPENING.update({
    # tipo: (ancho, alto, antepecho)
    "door_apt": (0.9, 2.1, 0.0), "door_service_n": (0.85, 2.1, 0.0), "hall_door": (1.2, 2.2, 0.0), "portico": (1.8, 2.4, 0.0),
    "window_narrow": (0.8, 1.6, 0.6), "window_wide": (2.0, 1.3, 0.9), "window_stair": (1.0, 0.6, 1.75),
    "door_balcony": (1.0, 2.1, 0.0), "gallery_end": None, "solid": None, "open": None,
})


def _rot_z(deg):
    return Matrix.Rotation(math.radians(deg), 4, "Z")


def line_geom(cfg, side, line):
    """Coordenadas de la línea `line` de la malla para una cara que mira hacia `side`: (coords del claro, tamaños de columna,
    coordenada de la cara exterior del relleno)."""
    xs, ys = cfg["xs"], cfg["ys"]
    if side in ("front", "back"):
        sizes = [col_size(i, line, cfg) for i in range(len(xs))]
        face = ys[line] + (-1 if side == "front" else 1) * (COL / 2 - RECESS)
        return xs, sizes, face
    sizes = [col_size(line, j, cfg) for j in range(len(ys))]
    face = xs[line] + (-1 if side == "west" else 1) * (COL / 2 - RECESS)
    return ys, sizes, face


def panel_matrix(side, a0, a1, face, z0, d=0.0):
    """Matriz local del muro (u a lo largo del claro, mirando desde afuera de izquierda a derecha; v = z; y = espesor hacia adentro)."""
    if side == "front":
        return m_wall_x(a0, face + d, z0, +1)
    if side == "back":
        return m_wall_x(a1, face - d, z0, -1)
    if side == "west":
        return m_wall_y(a1, face + d, z0, +1)
    return m_wall_y(a0, face - d, z0, -1)


def layout_openings(kinds, L, H):
    """kinds = [(tipo, fracción del claro)] -> [(tipo, (u0, u1, v0, v1))] sin traslapes (separación mínima 0,25)."""
    out = []
    last = 0.0
    for kind, frac in kinds:
        op = OPENING.get(kind)
        if op is None:
            continue
        w, h, sill = op
        w = min(w, L - 0.3)
        h = min(h, H - sill - 0.1) if sill > 0 else min(h, H - 0.05)
        u0 = min(max(frac * L - w / 2, max(0.15, last + 0.25 if out else 0.15)), L - 0.15 - w)
        if out and u0 < last + 0.12:                      # no cabe junto al anterior: se omite (avisa)
            print(f"[panel] AVISO: vano {kind} omitido (claro {L:.2f} m)", flush=True)
            continue
        out.append((kind, (round(u0, 4), round(u0 + w, 4), round(sill, 4), round(sill + h, 4))))
        last = u0 + w
    return out


def panel(cfg, mb, side, line, bay, lv, kinds, H=None, d=0.0, z0=None, mat="plaster", collect=None, tag=""):
    """Muro de relleno de la crujía `bay` sobre la línea `line` (índice de malla) en el nivel `lv`, con la cara exterior
    hacia `side`. kinds: [(tipo, fracción)]; H: alto libre (por defecto, de losa a fondo de viga); d: rehundido."""
    coords, sizes, face = line_geom(cfg, side, line)
    a0, a1 = bay_span(coords, bay, sizes)
    L = a1 - a0
    zl = level_z(cfg)
    z0 = zl[lv] if z0 is None else z0
    H = cfg["h"][lv] - BEAM_D if H is None else H
    ops = layout_openings(kinds, L, H)
    m = panel_matrix(side, a0, a1, face, z0, d)
    wall_with_openings(mb, L, H, INFILL, [o for _, o in ops], mat_out=mat, mat_in="plaster", mat_reveal="concrete", m=m)
    p = dict(side=side, line=line, bay=bay, level=lv, a0=a0, a1=a1, L=L, z0=z0, H=H, face=face, recess=d, m=m, ops=ops, tag=tag)
    if collect is not None:
        collect.append(p)
    return p


def grille_y0(win):
    """Plano de la reja (y0 de openings.security_grille) por delante del marco real de la ventana ya armada `win`: el
    marco nuevo de openings ocupa el vano desde la cara del muro; la reja (ángulo de 30 + anclas, 4,3 cm) va delante de lo
    que sobresalga del marco (sin contar el alféizar) con 3 mm de holgura (auditoría 2026-11-19: reja <-> marco)."""
    ys = [v.co.y for v in win.bm.verts if v.co.z > 0.05]
    return min(0.006, (min(ys) if ys else 0.0) - 0.046)


DOOR_KINDS = ("lobby", "portico", "lobby_door", "door_rear", "door_service", "door_service_n", "hall_door", "door_apt",
              "door_balcony")


def _keepouts(p, rect):
    """Cajas (u0, u1, v0, v1, y0, y1) del panel (u, v = plano del muro; y < 0 = hacia fuera) que lo que una ventana saca
    del muro no debe invadir: las de p['keep_out'] (barandales, postes… que pone el constructor) y la chambrana de cada
    puerta del mismo panel (8 cm alrededor del vano, hasta 9 cm fuera del paño). Ronda 6: tablas de ventanas tapiadas y
    postigos abiertos atravesaban chambranas y barandales laterales de balcón."""
    K = list(p.get("keep_out", []))
    for kind, q in p["ops"]:
        if tuple(q) != tuple(rect) and kind in DOOR_KINDS:
            K.append((q[0] - 0.08, q[1] + 0.08, q[2] - 0.01, q[3] + 0.08, -0.09, 0.02))
    return K


def _invades(win, u0, v0, K, pad=0.004):
    """True si la parte de `win` que sale del muro (y < -1 mm) cruza o queda dentro de alguna caja de K."""
    from mathutils.bvhtree import BVHTree
    bm = win.bm
    bm.verts.index_update()
    P = [Vector((u0 + v.co.x, v.co.y, v0 + v.co.z)) for v in bm.verts]
    tris = []
    for f in bm.faces:
        ix = [v.index for v in f.verts]
        if min(P[i].y for i in ix) > -0.001:
            continue
        tris += [(ix[0], ix[k], ix[k + 1]) for k in range(1, len(ix) - 1)]
    if not tris:
        return False
    tw = BVHTree.FromPolygons(P, tris, all_triangles=True)
    for (a0, a1, b0, b1, y0, y1) in K:
        a0, a1, b0, b1, y0, y1 = a0 - pad, a1 + pad, b0 - pad, b1 + pad, y0 - pad, y1 + pad
        if any(a0 < q.x < a1 and y0 < q.y < y1 and b0 < q.z < b1 for q in P if q.y < -0.001):
            return True
        C = [Vector((x, y, z)) for x in (a0, a1) for y in (y0, y1) for z in (b0, b1)]
        F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        if tw.overlap(BVHTree.FromPolygons(C, F)):
            return True
    return False


def _fit_window(p, rect, kinds, w, h, depth, seed, **kw):
    """op.window del primer tipo de `kinds` (con su semilla) que libre las cajas de _keepouts; si no, prueba otras 5
    semillas por tipo y luego el tipo siguiente. Sin cajas que invadir arma exactamente lo de siempre (misma semilla)."""
    from kit import openings as op
    K = _keepouts(p, rect)
    first = None
    for k in kinds:
        for i in range(6):
            win = op.window(k, w, h, depth, seed=seed + 7919 * i, **kw)
            if first is None:
                first = (k, win)
            if not K or not _invades(win, rect[0], rect[2], K):
                return k, win
            if not K:
                break
    return first


def dress_panel(p, details, interior, r, primary=False, depth=INFILL):
    """Coloca ventanas, puertas, cortinas metálicas, rejas y celosías en los vanos del panel. Devuelve el número de piezas."""
    from kit import openings as op
    n = 0
    for kind, (u0, u1, v0, v1) in p["ops"]:
        w, h = u1 - u0, v1 - v0
        M = p["m"] @ _T(u0, 0, v0)
        seed = int(r.integers(0, 10**6))
        if kind in ("window", "window_small", "window_wide"):
            roll = r.random()
            k = "boarded" if roll < 0.18 else ("casement" if kind == "window_small" and roll < 0.45 else "sliding")
            k, win = _fit_window(p, (u0, u1, v0, v1), (k,), w, h, depth, seed, broken=float(r.uniform(0.55, 1.0)),
                                 curtain=primary or r.random() < 0.4)
            y0 = grille_y0(win)
            details.join(win, M)
            ab.dressed_rect(p, win, u0, v0)
            if k != "boarded" and r.random() < 0.15:
                g = op.security_grille(w, h, seed=seed + 1, y0=y0)
                details.join(g, M)
                ab.dressed_rect(p, g, u0, v0)
        elif kind == "window_narrow":
            k = "boarded" if r.random() < 0.6 else "shutter"
            # postigos que no caben abiertos (barandal lateral del balcón a 8 cm del vano): se tapia la ventana
            k, win = _fit_window(p, (u0, u1, v0, v1), (k, "boarded") if k == "shutter" else (k,), w, h, depth, seed,
                                 broken=float(r.uniform(0.6, 1.0)), curtain=False)
            details.join(win, M)
            ab.dressed_rect(p, win, u0, v0)
        elif kind in ("vent", "window_stair"):
            win = op.window("casement", w, h, depth, seed=seed, broken=1.0, curtain=False)
            details.join(win, M)
            ab.dressed_rect(p, win, u0, v0)
        elif kind == "window_high":
            win = op.window("sliding", w, h, depth, seed=seed, broken=float(r.uniform(0.6, 1.0)), curtain=False)
            y0 = grille_y0(win)
            details.join(win, M)
            ab.dressed_rect(p, win, u0, v0)
            if r.random() < 0.6:
                g = op.security_grille(w, h, seed=seed + 1, y0=y0)
                details.join(g, M)
                ab.dressed_rect(p, g, u0, v0)
        elif kind == "loggia":
            details.join(op.window("sliding", w, h, depth, seed=seed, broken=float(r.uniform(0.5, 1.0)), curtain=True, sill=False), M)
        elif kind in ("lobby", "portico", "lobby_door"):
            details.join(op.door("double_glazed", w, h, depth, seed=seed, open_angle=max(58.0, float(r.uniform(15, 70)))), M)   # tope de la barra de empuje ~60°
        elif kind in ("door_rear", "door_service", "door_service_n", "hall_door"):
            details.join(op.door("metal", w, h, depth, seed=seed, open_angle=max(75.0, float(r.uniform(0, 80)))), M)
        elif kind in ("door_apt", "door_balcony"):
            if r.random() < 0.7:          # muchas hojas arrancadas: queda el vano
                details.join(op.door("flush", w, h, depth, seed=seed, open_angle=max(80.0, float(r.uniform(0, 95)))), M)
            else:                         # R-AAA (2026-11-19): sin hoja queda el marco (forro, chambranas, bisagras rotas)
                details.join(ab.door_frame_remnant(w, h, depth, seed=seed), M)
        elif kind == "shutter":
            details.join(op.rolling_shutter(w, h, seed=seed, dent=float(r.uniform(0.4, 0.9)),
                                            open_frac=float(r.choice([0.0, 0.0, 0.35]))), M)
        elif kind == "breeze":
            details.join(op.breeze_block_screen(w, h, seed=seed, pattern="cross", y0=0.025,
                                                missing=float(r.uniform(0.04, 0.12))), M)
        else:
            continue
        n += 1
    return n


def rail_along(details, kind, p0, p1, z, outside, seed, h=1.0, bend=0.0, missing=0.1):
    """Barandal recto de p0 a p1 (alineados a X o a Y) a la cota z. outside: '-y' | '+y' | '-x' | '+x' (lado exterior)."""
    from kit import circulation as circ
    (x0, y0), (x1, y1) = p0, p1
    if abs(y1 - y0) < 1e-6:
        L = abs(x1 - x0)
        if outside == "-y":
            M = _T(min(x0, x1), y0, z)
        else:
            M = _T(max(x0, x1), y0, z) @ _rot_z(180)
    else:
        L = abs(y1 - y0)
        if outside == "+x":
            M = _T(x0, min(y0, y1), z) @ _rot_z(90)
        else:
            M = _T(x0, max(y0, y1), z) @ _rot_z(-90)
    details.join(circ.railing(kind, L, h=h, seed=seed, bend=bend, missing=missing), M)
    return L


def stair_kw(cfg, lv, width, landing, gap=0.10, going=0.28, top=False):
    fh = cfg["h"][lv]
    return dict(width=width, floor_h=fh, landing_depth=landing, gap=gap, seed=cfg["seed"] * 10 + lv, broken=0.05,
                rail="tube_metal", debris=(lv == 0 or top), going=going)


def stair_core(cfg, interior, origin, axis, width, landing, levels, gap=0.10, going=0.28, limit=None):
    """Escalera en U de cada nivel de `levels` (de lv a lv+1). axis: '+x' (tramos a lo largo de +X, el ancho crece hacia +Y,
    como APT_A) o '+y' (tramos hacia +Y, el ancho crece hacia -X). origin = esquina de arranque (x, y) en planta.
    limit = (largo, ancho) disponibles: se verifica la huella."""
    from kit import circulation as circ
    zl = level_z(cfg)
    R = Matrix() if axis == "+x" else _rot_z(90)
    fps = []
    for lv in levels:
        kw = stair_kw(cfg, lv, width, landing, gap, going, top=(lv == levels[-1]))
        fp = circ.stair_u_footprint(width=width, floor_h=kw["floor_h"], landing_depth=landing, gap=gap, going=going)
        if limit is not None:
            assert fp["L"] <= limit[0] + 0.003 and fp["W"] <= limit[1] + 0.003, (lv, fp, limit)
        interior.join(circ.stair_u(**kw), _T(origin[0], origin[1], zl[lv]) @ R)
        fps.append(fp)
    return fps


def counter(n, key, k=1):
    n[key] = n.get(key, 0) + k


def cull_pred(mb, fn):
    """Quita las caras de un MB cuyo centro cumple fn(Vector) (limahoyas, chimeneas, volúmenes ocultos)."""
    import bmesh
    kill = [f for f in mb.bm.faces if fn(f.calc_center_median())]
    bmesh.ops.delete(mb.bm, geom=kill, context="FACES")
    return len(kill)


def downpipe_on(det, top, side, wall, seed, offset=0.06):
    """Bajante desde `top` (salida del canalón, mundo) hasta el suelo, pegada al muro de la fachada `side` cuya cara está en
    la coordenada `wall` (y para front/back, x para west/east). Se construye en el marco local de downpipe (muro hacia +Y)."""
    from kit import circulation as circ
    from mathutils import Vector
    R = {"front": Matrix(), "back": _rot_z(180), "west": _rot_z(-90), "east": _rot_z(90)}[side]
    Ri = R.inverted()
    tl = Ri @ Vector(top)
    wp = Vector((top[0], wall, 0.0)) if side in ("front", "back") else Vector((wall, top[1], 0.0))
    wl = Ri @ wp
    det.join(circ.downpipe(tl, Vector((tl.x, wl.y - offset, 0.05)), wall_offset=offset, seed=seed), R)


def carve_box(mb, box, margin=1e-4):
    """Corta las piezas de `mb` que entran en la caja (x0, x1, y0, y1, z0, z1) por los planos de la caja, quita lo que queda
    dentro y tapa cada corte con su cara (la pieza queda rematada contra la caja, como un cabio o un rastrel cortado contra el
    brochal de una buhardilla). Solo toca las piezas sueltas (componentes) cuya caja envolvente cruza la caja. Devuelve el
    número de caras quitadas. Ronda 6: el recorte por centro de cara dejaba rastreles y cabios largos atravesando la buhardilla."""
    import bmesh
    bm = mb.bm
    x0, x1, y0, y1, z0, z1 = box
    lay = bm.faces.layers.int.get("_carve") or bm.faces.layers.int.new("_carve")
    bm.faces.ensure_lookup_table()
    seen = set()
    n_tag = 0
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index)
                        stack.append(h)
        vs = {v for g in comp for v in g.verts}
        if (max(v.co.x for v in vs) <= x0 or min(v.co.x for v in vs) >= x1 or max(v.co.y for v in vs) <= y0 or
                min(v.co.y for v in vs) >= y1 or max(v.co.z for v in vs) <= z0 or min(v.co.z for v in vs) >= z1):
            continue
        for g in comp:
            g[lay] = 1
        n_tag += len(comp)
    if not n_tag:
        return 0
    planes = (((x0, 0, 0), (1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, 1, 0)), ((0, y1, 0), (0, 1, 0)),
              ((0, 0, z0), (0, 0, 1)), ((0, 0, z1), (0, 0, 1)))
    for co, no in planes:
        F = [f for f in bm.faces if f[lay]]
        E = list({e for f in F for e in f.edges})
        V = list({v for f in F for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=F + E + V, dist=1e-6, plane_co=Vector(co), plane_no=Vector(no))

    def inside(c):
        return x0 + margin < c.x < x1 - margin and y0 + margin < c.y < y1 - margin and z0 + margin < c.z < z1 - margin
    kill = [f for f in bm.faces if f[lay] and inside(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context="FACES")

    def on_plane(v):
        p = v.co
        return min(abs(p.x - x0), abs(p.x - x1), abs(p.y - y0), abs(p.y - y1), abs(p.z - z0), abs(p.z - z1)) < 1e-4
    rim = [e for e in bm.edges if len(e.link_faces) == 1 and e.link_faces[0][lay] and on_plane(e.verts[0]) and on_plane(e.verts[1])]
    if rim:
        res = bmesh.ops.holes_fill(bm, edges=rim, sides=0)
        for f in res.get("faces", []):
            nb = [g for e in f.edges for g in e.link_faces if g is not f]
            if nb:
                f.material_index = nb[0].material_index
                f.smooth = False
    for f in bm.faces:
        f[lay] = 0
    return len(kill)


def carve_plane(mb, co, no, margin=1e-4):
    """Corta todo `mb` por el plano (co, no) y quita lo que queda del lado -no; tapa cada corte con su cara (la pieza queda
    rematada contra el plano). Para que la cubierta de una buhardilla muera contra la teja del faldón (limahoya) sin
    atravesarla: el recorte por componentes dejaba aleros, cabios y tejas a medias dentro de la teja principal (ronda 6).
    Devuelve el número de caras quitadas."""
    import bmesh
    bm = mb.bm
    co, no = Vector(co), Vector(no).normalized()
    geom = list(bm.faces) + list(bm.edges) + list(bm.verts)
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no)
    kill = [f for f in bm.faces if (f.calc_center_median() - co).dot(no) < -margin]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    rim = [e for e in bm.edges if len(e.link_faces) == 1 and all(abs((v.co - co).dot(no)) < 1e-4 for v in e.verts)]
    if rim:
        res = bmesh.ops.holes_fill(bm, edges=rim, sides=0)
        for f in res.get("faces", []):
            nb = [g for e in f.edges for g in e.link_faces if g is not f]
            if nb:
                f.material_index = nb[0].material_index
                f.smooth = False
    return len(kill)
