# BLACKISLE · Kit de edificios para Unreal Engine 5

Este archivo es la instrucción para quien importe el kit en el proyecto de Unreal (persona o asistente).
Léelo completo antes de tocar el proyecto. La especificación exacta de materiales, piezas y medidas está en
`manifiesto.json`; `importar_blackisle.py` la aplica desde el editor.

## 1. Qué hay que lograr
Importar los modelos (7 edificios, el muelle de carga, el hospital, el granero con tienda, el sitio de antena, el almacén militar, el puesto de avanzada y la serie de asentamientos de saqueadores: la escuela y el parque) y **reemplazar con ellos los edificios, cabañas,
muelle y hospital provisionales que ya existen en el nivel**.
El resultado tiene que verse como un edificio real y abandonado:
- **Vidrio que se ve como vidrio:** translúcido, con reflejos y suciedad, y con las roturas que trae el modelo.
- **Cada material con su forma y su tono exactos:** concreto gris gastado, aplanado descascarado, madera, ladrillo, teja,
  lámina oxidada, aluminio y tela. Los colores, tintes, rugosidades y escalas vienen fijados en el manifiesto: **no los
  cambies a ojo**. Si algo se ve mal, revisa primero las causas de §7.
- **Sin terreno propio:** los modelos no traen arena ni pasto. Se apoyan en el piso del mapa (z = 0 del modelo = nivel del
  suelo). El escombro exterior es una pieza aparte (`Escombro`) que se puede mover o borrar.

| ID | Qué es | Fachada principal (hacia −Y de Blender) |
|---|---|---|
| APT_A_5p | Departamentos, 5 niveles, pórtico de concreto, logias, casetón con tinacos | pórtico con la entrada de PB y logias con barandal |
| APT_B_4p | Departamentos, 4 niveles, galerías de acceso, esquina SO colapsada | galerías con balaustrada y pórtico con marquesina |
| APT_C_3p | Departamentos en L, 3 niveles, balcones sobre postes, dos techos a dos aguas | hastial del ala sur con cortina metálica y "Mi Vida Loca" |
| APT_D_4p | Bloque de paneles, 4 niveles, balcones colgados, 3 buhardillas | balcones colgados y las dos puertas de PB con marquesina |
| CAB_1_tablones | Cabaña de tablón, 2 niveles, porche lateral | puerta delantera (el porche queda al costado oeste) |
| CAB_2_pilotes | Casa sobre pilotes con veranda y tapanco | veranda con la escalera exterior |
| CAB_3_ladrillo | PB de ladrillo y planta alta de tabla | porche delantero con escalones |
| MUE_1_carga | Muelle de carga sobre pilotes con nave de acero, caseta, contenedores, grúa y frente de atraque | la rampa ancha que sube desde la playa (el atraque mira a +Y, al mar) |
| HOS_1_pueblo | Hospital rural de una planta EN USO: urgencias, consultorios, farmacia, rayos X, encamados, patio y cochera de ambulancias | pórtico de 4 columnas con "COMMUNITY HOSPITAL" en el pretil (cochera al oriente, +X) |
| GRA_1_tienda | Granero en uso con tienda comunitaria al lado (medicinas, comida, munición, cerveza) | hastial del granero con el portón corredizo (la tienda queda al oriente, +X) |
| COM_1_antena | Sitio celular actual EN USO: torre de 42 m con antenas 5G, caseta de equipos, generador, malla con púas | portón doble del compound y puerta de la caseta (la torre queda al fondo, +X +Y) |
| MIL_1_almacen | Almacén militar de armamento pesado EN USO: nave de acero de 30 × 18 m con andén, racks con munición, jaula de armas; recinto de muros T, malla con navaja y torre | portón vehicular de la malla y el andén con las dos cortinas (muros T al fondo y a los lados) |
| MIL_2_avanzada | Puesto de avanzada (PIEZA SUELTA): tienda militar que vende munición y armas, con red de camuflaje, HESCO y costales | costado largo enrollado con el mostrador y la red de camuflaje (generador al fondo, +Y) |
| ESC_1_escuela | Escuela abandonada de dos pisos tomada por una banda de saqueadores: 45 × 57 m, armería, comedor, dormitorios, mando, gimnasio-campamento, patio y esquina derrumbada | pórtico con la barricada y PUBLIC SCHOOL en el pretil (gimnasio al fondo, +Y; esquina derrumbada al frente a la derecha, +X) |
| PAR_1_parque | Campamento de saqueadores al aire libre en un parque abandonado: 72 × 62 m con barda, edificio de servicios con portal, quiosco de mando, concha acústica con gradas, cancha-taller con contenedores, juegos, huerto y seis tiendas | entrada con el arco CITY PARK y el nido de ametralladora (la concha queda al fondo, +Y; la cancha al oriente, +X) |

