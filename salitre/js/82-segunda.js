'use strict';
/* ───────── Segunda parte: lo que contestó el desierto ─────────
   Empieza cuando la señal ya está viva. Nada de esto es obligatorio: las misiones principales llegan por radio, los encargos los pide
   cada vecino, y todo queda marcado en el mapa para cuando se quiera. */
Object.assign(TX, {
  // Tacho
  ta_1a: 'Diecisiete voces la primera noche. Las conté. Anoche conté dieciocho.', ta_1b: 'Anoche alguien se metió encima de mi voz. En mi frecuencia, y a mi hora.', ta_1c: 'Sale a las tres con diez. Dice un número y se calla. Desde aquí la oigo con mucho ruido, pero hay una antena sola en el desierto donde se ha de oír bien. Ve y escúchala.',
  ta_1d: '¿Cuarenta y uno qué?', ta_1e: 'Es una niña. ¿Quién deja a una niña hablar por radio a esa hora?', ta_1f: 'Oigo pasos. Muchos. ¿No vienen por ti?', ta_1g: 'Los Secos van todos para el mismo lado. Eso no lo había visto nunca.', ta_1h: 'Ya hay más gente que contesta por el radio. Te marqué en el mapa a los que dijeron dónde están.',
  ta_2: 'Después del número, alguien le contestó. No habló: nomás apretó el botón del micrófono, tres veces. La señal salió de una casa, y ya sé de cuál. Ve a ver quién es.', ta_3: '…No me digas dónde estás. Nomás quítate de ahí.', ta_4: 'Ezequiel le fiaba a Julián cosas que yo nunca le encargué. Pídele la cuenta, a ver qué compraba y para quién.', ta_5: '¿Qué decía el estuche? …¿Bueno? Se me está yendo la señal.',
  ta_6a: '…¿Eres tú?', ta_6b: 'Iba caminando porque oí que me llamaban por mi nombre. En veintitrés años nadie me había llamado por mi nombre.', ta_6c: 'Cuando dejo de hablar, me pierdo. No me dejes otra vez sin micrófono.',
  ta_7: 'Ya me acordé de dónde dejé la segunda cinta: en una oficina de la Núcleo Tec. Lo que no recuerdo es por qué la dejé tan lejos.', ta_7a: 'No me acordaba de eso. Te lo juro por mi voz, que es lo único que me queda.', ta_7b: 'Sí. Me contestaron, y aun así los dejé incomunicados. Por eso llevo veintitrés años preguntando si queda alguien. En el fondo, yo ya sabía que sí.', ta_7c: 'A todos nos ordenaron algo. Pero el que apretó el botón fui yo.', ta_7d: 'La orden la firmó un tal B. Murrieta, ingeniero de flujo. Búscalo. Si sigue vivo, él sabe qué hay en el canal nueve.',
  ta_8: 'Murrieta tenía una oficina. Busca ahí algo con su foto, para saber a quién buscamos.', ta_11a: 'Hoy la niña dio las buenas noches antes de decir el número. Nunca lo había hecho.', ta_11b: 'Se fueron. Faltan diez para las tres.', ta_11c: 'Voy a mandar el tono a las tres con diez. Alguien tiene que estar frente a esa puerta cuando se abra.',
  ta_12: 'Veintitrés años creyendo que hablaba solo. Les contaba de ti nomás para no quedarme callado. Y allá adentro me estaban oyendo todas las noches.', ta_r1: 'Aquí se oye todo más quedito. Me gusta.', ta_r2: 'Me daba miedo que me vieras la cara. Ya viste que no era para tanto.', ta_z: 'Hoy prendí el micrófono, y me saludaron antes de que yo dijera nada.', ta_queda: '¿Queda alguien?',
  // Nube
  nu_2a: 'Esa libreta es mía. No la dobles.', nu_2b: 'Anoche te vi en mi antena. Ven a verme. Pero si alguien te viene siguiendo, no te pares aquí.', nu_2c: 'Llevo cuatro años apuntando esos números. Eres la primera persona que viene a preguntarme por ellos y no a quitarme el radio.', nu_2d: 'La cuenta empezó en mil cuatrocientos sesenta. Al principio los números los decía un muchacho. Hace dos años se calló, y desde entonces los dice una niña.', nu_2e: 'No sé qué cuentan. Pregunté por el radio, y un señor me dijo que cuando lleguen a cero se va a abrir algo. Y que rezara para que no se abriera.', nu_2f: 'Hay algo raro: cuando hace calor, los números bajan más rápido. No pueden ser días, porque los días no dependen del calor.', nu_2g: 'Gracias. Casi nadie devuelve lo que se encuentra.', nu_2h: 'Pues quédatela. Ya me la sé de memoria.',
  nu_3: 'Conseguí otro cable para la antena. Si medimos la señal desde tres lugares distintos, la niña está donde se crucen las tres líneas. ¿Me ayudas?', nu_3a: 'Listo, ya tengo la primera línea. Vete al segundo punto.', nu_3b: 'Esa señal no sale de un radio de pilas. El aparato que la manda gasta más luz que una ciudad entera.', nu_3c: 'Ya se cruzaron las tres líneas. Pero en mi mapa ahí no hay nada, está en blanco. Ve a ver qué es.', nu_3d: '¿Una barda en medio del desierto? ¿Y la puerta está soldada por fuera?', nu_3e: 'Una puerta soldada por fuera no es para que no entres. Es para que lo de adentro no salga.',
  nu_4: '¿Un dibujo de ti y de tu carro? Entonces alguien te ha estado viendo. ¿Quién?', nu_5: 'Hay un tipo pidiendo auxilio en la frecuencia de los saqueadores. Dice que sabe para qué quería el Cuervo los núcleos.', nu_6: 'Tu amigo Tacho lleva dos noches callado. No se oye ni estática. No es una falla: el micrófono está apagado.', nu_6a: 'Por fin supe de dónde transmite la XESAL. No es de la antena grande. Es de una casa en Villa Polvo, a dos calles de donde despertaste.', nu_6b: '¿No está? Oye, los Secos llevan dos noches pasando por ahí, todos para el mismo lado. A lo mejor se fue con ellos. Alcánzalo.',
  nu_10: 'La quinta nota no está guardada en ningún lado. La niña la tararea antes de decir el número. La tengo grabada tres veces.', nu_11: 'Yo digo que abras. Llevo dos años oyendo a esa niña, y no me suena a alguien que te quiera hacer daño.', nu_12: 'Son las tres con once y la niña no habló. Nunca había faltado.', nu_12b: 'Hola. Yo apuntaba tus números todas las noches.',
  nu_e_1: 'Con otro rollo de cobre, mi antena alcanzaría a oír hasta la costa. En las oficinas dejaron rollos enteros. Tráeme uno.', nu_h_1: 'Huele raro. ¿Así huelen las cosas nuevas? Yo nunca había tenido una.', nu_e_2: 'Hay otra antena como esta, pero unos tipos la agarraron para tender su ropa. Sácalos de ahí antes de que la descompongan.', nu_h_2: 'Ya alcanzo a oír Guaymas. Hay una señora que da recetas de cocina a medianoche. Con la del mole hasta lloré.', nu_e_3: 'Nunca he visto el mar. Dicen que en el hotel grande tenían cintas con el sonido de las olas, para que durmieran los turistas. Tráeme una.', nu_h_3: '¿Así suena el mar? ¿Todo el tiempo? ¿Y nadie lo apaga?',
  nu_r_1: 'Camina más despacito. Estoy oyendo a alguien de Yuma.', nu_r_2: '¿Tú sí duermes? Yo nada más una hora, de la una a las dos. El resto de la noche escucho el radio.', nu_c: 'Escuché algo en el radio que te puede interesar. Y pagan.', nu_z: 'Ya no duermo con los audífonos puestos. Ahora se oye gente de verdad allá afuera.',
  // Doña Chayo
  ch_i1: 'Pásale, no muerdo. Soy partera. Desde que se acabó el mundo he recibido a ciento cuarenta y dos bebés.', ch_i2: 'A todos los tengo apuntados en mi libreta. Y hay algo que no me cuadra: conocí a un muchacho que ninguna partera recibió. Nadie sabe dónde nació.', ch_11: 'Si encierras a alguien, va a empujar la puerta para salir. Eso no lo hace malo.', ch_12: 'Yo tenía apuntados a ciento cuarenta y dos. Ahora hay que apuntar a trescientos doce más. Voy a necesitar otra libreta.',
  ch_e_1: 'Ya no tengo con qué curar a la gente. Ve a una farmacia y tráeme lo que encuentres: gasas, alcohol, lo que sea.', ch_h_1: 'Con esto ya puedo atender tres partos. Cuatro, si lo cuido bien.', ch_e_2: 'En el hospital grande está el libro de nacimientos. Busca la hoja del muchacho que no me cuadra, y tráemela.', ch_h_2: 'Rasparon con navaja el lugar donde nació. Eso solo se hace cuando alguien quiere esconder algo.', ch_e_3: 'El ojo de agua amaneció lleno de alacranes, de los grandes. Mátalos. Si no, la gente va a tener que tomar agua sucia.', ch_h_3: 'Ya probé el agua, y está limpia. Ten, esto se lo guardaba a mi hijo. A ti te va a servir más.',
  ch_r_1: 'Siéntate tantito. El desierto no se va a ir.', ch_r_2: 'Si te duele algo, dime y te reviso.', ch_c: 'Tengo un encargo. No es para mí, es para alguien que lo necesita.', ch_z: 'Aquí ya nació la primera niña. Pesó tres kilos, y gritó como sirena.',
  // El Chato
  ct_5a: '¡No dispares! Ya me balacearon mis propios compañeros, y esos sí saben dónde pegar.', ct_5b: '¿Tú crees que el Cuervo quería prender la antena? Al revés. Juntó los núcleos para que nadie la pudiera prender nunca.', ct_5c: 'Decía que del otro lado del desierto hay algo esperando oírnos. Y que si alguien prendía la antena, eso iba a venir a buscarnos.', ct_5d: 'Ya sé que fuiste tú. Todos oímos la señal. Esa noche nadie durmió en el campamento.', ct_5e: 'Gracias. Ten la llave de la bodega del Cuervo. Ahí escondía una cinta que no dejaba oír a nadie.', ct_5f: 'Haces bien. Yo tampoco me creería. De todos modos, ten la llave de la bodega del Cuervo. Ahí escondía una cinta que no dejaba oír a nadie.', ct_11: 'El Cuervo le tenía miedo a esa puerta, y a mí me pegó el miedo. Así que no me hagas mucho caso.', ct_12: 'Yo me quedo a cuidar la puerta. Ahora que está abierta, que no entre cualquiera.',
  ct_e_1: 'En ese campamento tienen cosas que yo robé. No las quiero para mí, pero tampoco quiero que las tengan ellos. Quítaselas.', ct_h_1: 'Es una mochila de escuela. Se la quité a un niño y ni me acordaba. Eso es lo peor.', ct_e_2: 'Éramos cuatro amigos. Los otros tres me andan buscando para matarme, y van a pasar por el retén viejo. Espéralos ahí.', ct_h_2: '¿Mataste a los tres? Bueno. Antes eran mis amigos. Dame un momento.', ct_e_3: 'Mi hermano tocaba la armónica. Se la quedó el que cuida una bodega. Si me la traes, a lo mejor vuelvo a dormir.', ct_h_3: 'Está desafinada, igual que cuando él la tocaba. Creo que hoy sí voy a dormir.',
  ct_r_1: 'Cada vez que oigo un motor, me escondo. Se me olvida que ya no ando con los saqueadores.', ct_r_2: 'Hoy dormí dos horas seguidas. Es mi récord.', ct_c: 'Hay un trabajo, y es honesto. Bueno, lo más honesto que hay por aquí.', ct_z: 'Los niños juegan a los saqueadores y me piden que yo sea el malo. Les digo que ya me retiré.',
  // Baltazar
  ba_i1: '¿Tienes una fuga? ¿Un tubo tapado? ¿No? Entonces nomás vienes a ver trabajar a un viejo.', ba_i2: 'El agua siempre encuentra por dónde salir. Y la gente también, si cabe por el tubo.', ba_8a: 'Habla más bajo. Aquí todos creen que soy fontanero.', ba_8b: 'Sí, yo firmé. Nos dijeron que lo de adentro no debía salir nunca. Yo cerré la válvula del agua, y otro soldó la puerta.', ba_8c: 'No sé. La hoja decía: trescientas doce unidades. No decía unidades de qué, y yo no pregunté.', ba_8d: 'Con un tono de cinco notas, mandado desde la antena grande. Guardaron cada nota en un lugar distinto, para que nadie las tuviera todas.', ba_8e: 'Llevo veintitrés años haciendo esa misma cuenta. Cuando llegue a cero, se les acaba lo que les dejé adentro. Y entonces ya no se van a quedar quietos.', ba_8f: 'Ten la nota que me tocó guardar a mí. Aparte, hay que cortar la soldadura de la puerta. La hizo la sargento Reyes. Búscala en su retén.',
  ba_10: 'Faltan otras tres notas. Están en tres antenas repetidoras, una en cada ciudad. Apúrate, porque Los Callados también las buscan, y ya están adentro.', ba_11: 'No abras esa puerta. Te lo pido yo, que ayudé a cerrarla.', ba_12: 'La hoja decía unidades, y eran personas. Yo nunca pregunté. Esa firma es mía, y voy a cargar con eso toda la vida.',
  ba_e_1: 'Necesito una llave de paso de bronce. En las bodegas hay. No me traigas una de plástico, porque esas se rompen.', ba_h_1: 'Mira cómo pesa. Con esta llave se cierra cualquier tubería. O se abre, depende de para dónde la gires.', ba_e_2: 'En la oficina de aguas quedó un plano del drenaje. Tráemelo. Primero lo quiero ver, y luego lo voy a quemar.', ba_h_2: 'El tubo mide cuarenta y dos centímetros de ancho. Por ahí cabe un perro. O un muchacho muy flaco.', ba_e_3: 'En la mina hay una bomba de agua que todavía sirve, pero la cuida un animal enorme. Mátalo, y yo me encargo de conectarla.', ba_h_3: 'Esta bomba puede subir agua hasta la punta de un cerro. No me preguntes para qué la quiero.',
  ba_r_1: 'Si el tubo hace ruido, es que todavía lleva agua.', ba_r_2: 'No tomes agua de la llave. Nunca, aunque se vea limpia.', ba_c: 'Necesito un favor. Y que no se lo cuentes a nadie.', ba_z: 'Aquí ya se puede tomar agua de la llave. Yo mismo puse la tubería.',
  // Sargento Reyes
  re_i1: 'Alto ahí. No hay paso, no hay informes y no hay café. Sobre todo no hay café.', re_9a: 'Llevo veintitrés años en este puesto. Si vienes a ocupar mi lugar, llegas tarde. Si vienes a preguntar, pregunta rápido.', re_9b: 'Yo cerré esa puerta. Le puse once cordones de soldadura. Golpearon desde adentro tres días, y luego dejaron de golpear.', re_9c: 'Nunca me lo dijeron. Me ordenaron soldar la puerta y no hacer preguntas. Desde entonces casi no duermo.', re_9d: 'Porque nadie me avisó que ya podía irme. Y porque si un día vuelven a golpear, quiero estar aquí para escucharlo.', re_9e: 'Con una barreta no vas a poder. Necesitas un soplete. Consigue un tanque de oxígeno en el hospital, y Don Cuco te arma uno. Cuando abras esa puerta, quítate de enfrente.', re_9f: 'Eso dije yo también, y mírame. Por si cambias de idea: consigue un tanque de oxígeno en el hospital, y Don Cuco te arma un soplete.',
  re_11: 'Si vas a abrir esa puerta, ahí voy a estar. Todavía no sé si para ayudarte o para detenerte.', re_12: 'Ya nadie está golpeando la puerta. Pido permiso para dejar mi puesto.',
  re_e_1: 'Llevo años sin dormir una noche completa. Cuídame el retén una sola noche, para que yo pueda descansar.', re_h_1: 'Dormí. Soñé que golpeaban la puerta, pero dormí. Gracias.', re_e_2: 'Mi pelotón murió en un búnker, y se volvieron Secos. Acaba con ellos y tráeme sus placas, para que por fin descansen.', re_h_2: 'Ontiveros. Salas. Quijada. Ya pueden descansar, muchachos. Es una orden.', re_e_3: 'Quiero ver la orden de cerrar esa puerta. Me la dieron por radio, y nunca vi el papel. Si existe, está en la comandancia.', re_h_3: 'Si el contenido pregunta, no contestar. Eso dice. ¿Qué clase de contenido hace preguntas? ¿Qué fue lo que encerré?',
  re_r_1: 'Sin novedad. Veintitrés años sin novedad.', re_r_2: 'En las noches se ven luces al norte. No las reporto, porque ya no hay a quién.', re_c: 'Tengo un trabajo para ti. Yo no puedo dejar solo el retén.', re_z: 'Hoy hubo café. Estaba malo, pero me tomé tres tazas.',
  // Don Cuco
  cu_i1: 'Pásale. Aquí arreglo todo lo que se descompone. Menos a mí.', cu_i2: 'Mi señora decía que yo platicaba más con los motores que con ella. Y tenía razón. Desde que se fue, son los únicos que me escuchan.', cu_4a: 'Sí, Julián. Venía cada mes por una bujía que no necesitaba. Lo que quería era platicar.', cu_4b: 'Siempre traía una caja llena y se metía con ella al desierto. Al rato volvía con las manos vacías.', cu_4c: 'Cosas de niño: zapatos chiquitos, lápices de colores. Nunca le pregunté para quién eran. Yo pensé que el Cuervo tenía hijos.', cu_4d: 'La última caja la dejó en una bodega, y ya no volvió por ella. Los que lo mataron la andaban buscando.', cu_9: 'Yo te armo el soplete. Pero no me digas qué puerta vas a abrir.', cu_11: 'De esa puerta no opino. Yo nomás arreglo coches.', cu_12: '¿Socorro? Soy yo, Cuco. Te guardé tu carburador todos estos años.',
  cu_e_1: 'Tu Vocho viene tosiendo. Necesita otro carburador, uno marca Solex. Búscalo en los talleres, y yo te lo instalo.', cu_h_1: 'Óyelo, ya no tose. Ahora jala mejor, y le cabe más gasolina.', cu_e_2: 'Te apuesto algo: vete en el Vocho hasta el motel, y regresa antes de que se acabe la canción. Yo pongo la gasolina.', cu_h_2: '¡Eso! Así manejaba mi señora. Por eso me enamoré de ella. Y por eso rezaba cada vez que agarraba el carro.', cu_e_3: 'Mi señora se fue en un sedán rojo la noche del apagón. Si lo encuentras en la carretera, revisa la guantera.', cu_h_3: 'Nos dieron cobijas. Eso dice. Entonces alguien la recogió. ¿Quién?',
  cu_r_1: 'Los motores no mienten. Si algo les falla, hacen ruido.', cu_r_2: 'Las piezas las consigo yo. Tú mejor cuéntame cómo está todo allá afuera.', cu_c: '¿Traes el Vocho? Entonces tengo un trabajo para ti.', cu_z: 'Le estoy enseñando a manejar a mi señora, otra vez. Ya tumbamos dos tendederos.',
  // La voz de las tres con diez
  lu_41: 'Cuarenta y uno.', lu_38: 'Treinta y ocho.', lu_33: 'Treinta y tres.', lu_29: 'Veintinueve.', lu_24: 'Veinticuatro.', lu_20: 'Veinte.', lu_15: 'Quince… Hoy hizo mucho calor.', lu_11: 'Once. Si alguien me está oyendo… No, nada. Once.', lu_7: 'Siete. En la noche ya no hay luz para dibujar.', lu_4: 'Cuatro. Me dijeron que mañana ya no hable.', lu_1: 'Buenas noches. Uno.',
  lu_12a: '¿Eres tú? ¿De verdad eres tú?', lu_12b: 'Oíamos de ti todas las noches. El señor del radio nos contaba por dónde ibas.', lu_12c: 'Somos trescientos doce. Los números que yo decía eran los días que nos quedaban de agua. Ayer dije uno.', lu_12d: 'Sí, yo te dibujé. El carro me sale mejor que tú. Perdón.', lu_12e: 'Julián es mi hermano. Salió por el desagüe a pedir ayuda, porque era el único que cabía. ¿Sí llegó?', lu_12f: 'Yo sabía que sí.', lu_12g: 'Pero alcanzó a dejarles su recado, y ustedes vinieron por nosotros. Entonces sí llegó.', lu_12h: 'Sí. Quedamos todos.', lu_r1: 'Hoy conté pájaros. No sabía que había tantos.', lu_r2: '¿Me dejas subirme a tu Vocho? Nomás una vez.', aq_1: '¡Aquí!'
});
{
  const v = { t: 'mision', p: 0, v: 0 }; Object.assign(IT, {
    libreta: { ...v, n: 'Libreta de números', d: 'Cuatro años de números apuntados, uno por noche.' }, cajaJ: { ...v, n: 'La caja de Julián', p: 2, d: 'Zapatos chicos, lápices, jabón, pastillas para el agua.' }, estuche: { ...v, n: 'Estuche vacío', d: 'Cinta 2 · A. Alcaraz · NO REPRODUCIR.' }, cinta2: { ...v, n: 'Cinta 2', d: 'La cinta que Tacho no quería volver a oír.' }, gafete: { ...v, n: 'Gafete de B. Murrieta', d: 'Ingeniería de flujo. Nivel 9.' }, oxigeno: { ...v, n: 'Tanque de oxígeno', p: 3, d: 'Está lleno. Para el soplete de Don Cuco.' }, soplete: { ...v, n: 'Soplete de Don Cuco', p: 2, d: 'Sirve para cortar la soldadura de la puerta.' }, tono: { ...v, n: 'Cartucho de tono', d: 'Trae grabada una de las cinco notas.' },
    cobre: { ...v, n: 'Rollo de cobre', p: 1, d: 'Para Nube.' }, cintaMar: { ...v, n: 'Cinta «Olas para dormir»', d: 'Para Nube.' }, gasas: { ...v, n: 'Gasas y alcohol', d: 'Para Doña Chayo.' }, registro: { ...v, n: 'Hoja del libro de nacimientos', d: 'Alguien la raspó con navaja.' }, mochilaE: { ...v, n: 'Mochila de escuela', d: 'Tiene un nombre bordado, pero ya no se lee.' }, armonica: { ...v, n: 'Armónica', d: 'Era del hermano de El Chato.' }, llaveP: { ...v, n: 'Llave de paso de bronce', p: 1, d: 'Para Baltazar.' }, plano: { ...v, n: 'Plano del drenaje pluvial', d: 'El tubo mide 42 centímetros de ancho.' }, orden: { ...v, n: 'La orden', d: 'Ordena sellar la puerta, y no explica por qué.' }, solex: { ...v, n: 'Carburador Solex', p: 1, d: 'Para el Vocho.' }, dibujo: { ...v, n: 'Un dibujo a crayón', d: 'Alguien lo dejó bajo una piedra.' }
  });
}

