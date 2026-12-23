'use strict';
/* ───────── Cerebro: lo que el enemigo aprende de cómo juegas ─────────
   Dos capas. (1) Un perfil del jugador con memoria que se desvanece: a qué distancia pelea, hacia dónde esquiva, cuánto
   se esconde, si tira a la cabeza, qué arma usa. (2) Un bandido multibrazo por contexto (tu arma × interior/exterior):
   cada escuadra prueba una táctica, mide el daño que te hizo contra las bajas que sufrió y ajusta qué tan seguido la
   vuelve a usar. Todo se guarda con la partida. Si cambias de estilo, lo aprendido caduca y tienen que volver a leerte. */
const Cer = {
  OPC: { hum: ['flanco', 'supri', 'cubre', 'asalto', 'embosca', 'granada'], seco: ['directo', 'zigzag', 'rodeo', 'acecho', 'oleada'] },
  NOM: { flanco: 'rodearte por un costado', supri: 'clavarte a balazos mientras otro avanza', cubre: 'pelearte de lejos y a cubierto', asalto: 'echársete encima cuando recargas', embosca: 'esperarte escondidos', granada: 'sacarte con granadas', directo: 'correr derecho hacia ti', zigzag: 'correr en zigzag', rodeo: 'llegarte por los lados', acecho: 'acercarse cuando no los miras', oleada: 'juntarse y atacar en bola' },
  nuevo() { this.p = { dist: 14, cab: .12, lat: 0, cub: .25, mov: 3, rec: .4, cc: .1, gra: 0, esq: 0 }; this.ng = {}; this.h = '00'; this.b = {}; this.n = 0; this.tB = {}; this.tG = 0; this.tM = 0; this.vis = 0; this.uEsq = 0; },
  guarda() { return { p: this.p, ng: this.ng, b: this.b, n: this.n }; },
  carga(o) { this.nuevo(); if (o) { Object.assign(this.p, o.p); this.ng = o.ng || {}; this.b = o.b || {}; this.n = o.n || 0; } },
  e(k, v, a) { const q = this.p[k]; this.p[k] = q + (v - q) * a; },
  // ── Señales que deja el jugador ──
  disparo(a, A) { this.uA = A; },
  golpe() { this.e('cc', 1, .06); },
  herido(d, tipo) { if (tipo === 'bala' || tipo === 'golpe') this.tHer = J.t; },
  acierto(e, o) { if (o.fuego) return; this.n++; this.e('dist', lim(e.d ?? 8, 1, 70), .07); this.e('cab', o.cab ? 1 : 0, .06); if (!o.cc) this.e('cc', 0, .03); if (o.exp) this.e('gra', 1, .1); },
  recargo(frac) { this.e('rec', frac, .2); },
  // Esquiva: qué hiciste cuando te dispararon. Secuencias de dos para predecir la siguiente
  esquiva() { if (J.t - this.uEsq < .5) return; this.uEsq = J.t; const l = P.latV, c = l < -1.1 ? 'i' : l > 1.1 ? 'd' : '0', q = this.ng[this.h] || (this.ng[this.h] = { i: 1, d: 1, 0: 1 }); for (const k in q) q[k] *= .93; q[c] += 1; this.h = this.h[1] + c; if (c !== '0') this.e('lat', c === 'd' ? 1 : -1, .06); this.e('esq', c !== '0' ? 1 : 0, .08); },
  predice() { const q = this.ng[this.h]; if (!q) return { c: '0', k: 0 }; const s = q.i + q.d + q[0]; let c = 'i'; if (q.d > q[c]) c = 'd'; if (q[0] > q[c]) c = '0'; return { c, k: lim((q[c] / s - .4) / .5, 0, 1) }; },
  paso(dt) { this.tG -= dt; if (Ent.hostiles > 0) { this.tM += dt; if (this.tM > .5) { this.tM = 0; this.e('cub', Ent.visto ? 0 : 1, .025); this.e('mov', P.vel, .03); } } if (P.rec && !this.rV) this.recargo((P.arma ? P.arma.mun : 0) / (P.arma ? P.capa(P.arma) || 1 : 1)); this.rV = !!P.rec; },
  // ── Bandido por contexto (muestreo de Thompson) ──
  ctx() { const A = P.arma && AR[P.arma.id]; return (P.dentroD ? 'd' : 'f') + (!A ? 'c' : A.cc ? 'c' : A.zoom ? 'z' : A.perd ? 'e' : A.cl === 'fusil' || A.cl === 'pesada' ? 'l' : 'm'); },
  // Conocimiento de partida: lo que cualquiera intentaría antes de tener datos
  previo(k, a) { const p = this.p, A = P.arma && AR[P.arma.id], le = lim((p.dist - 14) / 25, 0, 1); return { flanco: .1 + p.cub * .25, supri: .05 + p.cub * .15, cubre: .08 + (A && A.perd ? .25 : 0) + p.cc * .3, asalto: (P.hp < P.hpMax * .4 ? .25 : 0) + (A && A.zoom ? .25 : 0) + p.rec * .1, embosca: -.05 + le * .1 + (P.dentroD ? .15 : 0), granada: -.1 + p.cub * .4 + (P.dentroD ? .1 : 0), directo: .05 + (A && A.zoom ? .15 : 0) - p.cab * .2, zigzag: p.cab * .35 + le * .25, rodeo: .05 + (A && A.perd ? .15 : 0), acecho: P.dentroD ? .1 : .02, oleada: (A && A.auto ? -.05 : .12) }[a] || 0; },
  azar() { return Math.sqrt(-2 * Math.log(Math.random() + 1e-9)) * Math.cos(TAU * Math.random()); },
  fila(k, c, a) { const q = k + '.' + c + '.' + a; return this.b[q] || (this.b[q] = [1.1, 1.3]); },
  elige(k, no) { const c = this.ctx(); let m = -9, r = null; for (const a of this.OPC[k]) { if (a === no) continue; const [x, y] = this.fila(k, c, a), [X, Y] = this.fila(k, '*', a), s = x + y, u = x / s * .7 + X / (X + Y) * .3, v = u + this.azar() * Math.sqrt(u * (1 - u) / (s + 1)) + this.previo(k, a) * 3 / (s + 1); if (v > m) { m = v; r = a; } } return r; },
  premia(k, c, a, r) { r = lim(r, 0, 1); for (const [q, w] of [[c, 1], ['*', .5]]) { const f = this.fila(k, q, a); f[0] = .4 + (f[0] - .4) * .965 + r * w; f[1] = .4 + (f[1] - .4) * .965 + (1 - r) * w; } this.n++; },
  mejor(k) { let m = 0, r = null; for (const a of this.OPC[k]) { const [x, y] = this.fila(k, '*', a); if (x + y > 3.2 && x / (x + y) > m) { m = x / (x + y); r = a; } } return r; },
  // ── Gritos que hacen visible lo aprendido ──
  grita(e, k, cd = 16) { if (this.tG > 0 || (this.tB[k] || 0) > J.t || e.d > 45) return false; this.tB[k] = J.t + cd; this.tG = 3.4; Son.pon(k, { x: e.x, y: e.y + 1.6, z: e.z, al: 55, v: 1.1, fijo: 1, r: .92 + e.sem * .16 }); if (UI.grito) UI.grito(k); return true; },
  comenta(e) { const p = this.p, A = P.arma && AR[P.arma.id], L = []; if (this.n > 14) { if (p.lat < -.32) L.push('t_izq'); if (p.lat > .32) L.push('t_der'); if (p.cab > .34) L.push('t_cabeza'); if (p.cub > .55) L.push('t_escondido'); } if (A && A.perd && e.d < 22) L.push('t_escopeta'); if (e.d > 26) L.push('t_lejos'); if (P.hp < P.hpMax * .35) L.push('t_herido'); if (!L.length) L.push(Math.random() < .5 ? 's_2' : 't_cubierto'); this.grita(e, L[Math.random() * L.length | 0], 26); },
  // Resumen legible para la bitácora
  informe() {
    const p = this.p, o = []; if (this.n < 8) return ['Todavía no te conocen. Pelea un poco más.'];
    o.push(p.dist < 8 ? 'Peleas de cerca (unos ' + p.dist.toFixed(0) + ' m): intentan no dejarse arrinconar.' : p.dist > 24 ? 'Tiras de lejos (unos ' + p.dist.toFixed(0) + ' m): se acercan en zigzag y buscan muros.' : 'Peleas a media distancia (unos ' + p.dist.toFixed(0) + ' m).');
    if (Math.abs(p.lat) > .2) o.push('Esquivas más hacia tu ' + (p.lat < 0 ? 'izquierda' : 'derecha') + ': apuntan ' + Math.round(this.predice().k * 100) + ' % más adelantado.'); else if (p.esq > .4) o.push('Te mueves parejo a los dos lados: no logran adelantarte el tiro.');
    if (p.cub > .5) o.push('Te escondes mucho: van a rodearte o a usar granadas.'); else if (p.cub < .2) o.push('Casi nunca te cubres: prefieren clavarte a balazos.'); if (p.cab > .3) o.push('Tiras a la cabeza: se agachan más y se asoman menos tiempo.'); if (p.rec > .5) o.push('Recargas con el cargador casi lleno: esperan ese momento.'); if (p.cc > .35) o.push('Te gusta el golpe: guardan distancia.');
    const h = this.mejor('hum'), s = this.mejor('seco'); if (h) o.push('A los saqueadores les ha servido ' + this.NOM[h] + '.'); if (s) o.push('A los Secos les ha servido ' + this.NOM[s] + '.'); return o;
  }
};
Cer.nuevo();

