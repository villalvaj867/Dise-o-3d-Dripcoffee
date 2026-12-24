#!/usr/bin/env bash
# Las piezas con seguro integrado; la lengüeta en blanco solo para que se vea (se imprime en una sola pieza).
cd "$(dirname "$0")"; mkdir -p render
uno() { k=$1; shift; o=$1; shift; python3 ../../scripts/render_producto.py stl/uso/${k}_panel.stl render/$o.png --color "#5C5C58" --extra stl/uso/${k}_cuerpo.stl:#111111 --extra stl/uso/${k}_lengua.stl:#FFFFFF \
  --acabado satin --muestras 28 --exposicion 1.5 --ancho 800 --alto 800 "$@" >/dev/null 2>&1 || echo "FALLO $o"; }
uno J1_jota_seguro J1_jota_seguro --distancia 1.7 --angulo 35 --elevacion 12 &
uno J2_doble_seguro J2_doble_seguro --distancia 1.7 --angulo 35 --elevacion 12 & wait
uno J3_clavijas_seguro J3_clavijas_seguro --distancia 1.7 --angulo 35 --elevacion 12 &
uno K2_filtros_seguro K2_filtros_seguro --distancia 1.8 --angulo 28 --elevacion 18 & wait
uno F_balanza_seguro F_balanza_seguro --distancia 1.7 --angulo 28 --elevacion 32
