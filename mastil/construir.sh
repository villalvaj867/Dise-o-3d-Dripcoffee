#!/usr/bin/env bash
# Mástil: modelo → 3MF → G-code. Uso: construir.sh [--laminar] [nucleo|aro|pie|reductor|bandeja|peine|cuna|tramo ...]
# Perfil: el PETG rápido de la Órbita (temperaturas, anti-hilos, ventilador y 6 mm³/s probados), 3 paredes, sin soportes.
# Capa 0,16 con pieles de 5/4 capas = versión de venta (pedido del usuario, 2027-01-02); la placa aro, prueba de ajuste, sigue a 0,20 con 4/3.
# Cambios por pieza (--objeto cuenta desde 0): mástil y perilla con 5 paredes (casi macizos: son los que flexionan) y borde de 4 mm en las piezas altas y finas.
set -euo pipefail
cd "$(dirname "$0")"; MOD=1; [ "${1:-}" = "--laminar" ] && { MOD=0; shift; }
REF=../orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf; mkdir -p gcode
F=("${@:-}"); [ -n "${F[0]}" ] || F=(nucleo pie reductor bandeja peine cuna tramo)
[ $MOD = 0 ] || python3 mastil.py
fino() { for i in "$@"; do printf -- "--objeto $i:wall_loops=5 --objeto $i:brim_type=outer_only --objeto $i:brim_width=4 "; done; }
declare -A P=([nucleo]="stl/silla.stl@68,166 stl/aro.stl@192,160 stl/tramo.stl@40,60 stl/tramo.stl@80,60 stl/perilla.stl@120,60 stl/remate.stl@155,60" [pie]="stl/pie.stl@128,140" [aro]="stl/aro.stl@120,140 stl/perilla.stl@178,196"
  [reductor]="stl/reductor.stl@128,128" [bandeja]="stl/bandeja.stl@110,128 stl/perilla.stl@180,128" [peine]="stl/peine.stl@110,128 stl/perilla.stl@180,128" [cuna]="stl/cuna.stl@110,128 stl/perilla.stl@180,128" [tramo]="stl/tramo.stl@128,128")
declare -A AJ=([nucleo]="$(fino 2 3) --objeto 4:wall_loops=5" [pie]="" [aro]="--objeto 1:wall_loops=5" [reductor]="" [bandeja]="--objeto 1:wall_loops=5" [peine]="--objeto 1:wall_loops=5" [cuna]="--objeto 1:wall_loops=5" [tramo]="$(fino 0)")
VENTA="--ajuste layer_height=0.16 --ajuste top_shell_layers=5 --ajuste bottom_shell_layers=4"
hacer() { local n=$1 T V=$VENTA; [ $n = aro ] && V=""; T=$(mktemp -d); local M="$PWD/Dripcoffee-Mastil-$n-PETG-CC2.3mf" G="$PWD/gcode"
  python3 ../herramientas/proyecto_3mf.py $REF "$M" --placa "Mástil $n" --color "#111111" --ajuste wall_loops=3 --ajuste brim_type=no_brim --ajuste "ironing_type=no ironing" $V ${EXTRA:-} ${AJ[$n]} ${P[$n]} >/dev/null
  (cd "$T" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$M" > log.txt 2>&1) || { echo "FALLO $n"; tail -5 "$T/log.txt"; return 1; }
  cp "$T/plate_1.gcode" "$G/Mastil-$n-PETG-CC2.gcode"; cp "$T/laminado.3mf" "$G/Mastil-$n-PETG-CC2-laminado.3mf"; rm -rf "$T"; }
i=0; for n in "${F[@]}"; do hacer "$n" & i=$((i+1)); [ $((i % 3)) = 0 ] && wait; done; wait
python3 ../herramientas/check_gcode.py $(printf "gcode/Mastil-%s-PETG-CC2.gcode " "${F[@]}")
