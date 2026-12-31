#!/usr/bin/env bash
# ./render_sobre.sh S1 S2 …   (antes: python3 sobre.py S1 S2 …)
cd "$(dirname "$0")"; mkdir -p render
for k in "$@"; do python3 ../../scripts/render_producto.py stl/${k}_pieza_r.stl render/$k.png --extra stl/${k}_papel_r.stl:#FFFFFF --extra stl/${k}_panel_r.stl:#C9C9C4 --angulo 25 --elevacion 16 --distancia 2.0 --exposicion 1.5 --muestras 48 --ancho 1000 --alto 1060; done
