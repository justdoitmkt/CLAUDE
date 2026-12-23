"""texturas_escuela.py — repetibles de la escuela tomada por saqueadores (ESC_1_escuela), sin costura (todo en un toro).

Uso: /root/blk-venv/bin/python tools/texturas_escuela.py
Escribe en entrega/texturas/:
  T21_muro_crema.png      aplanado pintado crema, descascarado hasta el aplanado gris, con manchas de humedad (2,4 m)
  T22_muro_turquesa.png   guardapolvo turquesa descascarado hasta la capa crema y el aplanado (2,4 m)
  T23_muro_ladrillo.png   guardapolvo rojo ladrillo de los corredores (2,4 m)
  T24_duela.png           duela de cancha de 57 mm, barniz perdido por zonas y juntas abiertas (2,28 m)
  T25_lamina_gris.png     lámina esmaltada gris con rayones y saltaduras de óxido (1,2 m)
  T26_lamina_verde.png    la misma en verde escolar (1,2 m)
  T27_pizarron.png        pizarrón verde con gis borrado (2,4 m)
Parte de los repetibles que ya usa el kit (T2, K1, K5, M1), que también cierran en el toro.
"""
import os

import numpy as np
from PIL import Image, ImageFilter

from texturas_hospital import _wrap_noise

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.abspath(os.path.join(HERE, "..", "..", "texturas"))
N = 2048


