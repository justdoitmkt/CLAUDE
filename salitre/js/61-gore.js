'use strict';
/* ───────── Gore: heridas, mutilación y miembros sueltos ─────────
   Cada modelo se corta una sola vez, al cargar, por diez planos anatómicos. Cada corte trae su tapa de carne y hueso en los dos lados,
   así que quitar un brazo es solo elegir otra lista de triángulos. Las heridas se pintan en el cuerpo, justo donde pegó la bala. */

// id: hueso donde se corta, altura del corte a lo largo del hueso, región de la que sale, huesos que se van con él
const G_CORTES = [
  { id: 10, b: 'Hips', h: 'Spine02', t: .75, de: 10, a: 0, inv: 1, l: /^(Left|Right)(Arm|ForeArm|Hand)$/ },
  { id: 1, b: 'neck', h: 'Head', t: .66, de: 10, a: 1, l: /^(neck|Head|head_end|headfront)$/ },
  { id: 4, b: 'LeftArm', h: 'LeftForeArm', t: .3, de: 10, a: 4, l: /^Left(Arm|ForeArm|Hand)$/ }, { id: 5, b: 'RightArm', h: 'RightForeArm', t: .3, de: 10, a: 5, l: /^Right(Arm|ForeArm|Hand)$/ },
  { id: 2, b: 'LeftForeArm', h: 'LeftHand', t: .22, de: 4, a: 2, l: /^Left(ForeArm|Hand)$/ }, { id: 3, b: 'RightForeArm', h: 'RightHand', t: .22, de: 5, a: 3, l: /^Right(ForeArm|Hand)$/ },
  { id: 8, b: 'LeftUpLeg', h: 'LeftLeg', t: .46, de: 0, a: 8, l: /^Left(UpLeg|Leg|Foot|ToeBase)$/ }, { id: 9, b: 'RightUpLeg', h: 'RightLeg', t: .46, de: 0, a: 9, l: /^Right(UpLeg|Leg|Foot|ToeBase)$/ },
  { id: 6, b: 'LeftLeg', h: 'LeftFoot', t: .2, de: 8, a: 6, l: /^Left(Leg|Foot|ToeBase)$/ }, { id: 7, b: 'RightLeg', h: 'RightFoot', t: .2, de: 9, a: 7, l: /^Right(Leg|Foot|ToeBase)$/ }
];
const G_C = {}; for (const c of G_CORTES) G_C[c.id] = c;
// Regiones que se lleva cada corte
const G_LLEVA = { 1: [1], 2: [2], 3: [3], 4: [4, 2], 5: [5, 3], 6: [6], 7: [7], 8: [8, 6], 9: [9, 7], 10: [0, 8, 9, 6, 7] };
// Huesos cuya flexión se guarda con el miembro suelto
const G_FLEX = { 1: ['Head'], 2: ['LeftHand'], 3: ['RightHand'], 4: ['LeftForeArm'], 5: ['RightForeArm'], 6: ['LeftFoot'], 7: ['RightFoot'], 8: ['LeftLeg'], 9: ['RightLeg'], 10: ['LeftUpLeg', 'LeftLeg', 'RightUpLeg', 'RightLeg'] };
// Fuerza de mutilación por bala. 9 mm y .45 hieren y hacen sangrar, pero no arrancan. La 870 es por perdigón, a quemarropa
const G_FZA = { m1911: 0, glock: 0, mp5: 0, uzi: 0, m29: .72, w94: .78, m4: .44, ak: .54, m60: .74, r700: 1.25, r870: .27, m82: 3.2 };
// Lo que aguanta cada parte: cabeza, antebrazos, brazos, pantorrillas, muslos, cintura
const G_AGU = [0, .8, .72, .72, .95, .95, .85, .85, 1.2, 1.2, 3];
const HN_ = 10;

const GORE_PRE = u => { const f = s => {
  s.uniforms.hd = u.hd; s.uniforms.hk = u.hk; s.uniforms.hn = u.hn;
  s.vertexShader = `attribute vec4 carne; varying vec3 vRep; varying vec4 vCar; uniform vec4 hd[${HN_}], hk[${HN_}]; uniform int hn;
    #ifndef USE_SKINNING
    attribute vec3 rep;
    #endif
    ` + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = vec3(position); vCar = carne;
    #ifdef USE_SKINNING
      vRep = position;
    #else
      vRep = rep;
    #endif
    for (int i = 0; i < ${HN_}; i++) { if (i >= hn) break; float R = hd[i].w * hk[i].y, d = distance(vRep, hd[i].xyz); if (d < R) transformed -= normal * hk[i].x * (1. - smoothstep(R * .2, R, d)); }`);
  s.fragmentShader = `varying vec3 vRep; varying vec4 vCar; uniform vec4 hd[${HN_}], hk[${HN_}]; uniform int hn;
    float hg3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
    float vg3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(hg3(i), hg3(i + vec3(1., 0., 0.)), f.x), mix(hg3(i + vec3(0., 1., 0.)), hg3(i + vec3(1., 1., 0.)), f.x), f.y), mix(mix(hg3(i + vec3(0., 0., 1.)), hg3(i + vec3(1., 0., 1.)), f.x), mix(hg3(i + vec3(0., 1., 1.)), hg3(i + vec3(1., 1., 1.)), f.x), f.y), f.z); }
    // Ruido con ejes girados: sin cuadrícula
    float org(vec3 p) { vec3 q = vec3(dot(p, vec3(.00, .80, .60)), dot(p, vec3(-.80, .36, -.48)), dot(p, vec3(-.60, -.48, .64))); return vg3(p) * .55 + vg3(q * 2.13 + 3.7) * .30 + vg3(p.zxy * 4.3 + 9.1) * .15; }
    vec3 musculo(vec3 p, float a) { float f = org(p * vec3(110., 38., 110.)), g = org(p * 150. + 5.); vec3 c = mix(vec3(.055, .003, .003), vec3(.27, .018, .013), smoothstep(.25, .75, f)); return mix(c, vec3(.34, .13, .075), smoothstep(.58, .74, g) * .5 * a); }
    ` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
    if (vCar.x > .02) { float h = vCar.x, n = org(vRep * 120.); vec3 c = musculo(vRep, 1.); c = mix(vec3(.26, .060, .034), c, smoothstep(.30, .46, h + (n - .5) * .2)); c = mix(c, vec3(.44, .31, .20) * (.45 + .8 * n), smoothstep(.84, .95, h)); c = mix(c, vec3(.075, .003, .003), smoothstep(.45, .68, org(vRep * 42. + 7.)) * .8); diffuseColor.rgb = c; gBr = vec2(.42, 46.); }
    else if (hn > 0) { float n = org(vRep * 34.) - .5, n2 = org(vRep * 95. + 2.) - .5, sg = 0., hu = 9., ab = 0., so = 0.;
      for (int i = 0; i < ${HN_}; i++) { if (i >= hn) break; vec3 q = vRep - hd[i].xyz; float R = hd[i].w, l = length(q); if (l > R * 3.2) continue; vec3 e = q; if (e.y < 0.) e.y *= hk[i].z; float d = length(e) / R; sg = max(sg, 1. - smoothstep(.52, .80, d * .72 + n * clamp(.11 / R, .55, 1.25) + n2 * .35)); float rh = R * hk[i].y, am = clamp(.040 / rh, .55, 1.); float c = l / rh + (n * 1.1 + n2 * .7) * am; if (c < hu) { hu = c; ab = hk[i].w; so = q.y / rh; } }
      vec3 san = mix(vec3(.075, .003, .003), vec3(.235, .010, .008), smoothstep(-.18, .2, n2 + n * .5)); diffuseColor.rgb = mix(diffuseColor.rgb, san, sg * .94); float w = sg;
      if (hu < 1.2) { vec3 m = musculo(vRep, .4 + ab), h = mix(vec3(.010, .0008, .0008), m, smoothstep(.12, .72, hu)); h *= 1. - .62 * smoothstep(-.15, .7, so) * smoothstep(1., .5, hu); h = mix(h, vec3(.40, .115, .080), smoothstep(.76, .94, hu) * (.45 + .4 * ab)); h = mix(h, vec3(.46, .34, .23), ab * smoothstep(.60, .70, org(vRep * 60. + 11.)) * smoothstep(.15, .45, hu) * .7); float k = 1. - smoothstep(1., 1.18, hu); diffuseColor.rgb = mix(diffuseColor.rgb, h, k); w = max(w, k); }
      gBr = mix(gBr, vec2(.34, 40.), w); }`);
}; f.k = 'gore3'; return f; };

