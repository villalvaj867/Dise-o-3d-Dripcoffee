#!/usr/bin/env bash
# Cajonera montada: cerrada y con un cajón abierto -> vista_cajonera.png
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/cajonera-librero; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "empaque/cajonera-librero")
import cajonera as c, trimesh, numpy as np
T = os.environ["T"]; W, H, F, t = c.HUECO_W, c.HUECO_H, 300, 15
def caja(*b): return trimesh.creation.box(bounds=[b[:3], b[3:]])
n = trimesh.util.concatenate([caja(-t, 0, -t, 0, F, H + t), caja(W, 0, -t, W + t, F, H + t), caja(0, 0, -t, W, F, 0), caja(0, 0, H, W, F, H + t), caja(0, F, 0, W, F + 5, H)])
n.export(f"{T}/nicho.stl")
def hueca(q):  # el cajón se modela macizo (la espiral lo deja hueco): para la vista se le quita el interior
    P, w = c.contorno(); from shapely.geometry import Polygon
    a = c.extruir(max([Polygon(P).buffer(-1.2)], key=lambda g: g.area) if Polygon(P).buffer(-1.2).geom_type == "Polygon" else max(Polygon(P).buffer(-1.2).geoms, key=lambda g: g.area), 300)
    d = q.bounds; a = a.translate(((d[0][0] + d[1][0]) / 2, d[0][1] + c.UNA, d[0][2] + 1.2))
    M = c.m3.Manifold(c.m3.Mesh(np.array(q.vertices, np.float32), np.array(q.faces, np.uint32)))
    return c.malla(M - a)
for k, ab in (("c", None), ("a", (1, 0))):
    ps = c.montaje(ab)
    trimesh.util.concatenate([hueca(m) if (nn == "cajon") else m for nn, m in ps]).export(f"{T}/{k}.stl")
PY
for k in c a; do
  python3 scripts/render_producto.py $T/nicho.stl $T/$k.png --color "#5A2F27" --extra $T/$k.stl:#F4F4F0 --muestras 24 --ancho 860 --alto 800 \
    --angulo $([ $k = c ] && echo 12 || echo 28) --elevacion $([ $k = c ] && echo 10 || echo 24) --distancia 2.1 > $T/$k.log 2>&1 &
done; wait
[ -f $T/a.png ] && [ -f $T/c.png ] || { tail $T/*.log; exit 1; }
python3 - <<'PY'
import os; from PIL import Image, ImageDraw, ImageFont
T = os.environ["T"]; f = ImageFont.truetype("marca/fuentes/Montserrat[wght].ttf", 28); f.set_variation_by_axes([600])
im = Image.new("RGB", (1720, 870), "#F2F2F0"); d = ImageDraw.Draw(im)
for i, (k, t) in enumerate((("c", "Cerrada · 6 cajones en 42 × 41 cm"), ("a", "Un cajón abierto"))):
    im.paste(Image.open(f"{T}/{k}.png").convert("RGB"), (860 * i, 70)); d.text((860 * i + 30, 18), t, fill="#111111", font=f)
im.save("empaque/cajonera-librero/vista_cajonera.png")
PY
