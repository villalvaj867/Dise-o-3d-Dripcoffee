#!/usr/bin/env bash
# Cotopaxi: modelo → STL → proyectos 3MF → G-code de producción en PETG.  ./construir.sh [--laminar]  (≈ 45 s)
# Las placas (nombre y posición de cada pieza) están en placas.txt. Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
# La quinta 01 va girada 270° y no 90°: con 90° el laminador se queda colgado.
set -euo pipefail
cd "$(dirname "$0")/../.."; A=disenos-aprobados/cotopaxi; mkdir -p $A/gcode $A/proyectos
[ "${1:-}" = "--laminar" ] || { python3 $A/cotopaxi.py & python3 $A/cotopaxi.py --01; wait; }
REF=orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf                   # PETG: temperaturas y anti-hilos de la Meseta, pared exterior 80 mm/s y 2000 mm/s² (la del tope de seguro, impreso «perfecto»)
AJ=(--ajuste layer_height=0.12                               # a 40 cm del ojo ya no se distinguen las capas (a 0,20 se ven hasta los 70 cm); es la altura de la Meseta v3
    --ajuste retraction_minimum_travel=1.5                   # el salto de 0,8 mm de la pared de dentro a la de fuera ya no retrae: 11 300 retracciones menos, y la línea a la vista arranca limpia
    --ajuste ironing_type="no ironing"                       # no hay caras planas a la vista
    --ajuste seam_position=back                              # con esta pieza, la costura cae en los cantos de atrás o por dentro
    --ajuste sparse_infill_pattern=lightning --ajuste sparse_infill_density=10%      # solo apoya las caras de arriba: la pieza no lleva carga
    --ajuste bottom_shell_layers=4 --ajuste top_shell_layers=6                       # base de 0,56 mm: no se hunde al apretarla
    --ajuste slow_down_layer_time=8 --ajuste slow_down_min_speed=10)                 # las puntas son muy pequeñas: que cada capa enfríe antes de la siguiente
placa() { # nombre talla@x,y[,giro] ...
  local n=$1 P G d i=0 pz=() md=(); shift; P=$A/proyectos/Dripcoffee-Cotopaxi-$n-PETG-CC2.3mf; G=$A/gcode/Cotopaxi-$n-PETG-CC2.gcode
  for p in "$@"; do pz+=("$A/stl/cotopaxi_${p%@*}.stl@${p#*@}"); md+=(--modificador "$i:$A/stl/cotopaxi_${p%@*}_picos.stl:inner_wall_line_width=0.65"); i=$((i+1)); done      # picos macizos de 2,2 mm con las mismas 4 líneas
  python3 herramientas/proyecto_3mf.py $REF "$P" "${AJ[@]}" "${md[@]}" --ajuste print_settings_id=Dripcoffee_Cotopaxi_PETG_0.12_CC2 --color "#111111" --placa "Cotopaxi $n · PETG" "${pz[@]}" >/dev/null
  d=$(mktemp -d); (cd "$d" && timeout 110 xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$d/log.txt"; return 1; }
  cp "$d/plate_1.gcode" "$G"; cp "$d/laminado.3mf" "${G%.gcode}-laminado.3mf"; rm -rf "$d"
}
pids=(); while read -r l; do [ -n "$l" ] || continue; placa $l & pids+=($!); done < $A/placas.txt
for p in "${pids[@]}"; do wait "$p"; done
[ "${SIN_CONTROL:-}" ] || python3 $A/control.py
