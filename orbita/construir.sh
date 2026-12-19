#!/usr/bin/env bash
# Órbita: modelo → STL → proyectos 3MF (perfil probado de la Meseta v3 a capa 0,20) → G-code.
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 orbita/orbita.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf     # perfil probado (0,12) del que se parte
# Único cambio de perfil: capa 0,20 (rápido) con el mismo grosor de pieles (sup. 4 × 0,2 = 0,8; inf. 0,2 + 2 × 0,2 = 0,6)
AJ=(--ajuste layer_height=0.2 --ajuste top_shell_layers=4 --ajuste bottom_shell_layers=3
    --ajuste print_settings_id=Dripcoffee_Orbita_PETG_0.20_CC2)
python3 herramientas/proyecto_3mf.py $REF orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf --placa "Orbita negro: anillo + sol" \
  --color "#111111" "${AJ[@]}" orbita/stl/orbita_anillo.stl@98,128 orbita/stl/orbita_sol.stl@172,128
python3 herramientas/proyecto_3mf.py $REF orbita/Dripcoffee-Orbita-BLANCO-CC2.3mf --placa "Orbita blanco: 4 planetas + boton" \
  --color "#FFFFFF" "${AJ[@]}" orbita/stl/orbita_boton.stl@105,128 orbita/stl/orbita_planeta.stl@140,113 \
  orbita/stl/orbita_planeta.stl@140,143 orbita/stl/orbita_planeta.stl@165,113 orbita/stl/orbita_planeta.stl@165,143
mkdir -p orbita/gcode
for par in "NEGRO:anillo-sol" "BLANCO:planetas-boton"; do
  c=${par%%:*}; n=${par#*:}; t=$(mktemp -d)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
     --export-3mf laminado.3mf "$OLDPWD/orbita/Dripcoffee-Orbita-$c-CC2.3mf" > log.txt 2>&1)
  cp "$t/plate_1.gcode" "orbita/gcode/Orbita-$c-$n-CC2.gcode"
  cp "$t/laminado.3mf" "orbita/gcode/Orbita-$c-$n-CC2-laminado.3mf"
  rm -rf "$t"
done
python3 herramientas/check_gcode.py orbita/gcode/Orbita-NEGRO-anillo-sol-CC2.gcode orbita/gcode/Orbita-BLANCO-planetas-boton-CC2.gcode
