'use strict';
// ───────── Núcleo gráfico: materiales, luz, cielo, partículas ─────────
const G = { cal: 1, relojSombra: 0 };

// ── Piezas de sombreado comunes a todos los materiales ──
const CH3 = THREE.ShaderChunk;
// La profundidad lineal viaja en el canal alfa: la usan la oclusión y los rayos de sol
CH3.opaque_fragment += '\ngl_FragColor.rgb = clamp(gl_FragColor.rgb, vec3(0.), vec3(900.));\n#ifdef OPAQUE\ngl_FragColor.a = min(1. / max(gl_FragCoord.w, 1e-5), 4000.);\n#endif\n';
// Sombra: 16 muestras con peso bilineal, borde suave y sin escalones
{ const a = CH3.shadowmap_pars_fragment.indexOf('#if defined( SHADOWMAP_TYPE_PCF )'), b = CH3.shadowmap_pars_fragment.indexOf('#elif defined( SHADOWMAP_TYPE_PCF_SOFT )');
  if (a > 0 && b > a) CH3.shadowmap_pars_fragment = CH3.shadowmap_pars_fragment.slice(0, a) + `#if defined( SHADOWMAP_TYPE_PCF )
    vec2 ts = 1. / shadowMapSize, ut = shadowCoord.xy * shadowMapSize - .5, ff = fract(ut), b0 = (floor(ut) + .5) * ts; float cz = shadowCoord.z;
    #define SCM(x, y) texture2DCompare(shadowMap, b0 + vec2(x, y) * ts, cz)
    float s0 = SCM(-1., -1.), s1 = SCM(2., -1.), s2 = SCM(-1., 2.), s3 = SCM(2., 2.), s4 = SCM(0., 0.), sq = s0 + s1 + s2 + s3 + s4;
    if (sq < .5) shadow = 0.; else if (sq > 4.5) shadow = 9.; else { vec4 wx = vec4(1. - ff.x, 1., 1., ff.x);
    shadow = (1. - ff.y) * dot(vec4(s0, SCM(0., -1.), SCM(1., -1.), s1), wx) + dot(vec4(SCM(-1., 0.), s4, SCM(1., 0.), SCM(2., 0.)), wx) + dot(vec4(SCM(-1., 1.), SCM(0., 1.), SCM(1., 1.), SCM(2., 1.)), wx) + ff.y * dot(vec4(s2, SCM(0., 2.), SCM(1., 2.), s3), wx); }
    shadow /= 9.; vec2 bo = abs(shadowCoord.xy - .5) * 2.; shadow = mix(shadow, 1., smoothstep(.86, 1., max(bo.x, bo.y)));
    ` + CH3.shadowmap_pars_fragment.slice(b); }
// Aire: bruma por distancia, polvo pegado al suelo (integral exacta por altura), azul a media distancia y sol encendido de frente.
// fogNear = dirección del sol + densidad. fogFar[] = [luz del sol, polvo bajo] [caída, base, sombra de nube, lámparas] [tinte de media distancia, -] [corrimiento de nubes] y luego 8 lámparas (posición y alcance, color)
const N_LAMP = 8, AIRE = new Float32Array((4 + N_LAMP * 2) * 4);
CH3.fog_pars_vertex = '#ifdef USE_FOG\nvarying vec3 vBru;\n#endif';
CH3.fog_vertex = '#ifdef USE_FOG\nvBru = (vec4(mvPosition.xyz, 0.) * viewMatrix).xyz;\n#endif';
CH3.fog_pars_fragment = `#ifdef USE_FOG
uniform vec3 fogColor; uniform vec4 fogNear, fogFar[${4 + N_LAMP * 2}]; varying vec3 vBru;
float nbH(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float nbN(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(nbH(i), nbH(i + vec2(1., 0.)), f.x), mix(nbH(i + vec2(0., 1.)), nbH(i + vec2(1., 1.)), f.x), f.y); }
#endif`;
CH3.fog_fragment = `#ifdef USE_FOG
  { float bd = length(vBru); vec3 br = vBru / max(bd, .001); float bs = max(dot(br, fogNear.xyz), 0.), ky = br.y * fogFar[1].x, bq = max(bd * ky, -5.);
    float bp = fogFar[0].w * exp(-clamp((cameraPosition.y - fogFar[1].y) * fogFar[1].x, -.6, 9.)) * (abs(bq) < .002 ? bd : bd * (1. - exp(-bq)) / bq);
    float od = pow(bd * fogNear.w, 1.6) * (1. - .35 * smoothstep(.02, .3, br.y)) + bp; vec3 ve = exp(-od * vec3(.88, 1., 1.16));
    vec3 ci = mix(fogFar[2].rgb, fogColor, 1. - exp(-od * 1.7)) + fogFar[0].rgb * (pow(bs, 5.) * .2 + pow(bs, 40.) * .25);
    gl_FragColor.rgb = gl_FragColor.rgb * ve + ci * (1. - ve); }
#endif`;
// Sombra de las nubes sobre el terreno y lámparas del mundo (tambos con lumbre, anuncios, fogatas) en todos los materiales
CH3.lights_fragment_begin = CH3.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight );
		directLight.color *= smoothstep( 0., .07, dot( nonPerturbedNormal, directLight.direction ) ); // el relieve no puede asomar sol en una cara que le da la espalda
		#ifdef USE_FOG
		if (fogFar[1].z > .01) { vec2 nw = cameraPosition.xz + vBru.xz; float nf = nbN(nw * .0061 + fogFar[3].xy) * .66 + nbN(nw * .0163 + fogFar[3].zw) * .34; directLight.color *= 1. - fogFar[1].z * smoothstep(.46, .62, nf); }
		#endif`).replace('#if ( NUM_RECT_AREA_LIGHTS > 0 )', `#if defined( USE_FOG ) && defined( RE_Direct )
	if (fogFar[1].w > .5) { vec3 wp = cameraPosition + vBru; int nl = int(fogFar[1].w + .5);
		for (int i = 0; i < ${N_LAMP}; i ++) { if (i >= nl) break; vec4 lp = fogFar[4 + 2 * i]; vec3 lv = lp.xyz - wp; float d2 = dot(lv, lv) / (lp.w * lp.w);
			if (d2 < 1.) { d2 = 1. - d2; directLight.color = fogFar[5 + 2 * i].rgb * d2 * d2 / (1. + dot(lv, lv) * .22); directLight.direction = normalize((viewMatrix * vec4(lv, 0.)).xyz); directLight.visible = true;
				RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); } } }
	#endif
#if ( NUM_RECT_AREA_LIGHTS > 0 )`);
// Las capas transparentes no tocan la profundidad guardada en alfa
// En las orillas suavizadas un valor interpolado se pasa de sus límites: sin tope, la transparencia sale negativa (puntos negros) o mayor que uno (rayitas blancas)
const mezclaT = (m, aditiva) => { if (m.isShaderMaterial) { const f = m.fragmentShader, i = f.lastIndexOf('}'); m.fragmentShader = f.slice(0, i) + '\ngl_FragColor=vec4(max(gl_FragColor.rgb,vec3(0.)),clamp(gl_FragColor.a,0.,1.)); }'; } m.transparent = true; m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = THREE.SrcAlphaFactor; m.blendDst = aditiva ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = THREE.OneFactor; return m; };

