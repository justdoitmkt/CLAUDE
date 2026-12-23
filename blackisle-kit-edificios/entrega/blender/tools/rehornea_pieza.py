"""rehornea_pieza.py — vuelve a hornear solo algunas piezas sueltas de un modelo ya horneado (mismos pasos que bake_esc.py) y actualiza su ficha. No mueve nada:
las instancias conservan su lugar. Sirve para corregir un mueble sin repetir los 30 minutos del modelo completo.
Uso: python tools/rehornea_pieza.py --id PAR_1_parque --kit carpeta "pb.fieltro(" ["otra pieza("]   (texto con que empieza el campo 'origen' de la ficha)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

import bake_esc as B  # noqa: E402
import kit_mats  # noqa: E402

ba, ex = B.ba, B.ex


def main():
    A = sys.argv[1:]
    bid, kit = A[A.index("--id") + 1], os.path.abspath(A[A.index("--kit") + 1])
    pref = tuple(a for i, a in enumerate(A) if not a.startswith("--") and (i == 0 or A[i - 1] not in ("--id", "--kit")))
    assert pref, "falta decir qué piezas"
    if bid.startswith("PAR_"):
        import par_builder as E
        import par_dress as D
    else:
        import esc_builder as E
        import esc_dress as D
    B.reset_scene()
    sc = bpy.context.scene
    fj = os.path.join(kit, "modelos", bid, f"{bid}.json")
    info = json.load(open(fj))
    pm = bpy.data.meshes.new("_piso")
    pm.from_pydata([(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [], [(0, 1, 2, 3)])
    piso = bpy.data.objects.new("_piso", pm)
    sc.collection.objects.link(piso)
    objs = []
    for i, d in enumerate(info["piezas"]):
        if not d["origen"].startswith(pref):
            continue
        assert "vidrio" not in d, "pieza con vidrio: hornear el modelo completo"
        o = eval(d["origen"], vars(D)).finish(f"p{i}", sc.collection, uv_size=2.0, merge=0)
        E._aligera(o, d["origen"])
        B.veta(o, 9 + i)
        piso.location.z = min(v[2] for v in o.bound_box) - 0.002
        bpy.context.view_layer.update()
        ba.vertex_ao(o, 24, dist=0.35, inset=0.01)
        ba.fix_vertex_ao(o, floor=0.30)
        sc.collection.objects.unlink(o)
        o.name = d["nombre"]
        objs.append((i, o))
    bpy.data.objects.remove(piso)
    for (_, o) in objs:
        sc.collection.objects.link(o)
    ba.ue_materials([o for (_, o) in objs])
    inv, seam, _ = B.orient.report([o for (_, o) in objs], log=B.log)
    assert inv == 0, inv
    for (i, o) in objs:
        ex.one_uv(o)
        ex.ensure_ao(o)
        ex.clean_slots(o)
        o.data.name = o.name
        v = info["piezas"][i]
        tmp = os.path.join(kit, v["archivo"][:-4] + ".nueva.glb")
        d = B.ficha_malla(o, v["archivo"], B.exporta(o, tmp))
        os.replace(tmp, os.path.join(kit, v["archivo"]))
        bb = np.array(o.bound_box)
        dim = (bb.max(0) - bb.min(0)).round(3).tolist()
        d.update(dim_m=dim, nanite=True, colision="compleja" if max(dim) > 0.34 and dim[2] > 0.075 else "ninguna", origen=v["origen"])
        d = {k: d[k] for k in v if k in d} | d
        assert all(r in kit_mats.nombres() for r in d["ranuras"]), d["ranuras"]
        B.log(v["nombre"], v["triangulos"], "->", d["triangulos"], v["mib"], "->", d["mib"], "MiB")
        info["piezas"][i] = d
    M, P = info["mallas"], info["piezas"]
    base = sum(d["triangulos"] for d in M.values())
    info["triangulos"] = dict(unicos=base + sum(d["triangulos"] for d in P), en_escena=base + sum(P[q["p"]]["triangulos"] for q in info["instancias"]))
    info["mib_total"] = round(sum(d["mib"] for d in M.values()) + sum(d["mib"] + d.get("vidrio", {}).get("mib", 0) for d in P), 1)
    json.dump(info, open(fj, "w"), indent=None if len(info["instancias"]) > 200 else 1, ensure_ascii=False)
    B.log("OK", info["triangulos"], info["mib_total"], "MiB")


if __name__ == "__main__":
    main()
