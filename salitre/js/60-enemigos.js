'use strict';
// ───────── Cuerpos con esqueleto animados por código ─────────
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _q1 = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _q3 = new THREE.Quaternion(), _m1 = new THREE.Matrix4(), _e1 = new THREE.Euler();
class Cuerpo {
  constructor(n, tinte = 0) {
    const M = Modelos.t[n]; this.n = n; if (!M.prep) Cuerpo.preparar(M);
    const TI = [[1, 1, 1], [.78, .74, .68], [.95, .8, .68], [.72, .8, .7]]; M.mats = M.mats || [];
    if (!M.mats[tinte]) { const m = M.mat.clone(); lucir(m, ...(BRILLOS[n] || [.12, 14, 1])); m.color.setRGB(...TI[tinte]); M.mats[tinte] = m; }
    this.M = M; this.b = M.h.map((j, i) => { const b = new THREE.Bone(); b.position.copy(M.prep.p[i]); b.quaternion.copy(M.prep.l[i]); b.scale.copy(M.prep.s[i]); return b; });
    M.h.forEach((j, i) => { if (j.p >= 0) this.b[j.p].add(this.b[i]); });
    const m = this.m = new THREE.SkinnedMesh(M.g, M.mats[tinte]); m.M_ = M; m.add(this.b[0]); m.bind(new THREE.Skeleton(this.b, M.prep.inv), new THREE.Matrix4());
    m.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, M.mx[1] * .5, 0), M.mx[1] * .95); m.castShadow = true; m.receiveShadow = true; m.rotation.order = 'YXZ';
    this.o = this.b.map(b => b.quaternion.clone()); this.tor = new THREE.Quaternion(); this.acc = new THREE.Quaternion(); this.cad = new THREE.Quaternion(); this.hp = new THREE.Vector3(); this.nueva = true;
  }
  static preparar(M) {
    const W = M.h.map(j => new THREE.Matrix4().fromArray(j.m)), pr = M.prep = { p: [], l: [], s: [], w: [], wi: [], d: [], L: [], pos: [], ix: {}, inv: M.h.map(j => new THREE.Matrix4().fromArray(j.b)) };
    M.h.forEach((j, i) => { const L = j.p >= 0 ? W[j.p].clone().invert().multiply(W[i]) : W[i].clone(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); L.decompose(p, q, s); pr.p.push(p); pr.l.push(q); pr.s.push(s); const wq = new THREE.Quaternion(); W[i].decompose(new THREE.Vector3(), wq, new THREE.Vector3()); pr.w.push(wq); pr.wi.push(wq.clone().invert()); pr.pos.push(new THREE.Vector3().setFromMatrixPosition(W[i])); pr.ix[j.n] = i; });
    M.h.forEach((j, i) => { const h = M.h.findIndex(k => k.p === i), a = pr.pos[i], b = h >= 0 ? pr.pos[h] : a.clone().add(new THREE.Vector3(0, -1, 0)), v = b.clone().sub(a); pr.L.push(v.length()); pr.d.push(v.normalize()); });
    const X = pr.ix; pr.pata = pr.L[X.LeftUpLeg] + pr.L[X.LeftLeg]; pr.pierna = M.h.map(j => /Leg|Foot|Toe/.test(j.n));
  }
  // R es un giro en ejes del modelo relativo al padre. Se guarda como meta y la pose real la alcanza con suavizado
  _pon(i, R) { const p = this.M.prep; this.o[i].copy(p.l[i]).multiply(p.wi[i]).multiply(R).multiply(p.w[i]); }
  giro(n, x, y = 0, z = 0) { const i = this.M.prep.ix[n]; if (i === undefined) return; _q1.setFromEuler(_e1.set(x, y, z, 'XYZ')); this._pon(i, _q1); return _q1; }
  // Cadera: desplazamiento y giro. Todo lo demás cuelga de ella
  cadera(x, y, z, rx, ry, rz) { this.hp.set(x, y, z); this.cad.setFromEuler(_e1.set(rx, ry, rz, 'XYZ')); this._pon(0, this.cad); }
  torso(x, y = 0, z = 0) { this.tor.setFromEuler(_e1.set(x, y, z, 'XYZ')); _q1.copy(this.cad).invert().multiply(this.tor); this._pon(this.M.prep.ix.Spine02, _q1); }
  cabeza(x, y = 0, z = 0) { _q1.setFromEuler(_e1.set(x, y, z, 'XYZ')); _q3.copy(this.tor).invert().multiply(_q1); this._pon(this.M.prep.ix.Head, _q3); }
  // Posición de una articulación colgada de la cadera o del torso, en espacio del modelo
  sale(i, v, tor) { const p = this.M.prep; if (tor) { const s = p.ix.Spine02; v.copy(p.pos[i]).sub(p.pos[s]).applyQuaternion(this.tor); _v3.copy(p.pos[s]).sub(p.pos[0]).applyQuaternion(this.cad); return v.add(_v3).add(p.pos[0]).add(this.hp); } return v.copy(p.pos[i]).sub(p.pos[0]).applyQuaternion(this.cad).add(p.pos[0]).add(this.hp); }
  brazo(l, ax, ay, az, bx, by, bz) {
    const p = this.M.prep, i = p.ix[l + 'Arm'], j = p.ix[l + 'ForeArm']; if (i === undefined) return;
    _v1.set(ax, ay, az).normalize().applyQuaternion(_q2.copy(this.tor).invert()); _q1.setFromUnitVectors(p.d[i], _v1); this._pon(i, _q1); this.acc.copy(this.tor).multiply(_q1);
    _v1.set(bx, by, bz).normalize().applyQuaternion(_q2.copy(this.acc).invert()); _q1.setFromUnitVectors(p.d[j], _v1); this._pon(j, _q1);
  }
  // Cinemática inversa de dos huesos hacia un punto del modelo; (px,py,pz) indica hacia dónde dobla
  ik(i, j, base, tor, tx, ty, tz, px, py, pz) {
    const p = this.M.prep, A = p.L[i], B = p.L[j], O = this.sale(i, _ka, tor), N = _kb.set(tx, ty, tz).sub(O); let d = N.length() || .001; N.multiplyScalar(1 / d); d = lim(d, Math.abs(A - B) + .02, (A + B) * .998);
    const Q = _kc.set(px, py, pz); Q.addScaledVector(N, -Q.dot(N)).normalize(); const c = lim((A * A + d * d - B * B) / (2 * A * d), -1, 1), s = Math.sqrt(1 - c * c), u = _kd.copy(N).multiplyScalar(c).addScaledVector(Q, s), w = _ke.copy(N).multiplyScalar(d).addScaledVector(u, -A).normalize();
    _q1.setFromUnitVectors(p.d[i], _v1.copy(u).applyQuaternion(_q2.copy(base).invert())); this._pon(i, _q1); this.acc.copy(base).multiply(_q1); _q1.setFromUnitVectors(p.d[j], _v1.copy(w).applyQuaternion(_q2.copy(this.acc).invert())); this._pon(j, _q1); this.acc.multiply(_q1); return this.acc;
  }
  mano(l, x, y, z, cx, cy, cz) { const X = this.M.prep.ix; this.ik(X[l + 'Arm'], X[l + 'ForeArm'], this.tor, 1, x, y, z, cx, cy, cz); }
  // Pie plantado: posición del tobillo, inclinación y giro de la punta
  pie(l, x, y, z, inc, gi) { const X = this.M.prep.ix, a = this.ik(X[l + 'UpLeg'], X[l + 'Leg'], this.cad, 0, x, y, z, (l === 'Left' ? .16 : -.16) + Math.sin(gi) * .5, 0, 1); const f = X[l + 'Foot']; _q1.setFromEuler(_e1.set(inc, gi, 0, 'YXZ')); _e1.order = 'XYZ'; this._pon(f, _q3.copy(a).invert().multiply(_q1)); }
  /* Ciclo de marcha: cada pie apoya y se queda quieto en el suelo mientras el cuerpo avanza; luego vuela al siguiente
     apoyo. La zancada sale de la velocidad real, así que no patina ni al correr, ni de lado, ni en reversa. */
  marcha(e, dt, o) {
    const p = this.M.prep, X = p.ix, P0 = p.pata, k = P0 / .8, es = this.m.scale.x, s = Math.sin(e.a), c = Math.cos(e.a), vF = (e.vx * s + e.vz * c) / es, vL = (e.vx * c - e.vz * s) / es, v = Math.hypot(vF, vL), cr = o.agacha || 0;
    const am = e.am = mez(e.am || 0, v > .12 ? 1 : 0, Math.min(1, dt * 9)); if (v > .12) { e.uz = mez(e.uz ?? 1, vF / v, Math.min(1, dt * 12)); e.ux = mez(e.ux ?? 0, vL / v, Math.min(1, dt * 12)); }
    const co = suave(2.2, 3.8, v / Math.sqrt(k)), fr = lim((.70 + .235 * v / k), .70, 1.95) / Math.sqrt(k), du = mez(.62, .36, co), H = Math.min(P0 * .6, v * du / fr * .5); e.cic = ((e.cic || 0) + dt * fr * am) % 1; const f = e.cic, T2 = Math.PI * 2;
    const q = mez(-Math.cos((f * 2 - du) * T2) * -.016, Math.cos((f * 2 - du) * T2) * -.042, co) * am * k, ba = -(.018 + co * .045 + cr * .33 + (o.baja || 0)) * k, sw = Math.cos((f - du / 2) * T2) * mez(.03, .015, co) * am * k; this.hy = mez(this.hy ?? ba, ba, Math.min(1, dt * 11));
    this.cadera(sw + (o.x || 0), this.hy + q, (o.z || 0), (o.rx || 0) + cr * .12, -Math.cos(f * T2) * .16 * am * (e.uz ?? 1), Math.cos((f - du / 2) * T2) * .045 * am); this.cad2 = Math.cos(f * T2) * am; this.co = co;
    for (const [l, d, sg] of _PATAS) {
      const r = p.pos[X[l + 'Foot']], g = (f + d) % 1; let z, y = 0, inc; if (g < du) { const t = g / du; z = H * (1 - 2 * t); inc = suave(.62, 1, t) * .62 - (1 - suave(0, .16, t)) * .22 * (1 - co); y = suave(.62, 1, t) * .06 * k; } else { const t = (g - du) / (1 - du), w = t * t * (3 - 2 * t); z = -H + 2 * H * w; y = (Math.sin(t * Math.PI) * mez(.07, .25, co) + (1 - t) * .06) * k; inc = mez(.7 + co * .5, -.24, suave(.1, .85, t)); }
      const ab = cr * .05 * sg, ad = cr * .14 * (sg > 0 ? 1 : -1); e['p' + l] !== (g < du) && (e['p' + l] = g < du) && am > .5 && o.pisa && o.pisa(v);
      this.pie(l, (r.x * (1 + cr * .5) + ab) * (1 - (o.junta || 0)) + z * am * (e.ux || 0), r.y + y * am, r.z + z * am * (e.uz ?? 1) + ad, inc * am, sg * .1 + lim((e.ux || 0) * am * .35, -.4, .4));
    }
  }
  // La pose alcanza la meta con suavizado exponencial: nunca hay saltos entre estados
  suaviza(dt, kt = 15) { const n = this.nueva, a = n ? 1 : 1 - Math.exp(-dt * kt), b = n ? 1 : 1 - Math.exp(-dt * 34), pi = this.M.prep.pierna; for (let i = 0; i < this.b.length; i++) { if (this.o[i]) this.b[i].quaternion.slerp(this.o[i], pi[i] || !i ? b : a); } const p0 = this.M.prep.pos[0]; _v1.copy(p0).add(this.hp); n ? this.b[0].position.copy(_v1) : this.b[0].position.lerp(_v1, b); this.nueva = false; }
  hueso(n, v) { return v.setFromMatrixPosition(this.b[this.M.prep.ix[n]].matrixWorld); }
}
const _ka = new THREE.Vector3(), _kb = new THREE.Vector3(), _kc = new THREE.Vector3(), _kd = new THREE.Vector3(), _ke = new THREE.Vector3(), _PATAS = [['Left', 0, 1], ['Right', .5, -1]];

// ───────── Cuerpo caído: partículas con longitud fija (Verlet), choca con piso y muros ─────────
const TRN = ['Hips', 'neck', 'head_end', 'LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftHand', 'RightHand', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'LeftFoot', 'RightFoot'], TRR = [.12, .09, .09, .09, .09, .05, .05, .045, .045, .11, .11, .065, .065, .06, .06],
  TRL = [[0, 1], [0, 3], [0, 4], [1, 3], [1, 4], [3, 4], [3, 5], [5, 7], [4, 6], [6, 8], [0, 9], [0, 10], [9, 10], [9, 11], [11, 13], [10, 12], [12, 14], [1, 9], [1, 10], [3, 9], [4, 10], [3, 10], [4, 9], [1, 2]], TRM = [[3, 7, .45], [4, 8, .45], [9, 13, .5], [10, 14, .5], [11, 12, .1], [13, 14, .1], [2, 3, .9], [2, 4, .9], [2, 0, .82], [11, 1, .55], [12, 1, .55], [7, 0, .22], [8, 0, .22]];
// Radio con que cada parte choca de lado (cuenta mano y punta del pie, no solo la articulación) y tramos que no pueden atravesar una esquina
const TRW = [.16, .13, .13, .12, .12, .07, .07, .13, .13, .13, .13, .09, .09, .15, .15], TRS = [[0, 1], [1, 2], [3, 5], [5, 7], [4, 6], [6, 8], [9, 11], [11, 13], [10, 12], [12, 14]];
/* Saca un punto de una caja. Entre los dos lados de un muro, siempre gana el lado donde está la cadera (rx,rz):
   así una pierna que quedó del otro lado regresa con su dueño en vez de quedarse atravesada. */
