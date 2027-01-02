#!/usr/bin/env bash
# Regenera STL, proyectos y G-code del soporte de filtros (placa de 1 y de 3). PETG probado de la Meseta v3, pared de 2 pasadas de 0,60.
# ./construir.sh        -> versión de LANZAMIENTO: capa 0,16 y costura pintada en la pared de atrás de cada pieza (nombres -CAPA016)
# ./construir.sh rapida -> capa 0,20 sin sufijo; la costura cae en la esquina delantera izquierda. OJO: pisa los archivos de la primera versión (borde curvo)
set -euo pipefail
cd "$(dirname "$0")/.."; D=soporte-filtros; REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf; mkdir -p $D/stl $D/gcode
python3 $D/soporte_filtros.py
python3 -c "
import trimesh, numpy as np
m = trimesh.load('$D/stl/soporte_filtros.stl', process=False); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 0, 1])); m.export('$D/stl/soporte_filtros_girado.stl')"
if [ "${1:-}" = rapida ]; then V=(--ajuste layer_height=0.2); X=; else V=(--ajuste layer_height=0.16 --costura $D/stl/soporte_filtros.stl:12,20,60,99 --costura $D/stl/soporte_filtros_girado.stl:-99,-60,12,20); X=-CAPA016; fi
B=("${V[@]}" --ajuste wall_loops=4 --ajuste outer_wall_line_width=0.6 --ajuste inner_wall_line_width=0.6 --ajuste reduce_crossing_wall=0 --ajuste "ironing_type=no ironing"
 --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=200 --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
 --ajuste outer_wall_speed=60 --ajuste outer_wall_acceleration=1000 --ajuste top_surface_speed=60 --ajuste top_surface_acceleration=1000 --ajuste initial_layer_infill_speed=30 --ajuste initial_layer_speed=20)
placa() { n=$1; shift; python3 herramientas/proyecto_3mf.py $REF $D/$n.3mf --placa "$n" --color "#111111" "${B[@]}" "$@" > /dev/null
  t=$(mktemp -d); p=$PWD; (cd $t; xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf $p/$D/$n.3mf > log 2>&1 || cat result.json)
  cp $t/plate_1.gcode $D/gcode/$n.gcode; cp $t/l.3mf $D/gcode/$n-laminado.3mf; python3 herramientas/check_gcode.py $D/gcode/$n.gcode; }
P=$D/stl/soporte_filtros.stl
placa Soporte-filtros-x1-PETG-CC2$X $P@128,128 &
placa Soporte-filtros-x3-PETG-CC2$X $P@77,82 $P@77,181 $D/stl/soporte_filtros_girado.stl@203,132 &
wait
