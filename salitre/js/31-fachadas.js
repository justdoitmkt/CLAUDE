'use strict';
// ───────── Arquitectura: juego de piezas para vestir cada edificio ─────────
// Por dentro nada cambia: puertas, cuartos, muebles y saqueo salen de disenar(). Aquí se modela lo de afuera.
// Cada fachada se trabaja de frente, como en un plano: b = metros de izquierda a derecha, y = altura sobre el piso, o = cuánto sale del muro.
const MOS = { [T.ESTUCO]: 3.2, [T.ADOBE]: 2.6, [T.ESTUV]: 3.2, [T.LADPIN]: 2.2, [T.LADAMA]: 1.5, [T.BLOCK]: 1.6, [T.CANTERA]: 2.3, [T.SIDING]: 2.8, [T.LOSETA]: 2.2, [T.PANELC]: 3.2, [T.CANAL]: 1.6, [T.TEJAG]: 3, [T.CELOSIA]: 1.6, [T.LARGA]: 2.2,
  [T.LADRILLO]: 1.7, [T.HORMIGON]: 3.2, [T.YESO]: 3.2, [T.TURQUESA]: 3.2, [T.LAMINA]: 2.4, [T.TABLA]: 1.5, [T.METAL]: 2, [T.BLANCO]: 1, [T.AZOTEA]: 4, [T.TEJA]: 3, [T.LONA]: 1.5, [T.ACERO]: 1.6, [T.CONCRETO]: 3 };
const mos = k => MOS[k] || 2;
const osc = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
const NEGRO = [.045, .042, .04], FIERRO = [.16, .14, .13], OXIDO = [.38, .24, .16], BLANCA = [.90, .87, .79], MADERA = [.50, .39, .28], GRIS = [.62, .60, .56];
// Bits de cara en coordenadas de fachada: 1 frente, 2 izquierda, 4 derecha, 8 arriba, 16 abajo, 32 atrás
const CARAS = [[32, 1, 2, 4, 8, 16], [1, 16, 32, 4, 8, 2], [16, 2, 1, 4, 8, 32], [2, 32, 16, 4, 8, 1]];
const NORC = [[0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0]];

class Cara {
  constructor(O, s) { this.O = O; this.M = O.M; this.e = O.e; this.s = s; this.n = s % 2 ? O.e.d : O.e.w; this.W = this.n * 4; this.nor = NORC[s]; this.tr = []; this.rec = 63; }
  p(b, y, o) { const e = this.e, Y = e.y + y; switch (this.s) { case 0: return [e.X1 - b, Y, e.z - o]; case 1: return [e.X1 + o, Y, e.Z1 - b]; case 2: return [e.x + b, Y, e.Z1 + o]; default: return [e.x - o, Y, e.z + b]; } }
  // Tramo i contado de izquierda a derecha → muro de disenar(), con su vano centrado en b
  vano(f, i) { const e = this.e, P = this.O.D.pis[f], w = e.w, d = e.d, inv = this.s < 2, a = inv ? this.n - 1 - i : i; return this.s === 0 ? P.vz[a] : this.s === 2 ? P.vz[a + d * w] : this.s === 3 ? P.vx[a * (w + 1)] : P.vx[w + a * (w + 1)]; }
  cen(v, i) { return i * 4 + (this.s < 2 ? 4 - (v.c || 2) : v.c || 2); }
  bits(c) { c &= this.rec; if (c === 63) return 63; const t = CARAS[this.s]; let r = 0; for (let i = 0; i < 6; i++) if (c >> i & 1) r |= t[i]; return r; }
  // Caja pegada a la fachada. Por omisión sin la cara de atrás
  cj(b0, b1, y0, y1, o0, o1, k, c, esc = mos(k), car = 31, em = 0, ab = 1) { const p = this.p(b0, y0, o0), q = this.p(b1, y1, o1); this.M.caja(Math.min(p[0], q[0]), p[1], Math.min(p[2], q[2]), Math.max(p[0], q[0]), q[1], Math.max(p[2], q[2]), k, c, this.bits(car), esc, ab, em); }
  // Cuadro plano mirando a la calle
  pl(b0, b1, y0, y1, o, k, c, esc = mos(k), em = 0, ab = 1) { const E = esc || 1, f = !esc; this.M.cua(this.p(b0, y0, o), this.p(b1, y0, o), this.p(b1, y1, o), this.p(b0, y1, o), this.nor, f ? 0 : b0 / E, f ? 0 : y0 / E, f ? 1 : b1 / E, f ? 1 : y1 / E, k, c, ab, em); }
  // Cuadro con un pedazo de la textura
  uv(b0, b1, y0, y1, o, k, c, U0, V0, U1, V1, em = 0) { this.M.cua(this.p(b0, y0, o), this.p(b1, y0, o), this.p(b1, y1, o), this.p(b0, y1, o), this.nor, U0, V0, U1, V1, k, c, 1, em); }
  // Cuadro cualquiera: cuatro puntos [b,y,o] en sentido antihorario vistos desde afuera
  q(a, b, c, d, k, col, esc = mos(k), em = 0, doble = 0) { this.O.cuadro(this.p(...a), this.p(...b), this.p(...c), this.p(...d), k, col, esc, em, doble); }
  t(a, b, r0, r1, n, k, c, tapa = false) { this.M.tubo(this.p(...a), this.p(...b), r0, r1, this.O.c ? n : Math.max(3, n >> 1), k, c, tapa); }
  ch(b0, b1, y0, y1, o0, o1, t = 'cosa', k = T.HORMIGON, ya = 0) { if (!this.O.col) return; const p = this.p(b0, y0, o0), q = this.p(b1, y1, o1); this.O.col.push(caj(Math.min(p[0], q[0]), p[1], Math.min(p[2], q[2]), Math.max(p[0], q[0]), q[1], Math.max(p[2], q[2]), t, k)); if (ya) this.O.col[this.O.col.length - 1].ya = 1; }
  // Silueta: lámina gruesa cuyo borde de arriba sigue los puntos [b,y]
  perfil(pts, y0, o0, o1, k, c, esc = mos(k), atras = 1) {
    const M = this.M, N = this.nor, A = [-N[0], 0, -N[2]];
    for (let i = 0; i + 1 < pts.length; i++) { const [b0, h0] = pts[i], [b1, h1] = pts[i + 1]; if (b1 - b0 < .001 && h1 > h0 - .001 && h1 < h0 + .001) continue;
      if (b1 - b0 > .001) for (const z of atras ? [0, 1] : [0]) { const o = z ? o0 : o1, n = z ? A : N, v = (b, y) => { const p = this.p(b, y, o); return M.ver(p[0], p[1], p[2], n[0], 0, n[2], b / esc, y / esc, k, c[0], c[1], c[2]); }, q = v(b0, y0); v(b1, y0); v(b1, h1); v(b0, h0); if (z) { M.tri(q, q + 2, q + 1); M.tri(q, q + 3, q + 2); } else { M.tri(q, q + 1, q + 2); M.tri(q, q + 2, q + 3); } }
      this.q([b0, h0, o1], [b1, h1, o1], [b1, h1, o0], [b0, h0, o0], k, osc(c, .9), esc); }
    const a = pts[0], z = pts[pts.length - 1]; if (a[1] > y0) this.q([a[0], y0, o0], [a[0], y0, o1], [a[0], a[1], o1], [a[0], a[1], o0], k, c, esc); if (z[1] > y0) this.q([z[0], y0, o1], [z[0], y0, o0], [z[0], z[1], o0], [z[0], z[1], o1], k, c, esc);
  }
  // Muro con hueco de medio punto: de b0 a b1, arranque del arco en ya, radio R, hasta yt
  arcada(b0, b1, ya, R, yt, o0, o1, k, c, esc = mos(k), reb = null) {
    const m = (b0 + b1) / 2, n = this.O.c ? 10 : 6, P = []; for (let i = 0; i <= n; i++) { const a = Math.PI * (1 - i / n); P.push([m + Math.cos(a) * R, ya + Math.sin(a) * R]); }
    const M = this.M, N = this.nor, A = [-N[0], 0, -N[2]], S = [[b0, ya], ...P, [b1, ya]];
    for (const z of this.O.c ? [0, 1] : [0]) { const o = z ? o0 : o1, nn = z ? A : N, v = (b, y) => { const p = this.p(b, y, o); return M.ver(p[0], p[1], p[2], nn[0], 0, nn[2], b / esc, y / esc, k, c[0], c[1], c[2]); }; for (let i = 0; i + 1 < S.length; i++) { if (S[i + 1][0] - S[i][0] < .001) continue; const q = v(...S[i]); v(...S[i + 1]); v(S[i + 1][0], yt); v(S[i][0], yt); if (z) { M.tri(q, q + 2, q + 1); M.tri(q, q + 3, q + 2); } else { M.tri(q, q + 1, q + 2); M.tri(q, q + 2, q + 3); } } }
    for (let i = 0; i < n; i++) this.q([P[i][0], P[i][1], o0], [P[i + 1][0], P[i + 1][1], o0], [P[i + 1][0], P[i + 1][1], o1], [P[i][0], P[i][1], o1], k, osc(c, .6), esc);
    if (reb && this.O.c) this.aro(m, ya, R, .16, o1 - .01, o1 + .05, reb[0], reb[1], 0, Math.PI, n);
  }
  // Aro de dovelas
  aro(m, y, R, g, o0, o1, k, c, a0 = 0, a1 = Math.PI, n = 10) {
    const P = (a, r) => [m + Math.cos(a) * r, y + Math.sin(a) * r]; for (let i = 0; i < n; i++) { const u = a1 + (a0 - a1) * i / n, v = a1 + (a0 - a1) * (i + 1) / n, a = P(u, R), b = P(v, R), d = P(u, R + g), e = P(v, R + g); this.q([...a, o1], [...b, o1], [...e, o1], [...d, o1], k, c); this.q([...d, o1], [...e, o1], [...e, o0], [...d, o0], k, osc(c, .9)); this.q([...a, o0], [...b, o0], [...b, o1], [...a, o1], k, osc(c, .6)); }
  }
  // Rótulo con caja. r = ['A'|'V'|'Q'|'M'|'O', índice]
  rot(b0, b1, y0, y1, o, r, em = 6, canto = [.26, .22, .19], g = .12) { const [k, U0, V0, U1, V1] = celda(r); this.cj(b0 - .05, b1 + .05, y0 - .05, y1 + .05, o, o + g, T.METAL, canto, 2, 31); this.uv(b0, b1, y0, y1, o + g + .012, k, [1, 1, 1], U0, V0, U1, V1, em); }
  // Rótulo de bandera: perpendicular al muro, se lee por los dos lados
  ban(b, y0, y1, o0, o1, r, em = 20, canto = [.20, .17, .15], g = .11) { const [k, U0, V0, U1, V1] = celda(r), M = this.M; this.cj(b - g, b + g, y0 - .06, y1 + .06, o0 - .06, o1 + .06, T.METAL, canto, 2, 63); for (const s of [-1, 1]) { const x = b + s * (g + .012), a = this.p(x, y0, s < 0 ? o1 : o0), z = this.p(x, y0, s < 0 ? o0 : o1), q = this.p(b + s, 0, 0), w = this.p(b, 0, 0), n = [q[0] - w[0], 0, q[2] - w[2]]; const A = s < 0 ? [x, y0, o0] : [x, y0, o1], B = s < 0 ? [x, y0, o1] : [x, y0, o0]; M.cua(this.p(...A), this.p(...B), this.p(B[0], y1, B[2]), this.p(A[0], y1, A[2]), n, U0, V0, U1, V1, k, [1, 1, 1], 1, em); } }
}
// Dónde vive cada rótulo dentro de las capas: O = los 24 de siempre
function celda([t, i]) {
  if (t === 'A') return [T.ROTA + (i >> 2), 0, 1 - (i % 4 + 1) / 4, 1, 1 - i % 4 / 4]; if (t === 'V') return [T.ROTV + (i >> 2), i % 4 / 4, 0, (i % 4 + 1) / 4, 1];
  if (t === 'Q') return [T.ROTQ + (i >> 2), i % 2 / 2, .5 - (i % 4 >> 1) / 2, (i % 2 + 1) / 2, 1 - (i % 4 >> 1) / 2]; if (t === 'M') return [T.MURAL + i, 0, 0, 1, 1];
  const v1 = 1 - (i % 8) / 8; return [T.ROT1 + (i >> 3), 0, v1 - .125, 1, v1];
}
const NEON = new Set([5, 7, 9, 19, 28, 29]), NEONC = { 5: [.35, 1, .6], 7: [1, .32, .45], 9: [1, .78, .30], 19: [1, .5, .35], 28: [1, .62, .25], 29: [1, .42, .45] };

