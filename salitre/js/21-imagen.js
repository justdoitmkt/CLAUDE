'use strict';
// ───────── Ritmo: mide la pantalla de verdad y reparte la carga sin castigar la nitidez ─────────
// El teléfono decide cada cuánto pide un cuadro (60 por segundo; 30 en modo de bajo consumo).
// Si el tope lo pone el sistema, bajar resolución no gana nada: se detecta y se devuelve la calidad completa.
const _za1 = [1, 1, 1, 1];
const Ritmo = {
  e: .77, base: 1000 / 60, v: [], dib: null, fps: 60, deu: 0, modo: 0, js: 0, C: [1, .85, .7, .56, .43], cu: 0,
  ta: 0, tb: 0, ma: 0, nm: 0, bien: 0, esp: 2500, techo: 1, tTe: 0, dTe: 45000, subi: 1e9, bajo: 1e9, pru: null, quieto: 0, hol: 0, nh: 0, sabe: false, chico: 0,
  // Píxeles por punto para una pantalla de densidad d
  esc(d) { if (G.rap) return Math.min(d, Math.sqrt(Rap.PX / (innerWidth * innerHeight)) * this.e); return this.modo === 1 ? d : Math.max(Math.min(d, 1), d * (this.modo === 2 ? .5 : this.e)); },
  // Tamaño de memoria donde cabe la imagen de ahora
  cubo(d) { return this.modo ? this.esc(d) : Math.max(Math.min(d, 1), d * this.C[this.cu]); },
  cabe(e) { let i = this.C.length - 1; while (i > 0 && this.C[i] < e - 1e-6) i--; return i; },
  oclusion() { return this.modo === 1 || (this.modo === 2 ? false : this.e > .46); },
  redondea(m) { for (const h of [120, 90, 60, 40, 30, 24]) if (Math.abs(m - 1000 / h) < 1000 / h * .07) return 1000 / h; return m; },
  mediana(v) { const a = v.slice().sort((x, y) => x - y); return a[a.length >> 1]; },
  limitado() { return !G.rap && this.base > 24; },
  fija() { return !G.rap && this.modo > 0; }, piso() { return G.rap ? .72 : .43; },
  calma() { return !(Ent.hostiles > 0) && !C.fuego && !C.ads; },
  pon(e) { this.e = lim(e, this.piso(), G.rap ? 1.35 : 1); const k = this.cabe(this.e); if (k < this.cu) this.cu = k; this.ta = 0; this.ma = this.nm = 0; this.salta = 4; ajustarLienzo(); this.guar = true; },
  ini() { try { const k = +localStorage.getItem(G.rap ? 'salitre_escR' : 'salitre_esc'); if (k) this.e = lim(k, .5, G.rap ? 1.2 : 1); } catch (e) { } this.cu = this.cabe(this.e); document.addEventListener('visibilitychange', () => { this.v.length = 0; this.salta = 20; this.pru = null; this.ta = this.bien = 0; if (this.guar) { this.guar = false; try { localStorage.setItem(G.rap ? 'salitre_escR' : 'salitre_esc', this.e.toFixed(3)); } catch (e) { } } }); },
  // Tiempo del cuadro ajustado al latido de la pantalla: quita el temblor del reloj sin perder el tiempo real
  paso(ms) { const b = this.base, n = Math.max(1, Math.round(ms / b)); let d = Math.abs(ms - n * b) < b * .24 ? n * b : ms; this.deu += ms - d; const c = lim(this.deu * .1, -.5, .5); this.deu -= c; return d + c; },
  mide(ms, dib) {
    if (dib !== this.dib) { this.dib = dib; this.v.length = 0; this.salta = 8; this.ta = 0; } if (ms > 220) { this.v.length = 0; this.ta = 0; return; } if (this.salta > 0) { this.salta--; return; }
    const v = this.v; v.push(ms); if (!dib) { if (G.rap) { v.length = 0; return; } if (v.length >= 45) { this.base = this.redondea(this.mediana(v)); v.length = 0; } return; }
    if (v.length >= 20) { let T = 0; for (const q of v) T += q; if (T >= 1500) { const med = this.mediana(v); this.fps = 1000 * v.length / T; v.length = 0; if (!G.rap && med < this.base * .8) this.base = this.redondea(med); } }
    if (!this.fija()) this.dinamica(ms);
  },
  // Resolución dinámica: baja un poco en décimas de segundo cuando la tarjeta gráfica se atrasa y sube a pasitos sólo si le sobra tiempo
  dinamica(ms) {
    const b = Math.max(this.base, 1000 / 60), tarde = ms > b * 1.3 && this.js < b * .85; this.ta = this.ta * .93 + (tarde ? 1 : 0); this.tb = this.tb * .75 + (tarde ? .25 : 0); this.ma += ms; this.nm++; this.subi += ms; this.bajo += ms; this.quieto -= ms; if ((this.tTe -= ms) < 0) this.techo = G.rap ? 1.35 : 1; this.bien = tarde ? 0 : this.bien + ms;
    if (this.pru && this.bien > 1500) this.pru = null;
    if (this.ta > 3.2 && this.quieto <= 0 && this.e > this.piso()) {
      const m = this.ma / this.nm, f = this.tb; if (this.subi < 3000) { this.techo = this.e * .97; this.tTe = this.dTe; this.dTe = Math.min(300000, this.dTe * 2); this.esp = Math.min(20000, this.esp * 1.6); }
      // Si bajar no ayuda, el freno es otro (modo de bajo consumo, por ejemplo): se devuelve la nitidez
      const p = this.pru || (this.pru = { e: this.e, m: 0 }); if (p.m && m > p.m * .94) { if (this.e <= p.e * .62) { const e = p.e; this.pru = null; const q = this.redondea(m); if (q > 24) this.base = q; else this.quieto = 20000; this.pon(e); return; } } else p.m = m;
      if (G.rap && this.e <= .74 && !this.sinS) { this.sinS = 1; try { localStorage.setItem('salitre_aa', '0'); } catch (e) { } } this.bajo = 0; this.bien = 0; this.pon(this.e * (f > .6 ? .78 : f > .35 ? .86 : .93)); return;
    }
    const hay = this.sabe ? this.nh >= 6 && this.hol > .7 : this.bien > 8000;
    if (this.bien > this.esp && this.e < this.techo - .005 && hay) { const e = Math.min(this.techo, this.e * 1.04); if (this.cabe(e) < this.cu && !this.calma()) return; this.subi = 0; this.bien = this.sabe ? Math.max(0, this.esp - 700) : 0; this.nh = 0; this.hol = 0; this.pon(e); return; }
    // Memoria de sobra: se devuelve cuando no hay pelea
    if (this.cabe(this.e * 1.06) > this.cu) { this.chico += ms; if (this.chico > 9000 && this.calma()) { this.chico = 0; this.cu = this.cabe(this.e * 1.06); this.salta = 4; ajustarLienzo(); } } else this.chico = 0;
  },
  // Con la tarjeta en reposo la señal debe llegar; si no llega, este navegador no sirve para preguntar y se sube sólo por tiempo
  prueba() { try { const gl = G.render.getContext(), s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); setTimeout(() => { this.sabe = gl.getSyncParameter(s, gl.SYNC_STATUS) === gl.SIGNALED; gl.deleteSync(s); }, 400); } catch (e) { } },
  // ¿Terminó la tarjeta gráfica con holgura? Se pregunta de vez en cuando, sin esperarla
  sonda(t0) {
    this.js = performance.now() - t0; if (this.fija() || !Post.on && !G.rap || this.e >= this.techo - .005 || !this.sabe || this.bien < this.esp - 900 || this.so || (this.ns = (this.ns | 0) + 1) % 3) return; const gl = G.render.getContext(), s = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); if (!s) return; this.so = true; gl.flush(); const li = Math.max(this.base, 1000 / 60) * .74;
    setTimeout(() => { this.so = false; const d = performance.now() - t0, ok = gl.getSyncParameter(s, gl.SYNC_STATUS) === gl.SIGNALED; gl.deleteSync(s); if (d > li * 1.3 && !ok) return; this.nh++; this.hol = this.hol * .75 + (ok ? .25 : 0) + (this.nh === 1 && ok ? .5 : 0); }, Math.max(0, li - this.js));
  }
};

