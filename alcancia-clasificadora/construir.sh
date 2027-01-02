#!/usr/bin/env bash
# Alcancía clasificadora: modelo → proyecto de 6 placas (una por color) → G-code. Uso: ./construir.sh [--laminar] [PLA|PETG] [placas...]
set -euo pipefail
cd "$(dirname "$0")/.."; J=alcancia-clasificadora; A=$PWD; s=$J/stl
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 clasificadora.py >/dev/null); fi
MAT=${1:-PLA}; shift || true; P=$J/Alcancia-Clasificadora-$MAT-CC2.3mf; mkdir -p $J/gcode
python3 $J/perfil_rapido.py "Elegoo $MAT @ECC2" $J/perfil_rapido_$MAT.json >/dev/null
O=(); for i in 0 1 2 14; do O+=(--objeto $i:layer_height=0.28); done                                  # piezas grandes: capa gruesa
O+=(--objeto 0:bottom_shell_layers=6 --objeto 1:sparse_infill_density=12%)
for i in 0 2 3 8 9 10 11 12 13 $(seq 15 29); do O+=(--objeto $i:wall_loops=3); done
# el color de cada placa es el del esquema A; en el B se cambian azul y negro (1 y 5 en negro, 3 en azul)
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_rapido_$MAT.json --color "#1B3FA8" "${O[@]}" \
  --placa "1 Caja (azul)" --placa "2 Placa (blanco)" --placa "3 Bandeja, puente, engranajes 37 y 29 (negro)" --placa "4 Rueda, engranaje 41 y manivela (naranja)" \
  --placa "5 Cerrojo, llave, engranaje 43 y piñones (azul)" --placa "6 Trasera, paleta, tapones y tornillos (blanco)" \
  $s/caja.stl@128,142#1 $s/placa.stl@126,133#2 \
  $s/bandeja.stl@126,137#3 $s/puente.stl@126,97#3 $s/engranaje_37.stl@101,184#3 $s/engranaje_29.stl@151,183#3 \
  $s/rueda.stl@128,140#4 $s/engranaje_41.stl@128,164#4 $s/manivela.stl@128,117#4 \
  $s/cerrojo.stl@65.5,121.0#5 $s/llave.stl@186.7,109.4#5 $s/engranaje_43.stl@125.2,168.2#5 $s/pinon_L.stl@221.8,185.7#5 $s/pinon_R.stl@167.8,202.8#5 \
  $s/trasera.stl@79,141.2#6 $s/paleta.stl@164.9,77.8#6 $s/tapon_x3.stl@16.9,42.3#6 $s/tapon_x3.stl@65.4,41.3#6 $s/tapon_x3.stl@90.9,41.5#6 \
  $s/tornillo_eje_x4.stl@12.3,63.4#6 $s/tornillo_eje_x4.stl@63.1,62.3#6 $s/tornillo_eje_x4.stl@198.3,36.7#6 $s/tornillo_eje_x4.stl@83.6,60.8#6 \
  $s/tornillo_ban_x5.stl@103.3,58.3#6 $s/tornillo_ban_x5.stl@16,78.2#6 $s/tornillo_ban_x5.stl@216.9,36.9#6 $s/tornillo_ban_x5.stl@239.4,37.1#6 $s/tornillo_ban_x5.stl@152.4,57.6#6 \
  $s/tornillo_pinon.stl@173.7,54.3#6 $s/tornillo_manivela.stl@203.3,51.4#6 | tail -3
N=(x Caja-AZUL Placa-BLANCO Bandeja-NEGRO Rueda-NARANJA Cerrojo-llave-AZUL Trasera-tornillos-BLANCO)
lam() { t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . "$A/$P" > log.txt 2>&1) || { echo "FALLO placa $1"; tail -5 "$t/log.txt"; return 1; }
  g=$J/gcode/Clasificadora-$1-${N[$1]}-$MAT-CC2.gcode; cp "$t/plate_$1.gcode" "$g"; rm -rf "$t"; python3 herramientas/check_gcode.py "$g" | sed 's/^ */  /'; }
L=${@:-1 2 3 4 5 6}
export -f lam; T=$(mktemp -d); n=0
for i in $L; do lam $i > $T/$i 2>&1 & n=$((n+1)); [ $((n%4)) = 0 ] && wait; done; wait; for i in $L; do cat $T/$i; done; rm -rf $T