// ── Una obra: el edificio completo que se está vistiendo ──
class Obra {
  constructor(M, e, col, cerca) { this.M = M; this.e = e; this.col = col; this.c = cerca; this.D = disenar(e); this.r = Azar(e.sem ^ 0x3F17); this.H = e.H; this.yt = e.pisos * e.H; this.S = e.ar || {}; this.caras = [0, 1, 2, 3].map(s => new Cara(this, s)); this.F = this.caras[e.frente]; this.A = this.caras[(e.frente + 2) % 4]; this.L = this.caras[(e.frente + 1) % 4]; this.R = this.caras[(e.frente + 3) % 4]; const p = this.D.pPrin, F = this.F; this.bp = 2; if (p) for (let i = 0; i < F.n; i++) if (F.vano(0, i) === p) { this.ip = i; this.bp = F.cen(p, i); this.an = p.an; } }
  // Cuadro en el mundo, con su normal calculada
  cuadro(a, b, c, d, k, col, esc = mos(k), em = 0, doble = 0) {
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2], wx = c[0] - a[0], wy = c[1] - a[1], wz = c[2] - a[2]; let nx = uy * wz - uz * wy + wy * vz - wz * vy, ny = uz * wx - ux * wz + wz * vx - wx * vz, nz = ux * wy - uy * wx + wx * vy - wy * vx; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
    const U = esc ? Math.hypot(ux, uy, uz) / esc : 1, V = esc ? Math.hypot(vx, vy, vz) / esc : 1; this.M.cua(a, b, c, d, [nx, ny, nz], 0, 0, U, V, k, col, 1, em); if (doble) this.M.cua(b, a, d, c, [-nx, -ny, -nz], 0, 0, U, V, k, osc(col, .6), 1, em);
  }
  // Caja en coordenadas del edificio: x,z desde la esquina, y desde el piso
  bx(x0, y0, z0, x1, y1, z1, k, c, esc = mos(k), car = 63 & ~8, ch = 0, em = 0) { const e = this.e; this.M.caja(e.x + x0, e.y + y0, e.z + z0, e.x + x1, e.y + y1, e.z + z1, k, c, car, esc, 1, em); if (ch) this.choca(x0, y0, z0, x1, y1, z1, ch === 1 ? 'cosa' : ch, k); }
  choca(x0, y0, z0, x1, y1, z1, t = 'cosa', k = T.HORMIGON) { const e = this.e; if (this.col) this.col.push(caj(e.x + x0, e.y + y0, e.z + z0, e.x + x1, e.y + y1, e.z + z1, t, k)); }
  tu(a, b, r0, r1, n, k, c, tapa = false) { const e = this.e; this.M.tubo([e.x + a[0], e.y + a[1], e.z + a[2]], [e.x + b[0], e.y + b[1], e.z + b[2]], r0, r1, this.c ? n : Math.max(3, n * .6 | 0), k, c, tapa); }
  // Moldura que da la vuelta por fuera del muro, sin meterse a la planta. caras: 8 = enseña arriba, 16 = enseña abajo
  anillo(y0, y1, o, k, c, esc, caras) {
    if (!this.c) { const e = this.e; return this.bx(-o, y0, -o, e.w * 4 + o, y1, e.d * 4 + o, k, c, esc, 51); } // de lejos no lleva tapas
    for (const F of this.caras) { const q = F.s % 2 ? 0 : o; F.cj(-q, F.W + q, y0, y1, 0, o, k, c, esc, 1 | (q ? 6 : 0) | caras); }
  }
  // Hueco de la escalera en la azotea, en metros del edificio
  get pozo() { const E = this.D.esc; return E ? [E.si * 4, E.sj * 4, E.si * 4 + 4, E.sj * 4 + 8] : null; }
  // ¿Cabe un bulto en la azotea sin tapar la salida de la escalera?
  cabeAz(x0, z0, x1, z1, m = 1.3) { const e = this.e, p = this.pozo; if (x0 < .3 || z0 < .3 || x1 > e.w * 4 - .3 || z1 > e.d * 4 - .3) return false; return !p || x1 < p[0] - m || x0 > p[2] + m || z1 < p[1] - m || z0 > p[3] + m; }
  // ¿Ese punto de la azotea, visto desde una fachada, cae en la caseta de la escalera?
  enCaseta(F, b, o, m = .25) { const z = !this.e.teja && this.pozo; if (!z) return false; const p = F.p(b, 0, o), x = p[0] - this.e.x, q = p[2] - this.e.z; return x > z[0] - m && x < z[2] + m && q > z[1] - m && q < z[3] + m; }
  // Lugar libre en la azotea para un bulto de w×d; null si no hay
  lugarAz(w, d, r = this.r) { const e = this.e; for (let k = 0; k < 14; k++) { const x = r.ran(.5, e.w * 4 - w - .5), z = r.ran(.5, e.d * 4 - d - .5); if (e.w * 4 - w < 1 || e.d * 4 - d < 1) return null; if (this.cabeAz(x, z, x + w, z + d) && !(this.azo || []).some(q => x < q[2] + .3 && x + w > q[0] - .3 && z < q[3] + .3 && z + d > q[1] - .3)) { (this.azo || (this.azo = [])).push([x, z, x + w, z + d]); return [x, z]; } } return null; }
}

// ───────── Cuánto espacio hay frente a cada fachada ─────────
// La banqueta mide 4 m y en su orilla van postes y faros; entre edificios manda el vecino
const Hueco = {
  de(e, s) {
    const c = e.hu || (e.hu = []); if (c[s] !== undefined) return c[s]; const cx = +e.id.split(',')[0], cz = +e.id.split(',')[1], X = cx * CH, Z = cz * CH, p = Mundo.plan(cx, cz); let d = e.enCiudad ? [e.z - Z - 5.3, X + 58.7 - e.X1, Z + 58.7 - e.Z1, e.x - X - 5.3][s] : [e.z - Z - 7, X + 57 - e.X1, Z + 57 - e.Z1, e.x - X - 7][s];
    for (const o of p.eds) if (o !== e) { if (s % 2 === 0) { if (o.X1 > e.x - .3 && o.x < e.X1 + .3) { const g = s ? o.z - e.Z1 : e.z - o.Z1; if (g > -.1) d = Math.min(d, g / 2 - .45); } } else if (o.Z1 > e.z - .3 && o.z < e.Z1 + .3) { const g = s === 1 ? o.x - e.X1 : e.x - o.X1; if (g > -.1) d = Math.min(d, g / 2 - .45); } }
    return c[s] = Math.max(0, d);
  }
};

// ───────── Ventanas ─────────
// Lo que enmarca un vano. bc = centro, hw = medio ancho, s y h = alturas de abajo y arriba. K y C = muro y color
const VEN = {
  madera(F, b, w, s, h, S) { const c = S.cm || [.62, .56, .44]; F.cj(b - w - .09, b + w + .09, h - .03, h + .11, 0, .07, T.TABLA, c, 1.5); for (const q of [-1, 1]) F.cj(b + q * (w + .035) - .055, b + q * (w + .035) + .055, s, h, 0, .05, T.TABLA, c, 1.5, 7); if (s > .1) F.cj(b - w - .14, b + w + .14, s - .09, s + .01, 0, .13, T.TABLA, osc(c, .9), 1.5); },
  piedra(F, b, w, s, h, S) { const k = S.kp || T.CANTERA, c = S.cp || [1, .96, .88]; F.cj(b - w - .22, b + w + .22, h, h + .26, 0, .08, k, c); F.cj(b - .13, b + .13, h - .02, h + .36, .06, .13, k, osc(c, 1.05)); for (const q of [-1, 1]) F.cj(b + q * (w + .09) - .09, b + q * (w + .09) + .09, s, h, 0, .055, k, c, undefined, 7); if (s > .1) { F.cj(b - w - .26, b + w + .26, s - .14, s, 0, .16, k, c); for (const q of [-1, 1]) F.cj(b + q * (w + .08) - .07, b + q * (w + .08) + .07, s - .34, s - .14, 0, .11, k, osc(c, .85), undefined, 23); } },
  moldura(F, b, w, s, h, S) { const c = S.cp || BLANCA; F.cj(b - w - .17, b + w + .17, h, h + .17, 0, .06, T.ESTUCO, c); F.cj(b - w - .23, b + w + .23, h + .17, h + .24, 0, .12, T.ESTUCO, c); for (const q of [-1, 1]) F.cj(b + q * (w + .085) - .085, b + q * (w + .085) + .085, s, h, 0, .05, T.ESTUCO, c, undefined, 7); if (s > .1) F.cj(b - w - .22, b + w + .22, s - .12, s, 0, .11, T.ESTUCO, c); },
  contra(F, b, w, s, h, S) { const c = S.cs || [.20, .36, .33]; VEN.madera(F, b, w, s, h, S); if (w > 1) return; for (const q of [-1, 1]) { const x = b + q * (w + .09 + .26); F.cj(x - .25, x + .25, Math.max(s, .5) - .02, h + .02, .01, .055, T.TABLA, c, 0); if (F.O.c) for (const g of [.25, .5, .75]) F.cj(x - .21, x + .21, mez(s, h, g) - .025, mez(s, h, g) + .025, .055, .075, T.TABLA, osc(c, .7), 1); } },
  acero(F, b, w, s, h, S) { const c = S.cm || FIERRO; F.cj(b - w - .05, b + w + .05, h - .02, h + .05, 0, .05, T.METAL, c); if (s > .1) F.cj(b - w - .08, b + w + .08, s - .07, s, 0, .11, T.HORMIGON, [.7, .67, .6]); for (const q of [-1, 1]) F.cj(b + q * (w + .01) - .035, b + q * (w + .01) + .035, s, h, 0, .05, T.METAL, c, 2, 7); },
  cajon(F, b, w, s, h, S) { const k = S.kc || T.PANELC, c = S.cp || [.92, .88, .80], g = S.sal || .34; if (s < 1.8) for (const q of [-1, 1]) F.ch(b + q * (w + .1) - .1, b + q * (w + .1) + .1, s, h, -.02, g, 'cosa', k, 1); if (!F.O.c) { const u = b - w - .2, v = b + w + .2, a = F.rec; F.rec = 63; F.pl(u, v, h, h + .16, g, k, c); F.pl(u, v, s - .16, s, g, k, c); F.pl(u, u + .2, s, h, g, k, c); F.pl(v - .2, v, s, h, g, k, c); F.cj(u, v, s - .16, h + .16, 0, g, k, c, undefined, 6); F.rec = a; return; } F.cj(b - w - .2, b + w + .2, h, h + .16, 0, g, k, c); F.cj(b - w - .2, b + w + .2, s - .16, s, 0, g, k, c); for (const q of [-1, 1]) F.cj(b + q * (w + .1) - .1, b + q * (w + .1) + .1, s, h, 0, g, k, c, undefined, 7); },
  capelo(F, b, w, s, h, S) { const k = S.kp || T.LADRILLO, c = S.cp || [1.1, .96, .86]; const n = 5, H = .30; for (let i = 0; i < n; i++) { const u = -1 + i * 2 / n, v = u + 2 / n, y = a => h + .10 * (1 - a * a); F.q([b + u * (w + .12), y(u), .07], [b + v * (w + .12), y(v), .07], [b + v * (w + .18), y(v) + H, .07], [b + u * (w + .18), y(u) + H, .07], k, c); F.q([b + u * (w + .18), y(u) + H, .07], [b + v * (w + .18), y(v) + H, .07], [b + v * (w + .18), y(v) + H, 0], [b + u * (w + .18), y(u) + H, 0], k, osc(c, .9)); F.q([b + u * (w + .12), y(u), 0], [b + v * (w + .12), y(v), 0], [b + v * (w + .12), y(v), .07], [b + u * (w + .12), y(u), .07], k, osc(c, .6)); } F.cj(b - w - .03, b + w + .03, h, h + .11, -.06, .0, T.LADRILLO, [.5, .45, .42]); if (s > .1) F.cj(b - w - .12, b + w + .12, s - .13, s, 0, .11, T.CANTERA, [1, .95, .86]); },
  deco(F, b, w, s, h, S) { const c = S.cp || [.95, .88, .74], a = S.ca || [.30, .46, .42]; for (const q of [-1, 1]) F.cj(b + q * (w + .1) - .1, b + q * (w + .1) + .1, s - .35, h + .35, 0, .12, T.ESTUCO, c, undefined, 15); F.cj(b - w, b + w, h, h + .24, 0, .045, T.LARGA, a, 1); if (s > .1) { F.cj(b - w, b + w, s - .30, s, 0, .045, T.LARGA, a, 1); if (F.O.c) for (const q of [-.5, 0, .5]) F.cj(b + q * w - .03, b + q * w + .03, s - .30, s - .02, .045, .09, T.ESTUCO, c, undefined, 15); } },
  arco(F, b, w, s, h, S) { const k = S.kp || T.ESTUCO, c = S.cp || BLANCA; F.aro(b, h, w, .15, 0, .07, k, c, 0, Math.PI, F.O.c ? 8 : 5); const n = F.O.c ? 8 : 5; for (let i = 0; i < n; i++) { const u = Math.PI * (1 - i / n), v = Math.PI * (1 - (i + 1) / n); F.q([b + Math.cos(u) * w, h, .012], [b + Math.cos(v) * w, h, .012], [b + Math.cos(v) * w, h + Math.sin(v) * w, .012], [b + Math.cos(u) * w, h + Math.sin(u) * w, .012], S.kt || T.TABLA, S.ct || [.36, .27, .20]); } for (const q of [-1, 1]) F.cj(b + q * (w + .075) - .075, b + q * (w + .075) + .075, s, h, 0, .06, k, c, undefined, 7); if (s > .1) F.cj(b - w - .2, b + w + .2, s - .12, s, 0, .13, k, c); },
  lisa(F, b, w, s, h, S) { if (s > .1) F.cj(b - w - .1, b + w + .1, s - .09, s, 0, .09, T.HORMIGON, S.cp || [.72, .68, .60]); }
};
// Ventanas que ya no abren: tapiadas, con cortina metálica, postigos o vidrio sucio. Van donde por dentro hay muro; le dan ritmo a la fachada
const CIE = {
  vidrio(F, b, w, s, h, S, r) { const i = r.ent(0, 15), x = i % 4 / 4, y = 1 - ((i >> 2) + 1) / 4, n = w > 1.05 ? 2 : 1; for (let j = 0; j < n; j++) { const a = b - w + j * 2 * w / n; F.uv(a, a + 2 * w / n, s, h, .016, T.VENTANAS, [1, 1, 1], x + .004, y + .004, x + .246, y + .246, h01(F.e.sem, b * 7 | 0, s * 9 | 0) < .05 ? 34 : 0); } },
  tapiada(F, b, w, s, h, S, r) { F.pl(b - w, b + w, s, h, .012, r.si(.6) ? T.BLOCK : T.LADRILLO, [.92, .88, .82]); },
  tablas(F, b, w, s, h, S, r) { if (!F.O.c) return F.pl(b - w, b + w, s, h, .012, T.TABLA, osc(MADERA, .7)); F.pl(b - w, b + w, s, h, .012, T.BLANCO, NEGRO); let y = s + .04; while (y < h - .1) { const a = r.ran(.16, .24), g = r.ran(-.06, .06), x = r.ran(-.05, .1), c = osc(MADERA, r.ran(.8, 1.2)); F.q([b - w - x, y - g, .05], [b + w + x, y + g, .05], [b + w + x, y + a + g, .05], [b - w - x, y + a - g, .05], T.TABLA, c, 1.2); y += a + r.ran(.02, .16); } },
  postigo(F, b, w, s, h, S) { const c = S.cs || [.30, .36, .30]; if (!F.O.c) return F.pl(b - w, b + w, s, h, .03, T.TABLA, c, 0); for (const q of [-1, 1]) { F.cj(b + (q < 0 ? -w : .01), b + (q < 0 ? -.01 : w), s, h, 0, .035, T.TABLA, c, 0); if (F.O.c) for (const g of [.33, .66]) F.cj(b + (q < 0 ? -w + .05 : .06), b + (q < 0 ? -.06 : w - .05), mez(s, h, g) - .03, mez(s, h, g) + .03, .035, .055, T.TABLA, osc(c, .72), 1); } },
  cortina(F, b, w, s, h, S, r) { const c = S.cc || r.de([[.95, .95, .92], [.62, .74, .72], [.86, .60, .42], [.58, .62, .72], [.78, .74, .52]]); F.uv(b - w, b + w, s, h, .02, T.CORTINA, c, 0, 0, Math.max(1, w), 1); if (F.O.c) F.cj(b - w - .08, b + w + .08, h, h + .30, 0, .22, T.METAL, osc(c, .55)); if (F.O.c) for (const q of [-1, 1]) F.cj(b + q * (w + .03) - .05, b + q * (w + .03) + .05, s, h, 0, .07, T.METAL, osc(c, .45), 2, 7); },
  celosia(F, b, w, s, h, S) { F.pl(b - w, b + w, s, h, .02, T.CELOSIA, S.cl || [1, .95, .86]); },
  panel(F, b, w, s, h, S) { F.pl(b - w, b + w, s, h, .012, S.kl || T.LARGA, S.ca || [.34, .50, .48]); }
};
// Quién lleva qué: muro ciego por uso, abajo y arriba. [probabilidad abajo, tipos abajo, probabilidad arriba, tipos arriba]
const RIT = {
  vivienda: [.34, ['postigo', 'tapiada', 'tablas'], .62, ['vidrio', 'vidrio', 'vidrio', 'postigo', 'tapiada']],
  tienda: [.48, ['cortina', 'cortina', 'tapiada'], .70, ['vidrio', 'vidrio', 'vidrio', 'tapiada', 'tablas']],
  oficina: [.66, ['tapiada', 'cortina', 'tablas'], .92, ['vidrio']],
  nave: [.25, ['tapiada', 'tablas'], .3, ['vidrio']],
  nada: [0, [], 0, []]
};

