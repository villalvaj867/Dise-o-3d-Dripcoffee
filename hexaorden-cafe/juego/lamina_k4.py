"""Lámina de la K4 (con --01, de la K5): vistas en la pared y corte lateral real (x = 0) que enseña por qué los filtros no caen al frente."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
import seguro as s, filtros_k4 as k
F, TINTA, PIEDRA, LATON = "#F2F2F0", "#111111", "#5C5C58", "#B39256"
c3 = s.c3; p, pila, d = (*k.construye(), k.d); pan = s.j.panel_de((-s.COL, s.COL))
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=F)
fig.text(.04, .93, "Sobre Corriente · filtros V60" + (" 01" if k.MINI else ""), fontsize=30, weight="bold", color=TINTA)
fig.add_artist(plt.Line2D([.04, .1], [.905, .905], color=LATON, lw=2.5))
fig.text(.04, .865, f"La solapa cubre los filtros y la curva del borde baja en {k.N} surcos. Descansan recostados hacia la pared; salen por la derecha.", fontsize=14, color=PIEDRA)
for i, n in enumerate((("K5_lleno", "K5_vacio") if k.MINI else ("K4_lleno", "K4_vacio"))):
    a = fig.add_axes([.03 + .31 * i, .1, .3, .7]); a.imshow(Image.open(s.D / f"render/{n}.png")); a.axis("off")
a = fig.add_axes([.67, .1, .3, .7]); a.set_facecolor(F)
x0 = -30.0                                                    # corte por donde hay pared de respaldo y suelo macizo
for m, c in ((pan, "#BDBDB8"), (pila, "#FFFFFF"), (p, TINTA)):
    for q in m.rotate([0, 90, 0]).slice(-x0).to_polygons(): a.fill(q[:, 0], q[:, 1], fc=c, ec=PIEDRA if c == "#FFFFFF" else "none", lw=.8)
a.set_aspect("equal"); a.axis("off"); a.set_xlim(-12, 80); a.set_ylim(-36, 156)
a.annotate("9°", (24, 104), fontsize=15, color=TINTA, weight="bold"); a.plot([d["zp"], d["zp"]], [-22, 100], color=LATON, lw=1.2, ls=(0, (4, 3)))
a.text(4, 152, "Corte lateral", fontsize=13, weight="bold", color=TINTA)
a.text(2, -33, f"Fondo útil {k.UTIL:.0f} mm", fontsize=10.5, color=PIEDRA)
for i, (t, v) in enumerate((("MEDIDAS", "118 × 151 mm · asoma 56 mm" if k.MINI else "131 × 174 mm · asoma 69 mm"), ("IMPRESIÓN", "PLA · 2 h 33 min · 83 g" if k.MINI else "PLA · 4 h 09 min · 120 g"), ("ANCLAJES", "2, con seguro integrado"))):
    fig.text(.04 + .31 * i, .065, t, fontsize=9.5, color=PIEDRA, weight="bold"); fig.text(.04 + .31 * i, .03, v, fontsize=13, color=TINTA)
fig.savefig(s.D / ("lamina_k5.png" if k.MINI else "lamina_k4.png"), facecolor=F)
