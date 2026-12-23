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
  T28_firme.png           firme de concreto pulido a llana y gastado, sin marcas de cimbra: patio y azotea (3,0 m)
  T29_cascajo.png         cascajo fino y polvo de demolición: montones (1,5 m)
  T30_barniz_gastado.png  madera barnizada de mueble escolar, con el barniz perdido, rayones y cercos de vaso; veta en X (1,2 m)
  T31_corteza.png         corteza de leño, surcos en X (0,6 m)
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


def _aniso(cx, cy, r, octaves=3, n=N):
    """Ruido periódico estirado: cx celdas en X por cy en Y."""
    acc, amp, tot = np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        a, b = cx * 2 ** o, min(cy * 2 ** o, n)
        g = np.tile(r.random((b, a)).astype(np.float32), (3, 3))
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((n * 3, n * 3), Image.BICUBIC)
        acc += np.asarray(im, np.float32)[n:2 * n, n:2 * n] / 255.0 * amp
        tot += amp
        amp *= 0.55
    return acc / tot


def _piedras(seed, count, r0, r1, n=N):
    """Piedras sueltas: (altura 0..1, tono 0..1, máscara) por acumulación de elipses facetadas, de chica a grande, en el toro."""
    r = np.random.default_rng(seed)
    H, T = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for k in range(count):
        R0 = r0 + (r1 - r0) * r.random() ** 3.2
        m = int(R0 * 1.5) + 2
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        d = np.zeros_like(xx)
        for a in np.sort(r.random(int(r.integers(5, 9)))) * 2 * np.pi:           # polígono convexo: cascajo de arista viva
            d = np.maximum(d, (xx * np.cos(a) + yy * np.sin(a)) / (R0 * r.uniform(0.62, 1.0)))
        d = np.maximum(d, np.hypot(xx, yy) / (R0 * 1.35))
        h = np.clip((1 - d) * 3.2, 0, 1) * (0.55 + 0.45 * R0 / r1) * (1 + 0.25 * (xx * r.normal() + yy * r.normal()) / m)
        ys, xs = (int(r.integers(n)) + np.arange(-m, m + 1)) % n, (int(r.integers(n)) + np.arange(-m, m + 1)) % n
        ix = np.ix_(ys, xs)
        w = h > H[ix] * 0.9
        w &= h > 0.02
        H[ix] = np.where(w, h, H[ix])
        T[ix] = np.where(w, r.random(), T[ix])
    return H, T


def firme(seed=81):
    r = np.random.default_rng(seed)
    big, mid, fine = _wrap_noise(N, 3, r, 5), _wrap_noise(N, 11, r, 5), _wrap_noise(N, 90, r, 3)
    img = np.array([0.565, 0.545, 0.505], np.float32) * (0.80 + 0.22 * big + 0.16 * mid + 0.10 * fine)[..., None]
    v = 0.6 * mid + 0.4 * _wrap_noise(N, 26, r, 4)
    worn = _ss(v, np.quantile(v, 0.66), np.quantile(v, 0.90))                            # lechada perdida: se asoma el agregado
    H, T = _piedras(seed + 1, 15000, 3.0, 13.0)
    st = _ss(H, 0.10, 0.45) * worn * 0.75
    tono = np.stack([0.40 + 0.34 * T, 0.38 + 0.31 * T, 0.35 + 0.27 * T], -1)
    img = img * (1 - 0.18 * worn)[..., None]
    img = img * (1 - st[..., None]) + tono * st[..., None]
    img += _relief(st, 0.16)[..., None]
    cr = _load("K5_cracks.png", gray=True)
    cr = _ss(cr if cr.mean() < 0.5 else 1 - cr, 0.55, 0.88) * _ss(np.roll(big, 700, 1), 0.44, 0.60)
    img *= (1 - 0.62 * cr)[..., None]
    q = _wrap_noise(N, 7, r, 5)                                                          # manchas chicas; las grandes van en el color por vértice
    img *= 1 - 0.13 * _ss(q, np.quantile(q, 0.70), np.quantile(q, 0.97))[..., None] * np.array([0.8, 1.0, 1.15], np.float32)
    q = _wrap_noise(N, 5, r, 5)
    ring = np.exp(-((q - np.quantile(q, 0.72)) / 0.012) ** 2)                            # cercos de charco seco
    return img * (1 - 0.08 * ring[..., None])


def cascajo(seed=83):
    """Polvo de aplanado con cascajo de concreto y algo de tabique, medio enterrado."""
    r = np.random.default_rng(seed)
    big, mid, fine = _wrap_noise(N, 4, r, 5), _wrap_noise(N, 24, r, 4), _wrap_noise(N, 220, r, 3)
    polvo = np.array([0.53, 0.495, 0.435], np.float32) * (0.60 + 0.26 * big + 0.22 * mid + 0.34 * fine)[..., None]
    H, T = np.zeros((N, N), np.float32), np.zeros((N, N), np.float32)
    for k, (c, r0, r1) in enumerate(((9000, 2.0, 7.0), (2600, 7.0, 20.0), (330, 18.0, 62.0))):
        h, t = _piedras(seed + 1 + k, c, r0, r1)
        h = h * (0.35, 0.65, 1.0)[k]
        T = np.where(h > H, t, T)
        H = np.maximum(H, h)
    entierro = 0.10 + 0.34 * _wrap_noise(N, 9, r, 4)                                     # el polvo tapa las más bajas
    a = _ss(H, entierro, entierro + 0.10)
    tono = np.stack([0.43 + 0.17 * T, 0.415 + 0.155 * T, 0.375 + 0.135 * T], -1)
    lad = np.array([0.455, 0.275, 0.215], np.float32) * (0.80 + 3.0 * (T[..., None] - 0.94))
    tono = np.where((T > 0.94)[..., None], lad, tono) * (0.62 + 0.40 * H + 0.22 * fine)[..., None]
    img = polvo * (1 - 0.55 * np.clip(_blur(a, 5) - a, 0, 1))[..., None]
    img = img * (1 - a[..., None]) + tono * a[..., None]
    k = 0.40 * _ss(_wrap_noise(N, 40, r, 3), 0.45, 0.75)[..., None]                      # todo empolvado
    img = img * (1 - k) + polvo * k
    return img + (_relief(a, 0.13) + _relief(H, 0.16))[..., None]


