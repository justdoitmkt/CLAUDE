'use strict';
// ───────── Núcleo gráfico: materiales, luz, cielo, partículas ─────────
const G = { cal: 1, relojSombra: 0 };

// Etalonado cálido y polvoso: se inyecta como mapeo de tonos propio, sin costo de posproceso
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 c ) {
    c *= toneMappingExposure;
    c = clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14), 0., 1.);
    float l = dot(c, vec3(.2126,.7152,.0722));
    c = mix(vec3(l), c, .84);
    return clamp(c * mix(vec3(1.08,.96,.80), vec3(1.05,1.0,.92), smoothstep(0.,.6,l)), 0., 1.);
  }`);

function capasExtra() {
  const N = 256, mk = f => { const c = document.createElement('canvas'); c.width = c.height = N; const x = c.getContext('2d', { willReadFrequently: true }); f(x); return x.getImageData(0, 0, N, N).data; };
  const r = Azar(42), g = G.tira;
  const base = (x, capa, osc = 0) => { x.drawImage(g, 0, capa * N, N, N, 0, 0, N, N); if (osc) { x.fillStyle = `rgba(0,0,0,${osc})`; x.fillRect(0, 0, N, N); } };
  const rot = de => x => {
    for (let i = 0; i < 8; i++) {
      const t = ROTULOS[de + i], y = i * 32, f = [['#7a1f14', '#ffe2a8'], ['#134a45', '#ffd98a'], ['#e0c48c', '#5a1c10'], ['#1e2a38', '#ffb84a'], ['#5b3a16', '#ffe9c4'], ['#d8d2c0', '#7c1a12'], ['#2b4a63', '#fff0cf'], ['#8a5a12', '#fff3d6']][(i + de) % 8];
      x.fillStyle = f[0]; x.fillRect(0, y, N, 32); x.strokeStyle = f[1]; x.lineWidth = 2; x.strokeRect(3, y + 3, N - 6, 26);
      x.fillStyle = f[1]; x.textAlign = 'center'; x.textBaseline = 'middle';
      let s = 23; do { x.font = `900 ${s}px "Arial Narrow", Arial, sans-serif`; s--; } while (x.measureText(t).width > N - 22);
      x.fillText(t, N / 2, y + 17);
      x.globalAlpha = .28; for (let k = 0; k < 26; k++) { x.fillStyle = r.si(.5) ? '#3a2412' : f[0]; x.fillRect(r() * N, y + r() * 32, r() * 22, r() * 3); } x.globalAlpha = 1;
    }
  };
  return [
    mk(x => { // 24 fachada lejana
      base(x, T.YESO, .12);
      for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { x.fillStyle = '#15130f'; x.fillRect(i * 128 + 34, j * 128 + 30, 60, 58); x.fillStyle = 'rgba(120,130,120,.25)'; x.fillRect(i * 128 + 38, j * 128 + 34, 22, 26); x.fillStyle = '#7b6a52'; x.fillRect(i * 128 + 30, j * 128 + 88, 68, 5); }
    }),
    mk(x => { base(x, T.PANEL, .15); x.strokeStyle = 'rgba(0,0,0,.6)'; x.lineWidth = 7; for (const [a, b, w, h] of [[34, 18, 82, 96], [140, 18, 82, 96], [34, 138, 82, 100], [140, 138, 82, 100]]) { x.strokeRect(a, b, w, h); x.fillStyle = 'rgba(255,220,160,.07)'; x.fillRect(a, b, w, h); } x.fillStyle = '#c9a24a'; x.beginPath(); x.arc(238, 130, 8, 0, 7); x.fill(); }),
    mk(x => { base(x, T.ACERO, .1); x.strokeStyle = 'rgba(0,0,0,.55)'; x.lineWidth = 8; x.strokeRect(10, 10, 236, 236); x.strokeRect(60, 30, 136, 50); x.fillStyle = '#111'; x.fillRect(66, 36, 124, 38); x.fillStyle = '#9a958a'; x.fillRect(214, 116, 26, 12); }),
    mk(x => { // 27 anaquel con mercancía
      base(x, T.TABLA, .5); const cs = ['#9c3b22', '#c98d2b', '#476b4e', '#d9c7a0', '#2f5468', '#7a2e3a', '#b8b09a', '#5b4a36'];
      for (let j = 0; j < 4; j++) { let px = 4; x.fillStyle = '#0d0a07'; x.fillRect(0, j * 64, N, 56); while (px < 246) { const w = r.ent(12, 30), h = r.ent(18, 46); if (r.si(.62)) { x.fillStyle = r.de(cs); x.fillRect(px, j * 64 + 56 - h, w, h); x.fillStyle = 'rgba(255,240,210,.5)'; x.fillRect(px + 2, j * 64 + 56 - h * .65, w - 4, h * .25); x.fillStyle = 'rgba(0,0,0,.3)'; x.fillRect(px + w - 3, j * 64 + 56 - h, 3, h); } px += w + r.ent(1, 8); } x.fillStyle = '#6d5a40'; x.fillRect(0, j * 64 + 56, N, 8); }
    }),
    mk(x => { x.fillStyle = '#f2ede2'; x.fillRect(0, 0, N, N); for (let i = 0; i < 1400; i++) { x.fillStyle = `rgba(60,40,20,${r() * .09})`; x.fillRect(r() * N, r() * N, r() * 9, r() * 5); } }),
    mk(x => { // 29 media carretera: u=0 orilla, u=1 centro
      base(x, T.ASFALTO, .05); x.globalAlpha = .75; x.fillStyle = '#cfc6ae'; x.fillRect(12, 0, 6, N); x.fillStyle = '#d6a12c'; x.fillRect(248, 0, 8, 150); x.globalAlpha = .4; for (let i = 0; i < 200; i++) { x.fillStyle = r.si(.6) ? '#b08c5c' : '#26231f'; x.fillRect(Math.pow(r(), 2) * 60, r() * N, r() * 20, r() * 6); } x.globalAlpha = 1;
    }),
    mk(rot(0)), mk(rot(8)), mk(rot(16)),
    mk(x => { // 33 carteles y periódico
      base(x, T.YESO, .1);
      const c = [['SE BUSCA', '#d9c08c', '#3a1c0e'], ['NÚCLEO COLA', '#8d2416', '#ffe6b0'], ['¡TÚ TAMBIÉN!', '#1f4a4a', '#ffd27a'], ['CINE LUX', '#caa04a', '#2a120a']];
      c.forEach(([t, f, l], i) => { const a = (i % 2) * 128 + 8, b = (i >> 1) * 128 + 6; x.fillStyle = f; x.fillRect(a, b, 112, 116); x.fillStyle = l; x.font = '900 16px Arial'; x.textAlign = 'center'; x.fillText(t, a + 56, b + 24); x.beginPath(); x.arc(a + 56, b + 66, 26, 0, 7); x.fill(); x.fillStyle = f; x.beginPath(); x.arc(a + 56, b + 66, 12, 0, 7); x.fill(); x.fillStyle = l; x.fillRect(a + 14, b + 100, 84, 5); });
    })
  ];
}

function matCapas(o = {}) {
  const m = new THREE.MeshLambertMaterial(Object.assign({ vertexColors: true }, o));
  m.onBeforeCompile = s => {
    s.uniforms.tapiz = { value: G.tapiz };
    s.vertexShader = 'attribute vec4 capa;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\n' + s.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      vUvA = uv; vCapa = capa;
      #ifdef USE_INSTANCING
      if (capa.w > 254.5) { vUvA = uv * vec2(abs(normal.x) > .5 ? instanceMatrix[2][2] : instanceMatrix[0][0], instanceMatrix[1][1]) / vec2(8., 6.4); vCapa.w = 0.; }
      #endif`);
    s.fragmentShader = 'uniform mediump sampler2DArray tapiz;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\n' + s.fragmentShader
      .replace('#include <map_fragment>', `
        vec2 gx = dFdx(vUvA), gy = dFdy(vUvA);
        vec4 tx = textureGrad(tapiz, vec3(vUvA, floor(vCapa.x + .5)), gx, gy);
        if (vCapa.z > .5) tx = mix(tx, textureGrad(tapiz, vec3(vUvA, floor(vCapa.y + .5)), gx, gy), vCapa.z / 255.);
        diffuseColor.rgb *= tx.rgb;`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * (vCapa.w / 60.);');
  };
  m.customProgramCacheKey = () => 'capas';
  return m;
}

