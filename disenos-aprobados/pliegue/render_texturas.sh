#!/usr/bin/env bash
# Fotos de la exploración de texturas (antes: pliegue.py 02 y texturas.py).  ./render_texturas.sh [nombre ...]
cd "$(dirname "$0")"; mkdir -p render/texturas
una() { local l=stl/texturas/$1_02_laton.stl x=(); [ -f $l ] && x=(--extra $l:#B39256)
  python3 ../../scripts/render_producto.py stl/texturas/$1_02.stl render/texturas/$1.png --extra stl/uso/papel_02.stl:#FFFFFF "${x[@]}" \
    --angulo 22 --elevacion 18 --distancia 2.0 --exposicion 1.4 --muestras 24 --ancho 800 --alto 800 >/dev/null 2>&1 || echo "falló $1"; }
export -f una; printf '%s\n' ${@:-anillo linea aletas duelas moleteado corriente} | xargs -P4 -I{} bash -c 'una {}'; echo listo
