'use strict';
// ───────── Edificios: distribución interior, muros, escaleras y muebles ─────────
const GV = .2;          // grosor de muro
const PEL = 12;         // peldaños por piso
const DES = 1.6;        // fondo del descanso de la escalera (m)
const W = (r, g, b) => [r, g, b];
const MAD = W(.62, .5, .38), MADO = W(.38, .29, .21), BLA = W(.86, .83, .74), GRI = W(.55, .55, .52), OSC = W(.2, .19, .18), ROJ = W(.62, .2, .13), VER = W(.36, .46, .32), AZU = W(.3, .45, .5), AMA = W(.8, .6, .25), CRO = W(.8, .8, .8), HUE = W(.82, .76, .6);

// Muebles: w ancho, cajas [x0,y0,z0,x1,y1,z1,capa,color,escala], sol = cajas de choque, obj = interacción
// Marco local: x a lo largo del muro (0 al centro), z hacia adentro del cuarto (0 = muro)
const MUEBLES = {
  cama: { c: [[-.8, 0, .02, .8, .32, 2.1, T.TABLA, MADO, 1.5], [-.76, .32, .06, .76, .56, 2.06, T.COLCHON, W(.9, .85, .75), 0], [-.8, 0, 0, .8, 1.05, .07, T.TABLA, MADO, 1.5], [-.6, .56, .12, .6, .68, .5, T.LONA, BLA, 1]], s: [[-.8, 0, 0, .8, .56, 2.1]], o: { t: 'cama', n: 'Cama', y: .6, z: 1 } },
  catre: { c: [[-.45, .3, .05, .45, .42, 1.95, T.LONA, VER, 1], [-.45, 0, .1, -.4, .3, .16, T.METAL, GRI], [.4, 0, .1, .45, .3, .16, T.METAL, GRI], [-.45, 0, 1.8, -.4, .3, 1.86, T.METAL, GRI], [.4, 0, 1.8, .45, .3, 1.86, T.METAL, GRI]], s: [[-.45, 0, 0, .45, .42, 1.95]], o: { t: 'cama', n: 'Catre', y: .45, z: 1 } },
  buro: { c: [[-.25, 0, 0, .25, .55, .42, T.TABLA, MAD, 1], [-.21, .3, .42, .21, .48, .44, T.TABLA, MADO, 1]], s: [[-.25, 0, 0, .25, .55, .44]], o: { t: 'cont', n: 'Buró', y: .45, z: .4, l: 'casa', p: 3 } },
  ropero: { c: [[-.7, 0, 0, .7, 2, .6, T.TABLA, MAD, 1.6], [-.66, .1, .6, -.02, 1.92, .63, T.PANEL, MADO, 1.4], [.02, .1, .6, .66, 1.92, .63, T.PANEL, MADO, 1.4]], s: [[-.7, 0, 0, .7, 2, .63]], o: { t: 'cont', n: 'Ropero', y: 1.1, z: .6, l: 'ropa', p: 6 } },
  comoda: { c: [[-.6, 0, 0, .6, .85, .45, T.TABLA, MAD, 1.4], [-.55, .1, .45, .55, .4, .47, T.TABLA, MADO, 1.2], [-.55, .46, .45, .55, .78, .47, T.TABLA, MADO, 1.2]], s: [[-.6, 0, 0, .6, .85, .47]], o: { t: 'cont', n: 'Cómoda', y: .6, z: .45, l: 'casa', p: 5 } },
  sofa: { c: [[-1, 0, .02, 1, .42, .85, T.CUERO, ROJ, 1.4], [-1, .42, .02, 1, .9, .25, T.CUERO, ROJ, 1.4], [-1, .42, .02, -.82, .62, .85, T.CUERO, ROJ, 1.4], [.82, .42, .02, 1, .62, .85, T.CUERO, ROJ, 1.4]], s: [[-1, 0, 0, 1, .42, .85], [-1, .42, 0, 1, .9, .25]], o: { t: 'cont', n: 'Sofá', y: .5, z: .7, l: 'sofa', p: 4 } },
  tele: { c: [[-.5, 0, .02, .5, .5, .45, T.TABLA, MADO, 1.2], [-.34, .5, .05, .34, 1, .45, T.TABLA, MAD, 1], [-.28, .56, .45, .14, .94, .47, T.BLANCO, W(.1, .13, .12), 0]], s: [[-.5, 0, 0, .5, 1, .47]] },
  librero: { c: [[-.6, 0, 0, .6, 1.9, .3, T.TABLA, MADO, 1.4], [-.56, .06, .3, .56, 1.84, .31, T.ANAQUEL, W(.8, .7, .6), 0]], s: [[-.6, 0, 0, .6, 1.9, .31]], o: { t: 'cont', n: 'Librero', y: 1.1, z: .3, l: 'libros', p: 5 } },
  estufa: { c: [[-.38, 0, 0, .38, .9, .6, T.ACERO, BLA, 1.2], [-.3, .2, .6, .3, .62, .615, T.BLANCO, OSC, 0], [-.38, .9, 0, .38, 1.1, .06, T.ACERO, BLA, 1], [-.26, .9, .14, -.06, .93, .34, T.BLANCO, OSC, 0], [.06, .9, .14, .26, .93, .34, T.BLANCO, OSC, 0]], s: [[-.38, 0, 0, .38, .93, .6]], o: { t: 'cocina', n: 'Estufa', y: .8, z: .5 } },
  refri: { c: [[-.38, 0, .02, .38, 1.75, .68, T.ACERO, W(.75, .85, .78), 2], [-.36, 1.2, .68, .36, 1.73, .7, T.ACERO, BLA, 2], [-.36, .06, .68, .36, 1.16, .7, T.ACERO, BLA, 2], [.26, .7, .7, .31, 1.1, .74, T.METAL, CRO]], s: [[-.38, 0, 0, .38, 1.75, .72]], o: { t: 'cont', n: 'Refrigerador', y: 1, z: .65, l: 'comida', p: 6 } },
  gabinete: { c: [[-.8, 0, 0, .8, .86, .55, T.TABLA, W(.6, .68, .6), 1.4], [-.82, .86, 0, .82, .91, .6, T.HORMIGON, BLA, 2], [-.8, 1.4, 0, .8, 2.05, .32, T.TABLA, W(.6, .68, .6), 1.4]], s: [[-.82, 0, 0, .82, .91, .6]], o: { t: 'cont', n: 'Gabinete', y: 1, z: .4, l: 'comida', p: 6 } },
  fregadero: { c: [[-.6, 0, 0, .6, .84, .55, T.TABLA, W(.6, .68, .6), 1.4], [-.62, .84, 0, .62, .9, .58, T.ACERO, CRO, 1.5], [-.04, .9, .06, .04, 1.18, .12, T.METAL, CRO], [-.03, 1.12, .06, .03, 1.18, .3, T.METAL, CRO]], s: [[-.62, 0, 0, .62, .9, .58]], o: { t: 'agua', n: 'Fregadero', y: .95, z: .4 } },
  lavabo: { c: [[-.1, 0, .05, .1, .7, .25, T.AZULEJO, BLA, 1], [-.28, .7, 0, .28, .88, .46, T.BLANCO, BLA, 0], [-.03, .88, .03, .03, 1.05, .16, T.METAL, CRO]], s: [[-.28, 0, 0, .28, .88, .46]], o: { t: 'agua', n: 'Lavabo', y: .9, z: .35 } },
  botiquin: { c: [[-.25, 1.3, 0, .25, 1.85, .14, T.BLANCO, BLA, 0], [-.04, 1.44, .14, .04, 1.7, .15, T.BLANCO, ROJ, 0], [-.13, 1.53, .14, .13, 1.61, .15, T.BLANCO, ROJ, 0]], s: [], o: { t: 'cont', n: 'Botiquín', y: 1.55, z: .12, l: 'medico', p: 3 } },
  wc: { c: [[-.2, 0, .18, .2, .4, .68, T.BLANCO, BLA, 0], [-.23, .4, .16, .23, .45, .7, T.BLANCO, W(.7, .66, .58), 0], [-.23, .35, 0, .23, .85, .18, T.BLANCO, BLA, 0]], s: [[-.23, 0, 0, .23, .45, .7]] },
  tina: { c: [[-.85, 0, .02, .85, .5, .1, T.BLANCO, BLA, 0], [-.85, 0, .72, .85, .5, .8, T.BLANCO, BLA, 0], [-.85, 0, .1, -.77, .5, .72, T.BLANCO, BLA, 0], [.77, 0, .1, .85, .5, .72, T.BLANCO, BLA, 0], [-.77, 0, .1, .77, .12, .72, T.BLANCO, W(.5, .42, .32), 0]], s: [[-.85, 0, 0, .85, .5, .8]] },
  anaquel: { c: [[-1.1, 0, 0, 1.1, 2, .36, T.TABLA, MADO, 1.4], [-1.06, .04, .36, 1.06, 1.96, .37, T.ANAQUEL, W(.95, .9, .85), 0]], s: [[-1.1, 0, 0, 1.1, 2, .38]], o: { t: 'cont', n: 'Anaquel', y: 1.1, z: .35, l: '*', p: 6 } },
  mostrador: { c: [[-1.1, 0, .9, 1.1, 1, 1.45, T.PANEL, MADO, 1.4], [-1.15, 1, .86, 1.15, 1.06, 1.5, T.TABLA, MAD, 1.6], [-.75, 1.06, 1, -.3, 1.36, 1.38, T.ACERO, W(.5, .42, .3), 0]], s: [[-1.15, 0, .86, 1.15, 1.06, 1.5]], o: { t: 'registradora', n: 'Caja registradora', x: -.5, y: 1.2, z: 1.2, l: 'dinero', p: 2 } },
  nevera: { c: [[-.65, 0, .02, .65, 1.95, .7, T.ACERO, W(.6, .3, .25), 2], [-.58, .3, .7, .58, 1.6, .715, T.BLANCO, W(.12, .2, .2), 0], [-.6, 1.65, .7, .6, 1.92, .72, T.BLANCO, W(.85, .25, .15), 0]], s: [[-.65, 0, 0, .65, 1.95, .72]], o: { t: 'cont', n: 'Hielera de refrescos', y: 1.1, z: .7, l: 'bebida', p: 5 } },
  maquina: { c: [[-.45, 0, .02, .45, 1.85, .75, T.ACERO, ROJ, 2], [-.36, .7, .75, .2, 1.7, .765, T.BLANCO, W(.9, .65, .3), 0], [-.3, .2, .75, .15, .45, .765, T.BLANCO, OSC, 0]], s: [[-.45, 0, 0, .45, 1.85, .77]], o: { t: 'maquina', n: 'Máquina de Núcleo Cola', y: 1.1, z: .75, l: 'bebida', p: 3 }, luz: [0, 1.2, .9] },
  barra: { c: [[-1.7, 0, 1, 1.7, 1.02, 1.5, T.PANEL, ROJ, 1.4], [-1.75, 1.02, .95, 1.75, 1.1, 1.58, T.TABLA, MADO, 1.8]], s: [[-1.75, 0, .95, 1.75, 1.1, 1.58]] },
  botellas: { c: [[-1.2, .9, 0, 1.2, 2.2, .3, T.TABLA, MADO, 1.4], [-1.16, .94, .3, 1.16, 2.16, .31, T.ANAQUEL, W(.7, .95, .7), 0], [-1.2, 0, 0, 1.2, .9, .4, T.PANEL, MADO, 1.4]], s: [[-1.2, 0, 0, 1.2, 2.2, .4]], o: { t: 'cont', n: 'Botellero', y: 1.3, z: .35, l: 'alcohol', p: 5 } },
  rocola: (() => { // mueble de arco con tubos de luz, tarjetas de títulos, teclas y rejilla
    const C = [[-.43, 0, .03, .43, .15, .57, T.TABLA, MADO, 1.2], [-.40, .15, .04, .40, 1.02, .52, T.TABLA, W(.56, .2, .11), 1.2]], N = 9, R = .4; for (let i = 0; i < N; i++) { const y = R * i / N, w = Math.sqrt(R * R - (y + R / N * .5) ** 2); C.push([-w, 1.02 + y, .05, w, 1.02 + y + R / N, .51, T.TABLA, W(.56, .2, .11), 1.2]); }
    C.push([-.29, .2, .52, .29, .66, .53, T.METAL, W(.75, .55, .24), .6]); for (let i = -3; i <= 3; i++) C.push([i * .085 - .012, .19, .53, i * .085 + .012, .67, .552, T.METAL, CRO, .5]); // rejilla de la bocina
    C.push([-.3, .71, .52, .3, .735, .6, T.METAL, CRO, .5]); for (let i = 0; i < 10; i++) C.push([-.272 + i * .055, .735, .53, -.228 + i * .055, .765, .585, T.BLANCO, i % 5 === 2 ? W(.8, .2, .12) : W(.92, .87, .74), 1]); // teclas
    C.push([-.29, .8, .52, .29, 1.03, .53, T.BLANCO, W(.9, .5, .2), 0, 3]); for (let i = 0; i < 4; i++) for (const x of [-.275, .01]) C.push([x, .812 + i * .054, .53, x + .265, .855 + i * .054, .538, T.BLANCO, W(.93, .86, .7), 0, 1.6], [x + .02, .831 + i * .054, .538, x + .245, .835 + i * .054, .541, T.BLANCO, W(.7, .16, .1), 0]); // tarjetas
    C.push([-.24, 1.06, .51, .24, 1.2, .52, T.BLANCO, W(.1, .07, .06), 0], [-.17, 1.2, .51, .17, 1.27, .52, T.BLANCO, W(.1, .07, .06), 0], [.31, .74, .52, .35, .82, .55, T.METAL, CRO, .5]);
    const a = W(1, .62, .2), b = W(1, .3, .12), v = W(.42, .85, .5);
    return { c: C, tub: [[-.365, .19, .535, .034, .83, a, 13], [.365, .19, .535, .034, .83, a, 13], [-.312, .69, .53, .012, .33, CRO], [.312, .69, .53, .012, .33, CRO]], arc: [[1.02, .535, .365, .034, [a, b, a, v, a, b, a, v, a, b, a, a], 13, 12], [1.02, .53, .312, .012, [CRO], 0, 12]], dis: [0, 1.12, .53, .1], s: [[-.43, 0, 0, .43, 1.42, .6]], o: { t: 'rocola', n: 'Rocola', y: 1, z: .6 }, luz: [0, 1.5, 1.7] };
  })(),
  vitrina: { c: [[-1.1, .5, 0, 1.1, 2.1, .1, T.PANEL, MADO, 1.4], [-.95, 1.75, .1, .7, 1.83, .15, T.ACERO, OSC, 1], [-.4, 1.67, .1, -.3, 1.76, .15, T.METAL, OSC], [-.8, 1.35, .1, .85, 1.43, .15, T.TABLA, MAD, 1], [-.9, .95, .1, .5, 1.03, .15, T.METAL, GRI], [-1.1, 0, 0, 1.1, .5, .45, T.TABLA, MADO, 1.4]], s: [[-1.1, 0, 0, 1.1, 2.1, .2]], o: { t: 'locker', n: 'Vitrina de armas', y: 1.3, z: .2, l: 'armas', p: 3 } },
  locker: { c: [[-.6, 0, 0, .6, 1.85, .5, T.PUERTAM, VER, 0], [-.01, .03, .5, .01, 1.82, .51, T.BLANCO, OSC, 0]], s: [[-.6, 0, 0, .6, 1.85, .51]], o: { t: 'locker', n: 'Locker', y: 1.1, z: .5, l: 'militar', p: 4 } },
  escritorio: { c: [[-.8, .7, .1, .8, .76, .85, T.TABLA, MAD, 1.6], [-.78, 0, .12, -.38, .7, .82, T.METAL, GRI, 1], [.72, 0, .12, .78, .7, .82, T.METAL, GRI, 1], [.1, .76, .3, .5, .79, .6, T.PAPEL, BLA, 0]], s: [[-.8, 0, .1, .8, .76, .85]], o: { t: 'cont', n: 'Escritorio', x: -.5, y: .7, z: .8, l: 'oficina', p: 4 } },
  terminal: { c: [[-.7, .7, .1, .7, .76, .8, T.METAL, GRI, 1.6], [-.68, 0, .12, -.6, .7, .78, T.METAL, GRI, 1], [.6, 0, .12, .68, .7, .78, T.METAL, GRI, 1], [-.28, .76, .16, .28, 1.24, .6, T.METAL, W(.5, .52, .42), 1], [-.22, .84, .6, .22, 1.18, .61, T.BLANCO, W(.25, 1, .4), 0, 40], [-.25, .76, .64, .25, .8, .78, T.METAL, OSC, 1]], s: [[-.7, 0, .1, .7, 1.24, .8]], o: { t: 'term', n: 'Terminal', y: 1, z: .6 } },
  archivero: { c: [[-.5, 0, 0, 0, 1.35, .6, T.METAL, VER, 1.2], [.02, 0, 0, .5, 1.35, .6, T.METAL, GRI, 1.2], [-.46, .92, .6, -.04, 1.3, .62, T.METAL, VER, 1], [-.46, .48, .6, -.04, .86, .62, T.METAL, VER, 1], [.06, .48, .6, .46, .86, .62, T.METAL, GRI, 1]], s: [[-.5, 0, 0, .5, 1.35, .62]], o: { t: 'cont', n: 'Archivero', y: 1, z: .6, l: 'oficina', p: 4 } },
  caja: { c: [[-.42, 0, 0, .42, .95, .7, T.ACERO, W(.4, .42, .38), 1.4], [-.36, .06, .7, .36, .89, .73, T.PUERTAM, W(.55, .56, .5), 0], [-.09, .4, .73, .09, .58, .78, T.METAL, CRO, 0]], s: [[-.42, 0, 0, .42, .95, .75]], o: { t: 'caja', n: 'Caja fuerte', y: .6, z: .75, l: 'tesoro', p: 3 } },
  camilla: { c: [[-.42, .55, .05, .42, .7, 2, T.COLCHON, W(.8, .9, .85), 0], [-.4, 0, .1, -.35, .55, .15, T.METAL, CRO], [.35, 0, .1, .4, .55, .15, T.METAL, CRO], [-.4, 0, 1.85, -.35, .55, 1.9, T.METAL, CRO], [.35, 0, 1.85, .4, .55, 1.9, T.METAL, CRO], [-.42, .7, .02, .42, 1, .06, T.METAL, CRO]], s: [[-.42, 0, 0, .42, .7, 2]], o: { t: 'cama', n: 'Camilla', y: .75, z: 1 } },
  gabmed: { c: [[-.5, 0, 0, .5, 1.8, .4, T.ACERO, BLA, 1.6], [-.45, .85, .4, .45, 1.72, .41, T.ANAQUEL, W(.9, 1, 1), 0], [-.05, .3, .4, .05, .6, .42, T.BLANCO, ROJ, 0], [-.15, .4, .4, .15, .5, .42, T.BLANCO, ROJ, 0]], s: [[-.5, 0, 0, .5, 1.8, .42]], o: { t: 'cont', n: 'Gabinete médico', y: 1.1, z: .4, l: 'medico', p: 5 } },
  estante: { c: [[-1.2, 0, 0, -1.13, 2.4, .7, T.METAL, ROJ, 1], [1.13, 0, 0, 1.2, 2.4, .7, T.METAL, ROJ, 1], [-1.2, .3, 0, 1.2, .36, .7, T.TABLA, MAD, 1.5], [-1.2, 1.1, 0, 1.2, 1.16, .7, T.TABLA, MAD, 1.5], [-1.2, 1.9, 0, 1.2, 1.96, .7, T.TABLA, MAD, 1.5], [-1, .36, .08, -.4, .85, .6, T.TABLA, AMA, 1], [-.2, .36, .08, .3, .7, .6, T.LONA, VER, 1], [.2, 1.16, .08, .95, 1.65, .6, T.TABLA, MAD, 1], [-.9, 1.16, .08, -.2, 1.5, .6, T.METAL, AZU, 1]], s: [[-1.2, 0, 0, 1.2, 2.4, .7]], o: { t: 'cont', n: 'Estante', y: 1.2, z: .65, l: 'piezas', p: 7 } },
  banco: { c: [[-1, .82, .05, 1, .92, .8, T.TABLA, MAD, 1.6], [-.95, 0, .1, -.85, .82, .2, T.TABLA, MADO], [.85, 0, .1, .95, .82, .2, T.TABLA, MADO], [-.95, 0, .65, -.85, .82, .75, T.TABLA, MADO], [.85, 0, .65, .95, .82, .75, T.TABLA, MADO], [-.9, .25, .1, .9, .3, .75, T.TABLA, MADO, 1.5], [.5, .92, .4, .75, 1.12, .7, T.METAL, AZU, 0], [-1, 1.1, 0, 1, 1.9, .05, T.PANEL, MADO, 1.4], [-.6, 1.35, .05, -.52, 1.75, .08, T.METAL, CRO], [-.3, 1.4, .05, -.24, 1.75, .08, T.METAL, GRI], [.1, 1.3, .05, .5, 1.38, .08, T.METAL, ROJ]], s: [[-1, 0, 0, 1, .92, .8]], o: { t: 'banco', n: 'Banco de trabajo', y: 1, z: .5 } },
  tarima: { c: [[-.6, 0, .1, .6, .14, 1.3, T.TABLA, MAD, 1.2], [-.55, .14, .15, .55, 1.1, 1.25, T.TABLA, AMA, 1.1]], s: [[-.6, 0, .1, .6, 1.1, 1.3]], o: { t: 'cont', n: 'Cajón de madera', y: .9, z: 1.1, l: '*', p: 7, pal: 1 } },
  tambos: { c: [], tub: [[-.35, 0, .4, .29, .88, ROJ], [.32, 0, .38, .29, .88, VER], [0, 0, .95, .29, .88, AZU]], s: [[-.64, 0, .1, .61, .88, 1.2]], o: { t: 'cont', n: 'Tambos', y: .8, z: .8, l: 'quimico', p: 4 } },
  llantas: { c: [], tub: [[-.4, 0, .4, .33, .2, OSC], [-.4, .2, .4, .33, .2, OSC], [-.4, .4, .4, .33, .2, OSC], [.35, 0, .42, .33, .2, OSC], [.35, .2, .42, .33, .2, OSC]], s: [[-.73, 0, .08, .68, .55, .75]] },
  basura: { c: [], tub: [[0, 0, .3, .24, .7, GRI]], s: [[-.24, 0, .06, .24, .7, .54]], o: { t: 'cont', n: 'Bote de basura', y: .7, z: .3, l: 'basura', p: 5 } },
  lampara: { c: [[-.03, 0, .27, .03, 1.4, .33, T.METAL, MADO]], tub: [[0, 1.35, .3, .2, .3, AMA]], s: [], sx: [[-.1, 0, .2, .1, 1.35, .4], [-.2, 1.35, .1, .2, 1.65, .5]] },
  alacran: { c: [], s: [] },
  tragamonedas: { c: [[-.35, 0, .05, .35, 1.5, .65, T.ACERO, ROJ, 1.4], [-.28, .85, .65, .28, 1.25, .67, T.BLANCO, W(.95, .75, .35), 0, 14], [.35, .8, .3, .4, 1.2, .36, T.METAL, CRO], [-.35, 1.5, .1, .35, 1.75, .6, T.BLANCO, AMA, 0, 14]], s: [[-.35, 0, .05, .4, 1.75, .67]], o: { t: 'tragamonedas', n: 'Tragamonedas', y: 1.1, z: .65 } },
  butacas: { c: [[-1.4, 0, .5, 1.4, .42, 1, T.CUERO, ROJ, 1.4], [-1.4, .42, .4, 1.4, 1, .52, T.CUERO, ROJ, 1.4]], s: [[-1.4, 0, .4, 1.4, .45, 1], [-1.4, .42, .4, 1.4, 1, .52]] },
  consola: { c: [[-1.2, 0, .1, 1.2, .8, .8, T.METAL, W(.45, .5, .4), 1.4], [-1.2, .8, .1, 1.2, 1.7, .35, T.METAL, W(.45, .5, .4), 1.4], [-1, 1, .35, -.3, 1.5, .37, T.BLANCO, W(.9, .6, .2), 0, 26], [-.1, 1, .35, .3, 1.5, .37, T.BLANCO, W(.2, .9, .5), 0, 26], [.5, 1.1, .35, 1, 1.4, .37, T.BLANCO, W(.8, .2, .1), 0, 18]], s: [[-1.2, 0, .1, 1.2, 1.7, .8]], o: { t: 'radio', n: 'Consola de radio', y: 1.2, z: .5 } },
  nucleo: { c: [[-.5, 0, .3, .5, .8, 1.3, T.METAL, OSC, 1.2], [-.36, .8, .44, .36, .9, 1.16, T.METAL, AMA, 1]], tub: [[0, .9, .8, .16, .55, W(.4, 1, .75), 120]], s: [[-.5, 0, .3, .5, 1.4, 1.3]], o: { t: 'nucleo', n: 'Núcleo de poder', y: 1.2, z: 1.1 }, luz: [0, 1.5, .9] },
  // Al centro del cuarto (z medido desde el centro)
  mesa: { cen: 1, c: [[-.7, .72, -.45, .7, .78, .45, T.TABLA, MAD, 1.6], [-.62, 0, -.38, -.54, .72, -.3, T.TABLA, MADO], [.54, 0, -.38, .62, .72, -.3, T.TABLA, MADO], [-.62, 0, .3, -.54, .72, .38, T.TABLA, MADO], [.54, 0, .3, .62, .72, .38, T.TABLA, MADO], [-.2, 0, .6, .2, .45, 1, T.TABLA, MADO, 1], [-.2, .45, .94, .2, .95, 1, T.TABLA, MADO, 1]], s: [[-.7, 0, -.45, .7, .78, .45]], sx: [[-.2, 0, .6, .2, .45, 1], [-.2, .45, .94, .2, .95, 1]] },
  gondola: { cen: 1, c: [[-1.2, 0, -.3, 1.2, 1.5, .3, T.METAL, BLA, 1.4], [-1.18, .1, .3, 1.18, 1.46, .31, T.ANAQUEL, W(.95, .9, .85), 0], [-1.18, .1, -.31, 1.18, 1.46, -.3, T.ANAQUEL, W(.95, .9, .85), 0]], s: [[-1.2, 0, -.31, 1.2, 1.5, .31]], o: { t: 'cont', n: 'Góndola', y: 1, z: .3, l: '*', p: 7 } },
  billar: { cen: 1, c: [[-1.1, .55, -.6, 1.1, .85, .6, T.TABLA, MADO, 1.4], [-1, .85, -.5, 1, .86, .5, T.LONA, W(.2, .5, .3), 1.4], [-1, 0, -.5, -.85, .55, -.35, T.TABLA, MADO], [.85, 0, -.5, 1, .55, -.35, T.TABLA, MADO], [-1, 0, .35, -.85, .55, .5, T.TABLA, MADO], [.85, 0, .35, 1, .55, .5, T.TABLA, MADO]], s: [[-1.1, 0, -.6, 1.1, .86, .6]] },
  cajas3: { cen: 1, c: [[-.7, 0, -.6, .3, .9, .4, T.TABLA, AMA, 1], [.35, 0, -.4, 1, .6, .3, T.TABLA, MAD, 1], [-.4, .9, -.4, .2, 1.45, .2, T.TABLA, MAD, 1]], s: [[-.7, 0, -.6, .3, .9, .4], [.35, 0, -.4, 1, .6, .3], [-.4, .9, -.4, .2, 1.45, .2]], o: { t: 'cont', n: 'Cajón de madera', y: .8, z: .4, l: '*', p: 7, pal: 1 } },
  alfombra: { cen: 1, c: [[-1.2, 0, -.9, 1.2, .026, .9, T.ALFOMBRA, W(.9, .5, .4), 1.4]], s: [] },
  autoviejo: { cen: 1, auto: 1, c: [], s: [[-.8, 0, -2, .8, 1.4, 2]] }
};

