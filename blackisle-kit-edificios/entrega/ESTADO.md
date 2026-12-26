# ESTADO · Kit BLACKISLE (7 modelos)

Última actualización: 2026-11-12 · Fase actual: **entrega: los 7 GLB finales horneados, validados y subidos (ver REPORTE.md)**

## Resumen
| Fase | Estado |
|---|---|
| A · Preparación y verificación | Hecha salvo el paso A-3: **cuota ilimitada no disponible → detenido (R1)** |
| B · Conceptos (Higgsfield) | **Hecha.** 25 vistas vigentes descargadas y revisadas con mis ojos (R5) |
| C · Lettering (Higgsfield) | **Hecha.** 15 piezas, ortografía verificada; 31 recortes RGBA en `lettering/cutouts/` |
| PC1 · Aprobación del usuario | **Aprobado** ("dale", 2026-10-09). Se usan los heroes v2/v3 |
| D · Biblioteca de materiales | **Entradas hechas:** 16 texturas 1024² repetibles en `texturas/`. Paneles de grafiti pendientes (dependen de los vanos del modelo) |
| PC3 · Arcilla del piloto | **Hecha** (8 tomas + plantas seccionadas; checklist R12 sin rechazos; ver «PC3 · resultados») |
| E · Modelado | En curso. Kit: G1 y G2 aprobados tras revisión adversarial; G3 y G4 en revisión (con niveles de detalle). APT_A: estructura + interior + vestido G1/G2 |
| PC2 · Biblioteca + panel | Hecho (informativo): `render_qa/PC2_*.jpg`; paneles `texturas/graffiti/G_APT_A_{front,back,west,east}.png` (capa RGBA) + `.jpg` sobre T1 |
| D–G | Pendientes |

| Modelo | Estado |
|---|---|
| APT_A_5p (piloto) | modelado completo: estructura, 4 deptos/piso, escalera interna PB→casetón, 69 vanos, techo de 4 aguas con daño, canalones y bajantes, 34 servicios (13 tipos), daño, base. **829 779 tris**. PC3 hecho; horneado final y exportación GLB en curso |
| APT_B_4p | constructor `apt_b.py`: galería de acceso con balaustrada, 3 deptos pasantes/piso, escalera en U interior, pórtico, colapso SO; grafiti de PB hecho. 727 k tris (medido) |
| APT_C_3p | constructor `apt_c.py`: planta en L, núcleo en la junta, balcones en L sobre postes (marquesina del acceso), 2 techos a dos aguas con limahoyas, hastiales, chimenea. 597 k tris (medido) |
| APT_D_4p | no iniciado |
| CAB_1_tablones · CAB_2_pilotes · CAB_3_ladrillo | no iniciados |

## Fase A · resultados medidos
1. **Higgsfield:** conectado. Plan `ultra`, **517,26 créditos**. Un solo workspace (privado, owner, id `98c50264-…`). `get_preferences` → `auto_create_project=false` (no se crea proyecto ni se pasa `folder_id`).
2. **Blender:** no hay conector/MCP de Blender en esta sesión y `download.blender.org` está bloqueado por la política de red (403).
   Instalado **Blender 5.2.2 LTS como módulo `bpy`** desde PyPI en `/root/blk-venv` (Python 3.13.16, numpy 2.5.3, Pillow 12.3.0).
   Verificado: render Cycles OK (320×180, 32 muestras, 1,4 s), horneado AO OK (256², 0,4 s), exportador glTF disponible.
   **Sin GPU** (CUDA/HIP/OptiX no disponibles): Cycles corre en **CPU, 4 núcleos, 15 GB RAM**. Los horneados de 4096² serán lentos pero viables.
   Blender y el sandbox **comparten disco**: el procesado del Apéndice B corre en el mismo sistema de archivos.
3. **Cuota ilimitada (R1):** `models_explore(list, unlim:true)` devuelve
   `unlim = {available: false, remaining: null, expires_at: null}` y **no incluye texto "Unlim configs"**.
   Lo mismo en `get` de `nano_banana_pro`, `gpt_image_2` y `seedream_v4_5`.
   Modelos de imagen marcados `supports_unlim`: soul_2/soul_v2, gpt_image_2, nano_banana, nano_banana_pro, nano_banana_2, seedream_v4_5,
   flux_2, kling_omni_image, seedream_v5_lite, seedream_v5_pro. Ninguna configuración cubierta ahora mismo.
   Historial de transacciones (referencia): el 2026-10-06 Kling O1 Image, Seedream 5.0 Lite, Nano Banana y FLUX.2 Pro costaron **0**
   (ilimitado activo entonces); en cambio Nano Banana 2 = 2 créditos, Nano Banana 2.1 = 2, Seedream 5.0 Pro = 1,25 por imagen.
   → **Detenido. Créditos de pago gastados: 0.** Se pregunta al usuario.
4. **Python local:** PIL 12.3.0 + numpy 2.5.3 OK. `texture_tools.py` (Apéndice B.1) probado aquí:
   salto de borde 135,1 → 17,5 (ruido entre vecinos 18,1); `key_out` alfa 0 en fondo / 255 en contenido; `compose_panel` respeta `keepout`.
5. **Carpeta de entrega** creada (`blackisle-kit-edificios/entrega/`, árbol de §7 + `scripts/`).
   **Referencias** recortadas a (578,149)–(1581,888) en `blackisle-kit-edificios/referencias/`:
   `ref_1_cara_ancha_puerta`, `ref_2_cara_angosta_palafito`, `ref_3_cara_ancha_sombra_casas`, `ref_4_cara_angosta_bloque_azul`,
   `ref_5_casa_madera_2p`, más `ref_grafiti_planta_baja_1` y `ref_grafiti_planta_baja_4`.
   Aún **no subidas a Higgsfield** (se hará al desbloquear R1).

## Rutas
- Repo: `blackisle-kit-edificios/` (rama `claude/gracious-dirac-5f11li`)
- Blender: `/root/blk-venv/bin/python` (módulo `bpy` 5.2.2)
- Utilidades: `entrega/scripts/texture_tools.py`

## Decisiones registradas (R8)
- `scripts/` añadido al árbol de §7 para `texture_tools.py` (no es un script de Blender).
- GitHub rechaza archivos > 100 MB: los GLB se mantendrán por debajo de ese límite (el objetivo de §G ya es ≤ 100 MB).

## Decisiones del usuario (2026-10-09)
- **R1:** el usuario reactivará la cuota ilimitada en Higgsfield y avisará. No se gastan créditos de pago; al aviso se re-verifica A-3.
- **Blender:** aprobado el módulo `bpy` 5.2.2 local (Cycles en CPU) como Blender del proyecto.

## Diagnóstico R1 (2026-10-09, 18:10–18:20 UTC) — créditos gastados por Claude: 0
- El usuario sí genera ilimitado en la **web** a 1k. Su historial de hoy: dos FLUX.2 Pro 1k con el mismo prompt y los mismos
  parámetros a las 18:08:21 (−1 crédito) y 18:08:23 (0 créditos). Incluso en la web, uno de los dos se cobró.
- Por la **API MCP** (la que uso yo), una generación real con `use_unlim:true` se **rechaza** en los 9 modelos de imagen:
  "Unlimited generations aren't supported for <modelo>" (nano_banana_pro, gpt_image_2, nano_banana_2 [=nano_banana_flash],
  nano_banana, seedream_v4_5, seedream_v5_lite, seedream_v5_pro, flux_2, kling_omni_image). El rechazo no cobra.
  Saldo antes de estas pruebas 516,26 y después 516,26. El crédito que faltaba respecto a 517,26 corresponde al FLUX.2 Pro de la web.
- Conclusión: el campo `unlim` del MCP es la cuota de "free-trial unlimited". Lo ilimitado del plan Ultra solo aplica en la web
  y la API no lo expone para esta cuenta. No se arregla desde aquí.
- Precios por API (consulta previa con `get_cost`, sin generar): nano_banana_pro 1k/2k = 2 · gpt_image_2 high 1k = 3,5 / 2k = 6,5 /
  low 1k = 0,5 · seedream_v4_5 = 1 · flux_2 pro 1k = 1.
  Estimación del pipeline completo (52 imágenes + 40 % de repeticiones): ~155 créditos con lettering a 1k, ~218 con lettering a 2k.
- **Segundo bloqueo, de red:** el contenedor no alcanza ningún host de Higgsfield (CONNECT 403): `upload.higgsfield.ai` (subida),
  `d2ol7oe51mr4n9.cloudfront.net` (medios subidos), `d8j0ntlcm91z4.cloudfront.net` (resultados), `higgsfield.ai`.
  Sin esos hosts no puedo subir referencias ni descargar resultados (R6), ni siquiera pagando.
  Hay 7 URLs de subida presignadas creadas (caducan en 24 h, sin usar).
- Resolución 1k vs 2k (análisis): 1k basta técnicamente. Una palabra de 3,6 m a 290 px/m necesita 1044 px y un 3:2 a 1k da ~1536 px.
  Un mosaico de 3 m a 170 px/m necesita 510 px. Los conceptos solo sirven para aprobación.

## Autorización de créditos (usuario, 2026-10-09 ~18:18 UTC)
- El usuario ordena: **"usa nano banana 2.1 en 1k, el precio es de 1,5"** → excepción explícita a R1.
  Precio verificado con `get_cost`: 1,5 créditos a 1k (también con `thinking_level: high`).
- Todo B/C/D se genera con `nano_banana_2_1`, 1k, `thinking_level: high`, semilla fija por pieza.

## Referencias en Higgsfield (importadas del repo público con media_import_url)
| Archivo | media_id |
|---|---|
| ref_1_cara_ancha_puerta | 826f5f8a-d0e0-4006-ac4e-8391608353fc |
| ref_2_cara_angosta_palafito | c14a000d-42fe-40e1-a577-4df0f1a259eb |
| ref_3_cara_ancha_sombra_casas | 7fdd05e2-c217-4418-bba7-fdababc96743 |
| ref_4_cara_angosta_bloque_azul | 70ba0369-ca59-4aa1-b9f7-fcec8298f36a |
| ref_5_casa_madera_2p | b2e078a1-50d9-449b-9be1-43ea23500592 |
| ref_grafiti_planta_baja_1 | fc3cbfd2-363d-49ae-9405-876324d21435 |
| ref_grafiti_planta_baja_4 | 67e24312-2560-485c-91e5-bb51766edc9f |

## Generaciones (job_id) y libro de créditos — `nano_banana_2_1`, 1k, 1,5 créditos por imagen
| Lote | Contenido | Enviadas | Filtro nsfw (reembolsadas) | Créditos netos |
|---|---|---|---|---|
| 1 | heroes v1 sin referencias + C01–C05 | 12 | 0 | 18 |
| 2 | heroes v2 con referencias + C06–C08, S01, S02 | 12 | 0 | 18 |
| 3 | elevaciones y primeros planos (C, D, cabañas) + S03, S04 | 12 | 3 | 13,5 |
| 4 | elevación y primer plano A/B + S05–S07 | 7 | 2 | 7,5 |
| 5 | reintento 1 de las bloqueadas | 5 | 4 | 1,5 |
| 6 | reintento 2 (prompt mínimo, entorno natural) | 4 | 0 | 6 |
| 7 | heroes v3 APT_B y APT_D (escaleras internas) | 2 | 0 | 3 |
| 8 | elevación y primer plano B3/D3 + vistas traseras de los 4 departamentos | 8 | 0 | 12 |
| **Total** | | **62** | **9** | **79,5** |
- Saldo: 516,26 → 435,26 (−81,0). Diferencia de 1,5 sin generación asociada: cargo de Nano Banana 2.1 a las 18:18:06 UTC,
  antes de mi primer lote (18:19:47). Coincide con mi primera consulta `get_cost` y no aparece ningún trabajo en el historial.
  Atribución incierta; se informa tal cual.
- Los rechazos `nsfw` son falsos positivos del filtro de salida. Se reembolsan solos.

### Set vigente de conceptos (PC1)
| Modelo | hero | elevación | primer plano | trasera |
|---|---|---|---|---|
| APT_A_5p | d2c82805 (v2) | a38bcdd7 | 07a9622f | d3ceefc1 |
| APT_B_4p | 8ac1d4d9 (v3) | 114509a8 | e5f634d0 | 1c3e07c8 |
| APT_C_3p | 18c151f9 (v2) | 771a18ab | 7de5a0de | c3ae54f0 |
| APT_D_4p | 5dac2101 (v3) | 28ab0d48 | d4a892f8 | 09afc20e |
| CAB_1_tablones | a2b2b4ff (v2) | d4e97b6a | 0848e204 | — |
| CAB_2_pilotes | 1f19e8e4 (v2) | 09e68b08 | 8c897fb7 | — |
| CAB_3_ladrillo | b24ed18c (v2) | 4e2d1b53 | 58fb64a9 | — |
- Alternativas sin referencias (v1): APT_A bf9509c2 · APT_C a1521cb0 · CAB_1 545bedd7 · CAB_2 a56a5132 · CAB_3 c07258a0.
- Obsoletos por la regla de escaleras: APT_B v1 016e5682 / v2 7a0a6e29 (+ a42d1cb5); APT_D v1 26c355c0 / v2 a42aa29a (+ 9c65905c, 92087026).
- Lettering: C01 21e9d88a · C02 0d25f4dc · C03 94f5f0d2 · C04 7d933e77 · C05 d4f3f014 · C06 ef162266 · C07 16f01111 · C08 c1dc06e5 ·
  S01 7de785e8 · S02 ff9aefe3 · S03 5ea8dae7 · S04 426af700 · S05 9028e01f · S06 3aff111c · S07 1d644e07
- Recorte del verde: `key_out` local (gratis, probado). Remove background, autorizado por el usuario, queda como respaldo para las placas
  con contaminación verde en el borde.
- **Sin verificar con mis ojos (R5):** la CDN está bloqueada. La ortografía del lettering está pendiente de revisión al poder descargar.

## CAMBIOS DE DISEÑO ORDENADOS POR EL USUARIO (2026-10-09 ~18:30 UTC) — prevalecen sobre §4 del brief
Cita: "Los modelos de edificios de departamento necesito que tengan entrada trasera y delantera en la parte de abajo.
Y ninguna escalera debe de estar afuera para subir a los cuartos. Las escaleras deben de estar por dentro.
Tienes que construir literalmente toda la estructura del edificio, incluso por dentro."
1. **Los 4 departamentos llevan entrada delantera (cara −Y) y trasera (cara +Y) en PB**, conectadas por el vestíbulo o corredor de PB
   hasta el núcleo de escalera.
2. **Cero escaleras exteriores.** Toda escalera que sube a los departamentos va dentro de la envolvente.
   - APT_A: el núcleo con celosía de bloques queda **dentro de la planta**. La celosía es parte de la fachada y la escalera queda detrás.
   - APT_B: **se elimina la torre de escalera exterior.** Núcleo de escalera interno. Las galerías de acceso se mantienen como
     pasillos-balcón abiertos a los que se llega desde los descansos internos (son corredores, no escaleras).
   - APT_C: escalera interna en el encuentro de las dos alas.
   - APT_D: **se elimina la escalera de emergencia metálica.** Núcleo interno marcado en la cara angosta E por una franja vertical
     de ventilas cuadradas. La pieza firma pasa a ser los balcones en voladizo, las buhardillas y esa franja.
3. **Interior completo** (sustituye al "interior mínimo" de E-8): todos los pisos con departamentos divididos en cuartos
   (estancia, recámaras, cocina, baño), corredor o vestíbulo por planta, muros divisorios con espesor, vanos con marcos y algunas hojas
   de puerta, núcleo de escalera real con descansos y barandal (peldaño 0,17 × 0,28, ancho 1,2 m), azotea o ático accesible.
   Sin mobiliario, con escombro y daño interior.
   Impacto: el bloque "Interior" de §5 sube de 8–25 k a ~60–150 k triángulos por departamento.
   Se añade el atlas `interior` (albedo 4096², normal y ORM 2048²) dentro del presupuesto de ≤ 300 MB, bajando primero las caras traseras.
- Conceptos invalidados por la regla 2: APT_B v2 (torre exterior) y APT_D v2 (escalera de emergencia).
  Rehechos como v3: hero APT_B 8ac1d4d9 y hero APT_D 5dac2101 (lote de 2, 3 créditos).

## Fase D · biblioteca (lote 9, 16 imágenes, 24 créditos; saldo esperado 411,26)
- 10 entradas: T1 concreto (anclado a ref_1), T2 aplanado y pintura, T3 teja, T4 madera, W1 tablones oscuros (anclado a ref_5),
  W2 tablas grises, R1 lámina óxido, R2 tablones grises, S1 ladrillo, M1 metal oxidado.
- 6 máscaras K1–K6 en gris puro. Todo pasado por `make_seamless` y revisado en mosaico 2×2: sin costuras visibles.
- **Pendiente conocido:** S1 y T3 tienen fantasmas (hiladas dobles) en la zona de mezcla. Impacto bajo: en las cabañas, ladrillo y teja van
  como geometría individual. Si el QA a 2 m de los parches de ladrillo de APT_B lo delata, se repara con inpaint (nano_banana_2_1, máscara en cruz).
- Lettering: corrección de verde en todos los píxeles (C01 tenía 10 % y C06 20 % de tinte verde en brillos), erosión de alfa de 1 px y
  hojas S05–S07 separadas en 6 piezas cada una por proyección de alfa. C01 se invirtió a tinta negra con contorno blanco, como la referencia;
  la versión blanca queda como `C01_mi_vida_loca_blanco.png`.

## Decisiones de método (R8, 2026-10-10)
- **Presupuesto:** el interior completo exigido por el usuario no cabe en el techo de 600 k del brief. Nuevo techo **≤ 700 k para departamentos**
  (≤ 300 k cabañas). Se recorta primero el interior (hojas de puertas: saqueo) y se usan niveles de detalle bajos en fachadas secundarias.
- **Texturas del interior:** ~2000 m² de superficie no caben como horneado único a densidad útil. Interior = materiales repetibles PBR a escala
  real (UV de caja 2 m) + oclusión horneada en un 2.º canal UV (glTF occlusionTexture.texCoord=1 → `aoMap` en Three.js).
  Exterior (fachadas, techo, detalles) = atlas únicos horneados según §4.7.
- **Grafiti:** capa RGBA por cara (`compose_graffiti_dense`): tags de fondo → héroes enteros fuera de vanos y sin encimarse → tags →
  íconos únicos → goteos → borrados grises de rodillo que no tapan héroes → desgaste con K1 → desvanecimiento hasta PB+0,7 m.
  Zonas excluidas calculadas de los vanos reales del modelo (`texturas/graffiti/G_APT_A_mapa.json`). Las cortinas metálicas llevan su
  propio grafiti en el atlas de detalles.
- **Reinicio del contenedor (2026-10-09 ~23:45):** se perdió el workflow del kit. Los 4 módulos construidos sobrevivieron en disco (commit ffaa3a3);
  las revisiones de G1/G2 ya estaban completas; las de G3/G4 se relanzaron.

## Presupuesto de APT_A (2026-10-27, medido)
| Grupo | Tris | Nota |
|---|---|---|
| Carcasa (estructura + fachadas + casetón) | 15 172 | |
| Detalles (vanos, celosía, barandales, servicios, bajantes) | 413 174 | ventanas ~126 k · loggias ~72 k · celosía ~71 k · servicios ~100 k |
| Interior (muros, 12 puertas, 5 tramos de escalera, buzones, extintores) | 166 270 | |
| Techo (estructura dañada 50 k + teja `low` 118 k + canalones frente/fondo) | 186 189 | |
| Base (arena, hierba, escombro, varillas de espera) | 36 202 | |
| Daño (mordidas, nidos, escombro interior) | 12 772 | |
| **Total** | **829 779** | +17 % sobre el techo de 700 k: se presenta al usuario en PC3 con palancas para bajarlo |
- Palancas disponibles: teja ya en `low` (high = 351 k); canalón solo frente/fondo (perimetral = 76 k); A/C `low` (2–3 k vs 17–28 k);
  hojas de puertas interiores (12 de 43 vanos). Siguientes recortes posibles: barandales de loggia, celosía más estrecha, ventanas traseras más simples.
