#!/usr/bin/env bash
# Organizador A4 ECONÓMICO: lo más barato y rápido (no se vende). PLA con presets DE FÁBRICA de ElegooSlicer
# para la CC2 sobre el proyecto probado: proceso "0.28mm Extra Draft" + filamento "Elegoo PLA Basic"
# (220 °C, cama 60 °C, 21 mm³/s frente a 6 del PETG). Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 organizador-a4/organizador_a4.py --economico
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
P=organizador-a4/Organizador-A4-ECONOMICO-PLA-CC2.3mf
python3 herramientas/proyecto_3mf.py $REF $P --placa "Organizador A4 economico (PLA)" --color "#D9D9D4" \
  organizador-a4/stl/organizador_a4_economico.stl@128,128
python3 herramientas/perfil_fabrica.py $P --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" \
  --filamento "Elegoo PLA Basic @ECC2"
mkdir -p organizador-a4/gcode
t=$(mktemp -d)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/$P" > log.txt 2>&1) || { tail "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" organizador-a4/gcode/Organizador-A4-ECONOMICO-PLA-CC2.gcode
cp "$t/laminado.3mf" organizador-a4/gcode/Organizador-A4-ECONOMICO-PLA-CC2-laminado.3mf
rm -rf "$t"
python3 herramientas/check_gcode.py organizador-a4/gcode/Organizador-A4-ECONOMICO-PLA-CC2.gcode
