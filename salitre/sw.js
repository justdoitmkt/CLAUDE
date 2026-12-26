// Guarda todo el juego en el teléfono para jugar sin internet. Este archivo se genera con: node version.mjs
const V = "fc14a791903d", NV = 27, F = [
  ["index.html",26700,"370094f188"],
  ["manifest.webmanifest",649,"50d54cfdf3"],
  ["lib/rye.woff2",41416,"00de26ff9e"],
  ["lib/share.woff2",13500,"41e6b9f297"],
  ["lib/three.min.js",669884,"170c6789f4"],
  ["js/00-base.js",3920,"f227849912"],
  ["js/01-version.js",121,"7a2145ccd4"],
  ["js/02-creditos.js",9012,"96066cebc8"],
  ["js/10-mundo.js",15065,"3f72c09795"],
  ["js/20-grafica.js",40890,"13a5acf691"],
  ["js/21-imagen.js",12481,"3a61af226f"],
  ["js/22-hierba.js",9257,"4d86d22c10"],
  ["js/25-modelos.js",1856,"39119267cf"],
  ["js/26-armeria.js",6652,"fd4dcf213c"],
  ["js/30-edificios.js",62497,"e3bd522df2"],
  ["js/40-sectores.js",52223,"be2dd885f4"],
  ["js/50-objetos.js",18369,"b7ca08a892"],
  ["js/52-habilidades.js",16168,"98d32b513f"],
  ["js/55-audio.js",27228,"e342780fbe"],
  ["js/58-companero.js",40329,"382f279ada"],
  ["js/59-cerebro.js",9518,"ca77d0e778"],
  ["js/60-enemigos.js",119931,"7a252f19dc"],
  ["js/61-gore.js",46387,"e8f5eee897"],
  ["js/61-sangre.js",21310,"f4e2ce8551"],
  ["js/62-manos.js",58903,"89142285d2"],
  ["js/63-gestos.js",18152,"650457b858"],
  ["js/65-jugador.js",40666,"cfe056b2f5"],
  ["js/70-mecanicas.js",33788,"264819fb45"],
  ["js/71-piezas.js",41872,"a538fc22e0"],
  ["js/72-historia.js",49847,"1a48241c49"],
  ["js/73-dichos.js",31302,"2cfbd69a63"],
  ["js/74-rocola.js",8396,"ad8f72632a"],
  ["js/75-interfaz.js",48281,"709256fa90"],
  ["js/76-tienda.js",11743,"9a1d518f54"],
  ["js/77-cajuela.js",11601,"f8d76b4a97"],
  ["js/78-tirados.js",29753,"e2814dade4"],
  ["js/79-restos.js",7716,"b7ae36d8f3"],
  ["js/80-juego.js",70497,"228703b90f"],
  ["js/81-nueva.js",3738,"2a6146994f"],
  ["js/83-red.js",9112,"2f097a0a14"],
  ["js/84-equipo.js",27733,"8641f75e3e"],
  ["js/85-rivales.js",26702,"cc69ca2c8a"],
  ["js/86-campana.js",9900,"bfa69241c3"],
  ["js/87-sala.js",13824,"9a04f48990"],
  ["iconos/180.png",21665,"92b3e2e4d2"],
  ["iconos/192.png",23410,"4487f9b5f3"],
  ["iconos/512.png",100881,"5a6188c392"],
  ["datos/armas.bin",8021282,"001d3565de"],
  ["datos/companero.bin",1145871,"3dfb6cfe65"],
  ["datos/disparos.bin",5012591,"f009922e57"],
  ["datos/gestos.bin",241040,"c6e1ed720f"],
  ["datos/k_mambo.mp3",1000796,"235cf48d51"],
  ["datos/m_ambiente.mp3",480697,"6e14c363f6"],
  ["datos/m_ambiente2.mp3",1050885,"a80453e194"],
  ["datos/m_ambiente3.mp3",1050885,"578a54bb34"],
  ["datos/m_ambiente4.mp3",1050885,"a6164cb785"],
  ["datos/m_ciudad.mp3",884655,"298c60a501"],
  ["datos/m_ciudad2.mp3",1000845,"f672f75434"],
  ["datos/m_ciudad3.mp3",1000845,"a234843edb"],
  ["datos/m_ciudad4.mp3",1000845,"581e7b3dfd"],
  ["datos/m_combate.mp3",450919,"ef74fbf646"],
  ["datos/m_combate2.mp3",798138,"57b373aec7"],
  ["datos/m_combate3.mp3",801045,"5fa878d22c"],
  ["datos/m_combate4.mp3",801045,"e0ab03aa7b"],
  ["datos/m_combate5.mp3",801045,"d944083b1b"],
  ["datos/m_combate6.mp3",801045,"1dafc105fc"],
  ["datos/m_combate7.mp3",700965,"9030dbda92"],
  ["datos/m_combate8.mp3",700965,"1e5aa6799c"],
  ["datos/m_combate9.mp3",700965,"8a3f975daa"],
  ["datos/m_jefe.mp3",838575,"3fe3764e43"],
  ["datos/m_jefe2.mp3",900405,"b69123c447"],
  ["datos/m_menu1.mp3",900765,"5258678f82"],
  ["datos/m_menu2.mp3",900765,"d3947b234c"],
  ["datos/m_noche.mp3",942334,"ca52c220df"],
  ["datos/m_noche2.mp3",1100925,"878770a950"],
  ["datos/m_noche3.mp3",1100925,"1d5b9aec7b"],
  ["datos/m_noche4.mp3",1100925,"224ea60bb0"],
  ["datos/m_tension.mp3",851085,"ae3a714c5e"],
  ["datos/m_tension2.mp3",851085,"3c9e6c1739"],
  ["datos/m_tension3.mp3",851085,"e812a3b523"],
  ["datos/m_tension4.mp3",851085,"bc9768e1e2"],
  ["datos/manos.bin",367478,"816420bf7a"],
  ["datos/mira.bin",317052,"20e7b9259a"],
  ["datos/modelos.bin",3365521,"addd615b28"],
  ["datos/portada.jpg",106242,"c553d158a7"],
  ["datos/r_bolero.mp3",979114,"4f90c5b450"],
  ["datos/r_corrido.mp3",1000796,"6ec5394a3f"],
  ["datos/r_cumbia.mp3",1050690,"c66d94b55d"],
  ["datos/r_domingo.mp3",1000796,"a1228ce7b8"],
  ["datos/r_doowop.mp3",968665,"d421319352"],
  ["datos/r_huapango.mp3",1050690,"54a9580609"],
  ["datos/r_jarocho.mp3",1000796,"6ff743fc44"],
  ["datos/r_norteno.mp3",898135,"922ef03d18"],
  ["datos/r_ranchera.mp3",1050690,"d289f1a0de"],
  ["datos/r_swing.mp3",890298,"f767f95eb7"],
  ["datos/r_trio.mp3",1000796,"a146cffd01"],
  ["datos/r_vocho.mp3",950641,"acbfc44f23"],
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
