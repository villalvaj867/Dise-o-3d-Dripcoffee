# Dripcoffee — accesorios de café impresos en 3D

Rol: diseñador 3D de la marca (función del producto, modelo 3D y presentación). Línea de muy alta calidad.

**Lee primero `docs/TRASPASO.md`** (historial, decisiones y perfil de impresión probado) y **`BRAND.md`** (identidad de Dripcoffee: paleta, tipografía, tono, afirmaciones prohibidas).
Para piezas nuevas sigue `.claude/skills/diseno-accesorio-cafe/SKILL.md`.

## Producto vigente
- **Meseta v3** — prensador de filtro para V60 (01/02/03 con una sola pieza). Dos piezas con rosca: cuerpo (tronco de cono, 21 aletas, corona) + pomo. Sin logo, núcleo macizo.
  - G-code de prueba listo, sin imprimir aún: `meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2.gcode` (5 h 05 min, 37,7 g, 230 °C, PEI texturizado — verificado en la cabecera; idéntico al de `...-laminado.3mf`).
  - Mallas en orientación de impresión: `meseta-v3/stl/meseta_v3_{cuerpo,pomo}.stl`, extraídas del 3MF laminado. Verificadas: estancas, 0 aristas no-manifold, 1 cuerpo, 0 mm² de voladizo > 45°, apoyo del cuerpo 1573 mm².
  - Limpieza: 0 cámaras cerradas; quedan 21 fondos de rendija junto al núcleo (r 17–19 mm, ~150 mm³ cada uno), abiertos y enjuagables con chorro, como dice el traspaso.
  - Fotos de producto: `./meseta-v3/render_fotos.sh` → `meseta-v3/render/` (vistas 3/4, frontal, cenital, despiece, versión blanca y ficha 4:5). `ensamble_render.py` monta las piezas en posición de uso (alto 50,8 mm); `ficha_meseta.py` compone la ficha con Montserrat (`marca/fuentes/`).
  - Proyecto 3MF generado: `meseta-v3/Dripcoffee-V60-Meseta-v3-CC2.3mf` (placas 1–3). Lámina de aprobación: `meseta-v3/meseta_v3_lamina_aprobacion.png`.
- **Meseta v3 capa 0,08** (siguiente prueba, laminada, sin imprimir): `meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-CAPA008.gcode` — 434 capas, 6 h 14 min, 37,0 g, 0 soportes, misma posición en cama. Proyecto: `meseta-v3/Dripcoffee-V60-Meseta-v3-CC2-capa008.3mf`, generado con `perfil_capa_fina.py` (en el equipo del usuario: `build_project.py --fina`). Solo cambia capa 0,12→0,08, pieles 9 sup / 7 inf (mismo grosor) y relleno combinado cada 2 capas; el resto, igual que la v3 probada. 0,08 es el mínimo del perfil CC2 0.4.
- **Meseta v3.1 — puntas de aleta redondas** (1.ª impresión fallida por despegue; 2.ª impresión 2026-12-20 completa: mejor, pero sigue la gota con pelillos justo arriba del chaflán de la punta): la v3 a 0,08 salió muy bien, salvo gotas con pelillos en la esquina punta/chaflán de cada aleta (2 esquinas de 90° sobre un voladizo de 45° en las primeras capas). Cambio solo de geometría: la nariz de las 21 aletas es un semicírculo r 1 mm (el radio baja a 0 entre z 30 y 33,6 para no tocar el anillo); perfil 0,08 idéntico.
  - `meseta-v3/redondear_aletas.py` (aplica el cambio a las mallas del proyecto) → `meseta-v3/Dripcoffee-V60-Meseta-v3.1-CC2-capa008.3mf`, `meseta-v3/stl/meseta_v3_1_cuerpo.stl` (estanca, 1 cuerpo, 0 mm² > 45°, apoyo 1564 mm², 0 cámaras cerradas).
  - G-code: `meseta-v3/gcode/Meseta-v3.1-PRUEBA-x1-CC2-CAPA008.gcode` — 434 capas, 6 h 12 min, 36,7 g. Revisión: `hoja_impresion_v3_1_puntas.png` y `detalle_punta_v3_1.png` (`detalle_punta.py`).
  - **Fallo 1.ª impresión (2026-12-19)**: la base del cuerpo (primeros mm: aletas + aro central) se soltó de la cama y el resto salió en el aire (espagueti con forma de cuerpo); el pomo siguió entero. El G-code es igual al de la v3 0,08 que salió bien: mismos ajustes, mismo inicio, misma 1.ª capa, sin retracciones nuevas en las puntas y trayectorias limpias en la nariz redonda. Causa física, no del archivo: lo más probable es adherencia (placa con grasa o restos, filamento húmedo) o un choque con una gota al inicio. Siguiente paso: repetir **el mismo** G-code con placa lavada con jabón, filamento seco y vigilando la 1.ª media hora.
  - Viajes al pomo cruzan siempre la misma aleta (la que mira al pomo): si ahí quedan pelillos, la causa es esa, no la punta.
