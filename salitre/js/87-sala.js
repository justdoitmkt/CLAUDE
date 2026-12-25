'use strict';
/* ───────── Sala de equipo: crear, unirse, invitar y ver a los demás ─────────
   Aquí vive lo que se ve: el panel del menú, los compañeros en brújula y mapa, y su nombre cuando los miras.
   Al final están los reemplazos de guardar, dormir y morir. Solo valen con Eq.on: en la partida de un jugador corre la función de siempre. */
const DIR_JUEGO = 'salitre-yermo.higgsfield.app';
const Sala = {
  d: null, v: 'inicio', msj: '', cod: '', modo: '', o: null, w: 0,
  ini() {
    const d = this.d = document.createElement('div'); d.id = 'eqm'; document.body.appendChild(d); d.addEventListener('click', e => this.click(e)); d.addEventListener('input', e => { if (e.target.id === 'eqc') { const c = this.limpia(e.target.value); if (c !== e.target.value) e.target.value = c; this.cod = c; const b = d.querySelector('[data-q=une]'); if (b) b.disabled = c.length !== 5; } if (e.target.id === 'eqn') { Eq.nom = e.target.value.trim().slice(0, 14); this.guardaNom(); } }); d.addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Enter' && e.target.blur) e.target.blur(); });
    const o = Alma.lee('eq'); Eq.nom = o && o.n || ''; Eq.apar = o && o.d || Red.azar(20); Eq.alCambiar = () => this.cambia(); const q = new URLSearchParams(location.search).get('sala'); if (q) { this.cod = this.limpia(q); if (this.cod.length === 5) this.abre('inicio'); }
  },
  limpia: s => String(s).toUpperCase().replace(/[^A-Z0-9]/g, '').slice(-5),
  guardaNom() { Alma.pon('eq', { n: Eq.nom, d: Eq.apar }); },
  enlace() { const l = location; return (Red.puede() ? l.origin + l.pathname.replace(/index\.html$/, '') : 'https://' + DIR_JUEGO + '/') + '?sala=' + (Eq.cod || this.cod); },
  abre(v) { this.v = v; this.d.className = 'on'; this.pinta(); }, cierra() { this.d.className = ''; this.d.innerHTML = ''; },
  hace(ts) { const m = (Date.now() - ts) / 60000; return m < 60 ? 'hace un rato' : m < 1440 ? 'hace ' + Math.round(m / 60) + ' h' : 'hace ' + Math.round(m / 1440) + ' d'; },
  gente() {
    const L = [[Eq.yo, Eq.nom, 'tú']]; for (const j of Eq.j.values()) L.push([j.i, j.n, j.v && j.v !== VERSION ? 'trae la versión ' + j.v : Eq.esta(j) ? (j.r.dir ? 'en la partida · directo' : 'en la partida') : j.aus ? 'con la pantalla apagada' : j.listo ? 'sin señal' : 'en la sala']); return '<ul class="eqg">' + L.sort((a, b) => a[0] - b[0]).map(q => `<li><s style="background:${EQ_COL[q[0] % 6]}"></s><b>${esc(q[1])}</b><i>${esc(q[2])}</i></li>`).join('') + '</ul>';
  },
  pinta() {
    if (this.d.className !== 'on') return; let h = ''; const m = this.msj ? `<p class="eqx">${esc(this.msj)}</p>` : '';
    if (!Red.puede()) h = `<h3>Jugar en equipo</h3><p>Aquí no se puede conectar con otros teléfonos. Abre el juego en <b>${DIR_JUEGO}</b> o desde el ícono de tu pantalla de inicio.</p><div class="eqb"><button data-q="x">CERRAR</button></div>`;
    else if (this.v === 'inicio') {
      const L = Eq.indice(); h = `<div class="eq2"><div><h3>Jugar en equipo</h3><p>Cada quien en su teléfono, en el mismo Wi‑Fi. Una persona crea la partida y las demás entran con su enlace o su código.</p><label>Tu nombre<input id="eqn" maxlength="14" autocomplete="off" autocapitalize="words" spellcheck="false" enterkeyhint="done" value="${esc(Eq.nom)}"></label><div class="eqr"><label>Código<input id="eqc" maxlength="12" autocomplete="off" autocapitalize="characters" spellcheck="false" enterkeyhint="done" value="${esc(this.cod)}"></label><button data-q="une" ${this.cod.length === 5 ? '' : 'disabled'}>UNIRSE</button></div>${m}</div><div><button class="eqp" data-q="crea">CREAR PARTIDA<small>Desde el prólogo</small></button>${L.length ? '<h4>Continuar en equipo</h4>' + L.map((o, i) => `<button data-q="sigue" data-i="${i}">Día ${o.dia} · nivel ${o.niv}<small>${o.con && o.con.length ? 'con ' + esc(o.con.join(', ')) + ' · ' : ''}${this.hace(o.ts)} · sala ${esc(o.cod)}</small></button>`).join('') : ''}<button class="eqs" data-q="x">VOLVER</button></div></div>`;
    } else {
      const en = Eq.listo && Eq.on, espera_ = this.modo === 'une' && !en; h = `<div class="eq2"><div><h3>${en ? 'Tu equipo' : espera_ ? 'Entrando a la sala' : 'Tu sala está abierta'}</h3><p class="eqk">${esc(Eq.cod || this.cod)}</p><p>${espera_ ? 'Entras en cuanto alguien del equipo abra la partida.' : 'Manda el enlace a quien va a jugar contigo. Si ya tiene el ícono del juego, le basta con este código.'}</p>${m}<div class="eqb">${espera_ ? '' : '<button data-q="invita">INVITAR</button>'}${en ? '<button data-q="x">SEGUIR JUGANDO</button>' : espera_ ? '' : `<button class="eqp" data-q="va">${this.modo === 'crea' ? 'EMPEZAR' : 'CONTINUAR'}</button>`}${en ? '' : '<button class="eqs" data-q="sale">SALIR</button>'}</div></div><div><h4>En la sala</h4>${this.gente()}</div></div>`;
    }
    const f = document.activeElement, id = f && f.id, p = id && f.selectionStart; this.d.innerHTML = h; if (id === 'eqn' || id === 'eqc') { const n = $(id); if (n) { n.focus(); try { n.setSelectionRange(p, p); } catch (e) { } } }
  },
  di(t) { this.msj = t || ''; this.pinta(); },
  cambia() { if (this.modo === 'une' && !Eq.on) this.pide(); if (this.v !== 'inicio' && !this.tC) this.tC = setTimeout(() => { this.tC = 0; this.pinta(); }, 120); },
  async click(e) {
    const b = e.target.closest('button'); if (!b || b.disabled) return; const q = b.dataset.q; J.audio(); Son.pon('ui', { seco: 1, v: .6 });
    if (q === 'x') { if (J.menu && this.v === 'inicio') this.msj = ''; return this.cierra(); }
    if (q === 'invita') return this.invita(b); if (q === 'sale') { Eq.apaga(); this.modo = ''; this.msj = ''; return this.abre('inicio'); }
    if (q === 'va') return this.va(); if (!Eq.nom) { const n = $('eqn'); this.di('Escribe tu nombre para que sepan quién eres.'); if (n) $('eqn').focus(); return; }
    if (q === 'crea') { this.modo = 'crea'; await this.entra(Red.azar(5)); } else if (q === 'sigue') { this.o = Eq.lee(Eq.indice()[+b.dataset.i].pid); if (!this.o) return this.di('Esa partida ya no está en este teléfono.'); this.modo = 'sigue'; await this.entra(this.o.cod); } else if (q === 'une') { this.modo = 'une'; await this.entra(this.cod); }
  },
  async entra(cod) {
    if (this.w) return; this.w = 1; this.guardaNom(); this.msj = 'Conectando…'; this.pinta(); J.pantalla(1); try { await Promise.race([Companero.carga(), espera(9000)]); const h = await Eq.conecta(cod); if (h.l.some(q => q.n === Eq.nom)) { Eq.apaga(); this.msj = 'Ya hay alguien con ese nombre en la sala. Usa otro.'; return this.pinta(); } this.msj = ''; this.cod = cod; this.v = 'sala'; this.pinta(); this.cambia(); if (this.modo === 'une' && !h.l.length && Eq.indice().some(q => q.cod === cod)) { this.modo = 'sigue'; this.o = Eq.lee(Eq.indice().find(q => q.cod === cod).pid); this.pinta(); } }
    catch (x) { Eq.apaga(); this.msj = x.c === 4002 ? 'La sala está llena: caben 6 personas.' : navigator.onLine === false ? 'No hay internet. Los teléfonos lo necesitan un momento para encontrarse; ya conectados, juegan por el Wi‑Fi.' : 'No se pudo abrir la sala. Revisa tu conexión y vuelve a intentar.'; console.warn('sala: ' + x.message); this.pinta(); } finally { this.w = 0; }
  },
  // Quien crea o continúa abre el mundo; si alguien ya lo tiene abierto, se entra al suyo
  async va() {
    if (this.w) return; if (this.modo === 'sigue' && [...Eq.j.values()].some(j => j.listo && j.pid === this.o.pid && j.wt >= (this.o.wt || 0) - 3)) return this.pide(); this.w = 1; this.cierra(); try { this.modo === 'crea' ? await Eq.crea() : await Eq.sigue(this.o); } catch (x) { console.error(x.stack || x); } finally { this.w = 0; }
  },
  pide() {
    if (this.pd || Eq.on) return; const j = [...Eq.j.values()].filter(j => j.listo).sort((a, b) => b.wt - a.wt)[0]; if (!j) { const v = [...Eq.j.values()].find(j => j.v && j.v !== VERSION); if (v) this.msj = v.v > VERSION ? 'Tu juego trae la versión ' + VERSION + ' y el de ' + v.n + ' la ' + v.v + '. Sal al menú y espera a que se actualice.' : v.n + ' trae una versión anterior: que abra su menú y espere a que se actualice.'; return; }
    this.pd = 1; $('carga').className = 'on'; $('cat').textContent = 'Entrando a la partida de ' + j.n; $('cab').style.width = '4%'; Eq.alBajar = k => { $('cab').style.width = 4 + k * 40 + '%'; }; clearTimeout(this.tP); this.tP = setTimeout(() => { if (this.pd) { this.pd = 0; Eq.alMundo = Eq.alBajar = null; $('carga').className = 'va'; this.di('La partida no llegó completa. Vuelve a intentar.'); } }, 45000);
    Eq.alMundo = async (w, m, q) => { clearTimeout(this.tP); Eq.alMundo = Eq.alBajar = null; const o = Eq.lee(m.pid); this.cierra(); try { if (o && (o.wt || 0) > m.wt + 3) await Eq.sigue(o); else await Eq.entraA(w, m, o ? o.p : q.mio ? JSON.parse(q.mio) : null); } catch (x) { console.error(x.stack || x); } finally { this.pd = 0; } }; Red.di({ k: 'pide' }, j.i);
  },
  async invita(b) {
    const url = this.enlace(), t = 'Entra a mi partida de SALITRE. Código: ' + Eq.cod; try { if (navigator.share) { await navigator.share({ title: 'SALITRE', text: t, url }); return; } } catch (e) { if (e.name === 'AbortError') return; } try { await navigator.clipboard.writeText(t + '\n' + url); b.textContent = 'ENLACE COPIADO'; } catch (e) { this.di(url); }
  },

  // ── Compañeros en pantalla ──
  silueta(x, X, Y, c, k = 1) { x.fillStyle = 'rgba(16,10,4,.8)'; x.beginPath(); x.arc(X, Y - 4.4 * k, 3.7 * k, 0, TAU); x.arc(X, Y + 4 * k, 5.6 * k, Math.PI, 0); x.fill(); x.fillStyle = c; x.beginPath(); x.arc(X, Y - 4.4 * k, 2.7 * k, 0, TAU); x.fill(); x.beginPath(); x.arc(X, Y + 3.4 * k, 4.5 * k, Math.PI, 0); x.fill(); },
  enBrujula(x, W) { const w = Math.min(330, W * .36), cx = W / 2, y = 9 + UI.sa[0] * .5, k = w / 1.9, r = ((-P.ry % TAU) + TAU) % TAU; for (const j of Eq.gente()) { if (j.y < -900) continue; const a = lim(difAng(r, Math.atan2(j.x - P.x, -(j.z - P.z))), -.92, .92); x.globalAlpha = j.muerto ? .45 : 1; this.silueta(x, cx + a * k, y + 30, EQ_COL[j.i % 6]); } x.globalAlpha = 1; },
  enMapa() {
    const m = UI.mp; if (!m) return; const x = m.c.getContext('2d'), X = v => (v - m.x) * m.k + m.w / 2, Z = v => (v - m.z) * m.k + m.h / 2; x.textAlign = 'center'; x.textBaseline = 'middle'; for (const j of Eq.gente()) { if (j.y < -900) continue; const a = X(j.x), b = Z(j.z); this.silueta(x, a, b, EQ_COL[j.i % 6], 1.5); x.font = '12px ' + FUE; x.lineWidth = 3; x.strokeStyle = 'rgba(20,12,4,.9)'; x.strokeText(j.n, a, b - 17); x.fillStyle = EQ_COL[j.i % 6]; x.fillText(j.n, a, b - 17); }
  },
  // Su nombre solo aparece si lo estás mirando de cerca, nunca flotando por la pantalla
  nombres(x, W, H) {
    const c = G.camara; for (const j of Eq.gente()) { if (!(j.d < 38) || !j.cu || !j.cu.m.visible || j.muerto) continue; const al = (j.f & 32 ? 1.75 : j.f & 128 ? .7 : j.f & 1 ? 1.45 : 2.02); _slv.set(j.x, j.y + al - .7, j.z).project(c); if (_slv.z > 1 || Math.hypot(_slv.x * W / 2, _slv.y * H / 2) > Math.max(46, 190 / Math.max(1, j.d) * 4)) continue; if (!vista(P.x, P.y + P.ojo, P.z, j.x, j.y + 1.3, j.z)) continue; _slv.set(j.x, j.y + al, j.z).project(c); const X = (_slv.x * .5 + .5) * W, Y = (.5 - _slv.y * .5) * H; if (Y < 74 + UI.sa[0]) continue; tex(x, j.n, X, Y, 12.5, EQ_COL[j.i % 6]); if (j.hp < 99) { x.fillStyle = 'rgba(10,6,2,.55)'; x.fillRect(X - 21, Y + 9, 42, 4); x.fillStyle = j.hp < 35 ? ROJ2 : HT; x.fillRect(X - 20, Y + 10, 40 * j.hp / 100, 2); } }
  }
};
const _slv = new THREE.Vector3();
{
  const env = (o, k, f) => { const b = o[k]; o[k] = function (...a) { return Eq.on ? f.call(this, b, a) : b.apply(this, a); }; };
  // Guardar, morir, dormir y salir
  env(J, 'guarda', () => Eq.guarda(1)); env(J, 'guardaSusp', () => Eq.guarda(1)); env(J, 'morir', () => { Eq.renace(); }); env(J, 'dormir', (b, a) => Eq.acuesta(a[0]));
  env(J, 'alMenu', function (b) { Eq.guarda(1); const r = b.call(this); Eq.apaga(); Sala.modo = ''; return r; });
  for (const k of ['pon', 'quita']) { const b = Alma[k]; Alma[k] = function (q, ...a) { return Eq.on && (q === 'p' || q === 's' || q === 'c') ? true : b.call(this, q, ...a); }; }
  // Un objeto, una persona a la vez
  env(Mec, 'abrir', function (b, a) { if (J.fo) Eq.ufo = J.fo.k; const r = b.apply(this, a); if (Eq.listo) Eq.estado(); return r; });
  env(Hacer, 'opciones', function (b, a) { const q = b.apply(this, a); if (q) Eq.ocupa(a[0], q); return q; });
  const bt = botin; botin = function (o) { if (Eq.on && o.id[0] === 'k') Eq.miraCad(o); return bt(o); };
  // Compañeros en brújula, mapa y al mirarlos
  env(UI, 'brujula', function (b, a) { const r = b.apply(this, a); Sala.enBrujula(a[0], a[1]); return r; }); env(UI, 'dibMapa', function (b, a) { const r = b.apply(this, a); Sala.enMapa(); return r; }); env(UI, 'guias', function (b, a) { const r = b.apply(this, a); Sala.nombres(...a); return r; });
  env(UI, 'v_pausa', function (b, a) { return b.apply(this, a).replace(/<button data-a="codigo">[^<]*<\/button>/, '<button data-a="equipo">EQUIPO · SALA ' + Eq.cod + '</button>').replace(/<button data-a="menu">[^<]*</, '<button data-a="menu">GUARDAR Y SALIR AL MENÚ<'); });
  env(UI, 'click', function (b, a) { const q = a[0].target.closest('button'); if (q && q.dataset.a === 'equipo') { Sala.modo = ''; return Sala.abre('sala'); } return b.apply(this, a); });
  const pm = J.pintaMenu; J.pintaMenu = function () { const r = pm.call(this), n = $('menu').querySelector('[data-m="nueva"]'); if (n) { const b = document.createElement('button'); b.dataset.m = 'equipo'; b.textContent = 'JUGAR EN EQUIPO'; b.addEventListener('click', () => Sala.abre('inicio')); n.after(b); } return r; };
  document.addEventListener('visibilitychange', () => Eq.oculta(document.hidden)); addEventListener('pagehide', e => { if (Eq.on) Eq.guarda(1); if (!e.persisted && Red.vivo) Red.sale(); });
  const ar = J.arranca; J.arranca = async function () { const r = await ar.call(this); if (G.render) Sala.ini(); return r; };
}
