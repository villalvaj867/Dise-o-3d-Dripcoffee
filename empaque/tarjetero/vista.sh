#!/usr/bin/env bash
# Vista en uso: pieza de pie sobre la mesa con tarjetas de ejemplo (blancas = postales, crema = Navidad).
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/tarjetero; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "empaque/tarjetero")
import tarjetero as t, trimesh, numpy as np
R = trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0)); T = os.environ["T"]
p = t.pieza(); cs = t.tarjetas()
for c in cs:  # las tarjetas no deben atravesar la pieza
    v = trimesh.boolean.intersection([p, c]).volume; print("choque tarjeta/pieza:", round(v, 2), "mm³"); assert v < 1
for n, m in (("pieza", p), ("postales", trimesh.util.concatenate(cs[:4])), ("navidad", cs[4])):
    m = m.copy(); m.apply_transform(R); m.export(f"{T}/{n}.stl")
PY
R="python3 scripts/render_producto.py $T/pieza.stl"; O="--color #2A2A2A --muestras 32 --ancho 900 --alto 760 --exposicion 0.5"
$R $T/a.png $O --angulo 50 --elevacion 25 --distancia 2.6 > $T/a.log 2>&1 & a=$!
$R $T/b.png $O --angulo 68 --elevacion 22 --distancia 2.6 --extra $T/postales.stl:#FFFFFF --extra $T/navidad.stl:#D9B98A > $T/b.log 2>&1 & b=$!
wait $a; wait $b
python3 - <<'PY'
import os
from PIL import Image, ImageDraw, ImageFont
T = os.environ["T"]; f = ImageFont.truetype("marca/fuentes/" + sorted(x for x in os.listdir("marca/fuentes") if x.endswith(".ttf"))[0], 30)
im = Image.new("RGB", (1800, 840), "#F2F2F0"); d = ImageDraw.Draw(im)
for k, (n, t) in enumerate((("a", "Vacío · 131 × 45 × 46 mm"), ("b", "En uso · 4 postales + 1 de temporada"))):
    im.paste(Image.open(f"{T}/{n}.png").convert("RGB"), (900 * k, 80)); d.text((900 * k + 40, 22), t, fill="#111111", font=f)
im.save("empaque/tarjetero/vista_tarjetero.png")
PY
