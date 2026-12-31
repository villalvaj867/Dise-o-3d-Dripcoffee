#!/usr/bin/env bash
# Renders del sobre K4 (antes: python3 filtros_k4.py). ./render_k4.sh
cd "$(dirname "$0")"; U=stl/uso/K4_sobre_seguro; R="python3 ../../scripts/render_producto.py"
$R ${U}_vacio.stl render/K4_lleno.png --extra ${U}_atrezo.stl:#FFFFFF --extra ${U}_panel.stl:#C9C9C4 --angulo 25 --elevacion 16 --distancia 1.95 --exposicion 1.5 --muestras 48 --ancho 900 --alto 1000 &
$R ${U}_vacio.stl render/K4_vacio.png --extra ${U}_panel.stl:#C9C9C4 --angulo -32 --elevacion 22 --distancia 1.95 --exposicion 1.5 --muestras 48 --ancho 900 --alto 1000 &
wait
