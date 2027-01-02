'use strict';
// ───────── Sectores: terreno, calles, decorado, colisiones y horizonte ─────────
let RADS = 4;             // radio de sectores cargados
let mod = {};               // cambios persistentes del mundo: id → estado

class Rejilla { // 16×16 celdas de 4 m por sector
  constructor(cx, cz) { this.x = cx * CH; this.z = cz * CH; this.c = new Array(256); }
  mete(b) {
    const a = lim((b.x0 - this.x) / 4 | 0, 0, 15), c = lim((b.x1 - this.x) / 4 | 0, 0, 15), d = lim((b.z0 - this.z) / 4 | 0, 0, 15), e = lim((b.z1 - this.z) / 4 | 0, 0, 15);
    for (let j = d; j <= e; j++) for (let i = a; i <= c; i++) (this.c[i + j * 16] || (this.c[i + j * 16] = [])).push(b);
  }
}

// Modelos repetidos (autos, cactus…): sólo se dibujan los que caben en la vista, y a lo lejos con menos triángulos
const Inst = {
  t: {}, sucio: true, F: new THREE.Frustum(), M: new THREE.Matrix4(),
  alta(n, geo, mat, max) {
    const Q = Modelos.t[n] || {}, hace = (g, m) => { const o = new THREE.InstancedMesh(g, mat, m); o.count = 0; o.frustumCulled = false; o.receiveShadow = true; o.fijo = true; o.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(m * 3).fill(1), 3); return o; };
    const ms = [geo, ...(Q.l1 ? [Q.l1, Q.l2] : [])].map(g => hace(g, max)); for (const o of ms) G.escena.add(o); if (!geo.boundingSphere) geo.computeBoundingSphere(); const b = geo.boundingSphere;
    const t = this.t[n] = { m: ms[0], ms, max, N: 0, A: new Float32Array(max * 16), C: new Float32Array(max * 3), E: new Float32Array(max * 4), v: new Uint8Array(max).fill(9), r: b.radius, cy: b.center.y, c: [0, 0, 0] };
    if (Q.ls) { const o = t.s = hace(Q.ls, max); o.castShadow = true; o.suelta = true; }
  },
  hay(n) { return !!this.t[n]; },
  rehacer() {
    if (!this.sucio) return; this.sucio = false; const o = this.o || (this.o = new THREE.Object3D()); o.rotation.order = 'YXZ';
    for (const k in this.t) this.t[k].N = 0;
    // De lo más cercano a lo más lejano: si algún día se llena el cupo, lo que falte queda en el horizonte y nunca enfrente del jugador
    const L = [...Sec.m.values()].sort((a, b) => Math.hypot(a.cx - Sec.cx, a.cz - Sec.cz) - Math.hypot(b.cx - Sec.cx, b.cz - Sec.cz));
    for (const s of L) for (const e of s.mods) { const t = this.t[e.n]; if (!t || t.N >= t.max) continue; const i = t.N++, q = e.s || 1; o.position.set(e.x, e.y, e.z); o.rotation.set(e.rx || 0, e.a, e.rz || 0); o.scale.setScalar(q); o.updateMatrix(); o.matrix.toArray(t.A, i * 16); const c = e.c || _unos; t.C[i * 3] = c[0]; t.C[i * 3 + 1] = c[1]; t.C[i * 3 + 2] = c[2]; const E = t.E, j = i * 4; E[j] = e.x; E[j + 1] = e.y + t.cy * q; E[j + 2] = e.z; E[j + 3] = t.r * q * 1.03; }
    for (const k in this.t) this.t[k].v.fill(9);
  },
  // Cada cuadro: qué se ve y con cuánto detalle. Si nada cambió no se manda nada a la tarjeta
  paso() {
    const c = G.camara, p = c.position, k = Lod.k, P = this.F.setFromProjectionMatrix(this.M.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)).planes;
    for (const n in this.t) {
      const t = this.t[n], E = t.E, v = t.v, L = t.ms.length; let ca = false;
      for (let i = 0, j = 0; i < t.N; i++, j += 4) { const x = E[j], y = E[j + 1], z = E[j + 2], r = E[j + 3]; let q = 0; for (let a = 0; a < 6; a++) { const N = P[a].normal; if (N.x * x + N.y * y + N.z * z + P[a].constant < -r) { q = 8; break; } } if (!q && L > 1) { const d = Math.hypot(x - p.x, y - p.y, z - p.z) * k * 2.9 / r, u = v[i]; q = d < (u === 0 ? 27 : 25) ? 0 : d < (u === 2 ? 76 : 82) ? 1 : 2; } if (v[i] !== q) { v[i] = q; ca = true; } }
      if (!ca && t.N === t.n0) continue; t.n0 = t.N; t.c.fill(0); for (let i = 0; i < t.N; i++) if (v[i] < 8) this.copia(t, i, t.ms[v[i]], t.c[v[i]]++); t.ms.forEach((m, i) => this.sube(m, t.c[i]));
    }
  },
  cabe(x, y, z, r) { _esI.center.set(x, y, z); _esI.radius = r; return this.F.intersectsSphere(_esI); },
  copia(t, i, m, j) { const A = m.instanceMatrix.array, C = m.instanceColor.array; for (let k = 0, a = i * 16, b = j * 16; k < 16; k++) A[b + k] = t.A[a + k]; C[j * 3] = t.C[i * 3]; C[j * 3 + 1] = t.C[i * 3 + 1]; C[j * 3 + 2] = t.C[i * 3 + 2]; },
  sube(m, n) { m.count = n; m.visible = n > 0; if (n) { trozo(m.instanceMatrix, 0, n * 16); trozo(m.instanceColor, 0, n * 3); } },
  // Los que caben en el mapa de sombras
  sombra(t, F) { let n = 0; const s = _esI; for (let i = 0, j = 0; i < t.N; i++, j += 4) { s.center.set(t.E[j], t.E[j + 1], t.E[j + 2]); s.radius = t.E[j + 3]; if (F.intersectsSphere(s)) this.copia(t, i, t.s, n++); } this.sube(t.s, n); return n; }
};
const _unos = [1, 1, 1], _esI = new THREE.Sphere();

// Sombra de contacto bajo los coches: sin ella parecen flotar aunque las llantas toquen el piso
const Sombra = {
  init() {
    const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'), I = x.createImageData(64, 128);
    for (let j = 0; j < 128; j++) for (let i = 0; i < 64; i++) { const u = Math.max(0, Math.abs(i - 31.5) - 12) / 19, v = Math.max(0, Math.abs(j - 63.5) - 40) / 23, k = 1 - Math.min(1, Math.hypot(u, v)); I.data[(i + j * 64) * 4 + 3] = 215 * k * k * (3 - 2 * k); }
    x.putImageData(I, 0, 0); const t = new THREE.CanvasTexture(c), g = new THREE.PlaneGeometry(2.75, 5.7); g.rotateX(-Math.PI / 2); g.translate(0, .035, 0);
    this.g = g; this.mat = mezclaT(new THREE.MeshBasicMaterial({ map: t, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }));
    Inst.alta('sombra', g, this.mat, 560); const m = Inst.t.sombra.m; m.castShadow = m.receiveShadow = false; m.renderOrder = 1;
  },
  bajo(m, s) { const q = new THREE.Mesh(this.g, this.mat); q.scale.setScalar(s); q.renderOrder = 1; m.add(q); return m; }
};

