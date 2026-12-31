#!/usr/bin/env bash
# Vista vacía y en uso (blancas = postales, crema = Navidad).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/tarjetero-caja; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "empaque/tarjetero-caja")
import tarjetero_caja as t, trimesh
T = os.environ["T"]; R = trimesh.transformations.rotation_matrix(3.14159265 , (0, 0, 1)); cs = t.tarjetas()
for n, m in (("pieza", t.pieza()), ("postales", trimesh.util.concatenate(cs[:4])), ("navidad", cs[4])): m.export(f"{T}/{n}.stl")
PY
R="python3 scripts/render_producto.py $T/pieza.stl"; O="--color #3A3A3A --muestras 20 --ancho 900 --alto 760 --exposicion 0.6 --distancia 2.75"
$R $T/a.png $O --angulo -60 --elevacion 38 > $T/a.log 2>&1 & a=$!
$R $T/b.png $O --angulo -60 --elevacion 28 --extra $T/postales.stl:#FFFFFF --extra $T/navidad.stl:#D9B98A > $T/b.log 2>&1 & b=$!
wait $a; wait $b
python3 - <<'PY'
import os
from PIL import Image, ImageDraw, ImageFont
T = os.environ["T"]; f = ImageFont.truetype("marca/fuentes/" + sorted(x for x in os.listdir("marca/fuentes") if x.endswith(".ttf"))[0], 30)
im = Image.new("RGB", (1800, 840), "#F2F2F0"); d = ImageDraw.Draw(im)
for k, (n, t) in enumerate((("a", "Vacío · 15 × 15 × 8 cm"), ("b", "En uso · 4 postales + 1 de temporada"))):
    im.paste(Image.open(f"{T}/{n}.png").convert("RGB"), (900 * k, 80)); d.text((900 * k + 40, 22), t, fill="#111111", font=f)
im.save("empaque/tarjetero-caja/vista_tarjetero_caja.png")
PY
