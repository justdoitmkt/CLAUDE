"""bake_esc.py — horneado y exportación para UE5 de la escuela ESC_1 (serie de asentamientos de saqueadores).

En qué se distingue de bake_apt/export_ue5:
  * Piezas compartidas: cada mueble, arma, costal o tapia se exporta UNA vez (modelos/<ID>/piezas/*.glb) y la ficha trae la lista de
    posiciones ('instancias'). El importador pone un actor por pieza: se puede mover, borrar o volver recogible por separado.
  * Muros sin atlas: con 45 x 57 m un atlas daría ~70 px/m. Van con los repetibles del kit (~850 px/m) y la suciedad (AO, salitre al pie,
    chorreados, goteras del techo) en COLOR_0, sobre una malla teselada a ~25 cm.
  * Grafiti en calcas de malla (esc_graffiti.py) con su propio material enmascarado.
Sirve también para PAR_1_parque (--id PAR_1_parque): agrega la malla Pavimento y mide la suciedad con las cotas de cada cuerpo.
Uso: python bake_esc.py [--id ESC_1_escuela] [--only f1,f2] [--quick] [--kit carpeta] [--blend salida.blend]"""
import json
import math
import os
import re
import shutil
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy  # noqa: E402
import bmesh  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import bake_apt as ba  # noqa: E402
import export_ue5 as ex  # noqa: E402
from kit import orient  # noqa: E402
from kit.common import box_uv_bm, reset_scene, tri_count  # noqa: E402

ENT = os.path.abspath(os.path.join(HERE, ".."))
SUELTAS = ("Details", "Damage", "Furniture", "Upper", "Camp", "Fence", "Cargo", "Wire")       # mallas de grupo (cables, telas, series de luces)
T0 = time.time()


def log(*a):
    print(f"[bake {time.time() - T0:6.0f}s]", *a, flush=True)


