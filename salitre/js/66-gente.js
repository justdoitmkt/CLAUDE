'use strict';
/* ───────── Gente: los cuerpos de los personajes con los que se platica ─────────
   Mallas de Microsoft Rocketbox (MIT) y animaciones de Quaternius (CC0), ver CREDITOS.txt. Usan el mismo orden de huesos que el compañero de
   equipo, así que comparten sus clips de caminar. Cada quien conserva sus proporciones: solo se copian giros, nunca largos de hueso. */
const Gente = {
  t: null, t2: false, C: null, dat: null, k: 1, _c: null, _c2: null,
  carga() { return this._c || (this._c = this._carga().catch(e => { this._c = null; throw e; })); },
  // Los habitantes del final pesan aparte: solo bajan cuando ya va a hacer falta verlos
  carga2() { return this._c2 || (this._c2 = this.abre('gente2.bin').then(q => { Object.assign(this.t, q.T_); this.t2 = true; }).catch(e => { this._c2 = null; throw e; })); },
  async _carga() { await Companero.carga(); const { T_, H, v } = await this.abre('gente.bin'); this.C = H._cl.cl; this.dat = v(Int16Array, H._cl.d); this.t = T_; return this; },
  async abre(f) {
    const b = await recurso(f), n = new DataView(b).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), B = 4 + n, v = (C, r) => new C(b.slice(B + r[0], B + r[0] + r[1])), T_ = {};
    for (const id in H) {
      if (id[0] === '_') continue; const M = H[id], g = new THREE.BufferGeometry(), q = v(Int16Array, M.p), p = new Float32Array(M.n * 3); for (let i = 0; i < M.n; i++) for (let j = 0; j < 3; j++) p[i * 3 + j] = q[i * 4 + j] / 32767 * M.es[j];
      g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(v(Int8Array, M.nr), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(v(Uint16Array, M.uv), 2, true)); g.setAttribute('skinIndex', new THREE.BufferAttribute(v(Uint8Array, M.j), 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(v(Uint8Array, M.w), 4, true)); g.setIndex(new THREE.BufferAttribute(v(Uint16Array, M.i), 1));
      T_[id] = { g, alto: M.alto, img: v(Uint8Array, M.t), mat: null, lp: new Float32Array(M.lp.flat()), cad: M.bp[0][1], inv: M.bq.map((a, i) => new THREE.Matrix4().compose(new THREE.Vector3(...M.bp[i]), new THREE.Quaternion(...a), new THREE.Vector3(1, 1, 1)).invert()) };
    }
    return { T_, H, v };
  },
  // El atlas de cada quien se abre hasta que hace falta verlo
  material(id) {
    const M = this.t[id]; if (M.mat) return M.mat; const t = new THREE.Texture(); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; M.mat = lucir(new THREE.MeshLambertMaterial({ map: t, alphaTest: .42, side: THREE.DoubleSide }), .10, 14, 1); M.lista = aImagen(M.img, 'image/webp').then(i => { t.image = i; t.needsUpdate = true; M.img = null; M.ya = 1; }); return M.mat;
  }
};

