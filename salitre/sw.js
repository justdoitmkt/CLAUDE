// Guarda todo el juego en el teléfono para jugar sin internet. Este archivo se genera con: node version.mjs
const V = "8e6e7ddf8c1f", F = [
  ["index.html",22435,"88b1adc5e2"],
  ["manifest.webmanifest",649,"50d54cfdf3"],
  ["lib/rye.woff2",41416,"00de26ff9e"],
  ["lib/share.woff2",13500,"41e6b9f297"],
  ["lib/three.min.js",669884,"170c6789f4"],
  ["js/00-base.js",3920,"f227849912"],
  ["js/10-mundo.js",12996,"b1972dec91"],
  ["js/20-grafica.js",39153,"03c9177cbd"],
  ["js/21-imagen.js",12481,"3a61af226f"],
  ["js/22-hierba.js",9257,"4d86d22c10"],
  ["js/25-modelos.js",1877,"1d916d4744"],
  ["js/30-edificios.js",50814,"d2c00056e7"],
  ["js/40-sectores.js",49750,"935cd7c635"],
  ["js/50-objetos.js",19308,"5638b9c00c"],
  ["js/55-audio.js",17226,"991a0f4601"],
  ["js/59-cerebro.js",9570,"2b9d5747d4"],
  ["js/60-enemigos.js",95597,"c75efa5e0b"],
  ["js/62-manos.js",63633,"520207c1f2"],
  ["js/65-jugador.js",32929,"abe3de1831"],
  ["js/70-mecanicas.js",33989,"6846a32911"],
  ["js/71-piezas.js",42112,"bb665239bb"],
  ["js/72-historia.js",49724,"306db91f8a"],
  ["js/75-interfaz.js",49713,"37f175c4b2"],
  ["js/80-juego.js",64782,"b9a49499b9"],
  ["iconos/180.png",21665,"92b3e2e4d2"],
  ["iconos/192.png",23410,"4487f9b5f3"],
  ["iconos/512.png",100881,"5a6188c392"],
  ["datos/m_ambiente.mp3",480697,"6e14c363f6"],
  ["datos/m_ciudad.mp3",884655,"298c60a501"],
  ["datos/m_combate.mp3",450919,"ef74fbf646"],
  ["datos/m_combate2.mp3",798138,"57b373aec7"],
  ["datos/m_jefe.mp3",838575,"3fe3764e43"],
  ["datos/m_menu.mp3",807855,"24ba00d463"],
  ["datos/m_noche.mp3",942334,"ca52c220df"],
  ["datos/manos.bin",165558,"91147c7b11"],
  ["datos/modelos.bin",5985788,"95f3ec7e1f"],
  ["datos/portada.jpg",106242,"c553d158a7"],
  ["datos/r_bolero.mp3",979114,"4f90c5b450"],
  ["datos/r_doowop.mp3",968665,"d421319352"],
  ["datos/r_norteno.mp3",898135,"922ef03d18"],
  ["datos/r_swing.mp3",890298,"f767f95eb7"],
  ["datos/relieve.jpg",1601507,"2ab19aa22d"],
  ["datos/sonidos.bin",8454570,"ce9d4ddeba"],
  ["datos/texturas.jpg",1859809,"a700b19205"]
];
const N = 'salitre-archivos', T = F.reduce((a, f) => a + f[1], 0), url = f => new URL(f[0], self.registration.scope).href, llave = f => url(f) + '?h=' + f[2];
let n = 0, listo = false;
const avisa = async () => { for (const c of await self.clients.matchAll({ includeUncontrolled: true })) c.postMessage({ k: 'red', n: listo ? T : Math.min(n, T - 1), t: T }); };
const trae = async f => { for (let i = 0; ; i++) { try { const r = await fetch(url(f), { cache: i ? 'reload' : 'no-cache' }); if (!r.ok || (/text\/html/.test(r.headers.get('content-type')) && !/\.html$/.test(f[0]))) throw new Error(f[0] + ' ' + r.status); return r.redirected ? new Response(await r.blob(), { headers: { 'content-type': r.headers.get('content-type') || '' } }) : r; /* Safari no abre páginas guardadas que vengan de una redirección */ } catch (e) { if (i > 3) throw e; await new Promise(s => setTimeout(s, 900 * (i + 1))); } } };
// Sólo descarga lo que cambió: cada archivo se guarda con su huella
self.addEventListener('install', e => e.waitUntil((async () => {
  const c = await caches.open(N), cola = F.slice(); n = 0;
  const obrero = async () => { while (cola.length) { const f = cola.shift(), k = llave(f); if (!await c.match(k)) await c.put(k, await trae(f)); n += f[1]; await avisa(); } };
  await Promise.all([obrero(), obrero(), obrero()]); listo = true; await avisa(); await self.skipWaiting();
})()));
self.addEventListener('activate', e => e.waitUntil((async () => { const c = await caches.open(N), si = new Set(F.map(llave)); for (const r of await c.keys()) if (!si.has(r.url)) await c.delete(r); listo = true; await self.clients.claim(); await avisa(); })()));
self.addEventListener('message', e => { if (e.data === 'estado') e.waitUntil((async () => { const c = await caches.open(N); listo = (await Promise.all(F.map(f => c.match(llave(f))))).every(Boolean); await avisa(); })()); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return; const u = new URL(e.request.url); u.search = u.hash = ''; let q = u.href; if (q === self.registration.scope) q += 'index.html'; const f = F.find(f => url(f) === q); if (!f) return;
  e.respondWith((async () => { const c = await caches.open(N); return await c.match(llave(f)) || fetch(e.request); })());
});