const _fu = { x: 0, z: 0 };
function fuera(B, x, z, r, rx, rz) {
  const a = x - B.x0 + r, b = B.x1 + r - x, c = z - B.z0 + r, d = B.z1 + r - z, A = rx <= B.x0 ? .2 : rx >= B.x1 ? 9 : 1, C = rz <= B.z0 ? .2 : rz >= B.z1 ? 9 : 1, qa = a * A, qb = b * (A === 1 ? 1 : A > 1 ? .2 : 9), qc = c * C, qd = d * (C === 1 ? 1 : C > 1 ? .2 : 9), m = Math.min(qa, qb, qc, qd);
  _fu.x = _fu.z = 0; if (m === qa) _fu.x = -a; else if (m === qb) _fu.x = b; else if (m === qc) _fu.z = -c; else _fu.z = d; return _fu;
}
const esMuro = B => B.t === 'muro' || B.t === 'puerta' || B.t === 'vent' && !(B.ref && B.ref.rota && !B.ref.tab), noMuro = B => !esMuro(B);
const TRI = (() => { const w = new Float32Array(15).fill(1); w[0] = .45; w[1] = .55; w[3] = w[4] = .7; w[9] = w[10] = .55; return w; })();
class Trapo {
  constructor(e, o) {
    const c = e.c, p = c.M.prep, es = c.m.scale.x; c.m.updateMatrixWorld(true); this.e = e; this.es = es; const n = TRN.length; this.ix = TRN.map(k => p.ix[k] ?? p.ix.Head); this.x = new Float32Array(n * 3); this.p = new Float32Array(n * 3); this.fl = new Float32Array(n).fill(e.y); this.r = TRR.map(r => r * es * p.pata / .8);
    this.R = this.ix.map(i => p.pos[i]); const D = (a, b) => this.R[a].distanceTo(this.R[b]) * es; this.L = TRL.map(([a, b]) => D(a, b)); this.M = TRM.map(([a, b, k]) => (a === 2 || a === 11 && b === 1 || a === 12 && b === 1 ? D(a, b) : a === 3 || a === 4 ? this.L[a === 3 ? 6 : 8] + this.L[a === 3 ? 7 : 9] : a === 9 || a === 10 ? this.L[13] + this.L[14] : D(9, 10) * 3) * k);
    for (let i = 0; i < n; i++) { _v1.setFromMatrixPosition(c.b[this.ix[i]].matrixWorld); const h = i > 8 ? .55 : 1.05; this.x[i * 3] = _v1.x; this.x[i * 3 + 1] = Math.max(_v1.y, e.y + this.r[i]); this.x[i * 3 + 2] = _v1.z; const vx = e.vx * h, vz = e.vz * h; this.p[i * 3] = _v1.x - vx / 60; this.p[i * 3 + 1] = this.x[i * 3 + 1] - (e.vy || 0) / 60; this.p[i * 3 + 2] = _v1.z - vz / 60; }
    this.W = TRW.map(r => r * es * p.pata / .8); this.cj = []; this.ref(e.x, e.z); this.reune(); this.junta(e.y);
    this.t = 0; this.q = 0; this.ac = 0; this.k = .22; const f = lim((o.fz ?? 3.4) * (e.t.jefe ? .4 : 1), 0, 11), dx = o.dx || 0, dz = o.dz || 0; if (o.exp) this.empuja((i, h) => [dx * f * (.7 + h * .5), f * .75 * (.6 + Math.random() * .5), dz * f * (.7 + h * .5)]); else if (o.cab) { this.da(2, dx * f * 1.7, .8, dz * f * 1.7); this.da(1, dx * f * .7, 0, dz * f * .7); this.da(11, dx * -.6, 0, dz * -.6); this.da(12, dx * -.6, 0, dz * -.6); } else { const h = o.y === undefined ? .7 : lim((o.y - e.y) / e.t.h, 0, 1); if (h < .42) { this.da(Math.random() < .5 ? 11 : 12, dx * f, .3, dz * f); this.da(0, dx * f * .4, 0, dz * f * .4); this.da(1, -dx * f * .4, 0, -dz * f * .4); } else { for (const i of [1, 3, 4]) this.da(i, dx * f, .4, dz * f); this.da(Math.random() < .5 ? 3 : 4, dx * f * .8, 0, dz * f * .8); this.da(0, dx * f * .3, 0, dz * f * .3); } }
    const s = (Math.random() - .5) * 1.4; this.da(1, Math.cos(e.a) * s, 0, -Math.sin(e.a) * s); this.da(5, (Math.random() - .5) * 2, 1.2, (Math.random() - .5) * 2); this.da(8, (Math.random() - .5) * 2, .8, (Math.random() - .5) * 2);
  }
  // ── Muros: lista corta de cajas alrededor del cuerpo, para no consultar el mapa quince veces por paso ──
  ref(x, z) { this.rx = x; this.rz = z; }
  reune() { const L = this.cj, x = this.x[0], z = this.x[2], y = this.x[1], r = 1.75 * this.es; L.length = 0; this.jx = x; this.jz = z; this.tj = 0; choques(x - r, z - r, x + r, z + r, B => { if (B.y1 > y - 1.6 && B.y0 < y + 2.2 && !L.includes(B)) L.push(B); }); }
  // Al morir: lo que asomaba por un muro regresa a su lado
  junta(y0) {
    const x = this.x, p = this.p; for (let i = 0; i < 15; i++) { const a = i * 3, dx = x[a] - this.rx, dz = x[a + 2] - this.rz, l = Math.hypot(dx, dz); if (l < .02) continue; let t = 1; for (const B of this.cj) { if (B.off || !esMuro(B) || B.y0 > x[a + 1] + .05 || B.y1 < x[a + 1] - .05) continue; const ix = 1 / (dx || 1e-9), iz = 1 / (dz || 1e-9), u = (B.x0 - this.rx) * ix, v = (B.x1 - this.rx) * ix, w = (B.z0 - this.rz) * iz, q = (B.z1 - this.rz) * iz, n = Math.max(Math.min(u, v), Math.min(w, q)), m = Math.min(Math.max(u, v), Math.max(w, q)); if (n < m && n > 0 && n < t) t = n; }
      if (t < 1) { const k = Math.max(0, t - this.W[i] / l), vx = x[a] - p[a], vz = x[a + 2] - p[a + 2]; x[a] = this.rx + dx * k; x[a + 2] = this.rz + dz * k; p[a] = x[a] - vx; p[a + 2] = x[a + 2] - vz; } }
  }
  // Nada queda dentro de un muro ni con un hueso atravesado. fin: además se frena contra lo que tocó
  muros(fin) {
    const x = this.x, p = this.p, L = this.cj; if (!L.length) return; let ch = 0;
    for (let i = 0; i < 15; i++) { const a = i * 3; for (let k = 0; k < L.length; k++) { const B = L[k], y = x[a + 1]; if (B.off || B.y1 <= y + .22 || B.y0 >= y + this.r[i]) continue; const r = B.t === 'cosa' ? this.W[i] * .6 : this.W[i], X = x[a], Z = x[a + 2]; if (X <= B.x0 - r || X >= B.x1 + r || Z <= B.z0 - r || Z >= B.z1 + r) continue; const f = fuera(B, X, Z, r, this.rx, this.rz); x[a] += f.x; x[a + 2] += f.z; if (fin) { if (f.x) { p[a] = x[a]; p[a + 2] = mez(p[a + 2], x[a + 2], .3); } else { p[a + 2] = x[a + 2]; p[a] = mez(p[a], x[a], .3); } } ch = 1; } }
    for (let q = 0; q < TRS.length; q++) { const a = TRS[q][0] * 3, b = TRS[q][1] * 3, X = (x[a] + x[b]) / 2, Y = (x[a + 1] + x[b + 1]) / 2, Z = (x[a + 2] + x[b + 2]) / 2, r = .05; for (let k = 0; k < L.length; k++) { const B = L[k]; if (B.off || B.t === 'cosa' || B.y1 <= Y + .22 || B.y0 >= Y + r || X <= B.x0 - r || X >= B.x1 + r || Z <= B.z0 - r || Z >= B.z1 + r) continue; const f = fuera(B, X, Z, r, this.rx, this.rz); x[a] += f.x; x[b] += f.x; x[a + 2] += f.z; x[b + 2] += f.z; if (fin) { p[a] = x[a]; p[a + 2] = x[a + 2]; p[b] = x[b]; p[b + 2] = x[b + 2]; } ch = 1; break; } }
    if (fin) { const X = x[0], Z = x[2]; for (const B of L) if (!B.off && B.t !== 'cosa' && B.y1 > x[1] + .22 && B.y0 < x[1] && X > B.x0 && X < B.x1 && Z > B.z0 && Z < B.z1) return ch; this.rx = X; this.rz = Z; } return ch;
  }
  // ¿Quedó algo dentro de un muro o del otro lado? (cuerpos de partidas anteriores, o caídos antes de que cargara el cuarto)
  clavado() {
    this.reune(); const x = this.x, D = (i, m) => { const a = i * 3; for (const B of this.cj) if (!B.off && esMuro(B) && B.y1 > x[a + 1] + .1 && B.y0 < x[a + 1] && x[a] > B.x0 + m && x[a] < B.x1 - m && x[a + 2] > B.z0 + m && x[a + 2] < B.z1 - m) return B; return null; };
    let o = -1; for (const i of [0, 1, 9, 10, 3, 4, 2, 11, 12]) if (!D(i, -.02)) { o = i; break; } if (o < 0) return false; const X = x[o * 3], Z = x[o * 3 + 2]; let mal = 0; for (let i = 0; i < 15; i++) { if (D(i, .015)) { mal = 1; break; } const a = i * 3, dx = x[a] - X, dz = x[a + 2] - Z, l = Math.hypot(dx, dz); if (l < .08) continue; const r = rayo(X, x[a + 1] + .03, Z, dx / l, 0, dz / l, l, noMuro); if (r && r.c) { mal = 1; break; } }
    if (!mal) return false; this.ref(X, Z); this.p.set(x); this.junta(); this.p.set(this.x); return true;
  }
  da(i, x, y, z) { this.p[i * 3] -= x / 60; this.p[i * 3 + 1] -= y / 60; this.p[i * 3 + 2] -= z / 60; }
  empuja(fn) { this.t = Math.min(this.t, .5); this.q = 0; this.dorm = false; for (let i = 0; i < 15; i++) { const v = fn(i, i < 3 ? 1 : i < 9 ? .7 : .3); this.da(i, v[0], v[1], v[2]); } }
  paso(dt) {
    if (this.dorm) return; this.ac = Math.min(this.ac + dt, .05); const x = this.x, p = this.p; let pasos = 0;
    while (this.ac > 0 && pasos++ < 3) {
      this.ac -= 1 / 60; this.t += 1 / 60; let en = 0; const fr = (this.fr = (this.fr || 0) + 1);
      for (let i = 0; i < 15; i++) { const a = i * 3, vx = (x[a] - p[a]) * .988, vy = (x[a + 1] - p[a + 1]) * .992, vz = (x[a + 2] - p[a + 2]) * .988; p[a] = x[a]; p[a + 1] = x[a + 1]; p[a + 2] = x[a + 2]; x[a] += lim(vx, -.25, .25); x[a + 1] += lim(vy - 13 / 3600, -.3, .3); x[a + 2] += lim(vz, -.25, .25); en += vx * vx + vy * vy + vz * vz; }
      for (let it = 0; it < 6; it++) {
        for (let q = 0; q < TRL.length; q++) { const l = TRL[q], a = l[0] * 3, b = l[1] * 3, dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-4, wa = TRI[l[0]], wb = TRI[l[1]], k = (d - this.L[q]) / d / (wa + wb); x[a] += dx * k * wa; x[a + 1] += dy * k * wa; x[a + 2] += dz * k * wa; x[b] -= dx * k * wb; x[b + 1] -= dy * k * wb; x[b + 2] -= dz * k * wb; }
        for (let q = 0; q < TRM.length; q++) { const l = TRM[q], a = l[0] * 3, b = l[1] * 3, dx = x[b] - x[a], dy = x[b + 1] - x[a + 1], dz = x[b + 2] - x[a + 2], d = Math.sqrt(dx * dx + dy * dy + dz * dz) || 1e-4; if (d >= this.M[q]) continue; const k = (d - this.M[q]) / d * .25; x[a] += dx * k; x[a + 1] += dy * k; x[a + 2] += dz * k; x[b] -= dx * k; x[b + 1] -= dy * k; x[b + 2] -= dz * k; }
        for (let i = 0; i < 15; i++) { const y = this.fl[i] + this.r[i]; if (x[i * 3 + 1] < y) x[i * 3 + 1] = y; }
        if (it === 1 || it === 3) this.muros();
      }
      if (++this.tj > 20 || Math.abs(x[0] - this.jx) + Math.abs(x[2] - this.jz) > .4) this.reune(); this.muros(1);
      for (let i = 0; i < 15; i++) {
        const a = i * 3; if ((fr + i) % 3 === 0) this.fl[i] = piso(x[a], x[a + 2], x[a + 1], this.r[i] * .5, .22);
        if (x[a + 1] <= this.fl[i] + this.r[i] + .004) { const g = i === 13 || i === 14 ? .55 : .34; p[a] = mez(p[a], x[a], g); p[a + 2] = mez(p[a + 2], x[a + 2], g); if (i < 2 && !this.pum && p[a + 1] - x[a + 1] > .012) { this.pum = 1; const e = this.e; Son.pon('cuerpo', { x: x[a], y: x[a + 1], z: x[a + 2], al: 28, v: .9 }); Son.pon('caida', { x: x[a], y: x[a + 1], z: x[a + 2], al: 25, v: .45 }); Part.rafaga(x[a], x[a + 1], x[a + 2], 5, 'polvo'); Gore.charco(e, x[a], this.fl[i] + .02, x[a + 2]); } }
      }
      if (en < 2.2e-5 && this.t > .7) { if (++this.q > 22) this.dorm = true; } else this.q = 0; if (this.t > 6) this.dorm = true;
    }
    this.aplica(dt);
  }
  // De partículas a huesos: bases de cadera y pecho, y direcciones para cabeza y miembros
  aplica(dt) {
    const e = this.e, c = e.c, m = c.m, p = c.M.prep, x = this.x, S = Math.sin(-e.a), C = Math.cos(-e.a), es = this.es, hx = x[0], hy = x[1], hz = x[2], pt = (i, v) => { const a = x[i * 3] - hx, b = x[i * 3 + 2] - hz; return v.set((a * C + b * S) / es, (x[i * 3 + 1] - hy) / es, (-a * S + b * C) / es); };
    m.rotation.set(0, e.a, 0); m.position.set(hx, hy - p.pos[0].y * es, hz); e.x = hx; e.z = hz; e.y = Math.max(this.fl[0], hy - 1); c.hp.set(-p.pos[0].x, 0, -p.pos[0].z);
    const base = (l, r, u0, u1, q, rest) => { const g = rest ? (i, v) => v.copy(this.R[i]) : pt; g(l, _ka).sub(g(r, _kb)).normalize(); g(u1, _kb).sub(g(u0, _kc)); _kb.addScaledVector(_ka, -_kb.dot(_ka)).normalize(); _kc.crossVectors(_ka, _kb); _m1.makeBasis(_ka, _kb, _kc); return q.setFromRotationMatrix(_m1); };
    if (!c.M.prep.bh) { p.bh = base(9, 10, 0, 1, new THREE.Quaternion(), 1).clone().invert(); p.bt = base(3, 4, 0, 1, new THREE.Quaternion(), 1).clone().invert(); }
    base(9, 10, 0, 1, c.cad).multiply(p.bh); base(3, 4, 0, 1, c.tor).multiply(p.bt); c._pon(0, c.cad); _q1.copy(c.cad).invert().multiply(c.tor); c._pon(p.ix.Spine02, _q1);
    const dir = (i, a, b, padre, rd) => { pt(b, _ka).sub(pt(a, _kb)).normalize().applyQuaternion(_q2.copy(padre).invert()); _q1.setFromUnitVectors(rd || p.d[i], _ka); c._pon(i, _q1); return c.acc.copy(padre).multiply(_q1); };
    if (!p.dn) p.dn = this.R[2].clone().sub(this.R[1]).normalize(); dir(p.ix.neck, 1, 2, c.tor, p.dn); c.o[p.ix.Head].copy(p.l[p.ix.Head]);
    for (const [l, a, b, d] of [['Left', 3, 5, 7], ['Right', 4, 6, 8]]) { const k = dir(p.ix[l + 'Arm'], a, b, c.tor); dir(p.ix[l + 'ForeArm'], b, d, _q3.copy(k)); } for (const [l, a, b, d] of [['Left', 9, 11, 13], ['Right', 10, 12, 14]]) { const k = dir(p.ix[l + 'UpLeg'], a, b, c.cad); dir(p.ix[l + 'Leg'], b, d, _q3.copy(k)); c.giro(l + 'Foot', .45); }
    this.k = Math.min(1, this.k + dt * 3); for (let i = 0; i < c.b.length; i++) c.b[i].quaternion.slerp(c.o[i], this.k); _v1.copy(p.pos[0]).add(c.hp); c.b[0].position.lerp(_v1, this.k);
  }
}
// Bestias sin esqueleto: el vaivén de patas va en el sombreador
function matBestia(n) {
  const m = Modelos.t[n].mat.clone(), u = { fase: { value: 0 }, amp: { value: 0 }, golpe: { value: 0 } }; m.userData.u = u; m.customProgramCacheKey = () => 'bestia' + n;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = 'uniform float fase,amp,golpe;\n' + s.vertexShader.replace('#include <begin_vertex>', n === 'coyote' ? `vec3 transformed=position; float lx=position.x>0.?1.:-1., lz=position.z>.05?1.:-1.;
      float k=smoothstep(.46,.0,position.y); float sw=sin(fase+(lx*lz>0.?0.:3.14159)); transformed.z+=sw*amp*k*.34; transformed.y+=max(0.,cos(fase+(lx*lz>0.?0.:3.14159)))*amp*k*.16+abs(sin(fase))*amp*.05;
      float cab=smoothstep(.25,.6,position.z); transformed.y+=cab*(sin(fase*.5)*.03-golpe*.12); transformed.z+=cab*golpe*.22; float col=smoothstep(-.35,-.62,position.z); transformed.x+=col*sin(fase*.8)*.1;`
    : `vec3 transformed=position; float side=position.x>0.?1.:-1.; float k=smoothstep(.2,.55,abs(position.x))*step(position.z,.42)*step(position.y,.55); float f=fase+position.z*9.+(side>0.?0.:3.14159); transformed.z+=sin(f)*amp*k*.16; transformed.y+=max(0.,cos(f))*amp*k*.14;
      float c=smoothstep(.28,.9,position.y)*step(position.z,.1); transformed.z+=c*(golpe*1.05+sin(fase*.35)*.04); transformed.y-=c*golpe*.28; transformed.x+=c*sin(fase*.4)*.05; float p=smoothstep(.35,.8,position.z); transformed.z+=p*golpe*.12;`); };
  const pre = m.onBeforeCompile; pre.k = 'bestia' + n; return lucir(m, ...(BRILLOS[n] || [.1, 14, 1]), pre);
}

// ───────── Navegación: campo de flujo alrededor del jugador ─────────
const Nav = {
  N: 100, C: .5, cs: new Map(), cub: Array.from({ length: 48 }, () => []),
  campo(k, x, z, y, sx, sz, piso0, t, vida) { // k clave, (x,z) centro, y nivel, (sx,sz) semilla
    let f = this.cs.get(k); if (f && t - f.t < f.vida) return f; if (!f) { f = { d: new Uint16Array(this.N * this.N), c: new Uint8Array(this.N * this.N) }; this.cs.set(k, f); if (this.cs.size > 14) { let v = null, m = 1e9; for (const [q, g] of this.cs) if (q !== k && g.t < m) { m = g.t; v = q; } this.cs.delete(v); } }
    const N = this.N, C = this.C, X = f.x = Math.floor(x / C) * C - N * C / 2, Z = f.z = Math.floor(z / C) * C - N * C / 2, c = f.c.fill(1), d = f.d.fill(65535); f.t = t; f.vida = vida || (G.rap ? .8 : .42) + Math.random() * .2;
    choques(X, Z, X + N * C, Z + N * C, B => {
      const by = piso0 ? suelo((B.x0 + B.x1) / 2, (B.z0 + B.z1) / 2) : y; if (B.y0 > by + 1.45 || B.y1 < by + .58) return;
      const v = B.t === 'puerta' ? 14 : B.t === 'vent' ? 22 : 0, m = v ? 0 : .24, a = lim(Math.floor((B.x0 - m - X) / C + .35), 0, N), b = lim(Math.ceil((B.x1 + m - X) / C - .35), 0, N), e = lim(Math.floor((B.z0 - m - Z) / C + .35), 0, N), g = lim(Math.ceil((B.z1 + m - Z) / C - .35), 0, N);
      for (let j = e; j < g; j++) for (let i = a; i < b; i++) { const q = i + j * N; if (v) { if (c[q]) c[q] = v; } else c[q] = 0; }
    });
    // Las puertas reabren lo que el grosor del muro tapó: cada hoja deja libre al menos su línea central
    for (let j = Math.floor(Z / CH); j <= Math.floor((Z + N * C) / CH); j++) for (let i = Math.floor(X / CH); i <= Math.floor((X + N * C) / CH); i++) { const Q = Mundo.plan(i, j); if (Q && Q.eds) for (const e of Q.eds) if (e.D && e.x < X + N * C && e.X1 > X && e.z < Z + N * C && e.Z1 > Z) for (const p of e.D.puertas) {
      const B = p.caja; if (!B || Math.abs(p.y - (piso0 ? e.y : y)) > 1) continue; const w = B.x1 - B.x0, h = B.z1 - B.z0, nx = w < h, cx = (B.x0 + B.x1) / 2 - X, cz = (B.z0 + B.z1) / 2 - Z, l = Math.max(0, (nx ? h : w) / 2 - .42), v = B.off || p.rota ? 1 : p.dura === 2 ? 60 : 14;
      for (let u = -l; u <= l + .01; u += Math.max(.25, l)) for (let k = -.3; k <= .31; k += .3) { const a = Math.floor((cx + (nx ? k : u)) / C), b = Math.floor((cz + (nx ? u : k)) / C); if (a < 0 || b < 0 || a >= N || b >= N) continue; const q = a + b * N; if (!c[q] || v > 1 && Math.abs(k) < .1) c[q] = v; }
    } }
    const cu = this.cub; for (const l of cu) l.length = 0; const si = lim(Math.floor((sx - X) / C), 1, N - 2), sj = lim(Math.floor((sz - Z) / C), 1, N - 2);
    for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) { const q = si + i + (sj + j) * N; d[q] = 0; cu[0].push(q); }
    const L = cu.length; let vac = 0;
    for (let w = 0; vac < L; w++) {
      const l = cu[w % L]; if (!l.length) { vac++; continue; } vac = 0;
      for (let h = 0; h < l.length; h++) { const q = l[h]; if (d[q] !== w) continue; const i = q % N, j = q / N | 0; if (i < 1 || j < 1 || i > N - 2 || j > N - 2) continue; for (let u = 0; u < 8; u++) { const di = u < 3 ? u - 1 : u < 5 ? (u - 3) * 2 - 1 : u - 6, dj = u < 3 ? -1 : u < 5 ? 0 : 1, r = q + di + dj * N, k2 = c[r]; if (!k2) continue; if (di && dj && (!c[q + di] || !c[q + dj * N])) continue; const nd = w + (di && dj ? 3 : 2) + (k2 > 1 ? k2 : 0); if (nd < d[r]) { d[r] = nd; cu[nd % L].push(r); } } }
      l.length = 0;
    }
    return f;
  },
  sigue(f, x, z, o) { const N = this.N, C = this.C, i = Math.floor((x - f.x) / C), j = Math.floor((z - f.z) / C); if (i < 1 || j < 1 || i > N - 2 || j > N - 2) return false; const fu = !f.c[i + j * N]; let m = f.d[i + j * N], b = -1; /* pegado a una esquina su celda cuenta como muro: de ahí se sale en diagonal */ for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { if (!u && !v) continue; const q = i + u + (j + v) * N, e = f.d[q]; if (e < m && (!u || !v || fu || (f.c[i + u + j * N] && f.c[i + (j + v) * N]))) { m = e; b = q; } } if (b < 0) return false; o.x = f.x + (b % N + .5) * C; o.z = f.z + ((b / N | 0) + .5) * C; return true; },
  /* Mapa fino de un piso para el Capataz: celdas de 25 cm medidas con su cuerpo real. Busca desde donde está hasta el punto
     alcanzable más cercano a la meta, así nunca se le ocurre cruzar por donde no cabe. */
  // Puertas y arcos de su piso. b: medio claro; c: tan angosto que además mete un hombro
  marcos(e) {
    const E = e.E, f = e.fl, k = E.id + ':' + f; if (e.mar && e.mar.k === k) return e.mar.l; const q = E.D && E.D.pis[f], l = [], ew = E.w + 1, pon = (nx, x, z, v) => { if (v && (v.t === 'puerta' || v.t === 'arco') && !v.ext) l.push({ nx, x: nx ? x : x + v.c, z: nx ? z + v.c : z, b: v.an / 2, c: v.an < 1.7 }); };
    if (q) { for (let j = 0; j < E.d; j++) for (let i = 1; i < E.w; i++) pon(1, E.x + i * 4, E.z + j * 4, q.vx[i + j * ew]); for (let j = 1; j < E.d; j++) for (let i = 0; i < E.w; i++) pon(0, E.x + i * 4, E.z + j * 4, q.vz[i + j * E.w]); }
    e.mar = { k, l }; return l;
  },
  fino(e, X, Z, o) {
    const E = e.E, f = e.fl, C = .25, R = .635, W = Math.round((E.X1 - E.x) / C), H = Math.round((E.Z1 - E.z) / C), n = W * H; let g = e.fin;
    if (!g || g.k !== E.id + ':' + f || J.t - g.tc > 6) {
      if (!g || g.n !== n) g = e.fin = { n, c: new Uint8Array(n), p: new Int32Array(n), q: new Int32Array(n), via: [] }; g.k = E.id + ':' + f; g.tc = J.t; g.t = -9; const y = E.y + f * E.H;
      for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = E.x + (i + .5) * C, z = E.z + (j + .5) * C; g.c[i + j * W] = i < 3 || j < 3 || i > W - 4 || j > H - 4 || choques(x - R, z - R, x + R, z + R, B => B.t !== 'puerta' && B.y0 < y + 2.05 && B.y1 > y + .52) ? 0 : 1; }
      for (const M of this.marcos(e)) if (M.c) for (let v = -5; v <= 5; v++) for (let u = -5; u <= 5; u++) { const i = Math.floor((M.x - E.x) / C) + u, j = Math.floor((M.z - E.z) / C) + v; if (i < 3 || j < 3 || i > W - 4 || j > H - 4) continue; const x = E.x + (i + .5) * C, z = E.z + (j + .5) * C, a = Math.abs(M.nx ? x - M.x : z - M.z), b = Math.abs(M.nx ? z - M.z : x - M.x); if (a <= 1.02 && b <= .126 && !choques(x - .4, z - .4, x + .4, z + .4, B => B.t !== 'puerta' && B.y0 < y + 1.9 && B.y1 > y + .52)) g.c[i + j * W] = 1; }
    }
    const { c, p, q } = g, cx = x => lim(Math.floor((x - E.x) / C), 0, W - 1), cz = z => lim(Math.floor((z - E.z) / C), 0, H - 1);
    if (J.t - g.t > .3 || !g.via.length) {
      g.t = J.t; p.fill(-2); let s = -1, m = 1e9; const i0 = cx(e.x), j0 = cz(e.z); for (let v = -6; v <= 6; v++) for (let u = -6; u <= 6; u++) { const i = i0 + u, j = j0 + v; if (i < 0 || j < 0 || i >= W || j >= H || !c[i + j * W]) continue; const h = Math.hypot(E.x + (i + .5) * C - e.x, E.z + (j + .5) * C - e.z); if (h < m) { m = h; s = i + j * W; } }
      if (s < 0) return false; let a = 0, b = 0, me = s, md = 1e9; p[s] = -1; q[b++] = s;
      while (a < b) { const k = q[a++], i = k % W, j = k / W | 0, h = Math.hypot(E.x + (i + .5) * C - X, E.z + (j + .5) * C - Z); if (h < md) { md = h; me = k; } for (let u = 0; u < 8; u++) { const di = u < 4 ? (u === 0) - (u === 1) : u & 1 ? 1 : -1, dj = u < 4 ? (u === 2) - (u === 3) : u & 2 ? 1 : -1, r = k + di + dj * W; if (i + di < 0 || i + di >= W || j + dj < 0 || j + dj >= H || !c[r] || p[r] !== -2) continue; if (di && dj && (!c[k + di] || !c[k + dj * W])) continue; p[r] = k; q[b++] = r; } }
      g.via.length = 0; for (let k = me; k >= 0; k = p[k]) g.via.push(k); g.via.reverse(); g.falta = md;
    }
    // Apunta a lo más lejano del camino que se alcance en línea recta sin rozar nada
    const V = g.via, P_ = k => [E.x + (k % W + .5) * C, E.z + ((k / W | 0) + .5) * C]; let i0 = 0, m = 1e9; for (let i = 0; i < V.length && i < 24; i++) { const [x, z] = P_(V[i]), h = Math.hypot(x - e.x, z - e.z); if (h < m) { m = h; i0 = i; } }
    let me = Math.min(i0 + (m < .2 ? 1 : 0), V.length - 1); if (m < .3) for (let i = me + 1; i < V.length && i < i0 + 14; i++) { const [x, z] = P_(V[i]), l = Math.hypot(x - e.x, z - e.z), N = Math.ceil(l / .12); let ok = true; for (let k = 1; k < N && ok; k++) ok = !!c[cx(e.x + (x - e.x) * k / N) + cz(e.z + (z - e.z) * k / N) * W]; if (!ok) break; me = i; }
    const r = P_(V[me]); o.x = r[0]; o.z = r[1]; return true;
  },
  nivel(x, y, z) { const E = Sec.edificio(x, z, .1); if (!E) return { E: null, f: 0 }; return { E, f: lim(Math.floor((y - E.y + .7) / E.H), 0, E.pisos) }; },
  // Puntos de paso de la escalera entre f y f+1
  escalera(E, f) { const S = E.D && E.D.esc; if (!S) return null; const x = E.x + S.si * 4, z = E.z + S.sj * 4, xo = S.lado > 0 ? x + 4.7 : x - .7, a = z + .85, b = z + 7.15, xf = f % 2 ? x + 2.95 : x + 1.05, [p, q] = f % 2 ? [b, a] : [a, b]; return [[xo, p], [x + 2, p], [xf, p], [xf, q], [x + 2, q], [xo, q]]; }
};

