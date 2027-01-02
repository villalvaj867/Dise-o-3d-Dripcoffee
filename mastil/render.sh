#!/usr/bin/env bash
# Fotos (render/): Vector sin base (uso, atras, pie, todo), Vector con base, V60, Origami y el soporte solo. Antes: comprobar.py y escena.py. render.sh [foto ...]
cd "$(dirname "$0")"; mkdir -p render; U=stl/uso
r() { local n=$1 p=$2; shift 2; python3 ../scripts/render_producto.py $U/$p.stl render/$n.png --acabado mate --exposicion 1.5 --muestras ${MUESTRAS:-40} --ancho 1000 --alto ${ALTO:-1150} "$@" >/dev/null 2>&1; echo "$n"; }
BAL="--extra $U/balanza.stl:#CFCEC9 --extra $U/pantalla.stl:#5C5C58"; VEC="--extra $U/vector.stl:#2B2B2B --extra $U/vector_acero.stl:#C9C7C2"; JAR="--extra $U/jarra.stl:#77736B"
uso()     { r uso nucleo $BAL $VEC $JAR --angulo 30 --elevacion 13 --distancia 2.15; }
atras()   { r atras nucleo $BAL $VEC $JAR --angulo 212 --elevacion 18 --distancia 2.15; }
base()    { r base nucleo_bajo $BAL --extra $U/vector_base.stl:#2B2B2B --extra $U/vector_base_acero.stl:#C9C7C2 $JAR --angulo 30 --elevacion 16 --distancia 2.15; }
v60()     { r v60 nucleo_bajo $BAL $JAR --extra $U/v60.stl:#FFFFFF --angulo 30 --elevacion 16 --distancia 2.15; }
origami() { r origami nucleo $BAL $JAR --extra $U/origami.stl:#FFFFFF --angulo 30 --elevacion 16 --distancia 2.15; }
solo()    { r solo nucleo $BAL --angulo 24 --elevacion 34 --distancia 2.15; }
pie()     { r pie nucleo_pie $BAL $VEC $JAR --angulo 30 --elevacion 18 --distancia 2.2; }
todo()    { r todo acc_todo $BAL $VEC $JAR --extra $U/acc_meseta.stl:#111111 --extra $U/acc_utensilios.stl:#8E8B84 --angulo ${ANG:--26} --elevacion ${ELE:-20} --distancia 2.1; }
for f in ${@:-uso atras base v60 origami solo pie todo}; do $f; done
