'use strict';
// Mismo texto que CREDITOS.txt: los autores de los modelos, animaciones, sonidos y música que usa el juego
const CREDITOS = `SALITRE: créditos de modelos, animaciones, sonidos y música

Todo lo marcado CC BY 4.0 se usa bajo https://creativecommons.org/licenses/by/4.0/ y fue modificado para el juego:
se redujo la geometría, se separaron piezas móviles y se ajustaron escala, texturas y color.

ARMAS (CC BY 4.0)
- AKM: "AK-47(Disassembly of weapons)", de skartemka
  https://sketchfab.com/3d-models/ak-47disassembly-of-weapons-a1a1750320864923884608db5dc0ea33
- M4A1: "M4A1 Carbine", de MrM0lten
  https://sketchfab.com/3d-models/m4a1-carbine-9bb8f18ad94d4b468e447a2d43bd08b9
- MP5: "MP5 submachinegun", de Michael Karel
  https://sketchfab.com/3d-models/mp5-submachinegun-2a9ce66fe96643fc8f20927401e5054c
- Uzi: "Uzi", de Kelisei Ventura
  https://sketchfab.com/3d-models/uzi-a6bdc3eced8c4fb990545d5b9b53abab
- Colt 1911: "M1911 pistol", de e.belous
  https://sketchfab.com/3d-models/m1911-pistol-80a0b8a6c4314da4a7b3a7cfe6cec1d4
- Glock 17: "G17 pistol", de MarkkuK
  https://sketchfab.com/3d-models/g17-pistol-374ba78efdef4151acd626fb82f81369
- Revólver: "Revolver - Kaliber .357 Magnum", de the_table
  https://sketchfab.com/3d-models/revolver-kaliber-357-magnum-ced386123bc146588e6e1a138fb12384
- Remington 870: "Remington 870 (PBR|GR)", de tris.blend
  https://sketchfab.com/3d-models/remington-870-pbrgr-26e37df4c38c4e8a9da8adeb4b66bff6
- Winchester 1894: "Winchester Rifle", de Stephan Bdn
  https://sketchfab.com/3d-models/winchester-rifle-a847494d6f1847339a13ad56fba67328
- Rifle de cerrojo: "USMC M40A5 Sniper", de Urpo
  https://sketchfab.com/3d-models/usmc-m40a5-sniper-f724d89f40db46b0afce2b57ac6d4823
- Barrett: "M107 Sniper Rifle", de zacharykozak
  https://sketchfab.com/3d-models/m107-sniper-rifle-63a2768a60954e3990658da4e2683f71
- M60: "M60", de studio lab
  https://sketchfab.com/3d-models/m60-b0bcc1b6363744d096b1b51c619d79d5
- Granada: "m67 frag grenade/m67 осколочная граната", de mypPi
  https://sketchfab.com/3d-models/m67-frag-grenadem67-256b80fab7204f35a9284c5f5ee93dad
- Molotov: "Molotov Cocktail", de godlike
  https://sketchfab.com/3d-models/molotov-cocktail-d78c0bfaf7e2448cbd98a485ab079ad2
- Mira de punto rojo: "FPS Red Dot Sight (Game Model)", de makivic
  https://sketchfab.com/3d-models/0cf999d9363940c2b149dcd80c448554

BRAZOS EN PRIMERA PERSONA (CC BY 4.0)
- "First Person arms", de DJMaesen
  https://sketchfab.com/3d-models/first-person-arms-e3c42c05b22944e5839deb8e003f0987

EMPUÑADURAS, RECARGAS Y MOVIMIENTOS DE ARMAS Y MANOS adaptados de estas animaciones (CC BY 4.0)
- "fps AK animated", de DJMaesen
  https://sketchfab.com/3d-models/fps-ak-animated-b0b1bae40337449189483f6187cf7af7
- "fps animated carbine", de DJMaesen
  https://sketchfab.com/3d-models/fps-animated-carbine-62977bb4c53047a185b9f3a0cdf56b87
- "fps animated smg", de DJMaesen
  https://sketchfab.com/3d-models/fps-animated-smg-ea3dad7478624495a5a46f40127b0579
- "fps smg9 animated", de DJMaesen
  https://sketchfab.com/3d-models/fps-smg9-animated-e77e2cd81dc048b998fd4652da644eb0
- "fps 50cal", de DJMaesen
  https://sketchfab.com/3d-models/fps-50cal-8f9b2ed393f7445995dbb02ff40d462f
- "fps pistol Animated", de DJMaesen
  https://sketchfab.com/3d-models/fps-pistol-animated-a8cdd6c2e936484aaf67e1786c8320d9
- "revolver animated", de DJMaesen
  https://sketchfab.com/3d-models/revolver-animated-a34b6d0ddc774744bc3567d6afc0878f
- "LMG animated", de DJMaesen
  https://sketchfab.com/3d-models/lmg-animated-50d67a9e586148a49c086fe3127e7abb
- "FPS pistol animations", de Cransh
  https://sketchfab.com/3d-models/fps-pistol-animations-0d7a343dcb6f401197a73c91aee93f6d
- "Animated FPS hands (rifle animation pack)", de Cransh
  https://sketchfab.com/3d-models/animated-fps-hands-rifle-animation-pack-5f2d0ed780a94724b36ab505f7564057
- "FPS Arms remington (shotgun)", de Cransh
  https://sketchfab.com/3d-models/fps-arms-remington-shotgun-e68ef617fe8a48cca8610d016ffd5881
- "shotgun animated", de DJMaesen
  https://sketchfab.com/3d-models/shotgun-animated-226237e0f49c4f69a9fc5a78df6a236c
- "sniper animated", de DJMaesen
  https://sketchfab.com/3d-models/sniper-animated-b48999a250b2433da59f705c371a49b2
- "heavy pistol animated", de DJMaesen
  https://sketchfab.com/3d-models/heavy-pistol-animated-b7c78c533ced40cd986c44594b778ed6
- "knife Animated", de DJMaesen
  https://sketchfab.com/3d-models/knife-animated-f3140db917cc43389c14b5b2536c1dc8
- "crowbar animated", de DJMaesen
  https://sketchfab.com/3d-models/crowbar-animated-3917e9e49645412da2b297950f14aad2

MACHETE, BATE Y BARRETA (CC0, dominio público)
- Machete: Poly Haven
  https://polyhaven.com/a/machete
- Bate: Poly Haven
  https://polyhaven.com/a/baseball_bat
- Barreta: Poly Haven
  https://polyhaven.com/a/crowbar_01

FACHADAS (CC0, dominio público), texturas de Poly Haven
- Estuco blanco: https://polyhaven.com/a/white_stucco_02
- Enjarre de barro: https://polyhaven.com/a/clay_plaster
- Muro pintado: https://polyhaven.com/a/painted_plaster_wall
- Ladrillo pintado: https://polyhaven.com/a/painted_worn_brick
- Ladrillo amarillo: https://polyhaven.com/a/yellow_bricks
- Block: https://polyhaven.com/a/concrete_block_wall
- Cantera: https://polyhaven.com/a/large_sandstone_blocks_01
- Tablón: https://polyhaven.com/a/weathered_plank_siding
- Mosaico de fachada: https://polyhaven.com/a/rectangular_facade_tiles
- Panel de concreto: https://polyhaven.com/a/concrete_panels
- Lámina acanalada: https://polyhaven.com/a/box_profile_metal_sheet
- Teja: https://polyhaven.com/a/grey_roof_tiles
- Loseta: https://polyhaven.com/a/long_white_tiles
Los modelos de los edificios, los rótulos y los murales se hicieron para el juego.
Letras de los rótulos (licencia SIL OFL), de Google Fonts: Alfa Slab One, Anton, Bungee, Lobster, Limelight, Monoton, Pacifico,
Righteous, Rye, Staatliches, Kaushan Script, Poiret One y Sansita.

DISPAROS (CC0, dominio público): grabaciones reales, mezcladas y ajustadas para el juego
- "The Free Firearm Sound Effects Library", de Still North Media
  https://archive.org/details/the-free-firearm-sound-effects-library-by-still-north-media

EXPLOSIONES (CC0, dominio público), de Freesound
- "Grenade Explosion SFX (medium-sized, meaty, realistic)"
  https://freesound.org/s/609587/
- "Explosion 1.wav"
  https://freesound.org/s/165911/
- "Explosion"
  https://freesound.org/s/398283/
- "Explode001"
  https://freesound.org/s/136765/

DISPAROS DE TU ARMA: grabaciones de estudio de los paquetes GDC Game Audio Bundle de Sonniss
(licencia libre de regalías para videojuegos; mezcladas y modificadas para SALITRE)
- Pole Position Production: AKM, HK416, G36C, G3, MP5, Uzi, Mini Uzi, Glock 18, VP70, SIG P229,
  Remington 700, FN FAL, L7A2, Barrett M98B, S&W M29, SPAS-12, K98k y Springfield 1903
- Audiobeast, The London Warehouse Firearms Library: Colt M1911, HK416 y Browning M2
- Dramatic Cat: Saiga-12 y SVD Dragunov
- Super Thump: Luger y M3 Grease Gun
- Watson Wu: AK-47
- FLYSOUND: Mosin-Nagant
- Coll Anderson: M4
- SoundMorph, INTERVENTION: MP5
- TS Sound: escopeta calibre 12
  https://sonniss.com/gameaudiogdc

SANGRE, HUESO Y CARNE: grabaciones de estudio de los paquetes GDC Game Audio Bundle de Sonniss
(licencia libre de regalías para videojuegos; mezcladas y modificadas para SALITRE)
- Timothy McHugh: Gorification
- PMSFX: Bullet Bys & Impacts, BLOODBATH y Lethal Blow
- SoundMorph: Gore
- Sound Spark LLC: Gore
- SoundBits: Just Gore
- Soundopolis: Gore Toolkit
- Coll Anderson: Gore y Deer
- Mattia Cellotto: The Borax Experiment
- Ancora Audio: VEGECIDE!
- Jeffrey Mengyan: Vegetable Carnage
- Membrans: Bone Crackings Sound Pack 01
- Submerged Tapes: Polystyrene Destruction
- Epic Stock Media: Haunted House and Horror Audio Scare Kit y Tower Defense Game
  https://sonniss.com/gameaudiogdc

ECOS Y DISPAROS LEJANOS (CC0, dominio público), de Freesound
- "Meaty Gunshot", de morganpurkis
  https://freesound.org/s/396316/
- "Single Pistol Gunshot 3.3", de morganpurkis
  https://freesound.org/s/392229/
- "Rifle Gun Shot 01", de LilMati
  https://freesound.org/s/433858/
- "Tank Firing", de qubodup
  https://freesound.org/s/168707/

MÚSICA de Kevin MacLeod (incompetech.com), CC BY 4.0. Se recortó y se ajustó el volumen para el juego.
- Rocola: "Malt Shop Bop", "Sock Hop", "Surf Shimmy", "Bummin on Tremelo", "Nile's Blues", "Dirt Rhodes", "Tango de Manzana", "No Frills Cumbia", "No Frills Salsa", "Deuces"
- Desierto y exploración: "Anamalie", "Southern Gothic", "Double Drift", "Pale Rider"
- Ciudad: "Deadly Roulette", "Just As Soon", "As I Figure"
- Noche: "Night of Chaos", "Martian Cowboy", "Anguish"
- Tensión: "Western Streets", "Smoking Gun"
  Kevin MacLeod (incompetech.com)
  Licensed under Creative Commons: By Attribution 4.0
  http://creativecommons.org/licenses/by/4.0/
- El resto de la música, incluidas las canciones de la radio: generada con ElevenLabs

PERSONAJE DE LOS JUGADORES EN EQUIPO
- Modelo: "wood-male-01", de Microsoft Rocketbox Avatar Library (licencia MIT; modificado para el juego)
  https://github.com/microsoft/Microsoft-Rocketbox
  Gonzalez-Franco et al., 2020, doi:10.3389/frvir.2020.561558
- Movimientos del cuerpo: "Universal Animation Library" 1 y 2, de Quaternius (CC0)
  https://opengameart.org/content/universal-animation-library
  https://opengameart.org/content/universal-animation-library-2
- Caminar y agacharse: "100STYLE", de Ian Mason y colaboradores (CC BY 4.0)
  https://zenodo.org/records/8127870
- Postura con rifle: "Tropic Commando", de caseydedore (CC BY 4.0)
  https://sketchfab.com/3d-models/8c8c16e49e924fa3ad5591d784e3523f

PERSONAJES DE LA SEGUNDA PARTE
- Cuerpos: Female_Adult_01, 05, 08, 13, 14 y 17, Male_Adult_02, 04, 08, 12 y 14, Construction_Male_02, Gardener_Male_01, Military_Female_01,
  Female_Child_01 y 02, Male_Child_01 y 02, de Microsoft Rocketbox Avatar Library (licencia MIT; ropa, piel y pelo modificados para el juego)
  https://github.com/microsoft/Microsoft-Rocketbox
- Movimientos: "Universal Animation Library" 1 y 2, de Quaternius (CC0)
- Voces de los vecinos: diseñadas y generadas con Qwen3-TTS, de Alibaba Cloud (licencia Apache 2.0)
  https://github.com/QwenLM/Qwen3-TTS

HERRAMIENTAS
- Versiones ligeras de coches y personajes a distancia: hechas con meshoptimizer, de Arseny Kapoulkine (licencia MIT)
  https://github.com/zeux/meshoptimizer

LICENCIA MIT (Microsoft Rocketbox)
Copyright (c) 2020 Microsoft
Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.`;
