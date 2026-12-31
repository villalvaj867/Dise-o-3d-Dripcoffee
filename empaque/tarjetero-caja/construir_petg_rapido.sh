#!/usr/bin/env bash
# Tarjetero de caja en PETG NORMAL lo más rápido posible (el acabado no importa; al usuario le sobra PETG).
# Filamento probado del usuario con dos cambios: 15 mm³/s y 255 °C, los que Bambu Lab usa para su PETG Basic (perfil X1C).
# El preset de Elegoo para PETG genérico en la CC2 se queda en 11 mm³/s a 250 °C (26 min más lento en la caja normal).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/tarjetero-caja; N=Tarjetero-caja-PETG-RAPIDO-CC2; P=$D/$N.3mf; mkdir -p $D/gcode
python3 $D/tarjetero_caja.py
python3 herramientas/proyecto_3mf.py meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf $P --placa "$N" --color "#111111" $D/stl/tarjetero_caja_ligera.stl@128,136
python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" --ajuste sparse_infill_density=0% --ajuste wall_loops=1 \
  --ajuste outer_wall_line_width=0.6 --ajuste inner_wall_line_width=0.6 --ajuste filament_max_volumetric_speed=15 --ajuste nozzle_temperature=255
t=$(mktemp -d); o=$(realpath $P)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; exit 1; }
cp "$t/plate_1.gcode" $D/gcode/$N.gcode; cp "$t/l.3mf" $D/gcode/$N-laminado.3mf; rm -rf "$t"
python3 herramientas/check_gcode.py $D/gcode/$N.gcode