- **Meseta v3.2 — punta sin chaflán** — **VERSIÓN VALIDADA**: impresa en la plantilla V60 + UFO (2026-12-20), resultado perfecto según el usuario, sin gotas en las puntas: v3 y v3.1 dejan la gota en el mismo sitio, z ≈ 1–2 mm, justo arriba del chaflán de 45° de la nariz; el resto de la punta sale limpio y el G-code ahí es una pared continua sin viajes, retracciones ni costuras. Causa: la nariz crece 0,08 mm/capa en voladizo durante 18 capas junto a la cama caliente (ventilador 40 %, 0 % en capas 1–3), el borde se riza y la boquilla lo arrastra. Cambio solo de geometría: la nariz redonda de la v3.1 baja recta hasta la cama (0 capas en voladizo en la punta; +47 mm³; apoyo 1627 mm²). Efecto en uso: arista superior exterior de la aleta viva, sin bisel; la banda de contacto no cambia.
  - `meseta-v3/punta_sin_chaflan.py` (sobre el 3MF de la v3.1; marco de aleta tomado de la v3) → `meseta-v3/Dripcoffee-V60-Meseta-v3.2-CC2-capa008.3mf`, `meseta-v3/stl/meseta_v3_2_cuerpo.stl` (estanca, 1 cuerpo, 0 mm² > 45°, 0 cámaras cerradas).
  - G-code (placa 2): `meseta-v3/gcode/Meseta-v3.2-PRUEBA-x1-CC2-CAPA008.gcode` — 434 capas, 6 h 12 min, 36,7 g, ajustes idénticos a la v3.1. Revisión: `hoja_impresion_v3_2_sin_chaflan.png`, `detalle_punta_v3_2.png`.
  - Si aún quedara marca: la siguiente palanca es de perfil (más ventilador en las primeras capas o 225 °C), de una en una.
- **Órbita** (`orbita/`) — fidget planetario de bolsillo, bicolor, sin imprimir aún. Ø64 × 17 mm.
  - Negro: anillo (corona interior 40 d., canto acanalado) + sol (tapa Ø42, piñón 16 d., eje Ø12, rosca Ø10). Blanco: 4 planetas (12 d., 3 ventanas) + botón roscado. Evolvente m 1,35, 25°, juego 0,12 por diente (engrane comprobado sin interferencia: holgura 0,11 mm). Se pellizcan tapa y botón y gira el anillo.
  - Modelo paramétrico `orbita/orbita.py` → `orbita/stl/` (piezas en orientación de impresión + ensamble/despiece por color). `orbita/construir.sh` regenera STL, proyectos y G-code; `orbita/render_fotos.sh` las fotos (`render_producto.py --extra pieza.stl:#FFFFFF` para bicolor).
  - Perfil **rápido** (en `construir.sh`): el probado de la Meseta v3 sin tocar temperaturas, anti-hilos, ventilador ni caudal (6 mm³/s); cambia capa 0,20 (pieles 4/3), interior a velocidad/aceleración de fábrica CC2, pared exterior y caras superiores 80 mm/s a 2000 mm/s², 2 paredes, planchado solo en la cara más alta, 1.ª capa 30/50 mm/s → negro 1 h 05 min, 16,4 g; blanco 36 min, 6,5 g (antes 2 h 17 + 1 h 07). Capa 0,24 solo ahorraba 10 min más y deja escalón visible: descartada. `herramientas/proyecto_3mf.py` crea el 3MF desde un STL heredando el perfil probado.
