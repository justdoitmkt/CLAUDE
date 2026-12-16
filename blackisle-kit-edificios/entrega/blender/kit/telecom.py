"""kit/telecom.py — equipo del sitio celular COM_1_antena (2026, actual, no futurista): recinto de malla ciclónica con
alambre de púas, puente de cables (ice bridge), gabinetes exteriores, generador diésel con tanque de doble pared,
H-frame de acometida, poste de luz con cámara, equipamiento interior de la caseta prefabricada y letreros.

Convenciones (todas las funciones devuelven un MB):
- metros, Z arriba, origen en el contacto con el piso (z = 0) y centrado salvo que la función diga otra cosa;
- el frente mira a -Y; las piezas de muro tienen la espalda en el plano del muro y = 0 y crecen hacia -Y;
- las corridas lineales (cerca, puente de cables) van a lo largo de +X desde x = 0.
Materiales: galvanized, steel, aluminium, metal_rust, concrete, rubber, cable, plastic, plastic_blue, enamel, sign_*, paint_yellow,
glass, vinyl, paper, copper, gravel, radome.

INSTANCIAS (malla ciclónica, púas, amarres, abrazaderas, bisagras, eslabones): la tela de alambre tejido real cuesta ~5 150
triángulos por par de pickets (72 mm × 2,4 m) y el alambre de púas ~4 100 por metro de hilo (realizado: ~86 000 tris por metro
de cerca); no caben en una malla única por tramo. `fence_run` y `fence_gate` devuelven un `TelMB` cuyo `instances` guarda
{tipo: [constructor, [Matrix...]]}. `TelMB.finish()` crea la malla propia del tramo y, como hijos, objetos "linked duplicate"
que comparten UNA malla por tipo (TEL_<tipo>, alambres de 6 lados con normales 100 % suaves), listos para instanciarse en UE5
(ISM/HISM) o para unirse al exportar. `TelMB.transform()` y `TelMB.join()` (hacia otro TelMB) arrastran las instancias;
`realize()` (o fabric="join") las vuelve geometría propia; los TelMB de cerca y puerta terminan con suavizado a 65° (sus
amarres y colas de alambre de 6 lados no se facetan): si se unen a un MB común, terminar ese MB con smooth_angle >= 65.
`sign(name)` devuelve un letrero suelto de `signs()` (útil con tests/render_pieza.py).
"""
import math

import bmesh
import bpy  # noqa: F401  (bpy antes que mathutils)
from mathutils import Matrix, Vector

from kit.clinic import MB, PI, _Rx, _Ry, _Rz, _T, fillet, rbox, rng, rr_profile, rtube  # noqa: F401
from kit.clinic_equipo import loft_rings, revolve, sweep_frame  # noqa: F401
from kit.clinic_servicios import hexnut, holed, lathe, louver_grille, rr_pts, rrframe, screw, skin, slab  # noqa: F401

IN = 0.0254
# --- medidas de la malla ciclónica (ASTM F1083 / F668; catálogos chainlinkfittings.com y hooverfence.com) ---
R_LINE = 2.375 * IN / 2          # poste de línea 2-3/8" OD
R_TERM = 2.875 * IN / 2          # poste terminal / esquina 2-7/8" OD
R_GATEPOST = 4.0 * IN / 2        # poste de puerta 4" OD
R_RAIL = 1.625 * IN / 2          # larguero superior 1-5/8" OD
R_GFRAME = 1.875 * IN / 2        # marco de hoja de puerta 1-7/8" OD (marco industrial "2 in")
CL_W = 2.0 * IN / math.sqrt(2)   # malla de 2": paso horizontal entre pickets = media diagonal del rombo (35,9 mm)
CL_D = CL_W                      # paso vertical entre nudos (rombo cuadrado)
CL_R = 0.148 * IN / 2            # alambre calibre 9 (3,76 mm)
CL_E = 0.0022                    # semiespesor de la hélice aplastada del picket
CL_B = 0.0026                    # cuánto sobresale cada vuelta del nudo más allá del eje del nudo
R_TW = 0.177 * IN / 2            # alambre tensor inferior calibre 7 (4,5 mm)
Y_FAB = -(R_LINE + 2 * R_TW + CL_E + CL_R + 0.0012)   # plano de la tela (lado público, -Y), por fuera del alambre tensor
Y_TW = -(R_LINE + R_TW + 0.0003)                        # alambre tensor inferior, pegado a la cara de los postes
Y_RAIL = Y_FAB + CL_E + CL_R + 0.0005 + R_RAIL          # larguero: su cara exterior a 0,5 mm de la tela
BARB_P = 5.0 * IN                # púas cada 5" (127 mm), alambre 12-1/2 ga de 2 hilos, púa de 4 puntas 14 ga
KNUCKLE = (-0.075, 0.0, 0.075)   # muestras por nudo del picket (3: ~4 800 tris por par de pickets de 2,4 m)
RES = 6                          # resolución de curva del texto en relieve de los letreros
SEG = 24                         # lados de todo cilindro visible
SEG_T = 14                       # lados de tubos delgados / cables (> 12: con el suavizado de 30° del kit no se facetan)


# ====================================================================================================== infraestructura
class TelMB(MB):
    """MB con instancias. instances = {tipo: [constructor() -> MB, [Matrix, ...]]}."""

    def __init__(self):
        super().__init__()
        self.instances = {}
        self.smooth_default = 30.0
        self.lite = False                              # modo "lite": todo se vuelve geometría propia, versión ligera
        self.lite_sides = 3
        self.lite_hq = False                           # lite_hq: una sola malla pero con herrajes completos y alambre de 12 lados

    def add_inst(self, kind, build, M):
        if self.lite:                                  # versión ligera del herraje, unida directo a la malla
            hq = self.lite_hq
            MB.join(self, _inst_mb(kind + ("~hq" if hq else "~lite"), lambda: build(lite=not hq)), M)
            return
        self.instances.setdefault(kind, [build, []])[1].append(M.copy())

    def transform(self, m):
        super().transform(m)
        for d in self.instances.values():
            d[1] = [m @ M for M in d[1]]

    def join(self, other, m=None):
        super().join(other, m)
        for kind, d in getattr(other, "instances", {}).items():
            for M in d[1]:
                self.add_inst(kind, d[0], (m @ M) if m is not None else M)
        if getattr(other, "smooth_default", 30.0) > self.smooth_default:
            self.smooth_default = other.smooth_default

    def realize(self):
        """Convierte las instancias en geometría propia (vista previa / cuando el tramo se une a otro MB sin instancias)."""
        for kind, (build, mats) in self.instances.items():
            src = _inst_mb(kind, build)
            for M in mats:
                MB.join(self, src, M)
        self.instances = {}
        self.smooth_default = 65.0
        return self

    def inst_tris(self):
        """Triángulos que suman las instancias si se realizan (para el reporte)."""
        tot = 0
        for kind, (build, mats) in self.instances.items():
            src = _inst_mb(kind, build)
            tot += len(mats) * sum(len(f.verts) - 2 for f in src.bm.faces)
        return tot

    def finish(self, name, collection=None, smooth_angle=None, merge=0.0001, uv_size=None):
        inst = self.instances
        ob = super().finish(name, collection, smooth_angle=smooth_angle or self.smooth_default, merge=merge, uv_size=uv_size)
        col = collection or bpy.context.scene.collection
        for kind, (build, mats) in inst.items():
            me = _inst_mesh(kind, build, uv_size)
            for i, M in enumerate(mats):
                o = bpy.data.objects.new(f"{name}_{kind}_{i:03d}", me)
                col.objects.link(o)
                o.parent = ob
                o.matrix_parent_inverse = Matrix()
                o.matrix_basis = M
        return ob


_INST_CACHE = {}


def _inst_mb(kind, build):
    if kind not in _INST_CACHE:
        _INST_CACHE[kind] = build()
    return _INST_CACHE[kind]


def _inst_mesh(kind, build, uv_size=None):
    """Malla compartida TEL_<tipo> (una por tipo): alambres de 6 lados con normales 100 % suaves (ángulo 89°)."""
    nm = f"TEL_{kind}"
    me = bpy.data.meshes.get(nm)
    if me is not None:
        return me
    src = _inst_mb(kind, build)
    tmp = MB()
    MB.join(tmp, src)
    ob = tmp.finish(nm + "_tmp", smooth_angle=89.0, merge=0, uv_size=uv_size or 1.0)
    me = ob.data
    me.name = nm
    bpy.data.objects.remove(ob)
    return me


# ======================================================================================================== primitivas
def _box(mb, mn, mx, mat="concrete", bevel=0.0, seg=2, m=None):
    """MB.box con el bisel armado en un MB temporal (el bisel de bmesh recorre la malla destino completa: sobre el interior
    de la caseta ya armado cada caja costaba O(n))."""
    if bevel > 0:
        t = MB()
        t.box(mn, mx, mat, bevel=bevel, seg=seg)
        mb.join(t, m)
    else:
        mb.box(mn, mx, mat, bevel=0.0, seg=seg, m=m)


def _rbox(mb, mn, mx, mat, r=0.01, m=None):
    """clinic.rbox (12 aristas redondeadas) en un MB temporal."""
    _box(mb, mn, mx, mat, bevel=r, seg=3, m=m)


def label(mb, s, size, mat, M, depth=0.0012, align="CENTER", bold=False, res=6, font="sign"):
    """Texto en relieve sobre una superficie (M: XY local sobre la cara, +Z afuera): sobresale `depth` (>= 0,5 mm) y se hunde
    0,3 mm. Tipografía de señalización (kit.fonts 'sign' = Overpass, derivada de Highway Gothic) con curvas finas (res 6: a
    0,3 m las letras redondas no se ven poligonales). Se arma en un MB aparte (text_font limpia dobles sobre la malla
    destino completa) y se une."""
    from kit.fonts import text_font
    t = MB()
    w = text_font(t, s, size, depth, mat, M, font=font, align=align, res=max(res, 4), bold=bold)
    mb.join(t)
    return w


def pipe(mb, p0, p1, r, mat="galvanized", seg=SEG, caps=True):
    """Tubo redondo (cilindro visible de >= 24 lados)."""
    return mb.cyl(p0, p1, r, seg=seg, mat=mat, caps=caps)


def wire(mb, pts, r, mat="galvanized", seg=SEG_T, bend=None, nseg=6, caps=True):
    """Alambre / cable por una polilínea; bend = radio de doblez real."""
    P = fillet(pts, bend, nseg) if (bend and len(pts) > 2) else pts
    P = _dedupe(P)
    mb.tube(P, r, seg=seg, mat=mat, caps=caps)
    return P


def _dedupe(pts, eps=1e-6):
    out = [Vector(pts[0])]
    for p in pts[1:]:
        if (Vector(p) - out[-1]).length > eps:
            out.append(Vector(p))
    return [tuple(p) for p in out]


def ring(mb, M, R, r, mat="galvanized", n=24, seg=8, a0=0.0, a1=2 * PI):
    """Toro (o arco de toro a0..a1) de radio R y alambre r en el plano XY local."""
    full = abs(a1 - a0 - 2 * PI) < 1e-6
    cnt = n if full else n + 1
    rings = []
    for i in range(cnt):
        a = a0 + (a1 - a0) * i / n
        c = Vector((R * math.cos(a), R * math.sin(a), 0.0))
        rad = Vector((math.cos(a), math.sin(a), 0.0))
        rings.append([mb.bm.verts.new(M @ (c + rad * (r * math.cos(2 * PI * k / seg)) + Vector((0, 0, r * math.sin(2 * PI * k / seg)))))
                      for k in range(seg)])
    nn = cnt if full else cnt - 1
    for i in range(nn):
        A, B = rings[i], rings[(i + 1) % cnt]
        for k in range(seg):
            kk = (k + 1) % seg
            mb.face([A[k], B[k], B[kk], A[kk]], mat)
    if not full:
        mb.face(list(rings[0]), mat)
        mb.face(list(reversed(rings[-1])), mat)


def bolt(mb, M, d=0.012, L=0.03, mat="steel", washer=True, seg=24):
    """Perno hexagonal visto desde la cabeza (z = 0 = superficie de apoyo, eje +Z hacia afuera) con arandela plana de canto
    redondeado (>= 24 lados)."""
    z = 0.0
    if washer:
        lathe(mb, [(d * 0.55, -0.0003), (d * 1.04, -0.0003), (d * 1.05, d * 0.03), (d * 1.05, d * 0.09), (d * 1.03, d * 0.12),
                   (d * 0.55, d * 0.14)], seg=max(seg, 24), mat=mat, M=M)
        z = d * 0.12
    hexnut(mb, M @ _T(0, 0, z), s=d * 1.5, h=d * 0.62, mat=mat)


def stud(mb, M, d=0.012, proud=0.02, mat="steel", seg=12):
    """Tuerca hexagonal + arandela + espárrago roscado que sobresale `proud` (sobre z = 0 local, eje +Z)."""
    bolt(mb, M, d, mat=mat, seg=seg)
    zt = d * 0.12 + d * 0.62
    rr = d / 2
    prof = [(rr * 0.92, zt - 0.001), (rr, zt + 0.001)]
    for k in range(2):                                # hilos visibles de rosca sobre la tuerca, punta con chaflán
        z = zt + proud * (0.35 + 0.3 * k)
        prof += [(rr, z - 0.0012), (rr * 0.88, z), (rr, z + 0.0012)]
    prof += [(rr, zt + proud - 0.0015), (rr * 0.82, zt + proud), (0.0, zt + proud)]
    lathe(mb, prof, seg=max(seg, 16), mat=mat, M=M, caps=True)


def carriage_bolt(mb, M, d=0.0095, mat="galvanized", seg=12):   # (seg lo fija cada llamada: la malla de MIL_1 usa 8/12)
    """Cabeza de domo de perno de carruaje (z = 0 = superficie)."""
    lathe(mb, [(d * 1.05, -0.0003), (d * 1.05, d * 0.12), (d * 0.8, d * 0.42), (0.0, d * 0.58)], seg=seg, mat=mat, M=M)


def frame_x(p0, p1, up=(0, 0, 1)):
    """Matriz con X a lo largo de p0->p1 y Z hacia `up`."""
    p0, p1 = Vector(p0), Vector(p1)
    X = (p1 - p0).normalized()
    U = Vector(up)
    if abs(X.dot(U)) > 0.99:
        U = Vector((0, 1, 0)) if abs(X.y) < 0.9 else Vector((1, 0, 0))
    Z = (U - X * X.dot(U)).normalized()
    Y = Z.cross(X)
    return Matrix(((X.x, Y.x, Z.x, p0.x), (X.y, Y.y, Z.y, p0.y), (X.z, Y.z, Z.z, p0.z), (0, 0, 0, 1)))


def chan(mb, p0, p1, w, h, t, mat="galvanized", up=(0, 0, 1), open_dir=1, r=0.002):
    """Perfil C (canal) de p0 a p1: alma de alto h en `up`, patines de ancho w; open_dir = ±1 hacia donde abren los patines."""
    s = open_dir
    prof = [(0.0, -h / 2), (s * w, -h / 2), (s * w, -h / 2 + t), (s * (t + r), -h / 2 + t), (s * t, -h / 2 + t + r),
            (s * t, h / 2 - t - r), (s * (t + r), h / 2 - t), (s * w, h / 2 - t), (s * w, h / 2), (0.0, h / 2)]
    if s < 0:
        prof = list(reversed(prof))
    sweep_frame(mb, prof, [p0, p1], mat, up=up)


def strut(mb, p0, p1, mat="galvanized", up=(0, 0, 1), depth=1.625 * IN, w=1.625 * IN, t=0.0025):
    """Canal unistrut 1-5/8" (P1000): perfil C con labios doblados hacia adentro; la boca mira a -up."""
    lip = 0.0095
    hw = w / 2
    prof = [(-hw, depth), (hw, depth), (hw, 0.0), (hw - lip, 0.0), (hw - lip, t * 1.2), (hw - t, t * 1.2), (hw - t, depth - t),
            (-hw + t, depth - t), (-hw + t, t * 1.2), (-hw + lip, t * 1.2), (-hw + lip, 0.0), (-hw, 0.0)]
    prof = [(x, y - depth) for (x, y) in prof]           # el lomo (cerrado) queda en y = 0 = `up`
    sweep_frame(mb, prof, [p0, p1], mat, up=up)


def footing(mb, x, y, r_post, r_foot, crown=0.035, mat="concrete", seg=SEG, seed=None):
    """Corona de concreto del dado colado alrededor de un poste: domo allanado a cuchara que escurre el agua, borde irregular
    que muere en el piso (se entierra 5 cm)."""
    k = (seed if seed is not None else int(abs(x) * 1000 + abs(y) * 777)) % 997
    ph = [0.37 * k, 1.13 * k, 2.07 * k]
    rm = (lambda i, a, rr, z: rr * (1.0 + (0.045 * math.sin(2 * a + ph[0]) + 0.03 * math.sin(3 * a + ph[1]) + 0.02 * math.sin(5 * a + ph[2]))
                                     * (1.0 if i <= 2 else 0.0)))
    lathe(mb, [(r_foot * 1.02, -0.05), (r_foot, -0.002), (r_foot * 0.93, crown * 0.32), (r_foot * 0.78, crown * 0.66),
               (r_foot * 0.55, crown * 0.88), (r_post + 0.012, crown), (r_post + 0.0015, crown * 0.97)], seg=seg, mat=mat,
          M=_T(x, y, 0.0), caps=False, rmod=rm)


def post_base(mb, x, y, R, r_foot, base="footing", seed=None):
    """Remate del poste al nivel z = 0: 'footing' = corona de concreto del dado en tierra; 'curb' = poste anclado en la
    guarnición (barreno con grout): collarín de mortero de 24 mm que no rebasa el ancho de una guarnición de 15 cm."""
    if base == "curb":
        lathe(mb, [(R + 0.024, -0.012), (R + 0.024, 0.002), (R + 0.015, 0.011), (R + 0.004, 0.0145), (R + 0.0012, 0.0145)], seg=SEG,
              mat="concrete", M=_T(x, y, 0.0), caps=False)
    else:
        footing(mb, x, y, R, r_foot, seed=seed)


def dome_cap(mb, x, y, z, r, mat="galvanized", lite=False):
    """Tapón de domo de lámina embutida para poste terminal (asienta en el tope del tubo a z)."""
    rr = r + 0.0022
    if lite:
        prof = [(r - 0.0005, z - 0.045), (rr, z - 0.044), (rr, z + 0.004), (rr * 0.88, z + 0.02), (rr * 0.5, z + 0.031), (0.0, z + 0.0335)]
    else:
        prof = [(r - 0.0005, z - 0.045), (rr, z - 0.044), (rr + 0.0008, z - 0.040), (rr, z - 0.036), (rr, z + 0.004),
                (rr * 0.93, z + 0.016), (rr * 0.72, z + 0.026), (rr * 0.38, z + 0.032), (0.0, z + 0.0335)]
    lathe(mb, prof, seg=SEG, mat=mat, M=_T(x, y, 0.0), caps=False)


def _picket_pts(u0, u1, n_top=None, n_bot=0):
    """Línea central de un picket (hélice aplastada de alambre cal. 9) entre los parámetros u0..u1 (u = altura / CL_D).
    Las piernas son rectas; en cada nudo (u entero) el alambre da la vuelta alrededor del picket vecino: sobresale CL_B y cruza
    de un lado al otro de la tela (y = +e -> -e), de modo que el vecino (mismo picket desplazado CL_W, CL_D) se entrelaza."""
    tau = 0.1
    A = (CL_W / 2 + CL_B) / (1 - tau)
    s = 2 * A

    def P(u):
        k = round(u)
        du = u - k
        sg = 1.0 if (k % 2) else -1.0
        q = s * (du * du + tau * tau) / (2 * tau) if abs(du) < tau else s * abs(du)
        x = CL_W / 2 + sg * (A - q)
        kk = 6.0
        y = CL_E * math.tanh(kk * math.sin(PI * u)) / math.tanh(kk)
        return Vector((x, y, CL_D * u))

    us = []
    k0, k1 = math.floor(u0), math.ceil(u1)
    for k in range(k0, k1 + 1):
        for du in KNUCKLE:
            u = k + du
            if u0 - 1e-9 <= u <= u1 + 1e-9:
                us.append(u)
    us = sorted(set(round(u, 6) for u in us))
    return [P(u) for u in us], P


def _picket(mb, u0, u1, top_twist, M):
    """Un picket entre u0 (abajo, nudo de orilla anudado) y u1 (arriba, orilla torcida con puntas)."""
    pts, P = _picket_pts(u0 - 0.1, u1)
    if top_twist:                                         # orilla superior torcida: 1,5 vueltas con su vecino y punta cortada
        k = round(u1)
        sg = 1.0 if (k % 2) else -1.0
        xk = CL_W / 2 + sg * CL_W / 2
        zt = CL_D * u1
        rt = CL_R * 1.08
        a0 = 0.0 if sg > 0 else PI
        for i in range(1, 13):
            t = i / 12
            a = a0 + 3 * PI * t
            pts.append(Vector((xk + rt * math.cos(a), rt * math.sin(a), zt + 0.003 + 0.024 * t)))
    mb.tube([tuple(M @ p) for p in pts], CL_R, seg=6, mat="galvanized")


def chainlink_pair(n):
    """Par de pickets (unidad de repetición, ancho 2 × 35,9 mm) de n nudos de alto; origen: nudo inferior izquierdo."""
    mb = MB()
    _picket(mb, 0.0, float(n), True, Matrix())
    _picket(mb, -1.0, float(n - 1), True, _T(CL_W, 0.0, CL_D))
    return mb


def chainlink_panel(n, pairs):
    mb = MB()
    src = chainlink_pair(n)
    for i in range(pairs):
        mb.join(src, _T(2 * CL_W * i, 0, 0))
    return mb


def _add_fabric(mb, x0, x1, z0, n, M=None, fabric="instance"):
    """Tela ciclónica de x0 a x1 (plano y = 0 local), nudos inferiores en z0, n nudos de alto. M coloca la tela."""
    M = M if M is not None else Matrix()
    if getattr(mb, "lite", False):
        return _fabric_lite(mb, x0, x1, z0, n, M, sides=getattr(mb, "lite_sides", 3), twist=getattr(mb, "lite_twist", True))
    pairs = max(1, int(round((x1 - x0) / (2 * CL_W))))
    x = (x0 + x1) / 2 - pairs * CL_W
    big = 8
    nb, rest = divmod(pairs, big)
    for _ in range(nb):
        mb.add_inst(f"cl8_n{n}", lambda n=n, **kw: chainlink_panel(n, big), M @ _T(x, 0, z0))
        x += 2 * CL_W * big
    for _ in range(rest):
        mb.add_inst(f"cl1_n{n}", lambda n=n, **kw: chainlink_pair(n), M @ _T(x, 0, z0))
        x += 2 * CL_W
    return (x0 + x1) / 2 - pairs * CL_W, x


def barbed_module(nb=8):
    """Alambre de púas: 2 hilos 12-1/2 ga torcidos (2 vueltas por púa) y púas de 4 puntas 14 ga cada 127 mm, a lo largo de +X
    de 0 a nb × 127 mm (eje del cordón en y = z = 0)."""
    mb = MB()
    L = nb * BARB_P
    rl = 0.00127
    rh = rl * 1.02
    turns = nb * 2
    npts = turns * 6
    for ph in (0.0, PI):
        pts = []
        for i in range(npts + 1):
            t = i / npts
            a = ph + 2 * PI * turns * t
            pts.append((L * t, rh * math.cos(a), rh * math.sin(a)))
        mb.tube(pts, rl, seg=6, mat="galvanized")
    rb = 0.001
    for k in range(nb):
        xc = (k + 0.5) * BARB_P
        for j, ph in enumerate((0.0, PI / 2)):
            Rw = rh + rl + rb * 1.1
            pts = []
            # punta 1 (sale tangente y se corta en bisel), 1,5 vueltas de amarre, punta 2
            a_s = ph
            out1 = Vector((xc - 0.002 + j * 0.0045, Rw * math.cos(a_s), Rw * math.sin(a_s)))
            tang = Vector((0.0, -math.sin(a_s), math.cos(a_s)))
            radial = Vector((0.0, math.cos(a_s), math.sin(a_s)))
            pts.append(out1 - tang * 0.011 + radial * 0.006 + Vector((-0.002, 0, 0)))
            for i in range(8):
                t = i / 7
                a = a_s + 3 * PI * t
                pts.append(Vector((xc - 0.002 + j * 0.0045 + 0.004 * t, Rw * math.cos(a), Rw * math.sin(a))))
            a_e = a_s + 3 * PI
            tang = Vector((0.0, -math.sin(a_e), math.cos(a_e)))
            radial = Vector((0.0, math.cos(a_e), math.sin(a_e)))
            pts.append(pts[-1] + tang * 0.011 + radial * 0.006 + Vector((0.002, 0, 0)))
            mb.tube([tuple(p) for p in pts], rb, seg=6, mat="galvanized")
    return mb


