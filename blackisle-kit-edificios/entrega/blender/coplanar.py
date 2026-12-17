"""Depuración de caras coplanares superpuestas (z-fighting) antes del horneado.

Si una cara F tiene delante (a menos de `tol`) otra cara G casi paralela y del mismo sentido, y G la cubre por completo
(todos los vértices de F proyectados caen dentro del polígono de G), F nunca aporta nada visible: lo que se ve es G, y en un
rasterizador las dos se pelean. Se borra F. Casos típicos: cabeza de muro bajo la losa de azotea, canto de losa contra la cara
interior del muro, tapa de un elemento metida en el plano de otro. Si G no cubre a F entera (solape parcial: la cabeza del muro
sobresale 3 cm del borde de la losa, cruces de juntas), F se hunde `push` (3 mm) dentro de su propio sólido: el escalón no se ve
y el rasterizador ya no duda (con near 0,05 m y 24 bits, la precisión de profundidad a 30 m ronda 1 mm).
El borrado nunca abre un hueco que se vea, porque G está en el mismo plano y del mismo lado.
"""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def _inside(poly, p, eps):
    """Punto 2D dentro del polígono (cruce de rayo) o a menos de eps de un lado."""
    x, y = p
    n = len(poly)
    inside = False
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
        if (x - x1 - t * dx) ** 2 + (y - y1 - t * dy) ** 2 <= eps * eps:
            return True
    return inside


def _covers(g, f, eps):
    n = g.normal
    t = n.orthogonal().normalized()
    b = n.cross(t)
    poly = [(v.co.dot(t), v.co.dot(b)) for v in g.verts]
    return all(_inside(poly, (v.co.dot(t), v.co.dot(b)), eps) for v in f.verts)


