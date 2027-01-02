#!/usr/bin/env bash
# ./vista.sh borrador|final carpeta_mallas   -> render/ (bocetos en uso, con objetos genéricos en gris)
set -euo pipefail
cd "$(dirname "$0")/.."; D=soportes-rapidos; T=$2; N="#1C1C1C"; G="#A6A6A1"; W="#FAF8F2"; mkdir -p $D/render
if [ $1 = final ]; then O="--muestras 40 --ancho 1000 --alto 1000"; else O="--muestras 12 --ancho 640 --alto 640"; fi
r() { n=$1; s=$2; shift 2; python3 scripts/render_producto.py $T/$n.stl $D/render/$s.png --color "$N" --exposicion 1.1 $O "$@" > $T/$s.log 2>&1 || tail -3 $T/$s.log; }
r A_filtros A --extra "$T/A_filtros__papel.stl:$W" --angulo 28 --elevacion 18 --distancia 2.35 &
r B_posagotero B --extra "$T/B_posagotero__gotero.stl:$G" --angulo 30 --elevacion 16 --distancia 2.5 &
r C_molino C --extra "$T/C_molino__cuerpo.stl:$G" --extra "$T/C_molino__mango.stl:#6A6A66" --angulo 30 --elevacion 20 --distancia 2.2 &
r D_tamper D --extra "$T/D_tamper__tamper.stl:$G" --extra "$T/D_tamper__distribuidor.stl:$G" --angulo 28 --elevacion 28 --distancia 2.4 &
wait
for k in A_filtros B_posagotero C_molino D_tamper; do r $k ${k%%_*}_sola --angulo 28 --elevacion 34 --distancia 2.5 & done
wait