// ───────── Muros ─────────
// Un paño con su desgaste: donde el enjarre se cayó asoma el material de abajo (S.dk). La forma del hueco la dibuja el sombreador
function pano(F, b0, b1, y0, y1, k, c, S, ab) {
  const M = F.M, N = F.nor, E = mos(k), O = F.O, yt = O.yt, d = S.dano && !G.rap && S.dk !== k ? S.dano : 0, kd = S.dk ?? T.LADRILLO;
  const v = (b, y, s) => { const p = F.p(b, y, 0); let m = 0; if (d) { m = d + (y < .7 ? .13 : 0) + (y > yt - .5 ? .08 : 0) + (b < .5 || b > F.W - .5 ? .07 : 0) + (h01(F.e.sem, (b / 4 | 0) + F.s * 40, y / 3 | 0) - .5) * .34; m = m < 0 ? 0 : m > .8 ? .8 : m; } return M.ver(p[0], p[1], p[2], N[0], N[1], N[2], (b + S.fu) / E, y / E, k, c[0] * s, c[1] * s, c[2] * s, kd, m * 255); };
  const j = .004; b0 -= j; b1 += j; y1 += j; // los paños se enciman un pelo: sin rendijas entre piezas de distinto largo
  const q = v(b0, y0, ab); v(b1, y0, ab); v(b1, y1, 1); v(b0, y1, 1); M.tri(q, q + 1, q + 2); M.tri(q, q + 2, q + 3);
}
const trozosB = (F, v, H) => F.s < 2 ? trozos(v, H).map(([a, b, s, h]) => [4 - b, 4 - a, s, h]) : trozos(v, H);
const PUE = {
  madera(F, b, w, h, S) { const c = S.cm || [.46, .34, .23]; F.cj(b - w - .1, b + w + .1, h - .02, h + .12, 0, .08, T.TABLA, c, 1.5); for (const q of [-1, 1]) F.cj(b + q * (w + .045) - .065, b + q * (w + .045) + .065, 0, h, 0, .06, T.TABLA, c, 1.5, 7); },
  piedra(F, b, w, h, S) { const k = S.kp || T.CANTERA, c = S.cp || [1, .96, .88]; for (const q of [-1, 1]) { F.cj(b + q * (w + .17) - .17, b + q * (w + .17) + .17, 0, h, 0, .11, k, c, undefined, 7); F.cj(b + q * (w + .17) - .21, b + q * (w + .17) + .21, 0, .34, 0, .16, k, osc(c, .88), undefined, 15); } F.cj(b - w - .42, b + w + .42, h, h + .34, 0, .15, k, c); F.cj(b - w - .5, b + w + .5, h + .34, h + .44, 0, .24, k, osc(c, 1.05)); F.cj(b - .15, b + .15, h - .02, h + .40, .15, .22, k, osc(c, 1.06)); },
  arco(F, b, w, h, S) { const k = S.kp || T.CANTERA, c = S.cp || [1, .96, .88], n = F.O.c ? 9 : 5; F.aro(b, h, w + .02, .26, 0, .12, k, c, 0, Math.PI, n); for (let i = 0; i < n; i++) { const u = Math.PI * (1 - i / n), v = Math.PI * (1 - (i + 1) / n), R = w + .02; F.q([b + Math.cos(u) * R, h, .015], [b + Math.cos(v) * R, h, .015], [b + Math.cos(v) * R, h + Math.sin(v) * R, .015], [b + Math.cos(u) * R, h + Math.sin(u) * R, .015], T.TABLA, [.34, .25, .18]); } for (const q of [-1, 1]) { F.cj(b + q * (w + .15) - .14, b + q * (w + .15) + .14, 0, h, 0, .11, k, c, undefined, 7); F.cj(b + q * (w + .15) - .2, b + q * (w + .15) + .2, h - .14, h + .02, 0, .16, k, osc(c, .92)); } },
  deco(F, b, w, h, S) { const c = S.cp || [.95, .88, .74], a = S.ca || [.30, .46, .42]; for (const q of [-1, 1]) for (const [g, o] of [[.34, .19], [.52, .27]]) F.ch(b + q * (w + g) - .09, b + q * (w + g) + .09, 0, h, -.02, o, 'cosa', T.ESTUCO, 1); for (const [g, o, y] of [[.16, .10, .30], [.34, .19, .55], [.52, .27, .34]]) for (const q of [-1, 1]) F.cj(b + q * (w + g) - .09, b + q * (w + g) + .09, 0, h + y, 0, o, T.ESTUCO, c, undefined, 15); F.cj(b - w - .08, b + w + .08, h, h + .30, 0, .07, T.LARGA, a, 1); },
  nave(F, b, w, h, S) { const c = S.cm || FIERRO; F.cj(b - w - .14, b + w + .14, h, h + .18, 0, .1, T.METAL, c); for (const q of [-1, 1]) F.cj(b + q * (w + .07) - .07, b + q * (w + .07) + .07, 0, h, 0, .09, T.METAL, c, 2, 7); }
};

