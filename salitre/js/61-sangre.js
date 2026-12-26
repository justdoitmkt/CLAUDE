'use strict';
/* ───────── Sangre: gotas, salpicaduras, chorros, charcos y trozos ─────────
   Todo vive en grupos de tamaño fijo: no crece con la pelea y cada grupo se dibuja de un solo golpe. */

// Fotograma de manchas: 8 casillas (4×2) pintadas al arrancar. 0-2 estallido, 3 rocío con dirección, 4-5 escurrida, 6 charco, 7 goteo
function pintaManchas() {
  const S = 256, c = document.createElement('canvas'); c.width = S * 4; c.height = S * 2; const x = c.getContext('2d'), r = Azar(4177), T2 = Math.PI * 2;
  const tono = k => `rgba(${132 + k * 58 | 0},${7 + k * 9 | 0},${7 + k * 7 | 0},`, bola = (a, b, q, k = r(), al = .96) => { x.fillStyle = tono(k) + al + ')'; x.beginPath(); x.arc(a, b, q, 0, T2); x.fill(); };
  const raya = (a, b, an, l, w, k) => { x.fillStyle = tono(k) + '.95)'; x.save(); x.translate(a, b); x.rotate(an); x.beginPath(); x.moveTo(0, -w); x.quadraticCurveTo(l * .55, -w * .35, l, -w * .16); x.lineTo(l, w * .16); x.quadraticCurveTo(l * .55, w * .35, 0, w); x.fill(); x.restore(); bola(a + Math.cos(an) * l, b + Math.sin(an) * l, w * (.3 + r() * .4), k); };
  const celda = (i, f) => { x.save(); x.beginPath(); x.rect((i % 4) * S + 3, (i >> 2) * S + 3, S - 6, S - 6); x.clip(); x.translate((i % 4) * S + S / 2, (i >> 2) * S + S / 2); f(); x.globalCompositeOperation = 'source-atop'; for (let k = 0; k < 60; k++) { x.fillStyle = r() < .6 ? 'rgba(58,1,2,.15)' : 'rgba(214,30,22,.10)'; x.beginPath(); x.arc((r() - .5) * S, (r() - .5) * S, 4 + r() * 20, 0, T2); x.fill(); } x.restore(); };
  for (let i = 0; i < 3; i++) celda(i, () => { const n = 9 + i * 3; for (let k = 0; k < n; k++) { const a = r() * T2, d = r() * 24; bola(Math.cos(a) * d, Math.sin(a) * d, 12 + r() * 17, r() * .5); } for (let k = 0; k < 17 + i * 5; k++) raya(0, 0, r() * T2, 46 + Math.pow(r(), 1.5) * 70, 3.5 + r() * 6.5, r() * .7); for (let k = 0; k < 70; k++) { const a = r() * T2, d = 40 + Math.pow(r(), .8) * 80; bola(Math.cos(a) * d, Math.sin(a) * d, .7 + Math.pow(r(), 3) * 6, r()); } });
  celda(3, () => { for (let k = 0; k < 12; k++) bola((r() - .5) * 46, 78 + r() * 30, 7 + r() * 13, r() * .5); for (let k = 0; k < 30; k++) { const an = -Math.PI / 2 + (r() - .5) * 1.15; raya((r() - .5) * 26, 88, an, 40 + Math.pow(r(), .8) * 165, 2 + r() * 6, r() * .8); } for (let k = 0; k < 90; k++) { const an = -Math.PI / 2 + (r() - .5) * 1.3, d = 40 + r() * 170, q = .8 + Math.pow(r(), 3) * 5; x.save(); x.translate(Math.cos(an) * d, 92 + Math.sin(an) * d); x.rotate(an); x.scale(1.6 + d / 90, 1); bola(0, 0, q, r()); x.restore(); } });
  for (let i = 4; i < 6; i++) celda(i, () => { for (let k = 0; k < 8 + i; k++) bola((r() - .5) * 84, -86 + r() * 18, 6 + r() * 11, r() * .5); for (let k = 0; k < 7 + i; k++) { const a = (r() - .5) * 118, l = 40 + Math.pow(r(), .8) * 150, w = 1.6 + r() * 3.4; let X = a; x.strokeStyle = tono(r() * .5) + '.95)'; x.lineCap = 'round'; for (let y = 0; y < l; y += 9) { x.lineWidth = w * 2 * (1 - y / l * .35); x.beginPath(); x.moveTo(X, -84 + y); X += (r() - .5) * 2.2; x.lineTo(X, -84 + y + 9); x.stroke(); } bola(X, -84 + l, w * 1.75, .2); } });
  celda(6, () => { const P0 = [], n = 40; for (let k = 0; k < n; k++) P0.push(84 + 17 * Math.sin(k / n * T2 * 3 + 1) + 12 * Math.sin(k / n * T2 * 5 + 2) + r() * 5); x.fillStyle = 'rgba(128,6,7,.98)'; x.beginPath(); for (let k = 0; k <= n; k++) { const a = k / n * T2, a1 = (k + .5) / n * T2, p = P0[k % n], q = (P0[k % n] + P0[(k + 1) % n]) / 2; k ? x.quadraticCurveTo(Math.cos(a) * p, Math.sin(a) * p, Math.cos(a1) * q, Math.sin(a1) * q) : x.moveTo(Math.cos(a1) * q, Math.sin(a1) * q); } x.fill(); const g = x.createRadialGradient(0, 0, 10, 0, 0, 112); g.addColorStop(0, 'rgba(66,2,3,.72)'); g.addColorStop(.75, 'rgba(84,3,4,.4)'); g.addColorStop(1, 'rgba(120,12,10,0)'); x.globalCompositeOperation = 'source-atop'; x.fillStyle = g; x.fillRect(-128, -128, 256, 256); x.globalCompositeOperation = 'source-over'; for (let k = 0; k < 12; k++) { const a = r() * T2, d = 98 + r() * 20; bola(Math.cos(a) * d, Math.sin(a) * d, 1 + r() * 5, .2); } });
  celda(7, () => { for (let k = 0; k < 130; k++) { const a = r() * T2, d = Math.pow(r(), .7) * 116; bola(Math.cos(a) * d, Math.sin(a) * d, .8 + Math.pow(r(), 2.4) * 8.5, r()); } });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

// ── Manchas en pisos y paredes ──
const Manchas = {
  N: 380, k: 0, n: 0, crece: [],
  init() {
    const g = new THREE.PlaneGeometry(1, 1), N = this.N; this.cel = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); this.cel.setUsage(THREE.DynamicDrawUsage); g.setAttribute('cel', this.cel);
    const pre = s => { s.vertexShader = 'attribute vec4 cel; varying vec4 vCel;\n' + s.vertexShader.replace('#include <uv_vertex>', '#include <uv_vertex>\nvec2 u0 = uv; if (cel.w > 1.5) u0.x = 1. - u0.x; vMapUv = u0 * vec2(.25, .5) + cel.xy; vCel = vec4(cel.xyz, mod(cel.w, 2.));'); s.fragmentShader = 'varying vec4 vCel;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .34, .09) * (.4 + diffuseColor.r * 2.), vCel.w) * vCel.z; diffuseColor.a = smoothstep(.25, .62, diffuseColor.a) * .97; gBr.x = .3;'); }; pre.k = 'mancha';
    const mat = lucir(mezclaT(new THREE.MeshLambertMaterial({ map: pintaManchas(), depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 })), .8, 90, .55, pre);
    const m = this.m = new THREE.InstancedMesh(g, mat, N); m.count = 0; m.frustumCulled = false; m.receiveShadow = true; m.renderOrder = 2; G.escena.add(m); this._m = new THREE.Matrix4(); this._a = new THREE.Vector3(); this._b = new THREE.Vector3(); this._n = new THREE.Vector3();
  },
  // ¿La mancha cabe en la superficie o quedaría flotando en el borde?
  cabe(x, y, z, a, b, n, s, l) { for (const [i, j] of [[-.38, -.38], [.38, -.38], [-.38, .38], [.38, .38]]) { const r = rayo(x + n.x * .08 + a.x * s * i + b.x * l * j, y + n.y * .08 + a.y * s * i + b.y * l * j, z + n.z * .08 + a.z * s * i + b.z * l * j, -n.x, -n.y, -n.z, .2); if (!r || Math.abs(r.d - .08) > .07) return false; } return true; },
  /* c casilla, posición y normal, tamaño, hacia dónde apunta (rocío y escurridas), o.crece segundos, o.lar proporción de largo, o.t oscuridad, o.v 1 si no es sangre roja */
  pon(c, x, y, z, nx, ny, nz, tam, d, o = {}) {
    const n = this._n.set(nx, ny, nz), b = this._b, a = this._a; if (d) { b.set(d[0], d[1], d[2]); b.addScaledVector(n, -b.dot(n)); } if (!d || b.lengthSq() < .01) { const q = Math.random() * 6.283; b.set(Math.cos(q), Math.sin(q) * .3, Math.sin(q)); b.addScaledVector(n, -b.dot(n)); if (b.lengthSq() < .01) { b.set(0, 1, 0); b.addScaledVector(n, -b.dot(n)); } } b.normalize(); a.crossVectors(b, n).normalize();
    let l = o.lar || 1; for (let i = 0; i < 3 && !o.libre; i++) { if (this.cabe(x, y, z, a, b, n, tam, tam * l)) break; tam *= .6; if (i === 2 && tam < .12) return -1; }
    const k = this.k++ % this.N, C = this.cel.array; C[k * 4] = (c % 4) * .25; C[k * 4 + 1] = c < 4 ? .5 : 0; C[k * 4 + 2] = o.t || .60 + Math.random() * .24; C[k * 4 + 3] = (o.v ? 1 : 0) + (Math.random() < .5 ? 2 : 0); this.cel.needsUpdate = true; this.m.count = Math.min(this.N, this.k);
    const al = .008 + (o.tie ? tam * .045 : 0), e = { k, x: x + nx * al, y: y + ny * al, z: z + nz * al, a: a.clone(), b: b.clone(), n: n.clone(), s: tam, l: tam * l, t: 0, T: o.crece || 0, bajar: o.baja ? 1 : 0 }; const i = this.crece.findIndex(q => q.k === k); if (i >= 0) this.crece.splice(i, 1); if (e.T) this.crece.push(e); this.mat_(e, e.T ? .12 : 1); return k;
  },
  mat_(e, u) { const M = this._m, w = e.bajar ? 1 : u, L = e.l * (e.bajar ? .3 + .7 * u : u), q = e.bajar ? (e.l - L) / 2 : 0; M.set(e.a.x * e.s * w, e.b.x * L, e.n.x, e.x + e.b.x * q, e.a.y * e.s * w, e.b.y * L, e.n.y, e.y + e.b.y * q, e.a.z * e.s * w, e.b.z * L, e.n.z, e.z + e.b.z * q, 0, 0, 0, 1); this.m.setMatrixAt(e.k, M); this.m.instanceMatrix.needsUpdate = true; },
  paso(dt) { for (let i = this.crece.length - 1; i >= 0; i--) { const e = this.crece[i]; e.t += dt; const u = Math.min(1, e.t / e.T); this.mat_(e, .12 + .88 * (1 - Math.pow(1 - u, 2.2))); if (u >= 1) this.crece.splice(i, 1); } },
  limpiar() { this.k = 0; this.crece.length = 0; if (this.m) this.m.count = 0; }
};

