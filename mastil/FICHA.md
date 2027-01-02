# Mástil — soporte de dripper para la TIMEMORE Basic 3 (nombre provisional)

Pedido del 2027-01-02: «un soporte que simule una balanza Black Mirror Duo en una Basic 3, que pueda usarse con el nuevo dripper Vector y sea
actualizable con muchos más accesorios». Estado: **laminado, sin imprimir**.

**Cambio del mismo día, pedido por el usuario**: al Vector se le quita la base, como a los Crystal Eye; el soporte debe coger **solo el cono** y servir para cualquier
otro dripper. El aro con asiento plano Ø108 (primera versión) se sustituye por uno con asiento cónico y cara de arriba lisa.

- **Gesto que resuelve**: el dripper queda en alto sobre la jarra, a la altura justa; se aparta girando el aro para retirar la jarra.
- **Referencia**: la TIMEMORE Black Mirror Duo (poste atrás, collar con perilla, aro giratorio). Se toma el tipo de objeto; todo está modelado desde cero.

## La balanza: un sensor, no dos
La Duo lleva dos sensores (agua total y bebida en la jarra) y es un sistema patentado. La Basic 3 lleva uno, así que **el soporte no puede dar las dos
lecturas a la vez**. Se elige con la base:
| Base | El soporte pesa sobre… | La balanza lee |
|---|---|---|
| **Silla** (núcleo) | la balanza | toda el agua vertida: lo normal para seguir una receta |
| **Pie** (accesorio) | la mesa, a 3 mm de la balanza | solo la bebida que cae en la jarra |

Con la silla, la bebida final se sabe al terminar: tarar, quitar el dripper y sumar a la lectura negativa lo que pesaba el dripper con el papel y el café seco.

## Norma del sistema (todo accesorio nuevo la cumple)
- Mástil Ø20, ranuras en V cada 10 mm (1,4 de fondo, flancos a 45°). Extremos: rosca Ø12 paso 2, 10 mm, holgura 0,25: se alarga por arriba con más tramos de 80 mm.
- Collar: agujero Ø20,4, alto 26–30 mm, perilla Ø10 paso 2 cuya punta cónica entra en la ranura: apretada no puede bajar; aflojada media vuelta, gira.
- Asiento del aro: cono de Ø84 a Ø76,6 en tres facetas (45°, 30° y 23° por lado): un asiento convexo toca en redondo a cualquier cono, sea cual sea su ángulo. Alrededor,
  cara plana hasta Ø110 sin labio ni nervio (el nervio va por debajo): una base con asa o más ancha que el aro cabe igual. Libre hasta r 68 por el mástil.
  El asiento no se acuña: 23° por lado es más que el ángulo de rozamiento del plástico (≈ 17°).
- Lo que no entra directo: bases o bocas de menos de Ø84 → `reductor` (cae en el asiento, hueco Ø56).
- En `mastil.py`, `brazo(forma, alto)` da el collar completo: un accesorio nuevo es dibujar su planta. Comprobarlo en `escena.py`.

## Piezas
| Placa | Piezas | Tiempo · material |
|---|---|---|
| `nucleo` | silla, 2 tramos, remate, aro, perilla | 5 h 43 · 102 g |
| `aro` | prueba de ajuste a capa 0,20: aro + perilla, mismas mallas que el núcleo | 1 h 51 · 35 g |
| `pie` | base de mesa (usa el mismo mástil y aro) | 2 h 04 · 38 g |
| `reductor` | anillo para bases de Ø60 a Ø84 | 42 min · 13 g |
| `bandeja` | bandeja de dosis Ø72 + perilla | 1 h 30 · 26 g |
| `peine` | 3 utensilios (ranuras 13 / 7 / 9,5) + perilla | 1 h 10 · 18 g |
| `cuna` | guarda la Meseta V60 + perilla | 1 h 13 · 20 g |
| `tramo` | 80 mm más de mástil | 1 h 25 · 16 g |

**Versión de venta: capa 0,16** (2027-01-02, pedida por el usuario; a 0,20 el núcleo tardaba 5 h 08, a 0,12 con pared a 40 mm/s, 8 h 01). Resto, el perfil PETG rápido de la Órbita (6 mm³/s), pieles 5/4, 3 paredes, mástil y perillas 5, sin planchado (caía en caras ocultas: −9 min), borde de 4 mm en los tramos.
Subir el caudal a 10 mm³/s solo ahorraba 20 min en silla + aro: se deja el probado.

