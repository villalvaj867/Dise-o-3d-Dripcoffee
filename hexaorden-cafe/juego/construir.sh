#!/usr/bin/env bash
# Juego HexaOrden: modelos → un proyecto 3MF con 4 placas (cada accesorio con su tope) → 4 G-code.
# Perfil: el de la cuna V60 ya impresa, sin cambios. Los topes van sin soporte. Requiere ElegooSlicer 1.5.3.5.
set -euo pipefail
cd "$(dirname "$0")/../.."
J=hexaorden-cafe/juego; T=hexaorden-cafe/tope-seguro/stl/tope_seguro.stl; P=$J/Dripcoffee-HexaOrden-Juego-con-topes-CC2.3mf
[ "${1:-}" = "--laminar" ] || python3 $J/juego.py
piezas=(J3_clavijas@88,68#1 J2_gancho_doble@197,72#1 E_balanza_mini@75,140#1 J1_gancho_jota@158,140#1
        F_balanza_normal@128,72#2 H_cucharas_cata@128,132#2 G_filtros_cesta@110,128#3 I_pinza_bolsa@128,115#4)
topes=(68,203#1 101,203#1 134,203#1 167,203#1 111,186#2 145,186#2 204,128#3 128,172#4)
args=(); n=0
for p in "${piezas[@]}"; do for b in $J/stl/bloqueo/${p%@*}_*.stl; do args+=(--bloqueador $n:$b); done; n=$((n+1)); done
for _ in "${topes[@]}"; do args+=(--objeto $n:enable_support=0); n=$((n+1)); done
for p in "${piezas[@]}"; do args+=($J/stl/${p%@*}.stl@${p#*@}); done
for t in "${topes[@]}"; do args+=($T@$t); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --color "#111111" \
  --placa "1 Ganchos y balanza mini" --placa "2 Balanza normal y cucharas" --placa "3 Filtros de cesta" --placa "4 Pinza de bolsa" \
  --ajuste enable_support=1 --ajuste support_on_build_plate_only=1 \
  --ajuste print_settings_id=Dripcoffee_HexaOrden_PETG_0.20_soporte_cama_CC2 "${args[@]}"
N=(- Placa1-Ganchos-y-balanza-mini Placa2-Balanza-normal-y-cucharas Placa3-Filtros-de-cesta Placa4-Pinza-de-bolsa)
lamina() { local t; t=$(mktemp -d); (cd "$t" && xvfb-run -n $((120+$1)) /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$t/log.txt"; return 1; }
  cp "$t/plate_$1.gcode" $J/gcode/HexaOrden-${N[$1]}-CC2.gcode; rm -rf "$t"; }
pids=(); for k in 1 2 3 4; do lamina $k & pids+=($!); done
for p in "${pids[@]}"; do wait $p; done
for k in 1 2 3 4; do python3 herramientas/check_gcode.py $J/gcode/HexaOrden-${N[$k]}-CC2.gcode; done
