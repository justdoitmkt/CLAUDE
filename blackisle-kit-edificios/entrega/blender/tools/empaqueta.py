"""empaqueta.py — ZIP de un modelo por partes de menos de 96 MB (límite de GitHub: 100 MB) y ZIP base (manifiesto, importador, instrucciones y texturas de
la serie de saqueadores). No toca ningún otro ZIP (R-DESCARGAS).
Uso: python tools/empaqueta.py <kit> <ID> [--base] [--out carpeta]"""
import json
import os
import sys
import zipfile
import zlib
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
DESC = os.path.abspath(os.path.join(HERE, "..", "..", "..", "kit_ue5_descargas"))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "kit_ue5"))
TOPE = 96_000_000


def peso(p):
    return len(zlib.compress(open(p, "rb").read(), 6)) + 400


def escribe(z, L):
    tmp = z + ".tmp"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as f:
        for (src, arc) in sorted(L, key=lambda q: q[1]):
            f.write(src, arc)
    assert zipfile.ZipFile(tmp).testzip() is None
    os.replace(tmp, z)
    return os.path.basename(z), os.path.getsize(z), len(L)


def main():
    kit, bid = os.path.abspath(sys.argv[1]), sys.argv[2]
    out = os.path.abspath(sys.argv[sys.argv.index("--out") + 1]) if "--out" in sys.argv else DESC
    md = os.path.join(kit, "modelos", bid)
    F = [os.path.join(d, f) for d, _, fs in os.walk(md) for f in fs]
    ficha = json.load(open(os.path.join(md, f"{bid}.json")))
    falta = [q["archivo"] for q in list(ficha["mallas"].values()) + ficha["piezas"] + [p["vidrio"] for p in ficha["piezas"] if "vidrio" in p] if not os.path.exists(os.path.join(kit, q["archivo"]))]
    assert not falta, falta
    trabajos = []
    with ProcessPoolExecutor(3) as ex:
        W = dict(zip(F, ex.map(peso, F, chunksize=8)))
        principales = [f for f in F if os.sep + "piezas" + os.sep not in f]
        partes = [[sum(W[f] for f in principales), principales]]
        for f in sorted((f for f in F if f not in principales), key=lambda f: -W[f]):
            p = next((p for p in partes if p[0] + W[f] < TOPE), None)
            if p is None:
                partes.append([0, []])
                p = partes[-1]
            p[0] += W[f]
            p[1].append(f)
        for i, (_, L) in enumerate(partes):
            trabajos.append((os.path.join(out, f"BLACKISLE_UE5_{bid}{'' if i == 0 else f'_parte{i + 1}'}.zip"), [(f, "kit_ue5/" + os.path.relpath(f, kit)) for f in L]))
        if "--base" in sys.argv:
            sys.path.insert(0, HERE)
            from kit_ue5_comun import SERIE_2
            L = [(os.path.join(REPO, "LEEME_UE5.md"), "kit_ue5/LEEME_UE5.md"), (os.path.join(kit, "manifiesto.json"), "kit_ue5/manifiesto.json"),
                 (os.path.join(REPO, "importar_blackisle.py"), "kit_ue5/importar_blackisle.py"), (os.path.join(kit, "comun", "texturas", "repetibles.json"), "kit_ue5/comun/texturas/repetibles.json")]
            L += [(os.path.join(kit, "comun", "texturas", f"T_BLK_{m}_{c}.png"), f"kit_ue5/comun/texturas/T_BLK_{m}_{c}.png") for m in SERIE_2 for c in ("BC", "N", "ORM")]
            trabajos.append((os.path.join(out, "BLACKISLE_UE5_base.zip"), L))
        for f in [ex.submit(escribe, *t) for t in trabajos]:
            n, b, k = f.result()
            print(f"{n:52s} {b / 1e6:7.1f} MB {k:4d} archivos", "" if b < 100_000_000 else "  <<<< PASA DE 100 MB")


if __name__ == "__main__":
    main()