// Etalonado cálido y polvoso para el dibujo directo (retratos y equipos sin búfer HDR); el normal va en 21-imagen.js
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 c ) {
    c *= toneMappingExposure;
    c = clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14), 0., 1.);
    float l = dot(c, vec3(.2126,.7152,.0722));
    c = mix(vec3(l), c, .84);
    return clamp(c * mix(vec3(1.08,.96,.80), vec3(1.05,1.0,.92), smoothstep(0.,.6,l)), 0., 1.);
  }`);

function capasExtra(im) {
  const N = 256, mk = f => { const c = document.createElement('canvas'); c.width = c.height = N * 2; const x = c.getContext('2d', { willReadFrequently: true }); x.scale(2, 2); f(x); return x.getImageData(0, 0, N * 2, N * 2).data; };
  const r = Azar(42);
  const base = (x, capa, osc = 0) => { x.drawImage(im, capa % 4 * 512, (capa >> 2) * 512, 512, 512, 0, 0, N, N); if (osc) { x.fillStyle = `rgba(0,0,0,${osc})`; x.fillRect(0, 0, N, N); } };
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
    }),
    mk(x => { // 34 letreros de la tienda: cuatro flechas y el anuncio
      const fl = (a, b, g) => { x.save(); x.translate(a, b); x.rotate(g); x.beginPath(); x.moveTo(-19, -6); x.lineTo(3, -6); x.lineTo(3, -15); x.lineTo(21, 0); x.lineTo(3, 15); x.lineTo(3, 6); x.lineTo(-19, 6); x.closePath(); x.fill(); x.restore(); };
      const mug = (y, h, n) => { for (let i = 0; i < n; i++) { x.fillStyle = `rgba(${r.si(.5) ? '60,34,12' : '255,236,190'},${r() * .16})`; x.fillRect(r() * N, y + r() * h, r() * 26, r() * 2.2 + .4); } };
      x.textBaseline = 'middle'; x.textAlign = 'center';
      [[0, 0], [1, Math.PI], [2, -Math.PI / 2], [3, Math.PI / 2]].forEach(([i, g]) => { const y = i * 48, d = i === 0; x.fillStyle = '#e3ac33'; x.fillRect(0, y, N, 48); x.strokeStyle = '#3a1a0a'; x.lineWidth = 2.4; x.strokeRect(4, y + 4, N - 8, 40); x.fillStyle = '#3a1a0a'; let s = 41; do { x.font = `900 ${s}px "Arial Narrow", Arial, sans-serif`; s--; } while (x.measureText('TIENDA').width > 168); x.fillText('TIENDA', d ? 100 : 156, y + 26); fl(d ? 218 : 38, y + 24, g); mug(y, 48, 70); });
      x.fillStyle = '#8d2416'; x.fillRect(0, 192, N, 64); x.strokeStyle = '#ffd27a'; x.lineWidth = 2; x.strokeRect(4, 196, N - 8, 56); x.fillStyle = '#ffe6b0'; { let s = 46; do { x.font = `900 ${s}px "Arial Narrow", Arial, sans-serif`; s--; } while (x.measureText('TIENDA').width > 176); } x.fillText('TIENDA', 128, 219); x.font = '900 12.5px "Arial Narrow", Arial, sans-serif'; x.fillText('EZEQUIEL · COMPRO Y VENDO', 128, 243); mug(192, 64, 60);
    })
  ];
}

// Por capa: relieve, brillo, dureza del brillo
const FISICA = [[1.5, .03, 8], [1.9, .03, 8], [1.5, .2, 22], [1.2, .08, 12], [1.7, .15, 20], [2.4, .06, 10], [1.6, .1, 14], [2.2, .7, 38], [1.6, .32, 30], [1.2, .7, 70], [1.4, 0, 8], [1.7, .9, 90], [.7, .1, 16], [1.9, .08, 12], [1.7, .28, 28], [1.5, .55, 36], [3, .05, 10], [2.6, .12, 16], [2.2, .15, 18], [2.1, .05, 10], [1.2, .02, 8], [1, .9, 48], [1.3, .4, 24], [1.4, .04, 8], [1.6, .15, 20], [1.5, .28, 28], [1.4, .55, 36], [1, .2, 20], [0, .15, 20], [1.5, .2, 22], [.9, .35, 30], [.9, .35, 30], [.9, .35, 30], [.8, .08, 14], [.8, .2, 24],
  [1.5, .06, 12], [1.8, .03, 8], [1.9, .06, 12], [1.9, .08, 14], [2.2, .05, 10], [1.8, .05, 10], [2, .06, 12], [1.9, .1, 16], [1.5, .6, 60], [1.7, .08, 12], [2, .5, 34], [2.4, .1, 16], [2.4, .05, 10], [1.8, .5, 32], [1.1, .8, 80], [1.5, .8, 80],
  ...Array(14).fill([.5, .3, 30]), [1.8, .08, 14], [1.6, .08, 14]];
const gl1 = v => { const q = String(+v); return /[.e]/.test(q) ? q : q + '.'; };
// Brillo de Blinn y reflejo del cielo para materiales de luz simple. gBr = brillo, dureza
const LUZ_BRILLO = `vec2 gBr = vec2(0., 8.);
void RE_Brillo( const in IncidentLight directLight, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, const in LambertMaterial material, inout ReflectedLight reflectedLight ) {
  vec3 irr = saturate(dot(geometryNormal, directLight.direction)) * directLight.color; reflectedLight.directDiffuse += irr * BRDF_Lambert(material.diffuseColor);
  if (gBr.x > .001) { vec3 hv = normalize(directLight.direction + geometryViewDir); float fr = .05 + .95 * pow(1. - saturate(dot(geometryViewDir, hv)), 5.); reflectedLight.directSpecular += irr * gBr.x * fr * pow(saturate(dot(geometryNormal, hv)), gBr.y) * (gBr.y + 8.) * .05; }
}
#undef RE_Direct
#define RE_Direct RE_Brillo
`, LUZ_CIELO = `#if NUM_HEMI_LIGHTS > 0
  if (gBr.x > .001) { vec3 vv = normalize(vViewPosition), rr = reflect(-vv, normal); float fr = .04 + .7 * pow(1. - saturate(dot(vv, normal)), 4.); reflectedLight.indirectSpecular += mix(hemisphereLights[0].groundColor, hemisphereLights[0].skyColor, smoothstep(-.25, .5, dot(rr, hemisphereLights[0].direction))) * fr * gBr.x * RECIPROCAL_PI * 1.6; }