# ------------------------------------------------------------------------------------------------------------------ malla
def tesela(o, step=0.25, amin=0.03):
    """Parte las caras grandes con una retícula de `step` m (los cortes se comparten entre vecinas: sin grietas)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n0 = len(bm.faces)
    for ax in range(3):
        no = Vector([float(q == ax) for q in range(3)])
        buckets = {}

        def mete(f):
            c = [v.co[ax] for v in f.verts]
            lo, hi = min(c), max(c)
            k = math.floor(lo / step + 0.12) + 1
            if hi > (k + 0.12) * step:
                buckets.setdefault(k, []).append(f)
        for f in bm.faces:
            if f.calc_area() > amin:
                mete(f)
        while buckets:
            k = min(buckets)
            S = [f for f in buckets.pop(k) if f.is_valid]
            geo = list({v for f in S for v in f.verts}) + list({e for f in S for e in f.edges}) + S
            r = bmesh.ops.bisect_plane(bm, geom=geo, plane_co=no * (k * step), plane_no=no, dist=1e-5)
            for f in r["geom"]:
                if isinstance(f, bmesh.types.BMFace) and max(v.co[ax] for v in f.verts) > (k + 1.12) * step:
                    c = [v.co[ax] for v in f.verts]
                    if min(c) >= k * step - 1e-4:
                        mete(f)
                    elif max(c) > k * step + 1e-4:
                        buckets.setdefault(k + 1, []).append(f)
    bm.to_mesh(o.data)
    n1 = len(bm.faces)
    bm.free()
    log(f"teselado {o.name}: {n0} -> {n1} caras")


# veta de cada repetible de madera: tamaño (m), eje de la veta y tablas que trae pintadas (fracción desde arriba si la veta va en U, desde
# la izquierda si va en V; medidas sobre las imágenes). None: madera corrida, sin juntas.
VETA = {
    "wood": (1.6, "U", (0.0, 0.083, 0.166, 0.249, 0.331, 0.416, 0.5, 0.583, 0.666, 0.75, 0.831, 0.916, 1.0)),
    "wood_grey": (1.8, "U", (0.001, 0.102, 0.201, 0.302, 0.401, 0.501, 0.602, 0.702, 0.801, 0.901, 1.001)),
    "wood_dark": (1.8, "V", (0.076, 0.163, 0.246, 0.334, 0.424, 0.497, 0.576, 0.663, 0.747, 0.834, 0.924, 0.997)),
    "wood_od": (1.2, "U", (0.0, 0.166, 0.332, 0.498, 0.664, 0.83, 1.0)),
    "wood_red": (2.4, "V", (0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 1.0)),
    "wood_varnish": (0.8, "U", None), "wood_worn": (1.2, "U", None), "plywood": (1.22, "U", None), "bark": (0.6, "U", None),
}


# tabiques sueltos: centros (fracción de la imagen) de tabiques enteros de S1; cada pieza chica toma uno solo, sin juntas de mortero
LADRILLO = [(x / 1024, y / 1024) for (x, y) in ((155, 28), (155, 202), (155, 316), (667, 316), (155, 424), (155, 712), (460, 712), (255, 830), (155, 935), (665, 28))]
MAT_PRE = ""


def veta(o, seed=7):
    """UV de la madera, pieza de madera por pieza de madera (isla conexa): la veta corre a lo largo de la tabla, las testas van aparte,
    cada tabla toma UNA tabla de la textura (sin juntas pintadas a media cara) y arranca en un punto distinto. En los muros, las trabes
    y columnas (islas largas y delgadas) solo cambian de punto de arranque, para que no se repita el mismo desconchón.
    Las UV quedan en metros / 2; el material las multiplica por UVEscala = 2 / tamaño (ver LEEME)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    me = o.data
    names = [m.name.replace("BLK_", "") if m else "" for m in me.materials]
    names = [n.split(".")[0] for n in names]
    wood = np.array([n in VETA for n in names] or [False])
    wall = np.array([n.startswith("wall_") for n in names] or [False])
    lad = names.index("brick") if "brick" in names else -1
    if not (wood.any() or wall.any() or lad >= 0):
        return 0
    nv, nf, nl = len(me.vertices), len(me.polygons), len(me.loops)
    co = np.zeros(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
    vi = np.zeros(nl, np.int32); me.loops.foreach_get("vertex_index", vi)
    lt = np.zeros(nf, np.int32); me.polygons.foreach_get("loop_total", lt)
    mi = np.zeros(nf, np.int32); me.polygons.foreach_get("material_index", mi)
    nr = np.zeros(nf * 3, np.float32); me.polygons.foreach_get("normal", nr); nr = nr.reshape(-1, 3).astype(np.float64)
    ar = np.zeros(nf, np.float32); me.polygons.foreach_get("area", ar); ar = ar.astype(np.float64) + 1e-12
    ev = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ev); ev = ev.reshape(-1, 2)
    _, lab = connected_components(coo_matrix((np.ones(len(ev), np.int8), (ev[:, 0], ev[:, 1])), shape=(nv, nv)), directed=False)
    fl = np.repeat(np.arange(nf), lt)
    p = co[vi]
    fc = np.stack([np.bincount(fl, p[:, k], nf) for k in range(3)], 1) / lt[:, None]
    uvl = me.uv_layers.active.data
    uv = np.zeros(nl * 2, np.float32); uvl.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    fcomp = lab[vi[np.r_[0, np.cumsum(lt)[:-1]]]].astype(np.int64)
    rr = np.random.default_rng(seed)
    n_isl = 0
    if wall.any():
        S = wall[mi]
        _, k = np.unique(fcomp[S], return_inverse=True)
        n = k.max() + 1
        q = fc[S]
        ext = np.sort(np.stack([np.array([0.0] * n)] * 3, 1), 1)
        for a in range(3):
            lo, hi = np.full(n, 1e9), np.full(n, -1e9)
            np.minimum.at(lo, k, q[:, a]); np.maximum.at(hi, k, q[:, a])
            ext[:, a] = hi - lo
        ext.sort(1)
        slim = (ext[:, 1] < 0.75) & (ext[:, 2] > 1.2)
        off = rr.random((n, 2)) * 2.4 * slim[:, None]
        fo = np.zeros((nf, 2)); fo[S] = off[k]
        uv += fo[fl]
    if "wood_grey" in names:                                  # madera de recuperación: tres de cada cuatro tablas son crudas, una conserva pintura
        g = names.index("wood_grey")
        if "wood" not in names:
            me.materials.append(bpy.data.materials.get(MAT_PRE + "wood") or bpy.data.materials.new(MAT_PRE + "wood"))
            names.append("wood")
            wood = np.append(wood, True)
        F = np.flatnonzero(mi == g)
        _, k = np.unique(fcomp[F], return_inverse=True)
        mi[F[(rr.random(k.max() + 1) < 0.75)[k]]] = names.index("wood")
        me.polygons.foreach_set("material_index", mi)
    chico = np.zeros(nf, bool)
    if lad >= 0:
        nc = lab.max() + 1
        lo, hi = np.full((nc, 3), 1e9), np.full((nc, 3), -1e9)
        np.minimum.at(lo, lab, co); np.maximum.at(hi, lab, co)
        chico = (mi == lad) & ((hi - lo).max(1) < 0.34)[fcomp]
    if wood.any() or chico.any():
        S = np.flatnonzero(wood[mi] | chico)
        _, k = np.unique(fcomp[S] * 64 + mi[S], return_inverse=True)
        n = int(k.max()) + 1
        n_isl = n
        N, A, P = nr[S], ar[S], fc[S]
        w = np.bincount(k, A, n)
        c0 = np.stack([np.bincount(k, A * P[:, a], n) for a in range(3)], 1) / w[:, None]
        D = P - c0[k]
        Mn, Mp = np.empty((n, 3, 3)), np.empty((n, 3, 3))
        for a in range(3):
            for b in range(3):
                Mn[:, a, b] = np.bincount(k, A * N[:, a] * N[:, b], n) / w
                Mp[:, a, b] = np.bincount(k, A * D[:, a] * D[:, b], n) / w
        tr = np.trace(Mp, axis1=1, axis2=2)[:, None, None] + 1e-12
        _, V = np.linalg.eigh(Mn - 0.25 * Mp / tr)
        a_ = V[:, :, 0]                                       # largo: hacia donde casi no miran las caras y más se extiende la pieza
        e1, e2 = V[:, :, 1], V[:, :, 2]
        x1, x2 = (N * e1[k]).sum(1), (N * e2[k]).sum(1)
        th, ww = np.arctan2(x2, x1), A * np.hypot(x1, x2)
        ph = np.arctan2(np.bincount(k, ww * np.sin(4 * th), n), np.bincount(k, ww * np.cos(4 * th), n)) / 4
        b_ = e1 * np.cos(ph)[:, None] + e2 * np.sin(ph)[:, None]
        c_ = np.cross(a_, b_)
        # por esquina
        sel = np.zeros(nf, np.int64) - 1; sel[S] = np.arange(len(S))
        ls = np.flatnonzero(sel[fl] >= 0)
        fs = sel[fl[ls]]
        kl = k[fs]
        d = p[ls] - c0[kl]
        pa, pb, pc = (d * a_[kl]).sum(1), (d * b_[kl]).sum(1), (d * c_[kl]).sum(1)
        na, nb, nc = np.abs((N * a_[k]).sum(1)), np.abs((N * b_[k]).sum(1)), np.abs((N * c_[k]).sum(1))
        testa, xc = na > 0.80, nb >= nc                       # xc: cara cuyo ancho corre en c

        def rango(v):
            lo, hi = np.full(n, 1e9), np.full(n, -1e9)
            np.minimum.at(lo, kl, v); np.maximum.at(hi, kl, v)
            return lo, hi
        (b0, b1), (c0_, c1) = rango(pb), rango(pc)
        mk = np.zeros(n, np.int64); mk[k] = mi[S]
        off, sg = rr.random((n, 2)), np.where(rr.random(n) < 0.5, -1.0, 1.0)
        U, W_ = np.empty(len(ls)), np.empty(len(ls))
        for m in np.unique(mk):
            q = mk[kl] == m
            K, f = kl[q], fs[q]
            if m == lad:
                ce = np.array(LADRILLO)[(off[:, 0] * len(LADRILLO)).astype(int)][K] * 2.0
                vb, vc = pb[q] - (b0[K] + b1[K]) / 2, pc[q] - (c0_[K] + c1[K]) / 2
                hx = np.where(testa[f], vc, pa[q] * sg[K])
                hy = np.where(testa[f] | ~xc[f], vb, vc)
                eh = np.where(testa[f] | ~xc[f], b1[K] - b0[K], c1[K] - c0_[K])
                U[q] = (ce[:, 0] + hx) / 2
                W_[q] = 1 - (ce[:, 1] + hy * np.minimum(1.0, 0.070 / np.maximum(eh, 1e-6))) / 2
                continue
            size, eje, seams = VETA[names[m]]
            along = pa[q] * sg[K] + off[K, 0] * size
            wide = np.where(xc[f], pc[q] - (c0_[K] + c1[K]) / 2, pb[q] - (b0[K] + b1[K]) / 2)
            ext = np.where(xc[f], c1[K] - c0_[K], b1[K] - b0[K])
            if names[m] == "bark":                            # rollizo: desarrollo del cilindro
                R = ((b1 - b0) + (c1 - c0_)) / 4
                ang = np.arctan2(pc[q], pb[q])
                dc = P - c0[k]
                af = np.arctan2((dc * c_[k]).sum(1), (dc * b_[k]).sum(1))[f]
                wide = (af + (ang - af + np.pi) % (2 * np.pi) - np.pi) * R[K]
            if seams is None:
                acr = wide + off[K, 1] * size
            else:
                sm = np.array(seams)
                i = (off[:, 1] * (len(sm) - 1)).astype(int)[K]
                usable = (sm[i + 1] - sm[i]) * size - 0.016
                sc = np.where(ext > usable, usable / np.maximum(ext, 1e-6), 1.0)
                sc = np.where(sc < 0.55, 1.0, sc)             # tableros mucho más anchos que una tabla: se ven como varias
                acr = (sm[i] + sm[i + 1]) / 2 * size + wide * sc
            tt = testa[f]                                     # testa: poros cortos en vez de veta corrida
            along = np.where(tt, pb[q] * 0.25 + off[K, 0] * size, along)
            acr = np.where(tt, (acr - wide * 0) if seams is None else (sm[i] + sm[i + 1]) / 2 * size + pc[q] * np.minimum(1.0, usable / np.maximum(c1[K] - c0_[K], 1e-6)), acr)
            if eje == "U":
                U[q], W_[q] = along / 2, 1 - acr / 2          # filas de la imagen contadas desde arriba, como las lee UE
            else:
                U[q], W_[q] = acr / 2, along / 2
        uv[ls, 0], uv[ls, 1] = U, W_
    uvl.foreach_set("uv", uv.astype(np.float32).ravel())
    me.update()
    return n_isl


