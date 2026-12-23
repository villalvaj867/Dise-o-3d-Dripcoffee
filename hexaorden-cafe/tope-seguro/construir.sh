#!/usr/bin/env bash
# Tope de seguro (HexaOrden): modelo → STL → proyecto (2 unidades) → G-code. Perfil de la Órbita sin cambios, sin soportes.
set -euo pipefail
cd "$(dirname "$0")/../.."
C=hexaorden-cafe/tope-seguro
python3 $C/tope.py
python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $C/Dripcoffee-HexaOrden-Tope-Seguro-x2-CC2.3mf \
  --placa "Tope de seguro x2 (HexaOrden)" --color "#111111" $C/stl/tope_seguro.stl@113,128 $C/stl/tope_seguro.stl@143,128
t=$(mktemp -d)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/$C/Dripcoffee-HexaOrden-Tope-Seguro-x2-CC2.3mf" > log.txt 2>&1) || { tail -20 "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" $C/gcode/Tope-Seguro-HexaOrden-x2-CC2.gcode
cp "$t/laminado.3mf" $C/gcode/Tope-Seguro-HexaOrden-x2-CC2-laminado.3mf
rm -rf "$t"
python3 herramientas/check_gcode.py $C/gcode/Tope-Seguro-HexaOrden-x2-CC2.gcode
