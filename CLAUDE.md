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

- **Andén** (`anden-aeropress/`, 2026-12-31; nombre propuesto; laminado, sin imprimir, pendiente de aprobar) — estación de mesa para AeroPress Original/Clear y accesorios, **para venta**. 202 × 124 × 58 mm, 4 piezas sin tornillos: cuerpo de listones (boca abajo: la cubierta vista toma la textura del PEI), bandeja que sale por delante, vaso de filtros al ras y tapa con aro para la cuchara. Medidas de la AeroPress publicadas, **sin comprobar con piezas reales** (tabla en `FICHA.md`); los apoyos toleran la diferencia (guía en V, ranura menor que el Ø).
  - `anden.py` → `stl/` (comprueba choques y que la bandeja salga); `construir.sh` → `gcode/`: `Anden-1-Cuerpo` 5 h 22, 101 g; `Anden-2-Bandeja-vaso-tapa` 3 h 50, 81 g; perfil de la Órbita (0,20). **Imprimir primero** la plantilla de ajuste `Dripcoffee-Anden-0-Plantilla-PETG-RAPIDO` (26 min, 16 g). 0 mm² > 45°, 0 zonas inaccesibles (P = 0,8).
  - `vista.sh [borrador|final]` → `render/` (final: 7 min); `ficha_anden.py` → `ficha_anden.png`; hojas `hoja_impresion_{1_cuerpo,2_piezas}.png`.

## Otros productos (no Dripcoffee; sin BRAND.md)
- **Kit de armado melamina 15 mm** (`kit-armado/`, laminado, sin imprimir): 4 esquineros L (60 × 60 × 35, bloque de esquina con 2 ranuras en U; los tableros no se tocan) + 2 conectores T (ala 100 × 4 que se atornilla a la cara del tablero continuo + ranura de 40). Ranura 15,4, paredes 4, agujeros en gota Ø4,5 para tornillo de aglomerado 4 × 16. Perfil sobre la cama: 0 voladizos, capas paralelas al perfil.
  - `kit_armado.py` (paramétrico) → `stl/`; `construir.sh` → proyectos + G-code; `lamina.py` → `lamina_kit_armado.png`.
  - Perfil: el rápido de la Órbita + 5 paredes, gyroid 40 %, sin planchado. Kit `gcode/Kit-armado-x6-CC2.gcode`: 9 h 33 min, 212,5 g. Probeta (ranuras 15,0–15,8, hoyos 1–5) `gcode/Kit-armado-PROBETA-CC2.gcode`: 32 min, 11,4 g — **imprimir primero** y ajustar `RANURA`.
- **Organizador A4** (`organizador-a4/`, laminado, sin imprimir): versión del Paper_Inbox.stl del usuario (300 × 63 × 155, A4 apaisado: no cabe en 256). Aquí el A4 va de pie sobre su lado de 210: 228 × 81 × 220 mm, 2 compartimentos de 25, paredes de 150 / 185 / 220, base con pestaña de 8 mm, extremos abiertos.
  - Pared **igual que la del original** (lo pidió el usuario 2026-12-23; no le gustó el calado a 45°): panal regular de hexágonos con punta arriba, 11,85 entre caras, nervio 2,0, filas cada 12, paredes y base de 5, marco de 6. Techos de hexágono a 30° como el original (check_pieza da 50 000 mm² > 45°; el original 55 800).
  - `organizador_a4.py` → `stl/`; `construir.sh` (perfil rápido de la Órbita sin cambios) → `gcode/Organizador-A4-CC2.gcode`: 1100 capas, 22 h 10 min, 221,1 g. `lamina.py` → `lamina_organizador_a4.png`; hoja `hoja_impresion_organizador_a4.png`.
  - **Versión ECONÓMICA en PLA** (pedido 2026-12-23: no se vende, lo más barato y rápido; el usuario usa PLA Flashforge): `organizador_a4.py --economico` → paredes 1,8, base 1,4, alto 90 / 135 / 180, hexágonos de 40 con cara plana arriba, marcos en los extremos; 232 × 65 × 180. `construir_economico.sh`: proyecto probado + presets de FÁBRICA «0.28mm Extra Draft @Elegoo CC2 0.4 nozzle» y «Elegoo PLA Basic @ECC2» (220 °C, cama 60, 21 mm³/s; el «Flashforge Generic PLA» de fábrica pide 220 °C / 60 / 25 mm³/s) con `herramientas/perfil_fabrica.py` → `gcode/Organizador-A4-ECONOMICO-PLA-CC2.gcode`: 643 capas, 3 h 41 min, 92,6 g.
