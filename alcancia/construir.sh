#!/usr/bin/env bash
# Alcancía «Primos»: modelo → proyecto de 6 placas (PLA 0,20 de fábrica + MEJORAS de siempre, sin soportes) → 6 G-code.
# Uso: ./construir.sh [--laminar] [placas...]
set -euo pipefail
cd "$(dirname "$0")/.."; J=alcancia; A=$PWD
if [ "${1:-}" = "--laminar" ]; then shift; else (cd $J && python3 alcancia.py >/dev/null); fi
P=$J/Alcancia-Primos-PLA-CC2.3mf; mkdir -p $J/gcode; s=$J/stl
python3 hexaorden-cafe/juego/perfil_pla.py "0.20mm Standard" $J/perfil_pla_020.json >/dev/null
# color de cada placa: 1-3 y 5 oscuro · 4 naranja · 6 blanco
O=(); for i in 0 1 3; do O+=(--objeto $i:wall_loops=3); done                       # cuerpo, puerta, corona
for i in 4 5 7 8 9 10 11 12 13 14 15; do O+=(--objeto $i:wall_loops=4); done        # puente, llave, engranajes, tornillos
O+=(--objeto 0:sparse_infill_density=10% --objeto 6:sparse_infill_density=100%)     # brazos elásticos macizos
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $P --perfil $J/perfil_pla_020.json \
  --ajuste reduce_crossing_wall=0 --ajuste enable_support=0 --ajuste print_settings_id=Alcancia_PLA_0.20_CC2 --color "#26282C" "${O[@]}" \
  --placa "1 Cuerpo (oscuro)" --placa "2 Puerta (oscuro)" --placa "3 Escudo (oscuro)" --placa "4 Corona (naranja)" --placa "5 Puente y llave (oscuro)" --placa "6 Engranajes, brazos y tornillos (blanco)" \
  $s/cuerpo.stl@128,134#1 $s/puerta.stl@128,135#2 $s/escudo.stl@128,135#3 $s/corona.stl@128,135#4 \
  $s/puente.stl@64,186#5 $s/llave.stl@188,95#5 \
  $s/estrella.stl@128,135#6 $s/engranaje_43.stl@155,186#6 $s/engranaje_29.stl@77,160#6 $s/engranaje_41.stl@94,88#6 $s/engranaje_37.stl@174,99#6 \
  $s/tornillo_eje.stl@215,215#6 $s/tornillo_eje.stl@215,190#6 $s/tornillo_eje.stl@40,215#6 $s/tornillo_eje.stl@215,60#6 $s/tornillo_central.stl@40,60#6
N=(x Cuerpo Puerta Escudo Corona Puente-y-llave Engranajes-brazos-tornillos)
lam() { t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice $1 --outputdir . "$A/$P" > log.txt 2>&1) || { tail -5 "$t/log.txt"; return 1; }
  g=$J/gcode/Alcancia-$1-${N[$1]}-PLA-CC2.gcode; cp "$t/plate_$1.gcode" "$g"; rm -rf "$t"; python3 herramientas/check_gcode.py "$g" | sed 's/^ */  /'; }
for i in ${@:-1 2 3 4 5 6}; do lam $i > $J/gcode/.lam_$i.txt 2>&1 & done; wait; for i in ${@:-1 2 3 4 5 6}; do cat $J/gcode/.lam_$i.txt; rm $J/gcode/.lam_$i.txt; done
