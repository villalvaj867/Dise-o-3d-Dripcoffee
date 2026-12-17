# Traspaso: accesorios Dripcoffee (impresión 3D)

Este documento es el punto de partida para continuar el trabajo en otro repositorio. Resume lo que se hizo, lo que funcionó, lo que falló y por qué, y lo que falta. Fecha de corte: 2026-12-17.

---

## 1. Contexto

- **Cliente:** Dripcoffee, marca de café. Le vendemos accesorios impresos en 3D.
- **Producto actual:** la "Meseta", un prensador de filtro de papel para goteros cónicos. Asienta el filtro contra la pared del gotero y sirve para enjuagarlo ("purgar") antes de preparar el café.
  - **V60:** versión v3, la vigente.
  - **UFO:** variante modelada, todavía sin imprimir.
- **Formato:** dos piezas que se unen con rosca:
  - **Cuerpo:** cono truncado con 21 aletas radiales y una corona plana arriba.
  - **Pomo:** se enrosca en la corona.

## 2. Equipo y material

| Ítem | Valor |
|---|---|
| Impresora | Elegoo Centauri Carbon 2 (CC2), cama 256 × 256 × 256 mm |
| Boquilla | 0,4 mm (la de fábrica) |
| Material | PETG. Referencia: **Bambu Lab PETG Basic** (ficha técnica V3: 230–260 °C, cama 65–75 °C, secado 65 °C 8 h) |
| Cama | **PEI texturizado (granulado)**, 65 °C. Se descartó la lisa: con PETG exige pegamento en barra y es más riesgosa. |
| Slicer | ElegooSlicer 2.4.2, perfil de impresora "Elegoo Centauri Carbon 2 0.4 nozzle" (el del proyecto original del usuario) |

**Secado:** la CC2 no tiene secador integrado. Se seca en un deshidratador o secador de filamento (p. ej. Elegoo H1 HT) a 65 °C durante 6–8 h y se guarda en bolsa sellada con desecante. No usar horno de cocina ni microondas. El filamento húmedo es la primera causa de hilos en PETG.

## 3. Perfil de impresión probado (el que funcionó)

Así quedó después de 3 pruebas. Todo está en `meseta-v3/build_project.py` (diccionarios `PROC` y `ARR`).

**Proceso**
- Capa 0,12 mm; 3 paredes, generador **Arachne**; costura "aligned".
- Relleno **gyroid al 15 %**. La v1 usaba 100 % y se sobrecalentó.
- 6 capas superiores y 5 inferiores; **planchado (ironing) en la cara superior**.
- Velocidades:
  - Pared externa 40, pared interna 60.
  - Relleno 80, sólido interno 60, superficie superior 30.
- **Soportes desactivados.** El diseño no los necesita (ver §5).

**Anti-hilos (stringing)**

Lo investigamos a fondo, usando como referencia el PETG Basic de Bambu:
- Boquilla **230 °C**, primera capa **245 °C**. Bajamos de 235 a 230 en la última iteración.
- Retracción **1,0 mm @ 40 mm/s**; desretracción 30 mm/s. En PETG, retraer mucho empeora los atascos y no mejora los hilos.
- **Z-hop 0,2 mm**.
- **Wipe 1,5 mm** con **retract_before_wipe 70 %**; `wipe_on_loops = 1`.
- Viajes **400 mm/s**, aceleración de viaje **5000**.
- `reduce_crossing_wall = 1` (evita cruzar huecos en los viajes) y `max_travel_detour_distance = 0`.
- Retraer al cambiar de capa.
- Ventilador **40–70 %**. La v1 tenía 10–40 % y se sobrecalentaba.
- Ralentizar si la capa dura menos de 8 s (mínimo 20 mm/s).

**Resultado:** de la v2 a la v3 los hilos pasaron de gruesos a muy finos. Los que quedan se quitan con un pase rápido de pistola de calor. El agua no los quita.

**Siguiente palanca, de una en una, si aún hay hilos:**
1. Confirmar que el filamento está seco.
2. Bajar a 225 °C.
3. Subir la retracción a 1,2 mm.

## 4. Diseño: decisiones y por qué

### Geometría que sirve para cualquier tamaño
- Todos los V60 son conos de **60°** (semiángulo 30°). Un tronco de cono con el borde a 30° asienta siempre a la misma altura sobre el vértice. Por eso **una sola pieza sirve para V60 01, 02 y 03**.
- Banda de contacto **Ø40 → Ø75**. Presiona la franja media del filtro:
  - V60-01: 42–79 % del radio del borde.
  - V60-02: 34–65 %.
  - V60-03: 29–55 %.

  Radios del borde de Hario: ~47,5 / 58 / 68 mm.
- La v2 era pequeña y puntiaguda y empujaba solo el fondo. El cliente pidió que presionara más arriba: de ahí la v3.

