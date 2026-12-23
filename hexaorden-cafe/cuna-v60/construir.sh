#!/usr/bin/env bash
# Cuna de filtros V60 (HexaOrden): modelo → STL → proyecto 3MF → G-code.
# Perfil: el rápido de la Órbita (= el probado de la Meseta v3 a capa 0,20, mismos ajustes, ver orbita/construir.sh)
# + soporte en árbol SOLO desde la cama para la punta de la uña superior y bloqueadores en las ranuras (guía §8).
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/../.."
C=hexaorden-cafe/cuna-v60
python3 $C/cuna_v60.py
REF=orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf
AJ=(--ajuste enable_support=1 --ajuste support_on_build_plate_only=1
    --ajuste print_settings_id=Dripcoffee_HexaOrden_PETG_0.20_soporte_cama_CC2)
python3 herramientas/proyecto_3mf.py $REF $C/Dripcoffee-HexaOrden-Cuna-V60-CC2.3mf --placa "Cuna filtros V60 (HexaOrden)" \
  --color "#111111" "${AJ[@]}" \
  --bloqueador 0:$C/stl/cuna_v60_bloqueo_1.stl --bloqueador 0:$C/stl/cuna_v60_bloqueo_2.stl \
  --bloqueador 0:$C/stl/cuna_v60_bloqueo_3.stl --bloqueador 0:$C/stl/cuna_v60_bloqueo_4.stl \
  $C/stl/cuna_v60.stl@128,128
mkdir -p $C/gcode; t=$(mktemp -d)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/$C/Dripcoffee-HexaOrden-Cuna-V60-CC2.3mf" > log.txt 2>&1) || { cat "$t/log.txt" | tail -20; exit 1; }
cp "$t/plate_1.gcode" $C/gcode/Cuna-V60-HexaOrden-x1-CC2.gcode
cp "$t/laminado.3mf" $C/gcode/Cuna-V60-HexaOrden-x1-CC2-laminado.3mf
rm -rf "$t"
python3 herramientas/check_gcode.py $C/gcode/Cuna-V60-HexaOrden-x1-CC2.gcode
python3 $C/auditar_soporte.py $C/gcode/Cuna-V60-HexaOrden-x1-CC2.gcode
