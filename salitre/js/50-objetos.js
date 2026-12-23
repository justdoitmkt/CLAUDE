'use strict';
// ───────── Objetos, armas, botín, recetas y habilidades ─────────
// t: tipo · p: peso kg · v: valor en fichas
// Lo que el botón de curar usa cuando ya no hay medicina, de lo que más cura a lo que menos
const COMIDA = ['carneA', 'nopalA', 'frijol', 'cecina', 'durazno', 'atun', 'tortilla', 'nopalP', 'carneC'];
const IT = {
  // Munición (calibres reales)
  m9: { n: '9×19 mm', t: 'bala', p: .012, v: 1 }, m45: { n: '.45 ACP', t: 'bala', p: .021, v: 2 }, m44: { n: '.44 Magnum', t: 'bala', p: .024, v: 3 }, m12: { n: 'Cartucho cal. 12', t: 'bala', p: .045, v: 3 },
  m762: { n: '7.62×39 mm', t: 'bala', p: .016, v: 2 }, m556: { n: '5.56×45 mm', t: 'bala', p: .012, v: 2 }, m3030: { n: '.30-30 Win', t: 'bala', p: .021, v: 3 }, m308: { n: '.308 / 7.62×51', t: 'bala', p: .024, v: 4 }, m50: { n: '.50 BMG', t: 'bala', p: .115, v: 12 },
  // Bebida y comida: s sed, h hambre, hp vida
  agua: { n: 'Botella de agua', t: 'usar', p: .5, v: 8, s: 45, x: 'beber', d: 'Agua limpia. Oro transparente.', deja: 'botella' }, aguaS: { n: 'Agua turbia', t: 'usar', p: .5, v: 2, s: 30, hp: -8, x: 'beber', d: 'Quita la sed y algo más. Hiérvela.', deja: 'botella' },
  cola: { n: 'Núcleo Cola', t: 'usar', p: .4, v: 7, s: 28, h: 6, e: 40, x: 'beber', d: 'Sabor original desde 1951. Energía instantánea.', deja: 'botella' }, cerveza: { n: 'Cerveza Ocaso', t: 'usar', p: .5, v: 6, s: 22, h: 5, x: 'beber', d: 'Tibia, como el desierto.', deja: 'botella' }, sotol: { n: 'Sotol', t: 'usar', p: .7, v: 14, s: 5, hp: 8, x: 'beber', d: 'Quema al bajar. También desinfecta y arde.', deja: 'botella' },
  frijol: { n: 'Frijoles enlatados', t: 'usar', p: .45, v: 9, h: 40, hp: 20, x: 'comer', d: 'Caducados en otra época. Siguen buenos.' }, atun: { n: 'Lata de atún', t: 'usar', p: .2, v: 8, h: 30, hp: 16, x: 'comer', d: 'El mar más cercano está a días.' }, cecina: { n: 'Cecina', t: 'usar', p: .15, v: 10, h: 34, s: -6, hp: 18, x: 'comer', d: 'No preguntes de qué.' }, durazno: { n: 'Duraznos en almíbar', t: 'usar', p: .5, v: 13, h: 30, s: 15, hp: 18, x: 'comer', d: 'El postre del fin del mundo.' }, tortilla: { n: 'Tortillas duras', t: 'usar', p: .2, v: 4, h: 18, hp: 10, x: 'comer', d: 'Totopos accidentales.' },
  nopalP: { n: 'Penca de nopal', t: 'usar', p: .25, v: 3, h: 8, s: 14, hp: 6, x: 'comer', d: 'Limpia de espinas, casi.' }, carneC: { n: 'Carne cruda', t: 'usar', p: .4, v: 5, h: 15, hp: 5, x: 'comer', d: 'Llena poco y cura menos. Asada rinde ocho veces más.' }, carneA: { n: 'Carne asada', t: 'usar', p: .35, v: 16, h: 58, hp: 40, x: 'comer', d: 'Domingo en familia, sin familia.' }, nopalA: { n: 'Nopales asados', t: 'usar', p: .25, v: 9, h: 30, s: 14, hp: 22, x: 'comer', d: 'Con sal de la salina.' }, ponzona: { n: 'Glándula de alacrán', t: 'comp', p: .1, v: 12, d: 'Veneno espeso. Base de la adrenalina.' },
  // Medicina
  venda: { n: 'Venda', t: 'curar', p: .05, v: 10, hp: 25, x: 'venda', d: 'Recupera 25 de vida.' }, botiquin: { n: 'Botiquín', t: 'curar', p: .6, v: 45, hp: 75, x: 'venda', d: 'Recupera 75 de vida.' }, suero: { n: 'Suero X-12', t: 'curar', p: .1, v: 60, hp: 100, x: 'inyeccion', d: 'Inyección militar. Vida completa al instante.' }, adren: { n: 'Adrenalina', t: 'adren', p: .1, v: 40, x: 'inyeccion', d: 'El mundo se frena ocho segundos. Tú no.' }, antib: { n: 'Antibiótico', t: 'curar', p: .05, v: 25, hp: 35, x: 'comer', d: 'Recupera 35 de vida.' },
  // Lanzables
  granada: { n: 'Granada M67', t: 'lanza', p: .4, v: 35, d: 'Radio letal de cinco metros.' }, molotov: { n: 'Molotov', t: 'lanza', p: .6, v: 20, d: 'Fuego en botella.' },
  // Componentes
  chatarra: { n: 'Chatarra', t: 'comp', p: .3, v: 2 }, tela: { n: 'Tela', t: 'comp', p: .08, v: 2 }, cuero: { n: 'Cuero', t: 'comp', p: .2, v: 5 }, madera: { n: 'Tablas', t: 'comp', p: .6, v: 2 }, clavos: { n: 'Clavos', t: 'comp', p: .03, v: 1 }, cinta: { n: 'Cinta de aislar', t: 'comp', p: .05, v: 5 }, tornillo: { n: 'Tornillos', t: 'comp', p: .03, v: 1 }, resorte: { n: 'Resorte', t: 'comp', p: .05, v: 4 }, alambre: { n: 'Alambre', t: 'comp', p: .1, v: 2 }, circuito: { n: 'Circuitos', t: 'comp', p: .08, v: 9 }, bateria: { n: 'Batería', t: 'comp', p: .5, v: 12 }, polvora: { n: 'Pólvora', t: 'comp', p: .05, v: 4 }, casquillo: { n: 'Casquillos', t: 'comp', p: .01, v: 1 }, plomo: { n: 'Plomo', t: 'comp', p: .08, v: 2 }, quimico: { n: 'Químicos', t: 'comp', p: .3, v: 7 }, botella: { n: 'Botella vacía', t: 'comp', p: .3, v: 1 }, gasolina: { n: 'Gasolina (litro)', t: 'comp', p: .75, v: 8 }, aceite: { n: 'Aceite de armas', t: 'comp', p: .2, v: 11 }, lente: { n: 'Lente', t: 'comp', p: .1, v: 14 },
  // Herramienta y equipo
  ganzua: { n: 'Ganzúa', t: 'herr', p: .01, v: 5, d: 'Se rompe si la fuerzas.' }, kit: { n: 'Kit de limpieza', t: 'kit', p: .3, v: 30, d: 'Repara el arma que traes en la mano.' }, catre: { n: 'Catre plegable', t: 'pone', p: 5, v: 60, d: 'Tu cama donde la pongas. Guarda partida.' }, fogata: { n: 'Leña preparada', t: 'pone', p: 2, v: 10, d: 'Una fogata para cocinar y hervir agua.' },
  sil9: { n: 'Silenciador', t: 'mod', p: .3, v: 80, m: 'sil', d: 'Para pistolas, subfusiles y M4.' }, mira: { n: 'Mira de aumento', t: 'mod', p: .3, v: 90, m: 'mira', d: 'Para fusiles.' }, carg: { n: 'Cargador ampliado', t: 'mod', p: .2, v: 70, m: 'ext', d: '50 % más balas.' },
  placa: { n: 'Placa balística', t: 'placa', p: 1.1, v: 28, d: 'Va en el chaleco: absorbe 50 puntos de daño.' },
  // Valor y misión
  cristal: { n: 'Cristal de cuarzo', t: 'mision', p: .1, v: 0, d: 'El oído de la antena.' }, mica: { n: 'Papel de Julián', t: 'mision', p: 0, v: 0, d: 'Una dirección escrita a lápiz.' }, lista: { n: 'Lista de los núcleos', t: 'mision', p: 0, v: 0, d: 'Cinco torres, cinco ciudades.' }, paquete: { n: 'Paquete sellado', t: 'mision', p: .5, v: 0, d: 'No lo abras. O sí.' }, medicina: { n: 'Medicinas', t: 'mision', p: .5, v: 0, d: 'Alguien las espera.' }, aguijon: { n: 'Aguijón', t: 'mision', p: .3, v: 0, d: 'Todavía gotea.' }, grabacion: { n: 'Grabación del Cuervo', t: 'mision', p: .1, v: 0, d: 'La voz de Tacho, veintitrés años atrás.' },
  reloj: { n: 'Reloj de oro', t: 'val', p: .1, v: 65 }, anillo: { n: 'Anillo', t: 'val', p: .01, v: 40 }, foto: { n: 'Foto familiar', t: 'val', p: .01, v: 1 }, carta: { n: 'Carta sin enviar', t: 'nota', p: .01, v: 1 }, cigarros: { n: 'Cigarros', t: 'val', p: .05, v: 8 }, cinta8: { n: 'Cinta de música', t: 'val', p: .1, v: 18 }, lingote: { n: 'Lingote de plata', t: 'val', p: 1, v: 150 }, nucleo: { n: 'Núcleo de poder', t: 'mision', p: 0, v: 0, d: 'Late como un corazón. Alimenta la antena de Ciudad Ocaso.' }
};
// Armas reales. dmg por proyectil, rpm cadencia, cap capacidad, rec recarga s, ret retroceso, dis dispersión (rad), alc alcance m
const AR = {
  punos: { n: 'Puños', cc: 1, dmg: 21, rpm: 132, alc: 1.95, p: 0, v: 0, son: 'tajo', gol: 'culata', emp: .8, oculto: 1 },
  machete: { n: 'Machete', cc: 1, dmg: 46, rpm: 105, alc: 2.3, p: .8, v: 25, son: 'tajo', gol: 'carne' }, bate: { n: 'Bate con clavos', cc: 1, dmg: 58, rpm: 76, alc: 2.4, p: 1.2, v: 22, son: 'tajo', gol: 'g_bat', emp: 1 }, barreta: { n: 'Barreta', cc: 1, dmg: 40, rpm: 95, alc: 2.2, p: 2, v: 30, son: 'tajo', gol: 'g_fierro', emp: 1 },
  m1911: { n: 'Colt M1911', cal: 'm45', dmg: 42, rpm: 330, cap: 7, rec: 1.5, ret: 1.5, dis: .012, alc: 60, p: 1.1, v: 90, son: 'p45', rt: 'mag', cl: 'pistola', sil: 1, ext: 1, a: 1911 },
  glock: { n: 'Glock 17', cal: 'm9', dmg: 27, rpm: 440, cap: 17, rec: 1.4, ret: .95, dis: .012, alc: 60, p: .9, v: 85, son: 'p9', rt: 'mag', cl: 'pistola', sil: 1, ext: 1, a: 1982 },
  m29: { n: 'S&W Modelo 29', cal: 'm44', dmg: 105, rpm: 150, cap: 6, rec: 2.5, ret: 3.6, dis: .008, alc: 90, p: 1.4, v: 190, son: 'm44', rt: 'tambor', cl: 'pistola', a: 1955 },
  mp5: { n: 'HK MP5', cal: 'm9', dmg: 26, rpm: 800, auto: 1, cap: 30, rec: 2, ret: .62, dis: .014, alc: 80, p: 2.9, v: 240, son: 'mp5', rt: 'mag', cl: 'subfusil', sil: 1, ext: 1, a: 1966 },
  uzi: { n: 'IMI Uzi', cal: 'm9', dmg: 25, rpm: 600, auto: 1, cap: 32, rec: 1.9, ret: .78, dis: .022, alc: 65, p: 3.5, v: 180, son: 'uzi', rt: 'mag', cl: 'subfusil', sil: 1, ext: 1, a: 1954 },
  r870: { n: 'Remington 870', cal: 'm12', dmg: 17, perd: 9, rpm: 72, cap: 6, rec: .5, ret: 4.2, dis: .052, alc: 34, p: 3.2, v: 200, son: 'escopeta', rt: 'cartucho', cic: 'bombeo', cl: 'escopeta', a: 1950 },
  w94: { n: 'Winchester 1894', cal: 'm3030', dmg: 92, rpm: 96, cap: 7, rec: .48, ret: 2.7, dis: .005, alc: 160, p: 3, v: 210, son: 'w3030', rt: 'cartucho', cic: 'palanca', cl: 'fusil', mira: 1, a: 1894 },
  ak: { n: 'AKM', cal: 'm762', dmg: 44, rpm: 600, auto: 1, cap: 30, rec: 2.3, ret: 1.35, dis: .015, alc: 150, p: 3.6, v: 320, son: 'ak', rt: 'mag', cl: 'fusil', mira: 1, ext: 1, a: 1959 },
  m4: { n: 'Colt M4A1', cal: 'm556', dmg: 35, rpm: 750, auto: 1, cap: 30, rec: 2.1, ret: .85, dis: .009, alc: 170, p: 3.1, v: 420, son: 'm4', rt: 'mag', cl: 'fusil', sil: 1, mira: 1, ext: 1, a: 1994 },
  r700: { n: 'Remington 700', cal: 'm308', dmg: 185, rpm: 46, cap: 5, rec: 2.6, ret: 3.8, dis: .0012, alc: 320, p: 4.2, v: 480, son: 'r308', rt: 'mag', cic: 'cerrojo', cl: 'fusil', zoom: 4.2, a: 1962 },
  m60: { n: 'M60', cal: 'm308', dmg: 58, rpm: 550, auto: 1, cap: 100, rec: 4.4, ret: 1.25, dis: .02, alc: 180, p: 10.5, v: 900, son: 'm60', rt: 'banda', cl: 'pesada', a: 1957 },
  m82: { n: 'Barrett M82A1', cal: 'm50', dmg: 430, rpm: 90, cap: 10, rec: 3.4, ret: 6.5, dis: .001, alc: 450, p: 13.5, v: 1500, son: 'r50', rt: 'mag', cl: 'pesada', zoom: 5.5, perf: 4, a: 1989 }
};
const nomArma = id => AR[id].n;