// ───────── Puertas y ventanas ─────────
const Vanos = {
  romper(p, dx = 0, dz = 0) { if (p.rota) return; p.rota = true; p.ab = 1; p.caja.off = true; mod[p.id] = Object.assign(mod[p.id] || {}, { r: 1, b: 0 }); p.tab = 0; Part.rafaga(p.x, p.y + 1.1, p.z, 18, 'astilla', dx, 0, dz); Part.rafaga(p.x, p.y + 1, p.z, 6, 'polvo'); Son.pon('romper', { x: p.x, y: p.y, z: p.z, al: 50 }); Ent.ruido(p.x, p.z, 22); },
  abrir(p, si) { if (p.rota) return; p.ab = si ? 1 : 0; p.caja.off = !!si; mod[p.id] = Object.assign(mod[p.id] || {}, { a: si ? 1 : 0, u: 1 }); p.cerr = false; Son.pon(si ? 'puerta' : 'portazo', { x: p.x, y: p.y, z: p.z, al: 22, v: .8 }); },
  golpear(p, d, dx, dz) { if (p.tab > 0) { p.tabV = (p.tabV ?? 60) - d; Part.rafaga(p.x, p.y + 1.2, p.z, 4, 'astilla', dx, 0, dz); if (p.tabV <= 0) { p.tab--; p.tabV = 60; mod[p.id] = Object.assign(mod[p.id] || {}, { b: p.tab }); Son.pon('romper', { x: p.x, y: p.y, z: p.z, v: .6 }); } return; } p.vida -= d; Son.pon('g_puerta', { x: p.x, y: p.y, z: p.z, al: 40 }); Part.rafaga(p.x, p.y + 1.2, p.z, 3, 'astilla', dx, 0, dz); p.tiembla = 1; if (p.vida <= 0) this.romper(p, dx, dz); },
  vidrio(v, dx = 0, dz = 0) { if (v.rota) return; v.rota = true; mod[v.id] = Object.assign(mod[v.id] || {}, { r: 1 }); Part.rafaga(v.x, v.y + (v.s + v.al) / 2, v.z, 22, 'vidrio', dx, 0, dz); Son.pon('vidrio', { x: v.x, y: v.y, z: v.z, al: 45 }); Ent.ruido(v.x, v.z, 18); Inst.vid = true; }
};

// ───────── Tipos de enemigo ─────────
const TIPO = {
  seco: { n: 'Seco', mod: ['zombi', 'mesera', 'zombi'], hp: 68, v: 1.2, vc: 4.3, dmg: 9, alc: 1.35, cad: .95, xp: 12, bot: 'seco', r: .3, h: 1.7, ver: 17, oir: 1, emp: 1 },
  soldado: { n: 'Seco de cuartel', mod: ['soldado', 'zombi'], hp: 150, v: 1.2, vc: 3.7, dmg: 14, alc: 1.4, cad: 1.05, xp: 26, bot: 'balas', r: .32, h: 1.8, ver: 19, oir: 1.1, emp: .5, casco: 1 },
  saqueador: { n: 'Saqueador', mod: ['saqueador', 'punk'], hp: 95, v: 1.5, vc: 4.4, dmg: 12, alc: 1.5, cad: .9, xp: 32, bot: 'saqueador', r: .3, h: 1.75, ver: 44, oir: 1.2, emp: .7, hum: 1 },
  bruto: { n: 'El Capataz', mod: ['bruto'], hp: 1500, v: 1.7, vc: 4.2, dmg: 36, alc: 2.5, cad: 1.5, xp: 420, bot: 'bruto', r: .72, h: 2.5, ver: 34, oir: 1.3, emp: .04, jefe: 1 },
  cuervo: { n: 'El Cuervo', mod: ['saqueador'], hp: 950, v: 1.5, vc: 4.6, dmg: 20, alc: 1.6, cad: .9, xp: 600, bot: 'bruto', r: .32, h: 1.8, ver: 60, oir: 1.5, emp: .12, hum: 1, jefe: 1 },
  coyote: { n: 'Coyote', mod: ['coyote'], hp: 42, v: 1.8, vc: 6.9, dmg: 8, alc: 1.35, cad: .8, xp: 11, bot: 'coyote', r: .32, h: .85, ver: 30, oir: 1.5, emp: 1.2, bes: 1 },
  alacran: { n: 'Alacrán gigante', mod: ['alacran'], hp: 190, v: 1.3, vc: 3.9, dmg: 17, alc: 1.9, cad: 1.35, xp: 38, bot: 'alacran', r: .5, h: .7, ver: 20, oir: 1, emp: .25, bes: 1, ven: 1 }
};
const SONI = { cuervo: ['', '', 'saq_dolor', 'saq_muerte'], seco: ['seco_quieto', 'seco_alerta', 'seco_ataque', 'seco_muerte'], soldado: ['seco_quieto', 'seco_alerta', 'seco_ataque', 'seco_muerte'], saqueador: ['', '', 'saq_dolor', 'saq_muerte'], bruto: ['bruto', 'bruto', 'bruto', 'bruto'], coyote: ['', 'coyote_aullido', 'coyote', 'coyote_herido'], alacran: ['alacran', 'alacran', 'alacran', 'alacran_muerte'] };

// Secos, gente y fauna se pelean entre sí; dentro del mismo bando se ayudan
const BANDO = { seco: 1, soldado: 1, bruto: 1, saqueador: 2, cuervo: 2, coyote: 3, alacran: 3 };

const _m4b = new THREE.Matrix4(), _v3b = new THREE.Vector3(), _v3c = new THREE.Vector3();
const Trazas = { l: [], pon(a, b, c, d, e, f, col = 0) { this.l.push([a, b, c, d, e, f, .055, col]); } };