// ── Piezas de decorado ──
function roca(M, x, y, z, r, sem, col = [.8, .62, .47]) {
  const q = Azar(sem), n = 7, f = 4, s0 = M.v, ex = q.ran(.8, 1.4), ez = q.ran(.8, 1.4), h = q.ran(.6, 1.1);
  for (let j = 0; j <= f; j++) { const p = j / f * Math.PI * .62, ry = Math.cos(p - .35) , rr = Math.sin(p + .28); for (let i = 0; i <= n; i++) { const a = i / n * TAU, k = r * (.8 + .4 * h01(i % n, j, sem)); const nx = Math.cos(a) * rr, nz = Math.sin(a) * rr, w = k * rr; M.ver(x + Math.cos(a) * w * ex, y - r * .25 + ry * k * h, z + Math.sin(a) * w * ez, nx, Math.max(.1, ry), nz, i / n * 2, j / f * 1.4, T.ROCA, col[0], col[1], col[2]); } }
  for (let j = 0; j < f; j++) for (let i = 0; i < n; i++) { const a = s0 + j * (n + 1) + i, b = a + n + 1; M.tri(a, a + 1, b); M.tri(a + 1, b + 1, b); } { let a = 0, b = 0, c = 0; for (let i = 0; i < n; i++) { const q = (s0 + i) * 3; a += M.P[q]; b += M.P[q + 1]; c += M.P[q + 2]; } const m = M.ver(a / n, b / n + r * .1, c / n, 0, 1, 0, 1, -.3, T.ROCA, col[0], col[1], col[2]); for (let i = 0; i < n; i++) M.tri(m, s0 + i + 1, s0 + i); }
}
function arbusto(M, x, y, z, r, sem, col) { const q = Azar(sem), i0 = M.i; for (let i = 0; i < 13; i++) { const a = q() * TAU, e = q.ran(.12, .95), l = r * q.ran(.6, 1.15), c = Math.cos(a), s = Math.sin(a), g = q.ran(.75, 1.25), k = [col[0] * g, col[1] * g, col[2] * g], d = l * .55 * Math.sin(e), h = l * .62 * Math.cos(e), m = [x + c * d, y + h, z + s * d], w = r * q.ran(.018, .03); M.tubo([x + c * .03, y - .03, z + s * .03], m, w * .8, w, 3, T.BLANCO, [k[0] * .8, k[1] * .8, k[2] * .8], false); M.tubo(m, [m[0] + c * l * .5 * Math.sin(Math.min(1.5, e * 1.5)), m[1] + l * .5 * Math.cos(Math.min(1.5, e * 1.5)), m[2] + s * l * .5 * Math.sin(Math.min(1.5, e * 1.5))], w, .003, 3, T.BLANCO, k, false); } M.blando(i0); }
function saguaro(M, x, y, z, h, sem) {
  const q = Azar(sem), c = [.2, .27, .13], g = .2 + h * .035; M.tubo([x, y - .2, z], [x, y + h, z], g, g * .85, 8, T.BLANCO, c);
  for (let i = 0; i < q.ent(0, 3); i++) { const a = q() * TAU, b = h * q.ran(.35, .6), l = g + q.ran(.4, .7), dx = Math.cos(a), dz = Math.sin(a), t = b + h * q.ran(.2, .35); M.tubo([x, y + b, z], [x + dx * l, y + b + .15, z + dz * l], g * .55, g * .6, 6, T.BLANCO, c, false); M.tubo([x + dx * l, y + b, z + dz * l], [x + dx * l, y + t, z + dz * l], g * .62, g * .5, 7, T.BLANCO, c); }
}
// Nopal: pencas ovaladas y gruesas que nacen una de otra, con sus tunas
function nopal(M, x, y, z, sem) {
  const i0 = M.i, q = Azar(sem), penca = (b, a, l, al, ra, c) => { const ca = Math.cos(a), sa = Math.sin(a), ci = Math.cos(l), si = Math.sin(l), P = (u, h, o) => { const H = h * ci, U = u + h * si; return [b[0] + U * ca + o * sa, b[1] + H, b[2] - U * sa + o * ca]; }, n = 9, s = []; for (let i = 0; i < n; i++) { const t = i / n * TAU, e = 1 - .22 * (1 - Math.cos(t)) / 2; s.push([Math.sin(t) * ra * e, al * .5 - Math.cos(t) * al * .52]); } const g = .045, N = [sa, 0, ca]; for (const d of [1, -1]) { const m = P(0, al * .5, d * g * 1.5), k = M.ver(m[0], m[1], m[2], N[0] * d, .1, N[2] * d, .5, .5, T.BLANCO, c[0], c[1], c[2]); for (let i = 0; i < n; i++) { const p = P(s[i][0], s[i][1], d * g * .5), r = .78 + .3 * s[i][1] / al; M.ver(p[0], p[1], p[2], N[0] * d * .55 + ca * s[i][0] / ra * .6, .35 * (s[i][1] / al - .4), N[2] * d * .55 - sa * s[i][0] / ra * .6, .5 + s[i][0], s[i][1], T.BLANCO, c[0] * r, c[1] * r, c[2] * r); } for (let i = 0; i < n; i++) { const a = k + 1 + i, b = k + 1 + (i + 1) % n; if (d > 0) M.tri(k, a, b); else M.tri(k, b, a); } if (d < 0) { const f = k - n - 1; for (let i = 0; i < n; i++) { const a = f + 1 + i, b = f + 1 + (i + 1) % n, e = k + 1 + i, h = k + 1 + (i + 1) % n; M.tri(a, e, b); M.tri(b, e, h); } } } return u => P(u * ra * .62, al * (.97 - Math.abs(u) * .14), 0); };
  const c0 = () => { const v = q.ran(.85, 1.15); return [.21 * v, .31 * v, .13 * v]; }, rama = (b, a, l, al, n) => { const t = penca(b, a, l, al, al * .36, c0()); if (!n) { for (let i = 0; i < 3; i++) if (q.si(.45)) { const p = t(-.7 + i * .7); M.tubo(p, [p[0], p[1] + .07, p[2]], .022, .03, 5, T.BLANCO, [.52, .12, .16], .3); } return; } for (const u of n > 1 ? [-.75, .75] : q.si(.6) ? [-.7, .7] : [0]) if (q.si(.9)) rama(t(u), a + q.ran(-.7, .7), u * .55 + q.ran(-.15, .15), al * q.ran(.74, .92), n - 1); };
  const a = q() * TAU; for (let i = 0; i < 3; i++) { const b = a + i * 2.1 + q.ran(-.3, .3), d = q.ran(.08, .26); rama([x + Math.cos(b) * d, y - .06, z + Math.sin(b) * d], b, q.ran(-.25, .25), q.ran(.46, .6), i ? 1 : 2); } M.blando(i0);
}
function arbolSeco(M, x, y, z, h, sem) { const q = Azar(sem), c = [.3, .22, .15]; const ra = (a, d, l, r, n) => { const b = [a[0] + d[0] * l, a[1] + d[1] * l, a[2] + d[2] * l]; M.tubo(a, b, r, r * .6, 5, T.TABLA, c, false); if (n) for (let i = 0; i < 2 + (n > 1); i++) { const e = [d[0] + q.ran(-.8, .8), d[1] * .8 + q.ran(-.1, .5), d[2] + q.ran(-.8, .8)], L = Math.hypot(...e); ra(b, e.map(v => v / L), l * q.ran(.5, .75), r * .55, n - 1); } }; ra([x, y - .2, z], [q.ran(-.15, .15), 1, q.ran(-.15, .15)], h * .45, .17, 2); }
function palma(M, x, y, z, h, sem) { // tronco anillado, hojas arqueadas en V y falda seca
  const q = Azar(sem), dx = q.ran(-.08, .08), dz = q.ran(-.08, .08); let p0 = [x, y - .1, z]; for (let i = 1; i <= 4; i++) { const u = i / 4, p1 = [x + dx * h * u * u, y + h * u, z + dz * h * u * u]; M.tubo(p0, p1, .172 - .03 * u, .205 - .035 * u, 8, T.TABLA, [.52, .41, .30], .02, 2); p0 = p1; } const [X, Y, Z] = p0;
  const ih = M.i;
  const hoja = (a, l, sube, cae, w, col) => { const c = Math.cos(a), s = Math.sin(a), pt = u => [X + c * l * u, Y + sube * Math.sin(u * 2.2) - cae * u * u * u, Z + s * l * u], an = u => w * Math.sin(Math.min(1, u * 1.25 + .12) * Math.PI) * (1 - u * .35) + .015; for (let k = 0; k < 4; k++) { const u = k / 4, v = (k + 1) / 4, A = pt(u), B = pt(v), g = .72 + .4 * v, co = [col[0] * g, col[1] * g, col[2] * g]; for (const d of [-1, 1]) { const E = (p, t) => [p[0] - s * an(t) * d, p[1] - an(t) * .55, p[2] + c * an(t) * d], A1 = E(A, u), B1 = E(B, v), n = [-s * d * .4, .9, c * d * .4], m = [s * d * .4, -.9, -c * d * .4], os = co.map(t => t * .62); if (d > 0) { M.cua(A, A1, B1, B, n, 0, 0, 1, 1, T.BLANCO, co); M.cua(A1, A, B, B1, m, 0, 0, 1, 1, T.BLANCO, os); } else { M.cua(A1, A, B, B1, n, 0, 0, 1, 1, T.BLANCO, co); M.cua(A, A1, B1, B, m, 0, 0, 1, 1, T.BLANCO, os); } } } };
  const n = q.ent(11, 14); for (let i = 0; i < n; i++) hoja(i / n * TAU + q.ran(-.2, .2), q.ran(1.7, 2.5), q.ran(.25, .85), q.ran(.9, 1.9), .24, i % 5 ? [.30, .34, .13] : [.46, .36, .18]); for (let i = 0; i < 6; i++) hoja(q() * TAU, q.ran(.7, 1.1), .05, q.ran(1.2, 1.7), .17, [.40, .30, .17]); M.blando(ih);
}
// Auto genérico de los cincuenta, hecho de cajas (también respaldo si no hay modelo)
function autoMalla(M, x, y, z, a, col, os = 1) {
  const c = Math.cos(a), s = Math.sin(a), P = (u, v) => [x + u * c + v * s, z - u * s + v * c], k = col.map(v => v * os), n = [.09, .08, .08];
  const b = (u, h, v, w, H, d, t, q, e = 0) => { const [X, Z] = P(u, v); M.cajaG(X, y + h, Z, w, H, d, a, t, q, 0, .8, e); };
  b(0, .32, 0, 1.75, .5, 4.4, T.METAL, k); b(0, .82, 1.5, 1.6, .1, 1.3, T.METAL, k); b(0, .82, -1.6, 1.6, .08, 1.1, T.METAL, k); b(0, .82, -.15, 1.55, .55, 1.9, T.BLANCO, n); b(0, 1.36, -.15, 1.4, .07, 1.7, T.METAL, k); b(0, .42, 2.24, 1.8, .16, .1, T.METAL, [.6 * os, .58 * os, .54 * os]); b(0, .42, -2.24, 1.8, .16, .1, T.METAL, [.6 * os, .58 * os, .54 * os]);
  for (const u of [-.8, .8]) for (const v of [-1.4, 1.35]) { const [X, Z] = P(u - .1 * Math.sign(u), v), [X2, Z2] = P(u + .06 * Math.sign(u), v); M.tubo([X, y + .33, Z], [X2, y + .33, Z2], .33, .33, 12, T.BLANCO, n, .04); }
}
function poste(M, x, y, z, h) { M.tubo([x, y - .3, z], [x, y + h, z], .14, .1, 6, T.TABLA, [.36, .28, .2]); M.caja(x - 1.1, y + h - .8, z - .06, x + 1.1, y + h - .66, z + .06, T.TABLA, [.34, .27, .2], 63, 1); }
function cable(M, a, b) { const n = 6, i0 = M.i; let p = a; for (let i = 1; i <= n; i++) { const t = i / n, q = [mez(a[0], b[0], t), mez(a[1], b[1], t) - Math.sin(t * Math.PI) * 1.2, mez(a[2], b[2], t)]; M.tubo(p, q, .02, .02, 3, T.BLANCO, [.03, .03, .03], false); p = q; }  M.blando(i0); }
function faro(M, x, y, z, a) { M.tubo([x, y, z], [x, y + 5.2, z], .09, .06, 6, T.METAL, [.35, .34, .32], false); const c = Math.cos(a), s = Math.sin(a); M.tubo([x, y + 5.2, z], [x + c * 1.3, y + 5.5, z + s * 1.3], .05, .05, 5, T.METAL, [.35, .34, .32], false); M.cajaG(x + c * 1.4, y + 5.38, z + s * 1.4, .7, .14, .28, -a, T.METAL, [.4, .38, .35]); }
function costales(M, col, x, y, z, l, a) { const c = Math.cos(a), s = Math.sin(a), i0 = M.i; for (let f = 0; f < 3; f++) for (let i = 0; i < l; i++) { const u = (i - (l - 1) / 2 + (f % 2) * .5) * .62; M.cajaG(x + u * c, y + f * .27, z - u * s, .6, .28, .4, a, T.LONA, [.62, .5, .34], 0, .8); } Forma.solo(M, i0, col, y, .84, T.LONA); }
function cajon(M, col, x, y, z, w, h, d, k = T.TABLA, c = [.62, .5, .32]) { if (k === T.LAMINA && h > 2) Arreglo.contenedor(M, x, y, z, w, h, d, c, !col || G.rap); else if (k === T.TABLA && w > .7 && !G.rap) Arreglo.cajon(M, x, y, z, w, h, d, c); else M.caja(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, k, c, 63 & ~8, 1.1, .8); col.push(caj(x - w / 2, y, z - d / 2, x + w / 2, y + h, z + d / 2, 'cosa', k)); }
// Anuncio de carretera: dos tableros con los postes por dentro, carteles de época, pasarela y a veces un pedazo arrancado
const ANUNCIOS = [
  [[.36, .09, .07], ['M', 0], ['A', 31], ['Q', 8]], [[.52, .36, .12], ['M', 1], ['A', 18], ['Q', 3]], [[.64, .60, .50], ['A', 8], ['A', 10]], [[.12, .30, .30], ['A', 28], ['A', 19]],
  [[.14, .24, .34], ['M', 1], ['A', 30], ['Q', 5]], [[.46, .42, .34], ['A', 9], ['A', 31]], [[.34, .10, .10], ['M', 0], ['A', 15], ['Q', 4]], [[.20, .28, .18], ['A', 13], ['A', 14]]
];
function espectacular(M, col, x, y, z, a, r) {
  const c = Math.cos(a), s = Math.sin(a), i = r.ent(0, 23), fe = [.34, .25, .19], p = (u, h, o) => [x + u * c + o * s, y + h, z - u * s + o * c], cer = !!col && !G.rap;
  for (const u of [-2.4, 2.4]) { M.tubo(p(u, -.5, 0), p(u, 6.5, 0), .15, .13, 6, T.METAL, fe, false); if (col) col.push(caj(x + u * c - .15, y, z - u * s - .15, x + u * c + .15, y + 6, z - u * s + .15, 'cosa', T.METAL)); }
  for (const h of cer ? [3.5, 5.0, 6.5] : []) M.cajaG(x, y + h - .05, z, 6.6, .1, .24, a, T.METAL, fe, 1);
  if (cer) { M.tubo(p(-2.4, .4, 0), p(2.4, 3.3, 0), .05, .05, 4, T.METAL, fe, false); M.tubo(p(2.4, .4, 0), p(-2.4, 3.3, 0), .05, .05, 4, T.METAL, fe, false); }
  for (const q of [1, -1]) {
    const L = ANUNCIOS[(i + (q < 0 ? 3 : 0)) % 8], n = [s * q, 0, c * q], roto = (i >> 3) + (q < 0) & 1, P = (u0, u1, h0, h1, o, v, k, co, em = 0) => M.cua(p(u0 * q, h0, o * q), p(u1 * q, h0, o * q), p(u1 * q, h1, o * q), p(u0 * q, h1, o * q), n, v[0], v[1], v[2], v[3], k, co, 1, em), R = (ce, u0, u1, h0, h1) => { const [k, a0, b0, a1, b1] = celda(ce); P(u0, u1, h0, h1, .165, [a0, b0, a1, b1], k, [.94, .88, .76]); };
    P(-3.3, roto ? 1.9 : 3.3, 3.4, 6.6, .15, [0, 0, 3, 1.5], T.TABLA, L[0]); if (roto) { P(1.9, 3.3, 3.4, 4.9, .15, [0, 0, .7, .7], T.TABLA, L[0]); P(1.9, 2.5, 4.9, 5.7, .15, [0, 0, .3, .4], T.TABLA, [.50, .40, .30]); }
    if (L[1][0] === 'M') { R(L[1], -3.15, -.15, 3.5, 6.5); R(L[2], .05, roto ? 1.85 : 3.15, 5.65, roto ? 6.1 : 6.43); R(L[3], .7, 2.5, 3.55, roto ? 4.88 : 5.35); }
    else { R(L[1], -3.1, roto ? 1.8 : 3.1, 5.1, roto ? 6.33 : 6.5); R(L[2], -2.9, 2.9, 3.48, 4.86); }
    if (cer) { M.cajaG(x + .62 * s * q, y + 3.18, z + .62 * c * q, 6.8, .05, .7, a, T.METAL, fe, 1); for (const u of [-2.2, 0, 2.2]) { M.tubo(p(u, 3.2, .9 * q), p(u, 2.95, 1.35 * q), .03, .03, 4, T.METAL, fe, false); M.tubo(p(u, 2.95, 1.35 * q), p(u, 3.12, 1.22 * q), .05, .11, 6, T.BLANCO, [.5, .47, .40], true); } }
  }
  if (cer) for (let k = 0; k < 8; k++) M.cajaG(x + 2.4 * c + .22 * s, y + .7 + k * .36, z - 2.4 * s + .22 * c, .42, .035, .035, a, T.METAL, fe, 1);
}

