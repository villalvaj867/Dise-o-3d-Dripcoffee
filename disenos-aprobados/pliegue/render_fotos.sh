#!/usr/bin/env bash
# Fotos de Pliegue (antes: pliegue.py y escena.py).  ./render_fotos.sh [duo|vacio|detras ...]
cd "$(dirname "$0")"; U=stl/uso; R="python3 ../../scripts/render_producto.py"; P="#FFFFFF"
duo()    { $R $U/duo_piezas.stl render/duo.png --extra $U/duo_papeles.stl:$P --angulo 20 --elevacion 17 --distancia 2.55 --exposicion 1.2 --muestras 40 --ancho 1920 --alto 1080; }
vacio()  { $R stl/pliegue_02.stl render/vacio.png --angulo -25 --elevacion 30 --distancia 2.15 --exposicion 1.35 --muestras 40 --ancho 900 --alto 900; }
detras() { $R stl/pliegue_02.stl render/detras.png --extra $U/papel_02.stl:$P --angulo 155 --elevacion 20 --distancia 2.35 --exposicion 1.2 --muestras 40 --ancho 900 --alto 900; }
frente() { $R stl/pliegue_02.stl render/frente.png --extra $U/papel_02.stl:$P --angulo 0 --elevacion 9 --distancia 2.35 --exposicion 1.2 --muestras 40 --ancho 900 --alto 900; }
for v in ${@:-duo vacio detras frente}; do $v >/dev/null 2>&1 || echo "falló $v"; done
