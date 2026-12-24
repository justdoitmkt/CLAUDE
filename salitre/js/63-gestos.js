'use strict';
// ───────── Gestos: movimiento de arma, manos y dedos copiado de animaciones profesionales (ver CREDITOS.txt) ─────────
// Cada gesto trae, cuadro por cuadro, cuánto se mueve el arma y dónde va cada mano dentro del arma. Encima van las
// capas vivas: peso, inercia, pasos, encare y retroceso. El arma persigue al gesto con un resorte: por eso se siente suelta.
const Gestos = {
  H: null, f: new Float32Array(67), k: new Float32Array(67),
  GAT: { ak: [.036, .126], m4: [.033, .118], mp5: [-.007, .013], uzi: [.019, -.005], m1911: [.015, .021], glock: [.018, .004], m29: [-.006, .033], r870: [.029, .188], w94: [.021, .133], r700: [-.011, .207], m82: [-.033, .25], m60: [-.027, .153] },
  // Peso en la mano: lo pesado responde lento y se pasa menos; lo ligero salta
  PESO: { m1911: .62, glock: .55, m29: .72, mp5: .8, uzi: .82, r870: 1.08, w94: .95, ak: 1, m4: .92, r700: 1.2, m82: 1.75, m60: 1.65, machete: .7, barreta: .8, bate: .85, punos: .5 },
  // Patada por disparo: [hacia atrás, giro del animador, sacudida suelta]
  PAT: { ak: [1.25, 1, 1.15], m4: [1, 1, .8], mp5: [1.3, 1, .7], uzi: [1, 1, 1], m1911: [.62, .62, .9], glock: [.34, .42, .8], m29: [.8, .95, 1.3], r870: [.62, 1, 1.35], w94: [.45, .7, 1.1], r700: [1, 1, 1.4], m82: [1.15, 1, 1.9], m60: [1.35, 1, 1.1] },
  // Al recargar, el arma sube a la vista lo necesario para que se vea el trabajo de las manos: [x, y, z, giros]
  ALZA: { m4: [-.035, .060, -.05, .09, .05, -.10], m82: [-.055, .125, -.09, .12, .06, -.12], r700: [-.03, .055, -.10, .07, .04, -.08], ak: [-.01, .02, 0, 0, 0, 0], uzi: [.0, -.005, -.05, 0, 0, 0], mp5: [0, .01, -.02, 0, 0, 0], w94: [0, .02, -.02, 0, 0, 0] },
  DF: { ak: .24, m4: .23, mp5: .22, uzi: .2, m1911: .30, glock: .2, m29: .42, r870: .42, w94: .40, r700: .42, m82: .48, m60: .28 },
  async cargar() { const b = await recurso('gestos.bin'), n = new DataView(b).getUint32(0, true); this.H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))); this.b = new Int16Array(b.slice(4 + n)); },
  de(a, g) { const A = this.H && this.H[a]; return A && A[g] || null; },
  // Valor del gesto en u (0 a 1), con curva suave entre cuadros
  lee(T, u, o = this.f, c0 = 0, c1 = T.k) {
    const x = lim(u, 0, 1) * T.n, i = Math.min(T.n - 1, Math.floor(x)), w = x - i, w2 = w * w, w3 = w2 * w, B = this.b, K = T.k, a = T.o + Math.max(0, i - 1) * K, b = T.o + i * K, c = b + K, d = T.o + Math.min(T.n, i + 2) * K, h0 = -.5 * w3 + w2 - .5 * w, h1 = 1.5 * w3 - 2.5 * w2 + 1, h2 = -1.5 * w3 + 2 * w2 + .5 * w, h3 = .5 * w3 - .5 * w2;
    for (let q = c0; q < c1; q++) { const z = q < 7 ? q : (q - 7) % 30; o[q] = (B[a + q] * h0 + B[b + q] * h1 + B[c + q] * h2 + B[d + q] * h3) * (z < 3 ? 5e-5 : z < 7 ? 3.0518e-5 : 1e-4); } return o;
  },
  // Arma: desplazamiento y giro (como vector) respecto al gatillo
  arma(T, u, o) { const f = this.lee(T, u, this.f, 0, 7), s = f[6] < 0 ? -1 : 1, l = Math.hypot(f[3], f[4], f[5]), a = 2 * Math.atan2(l, f[6] * s), k = l > 1e-6 ? a / l * s : 2 * s; o[0] = f[0]; o[1] = f[1]; o[2] = f[2]; o[3] = f[3] * k; o[4] = f[4] * k; o[5] = f[5] * k; return o; },
  mano(T, u, c, M) { const f = this.lee(T, u, this.k, c, c + 30); M.p.set(f[c], f[c + 1], f[c + 2]); M.q.set(f[c + 3], f[c + 4], f[c + 5], f[c + 6]).normalize(); if (M.d) for (let i = 0; i < 23; i++) M.d[i] = f[c + 7 + i]; return M; },
};
// ── Capas vivas ──
Object.assign(Manos, {
  vivo() {
    if (this.sC) return; this.sC = new Resorte(6, 6.2, .60); this.sA = new Resorte(6, 2.7, .46); this.sG = new Resorte(3, 2.5, .50); this.sW = new Resorte(3, 3.0, .66); this.sK = new Resorte(6, 3.3, .55); this.sE = [new Resorte(2, 2.6, .5), new Resorte(2, 2.6, .5)]; this.ks = []; this.o7 = new Float32Array(6); this.tC = new Float32Array(6); this.dl = new Float32Array(6); this.va = [0, 0, 0]; this.pasoN = 0; this.vz = 0; this.cal = new Float32Array(6); this.lp = [V3(), V3()]; this.zA = 0;
  },
  // Suma de todo lo que mueve al arma sobre su postura base. o = [x, y, z, giros], en ejes de la vista
  capas(dt, dry, drx, z, cr, tac, ta, o) {
    this.vivo(); const id = this.a.id, c = this.cl, t = P.t, m = this.ms = Gestos.PESO[id] || 1, ri = Math.pow(m, -.38), li = 1 - z * .86, pis = this.f.ti === 'pistola' || this.f.ti === 'revolver', filo = !!this.A.cc; o.fill(0);
    // 1. Gesto del animador: el arma lo persigue con peso
    const T = this.tC; T.fill(0); let sig = 1; if (c) { if (c.g) { Gestos.arma(c.g, ta, T); if (c.sube) T[1] -= .09 * (1 - tj(lim(ta / .24, 0, 1))); if (c.cae_) T[1] -= .26 * tj(lim((ta - .35) / .65, 0, 1)); if (c.gan) for (let i = 0; i < 6; i++) T[i] *= c.gan; if (c.alza) { const v = tj(lim(ta / .13, 0, 1)) * (1 - tj(lim((ta - .86) / .14, 0, 1))); for (let i = 0; i < 6; i++) T[i] += c.alza[i] * v; } } else if (c.arma) { curva(c.arma, ta, T); } sig = c.leve ? 1 - z * .6 : 1 - z * .5; }
    if (this.sal) { this.sC.x.set(T); this.sC.v.fill(0); this.sal = 0; } const fC = (c ? c.fs || 6.4 : 4.6) * ri, C_ = this.sC.paso(dt, T, fC, c && c.g ? .60 : .54); for (let i = 0; i < 6; i++) o[i] += C_[i] * sig;
    // 2. Peso: el cuerpo arranca, frena, salta y cae; el arma llega tarde
    const sn = Math.sin(P.ry), cs = Math.cos(P.ry), vl = P.vx * cs - P.vz * sn, vb = P.vx * sn + P.vz * cs, vy = P.suelo ? 0 : P.vy, A = this.sA, V = this.va; let dl = vl - V[0], db = vb - V[2], dy = vy - V[1]; if (Math.abs(dl) + Math.abs(db) + Math.abs(dy) > 14 || !dt) dl = db = dy = 0; V[0] = vl; V[1] = vy; V[2] = vb; const kA = .085 * li; A.v[0] -= dl * kA; A.v[2] -= db * kA * .9; A.v[1] -= dy * kA * .62; A.v[5] -= dl * .40 * li; A.v[4] += dl * .14 * li; A.v[3] -= db * .20 * li + dy * .26 * li;
    // 3. Giro: la boca se queda atrás de la vista, regresa y se pasa tantito
    const g = this.sG, kg = .40 * mez(1, .10, z); g.x[0] = tope(g.x[0] - lim(dry, -.35, .35) * kg, -.17, .17); g.x[1] = tope(g.x[1] - lim(drx, -.3, .3) * kg * .85, -.13, .13); g.paso(dt, null, 2.5 * ri * mez(1, 1.7, z), .50); o[4] += g.x[0]; o[3] += g.x[1]; o[5] += g.x[0] * -.75; o[0] += g.x[0] * -.13; o[1] += g.x[1] * .12; A.v[5] += lim(dry, -.35, .35) * 1.1 * li;
    // 4. Ladeo al moverse de lado y flote en el aire
    o[5] -= lim(vl, -6, 6) * .011 * li; o[0] -= lim(vl, -6, 6) * .0013 * li; if (!P.suelo) { o[1] -= lim(P.vy, -9, 7) * .0026 * li; o[3] -= lim(P.vy, -9, 7) * .009 * li; }
    // 5. Pasos: cada pisada golpea, y el giro va un poco atrás del desplazamiento
    const am = lim(P.vel / 4, 0, 1.7) * (P.suelo && P.desl <= 0 ? 1 : 0); this.amB = mez(this.amB || 0, am, 1 - Math.exp(-dt * 7)); const w = P.fase || 0, b = this.amB * mez(1, .09, z) * (P.aga ? .7 : 1), an = cr ? 0 : 1, Q = Math.pow(.5 + .5 * Math.cos(w * 2 + .3), 1.7); if (an) { o[0] += Math.sin(w) * .0092 * b; o[1] -= (Q * .0105 - .0036) * b; o[2] += Math.sin(w * 2 - .5) * .0034 * b; o[3] += Math.cos(w * 2 - .75) * .011 * b; o[4] += Math.sin(w - .85) * .019 * b; o[5] += Math.sin(w - .55) * .028 * b; }
    const np = Math.floor(w / Math.PI); if (np !== this.pasoN) { const s = np & 1 ? 1 : -1, e = this.amB * (1 - z * .92) * (cr ? 1.5 : 1); if (Math.abs(np - this.pasoN) < 3) { A.v[1] -= .062 * e; A.v[3] -= .34 * e; A.v[5] += .42 * s * e; A.v[0] += .030 * s * e; this.sK.v[1] -= .020 * e; this.sK.v[5] += .035 * s * e; } this.pasoN = np; }
    // 6. Carrera: postura y braceo del animador, exagerados según el impulso
    const W = this.sW.paso(dt, this._tw || (this._tw = [0, 0, 0]), 2.9 * ri, .66); this._tw[0] = cr && !filo && !pis && !tac ? 1 : 0; this._tw[1] = cr && !filo && tac ? 1 : 0; this._tw[2] = cr && (filo || pis) ? 1 : 0; const R = Gestos.H && Gestos.H.ciclo, r = this.o7;
    if (R && Math.abs(W[0]) > .002) { const u = (w / TAU + .12) % 1; Gestos.arma(R.corre, u, r); const M = [-.0315, -.0215, -.0415, -.05, .725, .385], G_ = [2.3, 1.9, 1.5, 2.2, 2.2, 2.6]; for (let i = 0; i < 6; i++) o[i] += (M[i] * (i < 3 ? 1.05 : .95) + (r[i] - M[i]) * G_[i]) * W[0]; o[4] += Math.sin(w - .4) * .055 * W[0]; o[0] += Math.sin(w) * .012 * W[0]; o[1] -= .018 * W[0]; }
    if (Math.abs(W[1]) > .002) { const k = W[1]; if (pis) { o[0] += .02 * k; o[1] += .02 * k; o[2] += .05 * k; o[3] += .85 * k; o[4] += .12 * k; o[5] += .12 * k; } else { o[0] += .070 * k; o[1] -= .070 * k; o[2] -= .045 * k; o[3] += .98 * k; o[4] += .30 * k; o[5] += .20 * k; } o[0] += Math.sin(w) * .020 * k; o[1] += Math.cos(w * 2 + .5) * .012 * k; o[2] += Math.sin(w + .6) * .022 * k; o[3] += (Math.sin(w + .2) * .10 + Math.cos(w * 2) * .03) * k; o[4] += Math.sin(w - .5) * .07 * k; o[5] += Math.sin(w - .8) * .09 * k; }
    if (Math.abs(W[2]) > .002) { const k = W[2] * (this._tw[1] ? 0 : 1); if (filo) { o[1] -= .03 * k; o[2] += .03 * k; o[3] += .25 * k; o[4] += .1 * k; o[5] += .1 * k; } else { o[0] -= .015 * k; o[1] -= .05 * k; o[2] += .05 * k; o[3] -= .32 * k; o[4] += .28 * k; o[5] += .12 * k; } o[0] += Math.sin(w) * .017 * k; o[1] += Math.cos(w * 2 + .4) * .011 * k; o[2] += Math.sin(w + .5) * .024 * k; o[3] += Math.sin(w + .1) * .09 * k; o[4] += Math.sin(w - .5) * .06 * k; o[5] += Math.sin(w - .7) * .08 * k; }
    // 7. Pulso: nunca repite el mismo ciclo
    const re = 1 - z * .78, ca = 1 + (1 - P.ene / 100) * .9; o[0] += (Math.sin(t * .83) * .0014 + Math.sin(t * 1.37 + 1) * .0008) * re; o[1] += (Math.sin(t * 1.21) * .0026 + Math.sin(t * .47 + 2) * .0013) * re * ca; o[2] += Math.sin(t * 1.21 + .7) * .0011 * re; o[3] += (Math.sin(t * 1.21 + .95) * .0052 + Math.sin(t * .61) * .0024) * re * ca; o[4] += (Math.sin(t * .53 + .4) * .0045 + Math.sin(t * 1.63) * .0014) * re; o[5] += (Math.sin(t * .71) * .0056 + Math.sin(t * 1.17 + 1.7) * .0022) * re;
    // 8. Encare: el arma entra en arco, se ladea y asienta en el hombro
    const dz = dt ? (P.adsV - this.zA) / dt : 0; { const q = 4 * z * (1 - z), en = dz >= 0 ? 1 : -.55; this.arE = mez(this.arE || 0, en, 1 - Math.exp(-dt * 14)); o[1] -= q * .016 * this.arE; o[0] += q * .006; o[5] -= q * .13 * this.arE; o[3] += q * .035 * this.arE; o[2] += q * .010; if (P.adsV >= .8 && this.zA < .8) { A.v[2] += .17 / m; A.v[1] += .035; A.v[3] -= .16; A.v[5] += .30; } if (P.adsV <= .35 && this.zA > .35) { A.v[1] -= .05; A.v[5] -= .35; A.v[3] -= .2; } this.zA = P.adsV; }
    // 9. Agacharse, barrerse y caer
    const ag = P.aga ? 1 : 0; if (ag !== this.agA) { this.agA = ag; A.v[1] += (ag ? .16 : -.13) * li; A.v[3] += (ag ? .5 : -.45) * li; A.v[5] += (ag ? .35 : -.3) * li; } const de = P.desl > 0 ? 1 : 0; if (de !== this.deA) { this.deA = de; A.v[2] += de ? .25 : -.12; A.v[5] += de ? 1.6 : -.9; A.v[1] -= .10; A.v[3] += de ? .5 : -.4; }
    if (P.cayo) { const q = P.cayo * li; A.v[1] -= q * .30; A.v[3] -= q * 1.25; A.v[5] += q * .8 * (Math.random() < .5 ? 1 : -1); A.v[2] += q * .10; this.sK.v[1] -= P.cayo * .95; this.sK.v[3] -= P.cayo * .42; this.sK.v[5] += P.cayo * .16 * (Math.random() - .5); P.cayo = 0; }
    const S = A.paso(dt, null, 2.7 * ri * mez(1, 1.5, z), .46); for (let i = 0; i < 6; i++) o[i] += S[i];
    // 10. Retroceso: cada tiro lleva su propia patada y se enciman
    const K = this.ks; for (let i = K.length - 1; i >= 0; i--) { const k = K[i]; k.t += dt; const u = k.t / k.d; if (u >= 1) { K.splice(i, 1); continue; } Gestos.arma(k.T, u, r); const h = mez(1, .42, z), gz = k.a * mez(1, .80, z), gr = k.b * mez(1, .20, z); o[0] += r[0] * k.a * h; o[1] += r[1] * k.a * h * mez(1, .3, z); o[2] += r[2] * gz; o[3] += r[3] * gr; o[4] += r[4] * gr * k.s; o[5] += r[5] * gr * k.s; }
    // Cámara: acompaña con una fracción de lo que hace el arma
    const X = this._tk || (this._tk = new Float32Array(6)), q = c && !c.leve ? 1 : c ? .4 : 0; X[0] = C_[0] * .02 * q; X[1] = C_[1] * .035 * q; X[2] = 0; X[3] = tope(C_[3], -.6, .6) * .038 * q * sig; X[4] = tope(C_[4], -.7, .7) * .026 * q * sig; X[5] = tope(C_[5], -.8, .8) * .040 * q * sig; this.cal.set(this.sK.paso(dt, X, 3.3, .55)); return o;
  },
  // Codos: siguen a la mano con retraso
  codo(i, L, dt) { const E = this.sE[i], p = this.lp[i], k = lim(L.p.distanceTo(p), 0, .25) < .25 ? 1 : 0; E.x[0] = tope(E.x[0] - (L.p.x - p.x) * 1.7 * k, -.30, .30); E.x[1] = tope(E.x[1] - (L.p.y - p.y) * 1.7 * k, -.30, .30); p.copy(L.p); E.paso(dt, null); L.cx = E.x[0]; L.cy = E.x[1]; },
  // El cargador viaja pegado a la mano: el viejo como lo tomó, el nuevo como lo mete
  cargador(c, u) {
    const k = c.pzM, m = this.pz[k]; if (!m) return; const [s, e, x] = c.mg, T = c.g, A_ = this._ma || (this._ma = { p: V3(), q: new THREE.Quaternion() }), B_ = this._mb || (this._mb = { p: V3(), q: new THREE.Quaternion() }); const r = this._mr || (this._mr = {}); if (!r[k] || r.a !== m) { r[k] = MAT().compose(m.position, m.quaternion, UNO); r.a = m; } m.matrixAutoUpdate = false; m.visible = true;
    const fuera = c.cae ? u >= c.cae[1] && u < x : false, ue = u >= x && u < e ? e : !c.cae && s !== null && u >= s && u < x ? s : -1; if (fuera) { m.visible = false; return; } if (ue < 0) m.matrix.copy(r[k]); else { Gestos.mano(T, u, T.i, A_); Gestos.mano(T, ue, T.i, B_); m.matrix.compose(B_.p, B_.q, UNO).invert(); m.matrix.premultiply(_m1.compose(A_.p, A_.q, UNO)).multiply(r[k]); } m.matrixWorldNeedsUpdate = true;
  },
  patea() { const id = this.a.id, T = Gestos.de(id, 'f'), g = Gestos.PAT[id]; if (!T || !g) return; this.vivo(); const si = this.a.sil && this.A.sil ? .8 : 1, z = P.adsV, v = .86 + Math.random() * .28; this.ks.push({ T, t: 0, d: Gestos.DF[id], a: g[0] * v * si, b: g[1] * v * si, s: Math.random() < .5 ? 1 : -1 }); if (this.ks.length > 5) this.ks.shift(); const al = () => Math.random() * 2 - 1, q = g[2] * si, A = this.sA, m = this.ms || 1; A.v[0] += al() * .055 * q * (1 - z * .8); A.v[1] += .050 * q * (1 - z * .75); A.v[2] += .16 * q * (1 - z * .45); A.v[3] += (.58 + .26 * Math.random()) * q * (1 - z * .92); A.v[4] += al() * .46 * q * (1 - z * .92); A.v[5] += al() * 1.30 * q * (1 - z * .74); this.sK.v[5] += al() * .075 * q; this.sK.v[2] += .10 * q * (1 - z * .4); },
});
// ── Gestos por arma ──
{
  const _rec = Manos.recarga, _cic = Manos.cicla, _toca = Manos.toca, s_ = n => Gestos.de(Manos.a.id, n);
  Manos.toca = function (c, m) { this.vivo(); if (c.salto) this.sal = 1; return _toca.call(this, c, m); };
  Manos.recarga = function (d, vacio) { const c = _rec.call(this, d, vacio), T = s_(vacio && s_('v') ? 'v' : 'r'); c.fs = 7.2; if (!T) { c.fs = 9; if (this.f.ti === 'palanca') for (const k of c.arma) { k[1] += .02; k[2] -= .035; k[3] -= .10; } return c; } c.g = T; delete c.arma; delete c.izq; if (this.f.ti !== 'escopeta') c.alza = Gestos.ALZA[this.a.id]; if (T.mg) { c.mg = T.mg; delete c.mano; c.pzM = this.f.ti === 'pistola' ? 'magP' : this.f.ti === 'banda' ? 'caja' : 'mag'; } return c; };
  Manos.cicla = function (d) { const T = s_('y'); if (!T) return _cic.call(this, d); const t = Manos.toca; let c = null; Manos.toca = k => { c = k; }; try { _cic.call(this, d); } finally { Manos.toca = t; } if (!c) return; c.g = T; delete c.arma; delete c.der; c.gan = this.f.pb ? 1 : 1.5; this.toca(c, .06); };
  Manos.guarda = function (d, f) { const T = s_('g'); this.toca(T ? { d, g: T, cae_: 1, fs: 9, fin: f, ev: [[.02, () => this.s('arma_baja', .55)]] } : { d, fs: 9, arma: [[0, 0, 0, 0, 0, 0, 0], [.3, .015, .012, .01, .10, -.10, .16], [1, .05, -.44, .10, -.85, -.42, .55]], fin: f, ev: [[.02, () => this.s('arma_baja', .55)]] }, .08); };
  Manos.saca = function (d, prim) {
    const f = this.f, p = f.ti === 'pistola', T = s_(prim ? 'p' : 's') || s_('s'), ev = [[.05, () => this.s('arma_sube', .7)]]; this.vivo(); this.ks.length = 0;
    if (!T) { this.toca({ d, salto: 1, fs: 5, arma: [[0, .05, -.42, .08, -.95, .38, -.55], [.42, -.012, .012, -.012, .16, .10, -.16], [.66, .004, .014, -.004, .05, -.03, .05], [1, 0, 0, 0, 0, 0, 0]], ev }, .001); return; }
    const c = { d: prim ? d * 1.35 : d, g: T, salto: 1, sube: 1, fs: 8.2, ev }; const q = prim && T === s_('p') ? { ak: [.52, .60, .68], m82: [.52, .60, .68], m4: [.55, .64, .74], uzi: [.48, .60, .70], m60: [.45, .60, .72], r870: [.48, .60, .72] }[this.a.id] : 0;
    if (q) { const K = [[0, 0], [q[0], 0], [q[1], 1], [q[2], 0], [1, 0]]; if (f.ti === 'escopeta') { c.bom = K; ev.push([q[0], () => { this.s('bombeo', .85); this.empuje(0, 0, .2, .3); }]); } else { c.man = K; ev.push([q[0], () => this.s('cerr_atras', .8)], [(q[1] + q[2]) / 2, () => { this.s('cerr_adel', .85); this.empuje(0, .04, -.2, -.5); }]); } } else if (prim && p) { c.corr = [[0, 0], [.42, 0], [.50, 1], [.55, 1], [.60, 0], [1, 0]]; ev.push([.44, () => this.s('cerr_atras', .6, 1.25)], [.57, () => { this.s('corr_adel', .8); this.empuje(0, .04, -.2, -.6); }]); } else if (prim) ev.push([.5, () => this.s('seguro', .7)]);
    // El tramo en que el arma aún no asoma se salta; el gesto dura lo mismo
    const u0 = prim && T === s_('p') ? 0 : { ak: .15, m60: .30, m1911: .17, glock: .17, m29: .17 }[this.a.id] || 0; if (u0) c.d /= 1 - u0; if (prim && T === s_('p')) c.alza = { m1911: [-.02, -.02, -.17, 0, 0, 0], glock: [-.02, -.02, -.15, 0, 0, 0], m82: [-.02, .02, -.10, 0, 0, 0] }[this.a.id];
    this.toca(c, .001); if (this.cl === c) c.t = u0;
  };
  // Cachazo: carga corta, golpe seco y regreso suelto
  Manos.culata = function () { const f = this.f, p = f.ti === 'pistola' || f.ti === 'revolver'; this.toca({ d: .56, fs: 7.5, arma: p ? [[0, 0, 0, 0, 0, 0, 0], [.17, .055, .055, .10, .50, -.42, -.42], [.33, -.105, .035, -.20, -.30, .62, .42], [.44, -.125, -.03, -.15, -.48, .78, .55], [.70, -.03, -.035, -.01, -.12, .20, .10], [1, 0, 0, 0, 0, 0, 0]] : [[0, 0, 0, 0, 0, 0, 0], [.17, .060, -.012, .095, .10, -.38, -.34], [.33, -.105, .075, -.21, .30, 1.18, .42], [.44, -.150, .050, -.17, .18, 1.42, .58], [.68, -.05, -.03, .01, -.06, .42, .16], [1, 0, 0, 0, 0, 0, 0]], ev: [[.10, () => this.s('aire_' + (1 + Math.random() * 3 | 0), .8)], [.33, () => { this.sK.golpe(0, 0, -.10, -.12, .20, .22); }]] }, .06); };
  const _tajo = Manos.tajo; Manos.tajo = function (d, i) { const id = this.a.id === 'machete' ? 'machete' : 'barreta', T = !this.f.pn && Gestos.de(id, 't' + i % 4); if (!T) return _tajo.call(this, d, i); const s = [1, -1, 1, -1][i % 4]; this.toca({ d, g: T, fs: 8.5, ev: [[.16, () => this.s('aire_' + (1 + i % 3), .85, this.f.ti === 'dos' ? .8 : 1)], [.30, () => this.sK.golpe(0, -.10, -.12, -.16, .16 * s, .26 * s)]] }, .07); };
}