def _vn(p, seed):
    """Ruido de valor 3D suave, vectorizado: p (n, 3) -> 0..1."""
    i = np.floor(p).astype(np.int64)
    f = p - i
    f = f * f * (3 - 2 * f)
    out = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791 ^ seed * 2654435761) & 0x7FFFFFFF
                h = (h * 1103515245 + 12345) & 0x7FFFFFFF
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * ((h >> 8) % 65536) / 65535.0
    return out


def fbm(p, seed, n=3):
    return sum(0.5 ** k * _vn(p * 2.0 ** k, seed + k) for k in range(n)) / sum(0.5 ** k for k in range(n))


def mugre(o, org, pisos, zr):
    """Suciedad de abandono multiplicada sobre la AO por esquina: salpicadura y salitre al pie, chorreados bajo repisones y pretil, goteras en
    los plafones y polvo pisado en los pisos. `pisos` y `zr` son cotas fijas o funciones p -> cota (conjuntos con varios edificios)."""
    me = o.data
    nl, nf = len(me.loops), len(me.polygons)
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    vi = np.zeros(nl, np.int32)
    me.loops.foreach_get("vertex_index", vi)
    lt = np.zeros(nf, np.int32)
    me.polygons.foreach_get("loop_total", lt)
    fn = np.zeros(nf * 3, np.float32)
    me.polygons.foreach_get("normal", fn)
    p = co.reshape(-1, 3)[vi].astype(np.float64) + np.array(org)
    n = np.repeat(fn.reshape(-1, 3), lt, axis=0)
    ca = me.color_attributes["AO"]
    col = np.zeros(nl * 4, np.float32)
    ca.data.foreach_get("color", col)
    col = col.reshape(-1, 4)
    z = p[:, 2]
    pared, techo, piso = np.abs(n[:, 2]) < 0.35, n[:, 2] < -0.8, n[:, 2] > 0.8
    m = np.ones((nl, 3))

    def aplica(k, tono):
        nonlocal m
        m *= 1 - np.clip(k, 0, 1)[:, None] * (1 - np.array(tono))
    zf = pisos(p) if callable(pisos) else np.zeros(nl)
    for q in () if callable(pisos) else pisos:
        zf = np.where(z > q - 0.02, q, zf)
    zr = zr(p) if callable(zr) else zr
    h = z - zf
    g1, g2 = fbm(p * 0.9, 11), fbm(p * np.array([3.4, 3.4, 0.45]), 21)
    aplica(pared * np.clip(1 - h / (0.35 + 0.75 * g1), 0, 1) * (0.30 + 0.55 * g1), (0.52, 0.44, 0.33))                    # al pie
    aplica(pared * np.clip((g2 - 0.54) / 0.20, 0, 1) * 0.55, (0.45, 0.41, 0.35))                                         # chorreados
    aplica(pared * np.clip((z - zr) / 0.35, 0, 1) * np.clip((g2 - 0.38) / 0.2, 0, 1) * 0.75, (0.36, 0.34, 0.31))          # pretil ennegrecido
    aplica(pared * np.clip((fbm(p * 0.45, 31) - 0.52) / 0.18, 0, 1) * 0.30, (0.62, 0.55, 0.42))                          # manchones grandes
    gt = fbm(p * np.array([0.55, 0.55, 0.2]), 41)
    aplica(techo * np.clip((gt - 0.56) / 0.07, 0, 1) * 0.55, (0.66, 0.52, 0.34))                                         # goteras
    aplica(techo * np.clip((gt - 0.66) / 0.05, 0, 1) * 0.5, (0.40, 0.33, 0.24))
    ao0 = col[:, :3].mean(1)
    aplica(piso * np.clip((0.96 - ao0) / 0.30, 0, 1) * (0.35 + 0.5 * g1), (0.46, 0.38, 0.28))                            # tierra junto a los muros
    aplica(piso * np.clip((fbm(p * 0.7, 51) - 0.40) / 0.22, 0, 1) * 0.62, (0.55, 0.47, 0.36))                            # manchones de tierra
    aplica(piso * np.clip((fbm(p * 2.6, 61) - 0.60) / 0.12, 0, 1) * 0.35, (0.42, 0.38, 0.33))
    col[:, :3] *= m.astype(np.float32)
    ca.data.foreach_set("color", col.ravel())