def _add_barbed(mb, p0, p1):
    """Cordón de púas recto de p0 a p1 con módulos de 8 púas (+ 4) escalados < 13 % para ajustar el largo."""
    if getattr(mb, "lite", False):
        hq = getattr(mb, "lite_hq", False)
        return _barbed_lite(mb, [p0, p1], seed=int(abs(p0[0] * 1000 + p0[2] * 777)) % 997, step=0.06 if hq else 0.115,
                            sides=12 if hq else 4, barb_seg=8 if hq else 3)
    p0, p1 = Vector(p0), Vector(p1)
    Ls = (p1 - p0).length
    half = 4 * BARB_P
    units = max(1, int(round(Ls / half)))
    sc = Ls / (units * half)
    F = frame_x(p0, p1)
    x = 0.0
    for _ in range(units // 2):
        mb.add_inst("barb8", lambda **kw: barbed_module(8), F @ _T(x, 0, 0) @ Matrix.Diagonal((sc, 1, 1, 1)))
        x += 2 * half * sc
    if units % 2:
        mb.add_inst("barb4", lambda **kw: barbed_module(4), F @ _T(x, 0, 0) @ Matrix.Diagonal((sc, 1, 1, 1)))


def _fabric_lite(mb, x0, x1, z0, n, M, sides=3, twist=True):
    """Tela ciclónica ligera (geometría realizada): pickets en zigzag con UN vértice por nudo (medio rombo), alambre de
    `sides` lados con radio en inglete (grosor constante en las esquinas), nudos entrelazados (cada picket pasa por delante o
    por detrás del vecino: ±CL_E en profundidad y ±CL_B en X) y orilla superior torcida de 2 tramos con punta.
    Plano de la tela y = 0 local; nudos inferiores en z0; n nudos de alto; M coloca la tela."""
    pairs = max(1, int(round((x1 - x0) / (2 * CL_W))))
    xs0 = (x0 + x1) / 2 - pairs * CL_W

    def picket(k0, k1, off):
        pts = []
        for k in range(k0, k1 + 1):
            sg = 1.0 if (k % 2) else -1.0
            pts.append(Vector((CL_W / 2 + sg * (CL_W / 2 + CL_B), sg * CL_E, CL_D * k)))
        sg = 1.0 if (k1 % 2) else -1.0
        xk = CL_W / 2 + sg * CL_W / 2
        if twist:                                      # orilla torcida: cruza al otro lado del vecino y remata en punta
            pts.append(Vector((xk + sg * 0.0008, -sg * CL_E * 1.15, CL_D * k1 + 0.011)))
            pts.append(Vector((xk - sg * 0.0022, sg * CL_E * 0.75, CL_D * k1 + 0.025)))
        else:                                          # orilla anudada (hojas de puerta): el extremo se dobla sobre el vecino
            pts.append(Vector((xk - sg * 0.0035, -sg * CL_E, CL_D * k1 - 0.007)))
        radii = []
        for i in range(len(pts)):
            if 0 < i < len(pts) - 1:
                a_ = (pts[i] - pts[i - 1]).normalized()
                b_ = (pts[i + 1] - pts[i]).normalized()
                c_ = max(min(a_.dot(b_), 1.0), -1.0)
                f = 1.0 / max(math.cos(math.acos(c_) / 2), 0.66)
            else:
                f = 1.0
            radii.append(CL_R * f)
        return [tuple(M @ (p + off)) for p in pts], radii

    for pi_ in range(pairs):
        xp = xs0 + 2 * CL_W * pi_
        for (k0, k1, off) in ((0, n, Vector((xp, 0.0, z0))), (-1, n - 1, Vector((xp + CL_W, 0.0, z0 + CL_D)))):
            pts, radii = picket(k0, k1, off)
            mb.tube(pts, CL_R, seg=sides, mat="galvanized", radii=radii)


def _barbed_lite(mb, arm_pts, seed=0, sides=4, step=0.0847, sag=(0.005, 0.010), barb_seg=3):
    """Hilo de púas ligero realizado por los puntos de los brazos `arm_pts` (en orden): en cada claro entre brazos cuelga con
    una flecha de 5–10 mm (parábola). Dos alambres 12-1/2 ga de `sides` lados torcidos entre sí (un vértice cada 85 mm, giro
    de 90° por vértice) y púas de 4 puntas cada 127 mm: 2 alambres de 3 lados cruzados en X a través del cordón, con corte en bisel."""
    r = rng(seed)
    P = [Vector(p) for p in arm_pts]
    axis = []
    for i in range(len(P) - 1):
        pa, pb = P[i], P[i + 1]
        Ls = (pb - pa).length
        ns = max(2, int(math.ceil(Ls / step)))
        sg = float(r.uniform(*sag))
        for k in range(ns + (1 if i == len(P) - 2 else 0)):
            t = k / ns
            axis.append(pa.lerp(pb, t) - Vector((0, 0, 4 * sg * t * (1 - t))))
    n = len(axis)
    T = []
    for k in range(n):
        d = axis[min(k + 1, n - 1)] - axis[max(k - 1, 0)]
        T.append(d.normalized())
    rho, rl = 0.0018, 0.00127
    ph = float(r.uniform(0, PI))
    for sgn in (1, -1):
        pts = []
        for k in range(n):
            n1 = T[k].cross(Vector((0, 0, 1)))
            n1 = n1.normalized() if n1.length > 1e-6 else Vector((0, 1, 0))
            n2 = n1.cross(T[k])
            a = ph + k * PI / 2
            pts.append(axis[k] + (n1 * math.cos(a) + n2 * math.sin(a)) * rho * sgn)
        mb.tube([tuple(p) for p in pts], rl, seg=sides, mat="galvanized")
    acc = [0.0]
    for k in range(1, n):
        acc.append(acc[-1] + (axis[k] - axis[k - 1]).length)
    sv = BARB_P * 0.5
    kk = 0
    while sv < acc[-1] - 0.02:
        i = next((j for j in range(1, n) if acc[j] >= sv), n - 1)
        t = (sv - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-9)
        c = axis[i - 1].lerp(axis[i], t)
        tg = (axis[i] - axis[i - 1]).normalized()
        n1 = tg.cross(Vector((0, 0, 1))).normalized()
        n2 = n1.cross(tg)
        al = 0.6 * kk + float(r.uniform(-0.3, 0.3))
        for j in range(2):
            a = al + j * PI / 2
            u = n1 * math.cos(a) + n2 * math.sin(a)
            o = tg * (0.0025 * j)
            mb.tube([tuple(c + o - u * 0.0105 - tg * 0.0014), tuple(c + o + u * 0.0105 + tg * 0.0016)], 0.001, seg=barb_seg, mat="galvanized")
        sv += BARB_P
        kk += 1


def post_tie(R, lite=False):
    """Amarre de aluminio 9 ga a poste de radio R: engancha un alambre de la tela, rodea el poste por detrás (+Y) y regresa
    con la cola torcida. Local: poste en el origen (eje Z), tela en y = Y_FAB."""
    mb = MB()
    rt = 0.0019
    Rt = R + rt + 0.0004
    yf = Y_FAB
    pts = [Vector((-R - 0.0065, yf - 0.002, -0.0075)), Vector((-R - 0.009, yf - 0.0055, -0.004)), Vector((-R - 0.011, yf - 0.002, 0.0)),
           Vector((-R - 0.008, yf + 0.003, 0.001))]
    if lite:
        pts = [Vector((-R - 0.009, yf - 0.0045, -0.004)), Vector((-R - 0.008, yf + 0.003, 0.001))]
    yc = yf + 0.004
    xc = math.sqrt(max(Rt ** 2 - yc ** 2, 1e-8))
    al = math.atan2(yc, -xc) + 2 * PI                  # ~ 200° (lado -X), recorre por +Y hasta ~ -20° (lado +X)
    ar = math.atan2(yc, xc)
    n = 4 if lite else 14
    for i in range(n + 1):
        a = al - (al - ar) * i / n
        pts.append(Vector((Rt * math.cos(a), Rt * math.sin(a), 0.001 + 0.0012 * math.sin(PI * i / n))))
    if lite:
        pts += [Vector((R + 0.008, yf + 0.003, 0.001)), Vector((R + 0.009, yf - 0.0045, -0.004))]
    else:
        pts += [Vector((R + 0.008, yf + 0.003, 0.001)), Vector((R + 0.011, yf - 0.002, 0.0)), Vector((R + 0.009, yf - 0.0055, -0.004)),
                Vector((R + 0.0065, yf - 0.002, -0.0075))]
    mb.tube([tuple(p) for p in _dedupe(pts)], rt, seg=4 if lite else 6, mat="aluminium")
    return mb


def rail_tie(Rr, yf=None, lite=False):
    """Amarre de aluminio al larguero superior: rodea el larguero (eje X local en el origen) por arriba y por detrás y
    engancha la tela por debajo. Local: larguero en el origen, tela en y = Y_FAB - Y_RAIL."""
    mb = MB()
    rt = 0.0019
    Rt = Rr + rt + 0.0004
    yf = (Y_FAB - Y_RAIL) if yf is None else yf
    pts = [Vector((-0.006, yf - 0.005, -Rr - 0.020)), Vector((-0.004, yf + 0.0005, -Rr - 0.015))][(1 if lite else 0):]
    n = 5 if lite else 16
    a0 = math.radians(-120)
    for i in range(n + 1):
        a = a0 - math.radians(300) * i / n            # vuelta por -Y, arriba, +Y y abajo
        pts.append(Vector((-0.003 + 0.006 * i / n, Rt * math.cos(a), Rt * math.sin(a))))
    pts += [Vector((0.004, yf + 0.0005, -Rr - 0.015)), Vector((0.006, yf - 0.005, -Rr - 0.021)),
            Vector((0.003, yf - 0.002, -Rr - 0.027))][:(1 if lite else 3)]
    mb.tube([tuple(p) for p in _dedupe(pts)], rt, seg=4 if lite else 6, mat="aluminium")
    return mb


def hog_ring(lite=False):
    """Anillo de cerdo (hog ring) 11 ga que une el nudo inferior de la tela con el alambre tensor. Local: alambre tensor en el
    origen a lo largo de X; la tela queda en y = Y_FAB - Y_TW."""
    mb = MB()
    yf = Y_FAB - Y_TW
    c = Vector((0.0, yf / 2, 0.0))
    Rr = abs(yf) / 2 + 0.003
    pts = []
    nn = 4 if lite else 12
    for i in range(nn + 1):
        a = math.radians(-150 + 300 * i / nn)
        pts.append(c + Vector((0.0, Rr * math.cos(a), Rr * math.sin(a) * 0.9)))
    mb.tube([tuple(p) for p in pts], 0.0015, seg=4 if lite else 6, mat="galvanized")
    return mb


def tension_band(R, sd=1, yfab=None, lite=False):
    """Abrazadera de tensión (fleje 3/4" × 12 ga) que abraza un poste de radio R (en el origen) y aprieta con perno de carruaje
    la barra de tensión en (sd·(R + 0.0155), Y_FAB): una oreja por delante y otra por detrás de la barra. sd = ±1: lado del
    poste hacia el que corre la tela."""
    mb = MB()
    t, w = 0.0027, 0.019
    Rb = R + t / 2 + 0.0003
    yfab = Y_FAB if yfab is None else yfab
    yfr = yfab - 0.0024 - t / 2 - 0.0002             # oreja delantera (lado público)
    yrr = yfab + 0.0024 + t / 2 + 0.0002             # oreja trasera (pegada al poste)
    xe = R + 0.0155 + 0.0095 + 0.012                  # punta de las orejas
    xr0 = math.sqrt(max(Rb ** 2 - yrr ** 2, 0.0)) if abs(yrr) < Rb else 0.004
    pts = [(xe, yfr, 0.0), (0.004, yfr, 0.0)]
    n = 6 if lite else 22
    a1 = -2.5 * PI + math.atan2(yrr, xr0 + 0.002) + 2 * PI
    for i in range(n + 1):
        a = -PI / 2 - (-PI / 2 - a1) * i / n
        pts.append((Rb * math.cos(a), Rb * math.sin(a), 0.0))
    pts += [(xr0 + 0.004, yrr, 0.0), (xe, yrr, 0.0)]
    pts = [(sd * x, y, z) for (x, y, z) in _dedupe(pts if lite else fillet(pts, 0.003, 3))]
    if sd < 0:
        pts = list(reversed(pts))
    sweep_frame(mb, [(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)], pts, "galvanized", up=(0, 0, 1))
    xb = sd * (xe - 0.0065)
    carriage_bolt(mb, _T(xb, yfr - t / 2, 0) @ _Rx(90), d=0.0095, seg=8 if lite else 12)
    if not lite:
        mb.cyl((xb, yfr - t / 2, 0), (xb, yrr + t / 2 + 0.012, 0), 0.0045, seg=12, mat="galvanized", caps=True)
    hexnut(mb, _T(xb, yrr + t / 2, 0) @ _Rx(-90), s=0.0143, h=0.0085, mat="galvanized")
    return mb


def post_band(mb, x, y, z, R, ear_dir, ear_len=0.03, w=0.019, t=0.0027, bolt_d=0.0095, lite=False):
    """Abrazadera de fleje (brace band / rail end band) alrededor de un poste vertical en (x, y), con dos orejas paralelas
    que salen en la dirección `ear_dir` (en planta) y un perno de carruaje entre ellas."""
    ang = math.atan2(ear_dir[1], ear_dir[0])
    M = _T(x, y, z) @ _Rz(math.degrees(ang))
    Rb = R + t / 2 + 0.0003
    g = 0.006
    a_s = math.asin(min(0.95, (g + t / 2) / Rb))
    pts = [(Rb + ear_len, g + t / 2, 0.0), (Rb * math.cos(a_s) + 0.003, g + t / 2, 0.0)]
    n = 8 if lite else 14
    for i in range(n + 1):
        a = a_s + (2 * PI - 2 * a_s) * i / n
        pts.append((Rb * math.cos(a), Rb * math.sin(a), 0.0))
    pts += [(Rb * math.cos(a_s) + 0.003, -g - t / 2, 0.0), (Rb + ear_len, -g - t / 2, 0.0)]
    pts = [tuple(M @ Vector(p)) for p in _dedupe(pts)]
    sweep_frame(mb, [(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)], pts, "galvanized", up=(0, 0, 1))
    xb = Rb + ear_len - 0.009
    carriage_bolt(mb, M @ _T(xb, g + t, 0) @ _Rx(-90), d=bolt_d, seg=8 if lite else 12)
    if not lite:
        mb.cyl(M @ Vector((xb, g + t, 0)), M @ Vector((xb, -g - t - 0.01, 0)), bolt_d * 0.47, seg=8, mat="galvanized")
    hexnut(mb, M @ _T(xb, -g - t, 0) @ _Rx(90), s=bolt_d * 1.5, h=bolt_d * 0.85, mat="galvanized")


def sleeve(mb, M, r_in, r_out, L, mat="galvanized", ch=0.0015, seg=SEG, inner=True):
    """Manga / copa tubular (cantos con chaflán) de z = 0 a L sobre el eje Z local. inner=False omite la pared interior (el
    tubo que abraza la tapa)."""
    lathe(mb, [(r_in, 0.0), (r_out, ch), (r_out, L - ch), (r_in, L)], seg=seg, mat=mat, M=M, closed=inner, caps=False)


ARM_PROF = [(-0.016, 0.0), (-0.016, -0.012), (-0.0135, -0.012), (-0.0135, -0.0025), (0.0135, -0.0025), (0.0135, -0.012),
            (0.016, -0.012), (0.016, 0.0)]


def _arm(mb, base, out=-1, L=0.345, clips=True, lite=False):
    """Brazo de púas de lámina prensada (canal 32 × 12 mm) a 45° hacia `out`·Y desde `base`, con remate redondeado y 3 grapas.
    Devuelve las posiciones de los 3 hilos."""
    base = Vector(base)
    d = Vector((0.0, out * math.cos(PI / 4), math.sin(PI / 4)))
    up = Vector((0.0, -out * math.sin(PI / 4), math.cos(PI / 4)))
    tip = base + d * L
    sweep_frame(mb, ARM_PROF, [tuple(base), tuple(tip)], "galvanized", up=tuple(up))
    if not lite:
        lathe(mb, [(0.0, -0.012), (0.016, -0.012), (0.016, 0.0), (0.0, 0.0)], seg=SEG, mat="galvanized",
              M=frame_x(tip, tip + Vector((1, 0, 0)), up=tuple(up)) @ _Ry(0))
    strands = []
    for s in (L - 0.23, L - 0.125, L - 0.02):
        p = base + d * s
        c = p + up * 0.0013 + up * 0.0013
        strands.append(c + up * 0.0022)
        if clips:                                     # grapa en J que abraza el hilo sobre la muesca
            Mc = frame_x(c, c + d, up=tuple(up))
            ring(mb, Mc @ _T(0, 0, 0.0022), 0.0040, 0.0011, n=5 if lite else 8, seg=4 if lite else 6, a0=-0.25, a1=PI + 0.25)
    return strands


def _barb_arm_line(mb, x, zp, R, out=-1, lite=False):
    """Brazo de púas para poste de línea: copa sobre el tope del poste, ojo por donde pasa el larguero y brazo a 45°."""
    rr = R + 0.0028
    if lite:
        prof = [(R + 0.0006, zp - 0.050), (rr, zp - 0.048), (rr, zp + 0.002), (rr * 0.7, zp + 0.009), (0.0, zp + 0.0105)]
    else:
        prof = [(R + 0.0006, zp - 0.050), (rr, zp - 0.049), (rr + 0.0012, zp - 0.044), (rr, zp - 0.038), (rr, zp + 0.002),
                (rr * 0.8, zp + 0.008), (rr * 0.4, zp + 0.010), (0.0, zp + 0.0105)]
    lathe(mb, prof, seg=SEG, mat="galvanized", M=_T(x, 0, 0), caps=False)
    zr = zp + 0.010 + R_RAIL + 0.002
    sleeve(mb, _T(x - 0.017, Y_RAIL, zr) @ _Ry(90), R_RAIL + 0.0012, R_RAIL + 0.0050, 0.034)
    if lite:
        mb.box((x - 0.012, Y_RAIL + R_RAIL * 0.3, zp - 0.004), (x + 0.012, R * 0.5, zp + 0.013), "galvanized", bevel=0.003, seg=1)
    else:
        rbox(mb, (x - 0.012, Y_RAIL + R_RAIL * 0.3, zp - 0.004), (x + 0.012, R * 0.5, zp + 0.013), "galvanized", r=0.003)
    base = (x, Y_RAIL - R_RAIL - 0.003, zr + 0.003)
    return _arm(mb, base, out, lite=lite)


def _terminal(mb, x, sd, R, z_b, z_top, zr, zt, lean=0.0, x_brace=None, R_brace=R_LINE, fabric=True, brace=True, rail=True,
              foot=0.2, lite=False, base="footing", post=True, dz=0.0):
    """Poste terminal completo en x (la tela corre hacia sd·X): dado (o collarín en guarnición), tubo, domo, abrazaderas, copa
    del larguero, barra de tensión, brazo de púas con amarres, riostra + tirante con tensor al poste vecino en x_brace.
    post=False + dz: remate de esquina sobre el poste terminal de OTRO tramo (sin tubo/dado/domo; abrazaderas, riostra y
    brazo desplazados dz para no chocar con las del otro tramo). Devuelve hilos (3 × Vector)."""
    if post:
        post_base(mb, x, 0.0, R, foot, base)
        pipe(mb, (x, 0, -0.05), (x + lean, 0, zt), R, caps=False)
        dome_cap(mb, x + lean, 0, zt, R, lite=lite)
    if rail:                                          # copa del larguero sostenida por abrazadera
        xe = x + sd * (R + 0.006)
        sleeve(mb, _T(xe, Y_RAIL, zr) @ _Ry(90 * sd), R_RAIL + 0.0016, R_RAIL + 0.0042, 0.05)
        lathe(mb, [(0.0, -0.004), (R_RAIL + 0.0042, -0.004), (R_RAIL + 0.0042, 0.0), (0.0, 0.0)], seg=SEG, mat="galvanized",
              M=_T(xe, Y_RAIL, zr) @ _Ry(90 * sd))
        post_band(mb, x, 0.0, zr - (0.024 if dz else 0.0), R, (sd * 0.6, Y_RAIL / 0.05 * 0.8, 0), ear_len=0.012, lite=lite)
    if fabric:
        xb = x + sd * (R + 0.0155)
        rbox(mb, (xb - 0.0095, Y_FAB - 0.0024, z_b - 0.012), (xb + 0.0095, Y_FAB + 0.0024, z_top - 0.006), "galvanized", r=0.0012)
        nbands = (3 if R > R_TERM else 6) if lite else 7
        for k in range(nbands):
            zb_ = z_b + 0.16 + (z_top - z_b - 0.4) * k / (nbands - 1) + (0.045 if dz else 0.0)
            mb.add_inst(f"tband{int(R * 1e4)}{'r' if sd > 0 else 'l'}", lambda R=R, sd=sd, lite=False: tension_band(R, sd, lite=lite),
                        _T(x, 0, zb_))
    if brace and x_brace is not None:                 # riostra horizontal + tirante de 3/8" con tensor
        zbr = (z_b + zr) / 2 + (0.06 if dz else 0.0)
        pipe(mb, (x + sd * (R + 0.008), 0.0, zbr), (x_brace - sd * (R_brace + 0.008), 0.0, zbr), R_RAIL)
        for xx, RR, dd in ((x, R, sd), (x_brace, R_brace, -sd)):
            sleeve(mb, _T(xx + dd * (RR + 0.004), 0, zbr) @ _Ry(90 * dd), R_RAIL + 0.0016, R_RAIL + 0.0042, 0.04)
            post_band(mb, xx, 0.0, zbr, RR, (dd, 0.35, 0), ear_len=0.01, lite=lite)
        pa = Vector((x_brace - sd * (R_brace + 0.024), 0.0, zbr - 0.016))
        pb = Vector((x + sd * (R + 0.008), 0.014, z_b + 0.10 + (0.05 if dz else 0.0)))
        dv = (pb - pa).normalized()
        mid = pa.lerp(pb, 0.45)
        wire(mb, [pa, mid - dv * 0.08], 0.0048)
        wire(mb, [mid + dv * 0.08, pb], 0.0048)
        post_band(mb, x, 0.0, pb.z, R, (0.0, 1.0, 0), ear_len=0.012, lite=lite)   # el tirante remata en una abrazadera al pie
        ring(mb, frame_x(pa, pa + Vector((0, 1, 0)), up=(1, 0, 0)) @ _T(0, 0, 0), 0.008, 0.0042, n=12 if not lite else 8,
             seg=8 if not lite else 4)       # ojo al perno
        Mtb = frame_x(mid - dv * 0.085, mid + dv * 0.085, up=(0, 1, 0))
        for sy in (-1, 1):                            # tensor: cuerpo de dos barras forjadas y dos tuercas hexagonales
            mb.box((0.018, sy * 0.0068 - 0.0026, -0.0032), (0.152, sy * 0.0068 + 0.0026, 0.0032), "galvanized", bevel=0.0012, seg=1,
                   m=Mtb)
        for xx in (0.009, 0.161):
            lathe(mb, [(0.0045, -0.009), (0.0098, -0.0082), (0.0098, 0.0082), (0.0045, 0.009)], seg=6, mat="galvanized",
                  M=Mtb @ _T(xx, 0, 0) @ _Ry(90), closed=True, phase=PI / 6)
    # brazo de púas de terminal: abrazadera + brazo; amarre de cada hilo
    zab = zt - 0.035 - (0.075 if dz else 0.0)
    lathe(mb, [(R + 0.0006, zab - 0.032), (R + 0.0038, zab - 0.030), (R + 0.0038, zab + 0.030), (R + 0.0006, zab + 0.032)],
          seg=SEG, mat="galvanized", M=_T(x + lean, 0, 0), caps=False)
    sts = _arm(mb, (x + lean, -R - 0.003, zab + 0.004), -1, L=0.36, clips=False, lite=lite)
    for p in sts:                                     # vuelta del hilo alrededor del brazo + cola enrollada sobre el hilo
        dd = Vector((0.0, -math.cos(PI / 4), math.sin(PI / 4)))
        upv = Vector((0.0, math.sin(PI / 4), math.cos(PI / 4)))
        ring(mb, frame_x(p - upv * 0.0075, p - upv * 0.0075 + dd, up=(1, 0, 0)), 0.0105, 0.0013, n=7 if lite else 12,
             seg=4 if lite else 6)
        nt = 5 if lite else 12
        pts = [p + Vector((sd * (0.014 + 0.035 * t), 0.0029 * math.cos(6 * PI * t), 0.0029 * math.sin(6 * PI * t)))
               for t in [j / nt for j in range(nt + 1)]]
        wire(mb, pts, 0.0012, seg=4 if lite else 6)
    return sts


def _term_arm_strands(x, R, zt):
    """Posiciones de los 3 hilos en el brazo de un poste terminal / de puerta (mismo cálculo que _terminal/_arm)."""
    zab = zt - 0.035
    base = Vector((x, -R - 0.003, zab + 0.004))
    d = Vector((0.0, -math.cos(PI / 4), math.sin(PI / 4)))
    up = Vector((0.0, math.sin(PI / 4), math.cos(PI / 4)))
    return [base + d * s + up * 0.0048 for s in (0.36 - 0.23, 0.36 - 0.125, 0.36 - 0.02)]


def fence_levels(h=2.4):
    """Alturas compartidas por cerca y puerta: (z_b, n, z_top, zr, zp, zt)."""
    z_b = 0.05
    n = int(round(h / CL_D))
    z_top = z_b + n * CL_D
    zr = z_top - 0.006
    return z_b, n, z_top, zr, zr - R_RAIL - 0.012, zr + 0.05


def fence_run(L=3.05, h=2.4, seed=0, end_posts=True, fabric="instance", base="footing", lite_sides=3, lite_hq=False):
    """Tramo de malla ciclónica de seguridad a lo largo de +X de x = 0 a x = L (origen: piso, eje de los postes en y = 0).
    Lado público / exterior = -Y: la tela va por la cara -Y de los postes y los brazos de púas se inclinan 45° hacia -Y; el
    recinto queda en +Y (armar el perímetro en sentido antihorario visto desde arriba).
    Construcción (ASTM F1083/F668, catálogos de herrajes): postes de línea 2-3/8" OD a <= 3,05 m y terminales 2-7/8" OD con
    tapón de domo, coronas de concreto de los dados; larguero superior 1-5/8" que pasa por los ojos de los brazos (copla
    cada 6,4 m); tela de 2" calibre 9 de `h` m (nudo abajo, orilla torcida con puntas arriba) a 5 cm del piso; alambre tensor
    inferior cal. 7; barras de tensión con abrazaderas en los terminales; riostra horizontal 1-5/8" y tirante de 3/8" con
    tensor al primer poste de línea; amarres de aluminio a postes (~35 cm) y larguero (60 cm), anillos de cerdo al tensor;
    brazos de 45° con 3 hilos de púas.
    end_posts: True / False o (inicio, fin), cada uno: True = terminal; False = poste de línea (la tela sigue hasta x = 0 / L);
    None = sin poste, remata en un poste de puerta 4" de `fence_gate` centrado en ese x; "corner" = sin poste, remata en el
    poste terminal 2-7/8" de OTRO tramo que llega a esa esquina (este tramo pone su barra de tensión, abrazaderas, copa del
    larguero, riostra y brazo de esquina desplazados para no chocar con los del otro tramo).
    base: "footing" (corona de dado en tierra) o "curb" (poste anclado en guarnición: collarín de grout de 24 mm).
    fabric: "instance" (por omisión; tela, púas, amarres y abrazaderas como instancias TEL_*), "join" (todo en la malla),
    "lite" (MB normal de UNA malla sin instancias, para el pipeline que solo une mallas: tela tejida con un vértice por medio
    rombo y alambre de `lite_sides` lados, hilos de púas de 4 lados con flecha de 5–10 mm entre brazos, púas de 3 lados,
    herrajes ligeros; ~13 500 tris por metro) o "none" (solo postes y largueros).
    lite_hq=True (con fabric="lite"): una sola malla pero AAA a < 1 m: alambre de la tela y de las púas de 12 lados con
    sombreado continuo (MB.soft), herrajes completos (amarres, abrazaderas, anillos) y hilos con un vértice cada 6 cm."""
    r = rng(seed)
    lite = fabric == "lite"
    mb = TelMB()
    mb.lite = lite
    mb.lite_hq = lite and lite_hq
    mb.lite_sides = 12 if mb.lite_hq else lite_sides
    lite_fab = lite
    lite = lite and not lite_hq                       # herrajes ligeros solo en lite normal
    mb.smooth_default = 30.0 if lite else 65.0         # amarres y colas de alambre de 6 lados: suavizado completo
    nb = max(1, int(math.ceil(L / 3.05 - 1e-6)))
    xs = [L * i / nb for i in range(nb + 1)]
    z_b, n, z_top, zr, zp, zt = fence_levels(h)
    ep = tuple(end_posts) if isinstance(end_posts, (tuple, list)) else (bool(end_posts), bool(end_posts))
    kind = lambda i: ep[0] if i == 0 else (ep[1] if i == nb else False)    # noqa: E731
    is_term = [kind(i) is True for i in range(nb + 1)]
    is_none = [kind(i) is None for i in range(nb + 1)]
    is_corner = [kind(i) == "corner" for i in range(nb + 1)]
    strand_pts = [[], [], []]
    leans = [float(r.uniform(-0.004, 0.004)) for _ in xs]
    has_fab = fabric != "none"
    for i, x in enumerate(xs):
        if is_none[i]:                                # el poste lo pone fence_gate: hilos a su brazo
            sts = _term_arm_strands(x, R_GATEPOST, zt)
        elif is_term[i] or is_corner[i]:
            sd = 1 if i == 0 else -1
            j = i + sd
            sts = _terminal(mb, x, sd, R_TERM, z_b, z_top, zr, zt, lean=leans[i] * 0.4 if is_term[i] else 0.0, x_brace=xs[j],
                            R_brace=R_TERM if (is_term[j] or is_corner[j]) else R_LINE, fabric=has_fab,
                            brace=not (nb == 1 and i == nb and (is_term[0] or is_corner[0])) and not is_none[j],
                            lite=lite, base=base, post=is_term[i], dz=0.0 if is_term[i] else 1.0)
        else:
            post_base(mb, x, 0.0, R_LINE, 0.15, base)
            pipe(mb, (x, 0, -0.05), (x + leans[i], 0, zp), R_LINE, caps=False)
            sts = _barb_arm_line(mb, x + leans[i], zp, R_LINE, lite=lite)
            if has_fab:
                nt = 6 if lite else 7
                for k in range(nt):
                    zz = z_b + 0.12 + (z_top - z_b - 0.3) * k / (nt - 1)
                    mb.add_inst(f"ptie{int(R_LINE * 1e4)}", lambda lite=False: post_tie(R_LINE, lite=lite),
                                _T(x + leans[i] * zz / zp, 0, zz) @ _Rz(float(r.uniform(-3, 3))))
        for k in range(3):
            strand_pts[k].append(sts[k])

    def off(i, k):
        return (R_TERM + k) if (is_term[i] or is_corner[i]) else ((R_GATEPOST + k) if is_none[i] else 0.0)
    xa = xs[0] + off(0, 0.006)
    xb_ = xs[-1] - off(nb, 0.006)
    pipe(mb, (xa, Y_RAIL, zr), (xb_, Y_RAIL, zr), R_RAIL, caps=True)
    xc = xa + 6.4
    while xc < xb_ - 0.2:
        sleeve(mb, _T(xc - 0.05, Y_RAIL, zr) @ _Ry(90), R_RAIL - 0.0004, R_RAIL + 0.0026, 0.1)
        xc += 6.4
    z_tw = z_b + 0.5 * CL_D
    ta = xs[0] + off(0, R_TW)
    tb = xs[-1] - off(nb, R_TW)
    wire(mb, [(ta, Y_TW, z_tw), (tb, Y_TW, z_tw)], R_TW, caps=True, seg=SEG_T)
    for i in (0, nb):                                 # el tensor da vuelta al poste terminal y se enrolla sobre sí mismo
        if is_term[i]:
            sd = 1 if i == 0 else -1
            x = xs[i]
            Rw = R_TERM + R_TW + 0.0003
            a_in = math.atan2(Y_TW, sd * math.sqrt(max(Rw ** 2 - Y_TW ** 2, 0)))
            pts = []
            na, nt_ = (7, 4) if lite else (12, 9)
            for j in range(na):
                a = a_in - sd * 2 * PI * j / (na - 1) * 0.97
                pts.append((x + Rw * math.cos(a), Rw * math.sin(a), z_tw + 0.011 * j / (na - 1)))
            for j in range(nt_):
                t = j / (nt_ - 1)
                pts.append((x + sd * (Rw + 0.02 + 0.05 * t), Y_TW + 0.0052 * math.cos(6 * PI * t) * min(1, 3 * t),
                            z_tw + 0.011 * (1 - t) + 0.0052 * math.sin(6 * PI * t) * min(1, 3 * t)))
            wire(mb, pts, R_TW * 0.95, seg=4 if lite else 8)
    if has_fab:
        fx0 = xs[0] + off(0, 0.0155)
        fx1 = xs[-1] - off(nb, 0.0155)
        _add_fabric(mb, fx0, fx1, z_b, n, M=_T(0, Y_FAB, 0))
        x = xa + 0.3
        while x < xb_ - 0.1:
            mb.add_inst("rtie", lambda lite=False: rail_tie(R_RAIL, lite=lite), _T(x, Y_RAIL, zr))
            mb.add_inst("hog", hog_ring, _T(x + 0.15, Y_TW, z_tw))
            x += 0.6
        for k in range(3):
            if lite_fab:
                hq = mb.lite_hq
                _barbed_lite(mb, strand_pts[k], seed=seed * 7 + k, sides=12 if hq else 4, barb_seg=8 if hq else 3,
                             step=0.06 if hq else 0.0847)
            else:
                _add_barbed(mb, strand_pts[k][0], strand_pts[k][-1])
    if fabric == "join":
        mb.realize()
    if lite_fab:                                      # MB normal, una sola malla, sin instancias
        out = MB()
        out.join(mb)
        return out
    return mb


# ============================================================================================================ puerta
def chain_link(lite=False):
    """Eslabón de cadena galvanizada de 6 mm (paso interior 28 mm, ancho interior 12 mm) a lo largo de X local."""
    mb = MB()
    rw, hl, hw = 0.003, 0.014, 0.006 + 0.003
    pts = []
    nk = 3 if lite else 8
    for k in range(nk):
        a = -PI / 2 + PI * k / (nk - 1)
        pts.append(Vector((hl - hw + hw * math.cos(a), hw * math.sin(a), 0.0)))
    for k in range(nk):
        a = PI / 2 + PI * k / (nk - 1)
        pts.append(Vector((-hl + hw + hw * math.cos(a), hw * math.sin(a), 0.0)))
    from kit.clinic_equipo import loop_tube
    loop_tube(mb, [tuple(p) for p in pts], rw, seg=4 if lite else SEG_T, mat="galvanized", normal=(0, 0, 1))
    return mb


def _chain(mb, pts, closed=False, M=None):
    """Cadena de eslabones instanciados (alternados 90°) a paso constante a lo largo de una polilínea."""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else [])
    acc = [0.0]
    for i in range(1, len(P)):
        acc.append(acc[-1] + (P[i] - P[i - 1]).length)
    pitch = 0.0255
    n = max(1, int(acc[-1] / pitch))

    def at(sv):
        i = next((k for k in range(1, len(acc)) if acc[k] >= sv), len(acc) - 1)
        t = (sv - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-9)
        return P[i - 1].lerp(P[i], t)

    for k in range(n):
        a_, b_ = at(k * pitch), at(min((k + 1) * pitch, acc[-1]))
        c = (a_ + b_) / 2
        d = (b_ - a_).normalized()
        F = frame_x(c, c + d, up=(0, 0, 1) if abs(d.z) < 0.9 else (1, 0, 0)) @ _Rx(90 * (k % 2))
        mb.add_inst("chain6", chain_link, (M @ F) if M is not None else F)


def padlock(mb, M, lite=False):
    """Candado de acero laminado de 50 mm: cuerpo de 8 láminas con juntas, arco de 8 mm, bocallave abajo. Origen: centro del
    arco arriba (por donde cuelga); cuerpo hacia -Z, frente hacia -Y local."""
    w, d, hb = 0.050, 0.026, 0.040
    loops = []
    z = -0.018
    nl = 4 if lite else 7
    loops.append([(x, y, z) for (x, y) in rr_pts(w - 0.0016, d - 0.0016, 0.0052, n=3)])
    for k in range(nl + 1):                          # láminas: cara recta + junta rehundida 0,6 mm entre lámina y lámina
        zz = z - 0.0008 - (hb - 0.0016) * k / nl
        ins = 0.0006 if 0 < k < nl else 0.0
        loops.append([(x, y, zz) for (x, y) in rr_pts(w - 2 * ins, d - 2 * ins, 0.006 - ins, n=3)])
    loops.append([(x, y, z - hb) for (x, y) in rr_pts(w - 0.0016, d - 0.0016, 0.0052, n=3)])
    skin(mb, loops, "steel", M)
    for sx in (-1, 1):                               # remaches de las esquinas
        for zz in (z - 0.006, z - hb + 0.006):
            lathe(mb, [(0.0026, 0.0), (0.0026, 0.0006), (0.0012, 0.0011), (0.0, 0.0012)], seg=10, mat="steel",
                  M=M @ _T(sx * 0.019, -d / 2, zz) @ _Rx(90))
    # arco (grillete) de 8 mm
    pts = [(-0.0145, 0, z - 0.004), (-0.0145, 0, -0.006)]
    for k in range(1, 10):
        a = PI - PI * k / 10
        pts.append((0.0145 * math.cos(a), 0, -0.006 + 0.0145 * math.sin(a)))
    pts += [(0.0145, 0, -0.006), (0.0145, 0, z - 0.004)]
    mb.tube([tuple(M @ Vector(p)) for p in pts], 0.004, seg=SEG_T, mat="steel")
    mb.box((-0.0012, -0.004, z - hb - 0.0006), (0.0012, 0.004, z - hb + 0.001), "cable", bevel=0.0, m=M)


def _truss(mb, pa, pb, r=0.0048):
    """Tirante de 3/8" con tensor de cuerpo abierto en su punto medio."""
    pa, pb = Vector(pa), Vector(pb)
    dv = (pb - pa).normalized()
    mid = pa.lerp(pb, 0.5)
    wire(mb, [pa, mid - dv * 0.08], r)
    wire(mb, [mid + dv * 0.08, pb], r)
    up = Vector((0, 1, 0)) if abs(dv.y) < 0.9 else Vector((1, 0, 0))
    Mtb = frame_x(mid - dv * 0.085, mid + dv * 0.085, up=tuple(up))
    for sy in (-1, 1):
        mb.box((0.018, sy * 0.0068 - 0.0026, -0.0032), (0.152, sy * 0.0068 + 0.0026, 0.0032), "galvanized", bevel=0.0012, seg=1, m=Mtb)
    for xx in (0.009, 0.161):
        lathe(mb, [(0.0045, -0.009), (0.0098, -0.0082), (0.0098, 0.0082), (0.0045, 0.009)], seg=6, mat="galvanized",
              M=Mtb @ _T(xx, 0, 0) @ _Ry(90), closed=True, phase=PI / 6)


def _weld_ring(mb, M, R, r=0.0024, n=SEG):
    """Cordón de soldadura alrededor de un tubo de radio R, en el plano z = 0 local."""
    ring(mb, M, R + r * 0.35, r, mat="galvanized", n=n, seg=5)


def _weld_mb(R, lite=False):
    mb = MB()
    if lite:
        ring(mb, Matrix(), R + 0.0024 * 0.35, 0.0024, mat="galvanized", n=10, seg=3)
    else:
        _weld_ring(mb, Matrix(), R)
    return mb


def _band_mb(R, ear_len=0.012, lite=False):
    """Abrazadera de fleje (post_band) suelta: poste de radio R en el origen, orejas hacia +X (para instanciar)."""
    mb = MB()
    post_band(mb, 0.0, 0.0, 0.0, R, (1.0, 0.0, 0.0), ear_len=ear_len, lite=lite)
    return mb


def hinge_leaf_part(lite=False):
    """Bisagra industrial de 180°, mitad de la hoja: collar partido al montante 1-7/8" (eje en x = 0,05) con dos pernos
    pasados, alma fundida y barril de 33 mm alrededor del perno (eje en el origen). z = 0 = centro de la bisagra."""
    mb = MB()
    R = R_GFRAME
    lathe(mb, [(R + 0.0010, -0.030), (R + 0.0058, -0.028), (R + 0.0058, 0.028), (R + 0.0010, 0.030)][(1 if lite else 0):(3 if lite else 4)],
          seg=SEG, mat="galvanized", M=_T(0.05, 0, 0), caps=False)
    if lite:
        mb.box((0.010, -0.0065, -0.024), (0.05 - R - 0.002, 0.0065, 0.024), "galvanized", bevel=0.003, seg=1)
    else:
        rbox(mb, (0.010, -0.0065, -0.024), (0.05 - R - 0.002, 0.0065, 0.024), "galvanized", r=0.003)
    sleeve(mb, _T(0, 0, -0.025), 0.0099, 0.0165, 0.05, inner=not lite)
    for zz in ((0.0,) if lite else (-0.016, 0.016)):
        carriage_bolt(mb, _T(0.05, -R - 0.0058, zz) @ _Rx(90), d=0.008, seg=8 if lite else 12)
        hexnut(mb, _T(0.05, R + 0.0058, zz) @ _Rx(-90), s=0.013, h=0.007, mat="galvanized")
    return mb


def hinge_post_part(lite=False):
    """Bisagra industrial de 180°, mitad del poste: abrazadera de fleje al poste de 4" (eje en x = -(R + 0,032)) y bloque
    fundido con perno macizo de 3/4" (eje en el origen) sobre el que gira el barril. z = 0 = centro de la bisagra."""
    mb = MB()
    xp = -(R_GATEPOST + 0.032)
    post_band(mb, xp, 0.0, -0.045, R_GATEPOST, (1.0, 0.0, 0.0), ear_len=0.032 - 0.0027 - 0.011, lite=lite)
    if lite:
        mb.box((-0.014, -0.012, -0.06), (0.014, 0.012, -0.026), "galvanized", bevel=0.004, seg=1)
    else:
        rbox(mb, (-0.014, -0.012, -0.06), (0.014, 0.012, -0.026), "galvanized", r=0.004)
    lathe(mb, [(0.0095, -0.03), (0.0095, 0.03), (0.0075, 0.034), (0.0, 0.035)], seg=SEG_T, mat="galvanized", caps=False)
    return mb


def ext_clip(lite=False):
    """Grapa de fleje atornillada a la extensión de un montante 1-7/8" que sostiene un hilo de púas (lado -Y)."""
    mb = MB()
    R = R_GFRAME
    pts = [(-0.014, -0.004, 0.0), (-0.014, -R - 0.0102, 0.0), (0.014, -R - 0.0102, 0.0), (0.014, -0.004, 0.0)]
    sweep_frame(mb, [(-0.0012, -0.007), (0.0012, -0.007), (0.0012, 0.007), (-0.0012, 0.007)], pts if lite else fillet(pts, 0.006, 2),
                "galvanized", up=(0, 0, 1))
    if not lite:
        carriage_bolt(mb, _T(0, -R - 0.0114, 0.0) @ _Rx(90), d=0.006, seg=12)
    return mb