const Sec = {
  m: new Map(), cola: [], jx: 1e9, jz: 1e9, buf: null, pisos: new Map(),
  en(x, z) { return this.m.get(Mundo.k(Math.floor(x / CH), Math.floor(z / CH))); },
  corta() { this.tr = this.tp = this.tq = null; },
  limpiar() { this.corta(); for (const s of this.m.values()) this.quitar(s); this.m.clear(); this.cola.length = 0; this.jx = 1e9; for (const k of [...this.pisos.keys()]) this.quitarPiso(k); },
  quitar(s) { for (const k of ['mesh', 'rell']) if (s[k]) { G.escena.remove(s[k]); s[k].geometry.dispose(); s[k] = null; } },

  // Elige qué cargar según distancia
  planear(x, z) {
    const cx = Math.floor(x / CH), cz = Math.floor(z / CH); this.cx = cx; this.cz = cz; const q = this.cola; q.length = 0;
    for (const [k, s] of this.m) if (Math.max(Math.abs(s.cx - cx), Math.abs(s.cz - cz)) > RADS + 1) { this.quitar(s); this.m.delete(k); Inst.sucio = true; }
    for (let j = -RADS; j <= RADS; j++) for (let i = -RADS; i <= RADS; i++) {
      const X = cx + i, Z = cz + j, k = Mundo.k(X, Z), s = this.m.get(k), dx = Math.max(X * CH - x, 0, x - X * CH - CH), dz = Math.max(Z * CH - z, 0, z - Z * CH - CH), d = Math.hypot(dx, dz);
      const n = d < (s && s.n === 0 ? 105 : 78) ? 0 : 1;
      if (this.tr && this.tr.k === k && this.tr.n === n) continue;
      if (!s || s.n > n || (s.n < n)) q.push({ X, Z, n, d: d + (s ? 40 : 0) + (s && s.n < n ? 200 : 0) });
    }
    q.sort((a, b) => b.d - a.d);
  },
  // Avanza un trabajo hasta ms milisegundos. Devuelve si lo terminó
  avanza(g, ms) { if (ms === Infinity) { deUna(g); return true; } const t = performance.now(); do if (g.next().done) return true; while (performance.now() - t < ms); return false; },
  // Un cuadro de obra: calles e interiores se reparten unos 2 ms. Lo que ya tienes encima se termina en el acto
  obra(x, y, z) { if ((this.no = (this.no | 0) + 1) % 4 === 0) this.tq = this.quePiso(x, y, z); const a = this.tp && this.tq, b = this.queSector(x, z), m = a && b ? 1.2 : 2.2; let h = false; if (a) h = this.sigue(a.q < 1 && a.ya ? Infinity : a.q < 5 ? 5 : m); if (b) h = this.paso(x, z, b.d < 14 ? Infinity : b.d < 40 ? 4 : m) || h; return h; },
  queSector(x, z) {
    if (Math.hypot(x - this.jx, z - this.jz) > 12) { this.jx = x; this.jz = z; this.planear(x, z); }
    if (!this.tr) { const t = this.cola.pop(); if (t) this.tr = { X: t.X, Z: t.Z, n: t.n, k: Mundo.k(t.X, t.Z), g: this.cargar(t.X, t.Z, t.n) }; }
    const t = this.tr; if (t) { const v = this.m.get(t.k); t.d = v && v.n <= t.n ? 1e3 : Math.hypot(Math.max(t.X * CH - x, 0, x - t.X * CH - CH), Math.max(t.Z * CH - z, 0, z - t.Z * CH - CH)); } return t;
  },
  paso(x, z, ms = Infinity) { const t = this.queSector(x, z); if (!t) return false; if (!this.avanza(t.g, ms)) return false; if (this.tr === t) this.tr = null; return true; },
  *cargar(cx, cz, n) {
    const k = Mundo.k(cx, cz), v = this.m.get(k), s = { cx, cz, n, p: Mundo.plan(cx, cz), par: Paraje.de(cx, cz), objs: [], mods: [], luces: [], rej: new Rejilla(cx, cz), alt: v ? v.alt : null, ents: v ? v.ents : null };
    s.rejs = [s.rej]; const M = G.A.cero(), F = G.Cc.cero(), col = [], rr = [];
    if (s.p.ciudad) sueloCiudad(M, s, col, n); else { sueloDesierto(M, s, col, n); if (!v) this.m.delete(k); } // nadie ve la calle hasta que esté completa
    yield;
    for (const e of s.p.eds) { if (n === 0) { yield* cascaron(M, e, col, { M: F, r: rr }); e.fij = 1; yield; } else { cascaronLejos(M, e); col.push(caj(e.x, e.y - 1, e.z, e.X1, e.y + e.pisos * e.H, e.Z1, 'muro', e.muro)); } }
    const co = n ? col : yield* Forma.ajusta(col, [[M, s.iT || 0], [F, 0]], 0, (x, z) => s.p.eds.every(e => x < e.x - .3 || x > e.X1 + .3 || z < e.z - .3 || z > e.Z1 + .3)); for (let i = 0; i < co.length; i++) { s.rej.mete(co[i]); if (i % 128 === 127) yield; }
    yield; const g = yield* M.geoPor(); yield; const h = n === 0 ? yield* F.geoPor() : null; yield;
    // De aquí al final va de corrido: puertas con su estado de este momento, choques y malla aparecen juntos
    if (Math.max(Math.abs(cx - this.cx), Math.abs(cz - this.cz)) > RADS + 1) { if (g) g.dispose(); if (h) h.dispose(); return; }
    if (n === 0) { const pv = []; for (const e of s.p.eds) { for (const pu of e.D.puertas) if (pu.ext) this.cajaPuerta(pu, pv); for (const ve of e.D.vents) this.cajaVent(ve, pv); } for (const c of pv) s.rej.mete(c); }
    if (g) { s.mesh = new THREE.Mesh(g, G.mat); s.mesh.receiveShadow = true; s.mesh.castShadow = n === 0; s.mesh.fijo = true; s.mesh.matrixAutoUpdate = false; }
    if (n === 0) { if (h) { s.rell = new THREE.Mesh(h, G.mat); s.rell.matrixAutoUpdate = false; s.ri = {}; s.idx0 = h.index.array.slice(); for (const [id, a, c] of rr) (s.ri[id] || (s.ri[id] = [])).push(a, c); } }
    if (v) { s.ents = v.ents; this.quitar(v); } this.m.set(k, s); if (s.mesh) G.escena.add(s.mesh); if (s.rell) G.escena.add(s.rell);
    if (v && v.n === 0 && n === 1) for (const e of s.p.eds) for (let f = 0; f < e.pisos; f++) this.quitarPiso(e.id + ':' + f);
    if (n === 0) for (const e of s.p.eds) for (let f = 0; f < e.pisos; f++) { const p = this.pisos.get(e.id + ':' + f); if (p) { s.rejs.push(p.rej); this.tapa(s, e, f, false); } }
    Inst.sucio = true; if (n === 0 || v && v.n === 0) Sombras.sucia = true; if (typeof Ent !== "undefined") Ent.sectorListo(s);
  },
  tapa(s, e, f, si) { const r = s.ri && s.ri[e.id + ':' + f]; if (!r) return; const ix = s.rell.geometry.index; for (let i = 0; i < r.length; i += 2) for (let j = 0; j < r[i + 1]; j++) ix.array[r[i] + j] = si ? s.idx0[r[i] + j] : 0; ix.needsUpdate = true; },
  cajaPuerta(p, col) { const a = p.an / 2, g = .07; p.caja = p.eje ? caj(p.x - g, p.y, p.z - a, p.x + g, p.y + p.al, p.z + a, 'puerta', p) : caj(p.x - a, p.y, p.z - g, p.x + a, p.y + p.al, p.z + g, 'puerta', p); const m = mod[p.id]; p.ab = m && (m.a || m.r) ? 1 : 0; p.ang = p.ab; p.rota = !!(m && m.r); p.cerr = p.llave && !(m && (m.u || m.a || m.r)); p.vida = p.vida ?? (p.dura ? 260 : 90); p.tab = m && m.b || 0; p.caja.off = !!p.ab; col.push(p.caja); },
  cajaVent(v, col) { const a = v.an / 2, g = .05, y0 = v.y + v.s, y1 = v.y + v.al; v.caja = v.eje ? caj(v.x - g, y0, v.z - a, v.x + g, y1, v.z + a, 'vent', v) : caj(v.x - a, y0, v.z - g, v.x + a, y1, v.z + g, 'vent', v); const m = mod[v.id]; v.rota = m ? !!m.r : h01(v.x * 7 | 0, v.z * 7 | 0, v.f) < .38; v.tab = m && m.b || 0; col.push(v.caja); },

  // Interiores: pisos cercanos al jugador
  sigue(ms) { if (!this.avanza(this.tp.g, ms)) return false; this.tp = this.tq = null; return true; },
  interiores(x, y, z) { return !!this.quePiso(x, y, z) && this.sigue(Infinity); },
  quePiso(x, y, z) {
    const quiero = this._q || (this._q = new Map()); quiero.clear(); const c = Math.floor(x / CH), d = Math.floor(z / CH);
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const s = this.m.get(Mundo.k(c + i, d + j)); if (!s || s.n) continue; for (const e of s.p.eds) { const q = Math.hypot(Math.max(e.x - x, 0, x - e.X1), Math.max(e.z - z, 0, z - e.Z1)); if (q > 30) continue; const fp = Math.floor((y - e.y + .6) / e.H); for (let f = Math.max(0, fp - 1); f <= Math.min(e.pisos - 1, fp + 1); f++) quiero.set(e.id + ':' + f, { s, e, f, q: q + Math.abs(f - fp) * 6, ya: f === fp }); } }
    let mejor = null; for (const [k, v] of quiero) if (!this.pisos.has(k) && (!mejor || v.q < mejor.q)) mejor = Object.assign(v, { k });
    for (const [k, p] of this.pisos) if (!quiero.has(k)) { const q = Math.hypot(Math.max(p.e.x - x, 0, x - p.e.X1), Math.max(p.e.z - z, 0, z - p.e.Z1)); if (q > 40 || Math.abs((y - p.e.y) / p.e.H - p.f) > 2.6) { this.quitarPiso(k); } }
    if (!mejor) { this.tp = null; return null; } if (!this.tp || mejor.q < 1 && mejor.ya && this.tp.k !== mejor.k || !quiero.has(this.tp.k)) this.tp = { k: mejor.k, g: this.cargarPiso(mejor) }; return this.tp.k === mejor.k ? mejor : quiero.get(this.tp.k);
  },
  *cargarPiso({ s: s0, e, f, k }) {
    const M = G.B.cero(), o = yield* armaPiso(M, e, f); o.col = yield* Forma.ajusta(o.col, [[M, o.iM || 0]], 1); yield; const g = yield* M.geoPor(); yield;
    const s = this.m.get(Mundo.k(s0.cx, s0.cz)); if (!s || s.n || this.pisos.has(k)) { if (g) g.dispose(); return; } const p = { e, f, s, objs: o.objs, luces: o.luces, rej: new Rejilla(s.cx, s.cz) };
    for (const pu of e.D.puertas) if (!pu.ext && pu.f === f) this.cajaPuerta(pu, o.col);
    for (const c of o.col) p.rej.mete(c);
    p.mesh = new THREE.Mesh(g, G.mat); p.mesh.receiveShadow = true; p.mesh.castShadow = false; p.mesh.matrixAutoUpdate = false; G.escena.add(p.mesh);
    this.pisos.set(k, p); s.rejs.push(p.rej); this.tapa(s, e, f, false); if (typeof Restos !== "undefined") Restos.sinEscalon(e, f); if (typeof Ent !== "undefined") Ent.pisoListo(p);
  },
  quitarPiso(k) { const p = this.pisos.get(k); if (!p) return; G.escena.remove(p.mesh); p.mesh.geometry.dispose(); this.pisos.delete(k); const s = this.m.get(Mundo.k(p.s.cx, p.s.cz)); if (s) { const i = s.rejs.indexOf(p.rej); if (i > 0) s.rejs.splice(i, 1); if (s.n === 0) this.tapa(s, p.e, p.f, true); } },
  edificio(x, z, m = 0) { const s = this.en(x, z); if (!s) return null; for (const e of s.p.eds) if (x > e.x - m && x < e.X1 + m && z > e.z - m && z < e.Z1 + m) return e; return null; },
  dentro(x, y, z) { const e = this.edificio(x, z); return e && y < e.y + e.pisos * e.H - .3 ? e : null; }
};

// ── Terreno ──
function alturaDe(s) {
  if (s.alt) return s.alt; const a = new Float32Array(19 * 19), X = s.cx * CH, Z = s.cz * CH;
  for (let j = -1; j < 18; j++) for (let i = -1; i < 18; i++) a[i + 1 + (j + 1) * 19] = Mundo.altura(X + i * 4, Z + j * 4); return s.alt = a;
}
function suelo(x, z) {
  const cx = Math.floor(x / CH), cz = Math.floor(z / CH), s = Sec.m.get(Mundo.k(cx, cz)); const lx = x - cx * CH, lz = z - cz * CH; const c = Mundo.ciudadEn(cx, cz);
  if (c) return c.h + (lx > 4 && lx < 60 && lz > 4 && lz < 60 ? .15 : 0);
  if (!s || !s.alt) return Mundo.altura(x, z);
  const fx = lx / 4, fz = lz / 4, i = Math.min(15, fx | 0), j = Math.min(15, fz | 0), u = fx - i, v = fz - j, a = s.alt, q = i + 1 + (j + 1) * 19;
  return u + v < 1 ? a[q] + (a[q + 1] - a[q]) * u + (a[q + 19] - a[q]) * v : a[q + 20] + (a[q + 19] - a[q + 20]) * (1 - u) + (a[q + 1] - a[q + 20]) * (1 - v);
}
const superficie = (x, z) => { const cx = Math.floor(x / CH), cz = Math.floor(z / CH), lx = x - cx * CH, lz = z - cz * CH; const via = (lz < 4 && Mundo.viaX(cx, cz)) || (lz > 60 && Mundo.viaX(cx, cz + 1)) || (lx < 4 && Mundo.viaZ(cx, cz)) || (lx > 60 && Mundo.viaZ(cx + 1, cz)); if (via) return T.ASFALTO; const c = Mundo.ciudadEn(cx, cz); return c ? (Math.min(lx, lz, 64 - lx, 64 - lz) < 8 ? T.CONCRETO : T.TIERRA) : T.ARENA; };

