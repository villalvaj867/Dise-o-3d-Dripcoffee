#!/usr/bin/env bash
# Andén: modelo -> 3MF -> G-code. Placa 1: cuerpo (boca abajo). Placa 2: bandeja + vaso + tapa.
# Mismo perfil que la Órbita: el PETG probado de la Meseta v3 (230 °C, 6 mm³/s, anti-hilos) a capa 0,20, caras vistas a 80 mm/s.
set -euo pipefail
cd "$(dirname "$0")/.."
D=anden-aeropress; mkdir -p $D/gcode; python3 $D/anden.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
AJ=(--ajuste layer_height=0.2 --ajuste top_shell_layers=4 --ajuste bottom_shell_layers=3
  --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=250
  --ajuste gap_infill_speed=250 --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
  --ajuste wall_loops=2 --ajuste ironing_type=topmost
  --ajuste initial_layer_speed=30 --ajuste initial_layer_infill_speed=50 --ajuste initial_layer_acceleration=500
  --ajuste outer_wall_speed=80 --ajuste outer_wall_acceleration=2000 --ajuste top_surface_speed=80 --ajuste top_surface_acceleration=2000
  --ajuste print_settings_id=Dripcoffee_Anden_PETG_0.20_CC2)
uno() { n=$1; placa=$2; shift 2; P=$D/Dripcoffee-Anden-$n-CC2.3mf
  python3 herramientas/proyecto_3mf.py $REF $P --placa "$placa" --color "#111111" "${AJ[@]}" "$@" > /dev/null
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/Anden-$n-CC2.gcode; cp "$t/l.3mf" $D/gcode/Anden-$n-CC2-laminado.3mf; rm -rf "$t"; }
S=$D/stl
uno 1-Cuerpo "Anden cuerpo" $S/anden_cuerpo.stl@128,136 & a=$!
uno 2-Bandeja-vaso-tapa "Anden bandeja + vaso + tapa" $S/anden_bandeja.stl@88,130 $S/anden_vaso.stl@213,88 $S/anden_tapa.stl@213,172 & b=$!
wait $a; wait $b
# Plantilla de ajuste: 1,12 mm de la cubierta, perfil rápido de uso interno (PETG normal, 0,28)
N=Dripcoffee-Anden-0-Plantilla-PETG-CC2
python3 herramientas/proyecto_3mf.py $REF $D/$N.3mf --placa "Anden plantilla de ajuste" --color "#111111" $S/anden_plantilla.stl@128,136 > /dev/null
python3 herramientas/perfil_fabrica.py $D/$N.3mf --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" > /dev/null
herramientas/laminar_petg_rapido.sh $D/$N.3mf > /dev/null; rm $D/$N.3mf
python3 herramientas/check_gcode.py $D/gcode/Dripcoffee-Anden-0-Plantilla-PETG-RAPIDO-CC2.gcode $D/gcode/Anden-1-Cuerpo-CC2.gcode $D/gcode/Anden-2-Bandeja-vaso-tapa-CC2.gcode
