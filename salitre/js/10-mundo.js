'use strict';
// ───────── Trazado del mundo: ciudades, carreteras, relieve y lugares ─────────
const CH = 64;                 // lado de un sector (m)
const LIMC = 72;               // medio mundo en sectores → 9.2 × 9.2 km
const NOMBRES = ['San Jacinto del Cobre', 'Puerto Ceniza', 'Villa Salitre', 'El Mezquital', 'Real de Plomo', 'Santa Tolvanera',
  'Ojo de Víbora', 'Tres Zopilotes', 'Minas del Alba', 'Pozo Amargo', 'La Herradura', 'Cruz de Hierro'];

const Mundo = {
  ciudades: [], viasX: new Set(), viasZ: new Set(), lugares: new Map(), planes: new Map(), postes: null,

  trazar(sem) {
    SEMILLA = sem; this.ciudades = []; this.viasX.clear(); this.viasZ.clear(); this.lugares.clear(); this.planes.clear(); this._al.clear(); this._gr.clear();
    this._tipo = new Map();
    const r = Azar(hash(sem, 77, 5));
    const ang = r() * TAU;
    // La capital: 11 sectores de radio ≈ 1.4 km de lado a lado
    this.ciudades.push({ n: 'Ciudad Ocaso', cx: Math.round(Math.cos(ang) * 22), cz: Math.round(Math.sin(ang) * 22), r: 11, capital: true });
    // Pueblo de arranque, junto al origen
    this.ciudades.push({ n: 'Villa Polvo', cx: Math.round(Math.cos(ang + Math.PI) * 5), cz: Math.round(Math.sin(ang + Math.PI) * 5), r: 2 });
    const nom = NOMBRES.slice(); const radios = [6, 5, 5, 4, 4, 3, 3, 2, 2];
    for (const rad of radios) {
      for (let k = 0; k < 400; k++) {
        const cx = r.ent(-LIMC + rad + 6, LIMC - rad - 6), cz = r.ent(-LIMC + rad + 6, LIMC - rad - 6);
        if (this.ciudades.every(c => Math.hypot(c.cx - cx, c.cz - cz) > c.r + rad + 11)) {
          this.ciudades.push({ n: nom.splice(r.ent(0, nom.length - 1), 1)[0], cx, cz, r: rad }); break;
        }
      }
    }
    this.ciudades.forEach((c, i) => {
      c.i = i; c.x = c.cx * CH; c.z = c.cz * CH; c.h = this.base(c.x, c.z);
      c.sector = r() * TAU; c.muros = [r.de([T.TURQUESA, T.YESO]), r.de([T.LADRILLO, T.YESO]), T.HORMIGON];
    });
    // Carreteras: árbol mínimo entre ciudades + dos atajos, en L sobre las orillas de los sectores
    const en = [0], fuera = this.ciudades.map((_, i) => i).slice(1), pares = [];
    while (fuera.length) {
      let m = 1e9, a = 0, b = 0;
      for (const i of en) for (const j of fuera) {
        const d = Math.hypot(this.ciudades[i].cx - this.ciudades[j].cx, this.ciudades[i].cz - this.ciudades[j].cz);
        if (d < m) { m = d; a = i; b = j; }
      }
      pares.push([a, b]); en.push(b); fuera.splice(fuera.indexOf(b), 1);
    }
    for (let k = 0; k < 3; k++) { const a = r.ent(0, en.length - 1), b = r.ent(0, en.length - 1); if (a !== b) pares.push([a, b]); }
    for (const [a, b] of pares) this.carretera(this.ciudades[a], this.ciudades[b], r);
    this.pares = pares; this.barda = null; this.barda = this.ponBarda();
  },
  /* La barda: un cuadro ciego de concreto en medio de la nada. Sale siempre de la misma cuenta, así que también existe en las partidas
     que ya estaban empezadas. Queda lejos de caminos y de cualquier lugar para no moverles el terreno. */
  ponBarda() {
    const C = this.ciudades[0]; let m = null, mv = 1e9; const vacio = (X, Z, r) => { for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) if (this.ciudadEn(X + i, Z + j) || this.viaX(X + i, Z + j) || this.viaZ(X + i, Z + j) || this.lugar(X + i, Z + j)) return false; return true; };
    for (let Z = -LIMC + 7; Z < LIMC - 7; Z++) for (let X = -LIMC + 7; X < LIMC - 7; X++) { const d = Math.hypot(X + .5 - C.cx, Z + .5 - C.cz); if (d < 19 || d > 38) continue; const x = (X + .5) * CH, z = (Z + .5) * CH, me = ruido(x / 430, z / 430, 40), v = Math.abs(d - 26) + h01(X, Z, SEMILLA + 801) * 5 + suave(.56, .7, me) * 30; if (v < mv && vacio(X, Z, 2)) { mv = v; m = [X, Z]; } }
    if (!m) for (let r = 1; r >= 0 && !m; r--) for (let Z = -LIMC + 7; Z < LIMC - 7; Z++) for (let X = -LIMC + 7; X < LIMC - 7; X++) { const v = Math.abs(Math.hypot(X - C.cx, Z - C.cz) - 26); if (v < mv && vacio(X, Z, r)) { mv = v; m = [X, Z]; } }
    const [cx, cz] = m, dx = C.cx - cx, dz = C.cz - cz, f = Math.abs(dx) > Math.abs(dz) ? (dx > 0 ? 1 : 3) : dz > 0 ? 2 : 0, n = [[0, -1], [1, 0], [0, 1], [-1, 0]][f], x = (cx + .5) * CH, z = (cz + .5) * CH;
    this.lugares.set(this.k(cx, cz), 'barda'); return { cx, cz, x, z, f, nx: n[0], nz: n[1], px: x + n[0] * 26.6, pz: z + n[1] * 26.6 };
  },
  // De la vista «portón hacia z−» a la orientación real de la barda. Coordenadas dentro del sector (0..64)
  gira(x, z) { const f = this.barda.f; return f === 0 ? [x, z] : f === 1 ? [64 - z, x] : f === 2 ? [64 - x, 64 - z] : [z, 64 - x]; },
  carretera(a, b, r) {
    let x = a.cx, z = a.cz; const mx = Math.round(mez(a.cx, b.cx, r.ran(.3, .7)));
    const irX = t => { while (x !== t) { const s = Math.sign(t - x); this.viasX.add(this.k(Math.min(x, x + s), z)); x += s; } };
    const irZ = t => { while (z !== t) { const s = Math.sign(t - z); this.viasZ.add(this.k(x, Math.min(z, z + s))); z += s; } };
    irX(mx); irZ(b.cz); irX(b.cx);
  },
  k: (x, z) => (x + 512) * 1024 + (z + 512),

  // Ciudad a la que pertenece un sector (o null)
  ciudadEn(cx, cz) {
    const k = this.k(cx, cz); let v = this._tipo.get(k);
    if (v !== undefined) return v;
    v = null;
    for (const c of this.ciudades) {
      const d = Math.hypot(cx + .5 - c.cx, cz + .5 - c.cz);
      if (d < c.r - .6 + h01(cx, cz, SEMILLA + 3) * 1.3) { v = c; break; }
    }
    this._tipo.set(k, v); return v;
  },
  // ¿Hay calle en la orilla? X: tramo (vx,vz)→(vx+1,vz). Z: tramo (vx,vz)→(vx,vz+1)
  viaX(vx, vz) { return this.viasX.has(this.k(vx, vz)) || !!this.ciudadEn(vx, vz) || !!this.ciudadEn(vx, vz - 1); },
  viaZ(vx, vz) { return this.viasZ.has(this.k(vx, vz)) || !!this.ciudadEn(vx, vz) || !!this.ciudadEn(vx - 1, vz); },

  // Lugares sueltos en el desierto
  lugar(cx, cz) {
    const k = this.k(cx, cz); let v = this.lugares.get(k);
    if (v !== undefined) return v;
    v = null;
    if (Math.abs(cx) < LIMC - 2 && Math.abs(cz) < LIMC - 2 && !this.ciudadEn(cx, cz)) {
      const via = this.viasX.has(this.k(cx, cz)) || this.viasX.has(this.k(cx, cz + 1)) || this.viasZ.has(this.k(cx, cz)) || this.viasZ.has(this.k(cx + 1, cz));
      const h = h01(cx, cz, SEMILLA + 91), g = Azar(hash(cx, cz, SEMILLA + 92));
      if (via ? h < .16 : h < .045) v = via ? g.peso([['gasolinera', 4], ['motel', 3], ['loncheria', 3], ['reten', 2], ['choque', 3]])
        : g.peso([['rancho', 4], ['campamento', 4], ['mina', 2], ['antena', 1.4], ['avion', 1.2], ['oasis', 1.5], ['bunker', 1.2]]);
      if (cx === 0 && cz === 0) v = 'choque';
    }
    this.lugares.set(k, v); return v;
  },

  base: (x, z) => ruido(x / 1500, z / 1500, 20) * 46 + ruido(x / 620, z / 620, 21) * 12,
  // Terreno sin relieve fino: ondulación grande, ya nivelada hacia cada ciudad. Deja en _li cuánto queda libre (0 = suelo de ciudad)
  tierra(x, z) {
    let h = this.base(x, z), libre = 1;
    for (const c of this.ciudades) {
      const dx = x - c.x, dz = z - c.z, R = (c.r + 1.6) * CH, R2 = (c.r + 6) * CH, d2 = dx * dx + dz * dz;
      if (d2 < R2 * R2) { const t = 1 - suave(R, R2, Math.sqrt(d2)); h = mez(h, c.h, t); libre = Math.min(libre, 1 - t); }
    }
    this._li = libre; return h;
  },
  // Altura del terreno en cualquier punto
  altura(x, z) {
    const h = this.tierra(x, z), libre = this._li;
    const cx = Math.floor(x / CH), cz = Math.floor(z / CH);
    // Distancia a carreteras cercanas
    let dv = 90;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 2; j++) {
      if (this.viasX.has(this.k(cx + i, cz + j))) {
        const x0 = (cx + i) * CH, ex = x < x0 ? x0 - x : x > x0 + CH ? x - x0 - CH : 0, ez = z - (cz + j) * CH;
        dv = Math.min(dv, Math.sqrt(ex * ex + ez * ez));
      }
    }
    for (let i = -1; i <= 2; i++) for (let j = -1; j <= 1; j++) {
      if (this.viasZ.has(this.k(cx + i, cz + j))) {
        const z0 = (cz + j) * CH, ez = z < z0 ? z0 - z : z > z0 + CH ? z - z0 - CH : 0, ex = x - (cx + i) * CH;
        dv = Math.min(dv, Math.sqrt(ex * ex + ez * ez));
      }
    }
    let m = libre * suave(9, 64, dv);
    // Relieve fino y mesetas
    let d = (ruidoF(x / 170, z / 170, 30) - .5) * 24;
    const me = ruido(x / 430, z / 430, 40) + (ruido(x / 60, z / 60, 41) - .5) * .09;
    d += suave(.68, .745, me) * 34 + suave(.79, .84, me) * 26;
    // Orilla del mundo: sierra infranqueable
    const b = Math.max(Math.abs(x), Math.abs(z)) / CH;
    const sierra = suave(LIMC - 5, LIMC + 1, b) * 130; if (sierra > 0) m = Math.max(m, suave(LIMC - 4, LIMC, b));
    let hh = h + d * m + sierra;
    // Lugares: terreno aplanado, con rampa larga. Donde se cruzan dos rampas mandan las dos, cada una según su cercanía
    let sw = 0, sh = 0;
    for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) {
      if (this.lugar(cx + i, cz + j)) {
        const ex = Math.max(0, Math.abs(x - (cx + i + .5) * CH) - 28), ez = Math.max(0, Math.abs(z - (cz + j + .5) * CH) - 28); let q = Math.sqrt(ex * ex + ez * ez);
        if (q >= 66) continue; const a = this.altLugar(cx + i, cz + j); if (q <= 0) return a;
        q = Math.min(66, q * (1 + (ruido(x / 21, z / 21, 43) - .35) * .7 * m)); // lejos de la carretera, la orilla sale irregular como la de un cerro
        const t = 1 - suave(0, 66, q), w = t / (1.000001 - t); sw += w; sh += a * w;
      }
    }
    return sw ? (hh + sh) / (1 + sw) : hh;
  },
  _al: new Map(), _gr: new Map(),
  // Lugares que se tocan forman un grupo con un solo nivel; si el grupo toca una ciudad, usa el de la ciudad.
  // Así el edificio y su terreno siempre salen de la misma cuenta
  grupo(cx, cz) {
    let g = this._gr.get(this.k(cx, cz)); if (g) return g;
    const L = [[cx, cz]], ya = new Set([this.k(cx, cz)]); let c = null;
    for (let q = 0; q < L.length; q++) for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const a = L[q][0] + i, b = L[q][1] + j, w = this.k(a, b); if (ya.has(w)) continue; ya.add(w); const d = this.ciudadEn(a, b); if (d) c = c || d; else if (this.lugar(a, b)) L.push([a, b]); }
    g = { L, c, v: 0 }; for (const [a, b] of L) g.v += this.tierra((a + .5) * CH, (b + .5) * CH) / L.length; if (c) g.v = c.h;
    for (const [a, b] of L) this._gr.set(this.k(a, b), g); return g;
  },
  altLugar(cx, cz) {
    const k = this.k(cx, cz); let v = this._al.get(k); if (v !== undefined) return v;
    const g = this.grupo(cx, cz); v = g.v;
    if (!g.c) { // se acerca al nivel de los grupos vecinos para que la carretera entre ellos no quede empinada
      const D = new Map(); for (const [a, b] of g.L) for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) { if (!this.lugar(a + i, b + j)) continue; if (this.barda && a + i === this.barda.cx && b + j === this.barda.cz) continue; const o = this.grupo(a + i, b + j), d = Math.max(Math.abs(i), Math.abs(j)); if (o !== g && !(D.get(o) <= d)) D.set(o, d); }
      let s = 1, t = v; for (const [o, d] of D) { const w = (d < 3 ? .8 : .25) * (o.c ? 1.6 : 1); s += w; t += o.v * w; } v = t / s;
    }
    for (const [a, b] of g.L) this._al.set(this.k(a, b), v); return v;
  },
  ciudadCerca(x, z) {
    let m = null, d = 1e9;
    for (const c of this.ciudades) { const e = Math.hypot(x - c.x, z - c.z) - c.r * CH; if (e < d) { d = e; m = c; } }
    return { c: m, d };
  },

  // ───────── Plan de un sector: qué edificios y qué objetos lleva ─────────
  // Edificio: esquina (x,z) en mundo, w×d en celdas de 4 m, pisos, uso, frente (0 z-, 1 x+, 2 z+, 3 x-)
  plan(cx, cz) {
    const k = this.k(cx, cz); let p = this.planes.get(k);
    if (p) return p;
    p = { cx, cz, eds: [], tipo: 'desierto', ciudad: this.ciudadEn(cx, cz), lugar: this.lugar(cx, cz) };
    const r = Azar(hash(cx, cz, SEMILLA + 11)), X = cx * CH, Z = cz * CH;
    const c = p.ciudad;
    const ed = (x, z, w, d, pisos, uso, frente, o = {}) => {
      const e = Object.assign({ x: X + x, z: Z + z, w, d, pisos, uso, frente, H: 3.2, sem: hash(cx * 31 + p.eds.length, cz, SEMILLA + 13), id: cx + ',' + cz + ',' + p.eds.length }, o);
      e.enCiudad = c ? c.h : 0; e.y = c ? c.h : p.lugar ? this.altLugar(cx, cz) : this.altura(X + x + w * 2, Z + z + d * 2);
      e.y += .15; e.X1 = e.x + w * 4; e.Z1 = e.z + d * 4;
      e.muro = o.muro ?? (c ? r.de(c.muros) : r.de([T.YESO, T.TABLA, T.TURQUESA]));
      e.tinte = o.tinte ?? r.de([[1, 1, 1], [1, .93, .82], [.95, .85, .72], [.86, .92, .9], [1, .86, .78], [.9, .9, .84]]);
      p.eds.push(e); return e;
    };
    if (c) {
      const dist = Math.hypot(cx + .5 - c.cx, cz + .5 - c.cz) / c.r, a = Math.abs(difAng(Math.atan2(cz - c.cz, cx - c.cx), c.sector));
      const centro = c.capital ? dist < .42 : dist < .3;
      if (cx === c.cx && cz === c.cz) p.tipo = 'plaza';
      else if (centro) p.tipo = 'centro';
      else if (c.r >= 4 && a < .55 && dist > .4) p.tipo = 'industrial';
      else if (dist < .68 && c.r > 2) p.tipo = r.si(.62) ? 'comercial' : 'departamentos';
      else p.tipo = r.si(.2) ? 'comercial' : 'residencial';
      if (p.tipo !== 'plaza' && r.si(.035)) p.tipo = 'baldio';
      const alto = c.capital ? 1 : lim(c.r / 9, .25, .7);
      const o = 8;
      if (p.tipo === 'plaza') {
        ed(o + 14, o, 5, 4, c.capital ? 5 : 2, 'radio', 2, { muro: T.HORMIGON, principal: c.i !== 1 });
        ed(o, o + 28, 4, 5, 2, 'cantina', 1); ed(o + 32, o + 28, 4, 5, 2, 'policia', 3, { muro: T.LADRILLO });
      } else if (p.tipo === 'centro') {
        const us = [['hotel', 3], ['oficina', 4], ['banco', 1.4], ['hospital', 1.2], ['policia', 1], ['deptos', 3], ['casino', 1], ['cine', .7]];
        const pp = () => Math.max(2, Math.round(r.ran(2, 8) * alto * (1.25 - dist)));
        if (r.si(.3)) ed(o + 2, o + 2, 11, 11, Math.min(6, pp()), r.peso(us), r.ent(0, 3), { muro: r.de([T.HORMIGON, T.LADRILLO]) });
        else {
          ed(o, o, 5, 6, pp(), r.peso(us), 0); ed(o + 26, o, 5, 5, pp(), r.peso(us), 1);
          ed(o, o + 28, 6, 5, pp(), r.peso(us), 3); ed(o + 28, o + 24, 5, 6, pp(), r.peso(us), 2);
        }
      } else if (p.tipo === 'comercial') {
        const us = [['abarrotes', 4], ['farmacia', 2], ['cantina', 2], ['armeria', 1], ['taller', 1.6], ['loncheria', 2], ['barberia', 1.4], ['mercado', 1.4], ['deptos', 1.5], ['oficina', 1]];
        const n = () => r.si(.45 * alto + .1) ? 2 : 1;
        ed(o, o, 4, 5, n(), r.peso(us), 0); ed(o + 17, o, 4, 5, n(), r.peso(us), 0); ed(o + 34, o, 3, 5, n(), r.peso(us), 0);
        ed(o, o + 28, 5, 5, n(), r.peso(us), 2); ed(o + 27, o + 28, 5, 5, n(), r.peso(us), 2);
      } else if (p.tipo === 'departamentos') {
        ed(o, o + 1, 6, 5, r.ent(2, 4), 'deptos', 0); ed(o + 28, o + 1, 5, 5, r.ent(2, 4), 'deptos', 0);
        ed(o, o + 27, 5, 5, r.ent(2, 4), 'deptos', 2); ed(o + 26, o + 27, 5, 5, r.ent(1, 3), 'deptos', 2);
      } else if (p.tipo === 'industrial') {
        if (r.si(.5)) { ed(o + 2, o + 4, 11, 7, 1, 'bodega', 0, { H: 5, muro: T.LAMINA }); ed(o + 8, o + 36, 6, 3, 1, 'taller', 2, { muro: T.LAMINA }); }
        else { ed(o, o + 2, 6, 10, 1, 'bodega', 3, { H: 5, muro: r.de([T.LAMINA, T.LADRILLO]) }); ed(o + 28, o + 2, 5, 5, 2, 'oficina', 1, { muro: T.LADRILLO }); ed(o + 28, o + 27, 5, 5, 1, 'taller', 1, { muro: T.LAMINA, H: 4 }); }
      } else if (p.tipo === 'residencial') {
        for (const [x, z, f] of [[0, 1, 0], [17, 1, 0], [34, 1, 0], [0, 32, 2], [17, 32, 2], [34, 32, 2]]) {
          if (r.si(.12)) continue;
          const w = r.ent(3, 4) - (x === 34 ? 1 : 0);
          ed(o + x + (x === 34 ? 0 : r.ent(0, 1)), o + z, Math.max(3, w), 4, r.si(.3) ? 2 : 1, 'casa', f, { teja: r.si(.5) });
        }
      }
      if (c.principal === undefined && p.tipo === 'plaza') c.principal = true;
    } else if (p.lugar) {
      p.tipo = p.lugar;
      const L = p.lugar, m = CH / 2;
      const f = this.viasX.has(this.k(cx, cz)) ? 0 : this.viasX.has(this.k(cx, cz + 1)) ? 2 : this.viasZ.has(this.k(cx, cz)) ? 3 : 1;
      p.frente = f;
      if (L === 'gasolinera') ed(m - 8, m - 6, 4, 3, 1, 'gasolinera', f, { muro: T.YESO });
      else if (L === 'motel') { ed(m - 22, m - 8, 11, 3, 1, 'motel', f, { muro: T.TURQUESA }); ed(m - 6, m + 12, 3, 3, 1, 'oficina', f); }
      else if (L === 'loncheria') ed(m - 10, m - 8, 5, 4, 1, 'loncheria', f, { muro: T.TURQUESA });
      else if (L === 'reten') ed(m - 6, m - 6, 3, 3, 1, 'cuartel', f, { muro: T.HORMIGON });
      else if (L === 'rancho') { ed(m - 14, m - 8, 4, 4, 1, 'casa', r.ent(0, 3), { muro: T.TABLA, teja: true }); ed(m + 8, m - 6, 4, 4, 1, 'granero', r.ent(0, 3), { muro: T.TABLA, H: 4.6 }); }
      else if (L === 'campamento') ed(m - 6, m - 6, 3, 3, 1, 'campamento', r.ent(0, 3), { muro: T.LAMINA });
      else if (L === 'mina') { ed(m - 8, m - 10, 4, 5, 1, 'mina', 0, { muro: T.TABLA }); }
      else if (L === 'antena') ed(m - 6, m - 6, 3, 3, 1, 'radio', r.ent(0, 3), { muro: T.HORMIGON });
      else if (L === 'bunker') ed(m - 10, m - 8, 5, 5, 1, 'bunker', r.ent(0, 3), { muro: T.HORMIGON, tinte: [.62, .66, .56] });
      else if (L === 'barda') for (const [x, z, w, d, u, fr] of [[9, 12, 4, 5, 'cuartel', 1], [39, 12, 4, 5, 'cuartel', 3], [9, 40, 5, 4, 'loncheria', 1], [35, 40, 5, 4, 'mercado', 3]]) {
        const a = this.gira(x, z), b = this.gira(x + w * 4, z + d * 4), g = this.barda.f % 2; ed(Math.min(a[0], b[0]), Math.min(a[1], b[1]), g ? d : w, g ? w : d, 1, u, (fr + this.barda.f) % 4, { muro: T.HORMIGON, tinte: [.80, .78, .70], H: 3.4 });
      }
    }
    Arq.asigna(p); this.planes.set(k, p);
    return p;
  }
};