function carriles(M, s, y0, plano) { // medias calles en las orillas del sector
  const X = s.cx * CH, Z = s.cz * CH, a = Mundo.viaX(s.cx, s.cz), b = Mundo.viaX(s.cx, s.cz + 1), c = Mundo.viaZ(s.cx, s.cz), d = Mundo.viaZ(s.cx + 1, s.cz), n = [0, 1, 0], q = [.92, .85, .75];
  const y = (x, z) => plano ? y0 : suelo(X + x, Z + z) ; const P = (x, z) => [X + x, y(x, z), Z + z]; const paso = plano ? 56 : 4;
  const esq = (x, z) => { M.cua(P(x, z + 4), P(x + 4, z + 4), P(x + 4, z), P(x, z), n, x / 4, 0, x / 4 + 1, 1, T.ASFALTO, q); };
  const esX = (x0, x1, z, bo) => { for (let x = x0; x < x1; x += plano ? x1 - x0 : 4) { const x2 = plano ? x1 : x + 4, U = (X + x) / 8, V = (X + x2) / 8; const ce = z, or = z === 0 ? 4 : 60; const A = P(x, Math.max(ce, or)), B = P(x2, Math.max(ce, or)), C = P(x2, Math.min(ce, or)), D = P(x, Math.min(ce, or)); const u0 = z === 0 ? 0 : 1, u1 = 1 - u0; const i = M.ver(...A, 0, 1, 0, u0, U, T.CARRETERA, ...q); M.ver(...B, 0, 1, 0, u0, V, T.CARRETERA, ...q); M.ver(...C, 0, 1, 0, u1, V, T.CARRETERA, ...q); M.ver(...D, 0, 1, 0, u1, U, T.CARRETERA, ...q); M.tri(i, i + 1, i + 2); M.tri(i, i + 2, i + 3); } };
  const esZ = (z0, z1, x) => { for (let z = z0; z < z1; z += plano ? z1 - z0 : 4) { const z2 = plano ? z1 : z + 4, U = (Z + z) / 8, V = (Z + z2) / 8, or = x === 0 ? 4 : 60, a0 = Math.min(x, or), a1 = Math.max(x, or), u0 = x === 0 ? 1 : 0, u1 = 1 - u0; const i = M.ver(...P(a0, z2), 0, 1, 0, u0, V, T.CARRETERA, ...q); M.ver(...P(a1, z2), 0, 1, 0, u1, V, T.CARRETERA, ...q); M.ver(...P(a1, z), 0, 1, 0, u1, U, T.CARRETERA, ...q); M.ver(...P(a0, z), 0, 1, 0, u0, U, T.CARRETERA, ...q); M.tri(i, i + 1, i + 2); M.tri(i, i + 2, i + 3); } };
  if (a) esX(c ? 4 : 0, d ? 60 : 64, 0); if (b) esX(c ? 4 : 0, d ? 60 : 64, 64); if (c) esZ(a ? 4 : 0, b ? 60 : 64, 0); if (d) esZ(a ? 4 : 0, b ? 60 : 64, 64);
  if (a && c) esq(0, 0); if (a && d) esq(60, 0); if (b && c) esq(0, 60); if (b && d) esq(60, 60);
  return { a, b, c, d };
}

const BOLSA = (s, t, n, x, y, z, l, p, o = {}) => s.objs.push(Object.assign({ t, n, x, y, z, l, p, id: s.cx + ',' + s.cz + ':s' + s.objs.length, s }, o));

function pondAuto(M, s, col, x, y, z, a, r, vocho) { const Pr = typeof Mision !== 'undefined' && Mision.e && Mision.e.d.prologo; if (Pr && (Math.hypot(x - Pr.vx, z - Pr.vz) < 17 || Math.hypot(x - Pr.jx, z - Pr.jz) < 4)) return;
  // El único Vocho del yermo es el del jugador: los abandonados iguales al suyo no se podían usar y se confundían con él.
  // `vos` recuerda dónde había uno en partidas anteriores a la versión 12; `sinAuto` es el lugar que ya ocupa el del jugador
  if (vocho) (s.vos || (s.vos = [])).push({ x, y, z, a }); const no = (mod.sinAuto || []).some(q => Math.hypot(q[0] - x, q[1] - z) < 1);
  const n = vocho ? 'sedan' : r.de(['sedan', 'sedan', 'camioneta']), c = r.de([[1, 1, 1], [.9, .7, .6], [.7, .8, .8], [.95, .85, .6], [.6, .5, .45]]), l = 2.3;
  // Se inclina con el camino, para que las cuatro llantas toquen
  let rx = 0, rz = 0; if (!s.p.ciudad) { const h = (u, w) => suelo(x + Math.sin(a) * u + Math.cos(a) * w, z + Math.cos(a) * u - Math.sin(a) * w), f1 = h(1.5, 0), f2 = h(-1.5, 0), l1 = h(0, .8), l2 = h(0, -.8); rx = -Math.atan2(f1 - f2, 3); rz = Math.atan2(l1 - l2, 1.6); y = (f1 + f2 + l1 + l2) / 4; }
  if (no) { if (s.n === 0 && r() < .8) s.objs.push({ t: 'nada', n: '', x: 1e9, y: 0, z: 1e9, id: 'nada' }); return; } // conserva la numeración de lo demás
  s.mods.push({ n: 'sombra', x, y, z, a, rx, rz, s: 1.04 });
  if (Inst.hay(n)) { s.mods.push({ n, x, y, z, a, c, rx, rz }); Forma.pon(col, n, x, y, z, a, 1, T.METAL, rx); } else { const i0 = M.i; autoMalla(M, x, y, z, a, [c[0] * .5, c[1] * .45, c[2] * .4]); Forma.solo(M, i0, col, y, 1.6, T.METAL); }
  if (s.n === 0) { const q = r(); if (q < .5) BOLSA(s, 'cajuela', 'Cajuela', x - Math.sin(a) * (l + .2), y + .8, z - Math.cos(a) * (l + .2), 'auto', 5); else if (q < .8) BOLSA(s, 'sifon', 'Tanque de gasolina', x + Math.cos(a) * 1, y + .6, z - Math.sin(a) * 1, 'gas', 1); }
}