Los edificios tienen **interior completo**: cuartos, puertas, escaleras dentro, escombro, basura y focos colgando. En los
departamentos hay entrada delantera y trasera en PB. El muelle se describe aparte en §3.1, el hospital en §3.2, el granero con tienda en §3.3, el sitio de antena en §3.4, la base militar en §3.5, la escuela de los saqueadores en §3.6 y el parque en §3.7.

## 2. Contenido
```
kit_ue5/
  LEEME_UE5.md            este archivo
  manifiesto.json         especificación: materiales, piezas, medidas, focos, ejes
  importar_blackisle.py   script de Python para el editor de Unreal
  comun/texturas/         T_BLK_<material>_BC / _N (normal DirectX) / _ORM (R oclusión, G rugosidad, B metal)
                          + T_BLK_vidrio_suciedad
  comun/geometria/        SM_BLK_Ejes.glb (marcador para medir la conversión de ejes)
  modelos/<ID>/           SM_<ID>_Estructura / _Detalle / _Escombro / _Vidrio / _Colision .glb
                          (+ SM_<ID>_Mobiliario.glb en el hospital, el granero, el sitio de antena y la base militar;
                          SM_MIL_1_almacen_Perimetro, _Malla y _Carga en el almacén militar;
                          SM_MIL_2_avanzada_Perimetro y _Carga en el puesto de avanzada)
                          texturas/T_<ID>_walls_main|walls_rest _BC.jpg / _N.png / _ORM.png
                          <ID>.json (ficha: triángulos, ranuras, medidas, focos)
  modelos/ESC_1_escuela/, modelos/PAR_1_parque/
                          además: SM_<ID>_Grafiti.glb (y SM_PAR_1_parque_Pavimento.glb), piezas/*.glb (cada mueble, arma o costal una sola vez) y en la
                          ficha la lista `instancias` con la posición y el giro de cada copia
```
**Descarga:** el kit llega en ZIP: `BLACKISLE_UE5_base.zip` (este archivo, manifiesto, script y texturas de la serie de
saqueadores), `BLACKISLE_UE5_comun.zip` (texturas compartidas) y uno por modelo. **Base y común van siempre, y la base se
descomprime al final, reemplazando lo que haya:** la común trae una copia vieja de este archivo, del manifiesto y del script. Con cada
modelo nuevo se vuelve a bajar la base; la común ya no cambia. Un ZIP de más de 95 MB viene en partes
(`BLACKISLE_UE5_comun_parte2.zip`, `..._<ID>_parte2.zip`): se descomprimen **todas** en la misma carpeta; las rutas de
adentro ya empiezan por `kit_ue5/` y arman el árbol de arriba.

Las texturas de muros están horneadas sin la arena, así que la base de los muros queda bien al quitar el terreno.

## 3. Las piezas de cada modelo (5; algunos traen Mobiliario y el almacén militar además Perímetro, Malla y Carga)
Todas comparten el pivote: centro de la planta a nivel del suelo (en el muelle, ver §3.1). Colócalas en el mismo
punto y con el mismo giro.

| Pieza | Qué lleva | Nanite | Colisión | Notas |
|---|---|---|---|---|
| Estructura | carcasa (muros con atlas), interior (muros, losas, escaleras, puertas, escombro y basura interior), techo | sí | ninguna | la colisión la da la pieza Colision |
| Detalle | ventanas, barandales, servicios (A/C, medidores, cables, tinacos), ropa, daño | sí | ninguna | los barandales no bloquean (§7) |
| Escombro | escombro exterior suelto (montones, trozos, varillas) | no | compleja como simple | opcional: se puede mover o borrar |
| Mobiliario | hospital, granero y sitio de antena: mobiliario, equipo, utilería, malla y luminarias | sí | ninguna | su colisión son cajas dentro de Colision; se puede ocultar en bloque |
| Perímetro | almacén militar: muros T, HESCO, torre de vigilancia, torres de luz, pluma y barreras Jersey; puesto de avanzada: HESCO y muros de costales | sí | ninguna | malla propia por tamaño; su colisión son cajas dentro de Colision |
| Malla | almacén militar: malla ciclónica del frente (alambre redondo tejido), portón doble y rollo de concertina | sí | ninguna | malla propia por tamaño; su colisión son cajas dentro de Colision |
| Carga | almacén militar: tarimas de cajas de munición y de proyectiles de los racks; puesto de avanzada: armas, munición, chalecos y cajas a la venta | sí | ninguna | malla propia por tamaño; se puede ocultar para vaciar los racks |
| Pavimento | parque: plaza de tableros y adoquín hexagonal, cancha, andadores y guarniciones | sí | ninguna | se puede ocultar o borrar si el nivel trae sus propios pisos; su colisión son cajas dentro de Colision |
| Vidrio | todo el vidrio (ventanas, puertas, esquirlas) | **no** (translúcido) | ninguna | sin proyectar sombra |
| Colision | carcasa + interior con caras coplanares fundidas (misma forma, pocos triángulos) | no | compleja como simple | **invisible**; da la colisión de muros, pisos y escaleras |

