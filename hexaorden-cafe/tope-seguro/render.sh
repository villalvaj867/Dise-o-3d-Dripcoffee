#!/usr/bin/env bash
cd "$(dirname "$0")"; R="python3 ../../scripts/render_producto.py"; O="--acabado satin --muestras 48 --exposicion 1.5 --ancho 1200 --alto 1200"
$R stl/uso_panel.stl render/puesto.png --color "#5C5C58" --extra stl/uso_cuna.stl:#111111 --extra stl/uso_tope.stl:#FFFFFF $O --distancia 1.9 --angulo 24 --elevacion 30 >/dev/null 2>&1
# la pieza es muy pequeña para la cámara del estudio: se amplía ×6 solo para la foto
G=$(mktemp -d)/tope_x6.stl; python3 -c "import trimesh,sys; m=trimesh.load('stl/uso_tope.stl',process=False); m.apply_scale(6); m.export(sys.argv[1])" $G
$R $G render/pieza.png --color "#111111" $O --distancia 2.3 --angulo 35 --elevacion 22 >/dev/null 2>&1
$R $G render/detras.png --color "#111111" $O --distancia 2.3 --angulo 215 --elevacion 25 >/dev/null 2>&1
echo renders listos
