#!/usr/bin/env bash
# Una sola placa con lo que va a usar el usuario: balanza normal + J1 + J2 + J3 + 4 topes. Mismas piezas y perfil que construir.sh.
set -euo pipefail
cd "$(dirname "$0")/../.."
J=hexaorden-cafe/juego; T=hexaorden-cafe/tope-seguro/stl/tope_seguro.stl; P=$J/Dripcoffee-HexaOrden-Balanza-y-ganchos-CC2.3mf
G=$J/gcode/HexaOrden-Balanza-normal-y-ganchos-CC2.gcode
piezas=(J3_clavijas@88,68#1 J2_gancho_doble@197,72#1 F_balanza_normal@105,146#1 J1_gancho_jota@213,146#1)
args=(); n=0
for p in "${piezas[@]}"; do for b in $J/stl/bloqueo/${p%@*}_*.stl; do args+=(--bloqueador $n:$b); done; n=$((n+1)); done
for x in 1 2 3 4; do args+=(--objeto $n:enable_support=0); n=$((n+1)); done
for p in "${piezas[@]}"; do args+=($J/stl/${p%@*}.stl@${p#*@}); done
for x in 78 111 144 177; do args+=($T@$x,205); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --color "#111111" --placa "Balanza normal y ganchos" \
  --ajuste enable_support=1 --ajuste support_on_build_plate_only=1 \
  --ajuste print_settings_id=Dripcoffee_HexaOrden_PETG_0.20_soporte_cama_CC2 "${args[@]}"
t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $G; cp "$t/laminado.3mf" ${G%.gcode}-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $G
