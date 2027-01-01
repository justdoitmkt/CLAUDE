'use strict';
// ───────── Utilidades: azar determinista, ruido, matemáticas ─────────
const TAU = Math.PI * 2;
const lim = (v, a, b) => v < a ? a : v > b ? b : v;
const mez = (a, b, t) => a + (b - a) * t;
const suave = (a, b, v) => { const t = lim((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const difAng = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
const $ = id => document.getElementById(id);

// Hash entero 2D + sal → [0, 2^32)
function hash(x, y, s) {
  let h = (x | 0) * 374761393 + (y | 0) * 668265263 + (s | 0) * 2147483647 | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177); h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13;
  return h >>> 0;
}
const h01 = (x, y, s) => hash(x, y, s) / 4294967296;

// Generador reproducible (mulberry32) con ayudantes
function Azar(sem) {
  let a = sem >>> 0;
  const r = () => {
    a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
  r.ent = (lo, hi) => lo + Math.floor(r() * (hi - lo + 1));
  r.ran = (lo, hi) => lo + r() * (hi - lo);
  r.si = p => r() < p;
  r.de = arr => arr[Math.floor(r() * arr.length)];
  r.peso = tabla => { // [[valor, peso], …]
    let t = 0; for (const e of tabla) t += e[1];
    let k = r() * t; for (const e of tabla) { k -= e[1]; if (k <= 0) return e[0]; }
    return tabla[tabla.length - 1][0];
  };
  return r;
}
const suerte = Azar((Date.now() ^ (Math.random() * 1e9)) >>> 0); // azar no determinista (combate, efectos)

let SEMILLA = 1955;
// Ruido de valor 2D suavizado
function ruido(x, z, s) {
  const xi = Math.floor(x), zi = Math.floor(z);
  let fx = x - xi, fz = z - zi;
  fx = fx * fx * fx * (fx * (fx * 6 - 15) + 10); fz = fz * fz * fz * (fz * (fz * 6 - 15) + 10);
  const k = SEMILLA + s * 7919;
  const a = h01(xi, zi, k), b = h01(xi + 1, zi, k), c = h01(xi, zi + 1, k), d = h01(xi + 1, zi + 1, k);
  return (a + (b - a) * fx) * (1 - fz) + (c + (d - c) * fx) * fz;
}
const ruidoF = (x, z, s) => ruido(x, z, s) * .55 + ruido(x * 2.1, z * 2.1, s + 1) * .3 + ruido(x * 4.3, z * 4.3, s + 2) * .15;

// ───────── Recursos: archivo suelto (fetch) o incrustado (EMBED, versión de un solo archivo) ─────────
async function recurso(nombre) {
  if (window.EMBED && EMBED[nombre]) {
    const b = atob(EMBED[nombre]), u = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
    return u.buffer;
  }
  // Con señal floja: cuenta lo que baja, corta si se atora 25 s y vuelve a pedirlo. Ya instalado, lo entrega el teléfono de un jalón
  const casa = 'serviceWorker' in navigator && navigator.serviceWorker.controller; if (!casa) Arr.red = 1;
  for (let i = 0; ; i++) {
    let z = 0, tt = 0; const ac = new AbortController(), pulso = () => { clearTimeout(tt); tt = setTimeout(() => ac.abort(), 25000); };
    try {
      pulso(); const r = await fetch('datos/' + nombre, { signal: ac.signal }); if (!r.ok) throw Object.assign(new Error('No se pudo cargar ' + nombre + ' (' + r.status + ')'), { st: r.status });
      if (casa || !r.body || !r.body.getReader) return await r.arrayBuffer();
      const q = r.body.getReader(), L = []; for (; ;) { const { done, value } = await q.read(); if (done) break; pulso(); L.push(value); z += value.length; Arr.bytes(value.length); }
      const u = new Uint8Array(z); let o = 0; for (const t of L) { u.set(t, o); o += t.length; } return u.buffer;
    } catch (e) {
      Arr.bytes(-z); if (e.st === 404 || i >= 5) throw e; if (!Arr.ya) Arr.corte();
      await new Promise(ok => { const t = setTimeout(ok, navigator.onLine === false ? 15000 : 900 * (i + 1)); addEventListener('online', () => { clearTimeout(t); ok(); }, { once: true }); });
    } finally { clearTimeout(tt); }
  }
}
function aImagen(buf, tipo) {
  return new Promise((ok, mal) => {
    const u = URL.createObjectURL(new Blob([buf], { type: tipo })), i = new Image();
    i.onload = () => { ok(i); setTimeout(() => URL.revokeObjectURL(u), 4000); };
    i.onerror = () => mal(new Error('Imagen dañada')); i.src = u;
  });
}

// ───────── Capas de textura (orden de datos/texturas.jpg + capas dibujadas) ─────────
const T = {
  ARENA: 0, TIERRA: 1, ASFALTO: 2, CONCRETO: 3, TURQUESA: 4, LADRILLO: 5, YESO: 6, LAMINA: 7,
  DUELA: 8, AJEDREZ: 9, ALFOMBRA: 10, AZULEJO: 11, TAPIZ: 12, HORMIGON: 13, PANEL: 14, ACERO: 15,
  ROCA: 16, TEJA: 17, AZOTEA: 18, TABLA: 19, COLCHON: 20, METAL: 21, CUERO: 22, LONA: 23,
  FACHADA: 24, PUERTA: 25, PUERTAM: 26, ANAQUEL: 27, BLANCO: 28, CARRETERA: 29, ROT1: 30, ROT2: 31, ROT3: 32, PAPEL: 33, SENA: 34,
  // datos/muros.jpg: materiales de fachada y rótulos propios
  ESTUCO: 35, ADOBE: 36, ESTUV: 37, LADPIN: 38, LADAMA: 39, BLOCK: 40, CANTERA: 41, SIDING: 42, LOSETA: 43, PANELC: 44, CANAL: 45, TEJAG: 46, CELOSIA: 47, CORTINA: 48, VENTANAS: 49, LARGA: 50,
  ROTA: 51, ROTV: 59, ROTQ: 62, MURAL: 65
};
const N_CAPAS = 67;
const ROTULOS = ['ABARROTES', 'FARMACIA', 'CANTINA', 'ARMERÍA', 'BANCO', 'HOSPITAL', 'POLICÍA', 'GASOLINA',
  'MOTEL', 'HOTEL OCASO', 'TALLER', 'OFICINAS', 'BODEGA 13', 'LONCHERÍA', 'BARBERÍA', 'CASINO',
  'RADIO XESAL', 'MERCADO', 'CINE LUX', 'TELÉGRAFOS', 'MINA 7', 'DEPTOS.', 'ESCUELA', 'CUARTEL'];
