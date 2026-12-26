'use strict';
// ───────── Habilidades ─────────
// Cada una guarda en P.hab[clave] su grado (0 = no la tienes). `v` trae un valor por grado, y ese mismo
// número es el que se lee en pantalla (# y @) y el que usa el juego con hv(): no hay texto sin efecto. `u` = cómo se lee el último grado.
const RAMAS = { tiro: 'Puntería', pelea: 'Pelea', cuerpo: 'Cuerpo', sigilo: 'Sigilo', oficio: 'Oficio', camino: 'Camino' };
const HAB = {
  // ── Puntería ──
  firme: { r: 'tiro', n: 'Mano firme', d: 'Tus armas patean #% menos.', v: [30, 42, 54] },
  pistolero: { r: 'tiro', n: 'Pistolero', d: 'Pistolas y revólveres hacen #% más daño.', v: [30, 45, 60] },
  rafaguero: { r: 'tiro', n: 'Rafaguero', d: 'La MP5 y la Uzi hacen #% más daño.', v: [20, 32, 45] },
  escopetero: { r: 'tiro', n: 'Escopetero', d: 'La escopeta hace #% más daño.', v: [25, 40, 55] },
  tirador: { r: 'tiro', n: 'Tirador', d: 'Los fusiles hacen #% más daño y ×@ en la cabeza.', v: [[20, 3.5], [30, 3.9], [40, 4.3]] },
  pesado: { r: 'tiro', n: 'Brazo de plomo', d: 'La M60 y el Barrett hacen #% más daño y te estorban @% menos al caminar.', v: [[15, 50], [30, 100]], u: 'La M60 y el Barrett hacen #% más daño y ya no te estorban al caminar.' },
  veloz: { r: 'tiro', n: 'Dedos veloces', d: 'Recargas en #% menos tiempo y cambias de arma en @% menos.', v: [[26, 22], [34, 30], [42, 38]] },
  cabezon: { r: 'tiro', n: 'Entre los ojos', d: 'Los tiros a la cabeza hacen #% más daño con cualquier arma.', v: [12, 22, 32] },
  rematador: { r: 'tiro', n: 'Rematador', d: '#% más daño a quien ya le queda menos de un tercio de vida.', v: [30, 55] },
  primera: { r: 'tiro', n: 'Primer plomo', d: 'La primera bala de un cargador lleno pega #% más.', v: [50, 90] },
  perfora: { r: 'tiro', n: 'Punta de acero', d: 'Tus balas atraviesan a # más antes de pararse. No aplica a la escopeta.', v: [1, 2] },
  hondo: { r: 'tiro', n: 'Cargador hondo', d: 'A tus cargadores les caben #% más balas.', v: [10, 20] },
  ahorro: { r: 'tiro', n: 'Plomo rendidor', d: '# de cada 100 tiros no gastan bala.', v: [10, 16, 22] },
  pulso: { r: 'tiro', n: 'Pulso', d: 'Sin apuntar, tus tiros se abren #% menos.', v: [25, 45] },
  encare: { r: 'tiro', n: 'Encare rápido', d: 'Levantas la mira #% más rápido.', v: [20, 40] },
  cuidado: { r: 'tiro', n: 'Arma consentida', d: 'Tus armas de fuego se gastan y se traban #% menos.', v: [40, 70] },
  sangre: { r: 'tiro', n: 'Sangre fría', d: 'Matar de un tiro en la cabeza regresa # balas al cargador.', v: [1, 2, 3] },
  plomo: { r: 'tiro', m: 1, n: 'Racha de plomo', d: 'Mientras dura el Frenesí, disparar no gasta balas.', v: [1] },

  // ── Pelea: cuerpo a cuerpo, Frenesí y explosivos ──
  machetero: { r: 'pelea', n: 'Machetero', d: '#% más daño cuerpo a cuerpo y entre golpe y golpe esperas @% menos.', v: [[50, 25], [75, 32], [100, 38]] },
  vampiro: { r: 'pelea', n: 'Mala hierba', d: 'Cada muerte cuerpo a cuerpo te da # de vida.', v: [8, 14, 20] },
  golpazo: { r: 'pelea', n: 'Mano pesada', d: 'Tus golpes empujan y aturden #% más.', v: [40, 80] },
  embestida: { r: 'pelea', n: 'Embestida', d: 'Pegar a media carrera hace #% más daño.', v: [40, 80] },
  alcance: { r: 'pelea', n: 'Brazo largo', d: 'Machete, bate y barreta llegan #% más lejos.', v: [15, 30] },
  filo: { r: 'pelea', n: 'Filo eterno', d: 'Machete, bate y barreta se gastan #% menos.', v: [50, 100], u: 'Machete, bate y barreta ya no se gastan.' },
  frenetico: { r: 'pelea', n: 'Frenético', d: 'El Frenesí empieza con # segundos en vez de 8.', v: [16, 20, 24] },
  caliente: { r: 'pelea', n: 'Sangre caliente', d: 'El Frenesí llega a las # muertes seguidas en vez de 5.', v: [4, 3] },
  furia: { r: 'pelea', n: 'Furia', d: 'En Frenesí tu daño sube otro #%.', v: [10, 20] },
  artillero: { r: 'pelea', n: 'Artillero', d: 'Tus explosiones y lumbres son #% más grandes.', v: [40, 60, 80] },
  brazo: { r: 'pelea', n: 'Brazo de pitcher', d: 'Avientas granadas y molotovs #% más lejos.', v: [25, 50] },
  piromano: { r: 'pelea', n: 'Lumbre brava', d: 'Tus molotovs arden #% más tiempo y queman @% más.', v: [[40, 30], [80, 60]] },
  ignifugo: { r: 'pelea', n: 'Cuero ignífugo', d: 'La lumbre y las explosiones te hacen #% menos daño.', v: [35, 60] },
  dosxuno: { r: 'pelea', n: 'Dos por una', d: '# de cada 100 granadas o molotovs que avientas no se gastan.', v: [20, 35] },
  torbellino: { r: 'pelea', m: 1, n: 'Torbellino', d: 'Tus golpes le dan a todos los que tengas enfrente y no te cansan.', v: [1] },

  // ── Cuerpo ──
  nopal: { r: 'cuerpo', n: 'Piel de nopal', d: '+# de vida máxima.', v: [25, 45, 65] },
  corre: { r: 'cuerpo', n: 'Correcaminos', d: 'Correr te cansa #% menos y corres @% más rápido.', v: [[40, 12], [52, 16], [62, 20]] },
  pulmon: { r: 'cuerpo', n: 'Buenos pulmones', d: 'Recuperas energía #% más rápido.', v: [30, 60, 90] },
  costra: { r: 'cuerpo', n: 'Cuero curtido', d: 'Las balas y los golpes te hacen #% menos daño.', v: [8, 14, 20] },
  placas: { r: 'cuerpo', n: 'Placas bien puestas', d: 'Tus placas absorben el #% del daño en vez del 50 %.', v: [60, 70] },
  sastre: { r: 'cuerpo', n: 'Dedos de sastre', d: 'Te pones cada placa en #% menos tiempo.', v: [25, 45] },
  cicatriz: { r: 'cuerpo', n: 'Cicatriza solo', d: 'Comido, sin sed y sin que te peguen, tu vida sube sola hasta el #% en vez del 60 %, y @% más rápido.', v: [[75, 30], [90, 60], [100, 100]] },
  matasanos: { r: 'cuerpo', n: 'Matasanos', d: 'Todo lo que te cura rinde #% más.', v: [50, 80, 110] },
  camello: { r: 'cuerpo', n: 'Camello', d: 'La sed te llega #% más lento.', v: [25, 45] },
  frugal: { r: 'cuerpo', n: 'Tripa corta', d: 'El hambre te llega #% más lento.', v: [25, 45] },
  desvelado: { r: 'cuerpo', n: 'Desvelado', d: 'Caerte de sueño ya no te hace caminar lento.', v: [1] },
  antidoto: { r: 'cuerpo', n: 'Sangre de alacrán', d: 'El veneno te hace #% menos daño.', v: [50, 100], u: 'El veneno ya no te hace daño.' },
  gato: { r: 'cuerpo', n: 'Caída de gato', d: 'Caerte de alto te lastima #% menos.', v: [50, 80] },
  chapulin: { r: 'cuerpo', n: 'Piernas de chapulín', d: 'Brincas #% más alto.', v: [15, 30] },
  barrida: { r: 'cuerpo', n: 'Barrida larga', d: 'Tus barridas duran #% más y no te cansan.', v: [30, 60] },
  acorralado: { r: 'cuerpo', n: 'Acorralado', d: 'Con menos de un tercio de vida haces #% más daño y te mueves @% más rápido.', v: [[15, 8], [30, 14]] },
  ultimo: { r: 'cuerpo', m: 1, n: 'Duro de matar', d: 'Una vez al día, el golpe que te iba a matar te deja de pie con media vida.', v: [1] },

  // ── Sigilo ──
  sombra: { r: 'sigilo', n: 'Sombra', d: 'Agachado, te ven desde #% menos lejos.', v: [20, 35, 50] },
  pluma: { r: 'sigilo', n: 'Pie de pluma', d: 'Tus pasos se oyen desde #% menos lejos.', v: [35, 55, 75] },
  gateo: { r: 'sigilo', n: 'Paso de gato', d: 'Agachado te mueves #% más rápido.', v: [25, 45] },
  noct: { r: 'sigilo', n: 'Noctámbulo', d: 'De noche haces #% más daño y ves @% más claro.', v: [[20, 30], [30, 55], [40, 80]] },
  traicion: { r: 'sigilo', n: 'Por la espalda', d: '#% más daño a quien no te ha visto.', v: [30, 60, 100] },
  sombrio: { r: 'sigilo', n: 'Ni se enteró', d: 'Matar a quien no te ha visto da #% más experiencia.', v: [40, 80] },
  callado: { r: 'sigilo', n: 'Tiro callado', d: 'Con silenciador, tu tiro se oye a # metros en vez de 14.', v: [9, 5] },
  santo: { r: 'sigilo', n: 'Mano de santo', d: 'Botar puertas con barreta hace #% menos ruido.', v: [40, 70] },
  olvido: { r: 'sigilo', n: 'Se lo tragó la tierra', d: 'Si te pierden de vista, te dejan de buscar en #% menos tiempo.', v: [30, 50] },
  presa: { r: 'sigilo', n: 'Blanco difícil', d: 'Corriendo o barriéndote, te aciertan #% menos.', v: [15, 28] },
  coyotero: { r: 'sigilo', n: 'Compadre de coyotes', d: 'Coyotes y alacranes te notan desde #% menos lejos.', v: [40, 70] },
  oido: { r: 'sigilo', n: 'Oído fino', d: 'Al arrimarte a un edificio, oyes si hay alguien adentro.', v: [1] },
  fantasma: { r: 'sigilo', m: 1, n: 'Fantasma', d: 'Agachado y sin moverte, nadie te ve a más de 4 metros si no te andaba buscando.', v: [1] },

  // ── Oficio ──
  mula: { r: 'oficio', n: 'Mula de carga', d: 'Cargas # kg más.', v: [25, 45, 65] },
  cerrajero: { r: 'oficio', n: 'Cerrajero', d: 'La ganzúa te perdona #% más.', v: [70, 110, 160] },
  relojero: { r: 'oficio', n: 'Oído de relojero', d: 'Cajas fuertes y terminales te perdonan # errores más.', v: [1, 2] },
  manos: { r: 'oficio', n: 'Manos rápidas', d: 'Esculcas cuerpos #% más rápido y en los muebles hay @ estorbos menos.', v: [[40, 2], [80, 4]] },
  carronero: { r: 'oficio', n: 'Carroñero', d: '# de cada 100 registros traen algo de más.', v: [60, 80, 100] },
  chatarrero: { r: 'oficio', n: 'Rey de la chatarra', d: 'Encuentras #% más material para fabricar.', v: [40, 80, 120] },
  balero: { r: 'oficio', n: 'Olfato de pólvora', d: 'Encuentras #% más munición.', v: [25, 50, 75] },
  dinero: { r: 'oficio', n: 'Bolsillos ajenos', d: 'Encuentras #% más fichas al registrar.', v: [30, 60, 90] },
  cazador: { r: 'oficio', n: 'Cazador', d: 'Les sacas #% más carne, cuero y ponzoña a los animales.', v: [50, 100] },
  sazon: { r: 'oficio', n: 'Buen sazón', d: 'La comida y la bebida te llenan #% más.', v: [30, 60] },
  recargador: { r: 'oficio', n: 'Recargador', d: 'Cada tanda de balas que fabricas rinde #% más.', v: [30, 60, 100] },
  manitas: { r: 'oficio', n: 'Manitas', d: '# de cada 100 veces, fabricar no te gasta material.', v: [15, 30] },
  armero: { r: 'oficio', n: 'Armero', d: 'Limpiar y reparar armas rinde #% más.', v: [40, 80] },
  regaton: { r: 'oficio', n: 'Regatón', d: 'Ezequiel te cobra #% menos, te paga @% más y es más fácil regatearle.', v: [[6, 8], [10, 14], [14, 20]] },
  cobrador: { r: 'oficio', n: 'Buen cobrador', d: 'Misiones y contratos te pagan #% más fichas.', v: [15, 30, 45] },
  colmillo: { r: 'oficio', n: 'Colmillo', d: 'Ganas #% más experiencia.', v: [8, 14, 20] },
  maestro: { r: 'oficio', m: 1, n: 'Maestro artesano', d: 'Fabricas donde sea lo que antes pedía banco de trabajo.', v: [1] },

  // ── Camino: el Vocho ──
  mecanico: { r: 'camino', n: 'Mecánico', d: 'Tu Vocho recibe #% menos daño y gasta #% menos gasolina.', v: [50, 62, 74] },
  motor: { r: 'camino', n: 'Motor afinado', d: 'El Vocho jala #% más fuerte.', v: [12, 22, 32] },
  llantas: { r: 'camino', n: 'Llantas de terracería', d: 'La tierra y la arena frenan al Vocho #% menos.', v: [50, 100], u: 'La tierra y la arena ya no frenan al Vocho.' },
  tumba: { r: 'camino', n: 'Tumbaburros', d: 'Atropellar hace #% más daño y maltrata al Vocho @% menos.', v: [[50, 60], [100, 100]], u: 'Atropellar hace #% más daño y ya no maltrata al Vocho.' },
  chofer: { r: 'camino', n: 'Vidrio blindado', d: 'Arriba del Vocho te hacen #% menos daño.', v: [30, 55] },
  fondo: { r: 'camino', n: 'Cajuela de doble fondo', d: 'En la cajuela caben # kg en vez de 200.', v: [260, 330, 400] },
  tanque: { r: 'camino', n: 'Tanque extra', d: 'Al Vocho le caben # litros en vez de 40.', v: [55, 70] },
  banqueta: { r: 'camino', n: 'Mecánica de banqueta', d: 'Reparar el Vocho cuesta # de chatarra en vez de 3.', v: [2, 1] },
  sifonero: { r: 'camino', n: 'Sifonero', d: 'De cada tanque sacas #% más gasolina.', v: [50, 100] },
  fiel: { r: 'camino', m: 1, n: 'Vocho fiel', d: 'Una vez al día, desde el mapa, haces que tu Vocho llegue cerca de ti.', v: [1] }
};
// Valor de la habilidad en tu grado actual; 0 si no la tienes. `i` elige el segundo número
function hv(k, i = 0) { const r = P.hab[k]; if (!r) return 0; const L = HAB[k].v, v = L[Math.min(r, L.length) - 1]; return Array.isArray(v) ? v[i] : i ? 0 : v; }
const Hab = {
  PIDE: 8, ram: 'tiro', sel: {}, oyo: new Map(), tO: 0,
  de: r => Object.keys(HAB).filter(k => HAB[k].r === r),
  tope: k => HAB[k].v.length,
  grado: k => Math.min(P.hab[k] || 0, HAB[k].v.length),
  grados(r) { return this.de(r).reduce((s, k) => s + (HAB[k].m ? 0 : this.grado(k)), 0); },
  texto(k, g) { const v = HAB[k].v[g - 1], a = Array.isArray(v) ? v : [v]; return (g === this.tope(k) && HAB[k].u || HAB[k].d).replace(/#%/g, a[0] + ' %').replace(/#/g, a[0]).replace(/@%/g, a[1] + ' %').replace(/@/g, a[1]); },
  // Por qué todavía no se puede; vacío si sí
  falta(k) { const H = HAB[k]; if (this.grado(k) >= this.tope(k)) return 'tope'; if (H.m && this.grados(H.r) < this.PIDE) return `Se abre con ${this.PIDE} grados en ${RAMAS[H.r]}. Llevas ${this.grados(H.r)}.`; return P.pts > 0 ? '' : 'Sube de nivel para elegir otra.'; },
  aprende(k) { if (!HAB[k] || this.falta(k)) return false; P.pts--; P.hab[k] = this.grado(k) + 1; Son.pon('nivel', { v: .6, seco: 1 }); UI.municion(); return true; },
  toca(D) { if (D.ram) this.ram = D.ram; else if (D.hab) this.sel[this.ram] = D.hab; else if (D.apr) { this.aprende(D.apr); UI.pinta(); return; } Son.pon('ui', { v: .45, seco: 1 }); UI.pinta(); },
  panel() {
    const L = this.de(this.ram), s = L.includes(this.sel[this.ram]) ? this.sel[this.ram] : L[0], H = HAB[s], g = this.grado(s), t = this.tope(s), f = this.falta(s), pun = (g, t) => '<u>' + '●'.repeat(g) + '</u>' + '○'.repeat(t - g), q = P.xpSig();
    return `<div class="tot"><span>Nivel ${P.nivel}</span>${UI.bar('', P.xp / q)}<span>${Math.floor(P.xp)}/${q} exp.</span><span class="${P.pts ? 'mo' : ''}">${P.pts} por elegir</span></div>
<div class="rms">${Object.keys(RAMAS).map(r => { const D = this.de(r); return `<button data-ram="${r}" class="${r === this.ram ? 'on' : ''}">${RAMAS[r]}<small>${D.filter(k => this.grado(k)).length} de ${D.length}</small></button>`; }).join('')}</div>
<div class="tb"><div class="lis"><div class="cel">${L.map(k => `<button data-hab="${k}" class="${k === s ? 'on' : ''}${this.grado(k) ? ' act' : ''}${HAB[k].m && this.falta(k) && this.falta(k) !== 'tope' && !this.grado(k) ? ' no' : ''}"><b>${HAB[k].n}</b><i>${HAB[k].m ? (this.grado(k) ? '★' : '☆') : pun(this.grado(k), this.tope(k))}</i></button>`).join('')}</div></div>
<div class="det"><h2>${H.n}</h2><p class="pe">${H.m ? 'Maestría de ' + RAMAS[H.r] : t > 1 ? 'Grado ' + g + ' de ' + t : g ? 'Aprendida' : 'Un solo grado'}</p>${g ? `<p>${this.texto(s, g)}</p>` : ''}${g < t ? `<p class="mo">${g ? 'Grado ' + (g + 1) + ': ' : ''}${this.texto(s, g + 1)}</p>` : ''}${f && f !== 'tope' ? `<p class="va">${f}</p>` : ''}<div class="ac"><button data-apr="${s}" ${f ? 'disabled' : ''}>${f === 'tope' ? 'AL TOPE' : g ? 'SUBIR A GRADO ' + (g + 1) : 'APRENDER'}</button></div></div></div>`;
  },
  // Oído fino: una vez por edificio, al arrimarte por fuera
  paso(dt) {
    if ((this.tO -= dt) > 0) return; this.tO = .4; if (!hv('oido') || P.auto || P.muerto || P.niv.E) return; const E = Sec.edificio(P.x, P.z, 2.6); if (!E) return; const u = this.oyo.get(E.id); if (u !== undefined && J.t >= u && J.t - u < 120) return; this.oyo.set(E.id, J.t);
    const n = Ent.l.filter(e => e.hp > 0 && e.x > E.x && e.x < E.X1 && e.z > E.z && e.z < E.Z1).length; UI.aviso(n > 1 ? 'Adentro se oyen varios' : n ? 'Adentro se oye a alguien' : 'Adentro no se oye nada');
  },
  // Vocho fiel
  boton() { if (!hv('fiel') || !Coche.a || !Coche.a.lista || P.auto) return ''; const t = P.ulv === J.dia ? 'VOCHO: OTRA VEZ MAÑANA' : P.niv.E ? 'SAL PARA TRAER EL VOCHO' : ''; return `<button data-a="traer"${t ? ' disabled' : ''}>${t || 'TRAER VOCHO'}</button>`; },
  traer() {
    const A = Coche.a, no = t => { UI.aviso(t, 1); return false; }; if (!hv('fiel') || !A || !A.lista) return false; if (P.auto) return no('Ya vas arriba'); if (P.ulv === J.dia) return no('Ya vino hoy: mañana otra vez'); if (P.niv.E) return no('Sal a la calle para que llegue');
    const q = Coche.hueco(P.x, P.z, P.ry, 6, 45); if (!q) return no('No hay por dónde llegue'); if (A._cj) { for (const c of A._cj) c.off = true; A._cj = A._s = null; } Object.assign(A, q, { y: suelo(q.x, q.z), v: 0, vl: 0, px: 0, rz: 0, tat: 0 }); Coche.colo(); P.ulv = J.dia; if (Eq.on) Eq.coche(); Son.pon('claxon', { x: A.x, y: A.y + 1, z: A.z, v: 1, al: 90 }); UI.aviso('Tu Vocho ya está aquí', 2); return true;
  }
};