// ── Gotas en el aire: se estiran con la velocidad, caen y manchan ──
const Gotas = {
  N: 900, i: 0, viv: 0, man: 0,
  init() {
    const N = this.N, q = new THREE.PlaneGeometry(1, 1), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); const at = (k, n) => { const a = new THREE.InstancedBufferAttribute(new Float32Array(N * n), n); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, a); return a; };
    this.P = at('pos', 3); this.V = at('vel', 3); this.D = at('dat', 4); this.vida = new Float32Array(N); this.dur = new Float32Array(N); this.pi = new Float32Array(N); this.pr = new Float32Array(N); this.luz = { value: new THREE.Color(1, 1, 1) }; g.instanceCount = N;
    const m = new THREE.ShaderMaterial({ depthWrite: false, uniforms: { luz: this.luz }, vertexShader: `attribute vec3 pos, vel; attribute vec4 dat; varying vec2 q; varying vec4 vd; varying float es;
      void main(){ vec4 c = modelViewMatrix * vec4(pos, 1.); vec3 v = (modelViewMatrix * vec4(vel, 0.)).xyz; float vl = length(v.xy); vec2 d = vl > .05 ? v.xy / vl : vec2(0., 1.); float s = dat.x, L = s + min(vl * .022 * dat.z, s * 9.); es = L / s; if (dat.w < 1.5) s *= mix(1., .62, clamp(es * .14 - .14, 0., 1.)); c.xy += d * position.y * L + vec2(d.y, -d.x) * position.x * s; q = position.xy * 2.; vd = dat; gl_Position = projectionMatrix * c; if (dat.y <= 0.) gl_Position = vec4(2., 2., 2., 1.); }`,
      fragmentShader: `varying vec2 q; varying vec4 vd; varying float es; uniform vec3 luz; void main(){ float w = mix(1., .55 + .45 * smoothstep(-1., .7, q.y), step(1.6, es)); float r = length(vec2(q.x / w, q.y)); float tp = floor(vd.w + .5), niebla = step(1.5, tp), a = mix(1. - smoothstep(.72, 1., r), pow(max(0., 1. - r), 1.4) * .55, niebla) * vd.y; if (a < .02) discard;
      vec3 c = mix(vec3(.135, .004, .004), vec3(.13, .15, .03), step(.5, mod(tp, 2.))); c *= mix(.75 + .5 * smoothstep(.9, -.6, q.x + q.y), 1.25, niebla); c += (1. - niebla) * vec3(.16, .09, .08) * smoothstep(.2, .0, length(q - vec2(-.3, .32))); gl_FragColor = vec4(c * luz, a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` }); mezclaT(m); const M = new THREE.Mesh(g, m); M.frustumCulled = false; M.renderOrder = 5; G.escena.add(M); this.m = M;
  },
  // tipo: 0 sangre, 1 humor de alacrán, +2 si es niebla. mancha: probabilidad de dejar marca al caer
  una(x, y, z, vx, vy, vz, s, dur, tipo = 0, py = -1e9, mancha = 0, est = 1) { const i = this.i = (this.i + 1) % this.N, a = i * 3, b = i * 4; const P_ = this.P.array, V = this.V.array, D = this.D.array; P_[a] = x; P_[a + 1] = y; P_[a + 2] = z; V[a] = vx; V[a + 1] = vy; V[a + 2] = vz; D[b] = s; D[b + 1] = 1; D[b + 2] = est; D[b + 3] = tipo; this.vida[i] = this.dur[i] = dur; this.pi[i] = py; this.pr[i] = mancha; this.viv = 1; },
  paso(dt) {
    this.man = Math.min(8, this.man + dt * 60); if (!this.viv) return; const P_ = this.P.array, V = this.V.array, D = this.D.array; let v = 0; const f = Math.exp(-dt * .9), fn = Math.exp(-dt * 5);
    for (let i = 0; i < this.N; i++) {
      if (this.vida[i] <= 0) { if (D[i * 4 + 1]) D[i * 4 + 1] = 0; continue; } v++; const a = i * 3, b = i * 4, nb = D[b + 3] >= 2; this.vida[i] -= dt; V[a + 1] -= (nb ? 1.4 : 11.5) * dt; const k = nb ? fn : f; V[a] *= k; V[a + 2] *= k; if (nb) { V[a + 1] *= k; D[b] += dt * 1.1; } P_[a] += V[a] * dt; P_[a + 1] += V[a + 1] * dt; P_[a + 2] += V[a + 2] * dt; D[b + 1] = nb ? lim(this.vida[i] / this.dur[i] * 1.3, 0, 1) : this.vida[i] > 0 ? 1 : 0;
      if (!nb && P_[a + 1] < this.pi[i] + .02) { this.vida[i] = 0; D[b + 1] = 0; if (this.man >= 1 && Math.random() < this.pr[i]) { this.man--; const x = P_[a], z = P_[a + 2], r = rayo(x, this.pi[i] + .25, z, 0, -1, 0, .6); if (r && r.ny > .5) Manchas.pon(7, r.x, r.y, r.z, r.nx, r.ny, r.nz, .14 + D[b] * 7 + Math.random() * .2, null, { v: D[b + 3] & 1 }); } }
    }
    this.viv = v; this.P.needsUpdate = this.V.needsUpdate = this.D.needsUpdate = true; const n = lim(Cielo.noche, 0, 1), h = G.hemi; this.luz.value.copy(h.color).multiplyScalar(h.intensity * mez(1.15, .42, n)); if (n < .9) this.luz.value.lerp(G.sol.color, .35 * (1 - n));
  },
  limpiar() { this.vida.fill(0); this.D.array.fill(0); this.D.needsUpdate = true; }
};

