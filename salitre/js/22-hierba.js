'use strict';
// ───────── Vegetación y piedra menuda alrededor del jugador, con viento y sin apariciones bruscas ─────────
const Hierba = {
  L: 8, R: 4, u: { vt: { value: 0 }, jug: { value: new THREE.Vector3() }, al: { value: 33 } }, lote: new Map(), cola: [],
  // Mata de hojas: tiras curvas de geometría, sin transparencias
  mata(n, alto, abre, ancho, sem) {
    const r = Azar(sem), P = [], N = [], C = [], I = []; for (let i = 0; i < n; i++) {
      const a = i / n * TAU + r.ran(-.4, .4), h = alto * r.ran(.55, 1), o = abre * r.ran(.35, 1), w = ancho * r.ran(.7, 1.2), c = Math.cos(a), s = Math.sin(a), b0 = r.ran(0, .05), q = P.length / 3, t = r.ran(.82, 1.12);
      for (const [u, k] of [[0, 1], [.5, .8], [1, 0]]) { const d = b0 + o * u * u, y = h * (u - .18 * u * u * (o / alto)), L = w * k * .5; for (const e of k ? [-1, 1] : [0]) { P.push(c * d - s * L * e, y, s * d + c * L * e); const nx = c * .35 - s * e * .3, nz = s * .35 + c * e * .3, m = Math.hypot(nx, 1, nz); N.push(nx / m, 1 / m, nz / m); const g = (.42 + .62 * u) * t; C.push(g, g * mez(.93, 1, u), g * mez(.80, .92, u)); } }
      I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2, q + 2, q + 3, q + 4);
    }
    return this.geo(P, N, C, I);
  },
  // Arbusto de hoja chica: ramas y hojas sueltas en una copa redonda
  copa(n, sem, seco) {
    const r = Azar(sem), P = [], N = [], C = [], I = [], cua = (p, d, u, l, w, c0, c1) => { const q = P.length / 3; for (const [a, b] of [[-w, 0], [w, 0], [0, 1]]) { for (let k = 0; k < 3; k++) P.push(p[k] + u[k] * a + d[k] * b * l); const x = p[0], y = p[1] - .1, z = p[2], m = Math.hypot(x, y, z) || 1; N.push(x / m, Math.max(.25, y / m), z / m); const c = b ? c1 : c0; C.push(...c); } I.push(q, q + 1, q + 2); };
    for (let i = 0; i < 16; i++) { const a = r() * TAU, e = r.ran(.35, 1.25), l = r.ran(.5, .95), d = [Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)]; cua([0, 0, 0], d, [-Math.sin(a), 0, Math.cos(a)], l, .013, [.34, .26, .18], [.42, .34, .24]); }
    for (let i = 0; i < n; i++) { const a = r() * TAU, e = Math.asin(r.ran(.05, 1)), R = r.ran(.45, 1) * .85, p = [Math.cos(a) * Math.cos(e) * R, Math.sin(e) * R * .85 + .06, Math.sin(a) * Math.cos(e) * R], b = r() * TAU, f = r.ran(-.3, .9), d = [Math.cos(b) * .7, f, Math.sin(b) * .7], u = [-Math.sin(b), 0, Math.cos(b)], g = r.ran(.5, 1.05) * (.55 + .5 * R); const c = seco ? [.56 * g, .43 * g, .27 * g] : [.40 * g, .43 * g, .20 * g]; cua(p, d, u, r.ran(.09, .17), seco ? .008 : .026, c.map(v => v * .75), c); }
    return this.geo(P, N, C, I);
  },
  geo(P, N, C, I) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setIndex(I); return g; },
  mat(alcance, viento) {
    const m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); m.onBeforeCompile = s => {
      Object.assign(s.uniforms, this.u); s.vertexShader = 'uniform float vt, al; uniform vec3 jug;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
        { vec3 b = instanceMatrix[3].xyz; float d = distance(b.xz, jug.xz), k = 1. - smoothstep(al * ${gl1(alcance * .72)}, al * ${gl1(alcance)}, d + 3. * fract(b.x * 7.31 + b.z * 3.7)); transformed *= k;
          float f = position.y * position.y * ${gl1(viento)}, q = b.x * .35 + b.z * .27, r = sin(vt * 1.7 + q) * .55 + sin(vt * 4.3 + q * 2.7) * .22 + .35; transformed.x += r * f; transformed.z += r * f * .45;
          vec2 v = b.xz - jug.xz; float e = smoothstep(1.1, .2, d) * position.y; transformed.xz += (d > .01 ? v / d : vec2(1., 0.)) * e * .55; transformed.y -= e * .3 * position.y; }`);
      // Las dos caras reciben la misma luz: las hojas dejan pasar el sol
      s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(vNormal);');
    }; m.customProgramCacheKey = () => 'hierba' + alcance + '_' + viento; return m;
  },
  init() {
    const n = (2 * this.R + 1) ** 2, K = this.K = [ // geometría, por lote, alcance, viento
      { g: this.mata(11, .46, .30, .023, 5), m: this.mat(1, .55), n: 36 }, { g: this.mata(12, .24, .24, .019, 8), m: this.mat(.86, .35), n: 22 }, { g: this.copa(150, 3, false), m: this.mat(1.15, .06), n: 2 }, { g: this.copa(120, 9, true), m: this.mat(1.15, .04), n: 2 }];
    { const g = new THREE.IcosahedronGeometry(1, 0), p = g.attributes.position, c = p.count, k = new Uint8Array(c * 4), w = new Uint8Array(c * 4).fill(255); for (let i = 0; i < c; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), q = .78 + .34 * h01(Math.round(x * 9), Math.round(y * 9), Math.round(z * 9)); p.setXYZ(i, x * q, y * q * .62, z * q); k[i * 4] = k[i * 4 + 1] = T.ROCA; } g.computeVertexNormals(); g.setAttribute('capa', new THREE.BufferAttribute(k, 4)); g.setAttribute('color', new THREE.BufferAttribute(w, 4, true)); K.push({ g, m: G.mat, n: 12, piedra: 1 }); }
    if (G.rap) { K[0].n = 13; K[0].g = this.mata(6, .46, .30, .034, 5); K[4].n = 5; } for (const q of K) { q.max = q.n * n; const m = q.i = new THREE.InstancedMesh(q.g, q.m, q.max); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(q.max * 3).fill(1), 3); m.instanceMatrix.array.fill(0); m.frustumCulled = false; m.receiveShadow = true; m.castShadow = false; G.escena.add(m); }
    this.libre = []; for (let i = 0; i < n; i++) this.libre.push(i);
  },
  limpia() { this.lote.clear(); this.cola.length = 0; this.libre = []; for (let i = 0; i < (2 * this.R + 1) ** 2; i++) this.libre.push(i); if (this.K) for (const q of this.K) { q.i.instanceMatrix.array.fill(0); trozo(q.i.instanceMatrix, 0, q.max * 16); } this.cx = null; },
  vacia(s) { for (const q of this.K) { q.i.instanceMatrix.array.fill(0, s * q.n * 16, (s + 1) * q.n * 16); suma(q.i.instanceMatrix, s * q.n * 16, q.n * 16); } },
  // Siembra un lote: respeta calles, banquetas, casas y pendientes
  siembra(tx, tz, s) {
    const L = this.L, X = tx * L, Z = tz * L, S = Sec.en(X + 4, Z + 4); if (!S) return false; const r = Azar(hash(tx, tz, SEMILLA + 907)), ciu = S.p.ciudad, ca = !!Sec.edificio(X + 4, Z + 4, 9), den = ruido(X / 46, Z / 46, 91);
    this.K.forEach((q, k) => {
      const A = q.i.instanceMatrix.array, C = q.i.instanceColor.array; let o = s * q.n; const fin = o + q.n; A.fill(0, o * 16, fin * 16); const pr = k === 0 ? suave(.12, .62, den) : k === 1 ? .45 + .5 * den : k === 2 ? .35 + .55 * den : k === 3 ? .45 : .85; const g0 = r() * L, g1 = r() * L;
      for (let i = 0; i < q.n; i++) {
        let x, z; if (k < 2 && i % 4) { x = X + (g0 + r.ran(-1.7, 1.7) + (i >> 3) * 3.1) % L; z = Z + (g1 + r.ran(-1.7, 1.7) + (i >> 3) * 4.7) % L; } else { x = X + r() * L; z = Z + r() * L; } const e = r(), y0 = r(), t0 = r(), w = r(); if (w > pr) continue;
        const su = superficie(x, z); if (su === T.ASFALTO) continue; let y; if (ciu) { if (su !== T.TIERRA || S.p.tipo === 'plaza' || S.p.tipo === 'centro' || S.p.tipo === 'industrial' || (k === 0 && w > pr * .5) || (k > 1 && k < 4 && w > pr * .35)) continue; y = ciu.h + .125; } else { y = suelo(x, z); if (Math.abs(suelo(x + .8, z) - y) + Math.abs(suelo(x, z + .8) - y) > .75) continue; }
        if (ca && Sec.edificio(x, z, k > 1 && k < 4 ? 1 : .25)) continue; if (S.p.lugar && !ciu && Math.hypot(x - S.cx * CH - 32, z - S.cz * CH - 32) < 10 && k !== 4) continue;
        const a = y0 * TAU, c = Math.cos(a), n = Math.sin(a), es = q.piedra ? .035 + .16 * e * e * e : k < 2 ? .7 + .75 * e : .45 + .55 * e, j = o * 16; A[j] = c * es; A[j + 2] = -n * es; A[j + 5] = es * (q.piedra ? 1 : .85 + .35 * t0); A[j + 8] = n * es; A[j + 10] = c * es; A[j + 12] = x; A[j + 13] = y - (q.piedra ? es * .12 : .02); A[j + 14] = z; A[j + 15] = 1;
        const v = o * 3; if (q.piedra) { C[v] = .82 + t0 * .2; C[v + 1] = .72 + t0 * .16; C[v + 2] = .60 + t0 * .15; } else if (k < 2) { C[v] = .80 + t0 * .2; C[v + 1] = .62 + t0 * .15; C[v + 2] = .31 + t0 * .1; } else { C[v] = .85 + t0 * .3; C[v + 1] = .85 + t0 * .25; C[v + 2] = .8 + t0 * .2; } o++;
      }
      suma(q.i.instanceMatrix, s * q.n * 16, q.n * 16); suma(q.i.instanceColor, s * q.n * 3, q.n * 3);
    }); return true;
  },
  paso(x, y, z, t) {
    const po = Ritmo.modo >= 2 || Ritmo.modo === 0 && Ritmo.e < (this.po ? .56 : .47); if (po !== this.po) { this.po = po; this.K[1].i.visible = this.K[3].i.visible = !po; }
    this.u.vt.value = t; this.u.jug.value.set(x, y, z); const L = this.L, R = this.R, cx = Math.floor(x / L), cz = Math.floor(z / L), k = cx + ',' + cz + ',' + SEMILLA; if (this.sem !== SEMILLA) { this.sem = SEMILLA; this.limpia(); }
    if (k !== this.cx) { this.cx = k; for (const [q, v] of this.lote) if (Math.abs(v.x - cx) > R || Math.abs(v.z - cz) > R) { this.lote.delete(q); this.libre.push(v.s); this.vacia(v.s); } this.cola.length = 0; for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (!this.lote.has((cx + i) + ',' + (cz + j))) this.cola.push([cx + i, cz + j, i * i + j * j]); this.cola.sort((a, b) => b[2] - a[2]); }
    for (let n = 0; n < 2 && this.cola.length; n++) { const [a, b, d] = this.cola.pop(), s = this.libre.pop(); if (s === undefined) return; if (this.siembra(a, b, s)) this.lote.set(a + ',' + b, { x: a, z: b, s }); else { this.libre.push(s); this.cola.unshift([a, b, d]); return; } }
  }
};
