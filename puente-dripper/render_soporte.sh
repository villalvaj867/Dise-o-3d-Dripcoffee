#!/usr/bin/env bash
# Fotos de la ronda 2 (render/): trípode con patas cortas y largas y soporte en C, en uso y solos. render_soporte.sh [foto ...]
cd "$(dirname "$0")"; mkdir -p render; U=stl/uso
r() { local n=$1 p=$2; shift 2; python3 ../scripts/render_producto.py $U/$p.stl render/$n.png --acabado mate --exposicion 1.5 --muestras ${MUESTRAS:-40} --ancho 1000 --alto 1150 "$@" >/dev/null 2>&1; echo "$n"; }
tripode_uso() { r tripode_uso tripode --extra $U/tripode_dripper.stl:#FFFFFF --extra $U/tripode_taza.stl:#E9E7E1 --extra $U/tripode_bascula.stl:#9A9A96 --angulo 20 --elevacion 13 --distancia 2.15; }
largo_uso()   { r largo_uso largo --extra $U/largo_dripper.stl:#FFFFFF --extra $U/largo_vaso.stl:#E9E7E1 --angulo 20 --elevacion 13 --distancia 2.15; }
c_uso()       { r c_uso c --extra $U/c_dripper.stl:#FFFFFF --extra $U/c_taza.stl:#E9E7E1 --extra $U/c_bascula.stl:#9A9A96 --angulo 38 --elevacion 13 --distancia 2.15; }
tripode_sola() { r tripode_sola tripode --angulo 24 --elevacion 26 --distancia 2.5; }
tripode_bicolor() { r tripode_bicolor tripode_patas --extra $U/tripode_placa.stl:#FFFFFF --angulo 24 --elevacion 26 --distancia 2.5; }
c_sola()      { r c_sola c --angulo 38 --elevacion 24 --distancia 2.5; }
for f in ${@:-tripode_uso largo_uso c_uso tripode_sola tripode_bicolor c_sola}; do $f; done