- Las revisiones adversariales de G3/G4 se cortaron dos veces (reinicio del contenedor; luego límite semanal de subagentes).
  Los niveles de detalle quedaron implementados y medidos; las pruebas de G3/G4 se re-ejecutan en local para verificar salud y renders.

## Problemas abiertos
- ~~Red~~ **Resuelto:** el usuario habilitó `d8j0ntlcm91z4.cloudfront.net`. Las 52 imágenes de B/C se descargaron (52/52) y se revisaron.
- **Red:** hosts de Higgsfield bloqueados en el entorno cloud.

## PC3 · resultados (2026-10-27)
Tomas en `render_qa/APT_A_5p_PC3_clay_*.png` (Cycles 128 muestras, 1920×1080): 4 esquinas, altura de ojos a 19 m, techo, detalle de PB.
La toma interior del corredor quedó negra (corredor cerrado, sin luz natural): se sustituye por **plantas seccionadas**
(`tests/render_plan.py`: cámara ortográfica cenital con plano de recorte a 1,4 m sobre cada losa y luz de área bajo el corte) →
`render_qa/APT_A_5p_planta_N0.png` y `_N1.png`: PB pasante entrada delantera → vestíbulo → puerta trasera, locales, bodega con WC;
piso tipo con corredor central, 4 departamentos, loggias y escalera en U dentro del núcleo con celosía.
Checklist R12: fachada con relieve (malla de columnas y vigas, rellenos rehundidos 8 cm, loggias de 1,2 m) · repetición a 15 m rota
(ventanas rotas/tapiadas/con cortina variadas, A/C, tendederos) · aristas biseladas · 35 tipos de elementos secundarios · escala humana
(puertas, barandales, buzones, medidores) · sin z-fighting ni piezas flotando visibles · se parece al concepto, no a las capturas. Sin rechazos.

## Cambios de código para B/C/D (APT_A sin cambios, verificado: mismo conteo 829 779 antes del horneado)
- `apt_builder.build_frame`: plantas en L (`cells`, `slab_rects` con vuelo por lado), columnas truncadas (`col_top`), vigas omitidas
  (`skip_beam`), losas con hueco de escalera seleccionables (`stair_levels`) y huecos extra (`holes`); `col_size` con `corner_nodes`;
  `build_skirt` con `footprint` (unión de rectángulos).
- `apt_common.py`: paneles en cualquier línea de malla con varios vanos, vestido genérico, barandales orientados, escalera en U girada,
  recorte por predicado (limahoyas), bajantes en cualquier fachada. `builders.py` (registro por ID), `tests/render_clay.py`,
  `tests/render_plan.py`, `graffiti_apt.py` (grafiti por ID; el compositor avisa si una pieza no cabe).
- `kit/circulation.BAL_SEG`: lados del balaustre configurables (8 en la galería de APT_B: −21 k tris).

## Fase F · cambio de estrategia de horneado (2026-10-27, verificado con mis ojos)
El primer horneado completo de APT_A produjo atlas de **muros** correctos (`walls_main` 4096, `walls_rest` 3072: pintura descascarada,
grafiti, AO) pero el atlas de **detalles** salió inservible: ~400 k triángulos en decenas de miles de piezas sueltas = decenas de miles de
islas UV; con el margen de empaquetado cada isla queda en 1–3 píxeles (manchas sueltas sobre negro). Lo mismo en techo (teja suelta) y en
la base (hierba). Además falló al final por el nombre de la capa UV de caja (`Float2` en Blender 5.2, no `UVMap`).
Nueva estrategia (R8):
- **Atlas únicos** solo donde hay superficies continuas: muros exteriores (`walls_main`, `walls_rest`) y terreno de arena (`skirt`).
- **Detalles, techo, interior, hierba y escombro:** materiales PBR repetibles a escala real (canal de caja a 2 m/unidad + KHR_texture_transform)
  y **oclusión ambiental horneada por vértice** en el atributo de color `AO` → glTF `COLOR_0`, que por especificación multiplica el color base
  (Three.js lo aplica solo). Los materiales de color liso (vidrio, tela, plástico, cable, escombro, hierba…) se funden en uno o dos
  materiales (`liso`, `liso_2c` de doble cara) con su color × AO en `COLOR_0`. Resultado: ≤ 14 materiales y mucha menos memoria.
- Probado de punta a punta con CAB_2 (`--quick`): GLB con `POSITION/NORMAL/TEXCOORD_0/COLOR_0`, 12 materiales, render con materiales correcto.
- `bake_apt.py --reuse` reutiliza los PNG de atlas ya horneados (misma geometría y desenvuelto deterministas).
- Lámina clara de CAB_2: nueva textura `R2_roof_corrugated_light.png` derivada de R1 (gris galvanizado con el óxido intenso conservado).

## Corrección R4 en el grafiti (2026-10-27, revisado con mis ojos)
- Al revisar los paneles de APT_B vi que el ícono `S06_hoja_iconos_02` es una **corona de 5 puntas** y que el héroe `C02_isla_negra`
  llevaba encima una corona de 5 puntas en negro y dorado. Junto con la **estrella de 5 puntas** (`S06_hoja_iconos_04`), es simbología
  de una alianza de pandillas real: R4 lo prohíbe aunque cada pieza por separado parezca genérica.
- Corregido: corona borrada del recorte `C02_isla_negra.png` (queda solo el lettering gótico), íconos 02 y 04 fuera de todos los sets
  (`graffiti_apt_a.py`, `graffiti_apt.py`), paneles de A/B/C/D regenerados y revisados uno por uno (16 caras): sin coronas ni estrellas.
  Íconos vigentes: calavera con rosas, corazón, ojo, máscaras. Se re-hornea el atlas `walls_main` de los 4 departamentos.
- Compositor: los goteos y manchas ya no caen sobre los héroes (antes una mancha azul tapaba "Puro" en APT_A este).

## Auditorías de circulación y geometría (2026-10-27/28, workflows con verificación adversarial)
Un auditor por modelo (código + plantas seccionadas + sondas `bpy` con rayos, BVH y cápsula de jugador r 0,25 · h 1,8 · escalón 0,35);
cada hallazgo grave pasa por un verificador independiente que intenta refutarlo con su propia sonda. Todo lo aplicado se re-comprobó
con sondas y plantas nuevas (`render_qa/*_planta_N*.png`).
- **APT_A:** casetón con descanso de llegada (muro oeste a x = 2,30), loggias con puertas abiertas, puerta de cocina libre de la
  columna, barandal en azotea, ventila de PB sobre el descanso, recorte del armazón del techo sin teja suelta.
- **APT_B:** hojas de puerta que sellaban vestíbulo y deptos, local este sin acceso, particiones que cruzaban ventanas, rendija perimetral,
  tendederos flotando, bajantes metidos en columnas.
- **APT_C (11):** núcleo abierto al depto norte sin barandal (grave), muro x = 1,2 faltante en pisos altos (grave), local oeste sin puerta
  (grave), local sur sin acceso, puerta de balcón partida por una partición, puerta tapada por columna, ventanas, parabólica, bajantes.
- **APT_D (10):** cuartos de los balcones sellados por el muro del baño (grave), zócalo y junta cruzando las 4 puertas de PB (grave),
  caída del descanso a la bodega trasera, puerta de entrada partida, parabólica/medidores/A/C/tendederos/arbotantes mal anclados,
  ranura de 13 cm junto a la escalera.
- **Cabañas (26 + re-auditoría):** 7 graves verificados (CAB_1: puerta delantera partida por la partición y trasera contra el bajo de
  la escalera; CAB_2: escombro y pendolones flotando, escalera de mano atravesando el tapanco; CAB_3: escalera inaccesible por el
  barandal, cuarto alto sin puerta, porche 0,30 m sobre el piso con 1,72 m bajo el dintel y escalones contra poste y viga a 1,40 m).
  Re-auditoría: todos corregidos; 19 regresiones/pendientes menores resueltos en una segunda ronda (puertas con paso ≥ 2,0 m, escalón
  trasero de CAB_3, arena que no tapa escalones, hierba fuera de umbrales, etc.).

## Recorrido interior en Three.js y defectos que destapó (2026-10-28, revisado con mis ojos)
`visor/recorrido/walk.html` + `walk.mjs`: el GLB final con GLTFLoader (r169) en Chromium, cámara a 1,65 m, sol con sombras, cielo y
bombillas; tomas en `render_qa/recorrido/`. Defectos encontrados y corregidos en el pipeline (afectan a los 7 modelos):
1. **Aplanado interior naranja saturado y a escala de ~1 m** (T2 sin tinte en el repetible): variante `T2_old_plaster_paint_int.png`
   (pintura gris sucia sobre concreto) a 1,2 m por repetición.
2. **AO por vértice rota (causa raíz de los "cuadros")**: la escena del horneado no tenía world y Cycles medía la AO sin distancia corta;
   dentro de un edificio cerrado todos los rayos chocaban y el **95 %** de las esquinas salía en 0; el arreglo por cara las volvía
   cuadros. Ahora: distancia 0,5 m y horneado sobre una copia con caras separadas y esquinas movidas 3 cm hacia su cara → esquinas
   muertas 9 % (interior) / 15 % (detalles), que son piezas realmente encerradas; después se promedia por posición y orientación.
3. **Mosaico en piezas giradas**: el mapeo de caja elegía eje por cara en ejes del mundo; ahora se alinea por pieza conexa.
4. **z-fighting** (`tests/zfight.py`, caras coplanares superpuestas visibles): CAB_3 interior 6,9 → 0,08 m² (duela sobre la losa),
   CAB_1 4,1 → 0,7 (durmientes bajo las vigas), CAB_2 3,8 → 0,2 (diagonales de las cruces), esquineros sin solape, APT_D 308 → 30 m²
   (la cornisa era un bloque que duplicaba la losa de azotea; lo restante son tapas de muro encerradas).

## Revisión de aceptación (2026-10-28, workflow con verificación adversarial) y ronda 3 del pipeline
Un revisor por departamento contra R12, R4, la regla de color y la del usuario (finales, capturas Three.js, recorrido, plantas,
paneles); cada hallazgo medio o grave pasó por un verificador que intentó refutarlo. Veredictos: A rechazo, B aceptar con
correcciones, C rechazo, D aceptar con correcciones. Confirmados (y corregidos en el pipeline común, re-horneando los 7):
- **Color (B, C, grave):** la pintura descascarada dejaba ver ladrillo en todos los pisos → bajo la pintura queda repellado gris y el
  tabique solo asoma en parches grandes, más en PB. Descascarado por zonas (humedad, zócalo, esquinas), pintura menos saturada,
  óxido más escaso y apagado (camuflaje marrón en D y A). Teja −28 % de saturación.
- **Ático traslúcido (A, grave):** teja de una cara → `t_tile` de doble cara (cubre y da sombra desde dentro).
- **Cuartos negros, hueco negro en C_04, panel de fachada en C_06, machón de D (medios/graves):** caras interiores de muros de
  fachada clasificadas como exteriores (sin tabiques como oclusores; en D además por una enfilada de puertas alineadas) → interior
  como oclusor y un rayo que escapa solo cuenta si recorre ≤ 3 m dentro de la planta; AO de los atlas con mínimo 0,35.
- **Vidrio de cartulina (A, medio):** material `t_glass` propio, oscuro y brillante (rugosidad 0,1). `liso` único de doble cara.
- **Aplanado interior en papel tapiz (B, medio):** `T2_plaster_int_2k.png` (2048² a 2,4 m, periódico por construcción).
- **Props lisos (B, medio):** escombro con textura de concreto; tela con color desteñido por pieza.
- **Grafiti poco legible (C, medio):** piezas protagonistas más grandes donde caben y alfa ×1,3.
- **Muro blando a 2 m (A, medio):** banda de PB ×2,0 dentro de `walls_main` y normal de `walls_main` a 2048 (+16 MB).
- **Interiores sin escombro (D medio, C bajo; en B refutado: la orden del usuario es la estructura):** `interior_dress.py`
  (escombro de aplanado, basura, focos colgando, apagadores, algún colchón y silla rota) solo donde los rayos ven un cuarto cerrado.
- R4 (bajo, pero se corrige): las dos estrellas de 5 puntas dentro de la pieza ZORO, borradas; 16 paneles regenerados y revisados.
Refutados: logias "idénticas" de A, 'Mi Vida Loca' (está en la lista del brief), buzón de D (se movió igual a 1,6 m del vano).
z-fighting: `coplanar.py` borra caras cubiertas y hunde 3 mm las parciales antes de hornear (D: 16,2 → 0,9 m² visibles);
`tests/zfight.py` ahora prueba visibilidad con 5 rayos hasta 100 m y descarta caras bajo el suelo.

## Reinicio del contenedor (2026-11-12)
El contenedor se reemplazó: se perdieron el módulo `bpy` (reinstalado: Blender 5.2.2 LTS en /root/blk-venv), las herramientas
del scratchpad y lo no subido (vestido interior, re-horneado de C y CAB_1 de la ronda 3). El vestido se reescribió desde la
sesión; las herramientas de captura y la cadena ahora viven en el repo (`visor/captura/`, `scripts/cadena_horneado.sh`).
Re-horneado completo de los 7 con el pipeline final en curso.

## Entrega final (2026-11-12)
Re-horneado completo de los 7 con el pipeline de la ronda 3 (`scripts/cadena_horneado.sh`), exportación y validación OK en todos,
renders Cycles, recorrido interior y capturas exteriores en Three.js r169 revisados con mis ojos. Números en `REPORTE.md` §1.
z-fighting visible (`tests/zfight.py --dedupe`): 0 m² en los 7. Toma 04 de CAB_2 rehecha agachada (la cámara estaba dentro de la
lámina; el tapanco tiene 1,2–1,5 m libres).

## Kit para Unreal Engine 5 (2026-11-12)
Pedido del usuario: un kit que otro chat lea e importe en UE5 para reemplazar los edificios provisionales, con vidrio que se
vea como vidrio y materiales con su forma y tono exactos; **sin arena ni pasto alrededor** (solo el suelo propio del edificio),
el escombro exterior como pieza suelta. Hecho:
- `bake_apt.py --ue` re-horneó los atlas de muros **sin la arena** (tapaba el zócalo hasta 0,32 m) y separó los materiales por
  tipo (`BLK_*`); `export_ue5.py` escribe un GLB por pieza (Estructura, Detalle, Escombro, Vidrio, Colision) con el mismo pivote.
- Texturas PBR de los 11 repetibles (normal DirectX + ORM), máscara de suciedad del vidrio, marcador de ejes, `manifiesto.json`,
  `importar_blackisle.py` (Python del editor de Unreal) y `LEEME_UE5.md`. Validación por reimportación OK en los 7.
- Vista previa en Cycles armada solo con los archivos del kit: `render_qa/ue5/<ID>_ue5_{exterior,interior}.png`.
- Descargas: `kit_ue5_descargas/` (ZIP común 53 MiB + uno por modelo, 9–31 MiB).
- No probado dentro de Unreal (no hay motor en este contenedor): el script sigue la API de Python de UE 5.x y el LEEME deja la
  especificación para corregirlo si alguna llamada cambia en la versión del proyecto.

## Nuevo modelo: MUE_1_carga (muelle de carga) · referencias (2026-11-12)
Pedido: muelle de carga en la orilla de la playa con almacén de estructura metálica, espacioso, con atraque para un barco y
acceso por rampa desde la arena; grafiteado como el resto del kit. Generado con `nano_banana_2_1` a 1k (indicado por el usuario),
ancla de color y desgaste: hero de APT_A (d2c82805) y `ref_grafiti_planta_baja_1`. 6 imágenes, 0 rechazos, **9,0 créditos**
(saldo 259,25 → 250,25, plan plus). Revisadas con mis ojos; en `refs_higgsfield/MUE_1_carga/`:
| Vista | job | Qué fija |
|---|---|---|
| hero (desde la playa) | 0937ffb0 | rampa de concreto desde la arena con muretes grafiteados, cubierta sobre pilotes de acero con cruces, nave de marco rígido oxidado con lámina faltante y tragaluces, caseta de oficina, grúa pluma, contenedores, defensas de llanta |
| mar (desde el agua) | 04c46596 | frente de atraque: defensas de llanta y de madera con percebes, bitas, escalera marina, cortinas metálicas, contenedores grafiteados |
| elevación lateral | e9568eb8 | proporciones: rampa ~1/5 del largo, cubierta a ~3 m sobre el mar, 7 marcos de pilotes con cruces, nave de ~3/4 del largo, grúa en la punta |
| aérea | 39d8f79e | planta en L: cubierta principal + espigón de atraque paralelo a la costa; caseta junto a la nave |
| interior | c1b0826d | nave con marcos y armaduras oxidadas, tragaluces rotos, entrepiso de oficina con escalera, arena y tarimas |
| materiales | 250e8ba0 | concreto con óxido y sal, viga con pintura gris verdosa descascarada, lámina grafiteada, bita, llanta en cadena, pilote de madera con percebes |
- R4: palabras vistas KAOS, ZORO, NOVA, REXO, Puro Corazón, Sin Miedo, Respeto, más "NEXO" y "KORO" (deformaciones del modelo),
  ojos, máscaras, corazones. Sin números de pandilla, coronas, estrellas, marcas ni logos. El grafiti del modelo 3D se compondrá con
  las piezas propias del kit (`lettering/cutouts/`), no con estas imágenes.
- Diferencias entre vistas: en la aérea la rampa baja al agua (rampa de botes); manda el hero/elevación (rampa desde la arena).


## MUE_1_carga · modelado (2026-11-12)
Constructor `blender/mue_builder.py` + piezas portuarias `blender/kit/port.py` (revisadas en primer plano con
`tests/render_piezas.py`). Cotas: arena z 0, mar −0,5, cubierta +2,5, pilotes a −7; pivote (0, 0, 0) en el eje de la rampa
en la orilla de la cubierta. Ajustes pedidos por el usuario sobre el primer pase:
- **Rampa ancha:** del ancho completo de la cubierta (47,4 m libres; pretiles a ras de las trabes), 25 m al 10 %, sobre
  terraplén con muros de contención, coronamiento, barandal de tubo, aleros abiertos al pie, guarniciones, juntas de acero
  cada 5 m, estrías antiderrapantes, rejilla de drenaje de lado a lado, placa de transición atornillada y estribo bajo la
  cubierta. Arena arrastrada por el viento contra los pretiles.
- **Espacio para vehículos:** carriles de 9 m o más alrededor de la nave; los objetos sueltos van contra muros y orillas.
- **Detalle realista (fuera "bloques"):** grúa de pedestal con pluma de celosía de ángulos, poleas, cables y gancho (pluma
  sobre el atraque); postes octagonales con luminaria tipo cobra; bitas en T con anclas; llantas con dibujo colgadas de
  cadena; defensas de madera con flejes; escaleras marinas; contenedores ISO con puertas, barras de cierre y bisagras;
  tambos con aros. Nave: crujías de 6 m (se quitó un marco duplicado en y = 10), placas base con anclas y mortero,
  postes de hastial, largueros Z con clips, largueros de muro C, contraventeo con tensores, cortinas y puerta fuera de
  las líneas de columnas, juntas de acero en la cubierta.
- Defecto encontrado en arcilla: zócalos de frente y costado encimados en las esquinas (caras coplanares, franjas negras);
  corregido arrancando el zócalo lateral dentro del de frente/fondo.