Escaleras: peldaño de 17 × 28 cm, válido con el step height por defecto de 45 cm. Puertas de 0,8–1,4 m de ancho y
2,0–2,3 m de alto. Pisos a 15 cm sobre el suelo (losa de desplante), así que las entradas tienen un escalón de 15 cm.

### 3.1 El muelle de carga (MUE_1_carga)
No trae terreno ni agua: el mapa pone la playa y el mar. Cotas en metros de Blender (z arriba), con el pivote del modelo
en (0, 0, 0) = eje de la rampa en la orilla de la cubierta, a nivel de la arena:

| Elemento | Cota / posición |
|---|---|
| Arena (pie de la rampa) | z = 0 en y = −25 |
| Nivel del mar | z = −0,5 |
| Cubierta y rampa arriba | z = +2,5 (la rampa sube al 10 % de y −25 a y 0) |
| Punta de los pilotes | z = −7 (quedan bajo el agua y el lecho) |
| Cimiento de la rampa | baja hasta z = −0,8 (enterrado en la arena) |

- **Colocación:** pon el pivote sobre la línea de costa, con −Y de Blender hacia tierra. El pie de la rampa debe tocar la
  arena del mapa y el agua del mapa debe quedar 0,5 m por debajo del pivote. Si el mar del mapa está a otra altura,
  sube o baja el muelle completo hasta que el agua quede en z = −0,5 del modelo. Los niveles van en
  `manifiesto.json → modelos.MUE_1_carga.niveles_m`.
- **Planta:** la rampa mide 47,4 m de ancho libre (todo el ancho de la cubierta) y 25 m de largo. La cubierta es una L:
  48 × 40 m hacia el mar y un espigón de 78 × 12 m cuyo frente norte (+Y) es el atraque, con defensas de llanta y de
  madera, bitas y escaleras marinas. El barco atraca contra ese frente. Alrededor de la nave quedan carriles de 9 m o más para
  vehículos.
- **Colisión:** la pieza Colision incluye formas simples para la grúa, los postes y las bitas. Los pilotes, barandales y
  objetos sueltos no tienen colisión (pieza Detalle).
- **Grúa:** es estática. La pluma apunta al atraque.

### 3.2 El hospital (HOS_1_pueblo)
Hospital rural de pueblo, **en funcionamiento** (limpio, pintura cuidada, grafiti solo en la barda y la cochera). Pivote al
centro del edificio principal, a nivel de banqueta (z = 0); piso interior a +0,45, plafón a +3,15, azotea a +3,65.
- **Planta:** edificio de 28 × 20 m con patio interior; al frente sala de espera, recepción y urgencias; pasillo; consultorios,
  farmacia y rayos X alrededor del patio; al fondo encamados, enfermería, dos baños, cocina y lavandería. Cochera de 2
  ambulancias al oriente, unida por un pasillo cubierto con rampa a la puerta de urgencias. Barda perimetral con portón de
  servicio al fondo.
- **Mobiliario:** va en su propia pieza, `SM_HOS_1_pueblo_Mobiliario` (camas tendidas, bancadas, escritorios, sillas, silla de
  ruedas, camillas, mesas de exploración, rayos X, anaqueles, baños, cocina, lavandería, luminarias, ventiladores, aire
  acondicionado, pasamanos). Es la malla más pesada del kit (Nanite); se coloca con las demás y se puede ocultar en bloque.
  Su colisión son **cajas simples** dentro de la pieza Colision; muros, pisos y escalones vienen completos.
- **Peso:** ~2 M de triángulos (mobiliario 1,6 M); el GLB del mobiliario pesa ~81 MB sin comprimir (el ZIP, ~40 MB). Si algún
  ZIP viene en varias partes (`..._parte2.zip`), se descomprimen todas en la misma carpeta (ver §2).
