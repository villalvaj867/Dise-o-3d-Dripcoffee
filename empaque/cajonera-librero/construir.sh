#!/usr/bin/env bash
# Cajonera: modelo -> 3MF -> G-code. 1-Cajon (imprimir x6), 2-Centro (x2), 3-Rieles (x1, trae los 4). PLA y PETG.
# Presets de fábrica «0.28mm Extra Draft»; cajón y centro en espiral con pasada de 0,5.
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/cajonera-librero; mkdir -p $D/gcode; export D
python3 $D/cajonera.py
E="--ajuste spiral_mode=1 --ajuste wall_loops=1 --ajuste top_shell_layers=0 --ajuste sparse_infill_density=0% --ajuste outer_wall_line_width=0.5 --ajuste inner_wall_line_width=0.5"
uno() { # nombre material piezas ajustes
  N=$1-$2-CC2; m=$2; piezas=$3; shift 3; P=$D/$N.3mf; F=(); [ $m = PLA ] && F=(--filamento "Elegoo PLA Basic @ECC2")
  python3 herramientas/proyecto_3mf.py meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf $P --placa "$N" --color "#FFFFFF" $piezas
  python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" "${F[@]}" "$@"
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { tail "$t/log"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/$N.gcode; cp "$t/l.3mf" $D/gcode/$N-laminado.3mf; rm -rf "$t"
}
R=""; for i in 0 1 2 3; do R="$R $D/stl/riel.stl@$((92 + 24 * i)),132"; done
for m in PLA PETG; do
  uno 1-Cajon $m "$D/stl/cajon.stl@128,136" $E --ajuste bottom_shell_layers=3 & a=$!
  [ "${1:-}" = cajon ] && { wait $a; continue; }   # ./construir.sh cajon: solo relamina el cajón
  uno 2-Centro $m "$D/stl/centro.stl@128,130" $E --ajuste bottom_shell_layers=0 & b=$!
  uno 3-Rieles $m "$R" & c=$!
  wait $a; wait $b; wait $c
done
python3 herramientas/check_gcode.py $D/gcode/*.gcode
