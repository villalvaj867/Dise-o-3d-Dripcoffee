#!/usr/bin/env bash
# Kit de armado (melamina 15 mm): modelo → STL → proyectos 3MF → G-code.
# Perfil: el RÁPIDO de la Órbita (probado de la Meseta v3 a capa 0,20) + pieza resistente:
#   5 paredes (≈ 2,2 mm: las paredes de 4 mm quedan casi macizas), relleno gyroid 40 %, sin planchado.
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 kit-armado/kit_armado.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
AJ=(
  --ajuste layer_height=0.2 --ajuste top_shell_layers=4 --ajuste bottom_shell_layers=3
  --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=250
  --ajuste gap_infill_speed=250 --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
  --ajuste initial_layer_speed=30 --ajuste initial_layer_infill_speed=50 --ajuste initial_layer_acceleration=500
  --ajuste outer_wall_speed=80 --ajuste outer_wall_acceleration=2000
  --ajuste top_surface_speed=80 --ajuste top_surface_acceleration=2000
  # resistencia (lo único distinto de la Órbita)
  --ajuste wall_loops=5 --ajuste sparse_infill_density=40% --ajuste ironing_type="no ironing"
  --ajuste print_settings_id=Kit_armado_PETG_0.20_resistente_CC2)
S=kit-armado/stl
python3 herramientas/proyecto_3mf.py $REF kit-armado/Kit-armado-x6-CC2.3mf --placa "Kit: 4 L + 2 T" \
  --color "#1E4FB4" "${AJ[@]}" $S/esquinero_L.stl@45,65 $S/esquinero_L.stl@115,65 $S/esquinero_L.stl@185,65 \
  $S/esquinero_L.stl@45,135 $S/conector_T.stl@145,135 $S/conector_T.stl@145,195
python3 herramientas/proyecto_3mf.py $REF kit-armado/Kit-armado-PROBETA-CC2.3mf --placa "Probeta de ranuras" \
  --color "#1E4FB4" "${AJ[@]}" $S/probeta_ranuras.stl@128,80
mkdir -p kit-armado/gcode
for n in x6 PROBETA; do
  t=$(mktemp -d)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
     --export-3mf laminado.3mf "$OLDPWD/kit-armado/Kit-armado-$n-CC2.3mf" > log.txt 2>&1) || { cat "$t/log.txt" | tail; exit 1; }
  cp "$t/plate_1.gcode" "kit-armado/gcode/Kit-armado-$n-CC2.gcode"
  cp "$t/laminado.3mf" "kit-armado/gcode/Kit-armado-$n-CC2-laminado.3mf"
  rm -rf "$t"
done
python3 herramientas/check_gcode.py kit-armado/gcode/Kit-armado-x6-CC2.gcode kit-armado/gcode/Kit-armado-PROBETA-CC2.gcode
