'use strict';
// ───────── Cajuela del Vocho y bancos de trabajo ─────────
// Lo que guardas vive en la partida (mod.caj): i = cosas, a = armas. Con el Vocho cerca, el material de la cajuela también sirve para fabricar.
const Caj = {
  get TOPE() { return hv('fondo') || 200; }, m: 'g', q: 1, ks: null,
  t: () => mod.caj || (mod.caj = { i: {}, a: [] }),
  hayCoche: () => !!(Coche.a && Coche.a.lista),
  cerca() { return this.hayCoche() && !!mod.caj && dJ(Coche.a) < 45; },
  peso() { const t = this.t(); let p = 0; for (const k in t.i) p += IT[k].p * t.i[k]; for (const a of t.a) p += AR[a.id].p; return p; },
  // Material a la mano: primero lo que traes, luego lo de la cajuela
  hay(k) { return (P.inv[k] || 0) + (this.cerca() ? mod.caj.i[k] || 0 : 0); },
  gasta(k, n) { if (this.hay(k) < n) return false; const a = Math.min(n, P.inv[k] || 0); if (a) P.quita(k, a); if (n > a) this.saca(k, n - a); return true; },
  saca(k, n) { const i = this.t().i; i[k] -= n; if (i[k] <= 0) delete i[k]; },
  material: () => Object.keys(P.inv).filter(k => IT[k].t === 'comp' && P.inv[k] > 0),
  pesoMat() { return this.material().reduce((s, k) => s + IT[k].p * P.inv[k], 0); },
  abre() { this.ya = ''; this.m = P.armas.length + Object.keys(P.inv).length ? 'g' : 's'; this.ks = null; UI.sel = null; Son.pon('g_puerta', { v: .5 }); UI.abre('cajuela'); },
  cabe(k, n) { const p = IT[k].p; return Math.min(n, p > 0 ? Math.max(0, Math.floor((this.TOPE - this.peso()) / p + 1e-6)) : n); },
  guarda(k, n) { n = this.cabe(k, n); if (n < 1 || !P.quita(k, n)) return 0; const i = this.t().i; i[k] = (i[k] || 0) + n; if (IT[k].t === 'bala') UI.municion(); return n; },
  todo() { let n = 0; for (const k of this.material()) n += this.guarda(k, P.inv[k]); Son.pon(n ? 'g_puerta' : 'error', { v: .5, seco: 1 }); UI.sel = null; this.ks = null; UI.pinta(); },
  // ── Reparar con la repetida: la elegida se queda y se compone; la del otro lado se gasta ──
  // Queda siempre mejor que la mejor de las dos. Lo que traiga montado la que se gasta y le falte a la elegida, se le pasa.
  arregla(s, o) { const c = Math.min(100, Math.round(Math.max(s.cond, o.cond) + Math.max(12, Math.min(s.cond, o.cond) * .35) * (1 + hv('armero') / 100))); return { c, m: ['sil', 'mira', 'ext'].filter(k => o[k] && !s[k]) }; },
  // La del otro lado que mejor la deja; si dos la dejan igual, se gasta la más acabada
  gemela(x) { if (!x || !x.a) return null; const g = this.m === 'g'; let b = null; (g ? this.t().a : P.armas).forEach((a, j) => { if (a.id !== x.a.id) return; const q = this.arregla(x.a, a); if (!b || q.c > b.c || (q.c === b.c && a.cond < b.a.cond)) b = { a, j, c: q.c, m: q.m, mano: !g && Puesto.mano(a, j) }; }); return b; },
  repara() {
    const A = this.actual(), b = A && this.gemela(A.x); if (!b || (Math.round(A.x.a.cond) >= 100 && !b.m.length)) return Son.pon('error', { v: .5, seco: 1 }); const s = A.x.a;
    s.cond = Math.max(s.cond, b.c); s.ator = 0; for (const k of b.m) s[k] = 1; if (A.g) this.t().a.splice(b.j, 1); else UI.quitaArma(b.j);
    if (A.g && b.m.length && s === P.arma) { Manos.cl = null; Manos.poner(s); } UI.municion(); this.ya = A.x.k + s.id; Son.pon('corredera', { v: .8, seco: 1 }); UI.pinta();
  },
  // ── Lista: guardar enseña solo lo que traes; sacar, solo lo que hay dentro ──
  lista() {
    const g = this.m === 'g', t = this.t(), I = g ? P.inv : t.i, A = g ? P.armas : t.a, O = ['comp', 'pone', 'kit', 'mod', 'herr', 'bala', 'placa', 'lanza', 'curar', 'adren', 'usar', 'val', 'nota'];
    const L = Object.keys(I).filter(k => I[k] > 0 && IT[k].t !== 'mision').sort((a, b) => O.indexOf(IT[a].t) - O.indexOf(IT[b].t) || IT[b].p * I[b] - IT[a].p * I[a]).map(k => ({ k: 'k' + k, i: k, ic: k, n: IT[k].n, hay: I[k], p: IT[k].p * I[k], l: IT[k].t === 'bala' || k === 'clavos' || k === 'tornillo' || k === 'casquillo' ? 10 : 1 }));
    const W = A.map((a, j) => ({ k: 'a' + j, j, a, ic: 'a:' + a.id, n: AR[a.id].n, hay: 1, p: AR[a.id].p, l: 1, mano: g && Puesto.mano(a, j) })); return [...L, ...W];
  },
  actual() {
    const g = this.m === 'g', x = this.lista().find(x => x.k === UI.sel); if (!x) return null; const max = x.a ? 1 : g ? this.cabe(x.i, x.hay) : x.hay; if (this.ks !== x.k) { this.ks = x.k; this.q = g ? max : Math.min(x.l, max); } this.q = max > 0 ? lim(this.q, 1, max) : 0; let no = '';
    if (x.mano) no = 'La traes en la mano. Empuña otra para poder guardarla.'; else if (g && (x.a ? this.peso() + x.p > this.TOPE : max < 1)) no = 'La cajuela ya va llena.'; else if (!g && x.a) { if (P.armas.some(a => a.id === x.a.id)) no = 'Ya traes una igual. Repárala o guarda la tuya.'; else if (P.armas.length >= 8) no = 'Ya traes 8 armas. Guarda una primero.'; }
    return { g, x, max, n: this.q, no };
  },
  toca(D) { if (D.tm) { this.m = D.tm; this.ya = ''; UI.sel = null; this.ks = null; } else { const A = this.actual(); if (!A || !A.max) return; this.q = lim(D.cu === 'max' ? A.max : this.q + (D.cu === '+' ? A.x.l : -A.x.l), 1, A.max); } Son.pon('ui', { v: .45, seco: 1 }); UI.pinta(); },
  pasa() {
    const A = this.actual(); if (!A || A.no) return Son.pon('error', { v: .5, seco: 1 }); const { g, x, n } = A, t = this.t();
    if (x.a) { const a = x.a, c = { id: a.id, cond: a.cond, mun: 0, sil: a.sil || 0, mira: a.mira || 0, ext: a.ext || 0 }; if (g) { UI.quitaArma(x.j); t.a.push(c); } else { if (!P.darArma(c)) return; t.a.splice(x.j, 1); } UI.sel = null; this.ya = ''; }
    else { if (g) this.guarda(x.i, n); else { this.saca(x.i, n); P.da(x.i, n, 1); } if (n >= x.hay) UI.sel = null; }
    this.ks = null; Son.pon('ui', { v: .6, seco: 1 }); UI.pinta();
  },
  vista() {
    const g = this.m === 'g', L = this.lista(), A = this.actual(), w = P.peso(), c = this.peso(), pm = this.pesoMat(), kg = v => v >= 10 ? v.toFixed(0) : v.toFixed(1);
    const fila = x => `<button data-sel="${x.k}" class="${x.k === UI.sel ? 'on' : ''}${x.mano ? ' no' : ''}">${UI.ic(x.ic, 30)}<b>${x.n}<small>${x.mano ? (this.gemela(x) ? 'En mano · repetida' : 'En tu mano · ' + Math.round(x.a.cond) + ' %') : x.a ? (this.gemela(x) ? Math.round(x.a.cond) + ' % · repetida' : 'Estado ' + Math.round(x.a.cond) + ' %') : (g ? 'Traes ' : 'Hay ') + x.hay}</small></b><u>${kg(x.p)} kg</u></button>`;
    return `<div class="tot"><h2>Cajuela del Vocho</h2><span${w > P.cap ? ' class="nop"' : ''}>Tú: <b>${w.toFixed(1)}</b> de ${P.cap} kg</span><span>Cajuela: <b>${c.toFixed(1)}</b> de ${this.TOPE} kg</span><button class="cx" data-a="cierra" aria-label="Cerrar">${svg('x')}</button></div>
<div class="tq"><button data-tm="g" class="${g ? 'on' : ''}">GUARDAR<small>lo que traes tú</small></button><button data-tm="s" class="${g ? '' : 'on'}">SACAR<small>lo que hay dentro</small></button><button data-a="cajT" class="ct" ${pm > 0 ? '' : 'disabled'}>GUARDAR TODO EL MATERIAL<small>${pm > 0 ? 'te quitas ' + kg(pm) + ' kg' : 'no traes material'}</small></button></div>
<div class="tb"><div class="lis"><div class="cel">${L.map(fila).join('') || `<p class="va">${g ? 'No traes nada encima.' : 'La cajuela está vacía.'}</p>`}</div></div><div class="det">${A ? this.detalle(A) : `<p class="va gu">Con el Vocho cerca, lo que guardes aquí también sirve para fabricar.</p>`}</div></div>`;
  },
  detalle({ g, x, max, n, no }) {
    const can = !x.a && max > 1, b = g ? 'GUARDAR' : 'SACAR', w = this.gemela(x), lleno = w && Math.round(x.a.cond) >= 100 && !w.m.length, NM = { sil: 'silenciador', mira: 'mira', ext: 'cargador ampliado' }, ya = x.a && this.ya === x.k + x.a.id, p = x.a ? x.p : IT[x.i].p * n, de = !g && !no && P.peso() + p > P.cap;
    return `<div class="tc">${UI.ic(x.ic, 54)}<div><h2>${x.n}</h2>${x.i && IT[x.i].d ? `<p>${esc(IT[x.i].d)}</p>` : ''}</div></div><ul><li><span>${g ? 'Te quitas' : 'Te echas encima'}</span><b>${p.toFixed(1)} kg</b></li>${x.a ? `<li><span>Estado</span><b>${Math.round(x.a.cond)} %</b></li>` : ''}${w && !lleno ? `<li><span>Reparada queda</span><b>${Math.max(w.c, Math.round(x.a.cond))} %</b></li><li><span>Se gasta</span><b>${g ? 'la de la cajuela' : w.mano ? 'la que traes en la mano' : 'la que traes'}, al ${Math.round(w.a.cond)} %</b></li>${w.m.length ? `<li><span>Le pasa</span><b>${w.m.map(k => NM[k]).join(', ')}</b></li>` : ''}` : ''}</ul>${ya ? `<p class="mo">Reparada: quedó al ${Math.round(x.a.cond)} %.</p>` : ''}${lleno ? '<p class="mo">Ya está al 100 %: no necesita reparación.</p>' : ''}${de ? '<p class="mo">Con esto te pasas de peso y ya no puedes correr.</p>' : ''}${can ? `<div class="can"><button data-cu="-" aria-label="Menos" ${n <= 1 ? 'disabled' : ''}>−</button><b>${n}</b><button data-cu="+" aria-label="Más" ${n >= max ? 'disabled' : ''}>+</button><button data-cu="max" ${n >= max ? 'disabled' : ''}>TODO</button></div>` : ''}${no ? `<p class="nop">${no}</p>` : ''}<div class="ac${w ? ' dos' : ''}"><button data-a="cajP" ${no ? 'disabled' : ''}>${b}${x.a || n < 2 ? '' : ' ' + n}</button>${w ? `<button data-a="cajR" ${lleno ? 'disabled' : ''}>REPARAR ARMA</button>` : ''}</div>`;
  }
};
UI.v_cajuela = () => Caj.vista();