// Cuartos: piso, muro, muebles posibles [mueble, peso], centro, cuántos por celda
const CUARTOS = {
  sala: { p: T.DUELA, m: T.TAPIZ, f: [['sofa', 3], ['tele', 2], ['librero', 2], ['comoda', 1], ['lampara', 1]], c: ['alfombra', 'mesa'] },
  cocina: { p: T.AJEDREZ, m: T.AZULEJO, f: [['refri', 2], ['estufa', 2], ['gabinete', 3], ['fregadero', 2], ['basura', 1]], c: ['mesa'], req: ['refri', 'estufa', 'fregadero'] },
  recamara: { p: T.ALFOMBRA, m: T.TAPIZ, f: [['ropero', 3], ['buro', 3], ['comoda', 2], ['lampara', 1]], c: ['alfombra'], req: ['cama'] },
  bano: { p: T.AZULEJO, m: T.AZULEJO, f: [['tina', 1], ['botiquin', 2]], req: ['wc', 'lavabo', 'botiquin'] },
  pasillo: { p: T.ALFOMBRA, m: T.TAPIZ, f: [['basura', 1], ['maquina', .5], ['comoda', .4]], d: .3 },
  escalera: { p: T.CONCRETO, m: T.YESO, f: [] },
  abarrotes: { p: T.AJEDREZ, m: T.YESO, f: [['anaquel', 5], ['nevera', 2], ['maquina', .6]], c: ['gondola'], req: ['mostrador'], l: 'comida' },
  farmacia: { p: T.AZULEJO, m: T.YESO, f: [['anaquel', 3], ['gabmed', 3]], c: ['gondola'], req: ['mostrador', 'gabmed'], l: 'medico' },
  cantina: { p: T.DUELA, m: T.PANEL, f: [['botellas', 2], ['rocola', .8], ['tragamonedas', 1], ['sofa', 1]], c: ['mesa', 'billar', 'mesa'], req: ['barra', 'botellas'], l: 'alcohol' },
  armeria: { p: T.DUELA, m: T.PANEL, f: [['vitrina', 3], ['locker', 1], ['anaquel', 1]], c: ['gondola'], req: ['mostrador', 'vitrina', 'banco'], l: 'balas' },
  taller: { p: T.HORMIGON, m: T.HORMIGON, f: [['estante', 3], ['llantas', 2], ['tambos', 2]], c: ['cajas3', 'autoviejo'], req: ['banco'], l: 'piezas' },
  loncheria: { p: T.AJEDREZ, m: T.TURQUESA, f: [['sofa', 3], ['maquina', 1], ['rocola', 1]], c: ['mesa'], req: ['barra', 'rocola'], l: 'comida' },
  barberia: { p: T.AJEDREZ, m: T.AZULEJO, f: [['lavabo', 2], ['anaquel', 1], ['sofa', 1]], c: ['mesa'], req: ['mostrador'], l: 'ropa' },
  mercado: { p: T.CONCRETO, m: T.YESO, f: [['anaquel', 3], ['tarima', 2], ['nevera', 1]], c: ['gondola', 'cajas3'], req: ['mostrador'], l: 'comida' },
  oficina: { p: T.ALFOMBRA, m: T.YESO, f: [['escritorio', 4], ['archivero', 3], ['librero', 1]], c: ['mesa'], l: 'oficina' },
  computo: { p: T.AZULEJO, m: T.YESO, f: [['archivero', 2], ['escritorio', 2]], req: ['terminal'], l: 'oficina' },
  boveda: { p: T.ACERO, m: T.ACERO, f: [['caja', 3], ['archivero', 1]], req: ['caja', 'caja'], cerr: 1, l: 'tesoro' },
  recepcion: { p: T.ALFOMBRA, m: T.PANEL, f: [['sofa', 3], ['maquina', 1], ['librero', 1]], c: ['alfombra'], req: ['mostrador'], l: 'oficina' },
  hospital: { p: T.AZULEJO, m: T.AZULEJO, f: [['gabmed', 2], ['lavabo', 1], ['archivero', 1]], req: ['camilla', 'gabmed'], l: 'medico' },
  policia: { p: T.CONCRETO, m: T.YESO, f: [['escritorio', 3], ['archivero', 2]], req: ['mostrador'], l: 'balas' },
  arsenal: { p: T.HORMIGON, m: T.HORMIGON, f: [['locker', 4], ['estante', 1]], req: ['locker', 'vitrina', 'locker'], cerr: 1, l: 'militar' },
  bodega: { p: T.HORMIGON, m: T.LAMINA, f: [['estante', 4], ['tarima', 3], ['tambos', 1]], c: ['cajas3', 'gondola', 'cajas3'], req: ['banco'], l: 'piezas' },
  almacen: { p: T.HORMIGON, m: T.YESO, f: [['estante', 3], ['tarima', 3], ['locker', .6]], cerr: .5, l: '*' },
  casino: { p: T.ALFOMBRA, m: T.PANEL, f: [['tragamonedas', 6], ['barra', .4]], c: ['billar', 'mesa'], req: ['tragamonedas', 'tragamonedas', 'mostrador'], l: 'dinero' },
  cine: { p: T.ALFOMBRA, m: T.PANEL, f: [['butacas', 3], ['basura', 1]], c: ['butacas'], l: 'basura' },
  radio: { p: T.DUELA, m: T.PANEL, f: [['archivero', 2], ['escritorio', 1], ['estante', 1]], req: ['consola'], l: 'piezas' },
  nucleo: { p: T.ACERO, m: T.ACERO, f: [['estante', 1], ['locker', 1]], req: ['nucleo', 'consola', 'terminal'], l: 'militar' },
  cuartel: { p: T.HORMIGON, m: T.HORMIGON, f: [['locker', 2], ['estante', 1]], req: ['catre', 'locker'], l: 'militar' },
  granero: { p: T.TIERRA, m: T.TABLA, f: [['tarima', 3], ['estante', 2], ['tambos', 1]], c: ['cajas3'], req: ['banco'], l: 'piezas' },
  mina: { p: T.TIERRA, m: T.ROCA, f: [['tarima', 2], ['tambos', 2], ['estante', 1]], c: ['cajas3'], req: ['banco'], l: 'quimico' }
};
// Usos → distribución. modo: tienda | pasillo | libre
// Edificios donde siempre hay banco de trabajo en la planta baja, y en qué cuarto se busca primero
const BANCO = { taller: ['taller', 'almacen'], bodega: ['bodega', 'almacen'], armeria: ['armeria'], granero: ['granero'], mina: ['mina', 'almacen'], policia: ['policia', 'cuartel', 'computo'], gasolinera: ['almacen', 'abarrotes'], cuartel: ['cuartel', 'oficina'], campamento: ['almacen', 'cuartel'] };
const USOS = {
  casa: { m: 'libre', k: ['sala', 'cocina', 'recamara', 'bano', 'recamara', 'sala'], alto: ['recamara', 'recamara', 'bano', 'recamara'], v: .55 },
  deptos: { m: 'pasillo', k: ['sala', 'cocina', 'recamara', 'bano', 'recamara', 'sala'], v: .7, rot: 21 },
  hotel: { m: 'pasillo', k: ['recepcion', 'cantina', 'oficina', 'almacen'], alto: ['recamara', 'bano', 'recamara', 'recamara'], v: .75, rot: 9 },
  motel: { m: 'libre', k: ['recepcion', 'recamara', 'recamara', 'bano', 'recamara', 'recamara', 'recamara'], v: .6, rot: 8 },
  oficina: { m: 'pasillo', k: ['recepcion', 'oficina', 'computo', 'oficina', 'bano'], alto: ['oficina', 'computo', 'oficina', 'almacen', 'oficina', 'boveda'], v: .8, rot: 11 },
  banco: { m: 'tienda', k: ['recepcion', 'boveda', 'computo', 'oficina'], alto: ['oficina', 'computo', 'boveda'], v: .5, rot: 4 },
  hospital: { m: 'pasillo', k: ['recepcion', 'hospital', 'hospital', 'almacen', 'farmacia'], alto: ['hospital', 'hospital', 'computo', 'bano'], v: .75, rot: 5 },
  policia: { m: 'tienda', k: ['policia', 'arsenal', 'computo', 'cuartel'], alto: ['oficina', 'cuartel', 'arsenal'], v: .45, rot: 6 },
  casino: { m: 'tienda', k: ['casino', 'boveda', 'cantina', 'bano'], alto: ['recamara', 'casino', 'boveda'], v: .4, rot: 15 },
  cine: { m: 'tienda', k: ['cine', 'almacen', 'bano'], alto: ['cine', 'oficina'], v: .15, rot: 18 },
  abarrotes: { m: 'tienda', k: ['abarrotes', 'almacen', 'bano'], alto: ['sala', 'cocina', 'recamara', 'bano'], v: .5, rot: 0, esc: 1 },
  farmacia: { m: 'tienda', k: ['farmacia', 'almacen', 'bano'], alto: ['sala', 'recamara', 'bano'], v: .5, rot: 1, esc: 1 },
  cantina: { m: 'tienda', k: ['cantina', 'almacen', 'cocina', 'bano'], alto: ['recamara', 'recamara', 'bano'], v: .5, rot: 2, esc: 1 },
  armeria: { m: 'tienda', k: ['armeria', 'arsenal', 'bano'], alto: ['sala', 'recamara', 'cocina'], v: .3, rot: 3, esc: 1, dura: 1 },
  taller: { m: 'tienda', k: ['taller', 'almacen', 'oficina'], alto: ['oficina', 'almacen'], v: .4, rot: 10 },
  loncheria: { m: 'tienda', k: ['loncheria', 'cocina', 'bano'], alto: ['sala', 'recamara', 'bano'], v: .7, rot: 13, esc: 1 },
  barberia: { m: 'tienda', k: ['barberia', 'almacen', 'bano'], alto: ['sala', 'recamara', 'cocina'], v: .5, rot: 14, esc: 1 },
  mercado: { m: 'tienda', k: ['mercado', 'almacen', 'cocina'], alto: ['almacen', 'oficina'], v: .5, rot: 17, esc: 1 },
  gasolinera: { m: 'tienda', k: ['abarrotes', 'almacen', 'bano'], v: .6, rot: 7, esc: 1 },
  bodega: { m: 'libre', k: ['bodega', 'oficina', 'almacen', 'bodega'], v: .25, rot: 12, gran: 1 },
  cuartel: { m: 'libre', k: ['cuartel', 'arsenal', 'oficina'], v: .35, rot: 23 },
  radio: { m: 'libre', k: ['radio', 'cuartel', 'almacen', 'oficina'], alto: ['radio', 'oficina', 'computo', 'cuartel'], v: .4, rot: 16 },
  campamento: { m: 'libre', k: ['cuartel', 'almacen', 'cocina'], v: .3 },
  granero: { m: 'libre', k: ['granero'], v: .2, gran: 1 },
  mina: { m: 'libre', k: ['mina', 'mina', 'almacen'], v: .1, rot: 20 },
  bunker: { m: 'libre', k: ['cuartel', 'arsenal', 'computo', 'boveda', 'recamara', 'cocina'], v: 0, dura: 1 }
};