// Constructor de mallas con atributos compactos
class Malla {
  constructor(max = 90000) {
    this.max = max; this.P = new Float32Array(max * 3); this.N = new Int8Array(max * 4); this.C = new Uint8Array(max * 4); this.U = new Float32Array(max * 2); this.K = new Uint8Array(max * 4);
    this.I = new Uint32Array(max * 1.5 | 0); this.v = 0; this.i = 0;
  }
  cero() { this.v = this.i = 0; return this; }
  // Un vértice
  ver(x, y, z, nx, ny, nz, u, v, a, r, g, b, k2 = a, m = 0, e = 0) {
    const q = this.v++; if (q >= this.max) { this.v = this.max - 1; return q - 1; }
    this.P[q * 3] = x; this.P[q * 3 + 1] = y; this.P[q * 3 + 2] = z;
    this.N[q * 4] = nx * 127; this.N[q * 4 + 1] = ny * 127; this.N[q * 4 + 2] = nz * 127;
    this.C[q * 4] = r > 1 ? 255 : r * 255; this.C[q * 4 + 1] = g > 1 ? 255 : g * 255; this.C[q * 4 + 2] = b > 1 ? 255 : b * 255; this.C[q * 4 + 3] = 255;
    this.U[q * 2] = u; this.U[q * 2 + 1] = v; this.K[q * 4] = a; this.K[q * 4 + 1] = k2; this.K[q * 4 + 2] = m; this.K[q * 4 + 3] = e; return q;
  }
  tri(a, b, c) { const i = this.i; if (i + 3 > this.I.length) return; this.I[i] = a; this.I[i + 1] = b; this.I[i + 2] = c; this.i += 3; }
  // Cuadro a,b,c,d en sentido antihorario visto desde la normal. ab = factor de sombra en los vértices a y b
  cua(a, b, c, d, n, u0, v0, u1, v1, k, col, ab = 1, e = 0) {
    const [r, g, bl] = col;
    const q = this.ver(a[0], a[1], a[2], n[0], n[1], n[2], u0, v0, k, r * ab, g * ab, bl * ab, k, 0, e);
    this.ver(b[0], b[1], b[2], n[0], n[1], n[2], u1, v0, k, r * ab, g * ab, bl * ab, k, 0, e);
    this.ver(c[0], c[1], c[2], n[0], n[1], n[2], u1, v1, k, r, g, bl, k, 0, e);
    this.ver(d[0], d[1], d[2], n[0], n[1], n[2], u0, v1, k, r, g, bl, k, 0, e);
    this.tri(q, q + 1, q + 2); this.tri(q, q + 2, q + 3);
  }
  // Caja alineada. caras: 1 x+, 2 x-, 4 y+, 8 y-, 16 z+, 32 z-. esc: metros por mosaico (0 = estirar 0..1)
  caja(x0, y0, z0, x1, y1, z1, k, col, caras = 63, esc = 3, ab = 1, e = 0) {
    const E = esc || 1, f = !esc;
    const uz0 = f ? 0 : z0 / E, uz1 = f ? 1 : z1 / E, ux0 = f ? 0 : x0 / E, ux1 = f ? 1 : x1 / E, v0 = f ? 0 : y0 / E, v1 = f ? 1 : y1 / E;
    if (caras & 1) this.cua([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], uz1, v0, uz0, v1, k, col, ab, e);
    if (caras & 2) this.cua([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], uz0, v0, uz1, v1, k, col, ab, e);
    if (caras & 4) this.cua([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], ux0, uz1, ux1, uz0, k, col, 1, e);
    if (caras & 8) this.cua([x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [0, -1, 0], ux0, uz0, ux1, uz1, k, col, ab, e);
    if (caras & 16) this.cua([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], ux0, v0, ux1, v1, k, col, ab, e);
    if (caras & 32) this.cua([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], ux1, v0, ux0, v1, k, col, ab, e);
  }
  // Caja girada alrededor de Y
  cajaG(cx, y0, cz, w, h, d, ang, k, col, esc = 0, ab = 1, e = 0) {
    const c = Math.cos(ang), s = Math.sin(ang), p = (x, y, z) => [cx + x * c + z * s, y0 + y, cz - x * s + z * c], n = (x, z) => [x * c + z * s, 0, -x * s + z * c];
    const a = w / 2, b = d / 2, E = esc || 0, U = E ? w / E : 1, V = E ? h / E : 1, D = E ? d / E : 1;
    this.cua(p(-a, 0, b), p(a, 0, b), p(a, h, b), p(-a, h, b), n(0, 1), 0, 0, U, V, k, col, ab, e);
    this.cua(p(a, 0, -b), p(-a, 0, -b), p(-a, h, -b), p(a, h, -b), n(0, -1), 0, 0, U, V, k, col, ab, e);
    this.cua(p(a, 0, b), p(a, 0, -b), p(a, h, -b), p(a, h, b), n(1, 0), 0, 0, D, V, k, col, ab, e);
    this.cua(p(-a, 0, -b), p(-a, 0, b), p(-a, h, b), p(-a, h, -b), n(-1, 0), 0, 0, D, V, k, col, ab, e);
    this.cua(p(-a, h, b), p(a, h, b), p(a, h, -b), p(-a, h, -b), [0, 1, 0], 0, 0, U, D, k, col, 1, e);
  }
  // Cilindro/cono entre dos puntos
  tubo(a, b, r0, r1, lados, k, col, tapa = true, uv = 1) {
    let dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2]; const L = Math.hypot(dx, dy, dz) || 1; dx /= L; dy /= L; dz /= L;
    let ux = Math.abs(dy) > .9 ? 1 : 0, uy = Math.abs(dy) > .9 ? 0 : 1, uz = 0;
    let vx = dy * uz - dz * uy, vy = dz * ux - dx * uz, vz = dx * uy - dy * ux; const q = Math.hypot(vx, vy, vz); vx /= q; vy /= q; vz /= q;
    ux = vy * dz - vz * dy; uy = vz * dx - vx * dz; uz = vx * dy - vy * dx;
    const s0 = this.v;
    for (let i = 0; i <= lados; i++) {
      const t = i / lados * TAU, c = Math.cos(t), s = Math.sin(t), nx = ux * c + vx * s, ny = uy * c + vy * s, nz = uz * c + vz * s;
      this.ver(a[0] + nx * r0, a[1] + ny * r0, a[2] + nz * r0, nx, ny, nz, i / lados * uv, 0, k, col[0] * .8, col[1] * .8, col[2] * .8);
      this.ver(b[0] + nx * r1, b[1] + ny * r1, b[2] + nz * r1, nx, ny, nz, i / lados * uv, L * uv, k, col[0], col[1], col[2]);
    }
    for (let i = 0; i < lados; i++) { const p = s0 + i * 2; this.tri(p, p + 1, p + 2); this.tri(p + 1, p + 3, p + 2); }
    if (tapa && r1 > .01) { const m = this.ver(b[0] + dx * r1 * .35, b[1] + dy * r1 * .35, b[2] + dz * r1 * .35, dx, dy, dz, .5, .5, k, col[0], col[1], col[2]); for (let i = 0; i < lados; i++) { const p = s0 + i * 2 + 1; this.tri(p, m, p + 2); } }
  }
  geo() {
    if (!this.i) return null;
    const g = new THREE.BufferGeometry(), n = this.v;
    g.setAttribute('position', new THREE.BufferAttribute(this.P.slice(0, n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(this.N.slice(0, n * 4), 4, true));
    g.setAttribute('color', new THREE.BufferAttribute(this.C.slice(0, n * 4), 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(this.U.slice(0, n * 2), 2));
    g.setAttribute('capa', new THREE.BufferAttribute(this.K.slice(0, n * 4), 4));
    g.setIndex(new THREE.BufferAttribute(n > 65535 ? this.I.slice(0, this.i) : Uint16Array.from(this.I.subarray(0, this.i)), 1));
    g.computeBoundingSphere(); return g;
  }
}

// Cajas dinámicas en una sola llamada de dibujo (puertas, trazadoras, objetos sueltos…)
class Partes {
  constructor(geo, n) {
    this.n = n; const g = geo; this.k = new THREE.InstancedBufferAttribute(new Uint8Array(n * 4), 4); this.k.setUsage(THREE.DynamicDrawUsage); g.setAttribute('capa', this.k);
    if (!g.getAttribute('color')) g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(g.attributes.position.count * 4).fill(255), 4, true));
    this.m = new THREE.InstancedMesh(g, G.mat, n); this.m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); this.m.instanceColor.setUsage(THREE.DynamicDrawUsage);
    this.m.frustumCulled = false; this.m.castShadow = true; this.m.receiveShadow = true; this.c = 0; G.escena.add(this.m);
    this._m = new THREE.Matrix4(); this._q = new THREE.Quaternion(); this._e = new THREE.Euler(0, 0, 0, 'YXZ'); this._p = new THREE.Vector3(); this._s = new THREE.Vector3();
  }
  inicio() { this.c = 0; }
  pon(x, y, z, sx, sy, sz, ry, capa, r, g, b, e = 0, rx = 0, rz = 0) {
    if (this.c >= this.n) return; const i = this.c++;
    this._e.set(rx, ry, rz); this._q.setFromEuler(this._e); this._m.compose(this._p.set(x, y, z), this._q, this._s.set(sx, sy, sz)); this._m.toArray(this.m.instanceMatrix.array, i * 16);
    const c = this.m.instanceColor.array; c[i * 3] = r; c[i * 3 + 1] = g; c[i * 3 + 2] = b;
    const k = this.k.array; k[i * 4] = capa; k[i * 4 + 1] = capa; k[i * 4 + 2] = 0; k[i * 4 + 3] = e;
  }
  fin() { this.m.count = this.c; this.m.instanceMatrix.needsUpdate = this.m.instanceColor.needsUpdate = this.k.needsUpdate = true; }
}

