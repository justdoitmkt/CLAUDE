// Guarda todo el juego en el teléfono para jugar sin internet. Este archivo se genera con: node version.mjs
const V = /*V*/, NV = /*NV*/, F = /*F*/;
const N = 'salitre-archivos', url = f => new URL(f[0], self.registration.scope).href, llave = f => url(f) + '?h=' + f[2], esHtml = f => /\.html$/.test(f[0]);
const SINRED = '<!DOCTYPE html><html lang="es-MX"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SALITRE</title><style>body{margin:0;min-height:100vh;display:flex;flex-direction:column;gap:18px;align-items:center;justify-content:center;text-align:center;background:#120b05;color:#ffe3b0;font:16px/1.45 Menlo,monospace;padding:0 24px;box-sizing:border-box}h1{margin:0;color:#ffc766;font-size:34px}button{font:inherit;color:#ffb642;background:none;border:1.5px solid #ffb642;border-radius:6px;padding:11px 20px}</style><h1>SALITRE</h1><div>El teléfono borró los archivos del juego y ahora no hay internet.<br>Conéctate y toca Reintentar.</div><button onclick="location.reload()">REINTENTAR</button><script>addEventListener("online",function(){location.reload()})</script></html>';
let n = 0, T = 1, listo = false, ta = 0; const nuevas = new Set();
const manda = async m => { for (const c of await self.clients.matchAll({ includeUncontrolled: true })) c.postMessage(m); };
const avisa = async (ya = true) => { const t = Date.now(); if (!ya && t - ta < 250) return; ta = t; await manda({ k: 'red', nv: NV, on: listo === 2, n: listo ? T : Math.min(n, T - 1), t: T }); };
// Baja un archivo contando bytes y comprueba que llegó completo y es el de esta versión
const lee = async r => { if (!r.body || !r.body.getReader) { const b = await r.arrayBuffer(); n += b.byteLength; return b; } const L = [], q = r.body.getReader(); let z = 0; try { for (; ;) { const { done, value } = await q.read(); if (done) break; L.push(value); z += value.length; n += value.length; await avisa(false); } } catch (e) { n -= z; throw e; } return new Blob(L).arrayBuffer(); };
const huella = async b => [...new Uint8Array(await crypto.subtle.digest('SHA-256', b))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 10);
const trae = async f => { for (let i = 0; ; i++) { try { const r = await fetch(url(f), { cache: i ? 'reload' : 'no-cache', priority: 'low' }), ti = r.headers.get('content-type') || ''; if (!r.ok || (/text\/html/.test(ti) && !esHtml(f))) throw new Error(f[0] + ' ' + r.status); const b = await lee(r); if (!esHtml(f) && await huella(b) !== f[2]) { n -= b.byteLength; throw new Error(f[0] + ' distinto'); } return new Response(b, { headers: { 'content-type': ti } }); /* respuesta limpia: Safari no abre páginas guardadas que vengan de una redirección */ } catch (e) { if (i > 3) throw e; await new Promise(s => setTimeout(s, 900 * (i + 1))); } } };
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
  e.respondWith((async () => {
    // Si el teléfono no suelta lo guardado (pasa con poco espacio), se pide a la red en vez de quedarse en negro
    let r; try { r = await Promise.race([caches.open(N).then(c => c.match(llave(f))), new Promise((o, m) => setTimeout(m, 5000, new Error('tiempo')))]); } catch (x) { } if (r) return r;
    try { return await fetch(e.request); } catch (x) { if (e.request.mode !== 'navigate') throw x; return new Response(SINRED, { headers: { 'content-type': 'text/html; charset=utf-8' } }); }
  })());
});