def colision(objs, name):
    """Cáscara de colisión: estructura sin las caras de los tabiques de los desconchones, con las caras coplanares fundidas."""
    cs = []
    for o in objs:
        c = ex.copy_obj(o, o.name + "_c")
        idx = [i for i, m in enumerate(c.data.materials) if m.name.split(".")[0] in ("brick", "glass", "cable", "paper")]
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx or f.calc_area() < 1.5e-4], context="FACES")
        bm.to_mesh(c.data)
        bm.free()
        cs.append(c)
    r = ex.collision_mesh(cs, name)
    for c in cs:
        try:
            if c.name != r.name:
                bpy.data.objects.remove(c)
        except ReferenceError:
            pass
    return r


# --------------------------------------------------------------------------------------------------------------------- GLB
def cuantiza(path, uv_bits=11):
    """Redondea los flotantes del GLB a pasos binarios (posición 0,12 mm; normal 1/256; UV 1/2048 = 1 mm): en pantalla no cambia nada y el ZIP
    pesa cerca de la mitad, porque los bytes bajos quedan en cero."""
    b = bytearray(open(path, "rb").read())
    jl = struct.unpack_from("<I", b, 12)[0]
    J = json.loads(bytes(b[20:20 + jl]))
    base = 20 + jl + 8
    for mesh in J.get("meshes", []):
        for pr in mesh["primitives"]:
            for sem, ai in pr["attributes"].items():
                a = J["accessors"][ai]
                if a.get("_q") or a["componentType"] != 5126:
                    continue
                a["_q"] = 1
                bv = J["bufferViews"][a["bufferView"]]
                nc = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
                st = base + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
                assert bv.get("byteStride", nc * 4) == nc * 4
                v = np.frombuffer(b, np.float32, a["count"] * nc, st).copy()
                s = 2.0 ** (13 if sem == "POSITION" else 8 if sem.startswith(("NORMAL", "COLOR")) else uv_bits)
                v = (np.round(v.astype(np.float64) * s) / s).astype(np.float32) + 0.0
                b[st:st + v.nbytes] = v.tobytes()
                if "min" in a:
                    q = v.reshape(-1, nc)
                    a["min"], a["max"] = [float(x) for x in q.min(0)], [float(x) for x in q.max(0)]
    for a in J["accessors"]:
        a.pop("_q", None)
    js = json.dumps(J, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binc = bytes(b[20 + jl:])
    out = struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + len(binc)) + struct.pack("<I4s", len(js), b"JSON") + js + binc
    open(path, "wb").write(out)


