'use strict';
/* ───────── Los muertos se quedan donde cayeron ─────────
   Cada cadáver es un registro del mundo: mod['k:id'] = { ti, m, c, s, x, y, z, a, d, h, arma, p: postura, g: dónde quedó su arma, mis }
   y lo que trae encima vive en mod['kb:id'], igual que cualquier cajón. Por eso se guarda con la partida y viaja a los demás teléfonos.
   En pantalla solo se dibujan los más cercanos; al regresar, el cuerpo reaparece en la misma postura y con lo mismo en las bolsas. */
const RES_VE = 24, RES_MAX = 60, RES_D0 = 80, RES_D1 = 102, resR = v => Math.round(v * 100) / 100;
const Restos = {
  L: new Map(), mod_: null, t: 0, tP: 0,
  // ── Registro ──
  todo() { const M = Eq.crudo(mod); if (this.mod_ === M) return; this.mod_ = M; this.L.clear(); for (const k in M) if (k[0] === 'k' && k[1] === ':') { this.nota(k, M[k]); this.L.get(k).t0 = -1e9; } },
  nota(k, R) {
    let q = this.L.get(k); if (!R) { if (q) { this.L.delete(k); this.baja(q, 1); } return; }
    if (!q) { q = { k, id: +k.slice(2), t0: performance.now(), o: null, c: null }; this.L.set(k, q); if (!Eq.on) Ent.n = Math.max(Ent.n, q.id); const c = Ent.cue.find(c => c.id === q.id); if (c) q.o = c.obj; } q.R = R; if (R.mis && q.o) q.o.mis = R.mis; if (q.c && (R.gz || R.gb || q.c.go)) Gore.cuadra(q.c, R);
  },
  quita(q) { delete mod['kb:' + q.id]; delete mod[q.k]; this.nota(q.k); },
  // Lo llama Ent.matar. En equipo lo anota solo el teléfono que movía a ese enemigo
  muere(e) { this.todo(); if (!Eq.rxE) this.anota(e); const q = this.L.get('k:' + e.id); if (q) q.o = e.obj; },
  anota(e) { const k = 'k:' + e.id, R = { ti: e.ti, m: e.pk.slice(0, -1), c: +e.pk.slice(-1), s: +e.c.m.scale.x.toFixed(3), x: resR(e.x), y: resR(e.y), z: resR(e.z), a: resR(e.a), d: J.dia, h: +J.hora.toFixed(2), q: Eq.yo }; if (e.arma) R.arma = e.arma; mod[k] = R; this.nota(k, R); },
  vacio(q) { const b = this.mod_['kb:' + q.id]; return !!(b && b.l && !b.l.length) && !(q.R.mis && !b.mi); },
  // Ya quedó quieto: se apunta la postura exacta y dónde cayó su arma
  posa(c, s) {
    const k = 'k:' + c.id, V = this.mod_[k]; if (!V || Eq.on && V.q !== Eq.yo && (V.p || Eq.j.has(V.q))) return; const R = mod[k]; R.x = resR(c.x); R.y = resR(c.y); R.z = resR(c.z); R.a = resR(c.trp ? c.a : c.c.m.rotation.y);
    R.p = c.trp ? Array.from(c.trp.x, (v, i) => Math.round((v - [R.x, R.y, R.z][i % 3]) * 100)).join() : '1'; Gore.anota(c, R); if (s) R.g = [...s.m.position.toArray().map(resR), ...s.m.quaternion.toArray().map(v => +v.toFixed(3))];
  },
  // Último piso con techo de teja: donde antes había escalones ahora hay bodega. Lo que quedó sobre ellos baja al piso, a la mano
  sinEscalon(e, f) {
    const E = e.D && e.D.esc, H = e.H; if (!E || !e.teja || f !== e.pisos - 1) return; const x = e.x + E.si * 4, z = e.z + E.sj * 4, y = e.y + f * H, va = v => v.x > x && v.x < x + 4 && v.z > z && v.z < z + 8 && v.y > y + .1 && v.y < y + H + .3;
    Tirados.todo(); for (const q of Tirados.L.values()) if (va(q.v)) { q.v.y = Math.round(y * 100) / 100; Tirados.nota(q.k, q.v); if (q.m && !q.cae) Tirados.asienta(q); }
    this.todo(); for (const q of this.L.values()) if (va(q.R)) { const d = y + .02 - q.R.y; q.R.y = resR(q.R.y + d); if (q.R.g) q.R.g[1] = resR(q.R.g[1] + d); if (q.o) q.o.y += d; if (q.c) { const o = q.o; this.baja(q); q.o = o; } }
  },
  // ── Cuerpo en pantalla ──
  baja(q, fin) { Gore.baja(q.id); const i = Ent.cue.findIndex(c => c.id === q.id); q.c = null; if (fin && q.o) q.o.ido = true; if (i < 0) return; const c = Ent.cue[i]; Ent.cue.splice(i, 1); Ent.guardar(c); c.trp = null; if (fin) c.obj.ido = true; },
  alza(q) {
    const R = q.R, o = { id: q.id, mod: R.m, tin: R.c, esc: R.s }; if (R.arma) o.arma = R.arma; const e = Ent.sacar(R.ti, R.x, R.y, R.z, o); if (!e) { q.no = 1; return; } Ent.l.splice(Ent.l.indexOf(e), 1);
    e.hp = 0; e.a = R.a; e.cae = 2; e.dir = 1; e.pum = 1; e.vx = e.vz = e.vy = 0; e.pos_ = 1; const ob = q.o || (q.o = { t: 'cadaver', n: e.t.n, x: R.x, y: R.y + .3, z: R.z, l: e.t.bot, id: 'kb:' + q.id, ani: e.t.bes ? 1 : 0, arma: e.arma }); ob.e = e; ob.ido = false; if (R.mis) ob.mis = R.mis; e.obj = ob; q.c = e; Ent.cue.push(e);
    const m = e.c.m; m.position.set(R.x, R.y, R.z); m.rotation.set(0, R.a, 0); if (e.t.bes) { Ent.caer(e, 0); return; }
    const t = e.trp = new Trapo(e, {}); t.pum = 1; if (R.p && R.p.length > 3) { const p = R.p.split(','), b = [R.x, R.y, R.z]; for (let i = 0; i < t.x.length; i++) t.x[i] = t.p[i] = b[i % 3] + p[i] / 100; for (let i = 0; i < 15; i++) t.fl[i] = t.x[i * 3 + 1] - t.r[i]; } else { t.p.set(t.x); t.da(1, Math.sin(R.a) * 2, 0, Math.cos(R.a) * 2); for (let i = 0; i < 70 && !t.dorm; i++) t.paso(.05); e.pos_ = 0; }
    t.dorm = true; t.t = 1; t.k = 1; t.aplica(0); Gore.repone(e, R); Gore.charco(e, e.x, e.y + .02, e.z, 1); ob.x = e.x; ob.y = e.y + .3; ob.z = e.z;
    if (e.arM) { const a = e.arM; m.updateMatrixWorld(true); a.matrixWorld.decompose(_wa, _q1, _wb); m.remove(a); e.arM = null; if (this.sinArma(q)) { ob.sinArma = true; return; } a.scale.copy(_wb); if (R.g) { a.position.fromArray(R.g); a.quaternion.fromArray(R.g, 3); } else { a.position.set(e.x + .5, e.y + .035, e.z); a.quaternion.setFromEuler(_e1.set(0, R.a, Math.PI / 2, 'YXZ')); _e1.order = 'XYZ'; } G.escena.add(a); ob.armM = a; Ent.sue.push({ m: a, e, fin: 1, t: 9 }); }
  },
  /* Cuerpos atravesados en un muro (de partidas anteriores, o caídos antes de que cargara su cuarto): al tener ya las paredes
     a su alrededor se acomodan una sola vez, sin ruido, y queda apuntada la postura buena. */
  endereza() {
    for (const c of Ent.cue) { if (c.rv_ || !c.trp || !c.trp.dorm || Math.hypot(c.x - P.x, c.z - P.z) > 27) continue; const E = Sec.edificio(c.x, c.z, 1.2); if (E && Math.abs(c.y - E.y) < E.pisos * E.H && !Sec.pisos.has(E.id + ':' + lim(Math.floor((c.y - E.y + .6) / E.H), 0, E.pisos - 1))) continue; c.rv_ = 1;
      const s = Ent.sue.find(s => s.e === c); if (s && s.fin && Ent.arrima(s.m)) c.pos_ = 0; const t = c.trp; if (!t.clavado()) continue; t.dorm = false; t.t = 1; t.q = 0; t.pum = 1; for (let i = 0; i < 80 && !t.dorm; i++) t.paso(.05); t.dorm = true; t.aplica(0); c.obj.x = c.x; c.obj.y = c.y + .3; c.obj.z = c.z; c.pos_ = 0; c.tq_ = 0; return; }
  },
  sinArma(q) { const b = this.mod_['kb:' + q.id]; return !!(q.R.arma && b && b.l && !b.l.some(w => w.a)); },
  // ── Cada cuadro ──
  paso(dt) {
    this.todo(); const C = Ent.cue; for (const c of C) { if (!(c.trp ? c.trp.dorm : c.cae >= 1.4 && !c.vy)) { c.pos_ = 0; c.tq_ = 0; } else if (!c.pos_) { c.tq_ = (c.tq_ || 0) + dt; const s = Ent.sue.find(s => s.e === c); if (!s || s.fin || c.tq_ > 3) { c.pos_ = 1; this.posa(c, s); } } }
    if ((this.t -= dt) > 0) return; this.t = .15; this.endereza(); const V = new Map(), L = [], ya = performance.now(); for (const c of C) { V.set(c.id, c); if (!this.L.has('k:' + c.id) && (c.tn_ = (c.tn_ || 0) + .15) > 10) this.anota(c); }
    for (const q of this.L.values()) {
      const c = q.c = V.get(q.id) || null, R = q.R, w = c || R, h = Math.hypot(w.x - P.x, w.z - P.z); q.vac = this.vacio(q); if (c) { q.o = c.obj; if (R.arma) c.obj.sinArma = this.sinArma(q); if (c.obj.mis && !R.mis) mod[q.k].mis = c.obj.mis; if (h > RES_D1) { this.baja(q); continue; } } else if (h > RES_D0 || q.no || !R.p && ya - q.t0 < 9e3 || Eq.on && Ent.l.some(e => e.id === q.id)) continue;
      q.s = h + Math.abs(w.y - P.y) * 1.5 + (q.vac ? 20 : 0) - (c ? 5 : 0) - (c && !c.pos_ ? 1e3 : 0); L.push(q);
    }
    L.sort((a, b) => a.s - b.s); for (let i = RES_VE; i < L.length; i++) if (L[i].c) this.baja(L[i]); const n = L.slice(0, RES_VE).find(q => !q.c); if (n) this.alza(n); if ((this.tP -= .15) < 0) { this.tP = 2; if (!Eq.on || Eq.manda()) this.limpia(); }
  },
  // Se van solos: los ya vacíos cuando nadie anda cerca y los que nadie saqueó, a los tres días. Los de una misión esperan
  limpia() {
    const G_ = Eq.on ? [P, ...Eq.gente().filter(j => j.y > -900)] : [P], T = J.dia * 24 + J.hora, S = []; for (const q of [...this.L.values()]) { const R = q.R, m = Math.min(...G_.map(j => Math.hypot(R.x - j.x, R.z - j.z))), ed = T - R.d * 24 - R.h; if (q.vac ? m > 100 || ed > 24 && m > 50 : ed > (R.mis ? 240 : 72) && m > 60) this.quita(q); else if (m > 40) S.push([q.vac ? 0 : R.mis ? 3 : TIPO[R.ti].hum ? 2 : 1, R.d * 24 + R.h, q]); }
    if (this.L.size > RES_MAX) { S.sort((a, b) => a[0] - b[0] || a[1] - b[1]); for (let i = this.L.size - RES_MAX; i > 0 && S.length; i--) this.quita(S.shift()[2]); }
  }
};
