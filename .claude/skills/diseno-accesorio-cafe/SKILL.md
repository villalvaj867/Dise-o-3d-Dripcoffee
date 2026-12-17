---
name: diseno-accesorio-cafe
description: Flujo completo para diseñar un accesorio de café de especialidad impreso en 3D (prensador de filtros, soporte de gotero, organizador, base, dosificador): definición funcional, modelo paramétrico en build123d, verificación de imprimibilidad en la ELEGOO Centauri Carbon 2, renders de presentación y ficha de producto. Úsala siempre que se pida diseñar, rediseñar, imprimir o presentar un accesorio de café.
---

# Diseño de accesorio de café (función → modelo → impresión → presentación)

## 1. Función primero (antes de modelar)
Escribe en `<slug>/FICHA.md`:
- **Gesto que resuelve**: qué hace el barista, en qué momento, con qué mano.
- **Objetos con los que interactúa** y sus medidas reales (pedir al usuario medidas con calibre si no las hay):
  - Filtros cónicos (V60 01/02/03, Origami, Kono), filtros planos (Kalita 155/185, April, Orea), Chemex (cuadrados/redondos), AeroPress (Ø ~63,5 mm), papel de puck para espresso (Ø 51/54/58 mm).
  - Estos valores son orientativos: **confirmar siempre con la muestra física**.
- **Contacto con café o agua caliente**: el material de la casa es PETG (Bambu PETG Basic); se ablanda a 75–80 °C y el agua de café llega a 90–96 °C. Si hay contacto con agua caliente, planificar una prueba de ciclos y medir deformación. Nunca afirmar «apto para alimentos» sin certificación.
- **Limpieza**: nada de cámaras ni recovecos; todo hueco abierto y alcanzable con cepillo de ~4 mm o chorro.
- **Criterio de éxito** medible (p. ej. «el filtro sale plano sin arrugas en 1 gesto», «soporta 1 kg sin flexión visible»).

Presenta 2–3 conceptos en una frase cada uno con su compromiso (estética / función / tiempo de impresión) y recomienda uno.

## 2. Modelo paramétrico (build123d)
- Archivo `<slug>/<slug>.py` (como `meseta-v3/`); todos los parámetros en mm en un bloque al inicio.
- La cadena probada de la casa es manifold3d + trimesh (ver `docs/TRASPASO.md` §6); build123d es válido para piezas nuevas.
- Uniones entre piezas: rosca FDM (paso 2, flancos 45°, holgura 0,25 mm), no encajes a presión.
- Lenguaje formal de la marca: geometría limpia, radios generosos y consistentes, proporciones calmadas, sin texto en relieve salvo marca discreta (grabado 0,4 mm en cara inferior).
- Exporta: `export_step`, `export_stl`, y 3MF (`Mesher`).

## 3. Verificación de imprimibilidad
Con `trimesh`:
- `is_watertight` True, volumen y peso estimado (PETG 1,27 g/cm³) con relleno indicado.
- Cabe en 256 × 256 × 256 mm.
- Voladizos ≤ 45° (sin soportes); puentes ≤ 30 mm; paredes ≥ 1,2 mm; detalles ≥ 0,8 mm.
- Primera capa sobre una cara grande; en la cama, piezas ≥ 28 mm del frente (purga).
- `python3 herramientas/check_limpieza.py pieza.stl 2` → 0 zonas inaccesibles y 0 cámaras cerradas.
- Exportar con `process=False`; 0 aristas no-manifold; 1 cuerpo.
- Orientación de impresión elegida y por qué (cara vista arriba, resistencia según capas).
Laminado: perfil probado de `docs/TRASPASO.md` §3 (PETG, 230 °C, PEI texturizado 65 °C, capa 0,12, 3 paredes Arachne, gyroid 15 %, planchado). Documenta en la FICHA tiempo y gramos, y registra la impresión en `print-log.json`.

## 4. Presentación
- Render de estudio: `python3 scripts/render_producto.py export/<slug>.stl render/<slug>_34.png --color "<hex>" --acabado mate|satin|brillo --fondo "#F2F2F0"`.
  - Vistas: 3/4 (`--angulo 35 --elevacion 28`), frontal (`--angulo 0 --elevacion 8`), cenital (`--elevacion 80`).
  - Final: `--muestras 256 --ancho 2000 --alto 2000`; borrador: `--muestras 32 --ancho 800 --alto 800`.
- Brand: `--exposicion 1.5` deja el fondo cerca de `#F2F2F0`; `--distancia 2.4–2.6` para el producto en grande. Una pieza a 1600 px con 64 muestras tarda unos 5 min con 4 núcleos (mejor en segundo plano).
- Ficha: render a sangre completa con el mismo formato que la ficha (p. ej. 1600×2000, `--distancia 3.6`) y texto encima. No pegar la foto como recuadro: el degradado de luz del render deja un borde visible. Modelo de ficha: `meseta-v3/ficha_meseta.py`.
- **Mira cada render** antes de entregarlo (exposición, encuadre, que la pieza se lea bien). Repetir si no.
- Paleta y estilo: **`BRAND.md`** manda. Pieza en tinta `#111111`, fondo gris cálido `#F2F2F0`; latón `#B39256` solo como línea fina, nunca relleno. Una sola idea por pieza; sin marcos, degradados ni colores fuera de paleta.
- Ficha comercial en la FICHA.md (tono de `BRAND.md`: experto y cercano, datos reales, nunca «barato»/«oferta», sin cifras inventadas): nombre, frase de valor (una línea), 3 beneficios funcionales, medidas, material, cuidados.

## 5. Entrega
- **Siempre** (pedido del usuario): hoja de revisión (`herramientas/hoja_impresion.py`) + qué cambió, qué vigilar y cómo imprimir, dicho directamente en el chat (no en un .md). Ver CLAUDE.md, «Entrega obligatoria».
- Commit con modelo, exportaciones y renders.
- Resumen al usuario: qué resuelve, medidas clave a validar con la pieza real, ajustes de impresión, renders adjuntos.
