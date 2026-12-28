'use strict';
// ───────── Armas: modelos de artistas con licencia libre (ver CREDITOS.txt) ─────────
// datos/armas.bin trae, por arma: piezas móviles, versión ligera para el mundo y texturas (color, relieve, aspereza/metal).
// La textura completa solo se descomprime para lo que traes encima; lo demás usa la versión chica.
const Armeria = {
  I: {}, viv: [], tope: 5,
  async cargar() {
    const buf = this.buf = await recurso('armas.bin'), n = new DataView(buf).getUint32(0, true); this.I = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))); this.B = 4 + n;
    const liso = (r, g, b) => { const t = new THREE.DataTexture(new Uint8Array([r, g, b, 255]), 1, 1); t.needsUpdate = true; return t; }; this.nPl = liso(128, 128, 255); this.oPl = liso(255, 130, 90);
    await Promise.all(Object.entries(this.I).map(async ([k, e]) => { const tex = await this.imagen(e.t[3], true); Modelos.t[k] = { g: this.geo(e.lod), tex, mn: e.mn, mx: e.mx, arte: 1, mat: lucir(new THREE.MeshLambertMaterial({ map: tex }), .42, 30, .7), matV: this.vista(tex) }; })); await this.optica(); this.fichas();
  },
  // La mira réflex viene en su propio archivo, con el mismo formato que las piezas
  async optica() {
    const buf = await recurso('mira.bin'), n = new DataView(buf).getUint32(0, true), e = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), q = Object.assign(Object.create(this), { buf, B: 4 + n }), t = await Promise.all([q.imagen(e.t[0], true), q.imagen(e.t[1]), q.imagen(e.t[2])]);
    const m = this.vista(t[0]); m.normalMap = t[1]; m.roughnessMap = m.metalnessMap = t[2]; const g = this.mira = new THREE.Group(), v = new THREE.Mesh(q.geo(e.vidrio), new THREE.MeshBasicMaterial({ color: 0x7fa6b8, transparent: true, opacity: .1, depthWrite: false })); g.add(new THREE.Mesh(q.geo(e.cuerpo), m), v); g.eje = e.vidrio.ce[1]; g.zV = e.vidrio.ce[2];
  },
  // Pasa las medidas de cada modelo a la ficha de animación
  fichas() { for (const k in this.I) if (FA[k]) { Object.assign(FA[k], this.I[k].fa); for (const q in this.I[k].pz) FA[k][q === 'mag' && FA[k].ti === 'pistola' ? 'magP' : q] = 1; } },
  geo(e) {
    const v = (C, r) => new C(this.buf, this.B + r[0], r[1] / C.BYTES_PER_ELEMENT), g = new THREE.BufferGeometry(), q = v(Int16Array, e.p), P = new Float32Array(e.n * 3); for (let i = 0; i < e.n; i++) for (let j = 0; j < 3; j++) P[i * 3 + j] = q[i * 4 + j] / 32767 * e.es[j] + e.ce[j];
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(v(Int8Array, e.nr), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(v(Uint16Array, e.uv), 2, true)); g.setIndex(new THREE.BufferAttribute(v(e.n > 65535 ? Uint32Array : Uint16Array, e.i), 1)); return g;
  },
  async imagen(r, sRGB) { const im = await aImagen(this.buf.slice(this.B + r[0], this.B + r[0] + r[1]), 'image/webp'), t = new THREE.Texture(G.rap ? Rap.chica(im) : im); t.flipY = false; if (sRGB) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = G.rap ? 1 : 8; t.needsUpdate = true; return t; },
  // El alza del M4 tapaba el blanco al apuntar: orejas y tambor bajan de la línea de mira y el aro se abre
  alzaM4(g) { const a = g.attributes.position, L = .15106, aro = i => i >= 3795 && i <= 3988; for (let i = 0; i < a.count; i++) { let x = a.getX(i), y = a.getY(i); const z = a.getZ(i); if (z < .115 || z > .175) continue;
      if (aro(i)) { x *= 1.9; y = L + (y - L) * 1.9; } else if (x > .0095 && y > .139 && z > .146) { x = .0096 + (x - .0096) * .55; y = .1402 + (y - .14855) * .55; } else if (y > .1418) y = .1418 + (y - .1418) * .23; else continue; a.setXY(i, x, y); } },
  piezas(id) { const M = Modelos.t[id]; if (!M.pz) { M.pz = {}; for (const k in this.I[id].pz) M.pz[k] = this.geo(this.I[id].pz[k]); if (id === 'm4') this.alzaM4(M.pz.cuerpo); } return M.pz; },
  mallas(id, cuales) { const M = Modelos.t[id], z = this.piezas(id); return (cuales || Object.keys(z)).map(k => { const m = new THREE.Mesh(z[k], M.matV); if (k === 'manija') m.position.set(...FA[id].cerr.slice(0, 3)); return m; }); },
  // Textura completa: se pide al empuñar o al traerla en un hueco
  traer(id) {
    const M = Modelos.t[id], e = this.I[id]; if (!M || !e) return Promise.resolve(); const j = this.viv.indexOf(id); if (j >= 0) this.viv.splice(j, 1); this.viv.push(id);
    if (!M.full) M.full = Promise.all(G.rap ? [this.imagen(e.t[0], true)] : [this.imagen(e.t[0], true), this.imagen(e.t[1]), this.imagen(e.t[2])]).then(t => { if (!this.viv.includes(id)) { M.full = null; return; } M.tx = t; if (G.render) for (const x of t) G.render.initTexture(x); const m = M.matV; m.map = t[0]; m.normalMap = t[1]; m.roughnessMap = m.metalnessMap = t[2]; }).catch(() => { M.full = null; });
    while (this.viv.length > this.tope) { const v = Modelos.t[this.viv.shift()]; v.full = null; if (v.tx) { const m = v.matV; m.map = v.tex; m.normalMap = this.nPl; m.roughnessMap = m.metalnessMap = this.oPl; for (const x of v.tx) x.dispose(); v.tx = null; } } return M.full;
  },
  // Primera persona: física de luz completa y el cielo del momento reflejado según la aspereza de cada zona
  vista(tex) {
    if (G.rap) return Rap.vista(tex);
    const m = new THREE.MeshStandardMaterial({ map: tex, normalMap: this.nPl, roughnessMap: this.oPl, metalnessMap: this.oPl, roughness: 1, metalness: 1, side: THREE.DoubleSide }); m.normalScale.set(1, -1);
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, REF); s.fragmentShader = 'uniform mat3 cg; uniform vec3 rCen, rHor, rSue;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = pow(diffuseColor.rgb, vec3(.86)) * 1.12;').replace('#include <roughnessmap_fragment>', 'vec4 texelRoughness = texture2D(roughnessMap, vRoughnessMapUv); float roughnessFactor = clamp(texelRoughness.g * 1.12 + .06, .24, 1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = texelRoughness.b * .88, oclu = texelRoughness.r;')
        .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
        { vec3 rv = cg * reflect(-geometryViewDir, normal); float as = material.roughness, y = rv.y; vec3 e = mix(rSue, rHor, smoothstep(-.28 - as * .5, .08 + as * .5, y)); e = mix(e, rCen, smoothstep(.02 - as * .2, .75, y)); e = mix(e, vec3(dot(e, vec3(.3, .59, .11))), .38); e *= 1. + (.5 * sin(rv.x * 5. + 1.) * sin(rv.z * 4.) * (1. - abs(y))) * (1. - as);
          vec2 fab = DFGApprox(normal, geometryViewDir, as); reflectedLight.indirectSpecular += e * (material.specularColor * fab.x + fab.y) * .78 * oclu; reflectedLight.indirectDiffuse *= mix(.55, 1., oclu); reflectedLight.directSpecular *= .72; }`);
    }; m.customProgramCacheKey = () => 'arte1'; return m;
  }
};
