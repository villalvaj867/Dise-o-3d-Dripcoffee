#!/usr/bin/env bash
# K5 · sobre «Corriente» pequeño para filtros V60 01: perfil PLA de fábrica 0,20 con las MEJORAS de siempre, salvo viajes directos (valor de fábrica: −15 min).
set -euo pipefail
cd "$(dirname "$0")/../.."; J=hexaorden-cafe/juego; K=K5_sobre_mini_seguro
[ "${1:-}" = "--laminar" ] || (cd $J && python3 filtros_k4.py --01)
P=$J/Dripcoffee-HexaOrden-Sobre-V60-01-K5-PLA-CC2.3mf; G=$J/gcode/HexaOrden-Sobre-V60-01-K5-PLA-CC2.gcode
PZ=K5_sobre_mini_seguro@128,128#1
args=(); for b in $J/stl/bloqueo/${K}_*.stl; do args+=(--bloqueador 0:$b); done
python3 $J/perfil_pla.py "0.20mm Standard" $J/perfil_pla_020.json >/dev/null
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_pla_020.json --ajuste reduce_crossing_wall=0 --color "#111111" --placa "Sobre V60 01 K5 · PLA" "${args[@]}" $J/stl/${PZ%@*}.stl@${PZ#*@}
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