### Orientación de impresión
- **Cuerpo invertido:** la corona plana y los topes de las aletas van sobre la cama. Así la primera capa es grande, de unos 1600 mm².
- **Pomo:** con el disco abajo.
- La v1 se imprimía con la punta hacia abajo, sobre 14,7 mm² de apoyo, y las capas inferiores salieron derretidas.
- El núcleo es un cono a 50°, es decir ≤40° de voladizo al imprimirlo invertido. Las aletas tienen chaflanes de 45°: **cero voladizos >45° y cero soportes.**

### Unión con rosca (en lugar de encaje)
- El encaje hexagonal a presión (0,15 mm por lado) quedó **flojo**. Se reemplazó por una rosca FDM que salió bien a la primera.
- Parámetros de la rosca:
  - Rosca a derechas, paso 2,0 mm, flancos a 45°, profundidad 0,7 mm.
  - Hembra: radio mayor 5,00 mm, cresta 0,30 mm.
  - Holgura 0,25 mm radial y 0,25 mm axial por flanco.
  - Entrada en rampa de 1 vuelta y chaflanes en la boca.
  - Cono de alivio en el fondo del alojamiento, para que no haya voladizo.
- El perfil de la rosca se generó con un sólido radial propio: `radial_solid()` en `meseta_v3.py`. Las roscas de librería salen con mallas sucias.

### Cambios pedidos tras la 3.ª prueba (ya aplicados, sin imprimir)
1. **Sin logo.** Hubo una versión con el isotipo "dr" en bajorrelieve en la cara inferior. Se quitó a pedido del cliente: `LOGO = False`. El SVG queda en `meseta-v3/isotipo_dripcoffee.svg` y vuelve con `LOGO = True`.
2. **Sin cámara interior.** Bajo la corona había una cámara anular cerrada de ~12,8 cm³ que no se podía limpiar. El acceso era solo por rendijas de 2 mm entre las aletas.
   - Ahora el **núcleo es macizo hasta el borde de la corona (Ø34)**: `SOLID_CORE = True`. Las aletas se hunden 1 mm en el núcleo para que la malla quede limpia.
   - Por fuera se ve casi igual.
   - Se verificó con `herramientas/check_limpieza.py` (ver §7): con una bola de Ø4 mm ya no queda ninguna zona cerrada. Solo queda el fondo abierto de cada rendija, de unos 3 mm, que se enjuaga con el chorro.

### Regla de diseño para accesorios de café
Nada de cámaras ni recovecos donde quede agua o borra. Todo hueco tiene que estar abierto y alcanzable con un cepillo de unos 4 mm o con el chorro de agua.

## 5. Problemas encontrados y cómo se resolvieron

| Problema | Causa | Solución |
|---|---|---|
| v1: capas inferiores derretidas o brillantes; se canceló | Apoyo de 14,7 mm², relleno 100 %, ventilador bajo | Imprimir invertido sobre la cara grande, gyroid 15 %, ventilador 40–70 % |
| Encaje hexagonal flojo | Las tolerancias de un encaje a presión FDM varían | Rosca FDM con holgura de 0,25 mm |
| Hilos dentro de las ventanas de las aletas | Viajes sobre huecos, temperatura alta, PETG húmedo | Perfil anti-hilos (§3) y aletas unidas al núcleo, una isla por capa |
| Una pieza se pegó a la línea de purga | Pieza en la esquina frontal | La purga corre por **y ≈ −1,2, x 82–127**. Dejar todo **≥28 mm del frente** |
| Pieza chica que presionaba muy abajo | Diseño v2 | v3 multitamaño con banda media |
| Error 206 del slicer ("nothing to be sliced") en la placa 3 | Desfase de la rejilla de placas mal calculado | Ver nota del slicer en §6 |
| Aristas no-manifold en el fondo de la rosca | El cono de alivio tocaba la rosca justo en una arista | Cono 0,1 mm más ancho que la rosca |
| Malla no hermética al exportar | trimesh fusionaba vértices (`process=True`) | Exportar con `process=False` |

## 6. Cadena de trabajo (scripts)

Todo en Python, con el `.venv` del proyecto: trimesh, numpy, manifold3d, shapely, scipy.

1. **Modelo:** `meseta-v3/meseta_v3.py` (paramétrico, con manifold3d).
   - Exporta `meseta_v3_cuerpo.stl` y `meseta_v3_pomo.stl`, ya en orientación de impresión.
   - Exporta también `..._ensamble_preview.stl`.
   - `configure(...)` cambia el ángulo del gotero y la banda: es lo que usa la variante UFO.
2. **Lámina de aprobación:** `meseta-v3/render_preview.py` genera un PNG con estas vistas:
   - General, superior e inferior.
   - Despiece.
   - Corte horizontal.
   - Corte dentro del gotero, con los bordes de cada tamaño.

   El cliente aprueba sobre esta imagen antes de imprimir.
3. **Proyecto y G-code:** `meseta-v3/build_project.py`:
   - Parte del 3MF original del usuario, que trae el perfil CC2 real (no se inventa ningún perfil).
   - Agrega la placa 2 (prueba x1) y la placa 3 (producción x4).
   - Aplica los ajustes de §3.
   - Lamina con la CLI: `ElegooSlicer --slice N --outputdir DIR --export-3mf x.3mf proyecto.3mf`.
