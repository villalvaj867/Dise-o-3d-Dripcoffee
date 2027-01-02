#!/usr/bin/env bash
# Fotos: uso en los dos esquemas de color (A caja azul, B caja negra), abierta con llave. Uso: ./render_fotos.sh [muestras] [lado]
set -euo pipefail
cd "$(dirname "$0")"; M=${1:-48}; L=${2:-1400}; T=$(mktemp -d)
foto() { n=$1; op=$2; shift 2; A=$(python3 escena.py "$T/$n" $op); python3 ../scripts/render_producto.py ${A/SALIDA/render/$n.png} --fondo "#EDEBE6" --acabado satin --muestras $M --ancho $L --alto $L "$@" >/dev/null 2>&1; }
export ESQUEMA
for ESQUEMA in A B; do foto uso_$ESQUEMA "--monedas" --exposicion 1.0 --angulo 24 --elevacion 32 --distancia 2.35; done
ESQUEMA=A; foto abierta "--abierta --llave" --exposicion 1.0 --angulo 30 --elevacion 42 --distancia 2.6
rm -rf "$T"
