#!/usr/bin/env bash
# Renders del sobre (antes: python3 filtros_k4.py [--01]). ./render_k4.sh [K4|K5]
cd "$(dirname "$0")"; k=${1:-K4}; U=$(ls stl/uso/${k}_*_vacio.stl); U=${U%_vacio.stl}; R="python3 ../../scripts/render_producto.py"
$R ${U}_vacio.stl render/${k}_lleno.png --extra ${U}_atrezo.stl:#FFFFFF --extra ${U}_panel.stl:#C9C9C4 --angulo 25 --elevacion 16 --distancia 1.95 --exposicion 1.5 --muestras 48 --ancho 900 --alto 1000 &
$R ${U}_vacio.stl render/${k}_vacio.png --extra ${U}_panel.stl:#C9C9C4 --angulo -32 --elevacion 22 --distancia 1.95 --exposicion 1.5 --muestras 48 --ancho 900 --alto 1000 &
wait