const _bo = { x: 0, y: 0, z: 0 };
const Ent = {
  l: [], cue: [], pro: [], fue: [], pool: {}, n: 0, tDir: 2, tHor: 0, hQ: 0, paz: 99, zo: new Map(), mano: 1, rinas: 0, npc: null, cla: new Map(), fr: 0,
  limpiar() { for (const e of this.l.concat(this.cue)) this.guardar(e); for (const q of this.sue) G.escena.remove(q.m); this.sue.length = 0; this.esq.length = 0; this.l.length = this.cue.length = this.pro.length = this.fue.length = 0; this.cla.clear(); Nav.cs.clear(); this.zo.clear(); this.paz = 0; this.hQ = 0; this.horda = 0; this.hostiles = this.rinas = 0; this.cama = null; },
  guardar(e) { Gore.desviste(e.c); Sangre.suelta(e); G.escena.remove(e.c.m); if (e.arM) e.c.m.remove(e.arM); e.c.nueva = true; e.c.hy = undefined; (this.pool[e.pk] || (this.pool[e.pk] = [])).push(e.c); },
  sacar(ti, x, y, z, o = {}) {
    const t = TIPO[ti], ms = t.mod.filter(m => Modelos.t[m]); const mo = o.mod || ms[Math.random() * ms.length | 0]; if (!mo) return null; const tin = o.tin ?? (t.jefe ? (ti === 'cuervo' ? 1 : 0) : Math.random() * (t.hum ? 2 : 4) | 0), pk = mo + tin; let c = (this.pool[pk] || []).pop();
    if (!c) { if (t.bes) { const m = matBestia(mo); c = { m: new THREE.Mesh(Modelos.t[mo].g, m), u: m.userData.u }; c.m.castShadow = c.m.receiveShadow = true; c.m.rotation.order = 'YXZ'; } else c = new Cuerpo(mo, tin); }
    c.m.scale.setScalar(o.esc || (t.jefe ? (ti === 'cuervo' ? 1.1 : .95) : .95 + Math.random() * .12)); c.m.rotation.set(0, 0, 0); G.escena.add(c.m); const f = 1 + Math.min(P.nivel - 1, 19) * .045 + Math.max(0, P.nivel - 20) * .012;
    const e = Object.assign({ ti, t, c, pk, id: ++this.n, d: Math.hypot(x - P.x, z - P.z), dy: 0, x, y, z, vy: 0, a: Math.random() * TAU, hp: t.hp * f * (o.hp || 1), max: t.hp * f * (o.hp || 1), est: 'quieto', f: Math.random() * 9, vel: 0, tA: 0, tG: 0, tV: Math.random(), tS: 2 + Math.random() * 7, vx: 0, vz: 0, dx: 0, dz: 0, atu: 0, gol: 0, ax: x, az: z, lado: Math.random() < .5 ? 1 : -1, sem: Math.random(), corre: Math.random() < (Cielo.noche > .5 ? .75 : .4), vm: .85 + Math.random() * .3, vl: .55 + Math.random() * .75 }, o); if (o.esc && typeof o.esc === 'number') delete e.esc;
    if (t.hum) { const L = P.nivel < 4 ? ['m1911', 'glock', 'r870', 'uzi', 'w94'] : P.nivel < 9 ? ['uzi', 'r870', 'ak', 'mp5', 'w94', 'm29'] : ['ak', 'm4', 'mp5', 'r700', 'r870', 'm60']; e.arma = o.arma || L[Math.random() * L.length | 0]; const M = Modelos.t[e.arma]; e.arM = new THREE.Mesh(M.g, M.mat); e.arM.castShadow = true; e.c.m.add(e.arM); e.bal = AR[e.arma].cap; e.tR = 0; e.gra = e.gra ?? (Math.random() < .3 + P.nivel * .02 ? 1 : 0) + (t.jefe ? 3 : 0); e.lan = 0; e.rec = 0; }
    this.l.push(e); if (e.clave) this.cla.set(e.clave, (this.cla.get(e.clave) || 0) + 1); this.pose(e, .016); return e;
  },
  /* ¿Se puede retirar a este enemigo? Quien sale de su casa deja de depender de ella: antes, al alejarte, la casa se descargaba
     y se llevaba también a los que ya estaban en la calle, aunque los tuvieras enfrente. A nadie se le retira mientras lo ves. */
  sobra(e, d, dt) {
    if (e.t.jefe) return d > 190 || !!e.piso && !Sec.pisos.has(e.piso) && (e.est === 'quieto' || Math.abs(e.y - (Sec.edificio(e.x, e.z) || e).y) > 1);
    if (e.piso || e.casa) { const E = Sec.edificio(e.x, e.z, .35), id = E && E.id; if (id !== (e.casa || e.piso.split(':')[0])) { e.piso = null; e.casa = undefined; e.ax = e.x; e.az = e.z; } else if (e.piso && !Sec.pisos.has(e.piso) && (e.est === 'quieto' || Math.abs(e.y - E.y) > 1)) return true; }
    if (d < 118) return false; if (d > 240) return true; if ((e.tLe = (e.tLe || 0) - dt) > 0) return false; e.tLe = .5; const s = -Math.sin(P.ry), c = -Math.cos(P.ry); return !(((e.x - P.x) * s + (e.z - P.z) * c) / (d || 1) > .5 && vista(P.x, P.y + P.ojo, P.z, e.x, e.y + e.t.h * .8, e.z));
  },
  quitar(e, i) { e.ido = 1; const z = e.zk && this.zo.get(e.zk); if (z) z.n++; if (e.clave) { const n = this.cla.get(e.clave) - 1; n > 0 ? this.cla.set(e.clave, n) : this.cla.delete(e.clave); } this.guardar(e); this.l.splice(i, 1); },

  // ── Aparición ligada a pisos y lugares ──
  /* Quién ocupa cada edificio. Se decide una vez por edificio y casi siempre es nadie: más o menos una de cada tres casas trae a alguien.
     Devuelve null si el edificio usa su población de siempre (radio, cuartel, mina, búnker y todo el prólogo). */
  inquilinos(e) {
    const M = Mision.e, pro = M.d && M.d.prologo; if (!M.hechas.prologo || M.act === 'prologo' || /^(radio|cuartel|bunker|mina)$/.test(e.uso)) return null;
    if (e.id === this.cama || (J.ini && e.id === J.ini.ed) || (pro && e.id === pro.re)) return []; // donde duermes no hay nadie
    const r = Azar(hash(e.sem, 4711, 3)), v = r.ran(0, 1), mi = M.act && M.d && M.d[M.act], ob = !!mi && mi.ed === e.id, casa = e.uso === 'casa' || e.uso === 'motel', gr = e.w * e.d >= 20 || e.pisos > 2 || /^(hotel|deptos|hospital|oficina|banco|casino|cine|policia|bodega)$/.test(e.uso);
    const alto = Math.min(e.pisos, 3), f0 = r.si(.65) ? 0 : r.ent(0, alto - 1), L = [], pon = (ti, n, f) => { for (let i = 0; i < n; i++) L.push({ ti, f }); };
    if (ob || v < (casa || !gr ? .14 : .24)) { const n = (gr || ob ? 3 : 2) + (P.nivel >= 8 ? 1 : 0); pon('saqueador', n - 1, ob ? 0 : f0); pon('saqueador', 1, alto > 1 ? (ob ? 1 : f0 ? f0 - 1 : 1) : 0); return L; }
    if (gr) return null; if (v < (casa ? .29 : .36)) pon('seco', 1 + (r.si(.45) ? 1 : 0) + (e.w * e.d >= 12 && r.si(.4) ? 1 : 0), f0); else if (v < (casa ? .34 : .39)) r.si(.55) ? pon('alacran', 1, 0) : pon('coyote', 2, 0);
    return L;
  },
  // Cargó un cuarto con alguien parado donde va un muro o un mueble: se recorre al hueco libre más cercano
  acomoda(e, f) {
    const y0 = e.y + f * e.H; for (const w of this.l) { if (w.rem !== undefined || w.t.jefe || w.x < e.x || w.x > e.X1 || w.z < e.z || w.z > e.Z1 || Math.abs(w.y - y0) > 1.2 || !choques(w.x - .1, w.z - .1, w.x + .1, w.z + .1, B => B.y0 < w.y + 1.5 && B.y1 > w.y + .5)) continue;
      B: for (let r = .3; r < 3.4; r += .3) for (let k = 0; k < 12; k++) { const x = w.x + Math.cos(k * .5236) * r, z = w.z + Math.sin(k * .5236) * r; if (x > e.x + .4 && x < e.X1 - .4 && z > e.z + .4 && z < e.Z1 - .4 && !ocupado(x, z, w.y + .3, w.y + 1.6, w.t.r)) { w.x = w.ax = x; w.z = w.az = z; w.ruta = null; break B; } } }
  },
  pisoListo(p) {
    const e = p.e, f = p.f, k = e.id + ':' + f, k0 = k; this.acomoda(e, f); if (Mision.limpio(e.id) || Vec.seguro(e)) return; const m = mod['n:' + k]; let mu = this.cla.get(k) || 0; if (m) { if (J.dia - m.d >= 3) delete mod['n:' + k]; else mu += m.m; } // los muertos y los que siguen vivos afuera ya están contados
    if (J.t0 < 4 && Sec.edificio(P.x, P.z, .5) === e) this.cama = e.id; const I = this.inquilinos(e);
    if (I) {
      let i = 0; for (const q of I) if (q.f === f && i++ >= mu && this.l.length < 24) for (let k = 0, R = e.D.pis[f].R; k < 14; k++) {
        const c = suerte.de(suerte.de(R).cel), x = e.x + c[0] * 4 + suerte.ran(.8, 3.2), z = e.z + c[1] * 4 + suerte.ran(.8, 3.2), y = e.y + f * e.H; if (Math.hypot(x - P.x, z - P.z) < 6 && Math.abs(P.y - y) < 2 || ocupado(x, z, y + .3, y + 1.6, .34)) continue;
        this.sacar(q.ti, x, y, z, { clave: k0, piso: k0, casa: e.id }); break;
      }
      return;
    }
    const r = Azar(hash(e.sem, f, 991)), D = { casa: .5, hotel: .75, deptos: .7, hospital: 1.3, oficina: .7, banco: .8, casino: 1, cine: 1.2, policia: 1, radio: 1, bodega: 1, cantina: .7, mina: 1.4, bunker: 1.5, cuartel: .6, mercado: 1 }[e.uso] ?? .55;
    let n = Math.max(0, Math.floor(r.ran(-.6, 1.9) * D * Math.sqrt(e.w * e.d) / 3.6)); const cen = e.principal && e.uso === 'radio'; if (cen) n = f === e.pisos - 1 ? 3 : 3; const R = e.D.pis[f].R;
    for (let i = 0; i < n; i++) { const c = r.de(r.de(R).cel), x = e.x + c[0] * 4 + r.ran(1, 3), z = e.z + c[1] * 4 + r.ran(1, 3); if (i < mu) continue; const y = e.y + f * e.H; if (Math.hypot(x - P.x, z - P.z) < 5 && Math.abs(P.y - y) < 2) continue; if (choques(x - .35, z - .35, x + .35, z + .35, B => B.y0 < y + 1.6 && B.y1 > y + .3)) continue; const jefe = cen && f === e.pisos - 1 && i === 0 && !mod['jefe:' + e.id]; this.sacar(jefe ? 'bruto' : cen || e.uso === 'cuartel' || e.uso === 'bunker' || e.uso === 'policia' && r.si(.4) ? 'soldado' : e.uso === 'mina' && r.si(.4) ? 'alacran' : 'seco', x, y, z, { clave: k, piso: k, rad: jefe ? e.id : 0 }); }
  },
  sectorListo(s) {
    if (s.n) return; if (s.tienda && Modelos.t.ezequiel) this.npcs.set(s.cx + ',' + s.cz, { x: s.tienda[0], y: s.p.ciudad.h + .15, z: s.tienda[2] + 3.1 });
    const L = s.p.lugar; if (!L || L === 'barda' || Vec.hogar(s.cx, s.cz)) return; const k = 'c:' + s.cx + ',' + s.cz; if (this.cla.has(k)) return; let mu = 0; const m = mod['n:' + k]; if (m) { if (J.dia - m.d >= 4) delete mod['n:' + k]; else mu = m.m; }
    const g = { campamento: ['saqueador', 4], reten: ['saqueador', 5], avion: ['saqueador', 3], mina: ['seco', 4], choque: ['seco', 2], motel: ['seco', 4], gasolinera: ['seco', 3], loncheria: ['seco', 3], rancho: ['seco', 2], oasis: ['coyote', 3], antena: ['saqueador', 3], bunker: ['soldado', 3] }[L]; if (!g) return; if (s.cx === 0 && s.cz === 0) return;
    for (let i = mu; i < g[1]; i++) { const a = i * 2.4 + s.cx, d = 6 + i * 2.6; const x = s.cx * CH + 32 + Math.cos(a) * d, z = s.cz * CH + 32 + Math.sin(a) * d; if (ocupado(x, z, suelo(x, z) + .4, suelo(x, z) + 1.6, .4)) continue; if (this.l.length < 26) this.sacar(g[0], x, suelo(x, z), z, { clave: k }); }
  },
  npcs: new Map(),
  ezequiel(dt) { // comerciante: un solo cuerpo en la plaza más cercana
    let b = null, d = 70; for (const [k, n] of this.npcs) { const q = Math.hypot(n.x - P.x, n.z - P.z); if (q < d) { d = q; b = n; } else if (q > 500) this.npcs.delete(k); }
    if (!b) { if (this.npc) this.npc.m.visible = false; return; } if (!this.npc) { this.npc = new Cuerpo('ezequiel'); G.escena.add(this.npc.m); } const c = this.npc, t = J.t; c.m.visible = true; c.m.position.set(b.x, b.y, b.z); c.m.rotation.y = Math.PI + lim(difAng(Math.PI, Math.atan2(P.x - b.x, P.z - b.z)), -.7, .7) * (d < 12 ? 1 : 0); const Z = this.npcE || (this.npcE = { vx: 0, vz: 0, a: 0 }); c.marcha(Z, dt, { rz: 0 }); c.torso(.05 + Math.sin(t * 1.3) * .02, Math.sin(t * .5) * .06); c.cabeza(.05 + Math.sin(t * .7) * .05, Math.sin(t * .43) * .15); c.brazo('Left', .35, -1, .1, .1, -.5, .8); c.brazo('Right', -.35, -1, .1, -.1, -.35 + Math.sin(t * 1.1) * .1, .8); c.suaviza(dt);
  },

  /* Población finita. Cada zona de 192 m trae un cupo que se agota al matarlos y vuelve despacio (uno cada 40 s de calma).
     Mientras te persiguen no nace nadie, y al terminar una pelea hay un respiro. Disparar atrae a los que ya existen: no crea más. */
  zona(ci, no, pro) {
    const k = Math.floor(P.x / 192) + ',' + Math.floor(P.z / 192); let z = this.zo.get(k); const m = pro ? 3 : ci ? (ci.capital ? 16 : 8) + (no ? 4 : 0) : no ? 6 : 4;
    if (!z) this.zo.set(k, z = { k, n: m, t: J.t }); if (!pro && J.t - z.t > 40) { z.t = J.t; if (z.n < m) z.n++; } return z;
  },
  director(dt) {
    this.paz = this.hostiles > 0 ? 0 : this.paz + dt; this.tDir -= dt; if (this.tDir > 0) return; this.tDir = 1.1; const hor = this.horda > 0, E = Mision.e, pro = E.act === 'prologo';
    const ci = Mundo.ciudadEn(Math.floor(P.x / CH), Math.floor(P.z / CH)), no = Cielo.noche > .5; let am = 0; for (const e of this.l) if (!e.clave) am++;
    if (this.l.length >= 27 || !hor && Vec.paz()) return; let z = null; if (hor) { this.tDir = E.act === 'final' ? 6 : 5; if (am >= 12 || (E.act !== 'final' && this.hQ <= 0)) return; }
    else {
      let q = ci ? (ci.capital ? 10 : 5) + (no ? 3 : 0) : (no ? 4 : 2); if (J.t0 < 90) q = Math.min(q, 2); if (E.hechas.m12 && ci === Mundo.ciudades[1]) q = no ? 2 : 1; if (pro) q = E.paso < 3 || E.paso > 9 || E.paso === 6 || E.paso === 7 ? 0 : 1; if (am >= q || this.paz < (pro ? 30 : ci && ci.capital ? 12 : 22)) return;
      z = this.zona(ci, no, pro); if (z.n <= 0) return;
    }
    for (let k = 0; k < 6; k++) {
      const a = Math.random() * TAU, d = 34 + Math.random() * 30, x = P.x + Math.cos(a) * d, z_ = P.z + Math.sin(a) * d; const vi = Math.cos(difAng(P.ry + Math.PI, Math.atan2(x - P.x, z_ - P.z))) > .55; if (Sec.edificio(x, z_, 1) || !Sec.en(x, z_) || Sec.en(x, z_).n) continue; const y = suelo(x, z_); if (Math.abs(y - P.y) > 18 || ocupado(x, z_, y + .4, y + 1.5, .5)) continue; if (vi && d < 55 && vista(P.x, P.y + 1.6, P.z, x, y + 1.4, z_)) continue;
      const r = Math.random(); let ti = 'seco', n = 1; if (hor) { n = E.act === 'final' ? 3 : Math.min(3, this.hQ); ti = r < .15 ? 'soldado' : 'seco'; } else if (pro) ti = 'seco'; else if (ci) { ti = r < .74 ? 'seco' : r < .84 ? 'soldado' : r < .96 ? 'saqueador' : 'alacran'; n = ti === 'saqueador' ? 2 : 1 + (Math.random() * 2 | 0); } else { ti = r < (no ? .3 : .4) ? 'coyote' : r < .62 ? 'alacran' : r < .84 ? 'seco' : 'saqueador'; n = ti === 'coyote' ? 3 : ti === 'alacran' ? 1 : 2; }
      if (z) n = Math.min(n, z.n); for (let i = 0; i < n; i++) { const e = this.sacar(ti, x + (Math.random() - .5) * 3, y, z_ + (Math.random() - .5) * 3); if (!e) break; e.y = suelo(e.x, e.z); if (z) { z.n--; e.zk = z.k; } if (hor) { this.hQ--; e.hor = 1; e.est = 'caza'; e.sabe = 14; e.corre = true; e.uv = { x: P.x, y: P.y, z: P.z }; } else if (Math.random() < .5) { e.est = 'va'; e.dx = P.x + (Math.random() - .5) * 60; e.dz = P.z + (Math.random() - .5) * 60; e.tE = 20; } } return;
    }
  },
  empiezaHorda(t, n) { this.horda = t; this.hQ = n; },
  // Un ruido atrae a los más cercanos, no a todo el mapa. Los muros lo apagan y siempre hay un tope de curiosos.
  ruido(x, z, r, de) {
    const E = Sec.edificio(x, z, .1), pro = Mision.e && Mision.e.act === 'prologo', ci = Mundo.ciudadEn(Math.floor(x / CH), Math.floor(z / CH)); let cu = pro ? 2 : ci && ci.capital ? 6 : 4; const L = [];
    for (const e of this.l) {
      if (e === de || e.manso || e.est === 'rina' || e.rem !== undefined) continue; if (e.casa && e.est !== 'caza' && !(E && E.id === e.casa) && Math.hypot(e.x - x, e.z - z) > 10) continue; if (!e.t.hum && (e.est === 'caza' || e.est === 'va' && e.corre2)) cu--; const d = Math.hypot(e.x - x, e.z - z); if (e.est === 'caza') { if (e.tSin > 1.5 && !e.t.jefe && d < r * .7) e.uv = { x, y: e.y, z }; continue; }
      if (de && BANDO[de.ti] === BANDO[e.ti] && !e.t.hum) continue; const R = r * e.t.oir * ((e.E || null) !== (E || null) ? .55 : 1); if (d < R) L.push([d, R, e]);
    }
    L.sort((a, b) => a[0] - b[0]); for (const [d, R, e] of L) { const ya = e.est === 'va' && e.corre2; if (!ya && ((cu <= 0 && !e.t.hum) || Math.random() > 1.25 - d / R)) continue; if (!ya && !e.t.hum) cu--; e.est = 'va'; e.con = Math.max(e.con || 0, .4); const q = 1.5 + d * .12; e.dx = x + (Math.random() - .5) * q; e.dz = z + (Math.random() - .5) * q; e.tE = 16; e.corre2 = true; }
  },

  // ── Bucle ──
  paso(dt) {
    this.fr++; this.tur = 0; this.nMel = 0; this.sosp = 0; for (const e of this.l) if (!e.t.hum && e.est === 'caza' && Math.hypot(e.x - P.x, e.z - P.z) < 2.4) this.nMel++; Cer.paso(dt); Hab.paso(dt); this.escuadras(dt); this.sueltas(dt); let ve = false; this.director(dt); this.ezequiel(dt); if (this.horda > 0) this.horda -= dt; let hos = 0, rin = 0, jefe = null; const L = this.l;
    for (let i = L.length - 1; i >= 0; i--) {
      const e = L[i]; if (!e) continue; if (e.rem !== undefined) { if (!Eq.titere(e, i, dt)) continue; if (e.est === 'rina' && e.d < 70) rin++; if (e.est === 'caza' && e.d < 38) hos++; if (e.t.jefe && e.est === 'caza') jefe = e; continue; } const dx = P.x - e.x, dz = P.z - e.z, d = e.d = Math.hypot(dx, dz); e.dy = P.y - e.y;
      if (this.sobra(e, d, dt)) { this.quitar(e, i); continue; }
      // En modo rendimiento, los que están lejos y sin pleito piensan un cuadro sí y otro no, con el tiempo completo
      if (G.rap && d > 34 && e.est !== 'caza' && e.est !== 'rina') { e.dtM = (e.dtM || 0) + dt; if ((this.fr + e.id) & 1) continue; this.pensar(e, Math.min(.12, e.dtM)); } else this.pensar(e, dt); e.dtM = 0; if (e.hp <= 0) continue; if (e.est === 'rina' && d < 70) rin++; if (e.est === 'caza' && d < 60) { hos++; if (e.ve) ve = true; } if (e.t.jefe && e.est === 'caza') jefe = e;
      // Fuera de tu vista y sin sombra cerca, la postura se calcula uno de cada cuatro cuadros; lo que piensa y hace, siempre
      if (d > 16 && !Inst.cabe(e.x, e.y + 1, e.z, 3)) { e.dtP = (e.dtP || 0) + dt; if ((this.fr + e.id) % 4) continue; const q = e.dtP; e.dtP = 0; this.pose(e, q); } else { const q = dt + (e.dtP || 0); e.dtP = 0; this.pose(e, q); }
    }
    for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j], x = b.x - a.x, z = b.z - a.z, r = a.t.r + b.t.r + .12, d = x * x + z * z; if (d < r * r && d > 1e-4 && Math.abs(a.y - b.y) < 1) { const q = Math.sqrt(d), k = (r - q) / q * .5 * Math.min(1, dt * 9); if (!a.ruta && a.rem === undefined) mover(a, -x * k, -z * k, a.t.r, 1.4, .4); if (!b.ruta && b.rem === undefined) mover(b, x * k, z * k, b.t.r, 1.4, .4); } }
    this.hostiles = hos; this.rinas = rin; this.jefe = jefe; this.visto = ve;
    for (const c of this.cue) if (c.trp ? !c.trp.dorm : c.cae < 1.4 || c.vy) this.caer(c, dt); Restos.paso(dt);
    this.proyectiles(dt); this.fuegos(dt);
  },
  // Coseno entre la mirada del jugador y la dirección hacia el enemigo
  mirado(e) { const s = -Math.sin(P.ry), c = -Math.cos(P.ry), l = e.d || 1; return ((e.x - P.x) * s + (e.z - P.z) * c) / l; },
  alerta(e, t) { if (e.est === 'caza' || e.manso) return; if (e.est === 'rina') { e.con = 1; e.uv = { x: P.x, y: P.y, z: P.z }; e.sabe = t || 10; return; } e.uv = { x: P.x, y: P.y, z: P.z }; const h = e.t.hum; e.est = 'caza'; e.sabe = t || (e.t.jefe ? 60 : h ? 14 : 10); e.tSin = 0; e.gra0 = J.t; if (e.casa && h) e.tR = Math.max(e.tR || 0, .5 + Math.random() * .4); if (e.d < 45) { this.voz(e, 1); if (h) Math.random() < .6 ? Cer.grita(e, 'v_alerta', 3) : Cer.comenta(e); } },
  // ¿Hay paso libre entre su cuerpo y el tuyo? Ni golpes ni balas atraviesan paredes
  alcanza(e) { return vista(e.x, e.y + Math.min(1.15, e.t.h * .7), e.z, P.x, P.y + P.ojo * .72, P.z); },
  // Punta del cañón: si está pegado a un muro, la bala nace de su lado
  boca(e, alt) { const s = Math.sin(e.a), c = Math.cos(e.a), y = e.y + alt, r = rayo(e.x, y, e.z, s, 0, c, .95, B => B.t === 'vent' && B.ref.rota && !B.ref.tab), k = r ? Math.max(0, Math.min(.85, r.d - .1)) : .85, q = r ? 0 : .1; _bo.x = e.x + s * k - c * q; _bo.y = y; _bo.z = e.z + c * k + s * q; return _bo; },
  percibe(e) { // vista y oído del enemigo
    if (P.muerto || J.fin) return false; const d = Math.hypot(e.d, e.dy); if (e.casa && e.est !== 'caza' && d > 6 && (!P.niv.E || P.niv.E.id !== e.casa)) return false; if (P.auto && d < 45) return true; let v = e.t.ver * (Cielo.noche > .5 && !e.t.bes ? .72 : 1) * (P.aga ? .55 * (1 - hv('sombra') / 100) : 1) * (P.lin ? 1.35 : 1); if (e.est === 'caza') v *= 1.7; else { if (e.t.bes) v *= 1 - hv('coyotero') / 100; if (P.aga && P.vel < .3 && d > 4 && hv('fantasma')) return false; } if (d > v && !(P.bulla > 30 && d < P.bulla * .5 * e.t.oir)) return false; const an = Math.abs(difAng(e.a, Math.atan2(P.x - e.x, P.z - e.z))); if (e.est !== 'caza' && an > 1.25 && d > (P.aga ? 1.4 : 3) && d > P.bulla) return false; return vista(e.x, e.y + e.t.h * (.88 - (e.agS || 0) * .3), e.z, P.x, P.y + P.ojo * .85, P.z) || (d < 1.8 && this.alcanza(e));
  },
  // Los que van oyendo otra cosa: caminan hacia un punto o se quedan viendo, y no te ven mientras no los lastimes
  manso(e, dt) {
    e.est = 'quieto'; e.con = 0; e.ag = 0; e.gol = Math.max(0, e.gol - dt * 2.6); e.tS -= dt; if (e.tS < 0) { e.tS = 6 + Math.random() * 12; if (e.d < 30) this.voz(e, 0, .35); } let vx = 0, vz = 0, mira = e.mq ?? e.a;
    if (e.mx !== undefined && e.mv) { const dx = e.mx - e.x, dz = e.mz - e.z, d = Math.hypot(dx, dz); if (d > 2) { let a = Math.atan2(dx, dz) + Math.sin(J.t * .4 + e.sem * 9) * .16; if ((e.tDe = (e.tDe || 0) - dt) < 0) { e.tDe = .35; const l = (g, q) => !rayo(e.x, e.y + .7, e.z, Math.sin(g), 0, Math.cos(g), q); e.de = l(a, 2.4) ? 0 : l(a + .8, 2.6) ? .8 : l(a - .8, 2.6) ? -.8 : l(a + 1.5, 2) ? 1.5 : -1.5; } a += e.de || 0; vx = Math.sin(a) * e.mv; vz = Math.cos(a) * e.mv; mira = a; } else e.mv = 0; }
    e.a += lim(difAng(e.a, mira), -1, 1) * Math.min(1, dt * 2); return this.mueve(e, dt, vx, vz);
  },
  pensar(e, dt) {
    if (e.manso) return this.manso(e, dt);
    const t = e.t, o = _obj; e.tV -= dt; e.tA -= dt; e.atu -= dt; e.gol = Math.max(0, e.gol - dt * 2.6); if (e.tE) e.tE -= dt; e.ag = 0; e.apu_ = 0; e.sup = Math.max(0, (e.sup || 0) - dt * .45);
    if (e.tV < 0) {
      e.tV = .24 + Math.random() * .1; e.ve = this.percibe(e); const n = Nav.nivel(e.x, e.y, e.z); e.E = n.E; e.fl = n.f;
      if (e.ve) {
        e.uv = { x: P.x, y: P.y, z: P.z, vx: P.vx || 0, vz: P.vz || 0 }; if (e.est !== 'caza') { // la sospecha crece con la cercanía; agachado y de lejos tardan en estar seguros
          const q = lim(e.d / (t.ver || 20), 0, 1); e.con = (e.con || 0) + e.tV * mez(6, .9, q) * (P.aga ? .5 : 1) * (P.vel > 4 ? 1.5 : 1) * (e.casa && t.hum ? .5 : 1); if (e.con > .35 && e.est === 'quieto') { e.a += difAng(e.a, Math.atan2(P.x - e.x, P.z - e.z)) * .4; } if (e.con >= 1) { this.alerta(e); if (e.est === 'caza') for (const w of this.l) if (w !== e && w.est !== 'caza' && w.est !== 'rina' && (w.ti === e.ti || (w.t.hum && t.hum)) && w.casa === e.casa && Math.hypot(w.x - e.x, w.z - e.z) < (t.hum ? 26 : 9)) this.alerta(w, 8); }
        } else e.sabe = t.jefe ? 60 : t.hum ? 14 : 10;
      } else e.con = Math.max(0, (e.con || 0) - .08);
    }
    e.tSin = e.ve ? 0 : (e.tSin || 0) + dt; if (e.con > .15 && e.est !== 'caza' && e.est !== 'rina') this.sosp = Math.max(this.sosp, e.con);
    if (e.est === 'caza') { e.con = 1; e.sabe -= e.ve ? dt : dt / (1 - hv('olvido') / 100); const u = e.uv || (e.uv = { x: P.x, y: P.y, z: P.z }); if (!t.jefe && e.tSin > 1.2 && Math.abs(u.y - e.y) < 1.5 && Math.hypot(u.x - e.x, u.z - e.z) < 1.7) e.sabe = Math.min(e.sabe, .6); if (e.sabe < 0 || P.muerto) this.pierde(e); }
    if (e.est === 'rina') e.sabe = Math.max(0, (e.sabe || 0) - dt); e.tOb = (e.tOb ?? Math.random() * .5) - dt; if (e.tOb < 0) { e.tOb = .4 + Math.random() * .25; this.blanco(e); }
    e.tS -= dt; if (e.tS < 0) { e.tS = 4 + Math.random() * 9; if (e.d < 40 && !(e.sty === 'acecho' && e.est === 'caza')) this.voz(e, e.est === 'caza' ? 2 : 0, e.est === 'caza' ? .7 : .55); if (t.hum) { if (e.est === 'rina') { } else if (e.est !== 'caza') { if (e.d < 22) Dichos.platica(e); } else Cer.comenta(e); } }
    let vx = 0, vz = 0, v = 0, mira = e.a;
    if (e.ruta) { const w = e.ruta[0]; o.x = w[0]; o.z = w[1]; const q = Math.hypot(o.x - e.x, o.z - e.z); if (q < .32) { e.ruta.shift(); e.tru = 0; if (!e.ruta.length) e.ruta = null; } e.tru = (e.tru || 0) + dt; if (e.tru > 3.5) { e.ruta = null; e.tru = 0; } v = t.vc * .62; mira = Math.atan2(o.x - e.x, o.z - e.z); vx = o.x - e.x; vz = o.z - e.z; }
    else if (e.est === 'rina') return this.rina(e, dt);
    else if (e.est === 'caza') {
      const al = Math.hypot(e.d, e.dy), cerca = e.d < t.alc + (P.auto ? 1.1 : 0) && Math.abs(e.dy) < 1.5; mira = Math.atan2(P.x - e.x, P.z - e.z);
      if (t.hum) return this.tirador(e, dt, al);
      if (e.ti === 'bruto' && this.jefatura(e, dt, cerca)) return this.mueve(e, dt, e.cx * 9.5, e.cz * 9.5);
      const mm = this.mirado(e), man = !t.bes && !t.jefe; e.tM = mm > .982 && P.arma && !AR[P.arma.id].cc && e.ve ? Math.min(2, (e.tM || 0) + dt) : Math.max(0, (e.tM || 0) - dt * 1.5);
      if (man && !e.sty) { e.ctx = Cer.ctx(); e.sty = this.horda > 0 ? 'directo' : Cer.elige('seco'); e.d0 = e.d; e.dmin = e.d; e.dm = 0; e.tC = 0; } if (man) { e.tC += dt; e.dmin = Math.min(e.dmin, e.d); }
      if (e.pega !== undefined) { // manotazo: se carga, embiste y pega sólo si sigues ahí
        e.pega -= dt; v = e.pega > .06 && e.d > .95 ? (t.jefe ? 2.5 : 3.6) : e.d > .95 ? .3 : -1.6; vx = P.x - e.x; vz = P.z - e.z; if (e.pega < 0) { e.pega = undefined; if (e.d < t.alc + .35 + (P.auto ? 1.1 : 0) && Math.abs(e.dy) < 1.6 && (P.auto || this.alcanza(e)) && !(P.desl > 0 && Math.random() < .6)) { const q = t.dmg * (.85 + Math.random() * .3); e.dm = (e.dm || 0) + q; P.herir(q, e.x, e.z, t.ven ? 'veneno' : 'golpe'); Son.pon('tajo', { x: e.x, y: e.y + 1, z: e.z, v: .8 }); if (t.jefe) { P.empuja(P.x - e.x, P.z - e.z, 9); Son.pon('explosion', { x: e.x, y: e.y, z: e.z, v: .5, r: .7 }); } } }
      } else if ((cerca || (man && e.d < 2.3 && Math.abs(e.dy) < 1.2 && e.corre)) && (e.ve || e.d < 1)) { if (e.tA < 0 && e.atu < 0) { e.tA = t.cad * (.85 + Math.random() * .3); e.gol = 1; e.pega = .30; this.voz(e, 2); } else if (!cerca) { v = t.vc * .5; vx = P.x - e.x; vz = P.z - e.z; } }
      else {
        let r = t.bes || t.jefe ? 1 : e.corre ? 1 : .55; if (Cielo.noche > .5 && !t.jefe) r *= 1.12; this.rumbo(e, o); vx = o.x - e.x; vz = o.z - e.z; const dir = e.ve && Math.abs(e.dy) < 1.4 && o.x === P.x && o.z === P.z;
        // Ritmo: aprietan cuando recargas, cambias de arma, das la espalda o vas herido
        if (man) { if (P.rec || P.camb || Mec.act) r *= 1.26; if (mm < .3) r *= 1.16; if (P.hp < P.hpMax * .35) r *= 1.1; }
        if (dir && man && e.d > 3.2) {
          const l = e.d, ux = vx / l, uz = vz / l; let s = 0;
          if (e.sty === 'zigzag' || (e.tM > .35 && Cer.p.cab > .3 && e.d < 30)) { s = Math.sin(J.t * (2.3 + e.sem) + e.id * 1.7) > 0 ? 1 : -1; e.zz = mez(e.zz || 0, s * lim((e.d - 2.5) / 7, 0, 1.05), Math.min(1, dt * 7)); s = e.zz; if (e.tM > .5) r *= 1.12; }
          else if (e.sty === 'rodeo') s = e.lado * lim((e.d - 3) / 6, 0, 1.6);
          else if (e.sty === 'acecho') { if (mm > .55 && e.d > 6.5) { r *= .34; e.ag = .8; } else if (mm < .3) r *= 1.2; s = e.lado * .5 * lim((e.d - 4) / 8, 0, 1); }
          else if (e.sty === 'oleada' && !e.ola) { let n = 0; for (const w of this.l) if (w !== e && !w.t.hum && w.est === 'caza' && Math.hypot(w.x - e.x, w.z - e.z) < 13) n++; e.tO = (e.tO || 0) + dt; if (n >= 2 || e.tO > 5.5 || P.rec || e.d < 7 || e.hp < e.max * .7) { e.ola = 1; for (const w of this.l) if (w.sty === 'oleada' && Math.hypot(w.x - e.x, w.z - e.z) < 15) w.ola = 1; this.voz(e, 1); } else if (e.d < 19) { r *= .18; s = e.lado * 2.5; } } else if (e.sty === 'oleada') r *= 1.16;
          vx = ux + uz * s; vz = uz - ux * s;
        } else if (t.bes && e.d > 5 && e.ve) { const s = Math.sin(J.t * 1.3 + e.id * 2) * .7, q = vx; vx += vz * s; vz -= q * s; }
        // No más de tres encima a la vez: los demás rondan y esperan hueco
        if (man && this.nMel >= 3 && e.d < 3.6 && e.d > 1.5 && dir) { const l = e.d, ux = (P.x - e.x) / l, uz = (P.z - e.z) / l, k = e.d < 2.7 ? -.7 : .1; vx = ux * k + uz * e.lado; vz = uz * k - ux * e.lado; r = .5; } else mira = e.d < 7 && dir ? mira : Math.atan2(vx, vz);
        e.rit = mez(e.rit ?? r, r, Math.min(1, dt * 3.5)); v = t.vc * e.vm * e.rit;
      }
    } else if (e.est === 'va') { this.irA(e, e.dx, e.dz, o); vx = o.x - e.x; vz = o.z - e.z; v = e.corre2 ? t.vc * .5 : t.v; mira = Math.atan2(vx, vz); if (t.hum) e.apu_ = .5; if (Math.hypot(e.dx - e.x, e.dz - e.z) < 1.5 || e.tE < 0) { if (e.bus > 0) { e.bus--; const a = Math.random() * TAU, q = 3 + Math.random() * 6; e.dx = e.x + Math.cos(a) * q; e.dz = e.z + Math.sin(a) * q; e.tE = 5; e.corre2 = false; } else { e.est = 'quieto'; e.tE = 3 + Math.random() * 6; e.corre2 = false; } } }
    else if (!(e.tE > 0)) { if (Math.random() < .6 && !e.t.jefe && !e.fijo) { e.est = 'va'; const r = e.piso ? 3 : 11; e.dx = (e.piso ? e.ax : e.x) + (Math.random() - .5) * r * 2; e.dz = (e.piso ? e.az : e.z) + (Math.random() - .5) * r * 2; e.tE = 8; } else { e.tE = 2 + Math.random() * 5; e.gi = e.a + (Math.random() - .5) * 2; } } else if (e.gi !== undefined && e.con < .3) mira = e.gi;
    if (e.atu > 0) v *= .12; const l = Math.hypot(vx, vz) || 1; e.a += lim(difAng(e.a, mira), -dt * 7, dt * 7) * (e.est === 'quieto' ? .3 : 1); this.mueve(e, dt, vx / l * v, vz / l * v);
  },
  // Ir a un punto: en línea recta si está libre; si no, por su propio campo de flujo
  // Te perdieron: van hacia donde ibas, rebuscan un par de puntos y se rinden
  pierde(e) { const u = e.uv || P; e.est = 'va'; e.con = .5; e.sabe = 0; e.dx = u.x + (u.vx || 0) * 1.1 + (Math.random() - .5) * 4; e.dz = u.z + (u.vz || 0) * 1.1 + (Math.random() - .5) * 4; e.tE = 7; e.bus = 2; e.corre2 = false; this.cierra(e); if (e.t.hum) Cer.grita(e, 't_perdi', 20); },
  irA(e, x, z, o) { o.x = x; o.z = z; const dx = x - e.x, dz = z - e.z, d = Math.hypot(dx, dz); if (d < .7) return d; const q = Math.min(d, 5), s = dx / d, c = dz / d, F = B => B.t === 'cosa' || B.t === 'muro' || B.t === 'puerta' ? false : B.t === 'vent' && B.ref.rota; if (!(e.fiJ > J.t) && !rayo(e.x + c * .26, e.y + .65, e.z - s * .26, s, 0, c, q) && !rayo(e.x - c * .26, e.y + .65, e.z + s * .26, s, 0, c, q)) return d; if (d < 60 && this.porPuerta(e, x, z, o)) return d; if (d > 23) return d; if (!(e.fiJ > J.t)) e.fiJ = J.t + 1.3; const f = Nav.campo('r' + e.id + ':' + Math.round(x) + ',' + Math.round(z), (e.x + x) / 2, (e.z + z) / 2, e.y, x, z, !(e.E && e.fl > 0), J.t, 2.6); Nav.sigue(f, e.x, e.z, o); return d; },
  // Entrar o salir de un edificio: se alinea con la puerta exterior que más conviene y la cruza derecho
  porPuerta(e, x, z, o) {
    const T = Sec.edificio(x, z, -.05), E = Sec.edificio(e.x, e.z, -.05); if (T === E || (e.E && e.fl > 0)) return false; const B = E || T; if (!B || !B.D) return false; let m = null, mv = 1e9;
    for (const p of B.D.puertas) { if (!p.ext || p.f || !p.caja) continue; const v = Math.hypot(p.x - e.x, p.z - e.z) + Math.hypot(p.x - x, p.z - z) + (p.rota || p.ab ? 0 : p.tab ? 9 : p.cerr ? 5 : 1) - (e.pm === p ? 3 : 0); if (v < mv) { mv = v; m = p; } } if (!m) return false;
    e.pm = m; const c = m.caja, X = (c.x0 + c.x1) / 2, Z = (c.z0 + c.z1) / 2, nx = c.x1 - c.x0 < c.z1 - c.z0, h = nx ? e.x - X : e.z - Z, l = nx ? e.z - Z : e.x - X, q = Math.sign(h) || 1; if ((m.ab || m.rota) && Math.abs(h) < 2.4 && Math.abs(l) < 2) return false; const k = Math.abs(l) < .3 && Math.abs(h) < 1.9 ? -1.3 * q : 1.15 * q; o.x = X + (nx ? k : 0); o.z = Z + (nx ? 0 : k); if (k * q < 0) return true;
    if (Math.abs(h) < 3.5) for (const w of this.l) if (w !== e && w.pm === m && w.hp > 0 && w.est !== 'quieto' && Math.abs(w.y - e.y) < 1) { const g = Math.hypot(w.x - X, w.z - Z); if (g < 1.9 && (g < Math.hypot(e.x - X, e.z - Z) - .05 || w.id < e.id && g < Math.hypot(e.x - X, e.z - Z) + .05)) { o.x = X + (nx ? 2.3 * q : (e.id % 2 ? .8 : -.8)); o.z = Z + (nx ? (e.id % 2 ? .8 : -.8) : 2.3 * q); break; } } // hacen fila
    const dx = o.x - e.x, dz = o.z - e.z, d = Math.hypot(dx, dz); if (d < 1.2 || d > 23) return true; const s = dx / d, w = dz / d, r = Math.min(d, 5); if (!rayo(e.x + w * .28, e.y + .55, e.z - s * .28, s, 0, w, r) && !rayo(e.x - w * .28, e.y + .55, e.z + s * .28, s, 0, w, r)) return true; const ax = o.x, az = o.z; Nav.sigue(Nav.campo('u' + m.id + (q > 0 ? 1 : 0), ax, az, e.y, ax, az, !E, J.t, 2.6), e.x, e.z, o); return true;
  },
  rumbo(e, o) { // decide hacia dónde caminar: directo, por campo de flujo o por escalera
    const u = e.uv; if (!e.ve && e.tSin > 1.2 && u && !e.t.jefe && Math.abs(u.y - e.y) < 1.5 && !(P.niv.E && P.niv.E === e.E && P.niv.f !== e.fl)) { this.irA(e, u.x, u.z, o); return; }
    const mn = Math.abs(e.dy) < 1.5, gi = e.ti === 'bruto' && e.E; if (gi && !mn) { o.x = e.ax; o.z = e.az; if (Math.hypot(e.ax - e.x, e.az - e.z) > .6) Nav.fino(e, e.ax, e.az, o); return; } // el Capataz no baja: cuida su piso
    o.x = P.x; o.z = P.z; if (mn && e.ve && e.d < 14) { const a = Math.atan2(P.x - e.x, P.z - e.z), s = Math.sin(a), c = Math.cos(a), q = Math.min(e.d, 3), m = gi ? .62 : .25; if (!choques(Math.min(e.x, e.x + s * q) - m, Math.min(e.z, e.z + c * q) - m, Math.max(e.x, e.x + s * q) + m, Math.max(e.z, e.z + c * q) + m, B => B.y0 < e.y + 1.4 && B.y1 > e.y + .5)) return; }
    if (e.d > 24) return; const pn = P.niv, pE = pn.E && pn.f > 0 ? pn.E : null; let k = 'p', y = P.y, sx = P.x, sz = P.z, x = P.x, z = P.z, su = !(pn.E && pn.f > 0), sig = null;
    if (!mn) {
      if (pE && (e.E !== pE || e.fl < pn.f)) { const f = e.E === pE ? e.fl : 0, w = Nav.escalera(pE, f); if (w) { sig = w; y = pE.y + f * pE.H; k = 's' + pE.id + f; su = f === 0; } }
      else if (e.E && e.fl > (e.E === pn.E ? pn.f : 0)) { const w = Nav.escalera(e.E, e.fl - 1); if (w) { sig = w.reverse(); y = e.E.y + e.fl * e.E.H; k = 'b' + e.E.id + e.fl; su = false; } }
      if (sig) { sx = sig[0][0]; sz = sig[0][1]; if (Math.hypot(sx - e.x, sz - e.z) < .95) { e.ruta = sig.slice(1); e.tru = 0; o.x = sig[1][0]; o.z = sig[1][1]; return; } }
    }
    if (gi) { Nav.fino(e, P.x, P.z, o); return; }
    const f = Nav.campo(k, x, z, y, sx, sz, su, J.t); if (!Nav.sigue(f, e.x, e.z, o) && !sig) this.porPuerta(e, P.x, P.z, o);
  },
  // Un marco enfrente: frena, se encoge (ps 0→1), cruza por el centro y del otro lado se endereza
  encoge(e, dt) {
    let M = null, me = 9; if (e.E && !(e.ruta)) for (const q of Nav.marcos(e)) { const dx = e.x - q.x, dz = e.z - q.z, a = q.nx ? dx : dz, b = q.nx ? dz : dx; if (Math.abs(a) > 1.5 || Math.abs(b) > q.b + .3) continue; const v = q.nx ? e.vx : e.vz; if (Math.abs(a) > .8 && v * a > -.05) continue; if (Math.abs(a) < me) { me = Math.abs(a); M = q; M.a_ = a; M.b_ = b; } }
    if (M && !e.mo) e.hl = -(e.hl || 1); e.mo = M; const me_ = M ? 1 : 0; e.ps = lim((e.ps || 0) + (me_ ? 3.4 : -2.4) * dt, 0, 1); e.pc = mez(e.pc || 0, M && M.c ? 1 : 0, Math.min(1, dt * 7)); return M;
  },
  mueve(e, dt, vx, vz) {
    if (e.ti === 'bruto') { const M = this.encoge(e, dt); if (M) { const f = e.ps < .75 && Math.abs(M.a_) < 1.15 ? .25 : .62, l = Math.hypot(vx, vz), k = l > 0 ? Math.min(f, 2.3 / l) : 1; vx *= k; vz *= k; if (M.c && Math.abs(M.a_) < 1.1) { const c = -M.b_ * Math.min(1, dt * 5); mover(e, M.nx ? 0 : c, M.nx ? c : 0, .4, 1.9, .5); } } }
    // Seguro: una velocidad inválida borraría el modelo de la pantalla
    if (!Number.isFinite(vx + vz)) { vx = vz = 0; e.rit = undefined; } if (!Number.isFinite(e.vx + e.vz)) e.vx = e.vz = 0;
    const k = Math.min(1, dt * 9); e.vx += (vx - e.vx) * k; e.vz += (vz - e.vz) * k; e.vel = Math.hypot(e.vx, e.vz); const t = e.t, ox = e.x, oz = e.z; if (e.des > 0) { e.des -= dt; const s = Math.sin(1.25 * e.lado), c = Math.cos(1.25), q = e.vx; e.vx = e.vx * c + e.vz * s; e.vz = e.vz * c - q * s; }
    if (e.brinco > 0) { e.brinco -= dt; e.x += e.bx * dt; e.z += e.bz * dt; e.y += (e.by - e.y) * Math.min(1, dt * 8); return; }
    if (e.vel > .02) {
      if (e.apr > 0) e.apr -= dt; const ch = mover(e, e.vx * dt, e.vz * dt, e.ti === 'bruto' ? (e.mo && e.mo.c && e.ps > .6 && Math.abs(e.mo.a_) < 1.05 && Math.abs(e.mo.b_) < .14 ? .4 : .62) : t.r * (e.apr > 0 ? .55 : 1), e.ti === 'bruto' ? 1.9 : t.h * .85, .5);
      if (ch) { let B = mover.con; if (B && B.t !== 'puerta' && B.t !== 'vent' && e.est !== 'quieto') { const r = t.r + .22; choques(e.x - r, e.z - r, e.x + r, e.z + r, q => { if (q.t === 'puerta' && q.y0 < e.y + 1.2 && q.y1 > e.y + .4) { B = q; return true; } }); } if (B && e.est !== 'quieto') { if (B.t === 'puerta') { const p = B.ref; e.tP = (e.tP || .5) - dt; if (e.tP < 0) { if (t.hum && !p.cerr && !p.tab) { Vanos.abrir(p, 1); e.tP = .3; } else { e.tP = t.jefe ? .5 : .85 + Math.random() * .4; e.gol = 1; Vanos.golpear(p, t.jefe ? 200 : 13, Math.sign(e.vx), Math.sign(e.vz)); } } } else if (B.t === 'vent' && e.est === 'caza' && !t.jefe) { const v = B.ref; e.tP = (e.tP || .4) - dt; if (e.tP < 0) { e.tP = .8; if (v.tab) { e.gol = 1; Vanos.golpear(v, 13, 0, 0); } else if (!v.rota) { e.gol = 1; Vanos.vidrio(v, Math.sign(e.vx), Math.sign(e.vz)); } else { const s = v.eje ? Math.sign(v.x - e.x) : Math.sign(v.z - e.z); e.brinco = .55; e.bx = v.eje ? s * 2.6 : (v.x - e.x) / .55; e.bz = v.eje ? (v.z - e.z) / .55 : s * 2.6; e.by = v.y + v.s; } } } else if (t.jefe && B.t === 'cosa') e.lado *= Math.random() < .02 ? -1 : 1; }
        if (e.est === 'va' && !(e.tE > 14)) { e.atas = (e.atas || 0) + dt; if (e.atas > 1.2) { e.atas = 0; e.est = 'quieto'; e.tE = 1; } } else if (e.est === 'caza' && e.d > 24) { const a = e.a + e.lado * 1.4; mover(e, Math.sin(a) * dt * 2.4, Math.cos(a) * dt * 2.4, t.r, t.h * .85, .5); if (Math.random() < dt * .4) e.lado *= -1; }
        // Sin avanzar contra algo que no es puerta: se despega de lado
        if (!(e.des > 0) && B && B.t !== 'puerta' && B.t !== 'vent') { if (Math.hypot(e.x - ox, e.z - oz) < e.vel * dt * .3) { e.tq = (e.tq || 0) + dt; if (e.tq > .3 && !(e.apr > 0)) e.apr = 1.1; if (e.tq > .9) { e.tq = 0; e.lado *= -1; e.des = .45 + Math.random() * .4; } } else e.tq = 0; } }
    }
    if (dt > 0 && e.vel > .3) { const f = Math.min(1, dt * 16), qx = (e.x - ox) / dt, qz = (e.z - oz) / dt; if (Math.abs(qx) < Math.abs(e.vx) * .3) e.vx -= (e.vx - qx) * f; if (Math.abs(qz) < Math.abs(e.vz) * .3) e.vz -= (e.vz - qz) * f; } // topó: los pies dejan de correr en su lugar
    const y = piso(e.x, e.z, e.y, t.r * .6, .55); if (e.y > y + .06) { e.vy -= 18 * dt; e.y = Math.max(y, e.y + e.vy * dt); } else { e.y = y > e.y ? Math.min(y, e.y + dt * 6) : y; e.vy = 0; }
  },
  // ── Escuadras: una táctica compartida que se evalúa y se cambia en plena pelea ──
  esq: [], tur: 0, nMel: 0, sosp: 0, visto: false,
  escuadra(e) { let g = e.g; if (g && g.viva) return g; for (const w of this.l) if (w !== e && w.t.hum && w.g && w.g.viva && Math.hypot(w.x - e.x, w.z - e.z) < 36) { g = w.g; break; } if (!g || !g.viva) { g = { viva: 1, m: [], t: 0, dm: 0, ba: 0, asa: 0, tg: 3 + Math.random() * 4, lado: 1, n0: 0 }; this.esq.push(g); } g.m.push(e); e.g = g; if (g.tac) this.papel(g, e, g.m.length - 1); return g; },
  papel(g, e, i) { const T_ = g.tac, r = T_ === 'flanco' ? (i % 2 === 0 ? 'flanco' : 'supri') : T_ === 'supri' ? (i === 0 ? 'supri' : 'avanza') : T_ === 'granada' ? (i === 0 ? 'gran' : 'supri') : T_ === 'embosca' ? 'embosca' : T_ === 'asalto' ? 'avanza' : 'cubre'; if (r !== e.rol) { e.rol = r; if (r !== 'supri') { e.cb = null; e.tB = Math.random() * .5; } } },
  nota(g) { if (!g.tac) return; const r = .6 * Math.min(1, g.dm / 28) + .28 * (g.ba ? Math.max(0, 1 - g.ba / Math.max(1, g.n0)) : 1) * (g.dm > 0 || Cer.p.cub < .6 ? 1 : .5) + .12 * (P.hp < P.hpMax * .5 ? 1 : 0); Cer.premia('hum', g.ctx, g.tac, r); g.mal = r < .35 ? g.tac : null; },
  escuadras(dt) {
    for (let i = this.esq.length - 1; i >= 0; i--) {
      const g = this.esq[i]; g.m = g.m.filter(e => e.hp > 0 && e.est === 'caza' && this.l.includes(e)); if (!g.m.length) { this.nota(g); g.viva = 0; this.esq.splice(i, 1); continue; } g.asa -= dt; g.tg -= dt; g.t -= dt;
      if (g.t <= 0) { this.nota(g); g.ctx = Cer.ctx(); g.tac = Cer.elige('hum', g.mal); g.t = 8 + Math.random() * 6; g.dm = 0; g.ba = 0; g.n0 = g.m.length; g.lado = Math.random() < .35 ? (Math.random() < .5 ? 1 : -1) : Cer.p.lat > 0 ? 1 : -1; g.m.sort((a, b) => (AR[b.arma].auto ? 1 : 0) - (AR[a.arma].auto ? 1 : 0)); if (g.tac === 'flanco') g.m.reverse(); g.m.forEach((e, j) => { e.rol = null; this.papel(g, e, j); }); const v = g.m[0]; if (g.tac === 'flanco') Cer.grita(v, g.lado > 0 && Math.random() < .5 ? 's_1' : 't_flanco', 14); else if (g.tac === 'embosca' && P.dentroD) Cer.grita(v, 't_puerta', 40); }
      if (P.rec && !g.rv) { g.rv = 1; if ((g.tac === 'asalto' || Math.random() < .3 + Cer.p.rec * .3) && g.m.length > 1) { const c = g.m.reduce((a, b) => a.d < b.d ? a : b); if (c.d < 26) { g.asa = 2.4; Cer.grita(c, 't_recarga', 11); } } } if (!P.rec) g.rv = 0;
      if (P.hp < P.hpMax * .3 && !g.rem) { g.rem = 1; g.asa = 3; Cer.grita(g.m[0], 't_herido', 25); } if (P.hp > P.hpMax * .6) g.rem = 0;
    }
  },
  cierra(e) { e.g = null; e.cb = null; e.rol = null; e.fa = null; },
  // ── Tirador: cobertura, asomarse, avanzar, flanquear, sacar con granada ──
  tirador(e, dt, al) {
    const A = AR[e.arma], o = _obj, g = this.escuadra(e), t = e.t, mn = Math.abs(e.dy) < 1.6, K = e.ve || e.tSin < 1.2 || !e.uv ? P : e.uv, a0 = Math.atan2(K.x - e.x, K.z - e.z); let vx = 0, vz = 0, v = 0, mira = a0, ti = 0; e.tR -= dt; e.tK = (e.tK || 0) - dt; e.tB = (e.tB || 0) - dt; e.ap2 = 0;
    const quiere = e.rec > 0 ? false : true, exp = g.asa > 0 && e.rol !== 'supri' && mn;
    const lleva = (x, z, k) => { const d = this.irA(e, x, z, o); vx = o.x - e.x; vz = o.z - e.z; v = Math.min(t.vc * k, d * 3.2 + .5); return d; };
    if (e.lan > 0) { e.lan -= dt; if (e.lan < .42 && !e.lz) { e.lz = 1; const D = Math.max(4, e.d), T_ = lim(D / 13, .6, 1.5), s = Math.sin(e.a), c = Math.cos(e.a), ex = (Math.random() - .5) * 2.4, ez = (Math.random() - .5) * 2.4; this.pro.push({ q: 'granada', en: e, x: e.x + s * .4, y: e.y + 1.9, z: e.z + c * .4, vx: (P.x + ex - e.x) / T_, vy: (P.y - e.y - 1.8) / T_ + 14 * T_ / 2, vz: (P.z + ez - e.z) / T_, t: 2.6 }); } }
    else if (!mn || (e.tSin > 4.5 && e.rol !== 'embosca' && !(e.fa === 'ir'))) { this.rumbo(e, o); vx = o.x - e.x; vz = o.z - e.z; v = t.vc * (e.d > 22 ? .95 : .5); mira = e.d > 14 ? Math.atan2(vx, vz) : a0; ti = e.ve; e.cb = null; e.ap2 = .7; if (e.tSin > 9) Cer.grita(e, 't_perdi', 24); }
    else if (exp && e.d > 4.5) { this.rumbo(e, o); vx = o.x - e.x; vz = o.z - e.z; const l = Math.hypot(vx, vz) || 1, s = Math.sin(J.t * 3 + e.id) * .45; const q = vx; vx = vx / l + vz / l * s; vz = vz / l - q / l * s; v = t.vc * (e.d > 11 ? 1.32 : .8); ti = e.ve && e.d < 12; e.ap2 = ti ? 1 : 0; mira = ti ? a0 : Math.atan2(vx, vz); e.cb = null; }
    else {
      const cerca = e.d < (A.perd ? 4 : 6) && e.ve;
      if (!e.cb && e.tB <= 0 && !cerca) {
        e.tB = .9 + Math.random() * .6; const R = e.rol, her = e.hp < e.max * .35, cc = Cer.p.cc * 5, q = R === 'flanco' ? { ide: 10 + cc, lado: g.lado, flanco: 1, r: 17 } : R === 'avanza' ? { ide: Math.max(A.perd ? 6 : 8, e.d * .62), r: 13 } : R === 'supri' ? { ide: lim(e.d, 11, 20), r: 10 } : R === 'embosca' ? { ide: 13, lado: e.lado, flanco: .5, r: 15 } : R === 'gran' ? { ide: 15, r: 12 } : { ide: A.zoom ? 34 : A.perd ? 12 : 21, r: 14 }; if (her) { q.ide += 9; q.lado = 0; } q.no = e.cbV; e.cb = Cob.busca(e, q); if (e.cb) { e.fa = 'ir'; e.t0 = J.t; e.nA = 0; if (Math.random() < .35) Cer.grita(e, R === 'flanco' ? 't_flanco' : 't_cubierto', 18); }
      }
      const C = e.cb;
      if (C && !cerca) {
        if (e.fa === 'ir') { const d = lleva(C.x, C.z, e.sup > .3 || e.d < 20 ? 1.3 : 1.05); mira = d > 2.2 ? Math.atan2(vx, vz) : a0; if (d < .55) { e.fa = 'cub'; e.tK = .35 + Math.random() * .8; } else if (J.t - e.t0 > 6.5) { e.cbV = C; e.cb = null; } else if (e.ve && d > 4 && e.rol !== 'flanco' && e.sup < .3) { ti = Math.random() < .5; e.ap2 = 1; mira = a0; v *= .62; } }
        else if (e.fa === 'cub') {
          lleva(C.x, C.z, .6); e.ag = 1; e.ap2 = .35; if (Math.hypot(C.x - e.x, C.z - e.z) < .25) v = 0; if (e.bal < A.cap * .4 && !e.rec) this.recargaE(e, A);
          e.tC_ = (e.tC_ || 0) - dt; if (e.tC_ < 0) { e.tC_ = .4; if (e.d < 45 && vista(P.x, P.y + P.ojo, P.z, e.x, e.y + .8, e.z)) { e.exp = (e.exp || 0) + 1; if (e.exp > 1) { e.exp = 0; e.cbV = C; e.cb = null; e.tB = 0; } } else e.exp = 0; }
          if (e.rol === 'embosca' && e.d > 12 && J.t - e.t0 < 15 && !(e.hp < e.max)) e.tK = Math.max(e.tK, .1); if (e.tK < 0 && !e.rec && e.sup < .65) { if (this.puedeGranada(e, g)) { } else if (e.nA >= 2 + (e.id % 2) && e.rol !== 'supri') { e.cbV = C; e.cb = null; e.tB = 0; } else if (this.tur < (this.mano < .8 ? 1 : 2) + (P.nivel > 5) + (P.nivel > 11) || t.jefe) { e.fa = 'aso'; e.tK = (1.0 + Math.random() * 1.1) * (1 - Cer.p.cab * .45) * (e.rol === 'supri' ? 1.5 : 1); e.nA++; e.a1 = 0; } else e.tK = .3; }
        } else { // asomado
          this.tur++; const d = Math.hypot(C.ax - e.x, C.az - e.z); if (!C.alto && d > .15) { vx = C.ax - e.x; vz = C.az - e.z; v = Math.min(t.vc * .75, d * 6); } e.ag = C.alto ? 0 : Cer.p.cab > .28 && e.id % 2 ? .75 : .15; e.ap2 = 1; e.a1 += dt; ti = e.ve || (e.rol === 'supri' && e.a1 > .5); if (e.tK < 0 || e.sup > .9 || e.bal <= 0) { e.fa = 'cub'; e.tK = .5 + Math.random() * 1.1 + e.sup * .8; }
        }
      } else { // campo abierto o muy cerca: se mueve de lado, corta el ritmo y se hinca a tirar
        if (cerca) { e.cb = null; e.tB = Math.max(e.tB, .6); } e.tLa = (e.tLa || 0) - dt; const mm = this.mirado(e) > .985; if (e.tLa < 0 || (mm && e.tLa < .5 && Math.random() < dt * 3)) { e.tLa = .7 + Math.random() * 1.3; e.lado = Math.random() < .7 ? -e.lado : e.lado; e.par = Math.random() < (mm ? .15 : .45); e.vl = .55 + Math.random() * .75; }
        const ide = (A.perd ? 7 : A.zoom ? 30 : 15) + Cer.p.cc * 5, s = Math.sin(a0), c = Math.cos(a0), q = al > ide * 1.3 ? 1 : al < ide * .55 ? -1 : 0; e.ap2 = 1; ti = e.ve; if (!e.ve) { this.rumbo(e, o); vx = o.x - e.x; vz = o.z - e.z; v = t.vc * .7; } else if (e.par && !cerca) { e.ag = 1; } else { vx = s * q + c * e.lado; vz = c * q - s * e.lado; v = t.vc * e.vl * (e.rec ? 1.2 : .8); }
        if (this.puedeGranada(e, g)) v = 0;
      }
    }
    if (e.bal <= 0 && !e.rec) this.recargaE(e, A); if (e.rec > 0) { e.rec -= dt; ti = 0; e.ap2 = 0; if (e.rec <= 0) { e.rec = 0; e.bal = A.cap; } }
    if (e.atu > 0) { v *= .1; ti = 0; } e.apu_ = e.ap2; e.a += lim(difAng(e.a, mira), -dt * 9, dt * 9); e.rit = mez(e.rit ?? v, v, Math.min(1, dt * 7));
    if (ti && quiere && !(e.lan > 0) && (e.apS || 0) > .82 && al < A.alc && !P.muerto && e.bal > 0 && Math.abs(difAng(e.a, a0)) < .25 && e.tR < 0) { if (!(e.raf > 0)) { e.raf = A.auto ? (al < 9 ? 5 : 3) + Math.random() * 4 | 0 : 1; } e.raf--; e.bal--; e.tR = e.raf > 0 ? 60 / A.rpm : (A.auto ? .55 : .8) + Math.random() * .7 + (al > 20 ? .35 : 0); this.dispara(e, A, al); }
    const l = Math.hypot(vx, vz) || 1; this.mueve(e, dt, vx / l * e.rit, vz / l * e.rit);
  },
  recargaE(e, A) { e.rec = e.recT = A.rt === 'cartucho' ? 2.2 : A.rec + .5; Son.pon('recarga', { x: e.x, y: e.y + 1, z: e.z, al: 25 }); if (Math.random() < .5) Cer.grita(e, 'v_recargo', 9); },
  puedeGranada(e, g) { if (!(e.gra > 0) || g.tg > 0 || e.lan > 0 || Math.abs(e.dy) > 3 || e.d < 7.5 || e.d > 25 || J.t - e.gra0 < 3) return false; if (!(e.rol === 'gran' || e.tSin > 1.8 || (Cer.p.cub > .5 && Math.random() < .3))) return false; if (ocupado(e.x, e.z, e.y + 2, e.y + 4.5, .3)) return false; e.gra--; g.tg = 11 + Math.random() * 7; e.lan = .95; e.lz = 0; Cer.grita(e, Cer.p.cub > .5 && Math.random() < .5 ? 't_escondido' : 's_4', 5); return true; },
  // Bala que pasa cerca: agacha la cabeza, pierde puntería
  silba(ox, oy, oz, dx, dy, dz, fin) { for (const e of this.l) { if (!e.t.hum) continue; const px = e.x - ox, py = e.y + 1.1 - oy, pz = e.z - oz, k = px * dx + py * dy + pz * dz; if (k < 1 || k > fin + 2) continue; const q = Math.hypot(px - dx * k, py - dy * k, pz - dz * k); if (q < 1.5) { e.sup = Math.min(1.4, (e.sup || 0) + (1.5 - q) * .34); if (e.est !== 'caza') this.alerta(e); if (e.fa === 'ir' || !e.cb) e.tLa = Math.min(e.tLa || 0, .1); } } },
  dispara(e, A, al) {
    e.ret = 1; e.tiro = J.t; if (!(e.tRu > J.t)) { e.tRu = J.t + 1.2; this.ruido(e.x, e.z, 40, e); } const s = Math.sin(e.a), c = Math.cos(e.a), { x: ox, y: oy, z: oz } = this.boca(e, 1.36 - (e.agS || 0) * .38); Son.tiro(A.son, A.perd || A.dmg > 90 ? 1 : .4, { x: ox, y: oy, z: oz, al: 160, dentro: !!e.E }); Part.una(ox, oy, oz, 0, 0, 0, 7, 4, 1.2, .9, .5, .05); if (al < 24) G.dest = { x: ox, y: oy, z: oz, t: .05 };
    // Puntería: moverte ayuda, salvo que ya te hayan leído el lado
    Cer.esquiva(); const pd = Cer.predice(), dir = P.latV < -1.1 ? 'i' : P.latV > 1.1 ? 'd' : '0'; let mv = Math.min(.42, P.vel * .055); if (dir !== '0') mv *= pd.c === dir ? 1 - .6 * pd.k : 1.2; const pr = lim((.60 - al * .0105 - mv - (P.aga ? .1 : 0) - (P.desl > 0 ? .3 : 0)) * (1 - (e.sup || 0) * .45) * (J.t - (e.gra0 || 0) < 1.1 ? .35 : 1) * (e.vel > 2 ? .5 : 1) * (e.ve ? 1 : .2) * (P.corre || P.desl > 0 ? 1 - hv('presa') / 100 : 1) * this.mano, .04, .62), n = A.perd ? 4 : 1;
    for (let i = 0; i < n; i++) { const ac = Math.random() < pr, dx0 = P.x - ox, dy0 = P.y + P.ojo * .72 - oy, dz0 = P.z - oz, D = Math.hypot(dx0, dy0, dz0), er = ac ? .1 : .5 + Math.random() * 1.1, tx = P.x + (Math.random() - .5) * er * 2, ty = P.y + P.ojo * .75 + (Math.random() - .5) * er, tz = P.z + (Math.random() - .5) * er * 2; let dx = tx - ox, dy = ty - oy, dz = tz - oz; const l = Math.hypot(dx, dy, dz); dx /= l; dy /= l; dz /= l; const r = rayo(ox, oy, oz, dx, dy, dz, 120, B => B.t === 'vent' && B.ref.rota && !B.ref.tab);
      if (r && r.c && r.c.t === 'vent' && !r.c.ref.tab) Vanos.vidrio(r.c.ref, dx, dz); const lib = !r || r.d > D - .5 || (r.c && r.c.t === 'vent' && !r.c.ref.tab); const fin = lib ? (ac ? D : 60) : r.d; Trazas.pon(ox, oy, oz, ox + dx * fin, oy + dy * fin, oz + dz * fin); if (ac && lib) { const q = (A.perd ? 6 : Math.min(26, 5 + A.dmg * .16)) * (al > 30 ? .8 : 1) * Math.min(1, .66 + P.nivel * .035); if (e.g) e.g.dm += q; P.herir(q, e.x, e.z, 'bala'); } else { if (lib && Math.random() < .7) Son.pon('zumbido', { v: .5, seco: 1 }); else if (r) impacto(r, dx, dy, dz, .8); } }
  },
  // ── Bandos: cada quien pelea con lo que tenga más cerca o con quien le pegó ──
  blanco(e) {
    const t = e.t; if (t.jefe || e.brinco > 0 || e.lan > 0 || e.ruta) return; const A = e.ob && e.ob.hp > 0 && !e.ob.ido ? e.ob : null, R = t.hum ? 28 : t.bes ? 12 : 16, y = BANDO[e.ti]; let m = null, mv = 1e9;
    for (const w of this.l) {
      if (w === e || w.hp <= 0 || w.manso || w.t.jefe || BANDO[w.ti] === y || ((w.casa || e.casa) && (w.E || null) !== (e.E || null))) continue; const dx = w.x - e.x, dz = w.z - e.z, d = Math.hypot(dx, dz), ru = J.t - (w.tiro ?? -9) < 2; if (d > R * (ru ? 1.7 : 1) || Math.abs(w.y - e.y) > 2.4) continue;
      if (w !== A && !ru && d > 7 && Math.abs(difAng(e.a, Math.atan2(dx, dz))) > 1.7) continue; let v = d; if (w === A) v *= .7; if (w.ob === e) v *= .6; if (e.hur === w && J.t - e.tHu < 4) v *= .5; if (v < mv) { mv = v; m = w; }
    }
    if (m && m !== A && Math.hypot(m.x - e.x, m.z - e.z) > 2.2 && !vista(e.x, e.y + t.h * .85, e.z, m.x, m.y + m.t.h * .7, m.z)) m = null;
    // El jugador compite en la misma lista: cuenta la distancia, si te ve y si acabas de pegarle
    if (e.est === 'caza' || (e.est === 'rina' && e.con >= 1 && (e.ve || e.sabe > 0))) { const pv = Math.hypot(e.d, e.dy) * (t.hum ? .85 : 1) * (J.t - (e.tHp ?? -9) < 4 ? .5 : 1) * (e.ve ? 1 : 2.2); if (pv <= mv) m = null; }
    if (m) { if (e.est !== 'rina') { this.cierra(e); e.pega = undefined; e.est = 'rina'; e.vO = 0; e.tR = Math.max(e.tR || 0, .7 + Math.random() * .8); if (e.d < 45) this.voz(e, 1, .8); if (e.t.hum && BANDO[m.ti] === 1 && Math.random() < .6) Cer.grita(e, 't_secos', 14); } if (e.ob !== m) { e.ob = m; e.tVi = 0; } } else if (e.est === 'rina') this.suelta(e);
  },
  suelta(e) { e.ob = null; e.pega = undefined; e.apu_ = 0; if (e.con >= 1 && (e.ve || e.sabe > 0) && !P.muerto) { e.est = 'caza'; e.sabe = Math.max(e.sabe || 0, e.t.hum ? 8 : 6); e.gra0 = J.t; } else { e.est = 'va'; e.con = Math.min(e.con || 0, .4); e.dx = e.x + (Math.random() - .5) * 8; e.dz = e.z + (Math.random() - .5) * 8; e.tE = 5; e.corre2 = false; } },
  hacia(e, T, o) { o.x = T.x; o.z = T.z; const dx = T.x - e.x, dz = T.z - e.z, d = Math.hypot(dx, dz); if (d < 1) return; const q = Math.min(d, 4), s = dx / d, c = dz / d; if (!rayo(e.x + c * .26, e.y + .65, e.z - s * .26, s, 0, c, q) && !rayo(e.x - c * .26, e.y + .65, e.z + s * .26, s, 0, c, q)) return; if (this.porPuerta(e, T.x, T.z, o) || d > 23) return; Nav.sigue(Nav.campo('o' + T.id, T.x, T.z, T.y, T.x, T.z, !(T.E && T.fl > 0), J.t, .9), e.x, e.z, o); },
  rina(e, dt) {
    const T = e.ob, t = e.t, o = _obj; if (!T || T.hp <= 0 || T.ido) { this.suelta(e); return this.mueve(e, dt, 0, 0); }
    const dx = T.x - e.x, dz = T.z - e.z, d = Math.hypot(dx, dz) || .01, dy = Math.abs(T.y - e.y), a0 = Math.atan2(dx, dz); let vx = 0, vz = 0, v = 0, mira = a0;
    if (t.hum) {
      const A = AR[e.arma]; e.tR -= dt; e.tVi = (e.tVi || 0) - dt; if (e.tVi < 0) { e.tVi = .25 + Math.random() * .1; e.vO = vista(e.x, e.y + 1.4, e.z, T.x, T.y + T.t.h * .7, T.z); } if (e.bal <= 0 && !e.rec) this.recargaE(e, A); if (e.rec > 0) { e.rec -= dt; if (e.rec <= 0) { e.rec = 0; e.bal = A.cap; } }
      const ide = A.perd ? 6 : A.zoom ? 22 : 11, s = dx / d, c = dz / d; e.apu_ = e.vO && !e.rec ? 1 : .3; e.tLa = (e.tLa || 0) - dt; if (e.tLa < 0) { e.tLa = .8 + Math.random() * 1.4; e.lado = Math.random() < .6 ? -e.lado : e.lado; e.par = Math.random() < .4; }
      if (!e.vO || dy > 1.6) { this.hacia(e, T, o); vx = o.x - e.x; vz = o.z - e.z; v = t.vc * .75; mira = Math.atan2(vx, vz); } else if (d < ide * .5 && !T.t.hum) { vx = -s + c * e.lado * .5; vz = -c - s * e.lado * .5; v = t.vc * .8; } else if (d > ide * 1.35) { vx = s + c * e.lado * .3; vz = c - s * e.lado * .3; v = t.vc * .7; } else if (e.par) e.ag = T.t.hum ? .8 : 0; else { vx = c * e.lado; vz = -s * e.lado; v = t.vc * .4; }
      if (d < 1.5 && dy < 1.2 && e.tA < 0 && e.atu < 0) { e.tA = 1; e.gol = 1; this.hiere(T, 20, e, s, c); T.vx += s * 3; T.vz += c * 3; Son.pon('culata', { x: e.x, y: e.y + 1, z: e.z, v: .6, al: 25 }); }
      if (e.vO && !(e.rec > 0) && (e.apS || 0) > .82 && e.bal > 0 && e.tR < 0 && e.atu <= 0 && Math.abs(difAng(e.a, a0)) < .25) { if (!(e.raf > 0)) e.raf = A.auto ? 3 + Math.random() * 3 | 0 : 1; e.raf--; e.bal--; e.tR = e.raf > 0 ? 60 / A.rpm : (A.auto ? .5 : .65) + Math.random() * .6; this.tiroA(e, A, T, d); }
    } else {
      const alc = t.alc + T.t.r * .5, cerca = d < alc && dy < 1.5;
      if (e.pega !== undefined) { e.pega -= dt; v = e.pega > .06 && d > .8 ? 3 : .3; vx = dx; vz = dz; if (e.pega < 0) { e.pega = undefined; if (d < alc + .4 && dy < 1.6) { this.hiere(T, t.dmg * (2.6 + Math.random() * .9), e, dx / d, dz / d); Son.pon('tajo', { x: e.x, y: e.y + 1, z: e.z, v: .6, al: 25 }); } } }
      else if (cerca) { if (e.tA < 0 && e.atu < 0) { e.tA = t.cad * (.85 + Math.random() * .3); e.gol = 1; e.pega = .3; if (Math.random() < .5) this.voz(e, 2, .8); } }
      else { this.hacia(e, T, o); vx = o.x - e.x; vz = o.z - e.z; v = t.vc * e.vm * (t.bes || e.corre ? .95 : .62); mira = d < 6 ? a0 : Math.atan2(vx, vz); }
    }
    if (e.atu > 0) v *= .12; const l = Math.hypot(vx, vz) || 1; e.a += lim(difAng(e.a, mira), -dt * 8, dt * 8); this.mueve(e, dt, vx / l * v, vz / l * v);
  },
  // Disparo de un enemigo a otro: misma bala, mismo ruido, y el ruido llama a los Secos hacia quien tira
  tiroA(e, A, T, d) {
    e.ret = 1; e.tiro = J.t; if (!(e.tRu > J.t)) { e.tRu = J.t + 1.2; this.ruido(e.x, e.z, 40, e); } const s = Math.sin(e.a), c = Math.cos(e.a), { x: ox, y: oy, z: oz } = this.boca(e, 1.36 - (e.agS || 0) * .38); Son.tiro(A.son, A.perd || A.dmg > 90 ? 1 : .4, { x: ox, y: oy, z: oz, al: 160, dentro: !!e.E }); if (e.d < 70) Part.una(ox, oy, oz, 0, 0, 0, 7, 4, 1.2, .9, .5, .05); if (e.d < 24) G.dest = { x: ox, y: oy, z: oz, t: .05 };
    const ac = Math.random() < lim(.52 - d * .015, .1, .44) * (e.vel > 1.5 ? .6 : 1), er = ac ? .1 : .9; let X = T.x + (Math.random() - .5) * er * 2 - ox, Y = T.y + T.t.h * .62 + (Math.random() - .5) * er - oy, Z = T.z + (Math.random() - .5) * er * 2 - oz; const l = Math.hypot(X, Y, Z) || 1; X /= l; Y /= l; Z /= l;
    const r = rayo(ox, oy, oz, X, Y, Z, 90, B => B.t === 'vent' && B.ref.rota && !B.ref.tab), lib = !r || r.d > l - .5, fin = lib ? (ac ? l : 50) : r.d; if (e.d < 90) Trazas.pon(ox, oy, oz, ox + X * fin, oy + Y * fin, oz + Z * fin); if (ac && lib) this.hiere(T, A.perd ? A.dmg * 3 * lim(1.3 - d / 18, .25, 1) : Math.min(60, A.dmg * .62), e, X, Z, { arma: e.arma }); else if (r && !lib && e.d < 50) impacto(r, X, Y, Z, .6);
  },
  // Daño entre enemigos: no da experiencia ni les enseña nada sobre ti, pero el cadáver y su botín quedan
  hiere(w, d, de, dx, dz, o = {}) {
    if (w.hp <= 0) return; const t = w.t; w.hp -= d; w.hur = de; w.tHu = J.t; w.atu = Math.max(w.atu, Math.min(.4, d / t.hp * .5) * t.emp); const s = Math.sin(w.a), c = Math.cos(w.a), q = Math.min(6, 1.4 + d * .04); w.vsx = (w.vsx || 0) + (dx * s + dz * c) * q; w.vsz = (w.vsz || 0) - (dx * c - dz * s) * q; w.vx += dx * Math.min(3, d * .04) * t.emp; w.vz += dz * Math.min(3, d * .04) * t.emp;
    if (w.d < 60 && !o.fuego && !o.exp) { const F = o.arma ? Gore.fza(o.arma, 8) : 0, g = Gore.bala(w, w.x - dx * 1.3, w.y + t.h * (.42 + Math.random() * .5), w.z - dz * 1.3, dx, 0, dz, { F, fx: Math.max(.3, F) }); o.zo = g.zo; o.fg = g.fg; } if (Math.random() < .3) this.voz(w, t.hum ? 2 : 1, .6); w.tOb = Math.min(w.tOb || 0, .1); if (w.hp <= 0) this.matar(w, Object.assign({ dx, dz, otro: 1 }, o));
  },
  // ── Jefe: embestida, golpe al suelo y rocas ──
  jefatura(e, dt, cerca) {
    e.tJ = (e.tJ ?? 3) - dt; if (e.car > 0) { e.car -= dt; const x = e.x, z = e.z; if (e.d < 2 && Math.abs(e.dy) < 1.6 && !e.gc) { e.gc = 1; P.herir(42, e.x, e.z, 'golpe'); P.empuja(e.cx, e.cz, 13); Son.pon('g_bat', { v: 1 }); } if (e.car < 1.1 && Math.hypot(e.vx, e.vz) < 2) { e.car = 0; e.atu = 1.6; Part.rafaga(x, e.y + 1, z, 12, 'polvo'); G.temblor = Math.max(G.temblor || 0, .6); Son.pon('romper', { x, y: e.y, z }); } if (e.car <= 0) e.tJ = (Cer.p.dist > 14 ? 5.5 : 3.2) + Math.random() * 3; return e.car > 0; }
    if (e.pre > 0) { e.pre -= dt; e.a += lim(difAng(e.a, Math.atan2(P.x - e.x, P.z - e.z)), -dt * 5, dt * 5); e.cx = e.cz = 0; if (e.pre <= 0) { e.cx = Math.sin(e.a); e.cz = Math.cos(e.a); e.car = 1.5; e.gc = 0; } return true; }
    if (e.tJ < 0 && e.ve && Math.abs(e.dy) < 1.6 && e.d > 4.5 && e.d < 19) { const n = Math.ceil(e.d / .5); for (let i = 1; i < n; i++) { const x = e.x + (P.x - e.x) * i / n, z = e.z + (P.z - e.z) * i / n; if (choques(x - .6, z - .6, x + .6, z + .6, B => B.y0 < e.y + 1.9 && B.y1 > e.y + .52)) { e.tJ = .5; return false; } } e.pre = .75; Son.pon('bruto', { x: e.x, y: e.y + 2, z: e.z, al: 90, v: 1.2 }); return false; }
    if (e.tJ < -1.5 && e.d > 7 && e.ve) { e.tJ = 3.5; e.gol = 1; const d = Math.max(4, e.d), T_ = d / 15; this.pro.push({ q: 'roca', x: e.x, y: e.y + 2.4, z: e.z, vx: (P.x - e.x) / T_, vy: (P.y + 1 - e.y - 2.4) / T_ + 9 * T_ / 2 * 1, vz: (P.z - e.z) / T_, t: 4, g: 9 }); this.voz(e, 2); }
    return false;
  },
  voz(e, k, v = 1) { const n = SONI[e.ti][k]; if (n === 'saq_dolor' && Math.random() < .35 && J.t > (e.tQj || 0)) { e.tQj = J.t + 7; return Dichos.saquea(e, n, { al: 38, v }); } if (n) Son.pon(n, { x: e.x, y: e.y + e.t.h * .8, z: e.z, al: e.t.jefe ? 90 : 38, v, r: e.t.jefe ? .8 : .9 + e.sem * .2 }); },

  // ── Poses: sólo fijan metas; Cuerpo.suaviza las alcanza ──
  pose(e, dt) {
    const c = e.c, m = c.m, t = e.t, v = e.vel, s = e.sem; dt = Math.min(dt, .08); if (e.hx || e.qx || e.hz || e.qz) { const k = Math.min(1, dt * 12); e.qx = mez(e.qx || 0, e.hx || 0, k); e.qz = mez(e.qz || 0, e.hz || 0, k); if (Math.abs(e.qx) + Math.abs(e.qz) < .002) e.qx = e.qz = 0; } m.position.set(e.x + (e.qx || 0), e.y, e.z + (e.qz || 0)); m.rotation.y = e.a; e.ret = Math.max(0, (e.ret || 0) - dt * 9);
    if (t.bes) { if (e.d < 40 && (e.tPd = (e.tPd || 0) - dt) < 0) { e.tPd = .07; this.holgura(e); } e.f += dt * (v * (e.ti === 'coyote' ? 2.6 : 4.5) + .8); c.u.fase.value = e.f; c.u.amp.value += (Math.min(1, v / 2.4) - c.u.amp.value) * Math.min(1, dt * 8); c.u.golpe.value = Math.sin(Math.min(1, e.gol) * Math.PI); if (e.ti === 'alacran' && v > .5 && Math.random() < dt * 3) Son.pon('alacran_paso', { x: e.x, y: e.y, z: e.z, al: 20, v: .5 }); return; }
    // Sacudida por impactos: resortes amortiguados en cabeceo y ladeo
    for (let k = 0; k < 2; k++) { const h = dt / 2; e.vsx = (e.vsx || 0) + (-(e.sx || 0) * 120 - (e.vsx || 0) * 13) * h; e.sx = (e.sx || 0) + e.vsx * h; e.vsz = (e.vsz || 0) + (-(e.sz || 0) * 120 - (e.vsz || 0) * 13) * h; e.sz = (e.sz || 0) + e.vsz * h; e.vsc = (e.vsc || 0) + (-(e.sc || 0) * 160 - (e.vsc || 0) * 14) * h; e.sc = (e.sc || 0) + e.vsc * h; }
    const sa = Math.sin(e.a), ca_ = Math.cos(e.a), vF = e.vx * sa + e.vz * ca_, vL = e.vx * ca_ - e.vz * sa, S = Math.sin((e.cic || 0) * TAU), w = J.t * 1.4 + s * 20; const ac = lim((vF - (e.vfS || 0)) * .09, -.22, .28); e.vfS = mez(e.vfS || 0, vF, Math.min(1, dt * 5)); e.agS = mez(e.agS || 0, e.ag || 0, Math.min(1, dt * 8)); e.apS = mez(e.apS || 0, e.apu_ || 0, Math.min(1, dt * 10));
    const co = suave(2.2, 3.8, v), jefe = e.ti === 'bruto'; const ps = jefe ? suave(0, 1, e.ps || 0) : 0, pc = ps * (e.pc || 0), hl = e.hl || 1; c.marcha(e, dt, { agacha: jefe ? ps * .95 : e.agS, junta: pc * .62, rx: ac * .5 + co * .06 + ps * .16, rz: 0, pisa: jefe ? () => Son.pon('bruto_paso', { x: e.x, y: e.y, z: e.z, al: 45, v: .9 }) : e.d < 22 && v > 2.4 ? () => Son.pon(pisada(e.x, e.y, e.z), { x: e.x, y: e.y, z: e.z, al: 18, v: .55, rv: .1 }) : null });
    const cw = c.cad2 || 0, g = Math.sin(Math.min(1, e.gol) * Math.PI), al = e.gol > .5 ? 1 : e.gol * 2, sx = e.sx || 0, sz = e.sz || 0, sc = e.sc || 0, res = Math.sin(w * .9) * .015;
    if (t.hum) this.armado(e, dt, co, ac, cw, sx, sz, sc, res, vL);
    else if (jefe) {
      const ca = e.car > 0 ? 1 : 0, pr = e.pre > 0 ? 1 : 0; c.torso(.12 + ca * .55 - pr * .3 + g * .35 - al * .2 * (e.gol > .5) + sx * .4 + ps * .5, cw * .16 * (1 - ps) + pc * .7 * hl, sz * .4); c.cabeza(ca * .1 + sc * .3 + ps * .1, pc * .12 * hl); const su = e.gol > .55 ? 1 - ps : 0;
      if (ps > .02) { const h = (l, s) => { const a = [.55 * s, mez(-.9, 1.1, su) + pr * .6, .25 - cw * .45 * s + g * .9 + ca * .3], b = [.15 * s, mez(-.7, .9, su), .65 + g], A_ = [.05 * s, -.85, .45 + g * .8], B_ = [-.55 * s, .12, .75 + g * .6]; for (let i = 0; i < 3; i++) { a[i] = mez(a[i], A_[i], ps); b[i] = mez(b[i], B_[i], ps); } c.brazo(l, ...a, ...b); }; h('Left', 1); h('Right', -1); } else {
      c.brazo('Left', .55, mez(-.9, 1.1, su) + pr * .6, .25 - cw * .45 + g * .9 + ca * .3, .15, mez(-.7, .9, su), .65 + g); c.brazo('Right', -.55, mez(-.9, 1.1, su) + pr * .6, .25 + cw * .45 + g * .9 + ca * .3, -.15, mez(-.7, .9, su), .65 + g); }
    } else {
      const ca = e.est === 'caza' || e.est === 'rina' ? 1 : 0; c.torso(.13 + s * .14 + co * .26 + g * .34 + ac + sx + (e.agS || 0) * .35, cw * mez(.12, .26, co) + (s - .5) * .3, Math.sin(w * .6) * .05 + (s - .5) * .16 + sz - vL * .02); c.cabeza(.02 + Math.sin(w) * .05 + sc + sx * .4, Math.sin(w * .37) * .3 * (1 - ca), (s - .5) * .7 * (1 - co * .5) + Math.sin(w * 1.7) * .05 + sz * .5);
      const pd = this.pared(e, dt); if (pd > .35) { const q = Math.sin(w * 2.2) * .1 + g * .22; c.brazo('Left', .42, -.72 + g * .3, .30, -.02, .95 - q, .22 + q * .5); c.brazo('Right', -.42, -.66 + g * .3, .30, .02, .92 + q, .22 - q * .4); } // palmas contra la puerta o el muro
      else if (g > .02) { const u = e.gol > .55 ? .95 : -.55; c.brazo('Left', .3, u, .9, .02, u * .7, 1); c.brazo('Right', -.3, u * (s > .5 ? .7 : 1), .9, -.02, u * .7, 1); }
      else if (ca) { const q = Math.sin(w * 2) * .12; if (co > .5) { c.brazo('Left', .45, -.45 - cw * .2, .55 - cw * .75, .15, .15 - cw * .3, 1); c.brazo('Right', -.45, -.45 + cw * .2, .55 + cw * .75, -.15, .15 + cw * .3, 1); } else { c.brazo('Left', .3, -.3 + s * .35 + q, 1, .05, .05 + s * .3, 1); c.brazo('Right', -.3, -.05 - s * .5 - q, 1, -.05, .3 - s * .5, 1); } }
      else { c.brazo('Left', .28, -1, .10 - cw * .4, .16, -1, .35 - cw * .2); c.brazo('Right', -.28, -1, .10 + cw * .4, -.16, -1, .35 + s * .3 + cw * .2); }
    }
    c.suaviza(dt); if (e.brinco > 0) m.position.y += .12;
  },
  // Lo que aún cruce de lado (cañón, manos, pies, hocico): el modelo se separa del muro esos centímetros. Es solo visual: su lugar en el mundo no cambia
  holgura(e) {
    let qx = 0, qz = 0; const X = e.qx || 0, Z = e.qz || 0, r = e.t.bes ? .8 : .72, ve = (x, y, z, T, ex) => { const dx = x - e.x, dz = z - e.z, l = Math.hypot(dx, dz) + ex; if (l < .2) return; const k = 1 / (l - ex), h = rayo(e.x, y, e.z, dx * k, 0, dz * k, l, noMuro); if (h && h.c) { const p = Math.min(T, l - h.d); if (p > Math.hypot(qx, qz)) { qx = -dx * k * p; qz = -dz * k * p; } } };
    if (choques(e.x - r, e.z - r, e.x + r, e.z + r, B => esMuro(B) && B.y0 < e.y + 1.7 && B.y1 > e.y + .3)) {
      if (e.t.bes) ve(e.x + Math.sin(e.a) * .5, e.y + .35, e.z + Math.cos(e.a) * .5, .34, .14);
      else { const b = e.c.b, ix = e.c.M.prep.ix; for (const n of ['LeftFoot', 'RightFoot', 'LeftHand', 'RightHand']) { const m = b[ix[n]].matrixWorld.elements; ve(m[12] - X, m[13] + .02, m[14] - Z, .2, .06); }
        if (e.arM) { const g = e.arM.geometry; if (!g.boundingBox) g.computeBoundingBox(); const B = g.boundingBox, ej = B.max.z - B.min.z >= B.max.x - B.min.x ? 'z' : 'x'; for (const q of [B.min[ej], B.max[ej]]) { _wa.set(0, 0, 0); _wa[ej] = q; _wa.applyMatrix4(e.arM.matrixWorld); ve(_wa.x - X, _wa.y, _wa.z - Z, .2, .03); } } }
    }
    e.hx = qx; e.hz = qz;
  },
  /* Pared enfrente: 0 libre, 1 pegado. El rifle se baja y las palmas se apoyan en vez de salir del otro lado.
     Se sondea al frente y hacia donde cruza el cañón, unas quince veces por segundo y solo de cerca. */
  pared(e, dt) {
    if (e.d > 48) { e.pdS = 0; return 0; } if ((e.tPd = (e.tPd || 0) - dt) < 0) { e.tPd = .06 + Math.random() * .02; const y = e.y + e.t.h * .72; let m = 9; for (const g of e.t.hum ? [0, .55, -.35] : [0, .4, -.4]) { const r = rayo(e.x, y, e.z, Math.sin(e.a + g), 0, Math.cos(e.a + g), 1.05, noMuro); if (r && r.c && r.d < m) m = r.d; } e.pd = 1 - suave(.55, 1.02, m); this.holgura(e); }
    return e.pdS = mez(e.pdS || 0, e.pd || 0, Math.min(1, dt * 14));
  },
  // Postura con arma: el arma se coloca respecto a los hombros y las dos manos la buscan
  armado(e, dt, co, ac, cw, sx, sz, sc, res, vL) {
    const pd = this.pared(e, dt), c = e.c, p = e.apS * (1 - pd), f = FA[e.arma], X = c.M.prep.ix, pi = f.ti === 'pistola' || f.ti === 'revolver', es = c.m.scale.x, r = e.ret, cor = co * (1 - p) * (1 - pd), rk = e.rec > 0 ? 1 : 0; e.rkS = mez(e.rkS || 0, rk, Math.min(1, dt * 9)); const R_ = e.rkS, inc = lim(Math.atan2(P.y + P.ojo * .75 - e.y - 1.35, Math.max(1, e.d)), -.6, .6) * p * (e.est === 'rina' ? 0 : 1);
    c.torso(.07 + cor * .22 + ac + sx - r * .05 + e.agS * .16 - inc * .4 + res, mez(.12, -.38, p) * (1 - R_ * .6) + cw * .12 * (1 - p) + (e.lan > 0 ? (e.lan > .42 ? .7 : -.4) : 0), sz - vL * .018); c.cabeza(-inc * .8 + sc + p * .05, mez(Math.sin(J.t * .5 + e.sem * 9) * .35 * (e.est === 'caza' || e.est === 'rina' ? 0 : 1), 0, p), sz * .5 + p * -.12);
    const SM = c.sale(X.LeftArm, _wa, 1).add(c.sale(X.RightArm, _wb, 1)).multiplyScalar(.5), W = e.wp || (e.wp = new THREE.Vector3(0, 1, .3)), Q = e.wq || (e.wq = new THREE.Quaternion());
    let gx = mez(-.13, pi ? -.03 : -.115, p), gy = mez(-.40, pi ? -.05 : -.145, p), gz = mez(.24, pi ? .50 : .22, p), rx = mez(-.62, inc, p), ry = mez(.62, pi ? 0 : .04, p), rz = 0; if (cor > .01) { gx = mez(gx, -.14, cor); gy = mez(gy, -.30, cor); gz = mez(gz, .24, cor); rx = mez(rx, .45, cor); ry = mez(ry, .95, cor); } if (R_ > .01) { gy = mez(gy, -.24, R_); gz = mez(gz, .27, R_); rx = mez(rx, .35, R_); ry = mez(ry, .3, R_); rz = R_ * .4; }
    if (pd > .01) { const q = pd * (1 - R_ * .7); gy = mez(gy, pi ? -.30 : -.26, q); gz = mez(gz, pi ? .20 : .16, q); rx = mez(rx, pi ? -1.1 : -1.28, q); ry = mez(ry, pi ? .2 : .75, q); } // cañón abajo, pegado al cuerpo
    gz -= r * .05; rx += r * .07; gx += cw * .03 * co; _q1.setFromEuler(_e1.set(rx, Math.PI + ry, rz, 'YXZ')); _e1.order = 'XYZ'; const k = c.nueva ? 1 : 1 - Math.exp(-dt * 15); Q.slerp(_q1, k); _wb.set(SM.x + gx, SM.y + gy, SM.z + gz); c.nueva ? W.copy(_wb) : W.lerp(_wb, k);
    const ag = f.ag, ap = f.ap; e.arM.quaternion.copy(Q); _wc.set(0, ag[0] - .03, ag[1]).applyQuaternion(Q); e.arM.position.copy(W).sub(_wc); const A0 = e.arM.position;
    _wb.set(0, 0, 1).applyQuaternion(Q); c.mano('Right', W.x + _wb.x * .075, W.y + _wb.y * .075 - .015, W.z + _wb.z * .075, -.75, -1, -.25);
    if (e.lan > 0) { e.lan > .42 ? c.brazo('Left', .55, .75, -.55, .2, 1, -.5) : c.brazo('Left', .15, .35, 1, 0, -.1, 1); return; }
    if (pi || !ap) _wa.set(W.x + .035, W.y - .02, W.z).addScaledVector(_wb, .06); else _wa.set(0, ap[0] - .035, ap[1] + .06).applyQuaternion(Q).add(A0);
    if (e.rec > 0 && f.mag) { const u = 1 - e.rec / (e.recT || 2), mz = f.mag, q = u < .22 ? 0 : u < .45 ? (u - .22) / .23 : u < .55 ? 1 : u < .72 ? 1 - (u - .55) / .17 : 0; _wc.set(0, f.mc ? f.mc[0] - .05 : -.08, f.mc ? f.mc[1] : 0).applyQuaternion(Q).add(A0); _wa.copy(_wc).lerp(_wd.set(.17, c.hp.y + .92, .10), q); if (u > .8) _wa.set(0, ap ? ap[0] - .035 : 0, ap ? ap[1] + .06 : 0).applyQuaternion(Q).add(A0); }
    c.mano('Left', _wa.x, _wa.y, _wa.z, .8, -1, .05);
  },
  // ── Daño y muerte ──
  cabeza(e, v) { if (e.t.bes) { const s = Math.sin(e.a), c = Math.cos(e.a), a = e.ti === 'coyote' ? .52 : .38; return v.set(e.x + s * a, e.y + (e.ti === 'coyote' ? .66 : .28), e.z + c * a); } e.c.hueso('Head', v); v.y += .09 * e.t.h / 1.7; return v; },
  // Rayo contra enemigos: devuelve el más cercano
  // Molde del animal: celdas de 7 cm ocupadas por su modelo, cola y pinzas incluidas. Si la mira toca el cuerpo, la bala cuenta
  molde(M) {
    if (M.mol) return M.mol; const K = .07, p = M.g.attributes.position, ix = M.g.index, S = new Set(), A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), mn = new THREE.Vector3(1e9, 1e9, 1e9), mx = mn.clone().negate();
    for (let i = 0, n = ix ? ix.count : p.count; i < n; i += 3) { const [a, b, c] = [0, 1, 2].map(k => ix ? ix.getX(i + k) : i + k); A.fromBufferAttribute(p, a); B.fromBufferAttribute(p, b).sub(A); C.fromBufferAttribute(p, c).sub(A); const q = Math.max(1, Math.ceil(Math.max(B.length(), C.length()) / (K * .5)));
      for (let u = 0; u <= q; u++) for (let v = 0; v <= q - u; v++) { const x = A.x + (B.x * u + C.x * v) / q, y = A.y + (B.y * u + C.y * v) / q, z = A.z + (B.z * u + C.z * v) / q; S.add((Math.floor(x / K) + 64) * 16384 + (Math.floor(y / K) + 64) * 128 + Math.floor(z / K) + 64); if (x < mn.x) mn.x = x; if (y < mn.y) mn.y = y; if (z < mn.z) mn.z = z; if (x > mx.x) mx.x = x; if (y > mx.y) mx.y = y; if (z > mx.z) mx.z = z; } }
    const T = new Set(S); for (const k of S) for (const d of [16384, 128, 1]) { T.add(k + d); T.add(k - d); } return M.mol = { S: T, K, mn: mn.subScalar(K), mx: mx.addScalar(K) }; // un dedo de margen: patas y cola se mueven
  },
  moldeado(e, ox, oy, oz, dx, dy, dz, max) {
    const m = e.c.m, W = this.molde(e.c.M || Modelos.t[e.pk.slice(0, -1)]), K = W.K; m.updateWorldMatrix(true, false); _m4b.copy(m.matrixWorld).invert(); const o = _v3b.set(ox, oy, oz).applyMatrix4(_m4b), d = _v3c.set(ox + dx, oy + dy, oz + dz).applyMatrix4(_m4b).sub(o); let a = 0, b = max;
    for (const k of ['x', 'y', 'z']) { if (Math.abs(d[k]) < 1e-9) { if (o[k] < W.mn[k] || o[k] > W.mx[k]) return -1; continue; } const u = (W.mn[k] - o[k]) / d[k], v = (W.mx[k] - o[k]) / d[k]; a = Math.max(a, Math.min(u, v)); b = Math.min(b, Math.max(u, v)); } if (a > b) return -1;
    for (let t = a; t <= b; t += K * .5) if (W.S.has((Math.floor((o.x + d.x * t) / K) + 64) * 16384 + (Math.floor((o.y + d.y * t) / K) + 64) * 128 + Math.floor((o.z + d.z * t) / K) + 64)) return t; return -1;
  },
  tocar(ox, oy, oz, dx, dy, dz, max, ex) {
    let b = null, bd = max, cab = false; for (const e of this.l) { if (ex && ex.has(e)) continue; const t = (e.x - ox) * dx + (e.z - oz) * dz + (e.y + e.t.h * .5 - oy) * dy; if (t < -1 || t > bd + 2) continue; if (Math.hypot(ox + dx * t - e.x, oz + dz * t - e.z) > 1.9) continue;
      const H = this.cabeza(e, _v2), th = (H.x - ox) * dx + (H.y - oy) * dy + (H.z - oz) * dz, rh = e.t.jefe ? .27 : e.t.bes ? .15 : .17; if (th > 0 && th < bd) { const q = Math.hypot(ox + dx * th - H.x, oy + dy * th - H.y, oz + dz * th - H.z); if (q < rh) { const c = e.t.bes ? this.moldeado(e, ox, oy, oz, dx, dy, dz, th) : -1; b = e; cab = !(c >= 0 && c < th - .3); bd = cab ? th : c; continue; } }
      if (e.t.bes) { const q = this.moldeado(e, ox, oy, oz, dx, dy, dz, bd); if (q >= 0) { b = e; bd = q; cab = false; } continue; }
      // tronco: cilindro inclinado hacia la cabeza, con tapas (de arriba hacia abajo se entra por los hombros)
      const r = e.t.r * .95, X = e.x + (H.x - e.x) * .5, Z = e.z + (H.z - e.z) * .5, px = ox - X, pz = oz - Z, A = dx * dx + dz * dz, B = px * dx + pz * dz, C = px * px + pz * pz - r * r; let t0 = 0, t1 = bd;
      if (A < 1e-6) { if (C > 0) continue; } else { const D = B * B - A * C; if (D < 0) continue; const q = Math.sqrt(D); t0 = Math.max(t0, (-B - q) / A); t1 = Math.min(t1, (-B + q) / A); }
      const y0 = e.y, y1 = H.y - .1; if (Math.abs(dy) < 1e-6) { if (oy < y0 || oy > y1) continue; } else { const u = (y0 - oy) / dy, v = (y1 - oy) / dy; t0 = Math.max(t0, Math.min(u, v)); t1 = Math.min(t1, Math.max(u, v)); } if (t0 < t1) { b = e; bd = t0; cab = false; } }
    return b ? { e: b, d: bd, cab } : null;
  },
  dano(e, d, o = {}) {
    if (e.hp <= 0) return 0; e.manso = 0; const t = e.t; if (o.cab) d *= t.casco ? 1.7 : t.jefe ? 1.8 : (o.mc || 2.6); if (e.est !== 'caza' && !(e.con > .7) && !o.fuego) { d *= o.cc && !t.jefe ? 4 : 1.6; if (o.cc && e.hp - d <= 0) { P.sigilo = (P.sigilo || 0) + 1; UI.aviso('Ni se enteró'); } } e.hp -= d; e.tHp = J.t; e.uv = { x: P.x, y: P.y, z: P.z }; Cer.acierto(e, o); if (e.est === 'rina') e.tOb = 0; if (e.est !== 'caza') this.alerta(e); e.sabe = Math.max(e.sabe || 0, t.jefe ? 90 : 10);
    if (!o.fuego) {
      e.atu = Math.max(e.atu, Math.min(.5, d / t.hp * .5) * t.emp + (o.emp || 0) * .3 * t.emp); const k = Math.min(5, d * .05 + (o.emp || 0) * 3) * t.emp; e.vx += (o.dx || 0) * k; e.vz += (o.dz || 0) * k; if (Math.random() < .35) this.voz(e, t.hum ? 2 : 1, .7);
      const s = Math.sin(e.a), c = Math.cos(e.a), F = (o.dx || 0) * s + (o.dz || 0) * c, L = (o.dx || 0) * c - (o.dz || 0) * s, q = Math.min(7, 1.6 + d * .045 + (o.emp || 0) * 2) * (t.jefe ? .3 : 1); if (o.cab) { e.vsc = (e.vsc || 0) + F * q * 2.4; e.vsx = (e.vsx || 0) + F * q * .5; } else e.vsx = (e.vsx || 0) + F * q; e.vsz = (e.vsz || 0) - L * q + (Math.random() - .5) * q * .4; if (t.hum) { e.sup = Math.min(1.4, (e.sup || 0) + .3); if (e.fa === 'aso') e.tK = Math.min(e.tK, .25); }
    }
    if (e.hp <= 0) this.matar(e, o); return d;
  },
  matar(e, o = {}) {
    e.hp = 0; const i = this.l.indexOf(e); if (i < 0) return; if (e.clave) { const k = 'n:' + e.clave, m = Eq.rxE ? {} : mod[k] || (mod[k] = { m: 0, d: J.dia }); m.m++; m.d = J.dia; const n = this.cla.get(e.clave) - 1; n > 0 ? this.cla.set(e.clave, n) : this.cla.delete(e.clave); } this.l.splice(i, 1); this.voz(e, 3);
    if (e.sty && !o.otro) Cer.premia('seco', e.ctx, e.sty, .65 * Math.min(1, (e.dm || 0) / 16) + .25 * (1 - lim((e.dmin - 1.5) / Math.max(5, e.d0), 0, 1)) + .1 * Math.min(1, e.tC / 14)); if (e.g && !o.otro) { const g = e.g; g.ba++; const v = g.m.find(w => w !== e && w.hp > 0); if (v) { if (g.ba >= 2 && g.m.length <= 3) { g.tac = 'cubre'; g.t = 8; for (const w of g.m) if (w !== e) { w.rol = 'cubre'; w.cb = null; w.tB = 0; } Cer.grita(v, 't_atras', 20); } else if (Math.random() < .6) Cer.grita(v, 's_3', 14); } }
    if (e.rad && !Eq.rxE) mod['jefe:' + e.rad] = 1; const an = Math.cos(difAng(e.a, Math.atan2(o.dx || 0, o.dz || 0))); e.dir = o.dx || o.dz ? (an > 0 ? 1 : -1) : (Math.random() < .5 ? 1 : -1); e.cae = 0; e.obj = { t: 'cadaver', n: e.t.n, x: e.x, y: e.y + .3, z: e.z, l: e.t.bot, id: 'kb:' + e.id, ani: e.t.bes ? 1 : 0, e, arma: e.arma }; this.cue.push(e);
    if (e.arM) { const a = e.arM; e.c.m.updateMatrixWorld(true); a.matrixWorld.decompose(_wa, _q1, _wb); e.c.m.remove(a); a.position.copy(_wa); a.quaternion.copy(_q1); a.scale.copy(_wb); G.escena.add(a); e.arM = null; e.obj.armM = a; { const dx = _wa.x - e.x, dz = _wa.z - e.z, l = Math.hypot(dx, dz) || 1, r = rayo(e.x, _wa.y, e.z, dx / l, 0, dz / l, l + .1, noMuro); if (r && r.c) { const k = Math.max(0, r.d - .14) / l; a.position.x = e.x + dx * k; a.position.z = e.z + dz * k; } } this.sue.push({ m: a, e, vx: e.vx * .5 + (o.dx || 0) * 1.5, vy: 1.6, vz: e.vz * .5 + (o.dz || 0) * 1.5, gx: (Math.random() - .5) * 9, gy: (Math.random() - .5) * 6, t: 0 }); }
    if (e.t.bes) { e.vx += (o.dx || 0) * 2.4; e.vz += (o.dz || 0) * 2.4; } else { o.fz = o.exp ? 6 : o.cc ? 3.2 : AR[o.arma] ? lim(1.6 + (AR[o.arma].perd ? AR[o.arma].dmg * 3.2 * (e.d < 9 ? 1.4 : .6) : AR[o.arma].dmg) * .022, 1.8, 7) : 3; e.trp = new Trapo(e, o); }
    e.ob = null; Restos.muere(e); if (!Eq.rxE) Gore.alMorir(e, o); if (Eq.on) Eq.murio(e, o); else if (o.otro) Mision.mato(e); else P.mato(e, o);
  },
  sue: [],
  // Armas que sueltan al morir: caen, giran y se quedan acostadas
  // Arma en el piso: si la culata o el cañón cruzan un muro, se recorre hasta caber
  arrima(m) {
    const g = m.geometry; if (!g.boundingBox) g.computeBoundingBox(); const b = g.boundingBox, ej = b.max.z - b.min.z >= b.max.x - b.min.x ? 'z' : 'x', y = m.position.y + .05; m.updateMatrixWorld(true); let ch = 0;
    for (const q of [b.min[ej], b.max[ej]]) { _wa.set(0, 0, 0); _wa[ej] = q; _wa.applyMatrix4(m.matrixWorld); const dx = _wa.x - m.position.x, dz = _wa.z - m.position.z, l = Math.hypot(dx, dz); if (l < .06) continue; const r = rayo(m.position.x, y, m.position.z, dx / l, 0, dz / l, l + .02, noMuro); if (r && r.c) { const k = l + .03 - r.d; if (!ocupado(m.position.x - dx / l * k, m.position.z - dz / l * k, y, y + .1, .05)) { m.position.x -= dx / l * k; m.position.z -= dz / l * k; ch = 1; } } } return ch;
  },
  sueltas(dt) { for (let i = this.sue.length - 1; i >= 0; i--) { const s = this.sue[i], m = s.m; if (s.fin) { if (!this.cue.includes(s.e) || s.e.obj.sinArma) { G.escena.remove(m); this.sue.splice(i, 1); } continue; } s.t += dt; s.vy -= 13 * dt; const x = m.position.x + s.vx * dt, z = m.position.z + s.vz * dt; if (!ocupado(x, z, m.position.y - .02, m.position.y + .1, .12)) { m.position.x = x; m.position.z = z; } else { s.vx *= -.3; s.vz *= -.3; } m.position.y += s.vy * dt; _q1.setFromEuler(_e1.set(s.gx * dt, s.gy * dt, 0, 'XYZ')); m.quaternion.multiply(_q1).normalize(); const y = piso(m.position.x, m.position.z, m.position.y + .2, .06, .2) + .035; if (m.position.y < y) { m.position.y = y; if (s.vy < -2) { Son.pon('i_metal', { x, y, z, v: .35, al: 22 }); s.vy *= -.28; s.vx *= .5; s.vz *= .5; s.gx *= .4; s.gy *= .5; } else { s.vy = 0; _e1.setFromQuaternion(m.quaternion, 'YXZ'); const q = _q1.setFromEuler(_e1.set(0, _e1.y, (Math.sin(_e1.z) >= 0 ? 1 : -1) * Math.PI / 2, 'YXZ')); m.quaternion.slerp(q, Math.min(1, dt * 14)); s.vx *= .8; s.vz *= .8; s.gx = s.gy = 0; this.arrima(m); s.q = (s.q || 0) + dt; if (s.q > .5) s.fin = 1; } _e1.order = 'XYZ'; } } },
  caer(e, dt) {
    e.cae += dt; if (e.trp) { e.trp.paso(dt); e.obj.x = e.x; e.obj.y = e.y + .3; e.obj.z = e.z; return; }
    const u = Math.min(1, e.cae / .62), k = 1 - Math.pow(1 - u, 2) + (u < 1 ? 0 : Math.sin(Math.min(1, (e.cae - .62) / .4) * Math.PI) * .03), m = e.c.m; const f = 1 - Math.min(1, dt * 4.5); e.vx *= f; e.vz *= f; mover(e, e.vx * dt, e.vz * dt, .25, .5, .4); for (const g of [0, Math.PI, 1.57, -1.57]) { const l = g === 0 || g === Math.PI ? .62 : .34, a = m.rotation.y + g, r = rayo(e.x, e.y + .22, e.z, Math.sin(a), 0, Math.cos(a), l, noMuro); if (r && r.c) mover(e, -Math.sin(a) * (l - r.d) * .5, -Math.cos(a) * (l - r.d) * .5, .2, .5, .4); } const y = piso(e.x, e.z, e.y, .2, .3); if (e.y > y + .03) { e.vy -= 16 * dt; e.y = Math.max(y, e.y + e.vy * dt); if (e.y === y) e.vy = 0; } else { e.y = y; e.vy = 0; } e.obj.x = e.x; e.obj.y = e.y + .3; e.obj.z = e.z;
    m.position.set(e.x, e.y + k * (e.ti === 'coyote' ? .16 : .42), e.z); m.rotation.y += e.vx * dt * .3 * (1 - u); m.rotation.z = k * (e.ti === 'coyote' ? 1.5 : Math.PI); e.c.u.amp.value = 0; if (e.cae > .55 && !e.pum) { e.pum = 1; Son.pon('caida', { x: e.x, y: e.y, z: e.z, al: 25, v: .7 }); Part.rafaga(e.x, e.y + .1, e.z, 5, 'polvo'); }
  },

  // ── Granadas, molotovs, rocas ──
  proyectiles(dt) {
    for (let i = this.pro.length - 1; i >= 0; i--) {
      const p = this.pro[i]; p.t -= dt; p.vy -= (p.g || 14) * dt; const l = Math.hypot(p.vx, p.vy, p.vz), d = l * dt, r = l > .01 ? rayo(p.x, p.y, p.z, p.vx / l, p.vy / l, p.vz / l, d + .06, B => B.t === 'vent' && B.ref.rota && !B.ref.tab) : null; p.gi = (p.gi || 0) + dt * 9;
      if (p.q === 'roca' && Math.hypot(P.x - p.x, P.z - p.z) < .75 && p.y > P.y && p.y < P.y + 2) { P.herir(22, p.x - p.vx, p.z - p.vz, 'golpe'); P.empuja(p.vx, p.vz, 6); p.t = -1; Part.rafaga(p.x, p.y, p.z, 14, 'polvo'); Son.pon('i_concreto', { x: p.x, y: p.y, z: p.z }); this.pro.splice(i, 1); continue; }
      if (r) {
        if (r.c && r.c.t === 'vent' && !r.c.ref.tab) { Vanos.vidrio(r.c.ref, p.vx * .1, p.vz * .1); }
        else if (p.q === 'molotov') { this.pro.splice(i, 1); if (p.vis) continue; Son.pon('molotov', { x: r.x, y: r.y, z: r.z, al: 60 }); this.fue.push({ x: r.x + r.nx * .3, y: r.y + .05, z: r.z + r.nz * .3, r: 3 * (p.en ? 1 : 1 + hv('artillero') / 100), t: 9 * (p.en ? 1 : 1 + hv('piromano') / 100), k: p.en ? 1 : 1 + hv('piromano', 1) / 100 }); this.ruido(r.x, r.z, 25); continue; }
        else if (p.q === 'roca') { Part.rafaga(r.x, r.y, r.z, 16, 'polvo'); Son.pon('i_concreto', { x: r.x, y: r.y, z: r.z }); this.pro.splice(i, 1); continue; }
        else { const q = p.vx * r.nx + p.vy * r.ny + p.vz * r.nz, b = .38; p.vx = (p.vx - 2 * q * r.nx) * (r.ny > .5 ? .62 : b); p.vz = (p.vz - 2 * q * r.nz) * (r.ny > .5 ? .62 : b); p.vy = (p.vy - 2 * q * r.ny) * b; p.x = r.x + r.nx * .07; p.y = r.y + r.ny * .07; p.z = r.z + r.nz * .07; if (l > 2) Son.pon('casquillo', { x: p.x, y: p.y, z: p.z, v: .8, r: .6 }); if (p.t < 0) { this.pro.splice(i, 1); if (!p.vis) p.en ? explota(p.x, p.y, p.z, 6, 170, { de: p.en }) : explota(p.x, p.y, p.z, 6 * (1 + hv('artillero') / 100), 170); } continue; }
      }
      p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.q === 'molotov' && Math.random() < .6) Part.rafaga(p.x, p.y + .1, p.z, 1, 'fuego'); if (p.t < 0) { this.pro.splice(i, 1); if (p.q === 'granada' && !p.vis) p.en ? explota(p.x, p.y, p.z, 6, 170, { de: p.en }) : explota(p.x, p.y, p.z, 6 * (1 + hv('artillero') / 100), 170); }
    }
  },
  fuegos(dt) {
    let c = 0; for (let i = this.fue.length - 1; i >= 0; i--) { const f = this.fue[i]; f.t -= dt; if (f.t < 0) { this.fue.splice(i, 1); continue; } const d = Math.hypot(P.x - f.x, P.z - f.z); c = Math.max(c, 1 - d / 22); if (d < 60) for (let k = 0; k < 2; k++) if (Math.random() < dt * 40) { const a = Math.random() * TAU, q = Math.sqrt(Math.random()) * f.r; Part.rafaga(f.x + Math.cos(a) * q, f.y + .1, f.z + Math.sin(a) * q, 1, Math.random() < .85 ? 'fuego' : 'humo'); } f.q = (f.q || 0) - dt; if (f.q < 0 && !f.vis) { f.q = .3; for (const e of this.l.slice()) if (Math.hypot(e.x - f.x, e.z - f.z) < f.r + .3 && Math.abs(e.y - f.y) < 2) this.dano(e, 17 * (f.k || 1), { fuego: 1 }); if (d < f.r && Math.abs(P.y - f.y) < 1.5) P.herir(6, f.x, f.z, 'fuego'); } } this.vozFuego = lim(c, 0, 1);
  }
};
window.Ent = Ent;
const _obj = { x: 0, z: 0 }, _wa = new THREE.Vector3(), _wb = new THREE.Vector3(), _wc = new THREE.Vector3(), _wd = new THREE.Vector3();