- **Meseta UFO v3.2** (`meseta-ufo/`, impresa en la plantilla 2026-12-20: resultado perfecto; falta probarla en un UFO real) — para el gotero UFO (cono 80°). `meseta-ufo/meseta_ufo.py` la construye desde la malla de la V60 v3.2 (el generador original no está): núcleo r 16,8 y rosca copiados tal cual (mismo pomo, rosca comprobada idéntica), 21 aletas de 2 mm con nariz redonda r 1 y recta desde la cama, tramo vertical z 0–4,5 y borde a 40° (banda Ø72 → Ø36, medidas de §8 del traspaso, sin medir en un UFO real), fondo de rendija a 40° que se cierra 1,5 mm antes del final, chaflán 0,8. Cuerpo Ø72 × 26,75 mm, 35,8 cm³; `stl/meseta_ufo_v3_2_cuerpo.stl` estanca, 1 cuerpo, 0 mm² > 45°, apoyo 1564 mm², 0 cámaras cerradas. Render: `render/` y `lamina_v60_ufo_v3_2.png` (`ensamble_render.py cuerpo.stl prefijo` monta cualquier cuerpo con el pomo).
- **Plantilla V60 + UFO v3.2** (`plantillas/`, impresa 2026-12-20: perfecta; es el archivo de referencia para nuevas tiradas): una placa con cuerpo V60 v3.2 @80,150, cuerpo UFO @163,150 y 2 pomos @225,132 / 225,168, perfil 0,08 de la V60 v3.2 sin cambios (solo color de vista). G-code `plantillas/gcode/Meseta-V60-y-UFO-v3.2-x1-CC2-CAPA008.gcode`: 434 capas, 10 h 51 min, 63,6 g. Proyecto `plantillas/Dripcoffee-Meseta-V60-y-UFO-v3.2-CC2-capa008.3mf`; revisión `hoja_impresion_v60_ufo_v3_2.png`.
- **Producción V60 v3.2 x4** (`produccion/`, laminada, sin imprimir): 4 cuerpos V60 v3.2 @52,82 / 137,82 / 52,170 / 137,170 y 4 pomos @212,62/102/142/182, perfil de la plantilla sin cambios (0 ajustes distintos). G-code `produccion/gcode/Meseta-V60-v3.2-PRODUCCION-x4-CC2-CAPA008.gcode`: 434 capas, 24 h 42 min, 145,3 g. Proyecto `produccion/Dripcoffee-Meseta-V60-v3.2-PRODUCCION-x4-CC2-capa008.3mf`; revisión `hoja_impresion_produccion_x4.png`. Sin UFO hasta probarla en un gotero real.
- **Accesorios de café para HexaOrden** (`hexaorden-cafe/`, propuestas 2026-12-21, sin elegir): panel de pared hexagonal del usuario; guía `hexaorden-cafe/HexaOrden_Guia_Sistema_de_Ganchos_v0.4.pdf`. `conceptos.py` reconstruye panel y anclaje con las medidas de la guía (no está `hexaorden_cad.py` en el repo: el diseño final debe usar `H.anclaje()`/`H.back_plate()` originales y pasar `H.verify()`). Ronda 1 (`conceptos.py`, `propuestas_hexaorden_cafe.png`): A abanico de filtros V60 (1 anclaje central), B aro de gotero en C, C muelle de Mesetas (cunas con el radio real de las aletas), D tubos de dosis. Ronda 2 (`conceptos2.py`, `lamina2.py` → `propuestas_hexaorden_ronda2.png` y `propuestas_hexaorden_ganchos.png`): E/F fundas de balanza mini (100×100×18) y normal (160×130×30), G aro de filtros de cesta, H atril de cucharas de cata, I pinza de bolsa (ranura 2,6 mm), J1 jota, J2 jota doble, J3 clavijas; medidas de atrezo supuestas. Ronda 3 (`conceptos3.py`, `lamina3.py` → `propuestas_hexaorden_ronda3.png`, 2026-12-22): misma forma con lenguaje de detalle común — canto «gota» r 1,6 por Minkowski (redondo arriba, 45° abajo: sin voladizos), línea de sombra entre espalda y cuerpo, estrías verticales solo en zonas de agarre, varillas Ø9→Ø7 con remate en gota y pie plano de 1 mm en la J; paredes mínimas 3,6 mm; espalda de los ganchos ≥ 34 de ancho con R6 para cubrir el mínimo de la guía. Cambios ronda 3 (pedido del usuario, `lamina3b.py` → `propuestas_hexaorden_ronda3_cambios.png`): A abanico V60 «rayos» (11 rayos calados de 1,6→3,4 mm desde el vértice que dejan ver el papel; frente con borde en curva, 12 mm más bajo al centro); H pasa a riel en cuña a 45° con 3 anclajes y 4 ranuras de 9,5 mm (paso 48): la cuchara de cata real (cuenco Ø42 × 15, mango plano 125 a 12° desde el borde, paleta 13) cuelga boca abajo por la paleta. Pared de 34 × 12 con las 9 piezas (`POS3`). El abanico «rayos» no gustó (2026-12-23): `filtros_v60.py` + `lamina_filtros.py` → `propuestas_hexaorden_filtros_v60.png` con 3 caminos nuevos, sin elegir: K cono (copa cónica de 60° separada de la pared, filtros abiertos encajados, estrías, desagüe Ø6), L cuna (solo una V baja en la punta, el papel se apoya en el panel), M varillas (3 varillas radiales a ±30° desde el vértice + V corta). Los tres: 1 anclaje, estancos, 1 cuerpo, ~105 mm² de voladizo (= el anclaje), 1 isla, 0 recovecos. **Elegida: L cuna**, agrandada a pedido (dejaba mucho filtro al aire): `l2_cuna_grande()` — lados 82, frente 62, 2 anclajes (±COL), espalda 72; 179 × 88 × 29 mm, 58 cm³, estanca, 1 cuerpo, 203,7 mm² voladizo / 2 islas (= 2 anclajes), 0 recovecos. `lamina_cuna.py` → `propuestas_hexaorden_cuna_grande.png`. Dos anclajes = columnas i−1 e i+1 (misma paridad). Sin carga probada.
  - **Regla de impresión de pared** (de pie, y de uso = altura): el punto más bajo de toda pieza es y −24,7 (uña inferior en la cama); aros, cunas y puentes nacen desde la cama, sin islas. `conceptos2.revisar_impresion(m)` mide voladizo > 45° e islas: el anclaje solo da ~100 mm² y 1 isla (punta de la uña superior, soporte en árbol según la guía), así que lo esperable es ≈ ese valor × n.º de anclajes. Varillas redondas a ≥ 45° y con el arranque en z ≥ 5 (si no, pasan detrás de la cara del panel).