// Partículas por CPU: sangre, chispa, polvo, humo, fuego
const Part = {
  N: 700, i: 0,
  init() {
    const N = this.N, g = new THREE.BufferGeometry();
    this.p = new Float32Array(N * 3); this.c = new Float32Array(N * 4); this.s = new Float32Array(N); this.v = new Float32Array(N * 3); this.vida = new Float32Array(N); this.dur = new Float32Array(N).fill(1); this.gr = new Float32Array(N); this.cre = new Float32Array(N); this.a0 = new Float32Array(N);
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('col', new THREE.BufferAttribute(this.c, 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('tam', new THREE.BufferAttribute(this.s, 1).setUsage(THREE.DynamicDrawUsage));
    this.g = g;
    this.mat = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, uniforms: { alto: { value: 400 } },
      vertexShader: 'attribute vec4 col; attribute float tam; varying vec4 vc; uniform float alto; void main(){ vc=col; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=min(180., tam*alto/max(.2,-m.z)); }',
      fragmentShader: 'varying vec4 vc; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=vc.a*smoothstep(1.,.35,d); if(a<.01) discard; gl_FragColor=vec4(vc.rgb,a); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }'
    });
    const m = new THREE.Points(g, this.mat); m.frustumCulled = false; m.renderOrder = 5; G.escena.add(m);
  },
  una(x, y, z, vx, vy, vz, r, g, b, a, tam, dur, grav = 0, cre = 0) {
    const i = this.i = (this.i + 1) % this.N; this.p[i * 3] = x; this.p[i * 3 + 1] = y; this.p[i * 3 + 2] = z; this.v[i * 3] = vx; this.v[i * 3 + 1] = vy; this.v[i * 3 + 2] = vz;
    this.c[i * 4] = r; this.c[i * 4 + 1] = g; this.c[i * 4 + 2] = b; this.a0[i] = a; this.s[i] = tam; this.vida[i] = dur; this.dur[i] = dur; this.gr[i] = grav; this.cre[i] = cre;
  },
  rafaga(x, y, z, n, tipo, dx = 0, dy = 0, dz = 0) {
    const R = suerte;
    for (let k = 0; k < n; k++) {
      const a = R.ran(-1, 1), b = R.ran(-1, 1), c = R.ran(-1, 1);
      if (tipo === 'sangre') this.una(x, y, z, dx * 2 + a * 2.4, dy * 2 + b * 2 + 1.4, dz * 2 + c * 2.4, .28 + R() * .12, .015, .01, .95, R.ran(.05, .17), R.ran(.35, .8), 9);
      else if (tipo === 'chispa') this.una(x, y, z, dx * 4 + a * 4, dy * 4 + b * 4 + 1, dz * 4 + c * 4, 6, 3, .8, 1, R.ran(.02, .06), R.ran(.12, .4), 9);
      else if (tipo === 'polvo') this.una(x, y, z, dx + a * .9, dy + b * .7 + .5, dz + c * .9, .5, .38, .25, .5, R.ran(.15, .4), R.ran(.5, 1.2), -.2, 1);
      else if (tipo === 'humo') this.una(x + a * .3, y + b * .2, z + c * .3, dx + a * .4, dy + 1 + R() * .8, dz + c * .4, .09, .08, .07, .55, R.ran(.4, .9), R.ran(1, 2.4), -.3, 1.4);
      else if (tipo === 'fuego') this.una(x + a * .3, y, z + c * .3, a * .5, 1.4 + R() * 1.6, c * .5, 5, 1.7, .25, .85, R.ran(.2, .5), R.ran(.25, .6), -1, -.5);
      else if (tipo === 'boom') this.una(x + a, y + b * .6 + .4, z + c, a * 7, b * 5 + 4, c * 7, 6, 2.2, .4, .95, R.ran(.6, 1.7), R.ran(.2, .5), 1, 2);
      else if (tipo === 'vidrio') this.una(x, y, z, dx * 2 + a * 2, b * 2 + 1, dz * 2 + c * 2, .7, .85, .85, .8, R.ran(.03, .09), R.ran(.4, .9), 9);
      else if (tipo === 'astilla') this.una(x, y, z, dx * 3 + a * 2, b * 2 + 1.5, dz * 3 + c * 2, .3, .18, .08, 1, R.ran(.04, .12), R.ran(.4, 1), 9);
    }
  },
  paso(dt) {
    for (let i = 0; i < this.N; i++) {
      if (this.vida[i] <= 0) { this.s[i] = 0; this.c[i * 4 + 3] = 0; continue; }
      this.vida[i] -= dt; const j = i * 3; this.v[j + 1] -= this.gr[i] * dt; const f = 1 - Math.min(1, dt * 1.6);
      this.v[j] *= f; this.v[j + 2] *= f; this.p[j] += this.v[j] * dt; this.p[j + 1] += this.v[j + 1] * dt; this.p[j + 2] += this.v[j + 2] * dt;
      this.s[i] = Math.max(0, this.s[i] + this.cre[i] * dt); this.c[i * 4 + 3] = this.a0[i] * lim(this.vida[i] / this.dur[i] * 1.6, 0, 1);
    }
    const a = this.g.attributes; a.position.needsUpdate = a.col.needsUpdate = a.tam.needsUpdate = true;
  }
};

