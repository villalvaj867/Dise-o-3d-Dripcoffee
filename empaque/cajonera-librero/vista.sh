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
import frentes
from shapely.geometry import Polygon
def hueca(q, ref=c.cajon()):  # se modela macizo (la espiral lo deja hueco): para la vista se vacía siguiendo cada contorno
    an, zs = frentes.anillos("A_listones"); d = q.vertices[0] - ref.vertices[0]
    M = c.m3.Manifold(c.m3.Mesh(np.array(q.vertices, np.float32), np.array(q.faces, np.uint32)))
    for i, a in enumerate(an):
        z0 = max(zs[i], 1.2); z1 = zs[i + 1] if i + 1 < len(zs) else zs[i] + 5
        g = Polygon(a).buffer(-1.0); g = max(getattr(g, "geoms", [g]), key=lambda g: g.area)
        M -= c.extruir(g, z1 - z0 + .02).translate((d[0], d[1], d[2] + z0))
    return c.malla(M)
for k, ab in (("c", None), ("a", (1, 0))):
    ps = c.montaje(ab)
    trimesh.util.concatenate([hueca(m) if (nn == "cajon") else m for nn, m in ps]).export(f"{T}/{k}.stl")
PY
for k in c a; do
  python3 scripts/render_producto.py $T/nicho.stl $T/$k.png --color "#5A2F27" --extra $T/$k.stl:#EFE9DD --muestras 18 --ancho 860 --alto 800 \
    --angulo $([ $k = c ] && echo 12 || echo 28) --elevacion $([ $k = c ] && echo 10 || echo 24) --distancia 2.3 --exposicion 0.3 > $T/$k.log 2>&1 &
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
