#!/usr/bin/env bash
# Fotos: con llaveros (atrezo), vacío y despiece. Uso: ./render_fotos.sh [muestras] [lado]
set -euo pipefail
cd "$(dirname "$0")"; M=${1:-40}; L=${2:-1400}; T=$(mktemp -d); mkdir -p render
foto() { n=$1; op=$2; shift 2; A=$(python3 escena.py "$T/$n" $op); python3 ../scripts/render_producto.py ${A/SALIDA/render/$n.png} --fondo "#F2F2F0" --acabado mate --exposicion 1.3 --muestras $M --ancho $L --alto $L "$@" >/dev/null 2>&1; }
foto con_llaveros "--llaveros" --angulo 20 --elevacion 9 --distancia 2.15
foto vacio "" --angulo 20 --elevacion 16 --distancia 2.15
foto despiece "--despiece" --angulo 20 --elevacion 14 --distancia 2.2
rm -rf "$T"
