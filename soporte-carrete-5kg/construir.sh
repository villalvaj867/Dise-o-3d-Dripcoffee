#!/usr/bin/env bash
# Soporte del carrete de 5 kg: modelo → proyecto de 1 placa (sin soportes) → G-code, en PETG y en PLA.
# Uso: ./construir.sh [--laminar] [PETG|PLA ...]
set -euo pipefail
cd "$(dirname "$0")/.."; J=soporte-carrete-5kg; A=$PWD; s=$J/stl; mkdir -p $J/gcode
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 soporte.py); fi
# 0 base · 1-4 medios rodillos · 5-6 uniones · 7-10 casquillos
PZ=($s/base.stl@128,134)
for p in 46,94 46,174 210,94 210,174; do PZ+=($s/medio_rodillo.stl@$p); done
PZ+=($s/union.stl@112,112 $s/union.stl@144,112)
for p in 112,145 144,145 112,172 144,172; do PZ+=($s/casquillo.stl@$p); done
O=(--objeto 0:wall_loops=2 --objeto 0:sparse_infill_density=10% --objeto 0:sparse_infill_pattern=grid --objeto 0:top_shell_layers=3 --objeto 0:bottom_shell_layers=2)
for i in 1 2 3 4; do O+=(--objeto $i:wall_loops=3 --objeto $i:sparse_infill_density=10% --objeto $i:brim_type=outer_only --objeto $i:brim_width=4 --objeto $i:seam_position=random); done   # ala: son altos y finos
O+=(--modificador 0:$s/zona_asientos.stl:sparse_infill_density=40%)                  # bajo los rodamientos
for i in 1 2 3 4; do O+=(--modificador $i:$s/zona_munon.stl:sparse_infill_density=100%); done   # muñones macizos
for i in 5 6; do O+=(--objeto $i:wall_loops=3); done
CAPA=${CAPA:-0.28mm Extra Draft}
lam() { mat=$1; P=$J/Soporte-Carrete-5kg-$mat-CC2${SUF:-}.3mf; g=$J/gcode/Soporte-Carrete-5kg-$mat-CC2${SUF:-}.gcode
  python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --color "#D9D6CE" "${O[@]}" --placa "Soporte carrete 5 kg · $mat" "${PZ[@]}" >/dev/null
  # presets de fábrica de la CC2 (proceso y filamento), sin soportes ni torre; gyroid como en lo ya impreso
  python3 herramientas/perfil_fabrica.py $P --proceso "$CAPA @Elegoo CC2 0.4 nozzle" --filamento "Elegoo $mat @ECC2" --ajuste enable_support=0 --ajuste enable_prime_tower=0 \
    --ajuste sparse_infill_pattern=gyroid --ajuste ensure_vertical_shell_thickness=none --ajuste wall_generator=arachne --ajuste gap_fill_target=nowhere >/dev/null
  t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$A/$P" > log.txt 2>&1) || { tail -5 "$t/log.txt"; return 1; }
  cp "$t/plate_1.gcode" "$g"; cp "$t/laminado.3mf" "${g%.gcode}-laminado.3mf"; rm -rf "$t"; python3 herramientas/check_gcode.py "$g"; }
for m in ${@:-PETG PLA}; do lam $m > $J/gcode/.$m${SUF:-}.txt 2>&1 & done; wait
for m in ${@:-PETG PLA}; do cat $J/gcode/.$m${SUF:-}.txt; rm $J/gcode/.$m${SUF:-}.txt; done