/* ── Herramientas de las misiones nuevas ── */
const ABR = { nube: 'nu', chayo: 'ch', chato: 'ct', baltazar: 'ba', reyes: 're', cuco: 'cu', tacho: 'ta', lucia: 'lu' };
const Seg = {
  EN: { nube: 'nu_e', chayo: 'ch_e', chato: 'ct_e', baltazar: 'ba_e', reyes: 're_e', cuco: 'cu_e' }, MAIN: ['m1', 'm2', 'm3', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9', 'm10', 'm11', 'm12'], tR: {},
  es: id => /^(m\d+|(nube|chayo|chato|baltazar|reyes|cuco)\d)$/.test(id || ''),
  // Encargo que le toca a cada quien. Lo que solo tiene sentido con la barda cerrada deja de ofrecerse cuando se abre
  toca(q) { const E = Mision.e; Vec.casas(); if (!this.EN[q]) return null; for (let i = 1; i <= 3; i++) { const id = q + i; if (E.hechas[id]) continue; if (Mision.D[id].antes && E.hechas.m12) continue; return id; } return null; },
  ayudo(q) { const H = Mision.e.hechas; return !!(H[q + 1] || H[q + 2] || H[q + 3]); },
  rato(q) { const E = Mision.e, a = ABR[q], n = this.tR[q] = (this.tR[q] || 0) + 1; if (q === 'lucia') return n % 2 ? 'lu_r1' : 'lu_r2'; if (E.hechas.m12 && n % 3 === 1) return a + '_z'; return q === 'tacho' ? (n % 2 ? 'ta_r1' : 'ta_r2') : a + '_r_' + (n % 2 ? 1 : 2); },
  // Mientras falta su voz, nadie usa su frecuencia
  mudo() { const E = Mision.e; return !!E && !E.hechas.m6 && (E.act === 'm6' || !!E.disp.m6); },
  di(L) { for (const k of L) Radio.di(k); }, ya: () => !Radio.act && !Radio.cola.length,
  // Edificio de cierto tipo, cerca de un punto, que ninguna otra misión haya usado
  ed(us, x, z, r0, r1, fn) { const E = Mision.e, ya = new Set([J.ini && J.ini.ed, E.v && E.v.cab, this.pre]); for (const k in E.d) { const d = E.d[k]; if (d.ed) ya.add(d.ed); if (d.L) for (const q of d.L) if (typeof q === 'string') ya.add(q); if (d.re) ya.add(d.re); } const U = [].concat(us), f = e => U.includes(e.uso) && !ya.has(e.id) && !/^radio$/.test(e.uso) && !(Mundo.barda && Math.floor(e.x / CH) === Mundo.barda.cx && Math.floor(e.z / CH) === Mundo.barda.cz) && (!fn || fn(e)); for (const u of U) { const e = buscaEd(x, z, r0, r1, q => q.uso === u && f(q)); if (e) return e; } return buscaEd(x, z, 0, 5200, f) || buscaEd(x, z, 0, 9000, e => !ya.has(e.id) && /^(casa|oficina|bodega|taller)$/.test(e.uso)); },
  lugar(t, x, z, no) { let m = null, md = 1e9; const us = new Set((no || []).map(q => q.cx + ',' + q.cz)); for (const q in Mision.e.v.q) { const c = Mision.e.v.q[q]; us.add(c.cx + ',' + c.cz); } for (let j = -LIMC + 3; j < LIMC - 2; j++) for (let i = -LIMC + 3; i < LIMC - 2; i++) { if (us.has(i + ',' + j) || !i && !j || !t.includes(Mundo.lugar(i, j))) continue; const X = (i + .5) * CH, Z = (j + .5) * CH, d = Math.hypot(X - x, Z - z); if (d > 140 && d < md) { md = d; m = { x: X, z: Z, cx: i, cz: j }; } } return m; },
  en: id => !!P.niv.E && P.niv.E.id === id, pe: id => pEd(edPorId(id)),
  /* Pelea por tandas con tope: sale una tanda cuando casi se acaba la anterior y nunca más de las que dice la lista.
     Quien se quede atorado o se aburra vuelve a buscarte; si se pierde lejos, reaparece cerca pero no se suma a la cuenta. */
  ataque(d, dt, c, o) {
    if (d._w === undefined) { d._w = 0; d._e = []; d._t = 0; d._i = 0; } d._t += dt; const v = d._e.filter(e => e.hp > 0 && Ent.l.includes(e)), N = o.n; d.v = v.length + N.slice(d._w).reduce((a, b) => a + b, 0);
    if (d._w < N.length && v.length <= (d._w ? 1 : 0) && d._t > (d._w ? 5 : 0)) { for (let i = 0; i < N[d._w]; i++) { const p = o.donde ? o.donde(i) : puntoCerca(c.x, c.z, o.r0 || 20, o.r1 || 34); if (!p) continue; const ti = Array.isArray(o.ti) ? o.ti[i % o.ti.length] : o.ti || 'saqueador', e = Ent.sacar(ti, p.x, p.y, p.z, Object.assign({ est: 'va', dx: P.x, dz: P.z, tE: 60, hp: o.hp || 1 }, o.L && ti === 'saqueador' ? { arma: o.L[(i + d._w * 2) % o.L.length] } : {})); if (e) { e.corre2 = true; e.corre = true; d._e.push(e); } } d._w++; d._t = 0; return; }
    d._i = v.length && v.every(e => e.est === 'quieto' || e.est === 'va' && !e.corre2) ? d._i + dt : 0; if (d._i > 6) { d._i = 0; for (const e of v) { if (e.d > 120) { const p = puntoCerca(P.x, P.z, 26, 40); e.x = p.x; e.y = p.y; e.z = p.z; e.ruta = null; } e.est = 'va'; e.corre2 = true; e.tE = 40; e.dx = P.x + (Math.random() - .5) * 6; e.dz = P.z + (Math.random() - .5) * 6; if (d._t > 45) Ent.alerta(e, 14); } }
    if (d._w >= N.length && !v.length) d._fin = 1;
  },
  // El más cercano de la tanda, solo cuando ya llevas rato buscándolo
  ultimo(d) { if (!d._e || !(d._t > 18)) return null; let m = null; for (const e of d._e) if (e.hp > 0 && Ent.l.includes(e) && (!m || e.d < m.d)) m = e; return m; },
  // Secos que no te ven: caminan hacia un punto o se quedan viendo algo
  mansos(n, donde, o) { const L = []; for (let i = 0; i < n && Ent.l.length < 26; i++) { const p = donde(i); if (!p || Sec.edificio(p.x, p.z, .6)) continue; const y = p.y ?? suelo(p.x, p.z); if (ocupado(p.x, p.z, y + .4, y + 1.6, .35)) continue; const e = Ent.sacar('seco', p.x, y, p.z, Object.assign({ manso: 1, corre: false, a: p.a ?? 0, mq: p.a }, typeof o === 'function' ? o(i) : o)); if (e) L.push(e); } return L; },
  // La gente que se junta frente a la barda, desde que la encuentras hasta que se abre
  paso(dt) {
    const E = Mision.e; if (!E || !E.hechas.final || (this.tP = (this.tP || 0) - dt) > 0) return; this.tP = 1.2; const B = Mundo.barda, jun = (E.act === 'm3' && E.paso >= 4 || E.hechas.m3) && !E.hechas.m12 && !(E.act === 'm12' && E.paso >= 3);
    if (jun && (!Eq.on || Eq.manda()) && Math.hypot(B.px - P.x, B.pz - P.z) < 104) { let n = 0; for (const e of Ent.l) if (e.manso && Math.hypot(e.x - B.px, e.z - B.pz) < 46) n++; if (n < 9) this.mansos(Math.min(14, 14 - n), () => { const a = (Math.random() - .5) * 34, r = 4 + Math.random() * 15; return { x: B.px + B.nx * r + B.nz * a, z: B.pz + B.nz * r - B.nx * a, a: Math.atan2(-B.nx, -B.nz) + (Math.random() - .5) * .5 }; }, { fijo: 1 }); }
    if (E.hechas.m12) for (const e of Ent.l) if (e.manso && !e.mx) { e.mx = e.x + B.nx * 260 + (Math.random() - .5) * 120; e.mz = e.z + B.nz * 260 + (Math.random() - .5) * 120; e.mv = 1; }
  },
  nota(f, t = 0, d = .9, v = .2) { const C_ = Son.ctx; if (!C_ || !Son.efe) return; const t0 = C_.currentTime + t; for (const [m, g] of [[1, 1], [.5, .55], [2.002, .18]]) { const o = C_.createOscillator(), k = C_.createGain(); o.type = m === 1 ? 'triangle' : 'sine'; o.frequency.value = f * m; k.gain.setValueAtTime(0, t0); k.gain.linearRampToValueAtTime(v * g, t0 + .03); k.gain.setTargetAtTime(0, t0 + d * .55, d * .4); o.connect(k); k.connect(Son.efe); o.start(t0); o.stop(t0 + d * 3); } },
  NOTAS: [392, 523.25, 466.16, 349.23, 587.33],
  tono(v = .3) { this.NOTAS.forEach((f, i) => { this.nota(f, i * .95, 1.3, v); }); },

  // ── Quién llama y para qué ──
  LL: { m1: ['tacho'], m2: ['tacho', ['ta_2']], m3: ['nube', ['nu_3']], m4: ['tacho', ['ta_4']], m5: ['nube', ['nu_5']], m6: ['nube', ['nu_6']], m7: ['tacho', ['ta_7']], m8: ['tacho', ['ta_8']], m9: null, m10: ['baltazar', ['ba_10']], m11: ['tacho', ['ta_11a']], m12: null },
  telefono() {
    const E = Mision.e, H = E.hechas, n = this.MAIN.find(k => !H[k]); Vec.casas(); E.tLl = 130 + Math.random() * 90;
    if (n && !E.disp[n] && !(n === 'm12' && !H.m11)) { Mision.ofrece(n); if (!E.d[n] || E.d[n].x === undefined) { delete E.disp[n]; delete E.d[n]; return; } Mision.sno[n] = 1; const L = this.LL[n]; if (!L) return; const [q, l] = L, vo = l || [E.d.final && E.d.final.r === 'tacho' ? 'ta_1b' : 'ta_1a', 'ta_1c']; Radio.llama(() => { this.di(vo); Mision.pregunta(n, 0); }, () => { UI.aviso(Vec.Q[q].n + ' dejó algo marcado en tu mapa'); }, q); return; }
    // Los vecinos con los que ya platicaste: primero lo suyo, luego trabajos que se repiten
    const V = Object.keys(this.EN).filter(q => E.v.f['c_' + q] && Vec.Q[q].des(E)); if (E.disp.m6 && !H.m6) E.tLl = 200;
    const U = V.map(q => [q, this.toca(q)]).filter(u => u[1] && !E.disp[u[1]] && !(H[u[0] + 1] === undefined && Math.random() < .35)); if (U.length && Math.random() < .7) { const [q, id] = U[Math.random() * U.length | 0]; Radio.llama(() => { Radio.di(this.EN[q] + '_' + id.slice(-1)); Mision.ofrece(id); Mision.sno[id] = 1; Mision.pregunta(id, 0); }, () => { Mision.ofrece(id); Mision.sno[id] = 1; UI.aviso(Vec.Q[q].n + ' dejó algo marcado en tu mapa'); }, q); return; }
    if (E.d.con) return; const d = Mision.nuevoContrato(); if (!d) { E.tLl = 60; return; } const W = V.filter(q => this.ayudo(q)), q = W.length && Math.random() < .72 || this.mudo() ? W[Math.random() * W.length | 0] : null; if (!q && this.mudo()) return; if (q) { d.q = q; d.k *= 1.25; }
    Radio.llama(() => { if (q) Radio.di(ABR[q] + '_c'); else { Radio.di('c_llamada'); Radio.di('c_' + d.tipo); } E.d.con = d; Mision.pregunta('con', q ? 0 : 1); }, () => { }, q);
  }
};
Mision.sella = function (k, v) { Vec.e.f[k] = v; if (k === 'cu') Vec.e.cu = v; };
// Esperar sentado: se va la luz un momento y pasa el tiempo para todos
Mision.espera = function (h) {
  if (J.cine) return; const f = $('negro'); f.className = 'on'; J.cine = { tipo: 'espera', t: 0 }; setTimeout(() => { if (J.menu || !J.cine || J.cine.tipo !== 'espera') { f.className = ''; return; } let k = h - J.hora; if (k < 0) { k += 24; J.dia++; J._ev = { d: 1 }; } J.hora = h; if (!Eq.on) P.sue = Math.max(12, P.sue - k * 1.6); P.sed = Math.max(12, P.sed - k * 1.4); P.ham = Math.max(12, P.ham - k * 1.1); J.cine = null; f.className = ''; }, 1500);
};

/* ── Las doce ── */
{
  const V = q => Vec.pos(q) || Vec.casas().q[q], B = () => Mundo.barda, puerta = () => ({ x: B().px + B().nx * 1.2, z: B().pz + B().nz * 1.2 }), nar = (d, L) => { Radio.cola.length = Math.min(Radio.cola.length, 1); Seg.di(L); }, habla = (q, nodo, t) => ({ t, pos: () => V(q), hab: q, nodo, on: (d, k, o) => k === 'hablo' && o === nodo }), cuenta = n => Mision.sella('cu', n), oido = () => Mision.tP > 2.5 && Seg.ya() || Mision.tP > 70;
  const entra = (t, voz) => ({ t, voz, pos: d => Seg.pe(d.ed), fin: d => Seg.en(d.ed) }), halla = (t, it, fn) => ({ t, pos: d => Mision.oPos(d), paso(d) { Mision.esconde(d, it, fn); }, fin: () => P.tiene(it) });
  const lejos = (d, r) => Math.hypot(d.x - P.x, d.z - P.z) > r;
  Object.assign(Mision.D, {
    m1: {
      n: 'Tres diez', des: 'Alguien transmite un número todas las noches a las 3:10.', premio: { f: 180, xp: 420 }, radio: 60,
      prep(d) { const c = Vec.casas().q.nube; d.x = c.x; d.z = c.z; const e = Mundo.plan(c.cx, c.cz).eds[0], p = e && pEd(e); if (p) { d.ex = p.x; d.ez = p.z; } },
      pasos: [
        { t: 'Ve a la antena sola en el desierto', pos: d => d, ver(d) { m1cosas(d); }, fin: d => dJ(d) < 24 && Ent.hostiles <= 0 },
        { t: 'Conecta la consola', pos: d => Vec.prop('consola') || d, ver(d) { m1cosas(d); }, on: (d, t) => t === 'consola' },
        { t: d => J.hora > 3.2 || J.hora < 2.9 ? 'Espera a las 3:10' : 'Ya casi son las 3:10', pos: d => Vec.prop('silla') || d, ini() { const p = Vec.prop('consola'); if (p) p.on = 1; }, ver(d) { m1cosas(d); const p = Vec.prop('consola'); if (p) p.on = 1; }, fin: d => J.hora >= 3.16 && J.hora < 3.8 && !lejos(d, 60) },
        {
          t: 'Escucha', pos: d => null, ini(d) { cuenta(41); Seg.di(['lu_41', 'ta_1d', 'ta_1e', 'ta_1f', 'ta_1g']); }, fin: oido,
          ver(d) { m1cosas(d); }, paso(d) { if (d._s) return; d._s = 1; const b = B(), a = Math.atan2(b.x - d.x, b.z - d.z), s = Math.sin(a), c = Math.cos(a); Seg.mansos(11, i => { const u = -22 - (i % 4) * 7 - Math.random() * 5, w = (i - 5) * 3.1 + (Math.random() - .5) * 2; return { x: P.x + s * u + c * w, z: P.z + c * u - s * w, a }; }, i => ({ mx: b.px, mz: b.pz, mv: .95 + (i % 3) * .12 })); }
        }
      ],
      alFin() { Mision.sella('gente', 1); Radio.di('ta_1h'); Mision.e.tLl = 70; }
    },
    m2: {
      n: 'La libreta', des: 'Alguien contestó al número desde una casa.', premio: { f: 160, xp: 420, it: { venda: 2 } }, radio: 36,
      prep(d) { const c = V('nube'), e = Seg.ed('casa', c.x, c.z, 60, 2600, q => q.w >= 3); d.ed = e.id; Object.assign(d, Seg.pe(e.id)); },
      pasos: [
        entra('Entra a la casa'), halla('Busca desde dónde contestaron', 'libreta'),
        { t: d => 'Te siguieron: defiéndete' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), ini(d) { UI.nota('Libreta de números', '«La cuenta empezó en 1460. Los jueves se le oye tos. En mayo bajó de dos en dos. No son días, ya lo comprobé: cuando hace calor, baja más rápido.»'); Seg.di(['nu_2a', 'nu_2b']); }, paso(d, dt) { if (Mision.tP < 5) return; Seg.ataque(d, dt, Seg.pe(d.ed), { n: [3], L: ['ak', 'mp5', 'r870'], r0: 22, r1: 36 }); }, fin: d => d._fin },
        Object.assign(habla('nube', 'm2', 'Ve con la dueña de la libreta'), { ini() { UI.nota('Volante en la bolsa de un muerto', '«Los que hablan por radio los atraen. Apaga el tuyo, o te lo apagamos nosotros. —Los Callados»'); } })
      ],
      alFin() { cuenta(38); if (Vec.f('libreta') !== 'mia' && P.tiene('libreta')) P.quita('libreta'); Mision.e.tLl = 60; }
    },
    m3: {
      n: 'Tres puntos', des: 'Medir la señal desde tres lados y ver dónde se cruzan las líneas.', premio: { f: 260, xp: 560, it: { placa: 2 } }, radio: 50,
      prep(d) {
        const b = B(), L = []; const bien = (x, z) => { const i = Math.floor(x / CH), j = Math.floor(z / CH); return Math.abs(i) < LIMC - 5 && Math.abs(j) < LIMC - 5 && !Mundo.ciudadEn(i, j) && !Mundo.lugar(i, j) && !Mundo.viaX(i, j) && !Mundo.viaZ(i, j) && !Paraje.de(i, j); }; const a0 = Math.atan2(b.nx, b.nz);
        for (const u of [-.95, .95, 2.75]) { let m = null; for (let k = 0; k < 60 && !m; k++) { const a = a0 + u + (k % 2 ? -1 : 1) * (k >> 1) * .05, r = 620 + (k % 5) * 60, x = b.x + Math.sin(a) * r, z = b.z + Math.cos(a) * r; if (bien(x, z)) m = [x, z]; } m = m || [b.x + Math.sin(a0 + u) * 420, b.z + Math.cos(a0 + u) * 420]; L.push(m); } const c = V('nube'); L.sort((p, q) => Math.hypot(p[0] - c.x, p[1] - c.z) - Math.hypot(q[0] - c.x, q[1] - c.z)); d.P = L; d.ln = 0; d.x = L[0][0]; d.z = L[0][1];
      },
      pasos: [
        ...[0, 1].map(k => mide(k)),
        { t: d => 'Defiéndete de Los Callados' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), lug: d => ({ x: d.P[1][0], z: d.P[1][1] }), paso(d, dt) { Seg.ataque(d, dt, { x: d.P[1][0], z: d.P[1][1] }, { n: [2, 3], L: ['ak', 'uzi', 'r700', 'm4'], r0: 34, r1: 52 }); }, fin: d => d._fin },
        mide(2),
        { t: 'Ve a donde se cruzan las líneas', pos: () => ({ x: B().px, z: B().pz }), fin: () => Math.hypot(B().px - P.x, B().pz - P.z) < 15 },
        { t: 'Toca la puerta de la barda', pos: () => puerta(), on: (d, t) => t === 'toco' },
        { t: 'Escucha', ini() { Seg.di(['nu_3d', 'nu_3e', 'ta_3']); }, fin: oido }
      ],
      alFin() { cuenta(33); Mision.sella('barda', 1); Mision.e.tLl = 80; }
    },
    m4: {
      n: 'Lo que compraba Julián', des: 'Ezequiel le fiaba cosas que Tacho nunca encargó.', premio: { f: 220, xp: 520, it: { antib: 1 } }, radio: 34,
      prep(d) { const c = Mundo.ciudades.slice().sort((a, b) => Math.hypot(a.x - P.x, a.z - P.z) - Math.hypot(b.x - P.x, b.z - P.z))[0]; d.x = c.x + 24.6; d.z = c.z + 52.4; const k = V('cuco'), e = Seg.ed(['bodega', 'mercado', 'taller'], k.x, k.z, 120, 3000, q => q.w * q.d >= 18); d.ed = e.id; const b = B(), a = Math.atan2(b.nx, b.nz) + 2.2; d.cx = b.x + Math.sin(a) * 235; d.cz = b.z + Math.cos(a) * 235; },
      pasos: [
        { t: 'Pídele la cuenta a Ezequiel', pos: d => ({ x: d.x, z: d.z }), ver(d) { if (dJ(d) < 60) Vec.mete('cuenta', d.x, d.z, { t: 'cuenta', n: 'La cuenta de Julián', al: .7, rot: Math.PI }); }, on: (d, t) => t === 'cuenta' },
        Object.assign(habla('cuco', 'm4', 'Pregúntale a Don Cuco por la bujía'), {}),
        entra('Entra a la bodega donde Julián dejó la caja'), halla('Encuentra la caja', 'cajaJ'),
        { t: 'Lleva la caja al desagüe, como hacía Julián', pos: d => desague(d), ver(d) { desague(d, 1); }, on: (d, t) => t === 'dejo' },
        {
          t: d => listo(d) ? 'Vuelve al desagüe' : 'Espera a que amanezca', pos: d => listo(d) ? desague(d) : null, lug: d => desague(d), ini(d) { if (d.dd === undefined) { d.dd = J.dia; d.dh = J.hora; } },
          ver(d) { const c = desague(d, 1); if (c && c.k) { c.caja = !listo(d) && Vec.f('caja') === 'dio' ? 1 : 0; c.papel = listo(d) ? 1 : 0; } }, on: (d, t) => t === 'papel'
        }
      ],
      alFin() { cuenta(29); UI.crayon(Vec.f('caja') === 'dio' ? 0 : 1); setTimeout(() => Radio.di('nu_4'), 2600); Mision.e.tLl = 90; }
    },
    m5: {
      n: 'El Chato', des: 'Un saqueador pide auxilio. Dice que sabe para qué quería el Cuervo los núcleos.', premio: { f: 280, xp: 620, it: { granada: 2 } }, radio: 70,
      prep(d) { const c = Vec.casas().q.chato; d.x = c.x; d.z = c.z; const e = Seg.ed(['bodega', 'taller', 'mercado'], c.x, c.z, 150, 3000, q => q.w * q.d >= 16); d.ed = e.id; },
      pasos: [
        { t: 'Encuentra al que pide auxilio', pos: d => d, fin: d => dJ(d) < 70 },
        { t: d => 'Quítaselos de encima' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d) || d, lug: d => d, paso(d, dt) { Seg.ataque(d, dt, d, { n: [3, 3], L: ['uzi', 'ak', 'r870', 'm4', 'w94'], r0: 6, r1: 24 }); }, fin: d => d._fin },
        habla('chato', 'm5', 'Habla con el que gritaba'), entra('Entra a la bodega del Cuervo'), halla('Busca la cinta que escondía el Cuervo', 'estuche')
      ],
      alFin() { cuenta(24); UI.nota('Estuche vacío', '«Cinta 2 · A. Alcaraz · NO REPRODUCIR.» Abajo, con otra letra: «Esta cinta se la devolví al viejo del radio. Que él cuente lo que hizo, si se acuerda. —El Cuervo»'); setTimeout(() => Radio.di('ta_5'), 6500); P.quita('estuche'); Mision.e.tLl = 100; }
    },
    m6: {
      n: 'Silencio', des: 'Tacho lleva dos noches sin hablar por el radio.', premio: { f: 260, xp: 700, it: { suero: 1 } }, radio: 40,
      prep(d) { const s = J.ini, pr = Mision.e.d.prologo, c = Mundo.ciudades[1], f = q => q.uso === 'casa' && q.id !== s.ed && !(pr && q.id === pr.ed) && Mundo.ciudadEn(Math.floor(q.x / CH), Math.floor(q.z / CH)) === c, e = buscaEd(s.x, s.z, 45, 150, q => f(q) && q.w >= 3) || buscaEd(s.x, s.z, 12, 400, f) || buscaEd(s.x, s.z, 12, 3000, q => q.uso === 'casa' && q.id !== s.ed); Vec.e.cab = d.ed = e.id; Object.assign(d, Seg.pe(e.id)); d.tk = 0; const b = B(), a = Math.atan2(b.x - c.x, b.z - c.z), r = c.r * CH + 150; d.ax = c.x + Math.sin(a) * r; d.az = c.z + Math.cos(a) * r; d.aa = a; },
      pasos: [
        entra('Busca de dónde sale la voz', 'nu_6a'), { t: 'Revisa la mesa del radio', pos: d => Vec.prop('mesaR') || Seg.pe(d.ed), on: (d, t) => t === 'mesa' },
        { t: 'Alcánzalo', pos: d => camina(d), ini() { Radio.di('nu_6b'); }, ver(d) { camina(d, 0); }, paso(d, dt) { camina(d, dt); }, fin: d => { const h = Vec.act.get('tachoA'); return !!h && Math.hypot(h.x - P.x, h.z - P.z) < 9; } },
        { t: 'No te oye: contéstale por el radio', pos: d => camina(d), ver(d) { camina(d, 0); }, paso(d, dt) { camina(d, dt); }, on: (d, t) => t === 'contesto' },
        { t: d => 'Protege a Tacho' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), lug: d => camina(d), ini(d) { d.pa = 1; }, ver(d) { camina(d, 0); }, paso(d, dt) { if (d._w === undefined) { d._e = []; for (const e of Ent.l) if (e.manso) { e.manso = 0; e.corre = Math.random() < .5; Ent.alerta(e, 30); d._e.push(e); } d._w = d._e.length ? 1 : 0; d._t = 0; d._i = 0; } Seg.ataque(d, dt, camina(d), { n: [6, 4], ti: 'seco', r0: 22, r1: 36 }); }, fin: d => d._fin },
        Object.assign(habla('tachoA', 'm6', 'Habla con Tacho'), { pos: d => camina(d), ver(d) { camina(d, 0); } })
      ],
      alFin() { cuenta(20); Mision.e.tLl = 110; }
    },
    m7: {
      n: 'Cinta 2', des: d => 'Tacho ya se acordó de dónde dejó la cinta: en una oficina de la Núcleo Tec.', premio: { f: 320, xp: 760, it: { 'a:mp5': 1, m9: 120 } }, radio: 40,
      prep(d) { if (!Vec.e.cab) Mision.D.m6.prep({}); const c = Mundo.ciudades[1], e = Seg.ed(['oficina'], c.x, c.z, 500, 5200, q => q.pisos >= 2 && q.w * q.d >= 20); d.ed = e.id; d.sol = 1; Object.assign(d, Seg.pe(e.id)); },
      pasos: [entra('Entra a la oficina de la Núcleo Tec'), halla('Encuentra la cinta 2', 'cinta2'), { t: 'Ponla en la cabina de la XESAL', pos: () => Vec.prop('mesaR') || Seg.pe(Vec.e.cab), lug: () => Seg.pe(Vec.e.cab), on: (d, t) => t === 'cinta' }, Object.assign(habla('tacho', 'm7', 'Habla con Tacho'), { pos: () => Vec.act.get('tacho') || Seg.pe(Vec.e.cab) })],
      alFin() { cuenta(15); P.quita('cinta2'); Mision.e.tLl = 75; }
    },
    m8: {
      n: 'El gafete', des: 'B. Murrieta, ingeniero de flujo. Firmó la orden.', premio: { f: 300, xp: 780 }, radio: 40,
      prep(d) { const c = Mundo.ciudades[0], e = Seg.ed(['oficina', 'banco'], c.x, c.z, 0, 2600, q => q.pisos >= 2); d.ed = e.id; Object.assign(d, Seg.pe(e.id)); },
      pasos: [entra('Entra a la oficina de Murrieta'), halla('Busca algo con su foto', 'gafete'), Object.assign(habla('baltazar', 'm8', 'Habla con el de las botas amarillas'), { ini() { UI.nota('Gafete', '«B. MURRIETA · INGENIERÍA DE FLUJO · NIVEL 9.» La foto tiene veintitrés años menos, pero las botas amarillas son las mismas que viste en la mina.'); } })],
      alFin() { cuenta(11); P.quita('gafete'); Mision.ofrece('m9'); UI.aviso('El retén de Reyes quedó marcado en el mapa', 2); }
    },
    m9: {
      n: 'La soldadura', des: 'La sargento que soldó la puerta sigue en su retén.', premio: { f: 360, xp: 860, it: { placa: 2, m762: 60 } }, radio: 60,
      prep(d) { const c = Vec.casas().q.reyes; d.x = c.x; d.z = c.z; const e = Seg.ed('hospital', c.x, c.z, 0, 5200); d.ed = e.id; },
      pasos: [
        { t: 'Ve al retén', pos: () => V('reyes'), fin: d => dJ(d) < 46 },
        { t: d => 'Defiende el retén' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), lug: d => d, paso(d, dt) { Seg.ataque(d, dt, d, { n: [5, 6], ti: ['seco', 'seco', 'coyote'], r0: 30, r1: 48 }); }, fin: d => d._fin },
        habla('reyes', 'm9', 'Habla con la sargento'), entra('Entra al hospital por oxígeno'), halla('Busca un tanque de oxígeno lleno', 'oxigeno'), habla('cuco', 'm9b', 'Llévaselo a Don Cuco')
      ],
      alFin() { cuenta(7); P.quita('oxigeno'); P.da('soplete', 1, 1); Mision.e.tLl = 60; }
    },
    m10: {
      n: 'Cinco tonos', des: 'Hay tres notas en tres antenas repetidoras, una en cada ciudad. Los Callados también las buscan.', premio: { f: 480, xp: 980, it: { 'a:r700': 1, m308: 40 } }, radio: 40,
      prep(d) { const C_ = Mundo.ciudades.filter(c => c.r >= 4), L = []; for (const [i, u] of [['hotel', 'deptos'], ['cine', 'casino'], ['banco', 'oficina']].entries()) { const c = C_[i % C_.length], e = buscaEd(c.x + 32, c.z + 32, 0, c.r * CH, q => q.uso === u[0]) || buscaEd(c.x + 32, c.z + 32, 0, c.r * CH, q => q.uso === u[1]) || Seg.ed(u, c.x, c.z, 0, 3000); L.push(e.id); } d.L = L; d.ed = L[0]; d.man = L[1]; Object.assign(d, Seg.pe(L[0])); },
      pasos: [
        ...[0, 1, 2].flatMap(k => [
          { t: ['Entra a la primera repetidora', 'Entra a la segunda repetidora', 'Entra a la tercera repetidora'][k], pos: d => Seg.pe(d.L[k]), ini(d) { d.ed = d.L[k]; d.obj = null; }, paso(d) { if (k === 1) butacas(d); }, fin: d => Seg.en(d.L[k]) },
          { t: k === 1 ? 'Busca el cartucho sin despertarlos' : 'Busca el cartucho', pos: d => Mision.oPos(d), paso(d) { if (k === 1) butacas(d); Mision.esconde(d, 'tono'); }, fin: () => P.tiene('tono', k + 1) }
        ]),
        { t: 'Escucha: falta una nota', ini() { Radio.di('nu_10'); }, fin: oido }
      ],
      alFin() { cuenta(4); Mision.e.tLl = 70; }
    },
    m11: {
      n: 'Uno', des: 'Cargar las cinco notas en la antena de Ciudad Ocaso.', premio: { f: 500, xp: 1100, it: { suero: 1 } }, radio: 45,
      prep(d) { const c = Mundo.ciudades[0], e = buscaEd(c.x + 32, c.z + 32, 0, 200, q => q.principal && q.uso === 'radio'); d.ed = e.id; Object.assign(d, Seg.pe(e.id)); },
      pasos: [
        { t: 'Vuelve a la antena grande', pos: d => Seg.pe(d.ed), ini(d) { cuenta(1); const L = Object.keys(Seg.EN).filter(q => Vec.f('c_' + q)).map(q => ABR[q] + '_11'); Seg.di(L); }, fin: d => Seg.en(d.ed) },
        { t: 'Carga las cinco notas', pos: d => objDe(d.ed, q => q.t === 'nucleo') || Seg.pe(d.ed), ini(d) { if (!d.rg) { d.rg = 1; regalos(); } }, on: (d, t) => t === 'antena' },
        { t: d => 'Defiéndete: suben Los Callados' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), lug: d => cenEd(edPorId(d.ed)), paso(d, dt) { Seg.ataque(d, dt, cenEd(edPorId(d.ed)), { n: Seg.ayudo('chato') ? [3, 3, 4] : [3, 4, 5], L: ['ak', 'm4', 'r870', 'mp5', 'uzi'], donde: () => pisoCerca(d.ed) }); }, fin: d => d._fin },
        { t: 'Escucha', ini() { Seg.di(['ta_11b', 'ta_11c']); }, fin: oido }
      ],
      alFin() { P.quita('tono', P.inv.tono || 0); Mision.ofrece('m12'); Mision.sno.m12 = 1; UI.aviso('Tacho manda el tono a las 3:10. La barda quedó marcada', 2); }
    },
    m12: {
      n: 'La hora', des: 'Tienes que estar frente a la puerta cuando se abra, a las 3:10.', premio: { f: 1500, xp: 2500, it: { suero: 2, placa: 4 } }, radio: 60,
      prep(d) { d.x = B().px + B().nx * 5; d.z = B().pz + B().nz * 5; },
      pasos: [
        { t: 'Llega a la barda', pos: d => d, fin: d => dJ(d) < 22 },
        { t: 'Espera a las 3:10', pos: () => puerta(), fin: d => J.hora >= 3.16 && J.hora < 3.8 && !lejos(d, 60) },
        {
          t: () => 'Corta la soldadura · ' + (Vec.f('co') || 0) + ' de 3', pel: 1, pos: () => puerta(), lug: d => d, ini() { cuenta(0); Radio.di('nu_12'); },
          paso(d) { if (d._k === undefined) d._k = -1; const co = Vec.f('co') || 0; if (d._k < co && Mision.tP > 4) { d._k = co; const L = Ent.l.filter(e => e.manso).sort((a, b) => a.d - b.d); let n = 0; for (const e of L) if (n < 3) { n++; e.manso = 0; Ent.alerta(e, 20); } for (; n < 3 && Ent.l.length < 24; n++) { const p = puntoCerca(d.x, d.z, 24, 38), e = Ent.sacar('seco', p.x, p.y, p.z, { est: 'va', dx: P.x, dz: P.z, tE: 40 }); if (e) e.corre2 = true; } } },
          on: (d, t) => t === 'corte' && (Vec.f('co') || 0) >= 3, fin: () => (Vec.f('co') || 0) >= 3
        },
        { t: 'Espera a que se abra', ini(d) { Villa.abre(); for (const e of Ent.l) if (e.manso === 0 && !e.t.jefe && e.est === 'caza') e.sabe = 2; }, fin: () => Mision.tP > 11 },
        { t: 'Entra', pos: () => Villa.p(32, 27), fin: () => { const q = Villa.p(32, 25); return Math.hypot(q.x - P.x, q.z - P.z) < 7; } },
        habla('lucia', 'm12', 'Habla con quien te esperaba'),
        { t: 'Escucha', ini(d) { Villa.contestan(); }, fin: () => Mision.tP > 11.5 },
        { t: 'Abre el agua', pos: () => Vec.prop('valvula') || Villa.p(32, 49), on: (d, t) => t === 'agua' },
        { t: 'Escucha', ini() { const L = ['ta_12']; for (const q of ['cuco', 'nube', 'chayo', 'chato', 'baltazar', 'reyes']) if (Vec.f('c_' + q)) L.push(ABR[q] + '_12' + (q === 'nube' ? 'b' : '')); for (const k of L) Radio.di(k, { cru: k[0] !== 't' }); }, fin: () => Mision.tP > 5 && Seg.ya() || Mision.tP > 75 }
      ],
      alFin() { P.quita('soplete'); if (P.tiene('libreta')) P.quita('libreta'); Mision.e.tLl = 160; J.hora = Math.max(J.hora, 6.2); UI.final('villa'); }
    }
  });

  // Paso de medir: planta la antenita, busca el rumbo y deja la línea dibujada en el mapa
  function mide(k) { return { t: ['Mide desde el primer punto', 'Mide desde el segundo punto', 'Mide desde el tercer punto'][k], pos: d => ({ x: d.P[k][0], z: d.P[k][1] }), ver(d) { const [x, z] = d.P[k], y = Vec.prop('gonio'); if (y && Math.hypot(y.bx - x, y.bz - z) > 14) Vec.quitaProp('gonio'); if (Math.hypot(x - P.x, z - P.z) < 90 && Sec.en(x, z) && !Sec.en(x, z).n) { const h = Vec.hueco(x, z, 0, 12); if (h) Vec.mete('gonio', h.x, h.z, { t: 'gonio', n: 'Antena de rastreo', al: 1.2, k3: k }); } }, on(d, t) { if (t !== 'midio') return; d.ln = k + 1; const p = Vec.prop('gonio'); if (p) p.on = Math.atan2(B().x - p.bx, B().z - p.bz); Radio.di(['nu_3a', 'nu_3b', 'nu_3c'][k]); return true; } }; }
  // El desagüe, a cuatro minutos a pie de la barda
  function desague(d, pon) { const p = Vec.prop('coladera'); if (p) return p; if (pon && Math.hypot(d.cx - P.x, d.cz - P.z) < 90 && Sec.en(d.cx, d.cz) && !Sec.en(d.cx, d.cz).n) { const h = Vec.hueco(d.cx, d.cz, 0, 20, 0, 1.2); if (h) { const b = B(), q = Vec.mete('coladera', h.x, h.z, { t: 'coladera', n: 'Desagüe', al: .7, rot: Math.atan2(h.x - b.x, h.z - b.z) }); return q; } } return { x: d.cx, z: d.cz }; }
  const listo = d => d.dd !== undefined && J.hora > 5.6 && (J.dia > d.dd || d.dh < 5) ;
  // La consola, la silla y la lumbre tibia de alguien que no está
  function m1cosas(d) { if (dJ(d) > 95 || !Sec.en(d.x, d.z) || Sec.en(d.x, d.z).n || Vec.prop('consola')) return; const x = d.ex ?? d.x, z = d.ez ?? d.z, e = Mundo.plan(Math.floor(d.x / CH), Math.floor(d.z / CH)).eds[0], a = e ? Math.atan2(x - (e.x + e.w * 2), z - (e.z + e.d * 2)) : 0, h = Vec.hueco(x, z, 3.4, 12, a + .3, .7); if (!h) return; Vec.mete('consola', h.x, h.z, { t: 'consola', n: 'Consola de radio', rot: a, al: 1 }); const s = Vec.hueco(h.x + Math.sin(a) * 1.7, h.z + Math.cos(a) * 1.7, .4, 4, a) || h; Vec.mete('silla', s.x, s.z, { t: 'silla', n: 'Silla de playa', rot: a + Math.PI, al: .6 }); const l = Vec.hueco(s.x + Math.cos(a) * 2.6, s.z - Math.sin(a) * 2.6, .2, 5, a) || s; Vec.mete('lumbreV', l.x, l.z, { t: 'cocina', n: 'Fogata tibia', al: .4 }); const n = Vec.hueco(h.x + Math.cos(a) * 1.2, h.z - Math.sin(a) * 1.2, .1, 3, a, .2) || h; Vec.mete('papelN', n.x, n.z, { t: 'papelN', n: 'Papel bajo una piedra', al: .3 }); }
  /* Tacho caminando dormido entre los Secos. Su lugar sale de un solo número (metros andados), así que en equipo todos lo ven en el mismo punto */
  function camina(d, dt) {
    if (d.x1 !== undefined && d.pa) { const h = Vec.act.get('tachoA'); if (h) { h.v = 0; return h; } } const s = Math.sin(d.aa), c = Math.cos(d.aa); if (dt && !d.pa) { d._u = (d._u || 0) + dt; if (d._u > .5) { d.tk = +(d.tk + d._u * .62).toFixed(2); d._u = 0; } } const m = d.tk + (d._u || 0) * .62, x = d.ax + s * m, z = d.az + c * m; let h = Vec.act.get('tachoA');
    if (!h) { if (Math.hypot(x - P.x, z - P.z) > 105 || !Gente.t || !Gente.t.tacho || !Sec.en(x, z) || Sec.en(x, z).n) return { x, z }; h = Vec.pon('tachoA', x, suelo(x, z), z, d.aa, { q: 'tachoA', m: 'tacho', n: 'Tacho', suelta: 1, firme: 1, hace: 'sen' }); h.hace = 'qui'; h.obj.t = 'tachoA'; h.obj.n = 'Tacho'; h.guion = (h, dt) => { const E = Mision.e, D = E.d.m6; if (E.act !== 'm6') { if (Math.hypot(h.x - P.x, h.z - P.z) > 55 || E.hechas.m6 && h.d > 26) { G.escena.remove(h.p.m); Vec.act.delete('tachoA'); } return; } const an = !D.pa && E.paso < 4; h.v = an ? .62 : 0; h.mudo = E.paso < 2; h.obj.t = E.paso === 3 ? 'tachoA' : 'gente'; if (an) { const m = D.tk + (D._u || 0) * .62, X = D.ax + Math.sin(D.aa) * m, Z = D.az + Math.cos(D.aa) * m; h.mx = X; h.mz = Z; const k = 1 - Math.exp(-dt * 3); mover(h, (X - h.x) * k, (Z - h.z) * k, .28, 1.7, .5); h.a0 = D.aa; if (Math.hypot(X - h.x, Z - h.z) > 5) { h.x = X; h.z = Z; } } else { D.x1 = h.x; } h.y = piso(h.x, h.z, h.y + .4, .2, .5); if (an && (h.tv = (h.tv ?? 1.5) - dt) < 0) { h.tv = 8.5; Son.pon('ta_queda', { x: h.x, y: h.y + 1.6, z: h.z, al: 46, v: .9 }); if (h.d < 26) { UI.sub('TACHO', TX.ta_queda); setTimeout(() => { if (!Radio.act) UI.sub(null); }, 1900); } } }; }
    if (dt && !d._m) { d._m = 1; Seg.mansos(8, i => { const u = (i - 3.5) * 2.6, w = (i % 2 ? 1 : -1) * (2.4 + (i % 3) * 1.3); return { x: x + s * u + c * w, z: z + c * u - s * w, a: d.aa }; }, { mx: B().px, mz: B().pz, mv: .62 }); } return h;
  }
  // Los del cine: sentados o de pie, viendo una pantalla en blanco
  function butacas(d) { const k = d.L[1], e = edPorId(k); if (d._bu) return; const p = Sec.pisos.get(k + ':0'); if (!p || !e.D || Math.hypot(e.x + e.w * 2 - P.x, e.z + e.d * 2 - P.z) > 60) return; d._bu = 1; const R = e.D.pis[0].R.slice().sort((a, b) => b.cel.length - a.cel.length)[0], pu = Seg.pe(k), c = cenEd(e), a = Math.atan2(c.x - pu.x, c.z - pu.z), L = R.cel; Seg.mansos(Math.min(8, L.length * 2), i => { const q = L[(i * 3) % L.length]; return { x: e.x + q[0] * 4 + 1 + (i % 2) * 1.8, z: e.z + q[1] * 4 + 1 + (i % 3) * .9, y: e.y, a }; }, { fijo: 1, piso: k + ':0', casa: k }); }
  function pisoCerca(id) { const e = edPorId(id), f = P.niv.E && P.niv.E.id === id ? P.niv.f : e.pisos - 1; for (let k = 0; k < 30; k++) { const L = [...Sec.pisos.values()].filter(p => p.e.id === id && Math.abs(p.f - f) <= 1); if (!L.length) return null; const p = L[Math.random() * L.length | 0], R = e.D.pis[p.f].R, r = R[Math.random() * R.length | 0], c = r.cel[Math.random() * r.cel.length | 0], x = e.x + c[0] * 4 + 2, z = e.z + c[1] * 4 + 2, y = e.y + p.f * e.H; if (ocupado(x, z, y + .3, y + 1.6, .4) || Math.hypot(x - P.x, z - P.z) < 7 && p.f === f) continue; return { x, y, z }; } return null; }
  // Lo que mandó cada quien a la que ayudaste
  function regalos() { const L = []; for (const [q, it, n, t] of [['chayo', 'botiquin', 2, 'dos botiquines de Doña Chayo'], ['reyes', 'placa', 3, 'tres placas de Reyes'], ['cuco', 'granada', 2, 'dos granadas de Don Cuco'], ['nube', 'suero', 1, 'un suero de Nube']]) if (Seg.ayudo(q)) { P.da(it, n, 1); L.push(t); } if (Seg.ayudo('baltazar')) { P.arm = Math.max(P.arm, 1); P.da('agua', 3, 1); L.push('agua limpia de Baltazar'); } if (Seg.ayudo('chato')) L.push('y El Chato distrajo a dos'); if (L.length) UI.nota('Una bolsa en la escalera', 'Adentro hay ' + L.join(', ') + '.'); }
}

