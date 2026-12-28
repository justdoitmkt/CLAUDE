'use strict';
// ───────── Modo rendimiento: el mismo juego en equipos modestos, a 30 cuadros parejos ─────────
// Se decide antes de armar la gráfica y vale para toda la sesión: cambiarlo guarda la partida y reabre el juego.
// Sólo cambia cómo se dibuja. Enemigos, botín, cadáveres, misiones y partidas son idénticos.
const Rap = {
  nom: '', solo: false, PX: 4e5, den: 0,
  // Tarjetas gráficas que no sostienen el dibujo normal
  FLOJA: /Adreno[^\d]*(3\d\d|4\d\d|50\d|51\d|60\d|61\d|702)\b|Mali-(4\d\d|T\d+|G31|G51|G52|G57 MC[12]\b)|PowerVR|IMG B|Videocore|Tegra/i,
  gpu() { try { const c = document.createElement('canvas'), g = c.getContext('webgl2') || c.getContext('webgl'); if (!g) return ''; const e = g.getExtension('WEBGL_debug_renderer_info'), n = String(g.getParameter(e ? 37446 : g.RENDERER) || ''); const l = g.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); return n; } catch (e) { return ''; } },
  decide(op) { this.nom = this.gpu(); if (!op.imgE && !(op.img | 0) && this.FLOJA.test(this.nom)) { op.img = 3; this.solo = true; } if ((op.img | 0) === 3) this.enciende(); },
  // Cambiar de modo desde la pausa o el menú: se guarda y se vuelve a abrir
  cambia(n) { J.op.img = n; J.op.imgE = 1; J.guardaOp(); if (Eq.on) { UI.aviso('El cambio de imagen se aplica al volver a abrir el juego', 3); return; } if (!J.menu) J.guardaSusp(); setTimeout(() => location.reload(), 350); },

  // Si el ajuste automático ya bajó todo lo que podía y sigue atorado, se ofrece una sola vez
  tL: 0, vigila(ms) {
    if (G.rap || J.op.imgE || this.ofr || Ritmo.modo || J.pausa || J.cine || Mec.act || Eq.on) return; const mal = Ritmo.fps < 26; this.tL = mal ? this.tL + ms : Math.max(0, this.tL - ms * 2); if (this.tL < 9000 || Ent.hostiles > 0 || Radio.act) return; this.ofr = 1;
    UI.decide('ESTE EQUIPO VA FORZADO', 'El modo rendimiento simplifica la imagen para que el juego corra parejo. Se guarda tu partida y se vuelve a abrir.', [['ENCENDER MODO RENDIMIENTO', () => this.cambia(3)], ['SEGUIR ASÍ', () => { J.op.imgE = 1; J.guardaOp(); }]]);
  },

  enciende() {
    G.rap = true; RADS = 3; Ritmo.base = 1000 / 30; Ritmo.techo = 1.35; Ritmo.e = .9; Hierba.R = 2; Hierba.u.al.value = 18; Sombras.TOPE = 26000;
    const ch = CH3.shadowmap_pars_fragment, a = ch.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = ch.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )');
    // Sombra: cuatro muestras con peso en vez de dieciséis
    if (a > 0 && b > a) CH3.shadowmap_pars_fragment = ch.slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
    vec2 ts = 1. / shadowMapSize, ut = shadowCoord.xy * shadowMapSize - .5, ff = fract(ut), b0 = (floor(ut) + .5) * ts; float cz = shadowCoord.z;
    shadow = mix(mix(texture2DCompare(shadowMap, b0, cz), texture2DCompare(shadowMap, b0 + vec2(ts.x, 0.), cz), ff.x), mix(texture2DCompare(shadowMap, b0 + vec2(0., ts.y), cz), texture2DCompare(shadowMap, b0 + ts, cz), ff.x), ff.y);
    vec2 bo = abs(shadowCoord.xy - .5) * 2.; shadow = mix(shadow, 1., smoothstep(.86, 1., max(bo.x, bo.y)));
    ` + ch.slice(b);
    CH3.fog_fragment = `#ifdef USE_FOG
  { float bd = length(vBru), bs = max(dot(vBru, fogNear.xyz) / max(bd, .001), 0.), ve = exp(-(bd * fogNear.w) * (.35 + bd * fogNear.w * .65) - bd * fogFar[0].w * .8); bs *= bs;
    gl_FragColor.rgb = gl_FragColor.rgb * ve + (mix(fogFar[2].rgb, fogColor, 1. - ve * ve) + fogFar[0].rgb * bs * bs * .2) * (1. - ve); }
