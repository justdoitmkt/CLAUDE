'use strict';
/* ───────── Enemigos y compañeros en equipo ─────────
   A cada enemigo lo mueve un solo teléfono: el de la persona que tiene más cerca o la que le pegó. Los demás lo ven como títere (e.rem = quién lo mueve).
   Cuando cambia de presa, cambia de teléfono con todo su estado: así persigue, dispara y muerde sin retraso a quien tiene enfrente.
   Los balazos a un títere viajan a quien lo mueve; la muerte vuelve a todos con el mismo golpe, y el cadáver y su botín son los mismos. */
const EST = ['quieto', 'va', 'caza', 'rina'], ARS = Object.keys(AR), eqN = v => Math.round(v * 100) / 100;
const FIC = 'ti x y z a hp max est arma bal gra clave casa piso rad zk sem corre corre2 vm vl lado ax az con sabe dx dz tE fijo bus uv hor boz'.split(' ');
const eqD = (a, b) => Math.hypot(a.x - b.x, a.z - b.z) + Math.abs(a.y - b.y) * 2;
Object.assign(Eq, {
  efe: [], cap: 0, vis: 0, tEf: 0, tTu: 0, tFo: 0, tEs: 0, nEs: 0, limpia: 0,
  // ── Quién manda en qué ──
  vivo(j) { return this.esta(j) && !j.muerto && j.y > -900; },
  sigId() { return 8 * (++this.nE) + this.yo; },
  // De un grupo que anda junto, solo uno hace nacer enemigos: la población es la de siempre, no se multiplica por jugador
  lider() { if (P.muerto) return !this.gente().some(j => this.vivo(j) && Math.hypot(j.x - P.x, j.z - P.z) < 90); for (const j of this.gente()) if (j.i < this.yo && this.vivo(j) && Math.hypot(j.x - P.x, j.z - P.z) < 90) return false; return true; },
  ficha0(e) { const o = { id: e.id, ep: e.ep || 0, mod: e.pk.slice(0, -1), tin: +e.pk.slice(-1), s: +e.c.m.scale.x.toFixed(3) }; for (const k of FIC) { const v = e[k]; if (v !== undefined && v !== null && typeof v !== 'function') o[k] = typeof v === 'number' ? (Number.isFinite(v) ? +v.toFixed(3) : 60) : v; } return o; },
  busca(id) { return Ent.l.find(e => e.id === id) || null; },
  // Hace aparecer al títere, igual en cuerpo, ropa y arma
  crea_(f) { const o = {}; for (const k of FIC) if (f[k] !== undefined && !'ti x y z hp max uv'.split(' ').includes(k)) o[k] = f[k]; const e = Ent.sacar(f.ti, f.x, f.y, f.z, Object.assign(o, { id: f.id, mod: f.mod, tin: f.tin, esc: f.s })); if (!e) return null; e.hp = f.hp; e.max = f.max; e.ep = f.ep; e.uv = f.uv || null; if (f.bal !== undefined) e.bal = f.bal; return e; },
  aTitere(e, i) { if (e.g) { e.g.m = e.g.m.filter(w => w !== e); e.g = null; } e.rem = i; e.bf = []; e.tv = performance.now(); e.pega = undefined; e.cb = e.rol = e.fa = null; e.ob = null; e.ruta = null; e.lan = 0; e.car = 0; e.pre = 0; },
  aMio(e, f) { if (f) { for (const k of FIC) if (f[k] !== undefined && k !== 'ti') e[k] = f[k]; } e.rem = undefined; e.bf = null; e.sty = undefined; e.g = null; e.cb = null; e.rol = null; e.fa = null; e.ob = null; e.pega = undefined; e.ruta = null; e.tV = Math.random() * .1; e.tCe = performance.now() + 2200; e.lan = 0; e.car = 0; e.rit = undefined; e.gra0 = J.t; if (e.est === 'rina') e.est = 'va'; e.vy = 0; for (const j of this.j.values()) j.sabe.delete(e.id); },
  cede(e, j) { e.ep = (e.ep || 0) + 1; Red.di({ k: 'ec', f: this.ficha0(e) }, j.i); j.sabe.delete(e.id); this.aTitere(e, j.i); },
  // ¿Puede seguirlo ese compañero? Los que viven en un piso solo existen para quien está en el edificio
  puede(e, j) { if (e.piso) { const E = Sec.edificio(j.x, j.z, .5); return !!E && E.id === e.piso.split(':')[0]; } return Math.hypot(e.x - j.x, e.z - j.z) < 105; },
  suelto: e => !(e.ruta || e.brinco > 0 || e.pega !== undefined || e.lan > 0 || e.car > 0 || e.pre > 0),
  // Al irse de aquí, dormir la pantalla o morir: lo que otro pueda seguir, pasa a sus manos
  hereda(e) { let m = null, md = 1e9; for (const j of this.gente()) { if (!this.vivo(j) || !this.puede(e, j)) continue; const d = eqD(e, j); if (d < md) { md = d; m = j; } } if (!m) return false; this.cede(e, m); return true; },
  reparte() { for (const e of Ent.l.slice()) if (e.rem === undefined && e.hp > 0) this.hereda(e); },
  // Quien lo movía ya no está: lo toma el de número menor que lo tenga cerca
  adopta(i) { for (const e of Ent.l.slice()) if (e.rem === i) this.huerfano(e); if (this.guiaI === i) this.tH = 0; },
  huerfano(e) { let m = P.muerto || Math.hypot(e.x - P.x, e.z - P.z) > 140 ? 99 : this.yo; for (const j of this.gente()) if (j.i !== e.rem && j.i < m && this.vivo(j) && Math.hypot(e.x - j.x, e.z - j.z) < 130) m = j.i; if (m === this.yo) { e.ep = (e.ep || 0) + 1; this.aMio(e); } else if (m === 99) { const i = Ent.l.indexOf(e); if (i >= 0) this.saca(e, i); } else { e.rem = m; e.tv = performance.now() + 1500; } },
  saca(e, i) { this.limpia++; Ent.quitar(e, i); this.limpia--; },
  turno() {
    const t = performance.now(), G_ = this.gente().filter(j => this.vivo(j)); for (const e of Ent.l.slice()) {
      if (e.rem !== undefined) { const j = this.j.get(e.rem); if (!j || !this.esta(j) || t - e.tv > 4000) this.huerfano(e); continue; } if (e.hp <= 0 || !G_.length || t < (e.tCe || 0) || !this.suelto(e)) continue;
      const d = P.muerto ? 1e3 : eqD(e, P), ca = e.est === 'caza' && e.ve; let m = null, mv = 1e9; for (const j of G_) { if (!this.puede(e, j)) continue; const q = eqD(e, j) * (e.at === j.i && t - e.tAt < 4000 ? .4 : 1); if (q < mv) { mv = q; m = j; } } if (m && mv < (ca ? d * .62 - 3 : d * .75 - 5)) this.cede(e, m);
    }
  },

  // ── Lo que ve cada quien: altas, fotos y bajas ──
  reparteFotos() {
    this.nEs++; const T_ = Math.round(performance.now()); for (const j of this.gente()) {
      if (j.y < -900) continue; let L = []; const X = []; for (const e of Ent.l) { if (e.rem !== undefined || e.hp <= 0) continue; const d = Math.hypot(e.x - j.x, e.z - j.z), s = j.sabe.has(e.id); if (d < 125 || s && d < 150) { if (!s) { Red.di({ k: 'ea', f: this.ficha0(e) }, j.i); j.sabe.set(e.id, 1); } else if (!(e.est === 'quieto' && e.vel < .08 && !(e.gol > 0) && (this.nEs + e.id) % 6)) { L.push([e.id, eqN(e.x), eqN(e.y), eqN(e.z), eqN(e.a), EST.indexOf(e.est) | (e.rec > 0 ? 4 : 0) | (e.lan > 0 ? 8 : 0) | (e.car > 0 ? 16 : 0) | (e.pre > 0 ? 32 : 0) | (e.ve ? 64 : 0) | (e.brinco > 0 ? 128 : 0), Math.round((e.ag || 0) * 10), Math.round((e.apu_ || 0) * 10), Math.round((e.gol || 0) * 10), Math.round(e.hp), Math.round((e.ps || 0) * 10), Math.round((e.pc || 0) * 10)]); if (L.length > 13) { Red.ya({ k: 'es', t: T_, l: L }, j.i); L = []; } } } else if (s) { X.push(e.id); j.sabe.delete(e.id); } } if (L.length) Red.ya({ k: 'es', t: T_, l: L }, j.i); if (X.length) Red.di({ k: 'eb', l: X }, j.i);
      for (const c of Ent.cue) if (!j.cad.has(c.id) && c.obj && !c.obj.ido && Math.hypot(c.x - j.x, c.z - j.z) < 110) { j.cad.add(c.id); if (c.rem0 !== j.i) Red.di({ k: 'cu', f: this.ficha0(c), m: c.obj.mis, b: c.obj._b, sa: c.obj.sinArma }, j.i); }
    }
  },
  r_ea(m, j) {
    const f = m.f, e = this.busca(f.id); if (Ent.cue.some(c => c.id === f.id)) return; if (e) { const ep = e.ep || 0; if (e.rem === undefined) { if (f.ep > ep || f.ep === ep && j.i < this.yo) { this.aTitere(e, j.i); e.ep = f.ep; } else j.sabe.delete(e.id); } else if (f.ep >= ep) { e.rem = j.i; e.ep = f.ep; e.tv = performance.now(); } return; }
    // Dos teléfonos poblaron el mismo cuarto a la vez: vale el del número menor
    if (f.clave) { const o = f.id % 8, mi = Ent.l.filter(w => w.clave === f.clave && w.id % 8 !== o); if (mi.length) { if (mi[0].id % 8 < o) return; for (const w of mi) { const i = Ent.l.indexOf(w); if (i >= 0) this.saca(w, i); } } } const n = this.crea_(f); if (n) { this.aTitere(n, j.i); n.ep = f.ep; if (f.hor && Ent.hQ > 0) Ent.hQ--; }
  },
  r_es(m, j) {
    const t = performance.now(), o = t - m.t; j.offE = j.offE === undefined ? o : o < j.offE ? o : j.offE + Math.min(2, (o - j.offE) * .02); for (const q of m.l) { const e = this.busca(q[0]); if (!e || e.rem !== j.i) continue; e.tv = t; const B = e.bf; if (B.length && B[B.length - 1][0] >= m.t) continue; B.push([m.t, q[1], q[2], q[3], q[4]]); if (B.length > 8) B.shift(); const f = q[5]; e.est = EST[f & 3]; e.ve = !!(f & 64); if (f & 4) { if (!(e.rec > 0)) { const A = AR[e.arma]; e.rec = e.recT = A ? (A.rt === 'cartucho' ? 2.2 : A.rec + .5) : 1; } } else e.rec = 0; if (f & 8) { if (!(e.lan > 0)) e.lan = .95; } else e.lan = 0; e.car = f & 16 ? 1 : 0; e.pre = f & 32 ? .5 : 0; e.brinco = f & 128 ? .1 : 0; e.ag = q[6] / 10; e.apu_ = q[7] / 10; if (q[8] / 10 > (e.gol || 0) + .25) e.gol = q[8] / 10; e.hp = Math.max(1, q[9]); e.ps = q[10] / 10; e.pc = q[11] / 10; }
  },
  r_eb(m, j) { for (const id of m.l) { const e = this.busca(id); if (e && e.rem === j.i) this.saca(e, Ent.l.indexOf(e)); } },
  r_ec(m) { const f = m.f; let e = this.busca(f.id); if (Ent.cue.some(c => c.id === f.id)) return; if (e && e.rem === undefined && (e.ep || 0) >= f.ep) return; if (!e) e = this.crea_(f); if (!e) return; this.aMio(e, f); e.ep = f.ep; const E = Nav.nivel(e.x, e.y, e.z); e.E = E.E; e.fl = E.f; if (P.muerto || this.aus) this.hereda(e); },
  // Mueve al títere entre las dos últimas fotos
  titere(e, i, dt) {
    const j = this.j.get(e.rem), B = e.bf, x0 = e.x, z0 = e.z; if (B && B.length && j && j.offE !== undefined) { const T_ = performance.now() - j.offE - 130; let a = B[0], b = B[B.length - 1]; if (T_ >= b[0]) { const p = B[B.length - 2], u = p ? Math.min(180, T_ - b[0]) / Math.max(40, b[0] - p[0]) : 0; e.x = b[1] + (p ? (b[1] - p[1]) * u : 0); e.z = b[3] + (p ? (b[3] - p[3]) * u : 0); e.y = b[2]; e.a += difAng(e.a, b[4]) * Math.min(1, dt * 14); } else { for (let k = B.length - 1; k > 0; k--) if (B[k - 1][0] <= T_) { a = B[k - 1]; b = B[k]; break; } const u = lim((T_ - a[0]) / Math.max(1, b[0] - a[0]), 0, 1); e.x = mez(a[1], b[1], u); e.y = mez(a[2], b[2], u); e.z = mez(a[3], b[3], u); e.a = a[4] + difAng(a[4], b[4]) * u; } }
    const k = Math.min(1, dt * 10), vx = (e.x - x0) / Math.max(dt, .004), vz = (e.z - z0) / Math.max(dt, .004), v = Math.hypot(vx, vz); if (v < 25) { e.vx += (vx - e.vx) * k; e.vz += (vz - e.vz) * k; } e.vel = Math.hypot(e.vx, e.vz); e.d = Math.hypot(P.x - e.x, P.z - e.z); e.dy = P.y - e.y; e.gol = Math.max(0, (e.gol || 0) - dt * 2.6); if (e.rec > 0) e.rec = Math.max(.01, e.rec - dt); if (e.lan > 0) e.lan = Math.max(.01, e.lan - dt); if (e.d > 200) { this.saca(e, i); return false; } Ent.pose(e, dt); return true;
  },

  // ── Daño y muerte ──
  limpiaO(o) { const r = {}; for (const k of ['cab', 'mc', 'cc', 'fuego', 'exp', 'emp', 'dx', 'dy', 'dz', 'arma', 'fz']) if (o[k] !== undefined && typeof o[k] !== 'object') r[k] = typeof o[k] === 'number' ? +o[k].toFixed(3) : o[k]; return r; },
  golpe0(e, d, o) { const t = e.t; if (o.cab) d *= t.casco ? 1.7 : t.jefe ? 1.8 : (o.mc || 2.6); if (e.est !== 'caza' && !(e.con > .7) && !o.fuego) d *= o.cc && !t.jefe ? 4 : 1.6; return d; },
  sacude(e, d, o) { if (o.fuego) return; const t = e.t, s = Math.sin(e.a), c = Math.cos(e.a), F = (o.dx || 0) * s + (o.dz || 0) * c, L = (o.dx || 0) * c - (o.dz || 0) * s, q = Math.min(7, 1.6 + d * .045 + (o.emp || 0) * 2) * (t.jefe ? .3 : 1); if (o.cab) { e.vsc = (e.vsc || 0) + F * q * 2.4; e.vsx = (e.vsx || 0) + F * q * .5; } else e.vsx = (e.vsx || 0) + F * q; e.vsz = (e.vsz || 0) - L * q; },
  danoRem(e, d, o) { if (e.hp <= 0 || this.enOp) return 0; const q = this.golpe0(e, d, o); Red.di({ k: 'ed', i: e.id, d: +d.toFixed(2), q: this.yo, o: this.limpiaO(o) }, e.rem); this.sacude(e, q, o); e.hp = Math.max(1, e.hp - q); return q; },
  r_ed(m, j) {
    const e = this.busca(m.i); if (!e) return; if (e.rem !== undefined) { if (e.rem !== j.i && this.j.has(e.rem)) Red.di(m, e.rem); return; } const o = m.o, d = this.golpe0(e, m.d, o), t = e.t, T_ = this.j.get(m.q); e.hp -= d; e.tHp = J.t; e.at = m.q; e.tAt = performance.now(); this.sacude(e, d, o); if (Math.random() < .35) Ent.voz(e, t.hum ? 2 : 1, .7); if (!o.fuego && e.d < 60) Part.rafaga(e.x - (o.dx || 0) * .15, e.y + t.h * .7, e.z - (o.dz || 0) * .15, 6, e.ti === 'alacran' ? 'polvo' : 'sangre', o.dx, .2, o.dz);
    if (e.hp <= 0) return Ent.matar(e, Object.assign(o, { otro: 1, por: m.q })); e.atu = Math.max(e.atu, Math.min(.5, d / t.hp * .5) * t.emp + (o.emp || 0) * .3 * t.emp); const k = Math.min(5, d * .05 + (o.emp || 0) * 3) * t.emp; e.vx += (o.dx || 0) * k; e.vz += (o.dz || 0) * k; if (t.hum) e.sup = Math.min(1.4, (e.sup || 0) + .3); if (!T_) return;
    if (e.est !== 'caza' || !e.ve) { e.uv = { x: T_.x, y: T_.y, z: T_.z }; e.est = 'caza'; e.con = 1; e.sabe = Math.max(e.sabe || 0, t.jefe ? 90 : 12); e.tSin = 0; if (this.vivo(T_) && this.puede(e, T_) && this.suelto(e)) this.cede(e, T_); }
  },
  hiereRem(w, d, de, dx, dz, o) { if (w.hp <= 0) return; Red.di({ k: 'eh', i: w.id, d: +d.toFixed(1), de: de ? de.id : 0, x: eqN(dx), z: eqN(dz), o: o && this.limpiaO(o) }, w.rem); },
  r_eh(m) { const w = this.busca(m.i); if (w && w.rem === undefined) Ent.hiere(w, m.d, this.busca(m.de), m.x, m.z, m.o || {}); },
  // Lo llama Ent.matar al final. Regresa true: aquí ya se repartió la experiencia y el aviso a la misión
  murio(e, o) {
    if (this.rxE) { if (o.por === this.yo) P.mato(e, o); return true; } const mio = o.por === undefined && !o.otro, q = this.limpiaO(o); q.otro = 1; q.por = mio ? this.yo : o.por === undefined ? -1 : o.por;
    for (const j of this.gente()) { j.cad.add(e.id); if (j.sabe.delete(e.id)) Red.di({ k: 'em', i: e.id, x: eqN(e.x), y: eqN(e.y), z: eqN(e.z), a: eqN(e.a), vx: eqN(e.vx), vz: eqN(e.vz), o: q }, j.i); else j.cad.delete(e.id); }
    if (mio) P.mato(e, o); if (this.guiaI === this.yo) this.matoMis(e); else Red.di({ k: 'mm', i: e.id, ti: e.ti }, this.guiaI); return true;
  },
  r_em(m, j) { const e = this.busca(m.i); if (!e) return; j.cad.add(m.i); Object.assign(e, { x: m.x, y: m.y, z: m.z, a: m.a, vx: m.vx, vz: m.vz }); this.rxE = 1; try { Ent.matar(e, m.o); } finally { this.rxE = 0; } },
  r_cu(m, j) { if (this.busca(m.f.id) || Ent.cue.some(c => c.id === m.f.id)) return; const e = this.crea_(m.f); if (!e) return; e.rem0 = j.i; j.cad.add(e.id); this.rxE = 1; try { Ent.matar(e, { otro: 1, por: -1 }); } finally { this.rxE = 0; } if (m.m) { e.obj.mis = m.m; e._mi = 1; } if (m.b) e.obj._b = m.b; if (m.sa) e.obj.sinArma = true; },
  r_cm(m) { const c = Ent.cue.find(c => c.id === m.i); if (c) { c.obj.mis = m.m; c._mi = 1; } },

  // ── Ruido, sonidos, balas y explosiones ──
  suena(q) { if (this.efe.length < 60) this.efe.push(q); },
  mandaEfe() { const L = this.efe; if (!L.length) return; this.efe = []; for (const j of this.gente()) { const M = L.filter(q => Math.hypot(q[1] - j.x, q[3] - j.z) < 230); for (let i = 0; i < M.length; i += 20) Red.ya({ k: 'ef', l: M.slice(i, i + 20) }, j.i); } },
  r_ef(m, j) {
    for (const q of m.l) { const c = q[0]; if (c === 's') Son.pon(q[4], { x: q[1], y: q[2], z: q[3], v: q[5], al: q[6], r: q[7] }); else if (c === 'd') Son.dice(q[4], { x: q[1], y: q[2], z: q[3], v: q[5], al: q[6], r: q[7], fijo: 1 }); else if (c === 'n') Ent.ruido(q[1], q[3], q[4], q[5] ? this.busca(q[5]) || undefined : undefined);
      else if (c === 't') { Son.tiro(q[4], q[5], { x: q[1], y: q[2], z: q[3], al: q[6], dentro: !!q[7] }); if (q[8]) { Part.una(q[1], q[2], q[3], 0, 0, 0, 7, 4, 1.2, .9, .5, .05); let w = null, d = 2.2; for (const e of Ent.l) { const D = Math.hypot(e.x - q[1], e.z - q[3]); if (e.rem !== undefined && D < d) { d = D; w = e; } } if (w) { w.ret = 1; w.tiro = J.t; } } } else if (c === 'l') Trazas.pon(q[1], q[2], q[3], q[4], q[5], q[6]); }
  },
  // Mi balazo: lo oyen, lo ven y lo sienten los enemigos de los demás
  bala(a, L) { const s = a.sil && AR[a.id].sil ? 1 : 0, m = { k: 'ti', a: ARS.indexOf(a.id), s, o: [eqN(P.x), eqN(P.y + P.ojo), eqN(P.z)], l: L.map(q => q.map(eqN)) }; for (const j of this.gente()) if (Math.hypot(j.x - P.x, j.z - P.z) < 260) Red.ya(m, j.i); },
  r_ti(m, j) {
    const id = ARS[m.a], A = AR[id], [ox, oy, oz] = m.o; if (!A) return; const b = _eqv.set(ox, oy - .15, oz); if (j.cu && j.cu.m.visible) { j.cu.tira(); j.cu.boca(b); } Son.tiro(m.s ? 'silenciado' : A.son, m.s ? .1 : A.dmg > 90 || A.perd ? 1 : A.cl === 'fusil' || A.cl === 'pesada' ? .6 : .4, { x: b.x, y: b.y, z: b.z, al: m.s ? 30 : 200, dentro: !!Sec.dentro(ox, oy, oz) }); if (!m.s) { Part.una(b.x, b.y, b.z, 0, 0, 0, 7, 4, 1.2, .9, .5, .05); if (j.d < 24) G.dest = { x: b.x, y: b.y, z: b.z, t: .05 }; }
    for (const [x, y, z] of m.l) { Trazas.pon(b.x, b.y, b.z, x, y, z, 1); const l = Math.hypot(x - ox, y - oy, z - oz) || 1, dx = (x - ox) / l, dy = (y - oy) / l, dz = (z - oz) / l; Ent.silba(ox, oy, oz, dx, dy, dz, l); if (j.d < 70) { const r = rayo(ox, oy, oz, dx, dy, dz, l + .25, B => B.t === 'vent'); if (r && Math.abs(r.d - l) < .3) impacto(r, dx, dy, dz, .6); } }
  },
  ges(t) { for (const j of this.gente()) Red.ya({ k: 'go', t }, j.i); }, r_go(m, j) { if (j.cu) j.cu.golpe(m.t); },
  // Granadas, lumbre y explosiones: se ven en todos lados y las resuelve quien las aventó
  vuelan() { for (const p of Ent.pro) if (!p.vis && !p._en) { p._en = 1; this.todos({ k: 'pr', q: p.q, p: [p.x, p.y, p.z, p.vx, p.vy, p.vz].map(eqN), t: +p.t.toFixed(2), g: p.g }); } for (const f of Ent.fue) if (!f.vis && !f._en) { f._en = 1; this.todos({ k: 'fu', p: [f.x, f.y, f.z].map(eqN), r: +f.r.toFixed(2), t: +f.t.toFixed(1) }); } },
  r_pr(m, j) { const [x, y, z, vx, vy, vz] = m.p; Ent.pro.push({ q: m.q, x, y, z, vx, vy, vz, t: m.t, g: m.g, vis: 1 }); if (j.cu && Math.hypot(j.x - x, j.z - z) < 1.6 && m.q !== 'roca') j.cu.golpe('lanza'); },
  r_fu(m) { const [x, y, z] = m.p; Son.pon('molotov', { x, y, z, al: 60 }); Ent.fue.push({ x, y, z, r: m.r, t: m.t, vis: 1 }); },
  r_ex(m) { const [x, y, z] = m.p; explota(x, y, z, m.r, m.d, { vis: 1, en: m.e }); },

  // ── Compañeros ──
  fotos(t) {
    if (t < this.tFo || P.x === undefined) return; this.tFo = t + 62; const A = P.auto, a = P.arma, R = P.rec, M = Mec.act, f = (P.aga ? 1 : 0) | (P.corre ? 2 : 0) | (P.suelo ? 4 : 0) | (P.adsV > .5 ? 8 : 0) | (P.desl > 0 ? 16 : 0) | (A ? 32 : 0) | (P.muerto ? 64 : 0) | (this.cama ? 128 : 0) | (M ? 256 : 0) | (P.camb ? 512 : 0) | (a.sil ? 1024 : 0) | (a.mira ? 2048 : 0) | (P.lin ? 4096 : 0) | (Manos.ocupa ? 8192 : 0), m = { k: 'p', t: Math.round(t), p: [P.x, P.y, P.z, P.ry, P.rx, P.vx, P.vz].map(eqN), f, a: ARS.indexOf(a.id), h: Math.round(P.hp / P.hpMax * 100) }; if (R) { m.r = +(R.t / R.d).toFixed(2); m.rd = +R.d.toFixed(2); } if (A) m.v = [A.x, A.y, A.z, A.a, A.px, A.rz, A.v].map(eqN).concat(Math.round(A.rpm)); if (this.cama) m.c = [this.cama.x, this.cama.y, this.cama.z].map(eqN);
    this.nFo = (this.nFo || 0) + 1; for (const j of this.gente()) { const l = Math.hypot(j.x - P.x, j.z - P.z) > 260 ? 8 : j.r && !j.r.dir ? 2 : 1; if (this.nFo % l === 0) Red.ya(m, j.i); }
  },
  r_p(m, j) { const t = performance.now(), o = t - m.t; j.offP = j.offP === undefined ? o : o < j.offP ? o : j.offP + Math.min(2, (o - j.offP) * .02); const B = j.bf; if (B.length && B[B.length - 1].t >= m.t) return; B.push(m); if (B.length > 10) B.shift(); if (j.y < -900) { j.x = m.p[0]; j.y = m.p[1]; j.z = m.p[2]; } j.tV = t; j.hp = m.h; j.muerto = !!(m.f & 64); j.f = m.f; j.am = ARS[m.a]; },
  interp(j) {
    const B = j.bf, T_ = performance.now() - j.offP - 115; let a = B[B.length - 1], b = a, u = 0; for (let k = B.length - 1; k > 0; k--) if (B[k - 1].t <= T_) { a = B[k - 1]; b = B[k]; break; } if (T_ < B[0].t) a = b = B[0]; if (a !== b) u = lim((T_ - a.t) / Math.max(1, b.t - a.t), 0, 1.6); const s = j.s || (j.s = {}), p = a.p, q = b.p, sal = Math.hypot(p[0] - q[0], p[2] - q[2]) > 9; if (sal) u = 1;
    s.x = mez(p[0], q[0], u); s.y = mez(p[1], q[1], Math.min(1, u)); s.z = mez(p[2], q[2], u); const ry = p[3] + (q[3] - p[3]) * Math.min(1, u); s.a = ry + Math.PI; s.ry = ry; s.rx = mez(p[4], q[4], Math.min(1, u)); s.vx = mez(p[5], q[5], Math.min(1, u)); s.vz = mez(p[6], q[6], Math.min(1, u)); if (a.v && b.v) { const v = a.v, w = b.v; s.v = [mez(v[0], w[0], u), mez(v[1], w[1], Math.min(1, u)), mez(v[2], w[2], u), v[3] + difAng(v[3], w[3]) * Math.min(1, u), mez(v[4], w[4], u), mez(v[5], w[5], u), w[6], w[7]]; } else s.v = b.v || null; return [s, b];
  },
  figuras(t, dt) {
    for (const j of this.j.values()) {
      if (!j.listo || !j.bf.length) { if (j.cu) j.cu.m.visible = false; this.suVochoDe(j, null, dt); continue; } const [s, b] = this.interp(j), f = b.f; j.x = s.x; j.y = s.y; j.z = s.z; j.ry = s.ry; j.d = Math.hypot(s.x - P.x, s.z - P.z); this.suVochoDe(j, s, dt); const ve = !j.aus && j.d < 190 && Companero.g; if (!ve) { if (j.cu) j.cu.m.visible = false; continue; } if (!j.cu) { j.cu = new Companero(j.i); G.escena.add(j.cu.m); } const c = j.cu; c.m.visible = true; j.ac = (j.ac || 0) + dt; if (j.d > 70 && (this.nEs + j.i) % 2) continue; const h = j.ac; j.ac = 0;
      const S = j.S || (j.S = {}); Object.assign(S, { x: s.x, y: s.y, z: s.z, a: s.a, rx: s.rx, vx: s.vx, vz: s.vz, aga: !!(f & 1), corre: !!(f & 2), suelo: !!(f & 4), ads: f & 8 ? 1 : 0, desl: !!(f & 16), auto: f & 32 ? 1 : 0, muerto: !!(f & 64), cama: !!(f & 128), mec: !!(f & (256 | 8192)), camb: !!(f & 512), sil: !!(f & 1024), mira: !!(f & 2048), arma: j.am || 'punos', rec: b.r || 0, recD: b.rd || 0 }); if (S.auto && s.v) { S.x = s.v[0]; S.y = s.v[1]; S.z = s.v[2]; S.a = s.v[3]; } else if (S.cama && b.c) { S.x = b.c[0]; S.y = b.c[1] + .06; S.z = b.c[2]; } c.paso(h, S);
      // Sus pasos
      if (f & 4 && !(f & (32 | 128)) && j.d < 26) { const v = Math.hypot(s.vx, s.vz); if (v > .6) { j.psd = (j.psd || 0) + v * h; if (j.psd > (v > 5 ? 2.2 : 1.55)) { j.psd = 0; Son.pon(pisada(s.x, s.y, s.z), { x: s.x, y: s.y, z: s.z, al: 22, v: f & 1 ? .2 : v > 5 ? .6 : .4, rv: .08 }); } } }
    }
  },
  // El Vocho de cada quien, pintado de su color: estacionado estorba como cualquier coche; el tuyo es el único que puedes manejar
  matVocho(i) { const L = this.mV || (this.mV = []); if (L[i]) return L[i]; const M = Modelos.t.vocho.mat, m = lucir(new THREE.MeshLambertMaterial({ map: M.map, vertexColors: M.vertexColors, color: new THREE.Color(EQ_COL[i % 6]).lerp(new THREE.Color(1, 1, 1), .25) }), .75, 46, .5); return L[i] = m; },
  suVochoDe(j, s, dt) {
    const v = s && s.v, c = v || j.co; if (!c) { if (j.vm) j.vm.visible = false; this.suelta(j); j.vo = null; Son.lazo('vr' + j.i, 'vw_medio', 0); return; } const x = v ? v[0] : c.x, y = v ? v[1] : c.y, z = v ? v[2] : c.z, a = v ? v[3] : c.a; if (!j.vm) { const m = j.vm = new THREE.Mesh(Modelos.t.vocho.g, this.matVocho(j.i)); m.castShadow = m.receiveShadow = true; m.rotation.order = 'YXZ'; Sombra.bajo(m, .86); G.escena.add(m); } const m = j.vm, d = Math.hypot(x - P.x, z - P.z); m.visible = d < 260; m.position.set(x, y, z); m.rotation.set(v ? v[4] : 0, a, v ? v[5] : 0); const o = j.vo || (j.vo = { t: 'vochoDe', id: 'vd' + j.i }); o.n = 'Vocho de ' + j.n; o.x = x; o.y = y + .9; o.z = z; o.a = a;
    if (v) { this.suelta(j); const t = lim(((v[7] || 800) - 800) / 3600, 0, 1); Son.lazo('vr' + j.i, t < .12 ? 'vw_ralenti' : t < .6 ? 'vw_medio' : 'vw_alto', lim(1 - d / 70, 0, 1) ** 1.6 * .8, t < .12 ? v[7] / 850 : t < .6 ? v[7] / 2300 : v[7] / 3700, Son.efe); return; } Son.lazo('vr' + j.i, 'vw_medio', 0);
    const S = Sec.en(x, z), k = x.toFixed(1) + ',' + z.toFixed(1); if (S && !S.n && (j._s !== S || j._k !== k)) { this.suelta(j); if (Math.hypot(P.x - x, P.z - z) < 2.3 && !P.auto) return; j._s = S; j._k = k; j._cj = []; for (const u of [-1.35, 0, 1.35]) { const X = x + Math.sin(a) * u, Z = z + Math.cos(a) * u, q = caj(X - .68, y, Z - .68, X + .68, y + (u ? 1 : 1.45), Z + .68, 'cosa', T.METAL); j._cj.push(q); S.rej.mete(q); } }
  },

  // ── Cuadro a cuadro ──
  pasoRiv(t, dt) {
    if (t > this.tTu) { this.tTu = t + 400; if (!this.cort) this.turno(); for (const c of Ent.cue) if (c.obj && c.obj.mis && !c._mi) { c._mi = 1; this.todos({ k: 'cm', i: c.id, m: c.obj.mis }); } } if (t > this.tEs) { this.tEs = t + 95; this.reparteFotos(); } if (t > this.tEf) { this.tEf = t + 45; this.mandaEfe(); this.vuelan(); } if (!J.menu) this.figuras(t, Math.min(dt, .1));
  },
  // Qué dice el botón si alguien más está usando esto
  ocupa(o, q) { const n = this.usa(o.t === 'tienda' ? 'tienda:' + o.id.split(':')[0] : o.id); if (n) { q.n = q.n.split(' · ')[0] + ' · lo está usando ' + n; q.L.length = 0; } }
});
const _eqv = new THREE.Vector3();

