"""Orientación de caras por isla (sentido de los vértices) y su verificación.

Causa raíz (2026-12-17): `MB.finish` corría `bmesh.ops.recalc_face_normals` sobre la malla ENTERA del grupo (los grupos de
los modelos se cierran con merge=0, sin soldar). Esa función agrupa las caras unidas por aristas de dos caras y a cada grupo le
decide el sentido con una heurística ("el vértice más lejano del centro del grupo debe mirar hacia fuera") que solo es fiable en
un sólido cerrado: en un grupo abierto o plano (hoja, forro, letrero, pieza recortada, muro con hueco) el producto punto sale
~0 y el signo es arbitrario. Y muchos muros no eran sólidos cerrados: `wall_with_openings` armaba las tapas, cabezas y mochetas
al revés que las caras del muro y, al bolearle los cantos de los vanos con ese sentido incoherente, el bisel dejaba agujeros;
el muro quedaba como grupo abierto y la heurística lo volteaba entero o por tramos (muros de HOS_1, APT_*, GRA_1 al revés en
el kit del 16-dic). En Unreal (material de una cara) eso es un hueco, y en el horneado `lookdev.split_exterior` toma esas
caras por interiores y les quita el atlas.

Aquí:
- `orient_bmesh(bm)`: se corre en `MB.finish` antes de soldar (si se suelda), con cada pieza (isla por vértices) aislada. Isla cerrada y balanceada (cada arista la
  recorren tantas caras en un sentido como en el otro) -> se orienta por su volumen con signo (> 0 = hacia fuera). Si no está
  balanceada se recalcula SOLO esa isla (aislada, la heurística sí acierta con un sólido) y, si cierra, se orienta por volumen.
  Si sigue abierta (hoja, forro, letrero, caja sin tapa), cada grupo de caras unidas por aristas de dos caras toma el sentido
  que el constructor le dio a la mayor parte de su área: en una hoja el recálculo no tiene con qué decidir y el constructor sí
  sabía hacia dónde miraba. Cada cara se marca con el número de su isla (atributo de cara "isl"), que sobrevive a la soldadura,
  a las uniones del horneado y al split, para poder verificar después.
- `orient_welded(bm)`: se corre DESPUÉS de soldar, solo en los MB que se cierran con merge > 0. Piezas hechas de caras sueltas (`mb.poly` cara por cara: capuchas de
  lámina, costados de dos caras con su canto) solo cierran al soldarse; cada grupo de caras unidas por aristas de dos caras
  en el que TODA arista tiene exactamente dos caras es un sólido cerrado: si sus caras no concuerdan se recalcula solo ese
  grupo (cerrado, la heurística acierta) y si su volumen es negativo se voltea entero.
- `analyze(me)` / `summary(me)` / `report(objs)`: verificación. Agrupa las caras por "isl" (o, sin el atributo, por vértices
  compartidos); cuenta islas cerradas con volumen negativo (deben ser 0), islas abiertas y "costuras" (aristas de dos caras de
  la misma isla recorridas en el mismo sentido: una cara volteada respecto a su vecina); además, en la malla tal como está,
  los grupos cerrados por aristas de dos caras al revés o incoherentes. Límite: una pieza abierta conserva el sentido que le dio
  su constructor; si el constructor la arma al revés (capucha de COM_1, forro del techo de MIL_1) hay que corregirlo allí.
"""
import bmesh
import bpy
import numpy as np

VOL_EPS = 1e-10         # m³ (0,1 cm³): por debajo la isla es plana (hoja doble) y no se decide por volumen
LAYER = "isl"
_NEXT = [1]             # contador global de islas: las uniones del horneado no mezclan números


def _arrays(me):
    nv, npoly = len(me.vertices), len(me.polygons)
    co = np.zeros(nv * 3, dtype=np.float64)
    me.vertices.foreach_get("co", co)
    ls = np.zeros(npoly, dtype=np.int64)
    lt = np.zeros(npoly, dtype=np.int64)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    cv = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", cv)
    return co.reshape(-1, 3), ls, lt, cv


