# Andén v2 — estación de mesa para AeroPress

Nombre propuesto, pendiente de aprobar. AeroPress es marca de AeroPress, Inc.; producto compatible, no oficial.

## Función
- **Gesto**: después de enjuagar, cada pieza se deja en un sitio donde escurre; en la siguiente taza se toma con una mano, sin mover las demás.
- **Criterio de éxito**: entran la cámara, el émbolo, la tapa, el agitador, la cuchara y los filtros; el agua queda en la bandeja; los filtros quedan secos.
- **Límite**: poner la AeroPress ya enjuagada. El PETG se ablanda a 75–80 °C.

## Auditoría de uso (2027-01-01)
Hecha en 3D con medidas publicadas; `python3 anden.py` la repite. **Falta comprobarla con una AeroPress real** (plantilla de ajuste).

| Caso | v1 (202 × 124) | v2 (244 × 148) |
|---|---|---|
| Cámara | sí | sí, con el hexágono girado en cualquier posición |
| Émbolo | solo metido en la cámara: no se seca por separado | aro propio, de pie con el sello al aire |
| AeroPress armada | sí | sí, y queda un aro libre |
| Tapa normal 75 × 18 | sí, juego de 1 mm en el aro | sí, juego de 4 mm |
| Flow Control 76,2 × 25,4 y Prismo 70 × 25 | **no** caben en la ranura; la Flow Control tampoco en el aro | sí, en la ranura y puestas en la cámara |
| Agitador, pala de 30 a 45 | sí | sí |
| Filtros | 36,5 mm de pila | 42,5 mm (la caja de 350 mide 43 por fuera; la AeroPress trae 100) |
| Tirador de la bandeja | 7,5 mm: no entra la yema | 15,5 mm |
| Empuje a 150 mm de alto | vuelca a 0,8 N, antes de deslizar | desliza (1,5 N) antes de volcar (1,7 N) |

Espacio para la mano en v2: cámara–émbolo 67 mm, cuchara–cámara 25, cuchara–émbolo 31, tapa–cámara 17.
No contemplados: XL, Go, y el embudo y el portafiltros de papel de las cajas antiguas (sin medidas publicadas).

## Medidas de partida
| Pieza | Dato | Fuente |
|---|---|---|
| Cámara y émbolo | 121 mm de alto, hexágono 107; émbolo 134, Ø83 | help.aeropress.com |
| Boca de taza mínima | 70 mm (lo que va bajo el hexágono es menor) | help.aeropress.com |
| Tapa Flow Control | 3 × 3 × 1 pulgadas | aeropress.com |
| Prismo | Ø70 × 25 | Fellow, varias tiendas |
| Tapa normal, agitador, cuchara | 75 × 15–18; 78–80 × 116–165 × 5; Ø45 × 43 | tiendas (no coinciden del todo) |
| Filtro | Ø64–65 | aeropress.com y tiendas |

## Fabricación
4 piezas, sin soportes, tornillos ni pegamento. PETG de la Meseta (0,12 mm, 230 °C, 6 mm³/s) con velocidades nuevas, **sin probar**. Cuerpo 12 h 48 min, 150 g; bandeja + vaso + tapa 7 h 10 min, 110 g. Total **19 h 58 min, 260 g**. Opcional: 4 topes de silicona Ø8 × 2 mm.
Con las velocidades de la Meseta sin cambios eran 41 h 44 min y 305 g (faldón de 2,52). A 0,16 mm el cuerpo baja a 10 h 16 min.

## Texto comercial (borrador, usar cuando el ajuste esté probado)
**Andén.** Cada pieza de la AeroPress escurre y espera en su sitio.
- La cámara y el émbolo se secan por separado, o se guardan armados.
- La bandeja recoge el agua y sale por delante para vaciarla.
- Los filtros quedan cubiertos; la cuchara descansa sobre la tapa.

Medidas: 244 × 148 × 62 mm. Material: PETG. Cuidados: lavar a mano con agua tibia; no usar lavavajillas.
