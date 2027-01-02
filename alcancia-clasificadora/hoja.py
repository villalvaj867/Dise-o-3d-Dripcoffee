"""Hoja de revisión de las 8 placas a partir de los G-code. Uso: python3 hoja.py → hoja_impresion_clasificadora.png"""
import re, sys
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D = Path(__file__).resolve().parent
COL = {1: "#1B2F8F", 2: "#9A917C", 3: "#E0A000", 4: "#FF5A0A", 5: "#1B2F8F", 6: "#9A917C", 7: "#E6336B", 8: "#18A999"}
PAP = {1: "azul", 2: "crema", 3: "amarillo", 4: "naranja", 5: "azul", 6: "crema", 7: "rosa", 8: "turquesa"}


def leer(f):
    """Trazos con extrusión: (capa, segmento, tipo)."""
    x = y = 0; c = 0; typ = ""; s = []
    for l in open(f, errors="ignore"):
        if l.startswith(";LAYER_CHANGE"): c += 1
        elif l.startswith(";TYPE:"): typ = l[6:].strip()
        elif l[:3] in ("G1 ", "G0 "):
            a = dict(re.findall(r"([XYE])(-?[\d.]+)", l.split(";")[0])); X = float(a.get("X", x)); Y = float(a.get("Y", y))
            if c and float(a.get("E", 0)) > 0 and (X, Y) != (x, y): s.append((c, ((x, y), (X, Y)), typ))
            x, y = X, Y
    return s


fig = plt.figure(figsize=(19, 11.2), facecolor="#F0EFEB"); fig.text(.03, .955, "Alcancía clasificadora · 8 placas en PLA rápido", fontsize=25, weight="bold", color="#1B1C1F")
tot = 0; g = 0
for i, f in enumerate(sorted((D / "gcode").glob("Clasificadora-*-PLA-CC2.gcode")), 1):
    t = f.read_text(errors="ignore"); tm = re.search(r"estimated printing time \(normal mode\) = (.*)", t)[1].strip(); gr = float(re.search(r"total filament used \[g\] = ([\d.]+)", t)[1])
    h, m_, s_ = (int((re.search(rf"(\d+){u}", tm) or [0, 0])[1]) for u in "hms"); tot += h * 60 + m_ + s_ / 60; g += gr
    ax = fig.add_axes([.025 + .245 * ((i - 1) % 4), .50 - .455 * ((i - 1) // 4), .22, .375]); s = leer(f); n = max(c for c, *_ in s)
    sel = {1: 330, 2: 9, 3: 60, 4: 12, 5: 12, 6: 14, 7: 12, 8: 12}[i]                       # una capa representativa sobre la primera
    ax.add_collection(LineCollection([q for c, q, _ in s if c == 1], colors="#D2D0C8", linewidths=.5))
    ax.add_collection(LineCollection([q for c, q, _ in s if c == sel], colors=COL[i], linewidths=.7))
    ax.axhspan(0, 6, color="#E5B9A8", alpha=.45, lw=0); ax.set_xlim(0, 256); ax.set_ylim(0, 256); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_color("#B5B3AB")
    nom = re.sub(r"Clasificadora-\d-(.*)-PLA-CC2", r"\1", f.stem).replace("-", " ")
    ax.set_title(f"{i}. {nom}", loc="left", fontsize=14, weight="bold", color="#1B1C1F", pad=22); ax.text(0, 260, f"{h} h {m_:02d} min · {gr:.0f} g · {PAP[i]} · {n} capas", fontsize=11, color="#63625D", va="bottom")
fig.text(.97, .955, f"{int(tot // 60)} h {int(tot % 60):02d} min · {g:.0f} g", fontsize=19, ha="right", color="#1B1C1F")
fig.text(.03, .018, "Gris claro: primera capa. Color: una capa intermedia. Franja rosa: zona de purga, debe quedar libre. Sin soportes.", fontsize=11, color="#63625D")
fig.savefig(D / "hoja_impresion_clasificadora.png", dpi=110); print(tot / 60, g)