function explota(x, y, z, r, dmg, o = {}) {
  estalla(x, y, z, r); Marcas.pon(0, x, suelo(x, z) > y - .5 ? suelo(x, z) : y - .05, z, 0, 1, 0, 3.2); const d = Math.hypot(x - P.x, y - P.y, z - P.z); Son.tiro('explosion', 1, { x, y, z, al: 220, v: 1.3 }); if (d < 9) Son.aturde(600), setTimeout(() => Son.aturde(20000), 900); G.temblor = Math.max(G.temblor || 0, lim(1.6 - d / 16, 0, 1.4)); G.dest = { x, y: y + 1, z, t: .10, i: 90 };
  if (!o.vis) for (const e of Ent.l.slice()) { const q = Math.hypot(e.x - x, e.y + .8 - y, e.z - z); if (q < r) { const k = 1 - q / r, l = Math.hypot(e.x - x, e.z - z) || 1; if (o.de) Ent.hiere(e, dmg * (.35 + k), o.de, (e.x - x) / l, (e.z - z) / l, { exp: 1, ek: k }); else Ent.dano(e, dmg * (.35 + k), { dx: (e.x - x) / l, dz: (e.z - z) / l, emp: 2, exp: 1, ek: k }); if (e.hp > 0) Gore.metralla(e, x, y, z, k); } } if (!o.vis) Gore.explota(x, y, z, r); for (const c of Ent.cue) if (c.trp) { const q = Math.hypot(c.x - x, c.y - y, c.z - z); if (q < r) { const k = (1 - q / r) * 6, l = Math.hypot(c.x - x, c.z - z) || 1; c.trp.empuja(() => [(c.x - x) / l * k, k * (.5 + Math.random() * .6), (c.z - z) / l * k]); } } if (d < r * .85 && (!o.vis || o.en)) { P.herir(75 * (1 - d / r) * (P.auto || vista(x, y + .5, z, P.x, P.y + P.ojo * .8, P.z) ? 1 : .3), x, z, 'explosion'); P.empuja(P.x - x, P.z - z, 8 * (1 - d / r)); }
  if (!o.vis) choques(x - r * .6, z - r * .6, x + r * .6, z + r * .6, B => { if (B.t === 'puerta' && Math.abs(B.ref.y - y) < 2.5) { if (B.ref.dura < 2) Vanos.romper(B.ref); } else if (B.t === 'vent' && Math.abs(B.ref.y - y) < 3) { B.ref.tab = 0; Vanos.vidrio(B.ref); } }); if (!o.vis) Ent.ruido(x, z, 90);
}
// Explosión por etapas: destello, bola de fuego, anillo de polvo pegado al suelo, escombro y una columna que se lleva el viento
function estalla(x, y, z, r) {
  const s = Math.max(suelo(x, z), y - 1.2), k = r / 6, R = Math.random, d = Math.hypot(x - P.x, z - P.z), li = Ritmo.modo >= 2 ? .5 : 1; Part.una(x, y + .5, z, 0, 0, 0, 30, 20, 10, 1, 5 * k, .06, 0, 30); Part.una(x, y + .5, z, 0, 0, 0, 9, 4, 1.2, .7, 3.4 * k, .16, 0, 9);
  for (let i = 0; i < 11 * li; i++) { const a = R() * TAU, b = R(), v = 4 + R() * 6; Humo.pon(x + Math.cos(a) * .4, y + .3 + b * .4, z + Math.sin(a) * .4, { vx: Math.cos(a) * v * (1 - b * .5), vy: 1.5 + b * 7, vz: Math.sin(a) * v * (1 - b * .5), fr: 4.2, sub: 1, tam: (.55 + R() * .4) * k, cre: (2.2 + R() * 1.6) * k, dur: .9 + R() * .7, a: .97, ca: 5 + R(), en: 2.6, r: .12, g: .10, b: .09, vie: .2, ent: .015 }); }
  for (let i = 0; i < 13 * li; i++) { const a = i / 13 / li * TAU + R() * .4, v = 9 + R() * 5; Humo.pon(x + Math.cos(a) * .7, s + .25, z + Math.sin(a) * .7, { vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: .5, fr: 2.7, sub: .1, tam: .5 * k, cre: 1.9 * k, dur: 1.9 + R() * 1.4, a: .5, r: .68, g: .53, b: .38, sue: s, vie: .5, ent: .03 }); }
  for (let i = 0; i < 8 * li; i++) Humo.pon(x + (R() - .5), y + .7 + i * .22, z + (R() - .5), { vx: (R() - .5) * 1.4, vy: 2.5 + R() * 2.4, vz: (R() - .5) * 1.4, fr: 1.1, sub: 1 + i * .12, tam: (.6 + R() * .4) * k, cre: 1.15 * k, dur: 4.5 + R() * 4, a: .55, ca: i < 4 ? 2.4 : 0, en: 3, r: .17, g: .15, b: .135, vie: .75, ent: .06 });
  Chis.abre(x, y + .4, z, 0, .5, 0, 26, 12, 2, 1.0); Esq.abre(x, y + .3, z, 0, 1, 0, 20, 7.5, .05, [.42, .34, .26]); Aire.lz.push({ x, y: y + 1.3, z, al: 11 * k + 7, r: 46, g: 24, b: 9, V: .75, v: .75 }); if (d < 40) { Post.onda = { x, y: y + .5, z, t: 0, V: .42, r: 1.1 * lim(9 / (d + 2), .15, 1.3), f: lim(1.5 - d / 30, .2, 1) }; Post.gol = Math.max(Post.gol, lim(1.4 - d / 14, 0, 1)); } Vida.susto = 1;
}
// Cada superficie responde distinto
const POLV = { [T.LADRILLO]: [.60, .36, .27], [T.TURQUESA]: [.52, .62, .58], [T.ASFALTO]: [.34, .32, .30], [T.TABLA]: [.52, .41, .30], [T.PANEL]: [.52, .42, .32], [T.DUELA]: [.48, .37, .27], [T.ARENA]: [.78, .60, .42], [T.TIERRA]: [.64, .49, .35], [T.ESTUCO]: [.78, .72, .62], [T.ESTUV]: [.76, .68, .56], [T.ADOBE]: [.66, .48, .34], [T.LADPIN]: [.70, .58, .50], [T.LADAMA]: [.70, .55, .38], [T.CANTERA]: [.72, .64, .54], [T.SIDING]: [.66, .62, .56], [T.BLOCK]: [.60, .58, .55] };
function pega(r, k, s, dx, dy, dz, v, sang) {
  const R = Math.random, { x, y, z, nx, ny, nz } = r, X = x + nx * .04, Y = y + ny * .04, Z = z + nz * .04, c = POLV[k] || [.68, .63, .56], n = v < 1 ? .5 : 1; if (sang) return;
  // Rebote: la dirección de salida se inclina hacia donde iba la bala
  const q = dx * nx + dy * ny + dz * nz, rx = nx * .75 + (dx - 2 * q * nx) * .45, ry = ny * .75 + (dy - 2 * q * ny) * .45, rz = nz * .75 + (dz - 2 * q * nz) * .45;
  if (s === 'i_metal') { Chis.abre(X, Y, Z, rx, ry, rz, 9 * n | 0, 8, 1.1, .4); Part.una(X, Y, Z, 0, 0, 0, 14, 8, 3, 1, .26, .05); Humo.pon(X, Y, Z, { vx: nx * .8, vy: ny * .8 + .3, vz: nz * .8, tam: .04, cre: .4, dur: .7, a: .22, r: .6, g: .58, b: .55 }); return; }
  if (s === 'i_arena') { for (let i = 0; i < 2 * n; i++) Humo.pon(X, Y, Z, { vx: rx * .9 + (R() - .5) * .5, vy: ry * .9 + 2.2 + R() * 1.9, vz: rz * .9 + (R() - .5) * .5, fr: 3.4, tam: .09, cre: .75, dur: .8 + R() * .9, a: .55, es: .8, r: c[0], g: c[1], b: c[2], sue: r.suelo ? y : -1e9, vie: .5 }); for (let i = 0; i < 6 * n; i++) Part.una(X, Y, Z, rx * 1.4 + (R() - .5) * 1.8, 1.6 + R() * 2.8, rz * 1.4 + (R() - .5) * 1.8, c[0] * .42, c[1] * .38, c[2] * .36, 1, .018 + R() * .03, .5 + R() * .4, 9.5); return; }
  if (s === 'i_madera') { Esq.abre(X, Y, Z, rx, ry, rz, 5 * n | 0, 2.8, .022, [.62, .45, .28], 4); Humo.pon(X, Y, Z, { vx: nx * 1.6, vy: ny * 1.6 + .1, vz: nz * 1.6, fr: 4, tam: .05, cre: .5, dur: .9 + R() * .5, a: .36, r: c[0], g: c[1], b: c[2], vie: .3 }); return; }
  Esq.abre(X, Y, Z, rx, ry, rz, 4 * n | 0, 2.6, .024, [c[0] * .9, c[1] * .9, c[2] * .9]); Humo.pon(X, Y, Z, { vx: rx * 3.4, vy: ry * 3.4, vz: rz * 3.4, fr: 6, tam: .06, cre: .85, dur: .7 + R() * .4, a: .6, r: c[0], g: c[1], b: c[2], vie: .25, ent: .03 }); if (n === 1) { Humo.pon(X, Y, Z, { vx: nx * .7, vy: ny * .7 - .1, vz: nz * .7, fr: 2, sub: -.12, tam: .07, cre: .42, dur: 1.8 + R(), a: .28, r: c[0], g: c[1], b: c[2], vie: .35 }); if (R() < .3) Chis.abre(X, Y, Z, rx, ry, rz, 3, 6, 1, .25); }
}
// Impacto de bala según material
const MATE = { [T.METAL]: 'i_metal', [T.ACERO]: 'i_metal', [T.LAMINA]: 'i_metal', [T.TABLA]: 'i_madera', [T.PANEL]: 'i_madera', [T.DUELA]: 'i_madera', [T.COLCHON]: 'i_arena', [T.LONA]: 'i_arena', [T.ARENA]: 'i_arena', [T.TIERRA]: 'i_arena', [T.BLANCO]: 'i_madera', [T.SIDING]: 'i_madera', [T.CANAL]: 'i_metal', [T.CORTINA]: 'i_metal' };
function impacto(r, dx, dy, dz, v = 1, sang) { const c = r.c, k = r.suelo ? superficie(r.x, r.z) : c.t === 'puerta' ? T.TABLA : typeof c.ref === 'number' ? c.ref : T.HORMIGON, s = MATE[k] || 'i_concreto'; pega(r, k, s, dx, dy, dz, v, sang); if (!c || c.t !== 'puerta') Marcas.pon(0, r.x, r.y, r.z, r.nx, r.ny, r.nz, .11 + Math.random() * .05); Son.pon(s, { x: r.x, y: r.y, z: r.z, v: .5 * v, al: 30 }); if (Math.random() < .12) Son.pon('rebote', { x: r.x, y: r.y, z: r.z, v: .4, al: 40 }); }