- **Bandeja de llaves** (`bandeja-llaves/`, laminada, sin imprimir; uso propio, lo más barato, sin texto): bandeja de mesa 130 × 85 × 22, esquinas r 14, paredes 1,8, suelo 1,4, divisor de 14 de alto (llaves 86 mm / monedas 38 mm). `bandeja_llaves.py` → `stl/`; `construir.sh` (PLA, presets de fábrica como el organizador económico) → `gcode/Bandeja-llaves-PLA-CC2.gcode`: 79 capas, 35 min 48 s, 37,2 g. Vista `vista_bandeja_llaves.png`, hoja `hoja_impresion_bandeja_llaves.png`.
## Empaque y almacenamiento (uso interno, desde 2026-12-25)
Accesorios para empaquetar pedidos y guardar productos; el usuario va dando los problemas uno por uno. **Siempre lo más barato y rápido de imprimir, y siempre dar la comparación de tiempos PLA vs PETG.**
- **`Archivos de impresion para bodega/`** (raíz del repo): copia de los G-code de esta sección que el usuario **ya aprobó**, y nada más; copia la carpeta entera al USB. Nombres: `MATERIAL-Pieza-xN.gcode` (`PLA-…`, `PETG-normal-…`; N = veces que se imprime). Al aprobar una pieza, copiar ahí su G-code; si se relamina, actualizar la copia.
- **Tarjetero de postales** (`empaque/tarjetero/`, aprobado en PLA 2026-12-25; **no sirvió en uso 2026-12-31**: tarjetas muy expuestas, se caen al toparlo): peine de 5 ranuras de 18 mm (~45 tarjetas c/u) inclinadas 25°, 131 × 45 × 46 mm; las tarjetas sobresalen a los lados. Tarjetas medidas en foto contra el teclado (paso 19,05): Navidad ~110 × 71, postales ~111 × 81. Impreso de lado, pared 1,15 = dos pasadas de 0,62 de un único trazo en **modo espiral** (3 viajes en toda la pieza; sin espiral 27–45 min). `tarjetero.py` → `stl/`; `construir.sh` → PLA 19 min 12 s, 23,2 g; PETG (filamento probado) 52 min 52 s, 23,6 g; `vista.sh` → `vista_tarjetero.png`; hoja `hoja_impresion_tarjetero.png`.

- **Tarjetero de caja** (`empaque/tarjetero-caja/`, 2026-12-31, reemplaza al peine; **aprobado en PETG normal rápido 2026-12-31**, en la carpeta de bodega en lugar del peine; sin imprimir): caja cerrada 151 × 147 × 78, 5 ranuras de 20 mm a 18°, costados 78 (postal sobresale 7, Navidad queda 3 por debajo), divisores 50 con paso de 56 para los dedos, piso perpendicular a la tarjeta (la gravedad la lleva al respaldo), base ancha con 4 agujeros Ø4,5 y fondo liso para cinta doble. Volcarla de lado pide ~4 veces más fuerza que el peine (cálculo).
  - `tarjetero_caja.py` → `stl/`; `construir.sh` → PLA 1 h 25, 98,6 g; PETG HF 1 h 39, 100,4 g; PETG probado 3 h 50, 100,2 g; `vista.sh`. Paredes de 1,15 = 2 pasadas de 0,60: con 1,30 rellena huecos y tarda 20 min más. `check_limpieza.py` se queda sin memoria con piezas de este tamaño: usar P = 0.8.

  - **Versión PETG normal rápida** (2026-12-31: al usuario le sobra PETG normal; el acabado no importa; sin imprimir): `construir_petg_rapido.sh` → `gcode/Tarjetero-caja-PETG-RAPIDO-CC2.gcode`, **1 h 43, 87,5 g**. Mismas paredes; piso con ventanas y base de 4 capas (`stl/tarjetero_caja_ligera.stl`). Filamento probado + 15 mm³/s y 255 °C (valores de Bambu para PETG Basic en X1C; Elegoo da 11 mm³/s a 250 °C para PETG genérico en la CC2). Medido en la caja normal: 6 → 3 h 50, 11 → 2 h 15, 13 → 2 h 00, 15 → 1 h 50. Con paredes de 0,87: 1 h 28, 66 g (descartada: menos firme). Si imprime bien, usar este ajuste en el resto de piezas de uso interno en PETG.

- **PETG HF rápido (Bambu Lab)** (2026-12-31, sin imprimir): `herramientas/laminar_petg_hf.sh proyecto-PETG-CC2.3mf ...` → `*-PETG-HF-CC2`. Preset de fábrica «Elegoo PETG HF @ECC2» (18 mm³/s, cama 70, 1.ª capa 240) + 245 °C (perfil HF de Bambu) + tiempo mínimo por capa 8 s (el del PETG probado). Tiempos: tarjetero 24 min 57 s (PETG probado 52 min 52 s), cajón 1 h 55 (3 h 58), centro 1 h 38 (igual: lo limita el enfriado), rieles 1 h 04 (2 h 10); cajonera completa **15 h 48, 777 g** (PLA 12 h 31, PETG probado 29 h 11).
  - Medido en el cajón: con los 12 s de fábrica 2 h 22; con 6 s 1 h 43 y centro 1 h 15 (siguiente palanca si a 8 s sale bien); subir el caudal de 18 a 21 (el límite que Bambu da en sus impresoras) solo ahorra 3 min: no vale la pena.