// Tablas de botín: [objeto | 'a:arma', peso, mín, máx]
const BOT = {
  casa: [['tela', 5, 1, 3], ['clavos', 4, 3, 10], ['cinta', 2, 1, 1], ['ganzua', 2, 1, 2], ['m9', 3, 4, 12], ['m45', 2, 3, 9], ['venda', 2, 1, 1], ['foto', 2, 1, 1], ['carta', 2, 1, 1], ['cigarros', 2, 1, 2], ['bateria', 1, 1, 1], ['anillo', .5, 1, 1], ['a:m1911', .35, 1, 1], ['a:bate', .4, 1, 1], ['a:m29', .12, 1, 1]],
  sofa: [['fichas', 5, 2, 18], ['cigarros', 2, 1, 1], ['m9', 2, 2, 6], ['tela', 4, 1, 3], ['resorte', 3, 1, 3]],
  ropa: [['tela', 7, 2, 5], ['cuero', 4, 1, 2], ['fichas', 2, 4, 20], ['venda', 1, 1, 1], ['placa', .3, 1, 2], ['a:r870', .22, 1, 1], ['m12', 1.2, 3, 8], ['reloj', .3, 1, 1]],
  libros: [['carta', 3, 1, 1], ['cinta8', 2, 1, 1], ['fichas', 2, 3, 15], ['ganzua', 1, 1, 2], ['sotol', 1, 1, 1], ['foto', 2, 1, 1]],
  comida: [['frijol', 5, 1, 2], ['atun', 4, 1, 2], ['agua', 4, 1, 2], ['aguaS', 3, 1, 2], ['tortilla', 3, 1, 1], ['durazno', 2, 1, 1], ['cecina', 2, 1, 2], ['cola', 2, 1, 2], ['botella', 2, 1, 2]],
  bebida: [['cola', 7, 1, 3], ['agua', 4, 1, 2], ['cerveza', 3, 1, 2], ['botella', 2, 1, 2]],
  alcohol: [['sotol', 5, 1, 2], ['cerveza', 6, 1, 3], ['botella', 4, 1, 3], ['fichas', 2, 3, 20], ['m44', .8, 2, 6]],
  medico: [['venda', 6, 1, 3], ['antib', 3, 1, 1], ['botiquin', 2, 1, 1], ['suero', 1, 1, 1], ['adren', 1.2, 1, 1], ['quimico', 3, 1, 2], ['tela', 2, 1, 2]],
  oficina: [['cinta', 3, 1, 1], ['fichas', 4, 3, 25], ['circuito', 2, 1, 1], ['carta', 2, 1, 1], ['ganzua', 2, 1, 3], ['bateria', 1.5, 1, 1], ['m9', 1.5, 4, 10], ['cigarros', 2, 1, 2], ['a:glock', .22, 1, 1], ['lente', .8, 1, 1]],
  dinero: [['fichas', 9, 12, 60], ['reloj', .6, 1, 1], ['m9', 1, 4, 10]],
  piezas: [['chatarra', 7, 2, 5], ['tornillo', 5, 3, 9], ['clavos', 4, 5, 15], ['madera', 4, 1, 4], ['alambre', 3, 1, 3], ['resorte', 3, 1, 2], ['cinta', 3, 1, 2], ['aceite', 2, 1, 1], ['bateria', 1.5, 1, 1], ['circuito', 1.5, 1, 2], ['gasolina', 1.5, 1, 3], ['a:barreta', .4, 1, 1], ['kit', .6, 1, 1]],
  quimico: [['quimico', 5, 1, 3], ['gasolina', 4, 1, 4], ['polvora', 4, 2, 6], ['aceite', 2, 1, 1], ['chatarra', 3, 1, 3]],
  basura: [['botella', 5, 1, 2], ['chatarra', 5, 1, 2], ['tela', 3, 1, 1], ['aguaS', 1.5, 1, 1], ['alambre', 2, 1, 1], ['atun', .8, 1, 1], ['fichas', 1, 1, 6], ['casquillo', 3, 2, 8]],
  auto: [['chatarra', 4, 1, 3], ['gasolina', 3, 1, 3], ['bateria', 2, 1, 1], ['alambre', 2, 1, 2], ['agua', 1.5, 1, 1], ['m762', 1, 5, 15], ['m12', 1.4, 3, 8], ['a:barreta', .5, 1, 1], ['a:r870', .16, 1, 1], ['a:ak', .06, 1, 1], ['ropa', 0, 1, 1], ['botiquin', .7, 1, 1]],
  balas: [['m9', 5, 10, 30], ['m45', 4, 7, 21], ['m12', 4, 4, 14], ['m762', 3, 10, 30], ['m556', 3, 10, 30], ['m3030', 2, 5, 14], ['m308', 2, 5, 15], ['m44', 2, 6, 12], ['polvora', 2, 2, 5], ['casquillo', 2, 10, 25], ['plomo', 2, 3, 8], ['a:glock', .3, 1, 1], ['a:uzi', .14, 1, 1]],
  militar: [['m556', 5, 20, 45], ['placa', 3.5, 1, 3], ['m762', 4, 15, 40], ['m308', 3, 10, 40], ['granada', 2.4, 1, 2], ['m50', .8, 2, 8], ['botiquin', 1.6, 1, 1], ['suero', .8, 1, 1], ['kit', 1, 1, 1], ['a:m4', .5, 1, 1], ['a:ak', .5, 1, 1], ['a:mp5', .45, 1, 1], ['a:m60', .12, 1, 1], ['a:m82', .07, 1, 1], ['sil9', .35, 1, 1], ['mira', .4, 1, 1], ['carg', .4, 1, 1]],
  armas: [['a:m1911', 2, 1, 1], ['a:glock', 2, 1, 1], ['a:r870', 1.8, 1, 1], ['a:w94', 1.6, 1, 1], ['a:m29', 1.1, 1, 1], ['a:uzi', 1, 1, 1], ['a:mp5', .8, 1, 1], ['a:ak', .8, 1, 1], ['a:m4', .5, 1, 1], ['a:r700', .6, 1, 1], ['a:m60', .2, 1, 1], ['a:m82', .12, 1, 1], ['kit', 1, 1, 1], ['aceite', 1.5, 1, 2], ['mira', .6, 1, 1], ['sil9', .5, 1, 1], ['carg', .6, 1, 1]],
  tesoro: [['fichas', 6, 60, 260], ['lingote', 2.4, 1, 2], ['reloj', 2, 1, 1], ['anillo', 2, 1, 3], ['adren', 1, 1, 2], ['a:m29', .8, 1, 1], ['granada', 1, 1, 3], ['a:m82', .15, 1, 1], ['suero', 1, 1, 2], ['nota', 0, 1, 1]],
  cadaver: [['fichas', 6, 2, 25], ['m9', 3, 4, 12], ['m45', 2, 3, 9], ['m12', 1.6, 2, 6], ['venda', 1.6, 1, 1], ['cigarros', 2, 1, 1], ['ganzua', 2, 1, 1], ['reloj', .5, 1, 1], ['anillo', .6, 1, 1], ['carta', 1.2, 1, 1], ['foto', 1, 1, 1], ['agua', 1, 1, 1], ['a:m1911', .22, 1, 1], ['a:machete', .3, 1, 1]],
  seco: [['fichas', 5, 1, 12], ['tela', 3, 1, 2], ['m9', 2, 3, 9], ['cigarros', 1.5, 1, 1], ['ganzua', 1.4, 1, 1], ['casquillo', 2, 2, 7], ['anillo', .4, 1, 1], ['venda', .7, 1, 1]],
  saqueador: [['fichas', 6, 8, 45], ['placa', 3.2, 1, 2], ['venda', 3, 1, 2], ['agua', 2, 1, 1], ['cecina', 2, 1, 1], ['granada', .7, 1, 1], ['polvora', 1.4, 1, 3], ['cigarros', 2, 1, 2], ['adren', .4, 1, 1]],
  bruto: [['fichas', 6, 60, 160], ['placa', 3, 2, 3], ['adren', 3, 1, 2], ['suero', 2, 1, 1], ['granada', 2, 1, 3], ['m50', 1, 3, 8], ['lingote', 1, 1, 1], ['carg', .7, 1, 1], ['mira', .7, 1, 1], ['sil9', .7, 1, 1]],
  coyote: [['carneC', 8, 1, 2], ['cuero', 6, 1, 2]], alacran: [['ponzona', 8, 1, 1], ['carneC', 5, 1, 1]], nopal: [['nopalP', 1, 2, 4]]
};
function sacarBotin(tabla, sem, n) {
  const r = Azar(sem), t = BOT[tabla] || BOT.casa, o = [], k = n ?? r.ent(1, 3);
  for (let i = 0; i < k + (P.hab.carronero && r.si(.6) ? 1 : 0); i++) { const f = r.peso(t.map(e => [e, e[1]])); if (!f || f[0] === 'ropa' || f[0] === 'nota') continue; if (f[0].startsWith('a:') && o.some(q => q.a)) continue; if (f[0].startsWith('a:')) { const id = f[0].slice(2); o.push({ a: id, cond: Math.round(r.ran(35, 95)), mun: AR[id].cap ? r.ent(0, AR[id].cap) : 0, sil: 0, mira: 0, ext: 0 }); if (AR[id].cal) o.push({ i: AR[id].cal, n: r.ent(Math.ceil(AR[id].cap * .3), Math.ceil(AR[id].cap * .8)) }); } else { const v = o.find(q => q.i === f[0]), c = r.ent(f[2], f[3]); if (v) v.n += c; else o.push({ i: f[0], n: c }); } }
  return o;
}

