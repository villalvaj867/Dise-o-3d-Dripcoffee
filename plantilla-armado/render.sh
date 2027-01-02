#!/usr/bin/env bash
# Renders del kit. Uso: ./render.sh [muestras]
set -euo pipefail
cd "$(dirname "$0")/.."; R=plantilla-armado/render; M=${1:-96}; AZ="#0E3BA8"; MA="#E3CDA4"
(cd plantilla-armado && python3 escena.py)
r() { python3 scripts/render_producto.py "$@" --muestras $M --acabado satin --exposicion 1.2 > /dev/null 2>&1; }
r $R/escena_kit.stl $R/kit.png --color $AZ --ancho 1600 --alto 1000 --angulo -8 --elevacion 24 --distancia 2.3 &
r $R/escena_mueble_piezas.stl $R/mueble.png --color $AZ --extra $R/escena_mueble_tableros.stl:$MA --ancho 1000 --alto 1200 --angulo 28 --elevacion 14 --distancia 2.7 &
wait; rm -f $R/escena_detalle_*.stl
