#!/usr/bin/env bash
# SOLO=uso ./render.sh → solo la foto en uso
# Fotos de las tres formas (render/): en uso, con dripper, taza y báscula de atrezo, y solas. render.sh [forma ...]
cd "$(dirname "$0")"; mkdir -p render; U=stl/uso
r() { local n=$1 p=$2; shift 2; python3 ../scripts/render_producto.py $U/$p.stl render/$n.png --acabado mate --exposicion 1.5 --muestras ${MUESTRAS:-40} --ancho 1000 --alto 1150 "$@" >/dev/null 2>&1; echo "$n"; }
for f in ${@:-cinta boveda biombo}; do
  r ${f}_uso $f --extra $U/${f}_dripper.stl:#FFFFFF --extra $U/${f}_taza.stl:#E9E7E1 --extra $U/${f}_bascula.stl:#9A9A96 --angulo 28 --elevacion 14 --distancia 2.15 &
  [ "${SOLO:-}" = uso ] || r ${f}_sola $f --angulo 32 --elevacion 24 --distancia 2.5 & wait
done