def _load(fn, n=N, rep=1, gray=False):
    im = Image.open(os.path.join(TEX, fn)).convert("L" if gray else "RGB")
    im = im.resize((n // rep, n // rep), Image.LANCZOS)
    a = np.asarray(im, np.float32) / 255.0
    return np.tile(a, (rep, rep) if gray else (rep, rep, 1))


def _blur(a, r):
    """Desenfoque periódico (se repite el borde del toro)."""
    p = int(r * 3) + 2
    b = np.pad(a, p, mode="wrap")
    im = Image.fromarray(np.clip(b * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))
    return (np.asarray(im, np.float32) / 255.0)[p:-p, p:-p]


def _ss(a, e0, e1):
    t = np.clip((a - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def _relief(mask, k=1.6):
    """Luz rasante en el canto de una capa (mask = 1 donde la pintura sigue): claro arriba-izquierda, sombra abajo-derecha."""
    m = _blur(mask, 1.1)
    return (np.roll(m, (-2, -2), (0, 1)) - np.roll(m, (2, 2), (0, 1))) * k


def _save(a, fn):
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(TEX, fn), optimize=True)
    print("escrito", fn, a.shape[:2], "media", np.round(a.reshape(-1, 3).mean(0), 3))


def muro(paint, under, seed, loss, loss_under, damp):
    """Muro pintado de dos capas. loss / loss_under: fracción de superficie sin la capa de arriba / sin ninguna."""
    r = np.random.default_rng(seed)
    base = _load("T2_plaster_int_2k.png")
    lum = base.mean(2, keepdims=True)
    grey = np.array([0.62, 0.585, 0.52], np.float32) * (0.62 + 0.55 * lum)
    fine = _wrap_noise(N, 24, r, 5)
    big = _wrap_noise(N, 3, r, 3)
    peel = 0.55 * _load("K1_peel.png", gray=True) + 0.45 * np.roll(_load("K1_peel.png", rep=2, gray=True), (311, 733), (0, 1))
    peel = 0.72 * _blur(peel, 3.2) + 0.28 * peel                # sin la viruela de saltaduras de 1-2 cm del original
    v = 0.40 * peel + 0.46 * big + 0.14 * fine
    t1, t2 = np.quantile(v, 1 - loss), np.quantile(v, 1 - loss_under)
    has_top, has_mid = 1 - _ss(v, t1 - 0.003, t1 + 0.003), 1 - _ss(v, t2 - 0.003, t2 + 0.003)
    streak = _wrap_noise(N, 10, r, 4)
    streak = _blur(np.repeat(streak[:1], N, 0) * 0.6 + streak * 0.4, 5)
    grime = _ss(0.55 * big + 0.45 * streak, 0.44, 0.74)
    shade = (0.88 + 0.20 * fine + 0.10 * (lum[..., 0] - lum.mean()))[..., None]
    top = np.array(paint, np.float32) * shade
    mid = np.array(under, np.float32) * shade * 0.97
    img = grey * (1 - has_mid[..., None]) + mid * has_mid[..., None]
    img = img * (1 - has_top[..., None]) + top * has_top[..., None]
    img += (_relief(has_top, 0.17) + _relief(has_mid, 0.13))[..., None]
    img *= 1 - (damp * grime)[..., None] * np.array([0.72, 0.86, 1.0], np.float32)
    cr = _load("K5_cracks.png", gray=True)
    cr = _ss(cr if cr.mean() < 0.5 else 1 - cr, 0.62, 0.92) * _ss(big, 0.40, 0.62)
    img *= (1 - 0.55 * cr)[..., None]
    pits = _ss(np.random.default_rng(seed + 5).random((N, N)).astype(np.float32), 0.9992, 0.9996)
    img *= (1 - 0.5 * _blur(pits, 1.4) * 3).clip(0.4, 1)[..., None]
    return img


def duela(seed=61):
    r = np.random.default_rng(seed)
    n_b = 40                                               # 40 duelas de 57 mm = 2,28 m
    wood = _load("T20_triplay.png", rep=2)
    old = _load("T4_wood_weathered.png", rep=2)
    img = np.empty((N, N, 3), np.float32)
    joint = np.zeros((N, N), np.float32)
    ys = np.round(np.linspace(0, N, n_b + 1)).astype(int)
    raw = np.zeros((N, N), np.float32)
    for i in range(n_b):
        y0, y1 = ys[i], ys[i + 1]
        cuts = np.sort(r.choice(np.arange(0, N, 64), 3, replace=False))
        while np.diff(np.r_[cuts, cuts[0] + N]).min() < 380:
            cuts = np.sort(r.choice(np.arange(0, N, 64), 3, replace=False))
        for a, b in zip(cuts, np.r_[cuts[1:], cuts[0] + N]):
            xs = np.arange(a, b) % N
            oy, ox = int(r.integers(N)), int(r.integers(N))
            src = wood[(oy + np.arange(y1 - y0)) % N][:, (ox + np.arange(b - a)) % N]
            so = old[(oy + np.arange(y1 - y0)) % N][:, (ox + np.arange(b - a)) % N]
            g = (src.mean(2, keepdims=True) / max(src.mean(), 1e-3)) ** 1.6
            tone = np.array([0.56, 0.40, 0.25], np.float32) * r.uniform(0.80, 1.15) * np.array([1, r.uniform(0.95, 1.04), r.uniform(0.88, 1.06)])
            img[y0:y1, xs] = tone * (0.45 + 0.55 * g)
            raw[y0:y1, xs] = so.mean(2) / max(so.mean(), 1e-3)
            joint[y0:y1, a % N] = joint[y0:y1, (a + 1) % N] = 1
        w = 1 if r.random() < 0.7 else 3
        joint[y0:y0 + w] = 1
    big = _wrap_noise(N, 4, r, 4)
    worn = _ss(big + 0.16 * (raw - 1) + 0.10 * (_wrap_noise(N, 30, r, 4) - 0.5), 0.42, 0.66)[..., None]
    grey = np.array([0.40, 0.355, 0.30], np.float32) * (0.5 + 0.5 * raw[..., None])
    img = img * (1 - 0.82 * worn) + grey * 0.82 * worn
    stain = _ss(_wrap_noise(N, 3, r, 6), 0.50, 0.78)
    img *= (1 - 0.30 * stain)[..., None]
    img *= (1 - 0.82 * _blur(joint, 0.8))[..., None]
    return img


def lamina(color, seed):
    """Esmalte horneado sobre lámina: cáscara fina, rayones, saltaduras con óxido y chorreo hacia abajo."""
    r = np.random.default_rng(seed)
    rust = _load("M1_rust_metal.png")
    big, fine = _wrap_noise(N, 5, r, 5), _wrap_noise(N, 40, r, 3)
    v = 0.6 * _wrap_noise(N, 14, r, 5) + 0.4 * big
    chips = _ss(v, np.quantile(v, 0.965), np.quantile(v, 0.975))
    halo = _blur(chips, 14)
    drip = np.zeros_like(chips)
    acc = chips.copy()
    for k in range(1, 9):
        acc = np.maximum(acc * 0.80, 0)
        drip = np.maximum(drip, np.roll(acc, k * 14, 0))
    img = np.array(color, np.float32) * (0.90 + 0.14 * fine + 0.10 * (big - 0.5))[..., None]
    sc = np.zeros((N, N), np.float32)
    for _ in range(260):
        x, y, a, L = r.random() * N, r.random() * N, r.normal(0, 0.5) + (np.pi / 2 if r.random() < 0.4 else 0), int(r.uniform(30, 420))
        t = np.arange(L)
        sc[(y + np.sin(a) * t).astype(int) % N, (x + np.cos(a) * t).astype(int) % N] = r.uniform(0.3, 1.0)
    img = img + (_blur(sc, 0.7) * 0.5)[..., None] * (np.array([0.62, 0.62, 0.60], np.float32) - img)
    k = np.clip(0.55 * halo + 0.40 * _blur(drip, 4), 0, 0.75)[..., None]
    img = img * (1 - k) + (img * 0.35 + rust * 0.65) * k
    img = img * (1 - chips[..., None]) + rust * 0.9 * chips[..., None]
    return img + _relief(1 - chips, 0.30)[..., None]


def pizarron(seed=77):
    r = np.random.default_rng(seed)
    big, fine = _wrap_noise(N, 4, r, 5), _wrap_noise(N, 60, r, 2)
    sw = np.zeros((N, N), np.float32)
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    for _ in range(46):                                      # pasadas de borrador: arcos anchos de gis
        cx, cy, R, w = r.random() * N, r.random() * N, r.uniform(180, 620), r.uniform(26, 60)
        dx, dy = (xx - cx + N / 2) % N - N / 2, (yy - cy + N / 2) % N - N / 2
        d = np.abs(np.hypot(dx, dy) - R)
        a = np.arctan2(dy, dx)
        a0 = r.uniform(-np.pi, np.pi)
        c0 = r.uniform(0.2, 0.7)
        seg = _ss(np.cos(a - a0), c0, min(c0 + 0.45, 0.99)) * _ss(N / 2 - np.maximum(np.abs(dx), np.abs(dy)), 0, 160)
        sw += np.exp(-(d / w) ** 2) * seg * r.uniform(0.2, 0.7)
    chalk = np.clip(sw * (0.4 + 0.8 * fine) * 0.30 + 0.16 * _ss(big, 0.4, 0.7), 0, 0.42)[..., None]
    img = np.array([0.085, 0.175, 0.125], np.float32) * (0.85 + 0.3 * big)[..., None]
    return img * (1 - chalk) + np.array([0.74, 0.77, 0.72], np.float32) * chalk


if __name__ == "__main__":
    import sys
    jobs = {
        "T21_muro_crema.png": lambda: muro((0.82, 0.765, 0.615), (0.66, 0.66, 0.60), 21, 0.13, 0.085, 0.34),
        "T22_muro_turquesa.png": lambda: muro((0.27, 0.575, 0.545), (0.76, 0.72, 0.60), 22, 0.16, 0.075, 0.30),
        "T23_muro_ladrillo.png": lambda: muro((0.475, 0.205, 0.155), (0.76, 0.71, 0.58), 23, 0.18, 0.08, 0.30),
        "T24_duela.png": duela,
        "T25_lamina_gris.png": lambda: lamina((0.43, 0.45, 0.45), 25),
        "T26_lamina_verde.png": lambda: lamina((0.115, 0.25, 0.185), 26),
        "T27_pizarron.png": pizarron,
    }
    only = [a for a in sys.argv[1:] if a in jobs]
    for fn in only or jobs:
        _save(jobs[fn](), fn)
