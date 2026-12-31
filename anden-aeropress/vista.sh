#!/usr/bin/env bash
# ./vista.sh borrador|final   -> render/ (uso, vacía, despiece)
set -euo pipefail
cd "$(dirname "$0")/.."; D=anden-aeropress; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "anden-aeropress"); import anden as a
T = os.environ["T"]; ps = a.piezas(); at = a.atrezo()
for n, m in {**ps, **at}.items(): a.malla(m).export(f"{T}/{n}.stl")
for n, v in (("bandeja", (0, -75, 0)), ("vaso", (0, 0, 62)), ("tapa", (0, 0, 92))): a.malla(ps[n].translate(v)).export(f"{T}/d_{n}.stl")
PY
N=${N:-#1C1C1C}; if [ "${1:-borrador}" = final ]; then O="--muestras 48 --ancho 1400 --alto 1200"; else O="--muestras 16 --ancho 900 --alto 780"; fi
P="--extra $T/bandeja.stl:$N --extra $T/vaso.stl:$N --extra $T/tapa.stl:$N"
A="--extra $T/aeropress.stl:#8A8A86 --extra $T/portafiltro.stl:#5C5C58 --extra $T/agitador.stl:#5C5C58 --extra $T/cuchara.stl:#5C5C58"
r() { s=$1; shift; python3 scripts/render_producto.py $T/cuerpo.stl $D/render/$s.png --color "$N" $O "$@" > $T/$s.log 2>&1 || tail -3 $T/$s.log; }
r uso $P $A --angulo ${ANG:--28} --elevacion 24 --distancia 2.7 --exposicion 1.1 & r vacia $P --angulo ${ANG:--28} --elevacion 36 --distancia 2.5 --exposicion 1.1 & wait
[ "${1:-}" = final ] && { r ficha_base $P $A --angulo -28 --elevacion 22 --distancia 3.7 --exposicion 1.1 --ancho 1200 --alto 1500 & }
r despiece --extra $T/d_bandeja.stl:$N --extra $T/d_vaso.stl:$N --extra $T/d_tapa.stl:$N --angulo -62 --elevacion 30 --distancia 2.9 --exposicion 1.1
wait
