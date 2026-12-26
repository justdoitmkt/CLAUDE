'use strict';
// ───────── El puesto ─────────
// Lo que hay en cada puesto vive en la partida (J.tie): no se sortea al abrir, ni al cargar, ni al cambiar el día.
// Solo cambia por tres motivos: le compras, le vendes, o le surten cada CADA días.
const Puesto = {
  CADA: 3, id: '', m: 'c', q: 1, ks: null,
  ARMAS: ['m1911', 'glock', 'r870', 'w94', 'm29', 'uzi', 'mp5', 'ak', 'm4', 'r700', 'm60', 'm82'],
  BALAS: { m9: 60, m45: 42, m44: 18, m12: 20, m762: 60, m556: 60, m3030: 21, m308: 40, m50: 10 },
  FIJO: [['agua', 5], ['frijol', 4], ['venda', 4], ['ganzua', 6]],
  AVECES: [['placa', 3], ['granada', 2], ['gasolina', 5], ['kit', 1], ['botiquin', 1], ['atun', 3], ['cinta', 3], ['aceite', 2]],
  // ── Existencias ──
  abre(o) { this.id = o.id.split(':')[0]; this.m = 'c'; this.ks = null; UI.sel = null; const t = this.t(); t.L = t.L.filter(q => q.n > 0 || !q.tu); UI.abre('tienda'); },
  t() { const T = J.tie || (J.tie = {}), t = T[this.id] || (T[this.id] = this.nuevo()); if (J.dia >= t.s) this.surte(t); return t; },
  azar(d) { const [a, b] = this.id.split(',').map(Number); return Azar(hash(a * 131 + d, b, SEMILLA)); },
  nuevo() {
    const [a, b] = this.id.split(',').map(Number), cap = !!(Mundo.ciudadEn(a, b) || {}).capital, r = this.azar(0), t = { L: [], f: cap ? 900 : 400, b: cap ? 900 : 400, s: J.dia + this.CADA };
    for (let i = cap ? 4 : 3; i--;) this.arma(t, r); for (const [k, n] of this.FIJO) this.pon(t, k, n); this.pon(t, 'm9', this.BALAS.m9); this.pon(t, 'm45', this.BALAS.m45); for (const [k, n] of this.AVECES) if (r.si(.55)) this.pon(t, k, n); if (r.si(.45)) this.pon(t, r.de(['mira', 'sil9', 'carg']), 1); return t;
  },
  pon(t, k, n) { const q = t.L.find(q => q.i === k); if (q) { q.m = Math.max(q.m || 0, n); q.n = Math.max(q.n, n); } else t.L.push({ i: k, n, m: n }); },
  // Si vende un arma, vende también sus balas
  arma(t, r, nu) { const A = this.ARMAS.slice(0, 5 + P.nivel).filter(a => !t.L.some(q => q.a === a)); if (!A.length) return; const a = r.de(A), c = AR[a].cal, j = t.L.findIndex(q => !q.a); t.L.splice(j < 0 ? t.L.length : j, 0, { a, cond: r.ent(60, 95), n: 1, nu }); this.pon(t, c, this.BALAS[c]); },
  surte(t) {
    const r = this.azar(t.s); t.L = t.L.filter(q => q.n > 0 || q.m); for (const q of t.L) { q.nu = 0; if (q.m && q.n < q.m) { q.n = q.m; q.nu = 1; } }
    let n = t.L.filter(q => q.a).length; while (n > 9) { const i = t.L.findIndex(q => q.a && q.tu); if (i < 0) break; t.L.splice(i, 1); n--; } if (n < 5) this.arma(t, r, 1);
    t.f = Math.max(t.f, t.b); t.u = J.dia; while (t.s <= J.dia) t.s += this.CADA;
  },
  falta(t) { const d = t.s - J.dia; return d === 1 ? 'mañana' : 'en ' + d + ' días'; },
  // ── Precios: siempre por la cantidad completa. Comprar redondea hacia arriba y vender hacia abajo ──
  fac(t) { return t.fd === J.dia ? t.fac : 1; },
  extra: a => (a.sil ? 80 : 0) + (a.mira ? 90 : 0) + (a.ext ? 70 : 0),
  vale(a, id) { return (AR[id].v + this.extra(a)) * (.35 + a.cond / 100 * .65); },
  pc(t, q, n) { return Math.max(1, Math.ceil((q.a ? this.vale(q, q.a) : IT[q.i].v * n) * this.kc(t) - 1e-6)); },
  kc(t) { return 1.35 * this.fac(t) * (1 - hv('regaton') / 100); },
  pv(t, o, n) { return Math.max(1, Math.floor((o.a ? this.vale(o.a, o.a.id) : IT[o.i].v * n) * Math.min(.5 / Math.max(.7, this.fac(t)) * (1 + hv('regaton', 1) / 100), this.kc(t) * .9) + 1e-6)); },
  lote: k => IT[k].t === 'bala' || (IT[k].t === 'comp' && IT[k].v === 1 && k !== 'botella') ? 10 : 1,
  // ── Qué se puede y por qué no ──
  // Lo que él tiene
  suyo(t) { return t.L.map((q, i) => { const k = 'c' + i, l = q.a ? 1 : Math.min(this.lote(q.i), q.n || 1); return { k, q, a: q.a, i: q.i, ic: q.a ? 'a:' + q.a : q.i, n: q.a ? AR[q.a].n : IT[q.i].n, hay: q.n, l, p: this.pc(t, q, l), no: q.n <= 0 }; }); },
  // Lo que tú traes, y nada más
  mano: (a, j) => a === P.arma || (P.armas.length === 1 && P.act < 0) || (P.camb && j === P.sig),
  mio(t) { return [...P.armas.map((a, j) => ({ k: 'va' + j, j, a: a.id, o: { a }, ic: 'a:' + a.id, n: AR[a.id].n, hay: 1, l: 1, p: this.pv(t, { a }, 1), no: this.mano(a, j), mano: this.mano(a, j) })), ...Object.keys(P.inv).filter(k => P.inv[k] > 0 && IT[k].v > 0).sort((a, b) => IT[b].v - IT[a].v).map(i => { const l = Math.min(this.lote(i), P.inv[i]); return { k: 'v' + i, i, o: { i }, ic: i, n: IT[i].n, hay: P.inv[i], l, p: this.pv(t, { i }, l) }; })]; },
  topeC(t, x) { if (x.a) return x.hay > 0 && x.p <= P.fichas ? 1 : 0; let n = Math.min(x.hay, Math.floor(P.fichas / (IT[x.i].v * 1.35 * this.fac(t))) + 1); while (n > 0 && this.pc(t, x.q, n) > P.fichas) n--; return Math.max(0, n); },
  topeV(t, x) { if (x.mano) return 0; if (x.a) return x.p <= t.f ? 1 : 0; let n = Math.min(x.hay, Math.ceil((t.f + 1) * 2 / IT[x.i].v) + 1); while (n > 0 && this.pv(t, x.o, n) > t.f) n--; return n; },
  actual() { const t = this.t(), c = this.m === 'c', x = (c ? this.suyo(t) : this.mio(t)).find(x => x.k === UI.sel); if (!x) return null; const max = c ? this.topeC(t, x) : this.topeV(t, x); if (this.ks !== x.k) { this.ks = x.k; this.q = x.l; } if (max > 0) this.q = lim(this.q, Math.min(x.l, max), max); else this.q = x.l; const n = this.q, p = c ? this.pc(t, x.q, n) : this.pv(t, x.o, n); let no = '';
    if (c) { if (x.hay <= 0) no = x.a ? 'Esta ya se la compraste.' : x.q.m ? 'Se le acabó. Le llega más ' + this.falta(t) + '.' : 'Se le acabó.'; else if (max < 1) no = 'Te faltan ' + (p - P.fichas) + ' fichas.'; else if (x.a && P.armas.length >= 8) no = 'Ya traes 8 armas. Véndele o tira una primero.'; }
    else if (x.mano) no = 'La traes en la mano. Empuña otra para poder venderla.'; else if (max < 1) no = 'A Ezequiel solo le quedan ' + t.f + ' fichas. Junta más ' + this.falta(t) + ', o cuando le compres algo.';
    return { t, c, x, max, n, p, no }; },
  // ── Tocar ──
  toca(D) { if (D.tm) { this.m = D.tm; UI.sel = null; this.ks = null; } else { const A = this.actual(); if (!A || !A.max) return; this.q = lim(D.cu === 'max' ? A.max : this.q + (D.cu === '+' ? A.x.l : -A.x.l), Math.min(A.x.l, A.max), A.max); } Son.pon('ui', { v: .45, seco: 1 }); UI.pinta(); },
  trato() {
    const A = this.actual(); if (!A || A.no) return Son.pon('error', { v: .5, seco: 1 }); const { t, c, x, n, p } = A;
    if (c) { const q = x.q; if (q.a) { if (!P.darArma({ id: q.a, cond: q.cond, mun: 0, sil: q.sil || 0, mira: q.mira || 0, ext: q.ext || 0 })) return; } else P.da(q.i, n, 1); q.n -= q.a ? 1 : n; q.nu = 0; P.fichas -= p; t.f += p; if (Math.random() < .6) Dichos.ezequiel('e_compra'); }
    else { if (x.a) { const a = P.armas[x.j]; UI.quitaArma(x.j); t.L = t.L.filter(q => q.a !== a.id || q.n > 0); t.L.unshift({ a: a.id, cond: a.cond, sil: a.sil || 0, mira: a.mira || 0, ext: a.ext || 0, n: 1, tu: 1 }); UI.sel = null; } else { if (!P.quita(x.i, n)) return; const q = t.L.find(q => q.i === x.i); if (q) q.n += n; else t.L.push({ i: x.i, n, tu: 1 }); if (!P.inv[x.i]) UI.sel = null; } P.fichas += p; t.f -= p; if (Math.random() < .6) Dichos.ezequiel('e_vende'); }
    Son.pon('fichas', { v: .8, seco: 1 }); UI.pinta();
  },
  // ── Pantalla ──
  vista() {
    const t = this.t(), c = this.m === 'c', L = c ? this.suyo(t) : this.mio(t), A = this.actual(), f = this.fac(t);
    const fila = x => `<button data-sel="${x.k}" class="${x.k === UI.sel ? 'on' : ''}${x.no ? ' no' : ''}">${UI.ic(x.ic, 30)}<b>${x.n}<small>${c ? x.hay <= 0 ? (x.a ? 'COMPRADA' : 'AGOTADO') : (x.a ? 'Estado ' + Math.round(x.q.cond) + ' %' : 'Tiene ' + x.hay) + (x.q.nu ? ' · nuevo' : x.q.tu ? ' · se lo vendiste' : '') : x.mano ? 'En tu mano' : x.a ? 'Estado ' + x.o.a.cond + ' %' : 'Traes ' + x.hay}</small></b><u>${x.hay <= 0 ? '' : (x.l > 1 ? x.l + ' por ' : '') + x.p}</u></button>`;
    return `<div class="tot"><h2>Puesto de Ezequiel</h2><span>Tú: <b>${P.fichas}</b> fichas</span><span>Ezequiel: <b>${t.f}</b> fichas</span><button data-a="rega" ${t.fd === J.dia ? 'disabled' : ''}>${t.fd === J.dia ? 'YA REGATEASTE HOY' : 'REGATEAR'}</button><button class="cx" data-a="cierra" aria-label="Cerrar">${svg('x')}</button></div>
<div class="tq"><button data-tm="c" class="${c ? 'on' : ''}">COMPRAR<small>lo que tiene Ezequiel</small></button><button data-tm="v" class="${c ? '' : 'on'}">VENDER<small>lo que traes tú</small></button><p>${f < 1 ? `Trato de hoy: ${c ? 'te cobra ' + Math.round((1 - f) * 100) + ' % menos' : 'te paga ' + Math.round((1 / Math.max(.7, f) - 1) * 100) + ' % más'}.` : f > 1 ? `Hoy está enojado: ${c ? 'te cobra ' + Math.round((f - 1) * 100) + ' % más' : 'te paga ' + Math.round((1 - 1 / f) * 100) + ' % menos'}.` : `${t.u === J.dia ? 'Hoy le llegó mercancía. La próxima, ' : 'Le llega mercancía '}${this.falta(t)}.`}</p></div>
<div class="tb"><div class="lis"><div class="cel">${L.map(fila).join('') || '<p class="va">No traes nada que se pueda vender.</p>'}</div></div><div class="det">${A ? this.detalle(A) : `<p class="va gu">${c ? 'Esto es de Ezequiel. Elige algo para ver cuánto cuesta.' : L.length ? 'Esto es lo que traes encima. Elige algo para ver cuánto te da.' : 'Cuando traigas algo de valor, aquí aparece.'}</p>`}</div></div>`;
  },
  detalle({ t, c, x, max, n, p, no }) {
    const I = x.i && IT[x.i], W = x.a && AR[x.a], li = [], av = [], a = x.a && (c ? x.q : x.o.a);
    if (W) { li.push(['Estado', Math.round(a.cond) + ' %']); if (W.cal) li.push(['Usa', IT[W.cal].n], ['Traes de esas balas', P.inv[W.cal] || 0]); const m = [a.sil && 'silenciador', a.mira && 'mira', a.ext && 'cargador ampliado'].filter(Boolean); if (m.length) li.push(['Trae', m.join(', ')]); if (c && x.hay > 0) { const v = P.armas.find(q => q.id === x.a); if (v) av.push(v.cond >= a.cond ? `Ya traes una mejor, al ${Math.round(v.cond)} %. Esta solo te sirve de refacciones: +12 % de estado.` : `Ya traes una al ${Math.round(v.cond)} %. Esta la reemplaza.`); } if (!c && !x.mano && a.mun) av.push('Te quedas con las ' + a.mun + ' balas que tiene cargadas.'); }
    else { li.push(['Ezequiel tiene', c ? x.hay : (t.L.find(q => q.i === x.i) || { n: 0 }).n], ['Tú traes', P.inv[x.i] || 0]); if (I.t === 'bala') { const u = P.armas.filter(q => AR[q.id].cal === x.i).map(q => AR[q.id].n); li.push(['Sirve para', u.join(', ') || 'ninguna de tus armas']); } }
    if (c && !no && P.peso() <= P.cap && P.peso() + (W ? W.p : I.p * n) > P.cap) av.push('Con esto te pasas de peso y caminas más lento.');
    const can = !x.a && max > Math.min(x.l, max), b = c ? 'COMPRAR' : 'VENDER';
    return `<div class="tc">${UI.ic(x.ic, 54)}<div><h2>${x.n}</h2>${I && I.d ? `<p>${esc(I.d)}</p>` : ''}</div></div><ul>${li.map(l => `<li><span>${l[0]}</span><b>${l[1]}</b></li>`).join('')}</ul>${av.map(s => `<p class="mo">${s}</p>`).join('')}${can ? `<div class="can"><button data-cu="-" aria-label="Menos" ${n <= x.l ? 'disabled' : ''}>−</button><b>${n}</b><button data-cu="+" aria-label="Más" ${n >= max ? 'disabled' : ''}>+</button><button data-cu="max" ${n >= max ? 'disabled' : ''}>${max < x.hay ? 'MÁXIMO' : 'TODO'}</button></div>` : ''}${no ? `<p class="nop">${no}</p>` : ''}<div class="ac"><button data-a="trato" ${no ? 'disabled' : ''}>${b}${x.a || n < 2 ? '' : ' ' + n}${x.hay > 0 ? ' · ' + (c ? '' : '+') + p + (p === 1 ? ' ficha' : ' fichas') : ''}</button></div>`;
  },
  // ── Un regateo por día y por puesto; si cierras a medias, vale lo último que ofreció ──
  regatea() { const t = this.t(), o = {}; if (t.fd === J.dia) return; UI.pan = null; $('pan').className = ''; J.pausa = false; Mec.abrir('regateo', o, (ok, v) => { if (o.int) { v = ok ? v : o.me ?? 1; t.fd = J.dia; t.fac = v * (P.hab.regaton ? .85 : 1); Radio.di(v > 1 ? 'v_tienda4' : 'v_tienda3', { ya: 1 }); } UI.abre('tienda'); }); }
};
UI.v_tienda = () => Puesto.vista();
