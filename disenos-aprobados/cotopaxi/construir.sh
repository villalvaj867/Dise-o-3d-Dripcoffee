#!/usr/bin/env bash
# Cotopaxi: modelo → STL → proyectos 3MF → G-code de producción en PLA y PETG.  ./construir.sh [--laminar]  (≈ 30 s)
# Tres placas por material: piloto (una 01 y una 02), 02 × 4 y 01 × 5. Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
# La quinta 01 va girada 270° y no 90°: con 90° el laminador se queda colgado en PETG.
set -euo pipefail
cd "$(dirname "$0")/../.."; A=disenos-aprobados/cotopaxi; mkdir -p $A/gcode $A/proyectos
[ "${1:-}" = "--laminar" ] || { python3 $A/cotopaxi.py & python3 $A/cotopaxi.py --01; wait; }
REF=orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf                   # PETG: perfil rápido de la Órbita (temperaturas y anti-hilos de la Meseta)
AJ=(--ajuste ironing_type="no ironing"                       # no hay caras planas a la vista
    --ajuste seam_position=back                              # con esta pieza, la costura cae en los cantos o por dentro
    --ajuste outer_wall_acceleration=5000                    # valor de fábrica CC2, como en Pliegue
    --ajuste sparse_infill_pattern=lightning --ajuste sparse_infill_density=10%      # solo apoya las caras de arriba: la pieza no lleva carga
    --ajuste bottom_shell_layers=2                           # la base no se ve: 6 min menos
    --ajuste slow_down_layer_time=8 --ajuste slow_down_min_speed=10)                 # las puntas son muy pequeñas: que cada capa enfríe antes de la siguiente
python3 hexaorden-cafe/juego/perfil_pla.py "0.20mm Standard" $A/perfil_pla.json >/dev/null
placa() { # material nombre talla@x,y[,giro] ...
  local m=$1 n=$2 P G d i=0 pz=() md=(); shift 2; P=$A/proyectos/Dripcoffee-Cotopaxi-$n-$m-CC2.3mf; G=$A/gcode/Cotopaxi-$n-$m-CC2.gcode
  for p in "$@"; do pz+=("$A/stl/cotopaxi_${p%@*}.stl@${p#*@}"); md+=(--modificador "$i:$A/stl/cotopaxi_${p%@*}_picos.stl:inner_wall_line_width=0.65"); i=$((i+1)); done      # picos macizos de 2,2 mm con las mismas 4 líneas
  local X=(); [ "$m" = PLA ] && X=(--perfil $A/perfil_pla.json --ajuste enable_support=0)
  python3 herramientas/proyecto_3mf.py $REF "$P" "${X[@]}" "${AJ[@]}" "${md[@]}" --ajuste print_settings_id=Dripcoffee_Cotopaxi_${m}_0.20_CC2 --color "#111111" --placa "Cotopaxi $n · $m" "${pz[@]}" >/dev/null
  d=$(mktemp -d); (cd "$d" && timeout 90 xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$d/log.txt"; return 1; }
  cp "$d/plate_1.gcode" "$G"; cp "$d/laminado.3mf" "${G%.gcode}-laminado.3mf"; rm -rf "$d"
}
pids=()
for m in PLA PETG; do
  placa $m 1-PILOTO-01-y-02 01@128,75 02@128,150 & pids+=($!)
  placa $m 2-PRODUCCION-02-x4 02@128,53 02@128,110 02@128,167 02@128,224 & pids+=($!)
  placa $m 3-PRODUCCION-01-x5 01@102,53 01@102,110 01@102,167 01@102,224 01@226.5,138,270 & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p"; done
[ "${SIN_CONTROL:-}" ] || python3 $A/control.py
