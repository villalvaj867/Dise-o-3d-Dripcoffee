#!/usr/bin/env bash
# Fotos de la alcancía (antes: python3 alcancia.py). Uso: ./render_fotos.sh [muestras]
cd "$(dirname "$0")"; mkdir -p render; t=$(mktemp -d); M=${1:-64}
r() { A=$(python3 escena.py $t/$1 $2); shift 2; python3 ../scripts/render_producto.py ${A/SALIDA/render/$1.png} --exposicion 1.3 --muestras $M --fondo "#E9E8E4" --acabado satin "${@:2}" >/dev/null 2>&1; }
r a "1203 --sin llave --monedas" alcancia_34 --angulo 24 --elevacion 14 --distancia 2.35 --ancho 1500 --alto 1400
r b "0 --despiece" alcancia_despiece --angulo 62 --elevacion 16 --distancia 2.5 --ancho 2000 --alto 1100
rm -rf $t
