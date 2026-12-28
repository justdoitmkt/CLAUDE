'use strict';
// ───────── Aire: un solo viento mueve hierba, polvo, humo, papeles y rodadoras ─────────
const Aire = {
  t: 0, lz: [], x: 1.4, z: .6, f: 0, raf: 0, ox: 0, oz: 0, fase: 0, nu: [0, 0, 0, 0], sol: 1, base: null, c: [], n: 0,
  // Ruido idéntico al del sombreado, para saber si una nube te tapa el sol
  h(x, y) { const f = v => v - Math.floor(v); let a = f(x * .1031), b = f(y * .1030); const d = a * (b + 33.33) + b * (a + 33.33); a += d; b += d; return f((a + b) * a); },
  r(x, y) { const i = Math.floor(x), j = Math.floor(y); let u = x - i, v = y - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return mez(mez(this.h(i, j), this.h(i + 1, j), u), mez(this.h(i, j + 1), this.h(i + 1, j + 1), u), v); },
  paso(dt) {
    this.t += dt; const t = this.t, T = J.tol, noche = lim(Cielo.noche, 0, 1), ciu = J.uc ? 1 : 0;
    // Ráfagas: van y vienen cada 10 a 25 segundos; el rumbo gira despacio
    const a = .45 + (this.r(t / 90, 3.5) - .5) * 2.2, g = suave(.45, .86, this.r(t / 9, 8.5) * .7 + this.r(t / 3.1, 1.5) * .3); this.raf = mez(this.raf, Math.max(g, T), 1 - Math.exp(-dt * 1.6)); this.f = (1.3 + this.raf * 6.2 + T * 7) * (ciu ? .72 : 1);
    this.x = Math.cos(a) * this.f; this.z = Math.sin(a) * this.f; this.ox += this.x * dt; this.oz += this.z * dt; this.fase += dt * (1.1 + this.raf * 2.2);
    // Nubes: su sombra corre por el terreno
    const N = this.nu; N[0] -= dt * .021 * Math.cos(a); N[1] -= dt * .021 * Math.sin(a); N[2] -= dt * .034; N[3] += dt * .012; AIRE[12] = N[0]; AIRE[13] = N[1]; AIRE[14] = N[2]; AIRE[15] = N[3];
    AIRE[6] = G.rap ? 0 : mez(.70, .45, noche) * (1 - T) * suave(.12, .34, Cielo.u.sol.value.y); { const nf = this.r(P.x * .0061 + N[0], P.z * .0061 + N[1]) * .66 + this.r(P.x * .0163 + N[2], P.z * .0163 + N[3]) * .34, v = 1 - AIRE[6] * suave(.46, .62, nf); this.sol = mez(this.sol, v, 1 - Math.exp(-dt * 5)); }
    // Polvo bajo: más de madrugada, al atardecer y con ráfaga
    const h = J.hora, ba = Math.max(suave(4.8, 6.4, h) * suave(9.4, 7.2, h), suave(16.6, 18.6, h) * suave(21, 19.4, h)); AIRE[3] = (.0011 + ba * .0024 + this.raf * .0011 + T * .012) * (ciu ? 1.25 : 1); AIRE[4] = .075;
    if (T > .01) { const k = T * .85, d = 1 - noche * .8; AIRE[8] = mez(AIRE[8], .42 * d, k); AIRE[9] = mez(AIRE[9], .2 * d, k); AIRE[10] = mez(AIRE[10], .08 * d, k); for (let i = 0; i < 3; i++) AIRE[i] *= 1 - k; }
    Post.gol = Math.max(0, Post.gol - dt * 1.7);
    // Destellos que se apagan: explosiones y choques
    for (let i = this.lz.length - 1; i >= 0; i--) { const L = this.lz[i]; L.v -= dt; if (L.v <= 0) { this.lz.splice(i, 1); continue; } const u = L.v / L.V, k = u * u * (.85 + Math.random() * .3); this.lamp(L.x, L.y, L.z, L.al, L.r * k, L.g * k * (.6 + .4 * u), L.b * k * u, 0); }
    const s = suelo(P.x, P.z); this.base = this.base === null || Math.abs(s - this.base) > 60 ? s : mez(this.base, s, 1 - Math.exp(-dt * .6)); AIRE[5] = this.base;
  },
  // Cuánta luz de lámparas te llega: tiñe tu arma y tus manos
  mano(o) { o[0] = o[1] = o[2] = 0; for (let i = 0; i < AIRE[7]; i++) { const k = 16 + i * 8, d = Math.hypot(AIRE[k] - P.x, AIRE[k + 1] - P.y - 1.4, AIRE[k + 2] - P.z), R_ = AIRE[k + 3]; if (d > R_) continue; const q = (1 - (d / R_) ** 4) ** 2 / (1 + d * d * .35); for (let j = 0; j < 3; j++) o[j] += AIRE[k + 4 + j] * q; } return o; },
  // Lámparas del mundo: cada quien pide la suya y se quedan las ocho que más pesan cerca de ti
  lamp(x, y, z, al, r, g, b, fu = 1) { const d = Math.hypot(x - P.x, y - P.y - 1, z - P.z); if (d > al + 60) return; let L = this.c[this.n]; if (!L) L = this.c[this.n] = {}; this.n++; L.x = x; L.y = y; L.z = z; L.al = al; L.r = r; L.g = g; L.b = b; L.fu = fu; L.p = d / al; },
  fin() {
    const n = this.n, l = this.c; this.n = 0; if (this.c.length > n) this.c.length = n; l.sort((a, b) => a.p - b.p); const k = Math.min(n, Ritmo.modo >= 2 ? 3 : N_LAMP), de = mez(this.de ?? 1, P.dentroD ? .12 : 1, .08); this.de = de; AIRE[7] = k;
    for (let i = 0; i < k; i++) { const L = l[i], o = 16 + i * 8, q = (L.fu ? de : 1) * (i === N_LAMP - 1 && n > N_LAMP ? .4 : 1); AIRE[o] = L.x; AIRE[o + 1] = L.y; AIRE[o + 2] = L.z; AIRE[o + 3] = L.al; AIRE[o + 4] = L.r * q; AIRE[o + 5] = L.g * q; AIRE[o + 6] = L.b * q; }
  }
};

