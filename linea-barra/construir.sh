#!/usr/bin/env bash
# Línea de barra: modelo → proyectos 3MF → G-code. Perfil: el PETG de la Órbita (el de la cuna V60, ya impreso) con
# capa 0,16 (pieles del mismo grosor) y 3 paredes; sin soportes. No cambia temperaturas, anti-hilos ni caudal.
set -euo pipefail
cd "$(dirname "$0")"; [ "${1:-}" = "--laminar" ] || python3 linea.py
REF=../orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf; T=$(mktemp -d); mkdir -p gcode proyectos
AJ=(--ajuste layer_height=0.16 --ajuste top_shell_layers=5 --ajuste bottom_shell_layers=4 --ajuste wall_loops=3)
hacer() { # nombre, ajustes extra, piezas...
  local n=$1 x=$2; shift 2; [ -z "$SOLO" ] || [ "$SOLO" = "$n" ] || return 0
  python3 ../herramientas/proyecto_3mf.py $REF "proyectos/Dripcoffee-$n-PETG-CC2.3mf" --placa "$n" --color "#111111" "${AJ[@]}" $x "$@" >/dev/null
  local P="$PWD/proyectos/Dripcoffee-$n-PETG-CC2.3mf" G="$PWD/gcode"; mkdir -p "$T/$n"
  (cd "$T/$n" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$P" > log.txt 2>&1 \
     && cp plate_1.gcode "$G/$n-PETG-CC2.gcode" && cp laminado.3mf "$G/$n-PETG-CC2-laminado.3mf") || { echo "FALLO $n"; tail -5 "$T/$n/log.txt"; }
}
s=stl; SOLO=${2:-}     # construir.sh --laminar Valle → solo esa pieza
hacer Istmo   "--ajuste wall_loops=5" $s/istmo.stl@128,128 & 
hacer Valle   "--ajuste layer_height=0.20 --ajuste top_shell_layers=4 --ajuste bottom_shell_layers=3" $s/valle.stl@128,128 &
hacer Surco   "" $s/surco_peana.stl@100,128 $s/surco_mango.stl@160,128 $s/surco_tapon.stl@190,128 & wait
hacer Crater  "" $s/crater.stl@128,128 &
hacer Cauce   "" $s/cauce.stl@128,128 &
hacer Cuenca  "" $s/cuenca.stl@128,128 & wait
hacer Estrato-x4 "" $s/estrato_piso.stl@60,100 $s/estrato_piso.stl@125,100 $s/estrato_piso.stl@60,165 $s/estrato_piso.stl@125,165 $s/estrato_tapa.stl@190,100 $s/estrato_base.stl@196,178 &
hacer Estrato-PRUEBA "" $s/estrato_piso.stl@75,128 $s/estrato_tapa.stl@140,100 $s/estrato_base.stl@175,175 & wait
rm -rf "$T"