def _components(n, a, b):
    """Componentes conexas de un grafo de n nodos con aristas (a, b): etiqueta = menor índice de la componente."""
    lab = np.arange(n, dtype=np.int64)
    if len(a) == 0:
        return lab
    while True:
        la, lb = lab[a], lab[b]
        m = np.minimum(la, lb)
        np.minimum.at(lab, la, m)
        np.minimum.at(lab, lb, m)
        while True:
            nl = lab[lab]
            if np.array_equal(nl, lab):
                break
            lab = nl
        if np.array_equal(lab[a], lab[b]):
            return lab


def _vertex_labels(me):
    """Isla de cada cara por vértices compartidos."""
    co, ls, lt, cv = _arrays(me)
    nxt = np.arange(len(cv)) + 1
    nxt[ls + lt - 1] = ls
    vl = _components(len(co), cv, cv[nxt])
    return vl[cv[ls]]


def face_islands(me):
    """Isla de cada cara: el atributo "isl" donde lo hay (> 0); el resto, por vértices compartidos (en negativo)."""
    npoly = len(me.polygons)
    at = me.attributes.get(LAYER)
    lab = np.zeros(npoly, dtype=np.int64)
    if at is not None and at.domain == "FACE" and at.data_type == "INT":
        tmp = np.zeros(npoly, dtype=np.int32)
        at.data.foreach_get("value", tmp)
        lab[:] = tmp
    miss = lab <= 0
    if miss.any():
        lab[miss] = -1 - _vertex_labels(me)[miss]
    return lab


def analyze(me, labels=None):
    """Islas de la malla `me`. `labels`: isla de cada cara (por omisión, face_islands). Devuelve un dict con, por isla:
    closed (balanceada), vol (volumen con signo, m³), area (m²), seam (costuras), nf (caras); y por cara: face_isl (índice de
    isla 0..n-1), face_area, tri_n (normal de área)."""
    co, ls, lt, cv = _arrays(me)
    npoly = len(ls)
    if npoly == 0:
        return None
    labels = face_islands(me) if labels is None else labels
    isl_ids, face_isl = np.unique(labels, return_inverse=True)
    face_isl = face_isl.ravel()
    ni = len(isl_ids)
    nxt = np.arange(len(cv)) + 1
    nxt[ls + lt - 1] = ls
    lp = np.repeat(np.arange(npoly), lt)
    va, vb = cv, cv[nxt]
    P = co - (co.mean(axis=0) if len(co) else 0.0)
    first = cv[np.repeat(ls, lt)]
    p0, p1, p2 = P[first], P[va], P[vb]
    cr = np.cross(p1 - p0, p2 - p0)
    tri_n = np.zeros((npoly, 3))
    np.add.at(tri_n, lp, cr)                    # 2 x normal de área de la cara (abanico)
    vol_c = np.einsum("ij,ij->i", p0, np.cross(p1, p2)) / 6.0
    face_vol = np.bincount(lp, weights=vol_c, minlength=npoly)
    face_area = 0.5 * np.linalg.norm(tri_n, axis=1)
    nvx = len(co) + 1
    ekey = np.minimum(va, vb) * nvx + np.maximum(va, vb)
    sgn = np.where(va < vb, 1, -1)
    uk, einv = np.unique(ekey, return_inverse=True)
    einv = einv.ravel()
    ecnt = np.bincount(einv, minlength=len(uk))
    # balance por (isla, arista): una arista que comparten dos islas soldadas no rompe el balance de ninguna
    li = face_isl[lp]
    pk = li * len(uk) + einv
    upk, pinv = np.unique(pk, return_inverse=True)
    pinv = pinv.ravel()
    bal = np.bincount(pinv, weights=sgn, minlength=len(upk))
    cnt = np.bincount(pinv, minlength=len(upk))
    pisl = np.zeros(len(upk), dtype=np.int64)
    pisl[pinv] = li
    unbal = np.bincount(pisl[bal != 0], minlength=ni)
    seam = np.bincount(pisl[(cnt == 2) & (np.abs(bal) == 2)], minlength=ni)
    vol = np.bincount(face_isl, weights=face_vol, minlength=ni)
    area = np.bincount(face_isl, weights=face_area, minlength=ni)
    nf = np.bincount(face_isl, minlength=ni)
    return dict(isl_ids=isl_ids, face_isl=face_isl, closed=unbal == 0, vol=vol, area=area, seam=seam, nf=nf,
                face_area=face_area, tri_n=tri_n, edge_inv=einv, edge_cnt=ecnt, loop_face=lp)


