#!/usr/bin/env bash
# Fotos de producto de Órbita (bicolor: negro = anillo + sol, blanco = planetas + botón).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p orbita/render
R="python3 scripts/render_producto.py"; Q="--muestras ${MUESTRAS:-64} --ancho 1600 --alto 1600 --exposicion 1.0"
$R orbita/stl/ensamble_negro.stl orbita/render/orbita_34.png --extra orbita/stl/ensamble_blanco.stl:#FFFFFF $Q --angulo 30 --elevacion 38 --distancia 2.6
$R orbita/stl/ensamble_negro.stl orbita/render/orbita_cenital.png --extra orbita/stl/ensamble_blanco.stl:#FFFFFF $Q --angulo 0 --elevacion 82 --distancia 2.4
$R orbita/stl/despiece_negro.stl orbita/render/orbita_despiece.png --extra orbita/stl/despiece_blanco.stl:#FFFFFF $Q --angulo 30 --elevacion 18 --distancia 2.5
