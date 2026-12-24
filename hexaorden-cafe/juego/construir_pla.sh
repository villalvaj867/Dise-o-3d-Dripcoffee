#!/usr/bin/env bash
# Una placa en PLA: balanza normal, J1, J2, J3, caseta de filtros (K2) y 3 topes.  Uso: construir_pla.sh [proceso] [sufijo]
set -euo pipefail
cd "$(dirname "$0")/../.."
PR=${1:-0.16mm Optimal}; SU=${2:-}
J=hexaorden-cafe/juego; T=hexaorden-cafe/tope-seguro/stl/tope_seguro.stl; P=$J/Dripcoffee-HexaOrden-Balanza-ganchos-filtros-PLA-CC2$SU.3mf
G=$J/gcode/HexaOrden-Balanza-ganchos-filtros-PLA-CC2$SU.gcode
piezas=(J3_clavijas@88,68#1 J2_gancho_doble@197,72#1 F_balanza_normal@105,140#1 J1_gancho_jota@213,142#1 K2_filtros_cubierto@80,199#1)
args=(); n=0
for p in "${piezas[@]}"; do for b in $J/stl/bloqueo/${p%@*}_*.stl; do args+=(--bloqueador $n:$b); done; n=$((n+1)); done
for x in 1 2 3; do args+=(--objeto $n:enable_support=0); n=$((n+1)); done
for p in "${piezas[@]}"; do args+=($J/stl/${p%@*}.stl@${p#*@}); done
for x in 166 196 226; do args+=($T@$x,204); done
python3 $J/perfil_pla.py "$PR" $J/perfil_pla$SU.json
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_pla$SU.json --color "#111111" --placa "Balanza, ganchos y filtros · PLA" "${args[@]}"
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
