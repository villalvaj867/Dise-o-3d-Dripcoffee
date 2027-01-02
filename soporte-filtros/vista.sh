#!/usr/bin/env bash
# ./vista.sh borrador|final carpeta_mallas [vistas...]   -> render/ (mallas: soporte_filtros.py carpeta)
set -euo pipefail
cd "$(dirname "$0")/.."; D=soporte-filtros; M=$1; T=$2; shift 2; Q=${*:-lleno pocos vacio lado}; N="#1C1C1C"; W="#F4EFE4"; mkdir -p $D/render
if [ $M = final ]; then O="--muestras 40 --ancho 1200 --alto 1050"; else O="--muestras 12 --ancho 720 --alto 630"; fi
r() { s=$1; shift; python3 scripts/render_producto.py $T/pieza.stl $D/render/$s.png --color "$N" --exposicion 1.1 $O "$@" > $T/$s.log 2>&1 || tail -3 $T/$s.log; }
for q in $Q; do case $q in
  lleno) r lleno --extra "$T/papel100.stl:$W" --angulo -28 --elevacion 22 --distancia 2.7 & ;;
  pocos) r pocos --extra "$T/papel8.stl:$W" --angulo -28 --elevacion 32 --distancia 2.7 & ;;
  vacio) r vacio --angulo -28 --elevacion 32 --distancia 2.5 & ;;
  lado) r lado --extra "$T/papel100.stl:$W" --angulo 80 --elevacion 10 --distancia 2.7 & ;;
esac; done; wait