def barniz(seed=85):
    r = np.random.default_rng(seed)
    g = 0.55 * _aniso(2, 46, r, 3) + 0.45 * _aniso(5, 220, r, 2)
    warp = _wrap_noise(N, 3, r, 3)
    yy = (np.arange(N)[:, None] + (warp - 0.5) * 150).astype(int) % N
    g = np.take_along_axis(g, yy, 0)
    poro = _ss(_aniso(26, 1024, r, 1), 0.80, 0.97)
    k = _ss(g, 0.30, 0.70)[..., None]
    img = np.array([0.255, 0.158, 0.092], np.float32) * (1 - k) + np.array([0.445, 0.305, 0.187], np.float32) * k
    img *= (1 - 0.35 * poro)[..., None]
    big = _wrap_noise(N, 5, r, 5)
    v = 0.55 * big + 0.25 * _wrap_noise(N, 30, r, 4) + 0.20 * g
    bare = _ss(v, np.quantile(v, 0.74), np.quantile(v, 0.80))                            # barniz perdido: madera gris
    raw = np.array([0.50, 0.435, 0.345], np.float32) * (0.62 + 0.55 * g - 0.25 * poro)[..., None]
    img = img * (1 - 0.88 * bare[..., None]) + raw * 0.88 * bare[..., None]
    img += _relief(1 - bare, 0.10)[..., None]
    sc = np.zeros((N, N), np.float32)
    for _ in range(420):
        x, y, a, L = r.random() * N, r.random() * N, r.normal(0, 0.7) + (np.pi / 2 if r.random() < 0.35 else 0), int(r.uniform(25, 330))
        t = np.arange(L)
        sc[(y + np.sin(a) * t + 6 * np.sin(t / 60)).astype(int) % N, (x + np.cos(a) * t).astype(int) % N] = r.uniform(0.25, 1.0)
    img = img + (_blur(sc, 0.8) * 0.6)[..., None] * (np.array([0.56, 0.45, 0.33], np.float32) - img)
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
    for _ in range(7):                                                                   # cercos de vaso (80 mm) y manchas de tinta
        x, y, R0 = r.random() * N, r.random() * N, r.uniform(60, 76)
        d = np.hypot((X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2)
        arc = _ss(np.cos(np.arctan2((Y - y + N / 2) % N - N / 2, (X - x + N / 2) % N - N / 2) - r.uniform(-3, 3)), -0.6, 0.1)
        img *= (1 - 0.35 * np.exp(-((d - R0) / 4.5) ** 2) * arc)[..., None]
    q = _wrap_noise(N, 14, r, 4)
    img *= (1 - 0.55 * _ss(q, np.quantile(q, 0.985), np.quantile(q, 0.997)))[..., None]
    img *= (0.94 - 0.24 * _ss(_wrap_noise(N, 4, r, 5), 0.48, 0.74))[..., None]           # mugre de manos
    return img


def corteza(seed=87):
    r = np.random.default_rng(seed)
    a = _aniso(7, 26, r, 4)
    warp = _wrap_noise(N, 9, r, 3)
    yy = (np.arange(N)[:, None] + (warp - 0.5) * 170).astype(int) % N
    a = np.take_along_axis(a, yy, 0)
    f = 1 - np.abs(2 * a - 1)                                                            # surcos: crestas del ruido
    sur = _ss(f, 0.72, 0.97)
    fine = _wrap_noise(N, 70, r, 4)
    img = np.array([0.335, 0.275, 0.215], np.float32) * (0.62 + 0.45 * fine + 0.35 * _wrap_noise(N, 5, r, 4))[..., None]
    img *= (1 - 0.72 * sur)[..., None]
    img += _relief(1 - sur, 0.14)[..., None]
    q = _wrap_noise(N, 6, r, 5)
    liq = _ss(q, np.quantile(q, 0.90), np.quantile(q, 0.96)) * (1 - sur)                 # liquen gris verdoso
    return img * (1 - 0.5 * liq[..., None]) + np.array([0.47, 0.48, 0.40], np.float32) * 0.5 * liq[..., None]


if __name__ == "__main__":
    import sys
    jobs = {
        "T21_muro_crema.png": lambda: muro((0.82, 0.765, 0.615), (0.66, 0.66, 0.60), 21, 0.13, 0.085, 0.34),
        "T22_muro_turquesa.png": lambda: muro((0.27, 0.575, 0.545), (0.76, 0.72, 0.60), 22, 0.16, 0.075, 0.30),
        "T23_muro_ladrillo.png": lambda: muro((0.475, 0.205, 0.155), (0.76, 0.71, 0.58), 23, 0.18, 0.08, 0.30),
        "T24_duela.png": duela,
        "T25_lamina_gris.png": lambda: lamina((0.43, 0.45, 0.45), 25),
        "T26_lamina_verde.png": lambda: lamina((0.115, 0.25, 0.185), 26),
        "T27_pizarron.png": pizarron, "T28_firme.png": firme, "T29_cascajo.png": cascajo, "T30_barniz_gastado.png": barniz, "T31_corteza.png": corteza,
    }
    only = [a for a in sys.argv[1:] if a in jobs]
    for fn in only or jobs:
        _save(jobs[fn](), fn)
