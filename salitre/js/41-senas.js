'use strict';
// ───────── Cómo llegar a la tienda ─────────
// Hay un solo puesto por ciudad, en la plaza. Para dar con él: flechas en las esquinas, un anuncio alto encima
// y su marca en el mapa cuando ya conoces la ciudad. En la brújula y en la pantalla, nada.
const Senas = {
  // Renglones de la capa T.SENA: derecha, izquierda, derecho, atrás y el anuncio grande
  R: [[1, .8125], [.8125, .625], [.625, .4375], [.4375, .25], [.25, 0]],
  // El cruce (i,j) es la esquina noroeste de la manzana (i,j). Lo pinta una sola de las cuatro manzanas que lo tocan
  duena(i, j) { for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) if (Mundo.ciudadEn(i + a, j + b)) return [i + a, j + b]; return null; },
  // Hacia dónde queda: por tu calle hasta la avenida del puesto, y por la avenida hasta la plaza
  rumbo(c, i, j) { const z = c.cz + 1, s = Math.sign(c.cx - i); let ok = !!s; for (let k = i; ok && k !== c.cx; k += s) ok = !!this.duena(k, j); return ok || (s && j === z) ? [s, 0] : j !== z ? [0, Math.sign(z - j)] : [1, 0]; },
  // ¿Lleva letrero? Toda la avenida, las entradas por carretera y, en lo demás, uno de cada 13 cruces: siempre hay uno a dos cuadras o menos
  va(c, i, j) {
    if (i === c.cx) return true; const a = i - c.cx, b = j - c.cz - 1; if ((((2 * a + 3 * b) % 13) + 13) % 13 === 0) return true;
    const f = (x, z) => !Mundo.ciudadEn(x, z), X = Mundo.viasX, Z = Mundo.viasZ, k = (x, z) => Mundo.k(x, z);
    return X.has(k(i - 1, j)) && f(i - 1, j) && f(i - 1, j - 1) || X.has(k(i, j)) && f(i, j) && f(i, j - 1) || Z.has(k(i, j - 1)) && f(i, j - 1) && f(i - 1, j - 1) || Z.has(k(i, j)) && f(i, j) && f(i - 1, j);
  },
  // Tabla de dos caras. eje 0: a lo largo de x (se lee viniendo por z); eje 1: a lo largo de z
  tabla(M, x, y, z, w, h, eje, ren, e, g = .035) {
    const canto = [.24, .17, .10]; if (eje) M.caja(x - g, y, z - w / 2, x + g, y + h, z + w / 2, T.TABLA, canto, 63, 1.4); else M.caja(x - w / 2, y, z - g, x + w / 2, y + h, z + g, T.TABLA, canto, 63, 1.4);
    for (const s of [1, -1]) { const nx = eje ? s : 0, nz = eje ? 0 : s, [v1, v0] = this.R[ren(-nx, -nz)], rx = nz, rz = -nx, o = g + .008, p = (u, v) => [x + nx * o + rx * u * w / 2, y + v * h, z + nz * o + rz * u * w / 2]; M.cua(p(-1, 0), p(1, 0), p(1, 1), p(-1, 1), [nx, 0, nz], .004, v0 + .004, .996, v1 - .004, T.SENA, [1, 1, 1], 1, e); }
  },
  // Qué flecha ve quien camina hacia (fx,fz) si la tienda queda hacia D
  flecha: D => (fx, fz) => { const a = D[0] * fx + D[1] * fz; return a > .5 ? 2 : a < -.5 ? 3 : D[0] * -fz + D[1] * fx > 0 ? 0 : 1; },
  esquinas(M, s, col, n, y) {
    const c = s.p.ciudad; for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1]]) {
      const i = s.cx + a, j = s.cz + b, d = this.duena(i, j); if (!d || d[0] !== s.cx || d[1] !== s.cz || !this.va(c, i, j)) continue;
      const x = s.cx * CH + (a ? 58.3 : 5.7), z = s.cz * CH + (b ? 58.3 : 5.7), f = this.flecha(this.rumbo(c, i, j));
      M.tubo([x, y - .2, z], [x, y + 2.53, z], .055, .05, 8, T.METAL, [.34, .30, .26], false); M.tubo([x, y + 2.95, z], [x, y + 3.08, z], .03, .03, 6, T.METAL, [.34, .30, .26], false); this.tabla(M, x, y + 3.06, z, 2.5, .47, 0, f, 13); this.tabla(M, x, y + 2.52, z, 2.5, .47, 1, f, 13);
      if (n === 0) col.push(caj(x - .1, y, z - .1, x + .1, y + 3.6, z + .1, 'cosa', T.METAL));
    }
  },
  // Nada de plantas tapando un letrero: la que caiga enfrente se recorre por la banqueta
  aparta(s, x, z, libre) {
    const c = s.p.ciudad, X = s.cx * CH, Z = s.cz * CH, L = [[0, 0], [1, 0], [0, 1], [1, 1]].filter(([a, b]) => { const d = this.duena(s.cx + a, s.cz + b); return d && d[0] === s.cx && d[1] === s.cz && this.va(c, s.cx + a, s.cz + b); }).map(([a, b]) => [X + (a ? 58.3 : 5.7), Z + (b ? 58.3 : 5.7)]); if (s.p.tipo === 'plaza') L.push([X + 28, Z + 52], [X + 33, Z + 58]);
    const cerca = (u, v) => L.some(q => Math.hypot(q[0] - u, q[1] - v) < 4); if (!cerca(x, z)) return [x, z]; const u = Math.sign(X + 32 - x) || 1, v = Math.sign(Z + 32 - z) || 1; for (const [a, b] of [[u, 0], [0, v], [u, v], [-u, 0], [0, -v]]) for (const d of [4.2, 6.5, 9]) if (!cerca(x + a * d, z + b * d) && libre(x + a * d, z + b * d, 1.6)) return [x + a * d, z + b * d]; return [x, z];
  },
  // El anuncio del puesto: una tabla encima de la lona y otra en alto que se ve desde las calles de la plaza
  puesto(M, s, col, n, y, tx, tz) {
    const g = () => 4, fe = [.32, .27, .23]; for (const u of [-1.7, 1.7]) M.tubo([tx + u, y + 2.4, tz + .72], [tx + u, y + 3.98, tz + .72], .03, .03, 6, T.METAL, fe, false); this.tabla(M, tx, y + 3.02, tz + .72, 3.8, .95, 0, g, 16);
    const x = tx + 5, z = s.cz * CH + 58; M.tubo([x, y - .3, z], [x, y + 11.3, z], .17, .12, 8, T.METAL, fe, false); this.tabla(M, x, y + 11.2, z, 8, 2, 0, g, 20, .17); this.tabla(M, x, y + 9.5, z, 6, 1.5, 1, g, 20, .17); if (n === 0) col.push(caj(x - .2, y, z - .2, x + .2, y + 9, z + .2, 'cosa', T.METAL));
  },
  // ── Mapa ──
  // Ciudades que ya pisaste: por las que entraste, donde comerciaste o donde moviste algo, aunque la partida sea de antes
  ks: '', c: [], tc: -9,
  sabe() {
    const t = performance.now() / 1000; if (this.ks === SEMILLA + '' && t - this.tc < 4) return this.c; this.ks = SEMILLA + ''; this.tc = t; const S = new Set(), pon = k => { const m = /^(-?\d+),(-?\d+)/.exec(k); if (!m) return; const c = Mundo.ciudadEn(+m[1], +m[2]); if (c) S.add(c); };
    for (const k in J.vis || {}) if (k[0] === 'c') { const c = Mundo.ciudades[+k.slice(1)]; if (c) S.add(c); } for (const k in Eq.crudo(J.tie || {})) pon(k); for (const k in Eq.crudo(mod)) pon(k); if (J.uc) S.add(J.uc);
    return this.c = [...S];
  },
  dibuja(x, X, Z, S, tx) { for (const c of this.sabe()) { const a = X(c.x + 28), b = Z(c.z + 52); silTienda(x, a, b); if (S > 6) tx('Tienda', a, b - 18, 12, '#ffe9c4'); } }
};
// Un puestito con su toldo a rayas
function silTienda(x, a, b) {
  x.save(); x.translate(a, b); x.scale(1.25, 1.25); x.lineJoin = 'round'; x.strokeStyle = '#241405'; x.lineWidth = 2.6; const f = () => { x.beginPath(); x.moveTo(-8, -7); x.lineTo(8, -7); x.lineTo(9.5, -1); x.lineTo(-9.5, -1); x.closePath(); x.rect(-7.5, -1, 1.8, 8); x.rect(5.7, -1, 1.8, 8); x.rect(-7.5, 2.4, 15, 4.6); }; f(); x.stroke(); f(); x.fillStyle = '#ffe9c4'; x.fill();
  x.fillStyle = '#c9452c'; for (const u of [-1, 0, 1]) { x.beginPath(); x.moveTo(u * 5.4 - 1.3, -7); x.lineTo(u * 5.4 + 1.3, -7); x.lineTo(u * 6.4 + 1.5, -1); x.lineTo(u * 6.4 - 1.5, -1); x.closePath(); x.fill(); } x.restore();
}
