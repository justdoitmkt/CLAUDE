'use strict';
// ───────── Formas de choque: la silueta sale del modelo que se ve ─────────
// Muros y muebles derechos siguen siendo cajas exactas (`caj`). Todo lo girado, redondo o irregular es un prisma de
// planta convexa: se corta el modelo en franjas de altura y se toma su contorno. `g` guarda los lados, cinco números
// por lado: esquina (x,z), normal hacia afuera (x,z) y distancia de la recta al origen.
const Forma = {
  // Contorno convexo de una nube [x,z,x,z…], en sentido antihorario y sin esquinas de menos de 1.5 cm
  casco(p) {
    const n = p.length >> 1, o = []; for (let i = 0; i < n; i++) o.push(i); o.sort((a, b) => p[a * 2] - p[b * 2] || p[a * 2 + 1] - p[b * 2 + 1]);
    const cr = (a, b, c) => (p[b * 2] - p[a * 2]) * (p[c * 2 + 1] - p[a * 2 + 1]) - (p[b * 2 + 1] - p[a * 2 + 1]) * (p[c * 2] - p[a * 2]), h = [];
    for (const i of o) { while (h.length > 1 && cr(h[h.length - 2], h[h.length - 1], i) <= 1e-7) h.pop(); h.push(i); }
    const t = h.length + 1; for (let k = n - 2; k >= 0; k--) { const i = o[k]; while (h.length >= t && cr(h[h.length - 2], h[h.length - 1], i) <= 1e-7) h.pop(); h.push(i); } h.pop();
    let L = h.map(i => [p[i * 2], p[i * 2 + 1]]);
    // Se quita la esquina que menos cambia el contorno hasta quedar en 14, o mientras no se note
    while (L.length > 4) { let m = 1e9, q = -1; for (let i = 0; i < L.length; i++) { const a = L[(i + L.length - 1) % L.length], b = L[i], c = L[(i + 1) % L.length], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1e-9, d = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / l; if (d < m) { m = d; q = i; } } if (m > .015 && L.length <= 14) break; L.splice(q, 1); }
    return L;
  },
  lados(L) { const k = L.length, g = new Float32Array(k * 5); for (let i = 0; i < k; i++) { const a = L[i], b = L[(i + 1) % k], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1e-9; g[i * 5] = a[0]; g[i * 5 + 1] = a[1]; g[i * 5 + 2] = dz / l; g[i * 5 + 3] = -dx / l; g[i * 5 + 4] = (a[0] * dz - a[1] * dx) / l; } return g; },
  prisma(L, y0, y1, t = 'cosa', ref = T.HORMIGON) { let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const [x, z] of L) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; } const B = caj(x0, y0, z0, x1, y1, z1, t, ref); if (L.length > 2) B.g = this.lados(L); return B; },
  // Poste, tambo, tronco: contorno de ocho a doce lados
  cil(x, z, r, y0, y1, ref = T.METAL, t = 'cosa') { const n = r > .8 ? 12 : 8, q = r * 1.03, L = []; for (let i = 0; i < n; i++) { const a = (i + .5) / n * TAU; L.push([x + Math.cos(a) * q, z + Math.sin(a) * q]); } return this.prisma(L, y0, y1, t, ref); },
  // Caja girada, con el mismo giro que Malla.cajaG
  giro(x, z, w, d, a, y0, y1, ref = T.HORMIGON, t = 'cosa') { const c = Math.cos(a), s = Math.sin(a), e = w / 2, f = d / 2; if (Math.abs(Math.sin(2 * a)) < .02) { const r = Math.abs(c) < .5, X = r ? f : e, Z = r ? e : f; return caj(x - X, y0, z - Z, x + X, y1, z + Z, t, ref); } return this.prisma(this.casco([[-e, -f], [e, -f], [e, f], [-e, f]].flatMap(([u, v]) => [x + u * c + v * s, z - u * s + v * c])), y0, y1, t, ref); },
  // Triángulo recortado a una caja. Devuelve sus puntos en planta con sus límites, o null
  _a: [], _b: [],
  corta(P, I, i, x0, y0, z0, x1, y1, z1) {
    const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3; let A = this._a, B = this._b, n = 9; A[0] = P[a]; A[1] = P[a + 1]; A[2] = P[a + 2]; A[3] = P[b]; A[4] = P[b + 1]; A[5] = P[b + 2]; A[6] = P[c]; A[7] = P[c + 1]; A[8] = P[c + 2];
    for (let e = 0; e < 3; e++) for (let l = 0; l < 2; l++) {
      const lim = l ? (e === 0 ? x1 : e === 1 ? y1 : z1) : e === 0 ? x0 : e === 1 ? y0 : z0, s = l ? -1 : 1; let m = 0, f = false; for (let k = 0; k < n; k += 3) if ((A[k + e] - lim) * s < 0) { f = true; break; } if (!f) continue;
      for (let k = 0; k < n; k += 3) { const q = (k + 3) % n, u = (A[k + e] - lim) * s, v = (A[q + e] - lim) * s; if (u >= 0) { B[m++] = A[k]; B[m++] = A[k + 1]; B[m++] = A[k + 2]; } if (u < 0 !== v < 0) { const t = u / (u - v); B[m++] = A[k] + (A[q] - A[k]) * t; B[m++] = A[k + 1] + (A[q + 1] - A[k + 1]) * t; B[m++] = A[k + 2] + (A[q + 2] - A[k + 2]) * t; } }
      const w = A; A = B; B = w; n = m; if (!n) return null;
    }
    const o = { p: [], x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z0: 1e9, z1: -1e9 }; for (let k = 0; k < n; k += 3) { const x = A[k], y = A[k + 1], z = A[k + 2]; o.p.push(x, z); if (x < o.x0) o.x0 = x; if (x > o.x1) o.x1 = x; if (y < o.y0) o.y0 = y; if (y > o.y1) o.y1 = y; if (z < o.z0) o.z0 = z; if (z > o.z1) o.z1 = z; } return o;
  },
  // Polígono en planta partido por una recta (eje 0: x, eje 1: z)
  parte(t, e, c, s) { const A = t.p, o = { p: [], x0: 1e9, x1: -1e9, y0: t.y0, y1: t.y1, z0: 1e9, z1: -1e9 }, n = A.length, pon = (x, z) => { o.p.push(x, z); if (x < o.x0) o.x0 = x; if (x > o.x1) o.x1 = x; if (z < o.z0) o.z0 = z; if (z > o.z1) o.z1 = z; }; for (let k = 0; k < n; k += 2) { const q = (k + 2) % n, u = (A[k + e] - c) * s, v = (A[q + e] - c) * s; if (u >= 0) pon(A[k], A[k + 1]); if (u < 0 !== v < 0) { const w = u / (u - v); pon(A[k] + (A[q] - A[k]) * w, A[k + 1] + (A[q + 1] - A[k + 1]) * w); } } return o.p.length ? o : null; },
  area(L) { let a = 0; for (let i = 0; i < L.length; i++) { const p = L[i], q = L[(i + 1) % L.length]; a += p[0] * q[1] - p[1] * q[0]; } return Math.abs(a) / 2; },
  // Una lámina o un tubo muy delgado también es sólido: seis centímetros de grueso
  grueso(L) { let a = 0, b = 0, m = -1; for (let i = 0; i < L.length; i++) for (let j = i + 1; j < L.length; j++) { const d = Math.hypot(L[i][0] - L[j][0], L[i][1] - L[j][1]); if (d > m) { m = d; a = i; b = j; } } if (m < .07) { const [x, z] = L[0]; return [[x - .035, z - .035], [x + .035, z - .035], [x + .035, z + .035], [x - .035, z + .035]]; } const ux = (L[b][0] - L[a][0]) / m, uz = (L[b][1] - L[a][1]) / m; let lo = 1e9, hi = -1e9; for (const p of L) { const v = (p[0] - L[a][0]) * -uz + (p[1] - L[a][1]) * ux; if (v < lo) lo = v; if (v > hi) hi = v; } if (hi - lo >= .06) return L; const c = (lo + hi) / 2, q = (o, v) => [o[0] - uz * (c + v), o[1] + ux * (c + v)]; return [q(L[a], -.03), q(L[b], -.03), q(L[b], .03), q(L[a], .03)]; },
  // De pedazos sueltos a contornos: junta lo que se toca, y si un contorno tapa aire lo parte en dos
  arma(Q, gap, hon, R) {
    const G = []; for (const t of Q) { let g = null; for (let i = G.length - 1; i >= 0; i--) { const c = G[i]; if (t.x0 > c.x1 + gap || t.x1 < c.x0 - gap || t.z0 > c.z1 + gap || t.z1 < c.z0 - gap) continue; if (!g) { g = c; } else { for (const q of c.q) g.q.push(q); G.splice(i, 1); g.x0 = Math.min(g.x0, c.x0); g.x1 = Math.max(g.x1, c.x1); g.z0 = Math.min(g.z0, c.z0); g.z1 = Math.max(g.z1, c.z1); } g.x0 = Math.min(g.x0, t.x0); g.x1 = Math.max(g.x1, t.x1); g.z0 = Math.min(g.z0, t.z0); g.z1 = Math.max(g.z1, t.z1); } if (g) g.q.push(t); else G.push({ q: [t], x0: t.x0, x1: t.x1, z0: t.z0, z1: t.z1 }); }
    // Dos grupos pudieron crecer hasta tocarse
    for (let f = true; f;) { f = false; for (let i = 0; i < G.length && !f; i++) for (let j = i + 1; j < G.length; j++) { const a = G[i], b = G[j]; if (a.x0 > b.x1 + gap || a.x1 < b.x0 - gap || a.z0 > b.z1 + gap || a.z1 < b.z0 - gap) continue; for (const q of b.q) a.q.push(q); a.x0 = Math.min(a.x0, b.x0); a.x1 = Math.max(a.x1, b.x1); a.z0 = Math.min(a.z0, b.z0); a.z1 = Math.max(a.z1, b.z1); G.splice(j, 1); f = true; break; } }
    for (const g of G) {
      const pu = []; let lo = 1e9, hi = -1e9; for (const t of g.q) { for (let k = 0; k < t.p.length; k++) pu.push(t.p[k]); if (t.y0 < lo) lo = t.y0; if (t.y1 > hi) hi = t.y1; } let L = this.casco(pu); const W = g.x1 - g.x0, D = g.z1 - g.z0;
      if (hon < 3 && Math.max(W, D) > .8 && L.length > 2) { const e = W > D ? 0 : 1, c = e ? (g.z0 + g.z1) / 2 : (g.x0 + g.x1) / 2, a = [], b = [], A = []; for (const t of g.q) { const u = this.parte(t, e, c, 1), v = this.parte(t, e, c, -1); if (u) a.push(u); if (v) b.push(v); } if (a.length && b.length) { this.arma(a, gap, hon + 1, A); this.arma(b, gap, hon + 1, A); let m = 0; for (const q of A) m += this.area(q.L); if (m < .86 * this.area(L)) { R.push(...A); continue; } } }
      R.push({ L: this.grueso(L), lo, hi });
    } return R;
  },
  // ── Ajuste: cada caja de un objeto se cambia por el contorno de lo que de verdad se ve dentro de ella ──
  // `mallas`: [malla, desde qué índice]. `cuarto`: los muebles van en una sola franja, para no treparse a los asientos sin querer
  nada: null,
  // Lo recién dibujado en M desde el índice i0 es un objeto propio: sólo cuentan sus triángulos, aunque otra cosa se le encime
  solo(M, i0, col, y, alto = 2.6, ref = T.HORMIGON) {
    if (!col || M.i <= i0) return; const P = M.P, I = M.I; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9, hi = -1e9; for (let i = i0; i < M.i; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3; if (Math.min(P[a + 1], P[b + 1], P[c + 1]) > y + alto) continue; for (const k of [a, b, c]) { const v = P[k], w = P[k + 2], h = P[k + 1]; if (v < x0) x0 = v; if (v > x1) x1 = v; if (w < z0) z0 = w; if (w > z1) z1 = w; if (h > hi) hi = h; } }
    if (x1 < x0) return; const B = caj(x0, y - .4, z0, x1, Math.min(hi, y + alto), z1, 'cosa', ref); B.i0 = i0; B.i1 = M.i; col.push(B);
  },
  // `libre(x,z)`: si se da, lo que se ve y no tiene choque propio también se vuelve sólido (menos plantas, telas, papeles, arena y cables)
  *ajusta(col, mallas, cuarto, libre) {
    const L = [], R = [], m = .12; let gx = 1e9, gz = 1e9, hx = -1e9, hz = -1e9; for (const c of col) if (c.t === 'cosa' && !c.g && !c.ya && c.y1 - c.y0 >= .35) { L.push(c); if (c.i1) continue; gx = Math.min(gx, c.x0 - m); gz = Math.min(gz, c.z0 - m); hx = Math.max(hx, c.x1 + m); hz = Math.max(hz, c.z1 + m); } else R.push(c);
    if (!L.length && !libre) return col; if (libre) for (const c of R) { gx = Math.min(gx, c.x0 - m); gz = Math.min(gz, c.z0 - m); hx = Math.max(hx, c.x1 + m); hz = Math.max(hz, c.z1 + m); } if (hx < gx) { gx = gz = 0; hx = hz = -1; } const W = Math.max(1, Math.floor((hx - gx) / 2) + 1), H = Math.max(1, Math.floor((hz - gz) / 2) + 1), ce = new Array(W * H), T_ = L.map(() => []), se = new Int32Array(L.length).fill(-1);
    L.forEach((c, k) => { if (c.i1) { for (let i = c.i0; i < c.i1; i += 3) T_[k].push(0, i); return; } for (let j = Math.floor((c.z0 - m - gz) / 2), J = Math.floor((c.z1 + m - gz) / 2); j <= J; j++) for (let i = Math.floor((c.x0 - m - gx) / 2), A = Math.floor((c.x1 + m - gx) / 2); i <= A; i++) (ce[i + j * W] || (ce[i + j * W] = [])).push(k); });
    const cu = libre ? new Array(W * H) : null, S = []; if (cu) for (const l of [L, R]) for (const c of l) for (let j = Math.floor((c.z0 - m - gz) / 2), J = Math.floor((c.z1 + m - gz) / 2); j <= J; j++) for (let i = Math.floor((c.x0 - m - gx) / 2), A = Math.floor((c.x1 + m - gx) / 2); i <= A; i++) (cu[i + j * W] || (cu[i + j * W] = [])).push(c);
    const tapado = (x, y, z) => { const l = x < gx || x > hx || z < gz || z > hz ? null : cu[Math.floor((x - gx) / 2) + Math.floor((z - gz) / 2) * W]; if (l) for (const c of l) if (x > c.x0 - m && x < c.x1 + m && z > c.z0 - m && z < c.z1 + m && y > c.y0 - .2 && y < c.y1 + .1) return true; return false; };
    let nt = 0; for (let q = 0; q < mallas.length; q++) {
      const [M, i0] = mallas[q], P = M.P, I = M.I, bl = M.bl, K = M.K; let ib_ = 0; for (let i = i0; i < M.i; i += 3) {
        if (++nt % 3000 === 0) yield; const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ax = P[a], bx = P[b], cx = P[c], az = P[a + 2], bz = P[b + 2], cz = P[c + 2], x0 = Math.min(ax, bx, cx), x1 = Math.max(ax, bx, cx), z0 = Math.min(az, bz, cz), z1 = Math.max(az, bz, cz);
        if (libre) {
          const k = K[I[i] * 4]; while (ib_ < bl.length && bl[ib_ + 1] <= i) ib_ += 2; if (!(ib_ < bl.length && bl[ib_] <= i) && k !== T.LONA && k !== T.PAPEL && k !== T.ARENA && k !== T.TIERRA) { const yb = Math.max(P[a + 1], P[b + 1], P[c + 1]), x = (ax + bx + cx) / 3, z = (az + bz + cz) / 3, su = suelo(x, z); if (yb > su + .3) { const ya = Math.min(P[a + 1], P[b + 1], P[c + 1]); if (ya < su + 1.7 && !tapado(x, lim(su + 1, ya, yb), z) && libre(x, z)) { const ux = bx - ax, uy = P[b + 1] - P[a + 1], uz = bz - az, vx = cx - ax, vy = P[c + 1] - P[a + 1], vz = cz - az; S.push({ x0, x1, z0, z1, y0: ya, y1: yb, q, i, a: Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) / 2 }); } } }
        }
        if (x1 < gx || x0 > hx || z1 < gz || z0 > hz) continue;
        const ia = Math.max(0, Math.floor((x0 - gx) / 2)), ib = Math.min(W - 1, Math.floor((x1 - gx) / 2)), ja = Math.max(0, Math.floor((z0 - gz) / 2)), jb = Math.min(H - 1, Math.floor((z1 - gz) / 2)); let y0 = 1, y1 = 0;
        for (let j = ja; j <= jb; j++) for (let e = ia; e <= ib; e++) { const l = ce[e + j * W]; if (!l) continue; if (y0 > y1) { y0 = Math.min(P[a + 1], P[b + 1], P[c + 1]); y1 = Math.max(P[a + 1], P[b + 1], P[c + 1]); } for (const k of l) { if (se[k] === nt) continue; const B = L[k]; if (x1 < B.x0 - m || x0 > B.x1 + m || z1 < B.z0 - m || z0 > B.z1 + m || y1 < B.y0 || y0 > B.y1) continue; se[k] = nt; T_[k].push(q, i); } }
      }
    }
    yield; for (let k = 0; k < L.length; k++) { this.viste(L[k], T_[k], mallas, cuarto, R); if (k % 4 === 3) yield; }
    if (S.length) { // grupos de lo que se toca: cada uno es un objeto
      yield; const G = this.grupos(S, .1); yield; for (const g of G) { let a = 0, y0 = 1e9, y1 = -1e9; const t = []; for (const s of g.q) { a += s.a; y0 = Math.min(y0, s.y0); y1 = Math.max(y1, s.y1); t.push(s.q, s.i); } if (a < .14 || Math.max(g.x1 - g.x0, g.z1 - g.z0) > 40) continue; const su = suelo((g.x0 + g.x1) / 2, (g.z0 + g.z1) / 2); this.viste(Object.assign(caj(g.x0, y0 < su + .5 ? su - .2 : y0, g.z0, g.x1, Math.min(y1, su + 3), g.z1, 'cosa', T.METAL), { au: 1 }), t, mallas, 0, R); if (t.length > 200) yield; }
    }
    return R;
  },
  // Junta cajas que se tocan en planta. Devuelve grupos con sus límites y sus miembros
  grupos(Q, gap) {
    const n = Q.length, p = new Int32Array(n).map((_, i) => i), f = i => { while (p[i] !== i) i = p[i] = p[p[i]]; return i; }, o = Array.from({ length: n }, (_, i) => i).sort((a, b) => Q[a].x0 - Q[b].x0), ac = [];
    for (const i of o) { const t = Q[i]; let w = 0; for (const j of ac) { const u = Q[j]; if (u.x1 + gap < t.x0) continue; ac[w++] = j; if (t.z0 <= u.z1 + gap && t.z1 >= u.z0 - gap && t.y0 <= u.y1 + gap && t.y1 >= u.y0 - gap) p[f(i)] = f(j); } ac.length = w; ac.push(i); }
    const G = new Map(); for (let i = 0; i < n; i++) { const r = f(i), t = Q[i]; let g = G.get(r); if (!g) G.set(r, g = { q: [], x0: 1e9, x1: -1e9, z0: 1e9, z1: -1e9 }); g.q.push(t); g.x0 = Math.min(g.x0, t.x0); g.x1 = Math.max(g.x1, t.x1); g.z0 = Math.min(g.z0, t.z0); g.z1 = Math.max(g.z1, t.z1); } return [...G.values()];
  },
  viste(B, t, mallas, cuarto, R) {
    const m = .12, su = cuarto ? B.y0 : suelo((B.x0 + B.x1) / 2, (B.z0 + B.z1) / 2), base = B.y0 > su + .5 ? B.y0 - .02 : Math.max(B.y0, su) + (cuarto ? .06 : .12); if (base > B.y1 - .1) { R.push(B); return; }
    const al = B.y1 - base, co = [base], S = []; if (!cuarto) for (let h = .42; h < 2.2 && h < al - .2; h += .42) co.push(base + h); co.push(B.y1);
    // Lo que sigue más allá del margen (la pared de atrás, el piso) no es parte del mueble: sólo cuenta lo que entra en su caja
    const ho = new Float32Array(t.length >> 1); for (let i = 0; i < t.length; i += 2) { const { P, I } = mallas[t[i]][0], o = t[i + 1]; let s = m; for (let j = 0; j < 3; j++) { const v = I[o + j] * 3; if (P[v] < B.x0 - m || P[v] > B.x1 + m || P[v + 2] < B.z0 - m || P[v + 2] > B.z1 + m) { s = -.002; break; } } ho[i >> 1] = s; }
    for (let k = 0; k + 1 < co.length; k++) {
      const Q = []; for (let i = 0; i < t.length; i += 2) { const M = mallas[t[i]][0], g = ho[i >> 1], q = this.corta(M.P, M.I, t[i + 1], B.x0 - g, co[k], B.z0 - g, B.x1 + g, co[k + 1], B.z1 + g); if (q) Q.push(q); } if (!Q.length) continue;
      for (const q of this.arma(Q, .28, 0, [])) { const y0 = k === 0 && q.lo < base + .3 ? B.y0 : q.lo - .02, y1 = k === co.length - 2 && q.hi > B.y1 - .12 ? B.y1 : q.hi; q.y0 = y0; q.y1 = y1; q.a = this.area(q.L);
        // La misma columna en dos franjas es una sola pieza
        const p = S.find(p => Math.abs(p.y1 - q.lo) < .12 && Math.abs(p.a - q.a) < .12 * Math.max(p.a, .02) + .01 && p.L.every(u => q.L.some(v => Math.hypot(u[0] - v[0], u[1] - v[1]) < .2))); if (p) { p.L = this.casco([...p.L, ...q.L].flat()); p.a = this.area(p.L); p.y1 = y1; } else S.push(q); }
    }
    if (!S.length) { if (this.nada) this.nada.push(B); return; }
    S.forEach((q, k) => { const C = this.prisma(q.L, q.y0, q.y1, B.t, B.ref); if (q.a > .97 * (C.x1 - C.x0) * (C.z1 - C.z0)) C.g = null; C.ya = 1; if (B.au) C.au = 1; if (B.sil) C.sil = 1; if (k) R.push(C); else R.push(Object.assign(B, C)); });
  },
  // ── Modelos repetidos: el contorno se calcula una vez y luego sólo se gira ──
  // Cada región: alturas y, si hace falta, ancho y largo. Así la batea de la camioneta queda hueca y los espejos no hacen pared
  mod: {}, CORTES: {
    sedan: [[.22, .48], [.48, .8], [.8, 1.14], [1.14, 1.38], [1.38, 1.72]],
    camioneta: [[.22, .48], [.48, .74], [.74, 1.3, -9, -.9, -9, -.02], [.74, 1.3, .9, 9, -9, -.02], [.74, 1.3, -9, 9, -.02, 9], [1.3, 1.52, -1.02, .98], [1.52, 1.9, -1.02, .98]],
    vocho: [[.2, .62], [.62, .92], [.92, 1.2], [1.2, 1.66]],
    saguaro: [[.05, 1.5], [1.5, 1.85], [1.85, 2.3], [2.3, 3.3], [3.3, 4.5]], bomba: [[0, 2]]
  },
  modelo(n) {
    const v = this.mod[n]; if (v) return v; const g = Modelos.t[n].g, P = g.attributes.position.array, I = g.index ? g.index.array : Uint32Array.from({ length: P.length / 3 }, (_, i) => i), R = [];
    for (const [ya, yb, xa = -99, xb = 99, za = -99, zb = 99] of this.CORTES[n]) { const q = [], Q = []; let hi = -1e9; for (let i = 0; i < I.length; i += 3) { const t = this.corta(P, I, i, xa, ya, za, xb, yb, zb); if (t) { Q.push(t); for (let k = 0; k < t.p.length; k++) q.push(t.p[k]); if (t.y1 > hi) hi = t.y1; } } if (n === 'saguaro') { for (const t of this.arma(Q, .02, 0, [])) R.push({ L: t.L, lo: ya < .3 ? 0 : ya, hi: t.hi }); } else if (q.length > 5) R.push({ L: this.casco(q), lo: ya < .3 ? 0 : ya, hi }); } return this.mod[n] = R;
  },
  // `rx`: cabeceo. En una cuesta el modelo se corta en tres tramos y cada uno sube o baja con el camino
  pon(col, n, x, y, z, a, s = 1, ref = T.METAL, rx = 0) {
    const c = Math.cos(a), e = Math.sin(a), R = this.modelo(n), mete = (L, lo, hi, d) => { if (L.length > 2) col.push(this.prisma(L.map(([u, v]) => [x + (u * c + v * e) * s, z + (v * c - u * e) * s]), y + (lo ? lo * s + d : Math.min(0, d) - .4), y + hi * s + d, 'cosa', ref)); };
    for (const q of R) { if (Math.abs(rx) < .05) { mete(q.L, q.lo, q.hi, 0); continue; } const t = { p: q.L.flat(), y0: 0, y1: 0 }; for (const [za, zb] of [[-9, -.85], [-.85, .85], [.85, 9]]) { const u = this.parte(t, 1, za, 1), v = u && this.parte(u, 1, zb, -1); if (v && v.p.length > 5) mete(this.casco(v.p), q.lo, q.hi, -Math.sin(rx) * (v.z0 + v.z1) / 2); } }
  },

  // ── Pruebas en planta ──
  // ¿El rectángulo toca de verdad el contorno? (ya se sabe que las cajas envolventes se tocan)
  toca(B, x0, z0, x1, z1) { const g = B.g; for (let i = 0; i < g.length; i += 5) { const nx = g[i + 2], nz = g[i + 3]; if ((nx > 0 ? x0 : x1) * nx + (nz > 0 ? z0 : z1) * nz >= g[i + 4]) return false; } return true; },
  // Círculo contra contorno: cuánto entra y hacia dónde sale. Deja el resultado en `s`
  s: { d: 0, x: 0, z: 0 },
  circulo(B, x, z, r) {
    const g = B.g, k = g.length; let m = -1e9, q = 0; for (let i = 0; i < k; i += 5) { const d = x * g[i + 2] + z * g[i + 3] - g[i + 4]; if (d >= r) return false; if (d > m) { m = d; q = i; } }
    const s = this.s; if (m > 0) { // afuera: lo más cercano puede ser una esquina
      const j = (q + 5) % k, ax = g[q], az = g[q + 1], bx = g[j], bz = g[j + 1], dx = bx - ax, dz = bz - az, l = dx * dx + dz * dz, t = ((x - ax) * dx + (z - az) * dz) / l; if (t < 0 || t > 1) { const ex = x - (t < 0 ? ax : bx), ez = z - (t < 0 ? az : bz), e = Math.hypot(ex, ez); if (e >= r) return false; if (e > 1e-6) { s.d = r - e; s.x = ex / e; s.z = ez / e; return true; } } }
    s.d = r - m; s.x = g[q + 2]; s.z = g[q + 3]; return true;
  },
  _c: new Float32Array(20),
  // Los lados de una caja recta, para compararla con un contorno
  caja(B) { const g = this._c; g[0] = B.x0; g[1] = B.z0; g[2] = 0; g[3] = -1; g[4] = -B.z0; g[5] = B.x1; g[6] = B.z0; g[7] = 1; g[8] = 0; g[9] = B.x1; g[10] = B.x1; g[11] = B.z1; g[12] = 0; g[13] = 1; g[14] = B.z1; g[15] = B.x0; g[16] = B.z1; g[17] = -1; g[18] = 0; g[19] = -B.x0; return g; },
  // Contorno A (móvil) contra B: salida más corta para A, en `s`
  separa(a, B) {
    const b = B.g || this.caja(B); let m = -1e9, mx = 0, mz = 0;
    for (let v = 0; v < 2; v++) { const e = v ? a : b, f = v ? b : a; for (let i = 0; i < e.length; i += 5) { const nx = e[i + 2], nz = e[i + 3]; let q = 1e9; for (let j = 0; j < f.length; j += 5) { const d = f[j] * nx + f[j + 1] * nz; if (d < q) q = d; } q -= e[i + 4]; if (q >= 0) return false; if (q > m) { m = q; mx = v ? -nx : nx; mz = v ? -nz : nz; } } }
    const s = this.s; s.d = -m; s.x = mx; s.z = mz; return true;
  },
  // Rayo contra prisma: distancia de entrada entre n0 y n1, o -1. Deja la normal en `s` (d = vertical)
  rayo(B, ox, oy, oz, dx, dy, dz) {
    let a = 0, b = 1e9; const s = this.s, g = B.g; s.d = s.x = s.z = 0; if (Math.abs(dy) < 1e-9) { if (oy < B.y0 || oy > B.y1) return -1; } else { let u = (B.y0 - oy) / dy, v = (B.y1 - oy) / dy; if (u > v) { const w = u; u = v; v = w; } if (u > a) { a = u; s.d = dy > 0 ? -1 : 1; } b = v; }
    for (let i = 0; i < g.length; i += 5) { const nx = g[i + 2], nz = g[i + 3], den = dx * nx + dz * nz, q = g[i + 4] - ox * nx - oz * nz; if (Math.abs(den) < 1e-9) { if (q < 0) return -1; continue; } const t = q / den; if (den < 0) { if (t > a) { a = t; s.d = 0; s.x = nx; s.z = nz; } } else if (t < b) b = t; if (a > b) return -1; }
    return a > 0 ? a : -1;
  }
};