def _leaf(lf, dirx, L, z_lb, z_lt, n_fab, latch="rod", rod_up=False):
    """Hoja de puerta en coordenadas de hoja: eje del perno de bisagra en el origen, la hoja se extiende hacia dirx·X.
    Marco soldado de tubo 1-7/8" (dos montantes con extensión para púas, travesaños arriba / medio / abajo con cordones de
    soldadura), tirante con tensor, tela con barras de tensión y amarres, 3 hilos de púas y el herraje de cierre `latch`:
    'rod' = barra de caída 5/8" con dos guías, collar y manija; 'fork' = horquilla que abraza el montante de la otra hoja."""
    R = R_GFRAME
    yfl = -(R + CL_E + CL_R + 0.0008)
    xh, xf = dirx * 0.05, dirx * L
    z_ext = z_lt + 0.40
    for x in (xh, xf):
        pipe(lf, (x, 0, z_lb - R - 0.004), (x, 0, z_ext), R, caps=False)
        lathe(lf, [(R, z_lb - R - 0.006), (R * 0.6, z_lb - R - 0.008), (0.0, z_lb - R - 0.0085)], seg=SEG, mat="galvanized",
              M=_T(x, 0, 0), caps=False)
        cap = [(R + 0.0012, z_ext - 0.025), (R + 0.0015, z_ext + 0.003), (R * 0.78, z_ext + 0.013), (0.0, z_ext + 0.0165)]
        if (getattr(lf, "lite", False) and not getattr(lf, "lite_hq", False)):
            cap = [(R + 0.0013, z_ext - 0.02), (R + 0.0013, z_ext + 0.006), (0.0, z_ext + 0.016)]
        lathe(lf, cap, seg=SEG, mat="galvanized", M=_T(x, 0, 0), caps=False)
    zm = (z_lb + z_lt) / 2
    for z in (z_lb, zm, z_lt):
        a, b = xh + dirx * R * 0.97, xf - dirx * R * 0.97
        pipe(lf, (a, 0, z), (b, 0, z), R, caps=False)
        lf.add_inst("weldgf", lambda lite=False: _weld_mb(R_GFRAME, lite=lite), _T(a + dirx * 0.0015, 0, z) @ _Ry(90))
        lf.add_inst("weldgf", lambda lite=False: _weld_mb(R_GFRAME, lite=lite), _T(b - dirx * 0.0015, 0, z) @ _Ry(90))
    _truss(lf, (xh + dirx * (R + 0.03), 0.016, z_lt - 0.05), (xf - dirx * (R + 0.03), 0.016, z_lb + 0.05))
    for (x, z, dd) in ((xh, z_lt - 0.05, dirx), (xf, z_lb + 0.05, -dirx)):
        lf.add_inst("bandgf", lambda lite=False: _band_mb(R_GFRAME, lite=lite), _T(x, 0, z) @ _Rz(math.degrees(math.atan2(0.55, dd))))
    # tela con barras de tensión en ambos montantes
    xa, xb = xh + dirx * (R + 0.0155), xf - dirx * (R + 0.0155)
    zf0 = z_lb + 0.012
    zf1 = zf0 + n_fab * CL_D
    for x, sd, xu in ((xa, dirx, xh), (xb, -dirx, xf)):
        rbox(lf, (x - 0.0095, yfl - 0.0024, zf0 - 0.012), (x + 0.0095, yfl + 0.0024, zf1 - 0.004), "galvanized", r=0.0012)
        nbd = 3 if (getattr(lf, "lite", False) and not getattr(lf, "lite_hq", False)) else 5
        for k in range(nbd):
            zb_ = zf0 + 0.15 + (zf1 - zf0 - 0.3) * k / (nbd - 1)
            lf.add_inst(f"tbandg{'r' if sd > 0 else 'l'}", lambda sd=sd, lite=False: tension_band(R_GFRAME, sd, yfab=yfl, lite=lite),
                        _T(xu, 0, zb_))
    _add_fabric(lf, min(xa, xb), max(xa, xb), zf0, n_fab, M=_T(0, yfl, 0))
    x = min(xa, xb) + 0.25
    step_t = 0.75 if (getattr(lf, "lite", False) and not getattr(lf, "lite_hq", False)) else 0.5
    while x < max(xa, xb) - 0.15:
        for z in ((z_lb, z_lt) if (getattr(lf, "lite", False) and not getattr(lf, "lite_hq", False)) else (z_lb, zm, z_lt)):
            lf.add_inst("rtieg", lambda lite=False: rail_tie(R_GFRAME, yf=yfl, lite=lite), _T(x, 0, z))
        x += step_t
    # púas: 3 hilos de montante a montante, en grapas de fleje atornilladas a las extensiones
    for zz in (z_lt + 0.12, z_lt + 0.23, z_lt + 0.34):
        ps = []
        for x in (xh, xf):
            ps.append(Vector((x, -R - 0.0068, zz)))
            lf.add_inst("extclip", ext_clip, _T(x, 0, zz))
        _add_barbed(lf, ps[0] + Vector((dirx * 0.016, 0, 0)), ps[1] - Vector((dirx * 0.016, 0, 0)))
    if latch == "rod":                                # barra de caída por dentro (+Y) del montante libre
        xr, yr = xf - dirx * 0.002, R + 0.0135
        lift = 0.16 if rod_up else 0.0                  # hoja abierta: la barra se levanta y se traba arriba
        zt_ = 1.30 + lift
        wire(lf, [(xr, yr, -0.13 + lift), (xr, yr, zt_), (xr - dirx * 0.17, yr, zt_)], 0.0079, seg=SEG_T, bend=0.03)
        for zg in (0.30, 1.05):                       # guías: fleje en U soldado al montante
            pts = [(xr - 0.017, R - 0.003, zg), (xr - 0.017, yr + 0.0115, zg), (xr + 0.017, yr + 0.0115, zg), (xr + 0.017, R - 0.003, zg)]
            sweep_frame(lf, [(-0.0025, -0.012), (0.0025, -0.012), (0.0025, 0.012), (-0.0025, 0.012)], fillet(pts, 0.008, 3),
                        "galvanized", up=(0, 0, 1))
        lathe(lf, [(0.0079, 1.10), (0.0125, 1.102), (0.0125, 1.118), (0.0079, 1.12)], seg=SEG_T, mat="galvanized",
              M=_T(xr, yr, lift), closed=True)     # collar de tope sobre la guía superior
    else:                                             # horquilla: collar + dos dientes que abrazan al otro montante + seguro
        zl = 1.05
        D = 2 * R + 0.05
        sleeve(lf, _T(xf, 0, zl - 0.035), R + 0.0012, R + 0.0055, 0.07)
        for sy in (-1, 1):
            y0 = sy * (R + 0.0085)
            rbox(lf, (min(xf, xf + dirx * (D + R + 0.02)), y0 - 0.0025, zl - 0.02),
                 (max(xf, xf + dirx * (D + R + 0.02)), y0 + 0.0025, zl + 0.02), "galvanized", r=0.0012)
        xk = xf + dirx * (D + R + 0.012)
        rbox(lf, (xk - 0.004, -R - 0.011, zl - 0.022), (xk + 0.004, R + 0.011, zl + 0.022), "galvanized", r=0.0015)
        holed(lf, _T(xk + dirx * 0.004, -R - 0.03, zl) @ _Ry(90 * dirx), (0, 0, 0.022, 0.016, 0.006), (0, 0, 0.007, 0.007, 0.006),
              0.004, re_o=0.0012, re_i=0.001, n=24, mat="galvanized", ne=1)
    return R, yfl


def fence_gate(w=4.0, h=2.4, open_deg=(0, 0), seed=0, fence_sides=(True, True), fabric="instance", base="footing", lite_sides=3,
               fence_lift=0.0, lite_hq=False):
    """Puerta doble abatible de malla ciclónica (origen: piso al centro del claro; claro libre `w` entre caras de los postes
    a lo largo de X; lado público -Y, abre hacia el recinto +Y). open_deg = (hoja izquierda, hoja derecha) en grados (0 =
    cerrada, + = abre hacia +Y; hasta 90).
    Postes de puerta de 4" OD con domo y dado, como terminales de la cerca vecina si fence_sides (barra de tensión, copa del
    larguero, brazo de púas a 45°: fence_run(..., end_posts=(..., None)) remata ahí). Por hoja: marco soldado de 1-7/8" con
    extensiones de púas, travesaño medio, tirante con tensor, tela 2" cal. 9 con barras de tensión, amarres, 3 hilos de púas,
    2 bisagras industriales de 180° (abrazadera al poste con perno macizo + abrazadera al montante con barril). Cierre: barra
    de caída en la hoja izquierda (con receptáculo de tubo en dado de concreto al centro), horquilla con seguro en la derecha
    y cadena de 6 mm con candado laminado (cerrada: abraza ambos montantes; abierta: cuelga de la hoja derecha).
    fabric="lite": MB normal de una sola malla sin instancias (tela y púas ligeras como en fence_run, herrajes ligeros).
    base: "footing" (dados en tierra) o "curb" (postes en guarnición).
    fence_lift: cuánto más alta está la base de la cerca vecina que el piso del portón (p. ej. 0,18 si la cerca va sobre
    guarnición y el portón sobre el arroyo): sube la copa del larguero, la barra de tensión y el brazo de púas de los postes
    para que casen con fence_run(..., end_posts=(..., None)) colocado a +fence_lift; las hojas quedan al piso del portón."""
    r = rng(seed)
    lite_fab = fabric == "lite"
    hq = lite_fab and lite_hq                         # lite_hq: una malla, alambre de 12 lados soft y herrajes completos
    lite = lite_fab and not hq
    mb = TelMB()
    mb.lite = lite_fab
    mb.lite_hq = hq
    mb.lite_sides = 12 if hq else lite_sides
    mb.smooth_default = 30.0 if lite_fab else 65.0
    z_b, n, z_top, zr, zp, zt = fence_levels(h)
    Xl, Xr = -(w / 2 + R_GATEPOST), w / 2 + R_GATEPOST
    for X, sd, fs in ((Xl, -1, fence_sides[0]), (Xr, 1, fence_sides[1])):
        fl = fence_lift
        _terminal(mb, X, sd, R_GATEPOST, z_b + fl, z_top + fl, zr + fl, zt + fl, x_brace=None, fabric=fs and fabric != "none", rail=fs,
                  foot=0.27, lite=lite, base=base)
    z_lb, z_lt = 0.11, zr
    n_fab = int((z_lt - z_lb - 0.012) / CL_D)
    L = w / 2 - 0.032 - 0.025 - R_GFRAME              # perno -> eje del montante libre
    zh = (0.28, z_lt - 0.22)
    for side, X, dirx, ang, latch in ((0, Xl, 1, open_deg[0], "rod"), (1, Xr, -1, open_deg[1], "fork")):
        xpin = X + dirx * (R_GATEPOST + 0.032)
        Mleaf = _T(xpin, 0, 0) @ _Rz(dirx * float(ang))
        lf = TelMB()
        lf.lite = lite_fab
        lf.lite_hq = hq
        lf.lite_sides = 12 if hq else lite_sides
        lf.lite_twist = False
        _leaf(lf, dirx, L, z_lb, z_lt, n_fab, latch=latch, rod_up=abs(float(ang)) > 1e-3)
        for z in zh:                                  # bisagras: mitad de la hoja (gira con ella) y mitad del poste
            lf.add_inst("hingeleaf", hinge_leaf_part, _T(0, 0, z) @ _Rz(0 if dirx > 0 else 180))   # noqa
            mb.add_inst("hingepost", hinge_post_part, _T(xpin, 0, z) @ _Rz(0 if dirx > 0 else 180))
        mb.join(lf, Mleaf)
    # receptáculo de la barra de caída (tubo en dado de concreto) al centro, del lado de la hoja izquierda cerrada
    xr = Xl + R_GATEPOST + 0.032 + L - 0.002
    yr = R_GFRAME + 0.0135
    footing(mb, xr, yr, 0.016, 0.11, crown=0.02)
    lathe(mb, [(0.0115, -0.05), (0.0115, 0.026), (0.0135, 0.026), (0.0135, 0.02), (0.0155, 0.018), (0.0155, -0.03)], seg=SEG,
          mat="galvanized", M=_T(xr, yr, 0), caps=False)
    lathe(mb, [(0.0, -0.03), (0.0115, -0.03)], seg=SEG, mat="cable", M=_T(xr, yr, 0), caps=False)
    # cadena y candado
    xa_ = Xl + R_GATEPOST + 0.032 + L
    xb_ = Xr - R_GATEPOST - 0.032 - L
    zc = 1.17
    Rc = R_GFRAME + 0.0045
    if abs(open_deg[0]) < 1e-3 and abs(open_deg[1]) < 1e-3:
        pts = []
        for (cx, a0) in ((xb_, -PI / 2), (xa_, PI / 2)):
            for k in range(9):
                a = a0 + PI * k / 8
                pts.append((cx + Rc * math.cos(a), Rc * math.sin(a), zc - 0.006 * math.sin(a) ** 2))
        _chain(mb, pts, closed=True)
        pl = Vector(((xa_ + xb_) / 2, -Rc - 0.006, zc - 0.006))
        padlock(mb, _T(pl.x, pl.y - 0.004, pl.z + 0.004) @ _Rz(float(r.uniform(-12, 12))), lite=lite)
        _chain(mb, [(pl.x + 0.01, pl.y - 0.004, zc - 0.03), (pl.x + 0.02, pl.y - 0.02, zc - 0.18)])
    else:
        Mr = _T(Xr - R_GATEPOST - 0.032, 0, 0) @ _Rz(-float(open_deg[1]))
        cx = -L
        pts = [(cx + Rc * math.cos(a), Rc * math.sin(a), zc) for a in [PI / 2 + PI * k / 8 for k in range(9)]]
        pts += [(cx - 0.02, -Rc - 0.03, zc - 0.12), (cx - 0.035, -Rc - 0.035, zc - 0.33)]
        _chain(mb, pts, M=Mr)
        padlock(mb, Mr @ _T(cx - 0.035, -Rc - 0.035, zc - 0.33), lite=lite)
    if fabric == "join":
        mb.realize()
    if lite_fab:
        out = MB()
        out.join(mb)
        return out
    return mb


# ========================================================================================================= ice bridge
def anchor_base(mb, x, y, plate=0.30, t=0.019, pier_r=0.23, pier_h=0.15, R_post=0.0445, bolt_off=0.11, grout=0.025, seed=0):
    """Dado de concreto redondo con chaflán, lecho de grout, placa base cuadrada con 4 anclas (tuerca de nivelación abajo,
    arandela + tuerca + rosca arriba) y 4 cartelas soldadas al poste. Devuelve la z de la cara superior de la placa."""
    lathe(mb, [(pier_r + 0.004, -0.05), (pier_r, 0.0), (pier_r, pier_h - 0.015), (pier_r - 0.015, pier_h), (0.0, pier_h)], seg=SEG,
          mat="concrete", M=_T(x, y, 0), caps=False)
    zg = pier_h + grout
    hp = plate / 2 + 0.012                             # lecho de grout que asoma bajo la placa con talud
    mb.plate([(px, py) for (px, py) in rr_pts(plate + 0.03, plate + 0.03, 0.02, n=2)], grout * 0.4, "concrete", m=_T(x, y, pier_h))
    skin(mb, [[(px, py, pier_h + grout * 0.4) for (px, py) in rr_pts(plate + 0.03, plate + 0.03, 0.02, n=2)],
              [(px, py, zg) for (px, py) in rr_pts(plate + 0.004, plate + 0.004, 0.012, n=2)]], "concrete", M=_T(x, y, 0), cap0=False)
    _box(mb, (x - plate / 2, y - plate / 2, zg), (x + plate / 2, y + plate / 2, zg + t), "galvanized", bevel=0.003, seg=2)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = x + sx * bolt_off, y + sy * bolt_off
            stud(mb, _T(px, py, zg + t), d=0.019, proud=0.032, mat="galvanized", seg=16)
    for k in range(4):                                 # cartelas
        a = PI / 4 + PI / 2 * k
        M = _T(x, y, zg + t) @ _Rz(math.degrees(a))
        mb.plate([(R_post, 0.0), (R_post + 0.075, 0.0), (R_post + 0.075, 0.012), (R_post + 0.006, 0.11), (R_post, 0.11)], 0.008,
                 "galvanized", m=M @ _T(0, 0.004, 0) @ _Rx(90))
    return zg + t


def ice_bridge(L=5.5, h=2.6, w=0.51, n_posts=2, n_cables=16, seed=0):
    """Puente de cables (ice bridge / waveguide bridge) de x = 0 a x = L, centrado en y = 0; h = cara superior de los
    largueros (origen: piso). Tipo escalera galvanizado (catálogos CommScope WB-CY212 / Andrew: 24" × 12', postes de 3-1/2"):
    dos canales C de 3" con patines hacia afuera, peldaños de canal 38 × 19 cada 30 cm soldados, empalmes atornillados cada
    3,66 m, postes de 3-1/2" OD sobre placa base con anclas y cartelas en dado de concreto, brazo transversal de canal de 3"
    con abrazaderas. Cables: n_cables (todos negros salvo 2 de fibra amarillos) de ~25 mm y 12 mm acostados en una capa,
    amarrados con fleje inoxidable y hebilla cada ~0,9 m; en x = 0 suben hacia la torre (radio de curvatura 0,3 m, hasta
    h + 0,8) y en x = L siguen 0,3 m rectos hacia el puerto de entrada de la caseta."""
    r = rng(seed)
    mb = MB()
    ch_h, ch_w, ch_t = 0.0762, 0.0358, 0.0043          # C 3" × 4.1 lb/ft
    yw = w / 2 - ch_w                                    # cara exterior del alma
    z_c = h - ch_h / 2
    nsec = max(1, int(math.ceil(L / 3.66 - 1e-6)))
    cuts = [L * i / nsec for i in range(nsec + 1)]
    for sy in (-1, 1):
        for i in range(nsec):
            x0 = cuts[i] + (0.002 if i else 0.0)
            x1 = cuts[i + 1] - (0.002 if i < nsec - 1 else 0.0)
            chan(mb, (x0, sy * yw, z_c), (x1, sy * yw, z_c), ch_w, ch_h, ch_t, up=(0, 0, 1), open_dir=sy)
    # empalmes: placa de 300 × 60 × 6 dentro del canal, 4 pernos con tuerca
    for xc in cuts[1:-1]:
        for sy in (-1, 1):
            yp = sy * (yw + ch_t)
            _box(mb, (xc - 0.15, min(yp, yp + sy * 0.006), z_c - 0.03), (xc + 0.15, max(yp, yp + sy * 0.006), z_c + 0.03), "galvanized",
                   bevel=0.0015, seg=1)
            for dx in (-0.11, -0.05, 0.05, 0.11):
                bolt(mb, _T(xc + dx, yp + sy * 0.006, z_c) @ _Rx(-90 * sy), d=0.0095, mat="galvanized", seg=24)
    # peldaños: canal 38 × 19 boca abajo cada 30 cm
    yi = yw - ch_t
    nr = int(L / 0.3)
    rung_xs = [L * (k + 0.5) / nr for k in range(nr)]
    z_rung = h - ch_h + 0.0095 + 0.004
    for x in rung_xs:
        sweep_frame(mb, [(-0.019, 0.0), (0.019, 0.0), (0.019, -0.019), (0.0165, -0.019), (0.0165, -0.0025), (-0.0165, -0.0025),
                         (-0.0165, -0.019), (-0.019, -0.019)], [(x, -yi, z_rung + 0.0095), (x, yi, z_rung + 0.0095)], "galvanized",
                    up=(0, 0, 1))
    z_bed = z_rung + 0.0095
    # postes, placas base y brazos transversales
    if n_posts == 1:
        pxs = [L / 2]
    else:
        pxs = [0.45 + (L - 0.9) * k / (n_posts - 1) for k in range(n_posts)]
    Rp = 3.5 * IN / 2
    for k, px in enumerate(pxs):
        zb = anchor_base(mb, px, 0.0, R_post=Rp, seed=seed * 7 + k)
        z_arm = h - ch_h - 0.0762 / 2
        pipe(mb, (px, 0, zb - 0.002), (px, 0, z_arm - 0.0762 / 2 - 0.012), Rp, caps=False)
        _box(mb, (px - 0.075, -0.075, z_arm - 0.0762 / 2 - 0.012), (px + 0.075, 0.075, z_arm - 0.0762 / 2), "galvanized", bevel=0.002,
               seg=1)
        ring(mb, _T(px, 0, z_arm - 0.0762 / 2 - 0.0135), Rp + 0.001, 0.003, n=SEG, seg=4)
        ring(mb, _T(px, 0, zb + 0.0015), Rp + 0.001, 0.003, n=SEG, seg=4)
        aw = w / 2 + 0.12
        chan(mb, (px + ch_w / 2, -aw, z_arm), (px + ch_w / 2, aw, z_arm), ch_w, 0.0762, ch_t, up=(0, 0, 1), open_dir=-1)
        for yy in (-0.055, -0.025, 0.025, 0.055):          # pernos placa-brazo (cabeza abajo de la placa, tuerca dentro del canal)
            bolt(mb, _T(px - 0.004, yy, z_arm - 0.0381 - 0.012) @ _Rx(180), d=0.0127, mat="galvanized", seg=24)
            hexnut(mb, _T(px - 0.004, yy, z_arm - 0.0381 + ch_t), s=0.019, h=0.011, mat="galvanized")
        for sy in (-1, 1):                               # abrazaderas de ángulo que fijan cada larguero al brazo
            yc = sy * (yw + ch_w + 0.004)
            _box(mb, (px - 0.05, yc - 0.002, z_arm + 0.0381), (px + 0.05, yc + 0.002, z_arm + 0.0381 + 0.05), "galvanized", bevel=0.001,
                   seg=1)
            _box(mb, (px - 0.05, min(yc, yc + sy * 0.04), z_arm + 0.0381), (px + 0.05, max(yc, yc + sy * 0.04), z_arm + 0.0381 + 0.005),
                   "galvanized", bevel=0.001, seg=1)
            bolt(mb, _T(px, yc + sy * 0.002, z_arm + 0.0381 + 0.03) @ _Rx(-90 * sy), d=0.0095, mat="galvanized", seg=24)
            bolt(mb, _T(px, yc + sy * 0.025, z_arm + 0.0381 + 0.005), d=0.0095, mat="galvanized", seg=24)
    # cables: capa de negros (25 mm) + 2 amarillos de fibra (12 mm) encima
    nb_ = max(0, n_cables - 2)
    ny = min(2, n_cables)
    rb, ry = 0.0125, 0.006
    inner = 2 * (yi - 0.004)
    pitch = min(2 * rb + 0.003, inner / max(nb_, 1))
    y0 = -pitch * (nb_ - 1) / 2
    straps = [x for x in rung_xs[2::4]]
    cab = []
    for i in range(nb_):
        cab.append((y0 + pitch * i, z_bed + rb, rb, "cable"))
    for j in range(ny):
        yy = y0 + pitch * (0.5 + j * 1.0) + pitch * 2
        cab.append((yy, z_bed + 2 * rb + ry - 0.0015, ry, "paint_yellow"))
    z_rise = h + 0.8
    for i, (yc, zc, rc, mat) in enumerate(cab):
        yel = mat != "cable"                           # los de fibra van encima: suben por fuera con radio mayor
        xr = -0.22 - (0.06 if yel else 0.0)
        path = [(xr, yc, z_rise), (xr, yc, zc)]
        for xm in (L * 0.3, L * 0.62):
            path.append((xm + float(r.uniform(-0.2, 0.2)), yc + float(r.uniform(-0.0012, 0.0012)), zc))
        path.append((L + 0.3, yc, zc))
        wire(mb, path, rc, mat=mat, seg=13, bend=0.36 if yel else 0.32, nseg=6)
    # flejes inoxidables con hebilla que abrazan la capa de cables y el peldaño
    zt_layer = z_bed + 2 * rb
    for sx in straps:
        pts = [(sx, -yi + 0.006, z_rung - 0.004), (sx, -yi + 0.006, z_bed + 0.002)]
        top = []
        for i in range(nb_):
            yc = y0 + pitch * i
            top.append((sx, yc, z_bed + 2 * rb + 0.0008))
        top = sorted(top, key=lambda p: p[1])
        pts += top + [(sx, yi - 0.006, z_bed + 0.002), (sx, yi - 0.006, z_rung - 0.004)]
        sweep_frame(mb, [(-0.0006, -0.0064), (0.0006, -0.0064), (0.0006, 0.0064), (-0.0006, 0.0064)], _dedupe(pts), "steel",
                    up=(1, 0, 0))
        _box(mb, (sx - 0.009, yi - 0.012, z_bed + 0.004), (sx + 0.009, yi - 0.0045, z_bed + 0.02), "steel", bevel=0.0015, seg=1)
    return mb


# ================================================================================================== gabinete exterior
def _MF(x, y, z, face="front"):
    """Marco de una cara: XY local sobre la cara, +Z local hacia afuera. face: front (-Y), back (+Y), right (+X), left (-X)."""
    rot = {"front": _Rx(90), "back": _Rz(180) @ _Rx(90), "right": _Rz(90) @ _Rx(90), "left": _Rz(-90) @ _Rx(90)}[face]
    return _T(x, y, z) @ rot


def _louvers(mb, M, n, w, pitch=0.026, mat="sign_white"):
    """Rejilla de persianas troqueladas: n capuchas abombadas (sobresalen 6,5 mm) de ancho w con su ranura oscura debajo.
    M: centro de la rejilla sobre la cara (XY local, +Z afuera)."""
    for k in range(n):
        y = (k - (n - 1) / 2) * pitch
        slab(mb, M @ _T(0, y, -0.0005), w, 0.015, 0.007, rc=0.0065, re=0.0035, mat=mat, nc=2, ne=1, re0=0.0, cap0=False)
        _box(mb, (-w / 2 + 0.006, y - 0.0098, -0.0012), (w / 2 - 0.006, y - 0.0066, 0.0016), "cable", bevel=0.0, m=M)


def _cab_handle(mb, M):
    """Manija giratoria con cerradura de 3 puntos: escudo embutido, palanca abatida y cilindro de llave. M: cara de la puerta."""
    slab(mb, M @ _T(0, 0, -0.0005), 0.042, 0.17, 0.006, rc=0.008, re=0.002, mat="cable", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, M @ _T(0, -0.012, 0.0055), 0.028, 0.13, 0.009, rc=0.008, re=0.003, mat="steel", nc=3, ne=2, re0=0.0, cap0=False)
    lathe(mb, [(0.0092, 0.0055), (0.0092, 0.008), (0.008, 0.0105), (0.0, 0.011)], seg=SEG, mat="steel", M=M @ _T(0, 0.062, 0),
          caps=False)
    _box(mb, (-0.0007, 0.057, 0.0095), (0.0007, 0.067, 0.0113), "cable", bevel=0.0, m=M)


def _pin_hinge(mb, M, h=0.08, r=0.0065):
    """Bisagra exterior de pasador: dos nudillos de 24 lados con hoja atornillada. M: eje vertical del pasador."""
    for z0, z1 in ((-h / 2, -0.002), (0.002, h / 2)):
        lathe(mb, [(r * 0.85, z0), (r, z0 + 0.0012), (r, z1 - 0.0012), (r * 0.85, z1)], seg=24, mat="steel", M=M, caps=True)
    lathe(mb, [(r * 0.55, h / 2), (r * 0.55, h / 2 + 0.003), (0.0, h / 2 + 0.0042)], seg=16, mat="steel", M=M, caps=False)
    _box(mb, (-0.0015, 0.0, -h / 2 + 0.004), (0.0015, 0.03, h / 2 - 0.004), "steel", bevel=0.0008, seg=1, m=M @ _Rz(-20))


def _cab_shell(mb, W, D, z0, H, tw=0.03, rc=0.01, mat="sign_white"):
    """Cuerpo del gabinete abierto al frente: lámina doble con aislante (pared de `tw`), un solo sólido cerrado: cara exterior
    con aristas redondeadas, canto del vano (marco de la puerta) redondeado y caras interiores pintadas."""
    zc = z0 + H / 2

    def ring(y, ins):
        return [(x, y, zc + z) for (x, z) in rr_pts(W - 2 * ins, H - 2 * ins, max(rc - ins, 0.002), 3)]
    loops = [ring(D / 2, 0.004), ring(D / 2 - 0.0012, 0.0012), ring(D / 2 - 0.004, 0.0), ring(-D / 2 + 0.004, 0.0),
             ring(-D / 2 + 0.0012, 0.0012), ring(-D / 2, 0.004), ring(-D / 2, tw - 0.004), ring(-D / 2 + 0.004, tw),
             ring(D / 2 - tw, tw)]
    skin(mb, loops, mat, cap0=True, cap1=True)


def _vrla(mb, M, r):
    """Batería VRLA de 12 V 100 Ah de bornes frontales (395 × 110 × 286 mm, tipo Narada 12NDT100 / Leoch FT): caja de ABS
    gris con tapa sellada, asa embutida, bornes M8 al frente con tapas roja y negra, válvulas, etiqueta. M: centro inferior de
    la cara frontal; el cuerpo crece hacia +Y."""
    w, d, h = 0.108, 0.395, 0.286
    slab(mb, M @ _T(0, d / 2, 0), w, d, h - 0.012, rc=0.006, re=0.003, mat="plastic", nc=2, ne=1)
    slab(mb, M @ _T(0, d / 2, h - 0.013), w + 0.002, d + 0.002, 0.013, rc=0.007, re=0.003, mat="plastic", nc=2, ne=1)   # tapa
    Mf = M @ _Rx(90)                                  # cara frontal: XY local (x, z), +Z hacia -Y
    for k, (x, cap) in enumerate(((-0.03, "sign_red"), (0.03, "cable"))):
        _box(mb, (x - 0.012, h - 0.075, -0.0005), (x + 0.012, h - 0.035, 0.012), "plastic", bevel=0.002, seg=1, m=Mf)
        lathe(mb, [(0.0078, 0.012), (0.0078, 0.026), (0.0068, 0.030), (0.0, 0.031)], seg=24, mat="copper",
              M=Mf @ _T(x, h - 0.055, 0))
        lathe(mb, [(0.0105, 0.016), (0.0105, 0.036), (0.0090, 0.040), (0.0, 0.041)], seg=24, mat=cap,
              M=Mf @ _T(x, h - 0.055, 0))
    _box(mb, (-0.045, 0.06, -0.0004), (0.045, 0.15, 0.0003), "paper", bevel=0.0, m=Mf)
    for k in range(3):
        _box(mb, (-0.038, 0.13 - k * 0.022, 0.0003), (0.038 - 0.012 * (k % 2), 0.136 - k * 0.022, 0.0006), "cable", bevel=0.0, m=Mf)
    _box(mb, (-0.035, 0.02, -0.0004), (0.035, 0.032, 0.006), "plastic", bevel=0.002, seg=1, m=Mf)    # asa embutida


def _bat_shelf(mb, M, y0, z, n=4, seed=0, dest=None):
    """Repisa de baterías de 19" (charola de lámina de 2 mm con ceja y orejas atornilladas a los rieles) con n baterías VRLA
    de bornes frontales en serie (puentes de cobre aislados) y cables a la planta. Devuelve la altura que ocupa."""
    r = rng(seed)
    _box(mb, (-0.2405, y0 - 0.002, z), (-0.2165, y0, z + 0.044), "galvanized", bevel=0.0006, seg=1, m=M)
    _box(mb, (0.2165, y0 - 0.002, z), (0.2405, y0, z + 0.044), "galvanized", bevel=0.0006, seg=1, m=M)
    _box(mb, (-0.222, y0 - 0.002, z), (0.222, y0 + 0.43, z + 0.003), "galvanized", bevel=0.0008, seg=1, m=M)
    _box(mb, (-0.222, y0 - 0.002, z), (0.222, y0 + 0.0005, z + 0.025), "galvanized", bevel=0.0008, seg=1, m=M)
    for sx in (-1, 1):
        _box(mb, (sx * 0.222 - (0.002 if sx > 0 else 0.0), y0, z), (sx * 0.222 + (0.0 if sx < 0 else 0.0) + (0.002 if sx < 0 else 0.0),
             y0 + 0.43, z + 0.04), "galvanized", bevel=0.0006, seg=1, m=M)
    xs = [-0.165 + 0.11 * k for k in range(n)]
    for x in xs:
        _vrla(mb, M @ _T(x, y0 - 0.0005 + 0.003, z + 0.003), r)
    zt = z + 0.003 + 0.286 - 0.055
    for k in range(n - 1):                            # puentes de cobre aislados (+ de una con - de la siguiente)
        a = Vector((xs[k] + 0.03, y0 - 0.031, zt))
        b = Vector((xs[k + 1] - 0.03, y0 - 0.031, zt))
        rtube(mb, tuple(M @ a), tuple(M @ b), 0.022, 0.006, "sign_red" if k % 2 else "cable", up=tuple(M.to_3x3() @ Vector((0, -1, 0))),
              r=0.002)
    for (x, mat) in ((xs[0] - 0.03, "sign_red"), (xs[-1] + 0.03, "cable")):   # salidas (35 mm²) por el costado, por fuera del riel
        p0 = M @ Vector((x, y0 - 0.031, zt))
        side = -1.0 if x < 0 else 1.0
        pts = [tuple(p0), tuple(M @ Vector((x, y0 - 0.06, zt + 0.02))), tuple(M @ Vector((side * 0.255, y0 - 0.04, zt + 0.05)))]
        if dest is not None and dest[0] == "up":         # sube a la distribución de CD y entra por el costado de su chasis
            zd = dest[1]
            pts += [tuple(M @ Vector((side * 0.262, y0 - 0.03, zd - 0.05))), tuple(M @ Vector((side * 0.262, y0 + 0.04, zd))),
                    tuple(M @ Vector((side * 0.20, y0 + 0.10, zd)))]
        else:                                             # baja al piso y sale por la placa de prensaestopas
            zd = dest[1] if dest is not None else z - 0.05
            pts += [tuple(M @ Vector((side * 0.262, y0 - 0.03, zd + 0.10))), tuple(M @ Vector((side * 0.255, y0 + 0.20, zd + 0.03))),
                    tuple(M @ Vector((side * 0.24, y0 + 0.28, zd - 0.02)))]
        wire(mb, pts, 0.0065, mat=mat, bend=0.04, seg=16, nseg=4)
    return 0.30