/* ── Los encargos: tres por persona, en orden, cuando se quiera ── */
{
  const V = q => Vec.pos(q) || Vec.casas().q[q], casa = q => Vec.casas().q[q], vuelve = (q, id) => ({ t: 'Vuelve con ' + Vec.Q[q].n, pos: () => V(q), hab: q, nodo: 'fin', on: (d, k, o) => k === 'hablo' && o === id }), D = Mision.D;
  const busca = (q, i, o) => { const id = q + i; D[id] = { n: o.n, des: o.des, premio: o.pr, radio: 38, antes: o.antes, q, prep(d) { const c = o.cap ? Mundo.ciudades[0] : casa(q), e = Seg.ed(o.u, c.x, c.z, o.cap ? 0 : 80, 3200, o.fn); d.ed = e.id; Object.assign(d, Seg.pe(e.id)); }, pasos: [{ t: o.t1, pos: d => Seg.pe(d.ed), fin: d => Seg.en(d.ed) }, { t: o.t2, pos: d => Mision.oPos(d), paso(d) { Mision.esconde(d, o.it); }, fin: () => P.tiene(o.it) }, Object.assign(vuelve(q, id), o.nota ? { ini() { UI.nota(...o.nota); } } : {})], alFin(d) { P.quita(o.it, P.inv[o.it] || 0); if (o.alFin) o.alFin(d); Mision.e.tLl = 80; } }; };
  const limpia = (q, i, o) => { const id = q + i; D[id] = { n: o.n, des: o.des, premio: o.pr, radio: 60, antes: o.antes, q, prep(d) { const c = casa(q), l = Seg.lugar(o.lug, c.x, c.z) || Seg.lugar(['rancho', 'motel', 'campamento', 'gasolinera', 'loncheria', 'mina'], c.x, c.z); d.x = l.x; d.z = l.z; const e = Mundo.plan(l.cx, l.cz).eds[0]; if (e && o.it) d.ed = e.id; }, pasos: [{ t: o.t1, pos: d => d, fin: d => dJ(d) < 62 }, { t: d => o.t2 + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d) || d, lug: d => d, paso(d, dt) { Seg.ataque(d, dt, d, o.p); }, fin: d => d._fin }, ...(o.luego || []), vuelve(q, id)], alFin(d) { if (o.it) P.quita(o.it, P.inv[o.it] || 0); Mision.e.tLl = 80; } }; };
  busca('nube', 1, { n: 'Cobre', des: 'Un rollo de cobre para la antena de Nube.', u: 'oficina', it: 'cobre', t1: 'Entra a la oficina', t2: 'Busca el rollo de cobre', pr: { f: 140, xp: 260, it: { circuito: 6 } } });
  limpia('nube', 2, { n: 'La otra antena', des: 'Unos saqueadores ocuparon otra antena.', lug: ['antena'], t1: 'Ve a la otra antena', t2: 'Sácalos de ahí', p: { n: [3, 2], L: ['uzi', 'w94', 'r870', 'ak'], r0: 5, r1: 20 }, pr: { f: 220, xp: 340, it: { mira: 1 } } });
  busca('nube', 3, { n: 'El mar', des: 'Una cinta con el sonido del mar, en el hotel grande.', u: 'hotel', cap: 1, it: 'cintaMar', t1: 'Entra al hotel', t2: 'Busca la cinta', pr: { f: 180, xp: 360, it: { suero: 1 } } });
  busca('chayo', 1, { n: 'Lo que no hay', des: 'Gasas y alcohol, de cualquier farmacia.', u: 'farmacia', it: 'gasas', t1: 'Entra a la farmacia', t2: 'Junta lo que quede', pr: { f: 90, xp: 240, it: { botiquin: 2 } } });
  busca('chayo', 2, { antes: 1, n: 'El registro', des: 'Una hoja del libro de nacimientos, en el hospital.', u: 'hospital', it: 'registro', t1: 'Entra al hospital', t2: 'Encuentra el libro', nota: ['Hoja arrancada', '«Julián. Sin apellido. Madre: no declarada. Lugar de nacimiento:» La línea está raspada con navaja.'], pr: { f: 160, xp: 340, it: { antib: 2 } } });
  limpia('chayo', 3, { n: 'El ojo de agua', des: 'Hay alacranes enormes en el agua que toma la gente.', lug: ['oasis', 'mina'], t1: 'Ve al ojo de agua', t2: 'Mata a los alacranes', p: { n: [2, 2], ti: 'alacran', r0: 6, r1: 18, hp: 1.3 }, pr: { f: 200, xp: 380, it: { suero: 2 } } });
  limpia('chato', 1, { n: 'Lo que debo', des: 'Un campamento con cosas que quitó El Chato.', lug: ['campamento'], t1: 'Ve al campamento', t2: 'Quítaselas', p: { n: [3, 2], L: ['ak', 'r870', 'uzi', 'm1911'], r0: 5, r1: 20 }, it: 'mochilaE', luego: [{ t: 'Busca lo que quitó', pos: d => Mision.oPos(d), paso(d) { Mision.esconde(d, 'mochilaE'); }, fin: () => P.tiene('mochilaE') }], pr: { f: 240, xp: 340, it: { m762: 60 } } });
  limpia('chato', 2, { n: 'Los que me buscan', des: 'Tres saqueadores quieren matar a El Chato.', lug: ['reten', 'choque', 'gasolinera'], t1: 'Espéralos en el retén viejo', t2: 'Acaba con los tres', p: { n: [3], L: ['m4', 'ak', 'r700'], r0: 18, r1: 34, hp: 1.7 }, pr: { f: 260, xp: 420, it: { carg: 1 } } });
  busca('chato', 3, { n: 'Dormir', des: 'La armónica de su hermano, en una bodega.', u: ['bodega', 'taller'], it: 'armonica', t1: 'Entra a la bodega', t2: 'Busca la armónica', pr: { f: 200, xp: 380, it: { granada: 3 } } });
  busca('baltazar', 1, { n: 'Llave de paso', des: 'Una llave de paso de bronce, en una bodega.', u: ['bodega', 'taller'], it: 'llaveP', t1: 'Entra a la bodega', t2: 'Busca la llave de bronce', pr: { f: 150, xp: 260, it: { agua: 5 } } });
  busca('baltazar', 2, { antes: 1, n: 'El plano del drenaje', des: 'El plano del drenaje, en la oficina de aguas.', u: 'oficina', it: 'plano', t1: 'Entra a la oficina de aguas', t2: 'Encuentra el plano', nota: ['Drenaje pluvial, tramo nueve', '«El tubo sale de un cuadro en blanco. Diámetro: cuarenta y dos centímetros.»'], pr: { f: 180, xp: 340, it: { circuito: 8 } } });
  limpia('baltazar', 3, { n: 'La bomba', des: 'En la mina hay una bomba que sirve, y un animal enorme que la cuida.', lug: ['mina', 'bunker'], t1: 'Ve a la mina', t2: 'Mata al animal', p: { n: [1, 3], ti: 'alacran', r0: 8, r1: 20, hp: 2.2 }, pr: { f: 280, xp: 440, it: { placa: 3 } } });
  D.reyes1 = { n: 'Relevo', des: 'Cubrir el retén una noche para que Reyes duerma.', premio: { f: 220, xp: 380, it: { m556: 90 } }, radio: 60, antes: 1, q: 'reyes', prep(d) { const c = casa('reyes'); d.x = c.x; d.z = c.z; }, pasos: [{ t: d => J.hora > 20.4 || J.hora < 4 ? 'Quédate en el retén' : 'Vuelve al retén cuando oscurezca', pos: d => d, fin: d => (J.hora > 20.4 || J.hora < 4) && dJ(d) < 40 }, { t: d => 'Defiende el retén' + (d.v ? ' · quedan ' + d.v : ''), pel: 1, pos: d => Seg.ultimo(d), lug: d => d, paso(d, dt) { Seg.ataque(d, dt, d, { n: [4, 4, 4], ti: ['seco', 'coyote', 'seco', 'soldado'], r0: 30, r1: 46 }); }, fin: d => d._fin }, vuelve('reyes', 'reyes1')], alFin() { Mision.e.tLl = 80; } };
  limpia('reyes', 2, { n: 'Placas', des: 'Tres soldados que se volvieron Secos, en un búnker.', lug: ['bunker', 'avion'], t1: 'Ve al búnker', t2: 'Acaba con los tres', p: { n: [3], ti: 'soldado', r0: 6, r1: 18, hp: 1.6 }, pr: { f: 240, xp: 400, it: { m762: 90, granada: 1 } } });
  busca('reyes', 3, { antes: 1, n: 'La orden', des: 'La orden por escrito, en la comandancia.', u: 'policia', it: 'orden', t1: 'Entra a la comandancia', t2: 'Encuentra la orden', nota: ['La orden', '«Sellar por fuera. No informar a la tropa del contenido. Si el contenido pregunta, no contestar.»'], pr: { f: 220, xp: 420, it: { sil9: 1 } } });
  busca('cuco', 1, { n: 'Carburador', des: 'Un Solex para el Vocho, en algún taller.', u: 'taller', it: 'solex', t1: 'Entra al taller', t2: 'Busca el carburador', pr: { f: 100, xp: 260, it: { gasolina: 10 } }, alFin() { Mision.sella('solex', 1); if (Coche.a) Coche.a.vida = 260; UI.aviso('Al Vocho ya le caben 10 litros más', 2); } });
  D.cuco2 = { n: 'Contra reloj', des: 'En el Vocho, al motel y de regreso, antes de que acabe la canción.', premio: { f: 300, xp: 400, it: { gasolina: 12 } }, radio: 40, q: 'cuco', prep(d) { const c = casa('cuco'), l = Seg.lugar(['motel', 'loncheria', 'gasolinera'], c.x, c.z); d.x = c.x; d.z = c.z; d.lx = l.x; d.lz = l.z; d.lim0 = Math.round(Math.hypot(l.x - c.x, l.z - c.z) * 2 * 1.35 / 11 + 34); }, pasos: [{ t: 'Trae el Vocho', pos: d => d, ini(d) { if (Coche.a && Coche.a.gas < 10) Coche.a.gas = 10; }, fin: d => !!P.auto && dJ(d) < 60 }, { t: d => 'Al motel · ' + UI.reloj(d.lim ?? d.lim0), pos: d => ({ x: d.lx, z: d.lz }), ini(d) { d.lim = d.lim0; }, paso(d, dt) { if ((d.lim -= dt) <= 0) Mision.falla('Se acabó la canción'); }, fin: d => Math.hypot(d.lx - P.x, d.lz - P.z) < 38 }, { t: d => 'De regreso · ' + UI.reloj(d.lim ?? 0), pos: d => d, paso(d, dt) { if ((d.lim -= dt) <= 0) Mision.falla('Se acabó la canción'); }, fin: d => dJ(d) < 42 }, vuelve('cuco', 'cuco2')], alFin() { Mision.e.tLl = 80; } };
  D.cuco3 = {
    n: 'La carta', des: 'El sedán rojo en que se fue la esposa de Don Cuco.', premio: { f: 200, xp: 420, it: { gasolina: 8 } }, radio: 40, antes: 1, q: 'cuco',
    prep(d) { const c = casa('cuco'), b = Mundo.barda; let m = null, mv = 1e9; for (const [S_, h] of [[Mundo.viasX, 1], [Mundo.viasZ, 0]]) for (const v of S_) { const i = (v >> 10) - 512, j = (v & 1023) - 512; if (Mundo.ciudadEn(i, j) || Mundo.lugar(i, j) || Mundo.ciudadEn(i - (h ? 0 : 1), j - (h ? 1 : 0)) || Mundo.lugar(i - (h ? 0 : 1), j - (h ? 1 : 0))) continue; const x = i * CH + (h ? 32 : 5.4), z = j * CH + (h ? 5.4 : 32), q = Math.hypot(x - b.x, z - b.z) + Math.abs(Math.hypot(x - c.x, z - c.z) - 700) * .4; if (q < mv) { mv = q; m = [x, z, h ? Math.PI / 2 : 0]; } } [d.x, d.z, d.a] = m; },
    pasos: [{ t: 'Busca un sedán rojo en la carretera', pos: d => d, ver(d) { sedanR(d); }, on: (d, t) => t === 'guantera' }, Object.assign(vuelve('cuco', 'cuco3'), { ini() { UI.nota('Carta en la guantera', '«Cuco: cerraron el paso y ya no pude regresar. Me quedé de este lado. Hay mucha gente. Nos dieron cobijas.»'); } })], alFin() { Mision.e.tLl = 80; }
  };
  function sedanR(d) { if (dJ(d) > 100 || Vec.prop('sedanR') || !Sec.en(d.x, d.z) || Sec.en(d.x, d.z).n) return; const y = suelo(d.x, d.z), q = Vec.mete('sedanR', d.x, d.z, { t: 'guantera', n: 'Sedán rojo', rot: d.a + .25, al: .9, mod: 'sedan', col: [.72, .16, .10] }); q.by = y; }
}