// ───────── Lo que aparece y desaparece: objetos de misión, enseres y coches estacionados ─────────
// Su contorno sale de las mismas piezas con que se dibujan, y se va junto con ellos: nunca queda un choque sin objeto
const Solidos = {
  m: new Map(), t: 0, wp: new WeakMap(), vq: null, vf: null,
  limpiar() { this.m.clear(); this.t = 0; this.vq = null; },
  // Dibuja una vez a una libreta en lugar de a la pantalla, para saber qué ocupa
  graba(f) {
    const Q = [], o = G.cajas.pon, ho = Vis.luz; G.cajas.pon = (x, y, z, w, h, d, ry = 0, k, r, g, b, e, rx = 0, rz = 0) => {
      const E = this._e || (this._e = new THREE.Euler(0, 0, 0, 'YXZ')), M = this._m || (this._m = new THREE.Matrix4()), v = this._v || (this._v = new THREE.Vector3()); M.makeRotationFromEuler(E.set(rx, ry, rz)); const t = { p: [], x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z0: 1e9, z1: -1e9 };
      for (const a of [-.5, .5]) for (const c of [-.5, .5]) for (const i of [-.5, .5]) { v.set(a * w, c * h, i * d).applyMatrix4(M); const X = x + v.x, Y = y + v.y, Z = z + v.z; t.p.push(X, Z); if (X < t.x0) t.x0 = X; if (X > t.x1) t.x1 = X; if (Y < t.y0) t.y0 = Y; if (Y > t.y1) t.y1 = Y; if (Z < t.z0) t.z0 = Z; if (Z > t.z1) t.z1 = Z; } t.p = Forma.casco(t.p).flat(); Q.push(t);
    }; try { f(); } finally { G.cajas.pon = o; Vis.luz = ho; } return Q;
  },
  formas(q) {
    const C = []; if (q.mod) { Forma.pon(C, q.mod, q.bx, q.by, q.bz, q.rot); return C; } const y = q.by, Q = this.graba(q.dib || (() => q.veg ? Enser(q) : Vis.utileria(q))).filter(t => t.y1 > y + .1 && t.y0 < y + 2.2); if (!Q.length) return C;
    for (const s of Forma.arma(Q, .22, 0, [])) { if (s.hi < y + .35) continue; const B = Forma.prisma(s.L, s.lo < y + .5 ? y - .05 : s.lo, s.hi, 'cosa', q.capa ?? T.TABLA); C.push(B); } return C;
  },
  // Lo vuelve sólido en la rejilla de su cuarto o de su calle
  pon(q, rej) { const v = this.m.get(q); if (v) { if (v.rej === rej) return v.c; for (const c of v.c) c.off = true; } const c = this.formas(q); if (!c.length && Math.hypot(q.bx - P.x, q.bz - P.z) > 58) return c; for (const b of c) rej.mete(b); this.m.set(q, { rej, c }); return c; },
  quita(q) { const v = this.m.get(q); if (v) { for (const c of v.c) c.off = true; this.m.delete(q); } },
  rej(q) { if (q.ed) { const p = Sec.pisos.get(q.ed.id + ':' + q.f); return p && p.rej; } const s = Sec.en(q.bx, q.bz); return s && !s.n ? s.rej : null; },
  paso(dt) {
    if ((this.t -= dt) > 0) return; this.t = .25; const vi = this._s || (this._s = new Set()); vi.clear();
    const ve = q => { if (q.solido === 0 || Math.hypot(q.bx - P.x, q.bz - P.z) > 56) { if (this.m.has(q)) vi.add(q); return; } const r = this.rej(q); if (r) { this.pon(q, r); vi.add(q); } };
    for (const q of Mision.props) ve(q); for (const q of Vec.props) { q.veg = 1; ve(q); } for (const o of mod.puestos || []) if (Math.hypot(o.x - P.x, o.z - P.z) < 56) { let q = this.wp.get(o); if (!q || q.bx !== o.x || q.bz !== o.z) this.wp.set(o, q = { bx: o.x, by: o.y, bz: o.z, rot: o.a || 0, capa: T.LONA, dib: () => Vis.puesto(o) }); const pi = Sec.edificio(o.x, o.z); if (pi) { const f = Math.floor((o.y - pi.y + .6) / pi.H), p = Sec.pisos.get(pi.id + ':' + f); if (p) { this.pon(q, p.rej); vi.add(q); } } else ve(q); }
    const B = Mundo.barda, f = B && Villa.sec && Villa.fase(); if (f) { if (this.vf !== f) { this.vf = f; if (this.vq) this.quita(this.vq); this.vq = null; } if (!this.vq) { const y = Villa.y(); this.vq = { bx: B.x, by: y, bz: B.z, rot: 0, dib: () => Villa.fijos((u, h, v, w, H, D, k, co, e = 0, rx = 0, rz = 0, ry = 0) => { const q = Villa.p(u, v); G.cajas.pon(q.x, y + h, q.z, w, H, D, Villa.ang(0, -1) + Math.PI + ry, k, 1, 1, 1, e, rx, rz); }, f) }; } const r = this.rej(this.vq); if (r) { this.pon(this.vq, r); vi.add(this.vq); } }
    for (const q of this.m.keys()) if (!vi.has(q)) this.quita(q);
  },
  // El Vocho estacionado: el mismo contorno con el que maneja
  auto(o, x, y, z, a, rx, rej) { const C = []; Forma.pon(C, 'vocho', x, y, z, a, 1, T.METAL, rx); for (const c of C) rej.mete(c); return C; }
};