- Kit UE5: colisión simple añadida para grúa, postes y bitas; ficha con `niveles_m` y `medidas_estructura_m`; el
  importador compara la Estructura contra esa medida; vista previa con playa y mar; atlas de muros a 8K (superficie
  exterior ~2x la de un edificio).
- **Exportado al kit UE5 (2026-11-12):** `bake_apt.py --ue` + `export_ue5.py` OK, todas las comprobaciones en verde.
  Triángulos: Estructura 95 980 · Detalle 420 172 · Escombro 8 872 · Vidrio 5 258 · Colision 62 067. Medidas del modelo
  80,0 × 90,0 × 24,0 m (Estructura sola 80,0 × 80,5 × 12,8 m); 31,8 MiB. z-fighting visible: 5 caras, 0,065 m² (Detalle 2,
  Interior 3; muros, techo y escombro en 0). Vistas previas con playa y mar en `render_qa/ue5/MUE_1_carga_ue5_*.png`
  (exterior, playa, mar, atraque, interior), revisadas con mis ojos. ZIP `kit_ue5_descargas/BLACKISLE_UE5_MUE_1_carga.zip`
  (28,8 MiB); el común se rehízo (LEEME, manifiesto e importador con el muelle).
- Pendiente menor: los tragaluces usan el vidrio del kit (transparente); en la realidad serían de fibra translúcida.

## Nuevo modelo: HOS_1_pueblo (hospital rural) · referencias (2026-11-12)
Pedido: hospital sencillo de una sola planta, de pueblo mexicano pequeño (no avanzado), con cochera para ambulancias al lado,
exterior e interior completos, grafiti moderado (está en funcionamiento: menos descuidado que cabañas y departamentos) y todo
texto en inglés. Generado con `nano_banana_2_1` a 1k; ancla de grafiti `ref_grafiti_planta_baja_1` en las vistas exteriores.
7 imágenes, 0 rechazos, **10,5 créditos** (saldo 241,25 → 230,75, plan plus; entre el cierre del muelle y este lote el saldo
ya había bajado de 250,25 a 241,25 sin generaciones mías en esta parte de la sesión: se informa tal cual).
Revisadas con mis ojos; en `refs_higgsfield/HOS_1_pueblo/`:
| Vista | job | Qué fija |
|---|---|---|
| hero | 9d79cacc | fachada de block aplanado crema con zoclo verde, pórtico de columnas cuadradas, rampa con barandal, ventanas con herrería verde, letrero pintado COMMUNITY HOSPITAL en el pretil, placa azul con H, tinacos, cochera de 2 cortinas a la derecha, barda con tags |
| cochera | 15d922bd | cochera de 2 bahías con cortinas, plataforma con NO PARKING, marquesina de lámina hacia la puerta EMERGENCY, tags parcialmente tapados con parches de pintura |
| trasera | 4b2c5cfb | puerta STAFF ONLY, medidores, condensadoras en ménsulas, jaula de cilindros de gas, botes, tendedero, tinacos sobre base metálica, barda de block con tags |
| aérea | 11f967c4 | planta rectangular con patio interior y árbol, pórtico al frente, cochera a un lado con plataforma, barda perimetral con portón, estacionamiento |
| recepción | 1cd8578f | muros a dos tonos (verde claro / blanco), terrazo, sillas azules en viga, ventanilla RECEPTION, WAITING ROOM, EXIT, oficina con cancel, plafón de placas, ventilador de techo |
| pasillo | 4552b24b | pasillo con pasamanos de madera, puertas de tablero verdes con letreros EXAM, NURSES, PHARMACY, X-RAY, WARD; sala con camas de tubo, cortinas en riel, portasueros, silla de ruedas y camilla |
| materiales | bb04c380 | aplanado con zoclo, terrazo, herrería verde, cortina con tag tapado, rotulado EMERGENCY, muro a dos tonos, rampa con borde amarillo, azotea con tinaco, azulejo blanco |
- R4: tags solo KAOS, ZORO, NOVA, REXO, corazones y ojos. La cochera trae "Mi Vida Loca" (frase en español): no se usará en el
  modelo porque el usuario pidió todo el texto en inglés. Textos que fallan en las imágenes ("WASN YOUR HANDS", "PHADMACY",
  marca ilegible en un tinaco) se corrigen o se omiten al modelar. Sin cruz roja, estrella de la vida ni logos.
- Las ambulancias de las imágenes son solo contexto: un vehículo no va dentro de la malla estática del edificio.

## REGLA R-AAA (orden del usuario, 2026-11-12) — prevalece
Cita: "Tiene estrictamente prohibido pasar por alto detalles que se vean rápidos o hechos de forma rápida. No quiero un escenario
low poly. Quiero un escenario AAA. Con un chingo de triángulos, no menos de 100,000 triángulos... Tu cama parece una cama de
Roblox... tu almohada parece una piedra... Si se ven como cajas de cartón, no sirven."
Registrada en `CLAUDE.md` (raíz del repo) con sus 6 puntos: sin piezas rápidas, lo blando subdividido con arrugas y costuras,
bisel y curvas reales en lo rígido, ≥ 100 k triángulos por modelo, revisión de primer plano a < 2 m antes de integrar y reporte
honesto de lo que quede por debajo. La primera lámina del mobiliario del hospital (cama, almohada, asientos) queda rechazada.

## HOS_1_pueblo · modelado, revisión R-AAA y kit (2026-11-12)
- **Camas (rechazo del usuario: "cama de Roblox", "almohada de piedra")**: la sábana y la cobija simuladas como rectángulos se
  arrugaban en picos al caer por el canto del colchón (y con las normales del colisionador invertidas quedaban DENTRO del
  colchón: en el GLB no se veían). Se reemplazaron por un tendido a la medida (`softgoods.bed_linens`): bajera remetida en los
  4 lados con frunces de esquina, arrugas de tensión y pliegues de planchado; cobija remetida con esquina de hospital (pliegue
  diagonal con escalón de solapa); sábana superior con embozo de doblez redondeado; dobladillos. Colchón con las 12 aristas
  redondeadas y vivos sobre la costura (antes flotaban 1 cm). Cama sin cobija: cobija doblada blanda al pie. Revisado a < 2 m
  (pie, cabecera, embozo, esquina). 70,7k triángulos por cama tendida (el colchón tapado ya no lleva vivos ni cierre).
- **Revisión de primer plano de TODO el mobiliario** (`tests/render_pieza.py`, nuevo): 27 piezas de 300–3 000 triángulos se
  leían como cajas (lavadora = caja + aro, garrafón octagonal, luminaria = placa, mostrador = caja, etc.). Rehechas con su
  construcción real en `kit/clinic_servicios.py` (lavadora, refrigerador, estufa, despachador, lavabo, inodoro, cubeta con
  exprimidor, botes, gel), `kit/clinic_oficina.py` (escritorio con monitor/teclado/teléfono, archivero, mostradores de
  recepción y cocina, sillas, buró, tablero, reloj, planta) y `kit/clinic_equipo.py` (luminaria de rejilla con tubos T8,
  ventilador, minisplit, extintor, cilindros de oxígeno y de gas LP, rayos X, bucky, mampara plomada, farol); `kit/clinic.py`
  las enruta. Además: pasamanos de madera con remates y ménsulas y mesa de comedor de tubo (eran cajas en el constructor).
- **Error corregido**: estufa, refrigerador, mostrador de cocina y lavadoras miraban al muro.
- **Presupuesto**: el mobiliario completo llegó a 2,8 M triángulos y el GLB no puede pasar de ~95 MB (GitHub). Se recortó lo
  que nunca se ve (traseras contra muro, fondos, interiores, lo tapado) y segmentos de tornillería; a < 2 m no cambia nada; de
  muy cerca (< 0,5 m) se notan facetas en el plato de la planta, el aro del reloj, el cordón del teléfono, las mechas del
  trapeador y el tubo del cespol. Resultado: mobiliario 1,60 M + detalle 0,41 M = 2,02 M triángulos.
- **Kit UE5**: el mobiliario del hospital va en su propia malla `SM_HOS_1_pueblo_Mobiliario` (constructor → horneado →
  exportación → manifiesto → importador), con colisión de cajas en Colision; el empaquetador reparte un modelo de más de
  95 MB en `_parte2.zip`. LEEME §3/§3.2 al día.
- **Por debajo del estándar, dicho con honestidad**: sin interiores en refrigerador y horno (cerrados); papeles y avisos sin
  imagen impresa; teclas sin rotular; la cubeta conserva 3 caras de mechas que se tocan; ninguna pieza tiene desgaste
  geométrico (golpes, abolladuras) porque el hospital está en uso y limpio; el pasillo cubierto y los exteriores (bancas de
  concreto del patio, tendedero) siguen siendo piezas sencillas del constructor.
- **Revisión de la vista previa texturizada (primera exportación con Mobiliario)**: camas con sábana, embozo y cobija visibles;
  pasillo con pasamanos nuevos; sala de espera, encamados y fachadas leídas a ojo. Dos errores encontrados y corregidos antes
  del horneado final: (1) el aplanado exterior seguía muy descascarado (umbral de pelado de "edificio en uso" casi igual al de
  abandono): ahora el umbral sube con el desgaste (0,52 + 0,70·(1−wear); los demás edificios, wear 1, quedan idénticos);
  (2) el lambrín y el zoclo tapaban el metro inferior de las 4 puertas exteriores y entraban a la colisión (la tolerancia de
  huecos era menor que el grueso del muro exterior): corregido y verificado (coinciden exactamente las 4, sin falsos).
- **Entrega final al kit UE5** (horneado 14 min, exportación validada): Estructura 10 168 · Detalle 388 886 · **Mobiliario
  1 574 647** · Vidrio 17 520 · Colision 9 144 triángulos (≈ 2,0 M). GLB del mobiliario 84,6 MB, detalle 21,5 MB;
  `kit_ue5_descargas/BLACKISLE_UE5_HOS_1_pueblo.zip` 38,6 MiB (un solo ZIP) + común rehecho (65,8 MiB). Vistas previas
  finales en `render_qa/ue5/HOS_1_pueblo_ue5_{calle,urgencias,trasera,pasillo,encamados,interior}.png`, revisadas a ojo:
  fachada mantenida, puerta principal hasta el piso, camas tendidas visibles.

## Nuevo modelo: GRA_1_tienda (granero con tienda comunitaria) · referencias (2026-11-12)
Pedido: un granero y al lado una tienda comunitaria chica para comprar suministros (medicinas, comida, munición y cerveza), en
una granja con algo de ganado que **no** se modela. Generado con `nano_banana_2_1` a 1k (thinking medium); ancla de estilo de
grafiti `ref_grafiti_planta_baja_1` en las vistas exteriores. 8 imágenes + 2 hojas de lettering, 0 rechazos, **15 créditos**
(saldo 224,75 → 209,75, plan plus). Revisadas con mis ojos; en `refs_higgsfield/GRA_1_tienda/`:
| Vista | job | Qué fija |
|---|---|---|
| hero | 8301fcd0 | granero de tablas rojas sobre base de block con techo a dos aguas quebrado (gambrel) de lámina galvanizada, puerta de heno con viga y polea, puertas corredizas con cruz; tienda COMMUNITY STORE de aplanado amarillo pálido con zoclo azul, tejaban de lámina en postes, lista MEDICAL - FOOD - AMMO - COLD BEER |
| tienda | f82ce81c | frente de la tienda: puerta con reja, ventanilla con barrotes y repisa de madera, letrero OPEN, pizarrón, congelador, cajas de envases, banca, medidor |
| granero | cb4d1517 | frente del granero (se toma el techo gambrel del hero, no la buhardilla de esta vista), puerta corrediza con FEED, pacas, costales, carretilla, tarimas, bebedero |
| trasera | 28a2193c | tejaban lateral con pacas y costales, corral vacío de rajas, tinaco sobre base de acero, jaula de cilindros, condensadora |
| tienda_int | 8e36e295 | mostrador de madera con malla, gabinete de acero y vidrio para munición, botiquín con cruz verde, anaqueles de abarrotes, refrigerador de cerveza, congelador, báscula, pizarrón (con faltas de ortografía: se corrigen al modelar) |
| granero_int | 4b3b3b49 | estructura de postes y vigas con tornapuntas, tapanco con escalera y pacas, corrales vacíos, banco de trabajo, cuerdas, foco colgante |
| aérea | 13e42c9f | distribución: granero con tejaban y corral al poniente, tienda 4 m al oriente con tinaco, patio de tierra, alambrado |
| materiales | 53694951 | tabla roja, lámina con óxido, block, aplanado amarillo con zoclo azul, poste con herraje, piso de barro rojo, paca, reja verde |
- **Regla R-GRAF (nueva, CLAUDE.md):** solo grafiti callejero cholo/chicano (placas, firmas, piezas, arte callejero), sin
  ilustraciones propias; aquí **solo un par** en un costado del granero. Las referencias traen de más: no se copian.
- **Biblioteca exclusiva** (`lettering/gra/`, jobs 99c6e52f y 799732a7, recortadas con el verde muestreado y despill):
  G01 placa gótica DRY CREEK con roll call SPARKY / TOPO / FLACO y G02 firma script "Sparky" (las dos que van al granero);
  G03/G04 variantes alternas. Nombres ficticios, sin números, coronas, estrellas ni puntos (R4).

## GRA_1_tienda · modelado (2026-11-12)
- **Arquitectura** (`blender/gra_builder.py`): granero gambrel 12 × 16 m (base de block, tabla roja con tapajuntas como
  geometría, esquineros y chambranas blancas, techo de lámina ondulada real con tornillos con rondana, caballete, botaguas del
  quiebre y frontales; pares cada 1 m con cartabones, tirantes y polines), estructura interior de postes 20 × 20 en dados con
  estribos, vigas de amarre, solera, tornapuntas con pernos, largueros, tapanco de tablones; portón corredizo de dos hojas en
  riel con carros, puerta del tapanco con viga de polea, ventanas con postigos abiertos, ventila de tablillas; tejaban
  poniente. Tienda 6 × 8 m de block aplanado (amarillo, zoclo azul por lookdev), losa con pretil, piso de barro, lambrín azul,
  pórtico con tejaban de lámina en postes rollizos, reja de seguridad abierta, ventanilla con barrotes y repisa, letreros
  pintados en relieve, medidor, tinaco en base de ángulo, condensadora, bajada pluvial.
- **Texturas nuevas** (`tools/texturas_granja.py`): T10 tabla roja de granero (deslavada, desprendimientos sueltos, veta y
  clavos), T11 block 40 × 20 con junta rehundida, T12 barro 30 × 30. Materiales nuevos: wood_red, block, tile_clay,
  paint_cream, paint_navy, hay, burlap, cardboard, amber.
- **Utilería AAA** (agentes, revisada por mí en hojas de primer plano): `kit/farm.py` 21 piezas (pacas con tajos e hilos,
  estibas, paja suelta, costales que se amoldan, tarima, carretilla, bieldo, pala, bebedero, cubeta, banco con tornillo y
  herramientas, escalera, polea, cuerda, foco, gabinete, corrales, cerca de rajas, alambrado de púas, tambo); `kit/store.py`
  16 piezas (mostrador con malla, gabinete de munición sin armas, botiquín de cruz verde, anaqueles surtidos de latas,
  costales, garrafas…, refrigerador de cerveza, congelador, báscula, caja de dinero, pizarrón bien escrito, jabas, banca,
  letrero OPEN, calendario, estiba de cajas). Orientación verificada en arcilla (anaqueles, refrigerador y pizarrón con la
  espalda al muro).
- **Revisión en arcilla a < 2 m**: portón, hastial, interior del granero, corrales, tapanco, banco, tejaban, frente de la
  tienda, pórtico, mostrador, abarrotes y fondo. Arreglado: el cruce de las cruces del portón (diagonales coplanares → la
  segunda en dos tramos que topan contra la primera).
- **Triángulos antes de hornear**: estructura/detalle ~0,33 M (techo 170 k, detalle 134 k, interior 30 k) + mobiliario 0,77 M.
- **Horneado y kit UE5** (atlas de muros a 4K: con 8K y 1,1 M de triángulos el horneado se quedaba sin memoria): exportación
  validada (todas las comprobaciones OK). SM_GRA_1_tienda: Estructura 199 930 · Detalle 131 637 · **Mobiliario 767 630** ·
  Vidrio 2 730 · Colision 9 144 + cajas de la utilería (31 012) triángulos; 66,05 MiB; `kit_ue5_descargas/BLACKISLE_UE5_GRA_1_tienda.zip`
  30,4 MiB; común rehecho (75,7 MiB) con T10/T11/T12 y los materiales nuevos.
- **Revisión de las vistas texturizadas** (patio, tienda, costado, tejaban, trasera, granero, interior): arreglados antes del
  horneado final (1) los cartabones del quiebre, que asomaban como dientes sobre la lámina; (2) las tarimas recargadas,
  giradas sobre su centro (media tarima bajo el piso: fallaba base_en_suelo); (3) aplanado de la tienda menos gastado
  (wear 0,15); (4) la vista previa enciende los focos del granero y las luminarias de la tienda (interiores negros).
- **Por debajo del estándar, dicho con honestidad**: cuerdas, alambres, peldaños y tubos chicos de 4–8 lados se facetan a
  < 1 m; los costales no son simulación de tela (trama insinuada); los hilos de púas van cada 30 cm (los reales, 10–13 cm);
  la mercancía de los anaqueles sale de unas pocas piezas repetidas con variación; las letras del pizarrón usan la fuente de
  Blender inclinada, no letra a mano; el refrigerador de cerveza no tiene condensador atrás (va contra el muro).

## Nuevo modelo: COM_1_antena (sitio de telecomunicaciones) · referencias (2026-11-12)
Pedido: un puesto de antena de comunicaciones **actual (tipo 2026), no futurista**, con su centro (caseta de equipos), no muy
grande, para cubrir una ciudad pequeña. Generado con `nano_banana_2_1` a 1k (thinking medium): 8 imágenes, 0 rechazos,
**12 créditos** (jobs 29e35fa2, 7b236343, 838bc0df, 9aa11167, 610a01b7, b9b5795e, 666505a1, eff7c255). Revisadas con mis
ojos; en `refs_higgsfield/COM_1_antena/`:
| Vista | Qué fija |
|---|---|
| hero | torre autosoportada de tres patas tubulares galvanizada (~40 m) con plataforma de sectores arriba, compound con malla ciclónica y alambre de púas, caseta prefabricada de concreto gris claro |
| base | patas tubulares sobre dados redondos con placa base y anclas, escalera de gato con riel, escalerilla de cables (coaxiales negros + 2 fibras amarillas) que baja al puente de cables (ice bridge) en postes hasta la caseta, barra de tierra de cobre, gabinetes blancos en losas, marco H con medidor y desconectador, banquetas de concreto sobre grava |
| antenas | plataforma triangular con barandal y rejilla: paneles de 2,6 m, AAU 5G masivas, RRU con aletas, jumpers con gaza de goteo, platos de microondas con radomo de tela y ODU, baliza roja |
| aérea | distribución: compound ~16 × 16 m, caseta en una esquina, torre al fondo, puente de cables torre→caseta, gabinetes en losas junto a la torre, generador con tanque al frente, portón doble, postes de luz |
| caseta_int | dos filas de racks de 19", charolas de escalerilla en el techo con cableado peinado, rectificador, baterías, panel de alarmas, minisplits, barra de tierra, piso antiestático |
| trasera | trasera de la caseta y del compound; **la imagen traía un grafiti con "13" (prohibido por R4): se tapó en la referencia con un parche del muro y no se modela** |
| torre_arriba | contrapicada de la torre: tramos con bridas, contraventeo en K/X, escalera, plataforma de microondas intermedia |
| materiales | acero galvanizado, concreto prefabricado, grava, malla ciclónica, radomo, cobre |
- **Proporciones de fuentes reales (R-AAA punto 7)**, investigadas en la web antes de modelar: torre de 3 patas de 15–60 m con
  ancho de base 3–8 m y cabeza 0,5–1,2 m, galvanizado ≥ 65 µm, norma TIA-222-G → se usa 42 m, base 5,0 m, cabeza recta 1,6 m;
  panel pasivo de 8 puertos 2688 × 301 × 181 mm (22,3 kg); AAU 5G 64T64R 730–795 × 395–470 × 160–240 mm; RRU 4T4R
  ≈ 480 × 270 × 140 mm; caseta prefabricada con muros de ~100 mm y losa de 100–150 mm; puente de cables de 508–610 mm en
  tramos de 3,66 m; colgadores de cable en torre cada 0,9–1,2 m; malla ciclónica con postes de línea de 2-3/8" (60,3 mm) a
  ≤ 3,05 m, brazos a 45° con 3 hilos de púas; generador de 20–30 kVA en gabinete insonorizado ≈ 1,7–2,0 × 0,7–0,95 × 1,05–1,4 m.
  Las fuentes concretas de cada pieza se anotan en la sección de modelado.