def _din_panel(mb, M, y0, z, nU=4, seed=0):
    """Tablero de distribución de CA de 19" (nU): tapa frontal con ventana por donde asoman 8 interruptores termomagnéticos
    modulares de 18 mm (alguno abajo) montados en riel DIN sobre placa trasera, peine de barra, etiquetas y tapa de
    policarbonato abisagrada levantada."""
    r = rng(seed)
    h = nU * U - 0.0008
    zc = z + h / 2
    wz = 0.024                                         # media altura de la ventana
    for (za, zb_) in ((z, zc - wz), (zc + wz, z + h)):
        _box(mb, (-0.2405, y0 - 0.002, za), (0.2405, y0, zb_), "sign_white", bevel=0.0006, seg=1, m=M)
    for (xa, xb) in ((-0.2405, -0.152), (0.152, 0.2405)):
        _box(mb, (xa, y0 - 0.002, zc - wz), (xb, y0, zc + wz), "sign_white", bevel=0.0006, seg=1, m=M)
    _box(mb, (-0.16, y0 + 0.07, z + 0.01), (0.16, y0 + 0.073, z + h - 0.01), "galvanized", bevel=0.0006, seg=1, m=M)   # placa trasera
    for sx in (-1, 1):                                # ménsulas de la placa a la tapa
        _box(mb, (sx * 0.165 - 0.0015, y0, z + 0.01), (sx * 0.165 + 0.0015, y0 + 0.073, z + h - 0.01), "galvanized", bevel=0.0005,
             seg=1, m=M)
    _box(mb, (-0.15, y0 + 0.0625, zc - 0.0175), (0.15, y0 + 0.07, zc + 0.0175), "galvanized", bevel=0.0006, seg=1, m=M)  # riel DIN
    for k in range(8):
        x = -0.126 + k * 0.036
        _box(mb, (x - 0.0088, y0 + 0.006, zc - 0.045), (x + 0.0088, y0 + 0.0625, zc + 0.045), "plastic", bevel=0.0012, seg=1, m=M)
        _box(mb, (x - 0.0085, y0 - 0.008, zc - 0.0215), (x + 0.0085, y0 + 0.006, zc + 0.0215), "plastic", bevel=0.0012, seg=1, m=M)
        dn = r.random() < 0.15
        _box(mb, (x - 0.003, y0 - 0.020, zc + (-0.012 if dn else 0.002)), (x + 0.003, y0 - 0.008, zc + (-0.002 if dn else 0.012)),
             "cable" if k else "sign_red", bevel=0.001, seg=1, m=M)
        _box(mb, (x - 0.008, y0 - 0.0085, zc - 0.019), (x + 0.008, y0 - 0.008, zc - 0.013), "paper", bevel=0.0, m=M)
    _box(mb, (-0.14, y0 + 0.02, zc + 0.045), (0.14, y0 + 0.026, zc + 0.052), "copper", bevel=0.0008, seg=1, m=M)       # peine
    Mh = M @ _T(0, y0 - 0.006, zc + wz + 0.004) @ _Rx(10)        # tapa levantada sobre la ventana
    _box(mb, (-0.15, -0.0015, 0.0), (0.15, 0.0015, 0.07), "glass", bevel=0.0008, seg=1, m=Mh)
    for sx in (-1, 1):
        mb.cyl(tuple(M @ Vector((sx * 0.13, y0 - 0.006, zc + wz + 0.004))), tuple(M @ Vector((sx * 0.15, y0 - 0.006, zc + wz + 0.004))),
               0.003, seg=16, mat="plastic")


def _door_inner(mb, dw, dh, yin, zb, kind):
    """Cara interior de la puerta (coordenadas de puerta cerrada, cara interior en y = yin, mirando a +Y): junta de bulbo
    perimetral, bastidor de canal omega de refuerzo, varillas del cierre de 3 puntos con guías y rodillos, bolsa de
    documentos y, en 'telecom', el lado interior (evaporador) del aire acondicionado de puerta."""
    Mi = _T(0, yin, zb) @ _Rx(-90)                   # XY local sobre la cara interior (x, z), +Z hacia +Y
    rrframe(mb, Mi @ _T(0, -dh / 2, 0), (0, 0, dw - 0.02, dh - 0.02, 0.012), (0, 0, dw - 0.05, dh - 0.05, 0.004), 0.009,
            re_o=0.004, re_i=0.004, n=3, ne=2, mat="rubber")
    for x in (-dw / 2 + 0.09, dw / 2 - 0.14):        # omegas verticales
        _box(mb, (x - 0.02, yin, zb + 0.06), (x + 0.02, yin + 0.0015, zb + dh - 0.06), "sign_white", bevel=0.0006, seg=1)
        _box(mb, (x - 0.012, yin, zb + 0.06), (x + 0.012, yin + 0.022, zb + dh - 0.06), "sign_white", bevel=0.002, seg=1)
    for z in (zb + 0.35, zb + dh - 0.35):            # omega horizontal
        _box(mb, (-dw / 2 + 0.11, yin, z - 0.012), (dw / 2 - 0.16, yin + 0.022, z + 0.012), "sign_white", bevel=0.002, seg=1)
    xr = dw / 2 - 0.075                               # varillas del cierre (de la manija hacia arriba y abajo) con guías
    zh = zb + dh * 0.5
    _box(mb, (xr - 0.035, yin, zh - 0.06), (xr + 0.035, yin + 0.03, zh + 0.06), "steel", bevel=0.004, seg=2)
    for (za, zz) in ((zh + 0.06, zb + dh - 0.03), (zh - 0.06, zb + 0.03)):
        mb.cyl((xr, yin + 0.02, za), (xr, yin + 0.02, zz), 0.0045, seg=16, mat="galvanized")
        mb.cyl((xr - 0.006, yin + 0.02, zz), (xr + 0.006, yin + 0.02, zz), 0.008, seg=24, mat="plastic")
        for zg in (za + (zz - za) * 0.35, za + (zz - za) * 0.75):
            pts = [(xr - 0.012, yin, zg), (xr - 0.012, yin + 0.028, zg), (xr + 0.012, yin + 0.028, zg), (xr + 0.012, yin, zg)]
            sweep_frame(mb, [(-0.0012, -0.008), (0.0012, -0.008), (0.0012, 0.008), (-0.0012, 0.008)], fillet(pts, 0.006, 3),
                        "galvanized", up=(0, 0, 1))
    if kind == "telecom":                             # evaporador del A/C de puerta
        Ma = _T(-0.03, yin, zb + dh * 0.5) @ _Rx(-90)
        slab(mb, Ma, 0.46, 0.86, 0.12, rc=0.018, re=0.008, mat="sign_white", nc=3, ne=2, re0=0.0, cap0=False)
        louver_grille(mb, Ma @ _T(0, 0.26, 0.12), 0.38, 0.22, 9, mat="sign_white", back_mat="cable")
        louver_grille(mb, Ma @ _T(0, -0.25, 0.12), 0.38, 0.26, 10, mat="sign_white", back_mat="cable")
    else:                                             # bolsa de documentos
        Mp = _T(-0.05, yin, zb + 0.55) @ _Rx(-90)
        _box(mb, (-0.13, -0.11, 0.0), (0.13, 0.11, 0.004), "plastic", bevel=0.0015, seg=1, m=Mp)
        _box(mb, (-0.12, -0.10, 0.004), (0.12, 0.06, 0.016), "plastic", bevel=0.003, seg=2, m=Mp)
        _box(mb, (-0.105, -0.05, 0.016), (0.07, 0.10, 0.0175), "paper", bevel=0.0, m=Mp @ _Rx(-6))


def _cab_interior(mb, kind, W, D, z0, H, tw, seed=0):
    """Equipo dentro del gabinete abierto: rieles de 19" EIA-310, equipo según `kind`, barra de tierra con conductores,
    placa de entrada de cables con prensaestopas abajo, haz de cables por el costado con cinchos, termostato y lámpara."""
    r = rng(seed)
    y0 = -D / 2 + (0.17 if kind == "telecom" else 0.09)     # cara de los rieles (el A/C de puerta necesita fondo)
    zb = z0 + tw + 0.045
    nU = int((H - 2 * tw - 0.09) / U)
    M = Matrix()
    for sx in (-1, 1):
        _rail19(mb, M, sx, y0, zb, zb + nU * U, mat="galvanized")
        _box(mb, (sx * 0.2425 - (0.0 if sx > 0 else 0.01) + (0.0 if sx < 0 else 0.0), y0 + 0.018, zb - 0.004),
             (sx * 0.2425 + (0.01 if sx > 0 else 0.0), y0 + 0.022, zb + nU * U + 0.004), "galvanized", bevel=0.0005, seg=1)
        for zz in (zb + 0.02, zb + nU * U - 0.02):   # ménsulas de los rieles a la pared lateral
            xa_, xb_ = sx * 0.2445, sx * (W / 2 - tw)
            _box(mb, (min(xa_, xb_), y0 + 0.004, zz - 0.02), (max(xa_, xb_), y0 + 0.022, zz + 0.02), "galvanized", bevel=0.0008, seg=1)
    u = 0
    if kind == "power":                               # las baterías suben a la distribución de CD (U 15-16)
        h = _bat_shelf(mb, M, y0, zb, seed=seed + 1, dest=("up", zb + 15.6 * U))
        u += 7
        _bat_shelf(mb, M, y0, zb + u * U, seed=seed + 2, dest=("up", zb + 16.4 * U))
        u += 7
        layout = ["cm", "dcd", "rect", "rect", "b1"]
    elif kind == "battery":                           # las baterías bajan al piso y salen al gabinete de energía
        for k in range(4):
            if u + 7 > nU:
                break
            _bat_shelf(mb, M, y0, zb + u * U, seed=seed + k, dest=("down", z0 + tw))
            u += 7
        layout = []
    else:
        layout = ["b2", "bbu", "cm", "rt", "b1", "sw", "cm", "pp", "odf", "odf", "brush"]
    for k, key in enumerate(layout):
        it = _eq(key, seed * 13 + k)
        if u + it[1] > nU:
            break
        mb.join(it[0], _T(0, y0, zb + u * U))
        u += it[1]
    if kind == "power" and u + 4 <= nU:
        _din_panel(mb, M, y0, zb + u * U, 4, seed + 5)
        u += 4
    while u + 2 <= nU:
        mb.join(eq_blank(2)[0], _T(0, y0, zb + u * U))
        u += 2
    # barra de tierra al fondo, abajo, con conductores verdes a los rieles
    yb = D / 2 - tw
    _box(mb, (-0.15, yb - 0.035, z0 + tw + 0.03), (0.15, yb - 0.029, z0 + tw + 0.06), "copper", bevel=0.0012, seg=1)
    for sx in (-1, 1):
        lathe(mb, [(0.011, 0.0), (0.009, 0.008), (0.009, 0.029)], seg=24, mat="plastic", M=_T(sx * 0.12, yb, z0 + tw + 0.045) @ _Rx(90),
              caps=False)
        wire(mb, [(sx * 0.09, yb - 0.035, z0 + tw + 0.05), (sx * 0.09, yb - 0.08, z0 + tw + 0.07), (sx * 0.2, y0 + 0.2, z0 + tw + 0.06),
                  (sx * 0.2445, y0 + 0.012, zb + 0.06)], 0.0035, mat="sign_green", bend=0.04, seg=12, nseg=4)
    # entrada de cables por el piso (placa con prensaestopas) y haz por el costado izquierdo, con cinchos
    zf = z0 + tw
    _box(mb, (-0.2, yb - 0.16, zf), (0.0, yb - 0.04, zf + 0.004), "galvanized", bevel=0.0008, seg=1)
    # el haz termina dentro del equipo al que alimenta (tablero de CA en 'power', BBU en 'telecom'), entrando por su costado
    z_h = zb + (23.5 if kind == "power" else 2.5 if kind == "telecom" else 5.0) * U
    for k, (gx, rc) in enumerate(((-0.17, 0.011), (-0.115, 0.014), (-0.06, 0.009), (-0.025, 0.0065))):
        gy = yb - 0.1
        lathe(mb, [(rc + 0.008, zf + 0.004), (rc + 0.008, zf + 0.014), (rc + 0.005, zf + 0.018), (rc + 0.005, zf + 0.028),
                   (rc + 0.0008, zf + 0.034)], seg=24, mat="plastic", M=_T(gx, gy, 0), caps=False)
        if kind == "battery":                         # el de baterías no lleva haz: sus cables salen por el piso
            continue
        xs_ = -W / 2 + tw + 0.03 + 0.022 * k
        wire(mb, [(gx, gy, zf + 0.02), (gx, gy, zf + 0.09), (xs_, y0 + 0.11, zf + 0.25), (xs_, y0 + 0.11, z_h - 0.06 - 0.015 * k),
                  (-0.205, y0 + 0.09, z_h - 0.015 * k), (-0.15, y0 + 0.07, z_h - 0.015 * k)], rc, mat="cable", bend=0.05, seg=16, nseg=5)
    for zt in ([] if kind == "battery" else [zf + 0.35 + 0.3 * k for k in range(int((z_h - zf - 0.45) / 0.3))]):
        pts = [(-W / 2 + tw + 0.01, y0 + 0.08, zt)]
        for a in range(9):
            t_ = a / 8.0
            pts.append((-W / 2 + tw + 0.02 + 0.08 * math.sin(PI * t_), y0 + 0.11 - 0.035 * math.cos(PI * t_), zt))
        pts.append((-W / 2 + tw + 0.01, y0 + 0.14, zt))
        sweep_frame(mb, [(-0.0006, -0.0018), (0.0006, -0.0018), (0.0006, 0.0018), (-0.0006, 0.0018)], pts, "cable", up=(0, 0, 1))
    # termostato y lámpara LED bajo el techo
    zt = z0 + H - tw
    _box(mb, (0.12, yb - 0.04, zt - 0.09), (0.2, yb - 0.004, zt - 0.02), "plastic", bevel=0.004, seg=2)
    slab(mb, _T(0, -D / 2 + 0.12, zt - 0.025), 0.40, 0.04, 0.025, rc=0.008, re=0.004, mat="aluminium", nc=2, ne=1)
    _box(mb, (-0.19, -D / 2 + 0.105, zt - 0.0262), (0.19, -D / 2 + 0.135, zt - 0.025), "sign_white", bevel=0.0)
    return y0


def outdoor_cabinet(kind="power", seed=0, door_deg=0.0):
    """Gabinete exterior de telecom (lámina doble con pintura en polvo blanca, IP55; catálogos BETE BT7575175 / EverExceed:
    750 × 750 × 1750 mm) sobre su zócalo galvanizado de 100 mm. Origen: piso al centro; puerta al frente (-Y).
    Puerta con junta perimetral, 3 bisagras de pasador, manija con cerradura de 3 puntos; techo-sombrero que vuela 30 mm con
    holgura de ventilación sobre separadores y tapones de las orejas de izaje; zócalo con tapa frontal atornillada, pestañas de
    anclaje con taquete y placa de prensaestopas atrás con 3 cables que bajan al piso; placa de datos y etiqueta de riesgo.
    kind: 'power' (planta de rectificadores: rejillas arriba y abajo en la puerta), 'battery' (baterías: más bajo, rejillas
    laterales), 'telecom' (equipos: aire acondicionado de puerta con carcasa, rejillas y dren de condensado).
    door_deg > 0: puerta abierta ese ángulo (gira sobre sus bisagras hacia afuera) y gabinete hueco con su equipo real:
    rieles de 19" EIA-310, repisas de baterías VRLA de bornes frontales con puentes, rectificadores, distribución de CD,
    tablero de CA con riel DIN ('power'); baterías en 4 repisas ('battery'); BBU, router, switch, ODF ('telecom'); barra de
    tierra, entrada de cables con prensaestopas, haz con cinchos, termostato, lámpara; cara interior de la puerta con junta de
    bulbo, refuerzos omega, cierre de 3 puntos, bolsa de documentos y trenza de tierra puerta-cuerpo."""
    r = rng(seed)
    mb = MB()
    W = D = 0.75
    H = {"power": 1.75, "battery": 1.55, "telecom": 1.80}[kind]
    zp = 0.10
    z0, z1 = zp, zp + H
    is_open = door_deg > 1e-3
    tw = 0.03
    # zócalo galvanizado: paredes de lámina doblada, tapa frontal atornillada, pestañas de anclaje
    pw = W - 0.02
    slab(mb, _T(0, 0, 0), pw, pw, zp, rc=0.004, re=0.002, mat="galvanized", nc=2, ne=1, re0=0.0, cap0=False)
    _box(mb, (-pw / 2 + 0.04, -pw / 2 - 0.0025, 0.012), (pw / 2 - 0.04, -pw / 2 + 0.0005, zp - 0.012), "galvanized", bevel=0.0012, seg=1)
    for sx in (-1, 1):
        screw(mb, _MF(sx * (pw / 2 - 0.06), -pw / 2 - 0.0025, zp / 2), r=0.004, mat="steel", seg=16)
        for sy in (-1, 1):
            _box(mb, (sx * pw / 2 - (0.0 if sx < 0 else 0.05) + (0.0 if sx > 0 else -0.05), sy * 0.2 - 0.03, 0.0),
                   (sx * pw / 2 + (0.05 if sx > 0 else 0.0), sy * 0.2 + 0.03, 0.004), "galvanized", bevel=0.0015, seg=1)
            hexnut(mb, _T(sx * (pw / 2 + 0.026), sy * 0.2, 0.004), s=0.017, h=0.01, mat="galvanized")
    # cuerpo (hueco con su equipo si la puerta está abierta)
    if is_open:
        _cab_shell(mb, W, D, z0, H, tw)
        _cab_interior(mb, kind, W, D, z0, H, tw, seed=seed)
    else:
        slab(mb, _T(0, 0, z0), W, D, H, rc=0.01, re=0.004, mat="sign_white", nc=3, ne=2)
    # puerta (sobrepuesta, junta de 3 mm) con bisagras a la izquierda y manija a la derecha: se arma cerrada en `dm` y se
    # gira sobre el eje de las bisagras
    dm = MB()
    dw, dh, dt = W - 0.04, H - 0.07, 0.022
    yd = -D / 2
    Md = _T(0, yd, z0 + 0.035) @ _Rx(90)
    slab(dm, Md @ _T(0, dh / 2, -0.0005), dw, dh, dt, rc=0.008, re=0.004, mat="sign_white", nc=3, ne=2, re0=0.0 if not is_open else 0.003,
         cap0=is_open)
    if is_open:
        _door_inner(dm, dw, dh, yd + 0.0005, z0 + 0.035, kind)
    else:
        slab(dm, Md @ _T(0, dh / 2, -0.0008), dw + 0.006, dh + 0.006, 0.0035, rc=0.01, re=0.001, mat="rubber", nc=3, ne=1, re0=0.0,
             cap0=False)
    yf = yd - dt                                      # cara de la puerta
    hx, hy = -dw / 2 - 0.004, yd - dt * 0.55
    for zz in (0.25, dh / 2, dh - 0.25):
        _pin_hinge(mb, _T(hx, hy, z0 + 0.035 + zz) @ _Rz(180))
    _cab_handle(dm, _MF(dw / 2 - 0.075, yf, z0 + 0.035 + dh * 0.5))
    # placa de datos (aluminio con remaches) y etiqueta de riesgo eléctrico (triángulo amarillo con rayo)
    Mp = _MF(-0.13, yf, z0 + 0.035 + dh * 0.62)
    _box(dm, (-0.06, -0.03, -0.0004), (0.06, 0.03, 0.0008), "aluminium", bevel=0.0004, seg=1, m=Mp)
    for (px, py) in ((-0.052, -0.022), (0.052, -0.022), (-0.052, 0.022), (0.052, 0.022)):
        lathe(dm, [(0.002, 0.0008), (0.0016, 0.0016), (0.0, 0.0019)], seg=16, mat="aluminium", M=Mp @ _T(px, py, 0), caps=False)
    for k in range(4):
        _box(dm, (-0.045, 0.012 - k * 0.011, 0.0008), (0.045 - 0.02 * (k % 2), 0.0155 - k * 0.011, 0.0013), "cable", bevel=0.0, m=Mp)
    Mw = _MF(0.0, yf, z0 + 0.035 + dh * 0.62)
    tri = [(0.0, 0.048), (-0.042, -0.024), (0.042, -0.024)]
    dm.plate(tri, 0.0009, "paint_yellow", m=Mw @ _T(0.06, 0, -0.0003))
    dm.plate([(0.0, 0.034), (-0.032, -0.017), (0.032, -0.017)], 0.0004, "cable", m=Mw @ _T(0.06, 0, 0.0006))
    dm.plate([(0.0, 0.028), (-0.025, -0.013), (0.025, -0.013)], 0.0004, "paint_yellow", m=Mw @ _T(0.06, 0, 0.001))
    dm.plate([(0.004, 0.018), (-0.006, 0.0), (0.0, 0.0), (-0.004, -0.012), (0.007, 0.003), (0.001, 0.003)], 0.0004, "cable",
             m=Mw @ _T(0.06, 0, 0.0014))
    zc = z0 + 0.035
    if kind == "power":
        _louvers(dm, _MF(-0.04, yf, zc + 0.30), 8, 0.44)
        _louvers(dm, _MF(-0.04, yf, zc + dh - 0.32), 8, 0.44)
    elif kind == "battery":
        _louvers(dm, _MF(-0.04, yf, zc + 0.22), 5, 0.44)
        for face, xf in (("right", W / 2), ("left", -W / 2)):
            _louvers(mb, _MF(xf, 0.0, z0 + 0.22, face), 5, 0.42)
            _louvers(mb, _MF(xf, 0.0, z1 - 0.20, face), 4, 0.42)
    else:                                             # aire acondicionado montado en puerta
        Ma = _MF(-0.03, yf, zc + dh * 0.5)
        slab(dm, Ma @ _T(0, -0.05, -0.0005), 0.50, 0.92, 0.095, rc=0.02, re=0.008, mat="sign_white", nc=3, ne=2, re0=0.0, cap0=False)
        Mac = Ma @ _T(0, 0, 0.0945)
        _louvers(dm, Mac @ _T(0, 0.25, 0), 7, 0.38)
        _louvers(dm, Mac @ _T(0, -0.30, 0), 7, 0.38)
        holed(dm, Mac @ _T(0, -0.01, -0.0005), (0, 0, 0.17, 0.05, 0.01), (0, 0, 0.15, 0.03, 0.008), 0.003, re_o=0.0012,
              re_i=0.001, n=24, mat="sign_white", ne=1)
        _box(dm, (-0.15, -0.04, -0.003), (0.15, 0.02, 0.0002), "cable", bevel=0.0, m=Mac)
        if not is_open:                               # dren de condensado al piso (con la puerta abierta queda colgando corto)
            wire(dm, [(-0.03 + 0.2, yf - 0.06, zc + dh * 0.5 - 0.51), (0.17, yf - 0.06, zc - 0.05), (0.17, yf - 0.03, 0.02)], 0.006,
                 mat="plastic", bend=0.04, seg=13)
        else:
            wire(dm, [(-0.03 + 0.2, yf - 0.06, zc + dh * 0.5 - 0.51), (0.17, yf - 0.065, zc + 0.05), (0.16, yf - 0.07, zc - 0.02)],
                 0.006, mat="plastic", bend=0.04, seg=13)
    Mopen = _T(hx, hy, 0) @ _Rz(-door_deg) @ _T(-hx, -hy, 0)
    mb.join(dm, Mopen)
    if is_open:                                       # trenza de tierra puerta-cuerpo (verde/amarillo), cuelga en arco
        pa = Mopen @ Vector((-dw / 2 + 0.035, yd + 0.006, z0 + 0.25))
        pb = Vector((-W / 2 + tw + 0.004, -D / 2 + 0.05, z0 + 0.25))
        mid = (pa + pb) / 2 + Vector((0, 0, -0.06))
        wire(mb, [tuple(pa), tuple(mid), tuple(pb)], 0.0035, mat="sign_green", bend=0.05, seg=12, nseg=6)
        for p_ in (pa, pb):
            mb.cyl(tuple(p_), tuple(p_ + Vector((0, 0, 0.004))), 0.007, seg=24, mat="copper")
    # techo-sombrero con holgura de ventilación, separadores y tapones de izaje
    zr = z1 + 0.018
    for sx in (-1, 1):
        for sy in (-1, 1):
            _box(mb, (sx * 0.3 - 0.02, sy * 0.3 - 0.02, z1 - 0.001), (sx * 0.3 + 0.02, sy * 0.3 + 0.02, zr + 0.001), "sign_white",
                 bevel=0.002, seg=1)
    ov = 0.03
    loops = [[(x, y, zr + 0.003) for (x, y) in rr_pts(W + 2 * ov - 0.018, D + 2 * ov - 0.018, 0.008, n=3)]]   # gotero inferior
    for (dl, z) in ((0.0, zr), (0.0, zr + 0.026), (0.004, zr + 0.03), (0.07, zr + 0.042), (0.12, zr + 0.045)):
        loops.append([(x, y, z) for (x, y) in rr_pts(W + 2 * ov - 2 * dl, D + 2 * ov - 2 * dl, max(0.012 - dl * 0.05, 0.004), n=3)])
    skin(mb, loops, "sign_white", cap0=True, cap1=True)
    for sx in (-1, 1):
        for sy in (-1, 1):                            # tapones de las orejas de izaje (las orejas se retiran al instalar)
            hexnut(mb, _T(sx * 0.27, sy * 0.27, zr + 0.0445), s=0.03, h=0.011, mat="steel")
    # placa de prensaestopas atrás del zócalo con 3 cables que bajan al piso
    Mg = _MF(0.0, pw / 2, zp / 2, "back")
    _box(mb, (-0.15, -0.035, -0.0005), (0.15, 0.035, 0.004), "galvanized", bevel=0.0012, seg=1, m=Mg)
    for k, (gx, rc) in enumerate(((-0.09, 0.011), (0.0, 0.014), (0.09, 0.009))):
        lathe(mb, [(rc + 0.009, 0.004), (rc + 0.009, 0.013), (rc + 0.006, 0.016), (rc + 0.006, 0.027), (rc + 0.0008, 0.035)],
              seg=SEG, mat="plastic", M=Mg @ _T(gx, 0.0, 0), caps=False)
        p0 = Mg @ Vector((gx, 0.0, 0.03))
        wire(mb, [tuple(p0), tuple(p0 + Vector((0, 0.07, 0))), (p0.x + float(r.uniform(-0.02, 0.02)), p0.y + 0.12, -0.03)],
             rc, mat="cable", bend=0.06, seg=13, nseg=4)
    return mb


# ============================================================================================ generador y tanque diésel
def _flush_handle(mb, M, mat="steel"):
    """Manija embutida de 'levantar y girar' con cerradura (puertas de casetas de generador). M: cara (XY, +Z afuera)."""
    slab(mb, M @ _T(0, 0, -0.0006), 0.07, 0.13, 0.004, rc=0.012, re=0.0015, mat="cable", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, M @ _T(0, -0.008, 0.0034), 0.05, 0.09, 0.006, rc=0.01, re=0.0025, mat=mat, nc=3, ne=1, re0=0.0, cap0=False)
    lathe(mb, [(0.0085, 0.0034), (0.0085, 0.009), (0.007, 0.0115), (0.0, 0.012)], seg=SEG, mat=mat, M=M @ _T(0, 0.045, 0), caps=False)
    _box(mb, (-0.0007, 0.0405, 0.0105), (0.0007, 0.0495, 0.0123), "cable", bevel=0.0, m=M)


def _estop(mb, M):
    """Paro de emergencia: base amarilla con aro guarda y hongo rojo. M: cara (XY, +Z afuera)."""
    lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.03, 0.006), (0.027, 0.008), (0.0, 0.008)], seg=SEG, mat="paint_yellow", M=M)
    lathe(mb, [(0.012, 0.008), (0.012, 0.014), (0.02, 0.016), (0.021, 0.022), (0.017, 0.026), (0.0, 0.027)], seg=SEG, mat="sign_red",
          M=M, caps=False)