/* ───────── Coberturas ─────────
   Toma las cajas de colisión cercanas, propone puntos pegados a sus caras y se queda con los que el jugador no ve
   agachado pero desde donde sí se le puede tirar asomándose. */
const Cob = {
  l: [], u: 0,
  // o: {ide distancia ideal, lado preferido (−1/1), flanco 0..1, r radio, max distancia de recorrido}
  busca(e, o) {
    const px = P.x, pz = P.z, py = P.y + P.ojo, R = o.r || 12, C = []; let n = 0; const E = P.niv.E;
    choques(e.x - R, e.z - R, e.x + R, e.z + R, B => {
      if (n > 70 || B.t === 'puerta' || B.t === 'vent') return; const y = e.y; if (B.y0 > y + .5 || B.y1 < y + .85) return; const w = B.x1 - B.x0, d = B.z1 - B.z0; if (w < .35 && d < .35) return; n++; const al = B.y1 - y, X = (B.x0 + B.x1) / 2, Z = (B.z0 + B.z1) / 2;
      const pon = (x, z, ax, az) => { if ((x - px) * (X - px) + (z - pz) * (Z - pz) < 0) return; const de = Math.hypot(x - e.x, z - e.z), dp = Math.hypot(x - px, z - pz); if (de > R || dp < 4.5) return; const a0 = Math.atan2(e.x - px, e.z - pz), da = difAng(a0, Math.atan2(x - px, z - pz)); let s = -de * .55 - Math.abs(dp - o.ide) * .5 - (al > 1.5 ? .4 : 0) + (o.lado ? da * o.lado * 6 * (o.flanco || .2) : -Math.abs(da) * 1.2); if (o.no && Math.hypot(x - o.no.x, z - o.no.z) < 1.6) s -= 5; for (const q of this.l) if (q.e !== e && Math.hypot(q.x - x, q.z - z) < 1.5) return; C.push({ x, z, y, s, al, ax, az }); };
      const g = .48; if (pz > B.z1 || pz < B.z0) { const z = pz > Z ? B.z0 - g : B.z1 + g; if (w < 1.7) pon(X, z, px > X ? w / 2 + .75 : -w / 2 - .75, 0); else { pon(B.x0 + .45, z, -1.15, 0); pon(B.x1 - .45, z, 1.15, 0); } } if (px > B.x1 || px < B.x0) { const x = px > X ? B.x0 - g : B.x1 + g; if (d < 1.7) pon(x, Z, 0, pz > Z ? d / 2 + .75 : -d / 2 - .75); else { pon(x, B.z0 + .45, 0, -1.15); pon(x, B.z1 - .45, 0, 1.15); } }
    });
    C.sort((a, b) => b.s - a.s); let k = 0; for (const c of C) {
      if (k++ > 7) break; const y = piso(c.x, c.z, e.y, .2, .5); if (Math.abs(y - e.y) > .7 || ocupado(c.x, c.z, y + .3, y + 1.5, .24)) continue; c.y = y; if (vista(px, py, pz, c.x, y + .85, c.z)) continue;
      if (c.al < 1.4 && vista(px, py, pz, c.x, y + 1.55, c.z)) { c.alto = 1; c.ax = c.x; c.az = c.z; } else { c.ax += c.x; c.az += c.z; if (ocupado(c.ax, c.az, y + .3, y + 1.5, .22) || !vista(px, py, pz, c.ax, y + 1.45, c.az)) continue; } return c;
    }
    return null;
  }
};