- **Textos en inglés** en letreros 3D (COMMUNITY HOSPITAL, EMERGENCY, EXAM 1/2, PHARMACY, X-RAY, WARD, NURSES, EXIT…).
- **Luces:** cada luminaria fluorescente es un foco en `modelos.HOS_1_pueblo.focos_m_blender`; `ib.focos(actor)` les pone
  una luz puntual. Para un hospital encendido, súbeles los lúmenes (~2000) y temperatura 4000 K.
- **Ambulancias:** no vienen en el kit (un vehículo no va dentro de la malla del edificio); la cochera tiene lugar para 2.

### 3.3 El granero con tienda comunitaria (GRA_1_tienda)
Granja en uso de la costa seca (sin ganado modelado). Pivote al centro del granero a nivel de piso (z = 0); fachada (hastial
con portón) hacia -y.
- **Granero** (x -6..6, y -8..8): base de block de 1,2 m, tabla roja con tapajuntas, techo a dos aguas quebrado de lámina
  galvanizada (cumbrera a 8,5 m). Portón corredizo de 4 m (una hoja abierta), puerta del tapanco con viga de polea, puerta
  trasera y puertas de hombre a los costados. Dentro: postes y vigas con tornapuntas, tapanco al poniente lleno de pacas
  (escalera al pasillo), corrales vacíos al oriente, banco de trabajo, gabinete y tambos. Tejaban al poniente con pacas,
  costales y un corral.
- **Tienda** (x 9,5..15,5, y -8..0): COMMUNITY STORE en el pretil y la lista MEDICAL - FOOD - AMMO - COLD BEER; pórtico con
  tejaban, reja de seguridad, ventanilla de venta con barrotes. Dentro: mostrador con malla, gabinete de munición (sin armas),
  botiquín con cruz verde, anaqueles de abarrotes, refrigerador de cerveza, congelador, pizarrón de precios.
- **Grafiti:** solo un par de piezas chicanas en el costado oriente del granero (placa DRY CREEK y firma), por pedido.
- **Mobiliario:** la utilería (pacas, costales, corrales, mercancía…) va en `SM_GRA_1_tienda_Mobiliario`; su colisión son
  cajas simples dentro de Colision. Las luces: focos del granero y luminarias de la tienda en `focos_m_blender`.

### 3.4 El sitio de antena (COM_1_antena)
Sitio celular de 2026 que da cobertura a una ciudad costera chica (no futurista: equipo actual real). Pivote al centro del
compound a nivel del terreno (z = 0); portón hacia -y. Sin terreno: la plataforma construida (guarnición, grava, banquetas y
losas) sí viene en el modelo.
- **Compound** (x -8..8, y -8..8): malla ciclónica de 2,4 m tejida de verdad con brazos a 45° y 3 hilos de púas, sobre
  guarnición de concreto; portón doble de 4 m al sur, cama de grava, banquetas en paños con junta, losas de equipo, bolardos.
- **Torre** (centroide en x 4,0 / y 4,3, 42 m + pararrayos a 45 m): autosoportada de 3 patas tubulares galvanizadas con
  bridas, contraventeo en X, escalones de pie, escalera con riel anticaídas, escalerilla interior de cables, plataforma de
  microondas (32,5 m) con 2 platos y plataforma de sectores (39,9 m) con 6 paneles de 8 puertos, 3 AAU 5G 64T64R, 6 RRU con
  jumpers y baliza roja. Puente de cables (ice bridge) con 18 troncales hasta el puerto de la caseta.
- **Caseta** (x -6,4..-0,6, y 2,35..5,65): prefabricada de concreto con puerta de lámina (entreabierta), 2 condensadoras,
  arbotante LED, rejillas, puerto de cables y barra de tierras. Dentro: 10 racks en dos filas, charolas con cableado,
  rectificador, baterías, minisplits, alarma, extintor y escritorio.
- **Equipo exterior:** 3 gabinetes (energía, baterías, telecom), generador diésel de 30 kVA con tanque de doble pared y
  mangueras, marco H con medidor y desconectador, 2 postes con reflector LED (uno con cámara).
- **Grafiti:** pocas piezas chicanas (placa STATIK, roll call y dos firmas) solo en la trasera de la caseta.
- **Mobiliario:** la malla, el portón, el puente de cables y todo el equipo del compound y de la caseta van en
  `SM_COM_1_antena_Mobiliario`; la torre con sus antenas va en `SM_COM_1_antena_Detalle`. Colisión: cajas simples de malla,
  patas de la torre, equipo y racks dentro de Colision. Luces en `focos_m_blender`: 3 luminarias de la caseta, arbotante y
  2 reflectores.