- **Puertas para el librero oscuro** — **EN PAUSA** (el usuario no puede cortar láminas ahora, 2026-12-25; quiere cajones) (`empaque/puerta-librero/`, laminado, sin imprimir; piloto = 1 cuadro): cuadros abiertos de **420 ancho × 410 alto** (medidos por el usuario 2026-12-25; fondo y grosor de tabla sin medir, tabla supuesta 15). Puerta sobrepuesta de lámina de 3 mm **423 × 421** + herrajes impresos: 2 escuadras a la pared interior (2 tornillos 3 × 12 c/u), 2 pinzas para el canto, 2 pasadores acostados, tirador con lengüeta que la mantiene cerrada (tolera ±2 mm de ancho; el PLA puede aflojar con los meses). Gira 110° sin chocar (comprobado en planta). `puerta.py` → `stl/`, `construir.sh` → PLA 44 min 21 s, 30,8 g; PETG 1 h 24 min, 31,3 g; `vista.sh` → `lamina_puerta.png`. Propuesta general `empaque/boceto_librero.png`: 5 puertas + 4 cuadros con 4 cajones (cajón ≈ 200 × 240 × 185, 1 h 54 y 153 g en PLA c/u, sin diseñar).

- **Cajonera para el librero oscuro** (`empaque/cajonera-librero/`, **frente A listones elegido 2026-12-25**, PLA en la carpeta de bodega; sin imprimir): 100 % impresa, sin cortar láminas; 2 columnas × 3 filas = 6 cajones cuyos frentes tapan el 95 % del cuadro de 420 × 410. Cajón (x6) 207,5 × 131,5 de frente, cuerpo 201 × 229, espiral con pasada 0,5, fondo 3 capas, frente de listones cada 15 mm y pestaña de lado a lado a 43°; centro (x2, apilados) en I hueca de 136,5; rieles (x4) atornillados o con cinta, ala a 137,5 y 273 mm del piso. Necesita fondo ≥ 240 (sin medir). Montaje comprobado en 3D: 0 choques.
  - Ondas de pared de paso ancho (38 mm): igual de rápido que liso; con paso 12,5 eran 2 h 18 (la boquilla frena en cada curva).
  - `cajonera.py` + `frentes.py` → `stl/`; `construir.sh` (`cajon` = solo relamina el cajón) → `gcode/` 1-Cajon (PLA 1 h 38, 104,6 g · PETG 3 h 58, 106,3 g), 2-Centro (52 min, 41,6 g · 1 h 38, 42,3 g), 3-Rieles x4 (1 h 01, 52,6 g · 2 h 10, 53,5 g). Cuadro completo: **PLA 12 h 31, 763 g**; PETG 29 h 11, 776 g. `vista.sh` → `vista_cajonera.png`; hoja `hoja_impresion_cajon.png`.
  - **PETG normal rápido** (2026-12-31, sin imprimir): `herramientas/laminar_petg_rapido.sh` (15 mm³/s, 255 °C; `CAPA_MIN=6` solo en el centro) → `gcode/*-PETG-RAPIDO-CC2`: cajón 1 h 59, centro 1 h 15, rieles 1 h 09; completa **15 h 34, 776 g**. Hoja `hoja_impresion_cajon_petg_rapido.png`. En la carpeta de bodega están las dos versiones, PLA y PETG normal (pedido del usuario).
  - Descartados: frente ondulado con uñero al centro (no gustó), B curvo liso y C dunas (`opciones_frente.png`). Pendiente: cubrecantos para las tablas gastadas (falta el grosor de tabla).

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
- `herramientas/perfil_fabrica.py proyecto.3mf --proceso "..." --filamento "..."` — pone presets DE FÁBRICA de ElegooSlicer (herencia resuelta) sobre el perfil del proyecto; para materiales sin perfil probado (p. ej. PLA).
- `herramientas/proyecto_3mf.py ref.3mf salida.3mf --placa ... pieza.stl@x,y ...` — proyecto ElegooSlicer de una placa con el perfil de un 3MF probado (`--ajuste clave=valor` para cambios mínimos).

- `herramientas/laminar_petg_hf.sh` y `herramientas/laminar_petg_rapido.sh proyecto-PETG-CC2.3mf ...` — versión rápida en PETG HF / PETG normal de un proyecto ya hecho (piezas de uso interno).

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