const MURO = { t: 'muro' };
// ── Distribución completa del edificio (determinista) ──
function disenar(e) {
  if (e.D) return e.D;
  const r = Azar(e.sem), { w, d, pisos } = e, U = USOS[e.uso] || USOS.casa, D = { pis: [], puertas: [], vents: [], esc: null };
  if (pisos > 1) {
    const si = w >= 6 && r.si(.5) ? r.ent(1, w - 2) : r.si(.5) ? 0 : w - 1;
    D.esc = { si, sj: r.ent(1, Math.max(1, d - 3)), lado: si === 0 ? 1 : si === w - 1 ? -1 : r.si(.5) ? 1 : -1 };
  }
  const E = D.esc, ew = w + 1;
  const esPozo = (i, j) => E && i === E.si && (j === E.sj || j === E.sj + 1);
  // Puerta de calle: celda central del frente que no sea el pozo
  const F = e.frente, nF = F % 2 ? d : w; let pf = nF >> 1;
  const cel = (F_, n) => F_ === 0 ? [n, 0] : F_ === 2 ? [n, d - 1] : F_ === 1 ? [w - 1, n] : [0, n];
  for (let k = 0; k < nF && esPozo(...cel(F, pf)); k++) pf = (pf + 1) % nF;
  for (let f = 0; f < pisos; f++) {
    const g = new Int8Array(w * d).fill(0); let n = 1; const kk = f && U.alto ? U.alto : U.k;
    if (U.m === 'pasillo' && w >= 4 && d >= 4) {
      const jc = d >> 1; for (let i = 0; i < w; i++) g[i + jc * w] = 100;
      for (const [a, b] of [[0, jc], [jc + 1, d]]) { let i = 0; while (i < w) { let q = r.si(.55) ? 2 : 1; if (w - i - q === 1 && r.si(.6)) q++; q = Math.min(q, w - i); for (let u = i; u < i + q; u++) for (let v = a; v < b; v++) g[u + v * w] = n; n++; i += q; } }
    } else if (U.m === 'tienda' && f === 0 && (F % 2 ? w : d) >= 3) {
      const fondo = F === 0 ? d - 1 : F === 1 ? 0 : F === 2 ? 0 : w - 1; const L = F % 2 ? d : w; let i = 0;
      while (i < L) { let q = Math.min(L - i, r.ent(1, 3)); if (L - i - q === 1) q++; for (let u = i; u < i + q; u++) { const [a, b] = F % 2 ? [fondo, u] : [u, fondo]; g[a + b * w] = n; } n++; i += q; }
    } else {
      const parte = (x0, z0, x1, z1) => {
        const a = x1 - x0, b = z1 - z0, max = U.gran ? 40 : e.uso === 'casa' ? 4 : 6;
        if (a * b <= max && (a * b <= 2 || r.si(.75)) || a * b <= 1) { const id = n++; for (let i = x0; i < x1; i++) for (let j = z0; j < z1; j++) g[i + j * w] = id; return; }
        if (a >= b && a > 1) { const c = x0 + r.ent(1, a - 1); parte(x0, z0, c, z1); parte(c, z0, x1, z1); } else if (b > 1) { const c = z0 + r.ent(1, b - 1); parte(x0, z0, x1, c); parte(x0, c, x1, z1); }
      };
      parte(0, 0, w, d);
    }
    for (let j = 0; j < d; j++) for (let i = 0; i < w; i++) if (esPozo(i, j)) g[i + j * w] = -1;
    // Reetiquetar por inundación (el pozo pudo partir cuartos)
    const id = new Int8Array(w * d).fill(-2), R = [];
    for (let s = 0; s < w * d; s++) {
      if (id[s] !== -2) continue; if (g[s] === -1) { id[s] = -1; continue; }
      const c = { id: R.length, cel: [], pas: g[s] === 100 }, pila = [s]; id[s] = c.id;
      while (pila.length) { const q = pila.pop(), i = q % w, j = q / w | 0; c.cel.push([i, j]); for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) if (a >= 0 && b >= 0 && a < w && b < d) { const t = a + b * w; if (id[t] === -2 && g[t] === g[s]) { id[t] = c.id; pila.push(t); } } }
      R.push(c);
    }
    // Tipos: la primera sala es la de la puerta principal
    const cp = cel(F, pf), rp = id[cp[0] + cp[1] * w]; const orden = R.filter(c => !c.pas && (f > 0 || c.id !== rp)).sort((a, b) => b.cel.length - a.cel.length);
    let q = 0; if (f === 0 && !R[rp].pas) { R[rp].t = kk[0]; q = 1; } else if (f === 0 && R[rp].pas) q = 0;
    for (const c of orden) { let t = kk[q % kk.length]; if (q >= kk.length && (t === 'boveda' || t === 'arsenal')) t = 'almacen'; if (c.cel.length > 2 && t === 'bano') { q++; t = kk[q % kk.length]; } c.t = t; q++; }
    R.forEach(c => { if (c.pas) c.t = 'pasillo'; });
    if (e.uso === 'radio' && e.principal && f === pisos - 1) { const c = R.filter(c => c.t !== 'pasillo').sort((a, b) => b.cel.length - a.cel.length)[0]; c.t = 'nucleo'; }
    if (U.esc && f === 0 && R[rp].t === kk[0]) R[rp].frente = 1;
    // Muros
    const vx = new Array(ew * d).fill(null), vz = new Array(w * (d + 1)).fill(null), en = new Map();
    const lig = (a, b, k) => { const u = Math.min(a, b) * 64 + Math.max(a, b); if (!en.has(u)) en.set(u, []); en.get(u).push(k); };
    for (let j = 0; j < d; j++) for (let i = 1; i < w; i++) { const a = id[i - 1 + j * w], b = id[i + j * w]; if (a !== b) { vx[i + j * ew] = MURO; if (a >= 0 && b >= 0) lig(a, b, [0, i, j]); } }
    for (let j = 1; j < d; j++) for (let i = 0; i < w; i++) { const a = id[i + (j - 1) * w], b = id[i + j * w]; if (a !== b) { vz[i + j * w] = MURO; if (a >= 0 && b >= 0) lig(a, b, [1, i, j]); } }
    const pone = ([o, i, j], v) => { if (o) vz[i + j * w] = v; else vx[i + j * ew] = v; };
    const uf = R.map((_, i) => i), raiz = a => { while (uf[a] !== a) a = uf[a]; return a; };
    const ps = [...en.entries()].map(([u, l]) => ({ a: u >> 6, b: u & 63, l, p: r() + (R[u >> 6].pas || R[u & 63].pas ? -1 : 0) })).sort((a, b) => a.p - b.p);
    for (const p of ps) {
      const A = raiz(p.a), B = raiz(p.b); const une = A !== B; if (!une && !r.si(.22)) continue; if (une) uf[A] = B;
      const k = r.de(p.l), ta = CUARTOS[R[p.a].t], tb = CUARTOS[R[p.b].t], cer = Math.max(ta.cerr || 0, tb.cerr || 0);
      if (!une && cer) continue;
      const hoja = cer || R[p.a].t === 'bano' || R[p.b].t === 'bano' || r.si(.6);
      if (hoja) { const pu = { t: 'puerta', c: 2 + r.ran(-.5, .5), an: 1.1, al: 2.15, f, k, llave: cer ? r.si(cer) : r.si(.1), dura: R[p.a].t === 'boveda' || R[p.b].t === 'boveda' || R[p.a].t === 'arsenal' || R[p.b].t === 'arsenal' ? 2 : 0, id: e.id + ':p' + D.puertas.length }; D.puertas.push(pu); pone(k, pu); }
      else pone(k, { t: 'arco', c: 2, an: r.si(.4) ? 2.4 : 1.3, al: 2.3 });
    }
    // Acceso a la escalera, alineado al descanso de cada piso
    if (E) { const jj = f % 2 ? E.sj + 1 : E.sj, i = E.lado > 0 ? E.si + 1 : E.si; vx[i + jj * ew] = { t: 'arco', c: f % 2 ? 4 - .85 : .85, an: 1.25, al: 2.25 }; }
    // Fachadas
    const ext = (o, i, j, ci, cj, fr) => {
      let v = MURO; const rm = id[ci + cj * w], tq = rm >= 0 ? R[rm] : null;
      if (f === 0 && fr === F && (F % 2 ? cj : ci) === pf) {
        v = { t: 'puerta', c: 2, an: e.uso === 'bodega' || e.uso === 'granero' || e.uso === 'taller' ? 2.2 : 1.25, al: 2.3, f, k: [o, i, j], llave: r.si(e.principal ? 1 : .45), dura: U.dura ? 1 : 0, ext: 1, id: e.id + ':p' + D.puertas.length }; D.puertas.push(v); D.pPrin = v;
      } else if (tq && U.esc && f === 0 && fr === F && tq.frente) { v = { t: 'vent', c: 2, an: 2.9, s: .55, al: 2.35, id: e.id + ':v' + D.vents.length, f, k: [o, i, j] }; D.vents.push(v); }
      else if (tq && r.si(U.v * (tq.t === 'bano' ? .4 : tq.t === 'boveda' || tq.t === 'arsenal' ? 0 : 1))) { const ch = tq.t === 'bano'; v = { t: 'vent', c: 2, an: ch ? .7 : 1.5, s: ch ? 1.5 : 1, al: ch ? 2.1 : 2.25, id: e.id + ':v' + D.vents.length, f, k: [o, i, j] }; D.vents.push(v); }
      return v;
    };
    for (let j = 0; j < d; j++) { vx[j * ew] = ext(0, 0, j, 0, j, 3); vx[w + j * ew] = ext(0, w, j, w - 1, j, 1); }
    for (let i = 0; i < w; i++) { vz[i] = ext(1, i, 0, i, 0, 0); vz[i + d * w] = ext(1, i, d, i, d - 1, 2); }
    D.pis.push({ id, R, vx, vz });
  }
  // Puerta trasera
  const G0 = D.pis[0], ob = (F + 2) % 4, nb = ob % 2 ? d : w, tr = r.ent(0, nb - 1), cb = cel(ob, tr);
  if (r.si(.6) && !esPozo(...cb) && e.uso !== 'bunker') {
    const k = ob === 0 ? [1, tr, 0] : ob === 2 ? [1, tr, d] : ob === 1 ? [0, w, tr] : [0, 0, tr];
    const ant = k[0] ? G0.vz[k[1] + k[2] * w] : G0.vx[k[1] + k[2] * ew]; if (ant.t === 'vent') D.vents.splice(D.vents.indexOf(ant), 1);
    const v = { t: 'puerta', c: 2, an: 1.15, al: 2.2, f: 0, k, llave: r.si(.6), dura: U.dura ? 1 : 0, ext: 1, id: e.id + ':pt' }; D.puertas.push(v);
    if (k[0]) G0.vz[k[1] + k[2] * w] = v; else G0.vx[k[1] + k[2] * ew] = v;
  }
  // Posición en el mundo de puertas y ventanas
  const lug = v => { const [o, i, j] = v.k, q = v.c; if (o) { v.x = e.x + i * 4 + q; v.z = e.z + j * 4 + (j === 0 ? GV / 2 : j === d ? -GV / 2 : 0); v.eje = 0; } else { v.z = e.z + j * 4 + q; v.x = e.x + i * 4 + (i === 0 ? GV / 2 : i === w ? -GV / 2 : 0); v.eje = 1; } v.y = e.y + v.f * e.H; v.ed = e; };
  Arq.abre(e, D); D.puertas.forEach(lug); D.vents.forEach(lug);
  e.D = D; return D;
}

