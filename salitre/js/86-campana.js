'use strict';
/* ───────── La campaña en equipo ─────────
   Una sola historia para todos: misión, paso, contadores y premios. Cualquiera la hace avanzar y todos avanzan.
   Lo que pasa «solo» dentro de un paso (la emboscada, el reloj, lo que Tacho comenta) lo dirige un teléfono a la vez: el de quien está más
   cerca del objetivo. Los demás reciben sus avisos y sus relojes, y si esa persona se va, otro sigue desde donde iba. */
const EQ_OP = {};
Object.assign(Eq, {
  enOp: 0, ec: 0, mt: 0, crudoD: null, guiaT: 0, md_: '',
  // Lugar de la misión activa, para saber quién está más cerca
  lugar() { const E = Mision.e, d = E.act && E.d[E.act]; if (!d) return null; if (E.act === 'prologo') { const p = E.paso; if (p < 2) return J.ini; if (p === 2) return { x: d.jx, z: d.jz }; if (p < 8) return cenEd(edPorId(d.ed)); if (p < 10) return { x: d.vx, z: d.vz }; return { x: d.rx, z: d.rz }; } if (Seg.es(E.act)) { const s = Mision.pasos(E.act)[E.paso], q = s && (s.lug ? s.lug(d) : s.pos && s.pos(d)); if (q && q.x !== undefined) return q; } return d.ed ? cenEd(edPorId(d.ed)) : d.x !== undefined ? d : null; },
  elige() {
    const L = this.lugar(), V = this.gente().filter(j => this.vivo(j)).map(j => [j.i, L ? Math.hypot(j.x - L.x, j.z - L.z) : 1e3]); if (!P.muerto && !this.aus && !this.cort) V.push([this.yo, L ? Math.hypot(P.x - L.x, P.z - L.z) : 999]); if (!V.length) return this.yo; V.sort((a, b) => a[1] - b[1] || a[0] - b[0]); const a = V.find(q => q[0] === this.guiaI); return a && a[1] < V[0][1] * 1.4 + 12 ? a[0] : V[0][0];
  },
  // Pasos con enemigos propios: solo se dirigen estando ahí; de lejos no corren ni se dan por ganados
  pelea() { const E = Mision.e, a = E.act, p = E.paso; return a === 'prologo' ? p === 6 || p === 7 : a === 'cuervo' ? p === 1 : a === 'con' ? p === 1 && /limpia|caza|defiende/.test(E.d.con.tipo) : Seg.es(a) ? !!(Mision.pasos(a)[p] || {}).pel : false; },
  guio() { if (this.guiaI !== this.yo || this.cort || P.muerto || performance.now() < this.guiaT && (this.falta || !this.revive())) return false; if (this.pelea()) { const L = this.lugar(); if (L && Math.hypot(L.x - P.x, L.z - P.z) > 105) return false; } return true; },
  // Hay finales que dependen de lo que lleva la cuenta quien dirige; los demás se cumplen con lo que hace cualquiera
  libre(s) { return s._li === undefined ? (s._li = !/\bd\.(_\w+|q|s|ok|m)\b/.test(String(s.fin))) : s._li; },
  eco(f) { this.ec++; try { return f(); } finally { this.ec--; } },
  eSer() { return JSON.parse(JSON.stringify(Mision.e, eqRep)); },

  // ── Un avance de misión: lo hace quien lo provoca y los demás lo repiten ──
  op(n, a) {
    const M = Mision, f = EQ_OP[n]; if (this.enOp || !this.listo) return f.apply(M, a); const E = M.e, act = E.act, p = E.paso, ec = this.ec; this.enOp = 1; this.ec = 0; let r; try { r = f.apply(M, a); } finally { this.enOp = 0; this.ec = ec; } E.rv = (E.rv || 0) + 1; const A = n === 'tomoNucleo' ? [{ ed: { id: a[0].ed.id } }] : n === 'ofrece' ? [a[0]] : a.map(v => v === undefined ? null : v);
    this.todos({ k: 'mo', n, a: A, act, p, rv: E.rv, e: this.eSer() }); this.md_ = ''; this.iny = eqStr(E.iny); this.pend = 1; return r;
  },
  r_mo(m, j) {
    const M = Mision, E = M.e, rv = E.rv || 0; if (m.rv < rv || m.rv === rv && j.i > this.yo) return; const act = E.act, p = E.paso, ig = m.act === act && (!act || m.p === p); this.enOp = 1; try {
      for (const k in m.e.d) if (!E.d[k]) E.d[k] = m.e.d[k]; if (ig && act === 'prologo' && p === 0) Radio.tengo = true; const h0 = Object.assign({}, E.hechas), c0 = E.con;
      if (ig || n0_.has(m.n)) { if (m.n === 'deja' && !m.a[0]) UI.aviso(j.n + ' puso la misión en pausa'); EQ_OP[m.n].apply(M, m.a); }
      else { for (const id in m.e.hechas) if (!h0[id] && !/^torre/.test(id)) this.premia(id); if (m.e.con > c0 && E.d.con) this.premia('con'); }
      const a1 = E.act, p1 = E.paso; eqFus(E, m.e); E.rv = m.rv; if (E.act && (a1 !== E.act || p1 !== E.paso)) M.entra(); else if (a1 !== E.act) UI.objetivo(1);
    } finally { this.enOp = 0; } this.md_ = ''; this.crudoD = null; this.iny = eqStr(E.iny); if (this.guiaI === this.yo) this.tH = 0; this.pend = 1; this.avisaMis(act, j);
  },
  // Que se note cuando otra persona elige el rumbo de todos
  avisaMis(a0, j) { const E = Mision.e; if (E.act && E.act !== a0 && E.act !== 'prologo') { for (const h of UI.tj.slice()) UI.quitaTarjeta(h); if (Radio.llamada) { UI.quitaTarjeta(Radio.llamada.c); Radio.llamada = null; } UI.aviso(j.n + ' empezó: ' + Mision.nom(E.act), 2); } },
  premia(id) { const D = Mision.def(id), d = Mision.e.d[id]; if (!D || !d) return; const p = (typeof D.premio === 'function' ? D.premio(d) : D.premio) || {}; if (p.f) P.fichas += P.paga(p.f); if (p.xp) P.gana(p.xp); for (const k in p.it || {}) { if (k.startsWith('a:')) P.darArma(P.hazArma(k.slice(2), 90)); else P.da(k, p.it[k], 1); } UI.premio(Mision.nom(id), p); },

  // ── Quien dirige manda la cuenta; los demás la ven ──
  empaca(d) { const o = {}; for (const k in d) { const v = d[k]; if (typeof v === 'function' || v === undefined) continue; if (k[0] !== '_') { o[k] = v; continue; } if (v && typeof v === 'object') { if (Array.isArray(v)) o[k] = { L: v.filter(e => e && e.id && e.hp > 0 && Ent.l.includes(e)).map(e => e.id) }; else if (v.id && v.ti) o[k] = { e: v.id }; } else o[k] = v; } return o; },
  mandaMis(ya) { const E = Mision.e; if (!E.act) return; const d = E.d[E.act], s = JSON.stringify(this.empaca(d)), c = E.act + E.paso + s; if (c === this.md_ && !ya) return; this.md_ = c; this.todos({ k: 'md', id: E.act, p: E.paso, rv: E.rv || 0, d: JSON.parse(s) }); },
  r_md(m, j) {
    const E = Mision.e; if (m.id !== E.act || m.rv < (E.rv || 0) || this.guiaI === this.yo && performance.now() > this.guiaT) return; const d = E.d[E.act]; this.crudoD = m.d; this.falta = false; this.tMd = performance.now(); for (const k in m.d) if (k[0] !== '_') { if (k === 'r' && d.r) continue; d[k] = m.d[k]; } this.revive(1); if (m.p !== E.paso) { this.enOp = 1; try { E.paso = m.p; Mision.entra(); } finally { this.enOp = 0; } }
  },
  // Cambia los números de enemigo por los enemigos de aquí. Regresa true cuando ya están todos
  revive(ve) {
    const c = this.crudoD, E = Mision.e, d = E.act && E.d[E.act]; if (!c || !d) return true; const b = id => this.busca(id) || Ent.cue.find(e => e.id === id); let ok = true; for (const k in c) { if (k[0] !== '_') continue; const v = c[k]; if (v && v.L) { const L = v.L.map(b).filter(Boolean); if (L.length < v.L.length) ok = false; if (L.length || !ve) d[k] = L; else delete d[k]; } else if (v && v.e) { const e = b(v.e); if (e) d[k] = e; else { ok = false; delete d[k]; } } else d[k] = v; } if (ok && !ve) this.crudoD = null; return ok;
  },
  // Me toca dirigir: espero un momento a los enemigos del paso; si ya no están por aquí, la pelea vuelve a empezar, nunca se regala
  tomaGuia() {
    this.guiaT = performance.now() + 3000; this.md_ = ''; this.falta = this.gente().length > 0 && performance.now() - (this.tMd || -1e9) > 1500; if (!this.revive()) setTimeout(() => { const E = Mision.e; if (!this.on || this.guiaI !== this.yo || !E.act || this.revive()) return; if (this.pelea()) { const d = E.d[E.act]; for (const k in d) if (k[0] === '_') delete d[k]; if (E.d.con === d) d.s = d.m || 0; if (E.act === 'prologo' && E.paso === 7) { d._e = null; d._o = d._i = d._2 = 0; } } this.crudoD = null; }, 3000);
  },
  matoMis(e) { if (!Mision.e.act) return; this.mt = 1; try { Mision.mato(e); } finally { this.mt = 0; } },
  r_mm(m) { if (this.guiaI !== this.yo) return; const e = Ent.cue.find(c => c.id === m.i) || this.busca(m.i) || { id: m.i, ti: m.ti, t: TIPO[m.ti], hp: 0, obj: { ido: true } }; if (!e.obj) e.obj = { ido: true }; this.rx--; try { this.matoMis(e); } finally { this.rx++; } },
  // Avisos y voces que salen de quien dirige
  r_rd(m) { Radio.di(m.q, m.o || {}); }, r_ui(m) { if (m.f === 'portada') { UI.portada(); if (P.auto && !Son.radio) J.radio(true); } else UI[m.f](...m.a); },
  // Las piezas de la historia son de todos: si una persona la encuentra, todos la traen
  r_mi(m, j) { if (IT[m.i].t !== 'mision') return; if (m.i !== 'nucleo' && P.tiene(m.i)) return; P.da(m.i, m.n, 1); UI.aviso(j.n + ' consiguió: ' + IT[m.i].n, 2); },
  r_dr(m) { const d = Mision.e.d.final; if (d && !d.r) { d.r = m.r; if (UI.pan === 'decide') UI.cierra(); } },
  campana() { const E = Mision.e, d = E.act === 'final' && E.paso === 2 && E.d.final; if (d && d.r && !d._rs) { d._rs = 1; this.todos({ k: 'dr', r: d.r }); } }
});
const n0_ = new Set(['ofrece', 'tomoNucleo', 'sella', 'espera']);
EQ_OP.nada = () => { };
for (const n of ['activa', 'deja', 'avanza', 'termina', 'falla', 'ofrece', 'tomoNucleo', 'sella', 'espera']) { const f = EQ_OP[n] = Mision[n]; Mision[n] = function (...a) { return Eq.on ? Eq.op(n, a) : f.apply(this, a); }; }
{
  const env = (o, k, f) => { const b = o[k]; o[k] = function (...a) { return Eq.on ? f.call(this, b, a) : b.apply(this, a); }; };
  env(Mision, 'mato', function (b, a) { if (Eq.mt) return b.apply(this, a); });
  env(Mision, 'telefono', function (b, a) { if (Eq.manda() && !Eq.gente().some(j => j.muerto)) return b.apply(this, a); });
  env(Radio, 'llama', function (b, a) { const [si, no, q] = a; return b.call(this, () => Eq.eco(si), no && (r => Eq.eco(() => no(r))), q); });
  env(Mision, 'pregunta', function (b, a) { return b.apply(this, a); });
  env(Radio, 'di', function (b, a) { let [k, o] = a; if (!Eq.ec || Eq.rx || !Eq.listo) return b.apply(this, a); if (Dichos.G[k]) k = Dichos.saca(k); const r = b.call(this, k, o); if (r) Eq.todos({ k: 'rd', q: k, o: o && { suave: o.suave, ya: o.ya, v: o.v, cru: o.cru } }); return r; });
  for (const f of ['portada', 'nota', 'aviso', 'titulo']) env(UI, f, function (b, a) { if (Eq.ec && !Eq.rx && Eq.listo) Eq.todos({ k: 'ui', f, a: a.map(v => v === undefined ? null : v) }); return b.apply(this, a); });
  env(P, 'da', function (b, a) { const [k, n] = a; if (k !== 'fichas' && IT[k].t === 'mision' && !Eq.rx && !Eq.enOp && Eq.listo) Eq.todos({ k: 'mi', i: k, n: n || 1 }); return b.apply(this, a); });
}
