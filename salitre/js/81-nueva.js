// ───────── Versión nueva: la busca, la baja y la pone sola, sin tocar la partida ─────────
const Nueva = {
  r: null, puede: false, lista: false, baja: false, tb: 0,
  ini() {
    this.guia(); this.di(); if (!('serviceWorker' in navigator) || window.self !== window.top || window.EMBED || !(location.protocol === 'https:' || /[?&]sw\b/.test(location.search))) return;
    const S = navigator.serviceWorker; this.puede = true; S.addEventListener('message', e => this.oye(e)); S.addEventListener('controllerchange', () => { if (S.controller) S.controller.postMessage('estado'); });
    // La primera vez, el juego se guarda completo hasta que ya salió el menú: antes competía por la señal con lo necesario para arrancar
    const pon = () => { if (this.rg) return; this.rg = true; S.register('sw.js', { updateViaCache: 'none' }).then(r => { this.r = r; for (const q of [3500, 25000]) setTimeout(() => { if (!document.hidden) { this.tb = 0; this.busca(); } }, q); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => { }); r.addEventListener('updatefound', () => { const w = r.installing; if (w) w.addEventListener('statechange', () => { if (w.state === 'redundant' && this.baja && !this.lista) { this.baja = false; this.di('Se cortó la descarga. Sigues con la versión ' + VERSION + '.'); } }); }); }).catch(() => { }); };
    if (S.controller) pon(); else { const t = setInterval(() => { if (Arr.ya || Arr.roto || Date.now() - Arr.t0 > 240000) { clearInterval(t); pon(); } }, 400); }
    S.ready.then(r => r.active && r.active.postMessage('estado')).catch(() => { });
    // En iPhone el ícono suele reabrir el juego desde la memoria, sin cargarlo: también ahí se busca
    const ve = () => { if (document.hidden) return; if (S.controller && !this.lista) S.controller.postMessage('estado'); this.busca(); }; document.addEventListener('visibilitychange', ve); addEventListener('pageshow', ve); addEventListener('online', ve); setInterval(() => { if (!document.hidden && (J.menu || J.pausa)) this.busca(); }, 50000);
  },
  // Pasos para instalar según el teléfono; en Android se instala con un toque si el navegador lo ofrece
  guia() {
    addEventListener('beforeinstallprompt', e => { e.preventDefault(); this.pr = e; }); addEventListener('appinstalled', () => { this.pr = null; $('guia').className = ''; });
    if (/Android/.test(navigator.userAgent)) $('guia').querySelector('ol').innerHTML = '<li>Abre esta página en <b>Chrome</b>, no dentro de WhatsApp o Instagram.</li><li>Toca el menú de <b>tres puntos</b>, arriba a la derecha.</li><li>Elige <b>Agregar a la pantalla principal</b> y luego <b>Instalar</b>.</li><li>Ábrelo desde el ícono. Cuando el menú diga <b>Listo para jugar sin internet</b>, ya no necesitas señal.</li>';
  },
  async instala() { const p = this.pr; if (p) { this.pr = null; try { p.prompt(); const r = await p.userChoice; if (r && r.outcome === 'accepted') return; } catch (e) { } } $('guia').className = 'on'; },
  di(t) { this.txt = t || 'Versión ' + VERSION; for (const e of document.querySelectorAll('#sinred,.red')) e.textContent = this.txt; },
  oye(e) {
    const d = e.data || {}; if (d.k === 'quien') { if (e.source) e.source.postMessage({ k: 'soy' }); return; } if (d.k !== 'red' || !d.nv) return; const p = Math.min(99, Math.floor(d.n / d.t * 100));
    if (d.nv === VERSION) { if (!this.baja && !this.lista) this.di(d.n < d.t ? `Guardando para jugar sin internet: ${p} %` : `Versión ${VERSION} · Listo para jugar sin internet`); return; }
    this.baja = true; if (d.n < d.t) this.di(`Bajando versión nueva: ${p} %. No cierres el juego.`); else if (d.on) { this.lista = true; this.aplica(); }
  },
  busca(man) {
    if (!this.r || this.lista) return; const t = Date.now(); if (!man && t - this.tb < 45000) return; if (navigator.onLine === false) { if (man) this.di(`Sin señal para buscar. Sigues con la versión ${VERSION}.`); return; } this.tb = t; if (man && !this.baja) this.di('Buscando versión nueva…');
    this.r.update().then(r => { r = r || this.r; if (man && !this.baja && !r.installing && !r.waiting) this.di(`Ya tienes la última: versión ${VERSION}`); }).catch(() => { if (man && !this.baja) this.di(`Sin señal para buscar. Sigues con la versión ${VERSION}.`); });
  },
  // En el menú entra sola; a media partida espera a la pausa o al menú
  aplica() {
    if (!this.lista) return; if (!J.menu) { this.di('Hay versión nueva lista'); UI.aviso('Hay versión nueva: entra al salir al menú', 1); return; } let a = 0; try { a = +sessionStorage.getItem('salitre_act') || 0; } catch (e) { }
    if (document.querySelector('#cod.on,#guia.on,#cred.on') || Date.now() - a < 20000) { this.di('Versión nueva lista: cierra el juego y ábrelo otra vez'); return; } this.di('Abriendo la versión nueva…'); setTimeout(() => { if (J.menu) this.reabre(); }, 900);
  },
  reabre() { try { sessionStorage.setItem('salitre_act', Date.now()); } catch (e) { } J.guardaSusp(); location.reload(); },
};
