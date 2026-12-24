"""preview_ue5.py — vista previa del kit UE5 en Cycles usando SOLO los archivos del kit (GLB por parte, texturas y
manifiesto.json), con los materiales armados según la especificación del manifiesto (la misma que sigue el script de Unreal):
repetibles con tinte, color por vértice, variación grande, normal (DirectX -> se invierte el verde para Blender) y ORM;
vidrio con transmisión real y suciedad; atlas de muros con su normal y ORM. Suelo gris liso (el kit no trae terreno).

Uso: /root/blk-venv/bin/python tools/preview_ue5.py --id APT_A_5p [--kit ruta] [--out carpeta] [--samples 64]
Escribe <out>/<ID>_ue5_exterior.png y <ID>_ue5_interior.png (toma 1 del recorrido, con dos bombillas).
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

ENT = os.path.abspath(os.path.join(HERE, "..", ".."))
PREFIX = {"APT_A_5p": "A", "APT_B_4p": "B", "APT_C_3p": "C", "APT_D_4p": "D", "CAB_1_tablones": "CAB_1",
          "CAB_2_pilotes": "CAB_2", "CAB_3_ladrillo": "CAB_3", "MUE_1_carga": "MUE_1",
          "HOS_1_pueblo": "HOS_1", "GRA_1_tienda": "GRA_1", "COM_1_antena": "COM_1",
          "MIL_1_almacen": "MIL_1", "MIL_2_avanzada": "MIL_2", "ESC_1_escuela": "ESC_1", "PAR_1_parque": "PAR_1"}


def _esc(v, o=(22.68, 28.5, 0.0)):
    o = Vector(o)
    return [(k, tuple(Vector(a) - o), tuple(Vector(b) - o), ln) for k, (a, b, ln) in v.items()]


COMPANIONS = {   # modelo -> [(pieza suelta, posición en el pivote del modelo, giro en z)] que se renderiza junto a él
    "MIL_1_almacen": [("MIL_2_avanzada", (9.5, -11.1, 0.06), -90.0)],
}
EXTRA_VIEWS = {   # (nombre, cámara, objetivo, lente mm) en ejes de Blender
    "MUE_1_carga": [("playa", (-12.0, -38.0, 2.6), (3.0, 8.0, 4.0), 26), ("mar", (38.0, 90.0, 3.0), (10.0, 30.0, 3.0), 32),
                    ("atraque", (30.0, 64.0, 1.2), (20.0, 51.0, 1.8), 28)],
    "HOS_1_pueblo": [("calle", (-16.0, -34.0, 1.7), (2.0, -4.0, 2.6), 26), ("urgencias", (26.0, -24.0, 1.7), (15.0, -8.0, 2.2), 28),
                     ("trasera", (12.0, 30.0, 2.0), (2.0, 10.0, 1.6), 26), ("pasillo", (-12.6, -2.9, 1.6), (6.0, -2.9, 1.5), 18),
                     ("encamados", (-5.6, 5.0, 1.6), (-11.0, 9.0, 0.8), 18)],
    "GRA_1_tienda": [("patio", (-4.0, -24.0, 1.7), (5.0, -4.0, 3.0), 26), ("tienda", (16.5, -15.0, 1.7), (12.5, -8.0, 1.8), 28),
                     ("costado", (8.6, -11.5, 1.7), (6.0, 0.0, 2.6), 24), ("tejaban", (-14.0, -10.0, 1.7), (-8.0, -2.0, 2.0), 24),
                     ("trasera", (6.0, 24.0, 2.0), (2.0, 6.0, 2.5), 26), ("granero", (0.5, -6.8, 1.6), (0.0, 4.0, 2.4), 18)],
    "COM_1_antena": [("porton", (-7.5, -17.0, 1.7), (-1.0, 0.0, 4.5), 22), ("torre", (-0.6, -1.8, 1.6), (4.0, 4.3, 24.0), 14),
                     ("caseta", (-1.6, -3.2, 1.6), (-4.2, 2.4, 1.7), 22), ("equipo", (0.0, -4.2, 1.7), (4.2, -3.6, 0.9), 22),
                     ("trasera", (-6.5, 13.0, 1.8), (-3.5, 5.6, 1.5), 28), ("interior", (-5.6, 2.9, 1.65), (-1.6, 4.9, 1.3), 14),
                     ("sectores", (9.5, -8.0, 30.0), (4.0, 4.3, 40.8), 40)],
    "MIL_1_almacen": [("acceso", (-11.0, -45.0, 2.2), (-8.0, -10.0, 2.5), 24), ("anden", (-3.0, -9.5, 1.7), (-12.0, 0.0, 2.6), 22),
                      ("puerta", (-2.6, -4.0, 1.7), (-5.4, 0.0, 2.2), 24), ("racks", (-10.0, 2.4, 2.9), (-10.0, 12.0, 2.6), 16),
                      ("jaula", (6.5, 9.0, 2.9), (6.5, 14.0, 1.8), 18), ("perimetro", (-27.0, -27.0, 2.5), (-18.0, -10.0, 3.0), 28),
                      ("avanzada", (-4.5, -16.0, 1.7), (6.0, -10.5, 1.6), 22)],
    "ESC_1_escuela": _esc({      # coordenadas de planta (origen en la esquina de la fachada), como en esc_builder
        "hero": ((57.0, -21.0, 5.2), (27.0, 6.0, 3.6), 30), "frente": ((17.5, -21.0, 1.75), (21.5, 0.0, 3.6), 24), "entrada": ((25.5, -9.4, 1.7), (21.6, -1.0, 2.0), 22),
        "derrumbe": ((52.5, -8.5, 1.9), (41.0, 4.0, 3.4), 22), "costado": ((-10.5, 2.0, 1.75), (1.0, 24.0, 3.2), 22), "aerea": ((66.0, -28.0, 34.0), (24.0, 26.0, 1.0), 32),
        "cerca": ((12.0, -21.5, 1.7), (20.0, -12.0, 1.4), 26), "patio": ((12.6, 12.6, 5.6), (27.0, 28.0, 0.3), 19), "patio2": ((33.6, 34.6, 2.0), (18.0, 17.0, 1.2), 20),
        "azotea": ((12.0, -1.0, 11.4), (24.0, 7.0, 7.9), 24), "vestibulo": ((26.0, 7.2, 2.1), (19.6, 1.4, 1.3), 18), "pasillo": ((3.0, 9.0, 2.05), (30.0, 9.3, 1.4), 22),
        "guardia": ((15.6, 7.2, 2.2), (10.8, 1.6, 1.2), 18), "enfermeria": ((1.0, 7.3, 2.3), (8.2, 1.8, 1.0), 18), "bodega": ((35.0, 7.2, 2.2), (30.0, 1.4, 1.1), 18),
        "comedor": ((7.1, 12.6, 2.3), (2.0, 22.5, 1.0), 19), "cocina": ((7.2, 36.0, 2.3), (2.0, 29.5, 1.1), 18), "armeria": ((38.2, 19.6, 2.3), (43.8, 12.8, 1.0), 18),
        "taller": ((39.6, 29.4, 2.3), (43.8, 22.5, 1.0), 18), "dorm1": ((15.4, 7.4, 5.9), (4.0, 2.2, 4.7), 18), "dorm2": ((26.4, 7.4, 5.9), (34.0, 2.0, 4.8), 18),
        "dorm3": ((7.4, 11.0, 5.9), (1.8, 18.0, 4.7), 18), "dorm4": ((6.4, 29.4, 5.9), (1.8, 22.4, 4.7), 18), "mando": ((25.2, 1.2, 5.9), (18.6, 6.2, 4.7), 18),
        "aula": ((38.4, 20.0, 6.0), (43.6, 12.0, 4.7), 18), "municiones": ((38.6, 29.2, 5.9), (43.8, 22.6, 4.7), 18), "celda": ((38.3, 31.4, 5.8), (43.8, 35.0, 4.7), 18),
        "nido": ((36.9, 7.3, 5.9), (43.2, 2.0, 4.7), 18), "galeria": ((9.9, 34.5, 5.7), (9.0, 14.0, 4.8), 24), "gimnasio": ((23.2, 39.6, 3.4), (20.0, 55.0, 1.0), 18),
        "gimnasio2": ((33.4, 55.6, 4.4), (13.0, 41.0, 0.6), 18), "escalera": ((15.8, 18.2, 1.9), (11.0, 24.4, 2.2), 20),
        "barricada": ((18.9, -8.8, 1.75), (14.4, -4.4, 0.7), 26), "firme": ((20.6, 15.4, 1.65), (16.2, 20.6, 0.1), 26)}),
    "PAR_1_parque": _esc({       # coordenadas de planta, como en par_builder
        "aerea": ((92.0, -26.0, 34.0), (36.0, 30.0, 0.0), 32), "aerea2": ((-16.0, 86.0, 30.0), (36.0, 32.0, 0.0), 32), "entrada": ((36.0, -11.0, 2.4), (36.0, 10.0, 1.7), 24),
        "calle": ((20.0, -7.0, 1.9), (36.0, 0.5, 1.8), 24), "nido": ((39.6, 7.5, 1.75), (31.5, 1.5, 1.0), 22), "fogata": ((41.8, 20.8, 1.8), (35.2, 15.5, 0.4), 22),
        "plaza": ((18.0, 37.5, 1.8), (30.0, 22.0, 0.8), 22), "comedor": ((22.3, 23.4, 1.7), (20.6, 31.0, 1.0), 20), "tiendas": ((41.2, 12.6, 1.75), (45.8, 11.6, 0.9), 20), "tiendas2": ((21.8, 6.2, 1.75), (20.2, 13.0, 0.9), 20),
        "quiosco": ((36.0, 20.6, 2.0), (36.0, 31.0, 3.0), 22), "mando": ((37.6, 28.7, 2.85), (34.6, 32.6, 1.9), 18), "concha": ((35.5, 48.0, 2.6), (32.5, 55.5, 1.9), 21),
        "gradas": ((35.2, 49.2, 2.95), (29.5, 41.0, 1.0), 19), "jefe": ((25.4, 54.1, 1.75), (22.0, 57.6, 0.9), 18), "municion": ((44.2, 55.3, 1.75), (41.2, 57.9, 0.75), 18),
        "bodega": ((33.2, 41.2, 1.65), (29.5, 43.6, 0.8), 18), "cancha": ((71.5, 27.5, 7.5), (58.0, 43.0, 0.5), 25), "taller": ((61.5, 43.0, 1.9), (54.5, 47.5, 1.0), 22),
        "partes": ((59.6, 37.8, 1.75), (63.6, 41.3, 0.3), 22), "contenedores": ((61.0, 49.5, 2.0), (67.0, 55.5, 1.2), 22), "armas": ((66.9, 57.0, 1.75), (61.0, 57.0, 1.1), 20),
        "granadas": ((68.3, 48.0, 1.75), (68.3, 54.0, 1.0), 20), "torre": ((41.5, 27.5, 2.2), (48.5, 31.0, 3.0), 21), "juegos": ((51.0, 24.6, 4.6), (61.0, 12.0, 0.3), 24),
        "domo": ((61.0, 13.8, 1.6), (64.0, 17.5, 0.7), 22), "tiro": ((53.7, 7.4, 1.7), (67.0, 6.0, 0.8), 28), "huerto": ((2.0, 46.6, 2.6), (12.0, 55.0, 0.3), 22),
        "guardia": ((10.3, 14.8, 1.83), (5.4, 17.4, 0.9), 18), "dormitorio": ((10.3, 20.0, 1.83), (5.0, 27.0, 0.8), 18), "enfermeria": ((8.4, 21.3, 1.83), (3.6, 19.6, 0.8), 18),
        "cocina": ((10.2, 33.4, 1.83), (4.2, 29.6, 0.9), 18), "despensa": ((10.3, 34.7, 1.83), (4.0, 37.5, 0.9), 18), "banos": ((10.3, 39.7, 1.83), (4.0, 42.6, 0.9), 18),
        "portal": ((12.5, 14.6, 1.83), (12.4, 30.0, 1.1), 22), "ventanilla": ((16.8, 28.0, 1.9), (11.0, 32.5, 1.1), 21), "azotea": ((2.6, 12.6, 8.0), (8.0, 27.0, 3.4), 24),
        "espalda": ((0.7, 28.0, 1.75), (2.6, 38.0, 1.6), 20), "barda": ((4.5, 6.5, 1.8), (0.5, 14.0, 1.2), 22)}, (36.0, 31.0, 0.0)),
    "MIL_2_avanzada": [("frente", (-2.5, -13.0, 1.7), (0.0, -2.0, 1.5), 24), ("mostrador", (0.0, -5.8, 1.6), (-1.0, -1.5, 1.1), 22),
                       ("dentro", (-4.2, -1.8, 1.6), (2.0, 1.8, 1.2), 16), ("lado", (9.0, 4.0, 1.7), (0.0, 0.5, 1.5), 24)],
}


class NT:
    def __init__(self, mat):
        mat.use_nodes = True
        self.t = mat.node_tree
        self.t.nodes.clear()

    def n(self, kind, **kw):
        node = self.t.nodes.new(kind)
        for k, v in kw.items():
            if k.startswith("i_"):
                node.inputs[k[2:].replace("_", " ")].default_value = v
            else:
                setattr(node, k, v)
        return node

    def l(self, a, b):
        self.t.links.new(a, b)


def img(path, non_color=False):
    im = bpy.data.images.load(path, check_existing=True)
    if non_color:
        im.colorspace_settings.name = "Non-Color"
    return im


def tex(nt, path, uv, non_color=False):
    t = nt.n("ShaderNodeTexImage")
    t.image = img(path, non_color)
    nt.l(uv, t.inputs[0])
    return t


def normal_dx(nt, t):
    """Mapa DirectX del kit -> espacio tangente de Blender (OpenGL): verde invertido."""
    sep = nt.n("ShaderNodeSeparateColor")
    nt.l(t.outputs[0], sep.inputs[0])
    inv = nt.n("ShaderNodeMath", operation="SUBTRACT", i_Value=1.0)
    inv.inputs[0].default_value = 1.0
    nt.l(sep.outputs[1], inv.inputs[1])
    comb = nt.n("ShaderNodeCombineColor")
    nt.l(sep.outputs[0], comb.inputs[0])
    nt.l(inv.outputs[0], comb.inputs[1])
    nt.l(sep.outputs[2], comb.inputs[2])
    nm = nt.n("ShaderNodeNormalMap")
    nt.l(comb.outputs[0], nm.inputs["Color"])
    return nm


def lerp1(nt, b_socket, alpha):
    """lerp(1, b, alpha) en color."""
    mx = nt.n("ShaderNodeMix", data_type="RGBA", blend_type="MIX")
    mx.inputs[0].default_value = alpha
    mx.inputs[6].default_value = (1, 1, 1, 1)
    nt.l(b_socket, mx.inputs[7])
    return mx.outputs[2]


def build_material(name, spec, tdir_c, tdir_m):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    nt = NT(mat)
    out = nt.n("ShaderNodeOutputMaterial")
    b = nt.n("ShaderNodeBsdfPrincipled")
    nt.l(b.outputs[0], out.inputs[0])
    kind = spec["maestro"]
    uvn = nt.n("ShaderNodeUVMap", uv_map="UVMap")
    vc = nt.n("ShaderNodeVertexColor", layer_name="Color")
    if kind == "M_BLK_Atlas":
        T = spec["texturas"]
        bc = tex(nt, os.path.join(tdir_m, T["BC"] + ".jpg"), uvn.outputs[0])
        nm = normal_dx(nt, tex(nt, os.path.join(tdir_m, T["N"] + ".png"), uvn.outputs[0], True))
        orm = nt.n("ShaderNodeSeparateColor")
        nt.l(tex(nt, os.path.join(tdir_m, T["ORM"] + ".png"), uvn.outputs[0], True).outputs[0], orm.inputs[0])
        nt.l(bc.outputs[0], b.inputs["Base Color"])
        nt.l(nm.outputs[0], b.inputs["Normal"])
        nt.l(orm.outputs[1], b.inputs["Roughness"])
        nt.l(orm.outputs[2], b.inputs["Metallic"])
    elif kind == "M_BLK_Repetible":
        T = spec["texturas"]
        sc = nt.n("ShaderNodeVectorMath", operation="SCALE", i_Scale=spec["UVEscala"])
        nt.l(uvn.outputs[0], sc.inputs[0])
        k_ = spec["UVEscala"]                                 # UE escala desde la esquina de arriba (v' = 1 - v): mismo arranque que en el motor
        ad = nt.n("ShaderNodeVectorMath", operation="ADD")
        nt.l(sc.outputs[0], ad.inputs[0])
        ad.inputs[1].default_value = (0.0, 1.0 - k_, 0.0)
        sc = ad
        bc = tex(nt, os.path.join(tdir_c, T["BC"] + ".png"), sc.outputs[0])
        sc2 = nt.n("ShaderNodeVectorMath", operation="SCALE", i_Scale=spec["UVEscala"] * 0.21)
        nt.l(uvn.outputs[0], sc2.inputs[0])
        bcm = tex(nt, os.path.join(tdir_c, T["BC"] + ".png"), sc2.outputs[0])
        lum = nt.n("ShaderNodeRGBToBW")
        nt.l(bcm.outputs[0], lum.inputs[0])
        div = nt.n("ShaderNodeMath", operation="DIVIDE")
        nt.l(lum.outputs[0], div.inputs[0])
        div.inputs[1].default_value = spec["LumaMedia"]
        macro = nt.n("ShaderNodeMix", data_type="FLOAT")
        macro.inputs[0].default_value = spec["MacroFuerza"]
        macro.inputs[2].default_value = 1.0
        nt.l(div.outputs[0], macro.inputs[3])
        tint = nt.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        tint.inputs[0].default_value = 1.0
        nt.l(bc.outputs[0], tint.inputs[6])
        tint.inputs[7].default_value = (*spec["Tinte"], 1)
        c1 = nt.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        c1.inputs[0].default_value = 1.0
        nt.l(tint.outputs[2], c1.inputs[6])
        nt.l(lerp1(nt, vc.outputs[0], spec["PesoVC"]), c1.inputs[7])
        c2 = nt.n("ShaderNodeVectorMath", operation="SCALE")
        nt.l(c1.outputs[2], c2.inputs[0])
        nt.l(macro.outputs[0], c2.inputs["Scale"])
        nt.l(c2.outputs[0], b.inputs["Base Color"])
        nm = normal_dx(nt, tex(nt, os.path.join(tdir_c, T["N"] + ".png"), sc.outputs[0], True))
        nt.l(nm.outputs[0], b.inputs["Normal"])
        orm = nt.n("ShaderNodeSeparateColor")
        nt.l(tex(nt, os.path.join(tdir_c, T["ORM"] + ".png"), sc.outputs[0], True).outputs[0], orm.inputs[0])
        nt.l(orm.outputs[1], b.inputs["Roughness"])
        nt.l(orm.outputs[2], b.inputs["Metallic"])
    elif kind == "M_BLK_Color":
        c = nt.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        c.inputs[0].default_value = 1.0
        c.inputs[6].default_value = (*spec["Color"], 1)
        nt.l(lerp1(nt, vc.outputs[0], spec["PesoVC"]), c.inputs[7])
        nt.l(c.outputs[2], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = spec["Rugosidad"]
        b.inputs["Metallic"].default_value = spec["Metal"]
    elif kind == "M_BLK_Vidrio":
        sc = nt.n("ShaderNodeVectorMath", operation="SCALE", i_Scale=spec["EscalaSuciedad"])
        nt.l(uvn.outputs[0], sc.inputs[0])
        g = tex(nt, os.path.join(tdir_c, spec["texturas"]["Suciedad"] + ".png"), sc.outputs[0], True)
        r = nt.n("ShaderNodeMapRange", i_To_Min=spec["RugosidadLimpia"], i_To_Max=spec["RugosidadSucia"])
        nt.l(g.outputs[0], r.inputs[0])
        nt.l(r.outputs[0], b.inputs["Roughness"])
        tr = nt.n("ShaderNodeMapRange", i_To_Min=1.0 - spec["OpacidadLimpia"], i_To_Max=1.0 - spec["OpacidadSucia"])
        nt.l(g.outputs[0], tr.inputs[0])
        nt.l(tr.outputs[0], b.inputs["Transmission Weight"])
        b.inputs["Base Color"].default_value = (0.82, 0.88, 0.86, 1)          # tinte de la transmisión (vidrio común verdoso)
        b.inputs["IOR"].default_value = 1.52
    elif kind == "M_BLK_Grafiti":
        t = tex(nt, os.path.join(tdir_m, spec["texturas"]["BC"] + ".png"), uvn.outputs[0])
        nt.l(t.outputs[0], b.inputs["Base Color"])
        nt.l(t.outputs[1], b.inputs["Alpha"])
        b.inputs["Roughness"].default_value = spec["Rugosidad"]
    mat.use_backface_culling = not spec.get("dos_caras", False)
    return mat


def _centro(kit, p):
    """Centro de la caja de la pieza en sus ejes de Blender, leído del encabezado del GLB (los cables tienen el origen lejos de su malla)."""
    with open(os.path.join(kit, p["archivo"]), "rb") as h:
        b = h.read(20)
        j = json.loads(h.read(int.from_bytes(b[12:16], "little")))
    A = [j["accessors"][q["attributes"]["POSITION"]] for m in j["meshes"] for q in m["primitives"]]
    c = [(min(a["min"][i] for a in A) + max(a["max"][i] for a in A)) / 2 for i in range(3)]
    return Vector((c[0], -c[2], c[1]))


def _detalle(f, vistas, kit):
    """Qué piezas ve cada tanda y con cuánto detalle: completas a menos de 9 m de la cámara; más lejos se aligeran (en Unreal lo hace Nanite)."""
    out, cen = {}, [_centro(kit, p) for p in f["piezas"]]
    for q in f["instancias"]:
        dim = f["piezas"][q["p"]].get("dim_m", (4, 4, 4))
        ra = 0.5 * math.sqrt(sum(x * x for x in dim))
        z0 = Matrix(q["r"]) @ cen[q["p"]] + Vector(q["t"])
        for (_, c, t, lens) in vistas:
            e, v = (Vector(t) - Vector(c)).normalized(), z0 - Vector(c)
            prof = v.dot(e)
            if prof < -ra - 1.5 or (c[2] < 6.5 and v.length - ra > 45):
                continue
            if (v - e * prof).length - max(prof, 0) * 1.15 * 18 / lens > ra + 10:      # muy fuera de cuadro: ni su sombra entra
                continue
            d = max(0.0, v.length - ra)
            k = 1.0 if d < 9 else 0.5 if d < 16 else 0.2 if d < 30 else 0.08
            out[q["p"]] = max(out.get(q["p"], 0.0), k)
    return out


def _aligera(o, k):
    sc = bpy.context.scene
    if o.name not in sc.collection.all_objects:
        sc.collection.objects.link(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = k
    viejo, nuevo = o.data, bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = nuevo
    bpy.data.meshes.remove(viejo)
    return nuevo


def pon_piezas(kit, d, sc, vistas=None):
    """Piezas compartidas de la ficha: una malla por archivo y un objeto enlazado por instancia (como el importador de Unreal)."""
    f = json.load(open(os.path.join(kit, d["ficha"])))
    lib = {}
    det = _detalle(f, vistas, kit) if vistas else None
    for i, p in enumerate(f["piezas"]):
        lib[i] = []
        if det is not None and i not in det:
            continue
        for m in (p, p.get("vidrio")):
            if m:
                before = set(bpy.data.objects)
                bpy.ops.import_scene.gltf(filepath=os.path.join(kit, m["archivo"]))
                for o in set(bpy.data.objects) - before:
                    if o.type == "MESH":
                        o.data.transform(o.matrix_world)
                        if det is not None and det[i] < 1.0 and len(o.data.polygons) > 8000:
                            o.data = _aligera(o, max(det[i], 4000 / len(o.data.polygons)))
                        lib[i].append(o.data)
                    bpy.data.objects.remove(o)
    for q in f["instancias"]:
        M = Matrix([r + [t] for r, t in zip(q["r"], q["t"])] + [[0, 0, 0, 1]])
        for me in lib[q["p"]]:
            o = bpy.data.objects.new(me.name, me)
            o["pieza"] = q["p"]
            sc.collection.objects.link(o)
            o.matrix_world = M
    print("[preview] piezas", len(lib), "instancias", len(f["instancias"]), flush=True)


AUDIT_VIEWS = {   # --audit: recorrido a la altura de los ojos por cada zona (revisión de coherencia, render_qa/ue5/auditoria)
    "MIL_1_almacen": [
        ("a_ecp_entrada", (-10.0, -43.0, 1.7), (-11.0, -26.0, 1.3), 24), ("a_ecp_pluma", (-8.6, -31.8, 1.7), (-12.8, -24.5, 1.2), 22),
        ("a_porton_afuera", (-8.4, -26.6, 1.7), (-11.0, -17.0, 1.6), 22), ("a_porton_adentro", (-11.0, -18.5, 1.7), (-12.0, -2.0, 2.0), 22),
        ("a_escalera_anden", (-23.0, -4.6, 1.7), (-20.0, -2.4, 0.8), 22), ("a_pararrayos", (-23.0, 3.6, 1.7), (-20.0, 0.6, 2.4), 24),
        ("a_muros_t_tienda", (4.5, -15.6, 1.7), (12.5, -18.8, 1.4), 22),
        ("a_torre_base", (-17.5, -11.5, 1.7), (-21.6, -16.0, 2.5), 22), ("a_puesto_tirador", (-4.0, -13.5, 1.7), (-5.5, -17.7, 0.7), 24),
        ("a_tienda_llegada", (-3.0, -12.0, 1.7), (7.0, -11.0, 1.6), 22), ("a_tienda_mostrador", (4.6, -10.2, 1.65), (7.4, -10.2, 1.1), 20),
        ("a_tienda_norte", (5.0, -2.8, 1.7), (9.5, -6.5, 1.5), 22), ("a_tienda_trasera", (18.0, -8.0, 1.7), (14.0, -12.5, 0.8), 22),
        ("a_patio_oriente", (12.5, -1.5, 1.7), (18.5, 8.0, 3.0), 22), ("a_rampa_puerta", (3.5, -3.8, 1.7), (-4.2, 0.0, 2.2), 22),
        ("a_anden", (-12.0, -9.0, 1.7), (-12.0, 0.0, 2.5), 22), ("a_poniente", (-22.0, -4.0, 1.7), (-22.0, 10.0, 2.0), 22),
        ("a_fondo", (-18.0, 19.5, 1.7), (8.0, 19.5, 2.0), 22), ("a_pasillo_racks", (-18.5, 14.2, 2.9), (-3.0, 14.2, 2.4), 18),
        ("a_recibo", (-2.5, 1.4, 2.9), (-14.0, 4.0, 1.6), 18), ("a_jaula", (6.5, 11.0, 2.9), (6.5, 15.0, 1.8), 20),
        ("a_banco", (5.6, 3.2, 2.9), (5.6, 0.4, 1.8), 20), ("a_cortina_dentro", (-16.25, 5.0, 2.9), (-16.25, 0.0, 3.0), 20)],
    "MIL_2_avanzada": [
        ("a_frente", (-1.0, -14.0, 1.7), (-1.0, -3.0, 1.4), 24), ("a_mostrador_cliente", (-1.2, -4.7, 1.65), (-1.2, -2.0, 1.0), 20),
        ("a_dentro_entrada", (-4.3, 0.0, 1.75), (3.0, 0.0, 1.2), 18), ("a_dentro_fondo", (3.5, -1.5, 1.75), (-3.5, 1.8, 1.2), 18),
        ("a_trasera", (2.0, 9.5, 1.7), (2.0, 3.0, 1.2), 22), ("a_hesco_red", (-9.0, -12.0, 1.7), (-3.0, -6.0, 1.5), 22),
        ("a_testero_este", (9.5, -2.0, 1.7), (4.9, 0.0, 1.5), 22), ("a_cables_testero", (8.0, 2.8, 1.6), (5.0, 0.8, 1.0), 22),
        ("a_generador", (4.0, 9.0, 1.7), (1.6, 6.0, 0.5), 22), ("a_letrero_hesco", (2.0, -14.5, 1.7), (5.1, -11.0, 0.8), 22)],
}


def main():
    argv = sys.argv
    bid = argv[argv.index("--id") + 1]
    if "--audit" in argv:                                     # solo el recorrido de auditoría, en su propia carpeta
        EXTRA_VIEWS[bid] = AUDIT_VIEWS.get(bid, [])
        argv = argv + ["--out", os.path.join(ENT, "render_qa", "ue5", "auditoria"), "--solo", ",".join(v[0] for v in EXTRA_VIEWS[bid])]
    kit = os.path.abspath(argv[argv.index("--kit") + 1] if "--kit" in argv else os.path.join(ENT, "..", "kit_ue5"))
    out = argv[argv.index("--out") + 1] if "--out" in argv else os.path.join(ENT, "render_qa", "ue5")
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 64
    solo = set(argv[argv.index("--solo") + 1].split(",")) if "--solo" in argv else None     # p. ej. --solo playa,mar
    os.makedirs(out, exist_ok=True)
    man = json.load(open(os.path.join(kit, "manifiesto.json")))
    d = man["modelos"][bid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for parte, info in d["mallas"].items():
        if parte == "Colision":
            continue
        bpy.ops.import_scene.gltf(filepath=os.path.join(kit, info["archivo"]))
    if d.get("ficha"):
        ligera = solo and "exterior" not in solo and "--todo" not in argv
        pon_piezas(kit, d, sc, [v for v in EXTRA_VIEWS.get(bid, ()) if v[0] in solo] if ligera else None)
    specs = dict(man["materiales"])
    specs.update(d["materiales_atlas"])
    for (cid, (cx, cy, cz), rot) in COMPANIONS.get(bid, ()):     # piezas sueltas que van junto al modelo (p. ej. MIL_2 junto a MIL_1)
        if cid not in man["modelos"]:
            continue
        before = set(bpy.data.objects)
        for parte, info in man["modelos"][cid]["mallas"].items():
            if parte != "Colision":
                bpy.ops.import_scene.gltf(filepath=os.path.join(kit, info["archivo"]))
        for o in set(bpy.data.objects) - before:
            if o.parent is None:
                o.matrix_world = Matrix.Translation((cx, cy, cz)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ o.matrix_world
        specs.update(man["modelos"][cid].get("materiales_atlas", {}))
    tdir_c = os.path.join(kit, "comun", "texturas")
    tdir_m = os.path.join(kit, "modelos", bid, "texturas")
    built = {}
    for me in {o.data.name: o.data for o in bpy.data.objects if o.type == "MESH"}.values():
        if len(me.color_attributes):
            me.color_attributes[0].name = "Color"
        for i, m in enumerate(me.materials):
            key = m.name.split(".")[0]
            if key not in specs:
                continue
            if key not in built:
                built[key] = build_material(f"PV_{key}", specs[key], tdir_c, tdir_m)
            me.materials[i] = built[key]
    # suelo, cielo y sol
    gm = bpy.data.materials.new("suelo")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.31, 0.29, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    if bid.startswith("MUE_"):
        # muelle: playa (z 0) que baja bajo la cubierta hasta el lecho y mar a su nivel (el kit no trae ni una ni otro)
        lv = d.get("niveles_m", {})
        sea = float(lv.get("mar", -0.5))
        gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.46, 0.40, 0.31, 1)
        me = bpy.data.meshes.new("playa")
        me.from_pydata([(-220, -160, 0.0), (220, -160, 0.0), (220, -1.0, 0.0), (-220, -1.0, 0.0), (220, 30, -4.0),
                        (-220, 30, -4.0), (220, 260, -8.0), (-220, 260, -8.0)], [], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)])
        g = bpy.data.objects.new("playa", me)
        sc.collection.objects.link(g)
        g.data.materials.append(gm)
        wm = bpy.data.materials.new("mar")
        wm.use_nodes = True
        pb = wm.node_tree.nodes["Principled BSDF"]
        pb.inputs["Base Color"].default_value = (0.02, 0.06, 0.07, 1)
        pb.inputs["Roughness"].default_value = 0.06
        pb.inputs["Transmission Weight"].default_value = 0.6
        pb.inputs["IOR"].default_value = 1.33
        me = bpy.data.meshes.new("mar")
        me.from_pydata([(-220, -6.0, sea), (220, -6.0, sea), (220, 260, sea), (-220, 260, sea)], [], [(0, 1, 2, 3)])
        wo = bpy.data.objects.new("mar", me)
        sc.collection.objects.link(wo)
        wo.data.materials.append(wm)
    else:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -0.001))
        g = bpy.context.active_object
        g.data.materials.append(gm)
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.52, 0.64, 0.82, 1)     # cielo de día
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
    sun = bpy.data.lights.new("sol", "SUN")
    sun.energy = 3.2
    sun.angle = math.radians(1.0)
    sun.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new("sol", sun)
    so.rotation_euler = (math.radians(50), 0, math.radians(215))
    sc.collection.objects.link(so)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    if bid.startswith(("ESC_", "PAR_")):                      # 45 M de triángulos en escena: aceleración compacta y sin deshacer
        sc.cycles.debug_use_compact_bvh = True
        sc.render.use_persistent_data = False
        bpy.context.preferences.edit.use_global_undo = False
    sc.cycles.samples = samples
    try:
        sc.cycles.use_denoising = True
    except Exception:  # noqa: BLE001
        pass
    sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in argv[argv.index("--res") + 1].split("x")) if "--res" in argv else (1600, 900)
    if os.environ.get("THR"):
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["THR"])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    mm = d["medidas_m"]
    ctr = Vector([(a + b) / 2 for a, b in zip(mm["min"], mm["max"])])
    R = Vector((mm["x"], mm["y"], mm["z"])).length / 2

    def look(c, tgt, lens=35):
        cam.location = c
        cam.rotation_euler = (Vector(tgt) - Vector(c)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens

    az, el = math.radians(-35), math.radians(12)
    dist = R / math.sin(math.radians(22)) * 0.95
    look(ctr + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist, ctr)
    sc.render.filepath = os.path.join(out, f"{bid}_ue5_exterior.png")
    if solo is None or "exterior" in solo:
        bpy.ops.render.render(write_still=True)
        print("[preview] exterior", sc.render.filepath, flush=True)
    if bid.startswith(("HOS_", "GRA_", "COM_", "MIL_", "ESC_", "PAR_")):        # en uso: luminarias encendidas (focos de la ficha)
        for i, p in enumerate(d.get("focos_m_blender", [])):
            gra = bid.startswith(("GRA_", "ESC_", "PAR_"))
            Lf = bpy.data.lights.new(f"foco{i}", "POINT" if gra else "AREA")   # granero: foco desnudo de 100 W
            Lf.energy = 140.0 if gra else (320.0 if bid.startswith("MIL_1") else 30.0)    # almacén: luminarias de nave a 7 m
            if gra:
                Lf.shadow_soft_size = 0.05
            else:
                Lf.size = 1.1
            Lf.color = (1.0, 0.86, 0.66) if gra else (1.0, 0.97, 0.92)
            lf = bpy.data.objects.new(f"foco{i}", Lf)
            lf.location = (p[0], p[1], p[2] - 0.01)
            sc.collection.objects.link(lf)
    piezas = [o for o in bpy.data.objects if "pieza" in o]
    for (nm, c, t, lens) in EXTRA_VIEWS.get(bid, ()):
        if solo is not None and nm not in solo:
            continue
        for o in piezas:                                             # modelo grande: fuera de cuadro o muy lejos no se carga a la escena
            bb = [o.matrix_world @ Vector(q) for q in o.bound_box]
            e = Vector(t) - Vector(c)
            o.hide_render = max((q - Vector(c)).dot(e.normalized()) for q in bb) < -1.5 or \
                (c[2] < 6.5 and "--todo" not in argv and min((q - Vector(c)).length for q in bb) > 45)
        look(Vector(c), t, lens=lens)
        sc.render.filepath = os.path.join(out, f"{bid}_ue5_{nm}.png")
        bpy.ops.render.render(write_still=True)
        print("[preview]", nm, sc.render.filepath, flush=True)
    if not os.path.exists(os.path.join(ENT, "visor", "recorrido", f"shots_{PREFIX[bid]}.json")):
        return
    shots = json.load(open(os.path.join(ENT, "visor", "recorrido", f"shots_{PREFIX[bid]}.json")))
    s = next((x for x in shots if x.get("lampA")), shots[0])
    for k in ("lampA", "lampB"):
        if s.get(k):
            L = bpy.data.lights.new(k, "POINT")
            L.energy = 60.0
            L.shadow_soft_size = 0.03
            L.color = (1.0, 0.85, 0.65)
            lo = bpy.data.objects.new(k, L)
            lo.location = s[k]
            sc.collection.objects.link(lo)
    if solo is not None and "interior" not in solo:
        return
    look(Vector(s["cam"]), s["tgt"], lens=18)
    sc.render.filepath = os.path.join(out, f"{bid}_ue5_interior.png")
    bpy.ops.render.render(write_still=True)
    print("[preview] interior", sc.render.filepath, flush=True)


if __name__ == "__main__":
    main()