// ───────── Dónde hay banco ─────────
const Bancos = {
  N: { taller: 'Taller', policia: 'Policía', armeria: 'Armería', bodega: 'Bodega', granero: 'Granero', gasolinera: 'Gasolinera', cuartel: 'Cuartel', campamento: 'Campamento', mina: 'Mina' }, kc: '', c: [],
  // Los 12 edificios con banco más cercanos al jugador
  cerca() {
    const X = Math.floor(P.x / CH), Z = Math.floor(P.z / CH), k = SEMILLA + ':' + X + ',' + Z; if (this.kc !== k) { this.kc = k; const L = [];
      for (let r = 0; r <= 14; r++) { if (L.length >= 12 && r > 3) break; for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue; const a = X + i, b = Z + j; if (Math.abs(a) > LIMC || Math.abs(b) > LIMC || (!Mundo.ciudadEn(a, b) && !Mundo.lugar(a, b))) continue; for (const e of Mundo.plan(a, b).eds) if (BANCO[e.uso]) L.push({ e, x: e.x + e.w * 2, z: e.z + e.d * 2, n: this.N[e.uso] }); } } this.c = L; }
    return this.c.sort((a, b) => dJ(a) - dJ(b)).slice(0, 12);
  },
  // El más cercano; si su planta ya está cargada, el mueble exacto
  uno() { const b = this.cerca()[0]; if (!b) return null; const p = Sec.pisos.get(b.e.id + ':0'), o = p && p.objs && p.objs.find(o => o.t === 'banco'); return o ? { x: o.x, z: o.z, n: b.n, e: b.e } : b; },
  rumbo(b) { return ['norte', 'noreste', 'este', 'sureste', 'sur', 'suroeste', 'oeste', 'noroeste'][Math.round(((Math.atan2(b.x - P.x, -(b.z - P.z)) + TAU) % TAU) / TAU * 8) % 8]; },
  texto() { const b = this.uno(); if (!b) return ''; const d = dJ(b); return d < 25 ? `Hay uno aquí mismo: ${b.n}.` : `El más cercano: ${b.n}, a ${Math.round(d / 10) * 10} m al ${this.rumbo(b)}.`; },
  // Los bancos se marcan solo en el mapa; en la brújula y en la pantalla, nada
  ver() { const b = this.uno(); if (b) UI.mk = lim(120 / Math.max(60, dJ(b)), .11, .9); UI.pan = 'mapa'; UI.sel = null; Son.pon('ui', { v: .45, seco: 1 }); UI.pinta(); }
};
const BAN = '#ffd9b0';
// Silueta de martillo para el banco: no se parece a una misión ni al Vocho
function silBanco(x, X, Y) { const f = () => { x.beginPath(); x.moveTo(-6, -4.6); x.lineTo(3.2, -4.6); x.quadraticCurveTo(6.4, -4.4, 7.4, -1.2); x.lineTo(2.6, -.6); x.lineTo(-6, -.6); x.closePath(); x.moveTo(-2.4, -.6); x.lineTo(.6, -.6); x.lineTo(.6, 8.6); x.lineTo(-2.4, 8.6); x.closePath(); }; x.save(); x.translate(X, Y); x.rotate(.55); f(); x.lineJoin = 'round'; x.strokeStyle = 'rgba(16,10,4,.9)'; x.lineWidth = 3; x.stroke(); x.fillStyle = BAN; x.fill(); x.restore(); }
