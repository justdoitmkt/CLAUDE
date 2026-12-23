// Guarda todo el juego en el teléfono para jugar sin internet. Este archivo se genera con: node version.mjs
const V = /*V*/, F = /*F*/;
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
