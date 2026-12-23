"""Nombres de material que tienen especificación en el manifiesto del kit UE5 (tablas de bake_apt y tools/kit_ue5_comun)."""
import os
import re

import bake_apt as ba


def nombres():
    s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "kit_ue5_comun.py")).read()
    col = re.findall(r'"([a-z_0-9]+)"', re.search(r"COLOR_ONLY = \[(.*?)\]", s, re.S).group(1))
    return {f"BLK_{k}" for k in list(ba.TILE_TEX) + col} | {"BLK_glass"}
