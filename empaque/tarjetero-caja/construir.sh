#!/usr/bin/env bash
# Tarjetero de caja: modelo -> 3MF -> G-code en PLA, PETG probado y PETG HF. Preset de fábrica «0.28mm Extra Draft».
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/tarjetero-caja; mkdir -p $D/gcode
python3 $D/tarjetero_caja.py
uno() {
  N=Tarjetero-caja-$1-CC2; P=$D/$N.3mf; F=(); [ $1 = PLA ] && F=(--filamento "Elegoo PLA Basic @ECC2")
  python3 herramientas/proyecto_3mf.py meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf $P --placa "$N" --color "#111111" $D/stl/tarjetero_caja.stl@128,136
  python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" "${F[@]}" --ajuste sparse_infill_density=0% --ajuste wall_loops=1 --ajuste outer_wall_line_width=0.6 --ajuste inner_wall_line_width=0.6
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/$N.gcode; cp "$t/l.3mf" $D/gcode/$N-laminado.3mf; rm -rf "$t"
}
uno PLA & a=$!; uno PETG & b=$!; wait $a; wait $b
python3 herramientas/check_gcode.py $D/gcode/Tarjetero-caja-PLA-CC2.gcode $D/gcode/Tarjetero-caja-PETG-CC2.gcode
herramientas/laminar_petg_hf.sh $D/Tarjetero-caja-PETG-CC2.3mf
