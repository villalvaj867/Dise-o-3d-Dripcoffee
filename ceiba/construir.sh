#!/usr/bin/env bash
# Ceiba: modelo → proyecto de 3 placas → G-code con todos los datos en el nombre. Uso: ./construir.sh [--laminar] [placas...]
# Perfil: PLA de fábrica con las MEJORAS de las piezas de pared, sin soportes. Ramas a 0,16 y 4 paredes (las líneas finas quedan casi macizas); base a 0,20 con la cara en pasadas concéntricas, como anillos de tronco.
set -euo pipefail
cd "$(dirname "$0")/.."; J=ceiba; A=$PWD; s=$J/stl; C=${COLOR:-NEGRO}
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 ceiba.py); fi
declare -A HEX=([NEGRO]="#111111" [BLANCO]="#F3F2EE" [NARANJA]="#FF5A0A" [AZUL]="#1B3FA8")
python3 hexaorden-cafe/juego/perfil_pla.py "0.20mm Standard" $J/perfil.json >/dev/null
P=$J/Ceiba_PROYECTO-3-placas_${C}_PLA_Boq210C_Cama60C_CC2-boquilla0.4.3mf; mkdir -p $J/gcode
QUE=(x Ramas-1-a-3 Ramas-4-a-6 Base-plato-eje-arana-pomo-tuerca); PL=(); for i in 1 2 3; do PL+=(--placa "${i}de3 $C ${QUE[$i]}"); done
O=(); for i in 0 1 2 3 4 5; do O+=(--objeto $i:layer_height=0.16 --objeto $i:wall_loops=4 --objeto $i:infill_combination=1 --objeto $i:sparse_infill_pattern=zig-zag); done
for i in 6 7; do O+=(--objeto $i:top_surface_pattern=concentric --objeto $i:infill_combination=1 --objeto $i:sparse_infill_pattern=zig-zag); done; for i in 8 9 10 11; do O+=(--objeto $i:wall_loops=4); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil.json --ajuste enable_support=0 --ajuste infill_combination=0 --color "${HEX[$C]}" "${O[@]}" "${PL[@]}" \
  $(for p in 1 2; do echo $s/rama_derecha.stl@71,131#$p $s/rama_derecha.stl@151.5,131#$p $s/rama_cabeza.stl@185,131#$p; done) \
  $s/base.stl@78,106#3 $s/plato.stl@200,92#3 $s/eje.stl@128,196#3 $s/arana.stl@178,156#3 $s/pomo.stl@215,156#3 $s/tuerca.stl@128,226#3 | tail -1
T=$(mktemp -d)
lam() { t=$T/p$1; mkdir $t; (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . "$A/$P" > log.txt 2>&1) || { echo "FALLO placa $1"; tail -5 "$t/log.txt"; return 1; }
  rm -f $J/gcode/${1}de3_*.gcode; python3 alcancia-clasificadora/nombrar.py "$t/plate_$1.gcode" $J/gcode "${1}de3" $C "${QUE[$1]}"; }
L=${@:-1 2 3}; for i in $L; do lam $i > $T/$i 2>&1 & done; wait; for i in $L; do cat $T/$i; done; rm -rf $T
