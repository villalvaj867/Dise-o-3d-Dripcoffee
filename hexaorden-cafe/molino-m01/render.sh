#!/usr/bin/env bash
cd "$(dirname "$0")"
R(){ python3 ../../scripts/render_producto.py stl/uso/M_molino_m01_panel.stl $1 --color "#5C5C58" --extra stl/uso/lengua.stl:#111111 "${@:2}" --acabado satin --muestras 28 --exposicion 1.5 --ancho 900 --alto 900 >/dev/null 2>&1 || echo "FALLO $1"; }
R render/con_molino.png --extra stl/uso/abierta.stl:#111111 --extra stl/uso/molino.stl:#B8B8B4 --extra stl/uso/negro.stl:#1A1A1A --distancia 1.8 --angulo 38 --elevacion 16 &
R render/vacia.png --extra stl/uso/cuerpo.stl:#111111 --distancia 1.5 --angulo 30 --elevacion 30 & wait
