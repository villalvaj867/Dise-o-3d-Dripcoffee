#!/usr/bin/env bash
cd "$(dirname "$0")"; mkdir -p render
R(){ python3 ../../scripts/render_producto.py stl/uso/N_mango_m01_panel.stl $1 --color "#5C5C58" --extra stl/uso/cuerpo.stl:#111111 "${@:2}" --acabado satin --muestras 28 --exposicion 1.5 --ancho 900 --alto 900 >/dev/null 2>&1 || echo "FALLO $1"; }
R render/con_mango.png --extra stl/uso/metal.stl:#B8B8B4 --extra stl/uso/pomo.stl:#7A5236 --distancia 1.8 --angulo -32 --elevacion 16 &
R render/vacio.png --distancia 1.3 --angulo -32 --elevacion 28 & wait
