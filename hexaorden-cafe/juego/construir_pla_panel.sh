#!/usr/bin/env bash
# Placa PLA final del panel: la de construir_pla.sh sin la K2 (filtros), que salió mal impresa (2026-12-30). Mismas piezas, sitio y perfil.
set -euo pipefail
cd "$(dirname "$0")/../.."
J=hexaorden-cafe/juego; P=$J/Dripcoffee-HexaOrden-Balanza-y-ganchos-SEGURO-PLA-CC2.3mf
G=$J/gcode/HexaOrden-Balanza-y-ganchos-SEGURO-PLA-CC2.gcode
piezas=(J3_clavijas_seguro@88,68#1 J2_doble_seguro@197,72#1 F_balanza_seguro@105,138#1 J1_jota_seguro@200,208#1)
args=(); n=0
for p in "${piezas[@]}"; do for b in $J/stl/bloqueo/${p%@*}_*.stl; do args+=(--bloqueador $n:$b); done; n=$((n+1)); done
for p in "${piezas[@]}"; do args+=($J/stl/${p%@*}.stl@${p#*@}); done
python3 $J/perfil_pla.py "0.16mm Optimal" $J/perfil_pla.json
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_pla.json --color "#111111" --placa "Balanza y ganchos · PLA" "${args[@]}"
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
