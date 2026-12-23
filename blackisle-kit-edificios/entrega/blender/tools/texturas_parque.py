"""texturas_parque.py — repetibles del campamento del parque (PAR_1_parque), sin costura (todo en un toro).

Uso: /root/blk-venv/bin/python tools/texturas_parque.py
  T32_lona_vieja.png   loneta olivo asoleada: trama con hilos gruesos, mugre y desteñido suaves y dobleces; sin cercos ni manchas sueltas (2,0 m)
"""
import numpy as np

from texturas_escuela import N, _blur, _save, _ss
from texturas_hospital import _wrap_noise


def lona_vieja(seed=132):
    r = np.random.default_rng(seed)
    trama = _blur(r.random((N, N)).astype(np.float32), 0.7)
    hx = np.repeat(r.random((N, N // 128)).astype(np.float32), 128, 1)                    # hilos gruesos de trama y urdimbre, en tramos
    hy = np.repeat(r.random((N // 128, N)).astype(np.float32), 128, 0)
    hilos = _blur(_ss(hx, 0.90, 1.0) + _ss(hy, 0.90, 1.0), 1.0)
    v = 0.90 + 0.34 * (trama - 0.5) + 0.10 * hilos
    v *= 0.88 + 0.26 * _wrap_noise(N, 11, r, 5)
    img = np.array([0.262, 0.272, 0.178], np.float32) * v[..., None]
    sol = _ss(_wrap_noise(N, 5, r, 5), 0.42, 0.72)                                         # desteñido de sol
    img = img * (1 - 0.30 * sol[..., None]) + np.array([0.40, 0.385, 0.285], np.float32) * (0.30 * sol * v)[..., None]
    mug = _ss(_wrap_noise(N, 8, r, 6), 0.52, 0.78)
    img *= (1 - 0.11 * mug)[..., None]
    Y, X = np.mgrid[0:N, 0:N].astype(np.float32)
    onda = (_wrap_noise(N, 6, r, 3) - 0.5) * 26
    for eje, p in ((X, 0.21), (X, 0.71), (Y, 0.36), (Y, 0.86)):                            # marcas de haber estado doblada
        d = np.abs((eje + onda - p * N + N / 2) % N - N / 2)
        img *= (1 + 0.10 * np.exp(-(d / 2.2) ** 2) - 0.07 * np.exp(-((d - 9) / 7) ** 2))[..., None]
    return img


if __name__ == "__main__":
    _save(lona_vieja(), "T32_lona_vieja.png")
