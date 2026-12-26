'use strict';
// ───────── Rocola ─────────
// Toda la música es generada para el juego. La canción sale del mueble: se apaga al alejarse, se oye tapada
// desde afuera y, en equipo, todos los que estén cerca oyen la misma. El estado vive en el mundo: mod[id] = {rk, v, d, h}
const Rocola = {
  L: [
    ['k_mambo', 'El zapato de doña Lupe', 'mambo'], ['r_vocho', 'Mi vochito', 'rocanrol'], ['r_trio', 'Si la noche pregunta', 'bolero'], ['r_corrido', 'Nicanor de Hermosillo', 'corrido'],
    ['r_cumbia', 'La última gasolinera', 'cumbia'], ['r_huapango', 'Coyote viejo', 'huapango'], ['r_domingo', 'Domingo en la plaza', 'balada'], ['r_jarocho', 'La tuna colorada', 'son jarocho'],
    ['r_ranchera', 'Se secó la laguna', 'ranchera'], ['r_swing', 'Swing del Ocaso', 'swing'], ['r_norteno', 'Camino al norte', 'norteño'], ['r_doowop', 'Farol de esquina', 'doo wop'], ['r_bolero', 'Bolero del Yermo', 'bolero']
  ],
  s: null, t: 0, tg: 0, oye: false,
  nom(n) { const q = this.L.find(q => q[0] === n); return q ? q[1] : ''; },
  de(id) { const m = Eq.crudo(mod)[id]; return m && m.rk && J.dia - m.d <= 1 && this.L.some(q => q[0] === m.rk) ? m : null; },
  sig() { return Son.elige(this.L.map(q => q[0])); },
  pide(id, n) { const m = Eq.crudo(mod)[id]; mod[id] = { rk: n, v: (m && m.v || 0) + 1, d: J.dia, h: +J.hora.toFixed(3) }; this.t = 0; },
  calla(f = .2) { const s = this.s; if (!s) return; this.s = null; this.oye = false; if (s.src) { const C = Son.ctx; s.src.onended = null; s.g.gain.cancelScheduledValues(C.currentTime); s.g.gain.setTargetAtTime(0, C.currentTime, f); setTimeout(() => { try { s.src.stop(); } catch (e) { } s.g.disconnect(); }, f * 5000); } delete Son.pistas[s.n]; },
  dist: o => Math.hypot(o.x - P.x, (o.y - P.y - 1) * 1.6, o.z - P.z),
  busca() {
    const s = this.s; if (s) {
      const m = this.de(s.id); if (!m || m.v !== s.v || this.dist(s) > 62) this.calla(m ? .12 : .3);
      else if (s.fin && J.t > s.fin) { s.fin = J.t + 9; this.pide(s.id, this.sig()); }
      else { const dx = P.x - s.x, dy = P.y + P.ojo - s.y - .2, dz = P.z - s.z, d = Math.hypot(dx, dy, dz) || 1; s.tapa = d > 1.6 && !!rayo(s.x, s.y + .2, s.z, dx / d, dy / d, dz / d, d - .3, B => B.t === 'cosa' || B.t === 'vent'); }
    }
    if (this.s) return; let b = null, bd = 40; for (const p of Sec.pisos.values()) for (const o of p.objs) if (o.t === 'rocola' && this.de(o.id)) { const d = this.dist(o); if (d < bd) { bd = d; b = o; } } if (b) this.toca(b);
  },
  async toca(o) {
    const m = this.de(o.id), s = this.s = { id: o.id, v: m.v, n: m.rk, x: o.x, y: o.y, z: o.z }; Son.anota(s.n); const b = await Son.pista(s.n); if (this.s !== s) return; if (!b) { this.s = null; this.t = 4; return; }
    let i = ((J.dia - m.d) * 24 + J.hora - m.h) * 25; if (i < 4) i = 0; if (i > b.duration - 3) { this.s = null; this.pide(o.id, this.sig()); return; } // terminó sin nadie cerca: entra otra
    const C = Son.ctx, q = s.src = C.createBufferSource(), c = C.createBiquadFilter(), f = s.f = C.createBiquadFilter(), g = s.g = C.createGain(), e = C.createGain(); q.buffer = b; c.type = 'lowshelf'; c.frequency.value = 170; c.gain.value = 4; f.type = 'lowpass'; f.frequency.value = 12000; g.gain.value = 0; q.connect(c); c.connect(f); f.connect(g);
    s.p = C.createStereoPanner ? C.createStereoPanner() : null; if (s.p) { g.connect(s.p); s.p.connect(Son.mus); } else g.connect(Son.mus); e.gain.value = .3; g.connect(e); e.connect(Son.env); this.tg = 0;
    q.onended = () => { if (this.s === s) { s.src = null; this.oye = false; s.fin = J.t + 3.5 + (Eq.on && !Eq.manda() ? 3 + Math.random() * 2 : 0); } }; q.start(0, i);
  },
  paso(dt) {
    if (!Son.ctx || !Son.listo) return; if ((this.t -= dt) < 0) { this.t = .25; this.busca(); } const s = this.s; if (!s || !s.src) return; if ((this.tg -= dt) > 0) return; this.tg = .05;
    const T = Son.ctx.currentTime, d = this.dist(s), v = Son.radio ? 0 : 1.35 / (1 + Math.pow(d / 8, 1.5)) * lim((50 - d) / 14, 0, 1) * (s.tapa ? .6 : 1); this.oye = !Son.radio && d < 27; s.g.gain.setTargetAtTime(v, T, .12); s.f.frequency.setTargetAtTime(s.tapa ? 850 : Math.max(2600, 14000 / (1 + d / 16)), T, .12);
    if (s.p) { const h = Math.hypot(s.x - P.x, s.z - P.z), l = h > .4 ? ((s.x - P.x) * Math.cos(P.ry) - (s.z - P.z) * Math.sin(P.ry)) / h : 0; s.p.pan.setTargetAtTime(lim(l * Math.min(1, d / 3) * .75, -1, 1), T, .08); }
  },
  // Lo que se puede hacer con ella
  opciones(o, A) {
    const m = this.de(o.id), elige = () => Mec.abrir('rocola', { tit: 'Rocola' }, (ok, n) => { if (!ok) return; if (Son.radio) J.radio(false); this.pide(o.id, n); });
    A(m ? 'OTRA CANCIÓN' : 'PONER MÚSICA', elige); if (m) A('APAGAR', () => { Son.pon('perno', { v: .5, seco: 1 }); this.pide(o.id, null); }); return m ? 'Rocola · ' + this.nom(m.rk) : 'Rocola';
  }
};

