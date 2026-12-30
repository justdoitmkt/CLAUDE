'use strict';
/* ───────── Vecinos: gente con la que se platica ─────────
   Cada quien vive en un lugar fijo del desierto que se elige una sola vez por partida. No son blanco de nadie, se agachan si hay balazos
   y voltean a verte. Lo que decides con ellos vive en Mision.e.v, que ya se guarda con la partida y ya se comparte en equipo. */
const Vec = {
  // lug: dónde vive · hace: qué hace cuando nadie le habla · des: a partir de qué misión aparece
  Q: {
    nube: { n: 'Nube', may: 'NUBE', lug: ['antena'], hace: 'tel', des: E => E.hechas.m2 || E.act === 'm2' && E.paso >= 3 },
    chayo: { n: 'Doña Chayo', may: 'DOÑA CHAYO', lug: ['rancho'], hace: 'br', des: E => E.hechas.m1 },
    cuco: { n: 'Don Cuco', may: 'DON CUCO', lug: ['gasolinera', 'loncheria'], hace: 'arr', des: E => E.hechas.m1 },
    chato: { n: 'El Chato', may: 'EL CHATO', lug: ['motel', 'loncheria'], hace: 'rai', des: E => E.hechas.m5 || E.act === 'm5' },
    baltazar: { n: 'Baltazar', may: 'BALTAZAR', lug: ['mina', 'oasis'], hace: 'qui', des: E => E.hechas.m1 },
    reyes: { n: 'Sargento Reyes', may: 'SARGENTO REYES', lug: ['reten'], hace: 'br', des: E => E.hechas.m1 },
    tacho: { n: 'Tacho', may: 'TACHO', hace: 'sen', des: E => E.hechas.m6 },
    lucia: { n: 'Lucía', may: 'LUCÍA', hace: 'qui', des: E => E.hechas.m12 || E.act === 'm12' && E.paso >= 4 }
  },
  act: new Map(), props: [], tE: 0, tF: 0, susto: 0,
  get e() { const E = Mision.e; return E && (E.v || (E.v = { q: {}, f: {}, cu: 0 })); },
  f(k) { const v = Mision.e && Mision.e.v; return v ? v.f[k] : undefined; },
  va() { const E = Mision.e; return !!E && !!E.hechas.final; }, // ¿ya empezó la segunda parte?
  limpiar() { for (const v of this.act.values()) G.escena.remove(v.p.m); this.act.clear(); this.props.length = 0; Platica.cierra(1); },

  // ── Domicilios: el lugar de cada tipo que mejor queda entre la capital y la barda ──
  casas() {
    const v = this.e; if (v.ok) return v; const C = Mundo.ciudades[0], B = Mundo.barda, V = Mundo.ciudades[1], L = [], us = new Set(), ce = c => [(c.cx + .5) * CH, (c.cz + .5) * CH]; for (let j = -LIMC + 3; j < LIMC - 2; j++) for (let i = -LIMC + 3; i < LIMC - 2; i++) { const t = Mundo.lugar(i, j); if (t && t !== 'barda' && t !== 'choque') L.push([t, i, j]); }
    const re = Mision.e.d.prologo; if (re && re.rx !== undefined) us.add(Math.floor(re.rx / CH) + ',' + Math.floor(re.rz / CH));
    const pon = (q, A, k) => { let m = null, md = 1e9; for (const t of this.Q[q].lug) { for (const [u, i, j] of L) { if (u !== t || us.has(i + ',' + j)) continue; const x = (i + .5) * CH, z = (j + .5) * CH, d = Math.abs(Math.hypot(x - A[0], z - A[1]) - k); if (d < md) { md = d; m = [i, j]; } } if (m) break; } if (!m) { const [t, i, j] = L.find(l => !us.has(l[1] + ',' + l[2])) || L[0]; m = [i, j]; } us.add(m.join()); v.q[q] = { cx: m[0], cz: m[1], x: (m[0] + .5) * CH, z: (m[1] + .5) * CH }; };
    const c0 = ce(C), b0 = [(B.cx + .5) * CH, (B.cz + .5) * CH]; pon('nube', c0, 1000); pon('chayo', ce(V), 500); pon('cuco', c0, 1050); pon('reyes', b0, 650); pon('baltazar', b0, 900); pon('chato', c0, 1500); v.ok = 1; return v;
  },
  // Donde vive hoy: su lugar de siempre o, si ya hay pueblo, su rincón del patio
  sitio(q) { const E = Mision.e, v = this.casas(); if (E.hechas.m12 && Villa.S[q] || q === 'lucia') return Villa.sitio(q); if (q === 'tacho') { if (!v.cab) return null; const e = edPorId(v.cab), c = cenEd(e); return { x: c.x, z: c.z, cx: Math.floor(c.x / CH), cz: Math.floor(c.z / CH) }; } return v.q[q]; },
  pos(q) { const v = this.act.get(q); if (v) return v; const c = this.sitio(q); return c ? { x: c.X ?? c.x, z: c.Z ?? c.z } : null; },
  // Sitio firme y despejado, el mismo en todos los teléfonos
  hueco(x, z, r0, r1, a0 = 0, r = .55) { for (let d = r0; d <= r1; d += .7) for (let k = 0; k < 14; k++) { const a = a0 + (k & 1 ? -1 : 1) * Math.ceil(k / 2) * .45, X = x + Math.sin(a) * d, Z = z + Math.cos(a) * d, y = suelo(X, Z); if (Sec.edificio(X, Z, .7) || ocupado(X, Z, y + .25, y + 1.7, r) || Math.abs(suelo(X + .8, Z) - y) > .4 || Math.abs(suelo(X, Z + .8) - y) > .4) continue; return { x: X, y, z: Z, a }; } return null; },
  // Los lugares donde vive alguien ya no crían enemigos
  hogar(cx, cz) { const E = Mision.e, v = E && E.v; if (!v || !v.ok) return false; if (E.hechas.m12 && Mundo.barda && Math.abs(cx - Mundo.barda.cx) < 2 && Math.abs(cz - Mundo.barda.cz) < 2) return true; for (const q in v.q) if (v.q[q].cx === cx && v.q[q].cz === cz && this.Q[q].des(E)) return true; return false; },
  seguro(e) { const v = Mision.e && Mision.e.v; if (!v) return false; if (v.cab === e.id) return true; const cx = Math.floor((e.x + e.w * 2) / CH), cz = Math.floor((e.z + e.d * 2) / CH); return !!Mundo.barda && cx === Mundo.barda.cx && cz === Mundo.barda.cz || !!e.uso && !!Mundo.lugar(cx, cz) && this.hogar(cx, cz); },
  paz() { if (!this.va()) return false; for (const v of this.act.values()) if (Math.hypot(v.x - P.x, v.z - P.z) < 46) return true; return Villa.dentro(P.x, P.z, 40) && !!Mision.e.hechas.m12; },

  // Solo en el mapa: dónde vive cada quien y las líneas que ya mediste
  mapa(x, X, Z, tx) {
    if (!this.va()) return; const E = Mision.e, H = E.hechas; for (const q in this.Q) { if (!this.Q[q].des(E) || H.m12 && q !== 'tacho' || !this.f('c_' + q) && !H.m1) continue; const c = this.pos(q); if (!c) continue; const a = X(c.x), b = Z(c.z); x.fillStyle = '#ffe9c4'; x.strokeStyle = '#2b1d0e'; x.lineWidth = 1.5; x.beginPath(); x.arc(a, b - 5, 3.6, 0, TAU); x.moveTo(a - 6, b + 6); x.quadraticCurveTo(a, b - 6, a + 6, b + 6); x.closePath(); x.fill(); x.stroke(); tx(this.f('c_' + q) ? this.Q[q].n : 'Alguien', a, b + 15, 10.5, '#ffe9c4'); }
    const d = E.d.m3, B = Mundo.barda; if (d && d.P && (E.act === 'm3' || E.disp.m3) && d.ln) { x.strokeStyle = 'rgba(120,220,160,.85)'; x.lineWidth = 1.6; x.setLineDash([7, 5]); for (let i = 0; i < d.ln; i++) { const [u, v] = d.P[i], g = Math.atan2(B.x - u, B.z - v); x.beginPath(); x.moveTo(X(u), Z(v)); x.lineTo(X(u + Math.sin(g) * 1500), Z(v + Math.cos(g) * 1500)); x.stroke(); } x.setLineDash([]); }
  },

  // ── Un paso: aparecen al acercarte y se guardan al alejarte ──
  paso(dt) {
    if (!this.va() || !Gente.C) { if (this.va() && !this._cg) { this._cg = 1; Gente.carga().catch(() => { setTimeout(() => this._cg = 0, 8000); }); } return; }
    const E = Mision.e, v = this.casas(); if ((this.tE -= dt) < 0) {
      this.tE = .4; for (const q in this.Q) { const D = this.Q[q], c = D.des(E) ? this.sitio(q) : null; let h = this.act.get(q); const cerca = c && Math.hypot(c.x - P.x, c.z - P.z) < 96 && !(q === 'tacho' && !Sec.pisos.has(v.cab + ':0'));
        if (h && !h.suelta && !cerca) { G.escena.remove(h.p.m); this.act.delete(q); continue; } if (h || !cerca || !Gente.t[q]) continue; let s = c.s; if (!s) { const S_ = Sec.en(c.x, c.z); if (!S_ || S_.n) continue; s = c.hace ? c : this.puesto(q, c); if (!s) continue; if (!c.hace) { c.X = s.x; c.Z = s.z; } } this.pon(q, s.x, s.y, s.z, s.a, c.hace ? { hace: c.hace } : {}); }
    }
    if (C.fuego && P.arma && AR[P.arma.id].cal || Ent.hostiles > 0) this.susto = 2.6; else this.susto -= dt;
    for (const [q, h] of this.act) {
      const d = h.d = Math.hypot(h.x - P.x, h.z - P.z), D = this.Q[q] || h.D, p = h.p, ha = Platica.q === q; if (h.guion) h.guion(h, dt); h.dtA = (h.dtA || 0) + dt; if (d > 20 && (Ent.fr + p.f0 * 9 | 0) % 3) continue; const dd = h.dtA; h.dtA = 0; p.m.visible = d < 90; if (!p.m.visible) continue;
      const mie = this.susto > 0 && d < 40 && !h.firme; if (mie && !h._ag) h._ag = 1; else if (!mie) h._ag = 0; const s = h.s || (h.s = {}); s.v = h.v || 0; s.hace = h._ag ? 'aga' : ha ? (Platica.hab ? (h.hace === 'sen' ? 'seh' : 'ha') : h.hace === 'sen' ? 'sen' : 'qui') : h.hace; const ve = d < (ha ? 9 : 5.5) && !mie; s.mira = ve ? { x: P.x, y: P.y + P.ojo, z: P.z } : null;
      let a = h.a0; if (ve && h.hace !== 'sen' && !s.v) { const b = Math.atan2(P.x - h.x, P.z - h.z); if (ha || Math.abs(difAng(h.a0, b)) > .9) a = b; } h.a += lim(difAng(h.a, a), -1, 1) * Math.min(1, dd * (ha ? 5 : 2.4)); if (h.hace === 'arr' && ve && !ha) s.hace = 'qui'; p.m.position.set(h.x, h.y + (h.sube || 0), h.z); p.m.rotation.y = h.a; p.paso(dd, s);
      if (d < .62 && Math.abs(P.y - h.y) < 1.6 && !P.auto) { const k = (.62 - d) / (d || .01); mover(P, (P.x - h.x) * k, (P.z - h.z) * k, .3, 1.7, .4); }
    }
    this.enseres(dt); this.noche(dt);
  },
  // Frente a su puerta, dándole la espalda
  puesto(q, c) {
    if (q === 'tacho') { const p = Sec.pisos.get(Mision.e.v.cab + ':0'), m = this.prop('mesaR'); if (!p || !m) return null; const s = Math.sin(m.rot), k = Math.cos(m.rot); return { x: m.bx + s * .82, y: m.by, z: m.bz + k * .82, a: m.rot + Math.PI }; }
    const e = Mundo.plan(c.cx, c.cz).eds[0]; let x = c.x, z = c.z, a = 0; if (e) { const p = pEd(e), k = cenEd(e); a = Math.atan2(p.x - k.x, p.z - k.z); a = Math.round(a / (Math.PI / 2)) * (Math.PI / 2); x = p.x; z = p.z; } const h = this.hueco(x, z, 2.4, 9, a + .5) || this.hueco(c.x, c.z, 3, 22, a); if (h) h.a = a; return h;
  },
  pon(q, x, y, z, a, o = {}) { const v = this.act.get(q); if (v) G.escena.remove(v.p.m); const D = this.Q[o.q || q] || {}, p = new Persona(o.m || q), h = Object.assign({ q, p, D, x, y, z, a: a || 0, a0: a || 0, hace: D.hace || 'qui', d: 50, obj: { t: 'gente', q, n: D.n || o.n, id: 'gente:' + q, x, y: y + 1.35, z } }, o); G.escena.add(p.m); p.m.position.set(x, y, z); p.m.rotation.y = h.a; p.paso(.016, { hace: h.hace }); this.act.set(q, h); return h; },
  mira(ve) { for (const h of this.act.values()) { if (h.mudo || h._ag) continue; const o = h.obj; o.x = h.x; o.y = h.y + 1.35; o.z = h.z; ve(o, o.x, o.y, o.z, 2.9); } for (const o of this.props) if (!o.nada) ve(o, o.x, o.y, o.z, 2.5); const B = Mundo.barda; if (B && Villa.sec && !Villa.abierta() && Math.hypot(B.px - P.x, B.pz - P.z) < 6) { const p = this.ptn || (this.ptn = { t: 'porton', n: 'Portón soldado', id: 'porton' }); p.x = B.px + B.nx * .3; p.z = B.pz + B.nz * .3; p.y = Villa.y() + 1.3; ve(p, p.x, p.y, p.z, 3.1); } },

  // ── Utilería propia ──
  prop(k) { return this.props.find(p => p.k === k) || null; },
  quitaProp(k) { const i = this.props.findIndex(p => p.k === k); if (i >= 0) this.props.splice(i, 1); },
  // Objeto puesto en el suelo del desierto
  mete(k, x, z, o = {}) { let p = this.prop(k); if (p) return p; const y = o.by ?? suelo(x, z); p = Object.assign({ k, id: 'veg:' + k, bx: x, by: y, bz: z, rot: 0, x, y: y + (o.al || .9), z, w: 1, dp: 1 }, o); this.props.push(p); return p; },
  enseres(dt) {
    if ((this.tF -= dt) > 0) return; this.tF = .35; const E = Mision.e, v = E.v; for (let i = this.props.length - 1; i >= 0; i--) { const q = this.props[i]; if (q.ed && !Sec.pisos.has(q.ed.id + ':' + q.f)) this.props.splice(i, 1); else if (!q.ed && Math.hypot(q.bx - P.x, q.bz - P.z) > 130) this.props.splice(i, 1); }
    // La cabina de la XESAL, en una casa de Villa Polvo
    const pc = v.cab && Sec.pisos.get(v.cab + ':0'); if (pc && !this.prop('mesaR')) { const c = cenEd(pc.e), pu = pEd(pc.e), q = Mision.hueco(pc, 1.7, .75, (x, z) => Math.hypot(x - pu.x, z - pu.z) * .6 - Math.hypot(x - c.x, z - c.z) * .2); if (q) { const m = Object.assign({ f: 0, ed: pc.e, bx: q.x, by: q.y, bz: q.z, rot: q.rot, w: 1.7, dp: .75, x: q.x + Math.sin(q.rot) * .4, y: q.y + 1, z: q.z + Math.cos(q.rot) * .4, k: 'mesaR', id: 'veg:mesaR', t: 'cabina', n: 'Mesa de la XESAL' }); this.props.push(m); Mision.choca(pc, Object.assign({ alt: .85 }, m)); } }
    // Una silla, un radio y una caja junto a cada quien: se nota que ahí vive alguien
    for (const [q, h] of this.act) { if (h.suelta || q === 'tacho' || q === 'lucia' || Mision.e.hechas.m12 || this.prop('catre_' + q)) continue; const s = Math.sin(h.a0), c = Math.cos(h.a0); this.props.push({ k: 'catre_' + q, tr: q, nada: 1, id: 'veg:t' + q, bx: h.x + c * 1.35 - s * .5, by: suelo(h.x + c * 1.35 - s * .5, h.z - s * 1.35 - c * .5), bz: h.z - s * 1.35 - c * .5, rot: h.a0, x: h.x, y: h.y, z: h.z }); }
  },
  dibuja() { for (const q of this.props) { const d = Math.hypot(q.bx - P.x, q.bz - P.z); if (d < 70) Enser(q); } Villa.dibuja(); },

  // ── La voz de las 3:10 ──
  noche(dt) {
    const E = Mision.e; if (!E.hechas.m1 || E.hechas.m12 || E.act === 'm12' || !Radio.tengo) return; const h = J.hora; if (h < 3.166 || h > 3.6 || this.nd === J.dia || J.cine || Radio.act || Platica.q || Ent.hostiles > 0) return; this.nd = J.dia; const n = E.v.cu; if (n && TX['lu_' + n]) Radio.di('lu_' + n, { v: .8 });
  }
};