### 3.5 La base militar: almacén (MIL_1_almacen) y puesto de avanzada (MIL_2_avanzada)
Base militar de la costa seca, EN USO, limpia y poco gastada, con huellas de intentos de saqueo que no pasaron (una cortina
abollada y palanqueada junto al candado, rayones en la puerta de personal y en el portacandado de la jaula, un par de
impactos de bala). Sin grafiti ni placas. Textos en inglés (esténciles genéricos), sin banderas ni insignias.
- **MIL_1_almacen** (pivote al centro del recinto, z = 0 terreno): nave de acero preingeniería de 30 × 18 m (x -20..10,
  y 0..18), piso a altura de andén (z 1,2), alero a 7,2 m, lámina R color arena sobre muro de concreto, techo de junta alzada
  con ventiladores de turbina, pararrayos y rociadores. Andén con 2 cortinas de 14 × 14 ft montadas por dentro, escalera de
  acero en la cabecera poniente y rampa con puerta de personal (abierta). Dentro: 3 filas de racks selectivos con tarimas, jaula de armas (armero con fusiles, ametralladoras en
  trípode, mortero, lanzadores), zona de recibo con montacargas, banco y extintores. Recinto x -24..22, y -20..21: muros T
  de 3,66 m al poniente, al fondo y al oriente; malla con rollo de navaja y portón de 6 m al frente; afuera, punto de
  control vehicular: canal de barreras Jersey de ~18 m (llega a y −38,7), serpentín traslapado, pluma con zona de revisión
  y puesto de guardia de costales; adentro, torre de vigilancia, 2 torres de luz, HESCO MIL7, muros T entre la malla y la
  tienda de munición y puesto de tirador de costales.
- **MIL_2_avanzada** (pieza suelta, pivote al centro de la tienda): tienda militar de marco 6,1 × 9,75 m sobre tarima de
  triplay, mostrador de cajas de munición con caja de dinero, armeros con fusiles, anaqueles de latas y cajas, tablero con
  chalecos y fundas, mesa con cargadores, serie de focos, letrero SUPPLY, red de camuflaje al frente, HESCO, costales,
  generador táctico cableado al reflector y a los focos, bidones y reflector. **Para ponerla junto al almacén** colócala en
  (9,5; −11,1; 0,06) del pivote de MIL_1 (ejes de Blender; 0,06 m = sobre la grava) girada −90° en z: queda en el patio del frente oriente, con el mostrador mirando al portón y al patio de
  maniobras, fuera del frente del andén y de la rampa, con los muros T entre su testero cerrado y la malla, sin tocar la
  torre de luz (vientos y estacas incluidos).

### 3.6 La escuela de los saqueadores (ESC_1_escuela)
Primer asentamiento de la serie de saqueadores. Pivote al centro de la planta (x ±22,7; y −28,5..28,4), z = 0 terreno. Dos pisos en U
alrededor de un patio y un gimnasio de estructura metálica al fondo. La cerca de lámina y tablas rebasa el edificio: ver `medidas_m`.
- **Planta baja** (piso a +0,45): vestíbulo con barricada, guardia, enfermería, bodega, comedor, cocina, armería con jaula de malla
  (cerrada con candado a propósito), taller, baños y el aula derrumbada. **Planta alta** (+4,05): cuatro dormitorios, mando con radio, bodega de
  municiones, celda, aula saqueada, baños y el nido de tirador en la esquina abierta. **Gimnasio:** tiendas, gradas, mirador de andamio, escenario
  del jefe y pasarela a la planta alta. **Azotea** (+7,65): puesto de vigía, tinacos, paneles y antena; se sube por la escalera marina del pasillo
  alto (pon ahí un volumen de escalera o tu sistema de trepar).
- **Se recorre completa:** las 30 zonas se probaron con una cápsula de 0,28 m de radio y 1,75 m de alto con escalón de 45 cm. A la planta alta se
  llega por las dos escaleras del patio, por la pasarela del gimnasio y por los tablones de la esquina derrumbada.
- **Piezas sueltas:** a diferencia de los otros modelos, los muebles, armas, cajas, costales, tiendas y tramos de cerca **no** están fundidos en una malla. Cada
  pieza única se importa una vez en `Modelos/ESC_1_escuela/Piezas` y `ib.colocar("ESC_1_escuela")` pone un StaticMeshActor por copia, enganchado a la
  Estructura y ordenado en el Outliner por zona (`BLK_ESC_1_escuela/Planta baja`, `Planta alta`, `Gimnasio y patio`, `Cerca`…). Así se puede mover, borrar o
  convertir en recogible cualquier arma o caja. Si quieres menos actores, selecciona una carpeta y usa *Merge Actors → Instanced*
  (`ib.colocar(..., con_piezas=False)` pone solo el edificio; `ib.colocar_piezas(bid, raiz, ("Upper",))`, solo un grupo).
