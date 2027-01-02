#!/usr/bin/env bash
# Fotos de producto del Cotopaxi (antes: construir.sh).  ./render_fotos.sh
cd "$(dirname "$0")"; mkdir -p render
python3 - <<'P'
import trimesh                                     # las dos tallas juntas, para la foto de escala
for s in ("", "_papel"):
    a, b = (trimesh.load(f"stl/cotopaxi_{t}{s}.stl", process=False) for t in ("01", "02")); a.apply_translation([-122, 0, 0]); b.apply_translation([106, 0, 0]); trimesh.util.concatenate([a, b]).export(f"stl/duo{s}.stl")
P
una() { python3 ../../scripts/render_producto.py stl/$1.stl render/$2.png --extra stl/$1_papel.stl:#FFFFFF --angulo $3 --elevacion $4 --distancia $5 --exposicion ${8} --muestras $7 --ancho ${6%x*} --alto ${6#*x} >/dev/null 2>&1 || echo "falló $2"; }
export -f una; xargs -P4 -L1 bash -c 'una $0 $1 $2 $3 $4 $5 $6 $7' <<'L'
cotopaxi_02 34 28 14 2.15 1400x1050 20 1.35
cotopaxi_02 frente 0 6 2.25 700x700 20 1.35
cotopaxi_02 atras 205 18 2.1 700x700 20 1.35
duo duo 4 12 2.55 1400x700 16 1.35
L
echo listo