// ── Trozos de carne y hueso ──
const Trozos = {
  N: 96, i: 0, l: [],
  init() {
    const g = new THREE.IcosahedronGeometry(1, 1), p = g.attributes.position, r = Azar(77), h = new Map(); for (let i = 0; i < p.count; i++) { const k = p.getX(i).toFixed(2) + p.getY(i).toFixed(2) + p.getZ(i).toFixed(2); if (!h.has(k)) h.set(k, .55 + r() * .75); const s = h.get(k); p.setXYZ(i, p.getX(i) * s, p.getY(i) * s * .62, p.getZ(i) * s * .8); } g.computeVertexNormals();
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'); x.fillStyle = '#c9b7ae'; x.fillRect(0, 0, 64, 64); for (let i = 0; i < 150; i++) { x.fillStyle = r() < .5 ? `rgba(90,50,45,${.2 + r() * .3})` : `rgba(255,235,215,${.2 + r() * .35})`; x.beginPath(); x.ellipse(r() * 64, r() * 64, 1 + r() * 7, .8 + r() * 2.2, r() * 3, 0, 7); x.fill(); } const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const m = this.m = new THREE.InstancedMesh(g, lucir(new THREE.MeshLambertMaterial({ map: t }), .9, 60, 1), this.N); m.count = 0; m.frustumCulled = false; m.receiveShadow = true; m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(this.N * 3), 3); G.escena.add(m); this._o = new THREE.Object3D(); this._c = new THREE.Color();
  },
  // tipo: 0 carne, 1 hueso, 2 sesos, 3 alacrán
  una(x, y, z, vx, vy, vz, s, tipo = 0) { const i = this.i++ % this.N, C = [[.34, .028, .022], [.62, .47, .33], [.5, .17, .15], [.2, .13, .04]][tipo], k = .7 + Math.random() * .5; this.l[i] = { i, x, y, z, vx, vy, vz, s, tipo, rx: Math.random() * 6, ry: Math.random() * 6, rz: Math.random() * 6, gx: (Math.random() - .5) * 24, gy: (Math.random() - .5) * 24, f: y - 9, n: Math.random() * 3 | 0, t: 0, go: 0, e: tipo === 1 ? [1.5, .5, .55] : [1, .75 + Math.random() * .5, .8 + Math.random() * .5] }; this.m.setColorAt(i, this._c.setRGB(C[0] * k, C[1] * k, C[2] * k)); this.m.instanceColor.needsUpdate = true; this.m.count = Math.min(this.N, this.i); this.pon_(this.l[i]); },
  pon_(q) { const o = this._o; o.position.set(q.x, q.y, q.z); o.rotation.set(q.rx, q.ry, q.rz); o.scale.set(q.s * q.e[0], q.s * q.e[1], q.s * q.e[2]); o.updateMatrix(); this.m.setMatrixAt(q.i, o.matrix); this.m.instanceMatrix.needsUpdate = true; },
  paso(dt) {
    for (const q of this.l) {
      if (!q || q.fin) continue; q.t += dt; q.vy -= 13 * dt; if ((q.n = (q.n + 1) % 3) === 0 || q.f < q.y - 8) q.f = piso(q.x, q.z, q.y + .05, .03, .1); const nx = q.x + q.vx * dt, nz = q.z + q.vz * dt; if (q.n === 1 && ocupado(nx, nz, q.y - .02, q.y + .04, q.s)) { if (Math.hypot(q.vx, q.vz) > 2 && Math.random() < .6) { const v = Math.hypot(q.vx, q.vz), r = rayo(q.x, q.y, q.z, q.vx / v, 0, q.vz / v, .5); if (r) Manchas.pon(5, r.x, r.y - .12, r.z, r.nx, r.ny, r.nz, .22, [0, 1, 0], { lar: 1.7, crece: 2.5, baja: 1, v: q.tipo === 3 }); } q.vx *= -.12; q.vz *= -.12; } else { q.x = nx; q.z = nz; } q.y += q.vy * dt; q.rx += q.gx * dt; q.ry += q.gy * dt;
      q.go -= dt; if (q.go < 0 && q.t < .9) { q.go = .045; Gotas.una(q.x, q.y, q.z, q.vx * .3, q.vy * .3, q.vz * .3, .007 + Math.random() * .010, .6, q.tipo === 3 ? 1 : 0, q.f, .1); }
      const y = q.f + q.s * .42; if (q.y < y) { q.y = y; if (q.vy < -2.2) { if (!q.pl) { q.pl = 1; if (Math.random() < .5) Manchas.pon(Math.random() * 3 | 0, q.x, q.f, q.z, 0, 1, 0, .14 + q.s * 2.4, null, { v: q.tipo === 3 }); if (Math.random() < .5) Son.pon('g_trozo', { x: q.x, y: q.y, z: q.z, v: .45, al: 16 }); } q.vy *= -.18; q.gx *= .3; q.gy *= .3; } else { q.vy = 0; q.gx = q.gy = 0; } q.vx *= .55; q.vz *= .55; if (q.t > .5 && Math.abs(q.vx) + Math.abs(q.vz) < .06 && !q.vy) { q.fin = 1; } } else if (q.t > 6) q.fin = 1; this.pon_(q);
    }
  },
  limpiar() { this.l.length = 0; this.i = 0; if (this.m) this.m.count = 0; }
};

