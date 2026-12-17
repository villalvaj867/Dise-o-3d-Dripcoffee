---
name: diseno-accesorio-cafe
description: Flujo completo para diseñar un accesorio de café de especialidad impreso en 3D (prensador de filtros, soporte de gotero, organizador, base, dosificador): definición funcional, modelo paramétrico en build123d, verificación de imprimibilidad en la ELEGOO Centauri Carbon 2, renders de presentación y ficha de producto. Úsala siempre que se pida diseñar, rediseñar, imprimir o presentar un accesorio de café.
---

# Diseño de accesorio de café (función → modelo → impresión → presentación)

## 1. Función primero (antes de modelar)
Escribe en `productos/<slug>/FICHA.md`:
- **Gesto que resuelve**: qué hace el barista, en qué momento, con qué mano.
- **Objetos con los que interactúa** y sus medidas reales (pedir al usuario medidas con calibre si no las hay):
  - Filtros cónicos (V60 01/02/03, Origami, Kono), filtros planos (Kalita 155/185, April, Orea), Chemex (cuadrados/redondos), AeroPress (Ø ~63,5 mm), papel de puck para espresso (Ø 51/54/58 mm).
  - Estos valores son orientativos: **confirmar siempre con la muestra física**.
- **Contacto con café o agua caliente**: si hay contacto directo, avisar — PLA/PETG impresos no son aptos para alimentos certificados (micro-huecos entre capas). Preferir piezas que no toquen la bebida o recomendar material/recubrimiento apto.
- **Criterio de éxito** medible (p. ej. «el filtro sale plano sin arrugas en 1 gesto», «soporta 1 kg sin flexión visible»).

Presenta 2–3 conceptos en una frase cada uno con su compromiso (estética / función / tiempo de impresión) y recomienda uno.

## 2. Modelo paramétrico (build123d)
- Archivo `productos/<slug>/<slug>.py`; todos los parámetros en mm en un bloque al inicio.
- Construye con sketches + extrude/revolve; redondeos con `fillet` al final.
- Lenguaje formal de la marca: geometría limpia, radios generosos y consistentes, proporciones calmadas, sin texto en relieve salvo marca discreta (grabado 0,4 mm en cara inferior).
- Exporta: `export_step`, `export_stl`, y 3MF (`Mesher`).

## 3. Verificación de imprimibilidad
Con `trimesh`:
- `is_watertight` True, volumen y peso estimado (PLA 1,24 g/cm³, PETG 1,27, PLA-CF ~1,3) con relleno indicado.
- Cabe en 256 × 256 × 256 mm.
- Voladizos ≤ 45°; puentes ≤ 30 mm; paredes ≥ 1,2 mm; detalles ≥ 0,8 mm.
- Holguras de encaje: 0,2 mm deslizante / 0,1 mm a presión. Si hay encaje, generar también una **probeta** pequeña.
- Orientación de impresión elegida y por qué (cara vista arriba, resistencia según capas).
Documenta en la FICHA: material, altura de capa (0,16–0,2 mm para caras vistas), perímetros, relleno, tiempo estimado.

## 4. Presentación
- Render de estudio: `python3 scripts/render_producto.py export/<slug>.stl render/<slug>_34.png --color "<hex>" --acabado mate|satin|brillo --fondo "#EDE6DC"`.
  - Vistas: 3/4 (`--angulo 35 --elevacion 28`), frontal (`--angulo 0 --elevacion 8`), cenital (`--elevacion 80`).
  - Final: `--muestras 256 --ancho 2000 --alto 2000`; borrador: `--muestras 32 --ancho 800 --alto 800`.
- **Mira cada render** antes de entregarlo (exposición, encuadre, que la pieza se lea bien). Repetir si no.
- Paleta sugerida: negro carbón `#1C1C1C`, piedra `#D9D3C7`, arena `#C8B8A2`, terracota `#B5654A`, fondo cálido `#EDE6DC`.
- Ficha comercial en la FICHA.md: nombre, frase de valor (una línea), 3 beneficios funcionales, medidas, material, cuidados.

## 5. Entrega
- Commit con modelo, exportaciones y renders.
- Resumen al usuario: qué resuelve, medidas clave a validar con la pieza real, ajustes de impresión, renders adjuntos.
