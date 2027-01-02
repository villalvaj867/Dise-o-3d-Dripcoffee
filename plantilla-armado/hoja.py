"""Hoja de revisión del kit a partir del G-code real: cama, trayectorias dentro de la pared y corte por capas.
(herramientas/hoja_impresion.py supone piezas de más de 48 mm de alto.) Uso: python3 hoja.py"""
import re
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Rectangle
D = Path(__file__).resolve().parent; N = "Plantilla-armado-KIT-x6-PLA-CC2"; TI, GR, AZ, FO = "#14181F", "#5D636E", "#1E4FB4", "#F4F4F2"
COL = {"Outer wall": AZ, "Overhang wall": AZ, "Inner wall": "#7FA3EE", "Sparse infill": "#F2541B", "Internal solid infill": "#A8ABB2", "Top surface": "#7D828C", "Bottom surface": "#7D828C", "Internal Bridge": "#C9A7E8"}
txt = (D / "gcode" / f"{N}.gcode").read_text(errors="ignore"); S = []; x = y = z = 0.; c = 0; t = ""; w = .5; h = .28
for l in txt.splitlines():
    if l.startswith(";LAYER_CHANGE"): c += 1
    elif l.startswith(";TYPE:"): t = l[6:].strip()
    elif l.startswith(";WIDTH:"): w = float(l[7:])
    elif l.startswith(";HEIGHT:"): h = float(l[8:])
    elif l.startswith(";Z:"): z = float(l[3:])
    elif l[:3] in ("G1 ", "G0 "):
        a = dict(re.findall(r"([XYE])(-?[\d.]+)", l.split(";")[0])); X, Y = float(a.get("X", x)), float(a.get("Y", y))
        if c and float(a.get("E", 0)) > 0 and (X, Y) != (x, y): S.append((c, x, y, X, Y, COL.get(t, "#C23D0B"), w, z, h))
        x, y = X, Y
n = max(s[0] for s in S)
dato = lambda p: re.search(p, txt)[1].strip()
fig = plt.figure(figsize=(17, 10.4), dpi=110, facecolor=FO)
fig.text(.03, .945, "Plantilla de armado · kit de 6 piezas en PLA", fontsize=23, weight="bold", color=TI); fig.text(.03, .915, f"{N}.gcode", fontsize=10.5, color=GR)


def capa(ax, k, x0, y0, m, tit):
    pt = ax.get_window_extent().width / fig.dpi * 72 / m; q = [s for s in S if s[0] == k and min(s[1], s[3]) < x0 + m and max(s[1], s[3]) > x0]
    ax.add_collection(LineCollection([((s[1], s[2]), (s[3], s[4])) for s in q], colors=[s[5] for s in q], linewidths=[max(s[6] * pt * .9, .4) for s in q], capstyle="round"))
    ax.set_xlim(x0, x0 + m); ax.set_ylim(y0, y0 + m); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(tit, loc="left", fontsize=11.5, color=TI)
    for s in ax.spines.values(): s.set_color("#CFD2D8")


ax = fig.add_axes([.03, .06, .47, .80]); ax.add_patch(Rectangle((0, 0), 256, 28, fc="#F4DDD3", ec="none")); capa(ax, 45, 0, 0, 256, f"Cama 256 × 256 · capa 45 de {n} · franja rosa: purga, libre")
ax = fig.add_axes([.52, .46, .245, .40]); capa(ax, 45, 42, 31, 32, "Pared por dentro (esquina de una L)")
ax = fig.add_axes([.52, .06, .245, .33]); xc = 96.                                     # corte por x = 96: brazo de la L de abajo a la izquierda
P = [(s[2] + (xc - s[1]) / (s[3] - s[1]) * (s[4] - s[2]), s) for s in S if (s[1] - xc) * (s[3] - xc) < 0 and max(s[2], s[4]) < 95]
ax.add_collection(PatchCollection([Rectangle((yy - s[6] / 2, s[7] - s[8]), s[6], s[8]) for yy, s in P], facecolors=[s[5] for _, s in P], edgecolors="white", linewidths=.3))
ax.set_xlim(29, 61); ax.set_ylim(-1, 27); ax.set_aspect("equal"); ax.tick_params(labelsize=8, colors=GR); ax.set_title("Corte del canal (el tablero entra por arriba)", loc="left", fontsize=11.5, color=TI)
yy = .84
for a, b in (("Tiempo", dato(r"estimated printing time \(normal mode\) = (.*)")), ("Material", dato(r"total filament used \[g\] = (.*)") + " g de PLA"), ("Capas", f"{n} × 0,28 mm · sin soportes"), ("Boquilla / cama", "220 °C / 60 °C (PEI texturizada)")):
    fig.text(.79, yy, a, fontsize=10.5, color=GR); fig.text(.79, yy - .024, b, fontsize=14, weight="bold", color=TI); yy -= .062
yy -= .01
for l in (D / "notas.txt").read_text().splitlines():
    if l.startswith("#"): yy -= .014; fig.text(.79, yy, l[2:], fontsize=13, weight="bold", color=AZ); yy -= .028
    else: fig.text(.79, yy, l, fontsize=10.5, color=TI, linespacing=1.3); yy -= .0235 * (1 + l.count("|"))
yy = .03; xx = .03
for k, v in (("pared exterior", AZ), ("pared interior", "#7FA3EE"), ("tabiques", "#F2541B"), ("macizo", "#A8ABB2"), ("puente interno", "#C9A7E8")):
    fig.patches.append(Rectangle((xx, yy - .002), .012, .012, fc=v, transform=fig.transFigure)); fig.text(xx + .016, yy - .001, k, fontsize=10.5, color=GR); xx += .095
fig.savefig(D / "hoja_impresion_plantilla.png"); print(n, "capas")
