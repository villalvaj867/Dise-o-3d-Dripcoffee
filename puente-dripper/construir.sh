#!/usr/bin/env bash
# Puente de dripper: modelo → proyecto 3MF → G-code. Uso: construir.sh [--laminar] [forma ...]   (--laminar = no rehace el modelo)
# Perfil: el PETG rápido de la Órbita (temperaturas, anti-hilos, ventilador y caudal de 6 mm³/s probados), capa 0,20, sin soportes.
# Único cambio: el número de paredes, para que las láminas salgan macizas a base de trazos continuos y no de relleno.
set -euo pipefail
cd "$(dirname "$0")"; MOD=1; [ "${1:-}" = "--laminar" ] && { MOD=0; shift; }
F=("${@:-}"); [ -n "${F[0]}" ] || F=(cinta boveda biombo)
REF=../orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf; mkdir -p gcode
declare -A L=([cinta]=4 [boveda]=3 [biombo]=2)          # paredes = la mitad de los trazos que caben en el grosor
hacer() { local n=$1 T; T=$(mktemp -d)
  [ $MOD = 0 ] || python3 puente.py "$n"
  python3 ../herramientas/proyecto_3mf.py $REF "Dripcoffee-Puente-$n-PETG-CC2.3mf" --placa "Puente $n" --color "#111111" --ajuste wall_loops=${L[$n]} "stl/$n.stl@128,128" >/dev/null
  local P="$PWD/Dripcoffee-Puente-$n-PETG-CC2.3mf" G="$PWD/gcode"
  (cd "$T" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$P" > log.txt 2>&1) || { echo "FALLO $n"; tail -5 "$T/log.txt"; return 1; }
  cp "$T/plate_1.gcode" "$G/Puente-$n-PETG-CC2.gcode"; cp "$T/laminado.3mf" "$G/Puente-$n-PETG-CC2-laminado.3mf"; rm -rf "$T"; }
for n in "${F[@]}"; do hacer "$n" & done; wait
python3 ../herramientas/check_gcode.py $(printf "gcode/Puente-%s-PETG-CC2.gcode " "${F[@]}")
