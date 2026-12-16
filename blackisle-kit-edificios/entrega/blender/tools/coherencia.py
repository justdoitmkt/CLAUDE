"""coherencia.py — verificador de cruces entre piezas (geometría que atraviesa a otra).

Arma un modelo con builders.build, separa cada grupo (Shell, Details, ...) por material y cuenta los pares de triángulos que se
intersectan entre dos conjuntos (BVHTree.overlap). Reporta cada pareja con su número de pares y los cúmulos (cajas en metros)
donde ocurren, para ir a verlos.

Uso:
  /root/blk-venv/bin/python tools/coherencia.py --id CAB_1_tablones [--pairs "Details/mortar~Details/wood,Roof/*~Roof/*"]
         [--box x0,x1,y0,y1,z0,z1] [--min 1] [--json salida.json]
Sin --pairs revisa todas las parejas material contra material (también dentro del mismo grupo). Un nombre con * es comodín.
Los contactos de diseño (pieza apoyada, abrazadera que rodea un tubo) también salen: hay que mirarlos y decidir.
"""
import argparse
import fnmatch
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, B)
os.chdir(B)
import bpy  # noqa: E402
import bmesh  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

import builders  # noqa: E402
from kit.common import reset_scene  # noqa: E402


def sets_from_result(res, box=None):
    """{"Grupo/material": (verts, tris)} en coordenadas del mundo."""
    out = {}
    for k in builders.KEYS:
        for o in res.get(k) or []:
            if o is None or o.type != "MESH":
                continue
            me = o.data
            mw = o.matrix_world
            me.calc_loop_triangles()
            vs = [mw @ v.co for v in me.vertices]
            mats = [m.name if m else "none" for m in me.materials] or ["none"]
            for lt in me.loop_triangles:
                mi = lt.material_index if lt.material_index < len(mats) else 0
                tri = tuple(lt.vertices)
                if box:
                    c = (vs[tri[0]] + vs[tri[1]] + vs[tri[2]]) / 3
                    if not (box[0] <= c.x <= box[1] and box[2] <= c.y <= box[3] and box[4] <= c.z <= box[5]):
                        continue
                key = f"{k}/{mats[mi]}"
                d = out.setdefault(key, {"v": vs, "t": [], "obj": o.name})
                if d["v"] is not vs:                     # mismo material en otro objeto del grupo
                    key = f"{k}/{mats[mi]}@{o.name}"
                    d = out.setdefault(key, {"v": vs, "t": [], "obj": o.name})
                d["t"].append(tri)
    return out


def bvh(d):
    used = sorted({i for t in d["t"] for i in t})
    remap = {i: n for n, i in enumerate(used)}
    verts = [d["v"][i] for i in used]
    tris = [tuple(remap[i] for i in t) for t in d["t"]]
    return BVHTree.FromPolygons(verts, tris, all_triangles=True), verts, tris


def clusters(pts, cell=0.5):
    cl = {}
    for p in pts:
        k = (round(p.x / cell), round(p.y / cell), round(p.z / cell))
        c = cl.setdefault(k, [p.x, p.x, p.y, p.y, p.z, p.z, 0])
        c[0] = min(c[0], p.x); c[1] = max(c[1], p.x); c[2] = min(c[2], p.y); c[3] = max(c[3], p.y)
        c[4] = min(c[4], p.z); c[5] = max(c[5], p.z); c[6] += 1
    return sorted(cl.values(), key=lambda c: -c[6])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", required=True)
    ap.add_argument("--pairs", default="")
    ap.add_argument("--box", default="")
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--json", default="")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    box = [float(x) for x in a.box.split(",")] if a.box else None
    t0 = time.time()
    reset_scene()
    res = builders.build(a.id)
    sets = sets_from_result(res, box)
    names = sorted(sets)
    if a.pairs:
        want = []
        for spec in a.pairs.split(","):
            pa, pb = spec.split("~")
            for i, n1 in enumerate(names):
                for n2 in names[i:]:
                    if (fnmatch.fnmatch(n1, pa) and fnmatch.fnmatch(n2, pb)) or (fnmatch.fnmatch(n1, pb) and fnmatch.fnmatch(n2, pa)):
                        if (n1, n2) not in want:
                            want.append((n1, n2))
    else:
        want = [(n1, n2) for i, n1 in enumerate(names) for n2 in names[i + 1:]]
    cache = {}
    report = []
    for n1, n2 in want:
        for n in (n1, n2):
            if n not in cache:
                cache[n] = bvh(sets[n])
        T1, V1, F1 = cache[n1]
        T2, V2, F2 = cache[n2]
        if n1 == n2:
            continue
        pairs = T1.overlap(T2)
        if len(pairs) < a.min:
            continue
        pts = [(V1[F1[i][0]] + V1[F1[i][1]] + V1[F1[i][2]]) / 3 for i, _ in pairs]
        cl = clusters(pts)
        report.append({"a": n1, "b": n2, "pares": len(pairs),
                       "cumulos": [[round(x, 2) for x in c[:6]] + [c[6]] for c in cl[:a.top]]})
    report.sort(key=lambda r: -r["pares"])
    for r in report:
        print(f"{r['pares']:7d}  {r['a']}  ~  {r['b']}")
        for c in r["cumulos"]:
            print(f"           x {c[0]}..{c[1]}  y {c[2]}..{c[3]}  z {c[4]}..{c[5]}  ({c[6]})")
    print(f"[coherencia] {a.id}: {len(report)} parejas con cruces, {sum(r['pares'] for r in report)} pares, "
          f"{len(names)} conjuntos, {time.time() - t0:.0f} s")
    if a.json:
        json.dump(report, open(a.json, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
