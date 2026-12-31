#!/usr/bin/env bash
# K4 · sobre «Corriente» para filtros V60, solo en la placa, con el perfil PLA de la placa de balanza y ganchos (sin cambios).
set -euo pipefail
cd "$(dirname "$0")/../.."; J=hexaorden-cafe/juego; K=K4_sobre_seguro
[ "${1:-}" = "--laminar" ] || (cd $J && python3 filtros_k4.py)
P=$J/Dripcoffee-HexaOrden-Sobre-V60-K4-PLA-CC2.3mf; G=$J/gcode/HexaOrden-Sobre-V60-K4-PLA-CC2.gcode
PZ=K4_sobre_seguro@128,128#1
args=(); for b in $J/stl/bloqueo/${K}_*.stl; do args+=(--bloqueador 0:$b); done
python3 $J/perfil_pla.py "0.16mm Optimal" $J/perfil_pla.json >/dev/null
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_pla.json --color "#111111" --placa "Sobre V60 K4 · PLA" "${args[@]}" $J/stl/${PZ%@*}.stl@${PZ#*@}
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
