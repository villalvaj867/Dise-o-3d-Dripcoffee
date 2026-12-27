#!/usr/bin/env bash
# Soporte del mango M01 en PETG: perfil de la cuna V60 (impresa) + más macizo: 6 paredes, relleno 50 %, 6 capas arriba y abajo.
set -euo pipefail
cd "$(dirname "$0")/../.."
J=hexaorden-cafe/mango-m01; P=$J/Dripcoffee-HexaOrden-Mango-M01-PETG-CC2.3mf; G=$J/gcode/HexaOrden-Mango-M01-PETG-CC2.gcode; mkdir -p $J/gcode; args=()
for b in $J/stl/bloqueo/N_mango_m01_*.stl; do args+=(--bloqueador 0:$b); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --color "#111111" --placa "Mango M01 · PETG" \
  --ajuste enable_support=1 --ajuste support_on_build_plate_only=1 --ajuste wall_loops=6 --ajuste sparse_infill_density=50% \
  --ajuste top_shell_layers=6 --ajuste bottom_shell_layers=6 --ajuste print_settings_id=Dripcoffee_HexaOrden_PETG_0.20_macizo_CC2 \
  "${args[@]}" $J/stl/N_mango_m01.stl@128,128
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
