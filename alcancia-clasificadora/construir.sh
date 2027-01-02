#!/usr/bin/env bash
# Alcancía clasificadora: modelo → proyecto de 6 placas (una por color) → G-code. Uso: ./construir.sh [--laminar] [PLA|PETG] [placas...]
set -euo pipefail
cd "$(dirname "$0")/.."; J=alcancia-clasificadora; A=$PWD; s=$J/stl
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 clasificadora.py >/dev/null); fi
MAT=${1:-PLA}; shift || true; declare -A TMP=([PLA]=Boq210C_Cama60C [PETG]=Boq250C_Cama70C); P=$J/Alcancia-Clasificadora_PROYECTO-6-placas_${MAT}_${TMP[$MAT]}_CC2-boquilla0.4.3mf; mkdir -p $J/gcode/$MAT
python3 $J/perfil_rapido.py "Elegoo $MAT @ECC2" $J/perfil_rapido_$MAT.json >/dev/null
O=(); for i in 0 1 2 14; do O+=(--objeto $i:layer_height=0.28); done                                  # piezas grandes: capa gruesa
O+=(--objeto 0:bottom_shell_layers=6 --objeto 1:sparse_infill_density=12%)
for i in 0 2 3 8 9 10 11 12 13 $(seq 15 29); do O+=(--objeto $i:wall_loops=3); done
# colores elegidos por el usuario (2027-01-02): caja y cubierta en negro
# placas numeradas en orden de impresión: un color tras otro (3 cambios de filamento) y la caja al final
COLOR=(x BLANCO BLANCO NARANJA AZUL NEGRO NEGRO); HEX=(x "#F3F2EE" "#F3F2EE" "#FF5A0A" "#1B3FA8" "#17181B" "#17181B")
QUE=(x Placa-frontal Trasera-paleta-tapones-tornillos Rueda-manivela-engranaje41 Cerrojo-llave-pinones-engranaje43 Cubierta-puente-engranajes37y29 Caja-AL-FINAL)
PL=(); for i in 1 2 3 4 5 6; do PL+=(--placa "${i}de6 ${COLOR[$i]} ${QUE[$i]}"); done
proyecto() { python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf "$1" --perfil $J/perfil_rapido_$MAT.json --color "$2" "${O[@]}" "${PL[@]}" \
  $s/caja.stl@128,142#6 $s/placa.stl@126,133#1 \
  $s/bandeja.stl@126,137#5 $s/puente.stl@126,97#5 $s/engranaje_37.stl@101,184#5 $s/engranaje_29.stl@151,183#5 \
  $s/rueda.stl@128,140#3 $s/engranaje_41.stl@128,164#3 $s/manivela.stl@128,117#3 \
  $s/cerrojo.stl@65.5,121.0#4 $s/llave.stl@186.7,109.4#4 $s/engranaje_43.stl@125.2,168.2#4 $s/pinon_L.stl@221.8,185.7#4 $s/pinon_R.stl@167.8,202.8#4 \
  $s/trasera.stl@79,141.2#2 $s/paleta.stl@164.9,77.8#2 $s/tapon_x3.stl@16.9,42.3#2 $s/tapon_x3.stl@65.4,41.3#2 $s/tapon_x3.stl@90.9,41.5#2 \
  $s/tornillo_eje_x4.stl@12.3,63.4#2 $s/tornillo_eje_x4.stl@63.1,62.3#2 $s/tornillo_eje_x4.stl@198.3,36.7#2 $s/tornillo_eje_x4.stl@83.6,60.8#2 \
  $s/tornillo_ban_x5.stl@103.3,58.3#2 $s/tornillo_ban_x5.stl@16,78.2#2 $s/tornillo_ban_x5.stl@216.9,36.9#2 $s/tornillo_ban_x5.stl@239.4,37.1#2 $s/tornillo_ban_x5.stl@152.4,57.6#2 \
  $s/tornillo_pinon.stl@173.7,54.3#2 $s/tornillo_manivela.stl@203.3,51.4#2 ; }
proyecto $P "#17181B" | tail -2; L=${@:-1 2 3 4 5 6}; T=$(mktemp -d)
for h in $(for i in $L; do echo ${HEX[$i]}; done | sort -u); do proyecto "$T/${h#\#}.3mf" "$h" >/dev/null; done      # cada placa se lamina con su color
lam() { t=$T/p$1; mkdir $t; (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . "$T/$2.3mf" > log.txt 2>&1) || { echo "FALLO placa $1"; tail -5 "$t/log.txt"; return 1; }
  rm -f $J/gcode/$MAT/${1}de6_*.gcode; python3 $J/nombrar.py "$t/plate_$1.gcode" $J/gcode/$MAT "${1}de6" "$3" "$4"; }
n=0; for i in $L; do lam $i "${HEX[$i]#\#}" ${COLOR[$i]} ${QUE[$i]} > $T/$i 2>&1 & n=$((n+1)); [ $((n%3)) = 0 ] && wait; done; wait; for i in $L; do cat $T/$i; done; rm -rf $T