const Sangre = {
  cho: [], pen: [],
  init() { Manchas.init(); Gotas.init(); Trozos.init(); },
  limpiar() { this.cho.length = this.pen.length = 0; Manchas.limpiar(); Gotas.limpiar(); Trozos.limpiar(); },
  // Ráfaga de gotas en una dirección. F: 0.2 rozón … 3 destrozo
  rocia(x, y, z, dx, dy, dz, F, tipo = 0, ab = .5) {
    const py = piso(x, z, y + .1, .05, .1), n = Math.min(90, 16 + F * 40 | 0), v0 = 2.7 + Math.min(3, F) * 1.7; for (let i = 0; i < n; i++) { const v = v0 * (.3 + Math.random()), a = ab * (1.2 - v / v0 * .5) * 2; Gotas.una(x, y, z, dx * v + (Math.random() - .5) * a * v0 * .8, dy * v + (Math.random() - .3) * a * v0 * .7 + .7, dz * v + (Math.random() - .5) * a * v0 * .8, .006 + Math.pow(Math.random(), 3) * (.024 + F * .006), .55 + Math.random() * .8, tipo, py, .16); }
    for (let i = 0; i < 3 + F * 3; i++) Gotas.una(x, y, z, dx * 1.6 + (Math.random() - .5) * 1.5, dy + (Math.random() - .3) * 1.2, dz * 1.6 + (Math.random() - .5) * 1.5, .13 + F * .08 + Math.random() * .14, .26 + Math.random() * .28, tipo + 2, -1e9, 0, 0);
  },
  // Lo que la bala saca por detrás: busca pared o piso y lo mancha cuando la sangre llega
  salpica(x, y, z, dx, dy, dz, F, tipo = 0) {
    const n = F < .3 ? 1 : F < .6 ? 2 : F < 1.2 ? 4 : 6, al = 2.2 + Math.min(F, 2) * 1.3; for (let i = 0; i < n; i++) {
      const ab = i ? .5 : .1; let X = dx + (Math.random() - .5) * ab, Y = dy - .10 - Math.random() * .22 * (i ? 1.6 : 1) + (i ? (Math.random() - .5) * .3 : 0), Z = dz + (Math.random() - .5) * ab; const l = Math.hypot(X, Y, Z); X /= l; Y /= l; Z /= l; const r = rayo(x, y, z, X, Y, Z, al); if (!r) continue; const pared = Math.abs(r.ny) < .5, q = 1 - r.d / al * .45, tam = (.55 + Math.min(F, 2.2) * .62) * q * (i ? .5 + Math.random() * .4 : 1), ob = pared ? 0 : 1;
      this.pen.push({ t: r.d / (6 + F * 2), a: [ob && r.d > .7 ? 3 : Math.random() * 3 | 0, r.x, r.y, r.z, r.nx, r.ny, r.nz, tam, ob ? [X, 0, Z] : [X, Y + .3, Z], { v: tipo, lar: ob && r.d > .7 ? 1.35 : 1 }], es: pared && F > .3 && i < 2 ? [4 + (Math.random() * 2 | 0), r.x, r.y - tam * .42, r.z, r.nx, r.ny, r.nz, tam * .62, [0, 1, 0], { v: tipo, lar: 1.7, crece: 3.5 + Math.random() * 3, baja: 1 }] : null });
    }
  },
  // Chorro pegado a un hueso: late, pierde fuerza y deja rastro donde cae
  chorro(e, hueso, loc, dir, dur, f, tipo = 0) { const v = this.cho.filter(c => c.e === e); if (v.length > 3) this.cho.splice(this.cho.indexOf(v[0]), 1); if (this.cho.length > 9) this.cho.shift(); this.cho.push({ e, h: hueso, p: loc.clone(), d: dir.clone(), t: 0, T: dur, f, ac: 0, fr: 2.1 + Math.random() * .5, s: Math.random(), tipo, py: null, k: 0 }); if (Math.hypot(e.x - P.x, e.z - P.z) < 14) Son.pon('g_chorro', { x: e.x, y: e.y + 1, z: e.z, v: .35 + f * .25, al: 18 }); },
  // Se acabó ese cuerpo: nada queda chorreando en el aire
  suelta(e) { for (let i = this.cho.length - 1; i >= 0; i--) if (this.cho[i].e === e) this.cho.splice(i, 1); },
  trozos(x, y, z, dx, dy, dz, n, F, tipos = [0, 0, 1], s = .03) { for (let i = 0; i < n; i++) { const v = (1.2 + Math.random() * 2.6) * (.7 + F * .4); Trozos.una(x + (Math.random() - .5) * .08, y + (Math.random() - .5) * .08, z + (Math.random() - .5) * .08, dx * v + (Math.random() - .5) * 2.6, dy * v + .8 + Math.random() * 2.6, dz * v + (Math.random() - .5) * 2.6, s * (.45 + Math.random() * .9), tipos[Math.random() * tipos.length | 0]); } },
  charco(x, y, z, tam, T = 7, tipo = 0) { const r = rayo(x, y + .35, z, 0, -1, 0, 1.2); if (r && r.ny > .6) Manchas.pon(6, r.x, r.y, r.z, r.nx, r.ny, r.nz, tam, null, { crece: T, t: .62, v: tipo, tie: r.suelo }); },
  paso(dt) {
    for (let i = this.pen.length - 1; i >= 0; i--) { const q = this.pen[i]; if ((q.t -= dt) < 0) { this.pen.splice(i, 1); Manchas.pon(...q.a); if (q.es) Manchas.pon(...q.es); } }
    for (let i = this.cho.length - 1; i >= 0; i--) {
      const c = this.cho[i], b = c.h; c.t += dt; if (c.t > c.T) { this.cho.splice(i, 1); continue; } if (Math.hypot(c.e.x - P.x, c.e.z - P.z) > 45) continue; const u = c.t / c.T, pul = Math.pow(Math.abs(Math.sin(c.t * c.fr * Math.PI + .9)), .7), f = c.f * (1 - u * .72) * (.3 + .7 * pul); c.ac += dt * (46 + 120 * f);
      if (c.ac < 1) continue; b.updateWorldMatrix(true, false); const p = _sa.copy(c.p).applyMatrix4(b.matrixWorld), d = _sb.copy(c.d).transformDirection(b.matrixWorld); if ((c.k = (c.k + 1) % 5) === 1 || c.py === null) c.py = piso(p.x + d.x * .4, p.z + d.z * .4, p.y + .1, .04, .1);
      while (c.ac >= 1) { c.ac--; const v = 1.1 + 3.3 * f * (.8 + Math.random() * .35), a = .22 + (1 - f) * .3; Gotas.una(p.x, p.y, p.z, d.x * v + (Math.random() - .5) * a * v, d.y * v + (Math.random() - .5) * a * v + .25, d.z * v + (Math.random() - .5) * a * v, .007 + Math.pow(Math.random(), 2) * .016 + f * .004, 1.4, c.tipo, c.py, .17, 1.35); }
    }
    Gotas.paso(dt); Trozos.paso(dt); Manchas.paso(dt);
  }
};
const _sa = new THREE.Vector3(), _sb = new THREE.Vector3();