const Gore = {
  mi: [], ev: new Map(), su: new Set(), tE: 0,
  // ── Corte de los modelos (una vez) ──
  prepara(M) {
    if (M.gore || !M.h) return; if (!M.prep) Cuerpo.preparar(M); const ix = M.prep.ix, g = M.g, A = g.attributes, I = g.index.array, n0 = A.position.count, W = M.prep.inv.map(m => m.clone().invert()), pos = W.map(m => new THREE.Vector3().setFromMatrixPosition(m));
    const p = Array.from(A.position.array), n = [], u = Array.from(A.uv.array), j = Array.from(A.skinIndex.array), w = [], c = new Array(n0 * 4).fill(0); { const a = A.normal, b = A.skinWeight, q = a.itemSize; for (let i = 0; i < n0; i++) { n.push(a.array[i * q] / 127, a.array[i * q + 1] / 127, a.array[i * q + 2] / 127); for (let k = 0; k < 4; k++) w.push(b.array[i * 4 + k] / 255); } }
    const pesa = (v, L) => { let s = 0; for (let k = 0; k < 4; k++) if (L.has(j[v * 4 + k])) s += w[v * 4 + k]; return s; };
    const mezcla = (a, b, t) => { const v = p.length / 3; for (let k = 0; k < 3; k++) p.push(p[a * 3 + k] + (p[b * 3 + k] - p[a * 3 + k]) * t); for (let k = 0; k < 3; k++) n.push(n[a * 3 + k] + (n[b * 3 + k] - n[a * 3 + k]) * t); for (let k = 0; k < 2; k++) u.push(u[a * 2 + k] + (u[b * 2 + k] - u[a * 2 + k]) * t); c.push(0, 0, 0, 0); huesos([[a, 1 - t], [b, t]]); return v; };
    const huesos = L => { const m = new Map(); for (const [v, f] of L) for (let k = 0; k < 4; k++) if (w[v * 4 + k]) m.set(j[v * 4 + k], (m.get(j[v * 4 + k]) || 0) + w[v * 4 + k] * f); const s = [...m].sort((a, b) => b[1] - a[1]).slice(0, 4), t = s.reduce((a, b) => a + b[1], 0) || 1; for (let k = 0; k < 4; k++) { j.push(s[k] ? s[k][0] : 0); w.push(s[k] ? s[k][1] / t : 0); } };
    const T = []; for (let i = 0; i < I.length; i += 3) T.push([I[i], I[i + 1], I[i + 2], 10]); const tapaA = {}, tapaB = {}, info = {};
    for (const C of G_CORTES) {
      const L = new Set(M.h.map((h, i) => C.l.test(h.n) ? i : -1)), i0 = ix[C.b], i1 = ix[C.h]; L.delete(-1); const o = pos[i0].clone().lerp(pos[i1], C.t), d = pos[i1].clone().sub(pos[i0]).normalize(); if (C.inv) d.negate(); const S = v => (p[v * 3] - o.x) * d.x + (p[v * 3 + 1] - o.y) * d.y + (p[v * 3 + 2] - o.z) * d.z, ce = new Map(), bo = [];
      const corta = (a, b) => { const k = a < b ? a + '_' + b : b + '_' + a; let v = ce.get(k); if (v === undefined) { const sa = S(a), sb = S(b); v = mezcla(a, b, sa / (sa - sb)); ce.set(k, v); bo.push(v); } return v; };
      const N = T.length; for (let q = 0; q < N; q++) {
        const t = T[q]; if (t[3] !== C.de) continue; const m = Math.max(pesa(t[0], L), pesa(t[1], L), pesa(t[2], L)); if (C.id === 10 ? m > .5 : m < .3) continue; const a = S(t[0]), b = S(t[1]), e = S(t[2]), z = (a > 0) + (b > 0) + (e > 0); if (!z) continue; if (z === 3) { t[3] = C.a; continue; }
        const uno = z === 1, x = uno ? (a > 0 ? 0 : b > 0 ? 1 : 2) : (a <= 0 ? 0 : b <= 0 ? 1 : 2), A0 = t[x], B0 = t[(x + 1) % 3], C0 = t[(x + 2) % 3], P1 = corta(A0, B0), P2 = corta(A0, C0), rs = uno ? C.a : C.de, ro = uno ? C.de : C.a; T[q] = [A0, P1, P2, rs]; T.push([P1, B0, C0, ro], [P1, C0, P2, ro]);
      }
      if (bo.length < 3) continue; info[C.id] = { o, d, b: i0 };
      // Tapa: contorno del corte, borde de piel rota, músculo y hueso
      const ex = Math.abs(d.y) > .8 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0), a1 = new THREE.Vector3().crossVectors(d, ex).normalize(), a2 = new THREE.Vector3().crossVectors(d, a1), Q = bo.map(v => { const x = p[v * 3] - o.x, y = p[v * 3 + 1] - o.y, z = p[v * 3 + 2] - o.z; return [x * a1.x + y * a1.y + z * a1.z, x * a2.x + y * a2.y + z * a2.z]; }).sort((a, b) => a[0] - b[0] || a[1] - b[1]), H = []; { const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); for (const pa of [Q, Q.slice().reverse()]) { const s0 = H.length; for (const v of pa) { while (H.length >= s0 + 2 && cr(H[H.length - 2], H[H.length - 1], v) <= 0) H.pop(); H.push(v); } H.pop(); } }
      let cx = 0, cy = 0; for (const h of H) { cx += h[0] / H.length; cy += h[1] / H.length; } const K = 16, pr = []; for (let k = 0; k < K; k++) { const an = k / K * TAU, ux = Math.cos(an), uy = Math.sin(an); let r = 0; for (let h = 0; h < H.length; h++) { const A_ = H[h], B_ = H[(h + 1) % H.length], ex_ = B_[0] - A_[0], ey = B_[1] - A_[1], de = ux * ey - uy * ex_; if (Math.abs(de) < 1e-9) continue; const t = ((A_[0] - cx) * ey - (A_[1] - cy) * ex_) / de, v = ((A_[0] - cx) * uy - (A_[1] - cy) * ux) / de; if (t > 0 && v >= -.001 && v <= 1.001) r = Math.max(r, t); } pr.push(r); }
      const R = pr.reduce((a, b) => a + b, 0) / K, az = Azar(C.id * 31 + 7), gr = C.id === 10, B4 = bo.map(v => [v, 1 / bo.length]); info[C.id].r = R;
      for (const sg of [1, -1]) { // 1: tapa del cuerpo, mira hacia el miembro; -1: tapa del miembro
        const v0 = p.length / 3, tri = [], pt = (x, y, h, ca) => { x += cx; y += cy; p.push(o.x + a1.x * x + a2.x * y + d.x * h * sg, o.y + a1.y * x + a2.y * y + d.y * h * sg, o.z + a1.z * x + a2.z * y + d.z * h * sg); n.push(0, 0, 0); u.push(0, 0); c.push(ca, az(), 0, 0); if (p.length / 3 - 1 === v0) huesos(B4); else for (let k = 0; k < 4; k++) { j.push(j[v0 * 4 + k]); w.push(w[v0 * 4 + k]); } };
        const an = [[1, 0, 0, .3], [.84, R * .05, R * .3, .5], [.6, -R * .12, R * (gr ? .5 : .34), .62], [.36, -R * .05, R * (gr ? .55 : .25), .7]], hu = gr ? .15 : .21; for (const [f, h0, hv, ca] of an) for (let k = 0; k < K; k++) { const r = f * pr[k] * (f < 1 ? .92 + az() * .16 : 1.01), t = k / K * TAU; pt(Math.cos(t) * r, Math.sin(t) * r, h0 + az() * hv, ca); }
        const rh = Math.min(...pr) * hu * 1.35, al = sg > 0 ? R * (.42 + az() * .3) : R * (.1 + az() * .25); for (const [f, h, ca] of [[1, 0, 1], [.92, al, 1]]) for (let k = 0; k < K; k++) { const t = k / K * TAU, r = rh * f * (.85 + az() * .3); pt(Math.cos(t) * r, Math.sin(t) * r, h * (h ? .75 + az() * .5 : 1), ca); } pt(0, 0, al * .55, .66);
        const cara = (a, b, e) => sg > 0 ? tri.push(v0 + a, v0 + b, v0 + e) : tri.push(v0 + a, v0 + e, v0 + b); for (let l = 0; l < 5; l++) for (let k = 0; k < K; k++) { const a = l * K + k, b = l * K + (k + 1) % K; cara(a, b, a + K); cara(b, b + K, a + K); } for (let k = 0; k < K; k++) cara(5 * K + k, 5 * K + (k + 1) % K, 6 * K);
        // normales de la tapa
        for (let q = 0; q < tri.length; q += 3) { const [A_, B_, C_] = [tri[q] * 3, tri[q + 1] * 3, tri[q + 2] * 3], x1 = p[B_] - p[A_], y1 = p[B_ + 1] - p[A_ + 1], z1 = p[B_ + 2] - p[A_ + 2], x2 = p[C_] - p[A_], y2 = p[C_ + 1] - p[A_ + 1], z2 = p[C_ + 2] - p[A_ + 2], X = y1 * z2 - z1 * y2, Y = z1 * x2 - x1 * z2, Z = x1 * y2 - y1 * x2; for (const v of [A_, B_, C_]) { n[v] += X; n[v + 1] += Y; n[v + 2] += Z; } } let vol = 0; for (let v = v0; v < p.length / 3; v++) { const l = Math.hypot(n[v * 3], n[v * 3 + 1], n[v * 3 + 2]) || 1; for (let k = 0; k < 3; k++) n[v * 3 + k] /= l; vol += (n[v * 3] * d.x + n[v * 3 + 1] * d.y + n[v * 3 + 2] * d.z) * sg; } if (vol < 0) { for (let q = 0; q < tri.length; q += 3) { const t = tri[q + 1]; tri[q + 1] = tri[q + 2]; tri[q + 2] = t; } for (let v = v0 * 3; v < p.length; v++) n[v] *= -1; }
        (sg > 0 ? tapaA : tapaB)[C.id] = tri;
      }
    }
    // La parte de abajo de la cintura es la región 0; todo lo que no se cortó sigue siendo tronco
    const reg = {}; for (const t of T) (reg[t[3]] || (reg[t[3]] = [])).push(t[0], t[1], t[2]); const N = p.length / 3, G2 = new THREE.BufferGeometry(), nn = new Int8Array(N * 4), ww = new Uint8Array(N * 4), cc = new Uint8Array(N * 4); for (let i = 0; i < N; i++) { for (let k = 0; k < 3; k++) nn[i * 4 + k] = lim(n[i * 3 + k], -1, 1) * 127; let s = 0; for (let k = 0; k < 4; k++) { ww[i * 4 + k] = Math.round(w[i * 4 + k] * 255); s += ww[i * 4 + k]; cc[i * 4 + k] = c[i * 4 + k] * 255; } ww[i * 4] += 255 - s; }
    G2.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); G2.setAttribute('normal', new THREE.BufferAttribute(nn, 4, true)); G2.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(u), 2)); G2.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint8Array(j), 4)); G2.setAttribute('skinWeight', new THREE.BufferAttribute(ww, 4, true)); G2.setAttribute('carne', new THREE.BufferAttribute(cc, 4, true));
    // Radio de cada tramo, para saber en qué parte pegó la bala
    const seg = []; for (const [r, a, b, f] of [[1, 'Head', 'head_end', 1], [2, 'LeftForeArm', 'LeftHand', 1.45], [3, 'RightForeArm', 'RightHand', 1.45], [4, 'LeftArm', 'LeftForeArm', 1.05], [5, 'RightArm', 'RightForeArm', 1.05], [6, 'LeftLeg', 'LeftFoot', 1.12], [7, 'RightLeg', 'RightFoot', 1.12], [8, 'LeftUpLeg', 'LeftLeg', 1.1], [9, 'RightUpLeg', 'RightLeg', 1.1], [0, 'Hips', 'Spine02', 1], [10, 'Spine02', 'neck', 1]]) { const A_ = ix[a], B_ = ix[b] ?? A_, L = pos[B_].clone().sub(pos[A_]), l2 = L.lengthSq() || 1, R = reg[r] || [], D = []; for (let i = 0; i < R.length; i += 5) { const v = R[i], q = new THREE.Vector3(p[v * 3], p[v * 3 + 1], p[v * 3 + 2]).sub(pos[A_]), t = lim(q.dot(L) / l2, 0, f); D.push(q.addScaledVector(L, -t).length()); } D.sort((x, y) => x - y); seg.push({ r, a: A_, b: B_, f, R: D[D.length * .7 | 0] || .08 }); }
    M.gore = { g: G2, reg, tapaA, tapaB, info, seg, W, cache: new Map(), P: G2.attributes.position.array }; for (const k in reg) reg[k] = new Uint16Array(reg[k]);
  },
  falta(m, r) { for (const c of G_CORTES) if (m & 1 << c.id && G_LLEVA[c.id].includes(r)) return true; return false; },
  // Malla del cuerpo sin las partes perdidas
  malla(M, m) {
    if (!m) return M.g; const O = M.gore; let g = O.cache.get(m); if (g) return g; const L = []; for (const r in O.reg) if (!this.falta(m, +r)) L.push(O.reg[r]); for (const C of G_CORTES) if (m & 1 << C.id && O.tapaA[C.id] && !this.falta(m & ~(1 << C.id), C.id === 10 ? 10 : C.de)) L.push(O.tapaA[C.id]);
    g = new THREE.BufferGeometry(); for (const k in O.g.attributes) g.setAttribute(k, O.g.attributes[k]); g.setIndex(new THREE.BufferAttribute(this.junta(L), 1)); g.boundingSphere = M.g.boundingSphere || new THREE.Sphere(new THREE.Vector3(0, 1, 0), 2); O.cache.set(m, g); return g;
  },
  junta(L) { const I = new Uint16Array(L.reduce((a, b) => a + b.length, 0)); let q = 0; for (const l of L) { I.set(l, q); q += l.length; } return I; },
  // ── Ropa de sangre: material propio del cuerpo herido ──
  uni() { return { hd: { value: Array.from({ length: HN_ }, () => new THREE.Vector4()) }, hk: { value: Array.from({ length: HN_ }, () => new THREE.Vector4()) }, hn: { value: 0 } }; },
  mat(M, n, tinte) { const u = this.uni(), m = (M.mats && M.mats[tinte] || M.mat).clone(); m.userData.u = u; lucir(m, ...(BRILLOS[n] || [.12, 14, 1]), GORE_PRE(u)); return m; },
  viste(e) { const c = e.c; if (!c.b) return null; if (!c.mG) { if (!c.mL) c.mL = c.m.material; c.mG = this.mat(c.M, c.n, c.M.mats.indexOf(c.mL)); } if (c.m.material !== c.mG) { c.m.material = c.mG; c.mG.userData.u.hn.value = 0; } return c.mG.userData.u; },
  desviste(c) { if (!c.b) return; if (c.mL) c.m.material = c.mL; if (c.m.geometry !== c.M.g) c.m.geometry = c.M.g; },
  de(e) { return e.go || (e.go = { m: 0, a: new Float32Array(11), h: [], k: .82 + Math.random() * .36 }); },
  // h = [x,y,z, radio de sangre, hondura, proporción del hueco, escurre, abierta]
  herida(e, h) { const O = this.de(e), u = this.viste(e); if (!u) return; let k = O.h.length; if (k >= HN_) { k = 0; for (let i = 1; i < HN_; i++) if (O.h[i][3] * (1 + O.h[i][7]) < O.h[k][3] * (1 + O.h[k][7])) k = i; } O.h[k] = h; this.pinta(u, O.h); this.sucio(e); },
  pinta(u, H) { u.hn.value = Math.min(HN_, H.length); for (let i = 0; i < u.hn.value; i++) { const h = H[i]; u.hd.value[i].set(h[0], h[1], h[2], h[3]); u.hk.value[i].set(h[4], h[5], h[6], h[7]); } },

  // ── ¿Dónde pegó? ──
  // Tramo del cuerpo más cercano a la línea del disparo
  zona(e, ox, oy, oz, dx, dy, dz, cab) {
    const c = e.c, S = c.M.gore.seg, m = e.go ? e.go.m : 0; let b = null, bq = 1e9; for (const s of S) {
      if (cab !== undefined && (s.r === 1) !== !!cab || m && this.falta(m, s.r)) continue; const A = _ga.setFromMatrixPosition(c.b[s.a].matrixWorld), B = _gb.setFromMatrixPosition(c.b[s.b].matrixWorld).sub(A).multiplyScalar(s.f), wx = ox - A.x, wy = oy - A.y, wz = oz - A.z, bb = B.lengthSq() || 1e-6, db = dx * B.x + dy * B.y + dz * B.z, dw = dx * wx + dy * wy + dz * wz, bw = B.x * wx + B.y * wy + B.z * wz, den = bb - db * db; let u = den > 1e-6 ? lim((bw - db * dw) / den, 0, 1) : .5; const t = Math.max(0, u * db - dw); u = lim((bw + t * db) / bb, 0, 1);
      const D = Math.hypot(wx + dx * t - B.x * u, wy + dy * t - B.y * u, wz + dz * t - B.z * u), R = s.R * c.m.scale.x, q = D < R * 1.15 ? t - 100 : D / R; if (q < bq) { bq = q; b = b || {}; b.s = s; b.t = t; b.D = D; b.toca = D < R * 1.15; }
    } return b;
  },
  // Punto exacto en la piel, en la postura de reposo del modelo. Regresa entrada y salida
  punto(e, s, ox, oy, oz, dx, dy, dz) {
    const c = e.c, O = c.M.gore; let bi = s.a; if (s.r === 10 || s.r === 0) { let q = 1e9; for (const n of ['Hips', 'Spine02', 'Spine01', 'Spine', 'neck']) { const i = c.M.prep.ix[n]; if (i === undefined) continue; _ga.setFromMatrixPosition(c.b[i].matrixWorld); const t = (_ga.x - ox) * dx + (_ga.y - oy) * dy + (_ga.z - oz) * dz, d = Math.hypot(ox + dx * t - _ga.x, oy + dy * t - _ga.y, oz + dz * t - _ga.z); if (d < q) { q = d; bi = i; } } }
    const F = _gm.copy(c.b[bi].matrixWorld).multiply(c.M.prep.inv[bi]), I = _gn.copy(F).invert(), o = _ga.set(ox, oy, oz).applyMatrix4(I), d = _gb.set(dx, dy, dz).transformDirection(I), R = O.reg[s.r], P_ = O.P; let t0 = 1e9, t1 = -1e9, n0 = -1, mq = 1e9, mv = -1;
    if (!R) return null; for (let i = 0; i < R.length; i += 3) {
      const a = R[i] * 3, b = R[i + 1] * 3, k = R[i + 2] * 3, e1x = P_[b] - P_[a], e1y = P_[b + 1] - P_[a + 1], e1z = P_[b + 2] - P_[a + 2], e2x = P_[k] - P_[a], e2y = P_[k + 1] - P_[a + 1], e2z = P_[k + 2] - P_[a + 2], px = d.y * e2z - d.z * e2y, py = d.z * e2x - d.x * e2z, pz = d.x * e2y - d.y * e2x, det = e1x * px + e1y * py + e1z * pz, tx = o.x - P_[a], ty = o.y - P_[a + 1], tz = o.z - P_[a + 2];
      if (i % 9 === 0) { const l = -(tx * d.x + ty * d.y + tz * d.z), q = (tx + d.x * l) ** 2 + (ty + d.y * l) ** 2 + (tz + d.z * l) ** 2 + l * .002; if (q < mq) { mq = q; mv = a; } } if (Math.abs(det) < 1e-10) continue; const u = (tx * px + ty * py + tz * pz) / det; if (u < 0 || u > 1) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, v = (d.x * qx + d.y * qy + d.z * qz) / det; if (v < 0 || u + v > 1) continue; const t = (e2x * qx + e2y * qy + e2z * qz) / det; if (t < 0) continue; if (t < t0) { t0 = t; n0 = i; } if (t > t1) t1 = t;
    }
    const r = { bi, F, a: new THREE.Vector3(), b: new THREE.Vector3(), d: d.clone() }; if (n0 >= 0) { r.a.copy(o).addScaledVector(d, t0); r.b.copy(o).addScaledVector(d, t1); r.da = t0; } else r.a.set(P_[mv], P_[mv + 1], P_[mv + 2]); if (n0 < 0 || t1 - t0 < .02) { const f = _gc.copy(r.a).addScaledVector(d, s.R * 1.7); let q = 1e9, v = 0; for (let i = 0; i < R.length; i += 2) { const a = R[i] * 3, l = (P_[a] - f.x) ** 2 + (P_[a + 1] - f.y) ** 2 + (P_[a + 2] - f.z) ** 2; if (l < q) { q = l; v = a; } } r.b.set(P_[v], P_[v + 1], P_[v + 2]); if (r.da === undefined) r.da = 0; } r.A = r.a.clone().applyMatrix4(F); r.B = r.b.clone().applyMatrix4(F); return r;
  },
  tipo: e => e.ti === 'alacran' ? 1 : 0,

  // ── Un impacto en un cuerpo, vivo o muerto. Regresa { zo, fg } para decidir la muerte ──
  bala(e, ox, oy, oz, dx, dy, dz, o = {}) {
    const F = o.F ?? 0, FX = o.fx ?? Math.max(.22, F), ti = this.tipo(e), D = this.de(e); if (!e.c.b || !e.c.M.gore) { const x = o.x ?? e.x, y = o.y ?? e.y + e.t.h * .6, z = o.z ?? e.z; Sangre.rocia(x, y, z, dx, dy + .15, dz, FX * .8, ti); Sangre.rocia(x, y, z, -dx * .5, .3, -dz * .5, FX * .3, ti); if (Math.random() < .5 + F) Sangre.salpica(x, y, z, dx, dy, dz, FX * .8, ti); D.a[0] += F; if (F > .3 && Math.random() < F) Sangre.trozos(x, y, z, dx, dy + .3, dz, 1 + F * 2 | 0, F, [ti ? 3 : 0], .028); return { zo: 0, fg: F }; }
    e.c.m.updateMatrixWorld(true); const b = o.s ? { s: o.s } : this.zona(e, ox, oy, oz, dx, dy, dz, o.cab), s = b && b.s; if (!s) return { zo: 10, fg: F }; const q = this.punto(e, s, ox, oy, oz, dx, dy, dz); if (!q) return { zo: s.r, fg: F }; D.a[s.r] += F;
    const g = e.c.M.prep.pata / .8, cz = s.r === 1, r0 = (.046 + Math.min(2, FX) * .036) * g, ev = []; const pon = (p, r, ho, hu, ab) => { const h = [p.x, p.y, p.z, r, ho, hu, cz ? .55 : .42, ab].map(v => +v.toFixed(3)); this.herida(e, h); ev.push(h); };
    pon(q.a, r0 * (cz ? 1.5 : 1.25), F > .3 ? .010 * g : 0, F > 1.5 ? .34 : F > .3 ? .40 : .24, F > .5 ? .6 : 0); if (F > .25 && q.da !== undefined && q.a.distanceTo(q.b) > .02) pon(q.b, Math.min(.2 * g, r0 * (1.55 + F * .4)), Math.min(.034, .012 + F * .012) * g, .54 + Math.min(.2, F * .1), 1);
    const A = q.A, B = q.B; Sangre.rocia(A.x, A.y, A.z, -dx * .55, .22 - dy * .4, -dz * .55, FX * (cz ? .55 : .3), ti, .7); Sangre.rocia(B.x, B.y, B.z, dx, dy + .12, dz, FX * (cz ? 1.5 : 1), ti, .45); if (cz || Math.random() < .55 + F) Sangre.salpica(B.x, B.y, B.z, dx, dy, dz, FX * (cz ? 1.55 : 1), ti);
    if (F > .3) { if (Math.random() < F * .9) Sangre.trozos(B.x, B.y, B.z, dx, dy + .2, dz, 1 + Math.min(4, F * 2.4) | 0, F, cz ? [1, 2, 2, 0] : [0, 0, 1], .016 + Math.min(1.5, F) * .010); }
    // Tiro en la cabeza: chorro por la entrada y por la salida, pegado al cráneo
    if (cz && !(D.m & 2)) { const h = e.c.b[q.bi], I = _gn.copy(h.matrixWorld).invert(); const lb = B.clone().applyMatrix4(I), db = new THREE.Vector3(dx * .8, .55, dz * .8).normalize().transformDirection(I), la = A.clone().applyMatrix4(I), da = new THREE.Vector3(-dx * .8, .35, -dz * .8).normalize().transformDirection(I); Sangre.chorro(e, h, lb, db, 1.5 + FX, .62 + Math.min(.5, FX * .4), ti); if (F < .5) Sangre.chorro(e, h, la, da, 1.1, .45, ti); }
    const Rk = o.quieta ? 0 : 1; if (Rk && e.d < 40) Son.pon(F > .3 ? 'g_bala' : 'g_leve', { x: A.x, y: A.y, z: A.z, v: .55 + Math.min(.4, F * .4), al: 32 }); this.avisa(e, { h: ev, z: s.r, f: +F.toFixed(2), d: [dx, dy, dz].map(resR), x: +FX.toFixed(2) }); return { zo: s.r, fg: F, A, B };
  },
  // Fuerza de la bala según arma y distancia
  fza(id, D) { const f = G_FZA[id]; if (f === undefined) return 0; if (id === 'r870') return f * lim(1.45 - D / 9, 0, 1.15); return f * lim(1.25 - D / 220, .5, 1); },

  // ── Balas que siguen de largo y encuentran un cuerpo caído ──
  caidos(ox, oy, oz, dx, dy, dz, max, id, o = {}) {
    let b = null, bt = max; for (const e of Ent.cue) {
      if (!e.trp || !e.c.M.gore) continue; const t = (e.x - ox) * dx + (e.y + .5 - oy) * dy + (e.z - oz) * dz; if (t < -1.5 || t > bt + 1.5) continue; if ((ox + dx * t - e.x) ** 2 + (oy + dy * t - e.y - .5) ** 2 + (oz + dz * t - e.z) ** 2 > 2.4 * (e.t.jefe ? 2 : 1)) continue; const z = this.zona(e, ox, oy, oz, dx, dy, dz); if (z && z.toca && z.t < bt) { bt = z.t; b = { e, s: z.s, t: z.t }; }
    } if (!b) return null; const e = b.e, F = o.F ?? this.fza(id, b.t); this.bala(e, ox, oy, oz, dx, dy, dz, { F, fx: Math.max(.2, F) * .85, s: b.s }); const fu = .5 + Math.min(4, F * 2.4); this.jala(e, b.s.r, dx * fu, .35 + fu * .12, dz * fu); this.revisa(e, b.s.r, dx, dz, F, o); return b;
  },
  // Empuja la parte del cuerpo caído donde pegó
  jala(e, r, x, y, z) { const t = e.trp; if (!t) return; const L = { 0: [0, 9, 10], 10: [1, 3, 4], 1: [2, 1], 2: [7, 5], 3: [8, 6], 4: [5, 3], 5: [6, 4], 6: [13, 11], 7: [14, 12], 8: [11, 9], 9: [12, 10] }[r]; t.dorm = false; t.q = 0; t.t = Math.min(t.t, 2); for (const i of L) t.da(i, x, y, z); },
  limite(e, r) { return G_AGU[r] * this.de(e).k * (e.ti === 'bruto' ? 2.4 : 1); },
  revisa(e, r, dx, dz, F, o = {}) {
    const D = this.de(e), c = r === 0 ? 10 : r; if (!F) return false; if (c === 10) { if (D.a[10] + D.a[0] > this.limite(e, 10) && F > 1) return this.corta(e, 10, { dx, dz, f: F }); if (D.a[r] > 1.15 && !D.ab) { D.ab = 1; this.abre(e, r, dx, dz, F); } return false; } if (D.a[r] < this.limite(e, r)) return false; return this.corta(e, c, { dx, dz, f: F, filo: o.filo });
  },
  // Torso abierto: hueco grande y vísceras
  abre(e, r, dx, dz, F) { const n = e.c.M.prep.ix[r ? 'Spine01' : 'Hips'], b = e.c.b[n]; b.updateWorldMatrix(true, false); const p = _ga.setFromMatrixPosition(b.matrixWorld); Sangre.trozos(p.x, p.y, p.z, dx * .6, .4, dz * .6, 6, F, [0, 0, 0, 1], .032); Sangre.rocia(p.x, p.y, p.z, dx * .5, .5, dz * .5, 1.4, this.tipo(e), .9); const H = this.de(e).h.filter(h => h[7]).sort((a, b) => b[3] - a[3])[0]; if (H) { H[3] = Math.min(.2, H[3] * 1.5); H[4] = Math.min(.05, H[4] * 1.6); H[5] = .74; this.pinta(this.viste(e), this.de(e).h); } if (e.d < 30) Son.pon('g_corte', { x: p.x, y: p.y, z: p.z, v: .6, al: 28 }); },

  // Golpe con arma de mano a alguien vivo: el machete corta, el bate y la barreta revientan
  FIL: { machete: .5, bate: .24, barreta: .22, culata: .08, punos: 0 },
  tajo(p, e, cab, dx, dz) { const id = p.arma.id, F = this.FIL[id] ?? .06, y = e.y + e.t.h * (cab ? .93 : e.t.bes ? .6 : .5 + Math.random() * .32), l = .25 - Math.random() * .5; return this.bala(e, e.x - dx * 1.2 + dz * l * .6, y, e.z - dz * 1.2 - dx * l * .6, dx, 0, dz, { F, fx: id === 'punos' ? .12 : id === 'machete' ? .85 : .6, cab, x: e.x - dx * .2, y, z: e.z - dz * .2 }); },
  // Golpe a un cuerpo caído, si no hay nadie de pie al alcance
  remata(p, alc, o) { const c = Math.cos(p.rx), dx = -Math.sin(p.ry) * c, dy = Math.sin(p.rx), dz = -Math.cos(p.ry) * c, id = p.arma.id, F = this.FIL[id]; if (F === undefined || id === 'punos') return false; const r = rayo(p.x, p.y + p.ojo, p.z, dx, dy, dz, alc + .5), b = this.caidos(p.x, p.y + p.ojo, p.z, dx, dy, dz, r ? r.d + .1 : alc + .5, id, { F, filo: id === 'machete' }); if (!b) return false; Son.pon(o.son, { v: 1 }); Son.pon('carne', { v: .6 }); G.temblor = Math.max(G.temblor || 0, .14); Manos.empuje(0, 0, .5, .6, -.6, 0); return true; },
  // Explosión: esquirlas en los vivos y destrozo en los caídos
  metralla(e, x, y, z, k) { if (e.d > 60) return; const l = Math.hypot(e.x - x, e.z - z) || 1; for (let i = 0; i < 1 + k * 3; i++) this.bala(e, x, y + .4, z, (e.x - x) / l, (Math.random() * e.t.h + e.y - y - .4) / l * .7, (e.z - z) / l, { F: .1, fx: .4, quieta: i }); },
  explota(x, y, z, r) { for (const c of Ent.cue) { if (!c.trp || !c.c.M.gore) continue; const q = Math.hypot(c.x - x, c.y - y, c.z - z); if (q > r * .7) continue; const k = 1 - q / r, l = Math.hypot(c.x - x, c.z - z) || 1; let n = 0; for (const p of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) if (n < 3 && Math.random() < k * (p === 10 ? .22 : .3) && this.corta(c, p, { dx: (c.x - x) / l + Math.random() - .5, dz: (c.z - z) / l + Math.random() - .5, f: 1 + k })) n++; } },
  // Charco debajo del cuerpo: crece según lo que perdió
  charco(e, x, y, z, ya) { const D = e.go; if (!e.c.b || !D || !D.h.length && !D.m) return; const n = Math.min(6, D.h.length) * .09 + (D.m ? .35 : 0) + (D.m & 1026 ? .3 : 0); Sangre.charco(x, y, z, (.55 + n + (ya ? 0 : Math.random() * .25)) * (e.t.jefe ? 1.4 : 1), ya ? 0 : 8 + Math.random() * 5); },
  CON: ['zombi', 'mesera', 'soldado', 'saqueador', 'punk', 'bruto'],
  // Antes de jugar: corta los modelos y compila los materiales de herida, para que el primer balazo no trabe nada
  calienta(c, k, pon, i) { const M = c.M; this.prepara(M); const e = { c, id: -1 }; this.viste(e); c.mG.userData.u.hn.value = 1; if (k !== 'zombi') return; const B = this.hornea(M, 1, 0, {}, 1), m = this.mat(M, k, 0); m.userData.u.hn.value = 1; pon(new THREE.Mesh(B.g, m), i); },

  // ── Arrancar una parte ──
  // o: {dx,dz,f fuerza, filo corte limpio, otro lo mandó otro teléfono, mudo sin efectos}
  corta(e, c, o = {}) {
    if (!e.c.b) return false; const M = e.c.M, O = M.gore, D = this.de(e), C = G_C[c], I = O && O.info[c]; if (!I || D.m & 1 << c || this.falta(D.m, c === 10 ? 0 : C.a)) return false; const antes = D.m; this.viste(e); D.m |= 1 << c; e.c.m.geometry = this.malla(M, D.m); if (e.trp) this.merma(e);
    if (o.mudo) return true; const f = o.f || 1, ti = this.tipo(e), b = e.c.b[I.b]; e.c.m.updateMatrixWorld(true); const F = _gm.copy(b.matrixWorld).multiply(M.prep.inv[I.b]), p = I.o.clone().applyMatrix4(F), d = I.d.clone().transformDirection(F), dx = o.dx || 0, dz = o.dz || 0;
    // Sangre alrededor del muñón, en los dos lados
    this.herida(e, [I.o.x, I.o.y, I.o.z, Math.max(.09, I.r * 2.1), 0, .01, .5, 0].map(v => +v.toFixed(3)));
    const cz = c === 1, revienta = o.rev ?? (cz ? !o.filo : !o.filo && f > 1.6 && c !== 10 && Math.random() < .45); if (!revienta) this.suelto(e, c, antes, o); Sangre.rocia(p.x, p.y, p.z, dx * .7 + d.x * .5, .45 + d.y * .4, dz * .7 + d.z * .5, cz ? 2.2 : 1.3 + f * .3, ti, .8); Sangre.salpica(p.x, p.y, p.z, dx, .02, dz, cz ? 1.9 : 1.1, ti);
    if (revienta) Sangre.trozos(p.x + d.x * .1, p.y + d.y * .1, p.z + d.z * .1, dx * .8, .5, dz * .8, cz ? 13 : 8, 1 + f * .3, cz ? [1, 1, 2, 2, 0] : [0, 0, 1], cz ? .034 : .036); else Sangre.trozos(p.x, p.y, p.z, dx * .5, .4, dz * .5, 3, 1, [0, 0, 1], .02);
    // Chorro por el muñón
    { const bp = c === 10 ? e.c.b[M.prep.ix.Spine02] : c === 1 ? e.c.b[M.prep.ix.Spine] : e.c.b[I.b], R = _gn.copy(bp.matrixWorld).invert(); Sangre.chorro(e, bp, p.clone().applyMatrix4(R), d.clone().transformDirection(R), cz ? 4.2 : 3.2, cz ? 1.15 : c >= 8 ? 1 : .8, ti); }
    if (e.d < 45) { Son.pon(cz && revienta ? 'g_cabeza' : 'g_corte', { x: p.x, y: p.y, z: p.z, v: .95, al: 45 }); if (cz || c === 10) Son.pon('g_bala', { x: p.x, y: p.y, z: p.z, v: .6, al: 30 }); }
    if (!o.otro) { const R = this.reg(e); if (R) R.gz = D.m | (R.gz || 0); this.su.add(e); this.avisa(e, { c, dx: resR(dx), dz: resR(dz), f: resR(f), r: revienta ? 1 : 0, l: o.filo ? 1 : 0 }); } return true;
  },
  // Lo que ya no está deja de estorbar en la caída
  merma(e) { const m = e.go.m, t = e.trp, q = (L, r) => { for (const i of L) t.r[i] = r; }; if (m & 2) q([2], .03); if (m & (4 | 16)) q([7], .02); if (m & (8 | 32)) q([8], .02); if (m & 16) q([5], .03); if (m & 32) q([6], .03); if (m & (64 | 256 | 1024)) q([13], .02); if (m & (128 | 512 | 1024)) q([14], .02); if (m & (256 | 1024)) q([11], .03); if (m & (512 | 1024)) q([12], .03); if (m & 1024) q([9, 10], .05); },
  // Decide qué se arranca al morir. Solo en el teléfono que mueve a ese enemigo
  alMorir(e, o) {
    if (!e.c.b || !e.c.M.gore || o.fuego) return; const D = this.de(e), dx = o.dx || 0, dz = o.dz || 0, L = []; let f = o.fg || 0;
    if (o.exp) { const k = o.ek || .5, P_ = [1, 4, 5, 8, 9, 2, 3, 6, 7]; f = 1 + k; if (k > .72 && Math.random() < .55) L.push(10); for (const c of P_) if (Math.random() < (c === 1 ? .28 : c > 5 ? .42 : .34) * k * 1.5 && L.length < 4) L.push(c); if (k > .45 && !L.length) L.push([4, 5, 8, 9, 6, 7][Math.random() * 6 | 0]); for (let i = 0; i < 4 + k * 5; i++) { const s = e.c.M.gore.seg[Math.random() * 11 | 0], b = e.c.M.prep.pos[s.a]; this.herida(e, [b.x + (Math.random() - .5) * .2, b.y + (Math.random() - .5) * .2, b.z + (Math.random() < .5 ? .1 : -.1), .1 + Math.random() * .12, .012, .4, .5, 1].map(v => +v.toFixed(3))); } }
    else if (o.atr) { if (o.atr > 11) for (const c of [6, 7, 8, 9, 2, 3]) if (Math.random() < lim((o.atr - 11) / 30, 0, .4)) L.push(c); f = 1.2; }
    else if (o.arma === 'machete') { const c = o.cab ? 1 : [4, 5, 2, 3, 1][Math.random() * 5 | 0]; if (Math.random() < (o.cab ? .75 : .5)) L.push(c); f = .8; }
    else { for (let r = 1; r < 10; r++) if (D.a[r] >= this.limite(e, r)) L.push(r); const z = o.zo; if (o.arma === 'r870' && z >= 0) f = Math.max(f, D.a[z] * .9); if (z > 0 && z < 10 && !L.includes(z) && f > .3 && Math.random() < f / G_AGU[z] * (z === 1 ? .8 : .95)) L.push(z); if (z === 10 || z === 0) { if (f > 2.4 && Math.random() < .7) L.push(10); else if (f > .7) this.abre(e, z, dx, dz, f); } }
    for (const c of L) this.corta(e, c, { dx: dx + (o.exp ? (Math.random() - .5) * 1.4 : 0), dz: dz + (o.exp ? (Math.random() - .5) * 1.4 : 0), f, filo: o.arma === 'machete' });
  },

  // ── Miembros sueltos ──
  // Congela la postura del miembro y lo vuelve una pieza con peso propio
  hornea(M, c, antes, flex, es) {
    const O = M.gore, C = G_C[c], pr = M.prep, bi = O.info[c].b, S = M.h.map(() => null), sc = new THREE.Vector3(), R0 = new THREE.Matrix4(), hijo = i => { M.h.forEach((h, k) => { if (h.p !== i) return; const q = flex[h.n] || pr.l[k]; S[k] = S[i].clone().multiply(new THREE.Matrix4().compose(pr.p[k], q, pr.s[k])); hijo(k); }); }; S[bi] = R0; hijo(bi); const F = S.map((s, i) => s ? s.clone().multiply(pr.inv[i]) : null), F0 = F[bi]; O.W[bi].decompose(_ga, _gq, sc); const k = es * sc.x;
    const L = []; for (const r of G_LLEVA[c]) if (O.reg[r] && !this.falta(antes, r)) L.push(O.reg[r]); L.push(O.tapaB[c]); for (const q of G_CORTES) if (q.id !== c && antes & 1 << q.id && G_LLEVA[c].includes(q.de) && !this.falta(antes & ~(1 << q.id), q.de)) L.push(O.tapaA[q.id]);
    const src = this.junta(L), mp = new Map(), idx = new Uint16Array(src.length); for (let i = 0; i < src.length; i++) { let v = mp.get(src[i]); if (v === undefined) { v = mp.size; mp.set(src[i], v); } idx[i] = v; } const n = mp.size, A = O.g.attributes, P_ = new Float32Array(n * 3), N = new Int8Array(n * 4), U = new Float32Array(n * 2), Q = new Float32Array(n * 3), K = new Uint8Array(n * 4), com = new THREE.Vector3(), v = new THREE.Vector3(), w = new THREE.Vector3(), t = new THREE.Vector3();
    for (const [a, i] of mp) { v.set(0, 0, 0); w.set(0, 0, 0); for (let h = 0; h < 4; h++) { const g = A.skinWeight.array[a * 4 + h] / 255; if (!g) continue; const m = F[A.skinIndex.array[a * 4 + h]] || F0; v.addScaledVector(t.fromBufferAttribute(A.position, a).applyMatrix4(m), g); w.addScaledVector(t.set(A.normal.array[a * 4], A.normal.array[a * 4 + 1], A.normal.array[a * 4 + 2]).transformDirection(m), g); } v.multiplyScalar(k); w.normalize(); P_.set([v.x, v.y, v.z], i * 3); com.add(v); N.set([w.x * 127, w.y * 127, w.z * 127, 0], i * 4); for (let h = 0; h < 3; h++) Q[i * 3 + h] = A.position.array[a * 3 + h]; U.set([A.uv.array[a * 2], A.uv.array[a * 2 + 1]], i * 2); for (let h = 0; h < 4; h++) K[i * 4 + h] = A.carne.array[a * 4 + h]; }
    com.multiplyScalar(1 / n); for (let i = 0; i < n; i++) { P_[i * 3] -= com.x; P_[i * 3 + 1] -= com.y; P_[i * 3 + 2] -= com.z; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P_, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); g.setAttribute('rep', new THREE.BufferAttribute(Q, 3)); g.setAttribute('carne', new THREE.BufferAttribute(K, 4, true)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeBoundingSphere();
    const ap = []; for (let i = 0; i < 18; i++) { const y = 1 - (i + .5) / 9, r = Math.sqrt(1 - y * y), a = i * 2.4; let bd = -1e9, bv = 0; for (let q = 0; q < n; q++) { const s = P_[q * 3] * Math.cos(a) * r + P_[q * 3 + 1] * y + P_[q * 3 + 2] * Math.sin(a) * r; if (s > bd) { bd = s; bv = q; } } ap.push(new THREE.Vector3(P_[bv * 3], P_[bv * 3 + 1], P_[bv * 3 + 2])); } return { g, com, ap, R: g.boundingSphere.radius };
  },
  pieza(e, c, antes, flex, es, H) { const M = e.c.M, B = this.hornea(M, c, antes, flex, es), m = this.mat(M, e.c.n, M.mats.indexOf(e.c.mL || e.c.m.material)); this.pinta(m.userData.u, H); const o = new THREE.Mesh(B.g, m); o.castShadow = o.receiveShadow = true; G.escena.add(o); if (this.mi.length > 30) this.tira(this.mi[0]); const q = { m: o, id: e.id, c, an: antes, B, fx: flex, x: 0, v: new THREE.Vector3(), w: new THREE.Vector3(), t: 0, q: 0, f: -1e9, go: 0, n: c % 3 }; this.mi.push(q); return q; },
  suelto(e, c, antes, o) {
    const M = e.c.M, bi = M.gore.info[c].b, fl = {}; for (const h of M.h.filter((h, i) => { let p = i; while (p >= 0 && p !== bi) p = M.h[p].p; return p === bi && i !== bi; })) fl[h.n] = e.c.b[M.prep.ix[h.n]].quaternion.clone(); const q = this.pieza(e, c, antes, fl, e.c.m.scale.x, this.de(e).h), b = e.c.b[bi]; b.matrixWorld.decompose(_ga, _gq, _gb); q.m.quaternion.copy(_gq); q.m.position.copy(q.B.com).applyQuaternion(_gq).add(_ga); const f = Math.min(3, o.f || 1), g = c === 10 ? .35 : c === 1 ? .8 : 1;
    q.v.set((o.dx || 0) * (1.6 + f * 1.3) * g + (Math.random() - .5) * 1.6 + (e.vx || 0) * .4, (1.5 + f * .7 + Math.random()) * g, (o.dz || 0) * (1.6 + f * 1.3) * g + (Math.random() - .5) * 1.6 + (e.vz || 0) * .4); q.w.set((Math.random() - .5) * 14 * g, (Math.random() - .5) * 8 * g, (Math.random() - .5) * 14 * g); q.f = piso(q.m.position.x, q.m.position.z, q.m.position.y, .06, .1); return q;
  },
  tira(q) { const i = this.mi.indexOf(q); if (i >= 0) this.mi.splice(i, 1); G.escena.remove(q.m); q.m.geometry.dispose(); q.m.material.dispose(); },
  pasoPieza(q, dt) {
    if (q.meta && (q.fin || q.t > 1.1)) { const k = 1 - Math.exp(-dt * 9), o = q.meta; q.m.position.lerp(o.p, k); q.m.quaternion.slerp(o.q, k); q.fin = 1; if (q.m.position.distanceToSquared(o.p) < 1e-4) { q.m.position.copy(o.p); q.m.quaternion.copy(o.q); q.meta = null; } return; }
    if (q.fin) return; const m = q.m, p = m.position, v = q.v, w = q.w; q.t += dt; v.y -= 13 * dt; if ((q.n = (q.n + 1) % 3) === 0) q.f = piso(p.x, p.z, p.y + .05, .05, .12); const nx = p.x + v.x * dt, nz = p.z + v.z * dt; if (q.n === 1 && Math.hypot(v.x, v.z) > .2 && ocupado(nx, nz, p.y - .04, p.y + .08, Math.min(.16, q.B.R * .5))) { v.x *= -.2; v.z *= -.2; w.multiplyScalar(.6); } else { p.x = nx; p.z = nz; } p.y += v.y * dt;
    const l = w.length(); if (l > .001) m.quaternion.premultiply(_gq.setFromAxisAngle(_ga.copy(w).multiplyScalar(1 / l), l * dt)).normalize(); let y = 1e9, k = 0, y2 = 0, n = 0; for (let i = 0; i < q.B.ap.length; i++) { _gb.copy(q.B.ap[i]).applyQuaternion(m.quaternion); if (_gb.y < y) { y = _gb.y; k = i; } } const d = p.y + y - q.f; q.go -= dt; if (q.go < 0 && q.t < 1.3) { q.go = .03; Gotas.una(p.x, p.y, p.z, v.x * .35 + (Math.random() - .5), v.y * .3, v.z * .35 + (Math.random() - .5), .007 + Math.random() * .011, 1, 0, q.f, .3); }
    if (d < 0) {
      p.y -= d; _gb.copy(q.B.ap[k]).applyQuaternion(m.quaternion); if (v.y < -1.4) { if (!q.pl) { q.pl = 1; Manchas.pon(Math.random() * 3 | 0, p.x, q.f, p.z, 0, 1, 0, .4 + Math.random() * .3); } Son.pon(q.c === 1 ? 'g_trozo' : 'g_cae', { x: p.x, y: p.y, z: p.z, v: Math.min(.8, -v.y * .14), al: 22 }); v.y *= -.2; } else v.y = 0;
      // El apoyo lo voltea hasta que queda acostado
      w.x += -_gb.z * 34 * dt / q.B.R; w.z += _gb.x * 34 * dt / q.B.R; const fr = Math.exp(-dt * 7); w.multiplyScalar(Math.exp(-dt * (q.t > 1.5 ? 12 : 5))); v.x *= fr; v.z *= fr;
      if (v.lengthSq() < .03 && w.lengthSq() < .3 || q.t > 4) { if ((q.q += dt) > .35) { q.fin = 1; if (q.c !== 1 && Math.random() < .8 || q.c === 10) Sangre.charco(p.x, p.y, p.z, q.c === 10 ? 1.1 : .42 + Math.random() * .2, 5); this.apunta(q); } } else q.q = 0;
    } else if (q.t > 9) { q.fin = 1; this.apunta(q); }
  },

  // ── Memoria: queda en el registro del cadáver ──
  reg(e) { const k = 'k:' + e.id; return Eq.crudo(mod)[k] ? mod[k] : null; },
  // Al quedar quieto el cuerpo: qué perdió y sus heridas
  anota(e, R) { const D = e.go; if (!D || !e.c.b) return; if (D.m & ~(R.gz || 0)) R.gz = D.m | (R.gz || 0); if (D.h.length) { const w = D.h.map(h => h.join()).join(';'); if (w !== R.gw) R.gw = w; } },
  apunta(q) { if (q.otro) return; const V = Eq.crudo(mod)['k:' + q.id]; q.deb = V ? 0 : 1; if (!V) return; const m = q.m, L = Object.assign({}, V.gb), fx = G_FLEX[q.c].map(n => (q.fx[n] || _gq.identity()).toArray().map(v => +v.toFixed(2)).join()).join('/'); L[q.c] = [q.an, ...m.position.toArray().map(resR), ...m.quaternion.toArray().map(v => +v.toFixed(3)), fx].join(';'); mod['k:' + q.id].gb = L; },
  // Reaparece el cuerpo al volver: mismas heridas, mismas partes en el piso
  repone(e, R) {
    if (!e.c.b || !e.c.M.gore || !(R.gz || R.gw)) return; const D = this.de(e); if (R.gw) { D.h = R.gw.split(';').map(s => s.split(',').map(Number)); this.pinta(this.viste(e), D.h); } if (R.gz) { this.viste(e); D.m = R.gz; e.c.m.geometry = this.malla(e.c.M, D.m); if (e.trp) this.merma(e); } this.reponePiezas(e, R);
  },
  // Llegó un cambio de otro teléfono sobre un cuerpo que ya está en pantalla
  cuadra(e, R) { if (!e.c.b || !e.c.M.gore) return; const D = this.de(e); if (R.gz && R.gz & ~D.m) { this.viste(e); D.m |= R.gz; e.c.m.geometry = this.malla(e.c.M, D.m); if (e.trp) this.merma(e); } if (D.m & ~(R.gz || 0) || D.h.length && !R.gw && e.pos_) this.su.add(e); for (const q of this.mi) if (q.id === e.id && q.fin && !q.otro && !(R.gb && R.gb[q.c])) q.deb = 1; this.reponePiezas(e, R); },
  reponePiezas(e, R) { if (!R.gb) return; for (const c in R.gb) { const s = R.gb[c].split(';'), ya = this.mi.find(q => q.id === e.id && q.c === +c), p = s.slice(1, 8).map(Number); if (ya) { if (ya.otro && ya.gb !== R.gb[c]) { ya.gb = R.gb[c]; ya.meta = { p: new THREE.Vector3(p[0], p[1], p[2]), q: new THREE.Quaternion(p[3], p[4], p[5], p[6]).normalize() }; } continue; } let q; { const fl = {}, F = s[8].split('/'); G_FLEX[c].forEach((n, i) => { if (F[i]) fl[n] = new THREE.Quaternion(...F[i].split(',').map(Number)).normalize(); }); q = this.pieza(e, +c, +s[0], fl, R.s, this.de(e).h); } q.fin = 1; q.otro = 0; q.m.position.set(p[0], p[1], p[2]); q.m.quaternion.set(p[3], p[4], p[5], p[6]).normalize(); } },
  // El cuerpo sale de la pantalla (lejos o borrado)
  // Una herida nueva en un cuerpo que ya estaba anotado
  sucio(e) { if (!this.rx) this.su.add(e); },
  baja(id) { const e = Ent.cue.find(e => e.id === id), R = e && this.reg(e); if (R && (!e.pos_ || this.su.has(e))) this.anota(e, R); for (let i = this.mi.length - 1; i >= 0; i--) { const q = this.mi[i]; if (q.id !== id) continue; if (!q.fin && q.f > -1e8) { q.m.position.y = q.f + .06; this.apunta(q); } this.tira(q); } },
  piezas0() { while (this.mi.length) this.tira(this.mi[0]); Sangre.cho.length = 0; },
  limpiar() { this.piezas0(); this.ev.clear(); this.su.clear(); Sangre.limpiar(); },

  // ── En equipo: cada herida y cada corte se ve igual en todos los teléfonos ──
  avisa(e, d) { if (!Eq.on || !Eq.listo || this.rx) return; let L = this.ev.get(e.id); if (!L) this.ev.set(e.id, L = []); if (L.length < 24) L.push(d); },
  manda() { if (!this.ev.size) return; const l = [...this.ev]; this.ev.clear(); Eq.todos({ k: 'gore', l }); },
  recibe(m) {
    this.rx = 1; try { for (const [id, L] of m.l) { const e = Ent.l.find(e => e.id === id) || Ent.cue.find(e => e.id === id); if (!e || !e.c.b || !e.c.M.gore) continue; const D = this.de(e); for (const d of L) {
      // Si el registro llegó antes que el corte, se repite aquí para que también se vea
      if (d.c !== undefined) { if (D.m & 1 << d.c && !this.mi.some(q => q.id === id && q.c === d.c)) D.m &= ~(1 << d.c); this.corta(e, d.c, { dx: d.dx, dz: d.dz, f: d.f, rev: !!d.r, filo: d.l, otro: 1 }); const q = this.mi.find(q => q.id === id && q.c === d.c); if (q) q.otro = 1; continue; }
      D.a[d.z] += d.f; for (const h of d.h) this.herida(e, h); if (e.d > 50) continue; e.c.m.updateMatrixWorld(true); const s = e.c.M.gore.seg.find(s => s.r === d.z); if (!s || !d.h[0]) continue; const h = d.h[d.h.length - 1], F = _gm.copy(e.c.b[s.a].matrixWorld).multiply(e.c.M.prep.inv[s.a]), p = new THREE.Vector3(h[0], h[1], h[2]).applyMatrix4(F); Sangre.rocia(p.x, p.y, p.z, d.d[0], d.d[1] + .12, d.d[2], d.x * (d.z === 1 ? 1.4 : .9), this.tipo(e)); if (d.z === 1 || Math.random() < .5) Sangre.salpica(p.x, p.y, p.z, ...d.d, d.x, this.tipo(e));
      if (d.z === 1) { const b = e.c.b[s.a], I = _gn.copy(b.matrixWorld).invert(); Sangre.chorro(e, b, p.clone().applyMatrix4(I), new THREE.Vector3(d.d[0] * .8, .55, d.d[2] * .8).normalize().transformDirection(I), 1.6, .7); } if (e.trp) this.jala(e, d.z, d.d[0] * (.5 + d.f * 2), .4, d.d[2] * (.5 + d.f * 2));
    } } } finally { this.rx = 0; }
  },
  paso(dt) { for (const q of this.mi.slice()) this.pasoPieza(q, dt); Sangre.paso(dt); if ((this.tE -= dt) < 0) { this.tE = .1; this.manda(); for (const e of this.su) { if (e.hp > 0) { if (!Ent.l.includes(e)) this.su.delete(e); continue; } if (Ent.cue.includes(e)) { const R = this.reg(e); if (!R) continue; this.anota(e, R); } this.su.delete(e); } for (const q of this.mi) if (q.deb) this.apunta(q); } }
};
const _gc = new THREE.Vector3(), _ga = new THREE.Vector3(), _gb = new THREE.Vector3(), _gm = new THREE.Matrix4(), _gn = new THREE.Matrix4(), _gq = new THREE.Quaternion();