// ── Caja de choque ──
const caj = (x0, y0, z0, x1, y1, z1, t, ref) => ({ x0, y0, z0, x1, y1, z1, t, ref, off: false, g: null });
// Rectángulos macizos de un tramo de muro de 4 m con hueco: [a0,a1,y0,y1]
function trozos(v, H) {
  if (v.t === 'muro') return [[0, 4, 0, H]];
  const a = v.c - v.an / 2, b = v.c + v.an / 2, s = v.s || 0, o = [[0, a, 0, H], [b, 4, 0, H], [a, b, v.al, H]];
  if (s) o.push([a, b, 0, s]); return o;
}

// Los armados son generadores: hacen exactamente lo mismo, pero se pueden repartir entre varios cuadros
const deUna = g => { let r; do r = g.next(); while (!r.done); return r.value; };
// El exterior se levanta en 31-fachadas.js con los modelos de 32-modelos.js

// ── Interior de un piso: malla propia + choques + objetos ──
const interiorPiso = (M, e, f) => deUna(armaPiso(M, e, f));
function* armaPiso(M, e, f) {
  const D = disenar(e), { w, d, H } = e, P = D.pis[f], ew = w + 1, yb = e.y + f * H, yt = yb + H, r = Azar(hash(e.sem, f, 71)), E = D.esc;
  const out = { col: [], objs: [], luces: [], cad: [] }, osc = .62, S = (x0, y0, z0, x1, y1, z1, t = 'cosa', ref = T.TABLA) => { const c = caj(x0, y0, z0, x1, y1, z1, t, ref); out.col.push(c); return c; };
  const C0 = (i, j) => CUARTOS[(P.R[P.id[i + j * w]] || { t: 'escalera' }).t] || CUARTOS.sala;
  // Pisos y techos
  for (let j = 0; j < d; j++) for (let i = 0; i < w; i++) {
    const x = e.x + i * 4, z = e.z + j * 4, q = P.id[i + j * w], c = C0(i, j), s = osc * (q < 0 ? .7 : 1);
    if (q < 0) {
      const z0 = e.z + E.sj * 4, arr = f % 2 ? z0 + 8 - DES : z0, tope = e.teja && f === e.pisos - 1;
      if (j === E.sj) { // descanso, peldaños y muro central: una vez por pozo
        if (f === 0) M.caja(x, yb - .02, z0, x + 4, yb, z0 + 8, T.CONCRETO, [s, s, s], 4, 3);
        else { M.caja(x, yb - .2, arr, x + 4, yb, arr + DES, T.CONCRETO, [s, s, s], 63, 3); S(x, yb - .2, arr, x + 4, yb, arr + DES, 'losa', T.HORMIGON); }
        const li = f % 2 ? x + 2 : x, l0 = li + (f % 2 ? .08 : GV), l1 = li + (f % 2 ? 2 - GV : 1.92), ta = (8 - 2 * DES) / PEL;
        // Con techo de teja no hay azotea a donde subir: ese lado lleva piso y queda de bodega
        if (tope) { const a = f % 2 ? z0 : z0 + DES, b = f % 2 ? z0 + 8 - DES : z0 + 8, u = f % 2 ? x + 1.92 : x; M.caja(u, yb - .2, a, u + 2.08, yb, b, T.CONCRETO, [s, s, s], 63, 3); S(u, yb - .2, a, u + 2.08, yb, b, 'losa', T.HORMIGON); }
        else for (let k = 0; k < PEL; k++) { const h = yb + (k + 1) * H / PEL, a = f % 2 ? z0 + 8 - DES - (k + 1) * ta : z0 + DES + k * ta, bajo = f === 0 ? yb : h - H / PEL - .22; M.caja(l0, Math.max(yb, bajo), a, l1, h, a + ta, T.HORMIGON, [s * 1.1, s * 1.05, s], 63 & ~8 | (f ? 8 : 0), 2, .8); S(l0, Math.max(yb - .1, bajo), a, l1, h, a + ta, 'losa', T.HORMIGON); }
        const m0 = z0 + (tope && f % 2 ? 0 : DES), m1 = z0 + 8 - (tope && !(f % 2) ? 0 : DES); M.caja(x + 1.92, yb, m0, x + 2.08, yt, m1, T.YESO, [s, s, s], 63, 3); S(x + 1.92, yb, m0, x + 2.08, yt, m1, 'muro', T.YESO);
      }
      continue;
    }
    { const l = f ? 0 : .012; M.caja(x, yb - .02, z, x + 4, yb + l, z + 4, c.p, [s, s, s], 4, 4); }
    if (!(e.teja && f === e.pisos - 1)) M.caja(x, yt - .2, z, x + 4, yt, z + 4, T.YESO, [s * .72, s * .7, s * .66], 8, 4);
    if (f === 0) S(x, yb - 1, z, x + 4, yb, z + 4, 'losa', c.p); else S(x, yb - .2, z, x + 4, yb, z + 4, 'losa', c.p);
  }
  // Muros: cara interior de los exteriores y ambos lados de los divisorios
  const tramo = (o, i, j, v) => {
    if (!v) return; const base = o ? e.x + i * 4 : e.z + j * 4, pl = o ? e.z + j * 4 : e.x + i * 4, n = o ? d : w, q = o ? j : i, orilla = q === 0 ? -1 : q === n ? 1 : 0;
    const p0 = orilla < 0 ? pl : orilla > 0 ? pl - GV : pl - .08, p1 = orilla < 0 ? pl + GV : orilla > 0 ? pl : pl + .08;
    const a = o ? (j > 0 ? C0(i, j - 1) : null) : (i > 0 ? C0(i - 1, j) : null), b = o ? (j < d ? C0(i, j) : null) : (i < w ? C0(i, j) : null);
    for (const [a0, a1, s0, s1] of trozos(v, H)) {
      if (a1 - a0 < .01 || s1 - s0 < .01) continue; const A = base + a0, B = base + a1, y = yb + s0, Y = yb + s1, U0 = A / 3.2, U1 = B / 3.2, V0 = s0 / 3.2, V1 = s1 / 3.2, c = [osc, osc, osc], ab = s0 === 0 ? .7 : 1;
      if (o) { if (a && orilla <= 0 || orilla > 0) { const k = (a || b).m; if (j > 0) M.cua([B, y, p0], [A, y, p0], [A, Y, p0], [B, Y, p0], [0, 0, -1], U1, V0, U0, V1, k, c, ab); } if (b && j < d) M.cua([A, y, p1], [B, y, p1], [B, Y, p1], [A, Y, p1], [0, 0, 1], U0, V0, U1, V1, b.m, c, ab); }
      else { if (a && i > 0) M.cua([p0, y, A], [p0, y, B], [p0, Y, B], [p0, Y, A], [-1, 0, 0], U0, V0, U1, V1, a.m, c, ab); if (b && i < w) M.cua([p1, y, B], [p1, y, A], [p1, Y, A], [p1, Y, B], [1, 0, 0], U1, V0, U0, V1, b.m, c, ab); }
      if (!orilla) { const k = (a || b).m; if (o) S(A, y, p0, B, Y, p1, 'muro', k); else S(p0, y, A, p1, Y, B, 'muro', k); }
    }
    if (v.t !== 'muro' && !orilla) { const A = base + v.c - v.an / 2, B = base + v.c + v.an / 2, h = yb + v.al, c = [.36, .27, .19]; const bx = (s, t, y, Y) => o ? M.caja(s, y, p0 - .03, t, Y, p1 + .03, T.TABLA, c, 63, 1.5) : M.caja(p0 - .03, y, s, p1 + .03, Y, t, T.TABLA, c, 63, 1.5); bx(A - .02, A + .06, yb, h); bx(B - .06, B + .02, yb, h); bx(A - .06, B + .06, h - .04, h + .08); }
  };
  yield; for (let j = 0; j < d; j++) { for (let i = 0; i <= w; i++) tramo(0, i, j, P.vx[i + j * ew]); yield; }
  for (let j = 0; j <= d; j++) { for (let i = 0; i < w; i++) tramo(1, i, j, P.vz[i + j * w]); yield; }
  // Muebles: ninguno puede cortar el paso entre dos puertas. Se revisa con la misma cuadrícula de medio metro que usan los enemigos para caminar
  const paso = (() => {
    const C = .5, X = Math.floor(e.x / C) - 1, Z = Math.floor(e.z / C) - 1, W = Math.ceil(e.X1 / C) + 1 - X, L = Math.ceil(e.Z1 / C) + 1 - Z, n = W * L, bl = new Uint8Array(n), ab = new Uint8Array(n), vi = new Uint8Array(n), fi = new Int32Array(n), li = (v, t) => Math.max(0, Math.min(t, v));
    const raya = (x0, z0, x1, z1, k) => { const a = li(Math.floor((x0 - .24) / C - X + .35), W), b = li(Math.ceil((x1 + .24) / C - X - .35), W), c = li(Math.floor((z0 - .24) / C - Z + .35), L), q = li(Math.ceil((z1 + .24) / C - Z - .35), L); for (let j = c; j < q; j++) for (let i = a; i < b; i++) bl[i + j * W] += k; };
    const cel = (x, z) => li(Math.floor(x / C) - X, W - 1) + li(Math.floor(z / C) - Z, L - 1) * W, me = [], fr = [], se = []; // se: salida de la escalera, ahí no va ni un mueble bajo
    for (const B of out.col) if (B.y0 <= yb + 1.45 && B.y1 >= yb + .58) raya(B.x0, B.z0, B.x1, B.z1, 1);
    raya(e.x - 1, e.z - 1, e.x + GV, e.Z1 + 1, 1); raya(e.X1 - GV, e.z - 1, e.X1 + 1, e.Z1 + 1, 1); raya(e.x - 1, e.z - 1, e.X1 + 1, e.z + GV, 1); raya(e.x - 1, e.Z1 - GV, e.X1 + 1, e.Z1 + 1, 1);
    const vano = (nx, x, z, v) => { if (!v || v.t !== 'puerta' && v.t !== 'arco') return; const cx = nx ? x : x + v.c, cz = nx ? z + v.c : z; for (const q of [-.8, .8]) { const a = cx + (nx ? q : 0), b = cz + (nx ? 0 : q); if (a > e.x && a < e.X1 && b > e.z && b < e.Z1) me.push(cel(a, b)); } for (const q of [-1, 1]) { const o = .43 + ((nx ? x === e.x || x === e.X1 : z === e.z || z === e.Z1) ? GV : 0), a = cx + (nx ? q * o : 0), b = cz + (nx ? 0 : q * o); if (a > e.x && a < e.X1 && b > e.z && b < e.Z1) { fr.push([nx, a, b, Math.max(0, (v.an || 1) / 2 - .32)]); const i = Math.floor((a - e.x) / 4), j = Math.floor((b - e.z) / 4), ec = E && i !== E.si && j >= E.sj && j <= E.sj + 1 && Math.abs(a - e.x - E.si * 4 - 2) < 2.6; if (ec) for (const k of [0, .42]) se.push([nx, a + (nx ? q * k : 0), b, (v.an || 1) / 2 - .3]); } } if (v.t === 'puerta') { const l = Math.max(0, v.an / 2 - .42); for (let u = -l; u <= l + .01; u += Math.max(.25, l)) for (let k = -.3; k <= .31; k += .3) ab[cel(cx + (nx ? k : u), cz + (nx ? u : k))] = 1; } };
    for (let j = 0; j < d; j++) for (let i = 0; i <= w; i++) vano(1, e.x + i * 4, e.z + j * 4, P.vx[i + j * ew]); for (let j = 0; j <= d; j++) for (let i = 0; i < w; i++) vano(0, e.x + i * 4, e.z + j * 4, P.vz[i + j * w]);
    const llega = () => { vi.fill(0); let h = 0, t = 0; const s0 = me.find(q => ab[q] || !bl[q]); if (s0 === undefined) return; vi[s0] = 1; fi[t++] = s0; while (h < t) { const q = fi[h++], i = q % W; for (const r2 of [i ? q - 1 : -1, i < W - 1 ? q + 1 : -1, q - W, q + W]) if (r2 >= 0 && r2 < n && !vi[r2] && (ab[r2] || !bl[r2])) { vi[r2] = 1; fi[t++] = r2; } } };
    llega(); const ok = me.filter(q => vi[q]);
    const choca = (F, L, m, t) => L.length > 0 && F.some(([nx, x, z, l]) => [0, -1, 1, -.5, .5][t](u => { const a = x + (nx ? 0 : u * l), b = z + (nx ? u * l : 0); return L.some(c => c[0] < a + m && c[2] > a - m && c[1] < b + m && c[3] > b - m); }));
    return { raya, tapa: (L, bajos) => choca(fr, L, .3, 'every') || choca(se, bajos(), .15, 'some'), libre() { llega(); return ok.every(q => vi[q]); }, pisa: (x, z) => !!vi[cel(x, z)] }; // pisa: ¿se llega caminando a este punto?
  })();
  // En el piso del Capataz los muebles dejan además un paso ancho (metro y medio de hombro a hombro); por los marcos cruza encogido
  const ancho = e.uso === 'radio' && e.principal && f === e.pisos - 1 ? (() => {
    const C = .25, W = Math.round((e.X1 - e.x) / C), L = Math.round((e.Z1 - e.z) / C), n = W * L, bl = new Uint8Array(n), vi = new Uint8Array(n), fi = new Int32Array(n), me = [], G = .66;
    const raya = (x0, z0, x1, z1, k) => { const a = Math.max(0, Math.ceil((x0 - G - e.x) / C - .5)), b = Math.min(W - 1, Math.floor((x1 + G - e.x) / C - .5)), c = Math.max(0, Math.ceil((z0 - G - e.z) / C - .5)), q = Math.min(L - 1, Math.floor((z1 + G - e.z) / C - .5)); for (let j = c; j <= q; j++) for (let i = a; i <= b; i++) bl[i + j * W] += k; };
    for (const B of out.col) if (B.y0 < yb + 2.1 && B.y1 > yb + .5) raya(B.x0, B.z0, B.x1, B.z1, 1);
    raya(e.x - 1, e.z - 1, e.x + GV, e.Z1 + 1, 1); raya(e.X1 - GV, e.z - 1, e.X1 + 1, e.Z1 + 1, 1); raya(e.x - 1, e.z - 1, e.X1 + 1, e.z + GV, 1); raya(e.x - 1, e.Z1 - GV, e.X1 + 1, e.Z1 + 1, 1);
    const cel = (x, z) => Math.floor((x - e.x) / C) + Math.floor((z - e.z) / C) * W, vano = (nx, x, z, v) => { if (!v || v.t !== 'puerta' && v.t !== 'arco') return; const cx = nx ? x : x + v.c, cz = nx ? z + v.c : z; for (let q = -4; q <= 4; q++) bl[cel(cx + (nx ? q * C : .01), cz + (nx ? .01 : q * C))] = 0; for (const q of [-1, 0, 1]) me.push(cel(cx + (nx ? q : .01), cz + (nx ? .01 : q))); };
    for (let j = 0; j < d; j++) for (let i = 1; i < w; i++) vano(1, e.x + i * 4, e.z + j * 4, P.vx[i + j * ew]); for (let j = 1; j < d; j++) for (let i = 0; i < w; i++) vano(0, e.x + i * 4, e.z + j * 4, P.vz[i + j * w]);
    // Cada cuarto conserva también su centro: ahí es donde se pelea
    for (const R of P.R) { let sx = 0, sz = 0; for (const [i, j] of R.cel) { sx += i; sz += j; } sx /= R.cel.length; sz /= R.cel.length; const c = R.cel.slice().sort((a, b) => Math.hypot(a[0] - sx, a[1] - sz) - Math.hypot(b[0] - sx, b[1] - sz))[0]; me.push(cel(e.x + c[0] * 4 + 2, e.z + c[1] * 4 + 2)); }
    const llega = () => { vi.fill(0); const s0 = me.find(q => !bl[q]); if (s0 === undefined) return; let h = 0, t = 0; vi[s0] = 1; fi[t++] = s0; while (h < t) { const q = fi[h++], i = q % W; for (const r2 of [i ? q - 1 : -1, i < W - 1 ? q + 1 : -1, q - W, q + W]) if (r2 >= 0 && r2 < n && !vi[r2] && !bl[r2]) { vi[r2] = 1; fi[t++] = r2; } } };
    llega(); const ok = me.filter(q => vi[q]);
    return { raya, libre() { llega(); return ok.every(q => vi[q]); } };
  })() : null;
  const cajas = (m, cx, cz, rot, al = .58) => { const co = [1, 0, -1, 0][rot], si = [0, 1, 0, -1][rot]; return m.s.filter(b => b[1] <= 1.45 && b[4] >= al).map(b => { const a = cx + b[0] * co + b[2] * si, c = cz - b[0] * si + b[2] * co, p = cx + b[3] * co + b[5] * si, q = cz - b[3] * si + b[5] * co; return [Math.min(a, p), Math.min(c, q), Math.max(a, p), Math.max(c, q)]; }); };
  const cabe = (nom, cx, cz, rot) => { const m = MUEBLES[nom]; if (!m) return true; if (paso.tapa(cajas(m, cx, cz, rot, .5), () => cajas(m, cx, cz, rot, .25))) return false; const L = cajas(m, cx, cz, rot); if (!L.length) return true; const pinta = k => { for (const b of L) { paso.raya(b[0], b[1], b[2], b[3], k); if (ancho) ancho.raya(b[0], b[1], b[2], b[3], k); } }; pinta(1); if (paso.libre() && (!ancho || ancho.libre())) return true; pinta(-1); return false; };
  const omite = nom => { const m = MUEBLES[nom]; r.ran(.62, .82); if (m && m.o) nObj++; }; // gasta el mismo azar y el mismo número: lo que ya saqueaste en tu partida sigue igual
  let nObj = 0;
  // Se pone cuando todo lo demás ya está en su lugar: no mueve muebles ni cambia lo que ya saqueaste. Busca muro libre, con paso enfrente
  const alcanza = (x, z, q, y0) => [[0, 1.1], [-.5, 1.1], [.5, 1.1], [0, 1.45], [-.9, 1.1], [.9, 1.1], [-.5, 1.5], [.5, 1.5]].some(([a, b]) => paso.pisa(x + a * [1, 0, -1, 0][q] + (b - y0) * [0, 1, 0, -1][q], z - a * [0, 1, 0, -1][q] + (b - y0) * [1, 0, -1, 0][q]));
  const ponBanco = function* () {
    const or = BANCO[e.uso], L = [], pr = R => { const k = or.indexOf(R.t); return k < 0 ? (CUARTOS[R.t] || {}).cerr === 1 ? 20 : R.t === 'escalera' ? 30 : 9 : k; };
    for (const R of P.R) for (const [i, j] of R.cel) { const x = e.x + i * 4, z = e.z + j * 4, g = o => o ? GV + .01 : .1; for (const [v, a, b, q] of [[P.vz[i + j * w], x + 2, z + g(j === 0), 0], [P.vz[i + (j + 1) * w], x + 2, z + 4 - g(j === d - 1), 2], [P.vx[i + j * ew], x + g(i === 0), z + 2, 1], [P.vx[i + 1 + j * ew], x + 4 - g(i === w - 1), z + 2, 3]]) if (v && (v.t === 'muro' || v.t === 'vent')) for (const t of [0, -.4, .4, -.8, .8]) L.push({ R, x: a + (q % 2 ? 0 : t), z: b + (q % 2 ? t : 0), q, c: pr(R) * 10 + (v.t === 'vent' ? 3 : 0) + Math.abs(t) }); }
    L.sort((a, b) => a.c - b.c); const caja = (s, a, b, c, d2) => { const co = [1, 0, -1, 0][s.q], si = [0, 1, 0, -1][s.q], p = s.x + a * co + b * si, q = s.z - a * si + b * co, m = s.x + c * co + d2 * si, n = s.z - c * si + d2 * co; return [Math.min(p, m), Math.min(q, n), Math.max(p, m), Math.max(q, n)]; };
    const libre = b => !out.col.some(B => B.y0 < yb + 1.9 && B.y1 > yb + .1 && B.x0 < b[2] && B.x1 > b[0] && B.z0 < b[3] && B.z1 > b[1]);
    // Primero contra un muro con paso amplio; si no hay, más justo; y al final en medio de un cuarto, como mesa de trabajo
    for (const [i, j] of P.R.filter(R => R.t !== 'escalera').flatMap(R => R.cel)) for (const q of [0, 1, 2, 3]) L.push({ R: null, x: e.x + i * 4 + 2 - .4 * [0, 1, 0, -1][q], z: e.z + j * 4 + 2 - .4 * [1, 0, -1, 0][q], q });
    for (const fr of [.85, .5]) for (const s of L) { yield; if (libre(caja(s, -.98, .06, .98, .8)) && libre(caja(s, -.4, .8, .4, .8 + fr)) && cabe('banco', s.x, s.z, s.q) && alcanza(s.x, s.z, s.q, 0)) return poner('banco', s.x, s.z, s.q, s.R && CUARTOS[s.R.t] || CUARTOS.sala); }
  };
  // Si de plano no cabe sin tapar una puerta, estos se quitan: más vale un cuarto sin estufa que un cuarto cerrado
  const QUITA = { refri: 1, estufa: 1, fregadero: 1, cama: 1, wc: 1, lavabo: 1, botiquin: 1, mostrador: 1, gabmed: 1, vitrina: 1, locker: 1, catre: 1, camilla: 1, botellas: 1, barra: 1 };
  const poner = (nom, cx, cz, rot, cuarto) => {
    const m = MUEBLES[nom]; if (!m) return; const co = [1, 0, -1, 0][rot], si = [0, 1, 0, -1][rot]; // giro en cuartos de vuelta
    const R2 = (x, z) => [cx + x * co + z * si, cz - x * si + z * co], Q = b => { const [a, c] = R2(b[0], b[2]), [p, q] = R2(b[3], b[5]); return [Math.min(a, p), Math.min(c, q), Math.max(a, p), Math.max(c, q)]; };
    const br = r.ran(.62, .82), k = c => [c[0] * br, c[1] * br, c[2] * br];
    for (const b of m.c) { const [x0, z0, x1, z1] = Q(b); let caras = 63 & ~(b[1] < .02 ? 8 : 0); if (b[8] === 0 && b[5] - b[2] < .06) caras = [16, 1, 32, 2][rot] | (b[5] < 0 ? [32, 2, 16, 1][rot] : 0); M.caja(x0, yb + b[1], z0, x1, yb + b[4], z1, b[6], b[9] ? b[7] : k(b[7]), caras, b[8] ?? 1.5, 1, b[9] || 0); }
    if (m.tub) for (const [x, y, z, ra, h, c, em] of m.tub) { const [a, b] = R2(x, z), v = M.v; M.tubo([a, yb + y, b], [a, yb + y + h, b], ra, ra, 9, em ? T.BLANCO : T.METAL, em ? c : k(c)); if (em) for (let i = v; i < M.v; i++) M.K[i * 4 + 3] = em; }
    if (m.arc) for (const [y, z, R, ra, cs, em, n] of m.arc) for (let i = 0; i < n; i++) { const p = u => { const [a, b] = R2(Math.cos(u) * R, z); return [a, yb + y + Math.sin(u) * R, b]; }, v = M.v; M.tubo(p(i / n * Math.PI), p((i + 1) / n * Math.PI), ra, ra, 7, em ? T.BLANCO : T.METAL, em ? cs[i % cs.length] : k(cs[i % cs.length]), false); if (em) for (let q = v; q < M.v; q++) M.K[q * 4 + 3] = em; }
    if (m.dis) { const [x, y, z, ra] = m.dis, a = R2(x, z), b = R2(x, z + .012), c = R2(x, z + .016); M.tubo([a[0], yb + y, a[1]], [b[0], yb + y, b[1]], ra, ra, 20, T.BLANCO, W(.05, .045, .04), .02); M.tubo([b[0], yb + y, b[1]], [c[0], yb + y, c[1]], ra * .34, ra * .34, 12, T.BLANCO, W(.85, .3, .12), .02); }
    if (m.auto) autoMalla(M, cx, yb, cz, rot * Math.PI / 2, [.6, .45, .35], osc);
    for (const b of m.sx ? m.s.concat(m.sx) : m.s) { const [x0, z0, x1, z1] = Q(b); S(x0, yb + b[1], z0, x1, yb + b[4], z1, 'cosa', m.c[0] ? m.c[0][6] : T.METAL); if (!m.s.includes(b)) out.col[out.col.length - 1].sil = 1; } // sillas y lámparas: te estorban a ti; los enemigos las hacen a un lado
    if (m.o) { const [x, z] = R2(m.o.x || 0, m.o.z); const o = Object.assign({}, m.o, { x, y: yb + m.o.y, z, id: e.id + ':' + f + ':o' + nObj++, ed: e, f, rot }); if (o.l === '*') o.l = cuarto.l || 'casa'; out.objs.push(o); }
    if (m.luz) { const [x, z] = R2(m.luz[0], m.luz[2]); out.luces.push([x, yb + m.luz[1], z, nom === 'nucleo' ? 0x40ffb0 : 0xffa040]); }
  };
  for (const R of P.R) {
    const cu = CUARTOS[R.t] || CUARTOS.sala, sl = [];
    for (const [i, j] of R.cel) {
      const x = e.x + i * 4, z = e.z + j * 4;
      const lib = v => v && (v.t === 'muro' || v.t === 'vent');
      const a = P.vz[i + j * w], b = P.vz[i + (j + 1) * w], c = P.vx[i + j * ew], q = P.vx[i + 1 + j * ew];
      const g = o => o ? GV + .01 : .1; // separación según muro exterior o divisorio
      if (lib(a)) sl.push([x + 2, z + g(j === 0), 0, a]); if (lib(b)) sl.push([x + 2, z + 4 - g(j === d - 1), 2, b]);
      if (lib(c)) sl.push([x + g(i === 0), z + 2, 1, c]); if (lib(q)) sl.push([x + 4 - g(i === w - 1), z + 2, 3, q]);
    }
    for (let k = sl.length - 1; k > 0; k--) { const m = r.ent(0, k);[sl[k], sl[m]] = [sl[m], sl[k]]; }
    const alto = n => MUEBLES[n].s.some(s => s[4] > 1.3) || n === 'botiquin';
    const usa = (nom, fijo) => { const k = sl.findIndex(s => !(s[3].t === 'vent' && alto(nom))); if (k < 0) return; const s = sl.splice(k, 1)[0]; const c = s[3].c || 2, jx = s[3].t === 'vent' ? 0 : r.ran(-.35, .35); const m = MUEBLES[nom], an = m && m.s.length ? Math.max(...m.s.map(b => Math.max(-b[0], b[3]))) : 1; const va = (s, jx) => { for (const q of [0, -.4, .4, -.8, .8, -1.2, 1.2]) { const t = jx + q; if (q && Math.abs(t) > 1.8 - an) continue; const x = s[0] + (s[2] % 2 ? 0 : t), z = s[1] + (s[2] % 2 ? t : 0); if (cabe(nom, x, z, s[2])) { poner(nom, x, z, s[2], cu); return true; } } return false; }; if (!s.ya && va(s, jx)) return;
      // El mueble que no puede faltar y aquí taparía el paso se va a otro muro libre del cuarto; ese muro queda tomado
      if (fijo) for (const s2 of sl) if (!s2.ya && !(s2[3].t === 'vent' && alto(nom)) && va(s2, 0)) { s2.ya = 1; return; }
      if (fijo && !s.ya && !QUITA[nom]) poner(nom, s[0] + (s[2] % 2 ? 0 : jx), s[1] + (s[2] % 2 ? jx : 0), s[2], cu); else omite(nom); };
    yield; for (const n of cu.req || []) { usa(n, 1); yield; }
    const cu_n = Math.round(R.cel.length * (cu.d ?? 1.1) * r.ran(.6, 1.2)); if (cu.f.length) for (let k = 0; k < cu_n && sl.length; k++) { usa(r.peso(cu.f)); yield; }
    // Centro de celdas (dejando libres los vanos alineados)
    if (cu.c) for (const [i, j] of R.cel) if (r.si(R.cel.length > 2 ? .55 : R.cel.length > 1 ? .25 : .12)) { yield; const n = r.de(cu.c); const x = e.x + i * 4 + 2, z = e.z + j * 4 + 2, g = r.ent(0, 3), L = [[0, 0, 0], [0, 0, 1], [.5, 0, 0], [-.5, 0, 0], [0, .5, 0], [0, -.5, 0], [.5, 0, 1], [-.5, 0, 1], [0, .5, 1], [0, -.5, 1]].find(q => cabe(n, x + q[0], z + q[1], (g + q[2]) % 4)); if (L) poner(n, x + L[0], z + L[1], (g + L[2]) % 4, cu); else omite(n); }
    // Restos humanos y mugre
    if (r.si(.16)) { const [i, j] = r.de(R.cel); out.cad.push({ x: e.x + i * 4 + r.ran(1.3, 2.7), z: e.z + j * 4 + r.ran(1.3, 2.7), y: yb, a: r() * TAU }); }
    for (const [i, j] of R.cel) if (r.si(.4)) { const x = e.x + i * 4 + r.ran(.8, 3.2), z = e.z + j * 4 + r.ran(.8, 3.2), t = r.ran(.12, .4); M.cajaG(x, yb, z, t, .012, t * 1.3, r() * TAU, r.si(.6) ? T.PAPEL : T.TABLA, [.55, .5, .42]); }
  }
  if (!f && BANCO[e.uso]) { paso.libre(); if (!out.objs.some(o => o.t === 'banco' && alcanza(o.x, o.z, o.rot, .5))) yield* ponBanco(); }
  for (const c of out.cad) { esqueleto(M, c.x, c.y, c.z, c.a); out.objs.push({ t: 'cadaver', n: 'Restos resecos', x: c.x, y: c.y + .25, z: c.z, l: 'cadaver', id: e.id + ':' + f + ':o' + nObj++, ed: e, f }); }
  if (E && e.teja && f === e.pisos - 1) { const x = e.x + E.si * 4, z = e.z + E.sj * 4; if (f % 2) poner('ropero', x + 3, z + .1, 0, CUARTOS.recamara); else poner('ropero', x + 1, z + 7.9, 2, CUARTOS.recamara); } // al último: no mueve la numeración de lo demás
  return out;
}

