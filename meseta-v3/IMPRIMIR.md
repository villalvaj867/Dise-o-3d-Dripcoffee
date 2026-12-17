# Cómo imprimir — Meseta v3

Revisión rápida antes de imprimir: **`meseta-v3/hoja_impresion_capa008.png`** (bandeja, corte de capas, datos y qué vigilar).

## Impresión actual: prueba x1, capa 0,08 mm

| Archivo | Para qué |
|---|---|
| `gcode/Meseta-v3-PRUEBA-x1-CC2-CAPA008-laminado.3mf` | Abrir en ElegooSlicer y enviar (lleva vista previa y miniatura) |
| `gcode/Meseta-v3-PRUEBA-x1-CC2-CAPA008.gcode` | G-code puro, para memoria USB |

**Datos:** 6 h 14 min · 37,0 g · 434 capas · PETG 230 °C (245 °C la primera) · PEI texturizado 65 °C · sin soportes · cuerpo + pomo en la misma placa.

**Qué cambió respecto a la prueba anterior (0,12 mm, 5 h 05 min):**
- Capa de 0,12 → 0,08 mm (el mínimo del perfil CC2 con boquilla 0,4).
- Pieles: 9 superiores / 7 inferiores, con el mismo grosor que antes (0,72 / 0,68 mm).
- Relleno interior cada 2 capas (no se ve; ahorra ~1 h).
- Geometría (sin logo, núcleo macizo), temperatura, anti-hilos y ventilador: **iguales**.

**Qué vigilar:**
1. **Primera capa** (≈ 2 min): líneas lisas, pegadas y sin huecos sobre el PEI texturizado.
2. **Hilos entre las aletas**: con un 50 % más de capas hay más cambios de capa. Si aparecen, cambia **una cosa a la vez**: filamento seco → 225 °C → retracción 1,2 mm.
3. **Aletas**: al terminar, dóblalas suavemente con la mano. Si alguna se abre entre capas, el siguiente ajuste es bajar el ventilador máximo a 60 %.
4. **Rosca**: el pomo debe entrar suave y hasta el tope, sin forzar.
5. **Comparar con la prueba de 0,12 mm**: escalones en la cara inclinada y en los chaflanes.

## Pasos generales (cualquier G-code de este repo)

### Antes
1. **Filamento seco**: PETG secado a 65 °C 6–8 h (deshidratador o secador de filamento; nunca horno de cocina ni microondas). Guardado en bolsa con desecante.
2. **Cama PEI texturizada** puesta (el G-code está laminado para esa cama; con la lisa, el PETG necesita pegamento en barra y otro laminado).
3. **Limpiar la cama**: agua con jabón o alcohol isopropílico, sin tocarla con los dedos después.
4. **PETG cargado** en la impresora (el G-code no cambia de filamento).
5. Cama despejada: la línea de purga va por el frente (y ≈ 0, x 82–127).

### Enviar el trabajo (elige una forma)
- **Desde ElegooSlicer por red**: abre el `…-laminado.3mf` → pestaña de previsualización → comprueba que muestra 434 capas y 6 h 14 min → botón de imprimir/enviar a la impresora conectada.
- **Con memoria USB** (si la usas con tu CC2): copia el `.gcode` a la memoria, conéctala a la impresora y elígelo en la pantalla.
- **No relamines** el `.gcode` ni cambies ajustes en la pantalla de la impresora: el perfil ya va dentro.

### Durante
- Mira la **primera capa** entera antes de irte.
- La CC2 calienta la cama a 65 °C, mide la malla de la cama y hace la línea de purga: es normal que tarde unos minutos en empezar.

### Después
1. Deja **enfriar la cama** antes de retirar las piezas (el PETG se suelta solo al enfriarse; flexiona la placa, no hagas palanca con espátula sobre el PEI).
2. Hilos finos: un pase rápido de **pistola de calor** (el agua no los quita).
3. Enrosca el pomo en el cuerpo y prueba en un V60.
4. Apunta el resultado en `print-log.json`: fecha, G-code, filamento, resultado y qué cambiarías.
