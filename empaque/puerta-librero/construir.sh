#!/usr/bin/env bash
# Herrajes de UNA puerta: modelo -> 3MF -> G-code en PLA y PETG (comparación). Presets de fábrica como el tarjetero (sin espiral).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/puerta-librero; mkdir -p $D/gcode; export D
python3 $D/puerta.py
uno() {
  m=$1; P=$D/Puerta-librero-$m-CC2.3mf; F=(); [ $m = PLA ] && F=(--filamento "Elegoo PLA Basic @ECC2")
  python3 herramientas/proyecto_3mf.py meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf $P --placa "Puerta librero $m" --color "#111111" \
    $D/stl/bisagra_fija.stl@90,130 $D/stl/bisagra_fija.stl@106,130 $D/stl/tirador.stl@134,130 \
    $D/stl/bisagra_puerta.stl@176,112 $D/stl/bisagra_puerta.stl@176,127 $D/stl/pasador.stl@184,142 $D/stl/pasador.stl@184,155
  python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" "${F[@]}" \
    --ajuste outer_wall_line_width=0.6 --ajuste inner_wall_line_width=0.6
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) \
    || { tail "$t/log"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/Puerta-librero-$m-CC2.gcode; cp "$t/l.3mf" $D/gcode/Puerta-librero-$m-CC2-laminado.3mf; rm -rf "$t"
}
uno PLA & a=$!; uno PETG & b=$!; wait $a; wait $b
python3 herramientas/check_gcode.py $D/gcode/Puerta-librero-PLA-CC2.gcode $D/gcode/Puerta-librero-PETG-CC2.gcode