const COMPAS = { qui: .1, no: .1, tel: .1, br: .1 };
class Persona {
  constructor(id) {
    const K = Companero, N = K.N, M = this.M = Gente.t[id], m = this.m = new THREE.Group(); this.id = id; m.rotation.order = 'YXZ'; this.b = Array.from({ length: N }, () => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; });
    const s = this.ma = new THREE.SkinnedMesh(M.g, Gente.material(id)); s.bindMode = 'detached'; s.bind(new THREE.Skeleton(this.b, M.inv), new THREE.Matrix4()); s.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, M.alto * .5, 0), M.alto * 1.1); s.castShadow = s.receiveShadow = true; m.add(s);
    this.A = new Float32Array(N * 4); this.G = new Float32Array(N * 4); this.P = new Float32Array(N * 3); this.Ap = new Float32Array(3); this.w = { qui: 1 }; this.u = {}; this.f0 = Math.random(); this.cx = this.cy = 0; this.un = null; this.t = Math.random() * 9;
  }
  // Suma un clip con peso w. Los de caminar vienen del compañero y no traen dedos: esos se quedan con los del reposo
  mete(n, u, w, nb) {
    const mio = Gente.C[n], c = mio || Companero.C[n], D = mio ? Gente.dat : Companero.dat, Q = this.A; if (!c || w < .002) return 0; u = c.c ? u - Math.floor(u) : lim(u, 0, 1); nb = Math.min(nb, c.b); const x = u * c.n, i = Math.min(c.n - 1, x | 0), f = x - i, e = 1 - f, a = c.q + i * c.b * 4, b = a + c.b * 4, k = w / 32767;
    for (let j = 0, z = nb * 4; j < z; j += 4) { const X = D[a + j] * e + D[b + j] * f, Y = D[a + j + 1] * e + D[b + j + 1] * f, Z = D[a + j + 2] * e + D[b + j + 2] * f, W = D[a + j + 3] * e + D[b + j + 3] * f, s = Q[j] * X + Q[j + 1] * Y + Q[j + 2] * Z + Q[j + 3] * W < 0 ? -k : k; Q[j] += X * s; Q[j + 1] += Y * s; Q[j + 2] += Z * s; Q[j + 3] += W * s; }
    const p = c.p + i * 3; for (let j = 0; j < 3; j++) this.Ap[j] += (D[p + j] * e + D[p + 3 + j] * f) * 1e-4 * w; return nb;
  }
  // Gesto de una sola vez (asentir, negar, llamar) por encima de lo que esté haciendo
  gesto(n) { const c = Gente.C[n]; if (c && !this.un) this.un = { n, t: 0, d: c.d }; }
  /* s: { hace: clip de fondo, v: velocidad al caminar, mira: punto {x,y,z} o null } */
  paso(dt, s) {
    const K = Companero, N = K.N, A = this.A, G = this.G, P_ = this.P, M = this.M; dt = Math.min(dt, .1); this.t += dt; const an = s.v > .08, meta = an ? 'and' : s.hace || 'qui', w = this.w; if (w[meta] === undefined) { w[meta] = 0; this.u[meta] = this.u[meta] || this.f0; }
    let su = 0; for (const k in w) { w[k] += ((k === meta ? 1 : 0) - w[k]) * (1 - Math.exp(-dt * 6)); if (w[k] < .004 && k !== meta) delete w[k]; else su += w[k]; } A.fill(0); this.Ap.fill(0); const es = M.cad / K.bp[1]; let un = 0;
    if (this.un) { const q = this.un; q.t += dt; un = lim(Math.min(q.t / .22, (q.d - q.t) / .3), 0, 1); if (q.t >= q.d) { this.un = null; un = 0; } }
    let ded = 0; for (const k in w) { const c = Gente.C[k] || K.C[k], z = w[k] / su * (1 - un); this.u[k] = (this.u[k] || 0) + (k === 'and' ? s.v * dt / (K.LE.and * es) : dt / c.d); if (this.mete(k, this.u[k], z, N) > 22) ded = 1; } if (un) { this.mete(this.un.n, this.un.t / this.un.d, un, N); ded = 1; }
    if (!ded) { const y = this.Ap.slice(), B = A.slice(0, 88); this.mete('qui', this.t / 2.5, 1, N); A.set(B); this.Ap.set(y); } nor_(A, N);
    // La cabeza busca los ojos de quien le habla, con el torso ayudando un poco
    let gx = 0, gy = 0; if (s.mira) { const dx = s.mira.x - this.m.position.x, dz = s.mira.z - this.m.position.z, d = Math.hypot(dx, dz), a = difAng(this.m.rotation.y, Math.atan2(dx, dz)); if (Math.abs(a) < 1.9 && d > .3) { gx = lim(a, -1.05, 1.05); gy = lim(-Math.atan2(s.mira.y - this.m.position.y - P_[16] - .08, d), -.45, .45); } }
    let pie = 0; for (const k in w) if (COMPAS[k]) pie += w[k] / su * COMPAS[k]; pie *= window.PIE ?? 1;
    const r = 1 - Math.exp(-dt * 5); this.cx += (gx - this.cx) * r; this.cy += (gy - this.cy) * r;
    for (let i = 0; i < N; i++) {
      const p = K.pa[i], g = i * 4; if (p < 0) { cq_(A, g, G, g); P_[0] = this.Ap[0] * es; P_[1] = (this.Ap[1] + pie * .2) * es; P_[2] = this.Ap[2] * es; } else { mq_(G, p * 4, A, g, G, g); vq_(G, p * 4, M.lp[i * 3], M.lp[i * 3 + 1], M.lp[i * 3 + 2], T1); P_[i * 3] = P_[p * 3] + T1[0]; P_[i * 3 + 1] = P_[p * 3 + 1] + T1[1]; P_[i * 3 + 2] = P_[p * 3 + 2] + T1[2]; }
      const c = i === 3 ? .18 : i === 4 ? .30 : i === 5 ? .52 : 0; if (c && (this.cx || this.cy)) { _ce.set(this.cy * c, this.cx * c, 0, 'YXZ'); _cq.setFromEuler(_ce); Q1[0] = _cq.x; Q1[1] = _cq.y; Q1[2] = _cq.z; Q1[3] = _cq.w; mq_(Q1, 0, G, g, G, g); }
      // De pie y platicando nadie abre las piernas como para pelear: se cierra el compás desde la cadera y el pie sigue plano
      if (pie > .02 && (i === 14 || i === 18 || i === 16 || i === 20)) { const f = (i < 17 ? 1 : -1) * (i === 16 || i === 20 ? -1 : 1) * pie * .5; Q1[0] = f * (i < 17 ? 1.35 : 1.75); Q1[1] = 0; Q1[2] = -f; Q1[3] = Math.sqrt(1 - Q1[0] * Q1[0] - Q1[2] * Q1[2]); mq_(Q1, 0, G, g, G, g); }
    }
    for (let i = 0; i < N; i++) m4_(G, i * 4, P_, i * 3, 0, 0, 0, this.b[i].matrixWorld.elements);
  }
}
