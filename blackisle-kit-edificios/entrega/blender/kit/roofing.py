"""roofing.py — GRUPO G3 · CUBIERTAS del kit modular BLACKISLE (estructura de madera, teja curva, lámina ondulada, tablones).

Todas las funciones públicas devuelven un `MB`. Sistema de coordenadas común a las 4 cubiertas:
  · planta w (X) x d (Y) centrada en el origen = cara EXTERIOR de los muros que reciben la cubierta;
  · z = 0 es la corona del muro / losa de azotea: la solera (0,14 x 0,10) apoya ahí;
  · la cumbrera corre en X (si kind='hip' y w < d todo se construye girado 90° para que la cumbrera vaya en Y);
  · 'gable': vertientes hacia -Y y +Y, hastiales en x = ±w/2 con vuelo de remate `rake` (por defecto = overhang, máx 0,45);
  · 'hip': 4 vertientes con la misma pendiente; limatesas desde las esquinas del alero hasta los extremos de la cumbrera.

Pila constructiva (perpendicular al faldón, medida desde el plano superior de los cabios, `roof_top()`):
  cabios 0,05 x 0,15 a `spacing` con caja de apoyo (pájaro) sobre la solera, cola expuesta con corte curvo, tabla de cumbrera 0,04;
  rastreles de teja 0,05 x 0,025 a +1 mm (n 0,001–0,026) · correas de lámina/tablón 0,075 x 0,05 (n 0,001–0,051);
  la teja apoya en n = 0,027 (TILE_N), la lámina y los tablones en n = 0,052 (SHEET_N). Nada se toca coplanarmente (>= 1 mm).

Láminas intencionales (aristas abiertas, `side: DoubleSide` en Three.js): SOLO 'roof_metal' y 'roof_metal_light'
(láminas onduladas, cumbrera doblada y tapajuntas de remate). Todo lo demás (madera, teja, mortero, tornillos) son sólidos
cerrados: 0 aristas no-manifold (verificado con `--sweep` del test: 152 mallas, 4 semillas x varias medidas/cubiertas).

Uso por el constructor (todo con las MISMAS w, d, pendiente y vuelo; colocar con MB.join(m, Matrix.Translation((cx, cy, z_corona)))):
  APT (teja):   sp = damage_spot('hip', w, d, 26, 0.6, seed, 0.7)
                roof_frame('hip', w, d, 26, 0.6, seed, damage=0.7, spot=sp)  +  barrel_tiles(w, d, 'hip', 26, 0.6, seed, hole=sp)
  CAB_1/CAB_2:  tr = damage_spot('gable', w, d, p, ov, seed, 0.6)
                roof_frame('gable', w, d, p, ov, seed, cover='sheet', damage=0.6, spot=tr) + corrugated_roof(w, d, p, ov, seed, torn=tr)
  CAB_3:        roof_frame('gable', w, d, p, ov, seed, cover='boards', tails=False) + board_roof_stepped(w, d, p, ov, seed)
  roof_top(...) da la cota del plano de cabios en (x, y) para cerrar hastiales; ridge_height(...) la de la cumbrera.

Triángulos medidos (segunda pasada AAA, 2026-11-19; clavazón, pernos, pijas con arandela, tejas con comba y canto matado):
  roof_frame 42–69 k (cabaña) · ~95 k (hip 12 x 9 con daño)
  barrel_tiles hip 12 x 9: 'low' ~333 k · 'high' ~420 k (antes 84 k / 233 k: el arco ya no se factea en ningún nivel)
  corrugated_roof 9 x 6 'mid' ~225 k (de ellos ~125 k son las ~550 pijas) · board_roof_stepped 8 x 6,5 ~86 k
"""
import math

import bpy  # noqa: F401  (bmesh/mathutils solo existen después de importar bpy)
import bmesh  # noqa: F401
from mathutils import Matrix, Vector

from kit.common import MB, rng
from kit.circulation import _axis_m, _hexnut, _lathe, _washer
from kit.circulation import _frame as _cframe

PI = math.pi
LAMINA_MATS = ("roof_metal", "roof_metal_light")

# --- medidas de la pila constructiva ---
PLATE_W, PLATE_H = 0.14, 0.10          # solera
RAFTER_W, RAFTER_D = 0.05, 0.15        # cabio (ancho x canto perpendicular al faldón)
RIDGE_T = 0.04                          # tabla de cumbrera
BAT_W, BAT_T = 0.05, 0.025             # rastrel de teja
PUR_W, PUR_T = 0.075, 0.05             # correa de lámina / tablón
TILE_N = BAT_T + 0.002                  # base de la teja sobre el plano de cabios
SHEET_N = PUR_T + 0.002                 # base de la lámina ondulada
BOARD_N = 0.001                         # los tablones apoyan directo sobre los cabios
BOARD_W, BOARD_T, BOARD_EXP = 0.22, 0.022, 0.16
# --- teja curva (canal y cobija son la MISMA pieza, troncocónica) ---
TILE_L = 0.45                           # largo
TILE_E = 0.30                           # paso de hilada (solape 1/3)
TILE_RN, TILE_RW = 0.074, 0.100         # radio interior en boca estrecha / ancha
TILE_T = 0.012                          # espesor
TILE_TH = math.radians(70.0)            # semiángulo del arco
TILE_S = 0.225                          # separación entre ejes de canales
TILE_V0 = -0.05                         # la 1.ª hilada vuela 5 cm sobre el alero
# elevación del borde bajo de cada tablón (apoya sobre el inferior, a la fracción f de su ancho): n_b = BOARD_N + (T + 2 mm) / f
_f = BOARD_EXP / BOARD_W
BOARD_LB = BOARD_N + (BOARD_T + 0.003) / _f


# =====================================================================================================================
# utilidades
# =====================================================================================================================
def _T(x=0.0, y=0.0, z=0.0):
    return Matrix.Translation((x, y, z))


def _R(axis, deg):
    return Matrix.Rotation(math.radians(deg), 4, axis)


def _about(p, M):
    return _T(p[0], p[1], p[2]) @ M @ _T(-p[0], -p[1], -p[2])


def _vec(p):
    return p if isinstance(p, Vector) else Vector((float(p[0]), float(p[1]), float(p[2])))


def _merge(dst, src, m=None):
    dst.join(src, m)
    src.bm.free()
    return dst


