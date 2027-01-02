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

## Tres formas propuestas (2027-01-02, laminadas, sin imprimir, sin elegir) → `propuestas_puente.png`
| | Cinta | Bóveda (recomendada) | Biombo |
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
