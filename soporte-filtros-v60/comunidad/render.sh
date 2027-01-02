#!/usr/bin/env bash
# Fotos de la ronda «comunidad» (antes: conceptos.py).  ./render.sh [nombre ...]
cd "$(dirname "$0")"; mkdir -p render
una() { local a=$2 e=$3 d=$4; python3 ../../scripts/render_producto.py stl/$1_02.stl render/$1_$5.png --extra stl/$1_02_papel.stl:#FFFFFF --angulo $a --elevacion $e --distancia $d --exposicion 1.4 --muestras 24 --ancho $6 --alto $6 >/dev/null 2>&1 || echo "falló $1"; }
export -f una; for k in ${@:-gota cumbre silueta}; do echo "$k 28 15 2.1 34 800"; echo "$k 0 6 2.2 frente 560"; done | xargs -P4 -L1 bash -c 'una $0 $1 $2 $3 $4 $5'; echo listo