- **Grafiti (R-GRAF):** el usuario no fijó cantidad; un sitio de telecom vigilado lleva poco: unas cuantas placas y firmas
  chicanas solo en la trasera de la caseta. Biblioteca exclusiva nueva, sin números, coronas ni estrellas (R4).

## COM_1_antena · modelado (2026-11-12)
- **Ensamble** (`blender/com_builder.py`): compound de 16 × 16 m sobre guarnición de concreto en tramos con junta, cama de
  grava ondulada con piedras sueltas, banquetas en paños de 1,5 m, losas de equipo y del portón, registros del anillo de
  tierras, bolardos de tubo relleno pintados de amarillo. Caseta prefabricada de concreto 5,8 × 3,3 m (muros de 10 cm con
  esquinas en chaflán, losa de techo con vuelo, gotero y pendiente, insertos de izaje, clips de anclaje al firme); puerta de
  lámina de 36 × 84" entreabierta (marco con tope, burlete, 3 bisagras de nudillo, palanca, cerrojo, placa de patada,
  cierrapuertas de brazo paralelo, umbral estriado, gotero); 2 condensadoras con canaleta que rodea la esquina hasta cada
  minisplit interior; arbotante LED de aluminio fundido; estrobo; caja de conexión del generador; toma y extractor con
  rejilla y capucha; puerto de 12 botas con capucha; barra de tierras exterior; 2 antenas GPS de sincronía en el techo con
  su cable hasta el puerto. Torre girada para que su escalerilla de cables mire a la caseta; 18 troncales del pie de la torre
  al puerto sobre el puente de cables (dos capas, flejes con hebilla, gaza de goteo, cada cable a la columna de botas de su
  lado, sin cruces).
- **Torre** (agente, `kit/tower.py`, 381 768 triángulos): 3 patas tubulares Ø219→Ø114 en tramos de 6 m con bridas de
  8 tornillos, contraventeo en X con placa de cruce y zigzag en el tramo recto, cartelas y tornillería en cada nudo, dados
  Ø1,0 m con placa base, 8 anclas y doble tuerca, escalones de pie de 5/8", escalera con riel rígido anticaídas, escalerilla
  de cables con abrazaderas de bloque cada 1,2 m y 18 cables, plataforma de microondas (32,5 m) y de sectores (39,9 m) con
  rejilla electroforjada real, rodapié, barandal con rodillera, tubos de montaje; mástil, pararrayos de cobre de 2 m,
  bajada de tierra, ménsula de baliza, cajas de distribución, letrero RF. Ajuste mío: tubo de los platos de Ø114 a Ø76 para
  casar con las monturas del kit de antenas.
- **Antenas** (agente, `kit/antennas.py`): 6 paneles pasivos de 8 puertos 2688 × 301 × 181 mm con soportes de inclinación,
  3 AAU 5G 64T64R de 795 × 395 mm con aletas, 6 RRU 4T4R de 480 × 270 × 140 mm (4 jumpers ½" con gaza de goteo y conectores
  4.3-10 cada uno), colas de AAU y RRU peinadas bajo la plataforma hasta las cajas de distribución, 2 platos de microondas
  (0,9 y 0,6 m) con radomo de tela y ODU, baliza roja L-810.
- **Equipo del sitio** (agente, `kit/telecom.py`): malla ciclónica de 2" calibre 9 TEJIDA en geometría (modo ligero de una
  sola malla, ~13,5 k triángulos por metro: pickets en zigzag entrelazados, orilla torcida, postes de 2-3/8" y terminales de
  2-7/8", larguero de 1-5/8", barras de tensión con abrazaderas, riostras con tensor, brazos a 45° con 3 hilos de púas de
  4 puntas cada 127 mm con flecha), portón doble de 4 m (bisagras de 180°, barra de caída, horquilla, cadena y candado),
  puente de cables de canal C de 3" con postes de 3-1/2", 3 gabinetes exteriores 750 × 750 (energía, baterías, telecom con
  A/C), generador de 30 kVA en caseta insonorizada con chimenea y tanque de diésel de doble pared con silletas y mangueras,
  marco H con medidor y desconectador, 2 postes cónicos con reflector LED (uno con cámara), interior de la caseta (10 racks
  en dos filas con equipo variado, charolas con cableado que baja a cada rack, minisplits, alarma, extintor, barras de
  tierra, luminarias LED, escritorio abatible con laptop, loseta antiestática) y letreros en inglés.