// Osamenta con ropa hecha jirones
function esqueleto(M, x, y, z, a) {
  const c = Math.cos(a), s = Math.sin(a), p = (u, h, v) => [x + u * c + v * s, y + h, z - u * s + v * c], h = [.72, .66, .5], q = (a, b, r, r2 = r) => M.tubo(a, b, r, r2, 5, T.BLANCO, h);
  M.tubo(p(0, .1, -.15), p(0, .13, .35), .15, .19, 6, T.LONA, [.36, .3, .22]); M.tubo(p(0, .1, .56), p(0, .13, .74), .1, .085, 6, T.BLANCO, h); M.tubo(p(-.03, .1, .68), p(.03, .12, .82), .06, .03, 5, T.BLANCO, OSC);
  q(p(-.18, .1, .3), p(-.48, .05, .05), .032); q(p(-.48, .05, .05), p(-.35, .04, -.25), .026); q(p(.18, .1, .3), p(.5, .05, .4), .032); q(p(.5, .05, .4), p(.72, .04, .62), .026);
  M.tubo(p(-.1, .1, -.15), p(-.2, .1, -.6), .075, .055, 6, T.LONA, [.24, .28, .32]); q(p(-.2, .09, -.6), p(-.16, .05, -1), .035); M.tubo(p(.1, .1, -.15), p(.3, .16, -.55), .075, .055, 6, T.LONA, [.24, .28, .32]); q(p(.3, .15, -.55), p(.16, .05, -.92), .035);
}