function sueloCiudad(M, s, col, n) {
  const c = s.p.ciudad, X = s.cx * CH, Z = s.cz * CH, h = c.h, r = Azar(hash(s.cx, s.cz, SEMILLA + 501)), t = s.p.tipo, y = h + .15; carriles(M, s, h, true);
  const pi = { residencial: T.TIERRA, industrial: T.ASFALTO, baldio: T.TIERRA, plaza: T.CONCRETO, centro: T.CONCRETO }[t] ?? T.CONCRETO, cc = [.95, .88, .78];
  M.caja(X + 4, h - .1, Z + 4, X + 60, y - .05, Z + 60, T.CONCRETO, [.8, .74, .66], 1 | 2 | 16 | 32, 3);
  const an = (x0, z0, x1, z1, k, co, b = 0) => M.caja(X + x0, y - .08, Z + z0, X + x1, y - b, Z + z1, k, co, 4, 4);
  an(4, 4, 60, 8, T.CONCRETO, cc); an(4, 56, 60, 60, T.CONCRETO, cc); an(4, 8, 8, 56, T.CONCRETO, cc); an(56, 8, 60, 56, T.CONCRETO, cc); an(8, 8, 56, 56, pi, pi === T.TIERRA ? [.86, .88, .84] : [.86, .8, .72], .025);
  s.iT = M.i;
  const libre = (x, z, m) => s.p.eds.every(e => x < e.x - m || x > e.X1 + m || z < e.z - m || z > e.Z1 + m);
  // Alumbrado, postes y palmas
  s.faros = []; for (const [x, z, a] of [[5, 18, Math.PI], [5, 46, Math.PI], [59, 18, 0], [59, 46, 0]]) if (r.si(.8)) { faro(M, X + x, y, Z + z, a); s.faros.push([x, z]); if (n === 0) { col.push(caj(X + x - .12, y, Z + z - .12, X + x + .12, y + 5, Z + z + .12, 'cosa', T.METAL)); } }
  if (t !== 'centro' && r.si(.8)) { const pz = [[5, 5], [32, 5], [59, 5]]; for (const [x, z] of pz) { const i0 = M.i; poste(M, X + x, y, Z + z, 8); if (n === 0) Forma.solo(M, i0, col, y, 3, T.TABLA); } for (let i = 0; i < 2; i++) for (const d of [-1, 1]) cable(M, [X + pz[i][0] + d, y + 7.3, Z + 5], [X + pz[i + 1][0] + d, y + 7.3, Z + 5]); }
  for (let i = 0; i < (t === 'plaza' ? 10 : t === 'residencial' ? 6 : 3); i++) { let x = X + r.ran(5, 59), z = Z + r.ran(5, 59); if (!libre(x, z, 1.6)) continue; [x, z] = Paraje.fuera(s, ...Senas.aparta(s, x, z, libre), .8); const i0 = M.i; if (r.si(.45)) palma(M, x, y, z, r.ran(4, 8), r.ent(0, 1e9)); else if (r.si(.5)) arbolSeco(M, x, y, z, r.ran(3, 5), r.ent(0, 1e9)); else if (Inst.hay('saguaro')) { const a = r() * TAU, k = r.ran(.6, 1); s.mods.push({ n: 'saguaro', x, y, z, a, s: k }); if (n === 0) Forma.pon(col, 'saguaro', x, y, z, a, k, T.BLANCO); } else saguaro(M, x, y, z, r.ran(2, 4), r.ent(0, 1e9)); if (n === 0) Forma.solo(M, i0, col, y, 2.2, T.TABLA); }
  // Autos abandonados: si el lugar ya está ocupado, el coche se recorre por la misma calle
  const pu = []; for (let i = 0; i < r.ent(1, t === 'centro' ? 5 : 3); i++) { const l = r.ent(0, 3), u = r.ran(9, 55), g = r.si(.25) ? r.ran(-.6, .6) : 0, f = r.ran(2, 3); let x, z, a; for (let k = 0; k < 9; k++) { const w = 9 + (u - 9 + k * 5.7) % 46; [x, z, a] = [[w, f, Math.PI / 2], [w, 64 - f, Math.PI / 2], [f, w, 0], [64 - f, w, 0]][l]; if (pu.every(q => Math.hypot(q[0] - x, q[1] - z) > 5.6)) break; } pu.push([x, z]); pondAuto(M, s, col, X + x, h, Z + z, a + g + (r.si(.5) ? Math.PI : 0), r, r.si(.25)); }
  { // Tambos con lumbre en las esquinas: azar aparte, para no mover lo demás
    const q = Azar(hash(s.cx, s.cz, SEMILLA + 777)), pr = { centro: .85, plaza: 1, comercial: .8, residencial: .5, industrial: .6, baldio: .35 }[t] ?? .4, es = t === 'plaza' ? [[21, 50], [7.1, 7.1]] : [[7.1, 7.1], [56.9, 7.1], [7.1, 56.9], [56.9, 56.9]], e0 = q.ent(0, es.length - 1); s.tam = []; for (let j = 0; j < 2; j++) if (q.si(j ? pr * .5 : pr)) { const [u, v] = es[(e0 + j * (es.length >> 1)) % es.length], x = X + u, z = Z + v; if (libre(x, z, .7)) { M.tubo([x, y, z], [x, y + .86, z], .30, .30, 14, T.LAMINA, [.66, .40, .26], false); M.tubo([x, y + .86, z], [x, y + .30, z], .285, .285, 14, T.LAMINA, [.9, .36, .12], false); for (const h of [.02, .28, .57, .83]) M.tubo([x, y + h, z], [x, y + h + .035, z], .315, .315, 14, T.LAMINA, [.50, .30, .20], false); for (let k = 0; k < 11; k++) { const g = k * 2.399 + .3, h = .16 + (k * .37 % 1) * .30, w = .018 + (k % 3) * .008, c = Math.cos(g), v2 = Math.sin(g), R2 = .304, n = [c, 0, v2], t = [-v2 * w, c * w], ce = [x + c * R2, z + v2 * R2]; M.cua([ce[0] + t[0], y + h, ce[1] + t[1]], [ce[0] - t[0], y + h, ce[1] - t[1]], [ce[0] - t[0], y + h + w * 2.4, ce[1] - t[1]], [ce[0] + t[0], y + h + w * 2.4, ce[1] + t[1]], n, 0, 0, .05, .05, T.BLANCO, [1, .40, .09], 1, 150); } M.tubo([x, y + .70, z], [x, y + .72, z], .28, .28, 10, T.TABLA, [1, .42, .12]); s.tam.push([x, y, z, q()]); if (n === 0) col.push(caj(x - .3, y, z - .3, x + .3, y + .86, z + .3, 'cosa', T.METAL)); } } }
  Senas.esquinas(M, s, col, n, y); if (t === 'plaza') Senas.puesto(M, s, col, n, y, X + 28, Z + 52);
  if (r.si(.14)) espectacular(M, col, X + r.ran(12, 52), y, Z + r.de([6.5, 57.5]), 0, r);
  if (n) { Paraje.pon(M, s, col, n); return; }
  // Detalle cercano
  for (let i = 0; i < 26; i++) { const x = X + r.ran(1, 63), z = Z + r.ran(1, 63); if (!libre(x, z, .4)) continue; const lx = x - X, lz = z - Z, en = lx > 4 && lx < 60 && lz > 4 && lz < 60, yy = en ? y : h, q = r(); if (q < .35) M.cajaG(x, yy, z, r.ran(.2, .5), .012, r.ran(.2, .5), r() * TAU, T.PAPEL, [.7, .62, .5]); else if (q < .55) arbusto(M, x, yy, z, r.ran(.3, .7), r.ent(0, 1e9), [.34, .3, .16]); else if (q < .85) { const k = r.ran(.1, .35); M.cajaG(x, yy, z, k * 1.5, k, k, r() * TAU, r.de([T.LADRILLO, T.HORMIGON, T.TABLA]), [.7, .6, .5]); } else M.tubo([x, yy, z], [x + .3, yy + .05, z + .1], .12, .12, 6, T.METAL, [.5, .4, .32]); }
  for (let i = 0; i < 4; i++) { const l = r.ent(0, 3), u = r.ran(9, 55), [x, z] = [[u, 6.8], [u, 57.2], [6.8, u], [57.2, u]][l], q = r(); if (!libre(X + x, Z + z, .5)) continue; const x1 = X + x, z1 = Z + z; if (q < .45) { M.tubo([x1, y, z1], [x1, y + .85, z1], .27, .31, 12, T.LAMINA, [.62, .66, .58], false); for (const h of [.18, .44, .70]) M.tubo([x1, y + h, z1], [x1, y + h + .035, z1], .315, .32, 12, T.LAMINA, [.42, .44, .38], false); M.tubo([x1, y + .85, z1], [x1, y + .89, z1], .335, .335, 12, T.LAMINA, [.70, .72, .64], false); M.tubo([x1, y + .80, z1], [x1, y + .81, z1], .30, .30, 12, T.PAPEL, [.42, .34, .24]); col.push(caj(x1 - .3, y, z1 - .3, x1 + .3, y + .85, z1 + .3, 'cosa', T.METAL)); BOLSA(s, 'cont', 'Bote de basura', x1, y + .8, z1, 'basura', 5); } else if (q < .7) { { const bz = [.42, .60, .66], bo = [.24, .34, .38]; for (const a of [-1, 1]) for (const b of [-1, 1]) M.caja(x1 + a * .24 - .03, y, z1 + b * .24 - .03, x1 + a * .24 + .03, y + .16, z1 + b * .24 + .03, T.METAL, bo); M.caja(x1 - .3, y + .14, z1 - .3, x1 + .3, y + .92, z1 + .3, T.LAMINA, bz, 63, 1.6); M.tubo([x1 - .3, y + .92, z1], [x1 + .3, y + .92, z1], .3, .3, 14, T.LAMINA, bz); for (const b of [-1, 1]) { M.caja(x1 - .2, y + .98, z1 + b * .29 - .02, x1 + .2, y + 1.05, z1 + b * .29 + .02, T.METAL, [.07, .07, .07]); M.caja(x1 - .22, y + .42, z1 + b * .305 - .004, x1 + .22, y + .66, z1 + b * .305 + .004, T.PAPEL, [.88, .82, .68], 63, .5); M.caja(x1 - .31, y + .14, z1 + b * .3 - .015, x1 + .31, y + .20, z1 + b * .3 + .015, T.METAL, bo); } } col.push(caj(x1 - .3, y, z1 - .3, x1 + .3, y + 1.2, z1 + .3, 'cosa', T.METAL)); BOLSA(s, 'locker', 'Buzón', x1, y + 1, z1, 'oficina', 3); } else { esqueleto(M, x1, y, z1, r() * TAU); BOLSA(s, 'cadaver', 'Restos resecos', x1, y + .25, z1, 'cadaver', 3); } }
  if (r.si(.3)) { const v = r.si(.5); costales(M, col, X + (v ? 2 : r.ran(14, 50)), h, Z + (v ? r.ran(14, 50) : 2), 4, v ? 0 : Math.PI / 2); }
  if (t === 'residencial') for (const e of s.p.eds) { if (r.si(.5)) { const z0 = e.z > Z + 30 ? Z + 31.5 : Z + 32; for (let x = e.x; x < e.X1; x += 2) if (r.si(.85)) { M.caja(x, y, z0, x + 1.9, y + 1.1, z0 + .06, T.TABLA, [.6, .5, .4], 63, 1.2); col.push(caj(x, y, z0 - .04, x + 1.9, y + 1.1, z0 + .1, 'cosa', T.TABLA)); } } }
  if (t === 'industrial' || t === 'baldio') for (let i = 0; i < 6; i++) { let x = X + r.ran(12, 52), z = Z + r.ran(12, 52); if (!libre(x, z, 1.6)) continue; [x, z] = Paraje.fuera(s, x, z, 1.7); if (r.si(.4)) { cajon(M, col, x, y, z, 2.4, 2.5, 2.4, T.LAMINA, r.de([[.8, .35, .22], [.35, .5, .55], [.7, .6, .3]])); BOLSA(s, 'locker', 'Contenedor', x, y + 1.1, z + 1.3, 'piezas', 8); } else { cajon(M, col, x, y, z, 1.1, .95, 1.1); BOLSA(s, 'cont', 'Cajón de madera', x, y + .8, z, 'piezas', 7, { pal: 1 }); } }
  Paraje.pon(M, s, col, n);
  if (t === 'plaza') { const x = X + 32, z = Z + 36; M.tubo([x, y, z], [x, y + .5, z], 3, 3, 14, T.HORMIGON, [.75, .68, .6], false); M.tubo([x, y + .5, z], [x, y + .52, z], 2.8, 2.7, 14, T.TIERRA, [.7, .6, .5]); M.tubo([x, y, z], [x, y + 2.4, z], .4, .3, 8, T.HORMIGON, [.75, .68, .6]); col.push(caj(x - 3, y, z - 3, x + 3, y + .5, z + 3, 'cosa', T.HORMIGON)); col.push(caj(x - .4, y, z - .4, x + .4, y + 2.4, z + .4, 'cosa', T.HORMIGON)); BOLSA(s, 'agua', 'Fuente con bomba', x, y + .9, z + 2.7, '', 0, { pozo: 1 }); s.tienda = [X + 28, y, Z + 50];
    const tx = X + 28, tz = Z + 52; M.caja(tx - 1.6, y, tz - .5, tx + 1.6, y + 1, tz + .3, T.TABLA, [.55, .42, .3], 63, 1.4); col.push(caj(tx - 1.6, y, tz - .5, tx + 1.6, y + 1, tz + .3, 'cosa', T.TABLA)); for (const u of [-1.7, 1.7]) { M.tubo([tx + u, y, tz - .6], [tx + u, y + 2.5, tz - .6], .05, .05, 5, T.TABLA, [.4, .3, .2]); M.tubo([tx + u, y, tz + 2], [tx + u, y + 2.8, tz + 2], .05, .05, 5, T.TABLA, [.4, .3, .2]); for (const v of [-.6, 2]) col.push(caj(tx + u - .06, y, tz + v - .06, tx + u + .06, y + 2.5, tz + v + .06, 'cosa', T.TABLA)); } M.cua([tx - 1.9, y + 2.5, tz - .8], [tx - 1.9, y + 2.8, tz + 2.2], [tx + 1.9, y + 2.8, tz + 2.2], [tx + 1.9, y + 2.5, tz - .8], [0, 1, 0], 0, 0, 2, 2, T.LONA, [.75, .3, .2]); M.cua([tx + 1.9, y + 2.49, tz - .8], [tx + 1.9, y + 2.79, tz + 2.2], [tx - 1.9, y + 2.79, tz + 2.2], [tx - 1.9, y + 2.49, tz - .8], [0, -1, 0], 0, 0, 2, 2, T.LONA, [.4, .2, .15]); BOLSA(s, 'tienda', 'Ezequiel, comerciante', tx, y + 1.2, tz + .2, '', 0); s.luces.push([tx, y + 2, tz, 0xffa040]); }
}