// ───────── Remates: lo que se ve contra el cielo ─────────
const altoPretil = e => e.pisos > 1 ? .95 : .5;
function pretil(O, S, tapa = 1) {
  const e = O.e, yt = O.yt, ph = altoPretil(e), g = .22, k = S.muro, c = osc(S.tinte, .86), W = e.w * 4, D = e.d * 4, kt = S.kr || T.HORMIGON, ct = S.cr || [S.tinte[0] * .74, S.tinte[1] * .71, S.tinte[2] * .66];
  for (const [x0, z0, x1, z1, ad] of [[-.06, -.06, W + .06, g, 16], [-.06, D - g, W + .06, D + .06, 32], [-.06, g, g, D - g, 1], [W - g, g, W + .06, D - g, 2]]) { O.bx(x0, yt - .12, z0, x1, yt + ph, z1, k, c, mos(k), O.c ? 63 & ~8 : 51 & ~ad); O.choca(x0, yt - .12, z0, x1, yt + ph, z1, 'muro', k); if (tapa) O.bx(x0 - .07, yt + ph, z0 - .07, x1 + .07, yt + ph + .1, z1 + .07, kt, ct, 2, O.c ? 63 : 55 & ~ad); }
  return ph;
}
const moldA = (O, y0, y1, o, k, c, cs = O.caras) => { for (const F of cs) F.cj(-o, F.W + o, y0, y1, 0, o, k, c, undefined, 25); };
// Silueta al frente, encima del pretil, con su choque
function frontis(O, S, pts, k = S.muro, c = S.tinte, g = .24, F = O.F) { const ph = altoPretil(O.e), y0 = O.yt + ph * .5, h = Math.max(...pts.map(p => p[1])); F.perfil(pts, y0, -g, .07, k, c); let a = null; for (let i = 0; i + 1 < pts.length; i++) { const [b0, h0] = pts[i], [b1, h1] = pts[i + 1]; if (b1 - b0 > .05) F.ch(b0, b1, O.yt, Math.min(h0, h1) * .5 + Math.max(h0, h1) * .5, -g, .07, 'muro', k); } return h; }
const REM = {
  recto(O, S) { pretil(O, S); },
  bajo(O, S) { pretil(O, S, 0); moldA(O, O.yt + altoPretil(O.e), O.yt + altoPretil(O.e) + .07, .05, T.HORMIGON, osc(S.tinte, .7)); },
  cornisa(O, S) { const ph = pretil(O, S), y = O.yt, c = S.cr || osc(S.tinte, 1.02), k = S.kr || T.ESTUCO; for (const F of O.caras) { F.cj(-.34, F.W + .34, y + ph - .06, y + ph + .12, -.1, .34, k, c); F.cj(-.24, F.W + .24, y + ph - .2, y + ph - .06, 0, .24, k, osc(c, .92)); F.cj(-.1, F.W + .1, y - .30, y - .12, 0, .12, k, c); if (O.c && (F === O.F || O.e.pisos < 5)) for (let b = .2; b < F.W; b += F === O.F ? .8 : 1.33) F.cj(b - .09, b + .09, y + ph - .52, y + ph - .2, 0, .20, k, osc(c, .84), undefined, 23); } },
  corbel(O, S) { const ph = pretil(O, S), y = O.yt + ph, k = S.muro, c = S.tinte; for (const F of O.caras) { if (F !== O.F && !O.c) continue; for (const [a, o] of [[-.52, .06], [-.38, .12], [-.24, .18]]) F.cj(-o, F.W + o, y + a, y + a + .15, 0, o, k, osc(c, 1.05), undefined, F === O.F ? 31 : 25); if (O.c && F === O.F) { for (let b = .16; b < F.W; b += .5) F.cj(b - .07, b + .07, y - .74, y - .52, 0, .07, k, osc(c, .95), undefined, 23); for (let i = 0; i < F.n; i++) { F.cj(i * 4 + .4, i * 4 + 3.6, O.yt - .62, O.yt - .55, 0, .05, k, osc(c, 1.1)); F.cj(i * 4 + .4, i * 4 + 3.6, O.yt - .16, O.yt - .09, 0, .05, k, osc(c, 1.1)); } } } const m = O.F.W / 2; if (O.F.W > 11 || O.e.sem % 2) { frontis(O, S, [[m - 2.2, y + .1], [m - 2.2, y + .62], [m - 1.5, y + .62], [m, y + 1.15], [m + 1.5, y + .62], [m + 2.2, y + .62], [m + 2.2, y + .1]]); O.F.cj(m - 2.3, m + 2.3, y + .5, y + .6, .07, .16, T.CANTERA, [1, .95, .86]); } },
  escalon(O, S) { const ph = pretil(O, S), y = O.yt + ph, F = O.F, m = F.W / 2, a = Math.min(m - .3, 5), q = S.cr || osc(S.tinte, 1.05); frontis(O, S, [[m - a, y], [m - a, y + .4], [m - a * .68, y + .4], [m - a * .68, y + .8], [m - a * .36, y + .8], [m - a * .36, y + 1.35], [m + a * .36, y + 1.35], [m + a * .36, y + .8], [m + a * .68, y + .8], [m + a * .68, y + .4], [m + a, y + .4], [m + a, y]]); for (const [u, h] of [[1, .4], [.68, .8], [.36, 1.35]]) F.cj(m - a * u - .07, m + a * u + .07, y + h, y + h + .09, -.28, .13, T.ESTUCO, q); if (O.c) for (const u of [-.24, -.12, 0, .12, .24]) F.cj(m + a * u - .07, m + a * u + .07, y - 1.0, y + 1.22, .07, .15, T.ESTUCO, q, undefined, 15); },
  mision(O, S) { const ph = pretil(O, S), y = O.yt + ph, F = O.F, m = F.W / 2, a = Math.min(m - .5, 4.4), P = [[m - a, y]]; const cu = (b0, h0, b1, h1, n, s) => { for (let i = 1; i <= n; i++) { const t = i / n * Math.PI / 2; P.push(s ? [b0 + (b1 - b0) * Math.sin(t), h0 + (h1 - h0) * (1 - Math.cos(t))] : [b0 + (b1 - b0) * (1 - Math.cos(t)), h0 + (h1 - h0) * Math.sin(t)]); } }, n = O.c ? 5 : 3; cu(m - a, y, m - a * .55, y + .75, n, 1); P.push([m - a * .48, y + .75]); cu(m - a * .48, y + .75, m, y + 1.75, n + 2, 0); const I = P.slice(0, -1).reverse().map(([b, h]) => [2 * m - b, h]); const T_ = [...P, ...I]; frontis(O, S, T_); const cb = S.cp || BLANCA; for (let i = 0; i + 1 < T_.length; i++) { const A = T_[i], B = T_[i + 1]; F.q([A[0], A[1] - .07, .15], [B[0], B[1] - .07, .15], [B[0], B[1] + .13, .15], [A[0], A[1] + .13, .15], T.ESTUCO, cb); F.q([A[0], A[1] - .07, .06], [B[0], B[1] - .07, .06], [B[0], B[1] - .07, .15], [A[0], A[1] - .07, .15], T.ESTUCO, osc(cb, .6), undefined, 0, 1); F.q([A[0], A[1] + .13, .15], [B[0], B[1] + .13, .15], [B[0], B[1] + .13, -.28], [A[0], A[1] + .13, -.28], T.ESTUCO, osc(cb, .92)); } if (O.c) { F.aro(m, y + .72, .32, .12, .07, .14, T.ESTUCO, cb, 0, TAU, 14); F.t([m, y + .72, .072], [m, y + .72, .078], .32, .32, 14, T.BLANCO, NEGRO, .001); } },
  voladizo(O, S) { const ph = altoPretil(O.e), e = O.e, W = e.w * 4, D = e.d * 4, c = S.cr || [.86, .82, .74]; pretil(O, S, 0); const s = [0, 1, 2, 3].map(i => Math.min(i === e.frente ? 1.5 : .55, Hueco.de(e, i) + .25)); O.bx(-s[3], O.yt + ph, -s[0], W + s[1], O.yt + ph + .18, .5, T.ESTUCO, c, 3, 63); O.bx(-s[3], O.yt + ph, D - .5, W + s[1], O.yt + ph + .18, D + s[2], T.ESTUCO, c, 3, 63); O.bx(-s[3], O.yt + ph, .5, .5, O.yt + ph + .18, D - .5, T.ESTUCO, c, 3, 63); O.bx(W - .5, O.yt + ph, .5, W + s[1], O.yt + ph + .18, D - .5, T.ESTUCO, c, 3, 63); },
  almena(O, S) { const ph = altoPretil(O.e), y = O.yt, e = O.e; pretil(O, S, 0); const r = Azar(e.sem ^ 0x71); for (const F of O.caras) { const P = []; const n = F.n * 2; for (let i = 0; i <= n; i++) { const u = i / n, es = Math.max(0, 1 - Math.min(u, 1 - u) * 7); P.push([-.06 + u * (F.W + .12), y + ph + .12 + es * .42 + r.ran(-.05, .09)]); } F.perfil(P, y + ph - .04, -.24, .08, S.muro, S.tinte); if (O.c) for (let i = 0; i < F.n; i++) if (i % 2 === 0 || F.n < 4) { const b = i * 4 + 1; F.cj(b - .07, b + .07, y - .08, y + .05, 0, .5, T.TABLA, [.44, .33, .23], 1.2, 31); F.pl(b - .12, b + .12, y - 1.5, y - .1, .012, S.muro, osc(S.tinte, .62)); } } },
  falso(O, S) { const ph = pretil(O, S, 0), F = O.F, y = O.yt + ph, h = S.hf || 1.5, c = S.tinte; frontis(O, S, [[-.06, y], [-.06, y + h * .72], [F.W * .18, y + h * .72], [F.W * .18, y + h], [F.W * .82, y + h], [F.W * .82, y + h * .72], [F.W + .06, y + h * .72], [F.W + .06, y]], S.kf || S.muro, c); const k = S.cr || osc(c, .7); F.cj(F.W * .18 - .14, F.W * .82 + .14, y + h, y + h + .14, -.3, .28, T.TABLA, k); F.cj(F.W * .18, F.W * .82, y + h - .16, y + h, .07, .16, T.TABLA, osc(k, .85)); for (const [a, b] of [[-.16, F.W * .18 + .02], [F.W * .82 - .02, F.W + .16]]) F.cj(a, b, y + h * .72, y + h * .72 + .12, -.3, .24, T.TABLA, k); if (O.c) for (let b = .4; b < F.W; b += 1.06) { const hi = b > F.W * .18 && b < F.W * .82 ? h : h * .72; F.cj(b - .05, b + .05, y + hi - .34, y + hi - .01, .07, .22, T.TABLA, osc(k, .9), 1, 23); } for (const q of [.25, .75]) F.q([F.W * q - .05, y, -.24], [F.W * q + .05, y, -.24], [F.W * q + .05, y + h * .9, -.3], [F.W * q - .05, y + h * .9, -.3], T.TABLA, MADERA, 1, 0, 1); },
  fronton(O, S) { const ph = pretil(O, S), F = O.F, y = O.yt + ph, a = Math.min(F.W / 2 + .1, 6), m = F.W / 2, h = a * .30, k = S.kp || T.CANTERA, c = S.cp || [1, .96, .88]; frontis(O, S, [[m - a, y + .06], [m, y + h], [m + a, y + .06]], k, osc(c, .93)); F.cj(m - a - .2, m + a + .2, y - .2, y + .06, 0, .38, k, c); for (const s of [-1, 1]) { F.q(s < 0 ? [m - a - .2, y + .06, .38] : [m, y + h, .38], s < 0 ? [m, y + h, .38] : [m + a + .2, y + .06, .38], s < 0 ? [m, y + h + .24, .38] : [m + a + .2, y + .30, .38], s < 0 ? [m - a - .2, y + .30, .38] : [m, y + h + .24, .38], k, c); F.q(s < 0 ? [m - a - .2, y + .30, .38] : [m, y + h + .24, .38], s < 0 ? [m, y + h + .24, .38] : [m + a + .2, y + .30, .38], s < 0 ? [m, y + h + .24, -.28] : [m + a + .2, y + .30, -.28], s < 0 ? [m - a - .2, y + .30, -.28] : [m, y + h + .24, -.28], k, osc(c, .9)); F.q(s < 0 ? [m, y + h, .38] : [m + a + .2, y + .06, .38], s < 0 ? [m - a - .2, y + .06, .38] : [m, y + h, .38], s < 0 ? [m - a - .2, y + .06, .07] : [m, y + h, .07], s < 0 ? [m, y + h, .07] : [m + a + .2, y + .06, .07], k, osc(c, .55)); } },
  alero(O, S) { const ph = pretil(O, S, 0), y = O.yt + ph, k = S.ktj || T.TEJA, c = S.ctj || [.95, .8, .7]; for (const F of O.caras) { const o = Math.min(.75, Hueco.de(O.e, F.s) + .2); if (o < .2) continue; F.q([-o, y - .42, o], [F.W + o, y - .42, o], [F.W + .05, y + .2, -.1], [-.05, y + .2, -.1], k, c); F.q([-o, y - .46, o], [-.02, y - .42, 0], [F.W + .02, y - .42, 0], [F.W + o, y - .46, o], T.TABLA, [.34, .26, .2]); F.cj(-o, F.W + o, y - .48, y - .41, o - .05, o, T.TABLA, [.42, .32, .22], 1.5, 31); if (O.c && F === O.F) for (let b = .3; b < F.W; b += .8) F.cj(b - .05, b + .05, y - .56, y - .44, 0, o - .06, T.TABLA, [.36, .27, .19], 1.5, 22); } },
  // Edificio tocado por la guerra: le falta la corona
  ruina(O, S) { REM.recto(O, S); corona(O, S); }
};
// Pisos de arriba en los huesos: columnas, losas rotas, pedazos de muro y varilla al aire
function corona(O, S, np = 1) {
  const e = O.e, r = Azar(e.sem ^ 0x9C3), az = Azar(e.sem ^ 0x1F7), W = e.w * 4, D = e.d * 4, y = O.yt, H = e.H, c = [.60, .57, .52], esq = r.ent(0, 3), cx = [0, W, W, 0][esq], cz = [0, 0, D, D][esq], R = Math.max(W, D) * r.ran(.75, 1.05), pz = O.pozo;
  const vivo = (x, z, f) => { const d = Math.hypot(x - cx, z - cz) / R; return d < 1 - f * .34 && !(pz && x > pz[0] - 1.2 && x < pz[2] + 1.2 && z > pz[1] - 1.2 && z < pz[3] + 1.2); };
  for (let f = 0; f < np; f++) { const b = y + f * H + (f ? 0 : 0);
    for (let i = 0; i <= e.w; i++) for (let j = 0; j <= e.d; j++) { if (i && i < e.w && j && j < e.d && (i + j) % 2) continue; const x = lim(i * 4, .25, W - .25), z = lim(j * 4, .25, D - .25); if (!vivo(x, z, f)) continue; const h = vivo(x, z, f + .35) ? H : H * r.ran(.3, .85), g = .21; if (!O.c && i && i < e.w && j && j < e.d) continue; O.bx(x - g, b - .05, z - g, x + g, b + h, z + g, T.HORMIGON, c, 3, 51); O.choca(x - g, b, z - g, x + g, b + h, z + g, 'cosa', T.HORMIGON); if (h < H && O.c) for (let k = 0; k < 4; k++) { const a = x + (k % 2 ? .12 : -.12), q = z + (k > 1 ? .12 : -.12); O.tu([a, b + h - .05, q], [a + az.ran(-.25, .25), b + h + az.ran(.4, 1.1), q + az.ran(-.25, .25)], .014, .012, 3, T.METAL, OXIDO); } }
    for (let i = 0; i < e.w; i++) for (let j = 0; j < e.d; j++) { const a = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]].map(([p, q]) => vivo(lim(p * 4, .25, W - .25), lim(q * 4, .25, D - .25), f + .35)); const n = a.filter(Boolean).length; if (n < 3) continue; const x0 = i * 4, z0 = j * 4, t = .24, col = osc(c, r.ran(.86, 1.02)); if (n === 4) { O.bx(x0, b + H - t, z0, x0 + 4, b + H, z0 + 4, T.HORMIGON, col, 3, O.c ? 63 : 12 | (i ? 0 : 2) | (i === e.w - 1 ? 1 : 0) | (j ? 0 : 32) | (j === e.d - 1 ? 16 : 0)); O.choca(x0, b + H - t, z0, x0 + 4, b + H, z0 + 4, 'losa', T.HORMIGON); } else { const P = [[x0, z0], [x0 + 4, z0], [x0 + 4, z0 + 4], [x0, z0 + 4]].filter((_, q) => a[q]), w = P.map(([p, q]) => [e.x + p, e.y + b + H, e.z + q]), u = w.map(v => [v[0], v[1] - t, v[2]]); O.cuadro(w[2], w[1], w[0], w[0], T.HORMIGON, col); O.cuadro(u[0], u[1], u[2], u[2], T.HORMIGON, osc(col, .6)); for (let q = 0; q < 3; q++) { const A = w[q], B = w[(q + 1) % 3]; O.cuadro(A, B, [B[0], B[1] - t, B[2]], [A[0], A[1] - t, A[2]], T.HORMIGON, osc(col, .8), 3, 0, 1); } if (O.c) for (let q = 0; q < 3; q++) { const m = az(), A = w[0], B = w[2]; O.M.tubo([mez(A[0], B[0], m), A[1] - .1, mez(A[2], B[2], m)], [mez(A[0], B[0], m) + az.ran(-1, 1), A[1] - az.ran(.1, .7), mez(A[2], B[2], m) + az.ran(-1, 1)], .014, .012, 3, T.METAL, OXIDO, false); } } }
    // Lienzos de muro que quedaron en pie
    for (const F of O.caras) for (let i = 0; i < F.n; i++) { const p0 = F.p(i * 4, 0, -.2), p1 = F.p(i * 4 + 4, 0, -.2), v0 = vivo(p0[0] - e.x, p0[2] - e.z, f), v1 = vivo(p1[0] - e.x, p1[2] - e.z, f); if (!v0 || !v1 || r.si(.25)) continue; const P = []; const n = O.c ? 7 : 2, h0 = H * r.ran(.3, 1), h1 = H * r.ran(.3, 1); for (let k = 0; k <= n; k++) P.push([i * 4 + k * 4 / n, b + Math.min(H - .2, mez(h0, h1, k / n) * (k && k < n ? az.ran(.72, 1.1) : 1))]); F.perfil(P, b - .05, -.2, 0, S.muro, osc(S.tinte, .92)); F.ch(i * 4, i * 4 + 4, b, b + Math.min(h0, h1) * .8, -.2, 0, 'muro', S.muro); } }
}

