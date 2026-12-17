#!/usr/bin/env bash
# Fotos de producto de la Meseta v3 en estética Dripcoffee (BRAND.md). Ejecutar desde la raíz del repo.
set -e
python3 meseta-v3/ensamble_render.py
E=meseta-v3/stl/meseta_v3_ensamble_uso.stl
D=meseta-v3/stl/meseta_v3_despiece_uso.stl
O=meseta-v3/render
R="python3 scripts/render_producto.py"
C="--acabado satin --muestras 64 --ancho 1600 --alto 1600 --exposicion 1.5"
$R $E $O/meseta_v3_negro_34.png      --color "#111111" $C --distancia 2.5
$R $E $O/meseta_v3_negro_frontal.png --color "#111111" $C --distancia 2.6 --angulo 0 --elevacion 6
$R $E $O/meseta_v3_negro_cenital.png --color "#111111" $C --distancia 2.4 --angulo 10 --elevacion 78
$R $D $O/meseta_v3_negro_despiece.png --color "#111111" $C --distancia 2.4 --elevacion 20
$R $E $O/meseta_v3_blanco_34.png     --color "#F4F3EF" $C --distancia 2.5 --exposicion 0.2
# Foto 4:5 para la ficha (la pieza centrada, con aire arriba y abajo para el texto)
$R $E $O/meseta_v3_negro_ficha_4x5.png --color "#111111" --acabado satin --muestras 64 --ancho 1600 --alto 2000 --exposicion 1.5 --distancia 3.6
python3 meseta-v3/ficha_meseta.py $O/meseta_v3_negro_ficha_4x5.png $O/meseta_v3_ficha_4x5.png
