#!/usr/bin/env bash
# Versión rápida en PETG NORMAL de un proyecto ya hecho (uso interno; el acabado no importa). No cambia la geometría.
# Filamento probado del usuario + 15 mm³/s y 255 °C (valores de Bambu Lab para PETG Basic en X1C).
# Uso: [CAPA_MIN=8] herramientas/laminar_petg_rapido.sh proyecto-PETG-CC2.3mf ...   -> *-PETG-RAPIDO-CC2 (3MF, y G-code en gcode/)
# CAPA_MIN: segundos mínimos por capa (enfriado); 8 es el del perfil probado.
set -euo pipefail
cd "$(dirname "$0")/.."
SAL=${SALIDA:-}
uno() {
  d=$(dirname "$1"); n=$(basename "$1" .3mf); n=${n/-PETG-CC2/-PETG-RAPIDO-CC2}; [ -n "$SAL" ] && d=$SAL; p=$d/$n.3mf
  [ "$n" != "$(basename "$1" .3mf)" ] || { echo "se espera un proyecto *-PETG-CC2.3mf: $1"; return 1; }
  cp "$1" "$p"
  python3 herramientas/perfil_fabrica.py "$p" --ajuste filament_max_volumetric_speed=15 --ajuste nozzle_temperature=255 --ajuste slow_down_layer_time=${CAPA_MIN:-8} > /dev/null
  t=$(mktemp -d); o=$(realpath "$p")
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; return 1; }
  mkdir -p "$d/gcode"; cp "$t/plate_1.gcode" "$d/gcode/$n.gcode"; cp "$t/l.3mf" "$d/gcode/$n-laminado.3mf"; rm -rf "$t"
  python3 herramientas/check_gcode.py "$d/gcode/$n.gcode"
}
ids=(); for f in "$@"; do uno "$f" & ids+=($!); done
for i in "${ids[@]}"; do wait "$i"; done