// Recetas: b = requiere banco de trabajo, f = requiere fuego
const REC = [
  { o: 'venda', n: 1, i: { tela: 2 } }, { o: 'ganzua', n: 3, i: { alambre: 1, chatarra: 1 } }, { o: 'molotov', n: 1, i: { botella: 1, tela: 1, gasolina: 1 } }, { o: 'fogata', n: 1, i: { madera: 3, tela: 1 } }, { o: 'catre', n: 1, i: { madera: 3, tela: 4, clavos: 6 } },
  { o: 'botiquin', n: 1, i: { venda: 2, sotol: 1, antib: 1 } }, { o: 'adren', n: 1, i: { ponzona: 1, quimico: 1, botella: 1 } }, { o: 'kit', n: 1, i: { aceite: 1, tela: 1, chatarra: 1 } }, { o: 'placa', n: 1, i: { chatarra: 5, cuero: 1, alambre: 1 } },
  { o: 'm9', n: 15, i: { casquillo: 15, polvora: 2, plomo: 2 }, b: 1 }, { o: 'm45', n: 12, i: { casquillo: 12, polvora: 2, plomo: 2 }, b: 1 }, { o: 'm44', n: 8, i: { casquillo: 8, polvora: 2, plomo: 2 }, b: 1 }, { o: 'm12', n: 8, i: { casquillo: 8, polvora: 3, plomo: 2 }, b: 1 }, { o: 'm762', n: 15, i: { casquillo: 15, polvora: 3, plomo: 2 }, b: 1 }, { o: 'm556', n: 15, i: { casquillo: 15, polvora: 3, plomo: 2 }, b: 1 }, { o: 'm3030', n: 10, i: { casquillo: 10, polvora: 3, plomo: 2 }, b: 1 }, { o: 'm308', n: 12, i: { casquillo: 12, polvora: 4, plomo: 3 }, b: 1 }, { o: 'm50', n: 4, i: { casquillo: 8, polvora: 6, plomo: 5 }, b: 1 },
  { o: 'granada', n: 1, i: { chatarra: 2, polvora: 5, resorte: 1 }, b: 1 }, { o: 'sil9', n: 1, i: { chatarra: 4, cinta: 1, resorte: 1 }, b: 1 }, { o: 'mira', n: 1, i: { lente: 1, chatarra: 2, tornillo: 4 }, b: 1 }, { o: 'carg', n: 1, i: { chatarra: 3, resorte: 2, cinta: 1 }, b: 1 }, { o: 'placa', n: 3, i: { chatarra: 9, cuero: 2, cinta: 1 }, b: 1 },
  { a: 'machete', i: { chatarra: 5, cuero: 1 }, b: 1 }, { a: 'bate', i: { madera: 2, clavos: 10, alambre: 1 } },
  { o: 'agua', n: 1, i: { aguaS: 1 }, f: 1 }, { o: 'carneA', n: 1, i: { carneC: 1 }, f: 1 }, { o: 'nopalA', n: 1, i: { nopalP: 2 }, f: 1 },
  { o: 'chatarra', n: 1, i: { tornillo: 6 } }, { o: 'plomo', n: 3, i: { bateria: 1 } }, { o: 'polvora', n: 3, i: { quimico: 2 }, b: 1 }, { o: 'casquillo', n: 10, i: { chatarra: 2 }, b: 1 }
];

