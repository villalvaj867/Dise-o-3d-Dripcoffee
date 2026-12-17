# Diseño 3D — Accesorios para café de especialidad

Rol: diseñador 3D de la marca. Tres frentes por cada producto:
1. **Función** — que resuelva bien un gesto del ritual de café (prensar/guardar filtros, soportar goteros, organizar la estación).
2. **Diseño 3D** — modelo paramétrico, imprimible sin soportes cuando se pueda.
3. **Presentación** — renders de estudio y ficha de producto a la altura de una marca de gama alta.

Para cualquier pieza nueva, sigue la skill `.claude/skills/diseno-accesorio-cafe/SKILL.md`.

## Impresora
ELEGOO Centauri Carbon 2 — CoreXY cerrada, boquilla endurecida (admite filamentos con fibra de carbono).
- Volumen de impresión: **256 × 256 × 256 mm** (dato de la Centauri Carbon; confirmar en la ficha de la Carbon 2).
- Boquilla 0,4 mm por defecto → paredes múltiplo de 0,45 mm (2 perímetros = 0,9; 3 = 1,35; 4 = 1,8 mm).
- Laminador: ELEGOO Slicer / OrcaSlicer. Entregar **3MF** (con orientación) además de STL.

## Herramientas instaladas (entorno cloud)
- `build123d` (CAD paramétrico B-rep en Python) — herramienta principal; exporta STEP/STL/3MF.
- `OpenSCAD` 2021 — alternativa rápida; para PNG usar `xvfb-run -a openscad -o x.png --render x.scad`.
- `trimesh` + `manifold3d` — comprobar malla estanca, volumen, peso estimado.
- `bpy` (Blender 5.3, Cycles) — renders: `python3 scripts/render_producto.py pieza.stl salida.png --color "#1C1C1C" --acabado mate`.

Si una sesión nueva no las tiene: `pip install build123d trimesh manifold3d numpy-stl bpy` y `apt-get install -y openscad xvfb`.

## Estructura
```
productos/<slug>/
  <slug>.py          modelo paramétrico (build123d); parámetros arriba, en mm
  export/            STEP, STL, 3MF
  render/            PNG de presentación
  FICHA.md           función, medidas, material, ajustes de impresión, notas de uso
scripts/             utilidades comunes (render, verificación)
```

## Estándar de calidad
- Nada de aristas vivas a la vista: chaflán o redondeo ≥ 0,6 mm; chaflán de 45° en el borde inferior (evita pata de elefante).
- Medidas de los accesorios de terceros (V60, Kalita, Chemex, portafiltros) **siempre con calibre**; no fiarse de medidas de internet.
- Holguras de encaje: 0,2 mm deslizante, 0,1 mm a presión; verificar con una probeta antes de la pieza final.
- Superficie visible arriba o en vertical; evitar soportes en caras vistas.