4. **Salidas actuales:**
   - `meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2.gcode`: 5 h 05 min, 37,7 g.
   - `meseta-v3/gcode/Meseta-v3-PRODUCCION-x4-CC2.gcode`: 20 h 13 min, 149 g.
   - Ambos sin logo, con núcleo macizo, a 230 °C, sin soportes y con las piezas centradas.

**Notas del slicer**
- **Rejilla de placas:** columnas = ceil(√n.º de placas); las filas crecen hacia −y. Paso de 307,2 mm. Con 3 placas, la placa 3 está en (0, −307,2), no en (614,4, 0). `plate_offset()` lo calcula.
- La CLI deja archivos `*.log` en la carpeta de trabajo. Borrarlos.
- Nombre interno de la cama lisa: "High Temp Plate". La texturizada es "Textured PEI Plate".

**Al mudar de repositorio (importante):**
- `build_project.py` lee el proyecto base desde `~/Downloads/Dripcoffee-V60-Meseta-CC2.3mf`. **Copia ese 3MF al nuevo repo** (por ejemplo `perfiles/base-CC2.3mf`) y cambia la variable `SRC`. Ese archivo trae el perfil de impresora, filamento y proceso que funcionan.
- `build_project.py` usa `project_3mf.py` de la skill `3d-printing` (`.claude/skills/3d-printing/scripts/`). **Copia la skill completa** o ese script.
- Lleva también `print-log.json`, el registro de impresiones (3 entradas). Se consulta con `printlog.py`.

## 7. Herramientas propias

- `herramientas/check_limpieza.py pieza.stl [radio]`: detecta zonas vacías a las que no llega una bola del radio dado (2 mm por defecto) desde afuera. Sirve para encontrar recovecos que no se pueden limpiar. Úsalo con todo accesorio que toque café o agua.
- **Chequeos estándar antes de laminar** (todos están en el código de esta sesión):
  - Malla hermética, 0 aristas no-manifold, 1 cuerpo.
  - Área en voladizo >45° = 0 mm².
  - Interferencia de la rosca = 0, probada girando el pomo cada 10°.
  - Primera capa dentro de la cama y lejos de la purga, revisando las coordenadas X/Y del G-code.

## 8. Variante UFO (modelada, sin imprimir)

- Archivo: `meseta-ufo/meseta_ufo.py`. Reutiliza el generador v3 con `configure(HALF_ANGLE=40, D_LOW=36, D_HIGH=72)`.
- **Ángulo:** el UFO es un cono de **80°**; lo confirman el fabricante y los distribuidores.
- **Medidas:** el fabricante no publica el diámetro interior del borde. Se dedujo de lo publicado:
  - Cerámico 01 ≈ 114 × 48 mm por fuera, de donde sale un borde interior de ~Ø100.
  - V3 02 = 300 ml, de donde sale un borde de ~Ø124.
  - **Conviene medir un UFO real.**
- Cuerpo de Ø72 × 26 mm, mismo pomo intercambiable. Ya tiene los cambios de §4 (sin logo, núcleo macizo).
- **Falta:** generar su G-code. Hay que adaptar `build_project.py`, que hoy solo arma la v3.

## 9. Pendientes y advertencias

- **Imprimir la versión actual** (sin logo, núcleo macizo, 230 °C) y registrarla en `print-log.json`.
- **Prueba de agua caliente, antes de vender como "prensador para purgar filtro":**
  - El PETG se ablanda cerca de 75–80 °C y el agua de enjuague llega a 90–96 °C.
  - Prueba sugerida: ~30 ciclos de enjuague y medir Ø75/Ø40 antes y después.
- **No afirmar** "apto para alimentos" ni "resiste agua hirviendo" sin pruebas o certificación. Un PETG impreso no es automáticamente apto para alimentos.
- **Postproceso de hilos:** pistola de calor con pases rápidos.
- **Material del proyecto:**
  - v2 (histórico) en `meseta-v2/`.
  - Comparación v2 vs v3 en `meseta-v3/meseta_v3_comparacion.png`.
  - Isotipo: `~/Downloads/Dripcoffee/svg/d-03.svg` (copia en `meseta-v3/`).

---

### Mensaje corto para arrancar la otra sesión

> Continúo el trabajo de accesorios impresos en 3D para Dripcoffee. Lee primero `TRASPASO.md`. Impresora: Elegoo Centauri Carbon 2, boquilla 0,4, PETG (ref. Bambu PETG Basic), cama PEI texturizada, ElegooSlicer 2.4.2 por CLI con el perfil del 3MF base (no inventes perfiles). Producto vigente: Meseta v3 para V60 (2 piezas con rosca, sin logo, núcleo macizo), G-code a 230 °C listo, sin imprimir aún. Variante UFO modelada, sin G-code. Reglas: sin soportes (voladizos ≤45°), piezas ≥28 mm del frente por la purga, nada de huecos que no se puedan limpiar, perfil anti-hilos de §3 y cambios de a uno, registrar cada impresión en `print-log.json`, sin afirmaciones de apto para alimentos o resistencia al calor sin pruebas.