const HAB = {
  firme: ['Mano firme', 'Retroceso 30 % menor.'], nopal: ['Piel de nopal', '+25 de vida máxima.'], corre: ['Correcaminos', 'La energía baja 40 % más lento y corres más rápido.'], mula: ['Mula de carga', '+25 kg de capacidad.'], cerrajero: ['Cerrajero', 'Zona de ganzúa mucho más amplia.'], carronero: ['Carroñero', 'Más hallazgos en cada registro.'],
  matasanos: ['Matasanos', 'Curarte rinde 50 % más.'], pistolero: ['Pistolero', '+30 % de daño con pistolas y revólveres.'], escopetero: ['Escopetero', '+25 % de daño con escopeta.'], tirador: ['Tirador', '+20 % de daño con fusiles; ×3.5 a la cabeza.'], machetero: ['Machetero', '+50 % de daño cuerpo a cuerpo y golpeas más rápido.'], veloz: ['Dedos veloces', 'Recargas 30 % más rápido.'],
  frenetico: ['Frenético', 'El Frenesí dura el doble.'], noct: ['Noctámbulo', 'De noche: +20 % de daño y mejor vista.'], mecanico: ['Mecánico', 'Tu Vocho aguanta el doble y gasta la mitad.'], regaton: ['Regatón', 'Mejores precios con Ezequiel.'], vampiro: ['Mala hierba', 'Cada muerte cuerpo a cuerpo te da 8 de vida.'], artillero: ['Artillero', 'Explosiones 40 % más grandes.']
};

const CARTAS = ['«Mija: si lees esto, no vengas a buscarme. Ya oigo la radio todo el tiempo, hasta apagada.»', '«Día 41. Los Secos no entran si no haces ruido. El problema es que lloro dormido.»', '«Se renta cuarto en Ciudad Ocaso. Vista a la antena. No se aceptan mascotas ni resucitados.»', '«Le quité la batería al Vocho y la escondí en la hielera de la cantina. Que Dios me perdone.»', '«La combinación era tu cumpleaños. Nunca la adivinaste. Eso lo dice todo.»', '«Si el cielo se pone color ladrillo, corre. La tolvanera te pela.»', '«Cinco núcleos. Cinco. Yo encontré uno y lo que lo cuidaba me encontró a mí.»', '«Querido Santos: el sotol está debajo del altar. La Virgen ya sabe.»', '«Vi una luz contestar desde el norte. No estamos solos. NO ESTAMOS SOLOS.»', '«Lista: agua, vendas, pilas, perdón.»'];
