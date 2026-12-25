'use strict';
/* ───────── Partida en equipo ─────────
   Todos llevan el mismo mundo: hora, sueño, puertas, saqueo, tiendas, misiones y enemigos. Cada teléfono manda en lo suyo:
   · su personaje, su mochila y su Vocho;
   · los enemigos que nacieron con él (js/85-rivales.js); los demás los ven moverse igual.
   «Manda» el de número menor que esté presente: lleva el reloj, el sueño, las hordas y decide quién dirige la misión.
   Con Eq.on en falso, nada de esto existe: la partida de un jugador corre como siempre. */
const EQ_COL = ['#e0563f', '#45c4c0', '#e8b13c', '#8fbf4f', '#b088dc', '#f2e8d4']; // rojo, turquesa, mostaza, verde, morado, hueso: los de la camisa y el Vocho de cada quien
const eqRep = (k, v) => k[0] === '_' ? undefined : v, eqStr = v => v === undefined ? null : JSON.stringify(v, eqRep);
// Copia `s` dentro de `d` sin cambiar de objeto: quien ya tenía la referencia ve lo nuevo
function eqFus(d, s) {
  if (Array.isArray(d)) { for (let i = 0; i < s.length; i++) if (eqStr(d[i]) !== eqStr(s[i])) d[i] = s[i]; d.length = s.length; return d; }
  for (const k in d) if (k[0] !== '_' && !(k in s)) delete d[k];
  for (const k in s) { const a = d[k], b = s[k]; if (a && b && typeof a === 'object' && typeof b === 'object' && Array.isArray(a) === Array.isArray(b)) eqFus(a, b); else d[k] = b; } return d;
}
const Eq = {
  on: false, listo: false, yo: 0, pid: '', cod: '', nom: '', wt: 0, sue: 95, j: new Map(), rx: 0, mudo: 0, esp: 0, cama: null, cort: 0, tPro: -9, guiaI: 0, hos: null, q: '', aus: 0,
  W: new Map(), cam: new Set(), cola: [], tS: 0, tH: 0, tM: 0, tG: 0, tD: 0, tE: 0, nE: 0, n: 0,

  // ── Quién está ──
  esta(j) { return j.listo && !j.aus && performance.now() - j.r.vi < 7000; },
  // Compañeros con el mundo cargado y la pantalla encendida
  gente() { const L = []; for (const j of this.j.values()) if (this.esta(j)) L.push(j); return L; },
  jefe() { let m = this.aus ? 99 : this.yo; for (const j of this.j.values()) if (this.esta(j) && j.i < m) m = j.i; return m === 99 ? this.yo : m; },
  manda() { return this.jefe() === this.yo; },
  nomDe(i) { const j = this.j.get(i); return i === this.yo ? this.nom : j ? j.n : 'Alguien'; },
  di(m, i) { if (Red.j.size) Red.di(m, i); },
  // A los que ya tienen el mundo o lo están recibiendo
  todos(m) { for (const j of this.j.values()) if (j.listo || j.baja) Red.di(m, j.i); },
  aviso(t, k) { if (!J.menu) UI.aviso(t, k); },

  // ── Entrar, crear, seguir ──
  ficha() { return this.tk || (this.tk = Red.azar(24)); },
  indice() { return Alma.lee('ei') || []; },
  lee(pid) { const o = Alma.lee('e:' + pid); return o && o.v === 1 ? o : null; },
  async conecta(cod) {
    this.cod = cod; this.j.clear(); Red.oye = (j, m) => this.oye(j, m); Red.evento = (k, v) => this.evento(k, v); const h = await Red.entra(cod, this.nom, this.ficha(), this.apar); this.yo = Red.yo; return h;
  },
  prende() { this.on = true; this.listo = false; this.hos = new Map(); if (!this.plan0) { this.plan0 = Mundo.plan; Mundo.plan = function (a, b) { const p = Eq.plan0.call(this, a, b); if (Eq.hos && p.ciudad && !Eq.hos.has(p.ciudad)) Eq.ponHospital(p.ciudad); return p; }; } this.W.clear(); this.cam.clear(); this.cola.length = 0; this.cama = null; this.cort = 0; this.guiaI = this.yo; this.ref = {}; this.md_ = ''; this.crudoD = null; this.sinc = false; this.conc = 0; this.dis = 0; this.ps = {}; this.tSue = undefined; this.tG = 0; this.efe = []; this.aus = 0; this.durm = 0; this.nE = this.nE || (Date.now() / 1000 | 0) % 1e6; this.tPro = -9; },
  apaga() { this.on = this.listo = false; this.hos = null; if (this.plan0) { Mundo.plan = this.plan0; this.plan0 = null; Mundo.planes.clear(); } for (const j of this.j.values()) this.quitaDe(j); this.j.clear(); this.cama = null; this.panDor(); this.pid = ''; Red.oye = Red.evento = null; Red.sale(); },
  // Quien crea la partida empieza la campaña desde el prólogo
  async crea() {
    this.prende(); this.pid = Red.azar(10); this.wt = 0; this.sue = 95; await J.nueva(); this.kit(); P.sue = this.sue; Mision.e.rv = 1; this.arma(); this.yaListo(); this.guarda(1);
  },
  // Sigue una partida guardada en este teléfono
  async sigue(o) { this.prende(); this.pid = o.pid; this.wt = o.wt || 0; this.ps = o.ps || {}; await this.carga(o.w, o.p); this.yaListo(); this.guarda(1); },
  // Entra al mundo que manda otra persona; si ya había jugado aquí, con su mismo personaje
  async entraA(w, m, p) { this.prende(); this.pid = m.pid; this.wt = m.wt; this.sinc = true; await this.carga(w, p); this.yaListo(); this.guarda(1); },
  yaListo() { this.listo = true; this.on = true; this.cort = 0; this.guiaI = this.gente().length ? -1 : this.yo; this.dp_ = this.dispo(); const C_ = this.cola.splice(0); for (const [j, m] of C_) if (this.j.has(j.i)) this.oye(j, m); this.saluda(); this.tS = 0; this.tH = 0; },
  todos0(m) { for (const j of this.j.values()) Red.di(m, j.i); },
  saluda(q) { const m = { k: 'soy', ...this.soy() }; for (const j of q ? [q] : this.j.values()) { j.mw = this.wt; Red.di(m, j.i); } },
  soy() { const A = this.listo && Coche.a; return { v: VERSION, x: this.sinc ? 0 : 1, pid: this.pid, wt: Math.round(this.wt), listo: this.listo ? 1 : 0, aus: this.aus, co: A ? [A.x, A.y, A.z, A.a].map(v => +v.toFixed(2)) : null, ca: this.cama ? this.cama.id : 0 }; },

  // ── Mundo completo, para quien llega ──
  mundo() { this.mudo++; const c = mod.caj; delete mod.caj; const o = { rel: J.RELIEVE, sem: SEMILLA, dia: J.dia, hora: J.hora, sue: this.sue, tt: J.tTol, mod: this.crudo(mod), mis: Mision.e, tie: this.crudo(J.tie), ini: J.ini, rt: Radio.tengo ? 1 : 0, it: this.itMis(), px: P.x, pz: P.z }, s = JSON.stringify(o, eqRep); if (c) mod.caj = c; this.mudo--; return s; },
  itMis() { const o = {}; for (const k in P.inv) if (IT[k].t === 'mision') o[k] = P.inv[k]; return o; },
  manda_(i, forza) { this.sinc = true; const s = this.mundo(), n = Math.ceil(s.length / 14000), j = this.j.get(i); if (j) j.baja = 1; for (let k = 0; k < n; k++) Red.di({ k: 'w', n: k, de: n, pid: this.pid, wt: Math.round(this.wt), f: forza ? 1 : 0, t: s.slice(k * 14000, k * 14000 + 14000) }, i); },
  // Mi personaje: lo que solo es mío
  per() { const o = J.estado(); return { P: o.P, coche: o.coche, auto: o.auto, cer: o.cer, rad: o.rad, vis: o.vis, vistos: o.vistos, diario: o.diario, mar: o.mar, sab: o.sab, caj: mod.caj || null, mu: P.muerto ? 1 : 0 }; },
  async carga(w, p) {
    this.cort = 1; const nuevo = !p, m = Object.assign({}, w.mod); if (p && p.caj) m.caj = p.caj; else delete m.caj; const E = w.mis, pro = E.act === 'prologo', d = E.d.prologo, co = pro && E.paso < 10 && d; let pp = p && p.P, coche = p && p.coche, lu = null;
    Mundo.trazar(w.sem); if (nuevo) {
      P.nuevo(); pp = {}; for (const k of J.PER) pp[k] = P[k]; pp = JSON.parse(JSON.stringify(pp)); pp.nivel = 1; if (co) { Object.assign(pp, { x: w.ini.x, y: w.ini.y + .05, z: w.ini.z }); const i = Math.max(1, this.yo); coche = { x: d.vx - Math.sin(d.va) * 5.6 * i, z: d.vz - Math.cos(d.va) * 5.6 * i, a: d.va, gas: 0, lista: false }; coche.y = suelo(coche.x, coche.z); }
      else { const h = lu = this.hospital(w.px ?? w.ini.x, w.pz ?? w.ini.z), c = pEd(h); Object.assign(pp, { x: h.x + h.w * 2, y: h.y + .05, z: h.z + h.d * 2 }); coche = { x: c.x, y: suelo(c.x, c.z), z: c.z, a: 0, gas: 8, lista: true }; }
    }
    pp.sue = this.sue = w.sue ?? 95; const r = p && p.rad || {}; this.rx++; try {
      await J.monta({ v: 1, vo: 2, rel: w.rel, sem: w.sem, dia: w.dia, hora: w.hora, P: pp, mod: m, mis: E, cer: p ? p.cer : undefined, coche, auto: p && p.auto && !p.mu, rad: { t: !!w.rt, d: r.d || {}, v: r.v }, ini: w.ini, vis: p && p.vis, vistos: p && p.vistos, diario: p && p.diario, mar: p && p.mar, sab: p && p.sab, tie: w.tie });
    } finally { this.rx--; } J.tTol = w.tt || 0; this.arma(); if (nuevo) this.kit(); for (const k in P.inv) if (IT[k].t === 'mision' && !w.it[k]) delete P.inv[k]; Object.assign(P.inv, w.it);
    if (lu) this.acomoda(lu); else if (nuevo) this.juntoA(w.ini.x, w.ini.z, w.ini.y); if (nuevo) { Manos.cl = null; Manos.poner(P.arma); UI.municion(); } if (p && p.mu) { P.muerto = .01; UI.muerte(); } this.cort = 0;
  },
  // Aparece a un paso de otra persona sin quedar encima ni dentro de un mueble
  juntoA(x, z, y) { const E = Sec.edificio(x, z), i = this.yo + 1; for (let r = .9; r < 4; r += .3) for (let k = 0; k < 12; k++) { const a = k / 12 * TAU + i * 1.3, X = x + Math.cos(a) * r, Z = z + Math.sin(a) * r, Y = piso(X, Z, y + .3); if (E && (Sec.edificio(X, Z) !== E || X < E.x + .4 || Z < E.z + .4 || X > E.X1 - .4 || Z > E.Z1 - .4) || Math.abs(Y - y) > .4 || ocupado(X, Z, Y + .25, Y + 1.7, .3) || !vista(x, y + 1.2, z, X, y + 1.2, Z)) continue; let l = 1; for (const j of this.gente()) if (Math.hypot(j.x - X, j.z - Z) < .7) l = 0; if (!l) continue; P.x = X; P.z = Z; P.y = Y; P.ry = Math.atan2(-(x - X), -(z - Z)); return; } },
  // Con esto empieza cada quien, y con esto se queda quien muere sin fichas
  kit() { const m = this.itMis(); P.inv = Object.assign({ venda: 3, frijol: 1, agua: 1 }, m); P.armas = [P.hazArma('barreta', 100, 0)]; P.act = 0; P.arm = 0; P.fichas = 0; P.rec = null; P.camb = 0; Manos.cl = null; Manos.poner(P.arma); UI.municion(); },
  // Vigila el mundo recién cargado
  arma() { mod = this.vigila(this.crudo(mod), ''); J.tie = this.vigila(this.crudo(J.tie || {}), 't:'); this.W.clear(); this.cam.clear(); this.iny = eqStr(Mision.e.iny); },

  // ── Guardado: el mundo entero y tu personaje, en cada teléfono ──
  guarda(ya) {
    if (!this.on || !this.listo || this.cort || !this.pid) return false; if (!ya && performance.now() - (this.tGu || -1e9) < 4000) { this.pend = 1; return true; } this.tGu = performance.now(); this.pend = 0; this.mudo++; let ok = false; try { const s = `{"v":1,"pid":"${this.pid}","cod":"${this.cod}","wt":${Math.round(this.wt)},"ts":${Date.now()},"dia":${J.dia},"niv":${P.nivel},"ps":${JSON.stringify(this.ps)},"w":${this.mundo()},"p":${this.per_ = JSON.stringify(this.per(), eqRep)}}`; ok = Alma.pon('e:' + this.pid, s); const L = this.indice().filter(q => q.pid !== this.pid); L.unshift({ pid: this.pid, cod: this.cod, dia: J.dia, niv: P.nivel, ts: Date.now(), con: [...new Set([...this.j.values()].map(j => j.n).concat((this.ind0 || {}).con || []))].slice(0, 5) }); for (const q of L.splice(4)) Alma.quita('e:' + q.pid); Alma.pon('ei', L); this.todos({ k: 'pe', p: this.per_ }); } finally { this.mudo--; } return ok;
  },

  // Cada teléfono guarda también una copia del personaje de los demás: si alguien pierde lo suyo, se lo devuelven al entrar con el mismo nombre
  r_pe(m, j) { if (m.tu) { j.mio = m.p; return; } this.ps[j.n] = m.p; },

  // ── Mensajes ──
  evento(k, v) {
    if (k === 'entra') { const j = { i: v.i, n: v.n, r: v, listo: false, aus: 0, x: 0, y: -999, z: 0, bf: [], sabe: new Map(), cad: new Set(), V: null, hp: 100, col: v.i }; const a = this.j.get(v.i); if (a) this.quitaDe(a); this.j.set(v.i, j); this.saluda(j); }
    else if (k === 'sale') { const j = this.j.get(v.i); if (!j) return; this.j.delete(v.i); if (this.on && this.listo && j.listo) { this.aviso(j.n + ' salió de la partida'); this.adopta(j.i); } this.quitaDe(j); }
    else if (k === 'fuera') { if (this.on && this.listo) this.aviso(v === 4002 ? 'La sala está llena' : 'Se abrió esta partida en otra pestaña: aquí quedas sin conexión', 1); }
    else if (k === 'red' && Red.u && Red.u !== this.u_) { if (this.u_) this.sinc = false; this.u_ = Red.u; }
    if (Red.yo >= 0 && Red.yo !== this.yo) this.yo = Red.yo; if (this.alCambiar) this.alCambiar();
  },
  quitaDe(j) { if (j.cu) { G.escena.remove(j.cu.m); j.cu.fuera(); j.cu = null; } if (j.vm) { G.escena.remove(j.vm); j.vm = null; } this.suelta(j); Son.lazo && Son.ctx && Son.lazo('vr' + j.i, '', 0); },
  suelta(j) { if (j._cj) { for (const c of j._cj) c.off = true; j._cj = j._s = null; } },
  oye(rj, m) {
    const j = this.j.get(rj.i); if (!j) return; const f = this['r_' + m.k]; if (!f) return; if (m.k !== 'soy' && m.k !== 'w' && m.k !== 'pide' && m.k !== 'pe' && !this.listo) { if (this.on && 'm mo md mi in'.split(' ').includes(m.k)) this.cola.push([j, m]); return; } this.rx++; try { f.call(this, m, j); } finally { this.rx--; }
  },
  r_soy(m, j) {
    const era = j.listo; Object.assign(j, { v: m.v, pid: m.pid, wt: m.wt, aus: m.aus, listo: !!m.listo && m.v === VERSION && (!this.pid || m.pid === this.pid), camaEn: m.ca }); if (m.co) this.pon(j, m.co); else j.co = null; if (m.v !== VERSION) this.dis = Math.max(m.v, VERSION); if (this.listo && j.listo && !era) { this.aviso(j.n + ' entró a la partida', 2); this.tH = 0; this.md_ = ''; if (m.x || !this.sinc) this.concilia(); } if (this.alCambiar) this.alCambiar();
  },
  r_pide(m, j) { if (!this.listo) return; const p = this.ps[j.n]; if (p && !m.f && ![...this.j.values()].some(q => q !== j && q.n === j.n)) Red.di({ k: 'pe', tu: 1, p }, j.i); this.manda_(j.i, m.f); },
  // Dos teléfonos abrieron el mismo mundo por separado: vale el que más se ha jugado y los demás pasan a ese, cada quien con sus cosas
  concilia() { clearTimeout(this.tCo); this.tCo = setTimeout(() => { if (!this.on || !this.listo) return; let m = null; for (const j of this.gente()) { const d = j.wt - (j.mw ?? this.wt); if ((d > 3 || d >= -3 && j.i < this.yo) && (!m || j.wt > m.wt + 3 || Math.abs(j.wt - m.wt) <= 3 && j.i < m.i)) m = j; } if (m) Red.di({ k: 'pide', f: 1 }, m.i); else this.sinc = true; }, 700); },
  r_w(m, j) { const B = j.wb && m.n ? j.wb : (j.wb = []); B[m.n] = m.t; if (this.alBajar) this.alBajar((m.n + 1) / m.de); if (B.filter(q => q !== undefined).length < m.de) return; j.wb = null; const w = JSON.parse(B.join('')); if (this.alMundo) this.alMundo(w, m, j); else if (m.f && this.listo && m.pid === this.pid) this.recarga(w, m); },
  // Alguien trae el mismo mundo más avanzado: todos pasan a ese
  async recarga(w, m) { const p = JSON.parse(JSON.stringify(this.per(), eqRep)); this.listo = false; this.saluda(); this.sinc = true; this.wt = m.wt; this.W.clear(); this.cam.clear(); this.crudoD = null; for (const j of this.j.values()) { j.sabe.clear(); j.cad.clear(); } await this.carga(w, p); this.yaListo(); UI.aviso('Sigues en el mundo del equipo', 2); },

  // ── Cambios del mundo: puertas, saqueo, tiendas, campamentos ──
  vigila(o, pre) {
    return new Proxy(o, {
      get(t, k) { if (k === '_crudo') return t; const v = t[k]; if (v && typeof v === 'object' && typeof k === 'string' && !Eq.mudo) Eq.mira(pre + k, v); return v; },
      set(t, k, v) { const n = !(k in t); t[k] = v; if (Eq.mudo || typeof k !== 'string') return true; if (v && typeof v === 'object') { const q = Eq.W.get(pre + k); if (!q) Eq.W.set(pre + k, { j: n ? null : '?', t: J.t + 60 }); else q.t = J.t + 60; } else Eq.cam.add(pre + k); return true; },
      deleteProperty(t, k) { if (k in t) { delete t[k]; if (!Eq.mudo) Eq.cam.add(pre + k); } return true; }
    });
  },
  crudo: o => o && o._crudo || o,
  mira(k, v) { const q = this.W.get(k); if (q) q.t = J.t + 60; else this.W.set(k, { j: eqStr(v), t: J.t + 60 }); },
  // Los cadáveres no viven en `mod`: se vigilan aparte
  miraCad(o) { const q = this.W.get(o.id); if (q) q.t = J.t + 60; else this.W.set(o.id, { j: eqStr(o._b) || null, t: J.t + 60, o }); },
  val(k) { return k.startsWith('t:') ? this.crudo(J.tie)[k.slice(2)] : this.crudo(mod)[k]; },
  cambios() {
    const L = [], ui = Mec.act || UI.pan; for (const [k, q] of this.W) { if (k === 'caj') { this.W.delete(k); continue; } const s = eqStr(q.o ? q.o._b : this.val(k)); if (s !== q.j) { q.j = s; L.push([k, s]); this.cam.delete(k); } else if (J.t > q.t && !ui) this.W.delete(k); } for (const k of this.cam) if (k !== 'caj') L.push([k, eqStr(this.val(k))]); this.cam.clear(); if (!L.length) return; let B = [], n = 0; for (const q of L) { B.push(q); n += (q[1] || '').length + q[0].length + 8; if (n > 12000) { this.todos({ k: 'm', l: B }); B = []; n = 0; } } if (B.length) this.todos({ k: 'm', l: B });
  },
  r_m(m, j) {
    this.mudo++; try { for (const [k, s] of m.l) {
      const v = s === null ? undefined : JSON.parse(s), q = this.W.get(k); if (/^k\d/.test(k)) { const e = Ent.cue.find(e => e.obj.id === k); if (e && v) { eqFus(e.obj._b || (e.obj._b = {}), v); if (e.obj.arma && v.l && !v.l.some(q => q.a)) e.obj.sinArma = true; } if (q) q.j = e ? eqStr(e.obj._b) : s; continue; }
      const ti = k.startsWith('t:'), O = this.crudo(ti ? J.tie : mod), K = ti ? k.slice(2) : k; if (v === undefined) delete O[K]; else if (O[K] && typeof O[K] === 'object' && typeof v === 'object') eqFus(O[K], v); else O[K] = v; if (q) q.j = eqStr(O[K]); if (v !== undefined || !Tirados.rec.has(K)) this.cam.delete(k); /* si los dos levantaron lo mismo, mi aviso también debe salir */ if (ti) { if (UI.pan === 'tienda') UI.pinta(); } else if (K.startsWith('z:')) { if (v === undefined) Tirados.otro(K, j); Tirados.nota(K, O[K], { x: v && v.x, y: v && v.y + .9, z: v && v.z }); } else this.vano(K);
    } } finally { this.mudo--; }
  },
  // Aplica un cambio a la puerta o ventana que ya está en pantalla
  vano(id) {
    const c = id.indexOf(':'); if (c < 0 || !/^:[pv]/.test(id.slice(c))) return; const ed = id.slice(0, c), q = ed.split(','); if (q.length < 3 || isNaN(+q[0])) return; const s = Sec.m.get(Mundo.k(+q[0], +q[1])), e = s && s.p && s.p.eds.find(e => e.id === ed); if (!e || !e.D) return; const m = this.crudo(mod)[id] || {}, p = e.D.puertas.find(p => p.id === id);
    if (p) { if (m.r && !p.rota) { p.rota = true; p.ab = 1; p.tab = 0; if (p.caja) p.caja.off = true; Part.rafaga(p.x, p.y + 1.1, p.z, 14, 'astilla'); } else if (!p.rota) { const ab = m.a ? 1 : 0; p.ab = ab; if (p.caja) p.caja.off = !!ab; } if (m.u) p.cerr = false; if (m.b !== undefined && !m.r) p.tab = m.b; return; }
    const v = e.D.vents.find(v => v.id === id); if (v) { if (m.b !== undefined) v.tab = m.b; if (m.r && !v.rota) { v.rota = true; Inst.vid = true; Part.rafaga(v.x, v.y + (v.s + v.al) / 2, v.z, 18, 'vidrio'); } }
  },
  // ¿Alguien más tiene las manos en esto?
  usa(id) { for (const j of this.j.values()) if (this.esta(j) && j.uso && j.uso === id) return j.n; return null; },

  // ── Reloj, sueño, clima y horda: los lleva uno ──
  eventos(V) { if (!this.manda()) { V.h = 1; V.t = 99; } },
  dispo() { const E = Mision.e; return Object.keys(E.disp).sort().join() + (E.d.con ? '+' + E.d.con.tipo : ''); },
  pulso() {
    const g = this.elige(), a = this.guiaI; if (g !== a) { if (a === this.yo) this.mandaMis(1); this.guiaI = g; if (g === this.yo) this.tomaGuia(); } const y = this.dispo(); if (y !== this.dp_) { this.dp_ = y; this.op('nada', []); } for (const j of this.gente()) Red.di({ k: 'h', d: J.dia, h: +J.hora.toFixed(4), s: +this.sue.toFixed(2), t: +J.tTol.toFixed(1), g, w: Math.round(this.wt) }, j.i);
  },
  r_h(m, j) {
    if (j.i !== this.jefe()) return; const a = (m.d - J.dia) * 24 + m.h - J.hora, b = Math.abs(a) > .25 ? a : a * .25; let h = J.hora + b; const d0 = J.dia; while (h >= 24) { h -= 24; J.dia++; } while (h < 0) { h += 24; J.dia--; } if (J.dia !== d0) J._ev = {}; J.hora = h; this.sue = m.s; if (Math.abs(J.tTol - m.t) > 2) J.tTol = m.t; this.wt = Math.max(this.wt, m.w); if (m.g !== this.guiaI) { if (this.guiaI === this.yo) this.mandaMis(1); this.guiaI = m.g; if (m.g === this.yo) this.tomaGuia(); }
  },
  r_ho(m) { Ent.horda = m.t; Ent.hQ = m.n; Radio.di('v_horda'); UI.titulo('HORDA', ''); Son.pon('horda', { v: .7, seco: 1 }); },

  // ── Dormir: nadie amanece hasta que todos se acuestan ──
  acuesta(o) {
    if (this.cama || P.muerto || P.auto) return; if (Ent.hostiles > 0) { UI.aviso('Aquí no: te están buscando', 1); return; } J.cine = { tipo: 'duerme', t: 0, eq: 1 }; C.soltar(); J.pantCama = o.id; const q = this.gente().filter(j => j.camaEn === o.id).length; this.cama = { id: o.id, x: q ? P.x : o.x, y: q ? P.y : Math.max(P.y, o.y - .25), z: q ? P.z : o.z }; this.todos({ k: 'ca', s: o.id }); this.guarda(1); this.panDor(); this.duermen();
  },
  levanta() { if (!this.cama) return; this.cama = null; if (J.cine && J.cine.eq) J.cine = null; this.todos({ k: 'ca', s: 0 }); this.panDor(); },
  r_ca(m, j) { j.camaEn = m.s; this.panDor(); this.duermen(); },
  duermen() { if (!this.manda() || !this.cama || this.durm) return; const G_ = this.gente(); if (G_.some(j => !j.camaEn)) return; const d = J.hora < 6 ? J.dia : J.dia + 1; for (const j of G_) Red.di({ k: 'dz', d }, j.i); this.amanece(d); },
  r_dz(m) { this.amanece(m.d); },
  amanece(d) {
    if (this.durm) return; this.durm = 1; const f = $('negro'); f.className = 'on'; this.panDor(1); if (!J.cine) J.cine = { tipo: 'duerme', t: 0, eq: 1 }; setTimeout(() => {
      this.durm = 0; if (!this.on) { f.className = ''; return; } J.dia = d; J.hora = 7; J._ev = { d: 1 }; this.sue = P.sue = 100; const h = 8; P.hp = Math.min(P.hpMax, P.hp + h * 9); P.sed = Math.max(8, P.sed - h * 2.6); P.ham = Math.max(8, P.ham - h * 2); P.ene = 100; P.ven = 0; for (const e of Ent.l.slice()) if (!e.t.jefe && e.rem === undefined && !e.clave) { const i = Ent.l.indexOf(e); if (i >= 0) this.saca(e, i); } Ent.horda = 0; J.tol = J.tTol = 0; J.cine = null; this.cama = null; for (const j of this.j.values()) j.camaEn = 0; this.panDor(); Mision.ev('dormir'); this.guarda(1); UI.titulo('Día ' + J.dia + ' · ' + J.reloj(), 'Partida guardada'); Radio.di('v_dia', { suave: 1 }); f.className = ''; this.tH = 0;
    }, 1700);
  },
  // Letrero al pie mientras esperas en la cama
  panDor(x) {
    let d = $('eqd'); if (!d) { d = document.createElement('div'); d.id = 'eqd'; document.body.appendChild(d); d.addEventListener('pointerdown', e => { if (e.target.closest('button')) { e.preventDefault(); this.levanta(); } }); } if (!this.on || !this.cama || x) { d.className = ''; return; } const G_ = this.gente(), f = G_.filter(j => !j.camaEn); d.className = 'on'; d.innerHTML = f.length ? `<p>Esperando a que se acueste${f.length > 1 ? 'n' : ''} <b>${f.map(j => esc(j.n)).join(', ')}</b><small>${G_.length + 1 - f.length} de ${G_.length + 1} en la cama</small></p><button>LEVANTARSE</button>` : '';
  },

  // ── Muerte: hospital, 50 fichas y tu Vocho afuera ──
  ponHospital(c) {
    this.hos.set(c, null); let h = null, m = null, mv = -1e9; for (let j = -c.r - 1; j <= c.r + 1; j++) for (let i = -c.r - 1; i <= c.r + 1; i++) { const X = c.cx + i, Z = c.cz + j; if (Mundo.ciudadEn(X, Z) !== c) continue; for (const e of this.plan0.call(Mundo, X, Z).eds) { const d = Math.hypot(e.x + e.w * 2 - c.x, e.z + e.d * 2 - c.z); if (e.uso === 'hospital') { if (!h || d < h.d_) h = Object.assign(e, { d_: d }); continue; } if (e.principal || e.uso === 'policia' || e.uso === 'radio' || !e.pisos || (J.ini && e.id === J.ini.ed)) continue; const v = Math.min(24, e.w * e.d) * 9 - d * .55 - (e.uso === 'casa' ? 60 : 0) - Math.abs(e.pisos - 2) * 6; if (v > mv) { mv = v; m = e; } } } if (!h && m) { m.uso = 'hospital'; m.D = null; h = m; } this.hos.set(c, h);
  },
  hospital(x, z) { const L = Mundo.ciudades.slice().sort((a, b) => Math.hypot(a.x - x, a.z - z) - Math.hypot(b.x - x, b.z - z)); let m = null, md = 1e9; for (const c of L.slice(0, 3)) { Mundo.plan(c.cx, c.cz); const h = this.hos.get(c); if (!h) continue; const d = Math.hypot(h.x - x, h.z - z); if (d < md) { md = d; m = h; } } if (!m.D) disenar(m); return m; },
  // De pie junto a una camilla, y el Vocho libre frente a la entrada
  acomoda(h) {
    let c = null; for (const p of Sec.pisos.values()) if (p.e.id === h.id && p.f === 0) for (const o of p.objs) if (o.t === 'cama' && (!c || hash(o.x * 10 | 0, o.z * 10 | 0, this.yo) < hash(c.x * 10 | 0, c.z * 10 | 0, this.yo))) c = o; const q = pEd(h), cx = c ? c.x : h.x + h.w * 2, cz = c ? c.z : h.z + h.d * 2; let ok = 0;
    for (let r = .7; r < 5 && !ok; r += .25) for (let k = 0; k < 16 && !ok; k++) { const a = k / 16 * TAU, x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; if (x < h.x + .5 || z < h.z + .5 || x > h.X1 - .5 || z > h.Z1 - .5 || ocupado(x, z, h.y + .3, h.y + 1.7, .32)) continue; P.x = x; P.z = z; P.y = piso(x, z, h.y + .3); ok = 1; } if (!ok) { P.x = cx; P.z = cz; P.y = piso(cx, cz, h.y + .3); J.despeja(); } P.ry = Math.atan2(-(q.x - P.x), -(q.z - P.z)); P.rx = 0;
    if (!Coche.a) Coche.crear({ gas: 8, lista: true }); const A = Coche.a; Object.assign(A, { gas: Math.max(A.gas, 8), vida: Math.max(A.vida, 150), lista: true, v: 0, vl: 0, px: 0, rz: 0, tat: 0, rev: 1 }); if (A._cj) { for (const c of A._cj) c.off = true; A._cj = A._s = null; } const o = Coche.hueco(q.x, q.z, 0, 4, 45); if (o) Object.assign(A, o); else Object.assign(A, { x: q.x, z: q.z }); A.y = suelo(A.x, A.z); Coche.colo(); this.coche();
  },
  async renace() {
    if (this.cort) return; this.cort = 1; J.cortinaYa = 1; const f = P.fichas, paga = f >= 50, tr = P.armas.filter(a => a.id !== 'barreta').length || Object.keys(P.inv).some(k => IT[k].t !== 'mision'); this.cama = null; this.panDor(); this.reparte(); await J.cortina('Alguien te arrastró hasta el hospital'); const h = this.hospital(P.x, P.z);
    if (paga) P.fichas -= 50; else this.kit(); Object.assign(P, { hp: P.hpMax, arm: 0, ene: 100, ven: 0, adr: 0, sed: Math.max(P.sed, 45), ham: Math.max(P.ham, 45), vx: 0, vy: 0, vz: 0, ex: 0, ez: 0, aga: false, desl: 0, trepa: null, rec: null, camb: 0, auto: null, suelo: true, ojo: 1.62, x: h.x + h.w * 2, y: h.y + .05, z: h.z + h.d * 2, pen: [] });
    await J.llena(P.x, P.y, P.z); this.acomoda(h); P.muerto = 0; P.niv = Nav.nivel(P.x, P.y, P.z); $('muerte').className = ''; J.cine = null; J.yA = undefined; Manos.cl = null; Manos.poner(P.arma); UI.municion(); $('carga').className = 'va'; J.cortinaYa = 0; this.cort = 0; this.tPro = J.t + 5; J.t0 = Math.min(J.t0, 60); this.tS = 0; this.guarda(1);
    UI.titulo('Hospital', paga ? 'Te cobraron 50 fichas. Conservas lo que traías.' : f > 0 || tr ? 'No te alcanzó para pagar: se quedaron con lo que traías.' : 'Empiezas otra vez con lo básico.'); setTimeout(() => { if (this.on) UI.aviso('Tu Vocho está afuera, con todo lo de la cajuela', 2); }, 3200);
  },

  // ── Bucle de red: corre siempre, aunque estés en un menú, muerto o cargando ──
  paso(dt) {
    Red.paso(); if (!this.listo) return; const t = performance.now(); if (this.tSue !== undefined && !this.cort) { const d = Math.min(1, (t - this.tSue) / 1000); this.wt += d; this.sue = Math.max(0, this.sue - 62 * d / 600); } this.tSue = t; P.sue = this.sue; J.freno = 0;
    if (t > this.tH) { this.tH = t + 1000; if (this.manda()) this.pulso(); this.duermen(); if (this.cama) this.panDor(); } if (t > this.tM) { this.tM = t + 250; this.cambios(); this.estado(); this.campana(); const y = eqStr(Mision.e.iny); if (y !== this.iny) { this.iny = y; this.todos({ k: 'in', y }); } } if (this.guiaI === this.yo && t > this.tD) { this.tD = t + 500; this.mandaMis(); }
    if (this.pend && t - this.tGu > 4000 || t - this.tGu > 60000) this.guarda(1); this.fotos(t); this.pasoRiv(t, dt);
  },
  // Lo mío que cambia poco: qué estoy usando y dónde dejé el Vocho
  estado() { const u = Mec.act ? this.ufo || '' : UI.pan === 'tienda' ? 'tienda:' + Puesto.id : ''; if (u !== this.uso_) { this.uso_ = u; this.todos({ k: 'us', u }); } const A = Coche.a, c = A && !P.auto ? [A.x, A.y, A.z, A.a].map(v => +v.toFixed(2)) : null, s = c ? c.join() : P.auto ? 'v' : ''; if (s !== this.co_) { this.co_ = s; this.todos({ k: 'co', c, v: P.auto ? 1 : 0 }); } },
  coche() { this.co_ = null; }, r_us(m, j) { j.uso = m.u; }, r_co(m, j) { if (m.c) this.pon(j, m.c); else if (!m.v) j.co = null; },
  pon(j, c) { this.suelta(j); j.co = { x: c[0], y: c[1], z: c[2], a: c[3] }; j.man = 0; },
  r_in(m) { Mision.e.iny = JSON.parse(m.y); this.iny = m.y; },
  // Pantalla apagada o cambio de app: el equipo sigue sin ti y retoma cuando vuelves
  oculta(si) { if (!this.on || !this.listo) return; this.aus = si ? 1 : 0; if (si) { this.guarda(1); if (this.cama) this.levanta(); this.reparte(); } else { this.tSue = undefined; this.tH = 0; } this.todos({ k: 'au', a: this.aus }); }, r_au(m, j) { j.aus = m.a; if (m.a) this.adopta(j.i); else j.tV = performance.now(); this.panDor(); this.duermen(); }
};