// ───────── Imagen final: HDR con suavizado, oclusión, resplandor, rayos de sol y etalonado ─────────
const Post = {
  on: false, w: 0, h: 0, W: 0, H: 0, za: [1, 1, 1, 1], salta: false, expo: 1, ve: 0, enf: 0, calor: 0, onda: null, boca: [0, 0, 0], gol: 0,
  init() {
    const R = G.render, gl = R.getContext(); if (G.rap) return; try {
      if (/[?&]directo/.test(location.search)) return; if (!gl.getExtension('EXT_color_buffer_float') && !gl.getExtension('EXT_color_buffer_half_float')) return;
      const s = gl.getInternalformatParameter(gl.RENDERBUFFER, gl.RGBA16F, gl.SAMPLES); this.ms = s && s.length ? Math.min(4, Math.max(...s)) : 0;
      // El fotograma y las manos comparten un búfer: se resuelve una sola vez y la memoria de muestras se descarta
      const bf = gl.blitFramebuffer.bind(gl); gl.blitFramebuffer = (...a) => { if (this.salta) return; if (a[2] === this.W && a[3] === this.H) { a[2] = a[6] = this.w; a[3] = a[7] = this.h; } bf(...a); try { gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]); } catch (e) { } };
      const T = (d, ms = 0) => new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, samples: ms, depthBuffer: d, stencilBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false });
      this.A = T(true, this.ms); this.O = T(false); this.O2 = T(false); this.B = [0, 1, 2, 3, 4].map(() => T(false)); this.U = [0, 1, 2, 3].map(() => T(false)); this.S = T(false); this.S2 = T(false); this.E = [T(false), T(false)]; for (const e of this.E) e.setSize(1, 1); this.F = [T(false), T(false)]; this.Z = T(false);
      this.esc = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.q = new THREE.Mesh(g); this.q.frustumCulled = false; this.esc.add(this.q); this.esc.matrixWorldAutoUpdate = false;
      const V = 'in vec3 position; out vec2 v; void main(){ v=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', H = 'precision highp float; precision highp sampler2D; in vec2 v; out vec4 o;\n', m = (f, u) => { const U = {}; for (const k in u) U[k] = { value: u[k] }; return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: V, fragmentShader: H + f, uniforms: U, depthTest: false, depthWrite: false, blending: THREE.NoBlending }); }, v2 = () => new THREE.Vector2(), v4 = () => new THREE.Vector4();
      this.mO = m(`uniform vec4 za; vec2 Zq(vec2 u){ return min(u*za.xy,za.zw); } uniform sampler2D a; uniform vec2 px; uniform vec4 pr;
        vec3 V(vec2 u){ float d=textureLod(a,Zq(u),0.).a; return vec3((u*2.-1.)*pr.xy*d,-d); }
        void main(){ float d=textureLod(a,Zq(v),0.).a; if(d>140.||d<.02){ o=vec4(1.,min(d,1000.),0.,1.); return; }
          vec3 p=vec3((v*2.-1.)*pr.xy*d,-d), r=V(v+vec2(px.x,0.))-p, l=p-V(v-vec2(px.x,0.)), t=V(v+vec2(0.,px.y))-p, b=p-V(v-vec2(0.,px.y)); vec3 n=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(t.z)<abs(b.z)?t:b));
          float R=min(pr.z,d*.32), rp=clamp(R*pr.w/d,3.,110.), g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2831853, s=0., R2=R*R;
          for(int i=0;i<10;i++){ float k=(float(i)+.6)/10., an=g+float(i)*2.3999632; vec3 q=V(v+vec2(cos(an),sin(an))*rp*k*px)-p; float vv=dot(q,q), f=max(R2-vv,0.); s+=f*f*f*max((dot(q,n)-.006-.0035*d)/(vv+.0025*R2+1e-5),0.); }
          float A=max(0.,1.-s*R*.62/(R2*R2*R2)); o=vec4(mix(A,1.,smoothstep(70.,140.,d)),d,0.,1.); }`, { za: v4(), a: null, px: v2(), pr: v4() });
      this.mO2 = m('uniform sampler2D a; uniform vec2 px; void main(){ vec2 c=textureLod(a,v,0.).rg; float s=0.,w=0.; for(int y=0;y<4;y++)for(int x=0;x<4;x++){ vec2 q=textureLod(a,v+(vec2(x,y)-1.5)*px,0.).rg; float k=exp(-abs(q.g-c.g)*14./(c.g+.3)); s+=q.r*k; w+=k; } o=vec4(w>.001?s/w:c.r,c.g,0.,1.); }', { a: null, px: v2() });
      // Resplandor sin umbral: la primera bajada pesa cada grupo por su brillo para que un pixel suelto no parpadee
      this.mB = m(`uniform vec4 za; vec2 Zq(vec2 u){ return min(u*za.xy,za.zw); } uniform sampler2D a; uniform vec2 px; uniform float u; vec3 S(vec2 d){ vec3 c=textureLod(a,Zq(v+d*px),0.).rgb; return min(vec3(c.r>0.?c.r:0.,c.g>0.?c.g:0.,c.b>0.?c.b:0.),vec3(60.)); } vec4 K(vec3 c){ return vec4(c,1.)/(1.+max(c.r,max(c.g,c.b))*u); }
        void main(){ if(u>0.){ vec4 s=K(S(vec2(-1.,-1.)))+K(S(vec2(1.,-1.)))+K(S(vec2(-1.,1.)))+K(S(vec2(1.,1.)))+K(S(vec2(0.)))*2.; o=vec4(s.rgb/s.w,1.); }
          else { vec3 c=S(vec2(0.))*.25; for(int i=0;i<4;i++){ vec2 d=vec2(i&1,i>>1)*2.-1.; c+=S(d*.75)*.125+S(vec2(d.x*(i<2?1.5:0.),d.y*(i<2?0.:1.5)))*.0625; } o=vec4(c,1.); } }`, { za: v4(), a: null, px: v2(), u: 0 });
      this.mU = m('uniform sampler2D a,b; uniform vec2 px; void main(){ vec3 c=textureLod(b,v,0.).rgb*4.; for(int i=0;i<4;i++){ vec2 d=vec2(i&1,i>>1)*2.-1.; c+=textureLod(b,v+d*px,0.).rgb+textureLod(b,v+vec2(d.x*(i<2?1.4:0.),d.y*(i<2?0.:1.4))*px,0.).rgb*2.; } o=vec4(textureLod(a,v,0.).rgb+c/16.,1.); }', { a: null, b: null, px: v2() });
      // Los rayos van en chico y con arranque escalonado en cuadros de 4×4; el promedio de ese mismo cuadro borra la trama por completo
      this.mS2 = m('uniform sampler2D a; uniform vec2 px; void main(){ o=vec4(vec3(.25*(textureLod(a,v+px*vec2(-1.5,-1.5),0.).r+textureLod(a,v+px*vec2(.5,-1.5),0.).r+textureLod(a,v+px*vec2(-1.5,.5),0.).r+textureLod(a,v+px*.5,0.).r)),1.); }', { a: null, px: new THREE.Vector2() });
      this.mS = m('uniform vec4 za; vec2 Zq(vec2 u){ return min(u*za.xy,za.zw); } uniform sampler2D a; uniform vec3 sol; void main(){ vec2 d=(sol.xy-v)*.045; ivec2 q=ivec2(gl_FragCoord.xy)&3; float g=(float((q.x*7+q.y*4)&15)+.5)/16.; vec2 u=v+d*g; float s=0.,w=1.; for(int i=0;i<18;i++){ vec4 c=textureLod(a,Zq(clamp(u,.001,.999)),0.); s+=step(900.,c.a)*w*min(dot(c.rgb,vec3(.4)),2.); w*=.94; u+=d; } o=vec4(vec3(s*.055),1.); }', { za: v4(), a: null, sol: new THREE.Vector3() });
      // Luminancia media en un pixel que recuerda al anterior: el ojo tarda en acostumbrarse al salir de un cuarto oscuro
      this.mE = m('uniform sampler2D a,b; uniform vec2 k; void main(){ float s=0.,w=0.; for(int j=0;j<5;j++)for(int i=0;i<7;i++){ vec2 u=vec2(float(i)+.5,float(j)+.5)/vec2(7.,5.); float q=1.-.55*length(u-.5); s+=log2(max(dot(textureLod(a,u,0.).rgb,vec3(.2126,.7152,.0722)),1e-3))*q; w+=q; } float l=s/w, p=textureLod(b,vec2(.5),0.).r; o=vec4(k.y>.5?l:mix(p,l,k.x),0.,0.,1.); }', { a: null, b: null, k: v2() });
      // Capa desenfocada del arma: sólo lo que queda pegado al ojo, con su propia máscara
      this.mN = m('uniform vec4 za; vec2 Zq(vec2 u){ return min(u*za.xy,za.zw); } uniform sampler2D a; uniform vec2 px; uniform vec3 k; vec4 S(vec2 d){ vec4 c=textureLod(a,Zq(v+d*px),0.); float w=smoothstep(k.y,k.x,c.a)*step(.001,c.a); return vec4(min(c.rgb,vec3(8.))*w,w); } void main(){ o=(S(vec2(-1.,-1.))+S(vec2(1.,-1.))+S(vec2(-1.,1.))+S(vec2(1.,1.)))*.25; }', { za: v4(), a: null, px: v2(), k: new THREE.Vector3() });
      this.mG = m('uniform sampler2D a; uniform vec2 px; void main(){ vec4 c=textureLod(a,v,0.)*.196; for(int i=1;i<5;i++){ float f=float(i), w=exp(-f*f*.16)*.176; c+=(textureLod(a,v+px*f,0.)+textureLod(a,v-px*f,0.))*w; } o=c; }', { a: null, px: v2() });
      // Destello anamórfico: una raya horizontal fina en lo que de verdad quema (sol, fogonazo, lumbre)
      this.mZ = m('uniform sampler2D a; uniform vec2 px; void main(){ vec3 c=vec3(0.); float w=0.; for(int i=-13;i<=13;i++){ float f=float(i), g=exp(-f*f*.024); vec3 q=textureLod(a,v+vec2(f*px.x*1.9,0.),0.).rgb; float l=max(q.r,max(q.g,q.b)); c+=q*smoothstep(2.2,9.,l)*g; w+=g; } o=vec4(c/w,1.); }', { a: null, px: v2() });
      this.mF = m(`uniform vec4 za; vec2 Zq(vec2 u){ return min(u*za.xy,za.zw); } uniform sampler2D a,oc,bl,ra,ex,ne,es; uniform vec2 px; uniform vec4 k; uniform vec3 cs, so, me, lu; uniform vec4 z, w, on, bo;
        // Un pixel negativo o sin valor (orillas de pasto a contraluz) no debe volverse un punto blanco
        vec3 C(vec2 u){ vec3 c=textureLod(a,Zq(u),0.).rgb; c=vec3(c.r>0.?c.r:0.,c.g>0.?c.g:0.,c.b>0.?c.b:0.); return c/(1.+max(c.r,max(c.g,c.b))); }
        // Curva de película con pie suave y hombro largo (Uchimura): no aplasta negros ni quema los claros
        vec3 T(vec3 x){ const float m=.22,l0=.312,S0=.532,S1=.532,cp=-2.13675; vec3 w0=1.-smoothstep(vec3(0.),vec3(m),x), w2=step(vec3(S0),x), w1=1.-w0-w2; return m*pow(x/m,vec3(1.28))*w0+x*w1+(1.-(1.-S1)*exp(cp*(x-S0)))*w2; }
        float R(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
        void main(){ vec2 u=v; float as=px.y/px.x;
          // Aire caliente: a lo lejos, sobre el cañón y alrededor de una explosión
          if(w.x>.01){ float d=textureLod(a,Zq(v),0.).a, h=smoothstep(35.,170.,d)*smoothstep(.13,.0,abs(v.y-w.y)); if(h>.01){ float t=w.w; u.y+=(sin(v.y*620.-t*13.+sin(v.x*46.+t*2.1)*2.4)+sin(v.y*330.+v.x*90.-t*9.)*.8)*h*w.x*px.y*.85; u.x+=sin(v.y*410.-t*11.+v.x*30.)*h*w.x*px.x*.34; } }
          if(bo.z>.01){ vec2 q=(v-bo.xy)*vec2(as,1.); float h=smoothstep(.075,.0,abs(q.x+.02*sin(v.y*40.-w.w*6.)))*smoothstep(-.02,.03,q.y)*smoothstep(.30,.04,q.y)*bo.z; if(h>.01){ u.x+=sin(v.y*170.-w.w*21.+v.x*60.)*h*px.x*4.; u.y+=sin(v.y*120.-w.w*17.)*h*px.y*3.; } }
          if(on.w>.01){ vec2 q=(v-on.xy)*vec2(as,1.); float r=length(q)+1e-4, h=exp(-pow((r-on.z)*22.,2.))*on.w; u-=q/r/vec2(as,1.)*h*.016; }
          vec3 c=C(u), n=C(u+vec2(0.,px.y)), s=C(u-vec2(0.,px.y)), e=C(u+vec2(px.x,0.)), o1=C(u-vec2(px.x,0.)); vec3 mi=min(c,min(min(n,s),min(e,o1))), ma=max(c,max(max(n,s),max(e,o1)));
          c=clamp(c+(c*4.-n-s-e-o1)*k.x,mi*.92,min(ma*1.06,vec3(.996))); if(w.z>.01){ vec2 q=(v-.5)*w.z*.012; c.r=C(u+q).r; c.b=C(u-q).b; } c/=max(1.-max(c.r,max(c.g,c.b)),.003);
          float A=k.y>.5?textureLod(oc,u,0.).r:1.; A=mix(A,1.,.35*smoothstep(1.2,4.,dot(c,vec3(.33)))); c*=mix(vec3(1.),pow(vec3(A),vec3(1.,1.1,1.18)),.92);
          if(k.w>.01){ vec4 q=textureLod(ne,v,0.); c=mix(c,q.rgb/max(q.a,.002),smoothstep(.03,.62,q.a)*k.w); }
          vec3 b=textureLod(bl,v,0.).rgb*.2; c=mix(c,b,z.x)+b*z.x*.35+textureLod(ra,v,0.).r*cs+textureLod(es,v,0.).rgb*vec3(1.,.72,.50)*z.w;
          float la=exp2(textureLod(ex,vec2(.5),0.).r); c*=k.z*clamp(pow(.20/max(la,.004),.42),.62,1.55);
          c*=lu; float l=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(l),c,me.x),0.); c=.18*pow(c/.18,vec3(me.y));
          vec3 t=T(c); float pk=max(c.r,max(c.g,c.b)), tp=T(vec3(pk)).r; vec3 hu=c/max(pk,1e-4)*tp; hu=mix(hu,vec3(tp),1.-1./(1.+pk*.10)); c=mix(t,hu,.74*(1.-.50*smoothstep(1.6,6.,pk)));
          l=dot(c,vec3(.2126,.7152,.0722)); c+=so*(1.-smoothstep(0.,.42,l));
          vec2 q=(v-.5)*vec2(1.,.86); float vi=1./(1.+dot(q,q)*z.y); c*=vi*vi; c=mix(1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,c*12.92,vec3(lessThan(c,vec3(.0031308))));
          float r=R(gl_FragCoord.xy+me.z*61.7)+R(gl_FragCoord.xy+me.z*17.3+5.)-1.; o=vec4(c+r*z.z*(1.-.62*l),1.); }`,
        { za: v4(), a: null, oc: null, bl: null, ra: null, ex: null, ne: null, es: null, px: v2(), k: v4(), cs: new THREE.Vector3(), so: new THREE.Vector3(), me: new THREE.Vector3(), lu: new THREE.Vector3(), z: new THREE.Vector4(.13, .62, .020, .22), w: v4(), on: v4(), bo: v4() });
      this.on = true; this.talla(64, 32); this.marco(64, 32); const e0 = gl.getError(); R.setRenderTarget(this.A); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; R.setRenderTarget(this.O); const ok2 = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; R.setRenderTarget(null); this.on = ok && ok2 && (!gl.getError() || e0);
    } catch (e) { console.warn('imagen directa: ' + e.message); this.on = false; }
  },
  // La memoria se aparta por tamaños (W×H); la imagen usa un tramo (w×h) que cambia sin volver a apartar nada
  talla(w, h) {
    if (w === this.W && h === this.H) return; this.W = w; this.H = h; this.A.setSize(w, h); G.render.properties.get(this.A).__ignoreDepthValues = true; const d = n => [Math.max(2, Math.ceil(w / n)), Math.max(2, Math.ceil(h / n))];
    this.O.setSize(...d(2)); this.O2.setSize(...d(2)); this.B.forEach((b, i) => b.setSize(...d(4 << i))); this.U.forEach((b, i) => b.setSize(...d(4 << i))); this.S.setSize(...d(6)); this.S2.setSize(...d(6)); this.Z.setSize(Math.max(2, Math.ceil(w / 8)), Math.max(2, Math.ceil(h / 8))); this.F.forEach(b => b.setSize(...d(4)));
  },
  marco(w, h) { this.w = w = Math.min(w, this.W); this.h = h = Math.min(h, this.H); const A = this.A; A.viewport.set(0, 0, w, h); A.scissor.set(0, 0, w, h); this.za = [w / this.W, h / this.H, (w - .5) / this.W, (h - .5) / this.H]; },
  pase(m, rt, o) { const u = m.uniforms; for (const k in o) { const q = o[k]; Array.isArray(q) ? u[k].value.set(...q) : u[k].value = q; } this.q.material = m; G.render.setRenderTarget(rt); G.render.render(this.esc, this.cam); },
  _s: new THREE.Vector3(), _d: new THREE.Vector3(),
  pinta(manos, dt = .016) {
    const R = G.render, A = this.A, c = G.camara; R.setRenderTarget(A); R.clear(); this.salta = manos && this.ms > 0; R.render(G.escena, c); this.salta = false; if (manos) Manos.dibujar();
    const w = this.w, h = this.h, za = this.za, t = A.texture, ta = Math.tan(c.fov * Math.PI / 360), ao = Ritmo.oclusion(), sh = this.O.width, sv = this.O.height;
    if (ao) { this.pase(this.mO, this.O, { za, a: t, px: [1 / sh, 1 / sv], pr: [ta * c.aspect, ta, .75, sv * .5 / ta] }); this.pase(this.mO2, this.O2, { a: this.O.texture, px: [1 / sh, 1 / sv] }); }
    const gr = Cielo.g, ade = P.dentro && !P.auto; this.den = mez(this.den ?? 0, ade ? 1 : 0, 1 - Math.exp(-dt * 2.2)); this.expo = gr.ex * mez(1, 1.42, this.den) * 1.42;
    const B = this.B, U = this.U, nb = B.length; for (let i = 0; i < nb; i++) { const f = i ? B[i - 1] : A; this.pase(this.mB, B[i], { za: i ? _za1 : za, a: f.texture, px: i ? [1 / f.width, 1 / f.height] : [1.5 / w, 1.5 / h], u: i ? 0 : .35 }); }
    for (let i = nb - 2; i >= 0; i--) { const b = i === nb - 2 ? B[nb - 1] : U[i + 1]; this.pase(this.mU, U[i], { a: B[i].texture, b: b.texture, px: [1 / b.width, 1 / b.height] }); }
    { const E = this.E; E.reverse(); this.pase(this.mE, E[0], { a: B[3].texture, b: E[1].texture, k: [1 - Math.exp(-dt * 1.9), this.ya ? 0 : 1] }); this.ya = 1; }
    this.pase(this.mZ, this.Z, { a: B[1].texture, px: [1 / B[1].width, 1 / B[1].height] });
    // Enfoque: al apuntar, la parte del arma pegada al ojo se va de foco; la mira de enfrente y el mundo quedan nítidos
    const en = manos && Ritmo.modo !== 2 ? this.enf : 0; if (en > .01) { const F = this.F; this.pase(this.mN, F[0], { za, a: t, px: [1 / w, 1 / h], k: [this.fz0 || .16, this.fz1 || .30, 0] }); for (const q of [1.15, 2.1]) { this.pase(this.mG, F[1], { a: F[0].texture, px: [q / F[0].width, 0] }); this.pase(this.mG, F[0], { a: F[1].texture, px: [0, q / F[0].height] }); } }
    // Rayos: sólo si el disco solar queda cerca del cuadro
    const S = Cielo.u.sol.value, d = this._d.set(0, 0, -1).applyQuaternion(c.quaternion).dot(S), s = this._s.copy(S).multiplyScalar(900).add(c.position).project(c); let f = d > .2 ? suave(1.7, .75, Math.hypot(s.x, s.y)) * suave(.2, .5, d) * lim(1 - Cielo.noche * 1.4, 0, 1) * (P.dentro ? .5 : 1) * lim(G.sol.intensity / 1.5, 0, 1) : 0; this.ra = f; if (f > .01) this.pase(this.mS, this.S, { za, a: t, sol: [s.x * .5 + .5, s.y * .5 + .5, 0] }), this.pase(this.mS2, this.S2, { a: this.S.texture, px: [1 / this.S.width, 1 / this.S.height] });
    const q = Cielo.u.csol.value, g = f > .01 ? f * .62 : 0, u = this.mF.uniforms; u.cs.value.set(q.r * g, q.g * g, q.b * g);
    // En el cuarto, las sombras se van al verde azulado y las luces al ámbar
    const D = this.den; u.so.value.set(mez(gr.so[0], .000, D), mez(gr.so[1], .006, D), mez(gr.so[2], .009, D)); u.lu.value.set(mez(gr.lu[0], 1.08, D), mez(gr.lu[1], 1.00, D), mez(gr.lu[2], .88, D)); u.me.value.set(mez(gr.sa, 1.04, D), mez(gr.k, 1.10, D), (J.t * 60 | 0) % 97 / 97);
    const hy = this._s.set(c.position.x - c.matrixWorld.elements[8] * 400, c.position.y, c.position.z - c.matrixWorld.elements[10] * 400).project(c).y * .5 + .5; u.w.value.set(this.calor, hy, this.gol, J.t % 600);
    { const o = this.onda; if (o) { o.t += dt; const k = o.t / o.V, a = this._d.set(o.x, o.y, o.z).project(c), fr = a.z < 1 && k < 1; if (k >= 1) this.onda = null; u.on.value.set(a.x * .5 + .5, a.y * .5 + .5, fr ? .04 + k * o.r : 0, fr ? (1 - k) * o.f : 0); } else u.on.value.w = 0; }
    u.bo.value.set(this.boca[0], this.boca[1], this.boca[2], 0);
    this.pase(this.mF, null, { za, a: t, oc: this.O2.texture, bl: U[0].texture, ra: this.S2.texture, ex: this.E[0].texture, ne: this.F[0].texture, es: this.Z.texture, px: [1 / w, 1 / h], k: [.15, ao ? 1 : 0, this.expo, en] });
  }
};
