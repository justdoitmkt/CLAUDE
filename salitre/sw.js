// Guarda todo el juego en el teléfono para jugar sin internet. Este archivo se genera con: node version.mjs
const V = "6f16096ff6ce", NV = 24, F = [
  ["index.html",26506,"180e8f9cfc"],
  ["manifest.webmanifest",649,"50d54cfdf3"],
  ["lib/rye.woff2",41416,"00de26ff9e"],
  ["lib/share.woff2",13500,"41e6b9f297"],
  ["lib/three.min.js",669884,"170c6789f4"],
  ["js/00-base.js",3920,"f227849912"],
  ["js/01-version.js",121,"d245273492"],
  ["js/02-creditos.js",8883,"8aae1a35c5"],
  ["js/10-mundo.js",15065,"3f72c09795"],
  ["js/20-grafica.js",40328,"5dc989bed4"],
  ["js/21-imagen.js",12481,"3a61af226f"],
  ["js/22-hierba.js",9257,"4d86d22c10"],
  ["js/25-modelos.js",1856,"39119267cf"],
  ["js/26-armeria.js",6652,"fd4dcf213c"],
  ["js/30-edificios.js",60158,"1cc78bbba7"],
  ["js/40-sectores.js",52115,"04b2d34a17"],
  ["js/50-objetos.js",19308,"5638b9c00c"],
  ["js/55-audio.js",22966,"bb95ecbc30"],
  ["js/58-companero.js",40329,"382f279ada"],
  ["js/59-cerebro.js",9518,"ca77d0e778"],
  ["js/60-enemigos.js",105511,"9f3df35516"],
  ["js/61-gore.js",45782,"67a4c364e3"],
  ["js/61-sangre.js",21310,"f4e2ce8551"],
  ["js/62-manos.js",58903,"89142285d2"],
  ["js/63-gestos.js",18152,"650457b858"],
  ["js/65-jugador.js",37611,"8289222883"],
  ["js/70-mecanicas.js",33629,"112a3fc993"],
  ["js/71-piezas.js",41872,"a538fc22e0"],
  ["js/72-historia.js",49839,"cdf216a032"],
  ["js/73-dichos.js",31302,"2cfbd69a63"],
  ["js/75-interfaz.js",48504,"cf02e42331"],
  ["js/76-tienda.js",11577,"c497fb443d"],
  ["js/77-cajuela.js",9141,"b7f26ef780"],
  ["js/78-tirados.js",29753,"e2814dade4"],
  ["js/79-restos.js",6787,"bd28bedf5a"],
  ["js/80-juego.js",69810,"c2c5ea3e15"],
  ["js/81-nueva.js",3738,"2a6146994f"],
  ["js/83-red.js",9112,"2f097a0a14"],
  ["js/84-equipo.js",27733,"8641f75e3e"],
  ["js/85-rivales.js",26696,"61e879da34"],
  ["js/86-campana.js",9892,"aaf3565022"],
  ["js/87-sala.js",13824,"9a04f48990"],
  ["iconos/180.png",21665,"92b3e2e4d2"],
  ["iconos/192.png",23410,"4487f9b5f3"],
  ["iconos/512.png",100881,"5a6188c392"],
  ["datos/armas.bin",8021282,"001d3565de"],
  ["datos/companero.bin",1145871,"3dfb6cfe65"],
  ["datos/disparos.bin",5012591,"f009922e57"],
  ["datos/gestos.bin",241040,"c6e1ed720f"],
  ["datos/m_ambiente.mp3",480697,"6e14c363f6"],
  ["datos/m_ciudad.mp3",884655,"298c60a501"],
  ["datos/m_combate.mp3",450919,"ef74fbf646"],
  ["datos/m_combate2.mp3",798138,"57b373aec7"],
  ["datos/m_jefe.mp3",838575,"3fe3764e43"],
  ["datos/m_menu.mp3",807855,"24ba00d463"],
  ["datos/m_noche.mp3",942334,"ca52c220df"],
  ["datos/manos.bin",367478,"816420bf7a"],
  ["datos/mira.bin",317052,"20e7b9259a"],
  ["datos/modelos.bin",3365521,"addd615b28"],
  ["datos/portada.jpg",106242,"c553d158a7"],
  ["datos/r_bolero.mp3",979114,"4f90c5b450"],
  ["datos/r_doowop.mp3",968665,"d421319352"],
  ["datos/r_norteno.mp3",898135,"922ef03d18"],
  ["datos/r_swing.mp3",890298,"f767f95eb7"],
  ["datos/relieve.jpg",1601507,"2ab19aa22d"],
  ["datos/sonidos.bin",8650799,"8e0f3c7b0f"],
  ["datos/texturas.jpg",1859809,"a700b19205"],
  ["datos/voces.bin",6484167,"316aea2729"]
];
const N = 'salitre-archivos', url = f => new URL(f[0], self.registration.scope).href, llave = f => url(f) + '?h=' + f[2], esHtml = f => /\.html$/.test(f[0]);
let n = 0, T = 1, listo = false, ta = 0; const nuevas = new Set();
const manda = async m => { for (const c of await self.clients.matchAll({ includeUncontrolled: true })) c.postMessage(m); };
const avisa = async (ya = true) => { const t = Date.now(); if (!ya && t - ta < 250) return; ta = t; await manda({ k: 'red', nv: NV, on: listo === 2, n: listo ? T : Math.min(n, T - 1), t: T }); };
// Baja un archivo contando bytes y comprueba que llegó completo y es el de esta versión
const lee = async r => { if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); n += b.byteLength; return b; } const L = [], q = r.body.getReader(); let z = 0; try { for (; ;) { const { done, value } = await q.read(); if (done) break; L.push(value); z += value.length; n += value.length; await avisa(false); } } catch (e) { n -= z; throw e; } return new Blob(L).arrayBuffer(); };
const huella = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 10);
const trae = async f => { for (let i = 0; ; i++) { try { const r = await fetch(url(f), { cache: i ? 'reload' : 'no-cache' }), ti = r.headers.get('content-type') || ''; if (!r.ok || (/text\/html/.test(ti) && !esHtml(f))) throw new Error(f[0] + ' ' + r.status); const b = await lee(r); if (!esHtml(f) && await huella(b) !== f[2]) { n -= b.byteLength; throw new Error(f[0] + ' distinto'); } return new Response(b, { headers: { 'content-type': ti } }); /* respuesta limpia: Safari no abre páginas guardadas que vengan de una redirección */ } catch (e) { if (i > 3) throw e; await new Promise(s => setTimeout(s, 900 * (i + 1))); } } };
// Sólo descarga lo que cambió: cada archivo se guarda con su huella
const llena = async () => {
  const c = await caches.open(N), cola = []; for (const f of F) if (!await c.match(llave(f))) cola.push(f); n = 0; T = Math.max(1, cola.reduce((a, f) => a + f[1], 0)); await avisa();
  const obrero = async () => { while (cola.length) { const f = cola.shift(); await c.put(llave(f), await trae(f)); await avisa(false); } };
  await Promise.all([obrero(), obrero(), obrero()]);
};
self.addEventListener('install', e => e.waitUntil(llena().then(() => { listo = 1; return self.skipWaiting(); })));
let rep = null; // si el teléfono borró archivos guardados, los repone
self.addEventListener('activate', e => { e.waitUntil((async () => { const c = await caches.open(N), si = new Set(F.map(llave)); for (const r of await c.keys()) if (!si.has(r.url)) await c.delete(r); await self.clients.claim(); })().then(() => { releva(); })); });
// Las páginas de versiones viejas no saben renovarse: si no contestan, se recargan (al salir guardan la partida)
const releva = async () => { try { listo = 2; await avisa(); const L = await self.clients.matchAll({ type: 'window' }); await manda({ k: 'quien', nv: NV }); await new Promise(s => setTimeout(s, 2500)); for (const c of L) if (!nuevas.has(c.id)) await c.navigate(c.url).catch(() => { }); } catch (e) { } };
self.addEventListener('message', e => { if (e.data && e.data.k === 'soy') { if (e.source) nuevas.add(e.source.id); return; } if (e.data === 'estado') e.waitUntil((async () => { const c = await caches.open(N); if (!(await Promise.all(F.map(f => c.match(llave(f))))).every(Boolean)) { listo = false; rep = rep || llena(); try { await rep; } catch (x) { return; } finally { rep = null; } } listo = 2; await avisa(); })()); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return; const u = new URL(e.request.url); u.search = u.hash = ''; let q = u.href; if (q === self.registration.scope) q += 'index.html'; const f = F.find(f => url(f) === q); if (!f) return;
  e.respondWith((async () => { const c = await caches.open(N); return await c.match(llave(f)) || fetch(e.request); })());
});
