"""cache_piezas.py — memoria de piezas para iterar rápido el armado del parque (solo desarrollo: PAR_CACHE=carpeta; el horneado final no la usa).

La clave de cada pieza lleva la huella del módulo que la dibuja: si el código cambia, la pieza se rehace."""
import hashlib
import os
import pickle
import re

import bmesh
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BL = os.path.abspath(os.path.join(HERE, ".."))
_H = {}


def _huella(fn):
    if fn not in _H:
        _H[fn] = hashlib.sha1(open(fn, "rb").read()).hexdigest() if os.path.exists(fn) else "0"
    return _H[fn]


def clave(spec, ns):
    m = re.match(r"([A-Za-z_]+)\.", spec)
    mod = ns.get(m.group(1)) if m else None
    fn = getattr(mod, "__file__", None) or os.path.join(BL, "esc_dress.py")
    return "K" + hashlib.sha1((spec + _huella(fn)).encode()).hexdigest()[:24]


def lee(k, MB):
    p = os.path.join(os.environ["PAR_CACHE"], k + ".pkl")
    if not os.path.exists(p):
        return None
    co, lv, lt, mi, sf, mats = pickle.load(open(p, "rb"))
    import bpy
    me = bpy.data.meshes.new("_c")
    me.vertices.add(len(co)); me.vertices.foreach_set("co", co.ravel())
    me.loops.add(len(lv)); me.loops.foreach_set("vertex_index", lv)
    me.polygons.add(len(lt)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(lt)[:-1]].astype(np.int32))
    me.polygons.foreach_set("material_index", mi)
    a = me.attributes.new("soft", "INT", "FACE"); a.data.foreach_set("value", sf)
    me.update(calc_edges=True)
    mb = MB()
    mb.bm.free()
    mb.bm = bmesh.new()
    mb.bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    mb.mats = list(mats)
    return mb


def guarda(k, mb):
    os.makedirs(os.environ["PAR_CACHE"], exist_ok=True)
    bm = mb.bm
    bm.verts.index_update()
    co = np.array([v.co for v in bm.verts], np.float32).reshape(-1, 3)
    sl = bm.faces.layers.int.get("soft")
    lv, lt, mi, sf = [], [], [], []
    for f in bm.faces:
        vs = f.verts
        lt.append(len(vs)); mi.append(f.material_index); sf.append(f[sl] if sl else 0)
        lv.extend(v.index for v in vs)
    p = os.path.join(os.environ["PAR_CACHE"], k + ".pkl")
    pickle.dump((co, np.array(lv, np.int32), np.array(lt, np.int32), np.array(mi, np.int32), np.array(sf, np.int32), list(mb.mats)), open(p + ".t", "wb"), protocol=4)
    os.replace(p + ".t", p)


def previas():
    """Mallas ya terminadas de la corrida anterior (PAR_CACHE/previas.blend): nombre-huella -> malla."""
    import bpy
    p = os.path.join(os.environ["PAR_CACHE"], "previas.blend")
    if not os.path.exists(p):
        return {}
    with bpy.data.libraries.load(p) as (src, dst):
        dst.meshes = [n for n in src.meshes if n.startswith("K")]
    return {m.name.split(".")[0]: m for m in dst.meshes if m}


def guarda_previas(ms):
    import bpy
    bpy.data.libraries.write(os.path.join(os.environ["PAR_CACHE"], "previas.blend"), set(ms), fake_user=True)
