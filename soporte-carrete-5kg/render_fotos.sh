#!/usr/bin/env bash
# Fotos del soporte (antes: python3 soporte.py). Uso: ./render_fotos.sh [muestras] [foto ...]
cd "$(dirname "$0")"; mkdir -p render; M=${1:-32}; shift || true; u=stl/uso; B="#D9D6CE"; ROD="#F2541B"; ACE="#8A9096"
iz=(); de=(); for k in a b; do iz+=(--extra $u/rodillo_izq_$k.stl:$ROD --extra $u/rodamiento_izq_$k.stl:$ACE); de+=(--extra $u/rodillo_der_$k.stl:$ROD --extra $u/rodamiento_der_$k.stl:$ACE); done
f() { n=$1; shift; python3 ../scripts/render_producto.py $u/base.stl render/$n.png --color "$B" --fondo "#E9E8E4" --acabado satin --exposicion 1.1 --muestras $M "$@" >/dev/null 2>&1; }
c5=(--extra $u/carrete_5kg_tapas.stl:#2A2B2E --extra $u/carrete_5kg_hilo.stl:#111214); c1=(--extra $u/carrete_1kg_tapas.stl:#2A2B2E --extra $u/carrete_1kg_hilo.stl:#111214)
for x in ${@:-montado despiece 5kg 1kg}; do case $x in
  montado)  f soporte_montado "${iz[@]}" "${de[@]}" --angulo 32 --elevacion 32 --distancia 2.75 --ancho 1400 --alto 950;;
  despiece) f soporte_despiece "${iz[@]}" --extra $u/despiece_mitades.stl:$ROD --extra $u/despiece_rodamientos.stl:$ACE --extra $u/despiece_union.stl:#2F6F73 --angulo 118 --elevacion 24 --distancia 2.6 --ancho 1500 --alto 1100;;
  5kg)      f soporte_carrete_5kg "${iz[@]}" "${de[@]}" "${c5[@]}" --angulo 32 --elevacion 16 --distancia 2.5 --ancho 1200 --alto 1200;;
  1kg)      f soporte_carrete_1kg "${iz[@]}" "${de[@]}" "${c1[@]}" --angulo 32 --elevacion 18 --distancia 2.5 --ancho 1200 --alto 1000;;
esac; done