## Proyectos en pausa
- **Cortador/plegador de filtros V60 02 → UFO** (pausado 2026-12-20 por falta de medidas): base con bolsillo del V60 02 aplanado + tapa con bisagra M3 y ranura guía para cúter (canal bajo la ranura para no rayar el PETG) + pieza de plegado. Geometría: aplanado, un cono de 60° da 90° entre bordes y uno de 80° unos 116° (desplegado 180° vs 231°): un V60 no alcanza para un filtro UFO idéntico, hay que acortarlo y plegarlo (cf. método de Rogue Wave: doblar la punta ~4 cm y rasgar la costura hasta ~3 cm del borde). Para retomarlo faltan, con regla: bordes rectos, boca y tira de costura del filtro UFO (el usuario tiene filtros UFO con costura que se dobla) y del V60 02; Ø interior del borde y altura interior del gotero UFO. Primer entregable: plantilla de papel 1:1.

## Equipo
- ELEGOO Centauri Carbon 2, boquilla 0,4, cama **PEI texturizada 65 °C**, volumen 256 × 256 × 256 mm.
- Material: **PETG** (ref. Bambu Lab PETG Basic). Secar 65 °C 6–8 h; nunca en horno ni microondas.
- ElegooSlicer por CLI, partiendo **siempre** del perfil del 3MF base. No inventar perfiles.

## Entrega obligatoria con cada modelo o perfil nuevo/modificado (pedido del usuario)
1. **Imagen de revisión rápida** — `python3 herramientas/hoja_impresion.py nuevo.gcode <producto>/hoja_impresion_<cambio>.png --titulo "..." --ref anterior.gcode --notas notas.txt` (bandeja, corte de capas antes/después, datos, qué cambió y qué vigilar). Si cambia la geometría, añadir también un render (`scripts/render_producto.py`) o la lámina de aprobación. **Mirarla antes de enviarla** y enviarla al usuario.
2. **Qué se modificó y qué vigilar** en esa impresión.
3. **Cómo imprimir**: qué archivo usar, cómo enviarlo y los pasos generales.
Los puntos 2 y 3 se dicen **directamente en el mensaje del chat**, no en un archivo .md (pedido del usuario).