function sueloDesierto(M, s, col, n) {
  const X = s.cx * CH, Z = s.cz * CH, A = alturaDe(s), r = Azar(hash(s.cx, s.cz, SEMILLA + 601)), H = (i, j) => A[i + 1 + (j + 1) * 19];
  const via = { a: Mundo.viaX(s.cx, s.cz), b: Mundo.viaX(s.cx, s.cz + 1), c: Mundo.viaZ(s.cx, s.cz), d: Mundo.viaZ(s.cx + 1, s.cz) };
  Sec.m.set(Mundo.k(s.cx, s.cz), Sec.m.get(Mundo.k(s.cx, s.cz)) || s); // suelo() necesita la rejilla de alturas
  const i0 = M.v;
  for (let j = 0; j <= 16; j++) for (let i = 0; i <= 16; i++) {
    const y = H(i, j), dx = H(i - 1, j) - H(i + 1, j), dz = H(i, j - 1) - H(i, j + 1), l = Math.hypot(dx, 8, dz), ny = 8 / l, x = X + i * 4, z = Z + j * 4;
    const e = 1 - suave(.72, .9, ny), q = ruido(x / 38, z / 38, 60), v = .86 + ruido(x / 11, z / 11, 61) * .22, m = e > .25 ? e : suave(.42, .7, q);
    M.ver(x, y, z, dx / l, ny, dz / l, x / 5, z / 5, T.ARENA, (e > .25 ? 1.0 : .97) * v, .885 * v, .75 * v, e > .25 ? T.ROCA : T.TIERRA, m * (e > .25 ? 255 : 125), 0);
  }
  for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { if ((via.a && j === 0) || (via.b && j === 15) || (via.c && i === 0) || (via.d && i === 15)) continue; const q = i0 + i + j * 17; M.tri(q, q + 17, q + 1); M.tri(q + 1, q + 17, q + 18); }
  if (via.a || via.b || via.c || via.d) carriles(M, s, 0, false); s.iT = M.i;
  const en = (x, z) => { const y = suelo(x, z); return y; }, pen = (x, z) => Math.hypot(suelo(x + 1, z) - suelo(x - 1, z), suelo(x, z + 1) - suelo(x, z - 1)) / 2;
  const libre = (x, z, m = 1.5) => !Paraje.tapa(s, x, z, m) && s.p.eds.every(e => x < e.x - m || x > e.X1 + m || z < e.z - m || z > e.Z1 + m) && !((via.a && z < Z + 6) || (via.b && z > Z + 58) || (via.c && x < X + 6) || (via.d && x > X + 58));
  // Postes y espectaculares junto a la carretera
  if (via.a) { const p = [2, 34].map(x => [X + x, en(X + x, Z + 7), Z + 7]); p.forEach(q => { const i0 = M.i; poste(M, ...q, 7.5); if (n === 0) Forma.solo(M, i0, col, q[1], 3, T.TABLA); }); const f = [X + 66, Mundo.altura(X + 66, Z + 7), Z + 7]; for (const d of [-1, 1]) { cable(M, [p[0][0] + d, p[0][1] + 6.8, p[0][2]], [p[1][0] + d, p[1][1] + 6.8, p[1][2]]); if (Mundo.viasX.has(Mundo.k(s.cx + 1, s.cz))) cable(M, [p[1][0] + d, p[1][1] + 6.8, p[1][2]], [f[0] + d, f[1] + 6.8, f[2]]); } if (r.si(.2)) { const x = X + r.ran(12, 50); espectacular(M, col, x, en(x, Z + 9), Z + 9, r.de([Math.PI / 2, Math.PI / 2 - .5]), r); } if (r.si(.22)) { const x = X + r.ran(10, 54); pondAuto(M, s, col, x, en(x, Z + 2.5), Z + 2.5, Math.PI / 2 + r.ran(-.5, .5), r, r.si(.3)); } }
  if (via.c) { for (const z of [2, 34]) { const i0 = M.i, h = en(X + 7, Z + z); poste(M, X + 7, h, Z + z, 7.5); if (n === 0) Forma.solo(M, i0, col, h, 3, T.TABLA); } if (r.si(.22)) { const z = Z + r.ran(10, 54); pondAuto(M, s, col, X + 2.5, en(X + 2.5, z), z, r.ran(-.5, .5), r, r.si(.3)); } if (r.si(.15)) { const z = Z + r.ran(12, 50); espectacular(M, col, X + 9, en(X + 9, z), z, 0, r); } }
  // Vegetación y rocas
  const den = ruido(X / 300, Z / 300, 70), nS = Math.round(1 + den * 5);
  for (let i = 0; i < nS; i++) { const x = X + r.ran(2, 62), z = Z + r.ran(2, 62); if (!libre(x, z) || pen(x, z) > .5) continue; const y = en(x, z), h = r.ran(2.4, 5.6), se = r.ent(0, 1e9); if (Inst.hay('saguaro')) { const a = r() * TAU; s.mods.push({ n: 'saguaro', x, y: y - .1, z, a, s: h / 4.5, c: [r.ran(.8, 1.1), 1, r.ran(.8, 1)] }); if (n === 0) Forma.pon(col, 'saguaro', x, y - .1, z, a, h / 4.5, T.BLANCO); } else { const i0 = M.i; saguaro(M, x, y, z, h, se); if (n === 0) Forma.solo(M, i0, col, y, 3, T.BLANCO); } }
  for (let i = 0; i < r.ent(1, 4); i++) { const x = X + r.ran(2, 62), z = Z + r.ran(2, 62), k = r.si(.12) ? r.ran(1.6, 3.6) : r.ran(.4, 1.3); if (!libre(x, z, 3) || Paraje.tapa(s, x, z, k * 3.2) || k > .8 && s.p.lugar && Math.hypot(x - X - 32, z - Z - 32) < 25) continue; const y = en(x, z); const i0 = M.i; roca(M, x, y, z, k, r.ent(0, 1e9)); if (n === 0 && k > .5) Forma.solo(M, i0, col, y, 4, T.ROCA); }
  if (r.si(.14)) { const x = X + r.ran(4, 60), z = Z + r.ran(4, 60); if (libre(x, z)) arbolSeco(M, x, en(x, z), z, r.ran(3, 5), r.ent(0, 1e9)); }
  const nA = n ? 5 : 16; for (let i = 0; i < nA; i++) { const x = X + r.ran(1, 63), z = Z + r.ran(1, 63); if (!libre(x, z, .5)) continue; arbusto(M, x, en(x, z) - .05, z, r.ran(.4, 1), r.ent(0, 1e9), r.de([[.36, .33, .17], [.42, .33, .18], [.3, .3, .17]])); }
  if (n === 0) { const q = Azar(hash(s.cx, s.cz, SEMILLA + 602)); if (q.si(.5)) { let x = X + q.ran(6, 58), z = Z + q.ran(6, 58); if (libre(x, z)) { if (s.p.lugar && s.p.lugar !== 'oasis' && Math.abs(x - X - 32) < 20 && Math.abs(z - Z - 32) < 20) x = X + (x < X + 32 ? 9 : 55); const y = en(x, z); nopal(M, x, y, z, q.ent(0, 1e9)); BOLSA(s, 'nopal', 'Nopal', x, y + .6, z, 'nopal', 2); } } if (q.si(.1)) { const x = X + q.ran(6, 58), z = Z + q.ran(6, 58); if (libre(x, z)) { const y = en(x, z); esqueleto(M, x, y, z, q() * TAU); BOLSA(s, 'cadaver', 'Viajero sin suerte', x, y + .25, z, 'cadaver', 3); } } }
  // Lugares
  Paraje.pon(M, s, col, n); const L = s.p.lugar; if (!L) return; const m = 32, y = Mundo.altLugar(s.cx, s.cz), bx = (x, z, w, h, d, k, c) => cajon(M, col, X + x, y, Z + z, w, h, d, k, c), q = Azar(hash(s.cx, s.cz, SEMILLA + 603));
  const e = s.p.eds[0]; const fogata = (x, z) => { for (let i = 0; i < 6; i++) { const a = i / 6 * TAU; roca(M, X + x + Math.cos(a) * .55, y, Z + z + Math.sin(a) * .55, .2, i + 5, [.5, .45, .4]); } for (let i = 0; i < 3; i++) M.tubo([X + x + Math.cos(i * 2) * .35, y + .05, Z + z + Math.sin(i * 2) * .35], [X + x - Math.cos(i * 2) * .3, y + .25, Z + z - Math.sin(i * 2) * .3], .06, .05, 5, T.TABLA, [.2, .14, .1]); s.luces.push([X + x, y + .7, Z + z, 0xff8020, 1]); if (n === 0) BOLSA(s, 'cocina', 'Fogata', X + x, y + .5, Z + z, '', 0); };
  if (L === 'gasolinera') { const f = s.p.frente, d = f === 0 ? [32, 14] : f === 2 ? [32, 50] : f === 3 ? [14, 32] : [50, 32], hx = f % 2 ? 3 : 5, hz = f % 2 ? 5 : 3; Arreglo.bombas(M, X + d[0], y, Z + d[1], hx, hz, n === 0); for (const [u, v] of [[-1, -1], [1, 1], [-1, 1], [1, -1]]) { const x = X + d[0] + u * (hx - .5), z = Z + d[1] + v * (hz - .5); M.tubo([x, y, z], [x, y + 4, z], .12, .12, 6, T.METAL, [.7, .65, .55], false); col.push(caj(x - .15, y, z - .15, x + .15, y + 4, z + .15, 'cosa', T.METAL)); } for (const u of [-1.4, 1.4]) { const x = d[0] + (f % 2 ? 0 : u), z = d[1] + (f % 2 ? u : 0); if (Inst.hay('bomba')) { const a = f % 2 ? 0 : Math.PI / 2; s.mods.push({ n: 'bomba', x: X + x, y, z: Z + z, a }); Forma.pon(col, 'bomba', X + x, y, Z + z, a); } else bx(x, z, .7, 1.6, .5, T.ACERO, [.8, .25, .18]); if (n === 0) BOLSA(s, 'sifon', 'Bomba de gasolina', X + x, y + 1, Z + z, 'gas', 1, { mucho: 1 }); } pondAuto(M, s, col, X + d[0] + (f % 2 ? 4 : 7), y, Z + d[1] + (f % 2 ? 7 : 3), q.ran(0, 6), q, true); }
  if (L === 'motel') for (let i = 0; i < 3; i++) if (q.si(.6)) pondAuto(M, s, col, X + 14 + i * 12, y, Z + (s.p.frente === 0 ? 17 : 20), q.ran(-.2, .2), q, q.si(.4));
  if (L === 'choque') { pondAuto(M, s, col, X + 30, en(X + 30, Z + 32), Z + 32, .5, q, false); pondAuto(M, s, col, X + 33.4, en(X + 33.4, Z + 34), Z + 34, 2.2, q, false); for (let i = 0; i < 5; i++) { const x = 32 + q.ran(-7, 7), z = 32 + q.ran(-7, 7); if (Math.abs(x - 32) < 3.4 && Math.abs(z - 33) < 3.4) continue; if (q.si(.5)) { bx(x, z, .8, .6, .6); if (n === 0) BOLSA(s, 'cont', 'Maleta', X + x, y + .5, Z + z, 'ropa', 5); } else if (n === 0) { esqueleto(M, X + x, y, Z + z, q() * TAU); BOLSA(s, 'cadaver', 'Pasajero', X + x, y + .25, Z + z, 'cadaver', 3); } } }
  if (L === 'reten') { for (const [x, z, a] of [[20, 20, 0], [44, 20, 0], [18, 44, Math.PI / 2], [46, 42, Math.PI / 2]]) costales(M, col, X + x, y, Z + z, 6, a); bx(40, 38, 1.4, .9, 1, T.LAMINA, [.42, .48, .32]); if (n === 0) BOLSA(s, 'locker', 'Cajón militar', X + 40, y + .8, Z + 38, 'militar', 4); fogata(36, 24); }
  if (L === 'campamento') { fogata(42.5, 36); for (const [x, z, a] of [[46, 42, 0], [39, 44.5, 1]]) { const ex = X + x, ez = Z + z; { const i0 = M.i; Arreglo.tienda(M, ex, y, ez, a); if (n === 0) Forma.solo(M, i0, col, y, 1.9, T.LONA); } M.caja(ex - .45, y, ez - 1.2, ex + .45, y + .18, ez + .9, T.COLCHON, [.6, .5, .4], 63, 0); if (n === 0) BOLSA(s, 'cama', 'Tienda de campaña', ex, y + .4, ez + 1.2, '', 0); } Arreglo.campa(M, col, X + 30, y, Z + 36, n); bx(28, 40, 1, .8, .8); if (n === 0) BOLSA(s, 'cont', 'Cajón de saqueadores', X + 28, y + .7, Z + 40, 'balas', 7, { pal: 1 }); }
  if (L === 'rancho') { const x = X + 44, z = Z + 46; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) M.tubo([x + u * 1.2, y, z + v * 1.2], [x + u * .2, y + 9, z + v * .2], .07, .05, 5, T.METAL, [.46, .38, .32], false);
    // Torre arriostrada con plataforma; las aspas giran aparte, con el viento
    for (let k = 0; k < 4; k++) { const h0 = k * 2.2 + .25, h1 = h0 + 2.2, a0 = 1.2 - h0 / 9, a1 = 1.2 - h1 / 9; for (const [u, v, p, w] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) { const c = [.40, .33, .28]; M.tubo([x + u * a0, y + h0, z + v * a0], [x + p * a1, y + h1, z + w * a1], .022, .022, 4, T.METAL, c, false); M.tubo([x + p * a0, y + h0, z + w * a0], [x + u * a1, y + h1, z + v * a1], .022, .022, 4, T.METAL, c, false); M.tubo([x + u * a1, y + h1, z + v * a1], [x + p * a1, y + h1, z + w * a1], .026, .026, 4, T.METAL, c, false); } }
    M.caja(x - .62, y + 8.3, z - .62, x + .62, y + 8.36, z + .62, T.TABLA, [.5, .4, .3], 63, 1); M.tubo([x, y + 8.3, z], [x, y + 9.5, z], .09, .07, 6, T.METAL, [.34, .28, .24]); M.tubo([x, y, z], [x, y + 8.3, z], .025, .025, 4, T.METAL, [.3, .26, .22], false); s.asp = [x, y + 9.55, z, (X * .37 + Z * .71) % TAU]; bx(44, 42, 1, .9, 1, T.HORMIGON, [.7, .65, .6]); if (n === 0) BOLSA(s, 'agua', 'Bomba de pozo', X + 44, y + 1, Z + 42.6, '', 0, { pozo: 1 }); s.mol = [x, y + 9, z]; if (q.si(.5)) pondAuto(M, s, col, X + 20, y, Z + 46, q() * 6, q, true); }
  if (L === 'mina') { const x = X + 32, z = Z + 46; for (let i = 0; i < 9; i++) { const a = i / 8 * Math.PI; const i0 = M.i; roca(M, x + Math.cos(a) * 6, y, z + 4 + Math.sin(a) * 5, 3.2, i * 77 + 3, [.62, .48, .36]); Forma.solo(M, i0, col, y, 4, T.ROCA); } bx(28, 42, 1.4, .8, 1, T.METAL, [.6, .4, .3]); if (n === 0) { BOLSA(s, 'cont', 'Carro minero', X + 28, y + .8, Z + 42, 'quimico', 7); BOLSA(s, 'caja', 'Caja de la mina', X + 34, y + .5, Z + 45, 'tesoro', 3); } M.caja(X + 33.6, y, Z + 44.7, X + 34.4, y + .8, Z + 45.4, T.ACERO, [.4, .42, .38], 63, 0); Arreglo.mina(new Sitio(M, col, X + 32, y, Z + 50.2, 2, n === 0 && !G.rap)); }
  if (L === 'antena') { const x = X + 42, z = Z + 42, H2 = 34; for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) M.tubo([x + u * 1.6, y, z + v * 1.6], [x + u * .2, y + H2, z + v * .2], .1, .05, 5, T.METAL, [.75, .3, .2], false); for (let h = 0; h < H2; h += 3) { const t = 1.6 - 1.4 * h / H2, g = 1.6 - 1.4 * (h + 3) / H2; for (const [a, b] of [[[-t, -t], [g, -g]], [[t, -t], [g, g]], [[t, t], [-g, g]], [[-t, t], [-g, -g]]]) M.tubo([x + a[0], y + h, z + a[1]], [x + b[0], y + h + 3, z + b[1]], .04, .04, 3, T.METAL, [.8, .75, .7], false); } M.caja(x - .15, y + H2, z - .15, x + .15, y + H2 + .3, z + .15, T.BLANCO, [1, .15, .08], 63, 0, 1, 180); col.push(caj(x - 1.6, y, z - 1.6, x + 1.6, y + 3, z + 1.6, 'cosa', T.METAL)); }
  if (L === 'avion') { const x = X + 32, z = Z + 32, c = [.72, .7, .66], a = .5, ca = Math.cos(a), sa = Math.sin(a), P = (u, h, v) => [x + u * ca + v * sa, y + h, z - u * sa + v * ca]; let i0 = M.i; const so = (al = 2.9) => { if (n === 0) Forma.solo(M, i0, col, y, al, T.METAL); i0 = M.i; }; M.tubo(P(0, 1.1, -9), P(0, 1.3, 2), .5, 1.6, 16, T.LAMINA, c, 'hueco'); so(); M.tubo(P(.4, 1.2, 3.4), P(.8, .7, 9), 1.6, .6, 16, T.LAMINA, c, 'hueco'); { const p = P(.8, .7, 9), q = P(.83, .67, 9.4); M.tubo(p, q, .6, .3, 16, T.LAMINA, c, .3); } so(); const w = P(-5, .4, -1), w2 = P(5.4, .9, 0); M.cajaG(w[0], w[1], w[2], 8, .22, 2.4, a, T.LAMINA, c, 2); so(); M.cajaG(w2[0], w2[1], w2[2], 7, .22, 2.2, a + .3, T.LAMINA, c, 2); so(); const t = P(0, 1.2, -8.4); M.cajaG(t[0], t[1], t[2], .14, 2.6, 1.6, a, T.LAMINA, [.75, .3, .2], 2); so(); if (n === 0) for (let i = 0; i < 4; i++) { const p = P(q.ran(2.5, 5) * (i % 2 ? 1 : -1), 0, q.ran(3, 9)); cajon(M, col, p[0], y, p[2], .9, .7, .7, T.LONA, [.45, .5, .32]); BOLSA(s, i ? 'cont' : 'locker', 'Cargamento', p[0], y + .6, p[2], i ? 'medico' : 'armas', 6); } }
  if (L === 'oasis') { const x = X + 32, z = Z + 32; M.tubo([x, y - .4, z], [x, y + .04, z], 6.5, 6, 18, T.BLANCO, [.12, .2, .17], .0001); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU + q(), d = q.ran(7, 10); const i0 = M.i, h = en(x + Math.cos(a) * d, z + Math.sin(a) * d); palma(M, x + Math.cos(a) * d, h, z + Math.sin(a) * d, q.ran(5, 8), i + 9); if (n === 0) Forma.solo(M, i0, col, h, 2.2, T.TABLA); } if (n === 0) for (let i = 0; i < 3; i++) { const a = i * 2.1; BOLSA(s, 'agua', 'Ojo de agua', x + Math.cos(a) * 6.2, y + .2, z + Math.sin(a) * 6.2, '', 0, { pozo: 1 }); } if (n === 0) BOLSA(s, 'cont', 'Mochila olvidada', x + 8, y + .3, z, 'medico', 4), M.cajaG(x + 8, y, z, .5, .5, .3, .4, T.LONA, [.4, .35, .22]); }
  if (L === 'barda') bardaMuro(M, col, s, X, Z, y, n);
  if (L === 'motel') Arreglo.motel(new Sitio(M, col, X + 17.5, y, Z + 48.5, 0, n === 0 && !G.rap)); if (L === 'reten') Arreglo.reten(M, col, X + 47, y, Z + 47, n);
  if (L === 'bunker' || L === 'loncheria' || L === 'motel') espectacular(M, col, X + (L === 'motel' && s.p.frente === 2 ? 48 : 32), y, Z + (s.p.frente === 2 ? 52 : 12), 0, q);
}

