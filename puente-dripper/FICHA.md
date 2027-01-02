# Puente de dripper (nombre provisional)

Pedido del 2026-12-31 / 2027-01-01: «un soporte de drippers universal, rentable de imprimir y de buena calidad». El usuario confirmó que es
**para preparar** (un puente), no para guardar drippers.

- **Gesto que resuelve**: el dripper queda sobre la taza sin tocarla y todo va encima de la báscula. Se ve caer el café y se retira la
  taza sin levantar el dripper (con drippers de base plana).
- **Universal**: base plana (V60, Kalita, Switch…) apoyada en la placa; cónicos sin base (Origami S/M) encajados en el hueco de Ø65.
  Un dripper pensado para apoyar en una taza de ≥ 70 mm de boca tiene por fuerza una base mayor que Ø65.
- **Taza**: entra de frente una de Ø82 × 95 mm; hueco libre de 105 mm. No sirve para jarras altas (las jarras ya traen su boca).
- **Báscula**: los pies caben en 120 × 120 mm.
- **Objetivos**: una pieza, sin soportes, sin montaje, < 80 g y ≈ 3 h 30 min en PETG con el perfil probado.
- **Criterio de éxito**: con 1,2 kg encima no se ve ceder; un empujón lateral de 3 N arriba lo mueve < 0,5 mm; no vuelca al verter.

## Opciones consideradas
Puente (elegido) · base de escurrido o estante para guardar (menos material, sin precio de referencia) · aro tipo Origami (solo cónicos: no es universal).

## Trípode: DISEÑO FINALIZADO (el usuario lo cerró el 2027-01-02), sin imprimir
Archivo de impresión: `gcode/Soporte-tripode-PETG-CC2.gcode` (+ `-laminado.3mf`), 460 capas × 0,20, 2 h 49 min, 49,8 g. Revisión: `hoja_impresion_tripode.png`.
Patas largas opcionales: `gcode/Soporte-tripode_largo-PETG-CC2.gcode`, 2 h 28 min, 42,2 g. Borde de 4 mm en las tres patas (`--objeto` cuenta desde 0: la placa es la 0).
Antes de venderlo: imprimir, medir bases de drippers reales y probar con agua caliente. El soporte en C queda sin usar.

## Ronda 2 (2027-01-02): diseños propios a partir de la comunidad → `propuestas_soporte.png`
El usuario **descartó las tres formas de la ronda 1** («no, ninguno me gustó, mejor básate en ejemplos que ya haya hecho la comunidad»).

Referencias miradas (Printables, me gusta / descargas; fotos no guardadas en el repo):
| Modelo | Autor | Datos | Licencia | Qué se toma |
|---|---|---|---|---|
| 417888 trípode con patas roscadas | Protopasta | 110 / 227 | CC BY | patas que se enroscan, varias alturas |
| 1216307 soporte en C por piezas | klworx | 98 / 282 | CC BY-NC-SA | silueta en C, va sobre la báscula |
| 1479680 soporte en C curvo | Meyui | 35 / 120 | CC BY-NC-ND | base para la taza |
| 1389538 estación con bandeja | AKA.Andyroo | 16 / 48 | CC BY-NC-SA | — |
| 206492 trípode de una pieza | tardigrade | 8 / 56 | CC BY-NC | tres patas: cabe cualquier recipiente |
| 1229980 C de una pieza | Gorblor | 5 / 49 | CC BY-NC | imprimir el perfil de lado |

Casi todos son **no comerciales**: no se pueden vender ni copiar. Se toma el tipo de objeto, no la geometría; todo está modelado desde cero.
MakerWorld (donde también están el 1.º y el 2.º) no deja leer sus páginas de forma automática. El más descargado de todos es un aro para
Origami que va sobre la jarra (385039, 467): otra función, no es un puente.

| | Trípode (recomendado) | En C |
|---|---|---|
| Tiempo · material (PETG, capa 0,20) | **2 h 48 · 50 g** | 5 h 15 · 103 g |
| Medidas en uso | 137 × 129 × 109 | 104 × 116 × 122 |
| Hueco libre | 105 mm (165 con patas largas: +2 h 28, 42 g) | 112 mm |
| Cede con 1,2 kg (calculado, hueco) | 0,06 mm | 1,54 mm: se pasa del objetivo; elegirla obliga a engordar la espalda (más gramos) |
| Empujón a 150 mm que lo vuelca (1 kg) | 2,6 N | 2,5 N |

- Trípode: placa de 4 mm impresa boca abajo + 3 patas de pie sobre la cara ancha (borde de 4 mm que se quita a mano y queda oculto en la junta). Rosca Ø10
  paso 2 de la Órbita, holgura 0,25; gira y asienta sin choques. Voladizo > 45° solo en los flancos de la rosca (53°, 0,8 mm) por la inclinación de 8°.
- Las patas piden una báscula de al menos 13 × 12 cm. Las largas separan 15 cm y se mueven más de lado (0,73 mm con 3 N).
- En C: el hueco tiene la punta recortada hacia un costado para imprimirse de lado sin soportes (puente de 15 mm).

## Ronda 1, DESCARTADA por el usuario → `propuestas_puente.png`
| | Cinta | Bóveda | Biombo |
|---|---|---|---|
| Tiempo · material (PETG, capa 0,20) | 3 h 35 · 72 g | **3 h 04 · 60 g** | 4 h 20 · 80 g |
| Medidas (ancho × fondo × alto) | 120 × 92 × 108 | 120 × 120 × 108 | 120 × 111 × 108 |
| Cede con 1,2 kg (calculado) | 0,40 mm | 0,17 mm | 0,21 mm |
| Empujón arriba que la vuelca (1 kg) | 2,7 N | 3,5 N | 3,2 N |
| Postura de impresión | de espaldas, capas a lo largo de la lámina | boca abajo, cara vista en la cama | boca abajo |
| A favor | la más propia; caben 4 por cama | la más rápida, ligera, rígida y estable | una sola isla por capa: la menos expuesta a hilos |
| En contra | la que más cede | patas finas con las capas cruzadas: lo más delicado ante un golpe | la más cara |

Las tres: estancas, 1 cuerpo, 0 mm² de voladizo > 45°, 0 recovecos, entra una taza de Ø82 × 95 de frente, sin soportes.
Rigidez por elementos finitos con E 1900 MPa supuesto, a temperatura ambiente: **no cubre el PETG caliente**.

Lo que abarata (medido): **grosor de pared = número entero de trazos** (1,65 = 4; 2,47 = 6; 3,28 = 8) y `wall_loops` = la mitad. Cinta: con 2,8 mm
y surcos que adelgazaban la pared, 4 h 39 y 23 700 retracciones; plegando la lámina con grosor constante, 3 h 08 y 1 900. Biombo: 6 h 28 → 4 h 19.

## Referencias
- Hueco Ø65 para Origami S y M: soporte de acacia de Origami (maxicoffee.com), 9,50 £. Puentes Hario: 40 $ metal, 69 $ olivo (wholelattelove.com).
- Labio inferior del V60 02 de plástico ≈ Ø50 (modelo 240358 de Printables). **Sin medir con calibre.**
- Un autor de Printables (147187) avisa de que el PETG puede ablandarse con el uso y acabó en ABS.

## Pendiente antes de vender
- Medir con calibre el ancho de la base y el labio inferior de los drippers reales (V60, UFO, Kalita, Origami).
- Prueba de calor: 30 preparaciones seguidas con agua a 92–96 °C y medir si la placa baja o el hueco se deforma.
- No afirmar resistencia al calor ni aptitud alimentaria.
