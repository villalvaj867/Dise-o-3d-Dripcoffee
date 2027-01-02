#!/usr/bin/env bash
# Cotopaxi: modelo → STL → proyectos 3MF → G-code, en PETG y PLA, tallas 01 y 02.  ./construir.sh [--laminar]
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/../.."; A=soporte-filtros-v60/cotopaxi; mkdir -p $A/gcode $A/proyectos
[ "${1:-}" = "--laminar" ] || { python3 $A/cotopaxi.py & python3 $A/cotopaxi.py --01; wait; }
REF=orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf                   # PETG: perfil rápido de la Órbita (temperaturas y anti-hilos de la Meseta)
AJ=(--ajuste ironing_type="no ironing"                       # no hay caras planas a la vista
    --ajuste seam_position=back                              # costura en la cara trasera lisa
    --ajuste outer_wall_acceleration=5000                    # valor de fábrica CC2, como en Pliegue
    --ajuste sparse_infill_pattern=lightning --ajuste sparse_infill_density=10%      # solo apoya las caras de arriba: la pieza no lleva carga
    --ajuste bottom_shell_layers=2)                          # la base no se ve: 6 min menos
python3 hexaorden-cafe/juego/perfil_pla.py "0.20mm Standard" $A/perfil_pla.json >/dev/null
una() { # material talla
  local m=$1 t=$2 P G d; P=$A/proyectos/Dripcoffee-Cotopaxi-v3-V60-$t-$m-CC2.3mf; G=$A/gcode/Cotopaxi-v3-V60-$t-$m-CC2.gcode
  local X=(); [ "$m" = PLA ] && X=(--perfil $A/perfil_pla.json --ajuste enable_support=0)
  python3 herramientas/proyecto_3mf.py $REF "$P" "${X[@]}" "${AJ[@]}" --ajuste print_settings_id=Dripcoffee_Cotopaxi_${m}_0.20_CC2 \
    --color "#111111" --placa "Cotopaxi v3 V60 $t · $m" $A/stl/cotopaxi_v3_$t.stl@128,135 >/dev/null
  d=$(mktemp -d); (cd "$d" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail -20 "$d/log.txt"; return 1; }
  cp "$d/plate_1.gcode" "$G"; cp "$d/laminado.3mf" "${G%.gcode}-laminado.3mf"; rm -rf "$d"
}
pids=(); for m in PETG PLA; do for t in 01 02; do una $m $t & pids+=($!); done; done
for p in "${pids[@]}"; do wait "$p"; done
for m in PETG PLA; do python3 herramientas/check_gcode.py $A/gcode/Cotopaxi-v3-V60-01-$m-CC2.gcode $A/gcode/Cotopaxi-v3-V60-02-$m-CC2.gcode; done