/* La barda por fuera: seis metros y medio de concreto colado, sin una sola ventana. Pilastras, remate, varillas y escurrimientos de óxido.
   El hueco del portón queda libre; las hojas se dibujan aparte porque algún día se mueven */
function bardaMuro(M, col, s, X, Z, y, n) {
  const G_ = (x, z) => { const p = Mundo.gira(x, z); return [X + p[0], Z + p[1]]; }, H = 6.5, k = T.HORMIGON, c = [.74, .71, .64], q = Azar(hash(s.cx, s.cz, SEMILLA + 802));
  const bl = (x0, z0, x1, z1, y0, y1, co = c, esc = 3.2, m = k, sol = 1) => { const a = G_(x0, z0), b = G_(x1, z1), u0 = Math.min(a[0], b[0]), u1 = Math.max(a[0], b[0]), v0 = Math.min(a[1], b[1]), v1 = Math.max(a[1], b[1]); M.caja(u0, y + y0, v0, u1, y + y1, v1, m, co, 63 & ~8, esc, .9); if (sol) col.push(caj(u0, y + y0, v0, u1, y + y1, v1, 'cosa', k)); };
  // Lienzos: atrás, lados y los dos tramos del frente
  bl(5, 58.2, 59, 59, -3, H); bl(5, 5, 5.8, 59, -3, H); bl(58.2, 5, 59, 59, -3, H); bl(5, 5, 29.6, 5.8, -3, H); bl(34.4, 5, 59, 5.8, -3, H); bl(29.6, 5, 34.4, 5.8, 4.3, H);
  const re = [.60, .57, .51]; bl(4.8, 58, 59.2, 59.2, H, H + .28, re, 3, k, 0); bl(4.8, 4.8, 6, 59.2, H, H + .28, re, 3, k, 0); bl(58, 4.8, 59.2, 59.2, H, H + .28, re, 3, k, 0); bl(4.8, 4.8, 59.2, 6, H, H + .28, re, 3, k, 0);
  for (let i = 0; i <= 8; i++) { const u = 5 + i * 6.75; if (Math.abs(u - 32) > 3) bl(u - .28, 4.62, u + .28, 5, -3, H - .5, [.66, .63, .57], 2.4); bl(u - .28, 59, u + .28, 59.38, -3, H - .5, [.66, .63, .57], 2.4); if (i && i < 8) { bl(4.62, u - .28, 5, u + .28, -3, H - .5, [.66, .63, .57], 2.4); bl(59, u - .28, 59.38, u + .28, -3, H - .5, [.66, .63, .57], 2.4); } }
  // Marco de acero del portón, con el riel de arriba
  for (const u of [29.35, 34.4]) bl(u, 4.7, u + .25, 5.95, -1, 4.45, [.34, .27, .22], 1.4, T.METAL); bl(29.35, 4.7, 34.65, 5.95, 4.3, 4.6, [.34, .27, .22], 1.4, T.METAL, 0);
  // Escurrimientos: manchas largas de óxido bajo cada varilla
  const mancha = (u, w, h, lado) => { const f = lado === 0 ? 4.985 : lado === 1 ? 59.015 : 0, a = G_(u - w, lado > 1 ? 0 : f), b = G_(u + w, lado > 1 ? 0 : f); let p0 = a, p1 = b, nn = lado === 0 ? [0, 0, -1] : [0, 0, 1]; if (lado > 1) { const e = lado === 2 ? 4.985 : 59.015; p0 = G_(e, u - w); p1 = G_(e, u + w); nn = lado === 2 ? [-1, 0, 0] : [1, 0, 0]; } const r = Mundo.barda.f, N = r === 0 ? nn : r === 1 ? [-nn[2], 0, nn[0]] : r === 2 ? [-nn[0], 0, -nn[2]] : [nn[2], 0, -nn[0]]; const A = [p0[0], y + H - .02, p0[1]], B = [p1[0], y + H - .02, p1[1]], C_ = [p1[0], y + H - h, p1[1]], D = [p0[0], y + H - h, p0[1]], e1 = [B[0] - A[0], 0, B[2] - A[2]], cr = e1[2] * -h * -1; /* orden de vértices según hacia dónde mira */ const s_ = (e1[0] * 0 - 0) + (N[0] * e1[2] - N[2] * e1[0]); const co = [.42, .25, .14]; if (s_ > 0) M.cua(D, C_, B, A, N, 0, 0, w, h, T.TIERRA, co, .55); else M.cua(C_, D, A, B, N, 0, 0, w, h, T.TIERRA, co, .55); };
  if (n < 2) for (let i = 0; i < 26; i++) { const l = i % 4, u = q.ran(7, 57); if (l === 0 && Math.abs(u - 32) < 4.4) continue; mancha(u, q.ran(.04, .16), q.ran(.8, 3.6), l); }
  // Alambre sobre el remate y varillas que nadie terminó de doblar
  const al = (x0, z0, x1, z1) => { const L = Math.hypot(x1 - x0, z1 - z0), m = Math.round(L / (n ? 1.6 : .55)); let p = null; for (let i = 0; i <= m; i++) { const t = i / m, a = i * 1.9, w = [x0 + (x1 - x0) * t, z0 + (z1 - z0) * t], h = H + .55 + Math.sin(a) * .26, o = Math.cos(a) * .26, dz = (x1 - x0) / L, dx = (z1 - z0) / L, g = G_(w[0] + dx * o, w[1] + dz * o), v = [g[0], y + h, g[1]]; if (p) M.tubo(p, v, .014, .014, 3, T.METAL, [.44, .40, .36], false); p = v; } };
  al(5.4, 5.4, 58.6, 5.4); al(58.6, 5.4, 58.6, 58.6); al(58.6, 58.6, 5.4, 58.6); al(5.4, 58.6, 5.4, 5.4);
  if (n === 0) for (let i = 0; i < 14; i++) { const u = q.ran(6, 58), g = G_(u, 5.4), r1 = q.ran(-.12, .12); M.tubo([g[0], y + H + .2, g[1]], [g[0] + r1, y + H + q.ran(.6, 1.1), g[1] + q.ran(-.12, .12)], .012, .012, 4, T.METAL, [.40, .24, .15], false); }
  // Adentro: patio de concreto, postes de tendedero y el tinaco
  bl(5.8, 5.8, 58.2, 58.2, -.6, .03, [.72, .66, .56], 4, T.CONCRETO, 0); const t0 = G_(32, 52.5); for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) M.tubo([t0[0] + a * 1.5, y, t0[1] + b * 1.5], [t0[0] + a * 1.2, y + 5.2, t0[1] + b * 1.2], .09, .08, 6, T.METAL, [.44, .33, .26], false); M.tubo([t0[0], y + 5.2, t0[1]], [t0[0], y + 7.4, t0[1]], 1.9, 1.9, 16, T.LAMINA, [.58, .60, .56]); M.tubo([t0[0], y + 7.4, t0[1]], [t0[0], y + 8, t0[1]], 1.95, .2, 16, T.LAMINA, [.50, .46, .42]); col.push(caj(t0[0] - 1.6, y, t0[1] - 1.6, t0[0] + 1.6, y + 5.2, t0[1] + 1.6, 'cosa', T.METAL));
}

// ── Horizonte: relieve grueso y siluetas de ciudades ──
const Lejos = {
  R: 25, alt: new Map(), k: '',
  init() {
    const n = this.R * 2 + 1; this.n = n; const g = new THREE.BufferGeometry(), N = (n + 1) * (n + 1); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(n * n * 6), 1));
    this.m = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true })); this.m.frustumCulled = false; G.escena.add(this.m);
    const b = new THREE.BoxGeometry(1, 1, 1); b.translate(0, .5, 0); const V = 2800, k = new Uint8Array(24 * 4), uv = b.attributes.uv; for (let i = 0; i < 24; i++) { k[i * 4] = i >= 8 && i < 16 ? T.AZOTEA : T.FACHADA; k[i * 4 + 3] = i >= 8 && i < 16 ? 0 : 255; } b.setAttribute('capa', new THREE.BufferAttribute(k, 4)); b.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(24 * 4).fill(255), 4, true));
    this.c = new THREE.InstancedMesh(b, G.mat, V); this.c.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(V * 3), 3); this.c.frustumCulled = false; this.c.count = 0; G.escena.add(this.c);
  },
  bardaL() { const B = Mundo.barda, x = B.cx * CH, z = B.cz * CH, y = Mundo.altLugar(B.cx, B.cz), e = (a, b, w, d) => ({ x: x + a, z: z + b, y, w: w / 4, d: d / 4, H: 6.4, pisos: 1, lej: 1, tinte: [.8, .78, .72] }); return [e(5, 5, 54, .8), e(5, 58.2, 54, .8), e(5, 5, .8, 54), e(58.2, 5, .8, 54)]; },
  // Un edificio en el horizonte: los altos llevan corona rota, escalonada o partida en vez de ser un bloque liso
  silueta(e, a, ic, k, mx) {
    const W = e.w * 4, D = e.d * 4, H = e.pisos * e.H + .4, c = [e.tinte[0] * .85, e.tinte[1] * .75, e.tinte[2] * .64], b = (x0, z0, w, d, y0, h, t = 1) => { if (k >= mx) return; const p = k * 16; a.fill(0, p, p + 16); a[p] = w; a[p + 5] = h; a[p + 10] = d; a[p + 12] = e.x + x0 + w / 2; a[p + 13] = e.y + y0; a[p + 14] = e.z + z0 + d / 2; a[p + 15] = 1; ic[k * 3] = c[0] * t; ic[k * 3 + 1] = c[1] * t; ic[k * 3 + 2] = c[2] * t; k++; };
    if (e.pisos < 4 || e.lej) { b(0, 0, W, D, 0, H); if (e.pisos === 3 && e.sem % 3 === 0) b(W * .3, D * .3, W * .3, D * .3, H, 2.4, .8); return k; }
    const q = Azar(e.sem ^ 0x51F), t = q(), x = q.si(.5); if (t < .34) { const u = q.ran(.4, .62); b(0, 0, x ? W * u : W, x ? D : D * u, 0, H); b(x ? W * u : 0, x ? 0 : D * u, x ? W * (1 - u) : W, x ? D : D * (1 - u), 0, H * q.ran(.5, .78), .94); if (q.si(.6)) b(x ? 0 : W * .55, x ? D * .5 : 0, x ? W * u * .5 : W * .45, x ? D * .5 : D * u * .6, H, q.ran(1.6, 3.4), .86); } else if (t < .62) { b(0, 0, W, D, 0, H - e.H); b(W * .16, D * .16, W * .68, D * .68, H - e.H, e.H * 1.3, .96); b(W * .34, D * .34, W * .32, D * .32, H + e.H * .3, e.H * .8, .9); b(W * .5 - .15, D * .5 - .15, .3, .3, H + e.H * 1.1, q.ran(4, 8), .5); } else { b(0, 0, W, D, 0, H); b(W * q.ran(.1, .5), D * q.ran(.1, .5), W * .34, D * .34, H, q.ran(2, 3.4), .84); if (q.si(.5)) b(W * .7, D * .2, .25, .25, H, q.ran(4, 9), .5); } return k;
  },
  h(cx, cz) { const k = Mundo.k(cx, cz); let v = this.alt.get(k); if (v === undefined) { v = Mundo.altura(cx * CH, cz * CH); this.alt.set(k, v); } return v; },
  // El horizonte se rehace a pedacitos de ~1 ms por cuadro; sólo un salto grande lo arma de golpe
  paso(x, z) {
    const cx = Math.floor(x / CH), cz = Math.floor(z / CH), kk = cx + ',' + cz + ',' + SEMILLA; let ya = false; if (kk !== this.k) { if (!this.k.endsWith(',' + SEMILLA) || Math.abs(cx - this.ux) + Math.abs(cz - this.uz) > 3) { ya = true; if (!this.k.endsWith(',' + SEMILLA)) this.alt.clear(); } this.k = kk; this.ux = cx; this.uz = cz; this.tr = this.arma(cx, cz); } if (!this.tr) return;
    const t = performance.now(); do { if (this.tr.next().done) { this.tr = null; return; } } while (ya || performance.now() - t < 1);
  },
  *arma(cx, cz) {
    const R = this.R, n = this.n, g = this.m.geometry, P = g.attributes.position.array, N = g.attributes.normal.array, C = g.attributes.color.array, I = g.index.array; let q = 0, t = 0;
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const X = cx - R + i, Z = cz - R + j, y = this.h(X, Z), dx = this.h(X - 1, Z) - this.h(X + 1, Z), dz = this.h(X, Z - 1) - this.h(X, Z + 1), l = Math.hypot(dx, 128, dz), d = Math.max(Math.abs(i - R - .5), Math.abs(j - R - .5)); P[q] = X * CH; P[q + 1] = y - (d < RADS + 2 ? 4 : 1.2); P[q + 2] = Z * CH; N[q] = dx / l; N[q + 1] = 128 / l; N[q + 2] = dz / l; const c = Mundo.ciudadEn(X, Z), v = .86 + ruido(X * 1.7, Z * 1.7, 62) * .24, e = l > 136 ? .8 : 1; C[q] = (c ? .3 : .5 * e) * v; C[q + 1] = (c ? .25 : .31 * e) * v; C[q + 2] = (c ? .2 : .17 * e) * v; q += 3; if (i === n) yield; }
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { if (Math.abs(i - R) < RADS && Math.abs(j - R) < RADS) continue; const a = i + j * (n + 1); I[t] = a; I[t + 1] = a + n + 1; I[t + 2] = a + 1; I[t + 3] = a + 1; I[t + 4] = a + n + 1; I[t + 5] = a + n + 2; t += 6; }
    yield; g.setDrawRange(0, t); for (const a of ['position', 'normal', 'color']) g.attributes[a].needsUpdate = true; g.index.needsUpdate = true;
    yield; const S = this.c, V = this.va || (this.va = [new Float32Array(S.instanceMatrix.array.length), new Float32Array(S.instanceColor.array.length)]); let k = 0; const mx = S.instanceMatrix.count, a = V[0], ic = V[1];
    for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) { if (Math.abs(i) <= RADS && Math.abs(j) <= RADS) continue; const X = cx + i, Z = cz + j; if (!Mundo.ciudadEn(X, Z) && !Mundo.lugar(X, Z)) continue; for (const e of Mundo.barda && X === Mundo.barda.cx && Z === Mundo.barda.cz ? this.bardaL() : Mundo.plan(X, Z).eds) { if (k >= mx || (e.pisos < 2 && Math.abs(i) + Math.abs(j) > 20)) continue; k = this.silueta(e, a, ic, k, mx); } if (i % 8 === 0) yield; }
    S.instanceMatrix.array.set(V[0]); S.instanceColor.array.set(V[1]); S.count = k; S.instanceMatrix.needsUpdate = S.instanceColor.needsUpdate = true; yield* Lejania.arma(cx, cz, R);
  }
};

