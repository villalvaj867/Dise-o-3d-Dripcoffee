#!/usr/bin/env bash
# Fotos de la línea (render/). Los objetos grises (portafiltro, papel, agujas) son atrezo.
cd "$(dirname "$0")"; mkdir -p render; U=stl/uso
r() { local n=$1 p=$2; shift 2; python3 ../scripts/render_producto.py $U/$p.stl render/$n.png --acabado mate --exposicion 1.5 --muestras 40 --ancho 1000 --alto 1000 "$@" >/dev/null 2>&1; echo "$n"; }
M=#B8B8B4; K=#2A2A2A
r valle valle_negro --extra $U/valle_papel.stl:#F4F2EC --distancia 2.35 & r surco surco_negro --extra $U/surco_herramienta.stl:#111111 --extra $U/surco_agujas.stl:$M --distancia 2.4 --elevacion 18 & wait
r istmo istmo_abierta --distancia 2.6 --elevacion 45 --angulo 20 & r cuenca cuenca_negro --distancia 2.4 --elevacion 38 --angulo -40 & wait
r crater crater_negro --extra $U/crater_metal.stl:$M --extra $U/crater_mango.stl:$K --distancia 2.4 & r cauce cauce_negro --extra $U/cauce_metal.stl:$M --extra $U/cauce_mango.stl:$K --distancia 2.4 & wait
r estrato estrato_todo --distancia 2.4 --elevacion 18 & r valle_atras valle_negro --extra $U/valle_papel.stl:#F4F2EC --distancia 2.35 --angulo 215 & wait
python3 ../scripts/render_producto.py $U/valle_negro.stl render/valle_ficha.png --acabado mate --exposicion 1.5 --muestras 64 --ancho 1200 --alto 1500 --distancia 3.4 --extra $U/valle_papel.stl:#F4F2EC >/dev/null 2>&1; echo ficha
