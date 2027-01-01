#!/usr/bin/env bash
# Andén v2.1 (venta): modelo -> 3MF -> G-code. Placa 1: cuerpo (boca abajo). Placa 2: bandeja + vaso + tapa.
# Perfil: el PETG de la Meseta v3 ya impreso (0,12 · 230 °C · 6 mm³/s · retracción). Lo que se ve no cambia desde la v2: capa 0,12, pared exterior 60 mm/s a 1000 mm/s²,
#   1.ª capa del cuerpo (la cubierta) a 15 mm/s, tapa de filtros planchada. El ahorro está en lo que no se ve:
#   viajes rectos por dentro (reduce_crossing_wall=0: el desvío seguía los listones, sumaba 1 h 48 y pasaba 242 m por fuera de la cara vista; ahora 1,5 m),
#   3 perímetros sin relleno en paredes, relleno cada 2 capas, 4 capas en la cara oculta de la cubierta, puente interior a 50 mm/s y 1.ª capa de la placa 2 a 30 mm/s.
# ./construir.sh           todo
# ./construir.sh 0|1|2     solo esa placa
set -euo pipefail
cd "$(dirname "$0")/.."
D=anden-aeropress; S=$D/stl; Q=${1:-todo}; mkdir -p $D/gcode; python3 $D/anden.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
AJ=(--ajuste wall_loops=3 --ajuste reduce_crossing_wall=0 --ajuste infill_combination=1 --ajuste internal_bridge_speed=50 --ajuste top_shell_layers=4
  --ajuste "ironing_type=no ironing"
  --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=200
  --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
  --ajuste outer_wall_speed=60 --ajuste outer_wall_acceleration=1000 --ajuste top_surface_speed=60 --ajuste top_surface_acceleration=1000
  --ajuste print_settings_id=Dripcoffee_Anden_PETG_0.12_CC2)
uno() { n=$1; placa=$2; shift 2; P=$D/Dripcoffee-Anden-v2.1-$n-CC2.3mf
  python3 herramientas/proyecto_3mf.py $REF $P --placa "$placa" --color "#111111" "${AJ[@]}" "$@" > /dev/null
  python3 - $P <<'PY'
# ajustes por objeto: tapa planchada y con 6 capas arriba; fondo de la bandeja macizo; una esquina de prueba a 0,16
import re, sys, zipfile
p = sys.argv[1]; z = zipfile.ZipFile(p); d = {i: z.read(i.filename) for i in z.infolist()}; z.close(); n = "Metadata/model_settings.config"
POR = {"anden_tapa": dict(ironing_type="top", top_shell_layers=6), "anden_bandeja": dict(bottom_shell_layers=8), "anden_esquina16": dict(layer_height=0.16, bottom_shell_layers=4, top_shell_layers=3)}
with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as o:
    for i, b in d.items():
        if i.filename == n:
            b = b.decode()
            for q, aj in POR.items(): b = re.sub(rf'(<object id="\d+">\s*<metadata key="name" value="{q}[^"]*"/>)', lambda m: m[1] + "".join(f'\n    <metadata key="{k}" value="{v}"/>' for k, v in aj.items()), b)
            b = b.encode()
        o.writestr(i.filename, b)
PY
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { cat "$t/result.json"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/Anden-v2.1-$n-CC2.gcode; cp "$t/l.3mf" $D/gcode/Anden-v2.1-$n-CC2-laminado.3mf; rm -rf "$t"; }
ps=()
[[ $Q =~ todo|0 ]] && { uno 0-Prueba "Anden v2.1 prueba de ajuste y acabado" $S/anden_ajuste.stl@128,110 $S/anden_esquina12.stl@80,216 $S/anden_esquina16.stl@176,216 & ps+=($!); }
[[ $Q =~ todo|1 ]] && { uno 1-Cuerpo "Anden v2.1 cuerpo" $S/anden_cuerpo.stl@128,136 & ps+=($!); }
[[ $Q =~ todo|2 ]] && { uno 2-Bandeja-vaso-tapa "Anden v2.1 bandeja + vaso + tapa" --ajuste initial_layer_infill_speed=30 --ajuste initial_layer_speed=20 $S/anden_bandeja.stl@79,139 $S/anden_vaso.stl@202,90 $S/anden_tapa.stl@202,175 & ps+=($!); }
for p in "${ps[@]}"; do wait $p; done
python3 herramientas/check_gcode.py $D/gcode/*Anden-v2.1-*.gcode
