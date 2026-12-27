#!/usr/bin/env bash
# Funda del molino M01 en PLA, con el mismo perfil que la placa de balanza, ganchos y filtros.
set -euo pipefail
cd "$(dirname "$0")/../.."
J=hexaorden-cafe/molino-m01; P=$J/Dripcoffee-HexaOrden-Molino-M01-v2-PLA-CC2.3mf; G=$J/gcode/HexaOrden-Molino-M01-v2-PLA-CC2.gcode; mkdir -p $J/gcode
piezas=(M_molino_m01@128,128#1); args=()
for b in $J/stl/bloqueo/M_molino_m01_*.stl; do args+=(--bloqueador 0:$b); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil hexaorden-cafe/juego/perfil_pla.json --color "#111111" --placa "Molino M01 · PLA" "${args[@]}" $J/stl/M_molino_m01.stl@128,128#1
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