// ── Objetos hechos de piezas, con el mismo dibujante que la utilería del prólogo ──
function Enser(q) {
  const r = (...a) => Vis.r(q, ...a), ma = [.62, .45, .3], os = [.3, .22, .16], me = [.6, .6, .56], ac = [.42, .44, .4], t = J.t, k = q.tr ? 'trasto' : q.k;
  if (k === 'mesaR') {
    r(0, .74, 0, 1.7, .05, .75, T.TABLA, ma); for (const u of [-.74, .74]) for (const v of [-.28, .28]) r(u, .36, v, .07, .72, .07, T.TABLA, os); r(-.45, .98, -.12, .62, .42, .38, T.PANEL, [.34, .36, .33]); for (const u of [-.62, -.45, -.28]) r(u, 1.05, .08, .1, .1, .02, T.BLANCO, [1, .66, .25], 70 + 30 * Math.sin(t * 5 + u * 9)); for (let i = 0; i < 4; i++) r(-.66 + i * .14, .86, .09, .05, .05, .04, T.METAL, me); r(.12, .79, .1, .22, .04, .16, T.METAL, ac); r(.12, .92, .06, .025, .26, .025, T.METAL, me); r(.12, 1.06, .12, .07, .09, .12, T.METAL, [.72, .7, .62]);
    r(.58, .83, -.02, .34, .12, .26, T.PANEL, [.25, .22, .2]); for (const u of [.5, .66]) r(u, .9, -.02, .11, .02, .11, T.METAL, me, 0, t * (Vec.f('cinta') ? 1.4 : 0)); if (E_('m6') || Mision.e.act !== 'm6') { const s = Math.sin(q.rot), c = Math.cos(q.rot); Vis.cerca(q.bx + s * .5, q.by + 1.3, q.bz + c * .5, 0xffb060, .5); }
    // Silla frente al micrófono: tirada mientras falta quien se sienta ahí
    const f = Mision.e.act === 'm6' && !E_('m6'); if (f) { r(.5, .2, 1.1, .44, .05, .42, T.TABLA, ma, 0, .7, 1.4); r(.35, .32, 1.25, .44, .5, .05, T.TABLA, ma, 0, .7, 1.4); } else { r(0, .44, .82, .44, .05, .42, T.TABLA, ma); r(0, .72, 1.02, .42, .5, .04, T.TABLA, ma); for (const u of [-.18, .18]) for (const v of [.65, .99]) r(u, .22, v, .045, .44, .045, T.TABLA, os); }
  } else if (k === 'trasto') {
    // Caja con radio y cubeta; cada quien trae lo suyo encima
    r(0, .22, 0, .62, .44, .46, T.TABLA, ma); r(0, .455, 0, .66, .03, .5, T.TABLA, os); const c = { nube: [.2, .5, .5], chayo: [.7, .62, .5], cuco: [.55, .2, .14], chato: [.3, .3, .32], baltazar: [.72, .6, .2], reyes: [.36, .4, .26] }[q.tr] || ma; r(-.1, .58, 0, .34, .22, .16, T.PANEL, c); r(-.18, .58, .085, .11, .13, .01, T.LONA, os); r(-.02, .6, .085, .1, .06, .01, T.BLANCO, [1, .66, .25], 60); r(.05, .86, -.04, .008, .4, .008, T.METAL, me, 0, 0, -.25);
    if (q.tr === 'cuco') { r(.75, .2, .1, .36, .4, .36, T.METAL, [.5, .3, .2]); r(.22, .53, .05, .16, .1, .16, T.METAL, ac); } else if (q.tr === 'baltazar') { r(.8, .1, 0, 1.4, .1, .1, T.METAL, [.6, .42, .24]); r(.85, .22, .16, 1.2, .08, .08, T.METAL, [.5, .5, .46], 0, .2); } else if (q.tr === 'nube') { r(.24, .5, .02, .22, .03, .3, T.PANEL, [.2, .3, .55], 0, .3); r(.8, .16, 0, .34, .32, .34, T.METAL, [.6, .42, .24]); } else if (q.tr === 'chayo') { r(.8, .16, 0, .42, .32, .42, T.METAL, [.62, .64, .62]); r(.22, .54, .02, .2, .14, .14, T.LONA, [.8, .78, .7]); } else if (q.tr === 'reyes') { r(.85, .2, 0, .8, .4, .5, T.LAMINA, [.36, .4, .26]); } else r(.75, .06, .1, .8, .12, 1.7, T.COLCHON, [.5, .46, .4]);
  } else if (k === 'consola') {
    r(0, .5, 0, .8, 1, .5, T.METAL, [.45, .47, .42]); r(0, 1.12, -.06, .8, .3, .38, T.PANEL, [.55, .52, .42], 0, 0, 0); for (let i = 0; i < 4; i++) r(-.27 + i * .18, 1.16, .14, .1, .1, .02, T.BLANCO, q.on ? [.4, 1, .5] : [1, .4, .2], q.on ? 90 : 30 + 20 * Math.sin(t * 3 + i)); r(.3, .7, .26, .16, .22, .04, T.METAL, me); Vis.cerca(q.bx, q.by + 1.3, q.bz, q.on ? 0x60ff90 : 0xff9040, .4);
  } else if (k === 'silla') {
    r(0, .44, 0, .46, .05, .44, T.LONA, [.3, .36, .5]); r(0, .74, -.2, .46, .48, .04, T.LONA, [.3, .36, .5]); for (const u of [-.2, .2]) for (const v of [-.18, .18]) r(u, .22, v, .04, .44, .04, T.METAL, me); r(.5, .1, .1, .22, .2, .22, T.METAL, [.6, .3, .2]);
  } else if (k === 'gonio') {
    for (let i = 0; i < 3; i++) { const a = i * 2.09; r(Math.sin(a) * .28, .55, Math.cos(a) * .28, .04, 1.15, .04, T.METAL, me, 0, 0, 0); } r(0, 1.16, 0, .16, .1, .16, T.PANEL, [.25, .3, .5]); const a = q.on ? difAng(q.rot, q.on) : Math.sin(t * .4) * .5, s = Math.sin(a), c = Math.cos(a); for (let i = -3; i < 5; i++) r(s * i * .13, 1.32, c * i * .13, .035, .035, .16, T.METAL, [.75, .75, .7], 0, a); for (const i of [-3, -1, 1, 3, 4]) r(s * i * .13, 1.32, c * i * .13, .62 - i * .04, .02, .02, T.METAL, [.8, .8, .76], 0, a);
  } else if (k === 'coladera') {
    r(0, .55, -.6, 1.9, 1.1, 1.2, T.HORMIGON, [.62, .6, .55]); r(0, .5, .02, 1.05, .86, .06, T.BLANCO, [.03, .025, .02]); for (let i = -2; i <= 2; i++) r(i * .2, .5, .07, .045, .9, .045, T.METAL, [.42, .26, .16]); r(0, .08, .55, 1.4, .16, 1, T.HORMIGON, [.55, .52, .46]);
    if (q.caja) { r(.15, .3, .62, .56, .32, .42, T.TABLA, ma, 0, .2); r(.15, .47, .62, .58, .02, .1, T.LONA, [.7, .66, .5], 0, .2); } if (q.papel) { r(-.1, .175, .6, .3, .008, .22, T.BLANCO, [.94, .9, .78], 0, .3); r(-.02, .2, .66, .1, .07, .09, T.ROCA, [.5, .44, .36]); }
  } else if (k === 'cuenta') {
    r(0, .3, 0, .5, .6, .42, T.TABLA, os); r(0, .62, 0, .34, .03, .26, T.PANEL, [.45, .16, .1], 0, .2); r(.02, .64, 0, .3, .012, .22, T.BLANCO, [.9, .86, .72], 0, .2);
  } else if (k === 'valvula') {
    r(0, .5, 0, .24, 1, .24, T.METAL, [.5, .34, .22]); r(0, .3, .3, .2, .2, .7, T.METAL, [.5, .34, .22]); const a = (q.gi || 0); for (let i = 0; i < 4; i++) r(0, 1.08, 0, .52, .05, .05, T.METAL, [.72, .2, .14], 0, a + i * .785); r(.5, .35, 0, .5, .7, .5, T.METAL, [.36, .42, .44]); if (q.on) { const s = Math.sin(q.rot), c = Math.cos(q.rot); for (let i = 0; i < 2; i++) Part.una(q.bx + s * .7, q.by + .42, q.bz + c * .7, s * (.7 + Math.random() * .4), .2, c * (.7 + Math.random() * .4), .6, .72, .78, .6, .05, .5, 8); }
  } else if (k === 'lumbreV' || k === 'lumbreV2') Vis.lumbre(q.bx, q.by, q.bz, k === 'lumbreV2');
  else if (k === 'papelN') { r(0, .015, 0, .24, .006, .3, T.BLANCO, [.92, .88, .76], 0, .3); r(.04, .05, .05, .11, .08, .1, T.ROCA, [.5, .44, .36]); }
  else if (k === 'sedanR') Vis.sedan(q);
  else if (k === 'puestoV') { r(0, .5, 0, 3, 1, .8, T.TABLA, ma); r(0, 1.02, 0, 3.1, .06, .95, T.TABLA, os); for (const u of [-1.5, 1.5]) for (const v of [-.4, 1.5]) r(u, 1.2, -v, .07, 2.4, .07, T.TABLA, os); for (let i = 0; i < 6; i++) r(-1.3 + i * .52, 2.42, -.55, .52, .03, 2.2, T.LONA, i % 2 ? [.86, .8, .68] : [.62, .2, .14], 0, .1); for (let i = 0; i < 7; i++) r(-1.2 + i * .4, 1.14, .1 * Math.sin(i * 3), .24, .18 + .08 * (i % 3), .2, i % 2 ? T.METAL : T.TABLA, [[.7, .3, .16], [.5, .52, .3], [.8, .7, .4]][i % 3]); if (Cielo.noche > .35) r(0, 2.1, -.2, .1, .14, .1, T.BLANCO, [1, .78, .42], 130); }
  else if (k === 'camaV') { r(0, .2, 0, 1, .4, 2, T.TABLA, os); r(0, .46, 0, .96, .16, 1.95, T.COLCHON, [.72, .66, .56]); r(0, .58, -.72, .6, .12, .36, T.LONA, [.86, .82, .74]); r(0, .56, .3, 1, .06, 1.2, T.LONA, [.5, .26, .22]); for (const u of [-1, 1]) for (const v of [-1.2, 1.2]) r(u, 1.1, v, .06, 2.2, .06, T.TABLA, os); r(0, 2.22, 0, 2.3, .03, 2.7, T.LONA, [.78, .7, .54]); }
  else if (k === 'bancoV') { r(0, .84, 0, 1.8, .08, .75, T.TABLA, ma); for (const u of [-.8, .8]) for (const v of [-.3, .3]) r(u, .4, v, .08, .8, .08, T.TABLA, os); r(-.5, .97, .05, .3, .18, .2, T.METAL, ac); r(.3, .91, .1, .5, .05, .08, T.METAL, me, 0, .3); r(.6, .95, -.15, .2, .14, .2, T.METAL, [.6, .3, .2]); }
  else if (k === 'aguaV') { r(0, .55, 0, .1, 1.1, .1, T.METAL, [.5, .42, .34]); r(0, 1.05, .14, .07, .07, .3, T.METAL, me); r(0, 1.18, .06, .2, .04, .05, T.METAL, [.72, .2, .14]); r(0, .2, .32, .62, .4, .5, T.METAL, [.52, .56, .56]); r(0, .39, .32, .54, .02, .42, T.BLANCO, [.3, .44, .48]); }
  else if (k === 'rocolaV') { r(0, .7, 0, .9, 1.4, .6, T.TABLA, [.5, .24, .14]); r(0, 1.42, 0, .8, .2, .5, T.TABLA, [.5, .24, .14]); r(0, 1.05, .31, .66, .5, .02, T.BLANCO, [1, .72, .3], 70); r(0, .5, .31, .66, .5, .02, T.METAL, [.3, .28, .26]); for (const u of [-.42, .42]) r(u, .8, .31, .05, 1.2, .03, T.BLANCO, [.3, .9, .8], 60 + 30 * Math.sin(t * 2)); }
}
const E_ = id => !!(Mision.e && Mision.e.hechas[id]);

