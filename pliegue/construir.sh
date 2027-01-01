#!/usr/bin/env bash
# Pliegue: modelo → STL → proyectos 3MF → G-code, en PETG y PLA, tallas 01 y 02.  ./construir.sh [--laminar]
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p pliegue/gcode pliegue/proyectos
[ "${1:-}" = "--laminar" ] || python3 pliegue/pliegue.py
REF=orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf                   # PETG: perfil rápido de la Órbita (temperaturas y anti-hilos de la Meseta)
AJ=(--ajuste ironing_type="no ironing"                       # no hay caras planas a la vista
    --ajuste seam_position=back                              # costura en el respaldo
    --ajuste outer_wall_acceleration=5000)                   # valor de fábrica CC2: con 2000 los pliegues frenaban la máquina (02: 2 h 03 → 1 h 46)
python3 hexaorden-cafe/juego/perfil_pla.py "0.20mm Standard" pliegue/perfil_pla.json >/dev/null
una() { # material talla
  local m=$1 t=$2 P G d; P=pliegue/proyectos/Dripcoffee-Pliegue-V60-$t-$m-CC2.3mf; G=pliegue/gcode/Pliegue-V60-$t-$m-CC2.gcode
  local X=(); [ "$m" = PLA ] && X=(--perfil pliegue/perfil_pla.json --ajuste enable_support=0)
  python3 herramientas/proyecto_3mf.py $REF "$P" "${X[@]}" "${AJ[@]}" --ajuste print_settings_id=Dripcoffee_Pliegue_${m}_0.20_CC2 \
    --color "#111111" --placa "Pliegue V60 $t · $m" pliegue/stl/pliegue_$t.stl@128,135 >/dev/null
  d=$(mktemp -d); (cd "$d" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$d/log.txt"; return 1; }
  cp "$d/plate_1.gcode" "$G"; cp "$d/laminado.3mf" "${G%.gcode}-laminado.3mf"; rm -rf "$d"
}
pids=(); for m in PETG PLA; do for t in 01 02; do una $m $t & pids+=($!); done; done
for p in "${pids[@]}"; do wait "$p"; done
for m in PETG PLA; do python3 herramientas/check_gcode.py pliegue/gcode/Pliegue-V60-01-$m-CC2.gcode pliegue/gcode/Pliegue-V60-02-$m-CC2.gcode; done