def _engine_bay(mb, L, W, z0, z1, xb0=-0.04, seed=0):
    """Compartimiento del motor de un generador de 30 kVA visto por la puerta frontal abierta (coordenadas del generador):
    forro acústico de espuma con malla perforada en paredes y techo, charola antiderrames, motor diésel de 3 cilindros clase
    3,3 L (Perkins 1103A-33G: ~0,82 × 0,56 × 0,79 m) con cárter aleteado, bloque, cabeza, tapa de punterías con tapón de
    aceite, múltiple de admisión y filtro de aire, bomba de inyección con tubos, filtros de aceite y combustible, bayoneta,
    marcha, alternador de carga con banda, poleas y ventilador dentro de su guarda; campana del volante hacia el generador
    (alternador principal, apenas visible en el muro del compartimiento), soportes de hule antivibración, radiador con
    tanques, tapón y mangueras con abrazaderas, batería de arranque con cables, y el arnés con su conducto corrugado."""
    r = rng(seed)
    yi0, yi1 = -W / 2 + 0.006, W / 2 - 0.08              # caras interiores del compartimiento
    zr = z1 - 0.07
    xr = L / 2 - 0.13                                     # cara interior del radiador
    # forro acústico: espuma de 25 mm con malla perforada (placa con ranuras) en el muro trasero, techo y muro del generador
    _box(mb, (xb0, yi1 - 0.025, z0 + 0.02), (xr, yi1, zr), "rubber", bevel=0.004, seg=2)
    _box(mb, (xb0, yi0 + 0.02, zr - 0.025), (xr, yi1, zr), "rubber", bevel=0.004, seg=2)
    _box(mb, (xb0, yi0 + 0.02, z0 + 0.02), (xb0 + 0.025, yi1, zr), "rubber", bevel=0.004, seg=2)
    for k in range(int((xr - xb0 - 0.04) / 0.05)):        # costuras/listones de la malla del forro
        x = xb0 + 0.04 + k * 0.05
        _box(mb, (x - 0.002, yi1 - 0.027, z0 + 0.04), (x + 0.002, yi1 - 0.025, zr - 0.04), "steel", bevel=0.0, seg=1)
    _box(mb, (xb0, yi0 + 0.01, z0), (xr, yi1, z0 + 0.012), "cable", bevel=0.002, seg=1)       # charola antiderrames
    zc = z0 + 0.47                                        # eje del cigüeñal
    x0, x1 = 0.10, 0.70                                   # bloque (volante hacia -X, ventilador hacia +X)
    # soportes antivibración y patas del motor
    for x in (x0 + 0.06, x1 - 0.06):
        for sy in (-1, 1):
            lathe(mb, [(0.045, z0 + 0.012), (0.045, z0 + 0.02), (0.038, z0 + 0.03), (0.038, z0 + 0.07), (0.045, z0 + 0.08),
                       (0.045, z0 + 0.088)], seg=24, mat="rubber", M=_T(x, sy * 0.22, 0))
            _box(mb, (x - 0.05, sy * 0.22 - 0.05, z0 + 0.088), (x + 0.05, sy * 0.22 + 0.05, z0 + 0.098), "cable", bevel=0.002, seg=1)
            _box(mb, (x - 0.02, min(sy * 0.22, sy * 0.15), z0 + 0.098), (x + 0.02, max(sy * 0.22, sy * 0.15), zc - 0.16), "cable",
                 bevel=0.004, seg=2)
            hexnut(mb, _T(x, sy * 0.22, z0 + 0.098), s=0.024, h=0.014, mat="steel")
    # cárter con aletas, bloque, cabeza y tapa de punterías
    _box(mb, (x0 + 0.02, -0.17, zc - 0.30), (x1 - 0.02, 0.17, zc - 0.12), "cable", bevel=0.012, seg=3)
    for k in range(9):
        x = x0 + 0.06 + k * 0.06
        _box(mb, (x - 0.004, -0.178, zc - 0.29), (x + 0.004, 0.178, zc - 0.15), "cable", bevel=0.002, seg=1)
    slab(mb, _T((x0 + x1) / 2, 0, zc - 0.12), x1 - x0, 0.40, 0.36, rc=0.018, re=0.012, mat="sign_blue", nc=3, ne=2)   # bloque fundido
    for k in range(4):                                    # nervios de fundición verticales entre cilindros (ambos costados)
        x = x0 + 0.005 + k * 0.197
        for sy in (-1, 1):
            _box(mb, (x - 0.008, min(sy * 0.198, sy * 0.214), zc - 0.10), (x + 0.008, max(sy * 0.198, sy * 0.214), zc + 0.22),
                 "sign_blue", bevel=0.004, seg=2)
    _box(mb, (x0 + 0.01, -0.212, zc + 0.205), (x1 - 0.01, 0.212, zc + 0.235), "sign_blue", bevel=0.006, seg=2)   # ceja de la cabeza
    for k in range(3):                                    # tapones de las camisas de agua (copa embutida) y respiradero
        x = x0 + 0.10 + k * 0.20
        lathe(mb, [(0.0, 0.0), (0.024, 0.0), (0.025, 0.002), (0.025, 0.006), (0.021, 0.007), (0.0, 0.007)], seg=24, mat="steel",
              M=_T(x, -0.199, zc + 0.10) @ _Rx(90))
    _box(mb, (x0 + 0.42, -0.2015, zc - 0.06), (x0 + 0.50, -0.199, zc - 0.02), "aluminium", bevel=0.0006, seg=1)   # placa del motor
    _box(mb, (x0 + 0.02, -0.18, zc + 0.24), (x1 - 0.02, 0.18, zc + 0.35), "sign_blue", bevel=0.008, seg=2)
    slab(mb, _T((x0 + x1) / 2, 0, zc + 0.35), x1 - x0 - 0.08, 0.27, 0.07, rc=0.03, re=0.018, mat="cable", nc=4, ne=3)
    for k in range(6):                                    # tornillos de la tapa
        x = x0 + 0.08 + k * 0.088
        for sy in (-1, 1):
            hexnut(mb, _T(x, sy * 0.115, zc + 0.405), s=0.012, h=0.007, mat="steel")
    lathe(mb, [(0.0, zc + 0.42), (0.026, zc + 0.42), (0.026, zc + 0.432), (0.022, zc + 0.44), (0.0, zc + 0.442)], seg=24,
          mat="paint_yellow", M=_T(x1 - 0.12, 0.05, 0))    # tapón de llenado de aceite
    # múltiple de admisión y filtro de aire (lado -Y, a la vista)
    for k in range(3):
        x = x0 + 0.10 + k * 0.20
        rtube(mb, (x, -0.18, zc + 0.30), (x, -0.27, zc + 0.30), 0.05, 0.05, "aluminium", up=(0, 0, 1), r=0.012)
    rtube(mb, (x0 + 0.04, -0.29, zc + 0.30), (x1 - 0.06, -0.29, zc + 0.30), 0.06, 0.06, "aluminium", up=(0, 0, 1), r=0.014)
    lathe(mb, [(0.0, 0.0), (0.075, 0.0), (0.082, 0.01), (0.082, 0.21), (0.075, 0.22), (0.0, 0.222)], seg=32, mat="cable",
          M=_T(x0 - 0.02, -0.29, zc + 0.30) @ _Ry(-90))      # filtro de aire seco (cilindro horizontal)
    for xx in (x0 - 0.08, x0 - 0.17):
        lathe(mb, [(0.084, -0.01), (0.087, -0.008), (0.087, 0.008), (0.084, 0.01)], seg=32, mat="steel", M=_T(xx, -0.29, zc + 0.30) @ _Ry(90),
              closed=True)
    # bomba de inyección con tubos de alta presión, filtros de combustible y aceite, bayoneta
    _box(mb, (x0 + 0.12, -0.27, zc - 0.02), (x0 + 0.34, -0.20, zc + 0.12), "aluminium", bevel=0.01, seg=2)
    for k in range(3):
        xa_ = x0 + 0.16 + k * 0.06
        xb_ = x0 + 0.10 + k * 0.20
        with mb.soft():
            mb.tube(fillet([(xa_, -0.25, zc + 0.12), (xa_, -0.25, zc + 0.20), (xb_, -0.215, zc + 0.27), (xb_, -0.19, zc + 0.27)], 0.03, 5),
                    0.003, seg=12, mat="steel")
    lathe(mb, [(0.0, 0.0), (0.042, 0.0), (0.046, 0.006), (0.046, 0.115), (0.040, 0.125), (0.0, 0.127)], seg=32, mat="sign_white",
          M=_T(x1 - 0.18, -0.25, zc - 0.20))              # filtro de combustible
    lathe(mb, [(0.0, 0.0), (0.050, 0.0), (0.054, 0.006), (0.054, 0.11), (0.046, 0.12), (0.0, 0.122)], seg=32, mat="sign_blue",
          M=_T(x1 - 0.06, -0.24, zc - 0.12) @ _Rx(180))    # filtro de aceite (cabeza abajo)
    with mb.soft():
        mb.tube(fillet([(x0 + 0.35, -0.205, zc + 0.10), (x0 + 0.38, -0.25, zc + 0.12), (x0 + 0.40, -0.26, zc + 0.20)], 0.02, 4), 0.003,
                seg=12, mat="steel")
    mb.cyl((x0 + 0.40, -0.26, zc + 0.20), (x0 + 0.40, -0.26, zc + 0.215), 0.009, seg=24, mat="paint_yellow")
    with mb.soft():
        mb.tube(fillet([(x1 - 0.18, -0.25, zc - 0.07), (x1 - 0.18, -0.25, zc - 0.03), (x0 + 0.23, -0.27, zc - 0.03)], 0.03, 5), 0.0045,
                seg=12, mat="cable")
    # marcha (lado -Y, abajo, junto a la campana)
    lathe(mb, [(0.0, 0.0), (0.045, 0.0), (0.048, 0.01), (0.048, 0.20), (0.04, 0.215), (0.0, 0.218)], seg=32, mat="cable",
          M=_T(x0 + 0.02, -0.21, zc - 0.10) @ _Ry(90))
    lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.03, 0.10), (0.0, 0.10)], seg=24, mat="cable", M=_T(x0 + 0.10, -0.26, zc - 0.05) @ _Ry(90))
    # campana del volante hacia el alternador principal
    lathe(mb, [(0.24, xb0 + 0.025), (0.25, xb0 + 0.035), (0.23, x0 - 0.04), (0.20, x0)], seg=48, mat="cable",
          M=_T(0, 0, zc) @ _Ry(90), caps=False)
    # frente (+X): tapa de distribución, polea del cigüeñal, banda al alternador de carga y al ventilador
    xf = x1
    _box(mb, (xf, -0.16, zc - 0.10), (xf + 0.03, 0.16, zc + 0.22), "sign_blue", bevel=0.01, seg=2)
    pc = Vector((xf + 0.05, 0.0, zc))
    pa = Vector((xf + 0.05, -0.17, zc + 0.20))
    pf = Vector((xf + 0.05, 0.0, zc + 0.16))
    for (p, rp, w) in ((pc, 0.085, 0.025), (pa, 0.04, 0.02), (pf, 0.065, 0.025)):
        lathe(mb, [(0.0, -w / 2), (rp, -w / 2), (rp - 0.006, -0.003), (rp - 0.006, 0.003), (rp, w / 2), (0.0, w / 2)], seg=40,
              mat="steel", M=_T(*p) @ _Ry(90))
    pts2 = []                                             # banda en V: envolvente convexa de las 3 poleas (arcos + tramos)
    for (p, rp) in ((pc, 0.089), (pa, 0.044), (pf, 0.069)):
        for k in range(48):
            a_ = 2 * PI * k / 48
            pts2.append((p.y + rp * math.cos(a_), p.z + rp * math.sin(a_)))
    pts2 = sorted(set((round(u_, 6), round(v_, 6)) for (u_, v_) in pts2))
    lo_, hi_ = [], []
    cr_ = lambda o, a1, b1: (a1[0] - o[0]) * (b1[1] - o[1]) - (a1[1] - o[1]) * (b1[0] - o[0])   # noqa: E731
    for q in pts2:
        while len(lo_) >= 2 and cr_(lo_[-2], lo_[-1], q) <= 0:
            lo_.pop()
        lo_.append(q)
    for q in reversed(pts2):
        while len(hi_) >= 2 and cr_(hi_[-2], hi_[-1], q) <= 0:
            hi_.pop()
        hi_.append(q)
    hull = lo_[:-1] + hi_[:-1]
    path = []
    for i, q in enumerate(hull):                          # remuestreo: tramos rectos largos partidos
        q1 = hull[(i + 1) % len(hull)]
        n_ = max(1, int(math.hypot(q1[0] - q[0], q1[1] - q[1]) / 0.02))
        for k in range(n_):
            path.append((pc.x, q[0] + (q1[0] - q[0]) * k / n_, q[1] + (q1[1] - q[1]) * k / n_))
    mb.sweep([(-0.0045, -0.006), (0.0045, -0.006), (0.0045, 0.006), (-0.0045, 0.006)], path, mat="rubber", closed_profile=True,
             closed_path=True, normal=(1, 0, 0))
    lathe(mb, [(0.0, 0.0), (0.06, 0.0), (0.065, 0.02), (0.065, 0.14), (0.058, 0.16), (0.0, 0.162)], seg=32, mat="aluminium",
          M=_T(pa.x - 0.17, pa.y - 0.04, pa.z) @ _Ry(90))    # alternador de carga
    rtube(mb, (pa.x - 0.14, pa.y + 0.02, pa.z - 0.05), (pa.x - 0.14, pa.y + 0.11, pa.z - 0.13), 0.02, 0.012, "steel", r=0.003)
    # ventilador en su guarda (anillo) y radiador con tanques, tapón y mangueras
    xfan = xr - 0.05
    lathe(mb, [(0.30, xfan - 0.06), (0.305, xfan - 0.055), (0.305, xfan + 0.04), (0.33, xfan + 0.05)], seg=48, mat="cable",
          M=_T(0, 0, zc + 0.10) @ _Ry(90), caps=False)
    lathe(mb, [(0.0, -0.02), (0.05, -0.02), (0.05, 0.02), (0.0, 0.02)], seg=32, mat="cable",
          M=_T(xfan - 0.02, 0, zc + 0.10) @ _Ry(90))
    for k in range(6):                                    # aspas
        a = 2 * PI * k / 6
        Mb = _T(xfan - 0.02, 0, zc + 0.10) @ _Rx(math.degrees(a)) @ _Ry(12)
        _box(mb, (-0.003, 0.045, -0.035), (0.003, 0.27, 0.035), "cable", bevel=0.002, seg=1, m=Mb)
    with mb.soft():
        for k in range(14):                               # guarda del ventilador: anillos de alambre
            rad = 0.06 + k * 0.018
            ring(mb, _T(xfan - 0.075, 0, zc + 0.10) @ _Ry(90), rad, 0.002, mat="steel", n=48, seg=8)
    _box(mb, (xr, -0.40, z0 + 0.05), (xr + 0.03, 0.40, zr - 0.04), "cable", bevel=0.004, seg=2)          # núcleo del radiador
    for k in range(30):
        y = -0.38 + k * 0.026
        _box(mb, (xr - 0.004, y - 0.002, z0 + 0.10), (xr + 0.001, y + 0.002, zr - 0.10), "aluminium", bevel=0.0, seg=1)
    for zz in (z0 + 0.05, zr - 0.10):                     # tanques superior e inferior
        _box(mb, (xr - 0.01, -0.42, zz - 0.03), (xr + 0.035, 0.42, zz + 0.06), "cable", bevel=0.008, seg=2)
    lathe(mb, [(0.022, 0.0), (0.022, 0.03), (0.032, 0.032), (0.032, 0.045), (0.0, 0.05)], seg=32, mat="steel",
          M=_T(xr + 0.01, -0.30, zr - 0.04))                 # tapón del radiador
    for (pa_, pb_) in (((xr - 0.01, 0.20, zr - 0.07), (x1 + 0.02, 0.12, zc + 0.30)), ((xr - 0.01, -0.30, z0 + 0.08), (x1 - 0.02, -0.12, zc - 0.10))):
        P_ = fillet([pa_, (pa_[0] - 0.06, pa_[1], pa_[2]), (pb_[0] + 0.05, pb_[1], pb_[2]), pb_], 0.05, 6)
        mb.tube(P_, 0.022, seg=24, mat="rubber")
        for t_ in (0.12, 0.88):                           # abrazaderas de sinfín
            i = int(t_ * (len(P_) - 1))
            q0, q1 = Vector(P_[i]), Vector(P_[min(i + 1, len(P_) - 1)])
            d_ = (q1 - q0).normalized()
            Mq = frame_x(q0, q0 + d_, up=(0, 0, 1)) @ _Ry(90)
            ring(mb, Mq, 0.0235, 0.0028, mat="steel", n=32, seg=6)
    # batería de arranque en su charola (frente, abajo), con cables a la marcha y a tierra
    bx, by = 0.40, -0.33
    _box(mb, (bx - 0.14, by - 0.09, z0 + 0.012), (bx + 0.14, by + 0.09, z0 + 0.02), "cable", bevel=0.002, seg=1)
    slab(mb, _T(bx, by, z0 + 0.02), 0.26, 0.17, 0.20, rc=0.008, re=0.004, mat="cable", nc=2, ne=2)
    slab(mb, _T(bx, by, z0 + 0.22), 0.262, 0.172, 0.02, rc=0.008, re=0.004, mat="cable", nc=2, ne=2)
    for (dx, cap) in ((-0.09, "sign_red"), (0.09, "cable")):
        lathe(mb, [(0.0, 0.0), (0.011, 0.0), (0.009, 0.022), (0.0, 0.023)], seg=24, mat="copper" if cap == "cable" else cap,
              M=_T(bx + dx, by + 0.04, z0 + 0.24))
    wire(mb, [(bx - 0.09, by + 0.04, z0 + 0.26), (bx - 0.09, by + 0.07, z0 + 0.30), (x0 + 0.12, -0.25, zc - 0.25),
              (x0 + 0.12, -0.25, zc - 0.10)], 0.0075, mat="sign_red", bend=0.05, seg=16, nseg=5)
    wire(mb, [(bx + 0.09, by + 0.04, z0 + 0.26), (bx + 0.12, by + 0.06, z0 + 0.30), (x1 - 0.02, -0.17, zc - 0.25),
              (x1 - 0.02, -0.17, z0 + 0.10)], 0.0075, mat="cable", bend=0.05, seg=16, nseg=5)
    _box(mb, (bx - 0.14, by - 0.004, z0 + 0.20), (bx + 0.14, by + 0.004, z0 + 0.212), "cable", bevel=0.001, seg=1)   # fleje sujetador
    # arnés en conducto corrugado al tablero (por el techo del compartimiento)
    pts = [(x0 + 0.2, -0.22, zc + 0.20), (x0 + 0.2, -0.32, zc + 0.36), (0.30, -0.36, zr - 0.06), (xb0 + 0.03, -0.30, zr - 0.06)]
    P_ = fillet(pts, 0.06, 6)
    mb.tube(P_, 0.011, seg=20, mat="cable", radii=None)


def generator(seed=0, door_open=0.0):
    """Generador diésel de 30 kVA en caseta insonorizada (catálogos Stephill SSDP30 2050 × 1000 × 1490, YorPower YXP30,
    Caterpillar 30–220 kVA: 1863–3511 L × 899–1325 W × 1348–1684 H). Origen: piso al centro; tablero de control en el extremo
    -X, radiador en +X, frente largo hacia -Y.
    Bastidor-base de canal negro con bolsas para montacargas, travesaños, anclas con tuerca, válvulas de drenado, conexiones
    de combustible (alimentación / retorno) y zapata de tierra con cable de cobre. Caseta de lámina gris con núcleo oscuro y
    paneles separados por juntas reales: 2 puertas por costado con bisagras de pasador y manijas embutidas con chapa, persianas
    de toma de aire, rejilla de descarga del radiador con marco y deflectores, puerta de control con mirilla de policarbonato,
    controlador con pantalla y teclas, paro de emergencia; techo con oreja de izaje central, brida y chimenea de escape de 3"
    con sombrerete abatible; placa en relieve '30 KVA' y 'STANDBY POWER'.
    door_open > 0: la puerta frontal del lado del radiador (frente -Y, x > 0) abierta ese ángulo sobre sus bisagras, con su
    forro acústico por dentro, y el compartimiento del motor a la vista (_engine_bay: motor diésel de 3 cilindros, radiador,
    ventilador, banda, filtros, batería, mangueras, arnés)."""
    r = rng(seed)
    is_open = door_open > 1e-3
    mb = MB()
    Lb, Wb, hb = 2.05, 1.00, 0.15                       # bastidor
    L, W = 2.0, 0.96                                     # caseta
    z0, z1 = hb, hb + 1.20
    # ---- bastidor: dos largueros C (patines hacia afuera), cabezales, bolsas de montacargas, anclas
    for sy in (-1, 1):                                   # largueros C con el alma al ras del canto y patines hacia adentro
        chan(mb, (-Lb / 2, sy * Wb / 2, hb / 2), (Lb / 2, sy * Wb / 2, hb / 2), 0.065, hb, 0.006, mat="cable", open_dir=sy)
    for sx in (-1, 1):                                   # cabezales C
        chan(mb, (sx * Lb / 2, -Wb / 2 + 0.006, hb / 2), (sx * Lb / 2, Wb / 2 - 0.006, hb / 2), 0.065, hb, 0.006, mat="cable",
             open_dir=-sx)
        for sy in (-1, 1):                               # pestaña de anclaje con ancla y tuerca
            ax, ay = sx * (Lb / 2 - 0.11), sy * (Wb / 2 + 0.03)
            _box(mb, (ax - 0.05, min(ay, sy * Wb / 2) - (0.022 if sy > 0 else 0.0), 0.0),
                   (ax + 0.05, max(ay, sy * Wb / 2) + (0.022 if sy < 0 else 0.0), 0.012), "cable", bevel=0.002, seg=1)
            bolt(mb, _T(ax, ay, 0.012), d=0.016, mat="galvanized", seg=24)
            lathe(mb, [(0.0075, 0.012 + 0.0115), (0.0075, 0.012 + 0.021), (0.006, 0.012 + 0.0235), (0.0, 0.012 + 0.0235)], seg=16,
                  mat="galvanized", M=_T(ax, ay, 0), caps=False)
    for xx in (-0.45, 0.45):                             # bolsas de montacargas (PTR que atraviesa el bastidor)
        for sy in (-1, 1):
            Mk = _MF(xx, sy * Wb / 2, 0.075, "front" if sy < 0 else "back")
            rrframe(mb, Mk, (0, 0, 0.24, 0.10, 0.01), (0, 0, 0.20, 0.064, 0.006), 0.006, re_o=0.002, re_i=0.0015, n=2, ne=1, mat="cable")
            _box(mb, (-0.1, -0.032, -0.012), (0.1, 0.032, -0.008), "rubber", bevel=0.0, m=Mk)
    # ---- caseta: núcleo oscuro + paneles con juntas
    if not is_open:
        _rbox(mb, (-L / 2 + 0.006, -W / 2 + 0.006, z0), (L / 2 - 0.006, W / 2 - 0.006, z1 - 0.004), "cable", r=0.004)
    else:                                                # núcleo con el compartimiento del motor hueco (x > -0,04)
        xb0 = -0.04
        _rbox(mb, (-L / 2 + 0.006, -W / 2 + 0.006, z0), (xb0, W / 2 - 0.006, z1 - 0.004), "cable", r=0.004)
        _rbox(mb, (xb0, W / 2 - 0.08, z0), (L / 2 - 0.006, W / 2 - 0.006, z1 - 0.004), "cable", r=0.004)
        _rbox(mb, (xb0, -W / 2 + 0.006, z1 - 0.07), (L / 2 - 0.006, W / 2 - 0.08, z1 - 0.004), "cable", r=0.004)
        _rbox(mb, (L / 2 - 0.10, -W / 2 + 0.006, z0), (L / 2 - 0.006, W / 2 - 0.08, z1 - 0.07), "cable", r=0.004)
        _rbox(mb, (xb0, -W / 2 + 0.006, z0), (L / 2 - 0.10, W / 2 - 0.08, z0 + 0.01), "cable", r=0.003)
        _engine_bay(mb, L, W, z0 + 0.01, z1, xb0=xb0, seed=seed)
    for sx in (-1, 1):                                   # postes de esquina
        for sy in (-1, 1):
            rtube(mb, (sx * (L / 2 - 0.025), sy * (W / 2 - 0.025), z0), (sx * (L / 2 - 0.025), sy * (W / 2 - 0.025), z1), 0.05, 0.05,
                  "enamel", up=(1, 0, 0), r=0.006)
    pt = 0.018                                           # espesor de panel
    zc_ = z0 + 0.02
    dh = z1 - z0 - 0.06
    doors = [(-0.47, 0.86), (0.47, 0.86)]
    for side, sy in (("front", -1), ("back", 1)):
        yfc = sy * W / 2
        for k, (xc, dw) in enumerate(doors):
            M = _MF(xc, yfc - sy * 0.0, zc_, side)
            opn = is_open and sy < 0 and k == 1
            dm = MB() if opn else mb                      # la puerta abierta se arma cerrada y se gira sobre sus bisagras
            slab(dm, M @ _T(0, dh / 2, -pt + 0.002), dw, dh, pt, rc=0.006, re=0.003, mat="enamel", nc=2, ne=1, re0=0.0 if not opn else 0.003,
                 cap0=opn)
            Mf = M @ _T(0, 0, 0.002)
            hx = -dw / 2 + 0.005 if (k == 0) == (sy < 0) else dw / 2 - 0.005
            for zz in (0.18, dh - 0.18):
                _pin_hinge(mb, Mf @ _T(hx, zz, 0.0) @ _Rx(-90) @ _Rz(90 if hx < 0 else -90), h=0.07, r=0.006)
            _flush_handle(dm, Mf @ _T(-hx * 0.86, dh * 0.5, 0))
            if (sy < 0 and k == 1) or (sy > 0 and k == 0):
                _louvers(dm, Mf @ _T(0.0, dh * 0.62, 0), 10, 0.5, pitch=0.03, mat="enamel")
            if opn:                                       # forro acústico de la puerta, con malla y sus grapas
                Mi = M @ _T(0, dh / 2, -pt + 0.002)
                slab(dm, Mi @ _Rx(180), dw - 0.06, dh - 0.06, 0.025, rc=0.01, re=0.006, mat="rubber", nc=2, ne=2, re0=0.0, cap0=False)
                for j in range(int((dw - 0.1) / 0.06)):
                    xx = -dw / 2 + 0.06 + j * 0.06
                    _box(dm, (xx - 0.002, -dh / 2 + 0.05, -0.0272), (xx + 0.002, dh / 2 - 0.05, -0.025), "steel", bevel=0.0, m=Mi)
                hp = Mf @ Vector((hx, 0, 0))
                Mo = _T(hp.x, hp.y, 0) @ _Rz(door_open if hx > 0 else -door_open) @ _T(-hp.x, -hp.y, 0)
                mb.join(dm, Mo)
    # extremo del radiador (+X): rejilla de descarga con marco y deflectores inclinados
    Mr = _MF(L / 2, 0.0, z0 + 0.6, "right")
    holed(mb, Mr @ _T(0, 0, -0.002), (0, -0.002, W / 2 - 0.05, 0.594, 0.01), (0, 0, 0.36, 0.44, 0.006), 0.016, re_o=0.004, re_i=0.003,
          n=40, mat="enamel", ne=2)
    for k in range(13):
        yy = -0.40 + 0.8 * k / 12
        _box(mb, (-0.36, -0.032, -0.0015), (0.36, 0.032, 0.0015), "enamel", bevel=0.0012, seg=1, m=Mr @ _T(0, yy, 0.002) @ _Rx(55))
    _box(mb, (-0.358, -0.43, -0.02), (0.358, 0.43, -0.012), "cable", bevel=0.0, m=Mr)
    # extremo de control (-X): puerta con mirilla, controlador, paro de emergencia, placas en relieve
    Mc = _MF(-L / 2, 0.0, zc_, "left")
    slab(mb, Mc @ _T(0, dh / 2, -pt + 0.002), W - 0.1, dh, pt, rc=0.006, re=0.003, mat="enamel", nc=2, ne=1, re0=0.0, cap0=False)
    Mcf = Mc @ _T(0, 0, 0.002)
    for zz in (0.18, dh - 0.18):
        _pin_hinge(mb, Mcf @ _T(-(W - 0.1) / 2 + 0.005, zz, 0.0) @ _Rx(-90) @ _Rz(90), h=0.07, r=0.006)
    _flush_handle(mb, Mcf @ _T((W - 0.1) / 2 - 0.07, dh * 0.5, 0))
    rrframe(mb, Mcf @ _T(0, dh * 0.66, -0.001), (0, 0, 0.42, 0.30, 0.03), (0, 0, 0.36, 0.24, 0.02), 0.008, re_o=0.003, re_i=0.002, n=4,
            mat="rubber")
    _box(mb, (-0.18, -0.12, 0.0018), (0.18, 0.12, 0.0026), "glass", bevel=0.0, m=Mcf @ _T(0, dh * 0.66, 0))
    Mi = Mcf @ _T(0, dh * 0.66, -0.03)                 # controlador detrás de la mirilla
    slab(mb, Mi @ _T(0, 0, -0.005), 0.24, 0.18, 0.012, rc=0.008, re=0.002, mat="cable", nc=2, ne=1, re0=0.0, cap0=False)
    _box(mb, (-0.06, 0.005, 0.005), (0.06, 0.07, 0.0075), "sign_green", bevel=0.0, m=Mi)
    for k in range(6):
        _box(mb, (-0.075 + k * 0.03, -0.06, 0.005), (-0.06 + k * 0.03, -0.042, 0.0085), "plastic" if k % 3 else "sign_green", bevel=0.001,
               seg=1, m=Mi)
    _estop(mb, Mcf @ _T(0.25, dh * 0.66, 0))
    Ml = Mcf @ _T(0, dh * 0.30, 0)
    _box(mb, (-0.17, -0.055, -0.0004), (0.17, 0.055, 0.0012), "aluminium", bevel=0.0005, seg=1, m=Ml)
    label(mb, "STANDBY POWER", 0.026, "cable", Ml @ _T(0, 0.01, 0.0012), depth=0.0012, bold=True, res=6)
    label(mb, "30 KVA  DIESEL", 0.02, "cable", Ml @ _T(0, -0.035, 0.0012), depth=0.0012, res=6)
    # techo: panel con ligera corona, oreja de izaje central, escape
    loops = []
    for (dl, z) in ((0.0, z1 - 0.004), (0.0, z1 + 0.012), (0.012, z1 + 0.02), (0.2, z1 + 0.03)):
        loops.append([(x, y, z) for (x, y) in rr_pts(L + 0.01 - 2 * dl, W + 0.01 - 2 * dl, 0.012, n=2)])
    skin(mb, loops, "enamel", cap0=True, cap1=True)
    holed(mb, _T(0, 0.006, z1 + 0.02) @ _Rx(90), (0, 0.06, 0.07, 0.07, (0.05, 0.05, 0.004, 0.004)), (0, 0.075, 0.025, 0.025, 0.025), 0.012,
          re_o=0.003, re_i=0.004, n=32, mat="enamel", ne=2)
    xe, ye = 0.55, 0.22
    lathe(mb, [(0.06, z1 + 0.025), (0.06, z1 + 0.04), (0.042, z1 + 0.042)], seg=SEG, mat="steel", M=_T(xe, ye, 0), caps=False)
    for k in range(6):
        a = 2 * PI * k / 6
        bolt(mb, _T(xe + 0.051 * math.cos(a), ye + 0.051 * math.sin(a), z1 + 0.04), d=0.008, seg=24, mat="steel")
    zt = z1 + 0.30
    pipe(mb, (xe, ye, z1 + 0.035), (xe, ye, zt), 0.0381, mat="steel", caps=False)
    lathe(mb, [(0.0345, zt - 0.002), (0.0345, z1 + 0.04), (0.0, z1 + 0.04)], seg=SEG, mat="cable", M=_T(xe, ye, 0), caps=False)
    Mcap = _T(xe + 0.04, ye, zt) @ _Ry(-14)               # sombrerete abatible con bisagra
    lathe(mb, [(0.0, 0.003), (0.046, 0.003), (0.046, -0.006), (0.043, -0.007), (0.043, 0.0), (0.0, 0.0)], seg=SEG, mat="steel",
          M=Mcap @ _T(-0.04, 0, 0), caps=False)
    mb.cyl(Mcap @ Vector((0.006, -0.012, 0.0)), Mcap @ Vector((0.006, 0.012, 0.0)), 0.003, seg=16, mat="steel")
    # conexiones de combustible, drenes y tierra en el bastidor (lado -X, costado -Y)
    for k, (xx, mat) in enumerate(((-0.75, "cable"), (-0.62, "cable"))):
        Mfit = _MF(xx, -Wb / 2, 0.08, "front")
        lathe(mb, [(0.012, 0.0), (0.012, 0.02), (0.0145, 0.022), (0.0145, 0.036), (0.01, 0.038)], seg=6, mat="steel", M=Mfit, phase=PI / 6,
              caps=False)
        p0 = Mfit @ Vector((0, 0, 0.038))
        wire(mb, [tuple(p0), tuple(p0 + Vector((0, -0.05, 0))), (p0.x - 0.1 - 0.05 * k, p0.y - 0.08, 0.012), (-Lb / 2 - 0.2, p0.y - 0.1 - 0.04 * k, 0.012)],
             0.0095, mat="rubber", bend=0.05, seg=13, nseg=5)
    for xx in (0.3, 0.75):                               # válvulas de drenado (aceite / refrigerante) con tapón
        Mv = _MF(xx, -Wb / 2, 0.05, "front")
        lathe(mb, [(0.009, 0.0), (0.009, 0.03), (0.011, 0.032), (0.011, 0.05), (0.008, 0.052), (0.0, 0.052)], seg=24, mat="steel", M=Mv,
              caps=False)
        _box(mb, (-0.03, -0.004, 0.022), (0.004, 0.004, 0.028), "sign_red", bevel=0.0015, seg=1, m=Mv)
    Mg = _MF(-0.95, -Wb / 2, 0.1, "front")               # zapata de tierra y conductor de cobre al piso
    _box(mb, (-0.012, -0.02, 0.0), (0.012, 0.02, 0.006), "copper", bevel=0.0015, seg=1, m=Mg)
    bolt(mb, Mg @ _T(0, 0.006, 0.006), d=0.008, seg=24, mat="steel")
    pg = Mg @ Vector((0, -0.018, 0.006))
    wire(mb, [tuple(pg), (pg.x, pg.y - 0.03, pg.z - 0.03), (pg.x - 0.05, pg.y - 0.08, 0.004), (pg.x - 0.3, pg.y - 0.15, 0.004)], 0.0045,
         mat="copper", bend=0.04, seg=13, nseg=4)
    return mb


def _dial(mb, M, r=0.05, depth=0.03, needle=0.0):
    """Indicador de carátula de 24 lados: caja embutida con bisel, carátula blanca rehundida, marcas, aguja y eje (mira a +Z)."""
    revolve(mb, [(0.0, 0.0), (r * 0.93, 0.0), (r, depth * 0.25), (r, depth * 0.8), (r * 1.06, depth * 0.84), (r * 1.06, depth),
                 (r * 0.9, depth), (r * 0.9, depth - 0.0015), (0.0, depth - 0.0015)],
            ["steel"] * 7 + ["sign_white"], seg=SEG, M=M)
    zf = depth - 0.0015
    for k in range(9):
        a = math.radians(-60 + 15 * k)
        _box(mb, (-0.0006, r * 0.66, -0.0002), (0.0006, r * 0.8, 0.0005), "cable", bevel=0.0, m=M @ _T(0, 0, zf) @ _Rz(math.degrees(a)))
    _box(mb, (-0.0009, -0.004, 0.0003), (0.0009, r * 0.72, 0.0011), "sign_red", bevel=0.0, m=M @ _T(0, 0, zf) @ _Rz(needle))
    lathe(mb, [(0.0, -0.0002), (0.0025, -0.0002), (0.0025, 0.0016), (0.0, 0.0019)], seg=16, mat="cable", M=M @ _T(0, 0, zf))


def fuel_tank(seed=0):
    """Tanque diésel horizontal de doble pared UL 142 de ~550 gal (Ø 1,12 × 1,85 m de virola; catálogos tankretailer /
    Modweldco: 48" × 72"), sobre dos silletas soldadas con placa base anclada. Origen: piso al centro; eje del tanque en X.
    Cabezas toriesféricas con cordón de soldadura, costura longitudinal, orejas de izaje, accesorios arriba: boca de llenado
    con tapa con candado, venteo normal con hongo, venteo de emergencia, indicador de nivel de carátula, puerto del monitor
    intersticial, alimentación y retorno con válvulas; zapata de tierra; placas 'DIESEL' y 'NO SMOKING' en relieve."""
    r = rng(seed)
    mb = MB()
    R, Ls = 0.56, 1.85
    zc = 0.18 + R
    # virola + cabezas (perfil de revolución alrededor de X)
    head = [(0.0, 0.13), (0.42, 0.112), (0.51, 0.08), (0.548, 0.042), (R, 0.0)]     # cabeza toriesférica (corona + nudillo)
    prof = [(rr, -Ls / 2 - hz) for (rr, hz) in head] + [(R, Ls / 2 - 0.0)] + [(rr, Ls / 2 + hz) for (rr, hz) in reversed(head[:-1])]
    lathe(mb, prof, seg=48, mat="enamel", M=_T(0, 0, zc) @ _Ry(90), caps=False)
    for x in (-Ls / 2, Ls / 2):                          # cordones de soldadura cabeza-virola
        with mb.soft():                                  # cordón de soldadura (sección redonda, no prisma)
            ring(mb, _T(x, 0, zc) @ _Ry(90), R + 0.0008, 0.0035, mat="enamel", n=96, seg=8)
    _box(mb, (-Ls / 2, -0.004, zc - R - 0.0015), (Ls / 2, 0.004, zc - R + 0.002), "enamel", bevel=0.0015, seg=1)   # costura inferior
    # silletas: cuna curva + alma + placa base + cartelas + anclas
    for xs_ in (-0.58, 0.58):
        arc = []
        for k in range(13):
            a = -PI / 2 - math.radians(60) + math.radians(120) * k / 12
            arc.append((xs_, (R + 0.005) * math.cos(a), zc + (R + 0.005) * math.sin(a)))
        sweep_frame(mb, [(-0.006, -0.08), (0.006, -0.08), (0.006, 0.08), (-0.006, 0.08)], arc, "cable", up=(1, 0, 0))
        ys = (R + 0.005) * math.cos(-PI / 2 - math.radians(60))
        web = [(-abs(ys) - 0.04, 0.0)]
        for k in range(13):
            a = -PI / 2 - math.radians(60) + math.radians(120) * k / 12
            web.append(((R + 0.01) * math.cos(a), zc + (R + 0.01) * math.sin(a)))
        web += [(abs(ys) + 0.04, 0.0)]
        web = [(-abs(ys) - 0.04, 0.012)] + [(y, max(z, 0.012)) for (y, z) in web[1:-1]] + [(abs(ys) + 0.04, 0.012)]
        mb.plate([(y, z) for (y, z) in reversed(web)], 0.012, "cable", m=_T(xs_ + 0.006, 0, 0) @ _Rz(90) @ _Rx(90))
        _box(mb, (xs_ - 0.09, -abs(ys) - 0.07, 0.0), (xs_ + 0.09, abs(ys) + 0.07, 0.012), "cable", bevel=0.003, seg=1)
        for sy in (-1, 1):
            for dx in (-0.05, 0.05):
                bolt(mb, _T(xs_ + dx, sy * (abs(ys) + 0.035), 0.012), d=0.016, mat="galvanized", seg=24)
    # orejas de izaje
    for x in (-0.75, 0.75):
        holed(mb, _T(x - 0.006, 0, zc + R - 0.01) @ _Ry(90) @ _Rz(90), (0, 0.04, 0.04, 0.045, (0.03, 0.03, 0.002, 0.002)),
              (0, 0.05, 0.015, 0.015, 0.015), 0.012, re_o=0.002, re_i=0.003, n=16, mat="enamel", ne=1)
    zt = zc + R
    # boca de llenado con tapa con candado
    lathe(mb, [(0.05, zt - 0.02), (0.05, zt + 0.06), (0.055, zt + 0.062), (0.055, zt + 0.075)], seg=SEG, mat="steel",
          M=_T(-0.45, 0, 0), caps=False)
    lathe(mb, [(0.058, zt + 0.075), (0.058, zt + 0.1), (0.05, zt + 0.108), (0.0, zt + 0.11)], seg=SEG, mat="steel", M=_T(-0.45, 0, 0),
          caps=True)
    # venteo normal (tubo 2" con hongo)
    lathe(mb, [(0.03, zt - 0.02), (0.03, zt + 0.45), (0.036, zt + 0.452), (0.036, zt + 0.47)], seg=SEG, mat="steel", M=_T(0.2, 0.22, 0),
          caps=False)
    lathe(mb, [(0.03, zt + 0.47), (0.085, zt + 0.48), (0.088, zt + 0.49), (0.07, zt + 0.53), (0.0, zt + 0.545)], seg=SEG, mat="steel",
          M=_T(0.2, 0.22, 0), caps=True)
    # venteo de emergencia (tapa de presión)
    lathe(mb, [(0.085, zt - 0.02), (0.085, zt + 0.04), (0.11, zt + 0.042), (0.11, zt + 0.06), (0.095, zt + 0.1), (0.04, zt + 0.12),
               (0.0, zt + 0.122)], seg=SEG, mat="steel", M=_T(0.55, -0.1, 0), caps=False)
    # indicador de nivel de carátula
    lathe(mb, [(0.03, zt - 0.02), (0.03, zt + 0.08), (0.06, zt + 0.08), (0.06, zt + 0.085)], seg=SEG, mat="steel", M=_T(-0.1, -0.15, 0),
          caps=False)
    _dial(mb, _T(-0.1, -0.15, zt + 0.12) @ _Rx(80), r=0.05, depth=0.03, needle=float(r.uniform(-30, 30)))
    mb.cyl((-0.1, -0.15, zt + 0.085), (-0.1, -0.15 - 0.005, zt + 0.12), 0.012, seg=24, mat="steel")
    # monitor intersticial
    lathe(mb, [(0.02, zt - 0.02), (0.02, zt + 0.05), (0.026, zt + 0.052), (0.026, zt + 0.07), (0.0, zt + 0.072)], seg=SEG,
          mat="sign_red", M=_T(0.75, 0.12, 0), caps=False)
    # alimentación y retorno con válvulas de bola
    for k, xx in enumerate((-0.2, -0.05)):
        lathe(mb, [(0.016, zt - 0.02), (0.016, zt + 0.05), (0.022, zt + 0.052), (0.022, zt + 0.1), (0.016, zt + 0.102), (0.016, zt + 0.14)],
              seg=24, mat="steel", M=_T(xx, 0.3, 0), caps=False)
        _box(mb, (xx - 0.004, 0.3, zt + 0.07), (xx + 0.004, 0.3 + 0.1, zt + 0.08), "sign_red", bevel=0.002, seg=1)
        wire(mb, [(xx, 0.3, zt + 0.14), (xx, 0.3, zt + 0.2), (xx, R + 0.2, zt + 0.1), (xx, R + 0.22, 0.012), (xx - 0.3, R + 0.4, 0.012)],
             0.0095, mat="rubber", bend=0.08, seg=13, nseg=3)
    # placas en relieve
    for xx, txt, sz in ((-0.2, "DIESEL", 0.06),):
        a0 = -PI / 2
        Mp = _T(xx, -R * math.cos(math.radians(20)), zc + R * math.sin(math.radians(20))) @ _Rx(90 - 20)
        _box(mb, (-0.22, -0.045, -0.002), (0.22, 0.045, 0.0012), "sign_white" if txt == "DIESEL" else "sign_red", bevel=0.0008, seg=1, m=Mp)
        label(mb, txt, sz, "sign_red" if txt == "DIESEL" else "sign_white", Mp @ _T(0, -sz * 0.36, 0.0012), depth=0.0012, bold=True,
              res=6)
    # zapata de tierra en la silleta
    _box(mb, (0.58 + 0.012, -0.05, 0.05), (0.58 + 0.02, -0.02, 0.08), "copper", bevel=0.0015, seg=1)
    wire(mb, [(0.6, -0.035, 0.06), (0.65, -0.035, 0.04), (0.7, -0.08, 0.004), (0.9, -0.15, 0.004)], 0.0045, mat="copper", bend=0.03, seg=13,
         nseg=4)
    return mb