// ───────── Techos inclinados ─────────
const TEC = {
  // Dos aguas: cumbrera en el sentido largo, aleros con tabla y canes
  dos(O, S) { const e = O.e, ax = e.w >= e.d, L = (ax ? e.w : e.d) * 4, B = (ax ? e.d : e.w) * 4, al = B * (S.al || .27); faldon(O, S, ax, L, B, [[0, 0], [B / 2, al], [B, 0]], 0); },
  granero(O, S) { const e = O.e, ax = e.w >= e.d, L = (ax ? e.w : e.d) * 4, B = (ax ? e.d : e.w) * 4; faldon(O, S, ax, L, B, [[0, 0], [B * .17, B * .27], [B / 2, B * .40], [B * .83, B * .27], [B, 0]], 0); },
  boveda(O, S) { const e = O.e, ax = e.w >= e.d, L = (ax ? e.w : e.d) * 4, B = (ax ? e.d : e.w) * 4, n = O.c ? 10 : 6, P = []; for (let i = 0; i <= n; i++) { const a = Math.PI * (1 - i / n); P.push([B / 2 + Math.cos(a) * B / 2, Math.sin(a) * B * (S.al || .30)]); } faldon(O, S, ax, L, B, P, 1); },
  cuatro(O, S) { const e = O.e, ax = e.w >= e.d, L = (ax ? e.w : e.d) * 4, B = (ax ? e.d : e.w) * 4, al = B * (S.al || .22), a = .65, y = O.yt, k = S.ktj || T.TEJA, c = S.ctj || [.95, .8, .7], P = (l, s, h) => ax ? [e.x + l, e.y + y + h, e.z + s] : [e.x + s, e.y + y + h, e.z + l], i = Math.min(B / 2, L / 2 - .01), lo = -al * a / (B / 2), R0 = P(i, B / 2, al), R1 = P(L - i, B / 2, al), A = P(-a, -a, lo), Bb = P(L + a, -a, lo), C = P(L + a, B + a, lo), D = P(-a, B + a, lo);
    techoQ(O, A, Bb, R1, R0, k, c); techoQ(O, C, D, R0, R1, k, c); techoQ(O, Bb, C, R1, R1, k, osc(c, .95)); techoQ(O, D, A, R0, R0, k, osc(c, .95)); O.anillo(y + lo - .1, y + lo + .02, a, T.TABLA, S.cal || [.44, .35, .26], 2, 16); O.M.tubo([R0[0], R0[1] + .02, R0[2]], [R1[0], R1[1] + .02, R1[2]], .09, .09, 6, k, osc(c, .8)); for (const [p, t] of [[A, R0], [D, R0], [Bb, R1], [C, R1]]) O.M.tubo(p, t, .08, .08, O.c ? 6 : 3, k, osc(c, .8), false);
    O.choca(0, y - .1, 0, e.w * 4, y + .3, e.d * 4, 'techo', k); for (let g = 1; g < 4; g++) { const s = g / 4 * B / 2; O.choca(s, y, s, e.w * 4 - s, y + al * g / 4, e.d * 4 - s, 'techo', k); } O.cumbre = al; }
};
const techoQ = (O, a, b, c, d, k, col) => { const nx = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), ny = (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]); if (ny >= 0) O.cuadro(a, b, c, d, k, col); else O.cuadro(b, a, d, c, k, col); };
function faldon(O, S, ax, L, B, pf, curvo) {
  const e = O.e, y = O.yt, k = S.ktj || T.TEJA, c = S.ctj || [.95, .8, .7], a = S.vu ?? .55, P = (l, s, h) => ax ? [e.x + l, e.y + y + h, e.z + s] : [e.x + s, e.y + y + h, e.z + l], n = pf.length, al = Math.max(...pf.map(p => p[1])), mad = S.cal || [.44, .35, .26], K = S.kh || S.muro, ct = S.ch || S.tinte;
  // El alero baja siguiendo la pendiente del primer faldón
  const pe = curvo ? 0 : pf[1][1] / pf[1][0], Q = pf.map((p, i) => curvo ? p : i === 0 ? [-a, -pe * a] : i === n - 1 ? [B + a, -pe * a] : p), g = .07;
  for (let i = 0; i + 1 < n; i++) { const [s0, h0] = Q[i], [s1, h1] = Q[i + 1], f = .86 + .14 * Math.abs(s1 - s0) / Math.hypot(s1 - s0, h1 - h0); techoQ(O, P(-a, s0, h0 + g), P(L + a, s0, h0 + g), P(L + a, s1, h1 + g), P(-a, s1, h1 + g), k, osc(c, f)); if (O.c) { const A = P(-a, s0, h0), D = P(L + a, s0, h0), E = P(L + a, s1, h1), F = P(-a, s1, h1), ny = (D[2] - A[2]) * (E[0] - A[0]) - (D[0] - A[0]) * (E[2] - A[2]); if (ny > 0) O.cuadro(D, A, F, E, T.TABLA, osc(mad, .6)); else O.cuadro(A, D, E, F, T.TABLA, osc(mad, .6)); } }
  // Hastiales, con tabla de orilla
  for (const l of [0, L]) { const fu = l ? 1 : -1; for (let i = 0; i + 1 < n; i++) { const [s0, h0] = pf[i], [s1, h1] = pf[i + 1], A = P(l, s0, 0), B_ = P(l, s1, 0), C = P(l, s1, h1), D = P(l, s0, h0), M = O.M, nn = ax ? [fu, 0, 0] : [0, 0, fu], E = mos(K), or = ax ? fu > 0 : fu < 0, W_ = [[B_, s1, 0], [A, s0, 0], [D, s0, h0], [C, s1, h1]], Z = or ? W_ : [W_[1], W_[0], W_[3], W_[2]], q = M.v; for (const [p, s, h] of Z) M.ver(p[0], p[1], p[2], nn[0], 0, nn[2], s / E, (y + h) / E, K, ct[0], ct[1], ct[2]); M.tri(q, q + 1, q + 2); M.tri(q, q + 2, q + 3);
      if (a > .1) { const [u0, v0] = Q[i], [u1, v1] = Q[i + 1], x = l + fu * a, A1 = P(x, u0, v0 - .12), B1 = P(x, u1, v1 - .12), C1 = P(x, u1, v1 + .10), D1 = P(x, u0, v0 + .10); if (or) O.cuadro(B1, A1, D1, C1, T.TABLA, mad); else O.cuadro(A1, B1, C1, D1, T.TABLA, mad); } } }
  if (a > .1 && O.c) for (const s of [0, 1]) { const q = Q[s ? n - 1 : 0], x0 = P(-a, q[0], q[1] - .08), x1 = P(L + a, q[0] + (s ? .05 : -.05), q[1] + .08); O.M.caja(Math.min(x0[0], x1[0]), Math.min(x0[1], x1[1]), Math.min(x0[2], x1[2]), Math.max(x0[0], x1[0]), Math.max(x0[1], x1[1]), Math.max(x0[2], x1[2]), T.TABLA, mad, 63, 1.5); }
  if (!curvo) { const m = pf[n >> 1]; O.M.tubo(P(-a, m[0], m[1] + .08), P(L + a, m[0], m[1] + .08), .1, .1, O.c ? 7 : 3, k, osc(c, .8), false); }
  O.choca(0, y - .1, 0, e.w * 4, y + .3, e.d * 4, 'techo', k); for (let q = 1; q < 4; q++) { const s = q / 4 * B / 2; let h = 0; for (let i = 0; i + 1 < n; i++) if (pf[i + 1][0] >= s) { h = mez(pf[i][1], pf[i + 1][1], (s - pf[i][0]) / (pf[i + 1][0] - pf[i][0])); break; } if (ax) O.choca(0, y, s, L, y + h, B - s, 'techo', k); else O.choca(s, y, 0, B - s, y + h, L, 'techo', k); }
  O.cumbre = al; O.ejeX = ax;
}
// Azotea plana: losa con el hueco y la caseta de la escalera
function azotea(O, S) {
  const e = O.e, E = O.D.esc, y = O.yt, W = e.w * 4, D = e.d * 4, pz = O.pozo, t = S.tinte;
  const losa = (x0, z0, x1, z1) => { if (x1 - x0 < .01 || z1 - z0 < .01) return; O.bx(x0, y - .2, z0, x1, y, z1, T.AZOTEA, [.82, .76, .68], 4, 4); O.choca(x0, y - .2, z0, x1, y, z1, 'losa', T.AZOTEA); };
  if (!pz) return losa(0, 0, W, D);
  losa(0, 0, W, pz[1]); losa(0, pz[3], W, D); losa(0, pz[1], pz[0], pz[3]); losa(pz[2], pz[1], W, pz[3]); if (e.pisos % 2) losa(pz[0], pz[3] - DES, pz[2], pz[3]); else losa(pz[0], pz[1], pz[2], pz[1] + DES);
  const hc = 2.5, jj = e.pisos % 2, p0 = jj ? 8 - .85 : .85, k = S.kz || (e.sem % 5 ? S.muro : T.LADRILLO), ca = S.cz || [t[0] * .9, t[1] * .88, t[2] * .84], [x0, z0, x1, z1] = pz;
  const pm = (a, b, c, d, s0 = 0, s1 = hc) => { O.bx(a, y + s0, b, c, y + s1, d, k, ca, mos(k), 63); O.choca(a, y + s0, b, c, y + s1, d, 'muro', k); };
  pm(x0, z0, x1, z0 + .16); pm(x0, z1 - .16, x1, z1); const la = E.lado > 0 ? [[x0, x0 + .16], [x1 - .16, x1]] : [[x1 - .16, x1], [x0, x0 + .16]];
  pm(la[0][0], z0 + .16, la[0][1], z1 - .16); pm(la[1][0], z0 + .16, la[1][1], z0 + p0 - .62); pm(la[1][0], z0 + p0 + .62, la[1][1], z1 - .16); pm(la[1][0], z0 + p0 - .62, la[1][1], z0 + p0 + .62, 2.1, hc);
  O.bx(x0 - .15, y + hc, z0 - .15, x1 + .15, y + hc + .14, z1 + .15, T.LAMINA, [.7, .62, .55], 2, 63); O.choca(x0 - .15, y + hc, z0 - .15, x1 + .15, y + hc + .14, z1 + .15, 'losa', T.LAMINA);
}