/* ───────── Plática ─────────
   Una franja abajo, sin detener el mundo. Cada renglón dura lo que dura su voz; tocar la pantalla lo adelanta.
   Un nodo es { l: [claves de voz], op: [[texto, nodo | función | null]], fin: función } */
const Platica = {
  q: null, hab: 0, n: null, i: 0, t: 0, dur: 0,
  div() { let d = this.d; if (d) return d; d = this.d = document.createElement('div'); d.id = 'plat'; d.innerHTML = '<div class="pl"><b></b><p></p><div class="po"></div></div>'; document.body.appendChild(d); d.addEventListener('pointerdown', e => { e.preventDefault(); e.stopPropagation(); const b = e.target.closest('button'); if (b) return this.toca(+b.dataset.i); if (this.hab && this.t > .25) this.sigue(); }); return d; },
  abre(q, n) {
    if (this.q || Mec.act || P.muerto || J.cine || UI.pan) return; const h = Vec.act.get(q); if (!h) return; this.q = q; this.div().className = 'on'; document.body.classList.add('platica'); C.soltar(); P.lin0 = 0; if (Radio.act && !Radio.act.o.fin) { Radio.act = null; Radio.cola.length = 0; Son.callaVoz(); UI.sub(null); Manos.radio(false); } Son.pon('ui', { v: .35, seco: 1 }); this.pon(n || raizDe(q));
  },
  pon(n) { if (typeof n === 'function') n = n(); if (!n) return this.cierra(); this.n = n; this.i = -1; this.d.querySelector('.po').innerHTML = ''; this.sigue(); },
  sigue() {
    const n = this.n, L = n.l || []; this.i++; if (this.i >= L.length) { this.hab = 0; Son.callaVoz(); if (n.ya) { const f = n.ya; n.ya = null; f(); if (this.n !== n || !this.q) return; } if (!n.op || !n.op.length) return this.cierra(); this.opciones(); return; }
    const k = L[this.i]; this.hab = 1; this.t = 0; this.dur = (TX[k] || '').length * .058 + 1.2; const y = this.n, i = this.i; this.d.querySelector('b').textContent = QUIEN(k); this.d.querySelector('p').textContent = TX[k] || k; Son.callaVoz(); Son.voz1(k, { cru: 1 }).then(d => { if (d && this.n === y && this.i === i) this.dur = Math.max(d + .3, this.t + .1); }); if (/^ta_/.test(k) && !Son.crudo[k]) Son.lazo('voz', 'estatica', .1, 1, Son.efe); else Son.lazo('voz', '', 0); const h = Vec.act.get(this.q); if (h && n.g && n.g[i]) h.p.gesto(n.g[i]);
  },
  opciones() { this.d.querySelector('.po').innerHTML = this.n.op.map((o, i) => `<button data-i="${i}">${esc(o[0])}</button>`).join(''); },
  toca(i) { const o = this.n.op && this.n.op[i]; if (!o) return; Son.pon('ui', { v: .45, seco: 1 }); let r = o[1]; if (typeof r === 'function') r = r(); if (r && (r.l || r.op)) this.pon(r); else this.cierra(); },
  cierra(ya) { if (!this.q && !ya) return; const n = this.n; this.q = null; this.n = null; this.hab = 0; if (this.d) this.d.className = ''; document.body.classList.remove('platica'); if (Son.ctx) { Son.callaVoz(); Son.lazo('voz', '', 0); } if (n && n.fin && !ya) n.fin(); },
  paso(dt) {
    if (!this.q) return; const h = Vec.act.get(this.q); if (!h || P.muerto || Ent.hostiles > 0 && Vec.susto > 2.4 && (this.tm = (this.tm || 0) + dt) > .8 || Math.hypot(h.x - P.x, h.z - P.z) > 6) { this.n = null; return this.cierra(); } if (!(Ent.hostiles > 0)) this.tm = 0; this.t += dt; if (this.hab && this.t > this.dur) this.sigue(); if (!this.q) return;
    // La vista se acomoda sola hacia su cara
    const dx = h.x - P.x, dz = h.z - P.z, D = Math.hypot(dx, dz) || 1, y = h.y + (h.sube || 0) + (h.p.P[16] || 1.5) + .04, a = Math.atan2(-dx, -dz), b = Math.atan2(y - P.y - P.ojo, D), k = 1 - Math.exp(-dt * 4.5); if (!P.auto) { const no = J.hora < 6.2 || J.hora > 18.8 ? 1 : .8; Vis.cerca(h.x - dx / D * 1.7 + dz / D * 1.1, y + .5, h.z - dz / D * 1.7 - dx / D * 1.1, 0xffe6c8, .62 * no); } P.ry += difAng(P.ry, a) * k; P.rx += (b - P.rx) * k;
  }
};