def exporta(o, path, uv_bits=11):
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    ex.export_glb(path)
    cuantiza(path, uv_bits)
    return round(os.path.getsize(path) / 2**20, 3)


def ficha_malla(o, rel, mib):
    return dict(nombre=o.name, archivo=rel, triangulos=ex.tris(o), ranuras=[m.name for m in o.data.materials], mib=mib)


def main():
    arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d  # noqa: E731
    bid, quick = arg("--id", "ESC_1_escuela"), "--quick" in sys.argv
    kit = os.path.abspath(arg("--kit", os.path.join(ENT, "..", "kit_ue5")))
    only = arg("--only")
    mdir = os.path.join(kit, "modelos", bid)
    if os.path.isdir(mdir):
        shutil.rmtree(mdir)
    os.makedirs(os.path.join(mdir, "piezas"))
    os.makedirs(os.path.join(mdir, "texturas"))
    par = bid.startswith("PAR_")
    if par:
        import par_builder as E
        arma, pisos, zr = E.build_par, E.cota_piso, E.cota_azotea
    else:
        import esc_builder as E
        arma, pisos, zr = E.build_esc, (0.0, E.Z1, E.Z2), E.ZR
    reset_scene()
    res = arma(bid, inst=True, only=only.split(",") if only else None)
    sc = bpy.context.scene
    grupos = {k: next((o for o in res[k] if "pieza" not in o), None) for k in ("Shell", "Interior", "Roof") + SUELTAS}
    pav = next(iter(res["Skirt"]), None) if par else None       # pavimentos de obra: malla aparte, para poder quitarla si el nivel trae la suya
    lib, inst = {}, []
    for k in ("Shell", "Interior", "Roof") + SUELTAS:
        for o in res[k]:
            if "pieza" in o:
                lib.setdefault(o["pieza"], o)
                inst.append((o["pieza"], np.array(o.matrix_world), k))
    keep = set(id(o) for o in lib.values())
    for k in ("Shell", "Interior", "Roof") + SUELTAS:
        for o in list(res[k]):
            if "pieza" in o and lib[o["pieza"]] is not o:
                bpy.data.objects.remove(o)
    log("armado: piezas únicas", len(lib), "colocadas", len(inst), "tris únicos", tri_count([o for o in grupos.values() if o] + list(lib.values())))
    # --- estructura
    est = [grupos[k] for k in ("Shell", "Interior", "Roof") if grupos[k]]
    for o in est:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        kill = [f for f in bm.faces if f.normal.z < -0.9 and f.calc_center_median().z < 0.02]
        bmesh.ops.delete(bm, geom=kill, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    det = ba.join([grupos[k] for k in SUELTAS if grupos[k]], f"{bid}_Detalle")
    import coplanar
    log("coplanares:", coplanar.dedupe(est + ([pav] if pav else []) + [det], log=lambda *a: None))
    cpav = []
    if pav:
        t = E.pisos_colision()
        t.transform(Matrix.Translation(-E.ORG))
        cpav = [t.finish(f"{bid}_pisos", sc.collection, uv_size=2.0, merge=0)]
    col = colision(est + cpav, f"SM_{bid}_Colision")
    for o in cpav:
        bpy.data.objects.remove(o)
    log("colisión", ex.tris(col), "tris")
    for o in est:
        tesela(o, 0.5 if quick else 0.25)
    estr = ba.join(est, f"{bid}_Estructura")
    bm = bmesh.new()
    bm.from_mesh(estr.data)
    box_uv_bm(bm, 2.0)
    bm.to_mesh(estr.data)
    bm.free()
    if pav:
        tesela(pav, 0.5 if quick else 0.25)
        bm = bmesh.new()
        bm.from_mesh(pav.data)
        box_uv_bm(bm, 2.0)
        bm.to_mesh(pav.data)
        bm.free()
        pav.name = f"{bid}_Pavimento"
    log("veta: tablas alineadas", sum(veta(o, 7 + i) for i, o in enumerate([estr, det] + list(lib.values()))))
    # --- AO de grupos (sin las piezas: si el jugador mueve un mueble no debe quedar su sombra pintada)
    gob = res.get("Graffiti", [None])[0]
    for o in list(lib.values()) + [col] + ([gob] if gob else []):
        for c in list(o.users_collection):
            c.objects.unlink(o)
    for o in [estr, det] + ([pav] if pav else []):
        ba.vertex_ao(o, 8 if quick else 48)
        log("AO", o.name, "incrustadas", ba.fix_vertex_ao(o, floor=0.30))
    for o in [estr] + ([pav] if pav else []):
        mugre(o, tuple(E.ORG), pisos, zr)
    # --- AO de cada pieza, sola sobre un piso
    for o in [estr, det] + ([pav] if pav else []):
        for c in list(o.users_collection):
            c.objects.unlink(o)
    pm = bpy.data.meshes.new("_piso")
    pm.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    piso = bpy.data.objects.new("_piso", pm)
    sc.collection.objects.link(piso)
    t = time.time()
    for i, (k, o) in enumerate(lib.items()):
        sc.collection.objects.link(o)
        o.matrix_world = Matrix.Identity(4)
        piso.location.z = min(v[2] for v in o.bound_box) - 0.002
        ba.vertex_ao(o, 4 if quick else 24, dist=0.35, inset=0.01)
        ba.fix_vertex_ao(o, floor=0.30)
        sc.collection.objects.unlink(o)
        if i % 60 == 59:
            log(f"AO piezas {i + 1}/{len(lib)} ({(time.time() - t) / (i + 1):.1f} s c/u)")
    bpy.data.objects.remove(piso)
    mats = ba.ue_materials([estr, det] + ([pav] if pav else []) + list(lib.values()))
    log("materiales", mats)
    # --- vidrio aparte (translúcido: sin Nanite)
    for o in [estr, det, col] + ([pav] if pav else []) + list(lib.values()) + ([gob] if gob else []):
        sc.collection.objects.link(o)
    parts = {"Estructura": estr, "Detalle": det, "Vidrio": ba.join([g for g in (ex.split_glass(estr), ex.split_glass(det)) if g], f"SM_{bid}_Vidrio")}
    estr.name, det.name = f"SM_{bid}_Estructura", f"SM_{bid}_Detalle"
    if pav:
        pav.name = f"SM_{bid}_Pavimento"
        parts["Pavimento"] = pav
    if gob:
        m = bpy.data.materials.new(f"BLK_{bid}_grafiti")
        gob.data.materials.clear()
        gob.data.materials.append(m)
        gob.data.transform(gob.matrix_world)
        gob.matrix_world = Matrix.Identity(4)
        gob.name = f"SM_{bid}_Grafiti"
        parts["Grafiti"] = gob
        from PIL import Image
        Image.open(os.path.join(ENT, "texturas", "graffiti", "G_ESC_1_atlas.png")).save(os.path.join(mdir, "texturas", f"T_{bid}_grafiti_BC.png"))
    parts["Colision"] = col
    piezas, cuenta = [], {}
    for k, o in lib.items():
        slug = re.sub(r"[^a-z0-9]+", "_", re.sub(r"[#(].*", "", str(k)).split(".")[-1].lower()).strip("_") or "pieza"
        cuenta[slug] = cuenta.get(slug, 0) + 1
        o.name = f"SM_{bid}_{slug}_{cuenta[slug]:02d}"
        g = ex.split_glass(o)
        if g:
            g.name = o.name + "_Vidrio"
            g.data.name = g.name
        if not len(o.data.polygons):
            o, g = g, None
        piezas.append((k, o, g))
    # --- orientación, exportación y ficha
    objs = [o for kk, o in parts.items() if o is not None and kk != "Colision"] + [o for (_, o, _) in piezas]
    inv, seam, rep = orient.report(objs, log=log)
    info = dict(id=bid, mallas={}, piezas=[], instancias=[], texturas={}, orientacion=dict(invertidas=inv, costuras=seam))
    for k, o in parts.items():
        if o is None:
            continue
        ex.one_uv(o)
        if k not in ("Colision", "Grafiti"):
            ex.ensure_ao(o)
        ex.clean_slots(o)
        o.data.name = o.name
        rel = f"modelos/{bid}/{o.name}.glb"
        info["mallas"][k] = ficha_malla(o, rel, exporta(o, os.path.join(kit, rel), 16 if k == "Grafiti" else 11))
    idx = {}
    for (k, o, g) in piezas:
        d = None
        for q, sfx in ((o, None), (g, "vidrio")):
            if q is None:
                continue
            ex.one_uv(q)
            ex.ensure_ao(q)
            ex.clean_slots(q)
            q.data.name = q.name
            rel = f"modelos/{bid}/piezas/{q.name}.glb"
            f = ficha_malla(q, rel, exporta(q, os.path.join(kit, rel)))
            if sfx is None:
                bb = np.array(q.bound_box)
                dim = (bb.max(0) - bb.min(0)).round(3).tolist()
                f.update(dim_m=dim, nanite=not all(r == "BLK_glass" for r in f["ranuras"]), colision="compleja" if max(dim) > 0.34 and dim[2] > 0.075 else "ninguna")
                d = f
            else:
                d["vidrio"] = f
        idx[k] = len(info["piezas"])
        d["origen"] = str(k)
        info["piezas"].append(d)
    for (k, M, g) in inst:
        R = M[:3, :3]
        assert abs(np.linalg.det(R) - 1) < 1e-3 and np.abs(R @ R.T - np.eye(3)).max() < 1e-3, k
        info["instancias"].append(dict(p=idx[k], g=g, t=[round(float(x), 4) for x in M[:3, 3]], r=[[round(float(x), 6) for x in fila] for fila in R]))
    info["focos_m_blender"] = [[round(float(x), 3) for x in q] for q in res["stats"]["interior_dress"]["bulb_pos"]]
    if gob:
        info["materiales_extra"] = {f"BLK_{bid}_grafiti": dict(maestro="M_BLK_Grafiti", texturas=dict(BC=f"T_{bid}_grafiti_BC"), Rugosidad=0.72, dos_caras=False,
                                                              nota="calcas de malla a 1,5 mm del muro; alfa enmascarado (dither), malla sin Nanite")}
    co = np.zeros(len(estr.data.vertices) * 3, np.float32)
    estr.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    mn, mx = co.min(0), co.max(0)
    me = dict(x=round(float(mx[0] - mn[0]), 3), y=round(float(mx[1] - mn[1]), 3), z=round(float(mx[2] - mn[2]), 3), min=[round(float(v), 3) for v in mn],
              max=[round(float(v), 3) for v in mx])
    info["medidas_estructura_m"] = me
    info["medidas_m"] = dict(me, nota="ejes de Blender (z arriba, metros); fachada principal hacia -y; pivote = centro de la planta a nivel del suelo. La cerca de lámina rebasa el edificio." if not par else
                            "ejes de Blender (z arriba, metros); entrada principal hacia -y; pivote = centro del parque (bajo el quiosco) a nivel del terreno. Lo del retén de la calle rebasa la barda.")
    und, tot = sum(d["triangulos"] for d in info["mallas"].values()) + sum(d["triangulos"] for d in info["piezas"]), 0
    tot = sum(d["triangulos"] for d in info["mallas"].values()) + sum(info["piezas"][i["p"]]["triangulos"] for i in info["instancias"])
    info["triangulos"] = dict(unicos=und, en_escena=tot)
    used = {r for d in list(info["mallas"].values()) + info["piezas"] for r in d["ranuras"]}
    import kit_mats
    faltan = sorted(r for r in used if r not in kit_mats.nombres() and r not in info.get("materiales_extra", {}) and r != "BLK_colision")
    info["comprobaciones"] = dict(orientacion_sin_islas_invertidas=inv == 0, materiales_con_especificacion=not faltan, base_en_suelo=-0.2 <= float(mn[2]) <= 0.06,
                                  instancias_completas=len(info["instancias"]) == len(inst), piezas_presentes=all(os.path.exists(os.path.join(kit, d["archivo"])) for d in info["piezas"]))
    if faltan:
        log("SIN ESPECIFICACIÓN:", faltan)
    info["ok"] = all(info["comprobaciones"].values())
    info["mib_total"] = round(sum(d["mib"] for d in info["mallas"].values()) + sum(d["mib"] + d.get("vidrio", {}).get("mib", 0) for d in info["piezas"]), 1)
    json.dump(info, open(os.path.join(mdir, f"{bid}.json"), "w"), indent=None if len(inst) > 200 else 1, ensure_ascii=False)
    log("OK" if info["ok"] else "REVISAR", info["comprobaciones"], info["triangulos"], info["mib_total"], "MiB", {k: v["triangulos"] for k, v in info["mallas"].items()})


if __name__ == "__main__":
    main()
