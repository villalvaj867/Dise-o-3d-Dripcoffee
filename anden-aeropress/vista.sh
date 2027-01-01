#!/usr/bin/env bash
# ./vista.sh borrador|final   -> render/ (uso, vacía, despiece)
set -euo pipefail
cd "$(dirname "$0")/.."; D=anden-aeropress; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "anden-aeropress"); import anden as a
T = os.environ["T"]; ps = a.piezas(); at = a.atrezo()
for n, m in {**ps, **at}.items(): a.malla(m).export(f"{T}/{n}.stl")
for n, v in (("bandeja", (0, -85, 0)), ("vaso", (0, 0, 66)), ("tapa", (0, 0, 96))): a.malla(ps[n].translate(v)).export(f"{T}/d_{n}.stl")
PY
N=${N:-#1C1C1C}; if [ "${1:-borrador}" = final ]; then O="--muestras 40 --ancho 1300 --alto 1120"; else O="--muestras 16 --ancho 900 --alto 780"; fi
P="--extra $T/bandeja.stl:$N --extra $T/vaso.stl:$N --extra $T/tapa.stl:$N"
A="--extra $T/camara.stl:#9A9A95 --extra $T/embolo.stl:#9A9A95 --extra $T/sello.stl:#2A2A2A --extra $T/portafiltro.stl:#5C5C58 --extra $T/agitador.stl:#5C5C58 --extra $T/cuchara.stl:#5C5C58"
r() { s=$1; shift; python3 scripts/render_producto.py $T/cuerpo.stl $D/render/$s.png --color "$N" $O "$@" > $T/$s.log 2>&1 || tail -3 $T/$s.log; }
r uso $P $A --angulo ${ANG:--18} --elevacion 24 --distancia 2.7 --exposicion 1.1 & r vacia $P --angulo ${ANGV:--8} --elevacion ${ELV:-44} --distancia 2.3 --exposicion 1.1 & wait
[ "${1:-}" = final ] && { r ficha_base $P $A --angulo -18 --elevacion 24 --distancia 3.5 --exposicion 1.1 --ancho 1200 --alto 1500 & }
r despiece --extra $T/d_bandeja.stl:$N --extra $T/d_vaso.stl:$N --extra $T/d_tapa.stl:$N --angulo -48 --elevacion 32 --distancia 2.9 --exposicion 1.1
wait
