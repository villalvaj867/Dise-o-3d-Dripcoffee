#!/usr/bin/env bash
# Alcancía clasificadora: modelo → proyecto de 8 placas (una por color) → G-code. Uso: ./construir.sh [--laminar] [PLA|PETG] [placas...]
set -euo pipefail
cd "$(dirname "$0")/.."; J=alcancia-clasificadora; A=$PWD; s=$J/stl
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 clasificadora.py >/dev/null); fi
MAT=${1:-PLA}; shift || true; P=$J/Alcancia-Clasificadora-$MAT-CC2.3mf; mkdir -p $J/gcode
python3 $J/perfil_rapido.py "Elegoo $MAT @ECC2" $J/perfil_rapido_$MAT.json >/dev/null
O=(); for i in 0 1 2 11; do O+=(--objeto $i:layer_height=0.28); done                                  # piezas grandes: capa gruesa
for i in 0 2; do O+=(--objeto $i:wall_loops=3); done; O+=(--objeto 0:bottom_shell_layers=6 --objeto 1:sparse_infill_density=12%)
for i in 4 5 6 8 9 10 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31; do O+=(--objeto $i:wall_loops=3); done
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_rapido_$MAT.json --color "#1B2F8F" "${O[@]}" \
  --placa "1 Caja (azul)" --placa "2 Placa (crema)" --placa "3 Bandeja, engranaje 41 y tapones (amarillo)" --placa "4 Rueda (naranja)" \
  --placa "5 Cerrojo, puente y manivela (azul)" --placa "6 Trasera y tornillos (crema)" --placa "7 Engranaje 43, piñón y paleta (rosa)" --placa "8 Engranajes 29 y 37, piñón y llave (turquesa)" \
  $s/caja.stl@128,142#1 $s/placa.stl@126,133#2 \
  $s/bandeja.stl@126,137#3 $s/engranaje_41.stl@126,165#3 $s/tapon_x3.stl@100,120#3 $s/tapon_x3.stl@126,120#3 $s/tapon_x3.stl@152,120#3 \
  $s/rueda.stl@128,140#4 \
  $s/cerrojo.stl@66,130#5 $s/puente.stl@190,180#5 $s/manivela.stl@190,80#5 \
  $s/trasera.stl@84,142#6 $s/tornillo_eje_x4.stl@180,60#6 $s/tornillo_eje_x4.stl@200,60#6 $s/tornillo_eje_x4.stl@220,60#6 $s/tornillo_eje_x4.stl@180,80#6 \
  $s/tornillo_ban_x5.stl@200,80#6 $s/tornillo_ban_x5.stl@220,80#6 $s/tornillo_ban_x5.stl@180,100#6 $s/tornillo_ban_x5.stl@200,100#6 $s/tornillo_ban_x5.stl@220,100#6 \
  $s/tornillo_pinon.stl@180,120#6 $s/tornillo_manivela.stl@200,120#6 \
  $s/engranaje_43.stl@90,160#7 $s/pinon_R.stl@160,160#7 $s/paleta.stl@215,130#7 \
  $s/llave.stl@90,110#8 $s/engranaje_29.stl@190,70#8 $s/engranaje_37.stl@190,125#8 $s/pinon_L.stl@190,185#8 | tail -3
N=(x Caja Placa Bandeja Rueda Cerrojo-puente-manivela Trasera-tornillos Rosa Turquesa)
lam() { t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . "$A/$P" > log.txt 2>&1) || { echo "FALLO placa $1"; tail -5 "$t/log.txt"; return 1; }
  g=$J/gcode/Clasificadora-$1-${N[$1]}-$MAT-CC2.gcode; cp "$t/plate_$1.gcode" "$g"; rm -rf "$t"; python3 herramientas/check_gcode.py "$g" | sed 's/^ */  /'; }
L=${@:-1 2 3 4 5 6 7 8}
export -f lam; T=$(mktemp -d); n=0
for i in $L; do lam $i > $T/$i 2>&1 & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait; for i in $L; do cat $T/$i; done; rm -rf $T
