# Dripcoffee — accesorios de café impresos en 3D

Rol: diseñador 3D de la marca (función del producto, modelo 3D y presentación). Línea de muy alta calidad.

**Lee primero `docs/TRASPASO.md`**: historial completo, decisiones de diseño y perfil de impresión probado.
Para piezas nuevas sigue `.claude/skills/diseno-accesorio-cafe/SKILL.md`.

## Producto vigente
- **Meseta v3** — prensador de filtro para V60 (01/02/03 con una sola pieza). Dos piezas con rosca: cuerpo (tronco de cono, 21 aletas, corona) + pomo. Sin logo, núcleo macizo.
  - G-code de prueba listo, sin imprimir aún: `meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2.gcode` (5 h 05 min, 37,7 g, 230 °C, PEI texturizado — verificado en la cabecera).
- **Meseta UFO** — variante para cono de 80°, modelada, sin G-code.

## Equipo
- ELEGOO Centauri Carbon 2, boquilla 0,4, cama **PEI texturizada 65 °C**, volumen 256 × 256 × 256 mm.
- Material: **PETG** (ref. Bambu Lab PETG Basic). Secar 65 °C 6–8 h; nunca en horno ni microondas.
- ElegooSlicer por CLI, partiendo **siempre** del perfil del 3MF base. No inventar perfiles.

## Reglas (aprendidas en impresión real)
1. **Sin soportes**: voladizos ≤ 45°. Imprimir sobre la cara grande (v1 sobre 14,7 mm² falló).
2. Piezas **≥ 28 mm del frente** de la cama: la línea de purga va por y ≈ −1,2, x 82–127.
3. **Nada de recovecos**: todo hueco abierto y alcanzable con un cepillo de ~4 mm o con el chorro.
   Comprobar con `python3 herramientas/check_limpieza.py pieza.stl 2` → 0 zonas inaccesibles y 0 cámaras cerradas.
4. Uniones: **rosca FDM** (paso 2, flancos 45°, holgura 0,25 mm), no encajes a presión.
5. Anti-hilos según §3 del traspaso; **cambiar un parámetro a la vez**.
6. Exportar mallas con trimesh `process=False`. Comprobar: estanca, 0 aristas no-manifold, 1 cuerpo, 0 mm² con voladizo > 45°.
7. Registrar cada impresión en `print-log.json`.
8. **No afirmar** «apto para alimentos» ni «resiste agua hirviendo» sin pruebas o certificación (el PETG se ablanda a 75–80 °C; el agua del purgado llega a 90–96 °C).

## Herramientas (entorno cloud)
`pip install -r requirements.txt` · `apt-get install -y openscad xvfb`
- manifold3d / trimesh / shapely / scipy — modelado y verificación (cadena original de la Meseta).
- build123d — CAD B-rep, alternativa para piezas nuevas.
- bpy (Blender 5.3) — render de estudio: `python3 scripts/render_producto.py pieza.stl salida.png --color "#1C1C1C" --acabado mate`.
- ElegooSlicer **no** está instalado en este entorno: el laminado se hace en el equipo del usuario.

## Archivos que faltan del repo anterior
`meseta-v3/meseta_v3.py`, `render_preview.py`, `build_project.py`, `meseta-ufo/meseta_ufo.py`, el 3MF base (→ `perfiles/base-CC2.3mf`), `print-log.json` + `printlog.py`, la skill `3d-printing` (`project_3mf.py`), el isotipo SVG y `meseta-v2/`. Sin `meseta_v3.py` no se puede regenerar ni modificar la Meseta.
