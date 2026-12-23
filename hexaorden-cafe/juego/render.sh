#!/usr/bin/env bash
# Cada accesorio en el panel con su tope (en blanco para que se vea; se imprime del color que quieras).
cd "$(dirname "$0")"
uno() { python3 ../../scripts/render_producto.py stl/uso/$1_panel.stl render/$1.png --color "#5C5C58" --extra stl/$1.stl:#111111 --extra stl/uso/$1_tope.stl:#FFFFFF \
  --acabado satin --muestras 32 --exposicion 1.5 --ancho 900 --alto 900 --distancia 1.9 --angulo 28 --elevacion 32 >/dev/null 2>&1; }
export -f uno
printf '%s\n' ${@:-E_balanza_mini F_balanza_normal G_filtros_cesta H_cucharas_cata I_pinza_bolsa J1_gancho_jota J2_gancho_doble J3_clavijas} | xargs -P 2 -I{} bash -c 'uno {}'
echo renders listos
