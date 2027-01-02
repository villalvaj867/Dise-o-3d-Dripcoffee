#!/usr/bin/env bash
# Plantilla de armado (melamina 15 mm) en PLA: modelo → proyectos 3MF → G-code del kit (4 L + 2 T) y de la prueba (1 L).
# Perfil: «0.28mm Extra Draft» de fábrica de la CC2 + los cambios de A (ver por qué en cada línea).
# Uso: ./construir.sh [--laminar]      (--laminar salta el modelado)
set -euo pipefail
cd "$(dirname "$0")/.."; J=plantilla-armado; R=$PWD; s=$J/stl; mkdir -p $J/gcode
[ "${1:-}" = "--laminar" ] || python3 $J/plantilla.py
python3 hexaorden-cafe/juego/perfil_pla.py "0.28mm Extra Draft" $J/perfil_pla_028.json > /dev/null
A=(
  # velocidades de fábrica (perfil_pla.py las baja para piezas de vitrina)
  outer_wall_speed=160 outer_wall_acceleration=5000 top_surface_speed=200 reduce_crossing_wall=0 enable_support=0 infill_combination=0
  # líneas anchas: mismas pasadas, más plástico y capas mejor soldadas; el tiempo lo limita el caudal (21 mm³/s de fábrica)
  outer_wall_line_width=0.5 inner_wall_line_width=0.6 internal_solid_infill_line_width=0.6 sparse_infill_line_width=0.6 top_surface_line_width=0.6
  # pared hueca: 2 pieles de 2 líneas + tabiques verticales a 45° (misma dirección en todas las capas)
  wall_loops=2 sparse_infill_density=10% sparse_infill_pattern=alignedrectilinear reduce_infill_retraction=1
  # raíz maciza: 12 capas de placa + 4 dentro de la pared. Con 4 + 4 capas y relleno en medio, la piel interior nacía sobre
  # una lengua de 3 capas en voladizo, justo donde más fuerza lleva (visto en el corte del G-code)
  top_shell_layers=4 bottom_shell_layers=16 top_shell_thickness=0 bottom_shell_thickness=0
  # 220 °C: el valor de fábrica de Elegoo PLA Basic / PLA+ / PRO; suelda mejor las capas que los 210 del PLA genérico
  nozzle_temperature=220 nozzle_temperature_initial_layer=220
  print_settings_id=Plantilla_armado_PLA_0.28_CC2)
a=(); for k in "${A[@]}"; do a+=(--ajuste "$k"); done
L=$s/esquinero_L.stl; T=$s/conector_T.stl
proy() { python3 herramientas/proyecto_3mf.py orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf $J/$1.3mf --perfil $J/perfil_pla_028.json "${a[@]}" --color "#1E4FB4" --placa "$2" "${@:3}" > /dev/null; }
proy Plantilla-armado-KIT-x6-PLA-CC2 "Kit: 4 L + 2 T · PLA" $L@73,62 $L@145,62 $L@73,130 $L@73,198 $T@163,130 $T@163,198
proy Plantilla-armado-PRUEBA-1L-PLA-CC2 "Prueba: 1 L · PLA" $L@128,128
lam() { t=$(mktemp -d); (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf "$R/$J/$1.3mf" > log.txt 2>&1) || { tail -5 "$t/log.txt"; return 1; }
  cp "$t/plate_1.gcode" "$J/gcode/$1.gcode"; cp "$t/laminado.3mf" "$J/gcode/$1-laminado.3mf"; rm -rf "$t"; }
lam Plantilla-armado-KIT-x6-PLA-CC2 & p1=$!; lam Plantilla-armado-PRUEBA-1L-PLA-CC2 & p2=$!; wait $p1; wait $p2
python3 herramientas/check_gcode.py $J/gcode/*.gcode