// ───────── Consultas de colisión ─────────
// Sillas y lámparas de pie (B.sil) sólo le estorban al jugador: los enemigos las hacen a un lado. `_sil` se prende mientras se mueve él
let _sil = 0;
function choques(x0, z0, x1, z1, fn) {
  const a = Math.floor(x0 / CH), b = Math.floor(x1 / CH), c = Math.floor(z0 / CH), d = Math.floor(z1 / CH);
  for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) { const s = Sec.m.get(Mundo.k(i, j)); if (!s) continue; const X = i * CH, Z = j * CH, p = lim(Math.floor((x0 - X) / 4), 0, 15), q = lim(Math.floor((x1 - X) / 4), 0, 15), r = lim(Math.floor((z0 - Z) / 4), 0, 15), t = lim(Math.floor((z1 - Z) / 4), 0, 15); for (const R of s.rejs) for (let v = r; v <= t; v++) for (let u = p; u <= q; u++) { const l = R.c[u + v * 16]; if (l) for (let k = 0; k < l.length; k++) { const B = l[k]; if (!B.off && (_sil || !B.sil) && B.x1 > x0 && B.x0 < x1 && B.z1 > z0 && B.z0 < z1 && (!B.g || Forma.toca(B, x0, z0, x1, z1))) if (fn(B)) return true; } } }
  return false;
}
// Altura del piso bajo una huella circular de radio r, sin subir más de `esc`
const _ps = { y: 0, c: null };
function piso(x, z, y, r = .25, esc = .5) { let m = suelo(x, z), q = null; choques(x - r, z - r, x + r, z + r, B => { if (B.y1 <= y + esc && B.y1 > m && B.t !== 'puerta' && B.t !== 'vent') { m = B.y1; q = B; } }); _ps.y = m; _ps.c = q; return m; }
function ocupado(x, z, y0, y1, r) { return choques(x - r, z - r, x + r, z + r, B => B.y0 < y1 && B.y1 > y0); }
// Mueve un cuerpo por ejes; devuelve si chocó. Contra cajas avanza eje por eje; contra formas entra y sale por la normal, así que resbala por su contorno
function mover(p, dx, dz, r, h, esc) {
  _sil = p === P ? 1 : 0; let ch = 0; const n = Math.ceil(Math.max(Math.abs(dx), Math.abs(dz)) / .3) || 1; dx /= n; dz /= n;
  for (let i = 0; i < n; i++) {
    const X0 = p.x, Z0 = p.z; let fo = false;
    for (let e = 0; e < 2; e++) {
      const nx = p.x + (e ? 0 : dx), nz = p.z + (e ? dz : 0); let tope = null, sube = 0;
      choques(nx - r, nz - r, nx + r, nz + r, B => { if (B.y0 < p.y + h && B.y1 > p.y + .02) { if (B.y1 <= p.y + esc && B.t !== 'puerta' && B.t !== 'vent') sube = Math.max(sube, B.y1); else if (B.g) { fo = true; return; } else { if (B.x1 > p.x - r + .001 && B.x0 < p.x + r - .001 && B.z1 > p.z - r + .001 && B.z0 < p.z + r - .001) { // ya dentro: permitir salir
        const cx = (B.x0 + B.x1) / 2, cz = (B.z0 + B.z1) / 2; if (e ? Math.abs(nz - cz) > Math.abs(p.z - cz) : Math.abs(nx - cx) > Math.abs(p.x - cx)) return; } tope = B; return true; } } });
      if (tope) { ch |= 1 << e; mover.con = tope; continue; }
      if (sube && ocupado(nx, nz, sube + .02, sube + h, r * .9)) { ch |= 1 << e; continue; }
      const s0 = suelo(p.x, p.z), s1 = suelo(nx, nz); if (p.y < s0 + .3 && s1 - s0 > .62 * Math.hypot(e ? 0 : dx, e ? dz : 0) * 2 + .16) { ch |= 1 << e; continue; }
      p.x = nx; p.z = nz; if (sube > p.y) p.y = sube;
    }
    if (fo) ch |= despega(p, X0, Z0, dx, dz, r, h, esc);
  }
  _sil = 0; return ch;
}
// Saca al cuerpo de las formas en las que entró. Si eso lo mete en un muro, se queda donde estaba
function despega(p, X0, Z0, dx, dz, r, h, esc) {
  const y0 = p.y + esc, y1 = p.y + h, hondo = (x, z) => { let m = 0; choques(x - r, z - r, x + r, z + r, B => { if (B.g && B.y0 < y1 && B.y1 > y0 && Forma.circulo(B, x, z, r) && Forma.s.d > m) { m = Forma.s.d; _dp.x = Forma.s.x; _dp.z = Forma.s.z; _dp.c = B; } }); return m; }, x1 = p.x, z1 = p.z, d1 = hondo(x1, z1); if (d1 < .001) return 0; mover.con = _dp.c;
  for (let k = 0, d = d1; k < 4 && d > .001; k++) { const e = Math.min(d, .35); p.x += _dp.x * e; p.z += _dp.z * e; d = hondo(p.x, p.z); }
  const q = r - .004; if (choques(p.x - q, p.z - q, p.x + q, p.z + q, B => !B.g && B.y0 < y1 && B.y1 > y0 && !(B.x1 > X0 - q && B.x0 < X0 + q && B.z1 > Z0 - q && B.z0 < Z0 + q)) || hondo(p.x, p.z) > .02) { if (d1 < hondo(X0, Z0) - 1e-4) { p.x = x1; p.z = z1; } else { p.x = X0; p.z = Z0; } }
  return (Math.abs(dx) > 1e-5 && (p.x - X0) / dx < .35 ? 1 : 0) | (Math.abs(dz) > 1e-5 && (p.z - Z0) / dz < .35 ? 2 : 0);
}
const _dp = { x: 0, z: 0, c: null };
// Rayo contra cajas y terreno. fil(caja) → true para ignorar
const _rn = { x: 0, y: 0, z: 0 }, _ry = { d: 0, nx: 0, ny: 0, nz: 0, c: null, x: 0, y: 0, z: 0 };
function rayo(ox, oy, oz, dx, dy, dz, max, fil) {
  let t = 0, mj = max, bn = -1, bs = 0, bc = null; const ix = 1 / (dx || 1e-9), iy = 1 / (dy || 1e-9), iz = 1 / (dz || 1e-9);
  let i = Math.floor(ox / 4), j = Math.floor(oz / 4); const si = dx > 0 ? 1 : -1, sj = dz > 0 ? 1 : -1; let tx = ((i + (dx > 0 ? 1 : 0)) * 4 - ox) * ix, tz = ((j + (dz > 0 ? 1 : 0)) * 4 - oz) * iz; const ax = Math.abs(4 * ix), az = Math.abs(4 * iz); if (!dx) tx = 1 / 0; if (!dz) tz = 1 / 0;
  for (let g = 0; g < 400 && t < mj; g++) {
    const cx = i >> 4, cz = j >> 4, s = Sec.m.get(Mundo.k(cx, cz));
    if (s) for (const R of s.rejs) { const l = R.c[(i & 15) + (j & 15) * 16]; if (l) for (let k = 0; k < l.length; k++) { const B = l[k]; if (B.off || (B.sil && !_sil) || (fil && fil(B))) continue; const a = (B.x0 - ox) * ix, b = (B.x1 - ox) * ix, c = (B.y0 - oy) * iy, d = (B.y1 - oy) * iy, e = (B.z0 - oz) * iz, f = (B.z1 - oz) * iz; const n1 = Math.min(a, b), n2 = Math.min(c, d), n3 = Math.min(e, f), n = Math.max(n1, n2, n3), m = Math.min(Math.max(a, b), Math.max(c, d), Math.max(e, f)); if (B.g) { if (n < m && m > 0 && n < mj) { const q = Forma.rayo(B, ox, oy, oz, dx, dy, dz); if (q > 0 && q < mj) { mj = q; bc = B; bn = 3; _rn.x = Forma.s.x; _rn.y = Forma.s.d; _rn.z = Forma.s.z; } } continue; } if (n < m && n > 0 && n < mj) { mj = n; bc = B; bn = n === n1 ? 0 : n === n2 ? 1 : 2; bs = bn === 0 ? -si : bn === 1 ? (dy > 0 ? -1 : 1) : -sj; } } }
    if (tx < tz) { t = tx; tx += ax; i += si; } else { t = tz; tz += az; j += sj; }
  }
  _ry.nx = bn === 0 ? bs : bn === 3 ? _rn.x : 0; _ry.ny = bn === 1 ? bs : bn === 3 ? _rn.y : 0; _ry.nz = bn === 2 ? bs : bn === 3 ? _rn.z : 0; _ry.c = bc;
  // Terreno
  const pa = 2; let pt = 0; for (let q = pa; q < mj + pa; q += pa) { const u = Math.min(q, mj), y = oy + dy * u; if (y > 200) break; if (y < suelo(ox + dx * u, oz + dz * u)) { let a = pt, b = u; for (let k = 0; k < 7; k++) { const m = (a + b) / 2; if (oy + dy * m < suelo(ox + dx * m, oz + dz * m)) b = m; else a = m; } mj = a; _ry.c = null; const X = ox + dx * a, Z = oz + dz * a, hx = suelo(X - .5, Z) - suelo(X + .5, Z), hz = suelo(X, Z - .5) - suelo(X, Z + .5), l = Math.hypot(hx, 1, hz); _ry.nx = hx / l; _ry.ny = 1 / l; _ry.nz = hz / l; _ry.suelo = true; _ry.d = mj; _ry.x = X; _ry.y = oy + dy * a; _ry.z = Z; return _ry; } pt = u; if (u >= mj) break; }
  _ry.suelo = false; _ry.d = mj; _ry.x = ox + dx * mj; _ry.y = oy + dy * mj; _ry.z = oz + dz * mj; return mj < max ? _ry : null;
}
const vista = (ax, ay, az, bx, by, bz) => { const dx = bx - ax, dy = by - ay, dz = bz - az, d = Math.hypot(dx, dy, dz); return d < .3 || !rayo(ax, ay, az, dx / d, dy / d, dz / d, d - .25, B => B.t === 'vent' && !B.ref.tab); };