/* ── Lo que se platica ── */
const fin_ = n => () => Mision.ev('hablo', n);
const DLG = {
  i_chayo: () => ({ l: ['ch_i1', 'ch_i2'], g: ['si', 'seh'], op: menuDe('chayo').op }), i_baltazar: () => ({ l: ['ba_i1', 'ba_i2'], g: [null, 'no'], op: menuDe('baltazar').op }), i_reyes: () => ({ l: ['re_i1'], g: ['no'], op: menuDe('reyes').op }), i_cuco: () => ({ l: ['cu_i1', 'cu_i2'], g: ['si'], op: menuDe('cuco').op }),
  fin: d => { const E = Mision.e, id = E.act, q = Mision.D[id].q; return { l: [ABR[q] + '_h_' + id.slice(-1)], g: ['si'], fin: fin_(id) }; },
  m2: () => ({ l: ['nu_2c', 'nu_2d'], g: ['no', null], ya: () => Mision.sella('c_nube', 1), op: [['¿Qué están contando?', () => ({ l: ['nu_2e', 'nu_2f'], g: [null, 'no'], op: [['Ten tu libreta.', () => { Mision.sella('libreta', 'suya'); return { l: ['nu_2g'], g: ['si'], fin: fin_('m2') }; }], ['Déjamela unos días.', () => { Mision.sella('libreta', 'mia'); return { l: ['nu_2h'], g: ['no'], fin: fin_('m2') }; }]] })]] }),
  m4: () => ({ l: ['cu_4a', 'cu_4b'], ya: () => Mision.sella('c_cuco', 1), op: [['¿Y qué traía la caja?', () => ({ l: ['cu_4c', 'cu_4d'], g: ['no', null], fin: fin_('m4') })], ['¿Dónde está la última?', () => ({ l: ['cu_4d'], fin: fin_('m4') })]] }),
  m5: () => ({ l: ['ct_5a', 'ct_5b', 'ct_5c'], g: ['no', null, null], ya: () => Mision.sella('c_chato', 1), op: [['Yo prendí la antena.', () => ({ l: ['ct_5d'], g: ['si'], op: cree() })], ['¿Por qué te creería?', () => ({ l: [], op: cree() })]] }),
  m6: () => ({ l: ['ta_6a', 'ta_6b', 'ta_6c'], fin: fin_('m6') }),
  m7: () => ({ l: ['ta_7a'], ya: () => Mision.sella('c_tacho', 1), op: [['Te contestaron y aun así cortaste.', () => ({ l: ['ta_7b', 'ta_7d'], fin: fin_('m7') })], ['Solo seguías órdenes.', () => ({ l: ['ta_7c', 'ta_7d'], fin: fin_('m7') })]] }),
  m8: () => ({ l: ['ba_8a', 'ba_8b'], g: ['no', 'si'], ya: () => Mision.sella('c_baltazar', 1), op: [['¿Qué encerraron?', () => ({ l: ['ba_8c'], g: ['no'], op: b8() })], ['¿Cómo se abre?', () => ({ l: ['ba_8d'], op: b8() })]] }),
  m9: () => ({ l: ['re_9a', 're_9b'], ya: () => Mision.sella('c_reyes', 1), op: [['¿Quiénes golpeaban?', () => ({ l: ['re_9c'], g: ['no'], op: r9() })], ['¿Por qué sigues aquí?', () => ({ l: ['re_9d'], op: r9() })]] }),
  m9b: () => ({ l: ['cu_9'], g: ['si'], ya: () => Mision.sella('c_cuco', 1), fin: fin_('m9b') }),
  m12: () => ({ l: ['lu_12a', 'lu_12b', 'lu_12c'], op: [['¿Tú me dibujaste?', () => ({ l: ['lu_12d'], op: ju() })], ['¿Quién es Julián?', () => ({ l: ['lu_12e'], op: fi() })]] }),
  // Lo que ofrece cada quien, además de plática
  m_chayo: () => [['Cúrame · 15 fichas', () => { if (P.hp >= P.hpMax - 1 && P.ven <= 0) { UI.aviso('Ya tienes toda la vida'); return menuDe('chayo'); } if (P.fichas < 15) { UI.aviso('No te alcanza', 1); return menuDe('chayo'); } P.fichas -= 15; P.hp = P.hpMax; P.ven = 0; Son.pon('venda', { v: .8, seco: 1 }); UI.aviso('Como nuevo', 2); return menuDe('chayo'); }]],
  m_cuco: () => [['Arregla mi Vocho · 25 fichas', () => { const A = Coche.a; if (!A || dJ(A) > 70) { UI.aviso('Trae el Vocho más cerca', 1); return menuDe('cuco'); } if (P.fichas < 25) { UI.aviso('No te alcanza', 1); return menuDe('cuco'); } P.fichas -= 25; A.vida = 260; A.gas = Math.min((hv('tanque') || 40) + (Vec.f('solex') ? 10 : 0), A.gas + 10); Son.pon('g_fierro', { v: .7, seco: 1 }); UI.aviso('Vocho reparado y diez litros más', 2); return menuDe('cuco'); }]],
  m_reyes: () => [['¿Me vendes balas? · 30 fichas', () => { const a = P.arma, c = AR[a.id].cal; if (!c) { UI.aviso('Empuña el arma que usa esas balas', 1); return menuDe('reyes'); } if (P.fichas < 30) { UI.aviso('No te alcanza', 1); return menuDe('reyes'); } P.fichas -= 30; P.da(c, Math.round(lim(AR[a.id].cap * 2, 10, 60))); UI.municion(); return menuDe('reyes'); }]],
  m_nube: () => [['¿Qué lugares hay por aquí?', () => { const v = J.vis; let n = 0; const X = Math.floor(P.x / CH), Z = Math.floor(P.z / CH); for (let r = 1; r < 30 && n < 3; r++) for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) { const k = (X + i) + ',' + (Z + j), t = Mundo.lugar(X + i, Z + j); if (n < 3 && Math.max(Math.abs(i), Math.abs(j)) === r && t && t !== 'barda' && !v[k]) { v[k] = 1; n++; } } UI.aviso(n ? n + ' lugares nuevos en el mapa' : 'Ya conoces todo lo de cerca', 2); return menuDe('nube'); }]],
  m_baltazar: () => P.tiene('botella') ? [['¿Me llenas las botellas?', () => { const n = P.inv.botella || 0; P.quita('botella', n); P.da('agua', n); Son.pon('beber', { v: .5, r: .8 }); return menuDe('baltazar'); }]] : []
};
const cree = () => [['Te creo.', () => { Mision.sella('chato', 'si'); return { l: ['ct_5e'], g: ['si'], fin: fin_('m5') }; }], ['No te creo.', () => { Mision.sella('chato', 'no'); return { l: ['ct_5f'], g: ['no'], fin: fin_('m5') }; }]];
const b8 = () => [['¿Qué significa el número?', () => ({ l: ['ba_8e', 'ba_8f'], g: [null, 'si'], fin: fin_('m8') })]];
const r9 = () => [['Voy a abrirla.', () => ({ l: ['re_9e'], g: ['no'], fin: fin_('m9') })], ['Voy a dejarla cerrada.', () => ({ l: ['re_9f'], g: ['si'], fin: fin_('m9') })]];
const fi = () => [['Sí llegó.', () => ({ l: ['lu_12f'], fin: fin_('m12') })], ['No llegó.', () => ({ l: ['lu_12g'], fin: fin_('m12') })]];
const ju = () => [['Julián te mandó cosas.', () => ({ l: ['lu_12e'], op: fi() })]];