// ───────── Levantar los muros ─────────
// Mochetas: el grueso del muro visto en cada vano, por dentro y por fuera
function mocheta(F, b, w, s, h, c) { const z = -GV - .055, o = .012, g = .055; F.cj(b - w - .02, b - w + g, s, h, z, o, T.TABLA, c, 1.5, 37); F.cj(b + w - g, b + w + .02, s, h, z, o, T.TABLA, c, 1.5, 35); F.cj(b - w - .02, b + w + .02, h - g, h + .03, z, o, T.TABLA, c, 1.5, 49); if (s > .1) F.cj(b - w - .02, b + w + .02, s - .03, s + .025, z, o, T.TABLA, c, 1.5, 41); }
const estiloVen = (S, w, f) => { let t = f === 0 && S.venb || S.ven || 'madera'; if (w > .9 && (t === 'arco' || t === 'contra' || t === 'capelo')) t = S.vec || (t === 'capelo' ? 'piedra' : 'moldura'); return VEN[t] || VEN.madera; };
// Del tercer piso para arriba un marco de 5 cm solo enseña el frente y el canto de abajo
const alta = S => S.ven === 'cajon' ? 23 : 17;
function* muros(O, S, rell) {
  const e = O.e, D = O.D, H = e.H, c = O.c, rit = RIT[S.rit || 'vivienda'];
  for (const F of O.caras) for (let f = 0; f < e.pisos; f++) {
    if (c) yield; const yb = f * H, pb = f === 0 && S.pb, k = pb ? pb.k : S.muro, co = pb ? pb.c : f && S.ta ? S.ta : S.tinte; if (!c) pano(F, 0, F.W, yb, yb + H, k, co, S, f ? 1 : .62);
    for (let i = 0; i < F.n; i++) {
      const v = F.vano(f, i), A = i * 4, h0 = h01(e.sem, f * 31 + i, F.s * 7 + 1);
      if (c) for (const [a0, a1, s0, s1] of trozosB(F, v, H)) { if (a1 - a0 < .01 || s1 - s0 < .01) continue; pano(F, A + a0, A + a1, yb + s0, yb + s1, k, co, S, f === 0 && s0 === 0 ? .62 : 1); F.ch(A + a0, A + a1, yb + s0, yb + s1, -GV, 0, 'muro', k); }
      if (v.t === 'muro') {
        // Vano cegado
        if (S.ciego === 0) continue; const [an, s, al] = f ? S.va || [1.5, 1, 2.25] : S.vb || [1.5, 1, 2.25], p = f ? rit[2] : rit[0], L = f ? rit[3] : rit[1]; if (!L.length || h0 > p || S.evita && S.evita(F, f, i)) continue;
        const r = Azar(e.sem ^ f * 977 + i * 131 + F.s * 7 + 5), t = S.ciego || r.de(L), w = (t === 'cortina' && f === 0 ? 2.5 : an) / 2, s1 = t === 'cortina' && f === 0 ? .04 : s, h1 = t === 'cortina' && f === 0 ? 2.35 : al; CIE[t](F, A + 2, w, yb + s1, yb + h1, S, r);
        if ((c || S.lejV) && t !== 'cortina' && !S.sinM) { if (f > 1 || !c) F.rec = alta(S); if (f < 4 || S.lejV) estiloVen(S, w, f)(F, A + 2, w, yb + s1, yb + h1, S); else VEN.lisa(F, A + 2, w, yb + s1, yb + h1, S); F.rec = 63; }
        continue;
      }
      const b = A + (F.s < 2 ? 4 - v.c : v.c), w = v.an / 2, s = yb + (v.s || 0), h = yb + v.al, pu = v.t === 'puerta';
      if (!c) { if (pu) F.pl(b - w, b + w, s, h, .02, T.PUERTA, [.5, .42, .34], 0); else { const q = [0, 4, 10, 15, 4, 15, 0, 13][h0 * 8 | 0], x = q % 4 / 4, y = 1 - ((q >> 2) + 1) / 4; F.uv(b - w, b + w, s, h, .02, T.VENTANAS, [.8, .8, .82], x + .004, y + .004, x + .246, y + .246); if (S.lejV) { F.rec = alta(S); estiloVen(S, w, f)(F, b, w, s, h, S); F.rec = 63; } } continue; }
      mocheta(F, b, w, s, h, pu ? S.cu || [.40, .29, .20] : S.cm || [.62, .56, .44]);
      if (pu) (v === D.pPrin && !S.sinP ? PUE[S.pue] || PUE.madera : e.uso === 'bodega' || e.uso === 'taller' ? PUE.nave : PUE.madera)(F, b, w, h - yb, S);
      else { if (f > 1) F.rec = alta(S); estiloVen(S, w, f)(F, b, w, s, h, S); F.rec = f > 1 ? 33 : 63; if (f > 0) { const cm = S.cm || [.62, .56, .44]; F.cj(b - .025, b + .025, s, h, -.13, -.08, T.TABLA, cm, 1, 39); if (S.cruz !== 0) F.cj(b - w, b + w, mez(s, h, .62) - .025, mez(s, h, .62) + .025, -.13, -.08, T.TABLA, cm, 1, 57); } F.rec = 63; }
      if (rell) { // relleno oscuro mientras el interior no está cargado
        const luz = !pu && h01(e.sem, f * 31 + (F.s < 2 ? F.n - 1 - i : i), F.nor[0] * 3 + F.nor[2]) < .07, i0 = rell.M.i, cl = luz ? [1, .62, .25] : [.07, .065, .06], g = -GV * .6;
        rell.M.cua(F.p(b - w, s, g), F.p(b + w, s, g), F.p(b + w, h, g), F.p(b - w, h, g), F.nor, 0, 0, 1, 1, T.BLANCO, cl, 1, luz ? 50 : 0); rell.r.push([e.id + ':' + f, i0, 6]);
      }
    }
  }
}

