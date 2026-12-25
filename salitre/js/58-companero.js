'use strict';
// ───────── Compañero: el cuerpo visible de cada jugador en equipo ─────────
// Avatar y animaciones de artistas y de captura de movimiento (ver CREDITOS.txt), pasadas hueso por hueso a un solo
// esqueleto. Las manos toman cada arma con los mismos agarres medidos de la primera persona (FA[id].as y Gestos).
// Capas: piernas según la velocidad real → torso y brazos según el arma → arma al punto de mira → manos al arma.
class Companero {
  static COL = [['rojo', 0xc9402c], ['turquesa', 0x2fa9a6], ['mostaza', 0xdda12e], ['verde', 0x6f9a3a], ['morado', 0x8d62b8], ['hueso', 0xf2e8d4]];
  static ASIENTO = [.30, .07, -.10]; // del centro del Vocho al asiento del conductor
  static OJOS = 1.62;
  static async carga() { return this._c || (this._c = this._carga()); }
  static async _carga() {
    const b = await recurso('companero.bin'), n = new DataView(b).getUint32(0, true), H = this.H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), B = 4 + n, M = H.malla, v = (C, r) => new C(b.slice(B + r[0], B + r[0] + r[1]));
    const g = this.g = new THREE.BufferGeometry(), q = v(Int16Array, M.p), P_ = new Float32Array(M.n * 3); for (let i = 0; i < M.n; i++) for (let j = 0; j < 3; j++) P_[i * 3 + j] = q[i * 4 + j] / 32767 * M.es[j];
    g.setAttribute('position', new THREE.BufferAttribute(P_, 3)); g.setAttribute('normal', new THREE.BufferAttribute(v(Int8Array, M.nr), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(v(Uint16Array, M.uv), 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(v(Uint8Array, M.j), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(v(Uint8Array, M.w), 4, true)); g.setIndex(new THREE.BufferAttribute(v(Uint16Array, M.i), 1)); this.tin = v(Uint8Array, M.t);
    const t = new THREE.Texture(await aImagen(b.slice(B + H.t[0], B + H.t[0] + H.t[1]), 'image/jpeg')); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; t.needsUpdate = true; this.mat = lucir(new THREE.MeshLambertMaterial({ map: t, vertexColors: true }), .10, 14, 1);
    this.dat = new Int16Array(b.slice(B, B + H.t[0] - H.t[0] % 2)); this.N = H.no.length; const X = this.X = {}; H.no.forEach((k, i) => { X[k] = i; }); this.pa = Int8Array.from(H.pa);
    this.lp = new Float32Array(H.lp.flat()); this.bq = new Float32Array(H.bq.flat()); this.bp = new Float32Array(H.bp.flat()); this.inv = H.bq.map((q_, i) => new THREE.Matrix4().compose(new THREE.Vector3(...H.bp[i]), new THREE.Quaternion(...q_), new THREE.Vector3(1, 1, 1)).invert());
    this.bl = new Float32Array(this.N * 4); for (let i = 0; i < this.N; i++) { const p = this.pa[i]; if (p < 0) cq_(this.bq, i * 4, this.bl, i * 4); else { iq_(this.bq, p * 4, Q1, 0); mq_(Q1, 0, this.bq, i * 4, this.bl, i * 4); } }
    iq_(this.bq, 20, Q1, 0); vq_(Q1, 0, -.031, .085, .095, OJ); // ojo derecho en ejes de la cabeza
    this.ma = { L: new Float32Array(H.ma.L.flat()), R: new Float32Array(H.ma.R.flat()) }; for (const k in H.cl) { const c = H.cl[k]; c.q >>= 1; c.p >>= 1; if (c.a !== undefined) c.a >>= 1; } this.C = H.cl; this.gs = []; this.ejes = Brazos.H.ejes; this.L = [this.largo('L Thigh', 'L Calf'), this.largo('L Calf', 'L Foot'), this.largo('L UpperArm', 'L Forearm'), this.largo('L Forearm', 'L Hand')];
    { const c = this.C.qui, q = this.C_qui = new Float32Array(4); for (let j = 0; j < 4; j++) q[j] = this.dat[c.q + j] / 32767; nor_(q, 1); }
    const t0 = new Companero(0); this.pyT = this.bp[X['L Toe0'] * 3 + 1]; this.LE = {}; for (const [k, dx, dz] of [['and', 0, 1], ['trl', 0, 1], ['tro', 0, 1], ['spr', 0, 1], ['atl', 0, -1], ['atr', 0, -1], ['trr', 0, -1], ['iz', 1, 0], ['de', -1, 0], ['cad', 0, 1], ['cat', 0, -1], ['ciz', 1, 0], ['cde', -1, 0]]) this.LE[k] = t0.zancada(k, dx, dz);
    return this;
  }
  static largo(a, b) { const p = this.bp, i = this.X[a] * 3, j = this.X[b] * 3; return Math.hypot(p[i] - p[j], p[i + 1] - p[j + 1], p[i + 2] - p[j + 2]); }
  static geo(c) { // misma malla para todos; sólo cambia el color de camisa y gorra
    if (this.gs[c]) return this.gs[c]; const g = new THREE.BufferGeometry(), o = this.g; for (const k in o.attributes) g.setAttribute(k, o.attributes[k]); g.setIndex(o.index); const C_ = new THREE.Color(this.COL[c][1]), a = new Uint8Array(this.tin.length * 4).fill(255), f = i => Math.round(lim(i, 0, 1) * 255);
    for (let i = 0; i < this.tin.length; i++) if (this.tin[i]) { const m = this.tin[i] === 2 ? .06 : .30, y = (C_.r * .3 + C_.g * .6 + C_.b * .1) * .6 + .22; a[i * 4] = f(mez(C_.r, y, m)); a[i * 4 + 1] = f(mez(C_.g, y, m)); a[i * 4 + 2] = f(mez(C_.b, y, m)); } g.setAttribute('color', new THREE.BufferAttribute(a, 4, true)); return this.gs[c] = g;
  }
  // De cerca, la misma arma detallada de primera persona en una sola pieza; de lejos, la simplificada
  static fina(id) {
    const D = this.dets || (this.dets = {}); if (D[id] !== undefined) return D[id]; const M = Modelos.t[id]; if (!M.arte) return D[id] = null; const z = Armeria.piezas(id), ks = Object.keys(z); let nv = 0, ni = 0; for (const k of ks) { nv += z[k].attributes.position.count; ni += z[k].index.count; }
    const P_ = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Uint16Array(nv * 2), I = new (nv > 65535 ? Uint32Array : Uint16Array)(ni); let a = 0, b = 0;
    for (const k of ks) { const g = z[k], p = g.attributes.position.array, c = k === 'manija' && FA[id].cerr || [0, 0, 0], x = g.index.array, n = p.length / 3; P_.set(p, a * 3); if (c[0] || c[1] || c[2]) for (let i = 0; i < n; i++) { P_[(a + i) * 3] += c[0]; P_[(a + i) * 3 + 1] += c[1]; P_[(a + i) * 3 + 2] += c[2]; } N.set(g.attributes.normal.array.subarray(0, n * 4), a * 4); U.set(g.attributes.uv.array.subarray(0, n * 2), a * 2); for (let i = 0; i < x.length; i++) I[b + i] = x[i] + a; a += n; b += x.length; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P_, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2, true)); g.setIndex(new THREE.BufferAttribute(I, 1)); return D[id] = g;
  }
  constructor(color = 0) {
    const K = Companero, N = K.N, M = this.m = new THREE.Group(); M.rotation.order = 'YXZ'; this.col = color % K.COL.length; this.b = Array.from({ length: N }, () => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; });
    const s = this.ma = new THREE.SkinnedMesh(K.geo(this.col), K.mat); s.bindMode = 'detached'; s.bind(new THREE.Skeleton(this.b, K.inv), new THREE.Matrix4()); s.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 2.1); s.castShadow = s.receiveShadow = true; M.add(s);
    this.A = new Float32Array(N * 4); this.U = new Float32Array(22 * 4); this.Us = new Float32Array(56); this.Ap = new Float32Array(3); this.Up = new Float32Array(3); this.G = new Float32Array(N * 4); this.P = new Float32Array(N * 3); this.GA = new Float32Array(16); this.GU = new Float32Array(24); this.D = new Float32Array(120); this.Dm = new Float32Array(120); this.aq = new Float32Array(4); this.Wq = new Float32Array([0, 1, 0, 0]); this.Wp = new Float32Array(3); this.k = { p: new THREE.Vector3(), q: new THREE.Quaternion(), d: new Float32Array(23) }; this.o6 = new Float32Array(6);
    this.w = { loco: 1, air: 0, bar: 0, man: 0, mue: 0, cam: 0, arr: 0 }; this.te = {}; this.fase = Math.random(); this.f0 = Math.random() * 9; this.vF = this.vL = this.v = 0; this.cr = this.z = this.wB = this.wX = this.wE = this.am = 0; this.rx = 0; this.dir = 0; this.gi = 0; this.py = null; this.dn = ''; this.t = 0; this.tT = 9; this.tG = 9; this.rk = 0; this.rv = 0; this.cz = 0; this.lad = 0; this.nva = 1; this.id = null; this.an = [{ x: 0, z: 0, gx: 0, gz: 0 }, { x: 0, z: 0, gx: 0, gz: 0 }]; this.arma = new THREE.Mesh(); this.arma.matrixAutoUpdate = false; this.arma.castShadow = true; this.arma.visible = false; M.add(this.arma); this.wL = 1;
  }
  // Suma un clip con peso w al acumulador (pose local). u va de 0 a 1
  mete(n, u, w, Q, P_, nb = 22) {
    const c = Companero.C[n], D = Companero.dat; if (!c || w < .001) return; u = c.c ? u - Math.floor(u) : lim(u, 0, 1); const x = u * c.n, i = Math.min(c.n - 1, x | 0), f = x - i, e = 1 - f, a = c.q + i * c.b * 4, b = a + c.b * 4, k = w / 32767;
    for (let j = 0, z = nb * 4; j < z; j += 4) { const X_ = D[a + j] * e + D[b + j] * f, Y = D[a + j + 1] * e + D[b + j + 1] * f, Z = D[a + j + 2] * e + D[b + j + 2] * f, W = D[a + j + 3] * e + D[b + j + 3] * f, s = Q[j] * X_ + Q[j + 1] * Y + Q[j + 2] * Z + Q[j + 3] * W < 0 ? -k : k; Q[j] += X_ * s; Q[j + 1] += Y * s; Q[j + 2] += Z * s; Q[j + 3] += W * s; }
    if (P_) { const p = c.p + i * 3; for (let j = 0; j < 3; j++) P_[j] += (D[p + j] * e + D[p + 3 + j] * f) * 1e-4 * w; }
  }
  // Cuánto avanza de verdad un ciclo: la velocidad del pie mientras está plantado
  zancada(n, dx, dz) {
    const K = Companero, G = this.G, P_ = this.P, V = [], T = [[], []], M = 48; for (let i = 0; i <= M; i++) { this.A.fill(0); this.Ap.fill(0); this.mete(n, i / M, 1, this.A, this.Ap); nor_(this.A, 22); cq_(this.A, 0, G, 0); P_.set(this.Ap); for (let j = 14; j < 22; j++) mq_(G, K.pa[j] * 4, this.A, j * 4, G, j * 4); this.cuelga(14, 22); for (let l = 0; l < 2; l++) { const a = (17 + l * 4) * 3; T[l].push([P_[a], P_[a + 1], P_[a + 2]]); } }
    for (let l = 0; l < 2; l++) { const mn = Math.min(...T[l].map(t => t[1])); for (let i = 0; i < M; i++) if ((T[l][i][1] + T[l][i + 1][1]) / 2 < mn + .022) V.push(-((T[l][i + 1][0] - T[l][i][0]) * dx + (T[l][i + 1][2] - T[l][i][2]) * dz) * M); } V.sort((a, b) => a - b); return Math.max(.3, V[V.length * .6 | 0] || 1);
  }
  dedosDe(n, u, l) { const c = Companero.C[n], D = Companero.dat, i = Math.round(lim(u, 0, 1) * c.n), a = c.q + i * c.b * 4 + 88, o = l ? 60 : 0; for (let j = 0; j < 60; j++) this.Dm[o + j] = D[a + o + j] / 32767; }
  // Dedos de la primera persona (23 ángulos) → dedos del avatar. l: 0 izquierda, 1 derecha
  dedosFP(d, l) {
    const C_ = Companero.ma[l ? 'R' : 'L'], E = Companero.ejes, o = l ? 60 : 0, O = this.Dm;
    for (let f = 0; f < 5; f++) {
      iq_(C_, 0, Q3, 0); let pre = 0; for (let k = 0; k < 3; k++) {
        const e = E[f], a = d[f * 3 + k] * .5, s = Math.sin(a); Q1[0] = e[0] * s; Q1[1] = e[1] * s; Q1[2] = e[2] * s; Q1[3] = Math.cos(a);
        if (!k) { if (f === 4) { _ce.set(d[15], d[16], d[17], 'YXZ'); _cq.setFromEuler(_ce); Q2[0] = _cq.x; Q2[1] = _cq.y; Q2[2] = _cq.z; Q2[3] = _cq.w; } else { const h = (d[18] * (1.5 - f) * .5 + d[19 + f]) * .5; Q2[0] = Math.sin(h); Q2[1] = Q2[2] = 0; Q2[3] = Math.cos(h); } mq_(Q2, 0, Q1, 0, Q1, 0); }
        if (!l) { Q1[1] = -Q1[1]; Q1[2] = -Q1[2]; } if (pre) mq_(Q4, 0, Q1, 0, Q4, 0); else { cq_(Q1, 0, Q4, 0); pre = 1; }
        mq_(Q4, 0, C_, (1 + f * 3 + k) * 4, Q5, 0); mq_(Q3, 0, Q5, 0, O, o + (f * 3 + k) * 4); iq_(Q5, 0, Q3, 0);
      }
    }
  }
  ponArma(id) {
    const T = Modelos.t[id], f = typeof FA !== 'undefined' && FA[id]; this.id = id; this.f = f || null; this.T = T; const v = T && T.g && f && f.as && f.as.ag; this.ti = !v ? 'nada' : f.ti; this.arma.visible = false; this.con = !!v; if (!v) return; this.arma.geometry = T.g; this.arma.material = T.mat; this.cer = 0; const a = f.as.ag, p = f.as.ap; this.gP = a.p; this.gQ = a.q; this.lP = p ? p.p : null; this.lQ = p ? p.q : null; this.dR = f.as.gat || f.as.puno; this.dL = f.as.guarda || f.as.pistola2 || f.as.punoI || null; this.pis = f.ti === 'pistola' || f.ti === 'revolver'; this.filo = f.ti === 'filo' || f.ti === 'dos'; this.cul = T.mx[2] - a.p[2];
  }
  // ── Avisos de una sola vez ──
  tira() { this.tT = 0; const m = { r870: 1.7, m82: 2.4, r700: 1.8, w94: 1.5, m29: 1.7, m60: 1.1, m1911: 1.1 }[this.id] || .8; this.rv += 7 * m; this.lad = (Math.random() - .5) * m; const y = { r870: .5, w94: .55, r700: .95 }[this.id]; if (y && !this.f.sinY) { this.ciT = -.10; this.ciD = y; } }
  golpe(t) {
    this.tG = 0; const n = this.nG = (this.nG || 0) + 1; if (t === 'lanza') this.ac = [['lan', .03, .66, .80]]; else if (t === 'culata' && !this.filo && this.con) this.ac = [['g', 0, 1, .56]]; else if (this.ti === 'dos' && this.id === 'bate') this.ac = [['tal', .05, .62, .55]]; else if (this.con && this.filo) this.ac = n & 1 ? [['ta', .15, 1, .28], ['tar', 0, .42, .30]] : [['tb', .1, 1, .32], ['tbr', 0, .4, .32]]; else this.ac = n & 1 ? [['jab', .10, .85, .52]] : [['cru', .10, .80, .60]]; this.acT = 0; this.acF = 1; this.acL = t === 'lanza'; this.acC = t === 'culata' && this.con && !this.filo;
  }
  boca(v) { const T = this.T; if (!this.con || this.filo) return v.set(this.m.position.x, this.m.position.y + 1.3, this.m.position.z); this.m.updateMatrixWorld(); return v.set(0, this.f.bo || 0, T.mn[2] - (this.si ? .15 : 0)).applyMatrix4(this.arma.matrixWorld); }
  // Al irse un jugador: suelta lo que es sólo suyo (malla, textura y armas se comparten)
  fuera() { if (this.m.parent) this.m.parent.remove(this.m); this.ma.skeleton.dispose(); }
  // ── Un cuadro ──
  paso(dt, s) {
    const K = Companero, X = K.X, w = this.w, A = this.A, U = this.U, G = this.G, P_ = this.P; dt = Math.min(dt, .1); this.t += dt; const t = this.t + this.f0, sv = (a, b, r) => a + (b - a) * (this.nva ? 1 : 1 - Math.exp(-dt * r));
    // Cambio de arma: baja, cambia y sube
    const pide = s.arma || 'punos'; if (pide !== this.id) { if (this.nva || !this.con && !this.tc) this.ponArma(pide), this.tc = this.nva ? 0 : .16; else if (!(this.tc < 0)) this.tc = -.17; } if (this.tc < 0) { this.tc += dt; if (this.tc >= 0) { this.ponArma(pide); this.tc = .16; } } else if (this.tc > 0) this.tc -= dt; if (s.camb && !this.cam0 && !(this.tc < 0) && !(this.tc > 0)) this.tc = .2; this.cam0 = s.camb; this.si = s.sil && this.pis;
    const oc = s.muerto ? 'mue' : s.auto ? 'man' : s.cama ? 'cam' : s.desl ? 'bar' : !s.suelo ? 'air' : s.mec && (s.aga || s.rx < -.3) ? 'arr' : 'loco'; if (oc !== this.oc) { if (oc === 'loco' && this.oc === 'air' && this.te.air > .22) { this.cz = Math.min(1, .35 + this.te.air * .6); this.czT = 0; } this.te[oc] = 0; if (oc === 'air') this.sube = !s.vy || s.vy > 0; this.oc = oc; }
    let su = 0; for (const k in w) { const r = k === 'mue' ? 9 : oc === 'man' || oc === 'cam' ? 30 : oc === 'bar' ? 13 : oc === 'arr' ? 7 : 10; w[k] = sv(w[k], k === oc ? 1 : 0, r); if (w[k] < .004) w[k] = 0; su += w[k]; this.te[k] = (this.te[k] || 0) + dt; } for (const k in w) w[k] /= su;
    // Velocidad en el marco del cuerpo
    const sa = Math.sin(s.a), ca = Math.cos(s.a), vx = s.suelo && !s.auto ? s.vx : this.vF * sa * .9 + this.vL * ca * .9, vz = s.suelo && !s.auto ? s.vz : this.vF * ca * .9 - this.vL * sa * .9; this.vF = sv(this.vF, vx * sa + vz * ca, 14); this.vL = sv(this.vL, vx * ca - vz * sa, 14); const v = this.v = Math.hypot(this.vF, this.vL); this.cr = sv(this.cr, s.aga && oc !== 'bar' ? 1 : 0, 9); this.rx = sv(this.rx, lim(s.rx || 0, -1.45, 1.45), 22);
    // Piernas: rumbo, y cuánto giran las caderas hacia él
    let rum = Math.atan2(this.vL, this.vF); const atras = Math.abs(rum) > 1.95, rr = atras ? aj_(rum - Math.PI) : rum, gm = lim(rr, -.85, .85) * suave(.9, 3, v) * (1 - this.cr * .4); if (this.py === null) this.py = s.a; const am = sv(this.am, v > .25 ? 1 : 0, 9); this.am = am;
    if (v > .25) { this.py = s.a + (this.gi = sv(this.gi, gm, 10)); this.gt = 0; } else { const d = aj_(s.a - this.py); if (Math.abs(d) > .95) this.gt = 1; if (this.gt) { const q = lim(Math.abs(d) * 7, 1.5, 6) * dt; if (Math.abs(d) <= q + .03) { this.py = s.a; this.gt = 0; } else this.py += Math.sign(d) * q; } this.gi = lim(aj_(this.py - s.a), -1.15, 1.15); this.py = s.a + this.gi; } const gi = this.gi, pas = Math.max(am, this.pas = sv(this.pas || 0, this.gt ? .8 : 0, 10));
    // Pesos de cada rumbo según lo que avanza su zancada: así la suma de pasos apunta justo a donde se mueve
    const ps = aj_(rum - gi), cp = Math.cos(ps), sp = Math.sin(ps), E = K.LE, L = this.li || (this.li = []), cu = this.cr, pi = 1 - cu; let nl = 0, sL = 0, sf = 0, sv0 = 0;
    const S1 = suave(.9, 1.75, v), S2 = lim((v - 1.9) / 2.9, 0, 1), S3 = this.s3 = sv(this.s3 || 0, v > (this.s3 > .5 ? 6.85 : 7.15) ? 1 : 0, 7), B1 = suave(.7, 1.1, v), B2 = lim((v - 1.4) / 2.6, 0, 1), tot = (a, b, c, d) => a * (1 - S1) + S1 * (b * (1 - S2) + S2 * (c * (1 - S3) + d * S3)), toa = (a, b, c) => a * (1 - B1) + B1 * (b * (1 - B2) + c * B2);
    const Ld = cp >= 0 ? pi * tot(E.and, E.trl, E.tro, E.spr) + cu * E.cad : pi * toa(E.atl, E.atr, E.trr) + cu * E.cat, Ls = sp >= 0 ? pi * E.iz + cu * E.ciz : pi * E.de + cu * E.cde, ka = Math.abs(cp) / Ld, kb = Math.abs(sp) / Ls, kt = ka + kb || 1, wd = ka / kt, ws = kb / kt; sL = 1 / kt;
    const cl = (n, x, f) => { if (x < .003) return; const e = L[nl] || (L[nl] = [0, 0]); e[0] = n; e[1] = x; nl++; sf += x * f; };
    if (cp >= 0) { const f = wd * pi; cl('and', f * (1 - S1), .78); cl('trl', f * S1 * (1 - S2), 1.25); cl('tro', f * S1 * S2 * (1 - S3), 1.38); cl('spr', f * S1 * S2 * S3, 1.60); cl('cad', wd * cu, 1.25); } else { const f = wd * pi; cl('atl', f * (1 - B1), .78); cl('atr', f * B1 * (1 - B2), 1.4); cl('trr', f * B1 * B2, 1.34); cl('cat', wd * cu, 1.35); }
    if (sp >= 0) { cl('iz', ws * pi, 1.5); cl('ciz', ws * cu, 1.4); } else { cl('de', ws * pi, 1.5); cl('cde', ws * cu, 1.4); }
    const st = sL || 1, vq = Math.max(v, .35), fr = sf * Math.pow(lim(vq / (sf * st), .35, 4), .55), zk = this.gt || v < .25 ? .22 : lim(v / (fr * st), .2, 2.2); this.fase = (this.fase + dt * Math.max(fr, this.gt ? 1.3 : 0) * (pas > .02 ? 1 : 0)) % 1; const fa = this.fase;
    // ── Pose de cuerpo entero ──
    A.fill(0); this.Ap.fill(0); const wl = w.loco; if (wl) { for (let i = 0; i < nl; i++) this.mete(L[i][0], fa, L[i][1] * pas * wl, A, this.Ap); const q = (1 - pas) * wl; this.mete('qui', t / 2.5, q * pi, A, this.Ap); this.mete('aga', t / 2.93, q * cu, A, this.Ap); }
    if (w.air) { const u = this.te.air, h = this.sube ? suave(.25, .62, u) : 1; this.mete('sal', .36 + u * .75, w.air * (1 - h), A, this.Ap); this.mete('air', u / 2.5, w.air * h, A, this.Ap); }
    if (w.bar) { const u = this.te.bar, h = suave(.12, .34, u); this.mete('bar0', .45 + u * 1.7, w.bar * (1 - h), A, this.Ap); this.mete('bar', u / 2, w.bar * h, A, this.Ap); }
    if (w.man) this.mete('man', t / 1.67, w.man, A, this.Ap); if (w.mue) this.mete('mue', this.te.mue / 2.4, w.mue, A, this.Ap); if (w.cam) this.mete('cam', 0, w.cam, A, this.Ap); if (w.arr) this.mete('arr', .16 + pp_(t * .19) * .62, w.arr, A, this.Ap);
    if (this.cz > 0) { this.czT += dt; const u = this.czT, e = this.cz * (1 - suave(.10, .5, u)) * (1 - pas * .45); if (e > .01) { esc_(A, 22, 1 - e); for (let j = 0; j < 3; j++) this.Ap[j] *= 1 - e; this.mete('cae', .02 + u * .8, e, A, this.Ap); } else this.cz = 0; } nor_(A, 22);
    // ── Pose de brazos y torso ──
    this.tT += dt; this.tG += dt; const libre = oc === 'loco' || oc === 'air' || oc === 'bar', fu = this.con && !this.filo, cc = this.tc < 0 ? 0 : this.tc > 0 ? lim(1 - this.tc / .16, 0, 1) : 1, pel = this.filo && this.tG < 2.6 || !this.con && this.tG < 2.2, tB = libre && !s.mec && (fu ? (this.pis && s.corre && v > 4.5 && !s.rec ? 0 : cc) : pel && !s.corre ? cc : 0); this.wB = sv(this.wB, tB, fu ? 13 : 9); this.z = sv(this.z, fu && !s.corre && !s.rec && (s.ads || this.tT < 1.7) ? 1 : s.desl ? .8 : s.rec ? .30 : s.corre && v > 4 ? .12 : .26, s.ads || this.tT < .3 ? 16 : 7);
    const z = this.z; let wX = 0, ax = null, au = 0; if (this.ac) { this.acT += dt; let q = this.acT, tot = 0; for (const a of this.ac) tot += a[3]; for (const a of this.ac) { if (q < a[3]) { ax = a; au = mez(a[1], a[2], q / a[3]); break; } q -= a[3]; } this.acF = lim(this.acF + (libre ? 9 : -9) * dt, 0, 1); if (!ax || this.acF <= 0) { this.ac = null; ax = null; } else wX = suave(0, .07, this.acT) * (1 - suave(tot - .16, tot, this.acT)) * this.acF; } const mecP = libre && s.mec ? 1 : 0; this.wM = sv(this.wM || 0, mecP, 8);
    U.fill(0); this.Up.fill(0); const wB = this.wB, wU = Math.max(wB, wX, this.wM), wb = Math.max(.002, 1 - Math.max(this.acL || this.acC ? 0 : wX, this.wM)); if (fu) { if (this.pis) { this.mete('pq', t / 1.67, (1 - z) * wb * .4, U); this.mete('pad', 0, (1 - z) * wb * .6, U); this.mete('pan', 0, z * wb, U); } else { this.mete('rb', t / 6, (1 - z) * wb, U); this.mete('re', .5, z * wb, U); } } else if (this.con) this.mete('eq', t / 1.67, wb, U); else this.mete('jab', .02, wb, U); if (wX && !this.acL && !this.acC) this.mete(ax[0], au, wX, U); if (this.wM > .01) this.mete('arr', .16 + pp_(t * .19) * .62, this.wM * (this.acL || this.acC ? 1 : 1 - wX), U); nor_(U, 22); this.suaviza(U, this.Us, 14, dt);
    this.Ap[1] += w.bar * .075 + w.cam * .13; // apoya la espalda en el piso y en el colchón
    // ── Globales: cadera, columna, cabeza ──
    const gx = gi * (1 - Math.max(w.man, w.cam, w.mue)); ry_(gx, Q1); mq_(Q1, 0, A, 0, G, 0); const cy = Math.cos(gx), sy = Math.sin(gx), px = this.Ap[0], pz = this.Ap[2]; P_[0] = px * cy + pz * sy; P_[1] = this.Ap[1]; P_[2] = -px * sy + pz * cy; const GA = this.GA, GU = this.GU; cq_(A, 0, GA, 0); cq_(U, 0, GU, 0);
    for (let i = 1; i < 4; i++) { mq_(GA, (i - 1) * 4, A, i * 4, GA, i * 4); mq_(GU, (i - 1) * 4, U, i * 4, GU, i * 4); } mq_(GU, 12, U, 16, GU, 16); mq_(GU, 16, U, 20, GU, 20);
    let tw = 0; if (wX) { if (this.acC) { this.cl_(au); tw = this.o6[4] * .38; } else if (this.acL) { this.espejo(au); tw = this.twL * .6; } else { iq_(K.C_qui, 0, Q1, 0); mq_(U, 0, Q1, 0, Q2, 0); const d = -.62 * aj_(2 * Math.atan2(Q2[1], Q2[3])) * wX; ry_(d, Q1); for (let i = 1; i < 6; i++) mq_(Q1, 0, GU, i * 4, GU, i * 4); } } this.tw = sv(this.tw || 0, tw * wX, 24);
    this.rv -= (this.rk * 420 + this.rv * 27) * dt; this.rk += this.rv * dt; const rk = this.rk, mr = 1 - Math.max(w.man, w.cam, w.mue, w.arr), inc = lim(this.rx, -1.05, 1.05) * mr, ag = (this.cr * .36 + suave(3.5, 7, v) * .24) * wB * wl;
    for (let i = 1; i < 4; i++) { const f = FR[i], h = wU * HO[i]; sl_(GA, i * 4, GU, i * 4, h, G, i * 4); ry_(gx * (1 - f) + this.tw * f, Q1); mq_(Q1, 0, G, i * 4, G, i * 4); rx_(-inc * PI_[i] * mez(.55, 1, Math.max(wU, .2)) + ag * f - rk * .10 * f, Q1); mq_(Q1, 0, G, i * 4, G, i * 4); }
    { sl_(A, 16, U, 16, wU, Q1, 0); mq_(G, 12, Q1, 0, G, 16); sl_(A, 20, U, 20, wU, Q1, 0); mq_(G, 16, Q1, 0, G, 20); // cabeza: mira a donde mira el jugador
      const wc = mr * (wX && !this.acC ? .75 : .92); if (wc > .01) { mq_(BC, 0, K.bq, 20, Q2, 0); sl_(Q2, 0, GU, 20, fu ? wB * z * .8 : 0, Q2, 0); rx_(-this.rx * .92, Q1); mq_(Q1, 0, Q2, 0, Q2, 0); sl_(G, 20, Q2, 0, wc, G, 20); iq_(G, 12, Q1, 0); sl_(G, 12, G, 20, .5, G, 16); const nb = this._n || (this._n = new Float32Array(4)); iq_(K.bq, 12, Q3, 0); mq_(Q3, 0, K.bq, 16, nb, 0); mq_(G, 12, nb, 0, Q3, 0); iq_(K.bq, 20, Q4, 0); mq_(Q4, 0, K.bq, 16, Q4, 0); mq_(G, 20, Q4, 0, Q5, 0); sl_(Q3, 0, Q5, 0, .45, G, 16); } }
    // Brazos: locales mezclados y colgados del pecho
    for (let i = 6; i < 14; i++) { const p = K.pa[i]; sl_(A, i * 4, U, i * 4, wU, Q1, 0); mq_(G, p * 4, Q1, 0, G, i * 4); }
    if (wX && this.acL) for (let i = 6; i < 10; i++) { const p = K.pa[i]; iq_(G, p * 4, Q1, 0); mq_(Q1, 0, G, i * 4, Q1, 0); sl_(Q1, 0, this.lz, i * 4, wX, Q1, 0); mq_(G, p * 4, Q1, 0, G, i * 4); }
    for (let i = 14; i < 22; i++) mq_(G, K.pa[i] * 4, A, i * 4, G, i * 4);
    // ── Piernas: zancada ajustada a la velocidad real, el pie apoyado no patina ──
    this.cuelga(1, 6); this.cuelga(14, 22); const bk = pas * wl, baj = -cu * wl * mez(.05, .36, bk * am), ux = Math.sin(rum), uz = Math.cos(rum); this.hb = sv(this.hb || 0, baj, 12);
    const ox0 = s.x - (this.x0 ?? s.x), oz0 = s.z - (this.z0 ?? s.z); this.x0 = s.x; this.z0 = s.z; const salto = Math.abs(ox0) + Math.abs(oz0) > 1.2 || this.nva, pisa = s.suelo && wl > .5;
    for (let l = 0; l < 2; l++) {
      const m = 14 + l * 4, c = m + 1, p = m + 2, F = this.an[l], tx = P_[(p + 1) * 3] - P_[p * 3], ty = P_[(p + 1) * 3 + 1] - P_[p * 3 + 1], tz = P_[(p + 1) * 3 + 2] - P_[p * 3 + 2], ax_ = P_[p * 3], az = P_[p * 3 + 2], q = (ax_ * ux + az * uz) * (zk - 1) * bk * (s.suelo ? 1 : .6); T3[0] = ax_ + ux * q; T3[2] = az + uz * q; const pt = P_[p * 3 + 1] + ty; T3[1] = P_[p * 3 + 1] + (pisa ? Math.max(0, K.pyT - .012 - pt) : 0);
      // El pie apoyado se queda donde pisó
      const lx = T3[0] + tx, lz = T3[2] + tz, gx_ = s.x + lx * ca + lz * sa, gz_ = s.z - lx * sa + lz * ca; if (salto) { F.x = F.z = 0; } else if (pisa && pt < K.pyT + .035) { F.x -= gx_ - F.gx; F.z -= gz_ - F.gz; const d = Math.hypot(F.x, F.z), mx = .16; if (d > mx) { F.x *= mx / d; F.z *= mx / d; } } else { const e = Math.exp(-dt * 13); F.x *= e; F.z *= e; } F.gx = gx_; F.gz = gz_; if (w.man > .01) { T3[1] = mez(T3[1], .41, w.man); T3[2] += .20 * w.man; } // en el Vocho los pies van sobre el piso del coche
      T3[0] += F.x * ca - F.z * sa; T3[2] += F.x * sa + F.z * ca;
      if (!l) P_[1] += this.hb; this.cad(m); this.dos(m, c, p, T3[0], T3[1], T3[2], K.L[0], K.L[1], this.hb);
    }
    this.cuelga(1, 14); this.cuelga(17, 18); this.cuelga(21, 22);
    // ── Arma ──
    const ar = this.arma, W = this.Wq, Wp = this.Wp, ma = K.ma, nA = this.con && !s.auto && !s.cama && this.wM < .5 && w.arr < .5 && !(s.muerto && this.te.mue > 9e9); ar.visible = nA; let izq = 0; if (this.con && T_dist(s) < (this.cer ? 14 : 11) !== !!this.cer) { this.cer = this.cer ? 0 : 1; ar.geometry = this.cer && K.fina(this.id) || this.T.g; } if (this.con) {
      iq_(ma.R, 0, Q1, 0); mq_(G, 52, Q1, 0, Q2, 0); Q3.set(this.gQ); iq_(Q3, 0, Q4, 0); mq_(Q2, 0, Q4, 0, W, 0); let dx = 0, dy = 0, dz = 0;
      if (fu && wB > .01) {
        if (this.pis) { Q5[0] = 0; Q5[1] = 1; Q5[2] = 0; Q5[3] = 0; rx_(-this.rx * mez(.8, 1, z) + .62 * (1 - z), Q1); mq_(Q1, 0, Q5, 0, Q5, 0); } else { this.armaDe('rb', t / 6, Q5); iq_(GU, 12, Q1, 0); mq_(G, 12, Q1, 0, Q1, 0); mq_(Q1, 0, Q5, 0, Q5, 0); if (z > .01) { this.armaDe('re', .5, Q4); rx_(-this.rx, Q1); Q4[0] = 0; Q4[1] = 1; Q4[2] = 0; Q4[3] = 0; mq_(Q1, 0, Q4, 0, Q4, 0); sl_(Q5, 0, Q4, 0, z, Q5, 0); } }
        sl_(W, 0, Q5, 0, wB, W, 0);
        // La culata va al hombro: cada arma se acerca o aleja según su largo
        const S = X['R UpperArm'] * 3, H_ = 39; vq_(W, 0, 0, 0, -1, T3); const ade = (P_[H_] - P_[S]) * T3[0] + (P_[H_ + 1] - P_[S + 1]) * T3[1] + (P_[H_ + 2] - P_[S + 2]) * T3[2]; if (!this.pis) { const q = lim(Math.max(this.cul + .055, .17) - ade, -.22, .24) * wB * mez(.35, 1, z); dx += T3[0] * q; dy += T3[1] * q; dz += T3[2] * q; }
        // La línea de mira pasa por el ojo derecho al encarar
        if (z > .02) { vq_(G, 20, OJ[0], OJ[1], OJ[2], T2); const ex = P_[15] + T2[0], ey = P_[16] + T2[1], ez = P_[17] + T2[2]; vq_(W, 0, this.gP[0], this.gP[1] - (this.f.mi || .1), this.gP[2], T2); const mx = P_[H_] + dx - T2[0], my = P_[H_ + 1] + dy - T2[1], mz_ = P_[H_ + 2] + dz - T2[2]; let kx = ex - mx, ky = ey - my, kz = ez - mz_; const o = kx * T3[0] + ky * T3[1] + kz * T3[2]; kx -= T3[0] * o; ky -= T3[1] * o; kz -= T3[2] * o; const e = wB * suave(.1, .95, z), h = this.pis ? 1 : .62 - .3 * suave(.2, 1, -this.rx); const l = this.pis ? 1 : .5; dx += kx * e * l; dy += ky * e * h; dz += kz * e * l; }
        // Retroceso
        const re = rk * .20 * wB; dx -= T3[0] * re; dy -= T3[1] * re; dz -= T3[2] * re; vq_(W, 0, 1, 0, 0, T2); aq_(T2, rk * .30 * wB, Q1); mq_(Q1, 0, W, 0, W, 0);
      }
      // Recarga y cerrojo: gestos de primera persona sobre esta misma arma
      const Ge = typeof Gestos !== 'undefined' ? Gestos : null; let T = null, u = 0; if (s.rec && fu && Ge) { if (!this.rec0) this.tR = 0; const D = Math.max(.3, s.recD || 2); this.tR += dt; T = Ge.de(this.id, 'r') || null; if (this.tR > D) this.tR -= D; u = this.tR / D; if (!T) { T = 0; } } else if (this.ciD) { this.ciT += dt; if (this.ciT > this.ciD) this.ciD = 0; else if (this.ciT > 0 && Ge) { T = Ge.de(this.id, 'y'); u = this.ciT / this.ciD; } } this.rec0 = s.rec;
      if (T) { Ge.arma(T, u, this.o6); const o = this.o6, k = wB * (s.rec ? .8 : .5), an = Math.hypot(o[3], o[4], o[5]); if (an > .001) { T2[0] = -o[3] / an; T2[1] = o[4] / an; T2[2] = -o[5] / an; aq_(T2, an * k, Q1); mq_(Q1, 0, W, 0, W, 0); } dx -= o[0] * k; dy += o[1] * k * .7; dz -= o[2] * k; }
      if (wX && this.acC) { this.cl_(au); const o = this.o6, k = wX * wB, an = Math.hypot(o[3], o[4] * .7, o[5]); if (an > .001) { T2[0] = -o[3] / an; T2[1] = o[4] * .7 / an; T2[2] = -o[5] / an; aq_(T2, an * k, Q1); mq_(Q1, 0, W, 0, W, 0); } dx -= o[0] * k; dy += (o[1] + .10 * Math.sin(au * Math.PI)) * k; dz -= o[2] * 1.2 * k; }
      // A dos manos el arma se acerca lo que haga falta para que el otro brazo sí alcance su lugar en el mango
      if (this.id === 'bate' && this.iz > .01 && this.lP) { const g = this.gP, l = this.lP; vq_(W, 0, l[0] - g[0], l[1] - g[1], l[2] - g[2], T2); const x = P_[39] + dx + T2[0] - P_[21], y = P_[40] + dy + T2[1] - P_[22], z = P_[41] + dz + T2[2] - P_[23], d = Math.hypot(x, y, z), mx = (K.L[2] + K.L[3]) * .96; if (d > mx) { const e = (d - mx) / d * Math.min(1, this.iz * 1.15); dx -= x * e; dy -= y * e; dz -= z * e; } }
      const hx = P_[39] + dx, hy = P_[40] + dy, hz = P_[41] + dz; Q3.set(this.gQ); mq_(W, 0, Q3, 0, Q4, 0); let wr = null; if (T && T.d) { wr = Ge.mano(T, u, T.d, this.k); }
      vq_(W, 0, this.gP[0], this.gP[1], this.gP[2], T2); Wp[0] = hx - T2[0]; Wp[1] = hy - T2[1]; Wp[2] = hz - T2[2];
      if (wr) { vq_(W, 0, wr.p.x, wr.p.y, wr.p.z, T2); Q3[0] = wr.q.x; Q3[1] = wr.q.y; Q3[2] = wr.q.z; Q3[3] = wr.q.w; mq_(W, 0, Q3, 0, Q4, 0); T3[0] = Wp[0] + T2[0]; T3[1] = Wp[1] + T2[1]; T3[2] = Wp[2] + T2[2]; } else { T3[0] = hx; T3[1] = hy; T3[2] = hz; }
      if (nA) { mq_(Q4, 0, ma.R, 0, Q5, 0); const cx = T3[0], cyy = T3[1], czz = T3[2]; cq_(Q5, 0, Q2, 0); this.dos(11, 12, 13, cx, cyy, czz, K.L[2], K.L[3]); this.mano(12, 13, Q5); }
      // Mano izquierda
      const dosM = fu ? wB * (1 - (this.acL ? wX : 0)) : this.id === 'bate' && wX && !this.acL ? wX : 0; this.iz = sv(this.iz || 0, nA && this.lP ? dosM : 0, 17); izq = this.lP ? this.iz : 0; if (izq > .01) { let p = this.lP, q = this.lQ; if (T && T.i) { const M = Ge.mano(T, u, T.i, this.k); T2[0] = M.p.x; T2[1] = M.p.y; T2[2] = M.p.z; Q3[0] = M.q.x; Q3[1] = M.q.y; Q3[2] = M.q.z; Q3[3] = M.q.w; } else { T2[0] = p[0]; T2[1] = p[1]; T2[2] = p[2]; Q3.set(q); } if (T === 0) { const e = Math.sin(pp_(u * 2) * Math.PI / 2); T2[1] -= .10 * e; T2[2] += .10 * e; } vq_(W, 0, T2[0], T2[1], T2[2], T2); mq_(W, 0, Q3, 0, Q4, 0); mq_(Q4, 0, ma.L, 0, Q5, 0); const x0 = P_[27], y0 = P_[28], z0 = P_[29]; sl_(G, 36, Q5, 0, izq, Q5, 0); this.dos(7, 8, 9, mez(x0, Wp[0] + T2[0], izq), mez(y0, Wp[1] + T2[1], izq), mez(z0, Wp[2] + T2[2], izq), K.L[2], K.L[3]); this.mano(8, 9, Q5); }
      if (nA) { ar.matrix.compose(_cv.set(Wp[0], Wp[1], Wp[2]), _cq.set(W[0], W[1], W[2], W[3]), UNO_); ar.matrixWorldNeedsUpdate = true; } this.gT = T;
    } else { this.iz = 0; this.gT = null; this.rec0 = 0; }
    // ── Dedos ──
    const nd = (nA ? 'a' + this.id + (fu && this.tT < .12 ? 'g' : '') : this.con ? 'x' : 'n') + (izq > .5 ? 'i' : '') + (this.gT ? 'r' : '') + (w.man > .5 ? 'm' : '') + (!this.con && wU > .5 ? 'p' : '') + (wX && this.acL ? 'l' + (au < .37) : ''); if (nd !== this.dn || this.gT || this.nva || this.dA > .002) {
      if (nd !== this.dn || this.gT) { this.dn = nd; this.dA = 1; if (w.man > .5) { this.dedosDe('man', 0, 0); this.dedosDe('man', 0, 1); } else if (!this.con && wU > .5) { this.dedosDe('jab', .5, 0); this.dedosDe('jab', .5, 1); } else { this.dedosDe('qui', 0, 0); this.dedosDe('qui', 0, 1); } if (nA) this.dedosFP(this.dR, 1); if (izq > .5 && this.dL) this.dedosFP(this.gT && this.gT.i ? this.k.d : this.dL, 0); if (wX && this.acL) this.dedosDe(au < .37 ? 'jab' : 'qui', .1, 0); }
      const k = this.nva ? 1 : 1 - Math.exp(-dt * 20); this.dA *= 1 - k; for (let j = 0; j < 120; j += 4) sl_(this.D, j, this.Dm, j, k, this.D, j);
    }
    for (let i = 22; i < K.N; i++) mq_(G, K.pa[i] * 4, this.D, (i - 22) * 4, G, i * 4); this.cuelga(22, K.N);
    // ── A los huesos y a su lugar en el mundo ──
    const as = w.man; let ox = 0, oy = 0, oz = 0; if (as > .01) { ox = K.ASIENTO[0] * as; oy = K.ASIENTO[1] * as; oz = K.ASIENTO[2] * as; } for (let i = 0; i < K.N; i++) m4_(G, i * 4, P_, i * 3, ox, oy, oz, this.b[i].matrixWorld.elements); const m = this.m; m.position.set(s.x, s.y, s.z); if (s.qa) m.quaternion.copy(s.qa); else m.rotation.set(0, s.a, 0); this.nva = 0;
  }
  // Lanzamiento con la izquierda: el brazo derecho del clip, reflejado
  espejo(u) {
    const K = Companero, z = this.lz || (this.lz = new Float32Array(88)), g = this.lg || (this.lg = new Float32Array(56)); z.fill(0); this.mete('lan', u, 1, z, null, 14); nor_(z, 14); cq_(z, 0, g, 0); for (let i = 1; i < 14; i++) mq_(g, K.pa[i] * 4, z, i * 4, g, i * 4);
    iq_(K.C_qui, 0, Q1, 0); mq_(z, 0, Q1, 0, Q2, 0); this.twL = -aj_(2 * Math.atan2(Q2[1], Q2[3])); const e = (i, o) => { iq_(K.bq, i * 4, Q1, 0); mq_(g, i * 4, Q1, 0, Q2, 0); Q2[1] = -Q2[1]; Q2[2] = -Q2[2]; mq_(Q2, 0, K.bq, o * 4, z, o * 4); }; e(3, 3); for (let i = 10; i < 14; i++) e(i, i - 4);
    for (let i = 9; i > 5; i--) { iq_(z, (i === 6 ? 3 : i - 1) * 4, Q1, 0); mq_(Q1, 0, z, i * 4, z, i * 4); }
  }
  cl_(u) { const k = this.pis ? CUP : CUL, o = this.o6; let i = 0; while (i < k.length - 2 && k[i + 1][0] < u) i++; const t = suave(k[i][0], k[i + 1][0], u); for (let j = 0; j < 6; j++) o[j] = mez(k[i][j + 1], k[i + 1][j + 1], t); }
  // Quita los brincos al encadenar golpes, armas y gestos sin comerse el golpe
  suaviza(q, m, n, dt) { const k = this.nva ? 1 : 1 - Math.exp(-dt * 24); for (let i = 0; i < n * 4; i += 4) { sl_(m, i, q, i, k, m, i); q[i] = m[i]; q[i + 1] = m[i + 1]; q[i + 2] = m[i + 2]; q[i + 3] = m[i + 3]; } }
  armaDe(n, u, o) { const c = Companero.C[n], D = Companero.dat; u -= Math.floor(u); const x = u * c.n, i = Math.min(c.n - 1, x | 0), f = x - i, a = c.a + i * 4; for (let j = 0; j < 4; j++) o[j] = D[a + j] * (1 - f) + D[a + 4 + j] * f; nor_(o, 1); }
  cuelga(a, b) { const K = Companero, P_ = this.P, G = this.G, l = K.lp; for (let i = a; i < b; i++) { const p = K.pa[i]; if (p < 0) continue; vq_(G, p * 4, l[i * 3], l[i * 3 + 1], l[i * 3 + 2], T1); P_[i * 3] = P_[p * 3] + T1[0]; P_[i * 3 + 1] = P_[p * 3 + 1] + T1[1]; P_[i * 3 + 2] = P_[p * 3 + 2] + T1[2]; } }
  cad(m) { const l = Companero.lp, P_ = this.P; vq_(this.G, 0, l[m * 3], l[m * 3 + 1], l[m * 3 + 2], T1); P_[m * 3] = P_[0] + T1[0]; P_[m * 3 + 1] = P_[1] + T1[1]; P_[m * 3 + 2] = P_[2] + T1[2]; }
  // Dos huesos hacia un punto; dobla hacia donde ya doblaba la animación. yb corrige la rodilla si la cadera bajó
  dos(i, j, k, x, y, z, a, b, yb = 0) {
    const P_ = this.P, G = this.G, I = i * 3, J_ = j * 3, k3 = k * 3, ox = P_[I], oy = P_[I + 1], oz = P_[I + 2]; let nx = x - ox, ny = y - oy, nz = z - oz, d = Math.hypot(nx, ny, nz) || .001; nx /= d; ny /= d; nz /= d; d = lim(d, Math.abs(a - b) + .02, (a + b) * .9985); const ex = P_[J_], ey = P_[J_ + 1] + yb, ez = P_[J_ + 2], hx = P_[k3], hy = P_[k3 + 1], hz = P_[k3 + 2];
    let qx = ex - ox, qy = ey - oy, qz = ez - oz, r = qx * nx + qy * ny + qz * nz; qx -= nx * r; qy -= ny * r; qz -= nz * r; let q = Math.hypot(qx, qy, qz); if (q < .004) { qx = 0; qy = 0; qz = i > 13 ? 1 : -1; r = qz * nz; qx -= nx * r; qy -= ny * r; qz -= nz * r; q = Math.hypot(qx, qy, qz) || 1; } qx /= q; qy /= q; qz /= q; const c = lim((a * a + d * d - b * b) / (2 * a * d), -1, 1), s = Math.sqrt(1 - c * c), kx = ox + (nx * c + qx * s) * a, ky = oy + (ny * c + qy * s) * a, kz = oz + (nz * c + qz * s) * a, fx = ox + nx * d, fy = oy + ny * d, fz = oz + nz * d;
    ent_(ex - ox, ey - oy, ez - oz, kx - ox, ky - oy, kz - oz, Q7); mq_(Q7, 0, G, i * 4, G, i * 4); ent_(hx - ex, hy - (ey - yb), hz - ez, fx - kx, fy - ky, fz - kz, Q7); mq_(Q7, 0, G, j * 4, G, j * 4); P_[J_] = kx; P_[J_ + 1] = ky; P_[J_ + 2] = kz; P_[k3] = fx; P_[k3 + 1] = fy; P_[k3 + 2] = fz;
  }
  // Orienta la mano y reparte su giro con el antebrazo, como hace un brazo de verdad
  mano(f, h, q) { const G = this.G, bl = Companero.bl; mq_(G, f * 4, bl, h * 4, Q6, 0); iq_(Q6, 0, Q6, 0); mq_(Q6, 0, q, 0, Q6, 0); let a = 2 * Math.atan2(Q6[0], Q6[3]); a = aj_(a); a = lim(a, -1.9, 1.9) * .55; Q7[0] = Math.sin(a / 2); Q7[1] = Q7[2] = 0; Q7[3] = Math.cos(a / 2); mq_(G, f * 4, Q7, 0, G, f * 4); cq_(q, 0, G, h * 4); }
}
// Culatazo: las mismas claves de Manos.culata
const CUL = [[0, 0, 0, 0, 0, 0, 0], [.17, .060, -.012, .095, .10, -.38, -.34], [.33, -.105, .075, -.21, .30, 1.18, .42], [.44, -.150, .050, -.17, .18, 1.42, .58], [.68, -.05, -.03, .01, -.06, .42, .16], [1, 0, 0, 0, 0, 0, 0]], CUP = [[0, 0, 0, 0, 0, 0, 0], [.17, .055, .055, .10, .50, -.42, -.42], [.33, -.105, .035, -.20, -.30, .62, .42], [.44, -.125, -.03, -.15, -.48, .78, .55], [.70, -.03, -.035, -.01, -.12, .20, .10], [1, 0, 0, 0, 0, 0, 0]];
// Cuánto sigue cada vértebra al frente, a la postura del arma y a la inclinación de la mirada
const FR = [0, .3, .68, 1], HO = [0, .55, .8, .94], PI_ = [0, .18, .42, .72], OJ = [.09, .10, 0], UNO_ = new THREE.Vector3(1, 1, 1), _cv = new THREE.Vector3(), _cq = new THREE.Quaternion(), _ce = new THREE.Euler();
const Q1 = new Float32Array(4), Q2 = new Float32Array(4), Q3 = new Float32Array(4), Q4 = new Float32Array(4), Q5 = new Float32Array(4), Q6 = new Float32Array(4), Q7 = new Float32Array(4), T1 = new Float32Array(3), T2 = new Float32Array(3), T3 = new Float32Array(3), BC = new Float32Array([0, 0, 0, 1]);
const T_dist = s => { const c = G_cam(); return c ? Math.hypot(c.x - s.x, c.y - s.y - 1, c.z - s.z) : 99; }, G_cam = () => typeof G !== 'undefined' && G.camara ? G.camara.position : null;
const aj_ = a => a - Math.round(a / (Math.PI * 2)) * Math.PI * 2, pp_ = x => { x -= Math.floor(x); return x < .5 ? x * 2 : 2 - x * 2; };
function mq_(a, i, b, j, o, k) { const x = a[i], y = a[i + 1], z = a[i + 2], w = a[i + 3], X = b[j], Y = b[j + 1], Z = b[j + 2], W = b[j + 3]; o[k] = w * X + x * W + y * Z - z * Y; o[k + 1] = w * Y - x * Z + y * W + z * X; o[k + 2] = w * Z + x * Y - y * X + z * W; o[k + 3] = w * W - x * X - y * Y - z * Z; }
function iq_(a, i, o, k) { o[k] = -a[i]; o[k + 1] = -a[i + 1]; o[k + 2] = -a[i + 2]; o[k + 3] = a[i + 3]; }
function cq_(a, i, o, k) { o[k] = a[i]; o[k + 1] = a[i + 1]; o[k + 2] = a[i + 2]; o[k + 3] = a[i + 3]; }
function sl_(a, i, b, j, t, o, k) { const s = a[i] * b[j] + a[i + 1] * b[j + 1] + a[i + 2] * b[j + 2] + a[i + 3] * b[j + 3] < 0 ? -t : t, e = 1 - t, x = a[i] * e + b[j] * s, y = a[i + 1] * e + b[j + 1] * s, z = a[i + 2] * e + b[j + 2] * s, w = a[i + 3] * e + b[j + 3] * s, l = 1 / (Math.sqrt(x * x + y * y + z * z + w * w) || 1); o[k] = x * l; o[k + 1] = y * l; o[k + 2] = z * l; o[k + 3] = w * l; }
function nor_(a, n) { for (let i = 0; i < n * 4; i += 4) { const l = 1 / (Math.hypot(a[i], a[i + 1], a[i + 2], a[i + 3]) || 1); a[i] *= l; a[i + 1] *= l; a[i + 2] *= l; a[i + 3] *= l; } }
function esc_(a, n, k) { for (let i = 0; i < n * 4; i++) a[i] *= k; }
function vq_(q, i, x, y, z, o) { const a = q[i], b = q[i + 1], c = q[i + 2], w = q[i + 3], tx = 2 * (b * z - c * y), ty = 2 * (c * x - a * z), tz = 2 * (a * y - b * x); o[0] = x + w * tx + b * tz - c * ty; o[1] = y + w * ty + c * tx - a * tz; o[2] = z + w * tz + a * ty - b * tx; }
function rx_(a, o) { o[0] = Math.sin(a / 2); o[1] = o[2] = 0; o[3] = Math.cos(a / 2); }
function ry_(a, o) { o[1] = Math.sin(a / 2); o[0] = o[2] = 0; o[3] = Math.cos(a / 2); }
function aq_(v, a, o) { const s = Math.sin(a / 2); o[0] = v[0] * s; o[1] = v[1] * s; o[2] = v[2] * s; o[3] = Math.cos(a / 2); }
function ent_(ax, ay, az, bx, by, bz, o) { const l = 1 / (Math.hypot(ax, ay, az) * Math.hypot(bx, by, bz) || 1), d = (ax * bx + ay * by + az * bz) * l; let x = (ay * bz - az * by) * l, y = (az * bx - ax * bz) * l, z = (ax * by - ay * bx) * l, w = 1 + d; const n = 1 / (Math.hypot(x, y, z, w) || 1); o[0] = x * n; o[1] = y * n; o[2] = z * n; o[3] = w * n; }
function m4_(q, i, p, j, ox, oy, oz, e) { const x = q[i], y = q[i + 1], z = q[i + 2], w = q[i + 3], a = x + x, b = y + y, c = z + z, xx = x * a, xy = x * b, xz = x * c, yy = y * b, yz = y * c, zz = z * c, wx = w * a, wy = w * b, wz = w * c; e[0] = 1 - yy - zz; e[1] = xy + wz; e[2] = xz - wy; e[3] = 0; e[4] = xy - wz; e[5] = 1 - xx - zz; e[6] = yz + wx; e[7] = 0; e[8] = xz + wy; e[9] = yz - wx; e[10] = 1 - xx - yy; e[11] = 0; e[12] = p[j] + ox; e[13] = p[j + 1] + oy; e[14] = p[j + 2] + oz; e[15] = 1; }
