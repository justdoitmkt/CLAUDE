'use strict';
// ───────── Dibujar menos sin que se note: versiones ligeras a lo lejos y sombras que se rehacen sólo cuando algo cambia ─────────
// Mismos vértices y textura que el original, con menos triángulos (listas hechas con meshoptimizer, licencia MIT)
const Lod = {
  async cargar() {
    try {
      const buf = await recurso('lod.bin'), n = new DataView(buf).getUint32(0, true), I = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), B = 4 + n;
      for (const k in I) { const M = Modelos.t[k]; if (!M || !M.g) continue; const q = I[k].map(([o, c]) => this.hija(M.g, new Uint16Array(buf.slice(B + o, B + o + c * 2)))); M.l1 = q[0]; M.l2 = q[1]; M.ls = q[2]; }
    } catch (e) { console.warn('versiones ligeras: ' + e.message); }
  },
  hija(g, ix) { const h = new THREE.BufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(new THREE.BufferAttribute(ix, 1)); h.boundingBox = g.boundingBox; h.boundingSphere = g.boundingSphere || (g.computeBoundingSphere(), g.boundingSphere); return h; },
  // Distancia aparente: con la mira telescópica lo lejano se ve cerca y recupera su modelo completo
  k: 1, paso() {
    const p = G.camara.position; this.k = Math.tan(G.camara.fov * Math.PI / 360) / .7265 * (G.rap ? 1.9 : 1);
    for (const L of [Ent.l, Ent.cue]) for (const e of L) if (e.c && e.c.M) this.cuerpo(e.c, Math.hypot(e.x - p.x, e.y + 1 - p.y, e.z - p.z));
  },
  // Personaje según su distancia, con holgura para que no brinque de uno a otro
  cuerpo(c, d) { const M = c.M, g = c.m.geometry; if (!M.l1 || g !== M.g && g !== M.l1 && g !== M.l2) return; const q = d * this.k * 1.7 / M.mx[1], h = g === M.g ? 1.06 : g === M.l1 ? 1 : .94, n = q < 15 * h ? M.g : q < 38 * h ? M.l1 : M.l2; if (n !== g) c.m.geometry = n; }
};