// ───────── Humo y polvo con volumen: nubes con textura, giradas, encendidas por el sol y por su propio fuego ─────────
const Humo = {
  N: 170, l: [], libre: [],
  init() {
    // Cuatro bocanadas: normal en rg, grosor en b, cobertura en a
    const S = 128, D = new Uint8Array(S * S * 4 * 4), H = new Float32Array(S * S), r = (x, y) => Aire.r(x, y), fb = (x, y) => { let s = 0, a = .5; for (let i = 0; i < 5; i++) { s += a * r(x, y); const u = x * 1.6 + y * 1.2; y = y * 1.6 - x * 1.2 + 3.1; x = u + 5.7; a *= .5; } return s; };
    for (let k = 0; k < 4; k++) {
      for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { const x = i / S * 2 - 1, y = j / S * 2 - 1, d = Math.hypot(x, y), w = fb(x * 2.1 + k * 17.3, y * 2.1 + k * 9.1), q = fb(x * 4.2 + w * 1.7 + k * 5, y * 4.2 - w * 1.3); H[j * S + i] = lim((1 - d * 1.02) * 1.5 + (q - .5) * 1.9 * (1 - d * d * .4) - .18, 0, 1) * suave(1, .72, d); }
      const ox = (k & 1) * S, oy = (k >> 1) * S; for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { const h = H[j * S + i], hx = H[j * S + Math.min(S - 1, i + 2)] - H[j * S + Math.max(0, i - 2)], hy = H[Math.min(S - 1, j + 2) * S + i] - H[Math.max(0, j - 2) * S + i], x = i / S * 2 - 1, y = j / S * 2 - 1; let nx = -hx * 2.2 + x * .75, ny = -hy * 2.2 + y * .75; const l = Math.hypot(nx, ny); if (l > .98) { nx *= .98 / l; ny *= .98 / l; } const o = ((oy + j) * S * 2 + ox + i) * 4; D[o] = 127.5 + nx * 127; D[o + 1] = 127.5 + ny * 127; D[o + 2] = h * 255; D[o + 3] = lim(h * 1.5, 0, 1) * 255; }
    }
    const t = this.tex = new THREE.DataTexture(D, S * 2, S * 2, THREE.RGBAFormat); t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true;
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.a = new Float32Array(this.N * 4); this.b = new Float32Array(this.N * 4); this.cc = new Float32Array(this.N * 4); for (const [k, v] of [['ia', this.a], ['ib', this.b], ['ic', this.cc]]) { const q = new THREE.InstancedBufferAttribute(v, 4); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); }
    const U = this.u = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { cie: { value: C3(1, 1, 1) }, sue: { value: C3(1, 1, 1) }, sol: { value: C3(1, 1, 1) }, ls: { value: new THREE.Vector3(0, 1, 0) } }]); U.t = { value: t };
    this.m = new THREE.Mesh(g, mezclaT(new THREE.ShaderMaterial({ uniforms: U, fog: true, depthWrite: false,
      vertexShader: `attribute vec4 ia, ib, ic; varying vec2 u; varying vec4 vc; varying vec3 lv; varying vec3 vk; varying vec4 vs; uniform vec3 ls;
        #include <fog_pars_vertex>
        void main(){ vec4 mvPosition=viewMatrix*vec4(ia.xyz,1.); float c=cos(ib.x), s=sin(ib.x), e=1.+ib.z; vec2 p=vec2(position.x*c-position.y*s,position.x*s+position.y*c); float z=-mvPosition.z; mvPosition.xy+=vec2(p.x,p.y*e)*ia.w; mvPosition.z+=ia.w*.35;
          int q=int(ib.y); u=(position.xy*.5+.5)*.5+vec2(q&1,q>>1)*.5; vc=ic; vec3 l=(viewMatrix*vec4(ls,0.)).xyz; lv=vec3(l.x*c+l.y*s,-l.x*s+l.y*c,l.z); vs=vec4(position.x*s+position.y*c,ib.w,ia.w,0.); vk=vec3(smoothstep(.25,1.1+ia.w*.5,z),0.,0.);
          gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `uniform sampler2D t; uniform vec3 cie,sue,sol; varying vec2 u; varying vec4 vc; varying vec3 lv; varying vec3 vk; varying vec4 vs;
        #include <common>
        #include <fog_pars_fragment>
        void main(){ vec4 q=texture2D(t,u); float ar=fract(vc.w)*1.0101, ca=floor(vc.w)/16.; float al=q.a*ar*vk.x*smoothstep(-.55,.25,vs.x+vs.y); if(al<.004) discard;
          vec3 n=vec3(q.rg*2.-1.,0.); n.z=sqrt(max(0.,1.-dot(n.xy,n.xy))); float li=dot(n,lv), hz=smoothstep(-.3,1.,-lv.z)*(1.-q.b)*1.2;
          vec3 c=vc.rgb*(mix(sue,cie,.5+.5*(n.y*.6+vs.x*.4))*(.62+.38*(1.-q.b))+sol*(smoothstep(-.35,1.,li)*.62+hz*.5));
          float f=clamp((smoothstep(.18,1.,q.b)*1.15-.13)*ca,0.,4.); c+=vec3(1.,.20+.17*min(f,2.2),.03+.045*f*f)*f*f*1.25;
          gl_FragColor=vec4(c,al);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }` })));
    this.m.frustumCulled = false; this.m.renderOrder = 5; g.instanceCount = 0; G.escena.add(this.m); this.g = g; for (let i = 0; i < this.N; i++) this.libre.push({});
  },
  // tam: radio inicial, cre: crecimiento por segundo, vie: cuánto lo arrastra el viento, ca: fuego (0 a 6), es: estirado, sue: altura del suelo para fundirse con él
  pon(x, y, z, o) {
    let p = this.libre.pop(); if (!p) { let k = 0, m = 9; for (let i = 0; i < this.l.length; i++) { const q = this.l[i], v = (q.v / q.V) * (q.fijo ? 9 : 1); if (v < m) { m = v; k = i; } } p = this.l.splice(k, 1)[0]; }
    p.x = x; p.y = y; p.z = z; p.vx = o.vx || 0; p.vy = o.vy || 0; p.vz = o.vz || 0; p.s = o.tam || .5; p.cre = o.cre ?? .6; p.V = p.v = o.dur || 1.5; p.r = o.r ?? .5; p.g = o.g ?? .42; p.b = o.b ?? .33; p.a = o.a ?? .5; p.ca = o.ca || 0; p.en = o.en || 0; p.vie = o.vie ?? .5; p.fr = o.fr ?? 1.6; p.sub = o.sub || 0; p.rot = Math.random() * TAU; p.gi = (Math.random() - .5) * (o.gi ?? .7); p.k = Math.random() * 4 | 0; p.es = o.es || 0; p.su = o.sue ?? -1e9; p.ent = o.ent ?? .08; p.fijo = o.fijo || 0; this.l.push(p); return p;
  },
  paso(dt) {
    const l = this.l, c = G.camara.position; for (let i = l.length - 1; i >= 0; i--) { const p = l[i]; p.v -= dt; if (p.v <= 0) { l[i] = l[l.length - 1]; l.pop(); this.libre.push(p); continue; } const f = Math.exp(-dt * p.fr), w = 1 - f; p.vx = p.vx * f + Aire.x * p.vie * w; p.vz = p.vz * f + Aire.z * p.vie * w; p.vy = p.vy * f + p.sub * w; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.s += p.cre * dt; p.cre *= Math.exp(-dt * .9); p.rot += p.gi * dt; p.d = (p.x - c.x) ** 2 + (p.y - c.y) ** 2 + (p.z - c.z) ** 2; }
    l.sort((a, b) => b.d - a.d); const n = l.length, A = this.a, B = this.b, C_ = this.cc;
    for (let i = 0; i < n; i++) { const p = l[i], o = i * 4, u = 1 - p.v / p.V, al = p.a * suave(0, p.ent, u) * (1 - u) ** .8; A[o] = p.x; A[o + 1] = p.y; A[o + 2] = p.z; A[o + 3] = p.s; B[o] = p.rot; B[o + 1] = p.k; B[o + 2] = p.es; B[o + 3] = lim((p.y - p.su) / Math.max(.05, p.s), -2, 2); C_[o] = p.r; C_[o + 1] = p.g; C_[o + 2] = p.b; C_[o + 3] = Math.floor(lim(p.ca * Math.exp(-u * p.V * p.en), 0, 6) * 16) + lim(al, 0, .98); }
    this.g.instanceCount = n; this.m.visible = n > 0; for (const k of ['ia', 'ib', 'ic']) { const q = this.g.attributes[k]; q.needsUpdate = true; q._updateRange.offset = 0; q._updateRange.count = n * 4; }
    const U = this.u, h = G.hemi, s = G.sol, k = h.intensity / Math.PI; U.cie.value.copy(h.color).multiplyScalar(k); U.sue.value.copy(h.groundColor).multiplyScalar(k); U.sol.value.copy(s.color).multiplyScalar(s.intensity / Math.PI * Aire.sol * (P.dentroD ? .25 : 1)); U.ls.value.copy(Cielo.u.sol.value);
  },
  limpiar() { for (const p of this.l) this.libre.push(p); this.l.length = 0; }
};

// ───────── Polvo suspendido: vive en la tarjeta gráfica, siempre alrededor de la cámara ─────────
const Motas = {
  init() {
    const N = 520, g = new THREE.BufferGeometry(), p = new Float32Array(N * 3), q = new Float32Array(N * 4), r = Azar(77); for (let i = 0; i < N; i++) { p[i * 3] = r(); p[i * 3 + 1] = r(); p[i * 3 + 2] = r(); for (let k = 0; k < 4; k++) q[i * 4 + k] = r(); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('q', new THREE.BufferAttribute(q, 4)); this.g = g; this.N = N;
    const U = this.u = { cam: { value: new THREE.Vector3() }, off: { value: new THREE.Vector3() }, caja: { value: new THREE.Vector3(24, 10, 24) }, vi: { value: new THREE.Vector3() }, t: { value: 0 }, alto: { value: 800 }, sol: { value: new THREE.Vector3() }, cs: { value: C3(1, 1, 1) }, ca: { value: C3(1, 1, 1) }, op: { value: 0 }, bri: { value: 0 } };
    this.m = new THREE.Points(g, mezclaT(new THREE.ShaderMaterial({ uniforms: U, depthWrite: false,
      vertexShader: `attribute vec4 q; uniform vec3 cam,off,caja,vi,sol,cs,ca; uniform float t,alto,op,bri; varying vec4 c; varying vec3 e;
        void main(){ vec3 d=(position+off*(.6+.8*q.x)/caja); d+=vec3(sin(t*(.3+q.y)+q.z*40.),sin(t*(.25+q.z)+q.x*50.)*.9,cos(t*(.35+q.x)+q.y*60.))*.018; vec3 p=(fract(d-cam/caja)-.5)*caja; vec4 v=viewMatrix*vec4(p+cam,1.); float z=max(-v.z,.01), l=length(p);
          vec3 dir=p/max(l,.01); float s=max(dot(dir,sol),0.), fz=pow(s,6.)*3.4+pow(s,60.)*9.; float br=mix(1.,pow(.5+.5*sin(t*(1.1+q.x*2.)+q.y*90.),6.)*5.,bri);
          float al=op*(.25+.75*q.w)*smoothstep(.35,1.4,z)*smoothstep(.5,.34,max(abs(p.x)/caja.x,abs(p.z)/caja.z)); c=vec4((ca+cs*(.35+fz))*br,al);
          vec4 g=viewMatrix*vec4(vi,0.); e=vec3(normalize(g.xy+1e-4),clamp(length(g.xy)*.055,0.,.78)); gl_PointSize=clamp((.010+.016*q.w*q.w)*(1.+e.z*2.4)*alto/z,1.2,26.); gl_Position=projectionMatrix*v; if(z<.2) gl_Position=vec4(2.,2.,2.,1.); }`,
      fragmentShader: `varying vec4 c; varying vec3 e; void main(){ vec2 p=gl_PointCoord*2.-1.; p.y=-p.y; vec2 r=vec2(dot(p,e.xy),dot(p,vec2(-e.y,e.x))/(1.001-e.z)); float a=smoothstep(1.,.1,dot(r,r)); if(a<.02) discard; gl_FragColor=vec4(c.rgb,c.a*a);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` })));
    this.m.frustumCulled = false; this.m.renderOrder = 6; G.escena.add(this.m); this.oy = 0;
  },
  paso(dt) {
    const U = this.u, c = G.camara.position, d = P.dentroD && !P.auto, n = lim(Cielo.noche, 0, 1), k = d ? .10 : 1; U.t.value += dt; U.cam.value.copy(c);
    this.ox = (this.ox || 0) + Aire.x * k * dt * .55; this.oz = (this.oz || 0) + Aire.z * k * dt * .55; this.oy -= dt * (d ? .02 : J.uc ? .16 : .03); U.off.value.set(this.ox, this.oy, this.oz); if (d) U.caja.value.set(11, 5, 11); else U.caja.value.set(24, 10, 24);
    U.vi.value.set(Aire.x * k - P.vx * .5, 0, Aire.z * k - P.vz * .5); U.sol.value.copy(Cielo.u.sol.value); const q = G.sol.intensity * Aire.sol * (d ? .22 : 1) * .10; U.cs.value.copy(G.sol.color).multiplyScalar(q); U.ca.value.copy(G.hemi.color).multiplyScalar(G.hemi.intensity * .16); if (d || n > .5 && P.lin) { const w = P.lin ? .5 : 0; U.ca.value.r += w; U.ca.value.g += w * .85; U.ca.value.b += w * .62; }
    U.op.value = (d ? .40 : .30 + Aire.raf * .34 + J.tol * .3) * (P.auto ? .5 : 1); this.g.setDrawRange(0, G.rap ? 70 : Ritmo.modo === 2 ? 160 : this.N);
  }
};

// ───────── Arena rasante: velos que corren pegados al piso con cada ráfaga ─────────
const Rasante = {
  N: 34, l: [],
  init() {
    const g = new THREE.InstancedBufferGeometry(), V = [], I = []; for (let i = 0; i <= 6; i++) for (const s of [-1, 1]) V.push(i / 3 - 1, 0, s); for (let i = 0; i < 6; i++) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(I);
    this.a = new Float32Array(this.N * 4); this.b = new Float32Array(this.N * 4); this.h = new Float32Array(this.N * 4); for (const [k, v] of [['ia', this.a], ['ib', this.b], ['ih', this.h]]) { const q = new THREE.InstancedBufferAttribute(v, 4); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); }
    const U = this.u = THREE.UniformsUtils.merge([THREE.UniformsLib.fog, { col: { value: C3(1, 1, 1) } }]);
    this.m = new THREE.Mesh(g, mezclaT(new THREE.ShaderMaterial({ uniforms: U, fog: true, depthWrite: false, side: THREE.DoubleSide,
      // ih: alturas del terreno al inicio, a un tercio, a dos tercios y al final del velo
      vertexShader: `attribute vec4 ia, ib, ih; varying vec3 u; varying float al;
        #include <fog_pars_vertex>
        void main(){ float t=position.x*1.5+1.5, k=clamp(floor(t),0.,2.), f=t-k, h=mix(ih[int(k)],ih[int(k)+1],f); vec2 d=vec2(cos(ia.w),sin(ia.w)); vec2 w=ia.xz+d*position.x*ib.x+vec2(-d.y,d.x)*position.z*ib.y;
          u=vec3(position.x*ib.x,position.z,ib.w); al=ib.z; vec4 mvPosition=viewMatrix*vec4(w.x,h+.07+.05*position.z,w.y,1.); al*=smoothstep(1.5,5.,-mvPosition.z); gl_Position=projectionMatrix*mvPosition;
          #include <fog_vertex>
        }`,
      fragmentShader: `uniform vec3 col; varying vec3 u; varying float al;
        #include <common>
        #include <fog_pars_fragment>
        void main(){ float n=nbN(vec2(u.x*.34-u.z*1.1,u.y*4.5+u.z*.13+9.))*.6+nbN(vec2(u.x*.9-u.z*2.3,u.y*11.+3.))*.4, e=clamp(1.-u.y*u.y,0.,1.); e*=e*smoothstep(0.,.35,1.-abs(u.y)); float a=al*smoothstep(.36,.82,n)*e; if(a<.004) discard; gl_FragColor=vec4(col,a);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
          #include <fog_fragment>
        }` })));
    this.m.frustumCulled = false; this.m.renderOrder = 4; g.instanceCount = 0; G.escena.add(this.m); this.g = g;
  },
  paso(dt) {
    const l = this.l, fu = lim((Aire.raf - .12) / .88, 0, 1), max = Ritmo.modo >= 2 ? 12 : this.N, a = Math.atan2(Aire.z, Aire.x);
    this.q = (this.q || 0) + dt * (1 + fu * 15); while (this.q > 1) { this.q--; if (l.length >= max || (P.dentroD && !P.auto)) continue; const b = Math.random() * TAU, d = 5 + Math.random() ** .7 * 44, x = P.x + Math.cos(b) * d, z = P.z + Math.sin(b) * d; if (Sec.edificio(x, z, 1.5) || (J.uc && Math.random() < .45)) continue; l.push({ x, z, a: a + (Math.random() - .5) * .3, L: 3.5 + Math.random() * 4.5, w: .9 + Math.random() * 1.6, v: 0, V: 1.6 + Math.random() * 1.8, s: Math.random() * 50, o: .30 + Math.random() * .34 }); }
    let n = 0; const A = this.a, B = this.b, H = this.h; for (let i = l.length - 1; i >= 0; i--) { const p = l[i]; p.v += dt; const u = p.v / p.V; if (u >= 1) { l.splice(i, 1); continue; } const ve = Aire.f * .95, c = Math.cos(p.a), s = Math.sin(p.a); p.x += c * ve * dt; p.z += s * ve * dt; p.s += dt * ve * .45; if (Sec.edificio(p.x + c * p.L, p.z + s * p.L, .3)) { p.v += dt * 4; } const o = n * 4; n++; A[o] = p.x; A[o + 2] = p.z; A[o + 3] = p.a; B[o] = p.L; B[o + 1] = p.w; B[o + 2] = Math.sin(u * Math.PI) * p.o * (.35 + fu * .75); B[o + 3] = p.s; for (let k = 0; k < 4; k++) { const e = (k / 1.5 - 1) * p.L; H[o + k] = suelo(p.x + c * e, p.z + s * e) + (J.uc ? .16 : 0); } }
    this.g.instanceCount = n; this.m.visible = n > 0; for (const k of ['ia', 'ib', 'ih']) { const q = this.g.attributes[k]; q.needsUpdate = true; q._updateRange.offset = 0; q._updateRange.count = n * 4; }
    const h = G.hemi, s = G.sol, k = s.intensity * .22 * Aire.sol, m = h.intensity * .26; this.u.col.value.setRGB(.88 * (s.color.r * k + h.color.r * m), .70 * (s.color.g * k + h.color.g * m), .50 * (s.color.b * k + h.color.b * m));
  },
  limpiar() { this.l.length = 0; }
};

// ───────── Chispas: rayas de luz que siguen su velocidad, caen y rebotan ─────────
const Chis = {
  N: 200, l: [], libre: [],
  init() {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.a = new Float32Array(this.N * 4); this.b = new Float32Array(this.N * 4);
    for (const [k, v] of [['ia', this.a], ['ib', this.b]]) { const q = new THREE.InstancedBufferAttribute(v, 4); q.setUsage(THREE.DynamicDrawUsage); g.setAttribute(k, q); }
    this.m = new THREE.Mesh(g, mezclaT(new THREE.ShaderMaterial({ depthWrite: false, side: THREE.DoubleSide, vertexShader: 'attribute vec4 ia, ib; varying vec2 u; varying float c; void main(){ vec4 p=viewMatrix*vec4(ia.xyz,1.), q=viewMatrix*vec4(ia.xyz-ib.xyz,1.); vec2 d=q.xy/max(.05,-q.z)-p.xy/max(.05,-p.z); d=normalize(d+vec2(1e-5,0.)); vec4 v=mix(p,q,position.y); v.xy+=vec2(-d.y,d.x)*position.x*(ia.w*.42+.0009*-v.z)*(1.-.75*position.y); u=position.xy; c=ib.w; gl_Position=projectionMatrix*v; }', fragmentShader: 'varying vec2 u; varying float c; void main(){ float a=clamp(1.-u.x*u.x,0.,1.)*clamp(1.-u.y*.92,0.,1.)*min(1.,c*2.); gl_FragColor=vec4(vec3(1.,.22+.36*c,.03+.20*c*c)*(2.+9.*c),a); }' }), true)); this.m.frustumCulled = false; this.m.renderOrder = 6; g.instanceCount = 0; G.escena.add(this.m); this.g = g; for (let i = 0; i < this.N; i++) this.libre.push({});
  },
  pon(x, y, z, vx, vy, vz, dur = .4, an = .006, su = -1e9) { const p = this.libre.pop() || this.l.shift(); p.x = x; p.y = y; p.z = z; p.vx = vx; p.vy = vy; p.vz = vz; p.v = p.V = dur; p.an = an; p.su = su; this.l.push(p); },
  // Abanico de chispas alrededor de una dirección
  abre(x, y, z, dx, dy, dz, n, v, ab, dur = .45) { const s = suelo(x, z); for (let i = 0; i < n; i++) { const w = v * (.35 + Math.random() * .9); this.pon(x, y, z, (dx + (Math.random() - .5) * ab) * w, (dy + (Math.random() - .5) * ab) * w + .6, (dz + (Math.random() - .5) * ab) * w, dur * (.4 + Math.random()), .004 + Math.random() * .005, s); } },
  paso(dt) {
    const l = this.l, A = this.a, B = this.b; for (let i = l.length - 1; i >= 0; i--) { const p = l[i]; p.v -= dt; if (p.v <= 0) { l[i] = l[l.length - 1]; l.pop(); this.libre.push(p); continue; } p.vy -= 13 * dt; const f = Math.exp(-dt * 1.4); p.vx *= f; p.vz *= f; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < p.su + .02 && p.vy < 0) { p.y = p.su + .02; p.vy *= -.38; p.vx *= .6; p.vz *= .6; } }
    const n = l.length; for (let i = 0; i < n; i++) { const p = l[i], o = i * 4, k = .022; A[o] = p.x; A[o + 1] = p.y; A[o + 2] = p.z; A[o + 3] = p.an; B[o] = p.vx * k; B[o + 1] = p.vy * k; B[o + 2] = p.vz * k; B[o + 3] = p.v / p.V; } this.g.instanceCount = n; this.m.visible = n > 0; for (const k of ['ia', 'ib']) { const q = this.g.attributes[k]; q.needsUpdate = true; q._updateRange.offset = 0; q._updateRange.count = n * 4; }
  }
};
// ───────── Esquirlas: pedazos sólidos de pared, tabla o tierra que ruedan y se quedan un momento ─────────
const Esq = {
  N: 110, l: [],
  init() { const g = new THREE.TetrahedronGeometry(1, 0); g.scale(.72, .5, .6); g.computeVertexNormals(); this.m = vMalla(g, new THREE.MeshLambertMaterial(), this.N, true); },
  pon(x, y, z, vx, vy, vz, t, r, g, b, la = 1) { if (this.l.length >= this.N) this.l.shift(); this.l.push({ x, y, z, vx, vy, vz, t, la, r, g, b, a: Math.random() * TAU, e: Math.random() * TAU, wa: (Math.random() - .5) * 26, wb: (Math.random() - .5) * 26, v: 2.2 + Math.random() * 2.2, su: piso(x, z, y, .02, .1), q: 0 }); },
  abre(x, y, z, nx, ny, nz, n, v, t, c, la = 1) { for (let i = 0; i < n; i++) { const w = v * (.4 + Math.random() * .8), k = .75 + Math.random() * .4; this.pon(x + nx * .03, y + ny * .03, z + nz * .03, (nx + (Math.random() - .5) * 1.5) * w, (ny + (Math.random() - .3) * 1.3) * w, (nz + (Math.random() - .5) * 1.5) * w, t * (.45 + Math.random()), c[0] * k, c[1] * k, c[2] * k, la); } },
  paso(dt) {
    const l = this.l, A = this.m.instanceMatrix.array, C = this.m.instanceColor.array; let n = 0; for (let i = l.length - 1; i >= 0; i--) { const p = l[i]; p.v -= dt; if (p.v <= 0) { l.splice(i, 1); continue; } if (!p.q) { p.vy -= 11 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; p.a += p.wa * dt; p.e += p.wb * dt; if (p.y < p.su + p.t * .3) { p.y = p.su + p.t * .3; if (Math.abs(p.vy) < .9) p.q = 1; p.vy *= -.32; p.vx *= .5; p.vz *= .5; p.wa *= .5; p.wb *= .5; } } const s = p.t * Math.min(1, p.v * 3); _vE.set(p.e, p.a, 0); _vM.compose(_vP.set(p.x, p.y, p.z), _vQ.setFromEuler(_vE), _vS.set(s, s, s * p.la)).toArray(A, n * 16); C[n * 3] = p.r; C[n * 3 + 1] = p.g; C[n * 3 + 2] = p.b; n++; }
    this.m.count = n; this.m.visible = n > 0; trozo(this.m.instanceMatrix, 0, n * 16); trozo(this.m.instanceColor, 0, n * 3);
  }
};