// ── Enganches: sin equipo, cada función hace exactamente lo de siempre ──
{
  const env = (o, k, f) => { const b = o[k]; o[k] = function (...a) { return Eq.on ? f.call(this, b, a) : b.apply(this, a); }; };
  env(Ent, 'sacar', function (b, a) { const o = a[4]; if (!o || !o.id) this.n = Eq.sigId() - 1; const e = b.apply(this, a); if (e && !e.ep) e.ep = 0; return e; });
  env(Ent, 'quitar', function (b, a) { const e = a[0]; if (e.rem === undefined && !Eq.limpia && Eq.listo && Eq.hereda(e)) return; if (e.rem === undefined && Eq.listo) for (const j of Eq.gente()) if (j.sabe.delete(e.id)) Red.di({ k: 'eb', l: [e.id] }, j.i); e.rem = undefined; return b.apply(this, a); });
  env(Ent, 'director', function (b, a) { if (Eq.lider()) return b.apply(this, a); this.paz = this.hostiles > 0 ? 0 : this.paz + a[0]; });
  env(Ent, 'alerta', function (b, a) { if (a[0].rem === undefined) return b.apply(this, a); });
  env(Ent, 'dano', function (b, a) { return a[0].rem === undefined ? b.apply(this, a) : Eq.danoRem(a[0], a[1], a[2] || {}); });
  env(Ent, 'hiere', function (b, a) { return a[0].rem === undefined ? b.apply(this, a) : Eq.hiereRem(...a); });
  env(Ent, 'matar', function (b, a) { const c = Eq.cap; Eq.cap = 0; try { return b.apply(this, a); } finally { Eq.cap = c; } });
  env(Ent, 'pensar', function (b, a) { Eq.cap++; try { return b.apply(this, a); } finally { Eq.cap--; } });
  env(Ent, 'ruido', function (b, a) { if (!Eq.rx && Eq.listo) Eq.suena(['n', eqN(a[0]), 0, eqN(a[1]), a[2], a[3] ? a[3].id : 0]); return b.apply(this, a); });
  env(Ent, 'empiezaHorda', function (b, a) { if (!Eq.rx && !Eq.enOp && Mision.e.act !== 'final') Eq.todos({ k: 'ho', t: a[0], n: a[1] }); return b.apply(this, a); });
  for (const k of ['romper', 'abrir', 'golpear', 'vidrio']) env(Vanos, k, function (b, a) { if (Eq.rx) return b.apply(this, a); Eq.cap++; try { return b.apply(this, a); } finally { Eq.cap--; } });
  env(Son, 'pon', function (b, a) { const o = a[1]; if (Eq.cap && !Eq.rx && o && o.x !== undefined) Eq.suena(['s', eqN(o.x), eqN(o.y || 0), eqN(o.z), a[0], o.v, o.al, o.r]); return b.apply(this, a); });
  env(Son, 'dice', function (b, a) { const o = a[1]; if (Eq.cap && !Eq.rx && o && o.x !== undefined) Eq.suena(['d', eqN(o.x), eqN(o.y || 0), eqN(o.z), a[0], o.v, o.al, o.r]); return b.apply(this, a); });
  env(Son, 'tiro', function (b, a) { const o = a[2]; if (Eq.cap && !Eq.rx && o && o.x !== undefined) Eq.suena(['t', eqN(o.x), eqN(o.y), eqN(o.z), a[0], a[1], o.al, o.dentro ? 1 : 0, 1]); return b.apply(this, a); });
  env(Trazas, 'pon', function (b, a) { if (Eq.tiL) Eq.tiL.push([a[3], a[4], a[5]]); else if (Eq.cap && !Eq.rx) Eq.suena(['l', ...a.slice(0, 6).map(eqN)]); return b.apply(this, a); });
  env(P, 'disparar', function (b, a) { const L = Eq.tiL = []; try { return b.apply(this, a); } finally { Eq.tiL = null; if (L.length && Eq.listo) Eq.bala(a[0], L); } });
  env(Manos, 'tajo', function (b, a) { Eq.ges('tajo'); return b.apply(this, a); });
  env(Manos, 'culata', function (b, a) { Eq.ges('culata'); return b.apply(this, a); });
  env(P, 'herir', function (b, a) { if (Eq.cort || !Eq.listo || J.t < Eq.tPro && a[3] !== 'hambre') return; const h = this.hp, r = b.apply(this, a); if (Eq.cama && this.hp < h && a[3] !== 'hambre') Eq.levanta(); return r; });
  const ex = explota; explota = function (x, y, z, r, d, o = {}) { if (Eq.on && !Eq.rx && Eq.listo) Eq.todos({ k: 'ex', p: [eqN(x), eqN(y), eqN(z)], r, d, e: o.de ? 1 : 0 }); return ex(x, y, z, r, d, o); };
}