## Reglas (aprendidas en impresión real)
1. **Sin soportes**: voladizos ≤ 45°. Imprimir sobre la cara grande (v1 sobre 14,7 mm² falló).
2. Piezas **≥ 28 mm del frente** de la cama: la línea de purga va por y ≈ −1,2, x 82–127.
3. **Nada de recovecos**: todo hueco abierto y alcanzable con un cepillo de ~4 mm o con el chorro.
   Comprobar con `python3 herramientas/check_limpieza.py pieza.stl 2` → 0 zonas inaccesibles y 0 cámaras cerradas.
4. Uniones: **rosca FDM** (paso 2, flancos 45°, holgura 0,25 mm), no encajes a presión.
5. Anti-hilos según §3 del traspaso; **cambiar un parámetro a la vez**.
6. Exportar mallas con trimesh `process=False`. Comprobar: estanca, 0 aristas no-manifold, 1 cuerpo, 0 mm² con voladizo > 45°.
7. Registrar cada impresión en `print-log.json` (raíz del repo; rehecho el 2026-12-20, el del repo anterior no llegó).
8. **No afirmar** «apto para alimentos» ni «resiste agua hirviendo» sin pruebas o certificación (el PETG se ablanda a 75–80 °C; el agua del purgado llega a 90–96 °C).

## Herramientas propias
- `herramientas/check_pieza.py pieza.stl` — estanqueidad, no-manifold, cuerpos, voladizo > 45°, apoyo, peso.
- `herramientas/check_limpieza.py pieza.stl 2` — recovecos donde no entra un cepillo de Ø4 y cámaras cerradas.
- `herramientas/extraer_3mf.py proyecto.3mf carpeta [filtro]` — saca las mallas de un 3MF a STL sin tocar vértices.
- `herramientas/proyecto_3mf.py ref.3mf salida.3mf --placa ... pieza.stl@x,y ...` — proyecto ElegooSlicer de una placa con el perfil de un 3MF probado (`--ajuste clave=valor` para cambios mínimos).

## Herramientas (entorno cloud)
`pip install -r requirements.txt` · `apt-get install -y openscad xvfb`
- manifold3d / trimesh / shapely / scipy — modelado y verificación (cadena original de la Meseta).
- build123d — CAD B-rep, alternativa para piezas nuevas.
- bpy (Blender 5.3) — render de estudio en paleta de marca: `python3 scripts/render_producto.py pieza.stl salida.png --color "#111111" --fondo "#F2F2F0" --acabado mate`.
- **ElegooSlicer 1.5.3.5** (la misma versión que el usuario) se puede instalar aquí; validado: relamina la v3 a 0,12 con el mismo resultado (289 capas, 37,69 g, 5 h 04 min 42 s vs 44 s).
  ```
  mkdir -p /opt/elegooslicer && cd /opt/elegooslicer
  curl -sSLo ElegooSlicer.AppImage https://github.com/ELEGOO-3D/ElegooSlicer/releases/download/v1.5.3.5/ElegooSlicer_Linux_V1.5.3.5.AppImage
  chmod +x ElegooSlicer.AppImage && ./ElegooSlicer.AppImage --appimage-extract
  apt-get install -y libwebkit2gtk-4.1-0 libsoup-3.0-0 libjavascriptcoregtk-4.1-0 libmspack0 libsecret-1-0 xvfb
  # laminar la placa N (desde una carpeta vacía: deja .log y result.json)
  xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice N --outputdir . --export-3mf laminado.3mf proyecto.3mf
  ```
- `herramientas/check_gcode.py a.gcode [b.gcode]` — capas, tiempo, gramos, altura, posición en cama (≥ 28 mm del frente), retracciones y viajes; sirve para comparar dos laminados.

## Archivos que faltan del repo anterior
- `meseta-v3/meseta_v3.py` (modelo paramétrico) — **sin él no se puede cambiar la geometría**; solo hay mallas.
- `render_preview.py`, el `meseta_ufo.py` original (hay uno nuevo que parte de la malla v3.2), el `print-log.json` anterior (3 entradas) + `printlog.py`, isotipo SVG, `meseta-v2/`.
- Skill `3d-printing` (`scripts/project_3mf.py`), que usa `build_project.py`.
- El 3MF base original (`Dripcoffee-V60-Meseta-CC2.3mf`, el `SRC` de `build_project.py`). El 3MF de `meseta-v3/` es la **salida** de ese script, no la base: ya trae las placas 2 y 3.
- `build_project.py` además apunta a rutas de macOS (`/Applications/ElegooSlicer.app`, `~/Downloads`): se ejecuta en el equipo del usuario.
