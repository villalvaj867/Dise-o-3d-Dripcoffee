#!/usr/bin/env bash
# Versión rápida en PETG HF (Bambu Lab) de un proyecto ya hecho: solo cambia el filamento, no la geometría ni el proceso.
# Preset de fábrica «Elegoo PETG HF @ECC2» (18 mm³/s, cama 70, 1.ª capa 240) con dos ajustes:
#   nozzle_temperature 245  -> la de Bambu Lab para su PETG HF (dentro del rango 230-250 del preset)
#   slow_down_layer_time 8  -> el del PETG ya probado; con los 12 s de fábrica el cajón tarda 28 min más
# Uso: herramientas/laminar_petg_hf.sh proyecto-PETG-CC2.3mf ...   -> proyecto-PETG-HF-CC2.3mf y gcode/ junto a él
set -euo pipefail
cd "$(dirname "$0")/.."
uno() {
  d=$(dirname "$1"); n=$(basename "$1" .3mf); n=${n/-PETG-CC2/-PETG-HF-CC2}; p=$d/$n.3mf
  [ "$p" != "$1" ] || { echo "se espera un proyecto *-PETG-CC2.3mf: $1"; return 1; }
  cp "$1" "$p"
  python3 herramientas/perfil_fabrica.py "$p" --filamento "Elegoo PETG HF @ECC2" --ajuste nozzle_temperature=245 --ajuste slow_down_layer_time=8 > /dev/null
  t=$(mktemp -d); o=$(realpath "$p")
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; return 1; }
  mkdir -p "$d/gcode"; cp "$t/plate_1.gcode" "$d/gcode/$n.gcode"; cp "$t/l.3mf" "$d/gcode/$n-laminado.3mf"; rm -rf "$t"
  python3 herramientas/check_gcode.py "$d/gcode/$n.gcode"
}
ids=(); for f in "$@"; do uno "$f" & ids+=($!); done
for i in "${ids[@]}"; do wait "$i"; done