def _islands(bm, seeds):
    """Isla de cada cara semilla y caras de cada una de esas islas: por la capa "isl" (kit/orient) o, sin ella, por caras
    unidas por vértices. Devuelve ({índice de cara: isla}, {isla: [caras]})."""
    bm.faces.ensure_lookup_table()
    il = bm.faces.layers.int.get("isl")
    if il is not None:
        isl_of = {i: bm.faces[i][il] for i in seeds}
        want = set(isl_of.values())
        groups = {}
        for f in bm.faces:
            if f[il] in want:
                groups.setdefault(f[il], []).append(f)
        return isl_of, groups
    isl_of, groups, seen = {}, {}, {}
    for i in seeds:
        f0 = bm.faces[i]
        if f0.index in seen:
            isl_of[i] = seen[f0.index]
            continue
        key = ("v", i)
        stack, comp = [f0], []
        seen[f0.index] = key
        while stack:
            f = stack.pop()
            comp.append(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g.index not in seen:
                        seen[g.index] = key
                        stack.append(g)
        groups[key] = comp
        isl_of[i] = key
    return isl_of, groups


def _closed(faces, killed):
    """Pieza cerrada: ninguna cara borrada en esta pasada y cada arista la comparten exactamente dos caras de la pieza."""
    fs = set(faces)
    if any(f.index in killed for f in fs):
        return False
    for f in fs:
        for e in f.edges:
            if sum(1 for g in e.link_faces if g in fs) != 2:
                return False
    return True


def _vol(faces):
    """Volumen con signo de una pieza (m³; > 0 con las caras hacia fuera), respecto a su propio centro."""
    pts = [v.co for f in faces for v in f.verts]
    c = sum(pts, Vector()) / max(len(pts), 1)
    s = 0.0
    for f in faces:
        vs = [v.co - c for v in f.verts]
        for a, b in zip(vs[1:-1], vs[2:]):
            s += vs[0].dot(a.cross(b))
    return s / 6.0


def _behind(tree, q, n, i, maxd, step=2e-5):
    """Distancia desde `q` (sobre la cara `i`, normal `n`) hasta la primera cara de detrás que mira al lado contrario (la trasera
    de la lámina). El rayo puede chocar primero con la propia cara (un cuadrilátero algo alabeado queda a centésimas de mm del
    punto: en APT_A el costado de la condensadora devolvía la propia cara a 0,004 mm y nunca la trasera, así que se hundía los
    3 mm completos) o con caras del mismo sentido: se salta y se sigue desde el impacto. None si no hay nada hasta `maxd`."""
    o = q - n * step
    for _ in range(12):
        loc, nrm, idx, dd = tree.ray_cast(o, -n, maxd)
        if idx is None:
            return None
        d = (loc - q).dot(-n)
        if d > maxd:
            return None
        if idx != i and nrm.dot(n) < -0.3:
            return max(d, 0.0)
        o = loc - n * step
    return None


def dedupe(objs, passes=5, **kw):
    """Repite la pasada hasta que no quede nada que borrar o hundir (hundir una cara puede dejarla contra otra)."""
    tot = [0, 0.0, 0]
    for _ in range(passes):
        k, a, s = dedupe_pass(objs, **kw)
        tot = [tot[0] + k, round(tot[1] + a, 3), tot[2] + s]
        if k + s == 0:
            break
    return tuple(tot)


def dedupe_pass(objs, tol=0.0012, eps=0.0015, min_area=1e-5, push=0.003, relief=0.00025, log=print):
    """Borra de `objs` (mallas en coordenadas de mundo = locales; los objetos del kit no llevan transformación) las caras cubiertas
    por completo por otra coplanar del mismo sentido y hunde las parcialmente cubiertas. Devuelve (borradas, área borrada, hundidas).
    `relief`: separación a partir de la cual el par no es coplanar sino un relieve (letra de 0,8 mm sobre su placa): nunca se
    borra ni se hunde la cara de delante (antes se actuaba sobre la menor y las letras en relieve perdían su cara frontal)."""
    bms, trees = [], []
    for o in objs:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        bm.faces.ensure_lookup_table()
        bms.append(bm)
        trees.append(BVHTree.FromBMesh(bm))
    kill = [set() for _ in objs]
    sink = [set() for _ in objs]
    area_k = 0.0
    for k, bm in enumerate(bms):
        for f in bm.faces:
            a = f.calc_area()
            if a < min_area:
                continue
            n = f.normal
            c = f.calc_center_median()
            for j, tr in enumerate(trees):
                hit = None
                gap = 0.0
                for start, dist, off in ((c + n * 0.0005, tol + 0.0005, -0.0005), (c - n * 0.00002, tol, 0.00002)):
                    loc, nrm, idx, dd = tr.ray_cast(start, -n, dist)
                    if idx is None or (j == k and idx == f.index) or idx in kill[j]:
                        continue
                    if bms[j].faces[idx].normal.dot(n) > 0.995:
                        hit = idx
                        gap = dd + off                    # > 0: G queda detrás de F; < 0: G queda delante
                        break
                if hit is None:
                    continue
                g = bms[j].faces[hit]
                ga = g.calc_area()
                if abs(gap) > relief:
                    # caras paralelas separadas de verdad (letras, placas y relieves de 0,3 a 1,2 mm sobre su base): la de delante
                    # es la que se ve. Solo se toca la de atrás, y solo si es la menor (la base grande nunca se hunde ni se borra)
                    (fa, fk, ff), (ba_, bk, bf) = (((a, k, f), (ga, j, g)) if gap > 0 else ((ga, j, g), (a, k, f)))
                    if ba_ >= fa:
                        continue
                    (sa, sk, sf), (bk, bf) = (ba_, bk, bf), (fk, ff)
                    if sf.index in kill[sk] or sf.index in sink[sk]:
                        break
                    if _covers(bf, sf, eps):
                        kill[sk].add(sf.index)
                        area_k += sa
                    else:
                        sink[sk].add(sf.index)
                    break
                # coplanares de verdad (|separación| <= relief): se actúa sobre la menor del par (empate: decide el índice; nunca
                # las dos), la encuentre quien la encuentre: si el centro de la menor no cae sobre la mayor, solo el rayo de la
                # mayor descubre el solape
                (sa, sk, sf), (bk, bf) = ((a, k, f), (j, g)) if (a, k, f.index) < (ga, j, hit) else ((ga, j, g), (k, f))
                if sf.index in kill[sk] or sf.index in sink[sk]:
                    break
                if _covers(bf, sf, eps):
                    kill[sk].add(sf.index)
                    area_k += sa
                else:
                    sink[sk].add(sf.index)
                break
    n_k = n_s = 0
    for o, bm, ks, ss in zip(objs, bms, kill, sink):
        ss = ss - ks
        if not ks and not ss:
            bm.free()
            continue
        # hundir: cada vértice se mueve por la suma de las normales DISTINTAS de sus caras hundidas (una esquina de dos caras
        # hundidas entra en las dos direcciones; dos caras coplanares que comparten vértice no lo mueven el doble)
        # cara de una lámina más delgada que el hundimiento (placa de datos contra el costado de 1 mm de la condensadora de
        # aire en APT_C, 2026-12-17): hundida `push` atraviesa la cara trasera de la lámina y desde fuera se ve el revés de
        # esa cara (en UE, hueco). Se mide el grueso detrás de la cara (centro y esquinas) en su propia malla y se hunde a lo
        # más 0,45 de ese grueso; por debajo de 0,15 mm la cara no se hunde
        bm.faces.ensure_lookup_table()
        tree_k = BVHTree.FromBMesh(bm)
        depth = {}
        for i in ss:
            f = bm.faces[i]
            n, c = f.normal, f.calc_center_median()
            dmin = None
            for q in [c] + [v.co.lerp(c, 0.25) for v in f.verts]:
                d = _behind(tree_k, q, n, i, push / 0.45)
                if d is not None:
                    dmin = d if dmin is None else min(dmin, d)
            depth[i] = push if dmin is None else min(push, 0.45 * dmin)
        shallow = {i for i in ss if depth[i] < 0.00015}
        if shallow:
            log("coplanares en", o.name, "caras en lámina delgada sin hundir", len(shallow),
                "hundidas menos", sum(1 for i in ss if 0.00015 <= depth[i] < push))
            ss = ss - shallow
        moves = {}
        for i in ss:
            f = bm.faces[i]
            key = tuple(round(x, 3) for x in f.normal)
            for v in f.verts:
                prev = moves.setdefault(v.index, {}).get(key)
                moves[v.index][key] = (f.normal.copy(), depth[i] if prev is None else min(prev[1], depth[i]))
        bm.verts.ensure_lookup_table()
        isl_of, groups = _islands(bm, ss)
        vol0 = {g: _vol(groups[g]) for g in set(isl_of.values()) if _closed(groups[g], ks)}
        orig = {vi: bm.verts[vi].co.copy() for vi in moves}
        for vi, ns in moves.items():
            d = Vector()
            for nv, dep in ns.values():
                d += nv * dep
            bm.verts[vi].co -= d
        # pieza más delgada que el hundimiento (correas y amarres de tela de 2-3 mm contra la lona en MIL_2, 2026-12-17): al
        # hundir su cara trasera atraviesa la delantera y el sólido queda al revés (en UE, hueco). Si una pieza cerrada pierde
        # más de la mitad de su volumen, se le devuelven sus vértices y esa cara se queda coplanar (no se cuenta como hundida)
        thin = {g for g, v in vol0.items() if v > 1e-10 and _vol(groups[g]) < 0.5 * v}
        if thin:
            for g in thin:
                for f in groups[g]:
                    for v in f.verts:
                        if v.index in orig:
                            v.co = orig[v.index]
            ss = {i for i in ss if isl_of[i] not in thin}
            log("coplanares en", o.name, "piezas delgadas sin hundir", len(thin))
        if ks:
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in ks], context="FACES")
        bm.transform(o.matrix_world.inverted())
        bm.to_mesh(o.data)
        bm.free()
        n_k += len(ks)
        n_s += len(ss)
        log("coplanares en", o.name, "borradas", len(ks), "hundidas", len(ss))
    return n_k, round(area_k, 3), n_s
