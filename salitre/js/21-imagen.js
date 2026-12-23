'use strict';
// ───────── Ritmo: mide la pantalla de verdad y reparte la carga sin castigar la nitidez ─────────
// El teléfono decide cada cuánto pide un cuadro (60 por segundo; 30 en modo de bajo consumo).
// Si el tope lo pone el sistema, bajar resolución no gana nada: se detecta y se devuelve la calidad completa.
const Ritmo = {
  F: [1, .87, .77, .667, .58, .5, .43], i: 2, base: 1000 / 60, v: [], dib: null, malo: 0, bueno: 0, sube: 8000, pru: null, tS: 0, fps: 60, deu: 0, modo: 0, techo: 0,
  // Píxeles por punto para una pantalla de densidad d
  esc(d) { return this.modo === 1 ? d : Math.max(Math.min(d, 1), d * this.F[this.modo === 2 ? 5 : this.i]); },
  oclusion() { return this.modo === 1 || (this.modo === 2 ? false : this.i < 6); },
  redondea(m) { for (const h of [120, 90, 60, 40, 30, 24]) if (Math.abs(m - 1000 / h) < 1000 / h * .07) return 1000 / h; return m; },
  mediana(v) { const a = v.slice().sort((x, y) => x - y); return a[a.length >> 1]; },
  limitado() { return this.base > 24; },
  pon(i) { this.i = lim(i, 0, this.F.length - 1); this.malo = this.bueno = 0; this.v.length = 0; this.salta = 6; ajustarLienzo(); try { localStorage.setItem('salitre_nivel', this.i); } catch (e) { } },
  ini() { try { const k = localStorage.getItem('salitre_nivel'); if (k !== null) this.i = lim(+k || 0, 0, 4); } catch (e) { } document.addEventListener('visibilitychange', () => { this.v.length = 0; this.salta = 20; this.pru = null; }); },
  // Tiempo del cuadro ajustado al latido de la pantalla: quita el temblor del reloj sin perder el tiempo real
  paso(ms) { const b = this.base, n = Math.max(1, Math.round(ms / b)); let d = Math.abs(ms - n * b) < b * .24 ? n * b : ms; this.deu += ms - d; const c = lim(this.deu * .1, -.5, .5); this.deu -= c; return d + c; },
  mide(ms, dib) {
    if (dib !== this.dib) { this.dib = dib; this.v.length = 0; this.salta = 8; } if (ms > 220) { this.v.length = 0; return; } if (this.salta > 0) { this.salta--; return; }
    const v = this.v; v.push(ms); if (!dib) { if (v.length >= 45) { this.base = this.redondea(this.mediana(v)); v.length = 0; } return; }
    let T = 0; for (const q of v) T += q; if (T < 1500 || v.length < 20) return; const med = this.mediana(v), media = T / v.length; v.length = 0; this.fps = 1000 / media; if (med < this.base * .8) this.base = this.redondea(med);
    if (this.modo) return; const c = media / Math.max(this.base, 1000 / 60); this.tS += T; if (c > 1.13) { this.malo++; this.bueno = 0; } else { this.malo = 0; this.bueno += T; }
    if (this.pru) { const p = this.pru; if (c <= 1.13) this.pru = null; else if (++p.n >= 2) { if (media > p.m * .94) { if (++p.f >= 2) { const i = p.i; this.pru = null; this.base = this.redondea(med); this.sube = 30000; this.pon(i); return; } } else p.f = 0; p.n = 0; p.m = Math.min(p.m, media); } else return; }
    if (this.malo >= 2 && this.i < this.F.length - 1) { if (this.tS < 12000 && this.subio) this.sube = Math.min(240000, this.sube * 2); this.subio = false; if (!this.pru) this.pru = { i: this.i, m: media, n: 0, f: 0 }; const p = this.pru; this.pon(this.i + 1); this.pru = p; }
    else if (this.bueno > this.sube && this.i > 0 && !(Ent.hostiles > 0) && !C.fuego) { this.subio = true; this.tS = 0; this.pon(this.i - 1); }
  }
};

