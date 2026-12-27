#!/usr/bin/env bash
# Una placa en PETG con los dos soportes del M01: pinza del molino (0) y mango (1). Perfil PETG de la cuna V60;
# el mango conserva su refuerzo (6 paredes, 50 %) y la pinza lleva 4 paredes: brazos macizos.
set -euo pipefail
cd "$(dirname "$0")/../.."
H=hexaorden-cafe; J=$H/molino-y-mango; P=$J/Dripcoffee-HexaOrden-Molino-y-Mango-M01-v2-PETG-CC2.3mf; G=$J/gcode/HexaOrden-Molino-y-Mango-M01-v2-PETG-CC2.gcode; args=()
for b in $H/molino-m01/petg/stl/bloqueo/*.stl; do args+=(--bloqueador 0:$b); done
for b in $H/mango-m01/stl/bloqueo/*.stl; do args+=(--bloqueador 1:$b); done
for a in wall_loops=6 sparse_infill_density=50% top_shell_layers=6 bottom_shell_layers=6; do args+=(--objeto 1:$a); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --color "#111111" --placa "Molino y mango M01 · PETG" \
  --ajuste enable_support=1 --ajuste support_on_build_plate_only=1 --ajuste wall_loops=4 --ajuste print_settings_id=Dripcoffee_HexaOrden_PETG_0.20_M01_CC2 \
  "${args[@]}" $H/molino-m01/petg/stl/M_molino_m01.stl@88,130 $H/mango-m01/stl/N_mango_m01.stl@170,130
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