- **Fuentes web de las proporciones (R-AAA punto 7):**
  - Torre: [OSHA 1910.24](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.24) (escalones de pie cada
    12–18"), [OSHA 1910.23](https://www.osha.gov/laws-regs/regulations/standardnumber/1910/1910.23) (peldaños 10–14",
    ancho libre ≥ 16"), [ROHN RSL](https://static1.squarespace.com/static/5e67ee40cd78d320f664bccd/t/5f0c8f2cce41d633e5c81641/1594658608627/15_2015_Rohn_SelfSupporting_RSL.pdf)
    (torres autosoportadas con escalones y anticaídas, TIA-222), [CommScope 53628](https://Commscope.com/globalassets/digizuite/53628-bn-37378.pdf)
    y [RFS CLAMP-105](https://www.scmsinc.com/rfs-clamp-105-non-insulated-bolt-on-cable-hanger-for-both-7-8-coaxial-cables-e100-e105-elliptical-waveguides.html)
    (colgadores cada 0,9–1,2 m), [3 Star tower rules](https://www.3starinc.com/docs/upload_1566592221_rt-tower-rules.pdf)
    (tornillos de 5/8"); tabla de proporciones de torres de 3 patas (base 3–8 m, cabeza 0,5–1,2 m).
  - Antenas: CommScope 8P-2L6M-D4-V5 (2688 × 301 × 181 mm, 22,3 kg; andrew.com y everythingrf.com), Huawei AAU5613
    (795 × 395 × 220 mm), Huawei RRU3256 (480 × 270 × 140 mm), CommScope VHLP3 de 0,9 m, plato de 0,6 m de bajo perfil
    (fondo 330 mm), baliza L-810 (Flightlight Ø143 × 197 mm). Varios PDF de fabricante están bloqueados por la red de la
    sesión: se usaron los extractos del buscador.
  - Equipo: chainlinkfittings.com (brazos de 45° de 3 hilos, bisagras, barra de caída), licitación de bidnetdirect (postes
    de 2-3/8" a ≤ 10 ft, púas de 4 puntas), CommScope WB-CY212 (puente de 24" × 12 ft), gabinete BT7575175 (1750 × 750 ×
    750), Stephill SSDP30 y Cat (generador de 30 kVA ≈ 2050 × 1000 × 1490), tanque de 500–550 gal con silletas, Square D
    ringless de 200 A, poste de 20 ft con base de 10,5", racks de 42U 600 × 1000 / 600 × 600 × 2000, charola escalera
    Hammond CL.
- **Revisión en arcilla a < 2 m** (`render_qa/COM_1_antena_r1_*`, 14 tomas: portón, caseta, equipo, trasera, puente,
  sectores, microondas, interior, torre, esquinas y techo) y primeros planos de cada pieza. Arreglado en la revisión y en
  la **segunda pasada de detalle (R-AAA punto 7)**: arbotante que se leía como bulto (rehecho como carcasa fundida de corte
  total con aletas y difusor); gotero y capucha del puerto barridos hacia dentro del muro (perfil invertido); cable GPS que
  cruzaba la losa (ahora rodea el canto, corre bajo el vuelo y entra por una bota); troncales que se cruzaban al entrar al
  puerto (cada cable a la columna de botas de su lado); canaletas de los minisplits que terminaban en el muro frontal (ahora
  rodean la esquina hasta cada unidad interior); tanque y generador intercambiados para que la manguera de combustible sea
  corta; tubo de los platos Ø114 → Ø76 (las abrazaderas del plato no cerraban); registro de tierras bajo el poste de luz;
  cerca con instancias (5,5 M triángulos realizada) cambiada por el modo ligero de una sola malla. Cilindros visibles de
  24–48 lados, tubos y cables de 12–16.
- **Horneado y kit UE5** (atlas de muros a 4K, la caseta lleva el grafiti): exportación validada (todas las comprobaciones
  OK; la de base se ajustó al caso del sitio: los dados de la torre se entierran 0,6 m). SM_COM_1_antena: Estructura 408 ·
  **Detalle 789 549** (torre y antenas) · **Mobiliario 1 078 091** (malla, portón, puente, equipo e interior) · Vidrio 412 ·
  Colision 616 + cajas; 1,87 M triángulos antes de hornear; 132,5 MiB de GLB; `kit_ue5_descargas/BLACKISLE_UE5_COM_1_antena.zip`
  30,7 MiB; común rehecho (91,8 MiB) con T13 galvanizado, T14 grava y los colores de cobre y radomo. El empaquetador acepta
  ahora `--solo ID` para no reescribir los ZIP de los demás modelos (el común ya está cerca del límite de 95 MiB).
- **Por debajo del estándar, dicho con honestidad**: el alambre de la malla ciclónica es de 3 lados en el modo ligero (la
  silueta triangular se nota a < 0,5 m; con 4 lados la cerca costaría 1,1 M triángulos); tornillería chica, arandelas y
  puertos de 8–16 lados; la rejilla de las plataformas no lleva dentado; los cables verticales de la torre van rectos;
  el equipo de los racks se repite entre racks y los rieles de 19" no tienen perforación; generador y gabinetes solo con
  puertas cerradas; las arrugas del radomo de tela son procedurales; los letreros tienen texto apenas poligonal a < 0,4 m;
  el muro de la caseta es liso (así son las casetas prefabricadas) y su lectura depende del atlas y de lo que lleva colgado.

## Nuevo: MIL_1_almacen (almacén militar de armamento pesado) + MIL_2_avanzada (puesto de avanzada) · referencias (2026-11-13)
Pedido: un almacén tipo base militar para armamento pesado y, al lado, un puesto de avanzada que sirva también como pieza
suelta: una tienda de campaña donde se compran munición y armas. **Sin grafiti ni placas** (orden del usuario); limpio, poco
desgaste, con huellas de intentos de saqueo (palanca, abolladuras, impactos), no deteriorado. Nueva regla en CLAUDE.md: ya no se
genera biblioteca de grafiti por modelo; se usan las existentes hasta que el usuario pida más.
Generado con `nano_banana_2_1` a 1k (thinking medium): 8 imágenes, 0 rechazos, **12 créditos** (jobs a1d32468, a28a8096,
b4b4ee1c, 22fdd350, 69a1fda1, 2235e7c1, f420198d, d7c6dd1b). Revisadas con mis ojos; en `refs_higgsfield/MIL_1_almacen/`:
| Vista | Qué fija |
|---|---|
| hero | nave de acero preingeniería color arena sobre muro de concreto de 1,2 m, techo de lámina a dos aguas con ventiladores de turbina, 2 cortinas, andén y puerta con marquesina; HESCO, muros T, alambre de navaja, torre de vigilancia; la tienda de campaña verde olivo con red de camuflaje al lado |
| frente | andén de 1,2 m con defensas de hule, rampa con barandal amarillo, cortinas con caja y guías (una abollada con marcas de palanca), puerta con teclado, letreros esténcil AUTHORIZED PERSONNEL ONLY / NO SMOKING / EXPLOSIVES, gabinete de extintor, bolardos, cámaras |
| interior | marcos rígidos, largueros, techo aislado, piso sellado con líneas amarillas, racks de tarimas con cajas de munición y cajas largas, jaula de malla con fusiles, montacargas, banco (la nave de la referencia es más grande que la nuestra) |
| tienda | tienda de marco verde olivo con un costado enrollado, mostrador de cajas de munición con cubierta de triplay, racks con fusiles, latas de munición, letrero de madera SUPPLY, red de camuflaje en postes, HESCO, costales, generador, bidones, reflector en tripié |
| tienda_int | arcos de aluminio, lona con caída entre arcos, piso de triplay, mostrador, caja de dinero y portapapeles, racks de fusiles, anaqueles de latas y cajas, tablero perforado con chalecos, focos colgantes |
| perímetro | HESCO de malla soldada con geotextil, muros T con orejas de izaje, malla con brazos y espirales de navaja, torre de vigilancia con costales, torre de luz, pluma de acceso y chicana de barreras tipo Jersey |
| aérea | distribución: nave al fondo con andén al patio, muros T y HESCO al frente y costado, la tienda dentro de su anillo de HESCO junto a la nave, torre en la esquina, acceso con chicana |
| materiales | lámina arena con rayón de palanca, concreto de muro T, geotextil tras malla, lona OD con ojillo, costal de polipropileno, caja OD con asa y esténcil |
- **Proporciones de fuentes reales (R-AAA punto 7):** HESCO MIL1 1,37 × 1,06 m (10 m por tramo), MIL7 2,21 × 2,13 m, MIL8
  1,37 × 1,22 m ([ficha HESCO 2018](https://admincontent.bimobject.com/v1/public/brand/4cab39e7-c4b3-40e6-894d-64ae87b72ac4/pdf/d81693ab-fc9d-40c4-b2a0-92ac2e91854b/document),
  [MoD Sales](https://www.mod-sales.com/manufacturers/hesco)); tienda TEMPER 20 × 32 ft: cumbrera 10'6" (3,2 m), alero 6'9"
  (2,06 m), secciones de 8 ft, marco de aluminio ([especificación DLA](https://www.dla.mil/Portals/104/Documents/TroopSupport/CloTex/shelters/MilSpec/tempermain2.pdf),
  [Coleman's](https://colemans.com/tent-temper-20-ft-x-32-ft-used)); nave preingeniería: crujías de 20–30 ft, largueros y
  largueros de muro a ~1,5 m ([steelcalculator](https://steelcalculator.pages.dev/reference/steel-industrial-building/),
  [Nucor](https://www.nucorbuildingsystems.com/wp-content/uploads/2019/01/03_00.pdf)). Las de cada pieza se anotan en el modelado.
- **Textos en el modelo:** esténciles genéricos en inglés; sin banderas, insignias, unidades reales ni marcas.

## MIL_1_almacen + MIL_2_avanzada · modelado (2026-11-18)
- **Nave** (`blender/mil_builder.py`): nave preingeniería de 30 × 18 m en 4 crujías de 7,5 m, piso a altura de andén (1,2 m),
  6 m libres al alero, pendiente 1:12. Muro de concreto hasta 2,4 m y lámina R (PBR) color arena de geometría real (costilla
  trapecial de 1 1/4" a 12" con microcostillas); techo de junta alzada galvanizado (charolas de 24", costuras engargoladas,
  estrías), caballete ventilado, remates de hastial y canalón de caja con ganchos y bajadas, 8 ventiladores de turbina con
  álabes; marcos rígidos de alma variable con rodillas atornilladas, marcos de hastial, placas base con anclas y grout,
  largueros Z de techo y de muro, puntal de alero, contraventeo de varilla con tensores, aislante de cara blanca con comba
  entre largueros, rociadores (troncal, ramales, rociadores colgantes, montante con válvula y manómetro), pararrayos de
  cobre con bajadas a registros. Frente: andén con ángulo de canto, defensas de hule laminado, niveladores, franjas
  amarillas y bolardos; 2 cortinas de 14 × 14 ft (capota, guías, duelas curvas, barra con astrágalo, cerrojos con candado,
  cadena de operación); puerta de personal abierta con marco, bisagras, barra de pánico, cierrapuertas, teclado y marquesina
  con tornapuntas; rampa con barandal amarillo; arbotantes LED, cámaras, gabinete de extintor, medidor y esténciles
  AUTHORIZED PERSONNEL ONLY / NO SMOKING / EXPLOSIVES / NO OPEN FLAMES en el muro de concreto.
- **Huellas de saqueo (sin deterioro):** cortina oriente abollada en las 4 duelas bajas con marcas de palanca junto al
  cerrojo; rayones de barreta en la placa de patada y el canto de la puerta de personal; portacandado de la jaula con
  rayones y la oreja doblada; dos impactos de bala con la pintura saltada en la lámina y uno en el muro. Sin grafiti.
- **Recinto:** muros T de 3,66 m (84 segmentos) al poniente, fondo y oriente; malla ciclónica (modo ligero) con rollo de
  navaja sobre los brazos y portón doble de 6 m al frente; pluma de acceso y chicana de 4 barreras Jersey afuera; torre de
  vigilancia con costales y techo; 2 torres de luz de remolque; HESCO MIL7 tras la malla; puesto de tirador de costales;
  losas de maniobra en paños con junta, grava ondulada con piedras sueltas, guarnición.
- **Interior:** 3 filas de racks selectivos (6 racks de 3 claros × 3 niveles) con tarimas de cajas flejadas, tarimas de
  proyectiles de 155 mm y tarimas de cajas largas (huecos al azar de lo que ya salió); jaula de malla de 5,5 × 4,5 m con
  armero y 8 fusiles, 2 ametralladoras en trípode, mortero, caja larga abierta con 2 lanzadores, cajas, latas y estuche;
  zona de recibo con 4 tarimas y montacargas; banco de trabajo; 3 estaciones de extintor; 12 luminarias de nave; líneas
  amarillas de pasillo.
- **MIL_2_avanzada (pieza suelta):** tienda de marco TEMPER 6,1 × 9,75 m con lona caída entre arcos, costado del frente
  enrollado y puerta de testero abierta, vientos y estacas; tarima de triplay; mostrador de 6 cajas OD con caja de dinero;
  mesa con cargadores, cajas de cartuchos y latas; 2 armeros con 14 fusiles (dos huecos vendidos); 3 anaqueles de latas y
  cajas; tablero perforado en postes con 2 chalecos y 2 fundas con pistola; cajas y latas en el piso; serie de 8 focos;
  letrero SUPPLY colgado del alero; red de camuflaje con postes y separadores al frente; HESCO MIL1 en las esquinas; costales
  al fondo y en los testeros; generador táctico de 10 kW, 7 bidones y reflector en trípode. Junto al almacén va en
  (16,0; 6,5; 0) del pivote de MIL_1 (reubicada el 2026-11-19: ver auditoría de coherencia).
- **Piezas de los agentes** (`kit/armory.py`, `kit/fortif.py`, `kit/campaign.py`), revisadas por mí en arcilla a < 2 m:
  fusiles genéricos (carabina / asalto / tirador, 7,3–8,0 k), pistola y funda, cargador, latas M2A1/M19A1, cajas de madera
  (normal / larga / chica), tarimas de proyectiles y de cajas, ametralladora pesada en trípode, mortero, lanzador
  desechable, chaleco con MOLLE, estuche rígido; HESCO MIL1/MIL7/MIL8 de malla real, muro T, barrera Jersey, saco y muros de
  sacos, concertina (sola, triple y sobre malla), torre de vigilancia, torre de luz, reflector en trípode, pluma, red de
  camuflaje, generador táctico, bidón; tienda TEMPER, tarima, mostrador, anaquel, armero, tablero, mesa y silla plegables,
  serie de focos, letrero, rack selectivo, jaula, montacargas, banco, luminaria de nave y estación de extintor.
- **Fuentes web de las proporciones (R-AAA punto 7)**, además de las de la sección de referencias:
  - Armas y munición: [M4A1](https://en.wikipedia.org/wiki/M4A1), [M16A4](https://americanspecialops.com/special-ops-weapons/m16a4-rifle.php),
    [riel Picatinny](https://en.wikipedia.org/wiki/Picatinny_rail), [STANAG](https://en.wikipedia.org/wiki/STANAG_magazine),
    [M2](https://navweaps.com/Weapons/WNUS_50cal-M2_MG.php), [M252](https://en.wikipedia.org/wiki/M252_mortar),
    [AT4](https://en.wikipedia.org/wiki/AT4), [latas M2A1/M19A1](https://www.bulkammo.com/m19a1-30-cal-m2a1-50-cal-ammo-cans-green-brand-new-2),
    [MIL-S-23389](https://everyspec.com/MIL-SPECS/MIL-SPECS-MIL-S/MIL-S-23389B_14382/),
    [tarima de 155 mm](https://www.msm.sk/en/produkt/155-mm-he-m107-en/), [tarima GMA](https://www.interlakemecalux.com/blog/gma-pallet),
    [MOLLE](https://en.wikipedia.org/wiki/MOLLE), [estuche](https://www.planooutdoors.com/products/all-weather-2-42-long-gun-case).
    Las armas son diseños genéricos con proporciones de esas fichas, no réplicas.
  - Fortificación: [HESCO](https://www.scribd.com/document/465814625/HESCO-Wall), [muro T](https://www.globalsecurity.org/military/library/news/2007/07/mil-070705-afpn03.htm),
    [Jersey](https://rosap.ntl.bts.gov/view/dot/17534/dot_17534_DS1.pdf), [sacos](https://www.webstaurantstore.com/14x26-white-50-lb-heat-cut-standard/466SBW142610X.html),
    [concertina](https://firstfence.co.uk/concertina-razor-wire-730-mm), [torre de vigilancia](https://www.panelbuilt.com/products/guard-towers/),
    [torre de luz](https://manelservice.com/en/lighting-systems/lighting-towers/mosa-tf-ni9-l-4x240-led-tower-light),
    [pluma](https://www.broxap.com/counterbalance-barrier.html), [red de camuflaje](https://www.globalsecurity.org/military/library/policy/army/fm/20-3/appc.htm),
    [generador AMMPS](https://mart.cummins.com/imagelibrary/data/assetfiles/0058353.pdf),
    [bidón OTAN](https://www.armysurplusworld.com/20-liter-nato-style-jerry-can).
  - Tienda y almacén: [TEMPER](https://www.dla.mil/Portals/104/Documents/TroopSupport/CloTex/shelters/MilSpec/4green.pdf),
    [rack de gota](https://ridgurak.com/products/pallet-rack/teardrop-pallet-rack/), [malla de jaula](https://www.wirecrafters.com/wp-content/uploads/2x2-10-GA-Welded-Mesh-Specs.pdf),
    [montacargas](https://www.ritchiespecs.com/model/yale-gc050vx-forklift), [anaquel](https://www.globalindustrial.com/p/shelving-48x18x72-with-5-shelves-no-deck),
    [mesa plegable](https://www.lifetime.com/lifetime-2924g-6-foot-folding-table), [luminaria de nave](https://www.eledlights.com/collections/best-sellers/products/eco160-series-led-high-bays).
- **Revisión en arcilla a < 2 m** (`render_qa/MIL_1_almacen_r1_*`, `MIL_2_avanzada_r1_*`, más primeros planos con
  luminarias del interior): acceso, andén, cortina abollada, torre, perímetro, racks, jaula, recibo, frente, mostrador y
  trasera de la tienda. Arreglado en la revisión y en la **segunda pasada (R-AAA punto 7)**: duelas de las cortinas de 5 a
  11 puntos por perfil (se veían facetadas), tornapuntas de la marquesina (eran placas triangulares enormes), aletas del
  arbotante sobre la carcasa, malla del frente rematada contra el alma de los muros T (la esquina quedaba abierta), muros T
  con el frente hacia afuera en los tres lados, perímetro y carga de racks en mallas propias para no pasar de 100 MB por
  GLB. Las tomas de interior de `render_clay` salen negras (nave cerrada sin luz); se revisaron con luminarias propias.
- **Horneado y kit UE5** (atlas de muros a 4K, sin grafiti): exportación validada en los dos (todas las comprobaciones OK).
  SM_MIL_1_almacen: Estructura 132 978 · Detalle 364 501 · Mobiliario 446 934 · **Perímetro 957 549** · **Carga 867 368** ·
  Vidrio 2 680 · Colision 60 403 + cajas; 181,6 MiB de GLB (el mayor, 71,6 MB). SM_MIL_2_avanzada: Detalle 105 468 ·
  Mobiliario 312 492 · Vidrio 1 362 · Colision 396 + 33 cajas; 21,4 MiB. Partes nuevas del kit: Perimetro y Carga (manifiesto,
  importador y LEEME §3.5); el importador toma el Detalle como raíz cuando no hay Estructura (MIL_2). Texturas nuevas T15–T20
  y materiales canvas, sandbag, geotextile, wood_od, net, plywood, paint_od, paint_tan, rack_orange, rack_blue (repetibles) y
  brass, gunmetal, polymer (color); la lámina arena usa la capa de pintura sobre óxido con desgaste bajo (umbral por wear).
- **ZIP:** MIL_1 45,0 MiB, MIL_2 6,8 MiB. Con T15–T20 el común pasó de 95 MB: `empaquetar_kit_ue5.py` ahora reparte en
  partes cualquier ZIP que no quepa (común incluido) → `BLACKISLE_UE5_comun.zip` (93,4 MiB, con LEEME, manifiesto e
  importador) + `BLACKISLE_UE5_comun_parte2.zip` (7,4 MiB); verificado que entre los dos están los 111 archivos sin
  duplicados. LEEME §2 explica las partes.
- **Por debajo del estándar, dicho con honestidad**: alambres de la malla HESCO de 4 lados y su bobina de 3, y alambre de la
  malla ciclónica de 3 (presupuesto: se notan a < 1 m); las navajas de la concertina son un fleje dentado, no hojas sueltas;
  la lona de la tienda tiene arrugas anchas (sin pliegues finos) y la red de camuflaje cae por cálculo aproximado, sin la red
  base de cordel; agujeros del tablero y gotas del rack son pastillas oscuras; carrocería del montacargas simplificada;
  cargadores sin nervaduras; puertas del generador lisas; esténciles con la fuente de Blender; tornillería chica de 12–20
  lados. Las armas son genéricas (proporciones de fichas reales, no réplicas).

## MIL_1 + MIL_2 · segunda pasada AAA completa (2026-11-18)
Orden del usuario: "da la segunda pasada, esta vez completa en los detalles". Se auditaron en arcilla, a < 2 m, las 53 piezas
de los módulos y la nave (`scratchpad p2/r0`, `nave_r0`): la primera versión estaba muy por debajo de R-AAA (costal de 388
triángulos facetado, cargador = caja curva de 288, pistola de 1,8 k, rifles de 7 k con receptor de caja, agujeros del
tablero pintados, piso de triplay plano, cajas OD que parecían de cartón, lona lisa, alambres de 3–4 lados) y además todo
tubo de 12 lados del kit salía facetado (el suavizado por ángulo de 30° marca dura la arista de 30° justos).
- **Infraestructura:** `kit.common.MB` con caras *soft* (sombreado continuo para alambres de <= 6 mm; `tube()` con r <= 3 mm
  lo aplica solo; `MB.soft()` para lo demás). `kit/fonts.py`: texto con tipografías OFL (Saira Stencil One y Allerta Stencil
  para esténciles con puentes reales, Overpass para letreros), en `blender/fonts/`. `telecom.fence_run/fence_gate(lite_hq=True)`:
  malla ciclónica de alambre de 12 lados soft con herrajes completos (~54 k triángulos por metro). Pieza nueva del kit
  **Malla** (cerca del frente y concertina de MIL_1) y MIL_2 repartido en Detalle / Mobiliario / Perímetro / Carga para que
  ningún GLB pase de ~3,5 M. `bake_apt` guarda el .blend comprimido.
- **Siete módulos rehechos** (agentes con brief común; revisé cada pieza en sus renders a < 2 m antes de integrarla):
  - `kit/fortif.py`: costal 388 → 4,4 k (saco de 14×26" lleno a 2/3, dobladillo cosido, cuello amarrado con frunces y cola
    doblada, orejas, arrugas; hiladas asentadas sin interpenetración); HESCO con alambre de 4 mm redondo, soldaduras, liner
    acolchado entre cuadros (8–13 mm), panza de cara y tapa de tierra; muro T y Jersey con radios de colado, rebabas, conos de
    tirante e izajes; concertina BTO-22 con navajas sueltas en racimos cada 34 mm sobre el fleje torcido; red LCSS con red de
    cordel anudada y guarnición con lóbulos; torre de vigilancia con soldaduras, rejilla y barandal curvo.
  - `kit/fortif_equipo.py` (nuevo): bidón OTAN con X embutida y tapa de leva (19 k), generador AMMPS 10 kW con patín, puertas,
    persianas y tablero completo (173 k), pluma con gabinete, contrapeso, faldón y STOP (104 k), reflector en trípode (45 k),
    torre de luz con remolque, muelles, llantas con dibujo, mástil de 4 tramos y 4 LED (335 k).
  - `kit/armory.py`: rifles 7 k → 50–57 k (receptores con cortes, ventana con tapa, selector, retenes, M-LOK real, riel,
    culata, miras con perillas), pistola 1,8 k → 18 k, funda 21 k, cargador con costillas y cartucho (6,4 k lite), MG, mortero,
    lanzador, chaleco con MOLLE (38 k) y estuche (24 k).
  - `kit/municion.py` (nuevo): latas M2A1/M19A1 (11,5 k; abierta con cinta .50), caja de cartón, cajas de madera de tablas con
    holgura, bisagras, broches, flejes y asas de cuerda (28–43 k), GMA, tarima de 155 mm M107 con varillas y tuercas.
    `lod=1` solo para la carga de los racks (caja 5–6 k, tarima de 6 cajas 39 k): racks de MIL_1 1,95 M en vez de 12 M.
  - `kit/tienda_lona.py` (nuevo): tienda TEMPER 69 k → 613 k (caída entre arcos, arrugas de tensión, costuras dobles, faldón,
    lazadas, costado enrollado en espiral con 7 cintas, puertas con cremallera de dientes, ventanas con malla y solapa, vientos
    con tensor y estacas forjadas).
  - `kit/tienda_mobiliario.py` (nuevo): piso de triplay con canto de chapas, 725 tornillos y rampa (158 k), mostrador de cajas
    reales (183 k), anaquel con gotas pasantes, armero con candado laminado, tablero con 1 748 perforaciones reales, mesa y silla,
    focos E26, letrero de tabla con cadena.
  - `kit/campaign.py` (nave): rack de gota 25 k → 217 k (gotas pasantes donde se ven, conectores de 3 remaches, parrillas),
    jaula con malla 2×2" cal. 10 redonda (267 k), montacargas Yale GC050VX (272 k), banco con tornillo de banco (56 k),
    luminaria UFO de 24 aletas (11 k), extintor ABC 10 lb (30 k).
- **Nave (`mil_builder.py`, mío):** medidor con domo, anillo de sello y precinto + desconectador NEMA 3R con palanca y
  portacandado + conduit con codo LB y abrazaderas; abrazaderas de fleje en U de las bajadas; salpicadero acanalado; grava de
  piedra triturada (6 formas, 2 600 piezas); tapones de cimbra en el andén; rampa con aristas boleadas; cámara bala con rótula,
  visera curva y gaza de goteo; esténciles del muro con Saira Stencil; todos los cilindros visibles a >= 24 lados.
- **Fuentes nuevas (además de las de arriba):** sacos [webstaurant](https://www.webstaurantstore.com/documents/specsheets/sandbags_spec_sheet.pdf),
  [NDSU AE-626](https://ndsu.edu/agriculture/sites/default/files/2023-04/ae626.pdf); BTO-22 [globalsources](https://p.globalsources.com/IMAGES/PDT/SPEC/203/K1173060203.pdf);
  HESCO [bimobject](https://www.bimobject.com/en/hesco/product/hesco-mil-1b-cl); T-wall [48barriers](https://48barriers.com/products/concrete/t-walls-2/);
  Jersey [Iowa DOT BA-401](https://ia.iowadot.gov/design/SRP/IndividualStandards/ba401.pdf); LCSS [FAS](https://man.fas.org/dod-101/sys/land/lccs.htm);
  AMMPS [Cummins](https://www.cummins.com/generators/ammps); bidón [Wavian](https://artemisoverland.com/collections/fuel-water-storage/products/wavian-fuel-can-the-original-nato-steel-jerry-can-20l-5-3-gal);
  pluma [Automatic Systems BL10](https://www.automatic-systems.com/ier-content/uploads/2018/03/bl10-ft-en-09.pdf); torre de luz [Mosa TF](https://www.manelservice.com/en/lighting-systems/lighting-towers/mosa-tf-nm9-l-4x240-led-lighting-tower);
  M4/M16/M110 (Wikipedia), [M-LOK](https://en.wikipedia.org/wiki/M-LOK), [5.56](https://en.wikipedia.org/wiki/5.56%C3%9745mm_NATO), pistola [G17 ficha](https://us.glock.com/en/Pistols/G17-Gen5-FS-US) (solo medidas);
  latas [luckygunner M2A1](https://www.luckygunner.com/ammo-can-50-cal-green-new-m2a1-mil-spec-1-blackhawk); [M107](https://en.wikipedia.org/wiki/M107_projectile);
  GMA [racklify](https://racklify.com/encyclopedia/the-anatomy-of-the-gma-style-wooden-pallet/); TEMPER [TM 10-8340-224-13](https://WWW.radionerds.com/images/5/53/TM-10-8340-224-13_TEMPER.pdf),
  estaca [NSN 8340-00-823-7461](https://www.fastenersplus.com/products/5-8-x-18-tent-stake-hot-forged-tent-pin-red-nsn-8340-00-823-7461), cremallera [#10 moldeada](https://www.paskal.co.il/paskal.co.il/originals/molded_product_spec_10mm_v2.pdf);
  mesa [Lifetime 2924](https://www.lifetime.com/lifetime-2924g-6-foot-folding-table), piso [APA](https://apawood.org/Data/Sites/1/documents/handouts/quality-floors-from-start-to-finish.pdf),
  anaquel [Global Industrial](https://www.globalindustrial.com/p/shelving-48x18x72-with-5-shelves-no-deck), candado [Master Lock 3](https://masterlock.com/products/product/3);
  rack [Damotech](https://www.damotech.com/blog/teardrop-pallet-racks-advantages-disadvantages-and-common-uses), malla [WireCrafters](https://www.wirecrafters.com/wp-content/uploads/2x2-10-GA-Welded-Mesh-Specs.pdf),
  montacargas [GC050VX](https://www.lectura-specs.com/en/model/forklifts/lpg-forklifts-yale/gc050vx-11720405), luminaria [Superia UFO 150 W](https://ikioledlighting.com/documents/products/Industrial/High%20Bays/UFO/Superia%20UFO%20High%20Bay/Technical%20Data%20Sheet/Superia_UHB_150W_5000K_TDS.pdf),
  extintor [Oval 10J-ABC](https://safetyemporium.com/content/oval/10J-ABC_specs.pdf). Varias fichas de fabricante (Cummins, MARCORSYSCOM, DLA, gd-ots,
  wbparts) están bloqueadas por la red de la sesión: esas medidas salen de los extractos del buscador.
- **Por debajo del estándar, dicho con honestidad:** nudos de la malla ciclónica en inglete (cruce, no doblez envuelto);
  cama de grava = superficie ondulada con textura + piedras sueltas (sin desplazamiento a escala de piedra); costuras y
  pespuntes como surcos continuos (sin puntadas sueltas) y lona de una sola superficie (por dentro más lisa); arrugas de lona
  procedurales, no simulación; red de camuflaje sin espesor; dos postes de la red forman picos altos; en la torre, el
  intermedio del barandal sin soldadura en el cruce con el poste, escalera sin cuello de ganso y techo de un panel; tapa de
  expulsión del rifle siempre cerrada; textura del grip de la pistola casi invisible a 1 m; trípode de la MG y placa base del
  mortero solo subidos de resolución; estuche sin interior; generador y torre con tablero genérico (carátulas sin numerales);
  llanta sin letras y rin con ventanas ciegas; malla de la jaula con cruces traslapados (sin botón de soldadura); montacargas
  sin motor modelado bajo el cofre; carga de racks en lod=1 (sin golpes ni veta en geometría); a 0,5 m la punta de la gota
  del rack se ve angulosa; esténciles y glifos 3D dejan aristas abiertas (no visibles).
- **Kit UE5 (exportación validada, todas las comprobaciones OK):** SM_MIL_1_almacen: Estructura 149 168 · Detalle 1 585 240 ·
  Mobiliario 2 967 718 · Perímetro 1 889 128 · Carga 2 777 565 · **Malla 3 347 800** · Vidrio 22 516 · Colision 70 573 + cajas
  (≈ 12,8 M; 720 MB de GLB). SM_MIL_2_avanzada: Detalle 1 127 899 · Mobiliario 1 737 374 · Perímetro 788 766 · Carga 1 123 960 ·
  Vidrio 28 574 (≈ 4,8 M; 211 MiB). Horneado de MIL_1 en una pasada con 15 GB de RAM (pico ~11 GB). ZIP: MIL_1 en 3 partes
  (91,8 + 76,4 + 25,1 MiB; el empaquetador ahora reparte por tamaño comprimido medido), MIL_2 72,8 MiB, común en 2 partes.
  Los .blend horneados de MIL salen de git (pasan de 100 MB) y se regeneran con `scripts/cadena_ue5.sh`.

## MIL_1 + MIL_2 · auditoría de coherencia (2026-11-19)
El usuario encontró una bajada pluvial cruzando el vano de la puerta de personal y el puesto de tirador con la entrada hacia
la malla (cubriéndose de su propio almacén). Las dos cosas salían en las vistas previas y pasaron mi revisión: revisé cada
pieza de cerca pero no la coherencia del conjunto. Se hizo una auditoría sistemática
(`scratchpad coh/coherence.py`): registra cada pieza que coloca `mil_builder` (con MIL_2 puesto junto al almacén) y busca
(1) piezas que se atraviesan (BVH entre piezas cuyas cajas se cruzan) y (2) zonas que deben quedar libres (cortinas, puerta de
personal, frente del andén para camiones, portón, rampa, pasillos de racks, entrada de la tienda, frente del mostrador, paso
bajo la red, pasillo interior de la tienda), más una revisión de lógica de uso y orientación. Errores encontrados y corregidos:
- Bajada pluvial central del frente dentro del vano de la puerta de personal → el frente solo lleva bajadas en las esquinas.
- Anillo de costales con la entrada hacia afuera → girado 180°: la cara cerrada mira a la malla y el acceso, la entrada al almacén.
- Contraventeo de varilla del muro del frente en la crujía de la cortina poniente (las varillas cruzaban el vano por dentro) →
  todo el contraventeo (techo y muros) pasa a la crujía 4, sin vanos; banco y estación de extintor reubicados libres de las varillas.
- Torre de vigilancia con las patas metidas en las celdas HESCO → atrás de los HESCO (y = -15,4); se quitó el muro de costales
  suelto de esa esquina.
- Avanzada en (16; 6,5): los vientos y estacas de la tienda atravesaban el muro oriente de la nave y el muro T → reubicada en
  (9,5; -11,4) girada -90°, con el mostrador hacia el portón, fuera del frente del andén, de la rampa y de la torre de luz.
- Red de camuflaje con vientos hacia la tienda (atravesaban el piso de triplay, el mostrador y la mesa), a 15 cm del alero y con
  un poste frente al mostrador → parámetros `back_ties` / `front_ties` en `camo_net`, red a 0,45 m del alero y corrida para que
  sus postes queden fuera del mostrador; HESCO de las esquinas y reflector fuera de la red y de sus vientos.
- Vientos intermedios del frente de la tienda cruzando el paso de los clientes → el frente enrollado solo lleva los de esquina.
- Letrero SUPPLY a la altura de la cabeza frente al mostrador → colgado de la orilla del mostrador, al frente de las cajas.
- Existencias tiradas a media tienda (pasillo entre mostrador y anaqueles) → contra los testeros, sin tapar las puertas.
- Mostrador montado sobre la pata del arco central → entre las patas de los arcos (x -2,41 a 0).
- Anaquel del fondo tocado por la panza de la pared; generador atravesado por un viento → separados.
- Cajas largas del nivel alto de los racks chocando por los herrajes → 0,50 m entre ejes; caja abierta de la jaula metida en el
  panel → recorrida 0,25 m.
- Pasillo del fondo entre racks de 3,18 m (insuficiente para un montacargas de 5000 lb girando con tarima) → 3,78 m.
- Torre de luz del poniente con los reflectores hacia el muro de la nave a 1,5 m → patio oriente, reflectores hacia el patio.
- Revisado y correcto: orientación de la torre (vigila al frente, escalera del lado del almacén), pluma y su letrero hacia
  afuera, chicana Jersey (obliga a zigzaguear hacia el portón), remates de la malla contra los muros T y el portón, rifles en
  los armeros (contactos, no cruces), focos colgados de la cumbrera. El rollo de la pared enrollada de la tienda queda a
  1,70–1,75 m: es la altura real de una TEMPER (alero de 6'9"); el cliente se queda afuera del mostrador.
- Lo que el verificador sigue marcando son contactos de apoyo (piezas sobre su soporte, abrazaderas, amarres) revisados a la vista.

## MIL_1 + MIL_2 · revisión independiente de lógica y correcciones (2026-11-19)
Un revisor independiente (sin mis conclusiones) recorrió las 25 vistas de auditoría y levantó 24 observaciones. Una de ellas
desmiente lo que yo había dado por correcto arriba: la "chicana" de 4 barreras dejaba un carril recto de 2 m alineado con el
portón (las filas no se traslapaban). Lo que se corrigió:
- **Acceso vehicular (grave)** → punto de control (`ecp()`, UFC 4-022-01 en chico): canal de 12 barreras Jersey conectadas
  pin-and-loop que nace en la malla (8,4 m entre caras, hasta y −38,7: al portón solo se llega por el canal), serpentín de
  dos tramos de 4,9 m que salen alternados de cada muro y se traslapan 1,7 m (paso de 3,3 m, obliga a una S lenta), pluma de
  7,6 m a 7,45 m de la guarnición (zona de revisión de un vehículo) y puesto de guardia de costales de muro doble junto al
  gabinete de la pluma, del lado de adentro.
- **Franja sin acabado al pie de la rampa (grave)** → la grava excluía la caja andén+rampa completa; ahora excluye cada uno
  por separado.
- **Tienda de munición expuesta tras la malla** → 9 muros T (13,7 m) entre la malla y el testero cerrado; la avanzada se
  recorre 0,3 m al norte (9,5; −11,1) y sube a 0,06 m (sobre la grava); el viento de cumbrera del testero cerrado se acorta
  a 2,0 m para librar los muros T.
- **Puesto de tirador bajo y delgado; parapeto de la torre a 0,6 m** → `sandbag_ring(thickness="double")`: hiladas de soga
  doble (anillos a r ∓ 0,14) alternadas con tizones radiales (FM 5-103, ~0,55 m), 12 hiladas ≈ 1,17 m; la torre lleva 10
  hiladas (≈ 1,05 m, a la altura del pecho del centinela de pie). Las hiladas bajas usan el saco de 24 × 20 (sin facetas).
- **Cortinas montadas por fuera, cadena colgando al patio** → montadas por dentro (`rollup_door(inside=True)`): guías y
  capota del rollo sobre el cerramiento, cerrojos con candado y cadena por dentro; vano enmarcado (`door_frame`: jambas de
  canal C, cerramiento, PTR anclado al concreto, remate exterior en J con gotero); las marcas de palanca quedan en la cara de
  afuera de la barra inferior. Las duelas ahora tienen las dos caras.
- **Arbotantes tapados por la capota y la marquesina** → sin capota afuera, el arbotante sobre cada cortina alumbra el vano; el
  de la puerta de personal pasa al costado, fuera de la sombra de la marquesina.
- **Defensas del andén fuera del ancho del camión (±1,785 m)** → ±1,15 m, junto a los bordes del nivelador de 2 m (MHI,
  Cisco-Eagle, Blue Giant).
- **Andén sin escalera de personal** → escalera de acero en la cabecera poniente (`dock_stair`, IBC 1011: 7 contrahuellas de
  157 mm, huellas de 280 mm, zancas MC 200, peldaños de rejilla con nariz antiderrapante, barandales con prolongaciones y
  descanso de concreto).
- **Cámara montada sobre la bajada pluvial** → cámaras a 1,0 m de las esquinas; la bajada del frente-poniente a 0,40 m (su
  salpicadero ya no toca el andén).
- **Bajante del pararrayos suelta** → cada bajada va pegada a la lámina del hastial con grapas de cobre cada 0,9 m (NFPA 780),
  dobla sobre el remate, lleva tubo protector de PVC en los últimos 1,8 m y entra a un registro de prueba con tapa.
- **Letrero SUPPLY ilegible** → letras y filete blancos; además, letrero de triplay de 1,2 × 0,6 m con flecha al mostrador
  amarrado con cinchos a la cara de afuera del HESCO del sur (se lee desde el portón).
- **Generador sin conexión, escape a 1,3 m de la lona, bidones en el paso de clientes** → generador a 3 m de la pared de atrás
  con el escape vertical del lado de afuera; bidones juntos a un costado; cable SOOW del tablero de cargas al reflector (conector
  hembra acoplado a la clavija de su rollo) y a la serie de focos (sube por el testero cerrado y entra por una manga de lona con
  cordón); protector de cable de dos canales en el paso del testero; varilla de tierra con conector de bellota y cable verde.
- **Vientos en el paso** → banderolas de cinta naranja en todos los vientos de la tienda y de la red (a ~0,55 m del piso). Con
  el verificador se comprobó que ningún viento cruza el paso de la rampa al testero norte (las 4-5 "cuerdas" eran perspectiva).
- **Aislante interior que parecía hojas sueltas** → manta continua de la cabeza del concreto al alero, apretada en cada larguero
  con su comba entre ellos y traslapes verticales cada 1,22 m, cortada alrededor de los vanos.
- Se queda como está, con su razón: rampa de 14 % (los fabricantes de rampas de andén trabajan entre 10 y 15 %; el 1:12 de
  IBC/ADA es para rampas de ruta accesible, y el personal ahora tiene la escalera) — fuente: Copperloy, "Dock to ground ramps";
  armas montadas en la jaula (mortero en bípode, ametralladora en trípode) como exhibición del armero; bajadas del fondo
  descargando en el callejón trasero sobre salpicaderos (hay grava drenante).
- Verificador de coherencia (`coh/coherence.py`) después de los cambios: 389 piezas, 10 parejas que se tocan, todas contactos
  de diseño (lazos y pasadores de las Jersey conectadas, fusiles en armeros, clavija dentro del conector, cable por la manga de
  lona, esquinas de muros T con la malla); zonas libres nuevas (carril de revisión, pasos del serpentín, pie de la escalera,
  paso rampa → tienda, frente y espalda de cada cortina) sin nada adentro.

## Pipeline · el depurador de coplanares destruía los relieves finos (2026-11-19)
En el recorrido de auditoría después de las correcciones del revisor, el STOP de la pluma, el SUPPLY del mostrador, la placa
de triplay del HESCO y las etiquetas de las cajas se veían rotos. Renderizadas solas las piezas salían limpias: el defecto
estaba en `coplanar.dedupe` (ronda 3 del pipeline, corre en cada horneado). Para cada par de caras paralelas a menos de 1,2 mm
actuaba siempre sobre la **menor**, aunque fuera la de **delante**: una letra de 0,8 mm sobre su placa es la menor, la placa la
"cubre" y la letra se borraba (o se hundía 3 mm). En la pluma: 395 → 141 caras frontales de letra.
- Corrección: si la separación es > 0,25 mm (relieve, no coplanar) solo se toca la cara de atrás y solo si es la menor; los
  coplanares reales (≤ 0,25 mm) siguen igual. Prueba unitaria de 6 casos (coplanar, 0,1 mm detrás, 0,8 mm delante/detrás,
  solape parcial coplanar y en relieve) correcta.
- MIL_1: antes borraba 22 434 caras y hundía 5 909; ahora 6 549 y 1 631 (~20 200 caras de relieve conservadas). MIL_2: de
  5 633 / 3 642 a 862 / 1 447 (~7 000). STOP, SUPPLY, placa del HESCO, etiquetas AMMO/SUPPLY/LOT/NET WT y marcos de señalética
  ya se leen en las vistas.
- El defecto afecta a **todos** los modelos horneados desde la ronda 3: la medición viejo-vs-nuevo dio 75 caras en CAB_1 y 83
  en CAB_2 (coincide exacto con el registro de su horneado); HOS_1, COM_1 y GRA_1 llevan texto 3D (clínica, telecom, granja).
  Se rehornean los 11 restantes con el depurador corregido.

## MIL_1 · liner con esquinas limpias (2026-11-19)
En las esquinas interiores las dos mantas abombadas (2,5 cm entre largueros) se cruzaban en zigzag. El abombado se apaga en
los últimos 0,6 m de cada muro (engrapada a la columna de esquina) y las dos mantas se encuentran en una arista recta;
muestreo horizontal a 0,3 m.

Cifras finales del kit UE5 (triángulos por parte):
- MIL_1_almacen: Estructura 166 010 · Detalle 1 962 145 · Mobiliario 2 972 157 · Perímetro 3 241 247 · Carga 2 836 496 ·
  Malla 3 349 518 · Vidrio 22 608 · Colisión 73 538.
- MIL_2_avanzada: Detalle 1 130 036 · Mobiliario 1 739 503 · Perímetro 788 772 · Carga 1 127 859 · Vidrio 28 584 · Colisión 390.

## Kit completo rehorneado con el depurador corregido (2026-11-19)
Los 11 modelos restantes se rehornearon y exportaron (todos `OK`, sin observaciones del validador). Depurador viejo → nuevo
(caras borradas, m² borrados, caras hundidas); la diferencia son relieves que antes se perdían:
| Modelo | Viejo | Nuevo |
|---|---|---|
| HOS_1_pueblo | 13 543 · 70,8 m² · 978 | 12 094 · 32,9 m² · 744 (≈ 38 m² de relieves: zoclos, placas, letreros) |
| COM_1_antena | 2 266 · 3,6 m² · 541 | 677 · 1,5 m² · 222 (p. ej. la cara blanca del NO TRESPASSING de la malla) |
| GRA_1_tienda | 1 534 · 13,1 m² · 1 087 | 762 · 12,0 m² · 932 |
| MUE_1_carga | 416 · 8,9 m² · 614 | 378 · 8,9 m² · 511 |
| APT_A_5p | 253 · 2,8 m² · 278 | 88 · 2,8 m² · 138 |
| APT_B_4p | 201 · 0,5 m² · 254 | 64 · 0,4 m² · 115 |
| APT_C_3p | 562 · 1,9 m² · 231 | 285 · 1,6 m² · 120 |
| APT_D_4p | 502 · 1,4 m² · 454 | 175 · 0,9 m² · 292 |
| CAB_1_tablones | 95 · 0,28 m² · 171 | 58 · 0,21 m² · 133 |
| CAB_2_pilotes | 67 · 0,19 m² · 107 | 31 · 0,09 m² · 60 |
| CAB_3_ladrillo | 257 · 0,19 m² · 112 | 92 · 0,10 m² · 99 |
- Las cabañas no horneaban desde el 12-11 (`KeyError: 'xs'`: los límites del panel de grafiti se calculaban aunque el modelo no
  llevara panel); corregido en `bake_apt.py`.
- Vistas UE5 de los 11 regeneradas y comparadas contra las anteriores (diferencia media < 1 % de píxeles en casi todas; las
  mayores son relieves recuperados). La vista exterior del hospital que estaba en el repo era la primera texturizada (antes de
  "pintura mantenida" y "herrería pintada"); el ZIP entregado ya tenía el acabado limpio, solo la imagen estaba vieja.
- ZIP de los 13 modelos y de `comun` regenerados y verificados (`unzip -t`).

## Pasada AAA: seis rondas de corrección (2026-12-16)
Retomada en Claude Duet a partir de la rama `claude/gracious-dirac-5f11li` (commit 4f9b618). Un solo agente a la vez, una
ronda por commit. Cruces medidos con `blender/tools/coherencia.py` (pares de triángulos que se intersecan, por grupo/material).
- **Ronda 1 · escaleras y techos** (fae2cdf): peldaños de madera de dos tablones 2x6 boleados sobre listón 2x3 (zanca cerrada) o
  sobre dientes (zanca cortada), con clavos; los peldaños rotos quedan apoyados. Lámina a 52 mm sobre correas a 48 mm: cruces
  lámina~correa y cable~lámina en 0. CAB_1 Roof~Roof 67 485 → 16 734 pares y CAB_2 41 786 → 7 960 (lo que queda: tornillos y
  clavos de diseño). Por debajo: perfil de zanca cortada sin veta, dados de concreto como cajas boleadas, lámina 1,7–2,5 mm
  sobre la correa.
- **Ronda 2 · vanos de cabañas** (52ce4e0): el cruce mortero~madera no se reproduce en CAB_1/CAB_2; en CAB_3 los 720 pares son
  la banda de relleno de diseño. Vidrios rotos sobre el alféizar: `window(glass_rest="frame")`, 133 de 134 asentados. Por
  debajo: el relleno de mortero de CAB_3 no sigue el desplome del marco (≤ 1 mm).
- **Ronda 3 · cabañas** (b8a9c2f): sillares rústicos y losa con cimbra (CAB_3); estufa de placa con hogar refractario, parrilla,
  ceniza y leños; fendas en pilotes 8x8; cisterna con abolladuras y escurrimientos; leña con anillos y cortes; dedal de barro con
  anillo de mortero; brochal de chimenea; tapajuntas escalonado con contratapajuntas; montantes del hastial de CAB_3 asentados.
  Por debajo: la pila de leña queda medio enterrada en el terreno (ya existía), sillares facetados a < 1 m sin marcas de cincel,
  refractario sin grietas, cisterna sin cordones de soldadura.
- **Ronda 4 · instalaciones** (2a74cc8, `kit/services.py`): reconstruidos el aire de ventana (persianas estampadas, fuelles de
  10 pliegues con canal U), el aire de caja vieja, el haz de cables (garganta de aisladores, bucle de goteo, mufa; cable~cable
  0), la antena de TV (dipolo plegado continuo, balún, abrazadera en U), el plato satelital (montaje AZ/EL, nervaduras que ya
  no asoman), el letrero roto (marco a inglete con remaches, borde rasgado ondulado) y las lámparas de muro y de brazo. Vidrio
  estrellado del medidor abandonado: 0 cruces en 120 semillas. Por debajo: en abandono el medidor pierde siempre la tapa del
  frente; los reflectores de la antena caen hasta 28°.
- **Ronda 5 · telecom** (9029dc5): placas y cartelas de la torre con esquinas de 3 mm y canto de 1,6 mm; puerto interior con
  21 botas en las mismas posiciones que el exterior; cables~charola 1 694 → 0; conduit y aire de la caseta en coordenadas del
  muro y en servicio (conduit~cordón 336 → 0, aire~muro 336 → 0); tornillos M5 en tapas del panel, línea de partición y
  válvula de igualación en AAU y RRU. No se modelaron las traseras de los racks: ninguna vista las muestra. Por debajo: el
  frente del AAU es un radomo liso; quiebre en S de la manguera de condensado.
- **Ronda 6 · departamentos**: aires~ventanas tapiadas en APT_A 568 → 0 (`ac_place(obst=)`); canalón~teja en A 839 → 0 y en B
  2 981 → 0 (`GUTTER_DROP` 9,5 cm); bajante de C~ventana 836 → 0 (salidas a las columnas de esquina); balcón de D: postigos~
  barandal 2 306 → 0, parabólica movida al machón; buhardilla~techo de D 2 631 → 0 (`carve_box`, `carve_plane`); focos a
  < 0,8 m de un muro 10 → 0; prueba exacta de la huella de la hoja de papel; astillas de silla como fibras; base de escombro
  lobulada; chimenea de C con dos hiladas voladas, sombrero con gotero y chaflán de mortero; pretiles del pórtico de B con
  albardilla y gotero. El pasto y la arena de Skirt no se exportan al kit UE5 (`SKIRT_TERRAIN = False` con `--ue`). Por
  debajo: un viento de la antena de TV de D se mete en la teja (314 pares, ya existía); rendija de hasta ~10 cm en los valles
  de la limahoya de la buhardilla, sin tapajuntas; las ventanas angostas junto a los balcones de D quedan casi siempre
  tapiadas; el grupo Interior de APT_B/C/D cambia entre corridas (armado no determinista, ya existía).
- Todos los modelos afectados arman y ningún grupo pasa de 3,3 M, salvo MIL_1 Malla (3 350 472), que ya era así.

## Rehorneado UE5 tras la pasada AAA (2026-12-16)
Los 13 modelos se volvieron a hornear y exportar al kit de UE5 con `scripts/cadena_ue5.sh` (bake_apt.py --ue y export_ue5.py), con el código de las seis rondas. Resultado: 13 de 13 KIT_OK. Triángulos por grupo en `kit_ue5/manifiesto.json`; los totales subieron por las rondas (por ejemplo APT_A Estructura 2,031,432 y Detalle 2,571,584; MIL_1 Perimetro 3,241,247 y Malla 3,349,518).

| Modelo | Horneado (s) | Coplanares borradas | m² | Hundidas |
|---|---|---|---|---|
| CAB_1_tablones | 754 | 679 | 0.062 | 188 |
| CAB_2_pilotes | 378 | 20 | 0.029 | 82 |
| CAB_3_ladrillo | 508 | 115 | 0.017 | 93 |
| APT_A_5p | 1695 | 1287 | 16.703 | 1301 |
| APT_B_4p | 1546 | 1548 | 15.659 | 1219 |
| APT_C_3p | 1090 | 1135 | 9.245 | 1019 |
| APT_D_4p | 1362 | 1511 | 19.315 | 1419 |
| COM_1_antena | 1281 | 1977 | 1.613 | 243 |
| GRA_1_tienda | 1132 | 509 | 10.824 | 778 |
| HOS_1_pueblo | 1083 | 7746 | 37.990 | 1386 |
| MUE_1_carga | 1171 | 1277 | 37.492 | 770 |
| MIL_1_almacen | 2693 | 7178 | 2.180 | 1622 |
| MIL_2_avanzada | 480 | 951 | 0.493 | 1447 |

Notas honestas:
- MUE_1_carga se quedó sin memoria en el primer intento (15 GB de RAM); con 16 GB de swap horneó bien en el segundo. Para repetirlo en una máquina igual hace falta swap.
- La limpieza de coplanares borra bastante más área que en la tabla del 2026-11-19 (aquella era del horneado sin --ue). Pendiente que la revisión independiente confirme en las vistas que no faltan caras visibles en APT_A a D, HOS_1 y MUE_1.
- APT_A_5p_ue.blend (113 MB) y COM_1_antena_ue.blend (106 MB) pasan del límite de 100 MB de GitHub: dejan de versionarse, igual que los MIL_*_ue.blend, y se regeneran con `scripts/cadena_ue5.sh`.
- Los .blend y .glb de lookdev (sin --ue) y `render_final` no se rehornearon en esta pasada.

## Caras invertidas, código congelado y entrega final (2026-12-17 y 18)
La revisión independiente del 17-dic encontró caras al revés después del rehorneado (APT_A a D, HOS_1, GRA_1, MUE_1 y, menos,
MIL_1, MIL_2, COM_1, CAB_3, CAB_1). Causas y arreglos, un commit cada uno:
- **e1eaeba**: `MB.finish` corría `recalc_face_normals` sobre la malla entera y volteaba al azar piezas abiertas. Nuevo
  `kit/orient.py` orienta cada isla cerrada por su volumen con signo; las abiertas conservan el sentido del constructor.
  `wall_with_openings` con tapas, mochetas, dintel, alféizar y jambas en el sentido correcto. `bake_apt.py` y `export_ue5.py`
  cuentan islas cerradas al revés por grupo y la exportación no da OK si hay alguna.
- **6221ff6**: piezas delgadas en coplanares, chaflanes y cartelas de COM_1, frente de la buhardilla de APT_D, mortero de
  cumbrera, folíolos de la palmera de HOS_1 en doble cara, guardamanos M-LOK.
- **f15170e** y **3148e1a**: la limpieza de coplanares hundía 3 mm caras de láminas más delgadas y las atravesaba (el rayo que
  mide el grosor chocaba con la propia cara); el faldón abollado de la caja de la cortina se triangulaba distinto por delante y
  por detrás y las dos caras se cruzaban.
- **dd6b55f**: `cull_faces` dejaba abiertos los cordones de mortero de las limatesas en la esquina arrancada de APT_B y en el
  casetón de APT_A/C; ahora los tapa.
- **3ce4b51**: las duelas abolladas de la cortina enrollable se triangulan con la misma diagonal en las dos caras (en MUE_1 se
  veía el revés de una duela desde la nave). Afecta APT_A a D, HOS_1 y MUE_1.

**Código congelado en 3ce4b51** (Héctor, 17-dic 19:18 UTC: "Congela y entrega"): desde ahí no se corrigió nada; lo que se
encontró después solo se anota aquí. Rehorneado final con `scripts/cadena_ue5.sh`, un modelo a la vez:
- 12 modelos rehorneados y exportados, 12 KIT_OK: 11 con 3ce4b51 y GRA_1 con dd6b55f (ver abajo). CAB_2_pilotes no se rehorneó: su kit es del 17-dic 04:43 (e1eaeba)
  y los arreglos posteriores no cambian sus caras (no tiene cortina y la prueba de coplanares dio 0 caras distintas). GRA_1 empezó a hornear a las 18:34 con dd6b55f y el cambio de 3ce4b51 (19:09) no toca ninguna de
  sus caras (solo cortinas enrollables, que GRA_1 no tiene).
- **0 islas cerradas al revés** en todos los grupos de los 13 modelos (conteo de `export_ue5.py`).
- MUE_1 se quedó sin memoria una vez (BAKE_FAIL) mientras corría al mismo tiempo el render de revisión de MIL_1 (10,4 GB);
  se volvió a hornear al final de la cola con el mismo código y salió bien. El entorno se reinició a mitad del horneado de
  APT_B; se relanzó la cadena con el mismo código. Para no repetirlo: no correr renders de revisión pesados junto a un
  horneado, y activar el swap de 16 GB.
- Revisión de cada modelo con magenta (caras traseras pintadas de magenta) en sus vistas de revisión y en 12 vistas en
  anillo; cada mancha mayor a 0,001 % se sondeó con rayo desde la cámara (dot > 0: cara al revés; dot < 0: luz sobre cara al
  derecho).

### Defectos que quedan (no se corrigen por el congelamiento)
Se ven a simple vista:
- **MIL_1_almacen · remate del alero trasero**: tiras planas de una cara (pintura beige, grupo Detalle) a lo largo de los
  30,3 m del lado de atrás (x −20,15 a 10,15 m, y 18,14–18,31 m, z 7,0–7,2 m) miran hacia adentro. Anillo 180° 1,524 %,
  225° 0,452 %, alto 135° 0,191 %, alto 225° 0,184 %. En UE5 el borde del techo trasero probablemente se verá abierto desde
  afuera.
- **MIL_2_avanzada · dos ventanas de malla de la carpa**: paneles planos (BLK_cable, 108 caras, 0,92 × 0,57 m, x ±0,75 a
  ±1,67 m, y 3,03 m, z 1,04–1,61 m) en la pared trasera, de dos capas, miran hacia afuera. Dentro 0,591 %, frente 0,213 %,
  anillo 180° 0,193 %. En UE5 probablemente se verán como huecos sin malla desde adentro y desde atrás.
- **CAB_3_ladrillo · paredes interiores de tabla**: se ven con una cuadrícula de líneas oscuras. No es de caras: el atlas
  horneado de `walls_main` (2048) quedó partido en muchas islas UV pequeñas y el fondo negro del atlas se cuela en los bordes.
  Ya estaba en d845b3f; en 4f9b618 (19-nov) se veía bien. Arreglo pendiente: desdoblado UV o margen del horneado, y
  rehornear solo CAB_3.

Menores (casi no se notan):
- GRA_1_tienda: casquillos de plástico abiertos de las lámparas colgantes y un foco de vidrio abierto, al revés (granero
  0,047 %, patio 0,001 %).
- COM_1_antena: dos placas planas de lámina galvanizada de una cara junto al portón (29 × 47 y 27 × 35 cm, 1,2–1,7 m de
  alto), vistas por detrás desde fuera de la malla (anillo 45° 0,037 %, 90° 0,030 %).
- MIL_2_avanzada: abrazaderas pequeñas de aluminio del armazón de la carpa (unos 3 cm), al revés.
- MIL_1_almacen: dos sacos de arena junto al acceso (10 a 30 cm), al revés (acceso 0,003 %).
- CAB_1_tablones: una pieza de lámina oxidada junto al tubo de la estufa sobre el techo y una tablita de 22 × 2 cm junto al
  alero, al revés (alto 0,004 %, anillo 90° 0,005 %).
- APT_A_5p: astilla de madera de 3 × 16 cm en el hueco de daño del techo, al revés (alto 0,001 %).
- APT_C_3p: astilla de madera de dos caras en el daño del techo, al revés (alto 0,002 %).
Limpios (0,000 % o solo luz): APT_B_4p, APT_D_4p, HOS_1_pueblo, CAB_2_pilotes, CAB_3_ladrillo (en caras), MUE_1_carga (la duela de la cortina ya no se ve al revés desde la nave).

### Triángulos por modelo en el kit UE5 (de `kit_ue5/manifiesto.json`, sin la malla de colisión)
| Modelo | Triángulos (sin colisión) | Grupos |
|---|---|---|
| APT_A_5p | 5 336 757 | Estructura 2 151 254, Detalle 2 571 620, Escombro 547 548, Vidrio 66 335 |
| APT_B_4p | 4 191 729 | Estructura 1 566 335, Detalle 2 402 347, Escombro 176 010, Vidrio 47 037 |
| APT_C_3p | 3 259 169 | Estructura 1 349 742, Detalle 1 539 021, Escombro 325 838, Vidrio 44 568 |
| APT_D_4p | 3 811 300 | Estructura 1 857 054, Detalle 1 745 216, Escombro 153 230, Vidrio 55 800 |
| CAB_1_tablones | 2 218 700 | Estructura 1 243 872, Detalle 971 736, Vidrio 3 092 |
| CAB_2_pilotes | 990 512 | Estructura 646 274, Detalle 342 010, Vidrio 2 228 |
| CAB_3_ladrillo | 1 758 516 | Estructura 1 424 234, Detalle 329 438, Vidrio 4 844 |
| MUE_1_carga | 3 636 756 | Estructura 796 616, Detalle 2 807 202, Escombro 21 862, Vidrio 11 076 |
| HOS_1_pueblo | 3 288 511 | Estructura 32 268, Detalle 1 124 432, Mobiliario 2 104 745, Vidrio 27 066 |
| GRA_1_tienda | 3 341 802 | Estructura 307 268, Detalle 283 382, Mobiliario 2 171 136, Malla 529 666, Vidrio 50 350 |
| COM_1_antena | 6 100 057 | Estructura 472, Detalle 1 953 392, Mobiliario 689 444, Perimetro 1 717 415, Malla 1 732 486, Vidrio 6 848 |
| MIL_1_almacen | 14 550 518 | Estructura 166 402, Detalle 1 963 061, Mobiliario 2 972 017, Perimetro 3 241 482, Carga 2 835 430, Malla 3 349 518, Vidrio 22 608 |
| MIL_2_avanzada | 4 815 014 | Detalle 1 130 102, Mobiliario 1 739 864, Perimetro 788 775, Carga 1 127 689, Vidrio 28 584 |

Notas honestas:
- MIL_1 Malla pasa de 3,3 M triángulos en un grupo (3 349 518), igual que antes.
- Los .blend sin `_ue` (lookdev) son del 19-nov y no se regeneraron; la entrega final usa solo los `<ID>_ue.blend`.
- APT_A, COM_1, MIL_1 y MIL_2 `_ue.blend` pasan de 100 MB y no están en la rama; van en los ZIP de la entrega final.
- Entrega final en la carpeta del proyecto de Claude Duet: `black-isle-modelos/final/` (6 ZIP de menos de 480 MB, porque la
  carpeta no acepta archivos de más de ~500 MiB: kit UE5 en tres partes y los 13 `_ue.blend` en tres) y `black-isle-vistas/` (vistas y una hoja por modelo).

## Serie nueva: asentamientos de saqueadores (orden del usuario, 2026-12-23)
Los 13 modelos anteriores quedan cerrados: no se tocan. La serie nueva son construcciones grandes, abandonadas y
acondicionadas por bandas de saqueadores (armas, casilleros de munición, provisiones, dormitorios), con interior completo.
Un edificio a la vez. Orden: (1) escuela, (2) parque o campamento al aire libre, (3) edificio de departamentos derrumbado y
abierto donde solo sirven las escaleras; después, los que pida el usuario.

## ESC_1_escuela (escuela tomada por saqueadores) · referencias (2026-12-23)
Generado con `nano_banana_2_1` a 1k: 12 imágenes, 0 rechazos, **18 créditos** (saldo 601,79 -> 583,79). Ancla de estilo de la
primera vista: APT_B hero (media ed7e8cdc) y `ref_grafiti_planta_baja_1`; las otras 11 usan ESC_1 hero como referencia.
Revisadas con mis ojos; en `refs_higgsfield/ESC_1_escuela/`:
| Vista | job | Qué fija |
|---|---|---|
| hero | 55a5a106 | dos pisos, marco de concreto aparente, aplanado crema con guardapolvo rojo ladrillo, ventanales de herrería, pórtico, PUBLIC SCHOOL en el pretil, esquina derecha colapsada, vigía de andamio y costales en la azotea, generador, tambos |
| frente | 5fb789d3 | ritmo de ventanas, entrada estrechada con costales, pupitres y lámina, ventanas de planta baja tapiadas |
| aérea | ddd6bf4e | planta en U con patio, galerías en los dos pisos, 2 escaleras de concreto, gimnasio de lámina al fondo, tinacos, paneles solares, mástil de radio, cerca de lámina y llantas |
| patio | dcaecad6 | corazón del campamento: tiendas remendadas, fogata, bancas, banco de trabajo, tendederos, puesto de costales arriba |
| pasillo | f0aa2242 | casilleros con munición y latas, barricada a media altura, terrazo, alarma de latas, tablero de corcho |
| dormitorio | f66805fa | aula con literas, catres, tarimas, tendedero, pizarrón con marcas, guardapolvo turquesa interior |
| armería | d74d2c43 | jaula de malla con candado, armeros, casilleros abiertos con latas de munición, tablero con chalecos, banco con prensa |
| comedor | 31e966d2 | barra de azulejo con cortina, estufa de tambo con tiro, mesas de puerta sobre tambos, costales, báscula, congelador |
| gimnasio | 570a0baf | marcos de acero, duela, gradas, escenario del jefe, tiendas, mirador de andamio, mesa de planeación, puesto de costales |
| mando | 1d12fdc2 | dirección con lambrín, radios y baterías, mapa, archiveros, caja fuerte, sofá, armero |
| derrumbe | 4ce6b429 | aula abierta con hueco en la losa, rampa de escombro, tablón, escalera de cuerda, red y nido de tirador |
| materiales | d4e32715 | aplanado, herrería, terrazo, casillero, pupitre, duela, canto de losa roto, ventana tapiada |
- **No se copia de las imágenes:** los tags ilegibles (se usa la biblioteca de grafiti existente); el techo de lámina con
  armadura de `derrumbe` (el edificio lleva losa plana, como en las demás); el mapa de `mando`, que parece una costa real (irá
  uno ficticio); los textos sin sentido del pizarrón.
- **Planta propuesta** (`ESC_1_planta_propuesta.png`): 45,4 × 56,9 m, dos pisos, ~2 800 m² techados más un patio de
  24 × 26 m. Medidas de la SEP: módulo de 3,24 m por 8,00 m de fondo, salón de 9,72 × 8,00 m, pasillo volado de 2,25 m como
  mínimo (aquí 2,50 m)
  ([Criterios normativos de secundaria](https://www.gob.mx/cms/uploads/attachment/file/118773/Criterios_Arquitecto_nicos_Secundaria_1_LR.pdf)).

## ESC_1_escuela · modelado, segunda pasada y kit (2026-12-23)
Aprobado por el usuario: "Sí, empieza a modelar la escuela con esa planta". Hecho por un solo agente, sin paralelos (R-AGENTES).
Código: `esc_builder.py` (estructura), `esc_dress.py` (cuartos), `esc_exterior.py` (fachada, derrumbe, azotea, cerca), `esc_basura.py` (segunda
pasada: vidrio, hojarasca, aplanado caído), `esc_graffiti.py` (calcas), `bake_esc.py` (horneado y exportación) y las piezas nuevas de
`kit/escuela*.py`. Los módulos compartidos de los 13 modelos cerrados no se modificaron.

**Medidas verificadas contra fuentes** (la pieza usa la medida citada):
| Pieza | Medida | Fuente |
|---|---|---|
| Módulo de salón | 3,24 × 8,00 m; salón 9,72 × 8,00 m | [SEP, criterios de secundaria](https://www.gob.mx/cms/uploads/attachment/file/118773/Criterios_Arquitecto_nicos_Secundaria_1_LR.pdf) |
| Casillero de dos niveles | 12 × 12 × 60 in más patas de 6 in | [Global Industrial](https://www.globalindustrial.com/p/standard-2-tier-locker-12w-x-12d-x-66h-1-wide-steel-gray-assembled) |
| Pupitre y silla (EN 1729, talla 6) | asiento 460 mm, mesa 760 mm | [HSB68, Lincolnshire](https://professionals.lincolnshire.gov.uk/downloads/file/994/hsb68-bs-school-chairs) |
| Litera de campamento | colchón 30 × 75 in, ángulo de acero | [Sportsman's Guide](https://www.sportsmansguide.com/product/index/blantex-camp-bunk-30-x-75-angle-steel-bunk-beds-and-2-guardrails?a=3021295) |
| Catre militar | 77 × 25 × 17 in | [Army Navy Outdoors](https://armynavyoutdoors.com/u-s-made-military-canvas-folding-cot/) |
| Gradas | peralte 8 in, huella 24 in, tablón 10 in, primer asiento 17 in | [BSN Sports](https://www.bsnsports.com/catalogs_bsn/bleachers/files/assets/basic-html/page8.html), [Global Industrial](https://www.globalindustrial.com/p/5-row-gtg-aluminum-bleacher-with-mid-aisle-guard-rail-15-wide-double-footboard) |
| Tablero y aro de básquet | 6 × 3,5 ft; aro de 18 in a 10 ft | [NBA, regla 1](https://official.nba.com/rule-no-1-court-dimensions-equipment) |
| Andamio de albañil | 5 ft × 6 ft 4 in × 7 ft, tubo de 1,69 in | [Designing Buildings](https://www.designingbuildings.co.uk/wiki/Mason_scaffolding), [ficha 448MMA7660PS](https://www.webstaurantstore.com/documents/pdf/448mma7660ps_brochure.pdf) |
| Estufa de tambo | puerta 10 × 11 in, tiro de 6 in | [Tractor Supply](https://www.tractorsupply.com/tsc/product/us-stove-barrel-wood-stove-kit), [Walmart](https://www.walmart.com/ip/32157528) |

**Decisiones técnicas** (distintas de los 13 modelos):
- Muros sin atlas (un atlas daría ~70 px/m en un edificio de 45 × 57 m): texturas repetibles a ~850 px/m y la mugre (salitre al pie, chorreados,
  goteras, tierra) en color por vértice sobre malla teselada a 25 cm.
- Piezas compartidas: cada mueble, arma o costal se exporta una vez y la ficha lista sus posiciones. En Unreal quedan como actores sueltos.
- Grafiti en calcas de malla de la biblioteca existente (R-GRAF). La corona y la estrella de la biblioteca no se usan: se parecen a símbolos de
  pandillas reales (R4).
- Las piezas blandas y repetidas (costales, llantas, tiendas, sofá) se aligeran con *decimate* tras modelarse; en arcilla a 2 m no se nota.

**Pruebas de coherencia** (todas sobre la escena completa):
- Choques entre piezas, muros, columnas y giros de puerta: 0 avisos en 1 965 piezas colocadas.
- Rendijas: 215 600 rayos desde todos los cuartos. Se encontraron y cerraron tres (losa del patio, esquinas del gimnasio y franja sobre el muro del
  gimnasio). Solo sale luz por ventanas, patio, escotilla y derrumbe.
- Apoyo (`tools/apoyos.py`): desde el punto más bajo de cada celda de 3 cm de cada pieza se lanza un rayo hacia abajo; avisa si la pieza flota, se
  hunde en una losa o tiene el centro de masa fuera de sus apoyos. La primera vuelta encontró unas 50 piezas en el aire (de 1 a 30 cm) y varias
  hundidas (tabla de abajo). Los avisos que quedan son piezas recargadas, colgadas o de alambre y dos montones de escombro contra el muro, vistos uno por uno.
- Recorrido (`tools/caminable.py`): vóxeles de 10 cm e inundación desde la calle. La primera vuelta encontró cuatro cuartos encerrados por puertas
  entornadas (armería, taller, aula y celda); se abrieron. Resultado final: 30 de 30 zonas alcanzadas.

**Segunda vuelta de detalle, sobre las 35 vistas con los materiales de Unreal** (lo que se vio mal y cómo quedó):
| Defecto visto | Corrección |
|---|---|
| La veta de la madera cruzaba los postes y las patas (parecían bloques apilados) | `bake_esc.veta()`: UV por tabla. La veta corre a lo largo, cada tabla toma una sola tabla de la textura (sin juntas pintadas a media cara) y arranca en otro punto; testas aparte |
| Todo el maderamen era tabla blanca descarapelada | tres de cada cuatro tablas son madera cruda; una conserva pintura |
| El firme del patio y la azotea llevaba concreto cimbrado y se leía como duela | textura propia `slab_worn` (T28), juntas cada 3,24 m azolvadas de tierra y zacate de junta en piezas sueltas |
| Muñones de columna con punta redonda, tipo bala | `er.stub` nuevo: caras planas, recubrimiento botado, fractura inclinada en lascas con el agregado a la vista |
| Montones de escombro con parches blancos en zigzag | textura propia `debris_fine` (T29); los tabiques sueltos ya no traen juntas de mortero pintadas |
| Muebles de madera recién barnizados | `wood_worn` (T30): barniz perdido, rayones y cercos de vaso |
| Leña blanca | leños con corteza (`bark`, T31), rajados o rollizos, con testa |
| Pupitres de la barricada acomodados y de pie | volcados, de lado y encimados |
| Cerca toda del mismo rojo | seis acabados de lámina mezclados |
| Lámina del puesto de vigía en el aire | largueros clavados a los postes y láminas atornilladas |
| Gabinetes con óxido en cuadros, archiveros y vitrinas impecables | gabinete nuevo (`ep.cabinet`), lámina gastada en archiveros y vitrinas |
| Cilindros de oxígeno medicinal en la cocina | tanques de gas con múltiple y regulador |
| Cenefa de la alfombra en picos | cenefa recta |
| Pasillos y aula saqueada demasiado oscuros | series de focos en los dos pasillos y un foco en el aula |
| El mismo desconchón repetido en cada trabe | trabes y columnas arrancan en un punto distinto de la textura |
| Ametralladora del vestíbulo de cara a la barricada cerrada | nido completo girado hacia la hoja abierta de la reja |
| Estufa de un dormitorio sin chimenea | tiro de 6 in de 4 m colgado de la losa con abrazaderas; las tres estufas llevan placa pasamuro amarrada a la herrería |
| Cenefa de los tapetes rota (la reducción de malla se comía el dibujo) | tapete de telar nuevo con rombos escalonados, fuera de la reducción (`ALIGERA`) |
| Grafitis que asomaban detrás de dos pizarrones | el colocador ahora mide también lo que cuelga pegado al muro |
| Piso y losa del pórtico con el concreto cimbrado | firme gastado, igual que el patio |
| Cosas de las mesas a 11 cm del tablero; quinqués, trastes y baterías en el aire sobre huacales abiertos | lo que se pone encima de algo baja solo hasta tocar (`Zone.caida`); los huacales que sirven de buró van boca abajo |
| Patas del trípode de la ametralladora fuera de la tarima | dos estibas de tarimas a lo largo del arma |
| Fusil del vigía suspendido sobre los sacos | culata en el tablón y guardamanos recargado en el saco |
| Sillas y pupitres volcados, hundidos 12 cm o parados en dos puntos | postura estable calculada sobre la envolvente convexa (`escuela.asienta`); en la barricada, unos encimados patas arriba |
| Cobijas de las camas de tarima atravesando el piso | se acuestan en el piso |
| Antena parabólica de ménsula parada sola en la azotea, con el mástil a través de la losa | montada en el pretil |
| Bolsas de dormir a medio aire en las gradas | cobijas dobladas |
| Al sacar del piso los muebles volcados del aula, cerraban el paso (lo atrapó la prueba de recorrido) | pasillo de 1 m entre las filas |

Texturas nuevas de la serie: T21 a T31 (`tools/texturas_escuela.py`, procedurales sobre las texturas del kit; sin costo de Higgsfield).

**Cifras del horneado final** (`kit_ue5/modelos/ESC_1_escuela`):
| Parte | Triángulos |
|---|---|
| Estructura | 2 900 680 |
| Detalle | 2 593 322 |
| Vidrio | 503 560 |
| Grafiti (96 calcas) | 34 096 |
| Colisión (no se ve) | 189 003 |
| Piezas sueltas | 573 únicas, 1 987 colocadas |
| **Total** | **22 333 599 únicos · 45 124 525 en escena · 965 MiB de GLB** |

ZIP: `BLACKISLE_UE5_base.zip` (nuevo: manifiesto, importador, LEEME y texturas de la serie; se descomprime al final) y `BLACKISLE_UE5_ESC_1_escuela.zip`
más `_parte2` y `_parte3`. El ZIP común y los de los 13 modelos cerrados no se tocaron. Vistas: 35 en `render_qa/ue5/ESC_1_escuela_ue5_*.png`.

**Por debajo del estándar o sin comprobar** (dicho tal cual, R-AAA 6):
- El importador de la escuela (piezas sueltas) solo se revisó por sintaxis y contra los archivos del ZIP: aquí no hay Unreal para correrlo.
- La colisión de los muebles es la malla completa (*Complex as Simple*): correcta, pero cara para consola.
- Los costales, tiendas y sofás van con malla reducida; a menos de 1 m se puede notar en el pliegue de las costuras.
- El fusil del sofá del escenario queda a 1 cm del cojín; dos montones de escombro del derrumbe entran 3 cm en el firme.

## PAR_1_parque (campamento de saqueadores en un parque abandonado) · referencias (2026-12-23)
Segundo asentamiento de la serie. `nano_banana_2_1` a 1k: 12 imágenes, 0 rechazos, 1,5 créditos cada una (**18**; saldo 583,79 -> 565,79).
Ancla de la primera vista: ESC_1 hero (55a5a106) y `ref_grafiti_planta_baja_1`; las otras 11 usan PAR_1 hero. En
`refs_higgsfield/PAR_1_parque/`, revisadas una por una:
| Vista | job | Qué fija |
|---|---|---|
| hero | bc7468ff | arco CITY PARK entre pilares de ladrillo, barda con reja, fuente, quiosco, edificio con portal, concha, cancha, juegos |
| aérea | fc7fdd07 | distribución general, tinacos y paneles solares en la azotea, refuerzo de la barda con lámina, tarimas y llantas |
| fogata | b531d793 | fogata dentro de la fuente seca, trípode, bancas, leña bajo lona, tendedero |
| quiosco | a2180ca9 | puesto de mando: costales, lonas, mesa de puerta sobre tambos, radios con baterías, armero, cercha radial con anillo |
| portal | 3929abb6 | portal de columnas, cortina metálica a medio subir, barra de azulejo, varilla expuesta en la losa, catres, botas |
| cocina | 8a2bd1a5 | barra, estufa de tambo con tiro, anaqueles, congelador, piso de damero |
| dormitorio | 16f63168 | catres, cama de hospital, cortina de parches, estufa, mesa de curación |
| concha | f035386a | escenario del jefe, toldo de parches, gradas curvas, borde roto con varilla |
| cancha | d01c6a9d | dos contenedores con lona, armería, camioneta desvalijada, polipasto, tambos, torre |
| juegos | d0b32157 | domo convertido en refugio, resbaladilla, carrusel, blancos de tiro, llantas enterradas |
| carpa | eeec19a0 | carpa comedor: postes, costuras, parches, mesas sobre caballetes |
| materiales | c677b14a | adoquín hexagonal, base de farol, banca, placa remachada, pilar, borde de fuente, unión soldada, varilla |
- **No se copia de las imágenes:** los tags ilegibles (biblioteca de grafiti existente) y las letras de los contenedores.
- **Planta propuesta** (`PAR_1_planta_propuesta.png`): 72 × 62 m con barda; unos 800 m² techados.
- **Sin terreno propio:** el pavimento de la plaza, la cancha y los pisos sí se modelan (son obra); la arena y el pasto, no.
- **Medidas verificadas:** quiosco según el plano municipal de El Batán, Zapopan (basamento 1,27 m, 8 escalones, barandal 0,94 m,
  postes de 4" y 3,50 m, cornisa a 5,15 m, techo a 6,75 m, linternilla a 7,70 m; el real tiene lados de 2,90 m, unos 7 m de ancho, y aquí
  se amplía a 9 m) ([plano](https://www.zapopan.gob.mx/wp-content/uploads/2025/01/PL-EB-DET-08.pdf)); tablero de 1,80 × 1,05 m a 1,20 m
  de la línea de fondo y aro a 3,05 m ([FIBA 2026](https://assets.fiba.basketball/image/upload/documents-corporate-fiba-official-rules-2026-equipment-v1-0.pdf));
  contenedor de 20 pies de 6,06 × 2,44 × 2,59 m ([Conexwest](https://www.conexwest.com/blog/shipping-container-sizes)); domo comercial de 15 pies de diámetro
  por 8 de alto ([Pacific Domes](https://pacificdomes.com/playground-domes)).
- **Medidas por verificar antes de modelar:** columpios, resbaladilla, carrusel y gradas.

## PAR_1_parque · modelado, segunda pasada y kit (2026-12-23)
Aprobado por el usuario ("Ci" a la pregunta de empezar con esa planta y ese estilo). Un solo proceso, sin agentes en paralelo (R-AGENTES).
Código: `par_builder.py` (estructura y pavimentos), `par_dress.py` (zona por zona), `par_detalle.py` (segunda pasada: instalaciones, grietas, basura),
`par_graffiti.py` (calcas) y las piezas nuevas de `kit/parque*.py`. `bake_esc.py --id PAR_1_parque` hornea y exporta. Los módulos de los modelos
cerrados y de la escuela no se modificaron.

**Medidas verificadas contra fuentes** (además de las del quiosco, tablero, contenedor y domo, citadas arriba):
| Pieza | Medida | Fuente |
|---|---|---|
| Columpio | 8 ft de alto, tubo de 2-3/8 in, dos asientos de banda por claro | [AAA State of Play](https://www.aaastateofplay.com/tripod-swing-8-foot/) |
| Resbaladilla | plataforma a 8 ft, canal de unos 16 ft | [Dunrite](https://www.dunriteplaygrounds.com/store2/38970-D-Series-Freestanding-Stainless-Steel-Slide-4-foot-deck) |
| Volantín | 8 ft, piso a 10–14 in, 4 asideros de 30 in y tubo de 1-5/8 in | [instructivo](https://www.swingsetmall.com/content/manuals/sp-301-143-8-ft-classic-merry-go-round-instructions.pdf) |
| Mesa de día de campo | asiento a 17-3/4 in, cubierta a 30-1/4 in | [Pilot Rock](https://pilotrock.com/picnic-tables/aft-series-traditional-a-frame-picnic-table-using-all-wood/) |
| Banca de parque | 700–830 mm de alto, 1 800 de largo, 580 de fondo | [BiGDUG](https://www.bigdug.co.uk/metal-park-benches-with-solid-wood-slats/v/KKMBSW1_1/) |
| Camioneta de caja corta | batalla de 117,5 in, 79 in de ancho | [It Still Runs](https://itstillruns.com/1985-chevrolet-c20-specifications-7586026.html), [iSeeCars](https://www.iseecars.com/car/1985-gmc-c/k_1500_series-dimensions) |

Sin fuente que las respalde (salen de proporción y experiencia): farol de 3,45 m, adoquín hexagonal de 40 cm, peralte de 45 cm de las gradas curvas (son
asientos, no escalones), radiador, rin y tamaño de los letreros.

**Decisiones técnicas**
- Tiendas (`kit/parque_tienda.py`): la lona cae por simulación propia de tela (longitudes fijas entre cumbrera, estacas y vientos), no por un prisma con ruido. Costuras,
  ojillos, remiendos cosidos, puertas recogidas con cinta, faldón pisado con ladrillos y vientos a blocks. Unos 540 000 triángulos cada una.
- Material nuevo `lona` (T32, `tools/texturas_parque.py`): la T15 que usaba la escuela trae manchas en anillo cada metro y se repetían a la vista en paños grandes.
- La mesa de radio, las barricadas y los parches de azotea del parque son versiones propias en `kit/parque_base.py`: corrigen defectos de las piezas de la escuela sin tocarla.
- Vistas: `preview_ue5.py --solo` aligera las piezas según la distancia a la cámara (malla completa a menos de 9 m). Con las 558 piezas completas no cabía en memoria.
- `tools/rehornea_pieza.py`: vuelve a hornear una pieza suelta con los mismos pasos que el modelo completo y actualiza la ficha. Se usó con los parches de azotea.
- `esc_graffiti.py` reconoce también las barricadas del parque; para la escuela el resultado es el mismo.

**Pruebas** (sobre el modelo armado, después de los últimos cambios)
| Prueba | Resultado |
|---|---|
| Recorrido (cápsula de 28 cm de radio, 1,75 m, escalón de 45 cm) | 19 de 19 zonas, entre 97,5 y 100 % del piso alcanzado; a la azotea, solo por la escalera marina |
| Choques entre piezas | 0 |
| Apoyos | los avisos que quedan son piezas fijas a muro, colgadas o de equilibrio (rejas, tubería, luminarias, cables); revisados |
| Grafiti | 47 de 47 en muros y barda, 13 de 13 en curvas |
| Rendijas de luz en interiores | 0 |

**Defectos encontrados al revisar y corregidos**
| Defecto | Corrección |
|---|---|
| Tiendas como prismas planos, con manchas repetidas y parches pegados | módulo nuevo con caída de tela y textura propia |
| Tablero de corcho de la guardia encima de una ventana | movido al paño libre |
| Cables de batería de la radio con dobleces en ángulo recto y bajada de antena que subía a media nada | cables en curva suelta; la antena va cinchada a la columna |
| Láminas de la barda que se cruzaban en el traslape | montadas a la altura real de la onda |
| Parches de azotea lisos como cartulina; el primer arreglo dejaba manchas en cuadritos | orilla rasgada, chapopote, arrugas, una esquina levantada y desgarres de contorno irregular |
| Tabiques sin recorte en los vanos y esquinas abiertas en la concha | rehechos |
| Paso cerrado en baños y bodega (lo atrapó la prueba de recorrido) | muebles recorridos |

**Cifras del horneado final** (`kit_ue5/modelos/PAR_1_parque`; el primero se repitió después de corregir lo de arriba):
| Parte | Triángulos |
|---|---|
| Estructura | 2 570 279 |
| Detalle | 927 974 |
| Vidrio | 259 714 |
| Pavimento | 251 842 |
| Grafiti | 105 478 |
| Colision | 140 376 |
| Piezas sueltas | 558 únicas, 1 843 colocadas |
| **Total** | **26 654 955 únicos · 47 874 154 en escena · 1148 MiB de GLB** |

ZIP: `BLACKISLE_UE5_PAR_1_parque.zip` más `_parte2`, `_parte3` y `_parte4` (96, 96, 96 y 32 MB) y `BLACKISLE_UE5_base.zip` rehecho (98 MB: manifiesto, importador, LEEME y las 12
texturas de la serie; el siguiente asentamiento con texturas nuevas necesitará una segunda parte de la base). El ZIP común, los de la escuela y los de los 13 modelos no
se tocaron. Se simuló la instalación (descomprimir todo en una carpeta vacía): 628 mallas y 124 texturas, ninguna falta. Vistas: 39 en `render_qa/ue5/PAR_1_parque_ue5_*.png` y la
hoja `PAR_1_parque_hoja.jpg`; todas revisadas.

**Por debajo del estándar o sin comprobar** (dicho tal cual, R-AAA 6):
- No se ha probado dentro de Unreal: aquí no está instalado. El importador se revisó por sintaxis y contra los archivos del ZIP.
- La colisión de los muebles es la malla completa (*Complex as Simple*): correcta, pero cara para consola.
- Las tres trincheras del tiro al blanco y varias de las barricadas repiten módulo: a lo lejos se nota la junta recta entre tramos de costales.
- El óxido del contenedor de armas repite su textura y se nota en los paños largos.
- La vegetación seca y los árboles son malla, sin viento ni niveles de detalle propios.

## DER_1_edificio (edificio de departamentos derrumbado, tomado por saqueadores) · referencias (2026-12-25)
Tercer asentamiento de la serie. El usuario aprobó las referencias ("Si"). `nano_banana_2_1` a 1k, 1,5 créditos cada una. **10 de 12 generadas**
(15 créditos; 5 el 25 de diciembre y 5 el 26). Higgsfield rechazó el resto sin cobrar: "daily generation limit for your grace period". Las
instrucciones de las 2 que faltan están en `refs_higgsfield/DER_1_edificio/pendientes.json`. El saldo ya no era de 565,79: entre el 23 a las 17:49 y las 20:26 UTC hubo
gastos ajenos a este trabajo (figuras y rigging 3D).
Ancla de la primera vista: ESC_1 hero (55a5a106) y `ref_grafiti_planta_baja_1`; las demás usan DER_1 hero. Revisadas una por una:
| Vista | job | Qué fija |
|---|---|---|
| hero | 6e943799 | cinco pisos, mitad izquierda sin fachada con cuartos de colores, torre de escalera rota al frente, mitad derecha con losas vencidas, parapetos de costales y lámina, montacargas de cuerda, vigía y tinacos |
| trasera | c1d7ed91 | fachada de atrás en pie: balcones, herrería, bajantes, aires oxidados, colchones con aspilleras, puerta blindada, ranuras de la torre |
| sala | 4563df99 | departamento abierto: canto de losa con varilla, hueco entre departamentos, estufa con tiro, cortina de parches, parapeto con aspillera |
| armería | 7c75f9dc | jaula de malla, casilleros con latas de munición, tablero de pistolas, armero de madera, tina con cartuchos, ventana tapiada |
| materiales | dd335533 | losa rota con mosaico en sección, columna con estribos, tabique con papel tapiz, escalón de terrazo, azulejo con tubería, puente de tablas, escombro |
| aérea | 52eccbcf | patio cercado con lámina, llantas y autos, dos tiendas, portón; azotea con vigía, huerto en cajones, tendedero, paneles sobre blocks, tinacos, hueco tapado con tablas |
| guardia | c43dd1a0 | vestíbulo con buzones usados para munición, mostrador del portero, teléfono, armero, zigzag de costales, portón de lámina, arranque de escalera y elevador trabado |
| dormitorio | 8f3cc8da | dos departamentos unidos por un hueco con columna y puntal, literas, catres, cama matrimonial, colchón en tarima, cortinas de parches, estufa con tiro por la ventana |
| cocina | 09c36fcc | cocina y comedor bajo trabes, mesa de puertas sobre caballetes, tarja de azulejo, estufa de tambo, anaqueles, parapeto con cortina, plataforma del montacargas |
| derrumbe | 1e442c93 | losas vencidas entre columnas, baño partido con tina, ropero, puente de tablas con cuerda, nido de costales con red en el marco del extremo |
- **Faltan:** escalera y mando. La escalera ya se lee en `hero`, `aérea` y `materiales`; el mando se apoya en los de la escuela y el quiosco.
- **No se copia de las imágenes:** los tags ilegibles (biblioteca de grafiti existente); los letreros de las latas y cajas; los tinacos y la antena sobre la losa
  vencida en `aérea`, que no se sostendrían; el lado del derrumbe en
  `trasera`, que salió sin invertir (visto desde atrás, el derrumbe queda a la izquierda).
- **Planta propuesta** (`DER_1_planta_propuesta.png`): 44 × 16 m, cinco pisos de 2,88 m más azotea; unos 2 400 m² de piso en pie y 480 m² de azotea.
  Una sola escalera sirve, de la planta baja a la azotea, como pidió el usuario; el escombro no da acceso y el elevador está muerto.
- **Medidas:** peralte de 18 cm (16 por piso) y tramos de 1,20 m o más, según el límite de la [NTC 4145 colombiana](https://www.studylib.es/doc/9043199/ntc-4145-compress)
  para escaleras de uso público. El colapso piso sobre piso por punzonamiento de losa plana está documentado en un edificio real de cinco pisos,
  [Harbour Cay, 1981](https://www.engr.psu.edu/ae/thesis/failures/MKP/failures/failures.wikispaces.com/Harbour_Cay_Condominiums.html).
- **Por verificar antes de modelar:** espesor de losa, sección de columna y armado, barandal, elevador, mosaico y tina.
