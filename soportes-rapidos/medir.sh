#!/usr/bin/env bash
# Lamina los bocetos con el PETG probado para medir tiempo y gramos reales. ./medir.sh carpeta_salida
#   fina    capa 0,12, perfil del Andén · rapida  capa 0,20, mismo filamento probado (6 mm³/s) · caudal  capa 0,20 a 11 mm³/s y 250 °C (sin probar)
set -euo pipefail
cd "$(dirname "$0")/.."; S=soportes-rapidos/stl; O=$1; mkdir -p $O; REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
B=(--ajuste wall_loops=4 --ajuste reduce_crossing_wall=0 --ajuste "ironing_type=no ironing" --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=200
  --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000 --ajuste outer_wall_speed=60 --ajuste outer_wall_acceleration=1000 --ajuste top_surface_speed=60 --ajuste top_surface_acceleration=1000
  --ajuste initial_layer_infill_speed=30 --ajuste initial_layer_speed=20)
uno() { p=$1; v=$2; f=$O/$p-$v.3mf
  case $v in fina) A=();; rapida) A=(--ajuste layer_height=0.2);; caudal) A=(--ajuste layer_height=0.2 --ajuste filament_max_volumetric_speed=11 --ajuste nozzle_temperature=250);; esac
  python3 herramientas/proyecto_3mf.py $REF $f --placa "$p $v" --color "#111111" "${B[@]}" "${A[@]}" $S/$p.stl@128,128 > $O/$p-$v.txt
  t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$f" > log 2>&1) || { echo "$p $v"; cat "$t/result.json"; return 1; }
  cp "$t/plate_1.gcode" $O/$p-$v.gcode; rm -rf "$t"; }
export -f uno; export S O REF
for p in A_filtros B_posagotero C_molino D_tamper; do for v in ${V:-fina rapida}; do while [ "$(jobs -rp | wc -l)" -ge 4 ]; do wait -n; done; uno $p $v & done; done; wait
python3 herramientas/check_gcode.py $O/*.gcode