# ================================================================================================ H-frame de acometida
def _ubolt(mb, x, z, R_post, y_back, y_front, r=0.005):
    """Abrazadera de tubo para unistrut (fleje de 1" × 12 ga): rodea el poste por detrás, sus orejas entran a la boca del canal
    y aprietan con tornillo y tuerca de resorte; tuercas visibles al frente."""
    Rb = R_post + 0.0018
    pts = [(x - Rb - 0.012, y_front + 0.004, z), (x - Rb, y_front + 0.004, z), (x - Rb, 0.0, z)]
    for k in range(1, 9):
        a = PI - PI * k / 9
        pts.append((x + Rb * math.cos(a), Rb * math.sin(a), z))
    pts += [(x + Rb, 0.0, z), (x + Rb, y_front + 0.004, z), (x + Rb + 0.012, y_front + 0.004, z)]
    sweep_frame(mb, [(-0.0014, -0.0125), (0.0014, -0.0125), (0.0014, 0.0125), (-0.0014, 0.0125)], _dedupe(pts), "galvanized",
                up=(0, 0, 1))
    for sx in (-1, 1):
        hexnut(mb, _T(x + sx * (Rb + 0.007), y_front, z) @ _Rx(90), s=0.0143, h=0.008, mat="galvanized")


def _conduit_strap(mb, x, z, Rc, yc, yf):
    """Abrazadera de dos orejas para conduit, atornillada al unistrut (cara frontal yf), conduit con eje en (x, yc)."""
    Rb = Rc + 0.0015
    pts = [(x - Rb - 0.016, yf - 0.0015, z), (x - Rb, yf - 0.0015, z), (x - Rb, yc, z)]
    for k in range(1, 12):
        a = PI + PI * k / 12
        pts.append((x + Rb * math.cos(a), yc + Rb * math.sin(a), z))
    pts += [(x + Rb, yc, z), (x + Rb, yf - 0.0015, z), (x + Rb + 0.016, yf - 0.0015, z)]
    sweep_frame(mb, [(-0.0015, -0.011), (0.0015, -0.011), (0.0015, 0.011), (-0.0015, 0.011)], _dedupe(pts), "galvanized",
                up=(0, 0, 1))
    for sx in (-1, 1):
        hexnut(mb, _T(x + sx * (Rb + 0.009), yf - 0.003, z) @ _Rx(90), s=0.0143, h=0.007, mat="galvanized")


