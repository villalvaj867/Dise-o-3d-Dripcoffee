#!/usr/bin/env bash
# Soporte de dripper, ronda 2: modelo → 3MF → G-code. Uso: construir_soporte.sh [--laminar] [tripode|tripode_largo|c ...]
# Perfil: el PETG rápido de la Órbita (temperaturas, anti-hilos, ventilador y 6 mm³/s probados), capa 0,20, sin soportes. Cambia solo lo que se indica en AJ/OB.
set -euo pipefail
cd "$(dirname "$0")"; MOD=1; [ "${1:-}" = "--laminar" ] && { MOD=0; shift; }
REF=../orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf; mkdir -p gcode
F=("${@:-}"); [ -n "${F[0]}" ] || F=(tripode c)
[ $MOD = 0 ] || python3 soporte.py
declare -A P=([tripode]="stl/tripode_placa.stl@128,150 stl/tripode_pata.stl@98,52 stl/tripode_pata.stl@128,52 stl/tripode_pata.stl@158,52"
              [tripode_largo]="stl/tripode_pata_larga.stl@98,128 stl/tripode_pata_larga.stl@128,128 stl/tripode_pata_larga.stl@158,128" [c]="stl/c.stl@128,128")
declare -A AJ=([tripode]="--ajuste wall_loops=3 --objeto 1:brim_type=outer_only --objeto 1:brim_width=4 --objeto 2:brim_type=outer_only --objeto 2:brim_width=4 --objeto 3:brim_type=outer_only --objeto 3:brim_width=4 ${EXTRA:-}" [tripode_largo]="--ajuste wall_loops=3 --ajuste brim_type=outer_only --ajuste brim_width=4 ${EXTRA:-}" [c]="--ajuste wall_loops=2 ${EXTRA:-}")
hacer() { local n=$1 T; T=$(mktemp -d); local M="$PWD/Dripcoffee-Soporte-$n-PETG-CC2.3mf" G="$PWD/gcode"
  python3 ../herramientas/proyecto_3mf.py $REF "$M" --placa "Soporte $n" --color "#111111" ${AJ[$n]} ${P[$n]} >/dev/null
  (cd "$T" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$M" > log.txt 2>&1) || { echo "FALLO $n"; tail -5 "$T/log.txt"; return 1; }
  cp "$T/plate_1.gcode" "$G/Soporte-$n-PETG-CC2.gcode"; cp "$T/laminado.3mf" "$G/Soporte-$n-PETG-CC2-laminado.3mf"; rm -rf "$T"; }
for n in "${F[@]}"; do hacer "$n" & done; wait
python3 ../herramientas/check_gcode.py $(printf "gcode/Soporte-%s-PETG-CC2.gcode " "${F[@]}")
