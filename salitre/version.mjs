// Regenera sw.js con la lista de archivos y una versión nueva. Uso: node version.mjs
import { createHash } from 'node:crypto'; import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'; import { dirname, join } from 'node:path'; import { fileURLToPath } from 'node:url';
const R = dirname(fileURLToPath(import.meta.url)), L = ['index.html', 'manifest.webmanifest'], h = createHash('sha256');
for (const d of ['lib', 'js', 'iconos', 'datos']) for (const f of readdirSync(join(R, d)).sort()) if (!f.endsWith('.txt')) L.push(d + '/' + f);
// El número sube solo si cambió algo
const VJ = join(R, 'js/01-version.js'), va = readFileSync(VJ, 'utf8'), hv = createHash('sha256'); for (const f of [...L, 'sw.base.js']) if (f !== 'js/01-version.js') hv.update(f).update(readFileSync(join(R, f)));
let nv = +/VERSION = (\d+)/.exec(va)[1]; const hu = hv.digest('hex').slice(0, 12); if (/HUELLA = '(\w*)'/.exec(va)[1] !== hu) { nv++; writeFileSync(VJ, va.replace(/VERSION = \d+, HUELLA = '\w*'/, `VERSION = ${nv}, HUELLA = '${hu}'`)); }
// Lo que se baja antes de ver el menú: con eso se mide la barra de carga
const PESO = ['texturas.jpg', 'relieve.jpg', 'muros.jpg', 'murosr.jpg', 'modelos.bin', 'lod.bin', 'manos.bin', 'gestos.bin', 'armas.bin', 'mira.bin'].reduce((a, f) => a + statSync(join(R, 'datos', f)).size, 0); writeFileSync(VJ, readFileSync(VJ, 'utf8').replace(/PESO = \d+/, 'PESO = ' + PESO));
const F = L.map(f => { const b = readFileSync(join(R, f)); h.update(f).update(b); return [f, statSync(join(R, f)).size, createHash('sha256').update(b).digest('hex').slice(0, 10)]; });
writeFileSync(join(R, 'sw.js'), readFileSync(join(R, 'sw.base.js'), 'utf8').replace('/*V*/', JSON.stringify(h.digest('hex').slice(0, 12))).replace('/*NV*/', nv).replace('/*F*/', '[\n' + F.map(f => '  ' + JSON.stringify(f)).join(',\n') + '\n]'));
console.log('versión ' + nv + ', ' + F.length + ' archivos, ' + (F.reduce((a, f) => a + f[1], 0) / 1048576).toFixed(1) + ' MB');