- **Colisión:** muros, pisos y escaleras en la pieza Colision; cada pieza mayor de 34 cm lleva la suya (*Complex as Simple*). Para jugar en
  consola conviene cambiarlas por colisiones simples.
- **Grafiti:** calcas de malla a 1,5 mm del muro con el material enmascarado `M_BLK_Grafiti`; se oculta o se borra completo con la pieza Grafiti.
- **Madera:** cada tabla trae su propio UV (la veta corre a lo largo y cada pieza toma una sola tabla de la textura). No cambies `UVEscala` en los materiales
  `wood*`, `bark` y `brick`: se correrían las juntas.
- **Hierba y tierra del patio:** matas de zacate y juntas azolvadas son piezas sueltas (`SM_…_weed_*`, `SM_…_joint_*`). No hay terreno ni pasto fundido con el edificio;
  si no las quieres, selecciónalas en el Outliner y bórralas.
- **Peso:** 22,3 M de triángulos únicos (45,1 M contando las copias), 573 piezas únicas y 1 987 colocadas; ~965 MiB de GLB (el ZIP, en tres partes,
  ~256 MiB). Está hecha para Nanite: el importador lo activa en las piezas opacas. La primera importación tarda; hazla con el proyecto en disco SSD.
- **Sin atlas de muros:** los muros usan texturas repetibles (~850 px/m) y la mugre va en el color por vértice de la malla. Si se pierde el color por
  vértice, el edificio se ve limpio y plano (§5).

### 3.7 El campamento del parque (PAR_1_parque)
Segundo asentamiento de la serie de saqueadores. Pivote al centro del predio (x ±36; y ±31), z = 0 terreno. Un solo nivel, al aire libre, con barda perimetral y dos
entradas: la principal al sur (arco CITY PARK) y el portón de la cancha al oriente.
- **Edificio de servicios** (poniente, piso a +0,21): guardia, dormitorio con enfermería, cocina con ventanilla, despensa y baños, con un portal al frente. A la azotea
  (+3,55) se sube por la escalera marina de atrás (pon ahí un volumen de escalera o tu sistema de trepar): puesto de vigía, tinaco y paneles.
- **Quiosco** (centro, piso a +1,27): mando con radio y mapa, rodeado de costales. **Fuente seca:** fogata principal.
- **Concha acústica** (norte, escenario a +1,20): sala del jefe al aire libre; a los lados, el cuarto del jefe y la bodega de munición. **Gradas curvas** con una bodega
  por debajo.
- **Cancha** (oriente): taller, camioneta desvalijada, dos contenedores abiertos con armas y munición. **Torre de vigía**, juegos con el domo convertido en refugio, línea de
  tiro, huerto, carpa comedor y seis tiendas.
- **Terreno:** el modelo trae los pisos de obra (pieza Pavimento, a +0,06 la plaza y +0,08 la cancha). La tierra, la arena y el pasto los pone el mapa: los arriates, el
  huerto y el área de juegos quedan a z = 0 y necesitan el terreno del nivel debajo.
- **Se recorre completo:** las 19 zonas se probaron en Blender con una cápsula de 28 cm de radio y 1,75 m de alto, con escalones de hasta 45 cm: se llega a pie a todas. Solo
  la azotea depende de la escalera marina. El peralte de las gradas es de 45 cm: sube `Max Step Height` a 45 en tu personaje o deja que las salte.
- **Piezas sueltas, grafiti, madera y colisión:** igual que en la escuela (§3.6). En el Outliner quedan en `BLK_PAR_1_parque/Muebles y juegos`, `Campamento`, `Barda y accesos`,
  `Municion y viveres`, `Azotea` y `Alambre`.
- **Peso:** 26,7 millones de triángulos únicos (48 en escena, porque los muebles y costales se repiten como copias) en 558 piezas distintas colocadas 1 843 veces. Todo va con Nanite salvo el vidrio. Las seis tiendas de lona son lo más pesado (unos 540 000 cada una).

## 4. Pasos
1. **Copia la carpeta `kit_ue5` completa a disco**, fuera de `Content/` (por ejemplo junto al `.uproject`).
2. Plugins activos: **Python Editor Script Plugin** e importador glTF (Interchange, activo por defecto en UE 5.1+).
   Versión mínima UE 5.1 (Nanite con materiales de doble cara).
