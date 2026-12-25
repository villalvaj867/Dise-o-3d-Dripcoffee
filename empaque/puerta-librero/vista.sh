#!/usr/bin/env bash
# Vista montada (abierta / cerrada) + plano de corte -> lamina_puerta.png
set -euo pipefail
cd "$(dirname "$0")/../.."
D=empaque/puerta-librero; T=$(mktemp -d); export T
python3 - <<'PY'
import sys, os; sys.path.insert(0, "empaque/puerta-librero")
import puerta as p, trimesh, numpy as np
T = os.environ["T"]; b = trimesh.creation.box; W, H = p.HUECO, p.HUECO_H; S = p.piezas()
def caja(x0, y0, z0, x1, y1, z1): return b(bounds=[[x0, y0, z0], [x1, y1, z1]])
F = 300; t = p.TABLA
nicho = trimesh.util.concatenate([caja(-t, -F, -t, 0, 0, H + t), caja(W, -F, -t, W + t, 0, H + t), caja(0, -F, -t, W, 0, 0),
                                  caja(0, -F, H, W, 0, H + t), caja(0, -F - 5, 0, W, -F, H)])
z0 = (H - p.PUERTA_H) / 2; zs = (z0 + 70, z0 + p.PUERTA_H - 50 - p.ALTO_MOVIL)
fijas, moviles = [], []
for z in zs:
    f = p.malla(S["bisagra_fija"]); f.apply_translation((0, 0, z - p.ALTO_FIJA - .3)); fijas.append(f)
    m = p.malla(S["bisagra_puerta"]); m.apply_translation((0, 0, z)); moviles.append(m)
    q = p.malla(S["pasador"]); q.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0)))
    q.apply_translation((p.XA, p.YA, z + p.ALTO_MOVIL)); moviles.append(q)
tir = p.malla(S["tirador"]); tir.apply_translation((0, 0, H / 2 - p.ALTO_TIRADOR / 2)); moviles.append(tir)
lam = caja(p.X0, p.Y0, z0, p.X1, p.Y0 + 3, z0 + p.PUERTA_H)
G = trimesh.transformations.rotation_matrix(np.pi, (0, 0, 1))
for n, a in (("a", 70), ("c", 0)):
    R = trimesh.transformations.rotation_matrix(np.radians(a), (0, 0, 1), (p.XA, p.YA, 0))
    for k, m in (("nicho", nicho), ("negro", trimesh.util.concatenate(fijas + [x.copy().apply_transform(R) for x in moviles])),
                 ("lamina", lam.copy().apply_transform(R))):
        m = m.copy(); m.apply_transform(G); m.export(f"{T}/{n}_{k}.stl")
PY
for n in a c; do
  python3 scripts/render_producto.py $T/${n}_nicho.stl $T/$n.png --color "#6B3A30" --extra $T/${n}_negro.stl:#1A1A1A --extra $T/${n}_lamina.stl:#FFFFFF \
    --muestras 24 --ancho 800 --alto 800 --angulo 28 --elevacion 16 --distancia 2.5 --exposicion 0.4 > $T/$n.log 2>&1 &
done; wait
[ -f $T/a.png ] && [ -f $T/c.png ] || { tail $T/*.log; exit 1; }
python3 - <<'PY'
import os, sys; sys.path.insert(0, "empaque/puerta-librero")
import puerta as p, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
T = os.environ["T"]; f, ax = plt.subplots(1, 3, figsize=(19, 7), facecolor="#F2F2F0")
for a, n, t in zip(ax, "ac", ("Abierta", "Cerrada")): a.imshow(plt.imread(f"{T}/{n}.png")); a.axis("off"); a.set_title(t, loc="left", fontsize=16, weight="bold")
a = ax[2]; W, H = p.PUERTA_W, p.PUERTA_H; a.set_title("Lámina a cortar (3 mm), vista de frente", loc="left", fontsize=16, weight="bold")
a.add_patch(Rectangle((0, 0), W, H, fc="white", ec="#111", lw=2))
for z in (70, H - 50 - p.ALTO_MOVIL): a.add_patch(Rectangle((W - 28, z), 29, p.ALTO_MOVIL, fc="#111"))
a.add_patch(Rectangle((-1, H / 2 - p.ALTO_TIRADOR / 2), 29, p.ALTO_TIRADOR, fc="#111"))
kw = dict(arrowprops=dict(arrowstyle="<->", color="#B08D57", lw=1.6))
def cota(x0, y0, x1, y1, s, dx=0, dy=0, **k): a.annotate("", (x0, y0), (x1, y1), **kw); a.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, s, fontsize=13, **k)
cota(0, H + 18, W, H + 18, f"{W:.0f} mm", dy=6, ha="center"); cota(W + 18, 0, W + 18, H, f"{H:.0f} mm", dx=8, va="center", rotation=90)
cota(W - 50, 0, W - 50, 70, "70 mm", dx=-8, va="center", ha="right"); cota(W - 50, H - 50, W - 50, H, "50 mm", dx=-8, va="center", ha="right")
a.text(W - 45, 82, "bisagra", ha="right", va="center", fontsize=11); a.text(W - 45, H - 62, "bisagra", ha="right", va="center", fontsize=11); a.text(40, H / 2, "tirador\n(al centro)", ha="left", va="center", fontsize=11)
a.set_xlim(-15, W + 50); a.set_ylim(-15, H + 45); a.set_aspect("equal"); a.axis("off")
f.tight_layout(); f.savefig("empaque/puerta-librero/lamina_puerta.png", dpi=95)
PY
