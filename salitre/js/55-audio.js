'use strict';
// ───────── Audio: paquete de sonidos, espacio 3D, reverberación, capas y radio ─────────
const Son = {
  ctx: null, b: {}, var: {}, crudo: {}, vivos: 0, vol: { gen: .9, efe: 1, mus: .55, voz: 1 }, lazos: {}, pistas: {}, listo: false,
  init() {
    if (this.ctx) { this.ctx.resume(); return; }
    const C = this.ctx = new (window.AudioContext || window.webkitAudioContext)({ latencyHint: 'interactive' }), g = v => { const n = C.createGain(); n.gain.value = v; return n; };
    this.maestro = g(this.vol.gen); const co = C.createDynamicsCompressor(); co.threshold.value = -14; co.ratio.value = 5; co.attack.value = .003; co.release.value = .18; 
    // Límite final suave: recto hasta 0.84 y de ahí dobla, para que un balazo encima de todo no truene la bocina
    const me = g(.5), fin = C.createWaveShaper(), cu = new Float32Array(4097); for (let i = 0; i < 4097; i++) { const x = (i / 2048 - 1) * 2, a = Math.abs(x); cu[i] = Math.sign(x) * (a < .84 ? a : .84 + .14 * Math.tanh((a - .84) / .14)); } fin.curve = cu; me.connect(fin); fin.connect(C.destination); this.fin = fin; this.maestro.connect(co); co.connect(me);
    this.armM = g(this.vol.gen); this.armM.connect(me); this.lpA = C.createBiquadFilter(); this.lpA.type = 'lowpass'; this.lpA.frequency.value = 20000; this.lpA.connect(this.armM); this.arm = g(this.vol.efe); this.arm.connect(this.lpA); this.patoA = g(1); this.patoM = g(1);
    this.lp = C.createBiquadFilter(); this.lp.type = 'lowpass'; this.lp.frequency.value = 20000; this.lp.connect(this.maestro); // aturdimiento, adrenalina
    this.efe = g(this.vol.efe); this.efe.connect(this.lp); this.mus = g(this.vol.mus); this.mus.connect(this.patoM); this.patoM.connect(this.maestro); this.voz = g(this.vol.voz); this.voz.connect(this.maestro); this.amb = g(.8); this.amb.connect(this.patoA); this.patoA.connect(this.lp);
    // Reverberación sintética: interior (cuarto) y exterior (cañón)
    const ir = (s, d, br) => { const n = C.sampleRate * s | 0, b = C.createBuffer(2, n, C.sampleRate); for (let c = 0; c < 2; c++) { const a = b.getChannelData(c); let l = 0; for (let i = 0; i < n; i++) { const w = (Math.random() * 2 - 1) * Math.pow(1 - i / n, d); l += (w - l) * br; a[i] = l; } } const v = C.createConvolver(); v.buffer = b; return v; };
    this.rvI = ir(G.rap ? .3 : .55, 2.4, .5); this.rvE = ir(G.rap ? .9 : 1.9, 3.4, .22); this.gI = g(0); this.gE = g(.35); this.env = g(1); this.env.connect(this.rvI); this.env.connect(this.rvE); this.rvI.connect(this.gI); this.rvE.connect(this.gE); this.gI.connect(this.lp); this.gE.connect(this.lp);
    C.resume(); const s = C.createBufferSource(); s.buffer = C.createBuffer(1, 1, 22050); s.connect(C.destination); s.start();
    this.cargar();
  },
  // Índice de un paquete: [nombres, función que da los bytes de uno]
  indice(buf) { const n = new DataView(buf).getUint32(0, true), ix = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), B = 4 + n; return [Object.keys(ix), k => buf.slice(B + ix[k][0], B + ix[k][0] + ix[k][1])]; },
  async cargarArmas() {
    try {
      const [ns, da] = this.indice(await recurso('disparos.bin')), V = {}; for (const k of ns) { const g = k.replace(/_\d+$/, ''); (V[g] || (V[g] = [])).push('d:' + k); }
      ns.sort((a, b) => /^(p45|cola_p|cuarto_p)/.test(b) - /^(p45|cola_p|cuarto_p)/.test(a)); for (let i = 0; i < ns.length; i += 8) await Promise.all(ns.slice(i, i + 8).map(async k => { const b = this.b['d:' + k] = await this.dec(da(k)), a = b.getChannelData(0); let j = 0; while (j < a.length && Math.abs(a[j]) < .02) j++; b.ini = /^(cola|cuarto)/.test(k) ? 0 : Math.max(0, j / b.sampleRate - .001); /* el mp3 agrega silencio al inicio: el tiro debe salir con el dedo */ }));
      Object.assign(this.var, V); this.armas = V;
    } catch (e) { console.warn('disparos', e.message); }
  },
  async cargar() {
    const ar = this.cargarArmas(); try {
      const buf = this.paq || await recurso('sonidos.bin'), n = new DataView(buf).getUint32(0, true), ix = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), B = 4 + n;
      const ns = Object.keys(ix); for (const k of ns) { const m = /^(.*)_(\d+)$/.exec(k); if (m && !/^(v|vr|s|r|m)$/.test(m[1])) (this.var[m[1]] || (this.var[m[1]] = [])).push(k); }
      for (const k of ns) if (/^(h|c|p|q|v|vr)_|^v_/.test(k) && !/^v_(alerta|recargo)$/.test(k)) { const [o, l] = ix[k]; this.crudo[k] = buf.slice(B + o, B + o + l); } for (let i = ns.length - 1; i >= 0; i--) if (this.crudo[ns[i]]) ns.splice(i, 1); const viejas = ns.filter(k => this.FAM[k] || k === 'silenciado' || k === 'explosion'); for (const k of viejas) ns.splice(ns.indexOf(k), 1);
      const urge = ['ui', 'estatica', 'dial', 'puerta', 'ps_', 'barreta', 'radio', 'bomba', 'beber', 'tajo', 'carne', 'recarga', 'p45', 'corredera']; ns.sort((a, b) => urge.some(u => b.startsWith(u)) - urge.some(u => a.startsWith(u)));
      for (let i = 0; i < ns.length; i += 8) await Promise.all(ns.slice(i, i + 8).map(async k => { const [o, l] = ix[k]; try { this.b[k] = await this.dec(buf.slice(B + o, B + o + l)); } catch (e) { } }));
      await ar; if (!this.armas) for (const k of viejas) { const [o, l] = ix[k]; try { this.b[k] = await this.dec(buf.slice(B + o, B + o + l)); } catch (e) { } } // solo si faltó el paquete de disparos
      this.paq = null; this.listo = true; this.cargarVoces().catch(e => console.warn('voces', e));
    } catch (e) { console.warn('audio', e.message); }
  },
  dec(b) { return new Promise((ok, mal) => { const p = this.ctx.decodeAudioData(b, ok, mal); if (p && p.catch) p.catch(mal); }); },
  // Las voces largas se guardan comprimidas y se abren al momento de hablar
  async abre(n) { if (this.b[n]) return this.b[n]; const c = this.crudo[n]; if (!c || !this.ctx) return null; try { return await this.dec(c.slice(0)); } catch (e) { return null; } },
  // Voz de alguien en el mundo: se abre al momento y se guardan solo las últimas
  rec: [],
  async dice(n, o) { if (!this.b[n] && !this.var[n]) { const b = await this.abre(n); if (!b) return; this.b[n] = b; this.rec.push(n); if (this.rec.length > 16) delete this.b[this.rec.shift()]; } return this.pon(n, o); },
  async cargarVoces() { const buf = await recurso('voces.bin'), [ns, da] = this.indice(buf); for (const k of ns) this.crudo[k] = da(k); this.voces = ns.length; },
  busca(n) { let v = this.var[n]; if (!v && !this.b[n]) v = this.var[n.replace(/_\d+$/, '')]; if (!v) return this.b[n]; let i = Math.random() * v.length | 0; if (i === v.ult && v.length > 1) i = (i + 1) % v.length; v.ult = i; return this.b[v[i]]; },
  // Efecto suelto. o: {v volumen, r ritmo, x,y,z posición, al alcance, seco, voz}
  pon(n, o = {}) {
    if (!this.ctx || this.vivos > 42) return null; const b = this.busca(n); if (!b) return null; const C = this.ctx, s = C.createBufferSource(); s.buffer = b; s.playbackRate.value = (o.r || 1) * (o.voz || o.fijo ? 1 : 1 + (Math.random() - .5) * .08) * (o.voz ? 1 : this.lento || 1); let v = o.v ?? 1; const g = C.createGain(); s.connect(g); let sal = g, d = 0;
    if (o.x !== undefined) {
      const dx = o.x - P.x, dy = (o.y ?? P.y) - P.y, dz = o.z - P.z; d = Math.hypot(dx, dy, dz); const al = o.al || 45; if (d > al * 1.6) return null; v *= 1 / (1 + Math.pow(d / (al * .16), 1.5)) * lim(1.6 - d / al, 0, 1);
      const pan = C.createStereoPanner ? C.createStereoPanner() : null; const c = Math.cos(P.ry), q = Math.sin(P.ry), lat = d > .4 ? (dx * c - dz * q) / d : 0; if (pan) { pan.pan.value = lim(lat * .85, -1, 1); g.connect(pan); sal = pan; }
      if (d > 14 || o.tapa) { const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.tapa ? 750 : Math.max(900, 15000 / (1 + d / 16)); sal.connect(f); sal = f; }
      if (d > 60) o.tarda = d / 343;
    }
    g.gain.value = v; sal.connect(o.voz ? this.voz : this.efe); if (!o.seco && !o.voz) { const e = C.createGain(); e.gain.value = o.rv ?? .35; sal.connect(e); e.connect(this.env); }
    this.vivos++; s.onended = () => { this.vivos--; }; s.start(C.currentTime + (o.tarda || 0)); return { s, g };
  },
  // ── Disparos ──
  // Grabaciones reales (ver CREDITOS.txt). Cada tiro lleva el golpe seco (cuatro tomas por arma, sin repetir la anterior) y aparte el eco del lugar.
  // Van por su propio canal: el compresor general les quitaba la pegada. Música y ambiente se hacen a un lado un instante.
  FAM: { p45: 'p', p9: 'p', mp5: 'p', uzi: 'p', m44: 'g', ak: 'f', m4: 'f', w3030: 'f', m60: 'f', r308: 'g', r50: 'g', escopeta: 'e' }, GAN: { p45: 1.9, p9: 1.85, mp5: 1.8, uzi: 1.8, m44: 1.95, ak: 1.95, m4: 1.9, w3030: 1.95, m60: 1.95, r308: 2, r50: 2.05, escopeta: 2, silenciado: 1.7 }, nT: 0,
  suelta(n, v, o = {}) {
    if (this.nT > (o.yo ? 60 : 24)) return null; /* tu arma siempre suena */ const b = this.busca(n); if (!b) return null; const C = this.ctx, s = C.createBufferSource(), g = C.createGain(); s.buffer = b; s.playbackRate.value = (o.r || 1) * (.975 + Math.random() * .05) * (this.lento || 1); g.gain.value = v; s.connect(g); let q = g;
    if (o.pan !== undefined && C.createStereoPanner) { const p = C.createStereoPanner(); p.pan.value = o.pan; q.connect(p); q = p; } if (o.fc) { const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = o.fc; q.connect(f); q = f; }
    q.connect(this.arm); this.nT++; s.onended = () => { this.nT--; }; s.start(C.currentTime + (o.tarda || 0), b.ini || 0); return { s, g };
  },
  tiro(n, pot, o = {}) {
    if (!this.ctx) return; if (!this.armas || !this.var[n]) { this.pon(n, Object.assign({ v: .95, rv: .5 }, o)); return; }
    const C = this.ctx, t = C.currentTime, F = this.FAM[n], sil = n === 'silenciado';
    if (o.x === undefined) {
      // Cada balazo tuyo releva al anterior en unos milisegundos: el grave no se encima y cada golpe se siente aparte
      if (this.mio) this.mio.g.gain.setTargetAtTime(0, t, .022); this.mio = this.suelta(n, this.GAN[n] || 1, { yo: 1 }); if (sil) return;
      // Un solo eco vivo: en ráfaga el nuevo releva al anterior y no se amontonan
      if (this.eco) { this.eco.g.gain.cancelScheduledValues(t); this.eco.g.gain.setTargetAtTime(0, t, .03); try { this.eco.s.stop(t + .3); } catch (e) { } } this.eco = this.suelta(P.dentro && !P.auto ? 'cuarto_' + (F === 'e' ? 'g' : F) : 'cola_' + F, P.dentro ? 1.15 : 1.3, { yo: 1 });
      // El retumbo crece detrás del golpe: en ráfaga cada balazo pega limpio y el estruendo se abre al soltar el gatillo
      if (this.eco) { const e = this.eco.g.gain, v = e.value; e.setValueAtTime(v * .12, t); e.setValueAtTime(v * .12, t + .09); e.linearRampToValueAtTime(v, t + (P.dentro ? .16 : .2)); }
      this.agacha(.22 - pot * .1, .22 + pot * .16); return;
    }
    const dx = o.x - P.x, dy = (o.y ?? P.y) - P.y, dz = o.z - P.z, d = Math.hypot(dx, dy, dz), al = o.al || 160; if (d > al * 1.5) return; const c = Math.cos(P.ry), q = Math.sin(P.ry), pan = d > .4 ? lim((dx * c - dz * q) / d * .8, -1, 1) : 0, v = (o.v ?? .85) * lim(1.5 - d / al, 0, 1);
    const E = !!P.dentro !== !!(o.dentro ?? P.dentro), fc = E ? 1500 : d > 12 ? Math.max(2200, 17000 / (1 + d / 28)) : 0, ce = 1 - suave(22, 70, d), tarda = d > 30 ? d / 343 : 0; if (n === 'explosion') { if (ce > .03) this.suelta('explosion', v * ce / (1 + Math.pow(d / 26, 1.4)), { pan: pan * .6, fc, tarda }); if (ce < .97) this.suelta('lejos_e', v * (1 - ce) * .8, { pan, fc: E ? 900 : 0, tarda }); if (d < 40) this.agacha(.25, .7); return; }
    if (ce > .03) { this.suelta(n, v * ce / (1 + Math.pow(d / 20, 1.3)), { pan, fc, tarda }); if (!sil && d > 5) this.suelta('cola_' + F, v * ce * .4 / (1 + d / 50), { pan: pan * .5, fc: fc || 9000, tarda }); }
    if (ce < .97 && !sil) this.suelta('lejos_' + (F === 'e' ? 'g' : F), v * (1 - ce) * .62 / (1 + Math.max(0, d - 60) / 90), { pan, fc: E ? 1100 : 0, tarda });
  },
  // Baja ambiente y música un momento (nunca la voz de la radio)
  agacha(a, r) { const t = this.ctx.currentTime; for (const g of [this.patoA, this.patoM]) { g.gain.cancelScheduledValues(t); g.gain.setTargetAtTime(a, t, .006); g.gain.setTargetAtTime(1, t + .07, r); } },
  ruido() { if (this._r) return this._r; const C = this.ctx, b = C.createBuffer(1, C.sampleRate * 2, C.sampleRate), a = b.getChannelData(0); for (let i = 0; i < a.length; i++) a[i] = Math.random() * 2 - 1; return this._r = b; },
  // Bucles continuos con fundido; funde cola con cabeza para que no se note la unión
  sinCostura(n) { const k = '~' + n; if (this.b[k]) return this.b[k]; const a = this.b[n]; if (!a) return null; const C = this.ctx, sr = a.sampleRate, x = Math.min(sr * .25 | 0, a.length / 4 | 0), i0 = sr * .03 | 0, L = a.length - x - i0 * 2, o = C.createBuffer(a.numberOfChannels, L, sr); for (let c = 0; c < a.numberOfChannels; c++) { const s = a.getChannelData(c), d = o.getChannelData(c); for (let i = 0; i < L; i++) d[i] = s[i + i0]; for (let i = 0; i < x; i++) { const t = i / x; d[i] = s[i + i0] * Math.sqrt(t) + s[i + i0 + L] * Math.sqrt(1 - t); } } return this.b[k] = o; },
  lazo(k, n, v, r = 1, sal) {
    if (!this.ctx) return; let l = this.lazos[k];
    if (!l || l.n !== n) { if (l) { l.g.gain.setTargetAtTime(0, this.ctx.currentTime, .3); const s = l.s; setTimeout(() => { try { s.stop(); } catch (e) { } }, 1500); delete this.lazos[k]; } if (v <= .001 || !n) return; const b = this.sinCostura(n); if (!b) return; const s = this.ctx.createBufferSource(); s.buffer = b; s.loop = true; const g = this.ctx.createGain(); g.gain.value = 0; s.connect(g); g.connect(sal || this.amb); s.start(0, Math.random() * b.duration); l = this.lazos[k] = { n, s, g }; }
    l.g.gain.setTargetAtTime(v, this.ctx.currentTime, .25); l.s.playbackRate.setTargetAtTime(r, this.ctx.currentTime, .05); if (v <= .001) { l.t0 = (l.t0 || 0) + 1; if (l.t0 > 90) { try { l.s.stop(); } catch (e) { } delete this.lazos[k]; } } else l.t0 = 0;
  },
  // Pistas largas (música y radio): se decodifican cuando hacen falta
  // Se abren a 32 kHz (así vienen grabadas): ocupan un tercio menos de memoria
  decM(b) { const c0 = b.slice(0); try { const O = window.OfflineAudioContext || window.webkitOfflineAudioContext, c = new O(2, 1, 32000); return new Promise((ok, mal) => { const p = c.decodeAudioData(b, ok, mal); if (p && p.catch) p.catch(mal); }).catch(() => this.dec(c0)); } catch (e) { return this.dec(c0); } },
  async pista(n) { if (this.pistas[n]) return this.pistas[n]; return this.pistas[n] = (async () => { try { return await this.decM(await recurso(n + '.mp3')); } catch (e) { setTimeout(() => { delete this.pistas[n]; }, 5000); return null; } })(); },
  // Repertorio por situación. Siempre sigue una de las que llevan más tiempo sin sonar, y el historial se conserva entre partidas
  MUS: { men: ['m_menu1', 'm_menu2'], amb: ['m_ambiente', 'm_ambiente2', 'm_ambiente3', 'm_ambiente4', 'm_ambiente5', 'm_ambiente6', 'm_ambiente7', 'm_ambiente8'], ciu: ['m_ciudad', 'm_ciudad2', 'm_ciudad4', 'm_ciudad5', 'm_ciudad6', 'm_ciudad7'], noc: ['m_noche', 'm_noche2', 'm_noche3', 'm_noche4', 'm_noche5', 'm_noche6', 'm_noche7'], ten: ['m_tension', 'm_tension2', 'm_tension3', 'm_tension4', 'm_tension6', 'm_tension7'], com: ['m_combate', 'm_combate2', 'm_combate3', 'm_combate4', 'm_combate5', 'm_combate6', 'm_combate7', 'm_combate8', 'm_combate9'], jef: ['m_jefe', 'm_jefe2'] },
  GM: { m_combate: .78, m_combate2: 1.22, m_jefe: 1.22, m_ambiente: .78 },
  elige(L) { const h = this.oido || (this.oido = Alma.lee('mus') || { n: 0 }), o = L.filter(n => n !== this.mAct).map(n => [h[n] || 0, Math.random(), n]).sort((a, b) => a[0] - b[0] || a[1] - b[1]); return (o[o.length > 2 && Math.random() < .4 ? 1 : 0] || [0, 0, L[0]])[2]; },
  anota(n) { const h = this.oido || (this.oido = Alma.lee('mus') || { n: 0 }); h[n] = ++h.n; Alma.pon('mus', h); },
  // o: una = suena una vez y calla · en/fu = qué tan rápido entra y sale la anterior · off = desde qué parte empieza · cl = situación (la fija el director)
  async musica(n, v = 1, o = {}) {
    if (!this.ctx) return; this.mCl = o.cl || null; if (this.mAct === n) return; this.mAct = n; const C = this.ctx; if (this.mN) { const m = this.mN, f = o.fu || .9; m.s.onended = null; m.g.gain.cancelScheduledValues(C.currentTime); m.g.gain.setTargetAtTime(0, C.currentTime, f); setTimeout(() => { try { m.s.stop(); } catch (e) { } }, f * 4500); this.mN = null; } if (!n) return;
    const b = await this.pista(n); if (this.mAct !== n) return; if (!b) { this.mAct = null; return; } for (const k in this.pistas) if (k !== n && k !== this.mSig && k.startsWith('m_')) delete this.pistas[k];
    const s = C.createBufferSource(), i = (o.off || 0) * b.duration; s.buffer = b; s.loop = !o.una; const g = C.createGain(); g.gain.value = 0; g.gain.setTargetAtTime(v * (this.GM[n] || 1), C.currentTime, o.en || 1.2); s.connect(g); g.connect(this.mus); s.start(0, i); const m = this.mN = { s, g, n, fin: o.una ? C.currentTime + b.duration - i : 1 / 0 }; if (o.una) { this.anota(n); s.onended = () => { if (this.mN === m) { this.mN = null; this.mAct = null; if (o.sig) setTimeout(o.sig, 2500); } }; }
  },
  // Menú: dos piezas tranquilas que se turnan
  menu() { if (this.mCl === 'menu' && this.mAct) return; this.musica(this.elige(this.MUS.men), .95, { cl: 'menu', una: 1, en: .8, sig: () => J.menu && this.menu() }); },
  // Director musical. Explorando: una pieza completa y luego un rato de puro ambiente. Con peligro: una pieza distinta en cada pelea, y si se alarga pasa a otra sin cortar
  director(e, n, dt) {
    const T = this.ctx.currentTime, m = this.mN, cl = this.mCl, so = e.sosp || 0; this.tTen = (this.tTen || 0) - dt;
    if (e.enemigos > 0 || so > .5) this.tSu = 7; else this.tSu = (this.tSu || 0) - dt;
    const q = e.muerto ? 'mue' : e.radio ? 'rad' : e.jefe ? 'jef' : this.ten > .55 || cl === 'com' && this.ten > .2 ? 'com' : cl === 'ten' ? (this.tSu > 0 && (this.mAct || this.ten > .3) ? 'ten' : 'exp') : this.tSu > 0 && this.tTen < 0 && (e.enemigos > 0 || so > .5) ? 'ten' : 'exp';
    if (q === 'mue' || q === 'rad') { if (this.mAct || cl !== q) this.musica(null, 1, { cl: q }); return; }
    if (q === 'com' || q === 'jef') {
      const L = this.MUS[q], r = m ? m.fin - T : 0; if (cl === q && m && r < 14 && !(this.mSig && L.includes(this.mSig) && this.mSig !== this.mAct)) this.pista(this.mSig = this.elige(L));
      if (cl !== q || !this.mAct || m && r < 2.6) { const s = this.mSig && L.includes(this.mSig) && this.mSig !== this.mAct ? this.mSig : this.elige(L); this.mSig = null; this.musica(s, q === 'jef' ? 1 : .95, { cl: q, una: 1, en: .3, fu: .7, off: cl !== q && q === 'com' && Math.random() < .5 ? .35 : 0 }); } return;
    }
    if (q === 'ten') { if (cl !== 'ten') { this.musica(this.elige(this.MUS.ten), .8, { cl: 'ten', una: 1, en: 1.6, fu: 1.4 }); if (!(this.mSig && this.MUS.com.includes(this.mSig))) this.mSig = this.elige(this.MUS.com); setTimeout(() => { if (this.mCl === 'ten' && this.mSig) this.pista(this.mSig); }, 2500); } return; }
    if (cl !== 'exp') { if (cl === 'ten') this.tTen = 100 + Math.random() * 80; this.tCal = cl ? 14 + Math.random() * 16 : 4 + Math.random() * 6; this.musica(null, 1, { cl: 'exp', fu: 2.4 }); return; }
    if (this.mAct) { this.tCal = 24 + Math.random() * 34; return; }
    if ((this.tCal -= dt) < 0) this.musica(this.elige(n ? (e.ciudad ? this.MUS.noc.concat('m_ciudad2', 'm_ciudad4', 'm_ciudad6') : this.MUS.noc) : e.ciudad ? this.MUS.ciu : this.MUS.amb), .7, { cl: 'exp', una: 1, en: .8 });
  },
  // Voz: baja la música mientras habla
  // Voz por radio: banda angosta, algo de saturación y soplo de portadora. Devuelve su duración
  async voz1(n, o = {}) {
    if (!this.ctx) return 0; const id = this.vId = (this.vId || 0) + 1, b = await this.abre(n); if (!b || this.vId !== id) return 0; const C = this.ctx, s = C.createBufferSource(), g = C.createGain(); s.buffer = b; s.playbackRate.value = o.r || 1; g.gain.value = (o.v ?? 1) * 1.15; let r = null;
    if (o.cru) s.connect(g); else { const h = C.createBiquadFilter(), l = C.createBiquadFilter(), p = C.createBiquadFilter(), w = C.createWaveShaper(); h.type = 'highpass'; h.frequency.value = 330; l.type = 'lowpass'; l.frequency.value = 3600; p.type = 'peaking'; p.frequency.value = 1700; p.Q.value = .8; p.gain.value = 5; if (!this.cur) { this.cur = new Float32Array(257); for (let i = 0; i < 257; i++) this.cur[i] = Math.tanh((i / 128 - 1) * 1.9) * .95; } w.curve = this.cur; s.connect(h); h.connect(l); l.connect(p); p.connect(w); w.connect(g); r = C.createBufferSource(); r.buffer = this.ruido(); r.loop = true; const rf = C.createBiquadFilter(), rg = C.createGain(); rf.type = 'bandpass'; rf.frequency.value = 2100; rf.Q.value = .6; rg.gain.value = .012 * (o.v ?? 1); r.connect(rf); rf.connect(rg); rg.connect(this.voz); r.start(); this.pon('radio_on', { v: .3, seco: 1 }); }
    g.connect(this.voz); s.start(); this.vAct = s; this.mus.gain.setTargetAtTime(this.vol.mus * .32, C.currentTime, .15); s.onended = () => { if (r) try { r.stop(); } catch (e) { } if (this.vAct === s) { this.vAct = null; this.mus.gain.setTargetAtTime(this.vol.mus, C.currentTime, .6); if (r) this.pon('radio_off', { v: .22, seco: 1 }); } }; return b.duration / (o.r || 1);
  },
  callaVoz() { this.vId = (this.vId || 0) + 1; if (this.vAct) try { this.vAct.stop(); } catch (e) { } },
  habla(n, o = {}) { if (o.x === undefined) { Radio.di(n); return; } if (!this.ctx) return; if (o.x !== undefined) { this.pon(n, Object.assign({ v: 1, al: 60 }, o)); return; } if (this.hablando) { if (this.cola.length < 2) this.cola.push(n); return; } const r = this.pon(n, { voz: 1, v: 1.1, seco: 1 }); if (!r) return; this.hablando = 1; const C = this.ctx; this.mus.gain.setTargetAtTime(this.vol.mus * .3, C.currentTime, .15); const f = r.s.onended; r.s.onended = () => { f(); this.hablando = 0; this.mus.gain.setTargetAtTime(this.vol.mus, C.currentTime, .5); const q = this.cola.shift(); if (q) setTimeout(() => this.habla(q), 400); }; },
  volumen() { if (!this.ctx) return; const t = this.ctx.currentTime; this.maestro.gain.setTargetAtTime(this.vol.gen, t, .05); this.armM.gain.setTargetAtTime(this.vol.gen, t, .05); this.arm.gain.setTargetAtTime(this.vol.efe, t, .05); this.efe.gain.setTargetAtTime(this.vol.efe, t, .05); this.mus.gain.setTargetAtTime(this.vol.mus, t, .05); this.voz.gain.setTargetAtTime(this.vol.voz, t, .05); },
  aturde(f) { if (this.ctx) for (const l of [this.lp, this.lpA]) l.frequency.setTargetAtTime(f, this.ctx.currentTime, .08); },

  // ── Paisaje sonoro según lugar, hora, clima y combate ──
  tAzar: 8, tMus: 0, ten: 0,
  paisaje(dt, e) { // e: {ciudad, dentro, bunker, noche, tol, vida, energia, enemigos, jefe, auto, radio, fuego, moscas, horda}
    if (!this.listo) return; const n = e.noche > .5, F = e.dentro ? .22 : 1, C = this.ctx;
    this.gI.gain.setTargetAtTime(e.dentro ? .75 : 0, C.currentTime, .2); this.gE.gain.setTargetAtTime(e.dentro ? .06 : e.ciudad ? .5 : .32, C.currentTime, .2);
    this.lazo('viento', 'viento', (.32 + e.tol * .4) * F); this.lazo('zona', e.ciudad ? (n ? 'a_ciudad_n' : 'a_ciudad') : (n ? 'grillos' : 'a_dia'), (e.ciudad ? .75 : .55) * F * (1 - e.tol * .7));
    this.lazo('dentro', e.bunker ? 'a_bunker' : 'a_interior', e.dentro ? .8 : 0); this.lazo('tol', 'a_tolvanera', e.tol * (e.dentro ? .35 : .95)); this.lazo('fuego', 'fuego', e.fuego * .9); this.lazo('moscas', 'moscas', e.moscas * .5); this.lazo('horda', 'horda', e.horda * .7);
    this.lazo('corazon', 'corazon', e.vida < .32 ? (1 - e.vida / .32) * 1.1 : 0, 1.1 + (e.vida < .15 ? .35 : 0)); this.lazo('jadeo', 'jadeo', e.energia < .22 ? (1 - e.energia / .22) * .5 : 0);
    this.tAzar -= dt; if (this.tAzar < 0) { this.tAzar = 9 + Math.random() * 20; const a = Math.random() * TAU, d = 30 + Math.random() * 25, L = e.dentro ? ['o_crujido', 'o_crujido', 'o_lamina'] : e.ciudad ? (n ? ['o_grito', 'o_lamina', 'lejos', 'o_campana'] : ['o_lamina', 'o_campana', 'lejos', 'o_buitre']) : (n ? ['o_coyotes', 'lejos', 'o_trueno', 'o_grito'] : ['o_buitre', 'o_trueno', 'lejos', 'o_molino']); this.pon(L[Math.random() * L.length | 0], { x: P.x + Math.cos(a) * d, y: P.y + 3, z: P.z + Math.sin(a) * d, al: 90, v: .9, rv: .8 }); }
    // Dirección musical por tensión
    this.ten = Math.max(e.enemigos > 0 ? Math.min(1, .35 + e.enemigos * .14) : 0, this.ten - dt * .07); this.tMus -= dt;
    if (this.tMus < 0) { this.director(e, n, .6 - this.tMus); this.tMus = .6; }
  },
  // ── Radio Xesal: canciones y locutor ──
  RAD: ['r_bolero', 'r_swing', 'r_norteno', 'r_doowop', 'r_ranchera', 'r_cumbia', 'r_vocho', 'r_huapango', 'r_corrido', 'r_trio', 'r_domingo', 'r_jarocho'], radio: false,
  async encender(si) {
    this.radio = si; if (this.rN) { try { this.rN.s.onended = null; this.rN.s.stop(); } catch (e) { } this.rN = null; } if (!si || !this.ctx) return; this.pon('estatica', { v: .25, seco: 1 }); const n = this.elige(this.RAD), id = this.rI = (this.rI || 0) + 1; this.anota(n); const b = await this.pista(n); if (!this.radio || !b || this.rI !== id) return;
    for (const k of this.RAD) if (k !== n) delete this.pistas[k]; const C = this.ctx, s = C.createBufferSource(); s.buffer = b; const f = C.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 1300; f.Q.value = .35; const g = C.createGain(); g.gain.value = 1.15; s.connect(f); f.connect(g); g.connect(this.mus); s.start(); this.rN = { s }; s.onended = () => { this.rN = null; if (!this.radio) return; if (Radio.tengo) Radio.di('vr', { suave: 1 }); setTimeout(() => this.radio && this.encender(true), 9000); };
  },
  // ── Vocho: bóxer 1600 enfriado por aire. Tres grabaciones mezcladas por régimen + síntesis de apoyo ──
  // Pulsos de escape RRLLRRLL (orden 1-4-3-2): el armónico de medio ciclo da el cojeo del ralentí; el ventilador gira con el cigüeñal
  vocho(on, rpm = 800, carga = 0) {
    if (!this.ctx || !this.listo) return; if (!on) { for (const k of ['vwr', 'vwm', 'vwa']) this.lazo(k, this.lazos[k] && this.lazos[k].n, 0); if (this.vw) { this.vw.g.gain.setTargetAtTime(0, this.ctx.currentTime, .1); const v = this.vw; this.vw = null; setTimeout(() => v.n.forEach(s => { try { s.stop(); } catch (e) { } }), 600); } return; }
    const t = lim((rpm - 800) / 3600, 0, 1), a = 1 - suave(.05, .3, t), c = suave(.35, .85, t), b = Math.max(0, 1 - a - c); this.lazo('vwr', 'vw_ralenti', a * .8, rpm / 850, this.efe); this.lazo('vwm', 'vw_medio', b * .8, rpm / 2300, this.efe); this.lazo('vwa', 'vw_alto', c * .75, rpm / 3700, this.efe);
    const C = this.ctx; if (!this.vw) { const g = C.createGain(); g.gain.value = 0; const p = C.createPeriodicWave(new Float32Array([0, .55, .9, .28, .5, .12, .3, .08, .16]), new Float32Array(9)), o = C.createOscillator(); o.setPeriodicWave(p); const f = C.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 300; o.connect(f); f.connect(g); const r = C.createBufferSource(); r.buffer = this.ruido(); r.loop = true; const h = C.createBiquadFilter(); h.type = 'bandpass'; h.Q.value = 2.2; const v = C.createGain(); v.gain.value = 0; r.connect(h); h.connect(v); v.connect(this.efe); g.connect(this.efe); o.start(); r.start(); this.vw = { g, o, f, h, v, n: [o, r] }; }
    const w = this.vw, T = C.currentTime; w.o.frequency.setTargetAtTime(rpm / 60, T, .04); w.f.frequency.setTargetAtTime(180 + t * 900 + carga * 400, T, .05); w.g.gain.setTargetAtTime(.1 + carga * .1, T, .06); w.h.frequency.setTargetAtTime(500 + t * 1700, T, .05); w.v.gain.setTargetAtTime(.015 + t * t * .09, T, .08);
  }
};