// ───────── Imagen final: HDR con suavizado, oclusión, resplandor, rayos de sol y etalonado ─────────
const Post = {
  on: false, w: 0, h: 0, salta: false, expo: 1, ve: 0,
  init() {
    const R = G.render, gl = R.getContext(); try {
      if (/[?&]directo/.test(location.search)) return; if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return;
      const s = gl.getInternalformatParameter(gl.RENDERBUFFER, gl.RGBA16F, gl.SAMPLES); this.ms = s && s.length ? Math.min(4, Math.max(...s)) : 0;
      // El fotograma y las manos comparten un búfer: se resuelve una sola vez y la memoria de muestras se descarta
      const bf = gl.blitFramebuffer.bind(gl); gl.blitFramebuffer = (...a) => { if (this.salta) return; bf(...a); try { gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]); } catch (e) { } };
      const T = (d, ms = 0) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, samples: ms, depthBuffer: d, stencilBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
      this.A = T(true, this.ms); this.O = T(false); this.O2 = T(false); this.B = [0, 1, 2, 3].map(() => T(false)); this.U = [0, 1, 2].map(() => T(false)); this.S = T(false);
      this.esc = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.esc.add(this.q); this.esc.matrixWorldAutoUpdate = false;
      const V = 'in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', H = 'precision highp float; precision highp sampler2D; in vec2 v; out vec4 o;\n', m = (f, u) => { const U = {}; for (const k in u) U[k] = { value: u[k] }; return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: V, fragmentShader: H + f, uniforms: U, depthTest: false, depthWrite: false, blending: THREE.NoBlending }); }, v2 = () => new THREE.Vector2(), v4 = () => new THREE.Vector4();
      this.mO = m(`uniform sampler2D a; uniform vec2 px; uniform vec4 pr;
        vec3 V(vec2 u){ float d=textureLod(a,u,0.).a; return vec3((u*2.-1.)*pr.xy*d,-d); }
        void main(){ float d=textureLod(a,v,0.).a; if(d>140.||d<.02){ o=vec4(1.,min(d,1000.),0.,1.); return; }
          vec3 p=vec3((v*2.-1.)*pr.xy*d,-d), r=V(v+vec2(px.x,0.))-p, l=p-V(v-vec2(px.x,0.)), t=V(v+vec2(0.,px.y))-p, b=p-V(v-vec2(0.,px.y)); vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
          float R=min(pr.z,d*.32), rp=clamp(R*pr.w/d,3.,110.), g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831853, s=0., R2=R*R;
          for(int i=0;i<10;i++){ float k=(float(i)+.6)/10., an=g+float(i)*2.3999632; vec3 q=V(v+vec2(cos(an),sin(an))*rp*k*px)-p; float vv=dot(q,q), f=max(R2-vv,0.); s+=f*f*f*max((dot(q,n)-.006-.0035*d)/(vv+.0025*R2+1e-5),0.); }
          float A=max(0.,1.-s*R*.62/(R2*R2*R2)); o=vec4(mix(A,1.,smoothstep(70.,140.,d)),d,0.,1.); }`, { a: null, px: v2(), pr: v4() });
      this.mO2 = m('uniform sampler2D a; uniform vec2 px; void main(){ vec2 c=textureLod(a,v,0.).rg; float s=0.,w=0.; for(int y=0;y<4;y++)for(int x=0;x<4;x++){ vec2 q=textureLod(a,v+(vec2(x,y)-1.5)*px,0.).rg; float k=exp(-abs(q.g-c.g)*14./(c.g+.3)); s+=q.r*k; w+=k; } o=vec4(w>.001?s/w:c.r,c.g,0.,1.); }', { a: null, px: v2() });
      this.mB = m('uniform sampler2D a; uniform vec2 px; uniform float u; vec3 S(vec2 d){ vec3 c=min(textureLod(a,v+d*px,0.).rgb,vec3(24.)); if(u>0.){ float l=max(c.r,max(c.g,c.b)); c*=smoothstep(u*.6,u*2.2,l)/(1.+l*.12); } return c; } void main(){ o=vec4((S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.)))*.17+S(vec2(0.))*.32,1.); }', { a: null, px: v2(), u: 0 });
      this.mU = m('uniform sampler2D a,b; uniform vec2 px; void main(){ vec3 c=textureLod(b,v,0.).rgb*4.; for(int i=0;i<4;i++){ vec2 d=vec2(i&1,i>>1)*2.-1.; c+=textureLod(b,v+d*px,0.).rgb+textureLod(b,v+vec2(d.x*(i<2?1.4:0.),d.y*(i<2?0.:1.4))*px,0.).rgb*2.; } o=vec4(textureLod(a,v,0.).rgb+c/16.*.9,1.); }', { a: null, b: null, px: v2() });
      this.mS = m('uniform sampler2D a; uniform vec3 sol; void main(){ vec2 d=(sol.xy-v)*.045; float g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); vec2 u=v+d*g; float s=0.,w=1.; for(int i=0;i<18;i++){ vec4 c=textureLod(a,clamp(u,.001,.999),0.); s+=step(900.,c.a)*w*min(dot(c.rgb,vec3(.4)),2.); w*=.94; u+=d; } o=vec4(vec3(s*.055),1.); }', { a: null, sol: new THREE.Vector3() });
      this.mF = m(`uniform sampler2D a,oc,bl,ra; uniform vec2 px; uniform vec4 k; uniform vec3 cs; uniform vec4 z;
        vec3 C(vec2 d){ vec3 c=textureLod(a,v+d*px,0.).rgb; return c/(1.+max(c.r,max(c.g,c.b))); }
        void main(){ vec3 c=C(vec2(0.)), n=C(vec2(0.,1.)), s=C(vec2(0.,-1.)), e=C(vec2(1.,0.)), w=C(vec2(-1.,0.)); vec3 mi=min(c,min(min(n,s),min(e,w))), ma=max(c,max(max(n,s),max(e,w)));
          c=clamp(c+(c*4.-n-s-e-w)*k.x,mi*.92,min(ma*1.06,vec3(.996))); c/=max(1.-max(c.r,max(c.g,c.b)),.003);
          float A=k.y>.5?textureLod(oc,v,0.).r:1.; A=mix(A,1.,.35*smoothstep(1.2,4.,dot(c,vec3(.33)))); c*=mix(vec3(1.),pow(vec3(A),vec3(1.,1.1,1.16)),.86);
          c+=textureLod(bl,v,0.).rgb*z.x+textureLod(ra,v,0.).r*cs;
          c*=k.z; c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); float l=dot(c,vec3(.2126,.7152,.0722)); c=mix(vec3(l),c,.98); c*=mix(vec3(1.0,.985,.96),vec3(1.035,1.,.935),smoothstep(0.,.55,l)); c=mix(c,c*c*(3.-2.*c),.26);
          vec2 q=v-.5; c*=1.-dot(q,q)*z.y; c=mix(1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,c*12.92,vec3(lessThan(c,vec3(.0031308))));
          float r=fract(sin(dot(gl_FragCoord.xy+k.w*61.7,vec2(12.9898,78.233)))*43758.5453)-.5; o=vec4(c+r*z.z,1.); }`, { a: null, oc: null, bl: null, ra: null, px: v2(), k: v4(), cs: new THREE.Vector3(), z: new THREE.Vector4(.16, .5, .010, 0) });
      this.on = true; this.talla(64, 32); const e0 = gl.getError(); R.setRenderTarget(this.A); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; R.setRenderTarget(this.O); const ok2 = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; R.setRenderTarget(null); this.on = ok && ok2 && (!gl.getError() || e0);
    } catch (e) { console.warn('imagen directa: ' + e.message); this.on = false; }
  },
  talla(w, h) {
    if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.A.setSize(w, h); G.render.properties.get(this.A).__ignoreDepthValues = true; const d = n => [Math.max(2, Math.ceil(w / n)), Math.max(2, Math.ceil(h / n))];
    this.O.setSize(...d(2)); this.O2.setSize(...d(2)); this.B.forEach((b, i) => b.setSize(...d(4 << i))); this.U.forEach((b, i) => b.setSize(...d(4 << i))); this.S.setSize(...d(6));
  },
  pase(m, rt, o) { const u = m.uniforms; for (const k in o) { const q = o[k]; Array.isArray(q) ? u[k].value.set(...q) : u[k].value = q; } this.q.material = m; G.render.setRenderTarget(rt); G.render.render(this.esc, this.cam); },
  _s: new THREE.Vector3(), _d: new THREE.Vector3(),
  pinta(manos, dt = .016) {
    const R = G.render, A = this.A, c = G.camara; R.setRenderTarget(A); R.clear(); this.salta = manos && this.ms > 0; R.render(G.escena, c); this.salta = false; if (manos) Manos.dibujar();
    const w = this.w, h = this.h, t = A.texture, ta = Math.tan(c.fov * Math.PI / 360), ao = Ritmo.oclusion(), sh = this.O.width, sv = this.O.height;
    if (ao) { this.pase(this.mO, this.O, { a: t, px: [1 / sh, 1 / sv], pr: [ta * c.aspect, ta, .75, sv * .5 / ta] }); this.pase(this.mO2, this.O2, { a: this.O.texture, px: [1 / sh, 1 / sv] }); }
    this.expo += ((P.dentro && !P.auto ? 1.6 : 1.04) * (Cielo.noche > .5 ? 1.15 : 1 + .2 * lim((3 - G.sol.intensity) / 1.4, 0, 1)) - this.expo) * (1 - Math.exp(-dt * 2.2));
    const B = this.B, U = this.U; for (let i = 0; i < 4; i++) { const f = i ? B[i - 1] : A; this.pase(this.mB, B[i], { a: f.texture, px: i ? [1 / f.width, 1 / f.height] : [1.5 / w, 1.5 / h], u: i ? 0 : 1.15 / this.expo }); }
    for (let i = 2; i >= 0; i--) { const b = i === 2 ? B[3] : U[i + 1]; this.pase(this.mU, U[i], { a: B[i].texture, b: b.texture, px: [1 / b.width, 1 / b.height] }); }
    // Rayos: sólo si el disco solar queda cerca del cuadro
    const S = Cielo.u.sol.value, d = this._d.set(0, 0, -1).applyQuaternion(c.quaternion).dot(S), s = this._s.copy(S).multiplyScalar(900).add(c.position).project(c); let f = d > .2 ? suave(1.7, .75, Math.hypot(s.x, s.y)) * suave(.2, .5, d) * lim(1 - Cielo.noche * 1.4, 0, 1) * (P.dentro ? .5 : 1) * lim(G.sol.intensity / 1.5, 0, 1) : 0; this.ra = f; if (f > .01) this.pase(this.mS, this.S, { a: t, sol: [s.x * .5 + .5, s.y * .5 + .5, 0] });
    const q = Cielo.u.csol.value, g = f > .01 ? f * .55 : 0, U_ = this.mF.uniforms; U_.cs.value.set(q.r * g, q.g * g, q.b * g); this.pase(this.mF, null, { a: t, oc: this.O2.texture, bl: U[0].texture, ra: this.S.texture, px: [1 / w, 1 / h], k: [.16, ao ? 1 : 0, this.expo, (J.t * 60 | 0) % 97 / 97] });
  }
};