def _manifold_groups(a, npoly):
    """Grupos de caras unidas por aristas de exactamente dos caras (lo que propaga recalc_face_normals)."""
    inv, cnt, lp = a["edge_inv"], a["edge_cnt"], a["loop_face"]
    m = cnt[inv] == 2
    e, f = inv[m], lp[m]
    order = np.argsort(e, kind="stable")
    f = f[order]
    return _components(npoly, f[0::2], f[1::2])


def orient_bmesh(bm, stats=None):
    """Orienta cada isla de `bm` (piezas sin soldar; ver doc del módulo) y marca cada cara con su isla (capa "isl").
    `stats` (dict) acumula: islas, cerradas_volteadas, recalculadas, cerradas_tras_recalculo, grupos_abiertos_devueltos."""
    if not len(bm.faces):
        return
    il = bm.faces.layers.int.get(LAYER) or bm.faces.layers.int.new(LAYER)
    me = bpy.data.meshes.new("_orient_tmp")
    try:
        bm.to_mesh(me)
        lab = _vertex_labels(me)
        a = analyze(me, labels=lab)
        npoly = len(me.polygons)
        n_old = a["tri_n"].copy()
        bm.faces.ensure_lookup_table()
        flip = np.zeros(npoly, dtype=bool)
        # 1) cerradas tal como se construyeron: el volumen decide
        neg = a["closed"] & (a["vol"] < -VOL_EPS)
        flip |= neg[a["face_isl"]]
        # 2) abiertas o incoherentes: recálculo de esas islas (aisladas) y luego volumen o mayoría del constructor
        bad = np.nonzero((~a["closed"])[a["face_isl"]])[0]
        n_cl = n_og = 0
        if len(bad):
            bmesh.ops.recalc_face_normals(bm, faces=[bm.faces[i] for i in bad])
            bm.to_mesh(me)
            b = analyze(me, labels=lab)
            isl_bad = ~a["closed"]
            fb = b["face_isl"]
            n_cl = int((isl_bad & b["closed"]).sum())
            flip |= (isl_bad & b["closed"] & (b["vol"] < -VOL_EPS))[fb]
            still = isl_bad & ~b["closed"]
            if still.any():
                grp = _manifold_groups(b, npoly)
                agree = np.sign(np.einsum("ij,ij->i", b["tri_n"], n_old))   # +1: quedó como la hizo el constructor
                sel = np.nonzero(still[fb])[0]
                gids, ginv = np.unique(grp[sel], return_inverse=True)
                ginv = ginv.ravel()
                vote = np.bincount(ginv, weights=(agree * b["face_area"])[sel], minlength=len(gids))
                gflip = vote < 0
                flip[sel[gflip[ginv]]] = True
                n_og = int(gflip.sum())
        idx = np.nonzero(flip)[0]
        if len(idx):
            bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in idx])
        base = _NEXT[0]
        _NEXT[0] = base + len(a["isl_ids"])
        for f, k in zip(bm.faces, (base + a["face_isl"]).tolist()):
            f[il] = k
        if stats is not None:
            for k, v in (("islas", len(a["isl_ids"])), ("cerradas_volteadas", int(neg.sum())), ("recalculadas", int((~a["closed"]).sum())),
                         ("cerradas_tras_recalculo", n_cl), ("grupos_abiertos_devueltos", n_og)):
                stats[k] = stats.get(k, 0) + v
    finally:
        bpy.data.meshes.remove(me)
    bm.normal_update()


def _welded_closed(me):
    """Grupos de caras unidos por aristas de dos caras en los que toda arista tiene exactamente dos caras (sólidos cerrados tal
    como queda la malla soldada). Devuelve (grp, cand, a1): grupo de cada cara, máscara de grupos cerrados y el análisis por
    grupo (closed = balanceado, vol, seam, face_isl = índice de grupo)."""
    npoly = len(me.polygons)
    a0 = analyze(me, labels=_vertex_labels(me))
    grp = _manifold_groups(a0, npoly)
    bad_loop = (a0["edge_cnt"][a0["edge_inv"]] != 2).astype(np.float64)
    face_open = np.bincount(a0["loop_face"], weights=bad_loop, minlength=npoly) > 0
    a1 = analyze(me, labels=grp)
    g_open = np.bincount(a1["face_isl"], weights=face_open.astype(np.float64), minlength=len(a1["isl_ids"])) > 0
    return grp, ~g_open, a1


