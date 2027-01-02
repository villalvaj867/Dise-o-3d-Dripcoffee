#!/usr/bin/env bash
# Fotos de las propuestas (antes: volcan.py).  ./render.sh [pieza ...]
cd "$(dirname "$0")"; mkdir -p render
una() { python3 ../../scripts/render_producto.py stl/$1_02.stl render/$1_$5.png --extra stl/$1_02_papel.stl:#FFFFFF --angulo $2 --elevacion $3 --distancia $4 --exposicion 1.4 --muestras 20 --ancho $6 --alto $6 >/dev/null 2>&1 || echo "falló $1"; }
export -f una; for k in ${@:-chimborazo chimborazo_nevado cotopaxi cotopaxi_nevado}; do echo "$k 28 15 2.0 34 760"; echo "$k 0 6 2.0 frente 760"; done | xargs -P4 -L1 bash -c 'una $0 $1 $2 $3 $4 $5'; echo listo