const Sombras = {
  on: false, a: null, b: null, f: null, obra: null, sucia: true, fake: null, din: [], TOPE: 62000,
  init() {
    const R = G.render, SM = R.shadowMap, L = G.sol, S = L.shadow, N = G.tamSombra, gl = R.getContext(); this.nat = SM.render; this.um = S.updateMatrices;
    S.camera.updateProjectionMatrix(); const rt = n => { const t = new THREE.WebGLRenderTarget(N, N, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); t.texture.name = n; R.setRenderTarget(t); R.clear(); return t; }, est = n => ({ rt: rt(n), cam: S.camera.clone(), M: new THREE.Matrix4(), fr: new THREE.Frustum(), ok: false, sx: 0, sz: 0, x: 0, y: 0, z: 0, cj: -1 });
    this.a = est('sombraA'); this.b = est('sombraB'); this.f = rt('sombraF'); R.setRenderTarget(null); this.fake = { visible: true, layers: new THREE.Layers(), children: [], isObject3D: true }; this.copia = WebGL2RenderingContext.prototype.blitFramebuffer.bind(gl); this.esf = new THREE.Sphere();
    S.updateMatrices = () => { }; SM.render = (l, e, c) => { if (!l.length || e !== G.escena || !this.on) return this.nat.call(SM, l, e, c); this.paso(l, c); }; this.on = true; this.apaga = () => { this.on = false; S.updateMatrices = this.um; S.camera = this.a.cam; S.map = null; SM.autoUpdate = true; };
  },
  usa(e) { const S = G.sol.shadow; S.camera = e.cam; S.matrix = e.M; S._frustum = e.fr; },
  // Dibuja una lista en un mapa, limpiándolo sólo si se pide
  pinta(l, c, rt, lista, limpia) { const R = G.render, SM = R.shadowMap, cl = R.clear; G.sol.shadow.map = rt; this.fake.children = lista; SM.needsUpdate = true; if (!limpia) R.clear = () => { }; this.nat.call(SM, l, this.fake, c); R.clear = cl; },
  // ¿La sombra guardada ya se nota vieja? Cuánto se corre la punta de una sombra de 7 m, o cuánto te moviste
  vieja() { const a = this.a, v = Cielo.u.sol.value, t = G.sol.target.position; if (!a.ok || this.sucia) return true; return 7 * Math.hypot(v.x / v.y - a.sx, v.z / v.y - a.sz) > (G.rap ? .2 : .045) || Math.hypot(t.x - a.x, t.y - a.y, t.z - a.z) > (G.rap ? 5 : 1.1) || a.cj !== G.cajas.ver && G.cajas.quieta > 20; },
  empieza() {
    const b = this.b, S = G.sol.shadow, v = Cielo.u.sol.value, t = G.sol.target.position; this.sucia = false; this.usa(b); this.um.call(S, G.sol); b.sx = v.x / v.y; b.sz = v.z / v.y; b.x = t.x; b.y = t.y; b.z = t.z; b.cj = -1; const L = [];
    for (const s of Sec.m.values()) if (s.mesh && s.n === 0) { const g = s.mesh.geometry; if (b.fr.intersectsSphere(g.boundingSphere)) L.push([s.mesh, g.index.count / 3]); }
    for (const k in Inst.t) { const q = Inst.t[k], n = q.s ? Inst.sombra(q, b.fr) : 0; if (n) L.push([q.s, n * q.s.geometry.index.count / 3]); }
    if (G.cajas.quieta > 20) { b.cj = G.cajas.ver; if (G.cajas.c) L.push([G.cajas.m, G.cajas.c * 12]); }
    this.obra = L; this.pri = true;
  },
  // Avanza la obra a pedazos: nunca más de unos 60 mil triángulos por cuadro, salvo al llegar a un lugar nuevo
  avanza(l, c, todo) {
    const b = this.b, L = this.obra; this.usa(b); let n = 0; const q = this._q || (this._q = []); q.length = 0; while (L.length && (todo || !q.length || n + L[L.length - 1][1] < this.TOPE)) { const e = L.pop(); if (e[0].parent || e[0].suelta) { q.push(e[0]); n += e[1]; } }
    this.pinta(l, c, b.rt, q, this.pri); this.pri = false; this.tri = n; if (!L.length) { b.ok = true; this.b = this.a; this.a = b; this.obra = null; }
  },
  junta(o, F) { if (!o.visible || o.fijo || o.M_ && !this.cabe(o, F, 1.5)) return; if (o.isMesh && o.castShadow && (o.isInstancedMesh ? o.count > 0 : this.cabe(o, F))) this.din.push(o); const h = o.children, M = o.M_; for (let i = 0; i < h.length; i++) if (!M || !h[i].isBone) this.junta(h[i], F); }, // de los huesos de un enemigo no cuelga nada que dé sombra
  cabe(o, F, m = 0) { if (!o.frustumCulled) return true; const s = o.boundingSphere || o.geometry.boundingSphere || (o.geometry.computeBoundingSphere(), o.geometry.boundingSphere); this.esf.copy(s).applyMatrix4(o.matrixWorld); this.esf.radius += m; return F.intersectsSphere(this.esf); },
  paso(l, c) {
    const R = G.render, rt = R.getRenderTarget(); this.tri = 0; { const a = this.a, q = this.obra ? this.b : a, t = G.sol.target.position; if (a.ok && Math.hypot(t.x - a.x, t.z - a.z) > 18) a.ok = false; if (this.obra && !a.ok && Math.hypot(t.x - q.x, t.z - q.z) > 8) this.obra = null; } if (!this.obra && this.vieja()) this.empieza(); if (this.obra) this.avanza(l, c, !this.a.ok);
    const a = this.a, S = G.sol.shadow, D = this.din; this.usa(a); D.length = 0; if (G.rap) { S.map = a.rt; R.setRenderTarget(rt); return; } const h = G.escena.children, cj = G.cajas.m; for (let i = 0; i < h.length; i++) if (h[i] !== cj) this.junta(h[i], a.fr); if (a.cj !== G.cajas.ver && G.cajas.c) D.push(cj);
    if (!D.length) { S.map = a.rt; return; }
    // Lo que se mueve va encima de una copia de lo quieto
    const gl = R.getContext(), p = R.properties, N = G.tamSombra; R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, p.get(a.rt).__webglFramebuffer); R.state.bindFramebuffer(gl.DRAW_FRAMEBUFFER, p.get(this.f).__webglFramebuffer); this.copia(0, 0, N, N, 0, 0, N, N, gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT, gl.NEAREST);
    if (!this.visto) { this.visto = true; if (gl.getError()) { console.warn('sombras: sin copia'); this.apaga(); return this.nat.call(R.shadowMap, l, G.escena, c); } }
    const V = this._v || (this._v = []); V.length = 0; for (const o of D) { const g = o.geometry, M = o.isSkinnedMesh && o.M_; if (M && M.ls && (g === M.g || g === M.l1 || g === M.l2)) { V.push(o, g); o.geometry = M.ls; } } const H = this._h || (this._h = []); H.length = 0; for (const o of D) { H.push(o.children); o.children = _sinHijos; } // cada pieza ya está en la lista
    this.pinta(l, c, this.f, D, false); D.forEach((o, i) => { o.children = H[i]; }); for (let i = 0; i < V.length; i += 2) V[i].geometry = V[i + 1];
    R.state.bindFramebuffer(gl.FRAMEBUFFER, p.get(this.f).__webglFramebuffer); gl.invalidateFramebuffer(gl.FRAMEBUFFER, _soloProf); R.state.bindFramebuffer(gl.READ_FRAMEBUFFER, null); R.setRenderTarget(rt);
  }
};
const _sinHijos = [], _soloProf = [0x8D00];