def _ss(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


class _N1:
    """Ruido 1D suave determinista (suma de senos), rango ~[-1, 1]."""

    def __init__(self, r, wl=1.0, n=3):
        self.w = [(2 * PI / (wl * (0.55 ** -k if k else 1.0)) * (1.0 + 0.3 * r.uniform(-1, 1)), r.uniform(0, 2 * PI), 0.6 ** k)
                  for k in range(n)]
        self.s = sum(a for _, _, a in self.w)

    def __call__(self, t):
        return sum(a * math.sin(f * t + ph) for f, ph, a in self.w) / self.s


def _ring(B, S, U, y0, y1, w, c):
    """Sección rectangular achaflanada (8 vértices): x en ±w/2 sobre S, y de y0 a y1 sobre U."""
    hw = w / 2
    c = min(c, 0.3 * w, 0.3 * abs(y1 - y0))
    if c <= 1e-5:
        pts = [(-hw, y0), (hw, y0), (hw, y1), (-hw, y1)]
    else:
        pts = [(-hw, y0 + c), (-hw + c, y0), (hw - c, y0), (hw, y0 + c), (hw, y1 - c), (hw - c, y1), (-hw + c, y1), (-hw, y1 - c)]
    return [B + S * x + U * y for x, y in pts]


def _loft_vol(rings):
    """Volumen con signo de la pieza que _loft arma con tapas (positivo = caras hacia afuera)."""
    P = [[Vector(p) for p in r] for r in rings]
    o = P[0][0]
    k = len(P[0])
    v = 0.0

    def tri(a, b, c):
        return (a - o).dot((b - o).cross(c - o))
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        for j in range(k):
            jj = (j + 1) % k
            v += tri(a[j], a[jj], b[jj]) + tri(a[j], b[jj], b[j])
    for cap in (list(reversed(P[0])), P[-1]):
        for j in range(1, k - 1):
            v += tri(cap[0], cap[j], cap[j + 1])
    return v / 6.0


def _loft(mb, rings, mat, caps=True, closed=True):
    # (revisión de caras, 17-dic) una pieza cerrada sale con las caras hacia afuera desde aquí: el sentido del perfil cambia
    # con el lado (cordones de mortero sg = ±1) y antes lo corregía orient al cerrar la malla, pero los cortes posteriores
    # (hueco de daño, volumen del casetón, limahoyas) abren la pieza y orient ya no la puede voltear: quedaban tramos al revés
    if caps and closed and len(rings) >= 2 and len(rings[0]) >= 3 and _loft_vol(rings) < 0:
        rings = [list(reversed(r)) for r in rings]
    vs = [[mb.bm.verts.new(p) for p in r] for r in rings]
    k = len(rings[0])
    for i in range(len(vs) - 1):
        a, b = vs[i], vs[i + 1]
        for j in range(k if closed else k - 1):
            jj = (j + 1) % k
            mb.face([a[j], a[jj], b[jj], b[j]], mat)
    if caps:
        mb.face(list(reversed(vs[0])), mat)
        mb.face(vs[-1], mat)
    return vs


def _plane_hit(p, d, q, n):
    """Proyecta p a lo largo de d sobre el plano (q, n)."""
    den = d.dot(n)
    if abs(den) < 1e-9:
        return p
    return p + d * ((q - p).dot(n) / den)


def _beam(mb, pts, up, w, y0, y1, mat, c=0.004, cut0=None, cut1=None, jag0=0.0, jag1=0.0, r=None):
    """Pieza de madera achaflanada a lo largo de una polilínea de puntos base.
    up: Vector (o lista por estación) = dirección del canto; y0/y1 escalares o listas (canto variable: pájaro, corte de cola).
    Con up = Z las secciones son verticales (cortes a plomo). cut0/cut1 = (punto, normal): proyecta la sección extrema sobre
    ese plano (corte de mejilla, inglete). jag0/jag1: astillado aleatorio de los extremos (rotura)."""
    pts = [_vec(p) for p in pts]
    n = len(pts)
    rings = []
    for i in range(n):
        T = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        U = up[i] if isinstance(up, (list, tuple)) else up
        S = U.cross(T).normalized()
        a = y0[i] if isinstance(y0, (list, tuple)) else y0
        b = y1[i] if isinstance(y1, (list, tuple)) else y1
        rg = _ring(pts[i], S, U, a, b, w, c)
        if i == 0 and cut0 is not None:
            rg = [_plane_hit(p, T, _vec(cut0[0]), _vec(cut0[1])) for p in rg]
        if i == n - 1 and cut1 is not None:
            rg = [_plane_hit(p, T, _vec(cut1[0]), _vec(cut1[1])) for p in rg]
        if r is not None and ((i == 0 and jag0) or (i == n - 1 and jag1)):
            j = jag0 if i == 0 else jag1
            sgn = -1 if i == 0 else 1
            # astillas: los vértices del extremo avanzan/retroceden distinto; la cara de corte queda irregular
            rg = [p + T * (sgn * j * r.uniform(-1.0, 1.0)) + S * r.uniform(-0.15, 0.15) * j * 0.3 for p in rg]
        rings.append(rg)
    return _loft(mb, rings, mat)


def _box(mb, mn, mx, mat, bevel=0.004, seg=1, m=None):
    mb.box(mn, mx, mat, bevel=bevel, seg=seg, m=m)


def _nail8(mb, p, axis, r=0.0045, h=0.0016, mat="metal_rust", sink=0.004, seg=8):
    """Cabeza de clavo económica (8 lados con sombreado continuo, abombada) para fijaciones que se repiten por miles."""
    _lathe(mb, [(0.0, -sink), (r, -sink), (r * 0.98, 0.0003), (r * 0.72, h * 0.8), (0.0, h)], _axis_m(p, axis), seg=seg, mat=mat)


def _bolt_thru(mb, p_nut, p_head, mat="metal_rust", d=0.012, r=None):
    """Perno pasante (carriage bolt) de p_head a p_nut: cabeza de hongo de un lado, arandela + tuerca hexagonal + rosca que
    asoma del otro. Los puntos están SOBRE las caras de la madera."""
    a = (_vec(p_nut) - _vec(p_head)).normalized()
    spin = r.uniform(0, 1.0) if r is not None else 0.3
    Mh = _axis_m(_vec(p_head), -a, spin)
    _lathe(mb, [(0.0, -0.004), (d * 0.5, -0.004), (d * 0.5, 0.0), (d * 1.05, 0.0003), (d * 0.95, d * 0.28), (d * 0.6, d * 0.5),
                (0.0, d * 0.58)], Mh, seg=14, mat=mat)
    Mn = _axis_m(_vec(p_nut), a, spin)
    _washer(mb, Mn @ _T(0, 0, -0.0006), d * 0.55, d * 1.6, 0.003, mat=mat, seg=16)
    _hexnut(mb, Mn @ _T(0, 0, 0.0016), d * 1.5, d * 0.8, mat=mat)       # asienta 0,8 mm dentro de la arandela
    top = 0.0016 + d * 0.8 + 0.006
    _lathe(mb, [(0.0, 0.002), (d * 0.5, 0.002), (d * 0.5, top - 0.0015), (d * 0.38, top), (0.0, top)], Mn, seg=12, mat=mat)


def _nail(mb, p, axis, r=0.0055, h=0.004, mat="metal_rust", seg=6):
    """Cabeza de clavo / tornillo: disco que sobresale h de la superficie p a lo largo de axis y entra 4 mm en la pieza
    (sólidos que se cruzan: ni flota ni queda una base coplanar con la madera, que tiene vetas y alabeo de hasta 3 mm)."""
    p, a = _vec(p), _vec(axis).normalized()
    mb.cyl(p - a * 0.004, p + a * h, r, seg=seg, mat=mat, r1=r * 0.8)


# =====================================================================================================================
# geometría común del techo (planos, vertientes, marcos locales)
# =====================================================================================================================
class _Roof:
    """Planos de cubierta en coordenadas de construcción (cumbrera en X). `top(x, y, n)` = cota del plano de cabios + n."""

    def __init__(self, kind, w, d, pitch_deg, overhang, rake=None):
        if kind not in ("hip", "gable"):
            raise ValueError("kind debe ser 'hip' o 'gable'")
        self.kind = kind
        self.swap = kind == "hip" and w < d
        if self.swap:
            w, d = d, w
        self.w, self.d = float(w), float(d)
        self.hw, self.hd = self.w / 2, self.d / 2
        self.p = math.radians(pitch_deg)
        self.tp, self.cp, self.sp = math.tan(self.p), math.cos(self.p), math.sin(self.p)
        self.ov = float(overhang)
        self.ovr = (min(self.ov, 0.45) if rake is None else float(rake)) if kind == "gable" else self.ov
        self.Dv = RAFTER_D / self.cp
        self.zb0 = PLATE_H + 0.001 - PLATE_W * self.tp      # canto inferior del cabio en la cara exterior del muro
        self.zt0 = self.zb0 + self.Dv                       # plano superior de cabios en la cara exterior del muro
        self.run = self.hd + self.ov                        # proyección horizontal alero -> cumbrera
        self.vlen = self.run / self.cp                      # largo del faldón (alero -> cumbrera)
        self.ridge_half = (self.hw - self.hd) if kind == "hip" else (self.hw + self.ovr)
        self.z_ridge = self.zt0 + self.hd * self.tp
        self.slopes = ["front", "back"] + (["right", "left"] if kind == "hip" else [])

    # ---- cotas ----
    def plane(self, s, x, y):
        if s == "front":
            return self.zt0 + (self.hd + y) * self.tp
        if s == "back":
            return self.zt0 + (self.hd - y) * self.tp
        if s == "right":
            return self.zt0 + (self.hw - x) * self.tp
        return self.zt0 + (self.hw + x) * self.tp

    def top(self, x, y, n=0.0):
        return min(self.plane(s, x, y) for s in self.slopes) + n / self.cp

    def owner(self, x, y):
        return min(self.slopes, key=lambda s: self.plane(s, x, y))

    # ---- marco local de cada vertiente: (O, U, V, N); u a lo largo del alero, v subiendo, n normal hacia afuera ----
    def frame(self, s):
        cp, sp, ov = self.cp, self.sp, self.ov
        z_e = self.zt0 - ov * self.tp
        if s == "front":
            return Vector((0, -(self.hd + ov), z_e)), Vector((1, 0, 0)), Vector((0, cp, sp)), Vector((0, -sp, cp))
        if s == "back":
            return Vector((0, self.hd + ov, z_e)), Vector((-1, 0, 0)), Vector((0, -cp, sp)), Vector((0, sp, cp))
        if s == "right":
            return Vector((self.hw + ov, 0, z_e)), Vector((0, 1, 0)), Vector((-cp, 0, sp)), Vector((sp, 0, cp))
        return Vector((-(self.hw + ov), 0, z_e)), Vector((0, -1, 0)), Vector((cp, 0, sp)), Vector((-sp, 0, cp))

    def matrix(self, s):
        O, U, V, N = self.frame(s)
        m = Matrix.Identity(4)
        for i in range(3):
            m[i][0], m[i][1], m[i][2], m[i][3] = U[i], V[i], N[i], O[i]
        return m

    def to_world(self, s, u, v, n=0.0):
        O, U, V, N = self.frame(s)
        return O + U * u + V * v + N * n

    def u_limits(self, s, v):
        """Límites en u de la vertiente a la altura v (trapecio / triángulo de limatesas o rectángulo con remates)."""
        if self.kind == "gable":
            e = self.hw + self.ovr
            return -e, e
        h = (self.hw if s in ("front", "back") else self.hd) + self.ov - v * self.cp
        return -h, h

    def to_plan(self, s, u, v):
        p = self.to_world(s, u, v)
        return p.x, p.y

    def finalize(self, mb):
        if self.swap:
            mb.transform(_R("Z", 90.0))
        return mb


def roof_top(kind, w, d, pitch_deg, overhang=0.6, x=0.0, y=0.0, n=0.0):
    """Cota z del plano superior de cabios (+ n perpendicular) en el punto de planta (x, y) — para que el constructor
    cierre hastiales, encaje chimeneas o coloque canalones. (Coordenadas finales, ya giradas si hip con w < d.)"""
    R = _Roof(kind, w, d, pitch_deg, overhang)
    if R.swap:
        x, y = y, -x
    return R.top(x, y, n)


def ridge_height(kind, w, d, pitch_deg, overhang=0.6):
    """Cota de la cumbrera sobre el plano de cabios (sin teja)."""
    return _Roof(kind, w, d, pitch_deg, overhang).z_ridge


def damage_spot(kind, w, d, pitch_deg, overhang=0.6, seed=0, damage=0.6):
    """Hueco de daño reproducible (x, y, r) en planta: lo usan roof_frame(damage=...) y se pasa como hole=... a barrel_tiles
    o torn=... a corrugated_roof para que el agujero de la cubierta coincida con los cabios rotos."""
    R = _Roof(kind, w, d, pitch_deg, overhang)
    r = rng(seed * 7919 + 101)
    rad = 0.55 + 1.25 * max(0.0, min(1.0, damage))
    ext = (R.hw - R.hd) if kind == "hip" else R.hw
    x = r.uniform(-0.55, 0.55) * max(ext - rad * 0.5, 0.2)
    y = -R.hd * r.uniform(0.38, 0.62)
    if R.swap:
        x, y = -y, x
    return (float(x), float(y), float(rad))


def _plan_local(R, x, y):
    """Coordenadas finales -> coordenadas de construcción (deshace el giro de hip con w < d)."""
    return (y, -x) if R.swap else (x, y)


# =====================================================================================================================
# trazado compartido de hiladas / correas (roof_frame y las cubiertas deben coincidir)
# =====================================================================================================================
def _tile_courses(vlen):
    """v del borde inferior de cada hilada de teja: galga UNIFORME (<= TILE_E) de modo que la última llegue a 3 cm de la
    cumbrera. Antes la última hilada se apretaba contra la penúltima y, con más solape del previsto, se metía en ella."""
    span = vlen - 0.03 - TILE_L - TILE_V0
    if span <= 1e-6:
        return [TILE_V0]
    n = max(1, int(math.ceil(span / TILE_E - 1e-9)))
    return [TILE_V0 + span * i / n for i in range(n + 1)]


def _galga(vlen):
    vs = _tile_courses(vlen)
    return vs[1] - vs[0] if len(vs) > 1 else TILE_E


def _batten_vs(vlen):
    return [v + TILE_L - 0.035 for v in _tile_courses(vlen)]


def _purlin_vs(vlen, step=0.85):
    """Correas de lámina/tablón: una en el alero, intermedias <= step, una a 10 cm de la cumbrera."""
    a, b = 0.10, vlen - 0.10
    n = max(1, int(math.ceil((b - a) / step)))
    return [a + (b - a) * i / n for i in range(n + 1)]


# =====================================================================================================================
# cabios
# =====================================================================================================================
def _rafter_fns(R, h_e, a0, a1, tails, r, deep=0.0, sag_k=1.0):
    """Funciones (zb, zt, estaciones) de un cabio que corre desde a0 (interior) hasta a1 (punta de la cola).
    h_e = semiancho de la planta en esa dirección (cara exterior del muro en a = h_e). sag_k escala la flecha (los cabios que
    enmarcan un hueco de chimenea van casi rectos: el brochal asienta al ras en ellos)."""
    tp, Dv = R.tp, R.Dv + deep
    seat0, seat1 = h_e - PLATE_W, h_e
    sag = r.uniform(0.0, 0.014) * min(1.0, max(0.0, (seat0 - a0)) / 3.0) * sag_k
    droop = r.uniform(0.0, 0.012)
    span = max(seat0 - a0, 1e-3)
    tail0 = a1 - 0.13
    deco = tails and (a1 - seat1) > 0.2

    def dz(a):
        if a < seat0:
            return -sag * math.sin(PI * max(0.0, a - a0) / span)
        if a > seat1:
            return -droop * ((a - seat1) / max(a1 - seat1, 1e-3)) ** 2
        return 0.0

    def zt(a):
        return R.zt0 + (h_e - a) * tp + dz(a)

    def zb(a):
        z = R.zt0 + (h_e - a) * tp - Dv + dz(a)
        if seat0 - 1e-6 <= a <= seat1 + 1e-6:
            z = max(z, PLATE_H + 0.001)
        if deco and a > tail0:
            t = (a - tail0) / (a1 - tail0)
            z += (R.Dv * 0.52) * t ** 1.7
        return z

    st = set()
    lo = min(seat0, a1)
    if lo > a0:
        n = max(1, int(math.ceil((lo - a0) / 0.45)))
        st.update(a0 + (lo - a0) * i / n for i in range(n + 1))
    st.add(a0)
    for a in (seat0, seat1, seat1 + 0.012):
        if a0 < a < a1:
            st.add(a)
    if a1 > seat1 + 0.012:
        b = tail0 if deco else a1
        n = max(1, int(math.ceil((b - (seat1 + 0.012)) / 0.3)))
        st.update(seat1 + 0.012 + (b - seat1 - 0.012) * i / n for i in range(n + 1))
        if deco:
            st.update(tail0 + (a1 - tail0) * t for t in (0.25, 0.5, 0.75, 1.0))
    st.add(a1)
    return zb, zt, _dedupe(sorted(a for a in st if a0 - 1e-9 <= a <= a1 + 1e-9))


def _dedupe(A, tol=1e-3):
    out = []
    for a in A:
        if not out or a - out[-1] > tol:
            out.append(a)
        elif a == A[-1]:
            out[-1] = a
    return out


def _rafter(mb, R, axis, coord, sgn, a0, a1, r, tails, cut0=None, pieces=None, deep=0.0, w=RAFTER_W, mat="wood",
            straight=False, sag_k=1.0, pcuts=None):
    """Cabio a plomo. axis 'y': corre en Y en x = coord, lado sgn; axis 'x': corre en X en y = coord (faldones de testero).
    pieces: [(a_lo, a_hi, jag_lo, jag_hi, M)] para cabios rotos/faltantes (M = matriz aplicada a la pieza o None).
    El arqueo lateral se anula en el apoyo y en la cola (frisos y solera a 1,5 mm); straight=True lo anula entero (cabios con
    tirante y nudillo clavados al costado).
    pcuts: {índice de pieza: (cut0, cut1)} cortes a escuadra propios de esa pieza (cabios cortados contra un brochal); las
    estaciones a menos de 13 cm del corte se quitan para que la proyección del extremo no invierta la sección."""
    h_e = R.hd if axis == "y" else R.hw
    zb, zt, st = _rafter_fns(R, h_e, a0, a1, tails, r, deep, sag_k=sag_k)
    bow = _N1(r, wl=3.0)
    bamp = r.uniform(0.002, 0.007) * (0.0 if straight else 1.0)
    seat0 = h_e - PLATE_W

    def P(a):
        o = coord + bamp * bow(a) * math.sin(PI * min(max((a - a0) / max(seat0 - a0, 1e-3), 0.0), 1.0))
        return Vector((o, sgn * a, 0.0)) if axis == "y" else Vector((sgn * a, o, 0.0))

    if pieces is None:
        pieces = [(a0, a1, 0.0, 0.0, None)]
    for ip, (lo, hi, j0, j1, M) in enumerate(pieces):
        A = _dedupe(sorted({lo, hi} | {a for a in st if lo + 1e-3 < a < hi - 1e-3}))
        if cut0 is not None and lo == a0:
            A = [A[0]] + [a for a in A[1:] if a >= a0 + 0.045]
        pc0, pc1 = (pcuts or {}).get(ip, (None, None))
        if pc0 is not None:
            A = [A[0]] + [a for a in A[1:] if a >= lo + 0.13]
        if pc1 is not None:
            A = [a for a in A[:-1] if a <= hi - 0.13] + [A[-1]]
        if len(A) < 2 or hi - lo < 0.04:
            continue
        tmp = MB()
        _beam(tmp, [P(a) for a in A], Vector((0, 0, 1)), w, [zb(a) for a in A], [zt(a) for a in A], mat, c=0.005,
              cut0=pc0 if pc0 is not None else (cut0 if lo == a0 else None), cut1=pc1, jag0=j0, jag1=j1, r=r)
        _merge(mb, tmp, M)


def _tail_end(a_tail, j, tails):
    """Punta del cabio: con colas, a_tail + j; sin colas (fascia en a_tail + 1 mm) queda 2–6 mm por dentro de la fascia."""
    return a_tail + j if tails else a_tail - 0.002 - 0.3 * abs(j)


def _blocking(mb, occ, lo, hi, at, z0, z1, gap=0.0015, t=0.04):
    """Frisos (tablas de espesor t) entre los miembros occ = [(centro, semiancho)] a lo largo de la solera, de lo a hi.
    at(u) -> punto base (centro del espesor) en la cota 0; z0..z1 = cotas de la tabla."""
    cuts = sorted((c - hw_ - gap, c + hw_ + gap) for c, hw_ in occ)
    cur = lo
    spans = []
    for a, b in cuts:
        if min(a, hi) > cur:
            spans.append((cur, min(a, hi)))
        cur = max(cur, b)
    if hi > cur:
        spans.append((cur, hi))
    for a, b in spans:
        if b - a < 0.08 or z1 - z0 < 0.04:
            continue
        _beam(mb, [Vector(at(a)), Vector(at(b))], Vector((0, 0, 1)), t, z0, z1, "wood_dark", c=0.004)


def _hip_side_plane(R, sx, sy, jack_pt, off=0.026):
    """Plano lateral de la limatesa (cuadrante sx, sy) del lado donde está jack_pt: para el corte de mejilla de los cabios cortos."""
    q0 = Vector((sx * (R.hw - R.hd), 0.0, 0.0))
    d = Vector((sx, sy, 0.0)).normalized()
    nh = Vector((sy, -sx, 0.0)).normalized()
    if (Vector((jack_pt[0], jack_pt[1], 0.0)) - q0).dot(nh) < 0:
        nh = -nh
    return (q0 + nh * off, nh), d


# =====================================================================================================================
# 1) ESTRUCTURA DE MADERA
# =====================================================================================================================
def roof_frame(kind, w, d, pitch_deg, overhang=0.6, seed=0, spacing=0.6, tails=True, damage=0.0, cover="tile", spot=None,
               rake=None, ties=True, blocking=True, kingposts=True, debris=True, openings=None):
    """Estructura de cubierta de madera (ver cabecera del módulo para medidas y cotas).
    cover: 'tile' (rastreles para teja curva a paso de hilada), 'sheet' (correas para lámina ondulada) o 'boards'
    (sin rastreles: los tablones de board_roof_stepped se clavan directo a los cabios).
    damage 0..1: abre un hueco en una vertiente (spot = (x, y, r) en planta; por defecto damage_spot(...)): rastreles
    cortados y colgando, cabios partidos (la pieza superior cuelga de la cumbrera) o faltantes, y escombro de madera en z = 0.
    blocking: frisos (tablas de 0,04 entre cabios sobre la solera, en la cara exterior de los muros de alero) que cierran el
    desván por el alero: desde abajo solo se ve el vuelo, nunca el intradós de las tejas interiores (lo aprovechan los niveles
    'mid'/'low' de barrel_tiles).
    kingposts/debris=False: sin pendolones ni escombro en z = 0 (cabañas: no hay losa a la altura de la solera).
    openings = [(cx, cy, hx, hy)] huecos en planta (chimenea + holgura de 5 cm a lo combustible, IRC R1003.18), solo 'gable':
    los cabios que caen en el hueco se cortan a escuadra contra dos brochales dobles (2 x 0,05 al canto del cabio, montados a
    escuadra con el faldón, cara superior al ras del plano de cabios) que van de cabio a cabio de los dos cabios de enmarque
    (casi rectos: sag_k 0,15); clavos de los brochales a las testas de los cabios cortados y de los cabios de enmarque a las
    testas de los brochales. Sin openings, el resultado no cambia (misma serie aleatoria)."""
    R = _Roof(kind, w, d, pitch_deg, overhang, rake)
    r = rng(seed)
    mb = MB()
    Z = Vector((0, 0, 1))
    hw, hd, ov, tp = R.hw, R.hd, R.ov, R.tp
    xr = R.ridge_half
    if damage > 0 and spot is None:
        spot = damage_spot(kind, w, d, pitch_deg, overhang, seed, damage)
    sp = None
    if damage > 0 and spot is not None:
        sx_, sy_ = _plan_local(R, spot[0], spot[1])
        sp = (sx_, sy_, float(spot[2]))

    # ---------------- soleras ----------------
    for sg in (-1, 1):
        yc = sg * (hd - PLATE_W / 2)
        xs = [-hw + 0.004, -hw / 3, hw / 3, hw - 0.004]
        _beam(mb, [(x, yc + r.uniform(-0.003, 0.003), 0.0) for x in xs], Z, PLATE_W, 0.0, PLATE_H, "wood_dark", c=0.006)
        if kind == "hip":
            xc = sg * (hw - PLATE_W / 2)
            ys = [-hd + PLATE_W + 0.002, 0.0, hd - PLATE_W - 0.002]
            _beam(mb, [(xc + r.uniform(-0.003, 0.003), y, 0.0) for y in ys], Z, PLATE_W, 0.0, PLATE_H, "wood_dark", c=0.006)

    # ---------------- cumbrera ----------------
    zr_top = R.zt0 + (hd - RIDGE_T / 2) * tp - 0.002
    rb_end = xr - (0.02 if kind == "hip" else 0.0)
    nrs = max(2, int(math.ceil(2 * rb_end / 0.8)) + 1)
    rpts = [(-rb_end + 2 * rb_end * i / (nrs - 1), 0.25 * r.uniform(-0.002, 0.002), 0.0) for i in range(nrs)]
    rsag = [-r.uniform(0.0, 0.01) * math.sin(PI * i / (nrs - 1)) for i in range(nrs)]
    ridge_bot = zr_top - (R.Dv + 0.07)
    _beam(mb, rpts, Z, RIDGE_T, [ridge_bot + s for s in rsag], [zr_top + s for s in rsag], "wood", c=0.005)

    # ---------------- cabios de los faldones largos ----------------
    a_ridge = RIDGE_T / 2 + 0.0017            # 1,2 mm libres contra la tabla de cumbrera (que oscila ±0,5 mm)
    a_tail = hd + ov
    raf_x = []
    if kind == "gable":
        n = max(2, int(round((w - RAFTER_W) / spacing)) + 1)
        raf_x = [(-hw + RAFTER_W / 2) + (w - RAFTER_W) * i / (n - 1) for i in range(n)]
        if R.ovr > 0.12:
            raf_x = [-(hw + R.ovr - RAFTER_W / 2)] + raf_x + [hw + R.ovr - RAFTER_W / 2]
    else:
        k = int((hw + ov - 0.08) / spacing)
        raf_x = [i * spacing for i in range(-k, k + 1)]
    # jitter solo en los cabios interiores (los de remate quedan a 2 mm de la tabla de remate)
    raf_x = [x + r.uniform(-0.008, 0.008) * (1.0 if abs(x) < hw - 0.05 else 0.0) if abs(abs(x) - hw) > 0.05 else x
             for x in raf_x]
    commons = [x for x in raf_x if abs(x) < xr - 0.05 and abs(abs(x) - hw) > 0.06 and abs(x) < hw]
    tie_x = {x: (1 if (i // 2) % 2 == 0 else -1) for i, x in enumerate(commons) if i % 2 == 0} if ties else {}

    def damaged_pieces(axis_c, sgn, a0, a1, M_axis):
        """Piezas de un cabio en Y afectado por el hueco (None = intacto)."""
        if sp is None or (sp[1] < 0) != (sgn < 0):
            return None
        dx = abs(axis_c - sp[0])
        if dx >= sp[2]:
            return None
        hc = math.sqrt(sp[2] ** 2 - dx ** 2)
        ac = abs(sp[1])
        lo, hi = max(ac - hc, a0 + 0.3), min(ac + hc, hd - PLATE_W - 0.15)
        if hi - lo < 0.25:
            return None
        if dx < 0.5 * sp[2] and r.uniform() < 0.55:
            # faltante: solo quedan el muñón de cumbrera y la cola
            return [(a0, lo + r.uniform(0, 0.1), 0.0, 0.05, None), (hi - r.uniform(0, 0.1), a1, 0.06, 0.0, None)]
        ab = r.uniform(lo + 0.1 * (hi - lo), hi - 0.1 * (hi - lo))
        drop = 0.12 + 0.45 * damage * r.uniform(0.6, 1.0)
        ang = math.degrees(math.atan2(drop, max(ab - a0, 0.3)))
        piv = Vector((axis_c, sgn * a0, R.zt0 + (hd - a0) * tp - R.Dv * 0.5))
        Mup = _about(piv, _R(M_axis, -sgn * ang))
        return [(a0, ab, 0.0, 0.07, Mup), (ab + 0.012, a1, 0.05, 0.0, None)]

    seats = []                                # (eje, coord, lado, va a la cumbrera, intacto) para la clavazón
    # ---- huecos de chimenea: cabios cortados, de enmarque y brochales ----
    opn = []
    rn_o = rng(seed * 17 + 3)                 # clavos del hueco: no alteran la serie de r
    lean = R.Dv * tp                          # corrimiento horizontal del corte a escuadra entre la cara superior y la inferior
    pw = RAFTER_W / R.cp                      # ancho en planta de la cara superior de una hoja del brochal
    for (ocx, ocy, ohx, ohy) in (openings or []) if kind == "gable" else ():
        sg_o = 1 if ocy > 0 else -1
        A0, A1 = abs(ocy) - ohy, abs(ocy) + ohy
        lim = ohx + RAFTER_W / 2 + 0.003
        cut_x = [x for x in raf_x if abs(x - ocx) < lim]
        lft = [x for x in raf_x if x <= ocx - lim]
        rgt = [x for x in raf_x if x >= ocx + lim]
        if not cut_x or not lft or not rgt:
            continue
        opn.append(dict(sg=sg_o, A0=A0, A1=A1, cut=cut_x, trim=(max(lft), min(rgt)), cx=ocx, hx=ohx,
                        hdr=((A0 - 2 * pw, A0), (A1 + lean, A1 + lean + 2 * pw))))

    def zt_nom(a):
        return R.zt0 + (hd - a) * tp

    def sq_cut(x, sgn, a):
        """Plano de corte a escuadra con el faldón por el punto de la cara superior del cabio en a."""
        return (Vector((x, sgn * a, zt_nom(a))), Vector((0.0, sgn * R.cp, -R.sp)))

    for x in raf_x:
        for sgn in (-1, 1):
            if kind == "hip" and abs(x) > xr - 0.03:
                # cabio corto (jack) hasta la limatesa
                sx = 1 if x > 0 else -1
                yh = abs(x) - (hw - hd) + 0.037
                if a_tail - yh < 0.25:
                    continue
                plane, _ = _hip_side_plane(R, sx, sgn, (x, sgn * a_tail))
                pcs = damaged_pieces(x, sgn, yh, a_tail, "X")
                _rafter(mb, R, "y", x, sgn, yh, _tail_end(a_tail, r.uniform(-0.012, 0.012), tails), r, tails, cut0=plane,
                        pieces=pcs)
                seats.append(("y", x, sgn, False, pcs is None))
            else:
                at = _tail_end(a_tail, r.uniform(-0.015, 0.012), tails)
                pcs = damaged_pieces(x, sgn, a_ridge, at, "X")
                if pcs is None and tails and r.uniform() < 0.08:
                    # cola podrida/partida
                    pcs = [(a_ridge, at - r.uniform(0.08, 0.25), 0.0, 0.04, None)]
                sk_, pcut_, st_ = 1.0, None, x in tie_x
                for o in opn:
                    if o["sg"] != sgn:
                        continue
                    if x in o["cut"] and pcs is None:
                        (h0a, h0b), (h1a, h1b) = o["hdr"]
                        pcs = [(a_ridge, h0a, 0.0, 0.0, None), (h1b, at, 0.0, 0.0, None)]
                        pcut_ = {0: (None, sq_cut(x, sgn, h0a)), 1: (sq_cut(x, sgn, h1b), None)}
                        sk_, st_ = 0.15, True
                    elif x in o["trim"]:
                        sk_, st_ = 0.15, True
                dmg = pcs is not None and len(pcs) > 1 and pcut_ is None
                _rafter(mb, R, "y", x, sgn, a_ridge, at, r, tails, pieces=pcs, straight=st_, sag_k=sk_, pcuts=pcut_)
                seats.append(("y", x, sgn, True, not dmg))

    # brochales dobles del hueco: cada hoja a escuadra con el faldón, cara superior 0,6 mm bajo el plano de cabios
    for o in opn:
        sgn = o["sg"]
        Nn = Vector((0.0, sgn * R.sp, R.cp))
        Dd = Vector((0.0, sgn * R.cp, -R.sp))
        xl, xr_ = o["trim"][0] + RAFTER_W / 2 + 0.0008, o["trim"][1] - RAFTER_W / 2 - 0.0008
        for hi_, (ha, hb) in enumerate(o["hdr"]):
            for ply in range(2):
                ac = ha + pw * (ply + 0.5)
                B = Vector((0.0, sgn * ac, zt_nom(ac) - 0.0006))
                _beam(mb, [B + Vector((xl, 0, 0)), B + Vector((xr_, 0, 0))], Nn, RAFTER_W - 0.001, -RAFTER_D, 0.0, "wood", c=0.005)
            # clavos: por la cara libre del brochal a la testa de cada cabio cortado (3) y por el cabio de enmarque a la testa
            # de cada hoja (2 por hoja)
            a_face = ha if hi_ == 1 else hb                   # cara del brochal hacia el hueco (la testa del cabio va del otro lado)
            sgf = -1.0 if hi_ == 1 else 1.0
            for x in o["cut"]:
                for dd in (0.035, 0.075, 0.115):
                    q = Vector((x + rn_o.uniform(-0.008, 0.008), sgn * a_face, zt_nom(a_face))) - Nn * dd
                    _nail8(mb, q + Dd * (sgf * 0.0003), Dd * sgf)
            for xt, sx_ in ((o["trim"][0], -1.0), (o["trim"][1], 1.0)):
                for ply in range(2):
                    ac = ha + pw * (ply + 0.5)
                    for dd in (0.045, 0.105):
                        q = Vector((xt + sx_ * (RAFTER_W / 2 + 0.0003), sgn * ac, zt_nom(ac))) - Nn * dd
                        _nail8(mb, q, Vector((sx_, 0.0, 0.0)))

    # ---------------- limatesas y cabios de testero ----------------
    test_y = {}
    if kind == "hip":
        for sx in (-1, 1):
            for sy in (-1, 1):
                t0, t1 = 0.012, hd + ov + (0.035 if tails else -0.03)
                n = max(3, int(math.ceil((t1 - t0) / 0.45)) + 1)
                ts = [t0 + (t1 - t0) * i / (n - 1) for i in range(n)]
                # pájaro de la limatesa sobre la esquina de soleras
                for tt in (hd - PLATE_W, hd):
                    ts.append(tt)
                ts = sorted(set(ts))
                drop = 0.025 * tp / math.sqrt(2) + 0.002
                pts, zb_, zt_ = [], [], []
                sag = r.uniform(0, 0.008)
                for t in ts:
                    pts.append(Vector((sx * (xr + t), sy * t, 0.0)))
                    z = R.zt0 + (hd - t) * tp - drop - sag * math.sin(PI * min(t / hd, 1.0))
                    zt_.append(z)
                    zbb = z - (R.Dv + 0.05)
                    if hd - PLATE_W - 1e-6 <= t <= hd + 1e-6:
                        zbb = max(zbb, PLATE_H + 0.001)
                    if t > hd + ov - 0.1:
                        zbb += (t - (hd + ov - 0.1)) / 0.135 * R.Dv * 0.45
                    zb_.append(zbb)
                _beam(mb, pts, Z, 0.05, zb_, zt_, "wood", c=0.005, cut0=((0.0, sy * 0.001, 0.0), (0.0, sy, 0.0)))
            # cabios de testero (corren en X) a ambos lados del eje, cortados contra las limatesas
            k = int((hd + ov - 0.1) / spacing)
            for j in range(-k, k):
                yj = (j + 0.5) * spacing + r.uniform(-0.008, 0.008)
                sy = 1 if yj > 0 else -1
                xh = abs(yj) + (hw - hd) + 0.037
                a_t = _tail_end(hw + ov, r.uniform(-0.012, 0.012), tails)
                if a_t - xh < 0.25:
                    continue
                test_y.setdefault(sx, []).append(yj)
                plane, _ = _hip_side_plane(R, sx, sy, (sx * a_t, yj))
                _rafter(mb, R, "x", yj, sx, xh, a_t, r, tails, cut0=plane)
                seats.append(("x", yj, sx, False, True))

    # ---------------- clavazón de cabios (segunda pasada AAA) ----------------
    # clavos lanceros del pájaro a la solera (2 por cara, inclinados ~30°, fuera de los frisos) y de la cabeza del cabio a la
    # tabla de cumbrera (1 por cara). Los cabios de remate que vuelan fuera del muro no tienen solera debajo.
    rn = rng(seed * 31 + 7)
    for axis, c, sg, to_ridge, ok in seats:
        h_e, lim = (hd, hw) if axis == "y" else (hw, hd)
        on_plate = abs(c) < lim - RAFTER_W / 2 - 0.01
        for side in (-1, 1):
            face = c + side * (RAFTER_W / 2 + 0.0003)
            pts_ = []
            if on_plate:
                for da in (0.03, 0.065):
                    pts_.append((h_e - PLATE_W + da + rn.uniform(-0.006, 0.006), PLATE_H + 0.022 + rn.uniform(-0.004, 0.004),
                                 0.55, 0.0))
            if to_ridge and ok:
                a_n = a_ridge + 0.045 + rn.uniform(-0.01, 0.01)
                pts_.append((a_n, R.zt0 + (hd - a_n) * tp - 0.055 + rn.uniform(-0.01, 0.01), 0.0, 0.6))
            for a_n, z_n, up_, back_ in pts_:
                if axis == "y":
                    _nail8(mb, Vector((face, sg * a_n, z_n)), Vector((side, sg * back_, up_)).normalized())
                else:
                    _nail8(mb, Vector((sg * a_n, face, z_n)), Vector((sg * back_, side, up_)).normalized())

    # ---------------- rastreles / correas ----------------
    cov_top = {"tile": BAT_T + 0.012, "sheet": PUR_T - 0.002, "boards": -0.003}[cover]

    def raf_us(s):
        """(u del cabio en la vertiente, a mínima del cabio en función de |coord|) de los cabios bajo la vertiente s."""
        if s in ("front", "back"):
            sg_ = 1.0 if s == "front" else -1.0
            return [(sg_ * x, (abs(x) - (hw - hd) + 0.037) if (kind == "hip" and abs(x) > xr - 0.03) else 0.0) for x in raf_x], hd
        sg_ = 1.0 if s == "right" else -1.0
        return [(sg_ * y, abs(y) + (hw - hd) + 0.037) for y in test_y.get(1 if s == "right" else -1, [])], hw
    for s in R.slopes:
        O, U, V, N = R.frame(s)
        rus, h_e_s = raf_us(s)
        vlist = _batten_vs(R.vlen) if cover == "tile" else (_purlin_vs(R.vlen) if cover == "sheet" else [])
        bw, bt = (BAT_W, BAT_T) if cover == "tile" else (PUR_W, PUR_T)
        if cover == "sheet":
            # correa aserrada en bruto 48 mm (tolerancia de madera verde sobre 50 mm): con el asiento irregular de abajo
            # su cara superior queda <= 50,3 mm, siempre 1,7 mm o más bajo la lámina (SHEET_N = 52 mm)
            bt = PUR_T - 0.002
        mat = "wood" if cover == "tile" else "wood_grey"
        for vb in vlist:
            u0, u1 = R.u_limits(s, vb + bw / 2)
            u0, u1 = u0 + (0.03 if kind == "hip" else 0.0), u1 - (0.03 if kind == "hip" else 0.0)
            if u1 - u0 < 0.15:
                continue
            spans = [(u0, u1)]
            hole_u = None
            if sp is not None:
                px, py = R.to_plan(s, 0.0, vb)
                if s in ("front", "back") and abs(py - sp[1]) < sp[2] * 1.05:
                    hc = math.sqrt(max(sp[2] ** 2 - (py - sp[1]) ** 2, 0.0)) * r.uniform(0.45, 0.72)
                    cu = sp[0] if s == "front" else -sp[0]
                    if hc > 0.05:
                        hole_u = (cu - hc, cu + hc)
            # tramos de 3–4,8 m con juntas a tope
            cuts = [u0]
            while cuts[-1] + 4.8 < u1:
                cuts.append(cuts[-1] + r.uniform(3.0, 4.8))
            cuts.append(u1)
            for a, b in zip(cuts[:-1], cuts[1:]):
                segs = [(a, b, 0.0, 0.0)]
                if hole_u is not None and hole_u[0] < b and hole_u[1] > a:
                    segs = []
                    if hole_u[0] - a > 0.12:
                        segs.append((a, hole_u[0], 0.0, 1.0))
                    if b - hole_u[1] > 0.12:
                        segs.append((hole_u[1], b, -1.0, 0.0))
                for (sa, sb, brk0, brk1) in segs:
                    sa2, sb2 = sa + (0.0015 if sa > u0 else 0.0), sb - (0.0015 if sb < u1 else 0.0)
                    nseg = max(2, int(math.ceil((sb2 - sa2) / 0.6)) + 1)
                    us = [sa2 + (sb2 - sa2) * i / (nseg - 1) for i in range(nseg)]
                    droop = r.uniform(0.02, 0.09) * damage if (brk0 or brk1) and r.uniform() < 0.6 else 0.0
                    pts = []
                    for i, u in enumerate(us):
                        # asiento irregular sobre los cabios: cara inferior 1,5–2,3 mm sobre el plano de cabios (nunca entra
                        # en un cabio con flecha); la cara superior la limita el grosor bt de arriba
                        dn = r.uniform(0.0005, 0.0013) if cover == "sheet" else r.uniform(0.0, 0.0015)
                        if droop:
                            t = (u - sa2) / (sb2 - sa2) if brk1 else (sb2 - u) / (sb2 - sa2)
                            dn -= droop * max(0.0, (t - 0.55) / 0.45) ** 2 * 1.0
                        pts.append(O + U * u + V * (vb + r.uniform(-0.003, 0.003)) + N * (0.001 + dn))
                    _beam(mb, pts, N, bw, 0.0, bt, mat, c=0.003, jag0=0.03 if brk0 else 0.0, jag1=0.03 if brk1 else 0.0, r=r)
                    # clavos del rastrel / correa en cada cabio que cruza (1 en el rastrel de 5 cm, 2 en la correa de 7,5); el tramo
                    # roto que cuelga conserva los clavos de su mitad sana (la que sigue sobre los cabios)
                    nl = [((p_ - O).dot(U), (p_ - O).dot(N) - 0.001) for p_ in pts]
                    a_v = h_e_s + ov - vb * R.cp
                    for (ur, amin) in rus:
                        if not (sa2 + 0.03 < ur < sb2 - 0.03) or a_v < amin + 0.03:
                            continue
                        if droop and ((ur - sa2) / (sb2 - sa2) if brk1 else (sb2 - ur) / (sb2 - sa2)) > 0.45:
                            continue
                        if sp is not None:
                            px_, py_ = R.to_plan(s, ur, vb)
                            if math.hypot(px_ - sp[0], py_ - sp[1]) < sp[2] * 1.15:
                                continue
                        k_ = max(0, min(len(nl) - 2, int((ur - nl[0][0]) / max(nl[1][0] - nl[0][0], 1e-6))))
                        t_ = (ur - nl[k_][0]) / max(nl[k_ + 1][0] - nl[k_][0], 1e-6)
                        dn_ = nl[k_][1] + (nl[k_ + 1][1] - nl[k_][1]) * t_
                        for dv_ in ((0.0,) if cover == "tile" else (-0.02, 0.02)):
                            # bajo lámina el clavo queda a ras (cabeza de 0,6 mm): nunca toca la lámina que asienta encima
                            _nail8(mb, O + U * (ur + rn.uniform(-0.006, 0.006)) + V * (vb + dv_) + N * (0.001 + dn_ + bt), N,
                                   h=0.0016 if cover == "tile" else 0.0006)
        # tabla de alero / calza de arranque (sobre las colas)
        u0, u1 = R.u_limits(s, 0.07)
        if kind == "hip":
            u0, u1 = u0 + 0.09, u1 - 0.09
        if cover == "tile":
            tb = BAT_T + 0.010
            pts = [O + U * (u0 + (u1 - u0) * i / 6) + V * 0.07 + N * 0.001 for i in range(7)]
            _beam(mb, pts, N, 0.14, 0.0, tb, "wood_grey", c=0.004)

    # ---------------- fascia (sin colas) y tapajuntas de remate ----------------
    if not tails:
        ze = R.zt0 - ov * tp
        for sg in (-1, 1):
            y0 = sg * (hd + ov + 0.0135)
            xe = (hw + ov + 0.026) if kind == "hip" else (hw + R.ovr + 0.026)
            dyf = sg * abs(r.uniform(-0.003, 0.003))
            _beam(mb, [(-xe, y0, 0), (0, y0 + dyf, 0), (xe, y0, 0)], Z, 0.025,
                  ze - 0.20, ze + cov_top / R.cp, "wood_grey", c=0.004)
            for x in raf_x:                   # dos clavos de la fascia en la testa de cada cabio
                if abs(x) > xe - 0.04:
                    continue
                yf = y0 + dyf * (1.0 - abs(x) / xe) + sg * 0.0125
                for zz in (ze - 0.045, ze - 0.115):
                    _nail8(mb, Vector((x + rn.uniform(-0.008, 0.008), yf, zz + rn.uniform(-0.006, 0.006))), Vector((0, sg, 0)))
            if kind == "hip":
                x0 = sg * (hw + ov + 0.0135)
                ye = hd + ov - 0.001
                _beam(mb, [(x0, -ye, 0), (x0 + sg * abs(r.uniform(-0.003, 0.003)), 0, 0), (x0, ye, 0)], Z, 0.025,
                      ze - 0.20, ze + cov_top / R.cp, "wood_grey", c=0.004)
    if kind == "gable":
        for sx in (-1, 1):
            xb = sx * (hw + R.ovr + 0.0145)
            for sy in (-1, 1):
                ys = [sy * a for a in (0.0, R.run * 0.33, R.run * 0.66, R.run + 0.02)]
                btop = {"tile": BAT_T + 0.018, "sheet": PUR_T - 0.002, "boards": -0.003}[cover]
                zt_ = [R.zt0 + (hd - abs(y)) * tp + btop / R.cp for y in ys]
                zb_ = [z - 0.24 for z in zt_]
                _beam(mb, [(xb + sx * abs(r.uniform(-0.003, 0.003)), y, 0) for y in ys], Z, 0.025, zb_, zt_, "wood_grey", c=0.004,
                      cut0=((0, sy * 0.001, 0), (0, sy, 0)))

    # ---------------- tirantes, nudillos, pendolones y correas de apoyo ----------------
    if ties:
        for i, x in enumerate(commons):
            if i % 2:
                continue
            side = 1 if (i // 2) % 2 == 0 else -1
            xt = x + side * (RAFTER_W / 2 + 0.025 + 0.001)
            yy = hd - 0.004
            z0 = PLATE_H + 0.001
            # tirante sobre las soleras, extremos cortados por el faldón (si pasa por un hueco de chimenea se corta a plomo a
            # 5 cm del ladrillo: queda en dos tramos, cada uno atornillado a su cabio)
            c0_, c1_ = ((0, -hd, R.zt0 - 0.015), Vector((0, -R.sp, R.cp))), ((0, hd, R.zt0 - 0.015), Vector((0, R.sp, R.cp)))
            gap_ = [o for o in opn if abs(xt - o["cx"]) < o["hx"] + 0.026]
            if gap_:
                o = gap_[0]
                ya_, yb_ = sorted((o["sg"] * o["A0"], o["sg"] * o["A1"]))
                _beam(mb, [(xt, -yy - 0.2, 0), (xt, ya_, 0)], Z, 0.05, z0, z0 + 0.15, "wood", c=0.004, cut0=c0_)
                _beam(mb, [(xt, yb_, 0), (xt, yy + 0.2, 0)], Z, 0.05, z0, z0 + 0.15, "wood", c=0.004, cut1=c1_)
            else:
                _beam(mb, [(xt, -yy - 0.2, 0), (xt, 0, 0), (xt, yy + 0.2, 0)], Z, 0.05, z0, z0 + 0.15, "wood", c=0.004,
                      cut0=c0_, cut1=c1_)

            def bolts(a_from, zlo, zhi, cut_dn, xt_, n_max=2, step=0.02, gap=0.08, x=x, side=side):
                """Pernos pasantes tirante/nudillo–cabio donde ambos se traslapan (banda útil >= 5 cm)."""
                spots = []
                for k in range(40):
                    a = a_from + step * k
                    lo = max(zlo, R.zt0 + (hd - a) * tp - R.Dv) + 0.025
                    hi = min(zhi, R.zt0 + (hd - a) * tp - cut_dn) - 0.025
                    if hi > lo and (not spots or abs(a - spots[-1][0]) >= gap):
                        spots.append((a, (lo + hi) / 2))
                    if len(spots) >= n_max:
                        break
                for a, zz in spots:
                    for sgn in (-1, 1):
                        _bolt_thru(mb, Vector((xt_ + side * 0.0255, sgn * a, zz)), Vector((x - side * (RAFTER_W / 2 + 0.0003), sgn * a, zz)),
                                   r=rn)
            # perno del tirante (por dentro del muro, donde el tirante y el cabio se traslapan)
            bolts(hd - PLATE_W - 0.03, z0, z0 + 0.15, 0.015, xt, step=-0.02)
            # nudillo a 2/3 de la altura
            zc = PLATE_H + (R.z_ridge - PLATE_H) * 0.62
            ac = hd - (zc + 0.12 - R.zt0 + 0.02) / tp
            if ac > 0.4:
                _beam(mb, [(xt, -ac - 0.3, 0), (xt, ac + 0.3, 0)], Z, 0.05, zc, zc + 0.12, "wood", c=0.004,
                      cut0=((0, -hd, R.zt0 - 0.012), Vector((0, -R.sp, R.cp))), cut1=((0, hd, R.zt0 - 0.012), Vector((0, R.sp, R.cp))))
                bolts(ac + 0.02, zc, zc + 0.12, 0.012, xt, step=0.015, gap=0.07)
            # pendolón bajo la cumbrera en luces grandes
            if kingposts and d > 5.0 and i % 4 == 0:
                xp = x - side * 0.08
                # la cabeza entra 1 cm en la cumbrera (que tiene flecha): sin rendija entre pendolón y cumbrera
                fx = (xp + rb_end) / (2 * rb_end) * (nrs - 1)
                i_ = max(0, min(nrs - 2, int(fx)))
                sag_x = rsag[i_] + (rsag[i_ + 1] - rsag[i_]) * (fx - i_)
                _box(mb, (xp - 0.05, -0.05, 0.001), (xp + 0.05, 0.05, ridge_bot + sag_x + 0.01), "wood", bevel=0.005, seg=2)
                for sy in (-1, 1):            # clavos lanceros del pendolón a la cumbrera (inclinados hacia arriba)
                    for dx_ in (-0.025, 0.025):
                        _nail8(mb, Vector((xp + dx_, sy * 0.0503, ridge_bot + sag_x - 0.045)), Vector((0, sy, -0.55)).normalized())

    # ---------------- frisos entre cabios en los muros de alero ----------------
    if blocking:
        zt_w = R.zt0 + 0.005 * tp - 0.002
        tie_occ = [(x + sd * (RAFTER_W / 2 + 0.026), 0.025) for x, sd in tie_x.items()]
        for sg in (-1, 1):
            occ = [(x, RAFTER_W / 2) for x in raf_x if abs(x) <= hw] + tie_occ
            lim = (hw - PLATE_W - 0.05) if kind == "hip" else hw - 0.002
            _blocking(mb, occ, -lim, lim, lambda u, sg=sg: (u, sg * (hd - 0.025), 0.0), PLATE_H + 0.001, zt_w)
            if kind == "hip":
                occ = [(y, RAFTER_W / 2) for y in test_y.get(sg, [])]
                lim = hd - PLATE_W - 0.05
                _blocking(mb, occ, -lim, lim, lambda u, sg=sg: (sg * (hw - 0.025), u, 0.0), PLATE_H + 0.001, zt_w)

    # ---------------- escombro de madera bajo el hueco ----------------
    if sp is not None and debris:
        for idb in range(int(2 + 4 * damage)):
            L = r.uniform(0.3, 1.4)
            a = r.uniform(0, 2 * PI)
            cx = min(max(sp[0] + r.uniform(-0.6, 0.6) * sp[2], -hw + 0.5), hw - 0.5)
            cy = min(max(sp[1] + r.uniform(-0.6, 0.6) * sp[2], -hd + 0.5), hd - 0.5)
            zb0 = 0.001 + 0.0013 * idb                     # cada trozo a otra cota y algo inclinado: nunca coplanares
            p0 = Vector((cx - math.cos(a) * L / 2, cy - math.sin(a) * L / 2, zb0))
            p1 = Vector((cx + math.cos(a) * L / 2, cy + math.sin(a) * L / 2, zb0 + 0.006 + 0.004 * (idb % 3)))
            big = r.uniform() < 0.35
            wd, ht = (RAFTER_W, RAFTER_D) if big else (BAT_W, BAT_T)
            if big:
                p1.z += r.uniform(0.0, 0.25)
            _beam(mb, [p0, p1], Z, wd if not big else ht, 0.0, ht if not big else wd, "wood", c=0.003,
                  jag0=0.04, jag1=0.04, r=r)
    return R.finalize(mb)


# =====================================================================================================================
# 2) TEJA CURVA (canal + cobija)
# =====================================================================================================================
TILE_GAP = 0.003
LB = 1.5 * (TILE_T + TILE_GAP)          # el borde bajo del canal apoya DENTRO del canal inferior (anidado sin intersección)


def _lb(e):
    """Elevación de la boca baja del canal para la galga e: holgura TILE_GAP contra el canal inferior (LB con e = 0,30)."""
    return (TILE_T + TILE_GAP) * TILE_L / e
CAP_L, CAP_RN, CAP_RW, CAP_T, CAP_TH, CAP_STEP = 0.42, 0.105, 0.135, 0.014, math.radians(66.0), 0.32

# Niveles de detalle de barrel_tiles(detail=...). La disposición (qué teja falta, cuál se corre o se rompe, el hueco, los
# caballetes y los cortes del cordón) es IDÉNTICA en los tres niveles con la misma semilla: se puede cambiar de nivel sin saltos.
#   cob / can / cap : segmentos del arco de cobija / canal / caballete (con 5 el diedro es de 28°: sombreado suave con el
#                     ángulo de 30° de MB.finish; con 4 el arco se ve facetado). El canal de 'low' usa 3 tramos desiguales
#                     (faceta central de ±25°, la única parte del canal que dejan ver las cobijas).
#   open            : forma de las piezas NO expuestas (las expuestas siempre son sólidos cerrados, ver barrel_tiles).
#   boq / bead / tube: puntos del arco de las boquillas del alero, (puntos del perfil, paso de estaciones x 0,14 m) del cordón de
#                     mortero de los caballetes y segmentos del remate de limatesas.
TILE_LOD = {
    # Segunda pasada AAA (2026-11-19): ningún nivel factea el arco (8 tramos de 17,5° en la cobija, >= 7 en el canal, 9 en el
    # caballete) y todas las piezas llevan la boca baja con canto matado de 3 mm (TILE_BEV). Los niveles solo difieren en las
    # caras OCULTAS que se omiten y en el detalle del cordón de mortero.
    "high": dict(cob=8, can=8, cap=9, open=None, cap_mode="closed", boq=12, bead=(6, 1), tube=16, eave_extra=0, eave_cob=0),
    "mid": dict(cob=8, can=8, cap=9, open="sides", cap_mode="sides", boq=12, bead=(6, 1), tube=16, eave_extra=1, eave_cob=1),
    "low": dict(cob=8, can=7, cap=9, open="lip", cap_mode="lip", boq=10, bead=(6, 2), tube=14, eave_extra=1, eave_cob=1),
}
TILE_BEV = 0.003                        # canto matado de la boca baja (barro cocido: aristas boleadas de 2–4 mm)
_CAN_LOW = tuple(math.radians(a) for a in (-70.0, -25.0, 25.0, 70.0))
_CAN_HALF = math.radians(25.0)          # semiancho angular de la franja del canal-prisma
_FULL = frozenset(("sides", "hid", "cap"))
_MODES = {"closed": _FULL, "sides": frozenset(("sides",)), "lip": frozenset()}


def _tile_piece(mb, M, seg, r, convex, wide_bottom, x0=0.0, x1=TILE_L, jag0=0.0, jag1=0.0, rn=TILE_RN, rw=TILE_RW,
                t=TILE_T, th=TILE_TH, L=TILE_L, mat="tile", mode="closed", angles=None, lip_c=False, taper=1.0, bev=TILE_BEV):
    """Teja troncocónica en local: X = largo (0..L, x = 0 es la boca de ABAJO), arco en YZ con centro en el eje X.
    x0/x1 recortan (pieza rota); jag0/jag1 astillan esos extremos con `r` (rng propio de la pieza). El cono es recto, así que
    bastan dos anillos (un anillo intermedio no añade forma, solo triángulos).
    mode: 'closed' sólido cerrado · 'sides' cara vista + labio de la boca baja + cantos laterales (sin cara oculta ni testa
    alta) · 'lip' cara vista + labio · 'prism' (solo canal) franja central cerrada de 8 tris (fondo plano de ±25° a la
    profundidad del intradós y quilla en el trasdós: queda DENTRO del volumen del canal real, así que conserva sus holguras)
    · o un conjunto con los grupos que se añaden a cara vista + labio: {'sides', 'hid' (cara oculta), 'cap' (testa alta)}.
    lip_c (solo con 'lip'): labio solo en los tramos centrales (|ángulo| < 45°). taper < 1: el arco se cierra en la boca
    estrecha (ángulos x taper): los cantos de dos piezas anidadas nunca quedan coplanares.
    La cara vista es el trasdós de la cobija (convex) y el intradós del canal. Los modos abiertos se orientan bien con el
    recálculo de normales de MB.finish (el vértice más alejado del centro siempre pertenece a una cara con la normal hacia
    fuera); lo verifica el test con rayos."""
    def ri(x):
        f = x / L
        return rn + (rw - rn) * ((1.0 - f) if wide_bottom else f)

    def jag(pts, j, sg):
        return [p + Vector((sg * r.uniform(0.0, j), 0, 0)) for p in pts] if j else pts

    F = mb.face
    if mode == "prism":
        rings = []
        for x, j, sg in ((x0, jag0, 1.0), (x1, jag1, -1.0)):
            rr = ri(x)
            uc = rr * math.sin(_CAN_HALF)
            pts = jag([Vector((x, -uc, -rr)), Vector((x, uc, -rr)), Vector((x, 0.0, -(rr + t)))], j, sg)
            rings.append([mb.bm.verts.new(M @ p) for p in pts])
        a, b = rings
        F([a[0], a[1], b[1], b[0]], mat)
        F([a[1], a[2], b[2], b[1]], mat)
        F([a[2], a[0], b[0], b[2]], mat)
        F([a[2], a[1], a[0]], mat)
        F([b[0], b[1], b[2]], mat)
        return
    A = list(angles) if angles is not None else [-th + 2 * th * i / seg for i in range(seg + 1)]
    n = len(A) - 1
    s = 1.0 if convex else -1.0

    def arc(x, rad):
        f = (1.0 - x / L) if wide_bottom else x / L
        k = taper + (1.0 - taper) * f
        return [Vector((x, rad * math.sin(a * k), s * rad * math.cos(a * k))) for a in A]
    o0, i0 = arc(x0, ri(x0) + t), arc(x0, ri(x0))
    o1, i1 = arc(x1, ri(x1) + t), arc(x1, ri(x1))
    if jag0:
        d0 = [r.uniform(0.0, jag0) for _ in range(2 * (n + 1))]
        o0 = [p + Vector((d0[k], 0, 0)) for k, p in enumerate(o0)]
        i0 = [p + Vector((d0[n + 1 + k], 0, 0)) for k, p in enumerate(i0)]
    if jag1:
        d1 = [r.uniform(0.0, jag1) for _ in range(2 * (n + 1))]
        o1 = [p - Vector((d1[k], 0, 0)) for k, p in enumerate(o1)]
        i1 = [p - Vector((d1[n + 1 + k], 0, 0)) for k, p in enumerate(i1)]
    V0, H0, V1, H1 = (o0, i0, o1, i1) if convex else (i0, o0, i1, o1)
    # pieza de barro hecha a mano: anillo intermedio con comba hacia fuera (0,4–1,2 mm, nunca hacia la pieza vecina: las
    # holguras de anidado de 3 mm se conservan) e irregularidad del arco; pseudoaleatorio por posición (no gasta el rng)
    VM = HM = None
    if x1 - x0 > 0.12:
        tq = M.translation
        hsh = math.sin(tq.x * 127.1 + tq.y * 311.7 + tq.z * 74.7) * 43758.5453
        u1_, u2_, u3_ = (hsh % 1.0), (hsh * 7.31) % 1.0, (hsh * 13.7) % 1.0
        cb = 0.0004 + 0.0008 * u1_
        xm = 0.5 * (x0 + x1) + 0.06 * (u2_ - 0.5)
        f_ = (1.0 - xm / L) if wide_bottom else xm / L
        km = taper + (1.0 - taper) * f_
        dr = [cb * (1.0 + 0.35 * math.sin(2 * a + 6.28 * u2_) + 0.25 * math.sin(3 * a + 6.28 * u3_)) for a in A]

        def arc_m(rad):
            return [Vector((xm, (rad + dr[k]) * math.sin(a * km), s * (rad + dr[k]) * math.cos(a * km))) for k, a in enumerate(A)]
        om, im_ = arc_m(ri(xm) + t), arc_m(ri(xm))
        VM, HM = (om, im_) if convex else (im_, om)

    def mk(pts):
        return [mb.bm.verts.new(M @ p) for p in pts]
    g = _MODES[mode] if isinstance(mode, str) else mode
    C0 = None
    if bev > 0 and not jag0 and x1 - x0 > 4 * bev:
        # boca baja con canto matado: la cara vista arranca bev más arriba y un chaflán la une con el labio
        C0 = [V0[k] + (H0[k] - V0[k]).normalized() * bev for k in range(n + 1)]
        V0 = [p + Vector((bev, 0.0, 0.0)) for p in V0]
    v0, v1 = mk(V0), mk(V1)
    vm = mk(VM) if VM is not None else None
    for i in range(n):
        if vm is None:
            F([v0[i], v0[i + 1], v1[i + 1], v1[i]], mat)      # cara vista
        else:
            F([v0[i], v0[i + 1], vm[i + 1], vm[i]], mat)
            F([vm[i], vm[i + 1], v1[i + 1], v1[i]], mat)
    if C0 is not None:
        c0 = mk(C0)
        for i in range(n):
            F([v0[i + 1], v0[i], c0[i], c0[i + 1]], mat)      # canto matado
    else:
        c0 = v0
    if not g and lip_c:
        # solo el labio central (|ángulo| < 45°): los costados de la boca se ven de canto y casi no cuentan
        keep = [i for i in range(n) if abs(A[i] + A[i + 1]) / 2 < math.radians(45.0)]
        h0 = {i: mb.bm.verts.new(M @ H0[i]) for i in sorted({q for i in keep for q in (i, i + 1)})}
        for i in keep:
            F([c0[i + 1], c0[i], h0[i], h0[i + 1]], mat)
        return
    h0 = mk(H0)
    for i in range(n):
        F([c0[i + 1], c0[i], h0[i], h0[i + 1]], mat)          # labio (testa de la boca baja)
    if not g:
        return
    if "hid" in g or "cap" in g:
        h1 = mk(H1)
    else:
        h1 = {0: mb.bm.verts.new(M @ H1[0]), n: mb.bm.verts.new(M @ H1[n])}
    hm = None
    if vm is not None:
        hm = mk(HM) if "hid" in g else {0: mb.bm.verts.new(M @ HM[0]), n: mb.bm.verts.new(M @ HM[n])}
    for i in range(n):
        if "hid" in g:
            if hm is None:
                F([h0[i], h0[i + 1], h1[i + 1], h1[i]], mat)  # cara oculta
            else:
                F([h0[i], h0[i + 1], hm[i + 1], hm[i]], mat)
                F([hm[i], hm[i + 1], h1[i + 1], h1[i]], mat)
        if "cap" in g:
            F([v1[i], v1[i + 1], h1[i + 1], h1[i]], mat)      # testa alta
    if "sides" in g:
        for i in (0, n):
            sv = [v0[i]] + ([vm[i]] if vm is not None else []) + [v1[i], h1[i]] + ([hm[i]] if hm is not None else []) + [h0[i]]
            F(sv + ([c0[i]] if C0 is not None else []), mat)  # cantos laterales


def _plug(mb, outline, th, m, mat="mortar", e=0.004):
    """Tapón de mortero (boquilla de alero / tapón de caballete) con la cara vista de canto boleado a mano: el anillo de la
    cara (z = 0) se encoge e hacia el centro y el cuerpo llega a th (en el espacio de m)."""
    cx = sum(p[0] for p in outline) / len(outline)
    cy = sum(p[1] for p in outline) / len(outline)

    def shrink(p, k_e):
        dx, dy = p[0] - cx, p[1] - cy
        L = math.hypot(dx, dy)
        k = max(L - k_e, 0.4 * L) / L if L > 1e-9 else 1.0
        return (cx + dx * k, cy + dy * k)
    rings = [[m @ Vector((*shrink(p, e), 0.0)) for p in outline], [m @ Vector((*shrink(p, 0.3 * e), 0.6 * e)) for p in outline],
             [m @ Vector((p[0], p[1], 1.5 * e)) for p in outline], [m @ Vector((p[0], p[1], th)) for p in outline]]
    _loft(mb, rings, mat)


def _frame_m(X, Y, Z, O):
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = X[i], Y[i], Z[i], O[i]
    return m


def _tile_m(u, vb, nb, nt, L=TILE_L):
    """Local de teja -> local de vertiente (u, v, n): eje del arco de (u, vb, nb) a (u, vb + L, nt)."""
    X = Vector((0.0, L, nt - nb)).normalized()
    Y = Vector((-1.0, 0.0, 0.0))
    return _frame_m(X, Y, X.cross(Y), Vector((u, vb, nb)))


def _canal_sec(v_rel, e=TILE_E):
    """Secciones de canal (centro n, ri, ro) que cubren v_rel (relativo a la base de la hilada) — hiladas k-1, k, k+1."""
    out = []
    lb = _lb(e)
    for off in (-e, 0.0, e):
        x = v_rel - off
        if -1e-9 <= x <= TILE_L + 1e-9:
            ri = TILE_RN + (TILE_RW - TILE_RN) * x / TILE_L
            out.append((lb * (1.0 - x / TILE_L) + ri + TILE_T, ri, ri + TILE_T))
    return out


def _cobija_lifts(e=TILE_E):
    """Altura del eje de la cobija (relativa a TILE_N) en su boca ancha (abajo) y estrecha (arriba), resuelta numéricamente para
    que no toque los canales vecinos (a ±S/2) ni la cobija inferior. Estado estacionario: igual para todas las hiladas."""
    th, S, g = TILE_TH, TILE_S, TILE_GAP
    D = TILE_RW - TILE_RN
    angs = [-th + 2 * th * i / 16 for i in range(17)]
    xs = [TILE_L * i / 12 for i in range(13)]
    nb = nt = 0.0

    def ri_cob(x):
        return TILE_RW - D * x / TILE_L

    for _ in range(6):
        req = []
        for x in xs:
            ri = ri_cob(x)
            ro = ri + TILE_T
            q = -1.0
            for (cn, rci, rco) in _canal_sec(x, e):
                for cu in (S / 2, -S / 2):
                    # puntos de la cobija contra la cara superior del canal
                    for rr in (ri, ro):
                        for a in angs:
                            du = rr * math.sin(a) - cu
                            if abs(du) <= rci * math.sin(th):
                                top = cn - math.sqrt(max(rci ** 2 - du ** 2, 0.0))
                            elif abs(du) <= rco * math.sin(th):
                                f = (abs(du) - rci * math.sin(th)) / ((rco - rci) * math.sin(th))
                                top = cn - (rci + f * (rco - rci)) * math.cos(th)
                            else:
                                continue
                            q = max(q, top + g - rr * math.cos(a))
                    # cantos del canal contra la cara interior de la cobija
                    for rr in (rci, rco):
                        for sg in (-1, 1):
                            uq = cu + sg * rr * math.sin(th)
                            nq = cn - rr * math.cos(th)
                            if abs(uq) <= ri * math.sin(th):
                                q = max(q, nq + g - math.sqrt(ri ** 2 - uq ** 2))
                            elif abs(uq) <= ro * math.sin(th):
                                q = max(q, nq + g - ri * math.cos(th))
            # sobre el plano de rastreles
            q = max(q, g - ri * math.cos(th))
            # cobija inferior (su boca estrecha queda bajo la ancha de esta)
            xl = x + e
            if xl <= TILE_L:
                nl = nb + (nt - nb) * xl / TILE_L
                rol = ri_cob(xl) + TILE_T
                for a in angs:
                    uq, nq = rol * math.sin(a), nl + rol * math.cos(a)
                    if abs(uq) < ri * math.sin(th):
                        q = max(q, nq + g - math.sqrt(ri ** 2 - uq ** 2))
            req.append(q)
        nb2 = max(q for x, q in zip(xs, req) if x <= TILE_L / 2)
        nt2 = max(q for x, q in zip(xs, req) if x >= TILE_L / 2)
        lift = max(q - (nb2 + (nt2 - nb2) * x / TILE_L) for x, q in zip(xs, req))
        nb, nt = nb2 + max(lift, 0.0), nt2 + max(lift, 0.0)
    return nb, nt


_COB = {}


def _cob(e=TILE_E):
    k = round(e, 3)
    if k not in _COB:
        _COB[k] = _cobija_lifts(k)
    return _COB[k]


def _tile_env(e=TILE_E):
    """Altura máxima de la capa de teja sobre TILE_N (perpendicular)."""
    nb, nt = _cob(e)
    can = max(_lb(round(e, 3)) + TILE_RN + TILE_T - TILE_RN * math.cos(TILE_TH), TILE_RW + TILE_T - TILE_RW * math.cos(TILE_TH))
    cob = max(nb + TILE_RW + TILE_T, nt + TILE_RN + TILE_T)
    return max(can, cob) + 0.012


def _cap_run(mb, R, P0, P1, b, normals, r, seg, h_layer, gap=0.004, beads=True, plug0=False, plug1=False, skip=None,
             bead_sides=(-1, 1), bead_depth=0.1, skirt=None, mode="closed", bead=(6, 1)):
    """Caballetes de P0 a P1 (boca ancha hacia P0, solape ~1/4) sobre la línea de cumbrera/limatesa, con cordones de mortero.
    b = 'arriba' del caballete; normals = normales de los dos planos; h_layer = altura de la capa de teja sobre el plano de cabios.
    skirt = (lado, z_piso): en ese lado el cordón es un faldón de mortero enrasado que baja del canto del caballete hasta z_piso
    (remate de hastial sobre la tabla de remate). mode = modo de _tile_piece de los caballetes (por dentro los tapa el lecho);
    bead = (puntos del perfil 6|4, paso de estaciones en múltiplos de 0,14 m). Los cortes del cordón no dependen del nivel."""
    P0, P1 = _vec(P0), _vec(P1)
    X = (P1 - P0).normalized()
    Z = (b - X * b.dot(X)).normalized()
    Y = Z.cross(X)
    Ltot = (P1 - P0).length

    def env(du):
        n = max(normals, key=lambda nn: nn.dot(Y) * (1 if du >= 0 else -1))
        return -du * n.dot(Y) / n.dot(Z) + h_layer / n.dot(Z)

    H = -1.0
    for rr in (CAP_RN, CAP_RW):
        for t_ in (0.0, CAP_T):
            rad = rr + t_
            for i in range(25):
                a = -CAP_TH + 2 * CAP_TH * i / 24
                du = rad * math.sin(a)
                H = max(H, env(du) + gap - rad * math.cos(a))
        for i in range(31):
            du = -rr * math.sin(CAP_TH) + 2 * rr * math.sin(CAP_TH) * i / 30
            H = max(H, env(du) + gap - math.sqrt(max(rr ** 2 - du ** 2, 0.0)))
    n_caps = max(1, int(math.ceil((Ltot - CAP_L) / CAP_STEP)) + 1)
    step = (Ltot - CAP_L) / max(n_caps - 1, 1) if n_caps > 1 else 0.0
    base = _frame_m(X, Y, Z, P0 + Z * H)
    for i in range(n_caps):
        x = i * step
        rot = (r.uniform(-1.2, 1.2), r.uniform(-0.25, 0.25))
        if skip is not None and skip(P0 + X * (x + CAP_L / 2)):
            continue
        M = base @ _T(x, 0, 0) @ _about((CAP_L / 2, 0, 0), _R("X", rot[0]) @ _R("Z", rot[1]))
        end = i in (0, n_caps - 1)        # los extremos vuelan sobre esquinas y remates: se ven por debajo
        _tile_piece(mb, M, seg, r, True, True, rn=CAP_RN, rw=CAP_RW, t=CAP_T, th=CAP_TH, L=CAP_L,
                    mode="closed" if end else mode)
    # tapón de mortero en las bocas de los extremos
    for flag, x, rr in ((plug0, 0.012, CAP_RW), (plug1, Ltot - 0.012 - 0.035, CAP_RN)):
        if not flag:
            continue
        rr2 = rr - 0.003
        pts = [(rr2 * math.sin(a), rr2 * math.cos(a)) for a in [-CAP_TH + 2 * CAP_TH * i / 8 for i in range(9)]]
        low = min(env(p[0]) for p in pts) - H - 0.04      # relativo al eje (antes quedaba por encima de las puntas)
        pts = [pts[0], *pts, pts[-1]]
        pts[0] = (pts[0][0], low)
        pts[-1] = (pts[-1][0], low)
        outline = list(reversed(pts))
        m = base @ _T(x, 0, 0) @ _frame_m(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, 0)))
        _plug(mb, outline, 0.035, m)
    if not beads:
        return H
    # cordones de mortero a ambos lados (con tramos desprendidos). Los cortes salen de un rng propio sobre la rejilla fija de
    # 0,14 m, así que son los mismos en todos los niveles; el nivel solo submuestrea las estaciones de cada tramo.
    nz = _N1(r, wl=0.7)
    rb = rng(int(r.integers(0, 2 ** 31)))
    npts, stride = bead
    for sg in bead_sides:
        n_st = max(2, int(Ltot / 0.14))
        runs, cur = [], []
        for i in range(n_st + 1):
            x = Ltot * i / n_st
            if rb.uniform() < 0.02 and len(cur) >= 3:
                runs.append(cur)
                cur = []
                continue
            cur.append(x)
        if cur:
            runs.append(cur)
        for run in runs:
            if len(run) < 3:
                continue
            if stride > 1:
                run = [x for ii, x in enumerate(run) if ii % stride == 0 or ii == len(run) - 1]
                if len(run) < 2:
                    continue
            rings = []
            for ii, x in enumerate(run):
                rr = (CAP_RW + CAP_RN) / 2
                yr = sg * (rr + CAP_T * 0.5) * math.sin(CAP_TH)
                zr = H + rr * math.cos(CAP_TH)
                k = 1.0 + 0.45 * nz(x + sg * 3.1)
                ye = yr + sg * 0.045 * k
                yb_ = yr + sg * 0.028 * k
                end = ii in (0, len(run) - 1)
                if skirt is not None and sg == skirt[0]:
                    zf = skirt[1]
                    prof = [(yr - sg * 0.03, zr + 0.004), (yr + sg * (0.004 + 0.004 * k), zr + 0.002),
                            (yr + sg * (0.008 + 0.006 * k), (zr + zf) / 2), (yr + sg * (0.004 + 0.004 * k), zf),
                            (yr - sg * 0.04, zf)]
                    if npts < 6:
                        prof = [prof[0], prof[2], prof[3], prof[4]]
                    if end:
                        cy, cz = yr - sg * 0.01, (zr + zf) / 2
                        prof = [(cy + (py - cy) * 0.7, cz + (pz - cz) * 0.7) for py, pz in prof]
                    o = P0 + X * x
                    rings.append([o + Y * py + Z * pz for (py, pz) in prof])
                    continue
                # el lecho baja hasta el fondo de los canales (sin huecos bajo el caballete)
                prof = [(yr - sg * 0.022, zr + 0.004), (yr + sg * 0.006, zr + 0.003), (yb_, (zr + env(yb_)) / 2 + 0.008 * k),
                        (ye, env(ye) - 0.01 + 0.007 * k), (ye + sg * 0.004, env(ye) - bead_depth),
                        (yr - sg * 0.03, env(yr) - bead_depth)]
                if npts < 6:
                    prof = [prof[0], prof[3], prof[4], prof[5]]
                if end:
                    # extremos del tramo redondeados (se encogen hacia el canto del caballete)
                    cy, cz = yr + sg * 0.01, zr - 0.02
                    prof = [(cy + (py - cy) * 0.35, cz + (pz - cz) * 0.35) for py, pz in prof]
                o = P0 + X * x
                rings.append([o + Y * py + Z * pz for (py, pz) in prof])
            _loft(mb, rings, "mortar")
    return H


def barrel_tiles(w, d, kind, pitch_deg, overhang, seed=0, missing=0.04, hole=None, rake=None, seg=6, detail="high"):
    """Teja curva de barro (canal + cobija alternadas, 0,45 m, solape 1/3) sobre roof_frame(kind, w, d, pitch_deg, overhang,
    cover='tile') con las mismas medidas. Canales con la boca estrecha abajo anidados en el canal inferior; cobijas resueltas
    numéricamente sobre los canales (sin intersecciones nominales). Recorte en limatesas por centro de pieza, caballetes con cordón
    de mortero en cumbrera y limatesas, boquillas de mortero en el alero, jitter por pieza, tejas faltantes, cobijas corridas
    (resbaladas 15–21 cm, salen de debajo de la superior y montan sobre la inferior sin intersecarla) y rotas.
    hole = (x, y, r) en planta: hueco que deja ver la estructura (usa damage_spot(...) para que coincida con roof_frame).

    detail = 'high' | 'mid' | 'low' (TILE_LOD). Misma disposición en los tres niveles. 'high' = todas las piezas son sólidos
    cerrados con `seg` segmentos (seg solo se usa en 'high'). En 'mid' y 'low' son sólidos cerrados SOLO las piezas EXPUESTAS:
    hiladas cuyo intradós se ve desde abajo en el vuelo del alero (y una más en 'mid'), líneas sobre el vuelo de remate del
    hastial, piezas junto al hueco, corridas o rotas, y toda pieza con una vecina (3 x 3 en su vertiente) faltante, corrida o
    rota. Las demás pierden primero las caras que nunca se ven: la cara inferior tapada por la hilada y los canales vecinos y la
    testa alta tapada por la hilada de arriba.
      'mid': cobija y canal = cara vista + labio + cantos (24 tris) · caballetes abiertos por dentro (los tapa el lecho).
      'low': cobija = trasdós de 5 tramos + labio (20 tris) · canal = franja central cerrada de 8 tris (el resto del canal lo
             tapan siempre las cobijas) · boquillas, cordón y remates simplificados.
    Las piezas abiertas solo se ven por su cara vista (orientada hacia fuera): no necesitan DoubleSide. Medido con
    test_G3 (--budget) en un hip de 16 x 12,5 m en planta con alero (14,8 x 11,3 + vuelo 0,6, 26°, 222,5 m² de faldón,
    ~6200 tejas):
      high ~331 k tris (~1490 tris/m²) · mid ~188 k (~845/m²) · low ~108 k (~485/m²)   [antes de este control: 524 k]."""
    if detail not in TILE_LOD:
        raise ValueError("detail debe ser 'high', 'mid' o 'low'")
    lod = dict(TILE_LOD[detail])
    if detail == "high":
        lod.update(cob=seg, can=seg, cap=seg + 1)
    R = _Roof(kind, w, d, pitch_deg, overhang, rake)
    r = rng(seed + 4242)
    mb = MB()
    courses = _tile_courses(R.vlen)
    ge = round(_galga(R.vlen), 3)                 # galga uniforme de este faldón (<= 0,30)
    nb_c, nt_c = _cob(ge)
    h_env = _tile_env(ge)
    lb_c = _lb(ge)
    hl = None
    if hole is not None:
        hx, hy = _plan_local(R, hole[0], hole[1])
        hl = (hx, hy, float(hole[2]))
    hn = _N1(r, wl=1.3)
    fu = _N1(r, wl=2.3)          # deriva suave de las líneas (todas juntas: no rompe el anidado)
    fn = _N1(r, wl=1.7)          # abultamiento suave de la capa
    clump = _N1(r, wl=1.1)
    D_T = TILE_RW - TILE_RN

    def in_hole(x, y, extra=0.0):
        if hl is None:
            return False
        dx, dy = x - hl[0], y - hl[1]
        a = math.atan2(dy, dx)
        rad = hl[2] * (1.0 + 0.2 * hn(a * 1.7)) + extra
        return dx * dx + dy * dy < rad * rad

    # ---- pasada 1: disposición (todas las decisiones aleatorias; no depende del nivel de detalle) ----
    frags, pieces, grid = [], [], {}
    for s in R.slopes:
        ulo, uhi = R.u_limits(s, 0.0)
        imax = int(abs(uhi) / (TILE_S / 2)) + 2
        for j in range(-imax, imax + 1):
            u_line = j * TILE_S / 2
            is_canal = (j % 2 == 0)
            line_off = r.uniform(-0.002, 0.002)
            for k, vb in enumerate(courses):
                vm = vb + TILE_L / 2
                u0, u1 = R.u_limits(s, vm)
                if kind == "gable":
                    if not (u0 + 0.112 <= u_line <= u1 - 0.112):
                        continue
                elif not (u0 + 0.03 <= u_line <= u1 - 0.03):
                    continue
                # deriva de las líneas: lenta a lo largo del faldón (entre hiladas seguidas cambia < 1,5 mm y el anidado conserva
                # su holgura de 3 mm; con la deriva rápida anterior las piezas anidadas se cruzaban)
                du_f = 0.010 * fu(u_line * 0.37 + vm * 0.15 + (0 if s in ("front", "back") else 7.0))
                u = u_line + du_f + line_off + 0.3 * r.uniform(-0.0015, 0.0015)
                px, py = R.to_plan(s, u, vm)
                if in_hole(px, py):
                    grid[(s, j, k)] = 1
                    if r.uniform() < 0.25:
                        frags.append((s, u, vm, is_canal))
                    continue
                near = in_hole(px, py, 0.45)
                pm = missing * (0.7 if is_canal else 1.35) * max(0.0, 1.0 + 1.6 * clump(px * 0.8 + py * 1.3))
                if near:
                    pm += 0.25
                if k == len(courses) - 1 and kind == "hip" and s in ("right", "left"):
                    pm *= 0.5
                if r.uniform() < pm:
                    grid[(s, j, k)] = 1
                    if r.uniform() < 0.3:
                        frags.append((s, u, vm, is_canal))
                    continue
                # abultamiento suave de la capa y jitter por pieza, acotados para que dos piezas anidadas no se crucen
                lift = 0.005 * max(0.0, fn(px * 0.2 + py * 0.3)) + 0.5 * r.uniform(0.0, 0.0015)
                roll, yaw, dv = 0.25 * r.uniform(-2.5, 2.5), 0.5 * r.uniform(-0.3, 0.3), r.uniform(-0.004, 0.004)
                x0, jag0, slid, lb, lt = 0.0, 0.0, 0.0, 0.0, 0.0
                if near and r.uniform() < 0.5 or r.uniform() < 0.012:
                    a_dv, a_lift, a_roll, a_yaw = r.uniform(0.03, 0.09), r.uniform(0.012, 0.025), r.uniform(-7, 7), r.uniform(-3.5, 3.5)
                    if not is_canal and k > 0:
                        # cobija corrida: resbala 15–21 cm (sale de debajo de la superior) y monta sobre la inferior; se levanta
                        # lo que pierde de holgura al resbalar + el giro en planta (limitado a ±1,2°) para no intersecarla
                        slid = 0.15 + (a_dv - 0.03)
                        dv -= slid
                        roll += a_roll
                        yaw = max(-1.2, min(1.2, yaw + 0.3 * a_yaw))
                        lt = 0.004 + D_T * slid / TILE_L
                        lb = lt + 3.0 * 0.225 * math.sin(math.radians(abs(yaw))) + 0.3 * a_lift
                elif near and r.uniform() < 0.4 or r.uniform() < 0.025:
                    x0, jag0 = r.uniform(0.05, 0.16), 0.03         # rota: falta el borde visto
                jseed = int(r.integers(0, 2 ** 31)) if jag0 else 0
                boq = k == 0 and not is_canal and r.uniform() < 0.8 and x0 == 0.0
                grid[(s, j, k)] = 2 if (slid or x0) else 0
                pieces.append((s, j, k, u, vb, dv, lift, lb, lt, roll, yaw, x0, jag0, jseed, is_canal, near, boq))

    # ---- pasada 2: geometría según el nivel ----
    v_eave = R.ov / R.cp + 0.02 + lod["eave_extra"] * ge
    v_eave_c = v_eave + lod["eave_cob"] * ge         # las cobijas, techo de los canales de aire bajo ellas, una hilada más
    rake_u = R.hw - 0.05
    extra_lift = {}                  # elevación de la cobija corrida para la superior de la misma línea si también se corrió
    def bad(j_, k_):
        return grid.get((s, j_, k_), 0) != 0

    mid = detail == "mid"
    for (s, j, k, u, vb, dv, lift, lb, lt, roll, yaw, x0, jag0, jseed, is_canal, near, boq) in pieces:
        Ms = R.matrix(s)
        if detail == "high" or near or x0 or lb:
            mode = _FULL
        else:
            # caras que deja ver cada situación (ver docstring); en 'low' solo las que se ven desde las vistas típicas
            under = vb + TILE_L - ge < (v_eave if is_canal else v_eave_c) or (kind == "gable" and abs(u) > rake_u)
            g = set(_MODES[lod["open"]])
            if is_canal:
                if under or (mid and bad(j, k - 1)):
                    g.add("hid")
                if k == 0:
                    g.add("sides")          # en la hilada del alero los cantos del canal se ven desde abajo
                if mid and bad(j, k + 1):
                    g.add("cap")
                if bad(j - 1, k) or bad(j + 1, k):
                    g.add("sides")          # sin la cobija de al lado se ve el canal entero
            else:
                if under or bad(j, k - 1) or (mid and (bad(j - 1, k) or bad(j + 1, k))):
                    g.add("hid")
                if bad(j, k + 1):
                    g.add("cap")
            mode = frozenset(g)
        if is_canal:
            nb, nt = TILE_N + lb_c + TILE_RN + TILE_T + lift, TILE_N + TILE_RW + TILE_T + lift
        else:
            base = extra_lift.get((s, j, k - 1), 0.0) if lb else 0.0
            if base:
                base += 0.004
            nb, nt = TILE_N + nb_c + lift + lb + base, TILE_N + nt_c + lift + lt + base
            if lb:
                extra_lift[(s, j, k)] = lb + base
        M = Ms @ _tile_m(u, vb + dv, nb, nt) @ _about((TILE_L / 2, 0, 0), _R("X", roll) @ _R("Z", yaw))
        _tile_piece(mb, M, lod["can"] if is_canal else lod["cob"], rng(jseed) if jag0 else None, not is_canal, not is_canal,
                    x0=x0, jag0=jag0, mode=mode, taper=0.975)
        if boq:
            # boquilla de mortero en la boca de la cobija del alero
            rr = TILE_RW - 0.004
            nq = lod["boq"] - 1
            pts = [(rr * math.sin(a), rr * math.cos(a)) for a in [-TILE_TH + 2 * TILE_TH * i / nq for i in range(nq + 1)]]
            low = rr * math.cos(TILE_TH) - 0.05
            pts = [(pts[0][0], low)] + pts + [(pts[-1][0], low)]
            m = M @ _T(0.012, 0, 0) @ _frame_m(Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, 0, 0)))
            _plug(mb, list(reversed(pts)), 0.03, m)

    # ---- caballetes ----
    ns = {s: R.frame(s)[3] for s in R.slopes}
    h_layer = TILE_N + h_env
    bd = 0.85 * h_env
    Z = Vector((0, 0, 1))
    cap_kw = dict(mode=lod["cap_mode"], bead=lod["bead"])

    def skip(p):
        return in_hole(p.x, p.y, 0.1)

    if kind == "gable":
        e = R.hw + R.ovr + 0.03
        _cap_run(mb, R, (-e, 0, R.z_ridge), (e, 0, R.z_ridge), Z, [ns["front"], ns["back"]], r, lod["cap"], h_layer,
                 plug0=True, plug1=True, skip=skip, bead_depth=bd, **cap_kw)
        # remate de hastial: caballetes recibidos con mortero sobre la última línea y el rastrel hasta la tabla de remate
        for s in ("front", "back"):
            Nn = ns[s]
            for sx in (-1, 1):
                ue = sx * (R.hw + R.ovr - 0.075)
                P0 = R.to_world(s, ue, TILE_V0 + 0.01)
                P1 = R.to_world(s, ue, R.vlen - 0.16)
                _cap_run(mb, R, P0, P1, Nn, [Nn, Nn], r, lod["cap"], h_layer, plug0=True, skip=skip, bead_depth=bd,
                         skirt=(-1 if ue > 0 else 1, BAT_T + 0.016), **cap_kw)
    else:
        xr = R.ridge_half
        if xr > 0.05:
            _cap_run(mb, R, (-xr - 0.05, 0, R.z_ridge), (xr + 0.05, 0, R.z_ridge), Z, [ns["front"], ns["back"]], r,
                     lod["cap"], h_layer, skip=skip, bead_depth=bd, **cap_kw)
        z_e = R.zt0 - R.ov * R.tp
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = Vector((sx * (R.hw + R.ov), sy * (R.hd + R.ov), z_e))
                top = Vector((sx * xr, 0.0, R.z_ridge))
                c = c + (top - c).normalized() * 0.02
                n1 = ns["front"] if sy < 0 else ns["back"]
                n2 = ns["right"] if sx > 0 else ns["left"]
                Hh = _cap_run(mb, R, c, top + (top - c).normalized() * 0.04, (n1 + n2).normalized(), [n1, n2], r,
                              lod["cap"], h_layer, plug0=True, skip=skip, bead_depth=bd, **cap_kw)
            # remate de mortero donde se juntan limatesas y cumbrera
            p = Vector((sx * (xr + 0.02), 0.0, R.z_ridge + (Hh or 0.1) + 0.02))
            rad = [0.02, 0.075, 0.11, 0.125, 0.115, 0.08, 0.025]
            pts = [p + Vector((sx * (i - 3) * 0.05, r.uniform(-0.008, 0.008), r.uniform(-0.006, 0.006) - 0.012 * abs(i - 3)))
                   for i in range(7)]
            mb.tube(pts, 0.1, seg=lod["tube"], mat="mortar", radii=[q * r.uniform(0.92, 1.08) for q in rad])

    # ---- fragmentos: sobre las crestas de las cobijas bajo el hueco y caídos dentro (z = 0) ----
    crown = TILE_N + max(nb_c + TILE_RW, nt_c + TILE_RN) + TILE_T
    for (s, u, vm, is_canal) in frags[:14]:
        Ms = R.matrix(s)
        L = r.uniform(0.09, 0.22)
        if hl is not None and r.uniform() < 0.5:
            # caído al piso bajo el hueco (apoya en las puntas del arco a 2 mm del piso)
            a = r.uniform(0, 2 * PI)
            px = hl[0] + r.uniform(-0.7, 0.7) * hl[2]
            py = hl[1] + r.uniform(-0.7, 0.7) * hl[2]
            px = min(max(px, -R.hw + 0.4), R.hw - 0.4)
            py = min(max(py, -R.hd + 0.4), R.hd - 0.4)
            rr = TILE_RN + r.uniform(0, 0.02)
            zc = 0.002 - rr * math.cos(TILE_TH)
            M = _T(px, py, zc) @ _R("Z", math.degrees(a)) @ _T(-L / 2, 0, 0)
            _tile_piece(mb, M, lod["cob"], rng(int(r.integers(0, 2 ** 31))), True, False, x0=0.0, x1=L, jag0=0.02, jag1=0.02,
                        rn=rr, rw=rr)
        else:
            vf = vm - r.uniform(0.5, 1.2)
            if vf < 0.3:
                continue
            # trozo boca abajo tendido sobre la cresta de la cobija más cercana: la punta más baja del arco (tras el giro)
            # queda 3 mm sobre la cresta
            du, yw, tl, _ = r.uniform(-0.1, 0.1), r.uniform(-60, 60), r.uniform(-15, 15), r.uniform()
            uc = (2 * round(((u + du) / (TILE_S / 2) - 1) / 2) + 1) * TILE_S / 2
            ra = TILE_RN + 0.01
            phi = tl * 0.25
            M = Ms @ _T(uc, vf, crown + 0.003 - ra * math.cos(TILE_TH + math.radians(abs(phi)))) @ \
                _R("Z", yw) @ _R("X", phi) @ _T(-L / 2, 0, 0)
            _tile_piece(mb, M, lod["cob"], rng(int(r.integers(0, 2 ** 31))), True, False, x0=0.0, x1=L, jag0=0.02, jag1=0.02,
                        rn=ra, rw=ra)
    return R.finalize(mb)


# =====================================================================================================================
# 3) LÁMINA ONDULADA
# =====================================================================================================================
CORR_P, CORR_A = 0.076, 0.018           # paso y altura de onda
CORR_WAVES = 13                         # 13 ondas = 0,988 de ancho total; ancho útil 12 ondas = 0,912 (~0,9)
CORR_SEG = 8                            # segmentos por onda
CORR_LAP_E = 0.15                       # solape de testa
# Niveles de detalle de corrugated_roof(detail=...): segmentos por onda, paso mínimo de filas a lo largo del faldón (el
# parámetro row manda si es mayor), abolladuras y tornillo. La disposición (láminas, solapes, desgarro, esquina levantada,
# qué tornillo falta o está flojo) es la misma en los tres niveles. Las láminas que tocan el desgarro o la esquina levantada
# conservan filas de 0,18 en esa franja en todos los niveles (el borde rasgado no se degrada).
CORR_LOD = {
    # Segunda pasada AAA: 8 tramos por onda en todos los niveles y chapa con sombreado continuo (la onda nunca se factea);
    # los niveles solo cambian filas a lo largo del faldón, abolladuras y el número de lados del tornillo.
    "high": dict(seg=8, row=0.0, dents=True, screw="full", sag=True),
    "mid": dict(seg=8, row=0.30, dents=True, screw="head", sag=True),
    "low": dict(seg=8, row=99.0, dents=False, screw="button", sag=False),
}


def _lamina(mb, P, mat, keep=None):
    """Malla de cuadriláteros de una cara (lámina) a partir de una rejilla de puntos P[j][i]. keep(i, j) filtra celdas.
    Solo crea los vértices usados (sin vértices sueltos)."""
    rows, cols = len(P), len(P[0])
    V = {}

    def gv(i, j):
        if (i, j) not in V:
            V[(i, j)] = mb.bm.verts.new(P[j][i])
        return V[(i, j)]
    for j in range(rows - 1):
        for i in range(cols - 1):
            if keep is not None and not keep(i, j):
                continue
            # celdas del borde rasgado cuyos vértices llegaron al mismo punto del borde: triángulo o nada (si la celda se
            # colapsara al soldar vértices dejaría aristas sueltas)
            ids = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            uniq = []
            for q in ids:
                if all((P[q[1]][q[0]] - P[u[1]][u[0]]).length > 0.0002 for u in uniq):
                    uniq.append(q)
            if len(uniq) < 3:
                continue
            mb.face([gv(*q) for q in uniq], mat)


def _screw(mb, p, N, r, tilt=0.0, mat="metal_rust", kind="full", surf=None, align=None):
    """Pija autotaladrante para lámina (#12–#14, cabeza hexagonal de 5/16" = 8 mm entre caras con brida) sobre arandela
    de acero abombada de 16 mm con sello de EPDM vulcanizado que asoma por debajo (ficha: TEK + arandela BAZ/EPDM).
    p en la superficie, N normal. kind = 'full' | 'head' | 'button': 16 / 12 / 10 lados en la arandela (siempre redonda y con
    sombreado continuo; la cabeza es un hexágono real con chaflán en los tres niveles).
    surf(q) -> q': si se da, ningún vértice del tornillo queda bajo la superficie que lo recibe (el tornillo entero se sube lo
    que pide su vértice más hundido: el EPDM no atraviesa la cresta ni el faldón de la cumbrera; el flojo e inclinado no entra
    en la chapa).
    align: dirección de la cresta. Un vértice del sello y de la arandela cae sobre la línea de cresta (y, con 12/16 lados,
    otro sobre la fila de la correa): ninguna cuerda del anillo cruza la arista facetada de la cresta."""
    N = _vec(N).normalized()
    if tilt:
        ax = N.orthogonal().normalized()
        N = (Matrix.Rotation(math.radians(tilt), 3, ax) @ N).normalized()
    p = _vec(p)
    seg = {"full": 16, "head": 12}.get(kind, 10)
    spin = r.uniform(0.0, 1.0)
    if align is not None:
        Xf, Yf, _ = _cframe(N)
        a_ = _vec(align)
        spin = math.atan2(a_.dot(Yf), a_.dot(Xf))
    M = _axis_m(p, N, spin)
    n0 = len(mb.bm.verts)
    # sello de EPDM (negro) aplastado bajo la arandela: labio abultado que asoma 0,6 mm; apoya 0,1 mm sobre la chapa y queda
    # 0,1 mm bajo la arandela (sin cruces: el verificador de coherencia lo lee como pieza apoyada)
    _lathe(mb, [(0.0, 0.0001), (0.0084, 0.0001), (0.0088, 0.0005), (0.0083, 0.0010), (0.0, 0.0010)], M, seg=seg, mat="cable")
    # arandela de acero abombada (16 mm) y cabeza hexagonal con brida
    _lathe(mb, [(0.0, 0.0011), (0.0080, 0.0011), (0.0080, 0.0016), (0.0062, 0.0027), (0.0, 0.0029)], M, seg=seg, mat=mat)
    _lathe(mb, [(0.0, 0.0024), (0.0060, 0.0024), (0.0058, 0.0037), (0.0, 0.0037)], M, seg=seg, mat=mat)
    _hex6(mb, M @ _T(0, 0, 0.0030) @ _R("Z", r.uniform(0.0, 60.0) if align is not None else 0.0), 0.008, 0.0049, mat=mat)
    if surf is not None:
        # se sube el tornillo entero (rígido) lo que pida su vértice más hundido: proyectar vértice por vértice deformaba el
        # sello y fundía vértices a menos de 0,1 mm (aristas no-manifold)
        mb.bm.verts.ensure_lookup_table()
        up, best = None, 0.0
        for i in range(n0, len(mb.bm.verts)):
            q = mb.bm.verts[i].co
            d = surf(q) - q
            if d.length > best:
                up, best = d, d.length
        if up is not None:
            for i in range(n0, len(mb.bm.verts)):
                mb.bm.verts[i].co += up


def _hex6(mb, M, af, h, mat="metal_rust"):
    """Cabeza hexagonal chica (8 mm) económica: prisma de 6 caras con la cara superior achaflanada (pirámide truncada)."""
    rc = af / math.sqrt(3.0)
    rings = []
    for z, k in ((0.0, 1.0), (0.78 * h, 1.0), (h, 0.84)):
        rings.append([mb.bm.verts.new(M @ Vector((rc * k * math.cos(math.pi / 3 * i + math.pi / 6),
                                                   rc * k * math.sin(math.pi / 3 * i + math.pi / 6), z))) for i in range(6)])
    for a, b in zip(rings, rings[1:]):
        for i in range(6):
            ii = (i + 1) % 6
            mb.face([a[i], a[ii], b[ii], b[i]], mat)
    mb.face(rings[0][::-1], mat)
    mb.face(rings[-1], mat)


def corrugated_roof(w, d, pitch_deg, overhang, seed=0, light=False, torn=None, rake=None, row=0.18, lifted=True, detail="high"):
    """Cubierta a dos aguas de lámina ondulada sobre roof_frame('gable', w, d, pitch_deg, overhang, cover='sheet').
    Láminas de 13 ondas (0,9 útil) con solape lateral de 1 onda y de testa de 0,15, onda sinusoidal de 8 segmentos, flecha entre
    correas, abolladuras, tornillos con arandela en crestas sobre cada correa, cumbrera de lámina doblada con dobladillo,
    tapajuntas de remate en L, una lámina con la esquina levantada/doblada y `torn` = sección arrancada con borde rizado
    (torn=True usa damage_spot('gable', ...); o (x, y, r) en planta). Láminas = superficies de una cara (LAMINA_MATS).
    detail = 'high' | 'mid' | 'low' (CORR_LOD): 8 / 6 / 4 segmentos por onda; filas en las correas y tramos de como mucho
    row / 0,30 m entre ellas (high / mid, con flecha y abolladuras); en 'low' la chapa no tiene flecha ni abolladuras y solo
    lleva las filas del alero, del solape y de los extremos; tornillo con arandela / solo cabeza hexagonal / botón de 4 lados. Medido con test_G3 (--budget) en
    9 x 6 a 35° con vuelo 0,6 y desgarro (cabaña CAB_1, 2 x 5,0 x 4,4 m de faldón = 88 m² de lámina):
      high ~146 k tris (~1660 tris/m²) · mid ~72 k (~820/m²) · low ~33 k (~375/m²)."""
    if detail not in CORR_LOD:
        raise ValueError("detail debe ser 'high', 'mid' o 'low'")
    lod = CORR_LOD[detail]
    cseg = lod["seg"]
    row = max(row, lod["row"])
    R = _Roof("gable", w, d, pitch_deg, overhang, rake)
    r = rng(seed + 31337)
    r_peel = rng(seed + 31338)
    mat = "roof_metal_light" if light else "roof_metal"
    mb = MB()
    ue = R.hw + R.ovr + 0.04
    v0, v1 = -0.07, R.vlen - 0.025
    purl = _purlin_vs(R.vlen)
    if torn is True:
        torn = damage_spot("gable", w, d, pitch_deg, overhang, seed, 0.6)
    tl = None
    if torn:
        tx, ty = _plan_local(R, torn[0], torn[1])
        tl = (tx, ty, float(torn[2]))
    tn = _N1(r, wl=0.9, n=4)
    curl_n = _N1(r, wl=1.4)
    sag_n = _N1(r, wl=3.0)
    eave_n = _N1(r, wl=2.2)

    def torn_rad(a):
        # más largo a lo largo de la onda (el desgarro sigue las crestas), borde irregular sin picos regulares
        el = 1.0 / math.sqrt((math.cos(a) / 0.85) ** 2 + (math.sin(a) / 1.25) ** 2)
        return tl[2] * el * (1.0 + 0.16 * tn(a * 2.3) + 0.035 * tn(a * 9.7 + 4.0))

    # filas de láminas (testa) y columnas
    total = v1 - v0
    nrow = max(1, int(math.ceil((total - CORR_LAP_E) / (3.66 - CORR_LAP_E))))
    Ls = (total + (nrow - 1) * CORR_LAP_E) / nrow
    rows_v = [(v0 + j * (Ls - CORR_LAP_E), v0 + j * (Ls - CORR_LAP_E) + Ls) for j in range(nrow)]
    cover = CORR_P * (CORR_WAVES - 1)
    ncol = int(math.ceil((2 * ue - CORR_P) / cover))
    cols_u = []
    for i in range(ncol):
        ua = -ue + i * cover
        cols_u.append((ua, min(ua + CORR_P * CORR_WAVES, ue)))

    def wave(u):
        return CORR_A * 0.5 * (1.0 - math.cos(2 * PI * (u + ue) / CORR_P))

    oil = _N1(r, wl=0.8)

    def sag(u, v):
        if not lod["sag"] or v <= purl[0] or v >= purl[-1]:
            return 0.0
        for a, b in zip(purl[:-1], purl[1:]):
            if a <= v <= b:
                f = math.sin(PI * (v - a) / (b - a))
                # flecha + ondulación de chapa vieja (cero sobre las correas: nunca atraviesa el apoyo)
                return -(0.004 + 0.003 * sag_n(u * 0.5)) * f + 0.004 * oil(u * 1.3 + v * 0.7) * f * f
        return 0.0

    def eave_curl(u, v):
        return -0.012 * (0.6 + 0.4 * eave_n(u)) * max(0.0, (v0 + 0.14 - v) / 0.14) ** 2

    PB = PUR_W / 2 + 0.007            # media banda de apoyo de cada correa (37,5 mm + 3 mm de vaivén de la correa + 4 mm)

    def hold(u, v):
        """Factor de todo lo que hunde la chapa (flecha, abolladura, rizo del alero): 0 sobre la banda de cada correa (la chapa
        asienta en ella a SHEET_N, 1,7–2,5 mm sobre su cara) y en los 6 cm de orilla que pisan la tabla de remate del hastial;
        sube con smoothstep a 1 en los 5–6 cm siguientes. Así la lámina nunca atraviesa correas ni tablas de remate."""
        d = min(abs(v - p) for p in purl) - PB
        fb = _ss(d / 0.05) if d > 0 else 0.0
        return fb * _ss((ue - 0.06 - abs(u)) / 0.06)

    def lin(xs, ys, x):
        """Interpolación lineal por tramos (xs crecientes), con extremos constantes."""
        if x <= xs[0]:
            return ys[0]
        for k_ in range(len(xs) - 1):
            if x <= xs[k_ + 1]:
                t_ = (x - xs[k_]) / max(xs[k_ + 1] - xs[k_], 1e-9)
                return ys[k_] + (ys[k_ + 1] - ys[k_]) * t_
        return ys[-1]

    torn_uv = {}
    if tl is not None:
        rmax = tl[2] * 1.45 + 0.2
        for s_ in ("front", "back"):
            u_c = tl[0] if s_ == "front" else -tl[0]
            v_c = ((tl[1] + R.hd + R.ov) if s_ == "front" else (R.hd + R.ov - tl[1])) / R.cp
            torn_uv[s_] = (u_c - rmax, u_c + rmax, v_c - rmax / R.cp, v_c + rmax / R.cp)

    lift_pick = None
    if lifted:
        cand = [(s, i) for s in ("front", "back") for i in range(1, ncol - 1)]
        lift_pick = cand[int(r.integers(0, len(cand)))]
        la, lb_, lphi = r.uniform(0.6, 0.95), r.uniform(0.9, 1.6), math.radians(r.uniform(40, 68))

    for s in R.slopes:
        Ms = R.matrix(s)
        Nw = R.frame(s)[3]
        sgn_plan = -1 if s == "front" else 1
        for j, (va, vb) in enumerate(rows_v):
            for i, (ua, ub) in enumerate(cols_u):
                # ---- rejilla en coordenadas de vertiente ----
                # u en múltiplos exactos de P/seg desde ua (crestas y valles caen en vértices en todos los niveles)
                du_s = CORR_P / cseg
                us = [ua + du_s * k for k in range(int((ub - ua) / du_s - 1e-6) + 1)]
                if ub - us[-1] > 0.25 * du_s:
                    us.append(ub)
                else:
                    us[-1] = ub
                # filas: las correas (la flecha es nula ahí) y tramos iguales entre ellas de como mucho `row`
                knots = [va] + ([p for p in purl if va + 0.02 < p < vb - 0.02] if lod["sag"] else []) + [vb]
                vset = set()
                for a_, b_ in zip(knots[:-1], knots[1:]):
                    nk = max(1 if (a_ != va and b_ != vb) else 1, int(math.ceil((b_ - a_) / row - 1e-6)))
                    if a_ != va and b_ != vb and lod["sag"]:
                        nk = max(nk, 2)                                       # al menos una fila a media luz
                    vset |= {a_ + (b_ - a_) * q / nk for q in range(nk + 1)}
                if lod["sag"]:                                                   # bordes de la banda de apoyo de cada correa
                    vset |= {p + s_ * PB for p in purl for s_ in (-1.0, 1.0) if va + 0.01 < p + s_ * PB < vb - 0.01}
                if row > 0.18:
                    vset |= {v for v in (va + 0.07, va + 0.14) if j == 0}        # rizo del alero
                if not lod["sag"]:
                    vset |= {v for v in (va + CORR_LAP_E + 0.02, va + CORR_LAP_E + 0.10) if j > 0}   # escalón del solape
                peel = lift_pick == (s, i) and j == 0
                tb = torn_uv.get(s)
                fine = (tb is not None and ua < tb[1] and ub > tb[0]) or peel
                if fine and row > 0.18:
                    lo_, hi_ = (tb[2], tb[3]) if (tb is not None and ua < tb[1] and ub > tb[0]) else (va, va + 1.9)
                    if peel:
                        lo_, hi_ = min(lo_, va), max(hi_, va + 1.9)
                    nf = int(math.ceil((vb - va) / 0.18))
                    vset |= {va + (vb - va) * k / nf for k in range(nf + 1) if lo_ <= va + (vb - va) * k / nf <= hi_}
                vs = sorted(vset)
                dents = []
                for _ in range(int(r.integers(0, 3))):
                    dents.append((r.uniform(ua + 0.2, max(ua + 0.21, ub - 0.2)), r.uniform(va + 0.3, max(va + 0.31, vb - 0.3)),
                                  r.uniform(0.08, 0.22), r.uniform(0.006, 0.02)))
                dents = [dd for dd in dents if all(abs(dd[1] - p) > dd[2] + 0.05 for p in purl)]
                if not lod["dents"]:
                    dents = []
                P, inside = [], []
                for v in vs:
                    rowp, rowi = [], []
                    for u in us:
                        hd_ = hold(u, v)
                        n = SHEET_N + wave(u) + (sag(u, v) + eave_curl(u, v)) * hd_
                        if i > 0:
                            n += 0.003 * _ss(1.0 - (u - ua - CORR_P - 0.01) / 0.06)
                        if j > 0:
                            n += 0.006 * _ss(1.0 - (v - va - CORR_LAP_E - 0.02) / 0.08)
                        for (du, dv, rr, dp) in dents:
                            q = ((u - du) ** 2 + (v - dv) ** 2) / (rr * rr)
                            if q < 4.0:
                                n -= dp * math.exp(-q * 1.6) * hd_
                        uu, vv = u, v
                        ins = False
                        if tl is not None:
                            px, py = R.to_plan(s, u, v)
                            dx, dy = px - tl[0], py - tl[1]
                            dd = math.hypot(dx, dy)
                            a = math.atan2(dy, dx)
                            rad = torn_rad(a)
                            if dd < rad:
                                ins = True
                            elif dd < rad + 0.16:
                                t = 1.0 - (dd - rad) / 0.16
                                n += (0.015 + 0.06 * max(0.0, curl_n(a * 3.0))) * t * t
                        if peel:
                            # esquina inferior izquierda levantada: doblez alrededor de la línea (ua + la, va) – (ua, va + lb_)
                            A = Vector((ua + la, va))
                            B = Vector((ua, va + lb_))
                            e = (B - A).normalized()
                            perp = Vector((-e.y, e.x))
                            if perp.dot(Vector((ua, va)) - A) < 0:
                                perp = -perp
                            q = Vector((u, v)) - A
                            dpl = q.dot(perp)
                            if dpl > 0:
                                bz = 0.14
                                rho = bz / lphi
                                if dpl <= bz:
                                    along, up = rho * math.sin(dpl / rho), rho * (1 - math.cos(dpl / rho))
                                else:
                                    along = rho * math.sin(lphi) + (dpl - bz) * math.cos(lphi)
                                    up = rho * (1 - math.cos(lphi)) + (dpl - bz) * math.sin(lphi)
                                base2 = A + e * q.dot(e) + perp * along
                                uu, vv = base2.x, base2.y
                                n += up
                        rowp.append(Ms @ Vector((uu, vv, n)))
                        rowi.append(ins)
                    P.append(rowp)
                    inside.append(rowi)
                # celdas dentro del hueco fuera; vértices interiores de celdas que quedan -> al borde (radial)
                if tl is not None:
                    for jj in range(len(vs)):
                        for ii in range(len(us)):
                            if not inside[jj][ii]:
                                continue
                            p = P[jj][ii]
                            dx, dy = p.x - tl[0], p.y - tl[1]
                            a = math.atan2(dy, dx)
                            rad = torn_rad(a) + 0.002
                            dd = max(math.hypot(dx, dy), 1e-6)
                            sx_, sy_ = dx / dd * (rad - dd), dy / dd * (rad - dd)
                            # se desplaza en planta sobre el faldón y recibe el rizo máximo del borde arrancado
                            curl = 0.015 + 0.06 * max(0.0, curl_n(a * 3.0))
                            P[jj][ii] = p + Vector((sx_, sy_, -sgn_plan * R.tp * sy_)) + Nw * curl

                def keep(ii, jj, inside=inside):
                    return not (inside[jj][ii] and inside[jj][ii + 1] and inside[jj + 1][ii] and inside[jj + 1][ii + 1]) and \
                        sum((inside[jj][ii], inside[jj][ii + 1], inside[jj + 1][ii], inside[jj + 1][ii + 1])) < 3
                if tl is None:
                    with mb.soft():           # chapa ondulada: sombreado continuo (la onda real no tiene aristas)
                        _lamina(mb, P, mat, None)
                else:
                    def torn_cell(ii, jj, inside=inside):
                        return inside[jj][ii] or inside[jj][ii + 1] or inside[jj + 1][ii] or inside[jj + 1][ii + 1]
                    with mb.soft():
                        _lamina(mb, P, mat, lambda ii, jj: keep(ii, jj) and not torn_cell(ii, jj))
                    # borde rasgado: las celdas plegadas conservan aristas duras (el doblez se lee como doblez)
                    _lamina(mb, P, mat, lambda ii, jj: keep(ii, jj) and torn_cell(ii, jj))

                # ---- tornillos en crestas sobre correas ----
                m0 = int(math.ceil((ua + ue - CORR_P / 2) / CORR_P))
                crests = []
                m = m0
                while True:
                    uc = -ue + CORR_P / 2 + m * CORR_P
                    if uc > ub - 0.01:
                        break
                    if uc > ua + 0.01:
                        crests.append((m, uc))
                    m += 1
                Mi = Ms.inverted()

                def surf_main(q, Mi=Mi, Ms=Ms, P=P, us=us, vs=vs):
                    """El tornillo no baja de la malla de la lámina (interpolación bilineal de sus nodos + 0,3 mm: la flecha de la
                    cresta facetada entre dos vértices del sello es de ~0,15 mm)."""
                    lq = Mi @ q
                    a_ = max(0, min(len(us) - 2, sum(1 for x_ in us if x_ <= lq.x) - 1))
                    b_ = max(0, min(len(vs) - 2, sum(1 for y_ in vs if y_ <= lq.y) - 1))
                    tu = min(max((lq.x - us[a_]) / (us[a_ + 1] - us[a_]), 0.0), 1.0)
                    tv = min(max((lq.y - vs[b_]) / (vs[b_ + 1] - vs[b_]), 0.0), 1.0)
                    nn = [(Mi @ P[b_ + jj_][a_ + ii_]).z for jj_ in (0, 1) for ii_ in (0, 1)]
                    ns = (nn[0] * (1 - tu) + nn[1] * tu) * (1 - tv) + (nn[2] * (1 - tu) + nn[3] * tu) * tv
                    if lq.z < ns + 0.0003:
                        lq.z = ns + 0.0003
                        return Ms @ lq
                    return q
                for p in purl:
                    if not (va + 0.03 < p < vb - 0.03):
                        continue
                    if j < nrow - 1 and p > vb - CORR_LAP_E - 0.02:
                        continue                      # lo tapa la lámina superior (se atornilla en ella)
                    for k, (m, uc) in enumerate(crests):
                        last = k == len(crests) - 1 and i < ncol - 1
                        if last or not (k == 0 or (m % 3 == 0)):
                            continue
                        rr_ = r
                        if peel:
                            # la lámina de la esquina levantada sigue atornillada fuera de la zona doblada (los tornillos de la
                            # esquina se arrancaron); azar aparte para no alterar el resto de la cubierta
                            A_ = Vector((ua + la, va))
                            e_ = (Vector((ua, va + lb_)) - A_).normalized()
                            pp_ = Vector((-e_.y, e_.x))
                            if pp_.dot(Vector((ua, va)) - A_) < 0:
                                pp_ = -pp_
                            if (Vector((uc, p)) - A_).dot(pp_) > -0.06:
                                continue
                            rr_ = r_peel
                        if rr_.uniform() < 0.07 or abs(uc) > ue - 0.13:
                            continue                  # (bajo el tapajuntas del hastial lo fija el tornillo del tapajuntas)
                        n = SHEET_N + wave(uc) + sag(uc, p) * hold(uc, p)
                        if i > 0:
                            n += 0.003 * _ss(1.0 - (uc - ua - CORR_P - 0.01) / 0.06)
                        if j > 0:
                            n += 0.006 * _ss(1.0 - (p - va - CORR_LAP_E - 0.02) / 0.08)
                        if tl is not None:
                            px, py = R.to_plan(s, uc, p)
                            if math.hypot(px - tl[0], py - tl[1]) < tl[2] * 1.35 + 0.2:
                                continue
                        loose = rr_.uniform() < 0.05
                        q = Ms @ Vector((uc, p, n + (0.004 if loose else 0.0)))
                        _screw(mb, q, (Ms.to_3x3() @ Vector((0, 0, 1))), rr_, tilt=rr_.uniform(8, 25) if loose else rr_.uniform(0, 3),
                               kind=lod["screw"], surf=surf_main, align=Ms.to_3x3() @ Vector((0, 1, 0)))

    # ---- cumbrera de lámina doblada ----
    n0 = SHEET_N + CORR_A + 0.015
    ridge_piece, ridge_lap = 1.8, 0.12
    xs0, xs1 = -ue - 0.03, ue + 0.03
    npc = max(1, int(math.ceil((xs1 - xs0 - ridge_lap) / (ridge_piece - ridge_lap))))
    Lp = (xs1 - xs0 + (npc - 1) * ridge_lap) / npc
    wing = [(0.205, -0.016), (0.20, 0.0), (0.12, 0.0015), (0.05, 0.004), (0.0, 0.0055)]
    for pc in range(npc):
        xa = xs0 + pc * (Lp - ridge_lap)
        xb = xa + Lp
        lift = 0.004 * (pc % 2)                  # piezas alternas 4 mm más altas (el bamboleo es de ±0,8 mm: nunca se tocan)
        nx = max(2, int(math.ceil((xb - xa) / 0.15)))
        P = []
        xw, ww = [], []
        for kx in range(nx + 1):
            x = xa + (xb - xa) * kx / nx
            wob = 0.55 * r.uniform(-0.0015, 0.0015)
            xw.append(x)
            ww.append(wob)
            prof = []
            for sgn in (-1, 1):
                sname = "front" if sgn < 0 else "back"
                pts = [R.to_world(sname, -x if sname == "back" else x, R.vlen - dv, n0 + dn + lift + wob) for dv, dn in wing]
                if sgn > 0:
                    pts = list(reversed(pts))
                    # lomo redondeado entre las dos alas
                    ya, yb, za = prof[-1].y, pts[0].y, max(prof[-1].z, pts[0].z)
                    for t in (0.25, 0.5, 0.75):
                        prof.append(Vector((x, ya + (yb - ya) * t, za + 0.012 * math.sin(PI * t))))
                prof.extend(pts)
            P.append(prof)
        # P[kx][k] -> rejilla (filas = estaciones x)
        _lamina(mb, P, mat)
        wdv = [w_[0] for w_ in reversed(wing)]
        wdn = [w_[1] for w_ in reversed(wing)]

        def cap_n(x, dv, xw=xw, ww=ww, lift=lift):
            return n0 + lin(wdv, wdn, dv) + lift + lin(xw, ww, x)
        for kx in range(1, int((xb - xa) / 0.3)):
            x = xa + kx * 0.3
            if r.uniform() < 0.1:
                continue
            for sname in ("front", "back"):
                uu = -x if sname == "back" else x
                q = R.to_world(sname, uu, R.vlen - 0.11, cap_n(x, 0.11))
                O_, U_, V_, N_ = R.frame(sname)

                def surf_cap(p_, O_=O_, U_=U_, V_=V_, N_=N_, sname=sname):
                    d_ = p_ - O_
                    lu, lv, ln = d_.dot(U_), d_.dot(V_), d_.dot(N_)
                    nc = cap_n(-lu if sname == "back" else lu, R.vlen - lv) + 0.0002
                    return p_ + N_ * (nc - ln) if ln < nc else p_
                _screw(mb, q, N_, r, tilt=r.uniform(0, 4), kind=lod["screw"], surf=surf_cap)

    # ---- tapajuntas de remate (L) en los hastiales ----
    nf = SHEET_N + CORR_A + 0.012
    for sname in ("front", "back"):
        for sx in (-1, 1):
            uside = sx if sname == "front" else -sx
            prof = [(ue - 0.12, nf - 0.004), (ue - 0.115, nf), (ue + 0.006, nf), (ue + 0.012, nf - 0.01), (ue + 0.012, nf - 0.14)]
            nvs = max(2, int(math.ceil((R.vlen - v0) / 0.4)))
            P = []
            vw, ww = [], []
            for kv in range(nvs + 1):
                v = v0 + (R.vlen - 0.21 - v0) * kv / nvs
                wob = r.uniform(-0.002, 0.002)
                vw.append(v)
                ww.append(wob)
                P.append([R.to_world(sname, uside * uu, v, nn + wob) for uu, nn in prof])
            _lamina(mb, P, mat)
            O_, U_, V_, N_ = R.frame(sname)

            def surf_fl(p_, O_=O_, V_=V_, N_=N_, vw=vw, ww=ww):
                d_ = p_ - O_
                ln = d_.dot(N_)
                nc = nf + lin(vw, ww, d_.dot(V_)) + 0.0002
                return p_ + N_ * (nc - ln) if ln < nc else p_
            for kv in range(1, nvs):
                v = v0 + (R.vlen - 0.21 - v0) * kv / nvs
                _screw(mb, R.to_world(sname, uside * (ue - 0.06), v, nf + ww[kv]), N_, r, tilt=r.uniform(0, 4),
                       kind=lod["screw"], surf=surf_fl)
    return R.finalize(mb)


# =====================================================================================================================
# 4) TABLONES GRISES TRASLAPADOS EN HILADAS ESCALONADAS
# =====================================================================================================================
def _board_courses(vlen, v_start=-0.08):
    vs, v = [], v_start
    while v + BOARD_W <= vlen - 0.004:
        vs.append(v)
        v += BOARD_EXP
    top = vlen - 0.004 - BOARD_W
    if top - vs[-1] > 0.03:
        vs.append(top)
    return vs


def _board(mb, R, s, u0, u1, vb, nb, nt, r, mat="wood_grey", lift_end=0.0, dv=0.0, yaw=0.0, width=BOARD_W, voff=0.0,
           jag0=0.0, jag1=0.0):
    """Tablón inclinado en la vertiente s: borde bajo en (vb, nb), borde alto en (vb + BOARD_W, nt), de u0 a u1.
    Sección con vetas abiertas en la cara vista, canto bajo alabeado (se levanta, nunca baja: no toca la hilada inferior),
    punta levantada (lift_end) y testas astilladas (jag0/jag1)."""
    O, U, V, N = R.frame(s)
    D = (V * BOARD_W + N * (nt - nb)).normalized()
    Nb = U.cross(D).normalized()
    T, c = BOARD_T, 0.0035
    exp = min(BOARD_EXP, width)
    grooves = []
    for _ in range(int(r.integers(0, 3)) if width > 0.12 else 0):
        g = r.uniform(0.02, exp - 0.02)
        if all(abs(g - q[0]) > 0.025 for q in grooves):
            grooves.append((g, r.uniform(0.003, 0.006), r.uniform(0.0015, 0.0035)))
    top = sorted({round(x, 6) for x in [c, width - c, exp * 0.25, exp * 0.5, exp * 0.75, min(exp + 0.01, width - 0.01)] +
                  [g[0] + k for g in grooves for k in (-g[1], 0.0, g[1])]})
    # tabla vieja a la intemperie: abarquillada (el centro de la cara vista baja 0,6–1,6 mm respecto a los cantos)
    hsh = math.sin(u0 * 12.9898 + vb * 78.233 + nb * 37.719) * 43758.5453
    cupv = 0.0006 + 0.001 * (hsh % 1.0)

    def depth(w):
        for g in grooves:
            if abs(w - round(g[0], 6)) < 1e-6:
                return g[2]
        return 0.0
    # perfil (w a lo ancho desde el canto bajo, h en el espesor): cara inferior, canto alto, cara vista (con vetas), canto bajo
    prof = [(c, 0.0), (width - c, 0.0), (width, c), (width, T - c)] + \
        [(w, T - depth(w) - cupv * (1.0 - (2.0 * w / width - 1.0) ** 2)) for w in reversed(top)] + [(0.0, T - c), (0.0, c)]
    nst = max(2, int(math.ceil((u1 - u0) / 0.45)) + 1)
    tw = r.uniform(0.0, 0.006)                    # alabeo del canto bajo
    tw_ph = r.uniform(0, PI)
    rings = []
    for i in range(nst):
        t = i / (nst - 1)
        u = u0 + (u1 - u0) * t
        lift = r.uniform(0.0, 0.0015) + lift_end * max(0.0, (t - 0.5) / 0.5) ** 2
        twist = tw * abs(math.sin(PI * t + tw_ph))
        vv = vb + dv + voff + yaw * (t - 0.5) * (u1 - u0)
        nn = nb + (nt - nb) * voff / BOARD_W
        B = O + U * u + V * vv + N * (nn + lift)
        rg = [B + D * w + Nb * (h + twist * max(0.0, 1.0 - w / (0.6 * BOARD_W))) for w, h in prof]
        j = jag0 if i == 0 else (jag1 if i == nst - 1 else 0.0)
        if j:
            sg = 1.0 if i == 0 else -1.0
            rg = [p + U * (sg * r.uniform(0.0, j)) for p in rg]
        rings.append(rg)
    _loft(mb, rings, mat)
    return D, Nb


def board_roof_stepped(w, d, pitch_deg, overhang, seed=0, rake=None, missing=0.03, nails=True, holes=None):
    """Cubierta a dos aguas de tablones grises (0,22 x 0,022, exposición 0,16) traslapados en hiladas escalonadas, clavados
    directo a los cabios de roof_frame('gable', w, d, pitch_deg, overhang, cover='boards', tails=False).
    Alero escalonado: hilada de arranque doble que vuela por escalones y fascia doble escalonada; remates de hastial con las
    testas de las hiladas alternando vuelo corto/largo y canecillos bajo las largas. Cumbrera de dos tablas a caballete.
    Envejecido: tablones sueltos/corridos con una punta levantada, rajados, faltantes; juntas a tope desfasadas; clavos.
    Asiento real (no por cota nominal): los clavos se colocan con rayos sobre la cara vista del tablón ya construido (el tablón
    abarquillado, alabeado o levantado los dejaba enterrados o al aire), el tablón suelto se apoya por su canto bajo en la
    hilada de abajo y la cumbrera asienta en el punto más alto de las hiladas que cubre, con dos clavos por cabio.
    holes = [(cx, cy, hx, hy)] rectángulos en planta (chimeneas): las hiladas se cortan a escuadra en su borde y no se clavan a
    menos de 10 cm de él (ahí va el tapajuntas)."""
    from mathutils.bvhtree import BVHTree
    R = _Roof("gable", w, d, pitch_deg, overhang, rake)
    r = rng(seed + 5150)
    rn2 = rng(seed + 5151)                      # clavos nuevos (tira rajada, cumbrera): no alteran la secuencia de r
    rn3 = rng(seed + 5152)                      # tablones rebajados junto a los huecos (no alteran r)

    class _Flat:
        """rng de los tablones rebajados: ni alabeo ni levantamiento (asientan parejos bajo el tapajuntas)."""
        def __init__(self, g):
            self.g = g

        def uniform(self, a=0.0, b=1.0):
            return 0.0 if (a == 0.0 and b in (0.0015, 0.006)) else self.g.uniform(a, b)

        def integers(self, *a):
            return self.g.integers(*a)
    rn3f = _Flat(rn3)
    mb = MB()
    mb.courses = []                             # [(vertiente, k, vb, primera cara)]: los tapajuntas asientan hilada por hilada
    holes = list(holes or [])

    def in_hole(s_, u_, v_, m_):
        px_, py_ = R.to_plan(s_, u_, v_)
        return any(abs(px_ - hx_) < hw_ + m_ and abs(py_ - hy_) < hh_ + m_ for hx_, hy_, hw_, hh_ in holes)

    def hole_spans(s_, vb_):
        """Intervalos en u que la hilada que arranca en vb_ deja libres alrededor de los huecos."""
        out = []
        for hx_, hy_, hw_, hh_ in holes:
            ys = [R.to_plan(s_, 0.0, vb_ + dv_)[1] for dv_ in (-0.015, BOARD_W + 0.015)]
            if min(ys) < hy_ + hh_ and max(ys) > hy_ - hh_:
                c_ = hx_ if s_ == "front" else -hx_
                out.append((c_ - hw_, c_ + hw_))
        return out
    def near_hole(s_, vb_, a_, b_):
        """El tramo [a_, b_] de la hilada vb_ queda a menos de 30 cm (v) / 40 cm (u) de un hueco."""
        for hx_, hy_, hw_, hh_ in holes:
            ys = [R.to_plan(s_, 0.0, vb_ + dv_)[1] for dv_ in (-0.30, BOARD_W + 0.30)]
            c_ = hx_ if s_ == "front" else -hx_
            if min(ys) < hy_ + hh_ and max(ys) > hy_ - hh_ and a_ < c_ + hw_ + 0.4 and b_ > c_ - hw_ - 0.4:
                return True
        return False

    def hole_fill(s_, vb_, nb_, nt_):
        """Tablón rebajado a lo largo (al hilo) en el borde del hueco: la hilada cortada sigue entre los cortes, abajo
        hasta el borde inferior del hueco y arriba desde el superior (el tablero llega a 6,5 cm del ladrillo, holgura a
        combustibles de 2 in, IRC R1003.18), en vez de dejar el cabio al aire."""
        fb = MB()
        O_, U_, V_, N_ = R.frame(s_)
        for hx_, hy_, hw_, hh_ in holes:
            c_ = hx_ if s_ == "front" else -hx_
            hv = sorted((y_ - O_.y) / V_.y for y_ in (hy_ - hh_, hy_ + hh_))
            if not (vb_ - 0.015 < hv[1] and vb_ + BOARD_W + 0.015 > hv[0]):
                continue
            lo_w = min(hv[0], vb_ + BOARD_W) - vb_
            if lo_w > 0.03:
                _board(fb, R, s_, c_ - hw_ + 0.002, c_ + hw_ - 0.002, vb_, nb_, nt_, rn3f, width=lo_w)
            hi_w = vb_ + BOARD_W - max(vb_, hv[1])
            if hi_w > 0.03:
                _board(fb, R, s_, c_ - hw_ + 0.002, c_ + hw_ - 0.002, vb_, nb_, nt_, rn3f, width=hi_w,
                       voff=BOARD_W - hi_w)
        _merge(mb, fb)
    ue = R.hw + R.ovr + 0.006
    courses = _board_courses(R.vlen)
    nraf = max(2, int(round((R.w - RAFTER_W) / 0.6)) + 1)
    raf_u = [(-R.hw + RAFTER_W / 2) + (R.w - RAFTER_W) * i / (nraf - 1) for i in range(nraf)]
    if R.ovr > 0.12:
        raf_u += [-(R.hw + R.ovr - RAFTER_W / 2), R.hw + R.ovr - RAFTER_W / 2]
    for s in R.slopes:
        O, U, V, N = R.frame(s)
        # hilada de arranque (bajo la primera): vuela 3 cm menos -> escalón en el alero
        for (a, b) in ((-ue - 0.03, -ue / 3), (-ue / 3, ue / 2), (ue / 2, ue + 0.03)):
            sb = MB()
            _board(sb, R, s, a + 0.002, b - 0.002, courses[0] + 0.05, BOARD_N + 0.0, BOARD_N, r, width=BOARD_W - 0.05,
                   voff=0.0)
            # clavada a cada cabio (queda tapada por la 1.ª hilada, que va 3 mm encima: las cabezas no la tocan)
            if nails:
                tr_ = BVHTree.FromBMesh(sb.bm)
                for ru in raf_u:
                    uu = (ru if s == "front" else -ru) + rn2.uniform(-0.01, 0.01)
                    if not (a + 0.05 < uu < b - 0.05) or in_hole(s, uu, courses[0] + 0.13, 0.10):
                        continue
                    hit = tr_.ray_cast(O + U * uu + V * (courses[0] + 0.13) + N * 0.12, -N, 0.2)
                    if hit[0] is not None:
                        _nail8(sb, hit[0], N, r=0.0048, h=0.0018, seg=10)
            _merge(mb, sb)
        prev = None
        params = []
        for k, vb in enumerate(courses):
            mb.courses.append((s, k, vb, len(mb.bm.faces)))         # caras de la hilada k desde aquí (tapajuntas)
            if k == 0:
                nb = nt = BOARD_N + BOARD_T + 0.003          # la 1.ª hilada apoya plana sobre la de arranque
            else:
                pv, pnb, pnt = prev
                f = min(max((vb - pv) / BOARD_W, 0.0), 1.0)
                # 3 mm sobre la tabla de abajo en el canto bajo Y en el canto alto de la de abajo (cuña: en las primeras hiladas
                # las tablas aún no son paralelas); el levantamiento aleatorio llega a 1,5 mm
                nb, nt = max(pnb + (pnt - pnb) * f + BOARD_T + 0.003, BOARD_LB), BOARD_N
            prev = (vb, nb, nt)
            params.append(prev)
            ext0 = (0.10 if k % 2 == 0 else 0.035) + r.uniform(-0.015, 0.012)
            ext1 = (0.10 if k % 2 == 0 else 0.035) + r.uniform(-0.015, 0.012)
            ua, ub = -ue - ext0, ue + ext1
            rj0 = 0.03 if r.uniform() < 0.3 else 0.0         # testas del remate podridas / astilladas
            rj1 = 0.03 if r.uniform() < 0.3 else 0.0
            # juntas a tope desfasadas
            cuts = [ua]
            first = r.uniform(0.6, 2.4)
            while cuts[-1] + (first if len(cuts) == 1 else 3.6) < ub - 0.5:
                cuts.append(cuts[-1] + (first if len(cuts) == 1 else r.uniform(1.6, 3.6)))
            cuts.append(ub)
            hs = hole_spans(s, vb)
            end_tree = {}                            # BVH de los tramos de las puntas (testas del remate) para los tacos
            for a, b in zip(cuts[:-1], cuts[1:]):
                a2, b2 = a + (0.002 if a > ua else 0.0), b - (0.002 if b < ub else 0.0)
                roll = r.uniform()
                if holes and near_hole(s, vb, a, b):
                    roll = 1.0                       # junto al tapajuntas el techador no deja tablones sueltos ni faltantes
                # hueco de chimenea: el tablón se corta a escuadra en el borde del hueco (testa sana, sin astillas)
                parts = [(a2, b2, rj0 if a == ua else 0.0, rj1 if b == ub else 0.0)]
                for (h0, h1) in hs:
                    nxt = []
                    for (pa, pb, j0, j1) in parts:
                        if h1 <= pa or h0 >= pb:
                            nxt.append((pa, pb, j0, j1))
                            continue
                        if h0 - pa > 0.12:
                            nxt.append((pa, h0, j0, 0.0))
                        if pb - h1 > 0.12:
                            nxt.append((h1, pb, 0.0, j1))
                    parts = nxt
                if 0 < k < len(courses) - 1 and roll < missing:
                    continue
                if 0 < k < len(courses) - 2 and roll < missing + 0.035:
                    # suelto y corrido: baja 6,5–9 cm, punta levantada, girado; se arma aparte y se le baja el canto bajo
                    # (giro sobre el canto alto, que sigue en los cabios) hasta apoyar 0,4 mm en la hilada de abajo
                    dv = -r.uniform(0.065, 0.09)
                    pv, pnb, pnt = params[k - 1]
                    f = min(max((vb + dv - pv) / BOARD_W, 0.0), 1.0)
                    nbs = max(pnb + (pnt - pnb) * f + BOARD_T + 0.004, BOARD_N + (BOARD_T + 0.004) / max(f, 0.3))
                    le_, yw_ = r.uniform(0.015, 0.04), r.uniform(-0.006, 0.006)
                    tree = BVHTree.FromBMesh(mb.bm)
                    for (pa, pb, j0, j1) in parts:
                        tb = MB()
                        _board(tb, R, s, pa, pb, vb, nbs, nt, r, lift_end=le_, dv=dv, yaw=yw_)
                        gap = None
                        for q in tb.bm.verts:                # rayo desde 1 cm sobre cada vértice (aunque ya penetre)
                            hit = tree.ray_cast(q.co + N * 0.01, -N, 0.06)
                            if hit[0] is not None and (gap is None or hit[3] - 0.01 < gap):
                                gap = hit[3] - 0.01
                        if gap is not None:
                            vs_ = [(q.co - O).dot(V) for q in tb.bm.verts]
                            v0_, v1_ = min(vs_), max(vs_)
                            for q, vq in zip(tb.bm.verts, vs_):
                                q.co -= N * ((gap + 0.0004) * (1.0 - (vq - v0_) / max(v1_ - v0_, 1e-6)))
                        _merge(mb, tb)
                    continue
                Dd = (V * BOARD_W + N * (nt - nb)).normalized()
                Nb = U.cross(Dd).normalized()
                sb = MB()                                    # el tramo aparte: los rayos de sus clavos solo lo ven a él
                if roll < missing + 0.07:
                    # rajado a lo largo de la veta: dos tiras separadas (las dos clavadas en su parte vista)
                    sp_ = r.uniform(0.07, 0.15)
                    sh_ = None
                    for (pa, pb, j0, j1) in parts:
                        _board(sb, R, s, pa, pb, vb, nb, nt, r, width=sp_ - 0.003, voff=0.0)
                        if sh_ is None:
                            sh_ = r.uniform(0, 0.01)
                        _board(sb, R, s, pa + sh_, pb, vb, nb, nt, r, width=BOARD_W - sp_ - 0.004, voff=sp_ + 0.004)
                    strips = [(0.045, None), (min(sp_ + 0.004 + 0.03, (sp_ + 0.004 + BOARD_EXP) / 2), rn2)]
                    if BOARD_EXP - (sp_ + 0.004) < 0.014:
                        strips = strips[:1]
                else:
                    dvb, ywb = r.uniform(-0.012, 0.008), r.uniform(-0.002, 0.002)
                    if holes and near_hole(s, vb, a, b):
                        dvb = ywb = 0.0                  # junto al tapajuntas: hilada a su línea (holgura de 3 mm pareja)
                    for (pa, pb, j0, j1) in parts:
                        _board(sb, R, s, pa, pb, vb, nb, nt, r, dv=dvb, yaw=ywb, jag0=j0, jag1=j1)
                    strips = [(0.045 + dvb, None)]
                # clavos en la parte vista sobre cada cabio: posición en planta como antes, cota por rayo sobre la cara vista
                tree = BVHTree.FromBMesh(sb.bm) if (nails or a == ua or b == ub) else None
                if nails:
                    def put(ux, vn):
                        if not any(pa + 0.05 < ux < pb - 0.05 for (pa, pb, _, _) in parts) or in_hole(s, ux, vb + vn, 0.10):
                            return 0
                        hit = tree.ray_cast(O + U * ux + V * (vb + vn) + N * (nb + 0.12), -N, 0.2)
                        if hit[0] is None:
                            return 0
                        _nail8(sb, hit[0], Nb, r=0.0048, h=0.0022, seg=10)
                        return 1
                    cnt = 0
                    for ru in raf_u:
                        uu = ru if s == "front" else -ru
                        if not (a2 + 0.05 < uu < b2 - 0.05) or r.uniform() < 0.15:
                            continue
                        du_ = r.uniform(-0.01, 0.01)
                        for (vn, gen) in strips:
                            cnt += put(uu + (du_ if gen is None else gen.uniform(-0.01, 0.01)), vn)
                    if cnt == 0:
                        # ningún tablón queda sin clavar (si el azar saltó todos sus cabios, uno en el cabio más central)
                        cand = sorted((abs(u_ - (a2 + b2) / 2), u_) for u_ in ((ru if s == "front" else -ru) for ru in raf_u)
                                      if a2 + 0.05 < u_ < b2 - 0.05)
                        for _, uu in cand:
                            if sum(put(uu + rn2.uniform(-0.01, 0.01), vn) for (vn, _) in strips):
                                break
                if a == ua:
                    end_tree[-1] = tree
                if b == ub:
                    end_tree[1] = tree
                _merge(mb, sb)
            if hs:
                hole_fill(s, vb, nb, nt)
            # canecillo bajo las testas largas del remate
            if k % 2 == 0 and 0 < k < len(courses) - 1:
                for sx in (-1, 1):
                    uu = sx * (R.hw + R.ovr + 0.03)
                    u_lo, u_hi = (uu, uu + sx * 0.06) if sx > 0 else (uu + sx * 0.06, uu)
                    # el taco sigue la cara inferior real de la testa (rayos desde abajo) y entra 0,4 mm en ella; si la testa
                    # de esa punta faltó o se corrió, no hay taco
                    et = end_tree.get(1 if uu > 0 else -1)
                    if et is None:
                        continue
                    uc = (u_lo + u_hi) / 2
                    hs_ = [et.ray_cast(O + U * uc + V * (vb + vq) + N * (nb - 0.08), N, 0.15) for vq in (0.035, 0.105)]
                    if any(h_[0] is None for h_ in hs_):
                        continue
                    p1, p2 = [Vector(((h_[0] - O).dot(U), (h_[0] - O).dot(V), (h_[0] - O).dot(N))) for h_ in hs_]
                    dd = (p2 - p1)
                    L_ = dd.length
                    dd.normalize()
                    nn_ = Vector((0.0, -dd.z, dd.y))
                    o_ = p1 + nn_ * 0.0004
                    F = Matrix.Identity(4)
                    for i_ in range(3):
                        F[i_][0], F[i_][1], F[i_][2], F[i_][3] = (1.0, 0.0, 0.0)[i_], dd[i_], nn_[i_], o_[i_]
                    mb.box((u_lo - o_.x, -0.005, -0.10), (u_hi - o_.x, L_ + 0.005, 0.0), "wood_grey", bevel=0.005, seg=2,
                           m=R.matrix(s) @ F)
                    # clavo por encima de la testa, al taco
                    if rn2.uniform() < 0.7:
                        hit = et.ray_cast(O + U * uc + V * (vb + 0.07) + N * (nb + 0.12), -N, 0.2)
                        if hit[0] is not None:
                            Dd = (V * BOARD_W + N * (nt - nb)).normalized()
                            _nail8(mb, hit[0], U.cross(Dd).normalized(), r=0.0048, h=0.0022, seg=10)
        mb.courses.append((s, None, None, len(mb.bm.faces)))       # fin de las hiladas de esta vertiente
        # fascia escalonada (segunda tabla por delante de la fascia de roof_frame)
        ze = R.zt0 - R.ov * R.tp
        sg = -1 if s == "front" else 1
        y0 = sg * (R.hd + R.ov + 0.038)
        xe = R.hw + R.ovr + 0.05
        _beam(mb, [(-xe, y0, 0), (0, y0 + r.uniform(-0.002, 0.002), 0), (xe, y0, 0)], Vector((0, 0, 1)), 0.022,
              ze - 0.105, ze - 0.008, "wood_grey", c=0.004)
    # ---- cumbrera: dos tablas a caballete ----
    vlen = R.vlen

    def surf(v):  # cara superior más alta de las hiladas que cubren v
        h = 0.0
        for (pv, pnb, pnt) in params:
            f = (v - pv) / BOARD_W
            if 0.0 <= f <= 1.0:
                h = max(h, pnb + (pnt - pnb) * f + BOARD_T)
        return h

    nb0 = max(surf(vlen - 0.17 + 0.01 * i) for i in range(18)) + 0.003
    # asiento real de cada tabla de cumbrera: la cara superior más alta de las hiladas bajo su huella (rayos), menos 0,4 mm
    tree = BVHTree.FromBMesh(mb.bm)
    va = vlen - 0.17

    def seat(s_):
        O_, U_, V_, N_ = R.frame(s_)
        hmax = None
        for i in range(41):
            uq = -ue + 2 * ue * i / 40
            for vq in (va + 0.012, va + 0.05, va + 0.09, va + 0.13, vlen - 0.006):
                hit = tree.ray_cast(O_ + U_ * uq + V_ * vq + N_ * (nb0 + 0.1), -N_, 0.2)
                if hit[0] is not None:
                    hq = (hit[0] - O_).dot(N_)
                    hmax = hq if hmax is None else max(hmax, hq)
        return (hmax - 0.0006) if hmax is not None else nb0
    nbs_ = {"front": seat("front"), "back": seat("back")}
    for s, vend in (("front", vlen + 0.032), ("back", None)):
        O, U, V, N = R.frame(s)
        nbc = nbs_[s]
        if vend is None:
            Of, Uf, Vf, Nf = R.frame("front")
            A = Of + Vf * vlen + Nf * (nbs_["front"] - 0.0015)
            vend = vlen
            while (O + V * vend + N * (nbc + 0.026) - A).dot(Nf) > -0.001 and vend > vlen - 0.08:
                vend -= 0.001
        nx = max(2, int(math.ceil(2 * ue / 0.6)) + 1)
        pts = [O + U * (-ue - 0.03 + (2 * ue + 0.06) * i / (nx - 1)) + V * ((va + vend) / 2) + N * (nbc + r.uniform(0, 0.002) * 0.15)
               for i in range(nx)]
        _beam(mb, pts, N, vend - va, 0.0, 0.025, "wood_grey", c=0.004)
        # dos clavos por cabio (a 3 y 9 cm del canto bajo de la tabla), cabeza sobre la cara superior
        if nails:
            for ru in raf_u:
                uu = ru if s == "front" else -ru
                if abs(uu) > ue - 0.02 or rn2.uniform() < 0.1:
                    continue
                for dv_ in (0.03, 0.09):
                    vq = va + dv_
                    if in_hole(s, uu, vq, 0.10):
                        continue
                    _nail8(mb, O + U * (uu + rn2.uniform(-0.012, 0.012)) + V * vq + N * (nbc + 0.025), N, r=0.0048, h=0.0022, seg=10)
    return R.finalize(mb)
