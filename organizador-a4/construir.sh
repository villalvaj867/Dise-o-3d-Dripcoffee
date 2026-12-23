#!/usr/bin/env bash
# Organizador A4: modelo → STL → proyectos 3MF (perfil probado de la Meseta v3 a capa 0,20) → G-code.
# Requiere ElegooSlicer 1.5.3.5 en /opt/elegooslicer (ver CLAUDE.md).
set -euo pipefail
cd "$(dirname "$0")/.."
# Perfil: el RÁPIDO de la Órbita sin cambios (capa 0,20, 2 paredes: las paredes de 3 mm salen macizas).
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf     # perfil probado (0,12) del que se parte
# Perfil RÁPIDO sobre el probado de la Meseta v3. Sin tocar: temperaturas 230/245, retracción, z-hop, wipe,
# viajes 400 / 5000, ventilador 40–70 %, ralentizar < 8 s, caudal máx. del PETG 6 mm³/s, costura, Arachne.
AJ=(
  # capa 0,20 con el mismo grosor de pieles (sup. 4 × 0,2 = 0,8; inf. 0,2 + 2 × 0,2 = 0,6)
  --ajuste layer_height=0.2 --ajuste top_shell_layers=4 --ajuste bottom_shell_layers=3
  # lo que no se ve, a velocidades de fábrica de la CC2 (el caudal de 6 mm³/s las limita a ~66 mm/s)
  --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=250
  --ajuste gap_infill_speed=250 --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
  # 2 paredes: en los dientes entran igual pared exterior + interior; la 3.ª solo iba en el cuerpo
  --ajuste wall_loops=2
  # planchado solo en la cara más alta de cada pieza (la que se ve), no en caras ocultas
  --ajuste ironing_type=topmost
  # primera capa algo más rápida (fábrica: 50 / 105 / 500), sigue a 245 °C
  --ajuste initial_layer_speed=30 --ajuste initial_layer_infill_speed=50 --ajuste initial_layer_acceleration=500
  # caras vistas: 80 mm/s y 2000 mm/s² (fábrica: 160 / 5000); el caudal deja la pared exterior en ~71 mm/s
  --ajuste outer_wall_speed=80 --ajuste outer_wall_acceleration=2000
  --ajuste top_surface_speed=80 --ajuste top_surface_acceleration=2000
  --ajuste print_settings_id=Dripcoffee_Orbita_PETG_0.20_rapido_CC2)
python3 organizador-a4/organizador_a4.py
python3 herramientas/proyecto_3mf.py $REF organizador-a4/Organizador-A4-CC2.3mf --placa "Organizador A4" \
  --color "#E8E8E4" "${AJ[@]}" organizador-a4/stl/organizador_a4.stl@128,128
mkdir -p organizador-a4/gcode
t=$(mktemp -d)
(cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . \
   --export-3mf laminado.3mf "$OLDPWD/organizador-a4/Organizador-A4-CC2.3mf" > log.txt 2>&1) || { tail "$t/log.txt"; exit 1; }
cp "$t/plate_1.gcode" organizador-a4/gcode/Organizador-A4-CC2.gcode
cp "$t/laminado.3mf" organizador-a4/gcode/Organizador-A4-CC2-laminado.3mf
rm -rf "$t"
python3 herramientas/check_gcode.py organizador-a4/gcode/Organizador-A4-CC2.gcode