// ── Lo que dice cada quien según lo que esté pasando ──
function raizDe(q) {
  const E = Mision.e, D = Vec.Q[q], s = E.act && Mision.pasos(E.act)[E.paso]; if (s && s.hab === q) return DLG[s.nodo](E.d[E.act]);
  if (!D) return { l: [suelta(q)] }; const f = E.v.f, p = D.pre || q.slice(0, 2), I = DLG['i_' + q]; if (I && !f['c_' + q]) return Object.assign(I(), { ya: () => Mision.sella('c_' + q, 1) }); return menuDe(q);
}
function menuDe(q, l) {
  const E = Mision.e, id = Seg.toca(q), op = []; if (id && E.act !== id) op.push([E.disp[id] ? 'Sobre lo que me pediste…' : '¿Qué necesitas?', () => { const n = Seg.EN[q] + '_' + id.slice(-1); return { l: [n], op: [['Yo me encargo.', () => { if (E.act === id) return; Mision.activa(id); }], ['Ahorita no puedo.', () => { Mision.ofrece(id); UI.aviso('Queda marcado en el mapa, sin prisa'); }]] }; }]);
  const X = DLG['m_' + q]; if (X) op.push(...X()); op.push(['¿Cómo va todo?', () => menuDe(q, [Seg.rato(q)])]); op.push(['Ahí nos vemos.', null]); return { l: l || (id && E.act === id ? [Seg.rato(q)] : []), op };
}