// ───────── Piezas compuestas ─────────
const PZ = {
  // Pilastras en cada eje de columnas
  pilas(O, F, k, c, w, o, y0 = 0, y1 = O.yt, cada = 1, cap = 0) { for (let i = 0; i <= F.n; i += cada) { if (O.lz && O.lz.C === F && i * 4 > O.lz.a && i * 4 < O.lz.b) continue; const b = lim(i * 4, w / 2, F.W - w / 2), a = i ? b - w / 2 : -o, z = i < F.n ? b + w / 2 : F.W + o; F.cj(a, z, y0, y1, 0, o, k, c, undefined, 15); if (o > .11 && y0 < 1.4) F.ch(a, z, y0, Math.min(y1, 3), -.02, o, 'cosa', k, 1); if (cap && O.c) { F.cj(a - .06, z + .06, y1 - .24, y1, 0, o + .07, k, osc(c, 1.05)); F.cj(a - .05, z + .05, y0, y0 + .42, 0, o + .06, k, osc(c, .9), undefined, 15); } } },
  fajas(O, k, c, y, g, o) { for (const F of O.caras) F.cj(-o, F.W + o, y, y + g, 0, o, k, c, undefined, 25); },
  // Losa volada con choque por arriba
  marq(F, b0, b1, y, pr, g, k, c, em = 0, kc = k, cc = c) { F.cj(b0, b1, y, y + g, 0, pr, k, c, undefined, 30, em); F.cj(b0, b1, y, y + g, pr - .01, pr, kc, cc, undefined, 1, em); F.ch(b0, b1, y, y + g, 0, pr, 'losa', T.LAMINA); },
  toldo(F, b0, b1, y, pr, caida, c1, c2 = [.86, .80, .68], n = Math.max(3, Math.round((b1 - b0) / .5))) { const d = (b1 - b0) / n; for (let j = 0; j < n; j++) { const a = b0 + j * d, z = a + d, c = j % 2 ? c2 : c1; F.q([a, y - caida, pr], [z, y - caida, pr], [z, y, .02], [a, y, .02], T.LONA, c, 0); if (F.O.c) F.q([z, y - caida - .01, pr], [a, y - caida - .01, pr], [a, y - .01, .02], [z, y - .01, .02], T.LONA, osc(c, 1.25), 0); F.cj(a, z, y - caida - (j % 2 ? .17 : .20), y - caida + .01, pr - .01, pr, T.LONA, c, .8, 33); } for (const b of [b0, b1]) F.q([b, y - caida, pr], [b, y, .02], [b, y - caida, .02], [b, y - caida, .02], T.LONA, osc(c1, .8), .8, 0, 1); },
  // Apoyos: cuad, red, mad, tub, pie (columna con basa y capitel)
  poste(F, b, o, y0, y1, t, k, c, g = .13) { const O = F.O;
    if (t === 'cuad') F.cj(b - g, b + g, y0, y1, o - g, o + g, k, c, undefined, 39); else if (t === 'mad') { F.cj(b - g * .7, b + g * .7, y0, y1, o - g * .7, o + g * .7, T.TABLA, c, 1.2, 39); if (O.c) for (const q of [-1, 1]) F.q([b + q * .05, y1 - .62, o + .03], [b + q * .13, y1 - .62, o + .03], [b + q * .56, y1, o + .03], [b + q * .46, y1, o + .03], T.TABLA, osc(c, .9), 1, 0, 1); }
    else if (t === 'tub') F.t([b, y0, o], [b, y1, o], g * .5, g * .5, 7, T.METAL, c); else if (t === 'v') { F.t([b, y0, o], [b - .5, y1, o], .05, .05, 6, T.METAL, c); F.t([b, y0, o], [b + .5, y1, o], .05, .05, 6, T.METAL, c); }
    else { F.t([b, y0 + .22, o], [b, y1 - .2, o], g, g * .86, 11, k, c); F.cj(b - g * 1.35, b + g * 1.35, y0, y0 + .22, o - g * 1.35, o + g * 1.35, k, osc(c, .9), undefined, 47); F.cj(b - g * 1.3, b + g * 1.3, y1 - .2, y1, o - g * 1.3, o + g * 1.3, k, osc(c, 1.04), undefined, 63); }
    F.ch(b - g, b + g, y0, y1, o - g, o + g); },
  baran(F, b0, b1, y, o, t = 'hierro', c = FIERRO, h = .95) { const O = F.O; if (t === 'lleno') { F.cj(b0, b1, y, y + h, o - .09, o, O.st.kb || O.st.muro, c, undefined, 47); return; } if (t === 'celosia') { F.cj(b0, b1, y, y + h, o - .07, o, T.CELOSIA, c, undefined, 47); return; } if (!O.c) F.pl(b0, b1, y + h - .07, y + h, o, T.METAL, c, 2); else F.cj(b0, b1, y + h - .05, y + h, o - .05, o, T.METAL, c, 2, 63); if (O.c) { F.cj(b0, b1, y + .08, y + .11, o - .04, o - .01, T.METAL, c, 2, 41); const al = y > 7, n = Math.max(2, Math.round((b1 - b0) / (t === 'malla' ? .5 : al ? .32 : .24))); for (let i = 0; i <= n; i++) { const b = mez(b0 + .02, b1 - .02, i / n); if (al) F.cj(b - .015, b + .015, y + .08, y + h, o - .035, o - .012, T.METAL, c, 2, 33); else F.cj(b - .012, b + .012, y + .08, y + h, o - .035, o - .012, T.METAL, c, 2, 39); } } else F.pl(b0, b1, y + h * .45, y + h * .5, o, T.METAL, c, 2); },
  baranL(F, b, y, o0, o1, t, c = FIERRO, h = .95) { if (t === 'lleno' || t === 'celosia') { F.cj(b - .045, b + .045, y, y + h, o0, o1, t === 'celosia' ? T.CELOSIA : F.O.st.kb || F.O.st.muro, c, undefined, 15); return; } if (!F.O.c) return; F.cj(b - .025, b + .025, y + h - .05, y + h, o0, o1, T.METAL, c, 2, 31); { const n = Math.max(1, Math.round((o1 - o0) / .3)); for (let i = 1; i < n; i++) { const o = mez(o0, o1, i / n); F.cj(b - .012, b + .012, y, y + h, o - .012, o + .012, T.METAL, c, 2, 7); } } },
  balcon(F, b, w, y, pr, t, cl, ch) { F.cj(b - w, b + w, y - .14, y, 0, pr, T.HORMIGON, cl, undefined, F.O.c ? 31 : 25); if (F.O.c) for (const q of [-.7, .7]) F.q([b + q * w, y - .14, pr * .7], [b + q * w, y - .14, 0], [b + q * w, y - .5, 0], [b + q * w, y - .5, 0], T.HORMIGON, osc(cl, .8), 1, 0, 1); PZ.baran(F, b - w, b + w, y, pr, t, ch); for (const q of [-1, 1]) PZ.baranL(F, b + q * (w - .03), y, 0, pr, t, ch); },
  // Corredor corrido al frente de un piso
  corredor(F, y, pr, t, cl, ch) { F.cj(-.02, F.W + .02, y - .18, y, 0, pr, T.HORMIGON, cl, undefined, 31); F.ch(0, F.W, y - .18, y, 0, pr, 'losa', T.HORMIGON); PZ.baran(F, 0, F.W, y, pr, t, ch); for (const b of [.02, F.W - .02]) PZ.baranL(F, b, y, 0, pr, t, ch); },
  // Tejabán de una sola agua sobre vigas
  tejaban(F, b0, b1, y, pr, caida, k, c, vig = 1) { F.q([b0, y - caida, pr], [b1, y - caida, pr], [b1, y, 0], [b0, y, 0], k, c); F.q([b1, y - caida - .07, pr], [b0, y - caida - .07, pr], [b0, y - .07, 0], [b1, y - .07, 0], T.TABLA, [.32, .24, .17]); F.cj(b0, b1, y - caida - .12, y - caida + .03, pr - .04, pr + .02, T.TABLA, [.44, .33, .23], 1.5, 63); for (const b of [b0, b1]) F.q([b, y - caida - .07, pr], [b, y - caida, pr], [b, y, 0], [b, y - .07, 0], T.TABLA, [.44, .33, .23], 1.5, 0, 1); if (vig && F.O.c) for (let b = b0 + .3; b < b1; b += .9) F.q([b, y - caida - .22, pr + .08], [b, y - caida - .08, pr + .08], [b, y - .08, 0], [b, y - .22, 0], T.TABLA, [.36, .26, .18], 1.2, 0, 1); F.ch(b0, b1, y - caida - .05, y - caida * .4, 0, pr, 'techo', k); },
  piso(F, b0, b1, pr, k, c) { F.cj(b0, b1, -.15, 0, 0, pr, k, c, undefined, 15); F.ch(b0, b1, -.15, 0, 0, pr, 'losa', k); },
  // Escalera de incendios en zigzag
  incendios(O, F, i, c = [.22, .17, .14]) { const e = O.e, pr = Math.min(1.15, O.sal[F.s] + .1); if (pr < .8 || e.pisos < 2) return; const b0 = i * 4 + .25, b1 = i * 4 + 3.75; for (let f = 1; f < e.pisos; f++) { const y = f * e.H + .02; F.cj(b0, b1, y - .06, y, 0, pr, T.METAL, c, 1, 63); PZ.baran(F, b0, b1, y, pr, 'malla', c, .9); for (const b of [b0, b1]) PZ.baranL(F, b, y, 0, pr, 'hierro', c, .9); if (f > 1) { const s = f % 2, a = s ? b0 + .5 : b1 - .5, z = s ? b1 - .6 : b0 + .6, yy = y - e.H; for (const o of [pr * .42, pr * .9]) F.q([a, yy, o], [a + (s ? .12 : -.12), yy, o], [z + (s ? .12 : -.12), y, o], [z, y, o], T.METAL, c, 1, 0, 1); if (O.c) for (let k = 1; k < 10; k++) { const b = mez(a, z, k / 10), q = mez(yy, y, k / 10); F.cj(b - .1, b + .1, q - .015, q + .015, pr * .42, pr * .9, T.METAL, c, 1, 25); } } } const y = e.H; F.cj(b1 - .62, b1 - .58, y - 1.3, y + .9, pr * .5, pr * .55, T.METAL, c, 1, 63); F.cj(b1 - .22, b1 - .18, y - 1.3, y + .9, pr * .5, pr * .55, T.METAL, c, 1, 63); if (O.c) for (let q = 0; q < 6; q++) F.cj(b1 - .6, b1 - .2, y - 1.25 + q * .3, y - 1.22 + q * .3, pr * .5, pr * .55, T.METAL, c, 1, 25); },
  chim(O, x, z, h, k = T.LADRILLO, c = [1, .92, .86], g = .38) { const y = O.yt; O.bx(x - g, y - .2, z - g, x + g, y + h, z + g, k, c); O.bx(x - g - .08, y + h, z - g - .08, x + g + .08, y + h + .14, z + g + .08, T.HORMIGON, [.62, .58, .52], 2, 63); if (O.c) O.tu([x, y + h + .1, z], [x, y + h + .45, z], .13, .11, 7, T.TEJA, [.7, .42, .3]); },
  tinaco(O, x, z, t = 0) { const y = O.yt, c = t ? [.78, .76, .70] : [.10, .095, .09]; O.bx(x - .62, y, z - .62, x + .62, y + .42, z + .62, T.BLOCK, [.9, .88, .84]); O.tu([x, y + .42, z], [x, y + 1.55, z], .6, .6, 12, T.BLANCO, c); O.tu([x, y + 1.55, z], [x, y + 1.85, z], .6, .24, 12, T.BLANCO, osc(c, .9), true); O.tu([x, y + 1.85, z], [x, y + 1.95, z], .2, .2, 8, T.BLANCO, c, true); if (O.c) for (const q of [.85, 1.3]) O.tu([x, y + q - .03, z], [x, y + q + .03, z], .625, .625, 12, T.BLANCO, osc(c, 1.5)); O.choca(x - .62, y, z - .62, x + .62, y + 1.8, z + .62, 'cosa', T.METAL); },
  // Tanque elevado de madera con techo cónico, como en la portada
  tanque(O, x, z, h = 2.6, R = 1.35) { const y = O.yt, c = [.46, .36, .27]; for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { O.tu([x + a * R * .8, y, z + b * R * .8], [x + a * R * .62, y + h, z + b * R * .62], .07, .07, 5, T.METAL, FIERRO); O.choca(x + a * R * .75 - .1, y, z + b * R * .75 - .1, x + a * R * .75 + .1, y + h, z + b * R * .75 + .1); } if (O.c) for (const [a, b, p, q] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) { O.tu([x + a * R * .8, y + .1, z + b * R * .8], [x + p * R * .62, y + h, z + q * R * .62], .025, .025, 3, T.METAL, FIERRO); O.tu([x + p * R * .8, y + .1, z + q * R * .8], [x + a * R * .62, y + h, z + b * R * .62], .025, .025, 3, T.METAL, FIERRO); } O.bx(x - R * .85, y + h, z - R * .85, x + R * .85, y + h + .12, z + R * .85, T.TABLA, c, 1.5, 63); O.tu([x, y + h + .12, z], [x, y + h + 2.3, z], R, R * .96, 14, T.TABLA, c); O.tu([x, y + h + 2.3, z], [x, y + h + 3.2, z], R * 1.1, .05, 14, T.LAMINA, [.62, .5, .42]); O.tu([x, y + h + 2.31, z], [x, y + h + 2.3, z], R * 1.1, R * 1.1, 14, T.METAL, [.2, .17, .15], .001); if (O.c) for (const q of [.3, .9, 1.5, 2.1]) O.tu([x, y + h + q, z], [x, y + h + q + .05, z], R * 1.012, R * 1.012, 14, T.METAL, OXIDO); O.choca(x - R * .8, y + h, z - R * .8, x + R * .8, y + h + 2.4, z + R * .8, 'cosa', T.TABLA); },
  aire(O, x, z, w = 1.5, d = 1.1, h = 1) { const y = O.yt, c = [.70, .69, .64]; O.bx(x, y + .12, z, x + w, y + .12 + h, z + d, T.LAMINA, c, 1.2); O.choca(x, y, z, x + w, y + .12 + h, z + d, 'cosa', T.METAL); if (O.c) { O.bx(x + .1, y, z + .1, x + w - .1, y + .12, z + d - .1, T.METAL, FIERRO); O.tu([x + w * .5, y + .12 + h, z + d * .5], [x + w * .5, y + .2 + h, z + d * .5], Math.min(w, d) * .38, Math.min(w, d) * .38, 10, T.METAL, [.2, .19, .18], true); O.bx(x - .01, y + .3, z + .1, x + w + .01, y + h * .8, z + d - .1, T.METAL, [.3, .29, .27], .3, 3); } },
  parab(O, x, z, a, R = .55) { const y = O.yt, c = [.74, .72, .66]; O.tu([x, y, z], [x, y + 1, z], .04, .04, 5, T.METAL, FIERRO); const ca = Math.cos(a), sa = Math.sin(a), n = O.c ? 10 : 6, P = (r, t, g) => { const u = Math.cos(t) * r, v = Math.sin(t) * r; return [O.e.x + x - sa * u + ca * (g - v * .4), O.e.y + y + 1.1 + v * .92, O.e.z + z + ca * u + sa * (g - v * .4)]; }; for (let i = 0; i < n; i++) { const t = TAU * i / n, s = TAU * (i + 1) / n; O.cuadro(P(0, 0, 0), P(R, t, .18), P(R, s, .18), P(R, s, .18), T.BLANCO, c, 1, 0, 1); } },
  // Anuncio sobre estructura en la azotea
  azot(O, S, r, w, h, alto = 1.1, F = O.F, em = 14) { const ph = O.yt, m = F.W / 2, o = -.9; if (O.st.rem === 'voladizo' && !O.e.teja) alto = Math.max(alto, 1.1 + .18 * ph); for (let b = -w / 2; b <= w / 2 + .01; b += w / 8) if (O.enCaseta(F, m + b, o)) { alto = Math.max(alto, 2.85); break; } // el anuncio pasa por encima de la caseta, no por dentro
    for (let b = -w / 2 + .4; b <= w / 2 - .39; b += (w - .8) / Math.max(1, Math.round(w / 2.6))) { const p0 = O.enCaseta(F, m + b, o) ? ph + 2.64 : ph, p1 = O.enCaseta(F, m + b, o - 1.1) ? ph + 2.64 : ph; F.t([m + b, p0, o], [m + b, ph + alto + h, o], .05, .05, 5, T.METAL, FIERRO); F.t([m + b, p1, o - 1.1], [m + b, ph + alto + h * .8, o], .04, .04, 4, T.METAL, FIERRO); F.ch(m + b - .08, m + b + .08, p0, ph + alto + h, o - .1, o + .1); } F.cj(m - w / 2, m + w / 2, ph + alto - .1, ph + alto - .04, o - .05, o + .05, T.METAL, FIERRO, 2, 63); F.rot(m - w / 2, m + w / 2, ph + alto, ph + alto + h, o, r, em); F.cj(m - w / 2, m + w / 2, ph + alto, ph + alto + h, o - .02, o, T.LAMINA, [.6, .5, .42], 2, 32); },
  // Antena de celosía de tres o cuatro patas sobre la azotea
  celos(O, x, z, H, g = .7, c = [.62, .28, .20], y = O.yt) { const P = (i, h) => { const t = g * (1 - .86 * h / H), a = [[-1, -1], [1, -1], [1, 1], [-1, 1]][i % 4]; return [x + a[0] * t, y + h, z + a[1] * t]; }, n = Math.round(H / (O.c ? 1.5 : 3)); for (let i = 0; i < 4; i++) O.tu(P(i, 0), P(i, H), .05, .03, 4, T.METAL, c); for (let j = 0; j < n; j++) for (let i = 0; i < 4; i++) { const h0 = H * j / n, h1 = H * (j + 1) / n; O.tu(j % 2 ? P(i, h0) : P(i + 1, h0), j % 2 ? P(i + 1, h1) : P(i, h1), .022, .022, 3, T.METAL, j % 4 < 2 ? c : [.78, .74, .68]); } O.bx(x - .1, y + H, z - .1, x + .1, y + H + .2, z + .1, T.BLANCO, [1, .15, .08], 0, 63, 0, 180); O.choca(x - g, y, z - g, x + g, y + Math.min(H, 4), z + g, 'cosa', T.METAL); },
  // Rótulo mural al centro (o sobre la puerta) que respeta el ancho del muro
  letrero(O, F, r, w, y, o, b = F.W / 2, em = 7) { const h = w / 4, rm = !O.e.teja && O.st.rem; if ((rm === 'voladizo' || rm === 'alero') && y + h > O.yt - .1) return PZ.azot(O, O.st, r, w, h, rm === 'alero' ? 1.9 : .35, F, em); const m = lim(b, w / 2 + .15, F.W - w / 2 - .15); F.rot(m - w / 2, m + w / 2, y, y + h, o, r, NEON.has(r[1]) && r[0] === 'A' ? 24 : em); O.toma(F, m - w / 2, m + w / 2, y, y + h); if (r[0] === 'A' && NEON.has(r[1])) O.neon(F, m, y + h / 2, o + .1, NEONC[r[1]]); return h; },
  // Escalinata corta
  grada(F, b, w, n, c, k = T.HORMIGON) { for (let i = 0; i < n; i++) F.cj(b - w - i * .1, b + w + i * .1, -.15, -.15 * i / n, 0, .32 * (i + 1), k, c, undefined, 15); }
};
Object.assign(Obra.prototype, {
  toma(F, b0, b1, y0, y1) { (this.ocu || (this.ocu = [])).push([F.s, b0, b1, y0, y1]); },
  libre(F, b0, b1, y0, y1) { return !(this.ocu || []).some(q => q[0] === F.s && b0 < q[2] && b1 > q[1] && y0 < q[4] && y1 > q[3]); },
  neon(F, b, y, o, c) { if (!this.c) return; const p = F.p(b, y, o); this.e.anu = { x: p[0], y: p[1], z: p[2], nx: F.nor[0], nz: F.nor[2], f: h01(this.e.x | 0, this.e.z | 0, 77), c }; }
});