// Mecánica: gira el tambor de títulos con el dedo y presiona la tecla; el brazo baja el disco
GUIA.rocola = ['pinza', (m, t) => m.mov ? [397, 244, t % 1.2 > .8 ? 1 : 0] : arra(t, 176, 206, 176, 112, 1.3)];
MG.rocola = {
  tit: 'Rocola', ini(m) { const L = Rocola.L; m.p = Math.max(0, L.findIndex(q => q[0] === Rocola.sig())); m.v = 0; m.an = 0; m.gi = 0; m.u = Math.round(m.p); m.b = Mec.boton('PONER', 338, 218, 118, 52, () => { if (m.an) return; m.an = .001; m.p = lim(Math.round(m.p), 0, L.length - 1); m.v = 0; son('perno', .8); son('registradora', .25, 1.3); }); },
  mueve(m, x, y, dx, dy) { if (m.an) return; m.mov = 1; m.ag = 1; m.p = lim(m.p - dy / 40, -.35, Rocola.L.length - .65); m.v = lim(-dy / 40 * 45, -16, 16); }, sube(m) { m.ag = 0; },
  paso(m, dt) {
    const N = Rocola.L.length; m.gi += dt * (m.an > .5 ? 4.7 : .6); if (m.an) { const a = m.an; m.an += dt / 1.1; if (a < .55 && m.an >= .55) son('estatica', .16, 1.5); if (m.an >= 1) { const q = Rocola.L[Math.round(m.p)]; Mec.fin(true, q[0], q[1], .5); } return; }
    if (!m.ag) { if (Math.abs(m.v) > .6) { m.p = lim(m.p + m.v * dt, -.35, N - .65); m.v *= Math.exp(-dt * 4.5); } else { m.v = 0; m.p += (lim(Math.round(m.p), 0, N - 1) - m.p) * Math.min(1, dt * 14); } } const u = lim(Math.round(m.p), 0, N - 1); if (u !== m.u) { m.u = u; son('perno', .22, 1.7); }
  },
  dib(m, x) {
    const L = Rocola.L, u = lim(Math.round(m.p), 0, L.length - 1); pz(x, 14, 42, 452, 244, 18, mt('#7a2a18', T.TABLA)); for (let i = 0; i < 16; i++) { const on = (i + (m.t * 5 | 0)) % 4 < 2, X = 34 + i * 27.5; cir(x, X, 53, 4.5, on ? ['#ffd070', '#ff7a4a', '#8fd0a0'][i % 3] : '#4a2412', '#1c0a04', 1); }
    hue(x, 28, 66, 300, 208, 9, '#1c0d06'); x.save(); rr(x, 28, 66, 300, 208, 9); x.clip();
    for (let i = Math.max(0, u - 3); i <= Math.min(L.length - 1, u + 3); i++) { const Y = 170 + (i - m.p) * 46, on = i === u, k = 1 - Math.min(.6, Math.abs(i - m.p) * .2), w = 268 * (.86 + k * .14), X = 178 - w / 2; pz(x, X, Y - 19, w, 38, 4, on ? '#fff0cc' : '#cdb688'); x.fillStyle = on ? '#b8321c' : '#8a4a30'; x.fillRect(X + 5, Y + 4, w - 10, 1.6); tex(x, L[i][1], 178, Y - 6, on ? 16 : 14, on ? '#3a1206' : '#5a3a20'); tex(x, L[i][2], 178, Y + 12, 11, on ? '#8a3018' : '#7a5a38'); if (!on) { x.fillStyle = `rgba(20,8,2,${.62 - k * .5})`; x.fillRect(X, Y - 19, w, 38); } }
    x.fillStyle = gra(x, 0, 66, 0, 274, [0, 'rgba(12,5,1,.8)'], [.24, 'rgba(12,5,1,0)'], [.76, 'rgba(12,5,1,0)'], [1, 'rgba(12,5,1,.8)']); x.fillRect(28, 66, 300, 208); x.restore(); lin(x, 34, 147, 46, 147, '#ffcf6a', 2); lin(x, 34, 193, 46, 193, '#ffcf6a', 2); lin(x, 310, 147, 322, 147, '#ffcf6a', 2); lin(x, 310, 193, 322, 193, '#ffcf6a', 2);
    const cx = 394, cy = 138, su = suave(0, .5, m.an); hue(x, 336, 66, 122, 142, 9, '#22130a'); ds(x, cx, cy + 4, 55, mt('#4a463e', T.ACERO)); x.save(); x.translate(cx, cy + (1 - su) * 6); ds(x, 0, 0, 50 * (.93 + su * .07), '#14100e'); for (let r = 22; r < 47; r += 4) cir(x, 0, 0, r, null, 'rgba(255,240,210,.09)', 1); x.rotate(m.gi); ds(x, 0, 0, 17, ['#b8321c', '#c98f33', '#3f6f5a'][u % 3], 0); lin(x, -11, 0, -5, 0, 'rgba(255,240,210,.6)', 1.5); lin(x, 5, 0, 11, 0, 'rgba(255,240,210,.6)', 1.5); ds(x, 0, 0, 2.6, '#0c0806', 0); x.restore();
    const a = -1.32 + suave(.35, .8, m.an) * .52; x.save(); x.translate(446, 82); x.rotate(a); lin(x, 0, 0, -66, 30, '#1a1410', 7); lin(x, 0, 0, -66, 30, '#c9c0ac', 4); pz(x, -76, 24, 17, 12, 2, '#d8cfb8'); x.restore(); ds(x, 446, 82, 9, mt('#8a8474', T.ACERO)); for (const [p, q] of [[24, 278], [456, 278]]) tor(x, p, q, 4, p);
  }
};