#endif
`, SAL_BRILLO = ['reflectedLight.indirectDiffuse + totalEmissiveRadiance;', 'reflectedLight.indirectDiffuse + reflectedLight.directSpecular + reflectedLight.indirectSpecular + totalEmissiveRadiance;'];
const RUIDO_GL = `float hr2(vec2 p){ p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float vr2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hr2(i), hr2(i + vec2(1., 0.)), f.x), mix(hr2(i + vec2(0., 1.)), hr2(i + vec2(1., 1.)), f.x), f.y); }
`;
function matCapas(o = {}) {
  if (G.rap) return Rap.capas(o);
  const m = new THREE.MeshLambertMaterial(Object.assign({ vertexColors: true }, o));
  m.onBeforeCompile = s => {
    s.uniforms.tapiz = { value: G.tapiz };
    s.vertexShader = 'attribute vec4 capa;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\nvarying vec3 vMun;\n' + s.vertexShader.replace('#include <uv_vertex>', `#include <uv_vertex>
      vUvA = uv; vCapa = capa;
      #ifdef USE_INSTANCING
      if (capa.w > 254.5) { vUvA = uv * vec2(abs(normal.x) > .5 ? instanceMatrix[2][2] : instanceMatrix[0][0], instanceMatrix[1][1]) / vec2(8., 6.4); vCapa.w = 0.; }
      #endif`).replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 wm = vec4(transformed, 1.);
      #ifdef USE_INSTANCING
      wm = instanceMatrix * wm;
      #endif
      vMun = (modelMatrix * wm).xyz; }`);
    s.fragmentShader = 'uniform mediump sampler2DArray tapiz;\nvarying vec4 vCapa;\nvarying vec2 vUvA;\nvarying vec3 vMun;\n' + `const vec3 FIS[${N_CAPAS}] = vec3[${N_CAPAS}](${FISICA.map(f => `vec3(${f.map(gl1).join(', ')})`).join(', ')});\n` + RUIDO_GL + s.fragmentShader
      .replace('#include <shadowmap_pars_fragment>', LUZ_BRILLO + '#include <shadowmap_pars_fragment>')
      .replace('#include <map_fragment>', `
        vec2 gx = dFdx(vUvA), gy = dFdy(vUvA); int ka = int(vCapa.x + .5), kn = ka; float mz = vCapa.z / 255., lej = length(vViewPosition), fk = float(ka), lo = .5 * log2(max(dot(gx, gx), dot(gy, gy)) * 262144. + 1e-9);
        vec4 tx = textureGrad(tapiz, vec3(vUvA, fk), gx, gy); float mac = 1.; vec3 tin = vec3(1.);
        if (ka < 4) { float q = vr2(vMun.xz * .05) * .6 + vr2(vMun.xz * .21 + 7.) * .4;
          if (ka < 2) { mat2 gi = mat2(.248, .186, -.186, .248); float wq = smoothstep(.3, .75, q) * .6; if (wq > .02) tx = mix(tx, textureLod(tapiz, vec3(gi * vUvA, fk), lo - 1.69), wq); }
          mac = .80 + .40 * q; if (ka < 2) { float qr = vr2(vMun.xz * .011 + 31.) * .65 + vr2(vMun.xz * .037 + 11.) * .35, qs = smoothstep(.55, .8, vr2(vMun.xz * .019 + 57.) * .7 + q * .3); tin = mix(vec3(1.05, .86, .70), vec3(.98, .99, .95), smoothstep(.28, .66, qr)); tin = mix(tin, vec3(1.12, 1.09, 1.04), qs * .55); } }
        else if (ka != 29) { float ny = abs(inverseTransformDirection(normalize(vNormal), viewMatrix).y); if (ny < .35 && lej < 90.) { float hz = vMun.x + vMun.z; float es = vr2(vec2(hz * 3.1, vMun.y * .23)) * .6 + vr2(vec2(hz * 8.3, vMun.y * .55 + 40.)) * .4, mn = vr2(vec2(hz * .21 + 9., vMun.y * .29)); mac = mix(1., (.70 + .44 * smoothstep(.18, .62, es)) * (.80 + .36 * mn), 1. - smoothstep(60., 90., lej)); tin = mix(vec3(1.04, .97, .89), vec3(1.), smoothstep(.3, .6, es)); } }
        vec2 uvF = vUvA;
        if (mz > .002 && ka > 3) { float q = vr2(vec2(vMun.x + vMun.z, vMun.y) * vec2(.62, .8) + 3.) * .62 + vr2(vec2(vMun.x + vMun.z, vMun.y) * vec2(2.3, 2.7) + 11.) * .38; mz = clamp((mz + q - 1.) * 3.4 + .30, 0., 1.); if (mz > .002) { vec4 tb = textureGrad(tapiz, vec3(vUvA * 1.7, floor(vCapa.y + .5)), gx * 1.7, gy * 1.7); float w = clamp((mz * 2. - 1. + (.5 - tx.a) * .7) * 3.2 + .5, 0., 1.); mac *= 1. - .42 * w * (1. - smoothstep(.35, 1., w)); if (w > .5) { kn = int(vCapa.y + .5); uvF = vUvA * 1.7; tb.rgb /= max(vColor.rgb, vec3(.25)) * 1.25; } else tb.rgb /= max(vColor.rgb, vec3(.25)) * 1.25; tx = mix(tx, tb, w); } }
        else if (mz > .002) { float kf = floor(vCapa.y + .5); vec4 tb;
          if (ka == 0) kf = vCapa.y > 1.5 ? ${gl1(T.ROCA)} : 1.; // el terreno sólo mezcla tierra o roca: nunca la textura que caiga en medio
          if (ka == 0 && kf > 1.5) { // roca: proyectada por los tres lados para que no se estire en la ladera
            vec3 nm = abs(inverseTransformDirection(normalize(vNormal), viewMatrix)); nm *= nm; nm *= nm; nm /= nm.x + nm.y + nm.z; vec2 ux = vMun.zy * .2, uz = vMun.xy * .2; tb = textureGrad(tapiz, vec3(vUvA, kf), gx, gy) * nm.y;
            if (nm.x > .02) tb += textureGrad(tapiz, vec3(ux, kf), dFdx(ux), dFdy(ux)) * nm.x; else tb /= 1. - nm.x; if (nm.z > .02) tb += textureGrad(tapiz, vec3(uz, kf), dFdx(uz), dFdy(uz)) * nm.z; else tb /= 1. - nm.z;
            uvF = nm.y > max(nm.x, nm.z) ? vUvA : nm.x > nm.z ? ux : uz;
          } else tb = textureGrad(tapiz, vec3(vUvA, kf), gx, gy);
          float w = clamp((mz * 2. - 1. + (tb.a - tx.a) * 1.7) * 1.8 + .5, 0., 1.); if (w > .5) kn = int(kf); else uvF = vUvA; tx = mix(tx, tb, w); }
        gx = dFdx(uvF); gy = dFdy(uvF); if (dot(gx, gx) + dot(gy, gy) > .2) { uvF = vUvA; gx = dFdx(vUvA); gy = dFdy(vUvA); }
        fk = float(kn); vec3 fis = FIS[kn]; if (lej < 18.) tx.rgb *= 1. + (textureLod(tapiz, vec3(uvF * 6.7, 3.), lo + 2.74).a - .5) * .7 * (1. - lej / 18.) * min(1., fis.x);
        diffuseColor.rgb *= tx.rgb * tin * mac * mix(1., .62 + .76 * tx.a, .7); gBr = vec2(fis.y * (.55 + .9 * tx.a), fis.z);`)
      .replace('#include <normal_fragment_maps>', `
        if (lej < 40. && fis.x > .01) { const float e = 1. / 512.; float ln = max(lo - .6, 0.); vec2 dh = vec2(textureLod(tapiz, vec3(uvF + vec2(e, 0.), fk), ln).a, textureLod(tapiz, vec3(uvF + vec2(0., e), fk), ln).a) - textureLod(tapiz, vec3(uvF, fk), ln).a;
          vec3 q0 = -dFdx(vViewPosition), q1 = -dFdy(vViewPosition), a1 = cross(q1, normal), a0 = cross(normal, q0), tT = a1 * gx.x + a0 * gy.x, tB = a1 * gx.y + a0 * gy.y; float dt = max(dot(tT, tT), dot(tB, tB));
          if (dt > 0.) normal = normalize(normal - (tT * dh.x + tB * dh.y) * inversesqrt(dt) * fis.x * faceDirection * mix(.55, 1.5, smoothstep(.7, 4.5, lej)) * (1. - smoothstep(16., 40., lej))); }`)
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += diffuseColor.rgb * (vCapa.w / 60.);')
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + LUZ_CIELO).replace(...SAL_BRILLO);
  };
  m.customProgramCacheKey = () => 'capas5';
  return m;
}
// Modelos con foto (personas, autos, animales): relieve sacado de la propia textura, brillo y contraluz
function lucir(m, bri = .25, dur = 18, rel = 1, previo) {
  if (G.rap) { if (previo) m.onBeforeCompile = s => { previo(s); if (s.fragmentShader.includes('gBr')) s.fragmentShader = 'vec2 gBr = vec2(0.);\n' + s.fragmentShader; }; const k = 'luzR' + (previo ? previo.k || previo.toString().length : ''); m.customProgramCacheKey = () => k; return m; }
  m.onBeforeCompile = s => {
    if (previo) previo(s); s.fragmentShader = s.fragmentShader.replace('#include <shadowmap_pars_fragment>', LUZ_BRILLO + '#include <shadowmap_pars_fragment>')
      .replace('#include <map_fragment>', `#include <map_fragment>
        float lM = dot(sampledDiffuseColor.rgb, vec3(.3, .6, .1)); gBr = vec2(${gl1(bri)} * (.35 + 1.5 * lM), ${gl1(dur)});`)
      .replace('#include <normal_fragment_maps>', `
        { float lej = length(vViewPosition); if (lej < 22.) { vec2 gx = dFdx(vMapUv), gy = dFdy(vMapUv); vec2 tz = 1. / vec2(textureSize(map, 0)); vec3 kl = vec3(.3, .6, .1);
          vec2 dh = vec2(dot(textureGrad(map, vMapUv + vec2(tz.x, 0.), gx, gy).rgb, kl), dot(textureGrad(map, vMapUv + vec2(0., tz.y), gx, gy).rgb, kl)) - lM;
          vec3 q0 = -dFdx(vViewPosition), q1 = -dFdy(vViewPosition), a1 = cross(q1, normal), a0 = cross(normal, q0), tT = a1 * gx.x + a0 * gy.x, tB = a1 * gx.y + a0 * gy.y; float dt = max(dot(tT, tT), dot(tB, tB));
          if (dt > 0.) normal = normalize(normal - (tT * dh.x + tB * dh.y) * inversesqrt(dt) * ${gl1(rel * 3.2)} * faceDirection * (1. - lej / 22.)); } }`)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + LUZ_CIELO).replace(...SAL_BRILLO);
  };
  const k = 'luz' + bri + '_' + dur + '_' + rel + (previo ? previo.k || previo.toString().length : ''); m.customProgramCacheKey = () => k; return m;
}

// Constructor de mallas con atributos compactos
class Malla {
  constructor(max = 90000) {
    this.max = max; this.P = new Float32Array(max * 3); this.N = new Int8Array(max * 4); this.C = new Uint8Array(max * 4); this.U = new Float32Array(max * 2); this.K = new Uint8Array(max * 4);
    this.I = new Uint32Array(max * 1.5 | 0); this.v = 0; this.i = 0;
  }
  cero() { this.v = this.i = 0; this.bl = []; return this; }
  blando(i0) { if (this.i > i0) this.bl.push(i0, this.i); } // plantas y cables: se ven, pero no estorban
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
    for (let i = 0; i < lados; i++) { const p = s0 + i * 2; this.tri(p, p + 2, p + 1); this.tri(p + 1, p + 2, p + 3); }
    if (tapa === 'hueco') { const o = this.v - s0; for (let i = 0; i < o; i++) { const q = s0 + i, n = q * 4; this.ver(this.P[q * 3], this.P[q * 3 + 1], this.P[q * 3 + 2], -this.N[n] / 127, -this.N[n + 1] / 127, -this.N[n + 2] / 127, this.U[q * 2], this.U[q * 2 + 1], k, col[0] * .5, col[1] * .5, col[2] * .5); } for (let i = 0; i < lados; i++) { const p = s0 + o + i * 2; this.tri(p, p + 1, p + 2); this.tri(p + 1, p + 3, p + 2); } }
    else if (tapa && r1 > .01) { const h = r1 * (tapa === true ? (k === T.BLANCO || k === T.LONA ? .35 : .03) : tapa), m = this.ver(b[0] + dx * h, b[1] + dy * h, b[2] + dz * h, dx, dy, dz, .5, .5, k, col[0], col[1], col[2]); for (let i = 0; i < lados; i++) { const p = s0 + i * 2 + 1; this.tri(p, p + 2, m); } }
  }
  geo() { return deUna(this.geoPor()); }
  *geoPor() {
    if (!this.i) return null;
    const g = new THREE.BufferGeometry(), n = this.v;
    g.setAttribute('position', new THREE.BufferAttribute(this.P.slice(0, n * 3), 3));
    yield; g.setAttribute('normal', new THREE.BufferAttribute(this.N.slice(0, n * 4), 4, true));
    g.setAttribute('color', new THREE.BufferAttribute(this.C.slice(0, n * 4), 4, true));
    yield; g.setAttribute('uv', new THREE.BufferAttribute(this.U.slice(0, n * 2), 2));
    g.setAttribute('capa', new THREE.BufferAttribute(this.K.slice(0, n * 4), 4));
    yield; let I; if (n > 65535) I = this.I.slice(0, this.i); else { I = new Uint16Array(this.i); for (let i = 0; i < this.i; i++) I[i] = this.I[i]; } g.setIndex(new THREE.BufferAttribute(I, 1));
    yield; g.computeBoundingSphere(); return g;
  }
}

// Manda a la tarjeta sólo un tramo del búfer
function trozo(a, o, n) { a.clearUpdateRanges(); if (n > 0) { a.addUpdateRange(o, n); a.needsUpdate = true; } }
// Igual, pero junta varios tramos del mismo cuadro
function suma(a, o, n) { if (a.updateRanges.length > 24) a.clearUpdateRanges(), a.addUpdateRange(0, a.array.length); else a.addUpdateRange(o, n); a.needsUpdate = true; }
// ¿Cambió algo en los primeros n valores? Deja la copia al día
function difiere(a, b, n) { let i = 0; while (i < n && a[i] === b[i]) i++; if (i === n) return false; for (; i < n; i++) b[i] = a[i]; return true; }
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
  // Sólo se manda a la tarjeta lo que cambió desde el cuadro anterior. `ver` sube cuando algo se movió (lo usan las sombras)
  fin() {
    const n = this.c, M = this.m.instanceMatrix, C = this.m.instanceColor, K = this.k; if (!this.pM) { this.pM = new Float32Array(M.array.length); this.pC = new Float32Array(C.array.length); this.pK = new Uint8Array(K.array.length); this.ver = 0; this.quieta = 0; }
    const m = difiere(M.array, this.pM, n * 16) || n !== this.m.count; if (m) { this.ver++; this.quieta = 0; trozo(M, 0, n * 16); } else this.quieta++; if (difiere(C.array, this.pC, n * 3)) trozo(C, 0, n * 3); if (difiere(K.array, this.pK, n * 4)) trozo(K, 0, n * 4); this.m.count = n;
  }
}

// Partículas por CPU: sangre, chispa, polvo, humo, fuego
const Part = {
  N: 1400, i: 0,
  init() {
    const N = this.N, g = new THREE.BufferGeometry();
    this.p = new Float32Array(N * 3); this.c = new Float32Array(N * 4); this.s = new Float32Array(N); this.v = new Float32Array(N * 3); this.vida = new Float32Array(N); this.dur = new Float32Array(N).fill(1); this.gr = new Float32Array(N); this.cre = new Float32Array(N); this.a0 = new Float32Array(N);
    g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('col', new THREE.BufferAttribute(this.c, 4).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('tam', new THREE.BufferAttribute(this.s, 1).setUsage(THREE.DynamicDrawUsage));
    this.g = g;
    this.mat = new THREE.ShaderMaterial({
      depthWrite: false, uniforms: { alto: { value: 400 } },
      vertexShader: 'attribute vec4 col; attribute float tam; varying vec4 vc; uniform float alto; void main(){ vc=col; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=min(480., tam*alto/max(.2,-m.z)); }',
      fragmentShader: 'varying vec4 vc; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=vc.a*smoothstep(1.,.35,d); if(a<.01) discard; gl_FragColor=vec4(vc.rgb,a); \n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }'
    });
    mezclaT(this.mat); const m = this.m = new THREE.Points(g, this.mat); m.frustumCulled = false; m.renderOrder = 5; G.escena.add(m);
  },
  una(x, y, z, vx, vy, vz, r, g, b, a, tam, dur, grav = 0, cre = 0) {
    const i = this.i = (this.i + 1) % this.N; this.p[i * 3] = x; this.p[i * 3 + 1] = y; this.p[i * 3 + 2] = z; this.v[i * 3] = vx; this.v[i * 3 + 1] = vy; this.v[i * 3 + 2] = vz;
    this.c[i * 4] = r; this.c[i * 4 + 1] = g; this.c[i * 4 + 2] = b; this.a0[i] = a; this.s[i] = tam; this.vida[i] = dur; this.dur[i] = dur; this.gr[i] = grav; this.cre[i] = cre;
  },
  rafaga(x, y, z, n, tipo, dx = 0, dy = 0, dz = 0) {
    if (tipo === 'sangre') return Sangre.rocia(x, y, z, dx, dy, dz, n / 22); const R = suerte;
    for (let k = 0; k < n; k++) {
      const a = R.ran(-1, 1), b = R.ran(-1, 1), c = R.ran(-1, 1);
      if (tipo === 'chispa') Chis.pon(x, y, z, dx * 4 + a * 4.4, dy * 4 + b * 4 + 1.2, dz * 4 + c * 4.4, R.ran(.18, .6), R.ran(.004, .009), suelo(x, z));
      else if (tipo === 'polvo') Humo.pon(x + a * .1, y + b * .1, z + c * .1, { vx: dx + a * 1.1, vy: dy + b * .6 + .5, vz: dz + c * 1.1, tam: R.ran(.12, .26), cre: R.ran(.5, 1), dur: R.ran(.8, 1.7), a: .34, r: .70, g: .55, b: .39, vie: .4 });
      else if (tipo === 'rueda') Humo.pon(x + a * .5, y, z + c * .5, { vx: dx + a * .8, vy: .7 + b * .3, vz: dz + c * .8, tam: R.ran(.35, .6), cre: R.ran(1.1, 1.9), dur: R.ran(1.6, 3), a: .42, r: .76, g: .58, b: .40, vie: .6, fr: 1.1, sue: y - .2 });
      else if (tipo === 'humo') Humo.pon(x + a * .3, y + b * .2, z + c * .3, { vx: dx + a * .4, vy: dy + .9, vz: dz + c * .4, sub: 1.1, tam: R.ran(.25, .5), cre: R.ran(.5, 1), dur: R.ran(1.6, 3.2), a: .36, r: .15, g: .135, b: .125, vie: .55 });
      else if (tipo === 'fuego') Humo.pon(x + a * .22, y + .06, z + c * .22, { vx: a * .3, vy: 1 + R() * .9, vz: c * .3, sub: 1.4, tam: R.ran(.13, .24), cre: .05, dur: R.ran(.42, .75), a: .85, ca: R.ran(2.8, 4), en: 2.5, es: .75, r: .10, g: .08, b: .07, vie: .15, gi: 2 });
      else if (tipo === 'boom') Humo.pon(x + a * .5, y + b * .4 + .4, z + c * .5, { vx: a * 8, vy: b * 5 + 4, vz: c * 8, fr: 4, sub: .8, tam: R.ran(.5, .9), cre: R.ran(2, 3.4), dur: R.ran(.7, 1.3), a: .95, ca: R.ran(4.4, 6), en: 2.7, r: .13, g: .11, b: .10, vie: .2, ent: .02 });
      else if (tipo === 'vidrio') this.una(x, y, z, dx * 2 + a * 2, b * 2 + 1, dz * 2 + c * 2, .7, .85, .85, .8, R.ran(.03, .09), R.ran(.4, .9), 9);
      else if (tipo === 'astilla') Esq.pon(x, y, z, dx * 3 + a * 2.2, b * 2 + 1.6, dz * 3 + c * 2.2, R.ran(.012, .034), .42, .29, .17, R.ran(2, 4.5));
    }
  },
  paso(dt) {
    let lo = this.N, hi = -1; for (let i = 0; i < this.N; i++) {
      if (this.vida[i] <= 0) { this.s[i] = 0; this.c[i * 4 + 3] = 0; continue; } if (lo > i) lo = i; hi = i;
      this.vida[i] -= dt; const j = i * 3; this.v[j + 1] -= this.gr[i] * dt; const f = 1 - Math.min(1, dt * 1.6);
      this.v[j] *= f; this.v[j + 2] *= f; this.p[j] += this.v[j] * dt; this.p[j + 1] += this.v[j + 1] * dt; this.p[j + 2] += this.v[j + 2] * dt;
      this.s[i] = Math.max(0, this.s[i] + this.cre[i] * dt); this.c[i * 4 + 3] = this.a0[i] * lim(this.vida[i] / this.dur[i] * 1.6, 0, 1);
    }
    // Sólo viaja y se dibuja el tramo con partículas vivas
    this.m.visible = hi >= 0; if (hi < 0) return; const a = this.g.attributes, n = hi - lo + 1; this.g.setDrawRange(lo, n); trozo(a.position, lo * 3, n * 3); trozo(a.col, lo * 4, n * 4); trozo(a.tam, lo, n);
  }
};

// Marcas de bala y sangre en superficies
const Marcas = {
  N: 260, i: 0,
  init() {
    const g = new THREE.PlaneGeometry(1, 1); const c = document.createElement('canvas'); c.width = 128; c.height = 64; const x = c.getContext('2d');
    let gr = x.createRadialGradient(32, 32, 2, 32, 32, 26); gr.addColorStop(0, 'rgba(8,6,4,1)'); gr.addColorStop(.35, 'rgba(20,16,12,.9)'); gr.addColorStop(1, 'rgba(60,50,40,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const r = Azar(9); for (let i = 0; i < 26; i++) { x.fillStyle = `rgba(${70 + r() * 30},4,3,.8)`; x.beginPath(); const a = r() * TAU, d = Math.pow(r(), 1.6) * 24; x.arc(96 + Math.cos(a) * d, 32 + Math.sin(a) * d, 2 + r() * 7 * (1 - d / 30), 0, 7); x.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
    const mk = u0 => { const h = g.clone(), uv = h.attributes.uv; for (let i = 0; i < 4; i++) uv.setX(i, u0 + uv.getX(i) * .5); const m = new THREE.InstancedMesh(h, mezclaT(new THREE.MeshLambertMaterial({ map: t, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })), this.N); m.count = 0; m.frustumCulled = false; G.escena.add(m); return m; };
    this.bala = mk(0); this.sangre = mk(.5); this.n = [0, 0]; this._o = new THREE.Object3D(); this._v = new THREE.Vector3();
  },
  pon(tipo, x, y, z, nx, ny, nz, tam) {
    const m = tipo ? this.sangre : this.bala, k = this.n[tipo]++ % this.N, o = this._o;
    o.position.set(x + nx * .012, y + ny * .012, z + nz * .012); o.lookAt(this._v.set(x + nx, y + ny, z + nz)); o.rotateZ(suerte() * TAU); o.scale.setScalar(tam); o.updateMatrix(); m.setMatrixAt(k, o.matrix); m.count = Math.min(this.N, this.n[tipo]); suma(m.instanceMatrix, k * 16, 16);
  },
  limpiar() { this.n = [0, 0]; this.bala.count = this.sangre.count = 0; }
};

// ───────── Cielo y ciclo de luz ─────────
const C3 = (r, g, b) => new THREE.Color(r, g, b);
const HORAS = [ // hora, cenit, horizonte, sol, fuerza sol, ambiente cielo, ambiente suelo, fuerza ambiente
  [0, C3(.005, .012, .032), C3(.018, .031, .058), C3(.42, .57, .92), 1.5, C3(.22, .35, .58), C3(.09, .10, .14), .44],
  [4.8, C3(.009, .016, .044), C3(.036, .038, .068), C3(.42, .56, .92), 1.35, C3(.23, .35, .60), C3(.09, .10, .14), .50],
  [6.2, C3(.10, .15, .28), C3(.95, .42, .20), C3(1, .46, .20), 2.2, C3(.52, .48, .62), C3(.34, .23, .18), 1.05],
  [8, C3(.075, .20, .46), C3(.78, .58, .40), C3(1, .79, .54), 4.1, C3(.50, .66, .95), C3(.46, .33, .21), .94],
  [13, C3(.055, .19, .48), C3(.62, .58, .50), C3(1, .92, .77), 4.5, C3(.50, .68, 1), C3(.50, .37, .25), .88],
  [17, C3(.085, .18, .40), C3(.90, .56, .30), C3(1, .67, .37), 4.4, C3(.52, .60, .84), C3(.48, .31, .19), .94],
  [18.9, C3(.085, .095, .23), C3(.86, .30, .12), C3(1, .36, .13), 3.0, C3(.50, .42, .62), C3(.34, .20, .16), .96],
  [20.2, C3(.017, .025, .068), C3(.12, .062, .090), C3(.42, .54, .90), .9, C3(.28, .36, .62), C3(.14, .13, .17), .74],
  [21.4, C3(.006, .013, .034), C3(.022, .033, .060), C3(.42, .57, .92), 1.4, C3(.22, .35, .58), C3(.09, .10, .14), .46],
  [24, C3(.005, .012, .032), C3(.018, .031, .058), C3(.42, .57, .92), 1.5, C3(.22, .35, .58), C3(.09, .10, .14), .44]
];
// Etalonado por hora: [hora, sombras rgb, medios rgb, luces rgb, contraste, saturación, exposición]
const GRADO = [
  [0, [.000, .003, .009], [.97, 1.01, 1.05], [.95, .99, 1.06], 1.12, .92, 1.12], [5, [.000, .003, .010], [.97, 1.00, 1.05], [.94, .98, 1.08], 1.10, .93, 1.12],
  [6.4, [.004, .000, .009], [1.01, .99, 1.01], [1.06, .98, .93], 1.18, 1.04, .86], [8.5, [.001, .002, .007], [1.01, 1.00, .98], [1.04, 1.00, .95], 1.18, 1.04, .84],
  [13, [.000, .003, .008], [1.00, 1.00, .98], [1.03, 1.00, .96], 1.18, 1.02, .82], [17, [.002, .002, .009], [1.02, 1.00, .97], [1.06, .99, .92], 1.15, 1.06, .90],
  [18.9, [.006, .000, .014], [1.02, .98, 1.02], [1.08, .97, .92], 1.16, 1.06, .84], [20.4, [.002, .002, .014], [.97, .99, 1.07], [.94, .98, 1.10], 1.08, .95, 1.28], [24, [.000, .004, .013], [.96, 1.00, 1.08], [.90, .98, 1.12], 1.10, .90, 1.30]
];
const Cielo = {
  init() {
    this.u = { cen: { value: C3(0, 0, 0) }, hor: { value: C3(0, 0, 0) }, sol: { value: new THREE.Vector3(0, 1, 0) }, csol: { value: C3(1, 1, 1) }, noche: { value: 0 }, t: { value: 0 }, rel: { value: new THREE.Vector3() } }; this.g = { so: [0, 0, 0], me: [1, 1, 1], lu: [1, 1, 1], k: 1, sa: 1, ex: 1 };
    const fr = `varying vec3 d; uniform vec3 cen,hor,sol,csol,rel; uniform float noche,t;
        ${RUIDO_GL}
        float fb(vec2 p){ float s=0.,a=.5; mat2 m=mat2(1.6,1.2,-1.2,1.6); for(int i=0;i<5;i++){ s+=a*vr2(p); p=m*p+3.1; a*=.5; } return s; }
        void main(){ vec3 v=normalize(d); float y=max(v.y,0.), dia=1.-noche;
          vec3 c=mix(hor,cen,pow(smoothstep(0.,.55,y),.55)); float s=max(dot(v,sol),0.);
          c+=csol*(pow(s,5.)*.2+pow(s,40.)*.25)*dia*mix(1.,.75,y);
          if(noche>.02&&v.y>0.){ vec2 q=v.xz/(v.y+.32)*62.; vec2 i=floor(q); float r=hr2(i+17.); if(r>.945){ vec2 o=fract(q)-.5; float b=smoothstep(.2,.0,length(o))*(r-.945)*26.; c+=mix(vec3(1.,.85,.7),vec3(.8,.9,1.2),fract(r*97.))*b*noche*smoothstep(.02,.3,v.y)*(.75+.25*sin(t*3.+r*900.)); }
            float vl=exp(-pow((v.x*.6+v.y*.55-v.z*.58)*3.2,2.)); c+=vec3(.045,.05,.075)*noche*vl*(.3+1.4*fb(v.xz*5.+v.y*3.))*smoothstep(.05,.4,v.y); }
          float disco=mix(smoothstep(.99962,.99984,s),smoothstep(.99955,.99970,s),noche); c+=csol*(pow(s,900.)*mix(1.6,.16,noche)+pow(s,160.)*mix(.35,.07,noche));
          // Nubes: cúmulos bajos con el lado del sol encendido y cirros altos
          if(v.y>.015){ vec2 q=v.xz/(v.y+.10)*.85+vec2(t*.006,t*.0025); q+=(vec2(vr2(q*2.1),vr2(q*2.1+9.))-.5)*.22; float f=fb(q)+.20*(fb(q*4.7+t*.01)-.5), k=smoothstep(.53,.66,f)*smoothstep(.015,.13,v.y);
            if(k>.001){ float f2=fb(q+normalize(sol.xz+.001)*.16), lu=clamp((f-f2)*4.2+.50,0.,1.), gr=smoothstep(.54,.88,f); vec3 som=mix(hor*.62+cen*.35,hor*.9,.3), luz=csol*(1.15+2.6*pow(s,10.)*(1.-gr))+hor*.35; vec3 nb=mix(luz,som,clamp(gr*.62+(1.-lu)*.66,0.,1.)); nb=mix(nb,(hor+cen)*.75+csol*.035,noche); c=mix(c,nb,k*.92); disco*=1.-k*.95; }
            vec2 e=v.xz/(v.y+.22)*vec2(.55,1.9)+t*.0015; float ci=smoothstep(.48,.95,fb(e+fb(e*.6)*1.3))*smoothstep(.12,.45,v.y)*.42*(1.-k); c=mix(c,csol*.75+hor*.35,ci*mix(1.,.06,noche)); }
          { float az=atan(v.z,v.x); vec2 u=vec2(cos(az),sin(az)); vec3 lej=hor*.95+csol*pow(s,6.)*.12*dia;
            for(int i=0;i<3;i++){ float fi=float(i), ba=(.35+.95*vr2(u*(1.5+fi)+fi*9.7+20.))*(.62+.55*fb(u*(3.4+fi*2.6)+fi*5.3));
              float me=vr2(u*(4.6+fi*1.7)+fi*31.+3.), mz=smoothstep(.56,.60,me)*(.55+.35*vr2(u*2.3+fi*4.))*step(.5,fi); ba=max(ba*mix(1.,.72,step(.5,fi)),mz); // mesas de paredes rectas
              float al=(.135-.040*fi)*ba+.010*(fb(u*21.+fi*3.)-.5)*(1.-.7*step(.01,mz))+.004, k=smoothstep(-.0012,.0012,al-v.y);
              if(k>0.){ float est=.80+.34*vr2(vec2(az*40.,v.y*260.+fi*7.)), mu=.5+.5*sin(az*(150.+fi*40.)+6.*fb(u*9.+fi)), lu=clamp(.60+1.6*(fb(u*(9.+fi*4.)+vec2(v.y*26.,fi))-.5)-.22*mu*step(.01,mz),.12,1.25);
                vec3 ro=(vec3(.44,.20,.115)*csol*.62*lu*dia+cen*.42+hor*.08)*est; float po=.66-.17*fi-.20*clamp(v.y*9.,0.,1.); c=mix(c,mix(ro,mix(cen*1.3+hor*.38,lej,.45+.25*fi),po),k); disco*=1.-k; } } }
          c+=vec3(.55,.62,1.)*rel.y*exp(-pow(abs(atan(sin(atan(v.z,v.x)-rel.x),cos(atan(v.z,v.x)-rel.x)))*2.6,2.))*smoothstep(.42,.02,v.y)*step(0.,v.y)*(.25+1.3*fb(v.xz*7.+rel.z));
          c+=csol*disco*(noche>.5?1.5*(.62+.55*fb(v.xy*46.)):60.); if(v.y<0.) c=mix(c,hor*.8,smoothstep(0.,-.2,v.y));
          gl_FragColor=vec4(c,4000.);
          #include <tonemapping_fragment>
          #include <colorspace_fragment>
        }`;
    const m = new THREE.Mesh(new THREE.SphereGeometry(1900, 24, 16), G.rap ? CieloR.init(fr, this.u) : new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false, uniforms: this.u,
      vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_Position.z=gl_Position.w; }',
      fragmentShader: fr
    }));
    m.frustumCulled = false; m.renderOrder = 10; G.escena.add(m); this.m = m; // al final: sólo se calcula donde no hay nada delante
    this._a = C3(0, 0, 0);
  },
  poner(hora, x, y, z) {
    let i = 0; while (i < HORAS.length - 2 && HORAS[i + 1][0] <= hora) i++;
    const A = HORAS[i], B = HORAS[i + 1], t = (hora - A[0]) / (B[0] - A[0]), u = this.u;
    u.cen.value.lerpColors(A[1], B[1], t); u.hor.value.lerpColors(A[2], B[2], t);
    G.sol.color.lerpColors(A[3], B[3], t); u.csol.value.copy(G.sol.color);
    const dia = hora > 5.6 && hora < 19.4; const a = dia ? (hora - 5.6) / 13.8 : ((hora + 24 - 19.4) % 24) / 10.2;
    const alt = Math.sin(a * Math.PI), az = Math.cos(a * Math.PI);
    u.sol.value.set(az * .92, alt * .80 + .05, .60).normalize();
    const orilla = suave(0, .1, alt); G.sol.intensity = mez(A[4], B[4], t) * orilla;
    G.hemi.color.lerpColors(A[5], B[5], t); G.hemi.groundColor.lerpColors(A[6], B[6], t); G.hemi.intensity = mez(A[7], B[7], t) * (G.rap ? 1.42 : 1) * (1 + lim(this.noche * 1.6 - .3, 0, 1) * hv('noct', 1) / 100);
    this.noche = 1 - suave(5.2, 7, hora) + suave(18.6, 20.4, hora); u.noche.value = lim(this.noche, 0, 1);
    { const f = G.escena.fog, q = 1 - u.noche.value, w = u.sol.value, c = u.csol.value; f.color.copy(u.hor.value); f.near.set(w.x, w.y, w.z, 1.6 / G.bruma); AIRE[0] = c.r * q; AIRE[1] = c.g * q; AIRE[2] = c.b * q; const e = u.cen.value, h = u.hor.value; AIRE[8] = e.r * 1.25 + h.r * .34; AIRE[9] = e.g * 1.25 + h.g * .36; AIRE[10] = e.b * 1.15 + h.b * .42; }
    { let k = 0; while (k < GRADO.length - 2 && GRADO[k + 1][0] <= hora) k++; const a = GRADO[k], b = GRADO[k + 1], q = (hora - a[0]) / (b[0] - a[0]), g = this.g; for (let n = 0; n < 3; n++) { g.so[n] = mez(a[1][n], b[1][n], q); g.me[n] = mez(a[2][n], b[2][n], q); g.lu[n] = mez(a[3][n], b[3][n], q); } g.k = mez(a[4], b[4], q); g.sa = mez(a[5], b[5], q); g.ex = mez(a[6], b[6], q); }
    this.m.position.set(x, y - 40, z);
    // Sol/luna y sombras centradas en el jugador, ajustadas a la rejilla del mapa
    const s = G.sol, R = G.radioSombra, p = 2 * R / G.tamSombra; const v = u.sol.value;
    { const m = G.camara.matrixWorld.elements, l = Math.hypot(m[8], m[10]) || 1, d = R * .42; x -= m[8] / l * d; z -= m[10] / l * d; } s.target.position.set(Math.round(x / p / 8) * p * 8, y, Math.round(z / p / 8) * p * 8);
    s.position.copy(s.target.position).addScaledVector(v, 90); s.target.updateMatrixWorld();
  }
};

async function iniciarGrafica(lienzo) {
  const R = G.render = new THREE.WebGLRenderer({ canvas: lienzo, antialias: Rap.suave(), powerPreference: 'high-performance', stencil: false });
  if (!R.capabilities.isWebGL2) throw new Error('Este navegador no ofrece WebGL 2');
  R.toneMapping = THREE.CustomToneMapping; R.toneMappingExposure = 1; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.shadowMap.autoUpdate = false; R.autoClear = false; R.info.autoReset = false;
  G.escena = new THREE.Scene(); G.escena.fog = new THREE.Fog(0xc09060, 60, 1300); G.escena.fog.near = new THREE.Vector4(0, 1, 0, 1 / 620); G.escena.fog.far = AIRE; G.bruma = 1300;
  G.camara = new THREE.PerspectiveCamera(72, 2, .12, 2400); G.camara.rotation.order = 'YXZ';
  G.hemi = new THREE.HemisphereLight(0xffffff, 0x886644, 1); G.escena.add(G.hemi);
  G.radioSombra = G.rap ? 38 : 44; G.tamSombra = G.rap ? 1024 : 2048;
  const s = G.sol = new THREE.DirectionalLight(0xffffff, 3); s.castShadow = true; s.shadow.mapSize.set(G.tamSombra, G.tamSombra); s.shadow.bias = -.0005; s.shadow.normalBias = .045;
  Object.assign(s.shadow.camera, { left: -G.radioSombra, right: G.radioSombra, top: G.radioSombra, bottom: -G.radioSombra, near: 1, far: 220 }); G.escena.add(s, s.target);
  G.linterna = new THREE.SpotLight(0xfff0d0, 0, 46, .52, .55, 1.15); if (!G.rap) G.escena.add(G.linterna, G.linterna.target);
  G.fogonazo = new THREE.PointLight(0xffb050, 0, 16, 1.6); G.lampara = new THREE.PointLight(0xffa040, 0, 13, 1.5); if (!G.rap) G.escena.add(G.fogonazo, G.lampara);
  // Texturas
  const [im, re] = await Promise.all(['texturas.jpg', 'relieve.jpg'].map(async n => aImagen(await recurso(n), 'image/jpeg'))), N = 512, S = N * N * 4;
  const c = document.createElement('canvas'); c.width = 256; c.height = 256 * 24; { const x = c.getContext('2d'); for (let k = 0; k < 24; k++) x.drawImage(im, k % 4 * 512, (k >> 2) * 512, 512, 512, 0, k * 256, 256, 256); } G.tira = c;
  // Color en rgb, relieve en alfa. Las imágenes vienen de arriba abajo: cada capa se voltea para que v crezca hacia arriba
  const D = new Uint8Array(S * N_CAPAS), l = document.createElement('canvas'); l.width = l.height = N; const x = l.getContext('2d', { willReadFrequently: true }), lee = (i, k) => { x.drawImage(i, k % 4 * 512, (k >> 2) * 512, 512, 512, 0, 0, N, N); return new Uint32Array(x.getImageData(0, 0, N, N).data.buffer); };
  const D4 = new Uint32Array(D.buffer), Q = N * N, mete = (k, A, h) => { for (let y = 0; y < N; y++) { let a = y * N, o = k * Q + (N - 1 - y) * N; for (let i = 0; i < N; i++, a++, o++) D4[o] = (A[a] & 0xffffff) | (h(a) << 24); } };
  for (let k = 0; k < 24; k++) { const A = lee(im, k), B = lee(re, k); mete(k, A, a => B[a] & 255); if (k % 6 === 5) await espera(0); }
  capasExtra(im).forEach((d, i) => { let m = 0; for (let q = 1; q < d.length; q += 64) m += d[q]; m /= d.length / 64; const A = new Uint32Array(d.buffer); mete(24 + i, A, a => lim(128 + (d[a * 4 + 1] - m) * .55, 0, 255) | 0); });
  { const mu = await aImagen(await recurso('muros.jpg'), 'image/jpeg'), mr = await aImagen(await recurso('murosr.jpg'), 'image/jpeg'); for (let k = 0; k < 32; k++) { const A = lee(mu, k); if (k < 16) { const B = lee(mr, k); mete(35 + k, A, a => B[a] & 255); } else mete(35 + k, A, a => { const q = A[a]; return 104 + ((q & 255) * 77 + (q >> 8 & 255) * 150 + (q >> 16 & 255) * 29 >> 8) * .19 | 0; }); if (k % 6 === 5) await espera(0); } }
  const t = G.tapiz = new THREE.DataArrayTexture(D, N, N, N_CAPAS); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.onUpdate = () => { t.image.data = null; }; t.anisotropy = Math.min(G.rap ? 2 : 4, R.capabilities.getMaxAnisotropy()); t.needsUpdate = true;
  G.mat = matCapas(); G.matDoble = matCapas({ side: THREE.DoubleSide });
  G.matVidrio = mezclaT(new THREE.MeshLambertMaterial({ color: 0x9fb4a8, opacity: .32, depthWrite: false }));
  G.cajas = new Partes(new THREE.BoxGeometry(1, 1, 1), 900); { const v = new THREE.LatheGeometry([[0, -.5], [.56, -.5], [.56, -.44], [.46, -.42], [.46, -.38], [.5, -.35], [.5, .28], [.36, .38], [.36, .5], [.28, .5], [.28, .1], [0, .1]].map(q => new THREE.Vector2(q[0], q[1])), 10); v.rotateX(Math.PI / 2); G.vainas = new Partes(v.toNonIndexed(), 50); }
  Cielo.init(); Part.init(); Marcas.init(); Sangre.init(); Hierba.init(); Humo.init(); Chis.init(); Esq.init(); Motas.init(); Rasante.init(); Vida.init(); Sombras.init(); if (G.rap) Redonda.init(); Ritmo.ini(); Post.init();
  G.A = new Malla(110000); G.B = new Malla(140000); G.Cc = new Malla(12000);
}
function ajustarLienzo() {
  const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 3); G.ancho = w; G.alto = h; const q = lim(Ritmo.esc(d), G.rap ? .3 : .5, d);
  if (Post.on) { if (G.render.getPixelRatio() !== d || Post.w0 !== w || Post.h0 !== h) { Post.w0 = w; Post.h0 = h; G.render.setPixelRatio(d); G.render.setSize(w, h, false); } const k = Math.max(q, lim(Ritmo.cubo(d), .5, d)); Post.talla(Math.round(w * k), Math.round(h * k)); Post.marco(Math.round(w * q), Math.round(h * q)); } else { G.render.setPixelRatio(q); G.render.setSize(w, h, false); }
  G.camara.aspect = w / h; G.camara.updateProjectionMatrix(); Part.mat.uniforms.alto.value = Motas.u.alto.value = h * q * .9;
}