// ───────── Lo vivido: aires, bajadas de agua, carteles, medidores, ropa, basura, antenas ─────────
function* vivir(O, S) {
  const e = O.e, D = O.D, q = Azar(e.sem ^ 0x7A31), H = e.H, viv = S.rit === 'vivienda' || !S.rit, no = S.no || '', lo = q.de(LONAS), bd = S.banda;
  for (const F of O.caras) {
    const fr = F === O.F, N = F.nor; yield;
    if (!no.includes('bajada') && q.si(.6)) { const b = q.si(.5) ? .36 : F.W - .36, cb = [.36, .25, .18]; if (O.libre(F, b - .1, b + .1, 0, O.yt)) { F.t([b, .12, .1], [b, O.yt + .05, .1], .05, .05, 6, T.METAL, cb); for (let y = 1; y < O.yt; y += 2.4) F.cj(b - .09, b + .09, y, y + .05, 0, .16, T.METAL, cb, 2, 31); F.cj(b - .14, b + .14, O.yt - .22, O.yt + .05, 0, .24, T.METAL, cb, 2, 31); } }
    for (let f = 0; f < e.pisos; f++) for (let i = 0; i < F.n; i++) { const v = F.vano(f, i), A = i * 4, y = f * H, an = v.an || 0, c = F.cen(v, i);
      if (f === 0 && bd) for (const [a0, a1, s0, s1] of trozosB(F, v, H)) if (s0 === 0 && a1 - a0 > .05) { const h = Math.min(S.bh || 1.12, s1); F.pl(A + a0, A + a1, .1, h, .006, S.kg || S.pb && S.pb.k || S.muro, bd, undefined, 0, .7); if (S.bl !== 0 && h > 1) F.pl(A + a0, A + a1, h, h + .05, .007, T.BLANCO, [.12, .10, .09]); }
      if (v.t === 'vent' && f > 0 && v.s > .55) { const u = q(), s = y + v.s;
        if (!O.libre(F, c - an / 2 - .5, c + an / 2 + .5, y, y + v.al + .2)) continue;
        if (u < .15 && !no.includes('aire')) { F.cj(c - .36, c + .36, s - .46, s - .03, 0, .42, T.LAMINA, [.72, .69, .62], 1, 31); F.cj(c - .31, c + .31, s - .41, s - .08, .42, .43, T.METAL, [.16, .15, .14], .3, 1); }
        else if (u < .27 && viv && an < 2 && !no.includes('balcon')) { PZ.balcon(F, c, an / 2 + .42, y + .02, Math.min(.85, O.sal[F.s] + .3), 'hierro', osc(S.tinte, .8), FIERRO); if (q.si(.5)) { const a = c + q.ran(-.7, .1); F.cj(a, a + .6, y + .32, y + 1.0, .86, .88, T.LONA, q.de(LONAS), .8, 33); } }
        else if (u < .34) { const B = S.cm || MADERA; for (const [g, d] of [[.25, .05], [.62, -.07]]) { const Y = mez(s, y + v.al, g); F.q([c - an / 2 - .12, Y - .09 - d, .06], [c + an / 2 + .12, Y - .09 + d, .06], [c + an / 2 + .12, Y + .09 + d, .06], [c - an / 2 - .12, Y + .09 - d, .06], T.TABLA, MADERA, 1.2); } }
        else if (u < .42 && viv) { F.t([c - an / 2 - .2, s + .25, .45], [c + an / 2 + .2, s + .2, .45], .012, .012, 3, T.METAL, [.6, .58, .5]); for (let b = c - an / 2; b < c + an / 2 - .3; b += q.ran(.35, .6)) { const w = q.ran(.24, .42), h = q.ran(.35, .7), cc = q.de([[.72, .68, .60], [.50, .24, .20], [.26, .34, .42], [.66, .52, .30], [.36, .40, .32]]); F.q([b, s + .22 - h, .46], [b + w, s + .22 - h, .46], [b + w, s + .22, .45], [b, s + .22, .45], T.LONA, cc, .8, 0, 1); } }
      }
      if (v.t === 'vent' && f === 0 && an > 2 && !no.includes('toldo') && q.si(.6) && O.sal[F.s] > .7) PZ.toldo(F, c - an / 2 - .25, c + an / 2 + .25, y + v.al + .38, Math.min(1.1, O.sal[F.s]), .42, S.lona || lo);
      if (v.t === 'muro' && f === 0 && !no.includes('papel') && (S.ciego === 0 || h01(e.sem, i, F.s * 7 + 1) > RIT[S.rit || 'vivienda'][0])) { const u = q();
        if (u < .36 && O.libre(F, A, A + 4, .8, 2.4)) for (let k = 0, m = q.ent(2, 5), a = A + q.ran(.4, 1.1); k < m && a < A + 3.2; k++) { const w = q.ran(.44, .62), h = w * q.ran(1.05, 1.4), Y = q.ran(.95, 1.5), cu = q.ent(0, 3), U = cu % 2 * .5 + .035, V = (cu >> 1) * .5 + .03, d = q.ran(.62, 1); F.uv(a, a + w, Y, Y + h, .016 + k * .002, T.PAPEL, [d, d * .95, d * .85], U, V, U + .43, V + .44); a += w + q.ran(-.06, .18); }
        else if (u < .55) { F.cj(A + 1.6, A + 1.98, 1.15, 1.72, 0, .17, T.METAL, [.42, .44, .40], 1, 31); F.t([A + 1.79, 1.72, .06], [A + 1.79, H - .2, .06], .022, .022, 5, T.METAL, [.24, .22, .20]); F.t([A + 1.79, 1.5, .17], [A + 1.79, 1.5, .2], .09, .09, 8, T.BLANCO, [.16, .18, .18], .001); } }
      if (f === 0 && v.t !== 'puerta' && e.enCiudad && q.si(.42) && !no.includes('basura')) for (let k = 0, m = q.ent(2, 5); k < m; k++) { const p = F.p(A + q.ran(.5, 3.5), 0, q.ran(.28, .95)), Y = e.enCiudad + .15, t = q(), M = O.M; if (t < .45) { const g = q.ran(.14, .34); M.cajaG(p[0], Y, p[2], g * 1.5, g * .8, g, q() * TAU, q.de([T.LADRILLO, T.HORMIGON]), [.70, .62, .54], 1); } else if (t < .72) { const g = q.ran(.28, .5); M.cajaG(p[0], Y, p[2], g, g * .8, g * .85, q() * TAU, T.PAPEL, [.62, .48, .32], 6); } else if (t < .88) for (let j = 0, g = q.ent(1, 3); j < g; j++) M.tubo([p[0], Y + j * .2, p[2]], [p[0], Y + j * .2 + .19, p[2]], .33, .33, 10, T.CUERO, [.13, .12, .12]); else M.cajaG(p[0], Y, p[2], .9, .07, .14, q() * TAU, T.TABLA, [.55, .43, .30], 1); }
    }
  }
  if (e.teja || S.tec) return; yield;
  // Azotea
  const n = Math.min(6, 1 + (e.w * e.d / 14 | 0));
  for (let k = 0; k < n; k++) { const u = q(); let p; if (u < .34 && (p = O.lugarAz(1.3, 1.3, q))) PZ.tinaco(O, p[0] + .65, p[1] + .65, q.si(.25)); else if (u < .7 && !no.includes('clima') && (p = O.lugarAz(1.7, 1.2, q))) PZ.aire(O, p[0], p[1], q.ran(1.2, 1.7), 1.1, q.ran(.7, 1.1)); else if (u < .82 && (p = O.lugarAz(1.2, 1.2, q))) PZ.parab(O, p[0] + .6, p[1] + .6, q() * TAU); else if (viv && (p = O.lugarAz(3.4, .5, q))) { const y = O.yt, a = p[0], z = p[1] + .25; for (const x of [a, a + 3.4]) O.tu([x, y, z], [x, y + 1.9, z], .03, .03, 4, T.METAL, FIERRO); O.tu([a, y + 1.85, z], [a + 3.4, y + 1.85, z], .01, .01, 3, T.METAL, [.6, .58, .5]); for (let x = a + .2; x < a + 2.9; x += q.ran(.45, .8)) { const w = q.ran(.3, .5), h = q.ran(.5, 1); O.bx(x, y + 1.85 - h, z - .01, x + w, y + 1.85, z + .01, T.LONA, q.de([[.74, .70, .62], [.50, .24, .20], [.26, .34, .42], [.66, .52, .30]]), .8, 48); } } }
  for (let k = 0, m = q.ent(0, e.pisos > 1 ? 3 : 1); k < m; k++) { const M = O.M, x = q.ran(e.x + .8, e.X1 - .8), z = q.si(.5) ? e.z + .5 : e.Z1 - .5, h = q.ran(1.8, 3.4), g = q() * Math.PI, c = [.30, .28, .26], yt = e.y + O.yt, y = yt + h, dx = Math.cos(g), dz = Math.sin(g); M.tubo([x, yt, z], [x + q.ran(-.15, .15), y, z], .022, .018, 5, T.METAL, c, false); for (let j = 0; j < 4; j++) { const w = .62 - j * .11, Y = y - .08 - j * .02, o = (j - 1.5) * .20; M.tubo([x + dz * o - dx * w, Y, z - dx * o - dz * w], [x + dz * o + dx * w, Y, z - dx * o + dz * w], .010, .010, 4, T.METAL, c, false); } M.tubo([x - dz * .4, y - .1, z + dx * .4], [x + dz * .4, y - .1, z - dx * .4], .013, .013, 4, T.METAL, c, false); }
}
const PINTAS = [[.44, .19, .13], [.16, .33, .35], [.55, .38, .14], [.27, .27, .25], [.36, .14, .19], [.20, .28, .19]], LONAS = [[.62, .20, .14], [.20, .40, .40], [.72, .52, .20], [.30, .34, .22], [.80, .72, .56], [.24, .26, .42]];

// Lienzo para un mural: tramo lateral de muro ciego en todos los pisos que tapa; ahí no se pintan ventanas
function lienzo(O, S, ms, f0, f1) {
  const L = [O.L, O.R].sort((a, b) => O.sal[b.s] - O.sal[a.s]); for (const m of ms) for (const C of L) { if (O.sal[C.s] < 2) continue; const c0 = C.n - m >> 1; for (let j = 0; j <= C.n - m; j++) { const i = (c0 + (j % 2 ? j + 1 >> 1 : -(j >> 1)) + C.n * 2) % (C.n - m + 1); let ok = true; for (let f = f0; ok && f <= f1; f++) for (let a = i; a < i + m; a++) if (C.vano(f, a)?.t !== 'muro') { ok = false; break; } if (!ok) continue; const v = S.evita; S.evita = (F, f, a) => F === C && f >= f0 && f <= f1 && a >= i && a < i + m || v && v(F, f, a); return O.lz = { C, a: i * 4, b: (i + m) * 4, f0, f1 }; } }
}

// ── Obra completa. cerca = con choques, mochetas y adornos; lejos = los mismos volúmenes, ventanas pintadas ──
function* levanta(M, e, col, rell, cerca) {
  const O = new Obra(M, e, col, cerca), S = O.st = Arq.estilo(e), t = S.tinte; O.sal = [0, 1, 2, 3].map(s => Hueco.de(e, s)); S.fu = e.sem % 97 * .37; e.anu = null; if (S.antes) S.antes(O, S); yield;
  yield* muros(O, S, rell);
  const W = e.w * 4, Z = e.d * 4, cz = S.cb || [.60, .56, .50];
  // Zócalo y franjas son un anillo por fuera del muro: una caja entera taparía los pisos y el hueco de la escalera
  O.anillo(-.15, S.hb || .1, .12, S.kz0 || T.HORMIGON, cz, undefined, 8);
  if (e.pisos > 1 && S.faja !== 0) for (let f = 1; f < e.pisos; f += e.pisos > 4 && !S.faja ? 2 : 1) O.anillo(f * e.H - .1, f * e.H + .06, .07, S.kf0 || T.HORMIGON, S.cf || [t[0] * .72, t[1] * .7, t[2] * .66], 3, 24);
  if (e.teja) { O.bx(0, O.yt - .02, 0, W, O.yt, Z, T.TABLA, [.4, .34, .28], 3, 8); (TEC[S.tec] || TEC.dos)(O, S); } else { azotea(O, S); if (S.tec) TEC[S.tec](O, S); else (REM[S.rem] || REM.recto)(O, S); }
  yield; if (S.obra) S.obra(O, S); if (e.w * e.d > 90 && e.pisos > 3 && !/ruina|voladizo|alero|mision|falso/.test(S.rem)) cuerpos(O, S); if (cerca) { yield; yield* vivir(O, S); }
}
const cascaron = (M, e, col, rell) => levanta(M, e, col, rell, true);
const cascaronLejos = (M, e) => { const g = levanta(M, e, null, null, false); while (!g.next().done); };