3. En el editor: *Output Log* → selector **Python** →
   ```python
   import sys; sys.path.append(r"RUTA/A/kit_ue5")
   import importar_blackisle as ib
   ib.importar_todo()        # texturas, materiales maestros, instancias y mallas de los modelos descomprimidos, en /Game/BlackIsle
   ib.verificar()            # medidas en cm contra el manifiesto, ranuras con material del kit, ejes
   ```
4. **Reemplaza los provisionales.** Identifica en el nivel qué actor provisional corresponde a cada modelo; si no es
   obvio, pregúntaselo al usuario. Después, por cada uno:
   ```python
   ib.reemplazar("EtiquetaDelProvisional", "APT_A_5p")             # misma posición y giro; oculta el provisional
   ib.reemplazar("EtiquetaDelProvisional", "APT_A_5p", yaw_extra=90) # si la fachada principal quedó mirando mal
   ```
   `ib.frente()` da la dirección local hacia la que mira la fachada principal. Gira con `yaw_extra` hasta que dé a la
   calle. No escales los modelos: ya están a escala real (metros → centímetros). Si un provisional era más chico o más
   grande, el que manda es el modelo del kit. Apoya la base en el terreno; si el terreno tiene pendiente, entierra un poco el
   edificio (el piso propio está a +15 cm) en vez de dejarlo flotando.
   Para colocar sin provisional: `ib.colocar("CAB_2_pilotes", unreal.Vector(x, y, z), yaw=0)`.
5. **Iluminación (para que se vea real):** Lumen para iluminación global y reflejos. Activa *High Quality Translucency
   Reflections* en Project Settings → Rendering si está disponible, para el vidrio. Usa Virtual Shadow Maps y un cielo
   con luz direccional. Los interiores solo reciben luz por ventanas y puertas. `ib.focos(raiz)` pone luces puntuales de
   bombilla (800 lm, 2700 K) en los focos colgantes que trae cada departamento. Es opcional: desactívalas si en la historia
   del juego no hay electricidad.
6. Revisa con cámara de juego (a 1,65 m) por dentro y por fuera, y compara con las capturas de referencia del repositorio
   (`entrega/render_qa/ue5/<ID>_ue5_exterior.png` e `_interior.png`). Antes de dar el trabajo por terminado, comprueba §6.

## 5. Materiales (por si el script falla en tu versión del motor)
El manifiesto lista cada instancia con su maestro y sus parámetros. Las ranuras de las mallas se llaman igual que los
materiales del manifiesto (`BLK_concrete`, `BLK_glass`, `APT_A_5p_walls_main`…). El importador puede añadir prefijos o
sufijos al nombre de la ranura: el script busca el nombre del manifiesto contenido en el de la ranura.
- **M_BLK_Atlas** (muros exteriores): BaseColor = BC; Normal = N; AO = lerp(1, ORM.R, AOFuerza); Roughness = ORM.G;
  Metallic = ORM.B. UV0 directo.
- **M_BLK_Repetible** (concreto, aplanado, maderas, ladrillo, teja, metales, lámina):
  - UV = UV0 × UVEscala. El UV0 del kit es una caja de 2 m por unidad, y UVEscala = 2 / tamaño de la textura en m.
  - BaseColor = BC × Tinte × lerp(1, VertexColor.RGB, PesoVC) × lerp(1, luma(BC a UV × MacroEscala) / LumaMedia, MacroFuerza).
  - Normal = lerp((0,0,1), N, NormalFuerza); AO = lerp(1, ORM.R, AOFuerza); Roughness = ORM.G; Metallic = ORM.B.
  - Doble cara solo donde `dos_caras` = true (teja, lámina, tela, hierba de canalones).
- **M_BLK_Color** (aluminio, plástico, cable, tela, papel, mortero, arena de los montones, hierba): BaseColor = Color ×
  lerp(1, VertexColor.RGB, PesoVC); Roughness y Metallic constantes. En la tela, el color por vértice trae el color
  desteñido de cada pieza (PesoVC = 1).
- **M_BLK_Vidrio**:
  - Blend Mode **Translucent**, Lighting Mode **Surface ForwardShading**, una cara (cada esquirla es un prisma cerrado de 4 mm).
  - BaseColor oscuro casi neutro; Specular 0,5.
  - Opacity = lerp(OpacidadLimpia 0,16, OpacidadSucia 0,55, suciedad).
  - Roughness = lerp(0,03, 0,38, suciedad), con suciedad = T_BLK_vidrio_suciedad (R) a UV0 × EscalaSuciedad.
  - La malla Vidrio sin Nanite y sin sombra.