## Medidas de los objetos reales
| | Dato | De dónde |
|---|---|---|
| Basic 3 | 140 × 120 × 20 mm, 300 g, carga 0,2–2000 g | ficha oficial, timemore.com |
| | interruptor a la derecha, a 52–70 mm del canto trasero; USB-C a la izquierda, a 89–114 | **medido en fotos oficiales** |
| | toda la carcasa de arriba es la plataforma que pesa | **deducido de las fotos** |
| Vector | 107 × 107 × 76, base Ø107 × 15, unos 390 g, papel 01, 10–18 g de café | ficha oficial (timemore.com/products/timemore-x-matt-winton-crystal-eye-vector-dripper) |
| | cono sin base: nervios de Ø100 a Ø68 (≈ 23,5° por lado, acaban 42 mm bajo el borde), cuerpo Ø50 → Ø42, salida Ø33–38 | **medido en 3 fotos**, escalado con el borde Ø107 |
| | contraste con la vista lateral oficial (timemore.com, imagen `group-4453.png`): mismo ángulo, 23,4° por lado; escalada con el borde da nervios Ø105 → Ø71 (4–5 mm más ancho), escalada con el alto 76 coincide con lo anterior | el aro admite los dos límites: el cono asoma entre 21 y 27 mm sobre el aro y la salida queda ≈ 11 mm sobre la jarra |
| | se usa sin base sobre un soporte, soltando el anillo roscado | fichas de tiendas (resumen del buscador; páginas no leídas) |
| Otros drippers | diámetro de la base de V60, Kalita, Switch, April, Orea; boca del Origami | **no encontrado: medir** |
| Jarra TIMEMORE | cuerpo ≈ Ø103, alto ≈ 95 | **medido en foto** |
| Duo | 150 × 130 × 26, soporte de 17 cm + 4 | cremashop.eu |

## Comprobado (`mastil.py`, `comprobar.py`, `escena.py`, `rigidez.py`, `check_*`)
- Las 10 piezas: estancas, 0 aristas no-manifold, 1 cuerpo, 0 recovecos, 0 cámaras; sin soportes (voladizo > 45°: ≤ 13 mm², en los flancos de las roscas).
- 0 choques entre silla, pie, balanza, mástil, aro, Vector (con y sin base), V60, cono plisado tipo Origami, jarra, reductor y los accesorios puestos a la vez. Interruptor, USB-C y pantalla libres.
- Peso sobre la balanza con la silla: soporte 100 g + Vector 390 + jarra 230 + 300 de agua ≈ 1020 g de 2000.
- Altura: cono suelto en la ranura 13 (la salida queda 10 mm sobre una jarra de 95, que entra y sale libre); dripper con base, en la 8. Con el núcleo, la ranura más alta útil es la 15:
  cono suelto sobre jarras de hasta ≈ 115 mm con 10 mm de aire; para más, un `tramo`.
- Rigidez calculada con 7 N (Vector mojado): el dripper baja 1,7 mm y se inclina 1,6° con la silla; 1,2 mm y 1,2° con el pie. La primera versión cedía
  6,9 mm en la punta: se corrigió con la planta en gota y el nervio en cuña del aro.
- Vuelco con el Vector lleno: aro al frente, 2,7 N de empujón a la altura del dripper sin la jarra (4,4 con ella); girado 45°, 1,3; **girado 90° y sin jarra, 0,5: no soltarlo ahí**.

## Falta antes de venderlo
1. Medir con calibre la Basic 3 (ancho, interruptor, USB-C) y el cono del Vector (Ø a 28 mm del borde: debe rondar 80). 2. Comprobar que la balanza pesa bien apretando en los bordes de la carcasa
(si solo pesa el centro, la silla no sirve y hay que usar el pie). 3. Calor: el aro toca la funda plástica del Vector, pero en un cono de metal, vidrio o cerámica toca la pared caliente; el PETG se ablanda a 75–80 °C. Diez preparaciones
seguidas y medir si el aro se deforma. 4. Decidir el nombre y, al venderlo, decir «compatible con»: TIMEMORE, Black Mirror y Vector son marcas de otros.
