#!/usr/bin/env bash
# Placa llena de cada boceto, capa 0,20, para saber cuántas salen y en cuánto tiempo.  ./placas.sh carpeta_salida
set -euo pipefail
cd "$(dirname "$0")/.."; S=soportes-rapidos/stl; O=$1; mkdir -p $O; REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
B=(--ajuste wall_loops=4 --ajuste layer_height=0.2 --ajuste reduce_crossing_wall=0 --ajuste "ironing_type=no ironing" --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=200
  --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000 --ajuste outer_wall_speed=60 --ajuste outer_wall_acceleration=1000 --ajuste top_surface_speed=60 --ajuste top_surface_acceleration=1000
  --ajuste initial_layer_infill_speed=30 --ajuste initial_layer_speed=20)
uno() { p=$1; shift; f=$O/placa_$p.3mf; a=(); for q in "$@"; do a+=("$S/$p.stl@$q"); done
  python3 herramientas/proyecto_3mf.py $REF $f --placa "$p x$#" --color "#111111" "${B[@]}" "${a[@]}" > $O/placa_$p.txt
  t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$f" > log 2>&1) || { echo "$p"; cat "$t/result.json"; return 1; }
  cp "$t/plate_1.gcode" $O/placa_$p-x$#.gcode; rm -rf "$t"; }
A=(); for i in $(seq 0 $((${NA:-7}-1))); do A+=(128,$((64+i*${PASO:-24}))); done
uno A_filtros "${A[@]}" & uno B_posagotero 76,82 180,82 76,186 180,186 & uno C_molino 76,82 180,82 76,186 180,186 & uno D_tamper 72,66 72,134 72,202 & wait
python3 herramientas/check_gcode.py $O/placa_*.gcode