def meter_hframe(seed=0):
    """H-frame de acometida eléctrica del sitio (origen: piso al centro; equipos al frente -Y). Dos postes galvanizados 2-7/8"
    OD en dados de concreto con tapones, tres canales unistrut 1-5/8" con abrazaderas de tubo, base de medidor ringless 200 A
    (catálogos Square D / Eaton: 14 × 11 × 4-3/8") con medidor digital de domo, interruptor de seguridad NEMA 3R con palanca
    lateral y portacandado, niple con contratuercas entre ambos, tubos conduit rígidos de 2" con coples y abrazaderas que bajan
    al piso, varilla de tierra con conector y conductor de cobre, etiquetas de advertencia en relieve."""
    r = rng(seed)
    mb = MB()
    Rp = R_TERM
    xp = 0.45
    ztop = 2.0
    for sx in (-1, 1):
        footing(mb, sx * xp, 0.0, Rp, 0.17, seed=seed * 3 + sx)
        pipe(mb, (sx * xp, 0, -0.05), (sx * xp, 0, ztop), Rp, caps=False)
        lathe(mb, [(Rp + 0.0022, ztop - 0.03), (Rp + 0.0022, ztop + 0.004), (Rp * 0.85, ztop + 0.016), (0.0, ztop + 0.02)], seg=SEG,
              mat="galvanized", M=_T(sx * xp, 0, 0), caps=False)
    ys = -Rp - 0.0018 - 0.0032                           # cara trasera de los canales (pegados al frente de los postes)
    zs = (0.5, 1.4)                                      # canal bajo: abrazaderas de conduit; canal alto: medidor y switch
    for z in zs:
        strut(mb, (-xp - 0.12, ys - 0.0413, z), (xp + 0.12, ys - 0.0413, z), up=(0, 1, 0))
        for sx in (-1, 1):
            _ubolt(mb, sx * xp, z, Rp, ys, ys - 0.0413)
    yf = ys - 0.0413                                     # cara frontal de los canales
    # base de medidor (lado izquierdo)
    xm, zm = -0.24, 1.42
    Mm = _MF(xm, yf, zm)
    slab(mb, Mm @ _T(0, 0, 0.0), 0.28, 0.36, 0.11, rc=0.012, re=0.004, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, Mm @ _T(0, 0.005, 0.11), 0.27, 0.34, 0.006, rc=0.012, re=0.002, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, Mm @ _T(0, 0.17, 0.0), 0.30, 0.04, 0.125, rc=0.006, re=0.003, mat="galvanized", nc=2, ne=1, re0=0.0, cap0=False)
    lathe(mb, [(0.088, 0.115), (0.094, 0.118), (0.094, 0.126), (0.086, 0.128)], seg=SEG, mat="galvanized", M=Mm @ _T(0, 0.03, 0),
          caps=False)
    Mt = Mm @ _T(0, 0.03, 0.126)                         # medidor digital: base, anillo, domo de vidrio, display
    lathe(mb, [(0.0, 0.0), (0.087, 0.0), (0.087, 0.03), (0.075, 0.034)], seg=SEG, mat="plastic", M=Mt, caps=False)
    lathe(mb, [(0.075, 0.034), (0.075, 0.105), (0.068, 0.125), (0.045, 0.136), (0.0, 0.139)], seg=SEG, mat="glass", M=Mt, caps=False)
    _box(mb, (-0.035, 0.005, 0.08), (0.035, 0.03, 0.084), "cable", bevel=0.0, m=Mt)
    _box(mb, (-0.04, -0.035, 0.07), (0.04, -0.01, 0.074), "sign_white", bevel=0.0, m=Mt)
    for k in range(2):                                   # tornillos del sello
        screw(mb, Mm @ _T(-0.1 + 0.2 * k, -0.15, 0.116), r=0.004, mat="steel", seg=16)
    # interruptor de seguridad (lado derecho)
    xd, zd = 0.22, 1.30
    Md = _MF(xd, yf, zd)
    slab(mb, Md @ _T(0, 0, 0.0), 0.30, 0.48, 0.16, rc=0.01, re=0.004, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, Md @ _T(0, -0.006, 0.16), 0.288, 0.455, 0.008, rc=0.01, re=0.003, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    slab(mb, Md @ _T(0, 0.235, 0.0), 0.33, 0.035, 0.18, rc=0.006, re=0.003, mat="galvanized", nc=2, ne=1, re0=0.0, cap0=False)
    for zz in (-0.15, 0.15):                             # bisagras de la tapa
        lathe(mb, [(0.006, -0.03), (0.006, 0.03)], seg=24, mat="galvanized", M=Md @ _T(-0.148, zz, 0.164) @ _Rx(90), caps=True)
    Mh = _T(xd + 0.15, yf - 0.08, zd + 0.06)             # palanca lateral de operación con portacandado
    lathe(mb, [(0.0, 0.0), (0.03, 0.0), (0.03, 0.012), (0.0, 0.015)], seg=SEG, mat="cable", M=Mh @ _Ry(90))
    rtube(mb, (xd + 0.165, yf - 0.08, zd + 0.06), (xd + 0.165, yf - 0.16, zd + 0.17), 0.016, 0.03, "cable", up=(1, 0, 0), r=0.004)
    rtube(mb, (xd + 0.165, yf - 0.16, zd + 0.17), (xd + 0.165, yf - 0.165, zd + 0.24), 0.024, 0.034, "sign_red", up=(1, 0, 0), r=0.008)
    holed(mb, _T(xd + 0.151, yf - 0.03, zd + 0.15) @ _Ry(90), (0, 0, 0.02, 0.012, 0.004), (0, 0, 0.006, 0.006, 0.006), 0.004, re_o=0.001,
          re_i=0.001, n=12, mat="galvanized", ne=1)
    # etiquetas en relieve
    for (M_, txt, sz, bg, fg) in ((Md @ _T(0, 0.10, 0.168), "WARNING", 0.024, "paint_yellow", "cable"),
                                  (Mm @ _T(0, -0.13, 0.117), "METER", 0.016, "sign_white", "cable")):
        w_ = len(txt) * sz * 0.72 + 0.02
        _box(mb, (-w_ / 2, -sz * 0.9, -0.0004), (w_ / 2, sz * 0.9, 0.0008), bg, bevel=0.0004, seg=1, m=M_)
        label(mb, txt, sz, fg, M_ @ _T(0, -sz * 0.36, 0.0008), depth=0.001, bold=True, res=6)
    # niple entre medidor y switch, conduits rígidos de 2" al piso con coples y abrazaderas
    Rc = 2.375 * IN / 2
    yc = yf - 0.06
    pipe(mb, (xm + 0.14, yc, zm - 0.06), (xd - 0.15, yc, zm - 0.06), 1.315 * IN / 2, mat="galvanized", caps=False)
    for xx in (xm + 0.14, xd - 0.15):
        lathe(mb, [(0.0185, -0.004), (0.026, -0.004), (0.026, 0.004), (0.0185, 0.004)], seg=6, mat="galvanized",
              M=_T(xx + (0.006 if xx < 0 else -0.006), yc, zm - 0.06) @ _Ry(90), phase=PI / 6, caps=True)
    for (xx, z_) in ((xm, zm - 0.18), (xd, zd - 0.24)):
        pipe(mb, (xx, yc, z_), (xx, yc, -0.05), Rc, caps=False)
        lathe(mb, [(Rc + 0.0005, z_ - 0.02), (Rc + 0.004, z_ - 0.018), (Rc + 0.004, z_), (Rc * 0.75, z_ + 0.004)], seg=SEG,
              mat="galvanized", M=_T(xx, yc, 0), caps=False)
        zc_ = 0.55
        lathe(mb, [(Rc + 0.0005, zc_ - 0.035), (Rc + 0.004, zc_ - 0.033), (Rc + 0.004, zc_ + 0.033), (Rc + 0.0005, zc_ + 0.035)], seg=SEG,
              mat="galvanized", M=_T(xx, yc, 0), caps=False)
        _conduit_strap(mb, xx, zs[0], Rc, yc, yf)
    # varilla de tierra con conector y conductor de cobre desde el switch
    gx, gy = 0.62, -0.25
    lathe(mb, [(0.008, -0.05), (0.008, 0.06), (0.006, 0.065), (0.0, 0.066)], seg=24, mat="copper", M=_T(gx, gy, 0), caps=False)
    lathe(mb, [(0.0075, 0.02), (0.014, 0.022), (0.014, 0.05), (0.0075, 0.052)], seg=24, mat="copper", M=_T(gx, gy, 0), caps=True)
    wire(mb, [(xd + 0.1, yf - 0.02, zd - 0.24), (xd + 0.1, yf - 0.03, 0.35), (gx - 0.02, gy + 0.02, 0.12), (gx - 0.0, gy, 0.037)],
         0.0042, mat="copper", bend=0.08, seg=13, nseg=4)
    return mb


# ============================================================================================================ poste de luz
def led_flood(mb, M):
    """Reflector LED de 150 W (~0,36 × 0,30 × 0,07 m, catálogos RAB / Stanpro): carcasa de aluminio inyectado con aletas
    disipadoras, marco y cristal templado, yugo con perillas y prensaestopa. M: centro de la carcasa, cristal hacia -Z local."""
    w, d, t = 0.34, 0.28, 0.05
    slab(mb, M @ _T(0, 0, -t / 2), w, d, t, rc=0.02, re=0.008, mat="aluminium", nc=3, ne=2)
    rrframe(mb, M @ _T(0, 0, -t / 2 - 0.006) @ _Rx(180) @ _T(0, 0, -0.006), (0, 0, w - 0.01, d - 0.01, 0.018), (0, 0, w - 0.05, d - 0.05, 0.008),
            0.006, re_o=0.003, re_i=0.002, n=3, ne=1, mat="aluminium")
    _box(mb, (-(w - 0.05) / 2, -(d - 0.05) / 2, -t / 2 - 0.004), ((w - 0.05) / 2, (d - 0.05) / 2, -t / 2 - 0.002), "glass", bevel=0.0, m=M)
    for k in range(9):                                   # aletas disipadoras
        x = -0.14 + 0.28 * k / 8
        _box(mb, (x - 0.0018, -d / 2 + 0.025, t / 2 - 0.002), (x + 0.0018, d / 2 - 0.025, t / 2 + 0.03), "aluminium", bevel=0.0012, seg=1,
               m=M)
    for sx in (-1, 1):                                   # yugo
        _box(mb, (sx * (w / 2 + 0.006) - 0.003, -0.02, -0.01), (sx * (w / 2 + 0.006) + 0.003, 0.02, 0.09), "aluminium", bevel=0.0015,
               seg=1, m=M)
        lathe(mb, [(0.0, 0.0), (0.016, 0.0), (0.016, 0.012), (0.012, 0.016), (0.0, 0.016)], seg=24, mat="cable",
              M=M @ _T(sx * (w / 2 + 0.009), 0, 0.0) @ _Ry(90 * sx))
    _box(mb, (-(w / 2 + 0.009), -0.02, 0.087), ((w / 2 + 0.009), 0.02, 0.095), "aluminium", bevel=0.002, seg=1, m=M)


def cctv_bullet(mb, A, d):
    """Cámara bala IP: cuerpo de 24 lados con visera curva, cristal frontal y anillo de LEDs IR, colgada de una rótula en el
    punto A (extremo del brazo); d = dirección de vista (unitaria, con inclinación hacia abajo)."""
    A, d = Vector(A), Vector(d).normalized()
    lathe(mb, [(0.0, -0.012), (0.014, -0.012), (0.018, 0.0), (0.014, 0.012), (0.0, 0.014)], seg=24, mat="sign_white", M=_T(*A))
    C = A + Vector((0, 0, -0.058))
    pipe(mb, A - Vector((0, 0, 0.006)), C + Vector((0, 0, 0.03)), 0.009, mat="sign_white", caps=False)
    Fc = frame_x(C - d * 0.09, C + d * 0.13, up=(0, 0, 1)) @ _Ry(90)
    revolve(mb, [(0.0, 0.0), (0.03, 0.0), (0.038, 0.012), (0.038, 0.205), (0.035, 0.215), (0.033, 0.215), (0.033, 0.212), (0.0, 0.212)],
            ["sign_white"] * 6 + ["cable"], seg=SEG, M=Fc)
    lathe(mb, [(0.0, 0.212), (0.012, 0.212), (0.012, 0.215), (0.0, 0.2155)], seg=24, mat="glass", M=Fc, caps=False)
    for k in range(6):
        a = 2 * PI * k / 6
        lathe(mb, [(0.0, 0.212), (0.004, 0.212), (0.004, 0.2135), (0.0, 0.214)], seg=12, mat="sign_red",
              M=Fc @ _T(0.022 * math.cos(a), 0.022 * math.sin(a), 0.0), caps=False)
    arc = [(-0.046 * math.cos(t), 0.046 * math.sin(t)) for t in [math.radians(-70 + 140 * k / 10) for k in range(11)]]
    prof = arc + [(x * 0.95, y * 0.95) for (x, y) in reversed(arc)]
    loft_rings(mb, [[Vector((x, y, zz)) for (x, y) in prof] for zz in (-0.005, 0.24)], "sign_white", M=Fc)
    _box(mb, (-0.0442, -0.006, 0.02), (-0.0372, 0.006, 0.2), "sign_white", bevel=0.001, seg=1, m=Fc)   # riel que sujeta la visera


def light_pole(h=6.0, seed=0, cctv=True):
    """Poste de alumbrado del recinto (origen: piso al centro). Poste redondo de acero galvanizado cónico (Ø 140 -> 90 mm,
    catálogos de postes de 20 ft / 6 m) sobre placa base con 4 anclas en dado de concreto con grout, registro de mano con tapa
    atornillada, tapón superior y espiga 2-3/8" con brazo y reflector LED de 150 W orientado hacia el recinto (+Y) y abajo 35°;
    con cctv, cámara bala IP en brazo a 4,2 m apuntando hacia la puerta (-Y) con caja de conexiones, flejes y cable que entra
    al poste por un pasacables."""
    mb = MB()
    zb = anchor_base(mb, 0.0, 0.0, plate=0.28, t=0.022, pier_r=0.24, pier_h=0.2, R_post=0.07, bolt_off=0.1, seed=seed)
    R0, R1 = 0.07, 0.045
    lathe(mb, [(R0, zb - 0.002), (R1, h), (R1 * 0.95, h + 0.006), (0.032, h + 0.01), (0.0302, h + 0.012)], seg=SEG, mat="galvanized",
          caps=False)
    ring(mb, _T(0, 0, zb + 0.004), R0 + 0.001, 0.004, n=SEG, seg=4)
    # registro de mano
    zh = zb + 0.45
    Rh = R0 - (R0 - R1) * (zh - zb) / (h - zb)
    Mh = _T(0, -Rh, zh) @ _Rx(90)
    slab(mb, Mh @ _T(0, 0, -0.004), 0.07, 0.16, 0.008, rc=0.02, re=0.003, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    for zz in (-0.06, 0.06):
        screw(mb, Mh @ _T(0, zz, 0.004), r=0.004, mat="steel", seg=16)
    # espiga, brazo y reflector
    pipe(mb, (0, 0, h + 0.01), (0, 0, h + 0.11), 0.0302, caps=True)
    pipe(mb, (0, 0, h + 0.085), (0, 0.32, h + 0.085), 0.0302, caps=True)
    lathe(mb, [(0.0302, -0.03), (0.04, -0.028), (0.04, 0.028), (0.0302, 0.03)], seg=SEG, mat="galvanized", M=_T(0, 0, h + 0.085),
          caps=False)
    K = Vector((0.0, 0.32, h + 0.085))                   # nudillo del slipfitter en la punta del brazo
    lathe(mb, [(0.0302, -0.035), (0.036, -0.033), (0.036, 0.02), (0.03, 0.026), (0.0, 0.027)], seg=SEG, mat="aluminium",
          M=_T(*K) @ _Rx(-90) @ _T(0, 0, -0.01))
    Rf = _Rx(45)
    led_flood(mb, _T(*(K - Rf.to_3x3() @ Vector((0, 0, 0.091)))) @ Rf)
    wire(mb, [(0.03, 0.30, h + 0.075), (0.06, 0.33, h + 0.03), (0.15, 0.36, h + 0.0)], 0.0045, mat="cable", bend=0.02, seg=13, nseg=3)
    if cctv:
        zc = 4.2
        Rc_ = R0 - (R0 - R1) * (zc - zb) / (h - zb)
        for dz in (-0.06, 0.06):                         # flejes inoxidables
            ring(mb, _T(0, 0, zc + dz), Rc_ + 0.0012, 0.0012, n=SEG, seg=4, mat="steel")
        Mj = _T(0, -Rc_, zc) @ _Rx(90)                  # caja de conexiones redonda contra el poste y brazo
        lathe(mb, [(0.0, 0.0), (0.075, 0.0), (0.075, 0.045), (0.07, 0.05), (0.0, 0.05)], seg=SEG, mat="sign_white", M=Mj)
        pipe(mb, Mj @ Vector((0, 0.0, 0.05)), Mj @ Vector((0, 0.0, 0.16)), 0.016, mat="sign_white", caps=True)
        A = Mj @ Vector((0, -0.014, 0.17))
        a15 = math.radians(18)
        cctv_bullet(mb, A, (0.25, -math.cos(a15), -math.sin(a15)))
        wire(mb, [(0.05, -Rc_ - 0.01, zc - 0.04), (0.06, -Rc_ - 0.008, zc - 0.25), (0.02, -Rc_ - 0.004, zc - 0.32),
                  (0.0, -Rc_ + 0.002, zc - 0.33)], 0.003, mat="cable", bend=0.03, seg=13, nseg=3)
    return mb


# ================================================================================================================ letreros
def _zip_tie(mb, x, z, t):
    """Cincho de nylon negro que pasa por dos barrenos de la placa y abraza un alambre de la malla detrás (y > 0)."""
    pts = [(x - 0.007, -t - 0.0007, z), (x - 0.007, 0.004, z), (x - 0.004, 0.0115, z), (x + 0.004, 0.0115, z), (x + 0.007, 0.004, z),
           (x + 0.007, -t - 0.0007, z), (x + 0.0, -t - 0.0011, z)]
    sweep_frame(mb, [(-0.0006, -0.0023), (0.0006, -0.0023), (0.0006, 0.0023), (-0.0006, 0.0023)], pts, "cable", up=(0, 0, 1),
                caps=True)
    _box(mb, (x - 0.0105, -t - 0.0045, z - 0.003), (x - 0.0045, -t - 0.0005, z + 0.003), "cable", bevel=0.0)
    _box(mb, (x - 0.0175, -t - 0.0034, z - 0.0022), (x - 0.0105, -t - 0.0022, z + 0.0022), "cable", bevel=0.0, seg=1)


def _sign_base(w, h, face, mount="zip", t=0.0016, rc=0.012):
    """Placa de aluminio de 1,6 mm con cantos redondeados y cara impresa (capa de 0,3 mm); origen: espalda en y = 0, centro
    inferior; la cara mira a -Y. mount: 'zip' (2 cinchos a la malla en las esquinas superiores) o 'rivet' (4 remaches)."""
    mb = MB()
    slab(mb, _MF(0, 0, 0) @ _T(0, h / 2, 0), w, h, t, rc=rc, re=0.0006, mat="aluminium", nc=2, ne=1)
    slab(mb, _MF(0, -t + 0.0001, 0) @ _T(0, h / 2, 0), w - 0.004, h - 0.004, 0.0004, rc=rc - 0.002, re=0.0001, mat=face, nc=2, ne=1,
         re0=0.0, cap0=False)
    corners = [(sx * (w / 2 - 0.016), z) for sx in (-1, 1) for z in (0.016, h - 0.016)]
    if mount == "zip":
        for (x, z) in corners:
            if z > h / 2:
                _zip_tie(mb, x, z, t)
    else:
        for (x, z) in corners:
            lathe(mb, [(0.0043, -0.0002), (0.0043, 0.0005), (0.0032, 0.0013), (0.0, 0.0017)], seg=16, mat="aluminium",
                  M=_MF(x, -t - 0.0003, z), caps=False)
    return mb


def signs():
    """Letreros del sitio (dict nombre -> MB), placas de aluminio con cara impresa y texto en relieve de 1,2 mm (inglés, sin
    marcas). Origen de cada uno: espalda en y = 0 (malla, poste o muro), centro inferior; la cara mira a -Y.
    - 'AUTHORIZED PERSONNEL ONLY' 300 × 200, blanco con marco rojo, 2 cinchos (malla);
    - 'DANGER HIGH VOLTAGE' 254 × 178 (formato ANSI: banda negra con óvalo rojo 'DANGER'), 4 remaches;
    - 'RF EXPOSURE: DO NOT CLIMB' 254 × 178, amarillo con triángulo genérico de advertencia, 2 cinchos;
    - 'NO TRESPASSING' 300 × 150, blanco con letras rojas, 2 cinchos;
    - 'SITE ID 2047' 200 × 100, aluminio con letras negras, 4 remaches."""
    out = {}
    t = 0.0016
    yf = -t - 0.0004                                   # cara impresa

    def txt(mb, s, size, mat, x, z, bold=True, maxw=0.25):
        """La tipografía de señalización es más angosta que la de Blender: se agranda 30 % (como en un letrero real, el texto
        llena la placa) sin pasar de `maxw`."""
        sz = size * 1.3
        probe = MB()
        w = label(probe, s, sz, mat, _MF(x, yf, z), depth=0.0012, bold=bold, res=RES)
        if w > maxw:
            probe = MB()
            label(probe, s, sz * maxw / w, mat, _MF(x, yf, z), depth=0.0012, bold=bold, res=RES)
        mb.join(probe)

    # AUTHORIZED PERSONNEL ONLY
    mb = _sign_base(0.30, 0.20, "sign_red")
    slab(mb, _MF(0, yf + 0.0001, 0.0) @ _T(0, 0.10, 0), 0.272, 0.172, 0.0003, rc=0.006, re=0.0001, mat="sign_white", nc=2, ne=1, re0=0.0,
         cap0=False)
    for k, s_ in enumerate(("AUTHORIZED", "PERSONNEL", "ONLY")):
        txt(mb, s_, 0.034, "cable", 0.0, 0.135 - k * 0.048, maxw=0.255)
    out["AUTHORIZED PERSONNEL ONLY"] = mb
    # DANGER HIGH VOLTAGE (encabezado tipo ANSI genérico)
    mb = _sign_base(0.254, 0.178, "sign_white", mount="rivet")
    _box(mb, (-0.119, yf - 0.0002, 0.112), (0.119, yf + 0.0001, 0.17), "cable", bevel=0.0, m=None)
    mb.plate(rr_pts(0.17, 0.042, 0.02, n=4), 0.0003, "sign_red", m=_MF(0, yf - 0.0002, 0.141) @ _T(0, 0, 0.0))
    txt(mb, "DANGER", 0.03, "sign_white", 0.0, 0.1295, maxw=0.15)
    txt(mb, "HIGH", 0.034, "cable", 0.0, 0.066, maxw=0.22)
    txt(mb, "VOLTAGE", 0.034, "cable", 0.0, 0.02, maxw=0.22)
    out["DANGER HIGH VOLTAGE"] = mb
    # RF EXPOSURE: DO NOT CLIMB
    mb = _sign_base(0.254, 0.178, "paint_yellow")
    tri = [(0.0, 0.05), (-0.044, -0.026), (0.044, -0.026)]
    mb.plate(tri, 0.0003, "cable", m=_MF(-0.075, yf - 0.0001, 0.11))
    mb.plate([(0.0, 0.034), (-0.031, -0.0175), (0.031, -0.0175)], 0.0003, "paint_yellow", m=_MF(-0.075, yf - 0.0003, 0.11))
    _box(mb, (-0.075 - 0.0035, yf - 0.0012, 0.104), (-0.075 + 0.0035, yf - 0.0003, 0.132), "cable", bevel=0.0)
    _box(mb, (-0.075 - 0.0035, yf - 0.0012, 0.094), (-0.075 + 0.0035, yf - 0.0003, 0.1005), "cable", bevel=0.0)
    txt(mb, "RF", 0.04, "cable", 0.05, 0.115, maxw=0.10)
    txt(mb, "EXPOSURE", 0.028, "cable", 0.0, 0.058, maxw=0.22)
    txt(mb, "DO NOT CLIMB", 0.024, "cable", 0.0, 0.018, maxw=0.22)
    out["RF EXPOSURE: DO NOT CLIMB"] = mb
    # NO TRESPASSING
    mb = _sign_base(0.30, 0.15, "sign_white")
    txt(mb, "NO", 0.05, "sign_red", 0.0, 0.08, maxw=0.26)
    txt(mb, "TRESPASSING", 0.033, "sign_red", 0.0, 0.03, maxw=0.265)
    out["NO TRESPASSING"] = mb
    # SITE ID 2047
    mb = _sign_base(0.20, 0.10, "aluminium", mount="rivet", rc=0.008)
    txt(mb, "SITE ID", 0.022, "cable", 0.0, 0.058, maxw=0.17)
    txt(mb, "2047", 0.032, "cable", 0.0, 0.02, maxw=0.17)
    out["SITE ID 2047"] = mb
    return out


def sign(name="SITE ID 2047"):
    """Un letrero de signs() por nombre (para revisión con tests/render_pieza.py)."""
    return signs()[name]


# ======================================================================================================= interior de caseta
U = 0.04445                                            # 1U de rack de 19"
W19 = 0.4826                                           # ancho de panel de 19"
RAIL_X = 0.2325                                        # eje de las columnas de barrenos: 465 mm entre centros (EIA-310)
HOLE = 0.0095                                          # barreno cuadrado de 9,5 mm (tuerca enjaulada)
HOLE_Z = (0.00635, 0.022225, 0.0381)                   # centros dentro de cada U: 1/4", 7/8", 1-1/2" (5/8" - 5/8" - 1/2")


def _cells(mb, x0, z0, cols, rows, cw, ch, gap=0.0016, depth=0.0034, mat="cable", wall="cable", inner="rubber"):
    """Arreglo de puertos rehundidos en la cara y = 0 (mira a -Y) a partir de la esquina (x0, z0): fondo oscuro casi al ras y
    marco + divisiones que sobresalen `depth` (las celdas quedan hundidas). Puertos RJ45, LC/SC, SFP.
    Devuelve (ancho, alto, [(x, z) centro de cada celda, fila de abajo primero])."""
    W_ = cols * cw + (cols + 1) * gap
    H_ = rows * ch + (rows + 1) * gap
    mb.box((x0, -0.0003, z0), (x0 + W_, 0.002, z0 + H_), inner, bevel=0.0)
    for i in range(cols + 1):
        x = x0 + i * (cw + gap)
        mb.box((x, -depth, z0), (x + gap, 0.0, z0 + H_), wall, bevel=0.0)
    for j in range(rows + 1):
        z = z0 + j * (ch + gap)
        mb.box((x0, -depth, z), (x0 + W_, 0.0, z + gap), wall, bevel=0.0)
    ctr = [(x0 + gap + i * (cw + gap) + cw / 2, z0 + gap + j * (ch + gap) + ch / 2) for j in range(rows) for i in range(cols)]
    return W_, H_, ctr


def _leds(mb, xs, z, mats, r=0.0012):
    for x, m in zip(xs, mats):
        mb.box((x - r, -0.0009, z - r), (x + r, 0.0002, z + r), m, bevel=0.0)


def _led_state(r, err=0.04, amber=0.15, off=0.15):
    """Estado de un LED de equipo en servicio: casi todos verdes, alguno ámbar o apagado, rara vez rojo."""
    u = float(r.random())
    return "sign_red" if u < err else ("paint_yellow" if u < err + amber else ("cable" if u < err + amber + off else "sign_green"))


def _asset_tag(mb, r, x0, x1, z, w=0.024, h=0.008):
    """Etiqueta de inventario con código de barras (papel blanco de 0,4 mm con barras de 0,2 mm) en una posición al azar."""
    x = float(r.uniform(x0 + w / 2, x1 - w / 2))
    mb.box((x - w / 2, -0.0004, z - h / 2), (x + w / 2, 0.0, z + h / 2), "paper", bevel=0.0)
    k = 0
    xx = x - w / 2 + 0.002
    while xx < x + w / 2 - 0.003:
        bw = 0.0004 + 0.0004 * ((k * 7) % 3)
        mb.box((xx, -0.0006, z - h / 2 + 0.0015), (xx + bw, -0.0004, z + h / 2 - 0.0022), "cable", bevel=0.0)
        xx += bw + 0.0006 + 0.0003 * ((k * 5) % 2)
        k += 1


def _chassis(mb, nU, mat="cable", d=0.42, ears=True, ear_mat=None):
    """Chasis de equipo de rack de 19" (frente en y = 0 mirando a -Y, z de 0 a nU) con orejas atornilladas a los rieles con
    tornillo de cabeza redonda y tuerca enjaulada en el barreno cuadrado."""
    h = nU * U - 0.0008
    mb.box((-0.2165, 0.0, 0.0004), (0.2165, d, h + 0.0004), mat, bevel=0.0015, seg=1)
    if ears:
        for sx in (-1, 1):
            mb.box((sx * 0.2165 - (0.0 if sx > 0 else 0.0225) + (0.0 if sx < 0 else 0.0), -0.0025, 0.0004),
                   (sx * 0.2165 + (0.0225 if sx > 0 else 0.0), 0.0, h + 0.0004), ear_mat or mat, bevel=0.0008, seg=1)
            for zz in ([HOLE_Z[1]] if nU < 3 else [HOLE_Z[1], (nU - 1) * U + HOLE_Z[1]]):
                with mb.soft():
                    lathe(mb, [(0.0042, -0.0003), (0.0041, 0.0010), (0.0032, 0.0020), (0.0, 0.0025)], seg=16, mat="steel",
                          M=_T(sx * RAIL_X, -0.0025, zz) @ _Rx(90), caps=False)
                mb.box((sx * RAIL_X - 0.0024, -0.0049, zz - 0.0005), (sx * RAIL_X + 0.0024, -0.0044, zz + 0.0005), "cable", bevel=0.0)
    return h


def eq_switch(n=24, mat="cable", seed=None):
    """Switch de 1U con n puertos RJ45 (24 o 48) en dos filas, 2–4 SFP, LEDs de estado y etiqueta de inventario."""
    r = rng(seed if seed is not None else n)
    mb = MB()
    _chassis(mb, 1, mat)
    wall = "aluminium" if mat == "cable" else "cable"
    if n > 24:
        _, _, ports = _cells(mb, -0.205, 0.006, n // 2, 2, 0.0115, 0.0125, wall=wall)
        _cells(mb, 0.13, 0.006, 4, 1, 0.0135, 0.0095, wall="aluminium")
        leds_x = [0.135 + 0.008 * k for k in range(8)]
    else:
        _, _, ports = _cells(mb, -0.17, 0.006, n // 2, 2, 0.0115, 0.0125, wall=wall)
        _cells(mb, 0.13, 0.006, 2, 1, 0.0135, 0.0095, wall="aluminium")      # 2 SFP
        leds_x = [0.15, 0.158, 0.166, 0.174]
        _leds(mb, [-0.195, -0.187], 0.028, [_led_state(r), "sign_green"])
    _leds(mb, leds_x, 0.03, [_led_state(r) for _ in leds_x])
    if r.random() < 0.7:
        _asset_tag(mb, r, -0.2, -0.17 if n <= 24 else 0.12, 0.034 if n <= 24 else 0.0365, h=0.006)
    return mb, 1, dict(kind="sw", rj45=ports)


def eq_patch(n=24, seed=None):
    """Panel de parcheo de 1U (24 puertos) con tira de etiquetas rotulada a mano (trazos)."""
    r = rng(seed if seed is not None else n + 7)
    mb = MB()
    _chassis(mb, 1, "cable", d=0.08)
    _, _, ports = _cells(mb, -0.19, 0.012, n, 1, 0.0118, 0.0135, gap=0.0018, wall="cable", inner="rubber")
    mb.box((-0.19, -0.0012, 0.0045), (0.19, 0.0, 0.0105), "sign_white", bevel=0.0)
    for k in range(n):                                    # rótulos escritos en la tira (trazos de marcador)
        if r.random() < 0.8:
            x = -0.19 + 0.0018 + k * 0.0136 + 0.002
            mb.box((x, -0.0015, 0.0062), (x + float(r.uniform(0.004, 0.009)), -0.0012, 0.0072), "cable", bevel=0.0)
    return mb, 1, dict(kind="pp", rj45=ports)


def eq_odf(seed=None):
    """Charola de distribución de fibra (ODF) de 1U con 12 adaptadores LC dúplex azules; los ocupados llevan conector LC
    dúplex con bota amarilla."""
    r = rng(seed if seed is not None else 3)
    mb = MB()
    _chassis(mb, 1, "cable", d=0.3)
    for k in range(12):
        x = -0.17 + k * 0.026
        mb.box((x, -0.008, 0.007), (x + 0.02, 0.0, 0.037), "plastic_blue", bevel=0.0008, seg=1)
        mb.box((x + 0.003, -0.0085, 0.012), (x + 0.0085, -0.006, 0.032), "cable", bevel=0.0)
        mb.box((x + 0.0115, -0.0085, 0.012), (x + 0.017, -0.006, 0.032), "cable", bevel=0.0)
        if r.random() < 0.55:                             # conector LC dúplex enchufado con su clip y bota
            for dx in (0.0057, 0.0143):
                mb.box((x + dx - 0.0024, -0.022, 0.0175), (x + dx + 0.0024, -0.006, 0.0265), "plastic", bevel=0.0006, seg=1)
                with mb.soft():
                    mb.cyl((x + dx, -0.022, 0.022), (x + dx, -0.040, 0.022), 0.0028, seg=12, mat="paint_yellow", r1=0.0019)
            mb.box((x + 0.004, -0.024, 0.0265), (x + 0.016, -0.012, 0.0285), "plastic", bevel=0.0005, seg=1)
    return mb, 1, dict(kind="odf")


def eq_bbu(seed=None):
    """Unidad de banda base (BBU) de 2U: 6 tarjetas con jaladeras, puertos SFP (algunos con módulo y fibra) y LEDs, módulo de
    ventiladores con rejilla."""
    r = rng(seed if seed is not None else 5)
    mb = MB()
    _chassis(mb, 2, "aluminium", ear_mat="aluminium")
    for k in range(6):
        col, row = k % 3, k // 3
        x0 = -0.205 + col * 0.12
        z0 = 0.004 + row * 0.042
        mb.box((x0, -0.0025, z0), (x0 + 0.117, 0.0, z0 + 0.040), "aluminium", bevel=0.0006, seg=1)
        for sx in (0, 1):                           # jaladeras con tornillo cautivo
            xx = x0 + 0.004 + sx * 0.104
            mb.box((xx, -0.012, z0 + 0.006), (xx + 0.009, -0.0025, z0 + 0.034), "cable", bevel=0.0008, seg=1)
            with mb.soft():
                lathe(mb, [(0.0026, 0.0), (0.0026, 0.0025), (0.0018, 0.0034), (0.0, 0.0036)], seg=12, mat="steel",
                      M=_T(xx + 0.0045, -0.012, z0 + 0.030) @ _Rx(90), caps=False)
        _, _, sfp = _cells(mb, x0 + 0.02, z0 + 0.012, 3, 1, 0.0135, 0.0095, gap=0.0015, depth=0.003, wall="aluminium")
        for (sx_, sz_) in sfp:
            if r.random() < 0.5:                          # módulo SFP con jaladera de color y LC dúplex
                mb.box((sx_ - 0.0062, -0.012, sz_ - 0.0042), (sx_ + 0.0062, -0.002, sz_ + 0.0042), "aluminium", bevel=0.0006, seg=1)
                mb.box((sx_ - 0.006, -0.026, sz_ + 0.0028), (sx_ + 0.006, -0.012, sz_ + 0.0042), "plastic_blue", bevel=0.0004, seg=1)
                with mb.soft():
                    for dx in (-0.003, 0.003):
                        mb.cyl((sx_ + dx, -0.012, sz_), (sx_ + dx, -0.03, sz_ - 0.003), 0.0021, seg=12, mat="paint_yellow", r1=0.0017)
        _leds(mb, [x0 + 0.08, x0 + 0.087, x0 + 0.094], z0 + 0.03, ["sign_green", _led_state(r), "sign_red" if k == 4 else _led_state(r)])
    mb.box((0.155, -0.003, 0.004), (0.215, 0.0, 0.085), "aluminium", bevel=0.0008, seg=1)
    for k in range(9):
        z = 0.012 + k * 0.0082
        mb.box((0.161, -0.0042, z), (0.209, -0.003, z + 0.0035), "cable", bevel=0.0)
    if r.random() < 0.8:
        _asset_tag(mb, r, 0.157, 0.213, 0.008, w=0.02, h=0.006)
    return mb, 2, dict(kind="bbu")


def eq_router(seed=None):
    """Router / IDU de microondas de 1U con 8 SFP (algunos ocupados), 2 RJ45 de gestión, consola y LEDs."""
    r = rng(seed if seed is not None else 11)
    mb = MB()
    _chassis(mb, 1, "cable")
    _, _, sfp = _cells(mb, -0.12, 0.008, 8, 1, 0.0135, 0.0095, gap=0.0016, wall="aluminium")
    _, _, mgmt = _cells(mb, 0.05, 0.007, 2, 1, 0.0115, 0.0125, wall="aluminium")
    for (sx_, sz_) in sfp:
        if r.random() < 0.45:
            mb.box((sx_ - 0.0062, -0.012, sz_ - 0.0042), (sx_ + 0.0062, -0.002, sz_ + 0.0042), "aluminium", bevel=0.0006, seg=1)
            mb.box((sx_ - 0.006, -0.026, sz_ + 0.0028), (sx_ + 0.006, -0.012, sz_ + 0.0042), "sign_red" if r.random() < 0.3 else
                   "plastic_blue", bevel=0.0004, seg=1)
            with mb.soft():
                for dx in (-0.003, 0.003):
                    mb.cyl((sx_ + dx, -0.012, sz_), (sx_ + dx, -0.03, sz_ - 0.003), 0.0021, seg=12, mat="paint_yellow", r1=0.0017)
    _leds(mb, [-0.17, -0.162, -0.154, 0.12, 0.128], 0.026, ["sign_green", _led_state(r), _led_state(r), "sign_blue", "sign_green"])
    mb.box((0.15, -0.002, 0.012), (0.2, 0.0, 0.032), "aluminium", bevel=0.0005, seg=1)
    return mb, 1, dict(kind="rt", rj45=mgmt)


def eq_server(seed=None):
    """Servidor de 1U con 8 bahías de disco con jaladeras (alguna vacía con tapa), panel de control y LEDs."""
    r = rng(seed if seed is not None else 13)
    mb = MB()
    _chassis(mb, 1, "cable", d=0.6)
    for k in range(8):
        x = -0.205 + k * 0.042
        if k > 5 and r.random() < 0.5:                    # bahía vacía: tapa ciega ranurada
            mb.box((x, -0.002, 0.004), (x + 0.04, 0.0, 0.04), "cable", bevel=0.0006, seg=1)
            for j in range(4):
                mb.box((x + 0.005, -0.0025, 0.009 + j * 0.0075), (x + 0.035, -0.002, 0.012 + j * 0.0075), "rubber", bevel=0.0)
            continue
        mb.box((x, -0.003, 0.004), (x + 0.04, 0.0, 0.04), "aluminium", bevel=0.0006, seg=1)
        mb.box((x + 0.004, -0.0055, 0.008), (x + 0.03, -0.003, 0.014), "cable", bevel=0.0004, seg=1)
        _leds(mb, [x + 0.035], 0.034, [_led_state(r, err=0.01, amber=0.05, off=0.1)])
    mb.box((0.15, -0.0025, 0.006), (0.205, 0.0, 0.038), "aluminium", bevel=0.0006, seg=1)
    _leds(mb, [0.16, 0.168], 0.03, ["sign_blue", "sign_green"])
    if r.random() < 0.8:
        _asset_tag(mb, r, 0.151, 0.204, 0.013, w=0.02, h=0.006)
    return mb, 1, dict(kind="sv")


def eq_blank(nU=1):
    """Tapa ciega de nU con dobleces."""
    mb = MB()
    h = nU * U - 0.0008
    mb.box((-0.2405, -0.0022, 0.0004), (0.2405, 0.0, h + 0.0004), "cable", bevel=0.0008, seg=1)
    mb.box((-0.2165, 0.0, 0.0024), (0.2165, 0.012, h - 0.0016), "cable", bevel=0.0, seg=1)
    for sx in (-1, 1):                                    # tornillos a los rieles
        for zz in ([HOLE_Z[1]] if nU < 2 else [HOLE_Z[1], (nU - 1) * U + HOLE_Z[1]]):
            with mb.soft():
                lathe(mb, [(0.0042, -0.0003), (0.0041, 0.0010), (0.0032, 0.0020), (0.0, 0.0025)], seg=16, mat="steel",
                      M=_T(sx * RAIL_X, -0.0022, zz) @ _Rx(90), caps=False)
    return mb, nU


def eq_vent(nU=2):
    """Tapa ciega ventilada de nU con 8 ranuras troqueladas."""
    mb, _ = eq_blank(nU)
    h = nU * U
    for k in range(8):
        x = -0.17 + k * 0.045
        mb.box((x, -0.0032, 0.012), (x + 0.03, -0.0021, h - 0.012), "rubber", bevel=0.0)
    return mb, nU


def eq_brush(nU=1):
    """Panel pasacables de cepillo de 1U."""
    mb, _ = eq_blank(nU)
    mb.box((-0.2, -0.0034, 0.017), (0.2, -0.0021, 0.028), "rubber", bevel=0.0)
    return mb, nU


def eq_cm(nU=1):
    """Organizador horizontal de cables de nU con 9 dedos de puntas redondeadas."""
    mb = MB()
    h = nU * U - 0.0008
    mb.box((-0.2405, 0.0, 0.0004), (0.2405, 0.003, h + 0.0004), "cable", bevel=0.0008, seg=1)
    for k in range(9):
        x = -0.2 + k * 0.05
        mb.box((x - 0.004, -0.06, 0.006), (x + 0.004, 0.0, h - 0.004), "cable", bevel=0.0035, seg=2)
    return mb, nU


def eq_rectifier(seed=None):
    """Repisa de rectificadores de 2U: 4 módulos de 48 V con rejilla, jaladera y LEDs (uno puede faltar: tapa ciega) +
    controlador con display y teclas."""
    r = rng(seed if seed is not None else 17)
    mb = MB()
    _chassis(mb, 2, "sign_white", ear_mat="aluminium")
    empty = int(r.integers(0, 4)) if r.random() < 0.35 else -1
    for k in range(4):
        x0 = -0.21 + k * 0.083
        if k == empty:
            mb.box((x0, -0.0015, 0.003), (x0 + 0.081, 0.0, 0.085), "sign_white", bevel=0.0006, seg=1)
            continue
        mb.box((x0, -0.003, 0.003), (x0 + 0.081, 0.0, 0.085), "aluminium", bevel=0.0006, seg=1)
        for j in range(6):
            z = 0.02 + j * 0.0095
            mb.box((x0 + 0.01, -0.0042, z), (x0 + 0.071, -0.003, z + 0.004), "cable", bevel=0.0)
        mb.box((x0 + 0.025, -0.016, 0.006), (x0 + 0.056, -0.003, 0.014), "cable", bevel=0.002, seg=1)
        _leds(mb, [x0 + 0.06, x0 + 0.068, x0 + 0.076], 0.078, ["sign_green", _led_state(r, err=0.0, amber=0.1), _led_state(r, 0.02)])
    mb.box((0.124, -0.003, 0.003), (0.214, 0.0, 0.085), "sign_white", bevel=0.0006, seg=1)
    mb.box((0.132, -0.0045, 0.045), (0.206, -0.003, 0.077), "glass", bevel=0.0)
    mb.box((0.137, -0.0052, 0.05), (0.2, -0.0045, 0.072), "sign_blue", bevel=0.0)
    for k in range(4):
        mb.box((0.135 + k * 0.019, -0.008, 0.016), (0.148 + k * 0.019, -0.003, 0.03), "plastic", bevel=0.0015, seg=1)
    return mb, 2, dict(kind="rect")


def eq_dcdist(seed=None):
    """Distribución de CD de 2U: 12 interruptores termomagnéticos con palanca (alguno abierto) y tira de etiquetas."""
    r = rng(seed if seed is not None else 19)
    mb = MB()
    _chassis(mb, 2, "sign_white", ear_mat="aluminium")
    mb.box((-0.2, -0.002, 0.012), (0.2, 0.0, 0.074), "cable", bevel=0.0)
    for k in range(12):
        x = -0.195 + k * 0.0328
        mb.box((x, -0.022, 0.016), (x + 0.03, -0.002, 0.07), "sign_white", bevel=0.0015, seg=1)
        off = r.random() < 0.15
        mb.box((x + 0.011, -0.03, 0.04 + (-0.012 if off else 0.0)), (x + 0.019, -0.022, 0.054 + (-0.012 if off else 0.0)),
               "cable", bevel=0.0008, seg=1)
    mb.box((-0.2, -0.0015, 0.076), (0.2, 0.0, 0.084), "sign_white", bevel=0.0)
    return mb, 2, dict(kind="dcd")


def eq_battery(seed=None):
    """Módulo de batería de litio 48 V 100 Ah de 3U: jaladeras, display de estado, interruptor, bornes con tapas roja y negra,
    puertos de comunicación, rejilla."""
    r = rng(seed if seed is not None else 23)
    mb = MB()
    _chassis(mb, 3, "cable", d=0.48)
    for sx in (-1, 1):
        rtube(mb, (sx * 0.19, -0.03, 0.02), (sx * 0.19, -0.03, 0.115), 0.012, 0.012, "aluminium", up=(1, 0, 0), r=0.003)
        for zz in (0.02, 0.115):
            mb.box((sx * 0.19 - 0.008, -0.03, zz - 0.006), (sx * 0.19 + 0.008, 0.0, zz + 0.006), "aluminium", bevel=0.002, seg=1)
    mb.box((-0.15, -0.0025, 0.07), (-0.07, 0.0, 0.11), "cable", bevel=0.0005, seg=1)
    mb.box((-0.145, -0.0035, 0.077), (-0.075, -0.0025, 0.103), "sign_blue", bevel=0.0)
    mb.box((-0.04, -0.018, 0.075), (0.0, -0.002, 0.11), "plastic", bevel=0.0025, seg=1)
    mb.box((-0.026, -0.026, 0.083), (-0.014, -0.018, 0.103), "sign_red", bevel=0.0015, seg=1)
    for k, m in enumerate(("sign_red", "cable")):
        mb.box((0.03 + k * 0.05, -0.022, 0.02), (0.07 + k * 0.05, -0.002, 0.055), m, bevel=0.003, seg=1)
    _cells(mb, 0.03, 0.075, 2, 1, 0.0115, 0.0125, wall="aluminium")
    soc = int(r.integers(3, 6))
    _leds(mb, [-0.15 + k * 0.012 for k in range(5)], 0.05, ["sign_green" if k < soc else "cable" for k in range(4)] + [_led_state(r, 0.0, 0.3)])
    for k in range(5):
        mb.box((-0.15, -0.0012, 0.018 + k * 0.006), (-0.07, 0.0, 0.021 + k * 0.006), "rubber", bevel=0.0)
    return mb, 3, dict(kind="bat")


EQ = {"sw": eq_switch, "sw48": lambda seed=None: eq_switch(48, seed=seed), "pp": eq_patch, "odf": eq_odf, "bbu": eq_bbu,
      "rt": eq_router, "sv": eq_server, "b1": lambda seed=None: eq_blank(1), "b2": lambda seed=None: eq_blank(2),
      "cm": lambda seed=None: eq_cm(1), "rect": eq_rectifier, "dcd": eq_dcdist, "bat": eq_battery,
      "vent": lambda seed=None: eq_vent(2), "brush": lambda seed=None: eq_brush(1)}


def _eq(item, seed):
    """Normaliza un elemento de rack: clave de EQ (se arma una variante con su semilla), tupla (mb, nU[, info]) o None."""
    if item is None:
        return None
    it = EQ[item](seed=seed) if isinstance(item, str) else item
    return (it[0], it[1], it[2] if len(it) > 2 else {})


def _rail19(mb, M, sx, y0, z0, z1, mat="aluminium"):
    """Riel vertical de 19" (EIA-310) de lámina de 2 mm en L: cara frontal de 16 mm con barrenos cuadrados de 9,5 mm a paso
    5/8"-5/8"-1/2" por U (columna en x = sx·RAIL_X) y ala lateral de 22 mm hacia el fondo por el lado exterior. M: marco del
    rack; y0 = cara frontal del riel; z0 = base de la U 0. Una sola malla cerrada (rejilla de celdas con paredes en cada barreno)."""
    xc = sx * RAIL_X
    xa, xh0, xh1, xb = xc - 0.008, xc - HOLE / 2, xc + HOLE / 2, xc + 0.008
    xs = (xa, xh0, xh1, xb)
    nU = int(round((z1 - z0) / U))
    zs = [z0 - 0.004]
    holes = []
    for u in range(nU):
        for hz in HOLE_Z:
            c = z0 + u * U + hz
            zs += [c - HOLE / 2, c + HOLE / 2]
            holes.append(len(zs) - 2)
    zs.append(z0 + nU * U + 0.004)
    hole_rows = set(holes)
    t = 0.002
    V = {}

    def v(i, j, k):
        key = (i, j, k)
        if key not in V:
            V[key] = mb.bm.verts.new(M @ Vector((xs[i], y0 + t * k, zs[j])))
        return V[key]
    for j in range(len(zs) - 1):
        cols = (0, 2) if j in hole_rows else (0, 1, 2)
        for i in cols:
            mb.face([v(i, j, 0), v(i + 1, j, 0), v(i + 1, j + 1, 0), v(i, j + 1, 0)], mat)
            mb.face([v(i, j + 1, 1), v(i + 1, j + 1, 1), v(i + 1, j, 1), v(i, j, 1)], mat)
        for (i, s_) in ((0, 1), (3, -1)):                 # cantos exteriores
            q = [v(i, j, 0), v(i, j + 1, 0), v(i, j + 1, 1), v(i, j, 1)]
            mb.face(q if s_ > 0 else list(reversed(q)), mat)
        if j in hole_rows:                                # paredes del barreno
            mb.face([v(1, j, 0), v(1, j + 1, 0), v(1, j + 1, 1), v(1, j, 1)][::-1], mat)
            mb.face([v(2, j, 0), v(2, j + 1, 0), v(2, j + 1, 1), v(2, j, 1)], mat)
            mb.face([v(1, j, 0), v(1, j, 1), v(2, j, 1), v(2, j, 0)], mat)
            mb.face([v(1, j + 1, 0), v(2, j + 1, 0), v(2, j + 1, 1), v(1, j + 1, 1)], mat)
    jl = len(zs) - 1
    for j, s_ in ((0, 1), (jl, -1)):                      # tapas de las puntas
        for i in range(3):
            q = [v(i, j, 0), v(i, j, 1), v(i + 1, j, 1), v(i + 1, j, 0)]
            mb.face(q if s_ > 0 else list(reversed(q)), mat)
    # ala lateral (por fuera de la columna de barrenos, sin traslape con la cara)
    xo = xb if sx > 0 else xa
    _box(mb, (min(xo, xo + sx * t), y0, zs[0]), (max(xo, xo + sx * t), y0 + 0.022, zs[-1]), mat, bevel=0.0005, seg=1, m=M)


def _rj45_plug(mb, p, d, mat_boot):
    """Clavija RJ45 enchufada: cuerpo transparente con pestaña y bota de color; p = boca del puerto, d = hacia afuera."""
    F = frame_x(p, p + d, up=(0, 0, 1))
    _box(mb, (-0.004, -0.0058, -0.004), (0.016, 0.0058, 0.004), "glass", bevel=0.0008, seg=1, m=F)
    _box(mb, (0.004, -0.004, 0.004), (0.014, 0.004, 0.0052), "glass", bevel=0.0004, seg=1, m=F)
    with mb.soft():
        lathe(mb, [(0.0056, 0.0), (0.0052, 0.008), (0.0038, 0.016), (0.0031, 0.019)], seg=12, mat=mat_boot,
              M=F @ _T(0.014, 0, 0) @ _Ry(90), caps=False)
    return F @ Vector((0.033, 0.0, 0.0))


def _patch_cords(mb, M, yr, placed, r):
    """Cordones de parcheo RJ45 (Ø 5,8 mm) de cada switch al panel de parcheo más cercano del mismo rack: los de U vecinas
    cuelgan en lazo por los dedos del organizador; los lejanos se van a un costado (por fuera del riel, detrás del poste) y
    suben por ahí. Colores típicos: azul (datos), gris, amarillo y rojo (gestión)."""
    sws = [(u, nU, info) for (u, nU, src, info) in placed if info.get("kind") in ("sw", "rt") and info.get("rj45")]
    pps = [(u, nU, info) for (u, nU, src, info) in placed if info.get("kind") == "pp"]
    if not sws or not pps:
        return
    used_pp = set()
    for (u, nU, info) in sws:
        up_, unp, pinfo = min(pps, key=lambda q: abs(q[0] - u))
        ports = info["rj45"]
        k = int(r.integers(6, 15)) if info["kind"] == "sw" else 2
        sel = sorted(r.choice(len(ports), size=min(k, len(ports)), replace=False).tolist())
        for n_, i in enumerate(sel):
            x0, z0 = ports[i]
            free = [j for j in range(len(pinfo["rj45"])) if (up_, j) not in used_pp]
            if not free:
                break
            j = min(free, key=lambda q: abs(pinfo["rj45"][q][0] - x0) + 0.0001 * q)
            used_pp.add((up_, j))
            x1, z1 = pinfo["rj45"][j]
            za, zb = 0.1 + u * U + z0, 0.1 + up_ * U + z1
            col = ["plastic_blue"] * 6 + ["plastic", "paint_yellow", "sign_red"]
            mat = col[int(r.integers(len(col)))] if info["kind"] == "sw" else "sign_red"
            pa = _rj45_plug(mb, M @ Vector((x0, yr - 0.0034, za)), M.to_3x3() @ Vector((0, -1, 0)), mat)
            pb = _rj45_plug(mb, M @ Vector((x1, yr - 0.0034, zb)), M.to_3x3() @ Vector((0, -1, 0)), mat)
            pa, pb = M.inverted() @ pa, M.inverted() @ pb
            dz = zb - za
            if abs(dz) < 3.5 * U:                         # lazo por el organizador vecino
                xm = round(((x0 + x1) / 2 + 0.175) / 0.05) * 0.05 - 0.175
                sag = 0.012 + 0.006 * float(r.random())
                zm = (za + zb) / 2 - (sag if abs(dz) < U else 0.0) + float(r.uniform(-0.004, 0.004))
                ctrl = [pa, pa + Vector((0, -0.014, 0)), Vector((xm, yr - 0.045 - 0.004 * (n_ % 3), zm)),
                        pb + Vector((0, -0.014, 0)), pb]
            else:                                         # por el costado (fuera del riel, detrás del poste)
                side = 1.0 if x0 > 0 else -1.0
                xs_ = side * (0.255 + 0.003 * (n_ % 4))
                ys_ = yr - 0.009 - 0.003 * (n_ % 3)
                ctrl = [pa, pa + Vector((0, -0.012, 0)), Vector((side * 0.215, yr - 0.03, za + 0.004 * (1 if dz > 0 else -1))),
                        Vector((xs_, ys_, za + 0.03 * (1 if dz > 0 else -1))), Vector((xs_, ys_, zb - 0.03 * (1 if dz > 0 else -1))),
                        Vector((side * 0.215, yr - 0.03, zb - 0.004 * (1 if dz > 0 else -1))), pb + Vector((0, -0.012, 0)), pb]
            sm = []
            for q in range(len(ctrl) - 1):
                p0_, p1_, p2_, p3_ = ctrl[max(q - 1, 0)], ctrl[q], ctrl[q + 1], ctrl[min(q + 2, len(ctrl) - 1)]
                ns = max(2, int((p2_ - p1_).length / 0.012))
                for s_ in range(ns):
                    tq = s_ / ns
                    sm.append(0.5 * ((2 * p1_) + (-p0_ + p2_) * tq + (2 * p0_ - 5 * p1_ + 4 * p2_ - p3_) * tq * tq
                                     + (-p0_ + 3 * p1_ - 3 * p2_ + p3_) * tq ** 3))
            sm.append(ctrl[-1])
            mb.tube([tuple(M @ Vector(q)) for q in _dedupe([tuple(q) for q in sm])], 0.0029, seg=12, mat=mat)


def _rack(mb, M, w=0.6, d=0.8, h=2.0, items=(), jumpers=0, seed=0, sides=(True, True), fill=35, cords=True):
    """Gabinete de 19" 42U (w × d × h; catálogos Lehmann / Danbit 600 × 600-1000 × 2000) negro, sin puerta frontal: zócalo
    con rejilla, 4 postes de perfil redondeado, marcos superior e inferior, laterales y espalda de lámina, techo con pasacables
    de cepillo atrás, rieles de 19" EIA-310 con sus barrenos cuadrados reales (_rail19) y el equipo `items` de abajo hacia
    arriba: claves de EQ (cada una se arma como variante propia con su semilla: LEDs, puertos ocupados, SFP, etiquetas), tuplas
    (mb, nU[, info]) o None = 1U libre (se ven los barrenos); el resto hasta `fill` U se cierra con tapas ciegas, ventiladas,
    cepillos y organizadores. jumpers: n de jumpers de fibra amarillos en lazo al frente; cords: cordones de parcheo del switch
    al panel (_patch_cords). sides: laterales (-X, +X) (en filas acopladas solo los extremos llevan lateral). Local: centro de
    la huella, frente -Y."""
    from kit.clinic_equipo import rtube_lo
    r = rng(seed)
    P = lambda x, y, z: M @ Vector((x, y, z))           # noqa: E731
    _box(mb, (-w / 2 + 0.01, -d / 2 + 0.03, 0.0), (w / 2 - 0.01, d / 2 - 0.01, 0.1), "cable", bevel=0.002, seg=1, m=M)
    _box(mb, (-w / 2 + 0.05, -d / 2 + 0.028, 0.025), (w / 2 - 0.05, -d / 2 + 0.03, 0.075), "rubber", bevel=0.0, m=M)
    for k in range(10):                                  # rejilla del zócalo
        xx = -w / 2 + 0.06 + k * (w - 0.12) / 9
        _box(mb, (xx - 0.004, -d / 2 + 0.024, 0.028), (xx + 0.004, -d / 2 + 0.03, 0.072), "cable", bevel=0.001, seg=1, m=M)
    pw = 0.04
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (w / 2 - pw / 2 - 0.002), sy * (d / 2 - pw / 2)
            rtube_lo(mb, P(x, y, 0.1), P(x, y, h - 0.03), pw, pw, "cable", up=tuple(M.to_3x3() @ Vector((1, 0, 0))), r=0.005)
    for z in (0.1 + 0.02, h - 0.05):
        for sy in (-1, 1):
            rtube_lo(mb, P(-w / 2 + 0.042, sy * (d / 2 - 0.02), z), P(w / 2 - 0.042, sy * (d / 2 - 0.02), z), 0.04, 0.03, "cable",
                     up=tuple(M.to_3x3() @ Vector((0, 0, 1))), r=0.004)
        for sx in (-1, 1):
            rtube_lo(mb, P(sx * (w / 2 - 0.022), -d / 2 + 0.042, z), P(sx * (w / 2 - 0.022), d / 2 - 0.042, z), 0.04, 0.03, "cable",
                     up=tuple(M.to_3x3() @ Vector((0, 0, 1))), r=0.004)
    for sx, on in zip((-1, 1), sides):                    # laterales de lámina
        if on:
            _box(mb, (sx * w / 2 - (0.0012 if sx > 0 else 0.0), -d / 2 + 0.004, 0.1), (sx * w / 2 + (0.0 if sx > 0 else 0.0012),
                 d / 2 - 0.004, h - 0.022), "cable", bevel=0.0006, seg=1, m=M)
    _box(mb, (-w / 2 + 0.004, d / 2 - 0.0012, 0.1), (w / 2 - 0.004, d / 2, h - 0.022), "cable", bevel=0.0006, seg=1, m=M)
    _box(mb, (-w / 2, -d / 2, h - 0.022), (w / 2, d / 2, h), "cable", bevel=0.004, seg=2, m=M)
    _box(mb, (-0.18, d / 2 - 0.2, h), (0.18, d / 2 - 0.06, h + 0.006), "rubber", bevel=0.0015, seg=1, m=M)   # pasacables de cepillo
    yr = -d / 2 + 0.06                                   # rieles de 19" delanteros y traseros (se ven por las U libres)
    yrb = d / 2 - (0.10 if d > 0.7 else 0.045)           # traseros: detrás del equipo más profundo (servidor 0,6 / batería 0,48)
    for sx in (-1, 1):
        _rail19(mb, M, sx, yr, 0.1, 0.1 + 42 * U)
        _rail19(mb, M, sx, yrb, 0.1, 0.1 + 42 * U)
    u = 0
    placed = []
    for k, it in enumerate(items):
        it = _eq(it, seed * 101 + k * 7 + 1)
        if it is None:
            u += 1
            continue
        src, nU, info = it
        placed.append((u, nU, src, info))
        mb.join(src, M @ _T(0, yr, 0.1 + u * U))
        u += nU
    n_items_u = u
    pool = ["b2", "b1", "vent", "brush", "cm", None]
    wts = [0.34, 0.14, 0.2, 0.1, 0.1, 0.12]
    while u < fill:
        key = pool[int(r.choice(len(pool), p=wts))]
        if key is None:
            u += 1
            continue
        src, nU, _ = _eq(key, 0)
        if u + nU > fill:
            break
        mb.join(src, M @ _T(0, yr, 0.1 + u * U))
        u += nU
    if cords:
        _patch_cords(mb, M, yr, placed, r)
    if jumpers:                                          # jumpers de fibra en lazo desde la ODF a las tarjetas
        z_hi = 0.1 + (n_items_u - 1.5) * U
        z_lo = 0.1 + 6 * U
        for k in range(jumpers):
            xa = -0.16 + 0.31 * k / max(jumpers - 1, 1)
            xb = -0.18 + 0.36 * ((k * 5) % jumpers) / max(jumpers - 1, 1)
            za = z_hi - (k % 2) * 0.012
            zb = z_lo + (k % 3) * 0.04
            sag = 0.05 + 0.03 * float(r.random())
            ctrl = [Vector((xa, yr - 0.004, za)), Vector((xa, yr - 0.035, za - 0.012)),
                    Vector((xa * 0.6 + 0.08, yr - 0.07 - 0.01 * (k % 3), (za + zb) / 2 + 0.04)),
                    Vector((0.2, yr - 0.06, (za + zb) / 2 - sag)), Vector((xb, yr - 0.04, zb + 0.025)), Vector((xb, yr - 0.004, zb))]
            sm = []
            for i in range(len(ctrl) - 1):               # curva Catmull-Rom suave por los puntos de control
                p0_, p1_, p2_, p3_ = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, len(ctrl) - 1)]
                for q in range(4):
                    tq = q / 4
                    sm.append(0.5 * ((2 * p1_) + (-p0_ + p2_) * tq + (2 * p0_ - 5 * p1_ + 4 * p2_ - p3_) * tq * tq
                                     + (-p0_ + 3 * p1_ - 3 * p2_ + p3_) * tq ** 3))
            sm.append(ctrl[-1])
            mb.tube([tuple(M @ v) for v in sm], 0.0015, seg=12, mat="paint_yellow")
    return yr


def _offset_route(route, o):
    """Desplaza lateralmente (izquierda del avance = +) una ruta en planta [(x, y)] con ingletes en las esquinas."""
    P = [Vector((x, y, 0)) for (x, y) in route]
    out = []
    n = len(P)
    for i in range(n):
        if i == 0:
            t = (P[1] - P[0]).normalized()
            nrm = Vector((-t.y, t.x, 0))
            out.append(P[0] + nrm * o)
        elif i == n - 1:
            t = (P[-1] - P[-2]).normalized()
            nrm = Vector((-t.y, t.x, 0))
            out.append(P[-1] + nrm * o)
        else:
            t0 = (P[i] - P[i - 1]).normalized()
            t1 = (P[i + 1] - P[i]).normalized()
            n0, n1 = Vector((-t0.y, t0.x, 0)), Vector((-t1.y, t1.x, 0))
            b = (n0 + n1)
            b = b / max(b.length, 1e-6)
            out.append(P[i] + b * (o / max(b.dot(n0), 0.3)))
    return [(p.x, p.y) for p in out]


def _ladder_tray(mb, p0, p1, z, w=0.45, rung_phase=0.0, mat="galvanized", rails=None, rungs=None):
    """Charola tipo escalera (450 mm interior) de p0 a p1 en planta a la altura z (cama de peldaños): largueros de canal de
    75 mm y peldaños de 25 × 12 cada 30 cm.
    rails: {lado: [(u0, u1), ...]} tramos de cada larguero a lo largo de la charola (lado +1 = izquierda del avance, -1 =
    derecha); por omisión completos. Sirve para abrir el larguero donde llega otra charola (escuadras y tes: los cables pasan
    sobre los peldaños, no a través del larguero). rungs: (u0, u1) tramo con peldaños (fuera del cuadro de la esquina, donde
    quedan los peldaños de la otra charola)."""
    from kit.clinic_equipo import rtube_lo
    p0, p1 = Vector((p0[0], p0[1], z)), Vector((p1[0], p1[1], z))
    t = (p1 - p0).normalized()
    nrm = Vector((-t.y, t.x, 0))
    L = (p1 - p0).length
    for s in (-1, 1):
        for (u0, u1) in (rails or {}).get(s, [(0.0, L)]):
            if u1 - u0 < 0.01:
                continue
            a = p0 + t * u0 + nrm * s * (w / 2 + 0.01)
            b = p0 + t * u1 + nrm * s * (w / 2 + 0.01)
            chan(mb, tuple(a + Vector((0, 0, 0.025))), tuple(b + Vector((0, 0, 0.025))), 0.02, 0.075, 0.002, mat=mat, up=(0, 0, 1),
                 open_dir=s if (t.x > 0.5 or t.y < -0.5) else -s)
    r0, r1 = rungs if rungs is not None else (0.05, L - 0.05)
    k = 0
    while True:
        sv = rung_phase + 0.3 * k
        if sv > min(L - 0.05, r1):
            break
        if sv > max(0.05, r0):
            c = p0 + t * sv
            rtube_lo(mb, tuple(c - nrm * (w / 2) - Vector((0, 0, 0.006))), tuple(c + nrm * (w / 2) - Vector((0, 0, 0.006))), 0.025, 0.012, mat,
                     up=(0, 0, 1), r=0.002)
        k += 1


def _tray_splice(mb, C, a, b, z_bot, L=0.12, e=0.024, t=0.005, Lb=None):
    """Placa de empalme en escuadra (6 mm, galvanizada, canto redondeado) bajo los patines inferiores de dos largueros que se
    encuentran en la esquina C (planta): un brazo a lo largo de cada larguero (direcciones a y b, hacia el cuerpo de cada uno),
    con 2 tornillos de cabeza de coche por brazo (tuerca abajo). Lb: largo del brazo b si no es L (junto a un trapecio)."""
    from kit.tower import _bplate
    C = Vector((C[0], C[1]))
    a, b = Vector((a[0], a[1])).normalized(), Vector((b[0], b[1])).normalized()
    Lb = L if Lb is None else Lb
    pts = [C - a * e - b * e, C + a * L - b * e, C + a * L + b * e, C + a * e + b * e, C + a * e + b * Lb, C - a * e + b * Lb]
    _bplate(mb, [(p.x, p.y) for p in pts], t, "galvanized", m=_T(0, 0, z_bot - t), b=0.0012, rc=0.004)
    for (d, Ld) in ((a, L), (b, Lb)):
        for u in ((0.055, 0.095) if Ld >= 0.11 else ((Ld * 0.62,) if Ld >= 0.045 else ())):
            p = C + d * u
            hexnut(mb, _T(p.x, p.y, z_bot - t) @ _Rx(180), s=0.011, h=0.0065, mat="galvanized")
            lathe(mb, [(0.0035, z_bot - t - 0.0065), (0.0035, z_bot - t - 0.011), (0.0026, z_bot - t - 0.012)], seg=24,
                  mat="galvanized", caps=True, M=_T(p.x, p.y, 0))


def _trapeze(mb, c, along, z_under, H, w=0.45):
    """Soporte trapecio: unistrut bajo la charola colgado de 2 varillas roscadas de 3/8" al plafón, con tuercas y rondanas."""
    c = Vector((c[0], c[1], 0.0))
    t = Vector((along[0], along[1], 0.0)).normalized()
    nrm = Vector((-t.y, t.x, 0))
    a = c + nrm * (w / 2 + 0.06)
    b = c - nrm * (w / 2 + 0.06)
    strut(mb, (a.x, a.y, z_under), (b.x, b.y, z_under), up=(0, 0, 1))
    for p in (c + nrm * (w / 2 + 0.043), c - nrm * (w / 2 + 0.043)):
        mb.cyl((p.x, p.y, z_under - 0.06), (p.x, p.y, H), 0.0048, seg=13, mat="galvanized", caps=True)
        hexnut(mb, _T(p.x, p.y, z_under), s=0.0143, h=0.008, mat="galvanized")
        hexnut(mb, _T(p.x, p.y, z_under - 0.0413) @ _Rx(180), s=0.0143, h=0.008, mat="galvanized")
        lathe(mb, [(0.0048, H - 0.03), (0.011, H - 0.025), (0.011, H)], seg=24, mat="galvanized", caps=False, M=_T(p.x, p.y, 0))


PORT_U = [-0.24 + 0.08 * i for i in range(7)]        # columnas de botas del puerto (a lo largo del muro, +y del mundo)
PORT_V = [-0.085, 0.0, 0.085]                          # filas (de abajo hacia arriba)


def default_port_map():
    """Ocupación del puerto de 21 botas de 3" (7 × 3) si el ensamblador no da la suya: 16 coaxiales/híbridos Ø 26, 2 fibras
    Ø 13, 2 cables GPS Ø 9 (columna 6, filas 1 y 2) y un tapón (columna 6, fila 0). {(col, fila): (radio, material)}."""
    cab = {}
    for i in range(6):
        for j in range(3):
            cab[(i, j)] = (0.0065, "paint_yellow") if (i, j) in ((0, 0), (5, 0)) else (0.013, "cable")
    cab[(6, 1)] = (0.0045, "cable")
    cab[(6, 2)] = (0.0045, "cable")
    return dict(cables=cab, plug=(6, 0))


def _entry_port(mb, x_wall, yc, zc, port=None):
    """Cara interior del puerto de entrada de cables: la misma placa de 21 botas de 3" (7 × 3, paso 80 × 85 mm) que el puerto
    exterior, en el muro x = x_wall (sobresale hacia -X): marco atornillado, bota de hule con abrazadera inoxidable en cada
    cable (del diámetro de su cable) y tapón ciego en la libre. Cada bota interior está en el mismo barreno que la exterior
    del mismo cable (columna i en y = yc + PORT_U[i]). Devuelve [(punto de salida, radio, material, col, fila)]."""
    port = port or default_port_map()
    Wp, Hp = 7 * 0.08 + 0.04, 3 * 0.085 + 0.06
    M = _T(x_wall, yc, zc) @ _Rz(-90) @ _Rx(90)         # XY local sobre el muro (x local = -y del mundo), +Z hacia -X
    slab(mb, M @ _T(0, 0, -0.0005), Wp, Hp, 0.012, rc=0.012, re=0.003, mat="galvanized", nc=3, ne=1, re0=0.0, cap0=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt(mb, M @ _T(sx * (Wp / 2 - 0.016), sy * (Hp / 2 - 0.016), 0.012), d=0.01, mat="galvanized", seg=24)
    outs = []
    for j, v in enumerate(PORT_V):
        for i, u in enumerate(PORT_U):
            Mb = M @ _T(-u, v, 0.012)
            if (i, j) == tuple(port.get("plug", (-1, -1))) or (i, j) not in port["cables"]:
                lathe(mb, [(0.0, 0.0), (0.032, 0.0), (0.032, 0.012), (0.026, 0.02), (0.0, 0.022)], seg=SEG, mat="rubber", M=Mb, caps=False)
                continue
            rc, mat = port["cables"][(i, j)]
            neck = rc + 0.0022
            lathe(mb, [(0.032, 0.0), (0.032, 0.012), (0.024, 0.045), (neck + 0.004, 0.07), (neck, 0.095)], seg=SEG, mat="rubber",
                  M=Mb, caps=False)
            ring(mb, Mb @ _T(0, 0, 0.085), neck + 0.0004, 0.0016, mat="steel", n=SEG, seg=6)
            _box(mb, (neck - 0.002, -0.004, 0.081), (neck + 0.01, 0.004, 0.089), "steel", bevel=0.001, seg=1, m=Mb)
            outs.append((Mb @ Vector((0, 0, 0.095)), rc, mat, i, j))
    return outs


def _ground_bar(mb, x_wall, yc, zc, n=8, wire_ends=None):
    """Barra de tierra de cobre 600 × 100 × 6,4 mm sobre aisladores y ménsulas en el muro x = x_wall (sobresale a -X), con
    zapatas de dos barrenos y conductores verdes. wire_ends: puntos a donde llegan los conductores."""
    M = _T(x_wall, yc, zc) @ _Rz(-90) @ _Rx(90)
    for sx in (-1, 1):
        _box(mb, (sx * 0.33 - 0.015, -0.03, 0.0), (sx * 0.33 + 0.015, 0.03, 0.006), "steel", bevel=0.0015, seg=1, m=M)
        lathe(mb, [(0.018, 0.006), (0.015, 0.014), (0.015, 0.03), (0.018, 0.038), (0.018, 0.045)], seg=SEG, mat="plastic",
              M=M @ _T(sx * 0.3, 0, 0), caps=False)
    _box(mb, (-0.3, -0.05, 0.045), (0.3, 0.05, 0.0514), "copper", bevel=0.0015, seg=1, m=M)
    ends = []
    for k in range(n):
        x = -0.26 + 0.52 * k / (n - 1)
        Ml = M @ _T(x, 0.0, 0.0514)
        _box(mb, (-0.009, -0.03, 0.0), (0.009, 0.035, 0.004), "copper", bevel=0.001, seg=1, m=Ml)
        hexnut(mb, Ml @ _T(0, -0.01, 0.004), s=0.011, h=0.006, mat="steel")
        lathe(mb, [(0.0065, 0.035), (0.008, 0.042), (0.008, 0.06), (0.0055, 0.064)], seg=13, mat="copper", M=Ml @ _Rx(-90) @ _T(0, -0.002, 0))
        ends.append(Ml @ Vector((0, 0.064, 0.002)))
    return ends


def _alarm_panel(mb, M):
    """Panel de alarmas / control de acceso de acero inoxidable con display LCD, teclado de 12 teclas y LEDs. M: muro (XY
    local sobre el muro, +Z hacia afuera), origen centro inferior."""
    slab(mb, M @ _T(0, 0.22, 0), 0.34, 0.44, 0.1, rc=0.006, re=0.003, mat="steel", nc=2, ne=1, re0=0.0, cap0=False)
    slab(mb, M @ _T(0, 0.22, 0.1), 0.33, 0.43, 0.004, rc=0.006, re=0.0015, mat="steel", nc=2, ne=1, re0=0.0, cap0=False)
    Mf = M @ _T(0, 0, 0.104)
    _box(mb, (-0.11, 0.3, -0.0005), (0.03, 0.37, 0.002), "cable", bevel=0.0006, seg=1, m=Mf)
    _box(mb, (-0.104, 0.306, 0.002), (0.024, 0.364, 0.0026), "sign_green", bevel=0.0, m=Mf)
    for i in range(3):
        for j in range(4):
            _box(mb, (-0.1 + i * 0.033, 0.13 + j * 0.035, -0.0005), (-0.075 + i * 0.033, 0.155 + j * 0.035, 0.005), "plastic", bevel=0.0015,
                   seg=1, m=Mf)
    for k, m in enumerate(("sign_green", "sign_red", "paint_yellow", "sign_green")):
        _box(mb, (0.07, 0.35 - k * 0.025, -0.0005), (0.08, 0.36 - k * 0.025, 0.003), m, bevel=0.0, m=Mf)
    for sx in (-1, 1):
        for sy in (0.03, 0.41):
            screw(mb, Mf @ _T(sx * 0.15, sy, 0), r=0.004, mat="steel", seg=16)
    label(mb, "ALARM", 0.018, "cable", Mf @ _T(0.11, 0.05, 0.0), depth=0.001, res=6)


def _led_panel(mb, x, y, H, L=1.2, W=0.3):
    """Luminaria LED de sobreponer 1200 × 300 × 40: marco de aluminio redondeado, difusor opal y caja de driver."""
    slab(mb, _T(x, y, H - 0.04), L, W, 0.04, rc=0.012, re=0.004, mat="aluminium", nc=3, ne=1, re0=0.004)
    _box(mb, (x - L / 2 + 0.02, y - W / 2 + 0.02, H - 0.0415), (x + L / 2 - 0.02, y + W / 2 - 0.02, H - 0.039), "sign_white", bevel=0.0)


def _desk(mb, M, seed=0):
    """Escritorio abatible de muro (tablero 800 × 450 laminado con canto, 2 ménsulas plegables con brazo diagonal) con laptop
    abierta. M: muro (origen al piso, XY con X a lo largo del muro, +Y hacia afuera del muro)."""
    zt = 0.74
    _rbox(mb, (-0.4, 0.0, zt), (0.4, 0.45, zt + 0.028), "plastic", r=0.004, m=M)
    for sx in (-1, 1):
        x = sx * 0.33
        _rbox(mb, (x - 0.02, 0.0, zt - 0.32), (x + 0.02, 0.006, zt + 0.02), "steel", r=0.002, m=M)     # riel de muro
        _rbox(mb, (x - 0.012, 0.006, zt - 0.025), (x + 0.012, 0.4, zt), "steel", r=0.002, m=M)        # brazo horizontal
        from kit.clinic_equipo import rtube_lo
        rtube_lo(mb, M @ Vector((x, 0.008, zt - 0.3)), M @ Vector((x, 0.3, zt - 0.03)), 0.016, 0.016, "steel",
                 up=tuple(M.to_3x3() @ Vector((1, 0, 0))), r=0.003)
    # laptop: base con teclado y pantalla abierta 110°
    Ml = M @ _T(0.05, 0.24, zt + 0.028) @ _Rz(-8)
    slab(mb, Ml, 0.33, 0.23, 0.016, rc=0.01, re=0.003, mat="cable", nc=3, ne=1)
    _box(mb, (-0.14, -0.045, 0.016), (0.14, 0.075, 0.0172), "rubber", bevel=0.0, m=Ml)
    for i in range(12):
        for j in range(4):
            _box(mb, (-0.135 + i * 0.0228, -0.04 + j * 0.028, 0.0168), (-0.117 + i * 0.0228, -0.022 + j * 0.028, 0.0185), "cable",
                   bevel=0.0, m=Ml)
    _box(mb, (-0.05, -0.1, 0.016), (0.05, -0.06, 0.0168), "rubber", bevel=0.0, m=Ml)
    Ms = Ml @ _T(0, 0.115, 0.016) @ _Rx(110 - 90)
    slab(mb, Ms @ _T(0, -0.003, 0.0) @ _Rx(90) @ _T(0, 0.11, 0), 0.33, 0.22, 0.006, rc=0.01, re=0.002, mat="cable", nc=3, ne=1)
    _box(mb, (-0.15, 0.0, 0.012), (0.15, 0.0005, 0.205), "sign_blue", bevel=0.0, m=Ms @ _T(0, -0.0095, 0))
    wire(mb, [tuple(Ml @ Vector((0.165, 0.0, 0.008))), tuple(Ml @ Vector((0.21, -0.02, -0.01))), tuple(M @ Vector((0.38, 0.1, zt))),
              tuple(M @ Vector((0.4, 0.06, zt - 0.2))), tuple(M @ Vector((0.38, 0.02, zt - 0.35)))], 0.002, mat="cable", seg=13,
         bend=0.04, nseg=3)


def shelter_interior(L=5.6, W=3.1, H=2.7, seed=0, port=None):
    """Equipamiento interior completo de la caseta prefabricada (piso interior z = 0; muros interiores en x = ±L/2, y = ±W/2;
    plafón en z = H). Supuesto de puerta: vano de 1,0 m en el muro -Y centrado en x = -L/2 + 0,9; queda libre la zona
    x ∈ [-L/2 + 0,35, -L/2 + 1,45] × y ∈ [-W/2, -W/2 + 1,0] hasta el plafón.
    - Piso: loseta antiestática 600 × 600 × 3 mm con juntas biseladas (z 0..0,003; el equipo apoya en 0,003).
    - Fila N (contra el muro +Y, frente a -Y): 6 racks 600 × 800 × 2000 (transmisión con router/IDU, ODF y switch; 2 de BBU con
      jumpers amarillos en lazo; servidores; distribución CD + ODF; reserva con tapas ciegas).
    - Fila S (contra el muro -Y, frente a +Y, a partir de x = -L/2 + 1,6): 4 racks 600 × 600 × 2000 (planta de rectificadores
      48 V con controlador y distribución, 2 gabinetes de baterías de litio de 5 módulos, ODF / patch).
    - Cada rack arma su propia variante de cada equipo (EQ: LEDs en estados distintos, puertos y SFP ocupados, módulos que
      faltan, etiquetas de inventario), rieles EIA-310 con sus barrenos cuadrados reales y cordones de parcheo RJ45 del switch
      al panel (en lazo por el organizador o por el costado del rack).
    - Charolas tipo escalera de 300 mm a z 2,16 (cama) sobre cada fila y una transversal junto al muro +X, colgadas de trapecios con
      varilla roscada; cables negros (RF/híbridos del puerto, fuerza CD) y amarillos (fibra) tendidos en la charola, que bajan a
      cada rack por su pasacables de cepillo.
    - Puerto de entrada de 21 botas de 3 pulgadas (7 × 3, las mismas posiciones y el mismo cable por bota que la placa exterior;
      tapón ciego en la libre) en el muro +X (centro y = 0,6, z = 2,3); los cables caen a la charola corta del puerto y por
      la te pasan a la transversal y a la fila N sin cruzarse (un carril por columna, una capa por fila).
    - 2 minisplits (muros -X y +X, z 2,25), panel de alarmas y extintor junto a la puerta (muro -X), barra de tierra de cobre
      bajo el puerto con conductores verdes, escritorio abatible con laptop (muro -X), 3 luminarias LED 1200 × 300 en el
      plafón sobre el pasillo (centros en (x, y, H) = (-1,6, -0,1), (0,0, -0,1), (1,6, -0,1))."""
    from kit.clinic_equipo import extinguisher, split_indoor
    r = rng(seed)
    mb = MB()
    x0, x1, y0, y1 = -L / 2, L / 2, -W / 2, W / 2
    zf = 0.003
    # ---- piso de loseta antiestática
    xs_ = [x0 + 0.6 * k for k in range(int(L / 0.6) + 1)] + [x1]
    ys_ = [y0 + 0.6 * k for k in range(int(W / 0.6) + 1)] + [y1]
    xs_ = sorted(set(round(v, 4) for v in xs_ if x0 - 1e-6 <= v <= x1 + 1e-6))
    ys_ = sorted(set(round(v, 4) for v in ys_ if y0 - 1e-6 <= v <= y1 + 1e-6))
    for i in range(len(xs_) - 1):
        for j in range(len(ys_) - 1):
            if xs_[i + 1] - xs_[i] < 0.01 or ys_[j + 1] - ys_[j] < 0.01:
                continue
            _box(mb, (xs_[i] + 0.0004, ys_[j] + 0.0004, 0.0), (xs_[i + 1] - 0.0004, ys_[j + 1] - 0.0004, zf), "plastic", bevel=0.0009, seg=1)
    # ---- racks
    # cada rack arma su propia variante de cada equipo (LEDs, puertos ocupados, SFP, etiquetas, módulos faltantes)
    rowN = [
        ["b2", "rt", "rt", "cm", "sw", "cm", "pp", "b2", "b2", "vent", "cm", "odf", "odf"],
        ["b2", "bbu", "bbu", "bbu", "cm", "cm", "b1", "b2", "b2", "pp", "cm", "odf", "odf"],
        ["b2", "bbu", "bbu", "cm", "cm", "b2", "vent", "b2", "pp", "cm", "odf"],
        ["b2", "sv", "sv", "sv", None, "sv", "b1", "b2", "sw48", "cm", "pp", "pp"],
        ["b2", "dcd", None, "dcd", "b2", "b2", "odf", "cm", "pp"],
        ["b2", "b2", "vent", "b2", "sw", "cm", "pp", "b2"],
    ]
    jum = [4, 8, 6, 0, 0, 0]
    rowS = [
        ["b2", "rect", "rect", "b1", "dcd", "b2", "b2", "b2"],
        ["b1", "bat", "bat", "bat", "bat", "bat", "b2"],
        ["b1", "bat", "bat", "bat", "bat", "b2", "b2"],
        ["b2", "b2", "odf", "pp", "cm", "sw", "b2"],
    ]
    dN, dS = 0.8, 0.6
    yN = y1 - 0.08 - dN / 2
    yS = y0 + 0.08 + dS / 2
    xN = [x0 + 1.1 + 0.6 * k for k in range(len(rowN))]
    xS = [x0 + 1.6 + 0.3 + 0.6 * k for k in range(len(rowS))]
    for k, (x, items) in enumerate(zip(xN, rowN)):
        _rack(mb, _T(x, yN, zf - 0.0005), d=dN, items=items, jumpers=jum[k], seed=seed * 31 + k, sides=(k == 0, k == len(rowN) - 1))
    for k, (x, items) in enumerate(zip(xS, rowS)):
        _rack(mb, _T(x, yS, zf - 0.0005) @ _Rz(180), d=dS, items=items, seed=seed * 37 + k, sides=(k == len(rowS) - 1, k == 0))
    # ---- charolas y soportes (bajo el puerto de entrada: las botas quedan sobre la cama de la charola)
    zt = 2.16
    yTN, yTS = yN + 0.18, yS - 0.09
    xT = x1 - 0.45                                       # charola transversal
    xa_N, xa_S = xN[0] - 0.3, xS[0] - 0.3
    # escuadras N–transversal y S–transversal y te del puerto: el larguero interior de cada esquina y el de la transversal frente al
    # puerto se abren (los cables pasan sobre los peldaños, no a través de un larguero); los largueros que se encuentran paran a
    # 22 mm del vértice (patines de 20 mm sin traslape) y se unen con placas de empalme en escuadra bajo el patín inferior
    g = 0.022
    hw = 0.235
    LN, LS, LT = xT + hw - xa_N, xT + hw - xa_S, yTN - yTS + 2 * hw
    ug0, ug1 = 0.6 - 0.29 - yTS + hw - g, 0.6 + 0.29 - yTS + hw + g          # te del puerto sobre la transversal
    _ladder_tray(mb, (xa_N, yTN), (xT + hw, yTN), zt, rung_phase=0.15 + (xN[0] - xa_N) % 0.3,
                 rails={1: [(0.0, LN - g)], -1: [(0.0, LN - 2 * hw - g)]}, rungs=(0.0, LN - 2 * hw - 0.03))
    _ladder_tray(mb, (xa_S, yTS), (xT + hw, yTS), zt, rung_phase=0.15 + (xS[0] - xa_S) % 0.3,
                 rails={1: [(0.0, LS - 2 * hw - g)], -1: [(0.0, LS - g)]}, rungs=(0.0, LS - 2 * hw - 0.03))
    _ladder_tray(mb, (xT, yTS - hw), (xT, yTN + hw), zt + 0.0, rung_phase=0.2,
                 rails={1: [(2 * hw + g, LT - 2 * hw - g)], -1: [(g, ug0), (ug1, LT - g)]})
    _ladder_tray(mb, (xT + hw, 0.6), (x1 - 0.06, 0.6), zt, w=0.56, rung_phase=0.1,
                 rails={1: [(g, x1 - 0.06 - xT - hw)], -1: [(g, x1 - 0.06 - xT - hw)]})       # bajo el puerto (21 botas)
    zrb = zt + 0.025 - 0.0375                             # cara inferior de los largueros
    for (C, a_, b_) in (((xT - hw, yTN - hw), (-1, 0), (0, -1)), ((xT + hw, yTN + hw), (-1, 0), (0, -1)),
                        ((xT - hw, yTS + hw), (-1, 0), (0, 1)), ((xT + hw, yTS - hw), (-1, 0), (0, 1)),
                        ((xT + hw, 0.6 - 0.29), (1, 0), (0, -1)), ((xT + hw, 0.6 + 0.29), (1, 0), (0, 1))):
        _tray_splice(mb, C, a_, b_, zrb, Lb=0.035 if abs(C[1] - 0.89) < 1e-6 else None)     # trapecio en y = 0,95
    zu = zt - 0.012 - 0.002
    for x in (xN[0] + 0.15, (xN[0] + xT) / 2 + 0.15, xT - 0.45):
        _trapeze(mb, (x, yTN), (1, 0), zu, H)
    for x in (xS[0] + 0.15, (xS[0] + xT) / 2 - 0.15):
        _trapeze(mb, (x, yTS), (1, 0), zu, H)
    for y in (-0.2, 0.95):                               # fuera del minisplit del muro +X
        _trapeze(mb, (xT, y), (0, 1), zu, H)
    # ---- puerto de entrada y cables
    outs = _entry_port(mb, x1, 0.6, 2.3, port)
    zb = zt + 0.0
    groups = []
    # los 20 cables del puerto (los mismos que entran por fuera) viajan en bloque: un carril por columna de botas y una capa por
    # fila (fila de abajo = capa de abajo), puerto -> charola corta -> transversal (+X) -> fila N. Cada capa baja a un rack
    # (la de abajo al más cercano), así ningún cable que baja atraviesa a otro que sigue de largo
    route_p = [(xT, 0.6), (xT, yTN), (xN[0] - 0.1, yTN)]
    rk = {0: xN[2], 1: xN[1], 2: xN[0]}
    for (pt, rc, mat, i, j) in outs:
        o = -0.215 + 0.0433 * (6 - i)                      # carril en la transversal: la columna 6 (más al norte) al oriente
        groups.append((mat, rc, o, zb + 0.032 * j + rc, route_p, rk[j] + (3 - i) * 0.030, pt, "N"))
    # fuerza CD desde la planta (S1) -> fila S -> transversal (lado -X) -> fila N, una por rack
    route_d = [(xS[0], yTS), (xT, yTS), (xT, yTN), (xN[0] - 0.1, yTN)]
    for i in range(len(xN)):
        o = 0.2 - 0.016 * i
        groups.append(("cable", 0.0065, o, zb + 0.0065, route_d, xN[len(xN) - 1 - i] + 0.118, None, "N"))
    # baterías -> planta (fila S)
    for i, xb in enumerate(xS[1:3]):
        groups.append(("cable", 0.009, 0.16 + 0.022 * i, zb + 0.009, [(xb, yTS), (xS[0], yTS)], xS[0] - 0.06 - 0.04 * i, "S", "S"))
    # fibra (capa superior) desde la ODF de transmisión (N1) hacia los BBU y la ODF de distribución
    route_f = [(xN[0] - 0.15, yTN), (xT - 0.3, yTN)]   # capa de arriba, sobre la fuerza CD (lado del muro de la fila N)
    for i, xd in enumerate((xN[1] - 0.125, xN[1] - 0.145, xN[2] - 0.125, xN[2] - 0.145, xN[4], xN[4] + 0.06)):
        groups.append(("paint_yellow", 0.0035, -0.110 + 0.0075 * i, zb + 0.026 + 0.0035, route_f, xd, "N1", "N"))
    for (mat, rc, o, zc, route, xd, src, row) in groups:
        # eje de la charola con curvas de radio 0,30 m muestreadas: los carriles desplazados quedan concéntricos (paralelos
        # en las vueltas: los cables vecinos no se acercan al dar la vuelta)
        dense = [(q[0], q[1]) for q in fillet([(x, y, 0.0) for (x, y) in route], 0.30, 10)] if len(route) > 2 else route
        P = _offset_route(dense, o)
        seg_y = P[-1][1]
        path = []
        if isinstance(src, Vector):                     # sale de la bota hacia -X, baja a su capa y da vuelta a su carril de la
            xi, yi = xT - o, src.y                      # transversal (escalonado: cada columna entra a un carril más al
            P = [q for q in P if q[1] > yi + 0.16 or q[0] < xT - 0.40]   # oriente que la anterior, sin cruzar a nadie)
            jr = round((zc - zb - rc) / 0.032)           # fila: la de arriba baja un poco después (no roza a la de en medio)
            path += [tuple(src), (src.x - 0.025, src.y, src.z), (xi + 0.07 - 0.012 * jr, yi, zc + 0.003), (xi, yi + 0.07, zc)]
        elif src == "N1" or src == "S" or src is None:  # sube desde el rack de origen
            if src in (None, "N1"):                     # el de carril más lejano sube más al poniente: no se cruzan
                if src is None:
                    xr0, yr0 = xS[0] + 0.02 + 0.02 * round((0.2 - o) / 0.016), yS - 0.17
                else:
                    xr0, yr0 = xN[0] - 0.17 + 0.009 * round((o + 0.110) / 0.0075), yN + 0.28
                y0_ = P[0][1]
                P = [q for q in P if not (abs(q[1] - y0_) < 1e-6 and q[0] <= xr0 + 0.04)] or [(xd, y0_)]
                path += [(xr0, yr0, 1.98), (xr0, yr0, zc - 0.08), (xr0, y0_, zc)]
            else:
                xr0, yr0 = route[0][0] + 0.04, yS - 0.17
                path += [(xr0, yr0, 1.98), (xr0, yr0, zc - 0.08), (P[0][0], P[0][1], zc)]
        # recorrido por la charola hasta el punto de bajada xd (el último tramo se corta en xd)
        sgn = 1.0 if route[-1][0] > route[-2][0] else -1.0
        pts2 = []
        for q in P:
            if abs(q[1] - seg_y) < 1e-6 and (q[0] - xd) * sgn >= 0:
                break
            pts2.append(q)
        pts2.append((xd, seg_y))
        for (x, y) in pts2:
            path.append((x, y, zc))
        y_ent = (yN + 0.28) if row == "N" else (yS - 0.17)
        path += [(xd, seg_y, zc - 0.05), (xd, y_ent, 2.08), (xd, y_ent, 1.96)]
        wire(mb, _dedupe(path), rc, mat=mat, seg=13, bend=0.035 if isinstance(src, Vector) else (0.05 if rc < 0.008 else 0.09), nseg=4)
    # ---- equipo de muro
    split = split_indoor(seed)
    mb.join(split, _T(x0, -0.05, 2.25) @ _Rz(90))
    mb.join(split, _T(x1, -0.75, 2.25) @ _Rz(-90))
    _alarm_panel(mb, _MF(x0, -0.75, 1.25, "right"))
    mb.join(extinguisher(seed), _T(x0, -1.32, 0.0) @ _Rz(90))
    ends = _ground_bar(mb, x1, 0.6, 1.85)
    ends2 = _ground_bar(mb, x1, 0.6, 0.45, n=6)
    for k, e in enumerate(ends[:6]):
        if k < 3:                                       # al plafón / charola (tierra de racks y del puerto)
            yk = 1.054 - 0.012 * k                         # por fuera del puerto y de la charola corta: no cruza el bloque
            xk = x1 - 0.11 + 0.02 * k                      # se amarra al larguero exterior de la charola corta
            wire(mb, [tuple(e), (e.x - 0.05, e.y, e.z + 0.05), (e.x - 0.09 - 0.025 * k, yk, e.z + 0.10), (xk, yk, zt + 0.02),
                      (xk, 0.6 + 0.295, zt + 0.02)],
                 0.0045, mat="sign_green", seg=13, bend=0.06, nseg=4)
        else:                                           # a la barra inferior (halo)
            e2 = ends2[k - 3]
            wire(mb, [tuple(e), (e.x - 0.04, e.y, e.z - 0.08), (e2.x - 0.04, e2.y, e2.z + 0.12), tuple(e2)], 0.0045, mat="sign_green",
                 seg=13, bend=0.05, nseg=4)
    for k, e in enumerate(ends2[3:]):                   # bajan al piso (a la malla de tierra exterior)
        wire(mb, [tuple(e), (e.x - 0.04, e.y, e.z - 0.1), (e.x - 0.02, e.y + 0.01, 0.04), (x1 - 0.004, e.y + 0.01, 0.02)], 0.0045,
             mat="sign_green", seg=13, bend=0.04, nseg=4)
    for xl in (-1.6, 0.0, 1.6):
        _led_panel(mb, xl, -0.1, H)
    _desk(mb, _T(x0, 0.25, 0) @ _Rz(-90), seed)
    return mb
