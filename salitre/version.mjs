// Regenera sw.js con la lista de archivos y una versión nueva. Uso: node version.mjs
import { createHash } from 'node:crypto'; import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
const R = dirname(fileURLToPath(import.meta.url)), L = ['index.html', 'manifest.webmanifest'], h = createHash('sha256');
for (const d of ['lib', 'js', 'iconos', 'datos']) for (const f of readdirSync(join(R, d)).sort()) if (!f.endsWith('.txt')) L.push(d + '/' + f);
const F = L.map(f => { const b = readFileSync(join(R, f)); h.update(f).update(b); return [f, statSync(join(R, f)).size, createHash('sha256').update(b).digest('hex').slice(0, 10)]; });
writeFileSync(join(R, 'sw.js'), readFileSync(join(R, 'sw.base.js'), 'utf8').replace('/*V*/', JSON.stringify(h.digest('hex').slice(0, 12))).replace('/*F*/', '[\n' + F.map(f => '  ' + JSON.stringify(f)).join(',\n') + '\n]'));
console.log(F.length + ' archivos, ' + (F.reduce((a, f) => a + f[1], 0) / 1048576).toFixed(1) + ' MB');
