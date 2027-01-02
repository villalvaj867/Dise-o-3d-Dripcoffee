"""Hoja de revisión de las 3 placas, leída del G-code real → hoja_impresion_ceiba.png"""
import re
from pathlib import Path
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D = Path(__file__).resolve().parent; fig = plt.figure(figsize=(16, 7.4), facecolor="#F2F2F0"); tot = g = 0
for i, f in enumerate(sorted((D / "gcode").glob("?de3_*.gcode"))):
    x = y = 0; c = 0; S = {}; t = f.read_text(errors="ignore")
    for l in t.splitlines():
        if l.startswith(";LAYER_CHANGE"): c += 1
        elif l[:3] in ("G1 ", "G0 "):
            q = dict(re.findall(r"([XYE])(-?[\d.]+)", l.split(";")[0])); X = float(q.get("X", x)); Y = float(q.get("Y", y))
            if c and float(q.get("E", 0)) > 0: S.setdefault(c, []).append(((x, y), (X, Y)))
            x, y = X, Y
    h, m = map(int, re.search(r"_(\d+)h(\d+)min", f.name).groups()); tot += h * 60 + m; gr = float(re.search(r"total filament used \[g\] = ([\d.]+)", t)[1]); g += gr
    ax = fig.add_axes([.03 + .325 * i, .09, .29, .63]); ax.add_collection(LineCollection(S[1], colors="#C9C7BF", linewidths=.7)); ax.add_collection(LineCollection(S[[18, 18, 24][i]], colors="#111111", linewidths=.6))
    ax.axhspan(0, 6, color="#E5B9A8", alpha=.45, lw=0); ax.set_xlim(0, 256); ax.set_ylim(0, 256); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); [s.set_color("#B5B3AB") for s in ax.spines.values()]
    n = f.stem.split("_"); ax.text(0, 282, f"{i+1} de 3 · {n[1]}", fontsize=17, weight="bold", color="#111111"); ax.text(0, 271, n[3].replace("-", " ").replace("arana", "araña"), fontsize=11.5, color="#111111"); ax.text(0, 260.5, f"{h} h {m:02d} min · {gr:.0f} g · {n[2]} · boquilla {n[6][3:-1]} °C · cama {n[7][4:-1]} °C · {c} capas", fontsize=10, color="#5C5C58")
fig.text(.03, .92, "Ceiba · árbol giratorio para llaveros", fontsize=23, weight="bold", color="#111111"); fig.text(.965, .92, f"{tot//60} h {tot%60:02d} min · {g:.0f} g", fontsize=19, ha="right", color="#111111")
fig.text(.03, .03, "Gris claro: primera capa. Negro: una capa intermedia. Franja rosa: zona de purga, debe quedar libre. Todas: PEI texturizada, sin soportes, boquilla 0,4.", fontsize=10.5, color="#5C5C58"); fig.savefig(D / "hoja_impresion_ceiba.png", dpi=110)
