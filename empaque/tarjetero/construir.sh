#!/usr/bin/env bash
# Tarjetero: modelo -> 3MF -> G-code en PLA (el que se imprime) y PETG (comparación). ElegooSlicer en /opt/elegooslicer.
# Preset de fábrica «0.28mm Extra Draft» + modo espiral con línea de 0,62: toda la pieza es UN trazo continuo.
# PLA: filamento de fábrica (21 mm³/s). PETG: el filamento probado del usuario (6 mm³/s).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/tarjetero; mkdir -p $D/gcode; export D
python3 $D/tarjetero.py
uno() {
  m=$1; P=$D/Tarjetero-$m-CC2.3mf; F=(); [ $m = PLA ] && F=(--filamento "Elegoo PLA Basic @ECC2")
  python3 herramientas/proyecto_3mf.py meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf $P \
    --placa "Tarjetero $m" --color "#111111" $D/stl/tarjetero.stl@128,128
  python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" "${F[@]}" \
    --ajuste outer_wall_line_width=0.62 --ajuste inner_wall_line_width=0.62 --ajuste initial_layer_line_width=0.62 \
    --ajuste spiral_mode=1 --ajuste wall_loops=1 --ajuste top_shell_layers=0 --ajuste bottom_shell_layers=0 \
    --ajuste sparse_infill_density=0%
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) \
    || { tail "$t/log"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/Tarjetero-$m-CC2.gcode; cp "$t/l.3mf" $D/gcode/Tarjetero-$m-CC2-laminado.3mf; rm -rf "$t"
}
uno PLA & a=$!; uno PETG & b=$!; wait $a; wait $b
python3 herramientas/check_gcode.py $D/gcode/Tarjetero-PLA-CC2.gcode $D/gcode/Tarjetero-PETG-CC2.gcode
