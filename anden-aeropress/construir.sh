#!/usr/bin/env bash
# Andén v2 (venta): modelo -> 3MF -> G-code. Placa 1: cuerpo (boca abajo). Placa 2: bandeja + vaso + tapa.
# Perfil: el PETG de la Meseta v3 ya impreso (0,12 · 230 °C · 6 mm³/s · anti-hilos). Cambia solo la velocidad, porque a la de la Meseta eran 41 h:
#   interior a 200 mm/s y 5000 mm/s² (el caudal lo deja en ~120), pared vista 60 mm/s a 1000 mm/s², 2 perímetros por lado,
#   planchado solo en la tapa de filtros (en el cuerpo la cara planchada queda oculta).
# ./construir.sh           todo
# ./construir.sh 0|1|2     solo esa placa
set -euo pipefail
cd "$(dirname "$0")/.."
D=anden-aeropress; S=$D/stl; Q=${1:-todo}; mkdir -p $D/gcode; python3 $D/anden.py
REF=meseta-v3/gcode/Meseta-v3-PRUEBA-x1-CC2-laminado.3mf
AJ=(--ajuste wall_loops=2 --ajuste "ironing_type=no ironing"
  --ajuste inner_wall_speed=200 --ajuste sparse_infill_speed=200 --ajuste internal_solid_infill_speed=200
  --ajuste default_acceleration=5000 --ajuste inner_wall_acceleration=5000
  --ajuste outer_wall_speed=60 --ajuste outer_wall_acceleration=1000 --ajuste top_surface_speed=60 --ajuste top_surface_acceleration=1000
  --ajuste print_settings_id=Dripcoffee_Anden_PETG_0.12_CC2)
uno() { n=$1; placa=$2; shift 2; P=$D/Dripcoffee-Anden-v2-$n-CC2.3mf
  python3 herramientas/proyecto_3mf.py $REF $P --placa "$placa" --color "#111111" "${AJ[@]}" "$@" > /dev/null
  python3 - $P <<'PY'
# ajustes por objeto: planchado solo en la tapa de filtros; fondo de la bandeja macizo
import re, sys, zipfile, shutil
p = sys.argv[1]; z = zipfile.ZipFile(p); d = {i: z.read(i.filename) for i in z.infolist()}; z.close(); n = "Metadata/model_settings.config"
with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as o:
    for i, b in d.items():
        if i.filename == n: b = re.sub(r'(<object id="\d+">\s*<metadata key="name" value="anden_tapa[^"]*"/>)', r'\1\n    <metadata key="ironing_type" value="top"/>', b.decode()).encode()
        if i.filename == n: b = re.sub(r'(<object id="\d+">\s*<metadata key="name" value="anden_bandeja[^"]*"/>)', r'\1\n    <metadata key="bottom_shell_layers" value="8"/>', b.decode()).encode()   # fondo macizo: 14 capas
        o.writestr(i.filename, b)
PY
  t=$(mktemp -d); o=$(realpath $P)
  (cd "$t" && xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf l.3mf "$o" > log 2>&1) || { cat "$t/result.json"; exit 1; }
  cp "$t/plate_1.gcode" $D/gcode/Anden-v2-$n-CC2.gcode; cp "$t/l.3mf" $D/gcode/Anden-v2-$n-CC2-laminado.3mf; rm -rf "$t"; }
ps=()
[[ $Q =~ todo|1 ]] && { uno 1-Cuerpo "Anden v2 cuerpo" $S/anden_cuerpo.stl@128,136 & ps+=($!); }
[[ $Q =~ todo|2 ]] && { uno 2-Bandeja-vaso-tapa "Anden v2 bandeja + vaso + tapa" $S/anden_bandeja.stl@79,139 $S/anden_vaso.stl@202,90 $S/anden_tapa.stl@202,175 & ps+=($!); }
for p in "${ps[@]}"; do wait $p; done
if [[ $Q =~ todo|0 ]]; then                                    # plantilla de ajuste: 1,12 mm de la cubierta, perfil rápido de uso interno
  N=Anden-v2-0-Plantilla-PETG-CC2
  python3 herramientas/proyecto_3mf.py $REF $D/$N.3mf --placa "Anden v2 plantilla de ajuste" --color "#111111" $S/anden_plantilla.stl@128,136 > /dev/null
  python3 herramientas/perfil_fabrica.py $D/$N.3mf --proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle" > /dev/null
  herramientas/laminar_petg_rapido.sh $D/$N.3mf > /dev/null; rm $D/$N.3mf
fi
python3 herramientas/check_gcode.py $D/gcode/*Anden-v2-*.gcode
