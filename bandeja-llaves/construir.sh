#!/usr/bin/env bash
# Bandeja de llaves (uso propio, barata): PLA con presets DE FÁBRICA de ElegooSlicer para la CC2,
# igual que el organizador A4 económico. Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 bandeja-llaves/bandeja_llaves.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
P=bandeja-llaves/Bandeja-llaves-PLA-CC2.3mf
python3 herramientas/proyecto_3mf.py $REF $P --placa "Bandeja de llaves (PLA)" --color "#D9D9D4" \
  bandeja-llaves/stl/bandeja_llaves.stl@128,128
python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" \
  --filamento "Elegoo PLA Basic @ECC2"
mkdir -p bandeja-llaves/gcode
t=$(mktemp -d)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" bandeja-llaves/gcode/Bandeja-llaves-PLA-CC2.gcode
cp "$t/laminado.3mf" bandeja-llaves/gcode/Bandeja-llaves-PLA-CC2-laminado.3mf
rm -rf "$t"
python3 herramientas/check_gcode.py bandeja-llaves/gcode/Bandeja-llaves-PLA-CC2.gcode