// Marcas de bala y sangre en superficies
const Marcas = {
  N: 90, i: 0,
  init() {
    const g = new THREE.PlaneGeometry(1, 1); const c = document.createElement('canvas'); c.width = 128; c.height = 64; const x = c.getContext('2d');
    let gr = x.createRadialGradient(32, 32, 2, 32, 32, 26); gr.addColorStop(0, 'rgba(8,6,4,1)'); gr.addColorStop(.35, 'rgba(20,16,12,.9)'); gr.addColorStop(1, 'rgba(60,50,40,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const r = Azar(9); for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(${70 + r() * 30},4,3,.8)`; x.beginPath(); const a = r() * TAU, d = Math.pow(r(), 1.6) * 24; x.arc(96 + Math.cos(a) * d, 32 + Math.sin(a) * d, 2 + r() * 7 * (1 - d / 30), 0, 7); x.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const mk = u0 => { const h = g.clone(), uv = h.attributes.uv; for (let i = 0; i < 4; i++) uv.setX(i, u0 + uv.getX(i) * .5); const m = new THREE.InstancedMesh(h, new THREE.MeshLambertMaterial({ map: t, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), this.N); m.count = 0; m.frustumCulled = false; G.escena.add(m); return m; };
    this.bala = mk(0); this.sangre = mk(.5); this.n = [0, 0]; this._o = new THREE.Object3D(); this._v = new THREE.Vector3();
  },
  pon(tipo, x, y, z, nx, ny, nz, tam) {
    const m = tipo ? this.sangre : this.bala, k = this.n[tipo]++ % this.N, o = this._o;
    o.position.set(x + nx * .012, y + ny * .012, z + nz * .012); o.lookAt(this._v.set(x + nx, y + ny, z + nz)); o.rotateZ(suerte() * TAU); o.scale.setScalar(tam); o.updateMatrix(); m.setMatrixAt(k, o.matrix); m.count = Math.min(this.N, this.n[tipo]); m.instanceMatrix.needsUpdate = true;
  },
  limpiar() { this.n = [0, 0]; this.bala.count = this.sangre.count = 0; }
};

// ───────── Cielo y ciclo de luz ─────────
const C3 = (r, g, b) => new THREE.Color(r, g, b);
const HORAS = [ // hora, cenit, horizonte, sol, fuerza sol, ambiente cielo, ambiente suelo, fuerza ambiente
  [0, C3(.009, .015, .042), C3(.026, .032, .06), C3(.42, .52, .82), .95, C3(.32, .42, .66), C3(.15, .14, .17), 1.05],
  [4.8, C3(.011, .018, .048), C3(.04, .04, .066), C3(.42, .52, .82), .95, C3(.32, .42, .66), C3(.15, .14, .17), 1.05],
  [6.2, C3(.1, .13, .22), C3(.85, .36, .14), C3(1, .5, .2), 1.6, C3(.6, .45, .45), C3(.3, .2, .14), .9],
  [8, C3(.2, .34, .5), C3(.82, .6, .38), C3(1, .82, .56), 3.1, C3(.72, .74, .78), C3(.48, .36, .24), 1.25],
  [13, C3(.2, .38, .56), C3(.8, .66, .46), C3(1, .93, .76), 3.8, C3(.8, .82, .84), C3(.56, .43, .29), 1.35],
  [17, C3(.21, .3, .42), C3(.92, .54, .27), C3(1, .72, .4), 3.2, C3(.76, .66, .58), C3(.5, .35, .22), 1.2],
  [18.9, C3(.12, .1, .19), C3(1, .3, .08), C3(1, .38, .12), 1.9, C3(.6, .38, .38), C3(.3, .18, .13), .95],
  [20.2, C3(.022, .026, .064), C3(.11, .058, .08), C3(.42, .5, .78), .7, C3(.34, .38, .6), C3(.16, .14, .17), 1],
  [24, C3(.009, .015, .042), C3(.026, .032, .06), C3(.42, .52, .82), .95, C3(.32, .42, .66), C3(.15, .14, .17), 1.05]
];
const Cielo = {
  init() {
    this.u = { cen: { value: C3(0, 0, 0) }, hor: { value: C3(0, 0, 0) }, sol: { value: new THREE.Vector3(0, 1, 0) }, csol: { value: C3(1, 1, 1) }, noche: { value: 0 }, t: { value: 0 } };
    const m = new THREE.Mesh(new THREE.SphereGeometry(1900, 24, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false, uniforms: this.u,
      vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec3 d; uniform vec3 cen,hor,sol,csol; uniform float noche,t;
        float h(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); }
        float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
        void main(){ vec3 v=normalize(d); float y=max(v.y,0.);
          vec3 c=mix(hor,cen,pow(smoothstep(0.,.62,y),.62));
          float s=max(dot(v,sol),0.);
          c+=csol*(pow(s,6.)*.16*(1.-noche)+pow(s,60.)*.35*(1.-noche));
          float disco=smoothstep(.9988,.9994,s); c+=csol*disco*(noche>.5?1.6:7.);
          if(noche>.02&&v.y>0.){ vec2 q=v.xz/(v.y+.32)*62.; vec2 i=floor(q); float r=h(i); if(r>.955){ vec2 o=fract(q)-.5; float b=smoothstep(.2,.0,length(o))*(r-.955)*22.; c+=vec3(.9,.93,1.)*b*noche*smoothstep(.02,.3,v.y)*(.75+.25*sin(t*3.+r*900.)); }
            c+=vec3(.05,.055,.08)*noche*pow(n(vec2(v.x*3.+v.z*2.,v.y*5.)+3.),3.)*smoothstep(.1,.5,v.y); }
          if(v.y>.02){ vec2 q=v.xz/(v.y+.12)*1.4+t*.004; float f=n(q)*.5+n(q*2.3)*.3+n(q*5.)*.2; float k=smoothstep(.5,.8,f)*smoothstep(.02,.22,v.y)*.55; c=mix(c,mix(hor*1.15,csol*.55+hor*.5,.35),k*(1.-noche*.8)); }
          gl_FragColor=vec4(c,1.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`
    }));
    m.frustumCulled = false; m.renderOrder = -10; G.escena.add(m); this.m = m;
    this._a = C3(0, 0, 0);
  },
  poner(hora, x, y, z) {
    let i = 0; while (i < HORAS.length - 2 && HORAS[i + 1][0] <= hora) i++;
    const A = HORAS[i], B = HORAS[i + 1], t = (hora - A[0]) / (B[0] - A[0]), u = this.u;
    u.cen.value.lerpColors(A[1], B[1], t); u.hor.value.lerpColors(A[2], B[2], t);
    G.sol.color.lerpColors(A[3], B[3], t); u.csol.value.copy(G.sol.color);
    const dia = hora > 5.6 && hora < 19.4; const a = dia ? (hora - 5.6) / 13.8 : ((hora + 24 - 19.4) % 24) / 10.2;
    const alt = Math.sin(a * Math.PI), az = Math.cos(a * Math.PI);
    u.sol.value.set(az * .92, alt * .9 + .06, .38).normalize();
    const orilla = suave(0, .1, alt); G.sol.intensity = mez(A[4], B[4], t) * orilla;
    G.hemi.color.lerpColors(A[5], B[5], t); G.hemi.groundColor.lerpColors(A[6], B[6], t); G.hemi.intensity = mez(A[7], B[7], t);
    this.noche = 1 - suave(5.2, 7, hora) + suave(18.6, 20.4, hora); u.noche.value = lim(this.noche, 0, 1);
    G.escena.fog.color.copy(u.hor.value); this.m.position.set(x, y - 40, z);
    // Sol/luna y sombras centradas en el jugador, ajustadas a la rejilla del mapa
    const s = G.sol, R = G.radioSombra, p = 2 * R / G.tamSombra; const v = u.sol.value;
    s.position.set(x + v.x * 90, y + v.y * 90, z + v.z * 90); s.target.position.set(Math.round(x / p / 8) * p * 8, y, Math.round(z / p / 8) * p * 8);
    s.position.copy(s.target.position).addScaledVector(v, 90); s.target.updateMatrixWorld();
  }
};

async function iniciarGrafica(lienzo) {
  const R = G.render = new THREE.WebGLRenderer({ canvas: lienzo, antialias: false, powerPreference: 'high-performance', stencil: false });
  if (!R.capabilities.isWebGL2) throw new Error('Este navegador no ofrece WebGL 2');
  R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; R.autoClear = false; R.info.autoReset = false;
  G.escena = new THREE.Scene(); G.escena.fog = new THREE.Fog(0xc09060, 60, 1300);
  G.camara = new THREE.PerspectiveCamera(72, 2, .12, 2400); G.camara.rotation.order = 'YXZ';
  G.hemi = new THREE.HemisphereLight(0xffffff, 0x886644, 1); G.escena.add(G.hemi);
  G.radioSombra = 44; G.tamSombra = 1536;
  const s = G.sol = new THREE.DirectionalLight(0xffffff, 3); s.castShadow = true; s.shadow.mapSize.set(G.tamSombra, G.tamSombra); s.shadow.bias = -.0006; s.shadow.normalBias = .05;
  Object.assign(s.shadow.camera, { left: -G.radioSombra, right: G.radioSombra, top: G.radioSombra, bottom: -G.radioSombra, near: 1, far: 220 }); G.escena.add(s, s.target);
  G.linterna = new THREE.SpotLight(0xfff0d0, 0, 46, .52, .55, 1.15); G.escena.add(G.linterna, G.linterna.target);
  G.fogonazo = new THREE.PointLight(0xffb050, 0, 16, 1.6); G.lampara = new THREE.PointLight(0xffa040, 0, 13, 1.5); G.escena.add(G.fogonazo, G.lampara);
  // Texturas
  const im = await aImagen(await recurso('texturas.jpg'), 'image/jpeg'); const N = 256;
  const c = document.createElement('canvas'); c.width = N; c.height = N * 24; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); G.tira = c;
  const D = new Uint8Array(N * N * 4 * N_CAPAS); D.set(x.getImageData(0, 0, N, N * 24).data, 0);
  capasExtra().forEach((d, i) => D.set(d, (24 + i) * N * N * 4));
  // Las imágenes vienen de arriba abajo; se voltea cada capa para que v crezca hacia arriba
  const fila = N * 4, tmp = new Uint8Array(fila);
  for (let k = 0; k < N_CAPAS; k++) for (let y = 0; y < N / 2; y++) { const a = (k * N + y) * fila, b = (k * N + N - 1 - y) * fila; tmp.set(D.subarray(a, a + fila)); D.copyWithin(a, b, b + fila); D.set(tmp, b); }
  const t = G.tapiz = new THREE.DataArrayTexture(D, N, N, N_CAPAS); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = Math.min(4, R.capabilities.getMaxAnisotropy()); t.needsUpdate = true;
  G.mat = matCapas(); G.matDoble = matCapas({ side: THREE.DoubleSide });
  G.matVidrio = new THREE.MeshLambertMaterial({ color: 0x9fb4a8, transparent: true, opacity: .32, depthWrite: false });
  G.cajas = new Partes(new THREE.BoxGeometry(1, 1, 1), 900);
  Cielo.init(); Part.init(); Marcas.init();
  G.A = new Malla(110000); G.B = new Malla(140000); G.Cc = new Malla(12000);
}
function ajustarLienzo() {
  const w = innerWidth, h = innerHeight; G.ancho = w; G.alto = h;
  const base = Math.min(devicePixelRatio || 1, 2) * G.cal;
  G.render.setPixelRatio(lim(base, .6, 2)); G.render.setSize(w, h, false);
  G.camara.aspect = w / h; G.camara.updateProjectionMatrix(); Part.mat.uniforms.alto.value = h * G.render.getPixelRatio() * .9;
}
