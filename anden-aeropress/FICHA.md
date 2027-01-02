# Andén v2.1 — estación de mesa para AeroPress

**Aprobado como diseño final el 2027-01-02.** Guardado; por ahora no se vende: tarda 15 h 36 min en imprimirse. AeroPress es marca de AeroPress, Inc.; producto compatible, no oficial.

## Función
- **Gesto**: después de enjuagar, cada pieza se deja en un sitio donde escurre; en la siguiente taza se toma con una mano, sin mover las demás.
- **Criterio de éxito**: entran la cámara, el émbolo, la tapa, el agitador, la cuchara y los filtros; el agua queda en la bandeja; los filtros quedan secos.
- **Límite**: poner la AeroPress ya enjuagada. El PETG se ablanda a 75–80 °C.

## Auditoría de uso (2027-01-01)
Hecha en 3D con medidas publicadas; `python3 anden.py` la repite. **Falta comprobarla con una AeroPress real** (plantilla de ajuste).

| Caso | v1 (202 × 124) | v2.1 (244 × 148) |
|---|---|---|
| Cámara | sí | sí, con el hexágono girado en cualquier posición |
| Émbolo | solo metido en la cámara: no se seca por separado | aro propio, de pie con el sello al aire |
| AeroPress armada | sí | sí, y queda un aro libre |
| Tapa normal 75 × 18 | sí, juego de 1 mm en el aro | sí, juego de 4 mm |
| Flow Control 76,2 × 25,4 y Prismo 70 × 25 | **no** caben en la ranura; la Flow Control tampoco en el aro | sí, en la ranura y puestas en la cámara |
| Agitador, pala de 30 a 45 | sí | sí |
| Filtros | 36,5 mm de pila | 42,8 mm (la caja de 350 mide 43 por fuera; la AeroPress trae 100) |
| Tirador de la bandeja | 7,5 mm: no entra la yema | 15,5 mm |
| Goteo de los huecos | sin revisar | todo cae dentro de la bandeja, margen ≥ 1,9 mm (en la v2, el 13 % del borde de la cámara goteaba fuera) |
| Empuje a 150 mm de alto | vuelca a 0,8 N, antes de deslizar | desliza antes de volcar: 1,3 N contra 1,4 N con todo puesto; con solo la AeroPress armada a un lado queda al límite (1,2 y 1,2) |

Espacio para la mano en v2.1: cámara–émbolo 60 mm, cuchara–cámara 25, cuchara–émbolo 31, tapa–cámara 20.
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

## Palabras guía (v2.1)
Montserrat ExtraBold grabada 0,4–0,5 mm, en la superficie donde apoya o se recuesta cada pieza: con la pieza puesta quedan tapadas al 100 % vistas de frente (CUCHARA, al 89 %; cálculo de rayos).
| Palabra | Dónde |
|---|---|
| CÁMARA, ÉMBOLO | embocadura a 45° de cada aro, lado del fondo. Los aros son distintos: Ø79 y Ø70; en el segundo el borde del émbolo (Ø83) se centra solo en el cono |
| TAPA, PALETA | plano a 45° detrás de cada ranura |
| CUCHARA | tapa de filtros, dentro del aro |
| FILTROS | fondo del vaso |

Relieve comprobado reconstruyendo las letras desde las trayectorias del G-code: todas se leen, trazo mínimo 0,68 mm.

## Fabricación
4 piezas, sin soportes, tornillos ni pegamento. PETG de la Meseta (0,12 mm, 230 °C, 6 mm³/s) con velocidades propias, **sin probar**. Opcional: 4 topes de silicona Ø8 × 2 mm.

| | v2 | v2.1 |
|---|---|---|
| Cuerpo | 12 h 48, 149,5 g | 10 h 00, 116,7 g |
| Bandeja + vaso + tapa | 7 h 10, 110,4 g | 5 h 36, 88,6 g |
| **Total** | **19 h 58, 260 g** | **15 h 36, 205 g** (−22 % tiempo, −21 % material) |

Dónde está el ahorro (todo oculto en uso): viajes rectos por dentro (con `reduce_crossing_wall` la boquilla seguía los listones: +1 h 48 y 242 m de viaje por fuera de la cara vista; sin él, 1,5 m);
faldón de 1,26 con 16 costillas y dobladillo de 2,5 (cálculo de placa: cede 2,6 mm con 15 N; el de 1,68 liso, 4,3); alto 57 en vez de 62; bandeja de 1,28 con canales; vaso de 1,26; primera capa de la placa 2 a 30 mm/s.
Lo que no se tocó: capa 0,12, pared exterior 60 mm/s a 1000 mm/s², cubierta (3,6 mm, primera capa a 15 mm/s) y tapa planchada.
Siguiente ahorro posible: capa 0,16 en el cuerpo (unas 2 h menos). La prueba previa trae una esquina de cada una para decidirlo a la vista.

## Texto comercial (borrador, usar cuando el ajuste esté probado)
**Andén.** Cada pieza de la AeroPress escurre y espera en su sitio.
- La cámara y el émbolo se secan por separado, o se guardan armados.
- La bandeja recoge el agua y sale por delante para vaciarla.
- Los filtros quedan cubiertos; la cuchara descansa sobre la tapa.
- Cada sitio lleva grabado su nombre, que se oculta al colocar la pieza.

Medidas: 244 × 148 × 57 mm. Material: PETG. Cuidados: lavar a mano con agua tibia; no usar lavavajillas.