#endif`;
    // Tres lámparas y la linterna en un solo tramo que de día no cuesta
    let lu = CH3.lights_fragment_begin; const i = lu.indexOf('#ifdef USE_FOG\n\t\tif (fogFar[1].z > .01)'), j = lu.indexOf('#endif', i); if (i > 0) lu = lu.slice(0, i) + lu.slice(j + 6);
    lu = lu.replace(`i < ${N_LAMP}; i ++) { if (i >= nl) break;`, 'i < 3; i ++) { if (i >= nl) break;').replace('\t#endif\n#if ( NUM_RECT_AREA_LIGHTS > 0 )', `
	if (fogFar[18].w > .1) { vec3 lv = fogFar[18].xyz - cameraPosition - vBru; float dl = max(length(lv), .1), co = dot(lv, fogFar[19].xyz) / -dl; if (co > .868) { directLight.color = vec3(1., .87, .63) * fogFar[18].w * smoothstep(.868, .973, co) * max(0., 1. - dl / 46.) / (dl * .8 + 2.4); directLight.direction = normalize((viewMatrix * vec4(lv, 0.)).xyz); directLight.visible = true;
		RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); } }
	#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 )`); CH3.lights_fragment_begin = lu;
  },
  // Linterna, fogonazo y lámpara del cuarto viajan junto con las lámparas del mundo
  luces() { const L = G.linterna, F = G.fogonazo, C_ = G.lampara; if (F.intensity > .5) Aire.lamp(F.position.x, F.position.y, F.position.z, 16, F.color.r * F.intensity * .5, F.color.g * F.intensity * .5, F.color.b * F.intensity * .5, 0); if (C_.intensity > .2) Aire.lamp(C_.position.x, C_.position.y, C_.position.z, 13, C_.color.r * C_.intensity * .6, C_.color.g * C_.intensity * .6, C_.color.b * C_.intensity * .6, 0);
    const d = _rv.copy(L.target.position).sub(L.position).normalize(); AIRE[72] = L.position.x; AIRE[73] = L.position.y; AIRE[74] = L.position.z; AIRE[75] = L.intensity; AIRE[76] = d.x; AIRE[77] = d.y; AIRE[78] = d.z; },
  // Bordes suaves: cuestan poco en estas tarjetas. Si en la sesión pasada ni bajando la imagen alcanzó, se apagan
  suave() { try { return !!G.rap && localStorage.getItem('salitre_aa') !== '0'; } catch (e) { return false; } },
  expo(dt) { const g = Cielo.g, ade = P.dentro && !P.auto; this.den = mez(this.den, ade ? 1 : 0, 1 - Math.exp(-dt * 2.2)); G.render.toneMappingExposure = g.ex * mez(1.24, 1.85, this.den); },
  dibuja(manos, dt) { const R = G.render; this.expo(dt); CieloR.paso(); R.setRenderTarget(null); R.clear(); R.render(G.escena, G.camara); if (manos) Manos.dibujar(); },
  // Texturas a la mitad: se leen más rápido y ocupan la cuarta parte
  chica(im, tope = 512) { const w = im.width, h = im.height, m = Math.max(w, h); if (m <= tope) return im; const k = Math.max(tope / m, .5), c = document.createElement('canvas'); c.width = Math.max(1, w * k | 0); c.height = Math.max(1, h * k | 0); const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(im, 0, 0, c.width, c.height); return c; },
  // Superficies del mundo con una lectura de textura (dos donde se mezclan) y la variación del desierto por vértice
  capas(o) {
    const m = new THREE.MeshLambertMaterial(Object.assign({ vertexColors: true }, o)); m.onBeforeCompile = s => {
      s.uniforms.tapiz = { value: G.tapiz };
      s.vertexShader = 'attribute vec4 capa;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\nvarying vec3 vMun, vNm, vTin;\n' + RUIDO_GL + s.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
        vUvA = uv; vCapa = capa; vNm = normal; vTin = vec3(1.);
        #ifdef USE_INSTANCING
        if (capa.w > 254.5) { vUvA = uv * vec2(abs(normal.x) > .5 ? instanceMatrix[2][2] : instanceMatrix[0][0], instanceMatrix[1][1]) / vec2(8., 6.4); vCapa.w = 0.; }
        #endif`).replace('#include <project_vertex>', `#include <project_vertex>
        { vec4 wm = vec4(transformed, 1.);
        #ifdef USE_INSTANCING
        wm = instanceMatrix * wm;
        #endif
        vMun = (modelMatrix * wm).xyz; }
        if (capa.x < 3.5) { float q = vr2(vMun.xz * .05) * .6 + vr2(vMun.xz * .21 + 7.) * .4; vTin = vec3(.80 + .40 * q); if (capa.x < 1.5) { float qr = vr2(vMun.xz * .011 + 31.) * .65 + vr2(vMun.xz * .037 + 11.) * .35, qs = smoothstep(.55, .8, vr2(vMun.xz * .019 + 57.) * .7 + q * .3); vTin *= mix(mix(vec3(1.05, .86, .70), vec3(.98, .99, .95), smoothstep(.28, .66, qr)), vec3(1.12, 1.09, 1.04), qs * .55); } }`);
      s.fragmentShader = 'uniform mediump sampler2DArray tapiz;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\nvarying vec3 vMun, vNm, vTin;\n' + s.fragmentShader.replace('#include <map_fragment>', `
        float ka = floor(vCapa.x + .5), mz = vCapa.z / 255.; vec4 tx = texture(tapiz, vec3(vUvA, ka)); vec2 gx = dFdx(vUvA), gy = dFdy(vUvA);
        if (mz > .002) { float kf = floor(vCapa.y + .5); vec2 ub = vUvA; if (ka < .5) { kf = vCapa.y > 1.5 ? ${gl1(T.ROCA)} : 1.; if (kf > 1.5) { vec3 nm = abs(vNm); if (nm.y < max(nm.x, nm.z)) ub = (nm.x > nm.z ? vMun.zy : vMun.xy) * .2; } }
          vec4 tb = textureLod(tapiz, vec3(ub, kf), .25 * log2(max(dot(gx, gx) * dot(gy, gy), 1e-14)) + 8.); tx = mix(tx, tb, clamp((mz * 2. - 1. + (tb.a - tx.a) * 1.7) * 1.8 + .5, 0., 1.)); }
        diffuseColor.rgb *= tx.rgb * vTin * (.734 + .532 * tx.a);`).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * (vCapa.w / 60.);');
    }; m.customProgramCacheKey = () => 'capasR'; return m;
  },
  // Armas y brazos: luz simple con su foto. Los mapas de relieve y metal no se piden
  vista(tex) { const m = new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide }); for (const k of ['normalMap', 'roughnessMap', 'metalnessMap']) Object.defineProperty(m, k, { get: () => null, set() { }, configurable: true });
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = diffuseColor.rgb * .94 + .006;').replace('#include <opaque_fragment>', '{ vec3 vv = normalize(vViewPosition); float fr = 1. - saturate(dot(vv, normal)); float hh = saturate(dot(normal, normalize(vv + directionalLights[0].direction))), h4 = hh * hh; h4 *= h4; h4 *= h4; outgoingLight += (hemisphereLights[0].skyColor * (.02 + .22 * fr * fr * fr) + directionalLights[0].color * h4 * h4 * .10 + directionalLights[0].color * h4 * .035) * (.35 + diffuseColor.g) * RECIPROCAL_PI; }\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'arteR'; return m; }
};
const _rv = new THREE.Vector3();

// ───────── Cielo pintado: el mismo cielo, dibujado a pedacitos en una imagen que luego sólo se lee ─────────
const CieloR = {
  W: 1536, H: 256, i: 0, N: 48,
  init(cuerpo, u) {
    const mk = () => { const t = new THREE.WebGLRenderTarget(this.W, this.H, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false }); t.texture.wrapS = THREE.RepeatWrapping; return t; }; this.a = mk(); this.b = mk(); this.u = u;
    // La altura se reparte con más detalle cerca del horizonte, donde están los cerros
    const frag = cuerpo.replace('varying vec3 d;', 'varying vec2 d;').replace('vec3 v=normalize(d);', 'float ph=d.x*6.2831853, sy=d.y*d.y*1.08-.08; vec3 v=vec3(cos(ph)*sqrt(max(0.,1.-sy*sy)),sy,sin(ph)*sqrt(max(0.,1.-sy*sy)));').replace('c+=csol*(pow(s,900.)*mix(1.6,.16,noche)+pow(s,160.)*mix(.35,.07,noche));', '').replace(/c\+=csol\*disco\*[^;]*;/, '').replace('#include <tonemapping_fragment>', '').replace('#include <colorspace_fragment>', '');
    this.esc = new THREE.Scene(); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
    this.q = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 d; void main(){ d=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: frag })); this.q.frustumCulled = false; this.esc.add(this.q);
    this.ut = { value: this.a.texture };
    return new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: Object.assign({ tc: this.ut }, u), vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z=gl_Position.w; }',
      fragmentShader: `uniform sampler2D tc; uniform vec3 sol,csol; uniform float noche; varying vec3 d; void main(){ vec3 v=normalize(d); float s=max(dot(v,sol),0.); vec2 u=vec2(atan(v.z,v.x)*.15915494,sqrt(clamp((v.y+.08)/1.08,0.,1.)));
        vec3 c=textureLod(tc,u,0.).rgb+csol*(pow(s,700.)*mix(1.8,.22,noche)+smoothstep(.99955,.99980,s)*mix(30.,1.2,noche))*step(.03,v.y); gl_FragColor=vec4(c,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
  },
  // Un gajo por cuadro; al completar la vuelta se cambia por la imagen nueva
  gajo(i, n) { const R = G.render, b = this.b, x = Math.floor(this.W * i / n), w = Math.ceil(this.W * (i + 1) / n) - x; b.scissorTest = true; b.scissor.set(x, 0, w, this.H); b.viewport.set(0, 0, this.W, this.H); R.setRenderTarget(b); R.render(this.esc, this.cam); },
  paso() {
    if (!this.a) return; const h = J.hora, sal = this.h === undefined || Math.abs(h - this.h) > .35; if (sal) { this.h = h; this.gajo(0, 1); this.fin(); return; }
    if (this.des > 0) { this.des--; return; } this.gajo(this.i++, this.N); if (this.i >= this.N) { this.h = h; this.fin(); }
  },
  fin() { const t = this.a; this.a = this.b; this.b = t; this.ut.value = this.a.texture; this.i = 0; this.des = 30; }
};

// ───────── Sombra redonda bajo personas y animales: la sombra guardada sólo trae lo que no se mueve ─────────
const Redonda = {
  N: 40, init() {
    const S = 64, c = document.createElement('canvas'); c.width = c.height = S; const x = c.getContext('2d'), g = x.createRadialGradient(S / 2, S / 2, 2, S / 2, S / 2, S / 2); g.addColorStop(0, 'rgba(0,0,0,.62)'); g.addColorStop(.55, 'rgba(0,0,0,.36)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, 0, S, S);
    const q = new THREE.PlaneGeometry(1, 1); q.rotateX(-Math.PI / 2); this.m = new THREE.InstancedMesh(q, mezclaT(new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })), this.N); this.m.frustumCulled = false; this.m.renderOrder = 1; this.m.count = 0; G.escena.add(this.m);
  },
  paso() {
    let n = 0; const A = this.m.instanceMatrix.array, pon = (x, y, z, r) => { if (n >= this.N) return; const o = n++ * 16; A.fill(0, o, o + 16); A[o] = A[o + 10] = r; A[o + 5] = 1; A[o + 12] = x; A[o + 13] = y + .035; A[o + 14] = z; A[o + 15] = 1; };
    for (const e of Ent.l) if (e.d < 45 && !(e.vy < -1)) pon(e.x, e.y, e.z, e.t.r * 2.6 + .35); if (Eq.on) for (const j of Eq.j.values()) if (j.x !== undefined && j.y !== undefined) pon(j.x, j.y, j.z, 1.15);
    const m = this.m; m.count = n; m.visible = n > 0; if (n) trozo(m.instanceMatrix, 0, n * 16);
  }
};