- **M_BLK_Grafiti** (ESC_1 y PAR_1): Blend Mode **Masked**; BaseColor = BC.RGB; Opacity Mask = BC.A (corte 0,33); Roughness 0,72. UV0 directo al atlas
  `T_<ID>_grafiti_BC`.
- Texturas: `_BC` sRGB; `_N` Normalmap **sin** invertir el verde (ya vienen en DirectX); `_ORM` y `vidrio_suciedad`
  Masks/lineal (sRGB desactivado).
- El color por vértice (COLOR_0 del glTF) es imprescindible: es la oclusión de cada pieza y el color de la tela. Si al
  importar se pierde (*Vertex Color Import Option* distinto de *Replace*), todo se ve plano.

## 6. Comprobaciones antes de entregar
- [ ] `ib.verificar()` da OK en todos los importados. Medidas en m (x × y × z de Blender, sin escombro): ver
      `manifiesto.json → modelos.<ID>.medidas_m`; la de la malla Estructura sola está en `medidas_estructura_m`.
- [ ] Muelle: el pie de la rampa toca la arena, el agua queda 3 m bajo la cubierta (cubierta +2,5, mar −0,5) y los
      pilotes entran en el agua sin verse flotando.
- [ ] Ninguna ranura con material gris por defecto ni con los materiales que crea el importador glTF.
- [ ] Vidrio translúcido y con reflejo, no gris opaco.
- [ ] Muros de concreto gris (no naranja ni rosados) y madera con veta y relieve.
- [ ] Color por vértice presente: en el editor de la malla, modo *Vertex Color* muestra oscuridad en rincones.
- [ ] El jugador entra por las puertas de PB, sube las escaleras interiores y no atraviesa muros ni pisos (pieza Colision).
- [ ] Escuela: los muebles quedan dentro de sus cuartos y apoyados en el piso (si aparecen girados o espejados, revisa `ib.ejes()`), y la
      mugre de los muros se ve (color por vértice).
- [ ] No hay arena ni pasto del kit; el escombro exterior queda apoyado en el terreno (muévelo o bórralo si estorba).

## 7. Problemas conocidos y qué hacer
- **El script no se ha probado dentro de Unreal** (el kit se arma en un equipo sin el motor): si una llamada falla en tu versión, el manifiesto y la
  ficha del modelo son la especificación. Para ESC_1 y PAR_1: cada entrada de `instancias` es `p` (índice en `piezas`), `t` (posición en m) y `r` (matriz de giro 3×3 por
  filas), en ejes de Blender y relativas al pivote del edificio.
- **Barandales, ventanas y servicios no tienen colisión** (pieza Detalle). Si el jugador debe chocar con los barandales,
  activa *Use Complex As Simple* en la malla Detalle y desactívale Nanite, o pon colisiones simples a mano en balcones
  y galerías.
- **Nanite y colisión compleja:** la colisión no va en piezas con Nanite (usaría la malla de respaldo simplificada). Por
  eso existe la pieza Colision sin Nanite.
- **Atlas de muros a 2 m:** a menos de 1 m del muro el grafiti y la pintura se ven algo suaves (4096² por edificio).
- **Cabañas:** algunas caras interiores junto a ventanas usan el atlas exterior y se ven más borrosas que la madera repetible.
- **CAB_2:** el tapanco tiene 1,2–1,5 m libres y se sube por escalera de mano. Hace falta agacharse o un volumen de escalera.
- **Triángulos:** departamentos de 610–850 k y cabañas de 180–320 k. Con Nanite no hay problema; sin Nanite, cuidado.
- **Si el importador combinara las piezas:** cada pieza viene en su propio GLB para que eso no pase. Importa archivo por
  archivo.
- **Si los ejes quedan raros** (edificio acostado o espejado): `ib.ejes()` mide la conversión con SM_BLK_Ejes y la
  reporta; la caja debe medir 100 × 50 × 25 cm en algún orden. Si sale espejado, el importador glTF de esa versión
  convierte distinto: reimporta con la opción de conversión de ejes por defecto.

## 8. Origen
Hecho en Blender 5.2 a partir de los constructores del repositorio (`entrega/blender/`): `bake_apt.py --ue`
(sin terreno, atlas sin arena, materiales por tipo) y `export_ue5.py`. La escuela se hornea con `bake_esc.py`. La parte común la genera `tools/kit_ue5_comun.py`.
Detalle del proyecto, decisiones y problemas en `entrega/REPORTE.md` y `entrega/ESTADO.md`.