def orient_welded(bm, stats=None):
    """Sólidos que solo cierran al soldar (ver doc del módulo): recalcula los incoherentes y voltea los de volumen negativo.
    `stats` acumula soldadas_recalculadas y soldadas_volteadas."""
    if not len(bm.faces):
        return
    me = bpy.data.meshes.new("_orient_tmp")
    try:
        bm.to_mesh(me)
        grp, cand, a1 = _welded_closed(me)
        bm.faces.ensure_lookup_table()
        fi = a1["face_isl"]
        bal = cand & a1["closed"]
        flip = (bal & (a1["vol"] < -VOL_EPS))[fi]
        unb = cand & ~a1["closed"]
        n_rc = int(unb.sum())
        if n_rc:
            sel = np.nonzero(unb[fi])[0]
            bmesh.ops.recalc_face_normals(bm, faces=[bm.faces[i] for i in sel])
            bm.to_mesh(me)
            b = analyze(me, labels=grp)
            flip |= (unb & b["closed"] & (b["vol"] < -VOL_EPS))[b["face_isl"]]
        idx = np.nonzero(flip)[0]
        if len(idx):
            bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in idx])
        if stats is not None:
            stats["soldadas_recalculadas"] = stats.get("soldadas_recalculadas", 0) + n_rc
            stats["soldadas_volteadas"] = stats.get("soldadas_volteadas", 0) + int(len(np.unique(fi[idx])) if len(idx) else 0)
    finally:
        bpy.data.meshes.remove(me)
    bm.normal_update()


def summary(me):
    """Conteo de la malla: islas, cerradas, cerradas al revés (volumen < 0) con sus caras y área, abiertas y costuras."""
    a = analyze(me)
    if a is None:
        return dict(islas=0, cerradas=0, invertidas=0, caras_inv=0, area_inv=0.0, abiertas=0, costuras=0, soldadas_cerradas=0,
                    soldadas_inv=0, soldadas_incoherentes=0)
    c = a["closed"]
    neg = c & (a["vol"] < -VOL_EPS)
    _, cand, w = _welded_closed(me)
    wneg = cand & w["closed"] & (w["vol"] < -VOL_EPS)
    return dict(islas=int(len(c)), cerradas=int(c.sum()), invertidas=int(neg.sum()), caras_inv=int(a["nf"][neg].sum()),
                area_inv=round(float(a["area"][neg].sum()), 3), abiertas=int((~c).sum()), costuras=int(a["seam"].sum()),
                soldadas_cerradas=int(cand.sum()), soldadas_inv=int(wneg.sum()), soldadas_incoherentes=int((cand & ~w["closed"]).sum()))


def inverted_faces(me):
    """Índices de las caras de islas cerradas con volumen negativo."""
    a = analyze(me)
    if a is None:
        return np.zeros(0, dtype=np.int64)
    neg = a["closed"] & (a["vol"] < -VOL_EPS)
    return np.nonzero(neg[a["face_isl"]])[0]


def report(objs, log=print, tag=""):
    """Verificación por objeto: islas cerradas al revés, sólidos soldados cerrados al revés o incoherentes (todo debe ser 0) y
    costuras. Devuelve (invertidas, costuras, {nombre: dict}); `invertidas` suma los tres conteos."""
    tot_i = tot_s = 0
    out = {}
    for o in objs:
        if o is None or o.type != "MESH" or not len(o.data.polygons):
            continue
        s = summary(o.data)
        out[o.name] = s
        bad = s["invertidas"] + s["soldadas_inv"] + s["soldadas_incoherentes"]
        tot_i += bad
        tot_s += s["costuras"]
        flag = "  <-- REVISAR" if bad else ""
        log(f"orientacion{tag} {o.name}: islas {s['islas']}, cerradas {s['cerradas']}, cerradas al reves {s['invertidas']} "
            f"({s['caras_inv']} caras, {s['area_inv']} m2), abiertas {s['abiertas']}, costuras {s['costuras']}; soldadas cerradas "
            f"{s['soldadas_cerradas']}, al reves {s['soldadas_inv']}, incoherentes {s['soldadas_incoherentes']}{flag}")
    return tot_i, tot_s, out
