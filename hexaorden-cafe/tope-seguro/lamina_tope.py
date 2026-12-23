"""Lámina del tope de seguro: puesto, pieza y corte lateral (calculado sobre las mallas) con el modo de uso."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tope as t
from pathlib import Path
from PIL import Image
D = Path(__file__).parent; TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
F = "#%02X%02X%02X" % Image.open(D / "render/puesto.png").convert("RGB").getpixel((30, 30))


def corte(ax, m, x, c, z=1):
    """Sección en el plano x, dibujada en (z, y)."""
    for p in m.transform([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0]]).slice(x).to_polygons():
        ax.fill(*np.array(p).T, c, zorder=z, lw=0)


fig = plt.figure(figsize=(18, 9.6), dpi=130, facecolor=F)
fig.text(.035, .935, "Tope de seguro · cuna de filtros V60", fontsize=26, color=TINTA, weight="bold")
fig.text(.035, .895, "Clip aparte: no hay que repetir la cuna. En blanco solo para que se vea; queda detrás de los filtros. "
         "Sin probar en el panel real.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([.035, .965], [.875, .875], color=LATON, lw=1.2))
for r, f in (([.02, .16, .36, .69], "puesto.png"), ([.385, .50, .20, .36], "pieza.png"), ([.385, .14, .20, .36], "detras.png")):
    ax = fig.add_axes(r); ax.axis("off"); ax.imshow(Image.open(D / "render" / f))
ax = fig.add_axes([.62, .15, .35, .70]); ax.set_facecolor(F); ax.axis("off"); ax.set_aspect("equal")
pieza, fil = t.cu.fv.l2_cuna_grande(); sx, sy = t.cu.c1.lugar(5, 3, True)
pan = t.cu.c1.panel(11, 8).translate([-sx, -sy, 0])
corte(ax, pan, 1.0, PIEDRA); corte(ax, pieza, 1.0, TINTA); corte(ax, t.solido(), 1.0, LATON, 2)
ax.axvline(-12, color=PIEDRA, lw=1); ax.set_xlim(-16, 46); ax.set_ylim(-4, 58)
for s, xy, tx in (("Diente a 45° detrás del panel", (-5.3, 35), (24, 34)), ("Lengüeta: aprieta aquí", (4.6, 48.5), (24, 51)),
                  ("Cuna: solo sube 0,5 mm", (2.5, 14.2), (24, 22)), ("Frente de la cuna", (21, 41), (24, 43))):
    ax.annotate(s, xy, tx, fontsize=11.5, color=TINTA, va="center", arrowprops=dict(arrowstyle="-", color=PIEDRA, lw=.9))
ax.text(-12.6, 5, "pared", rotation=90, ha="right", fontsize=10, color=PIEDRA)
fig.text(.62, .12, "Corte lateral por el diente", fontsize=11, color=PIEDRA)
for x, a, b in ((.035, "Poner", "Cuna colgada, sin filtros. Aprieta la lengüeta, mételo y suelta."),
                (.385, "Quitar", "Aprieta la lengüeta hacia abajo y tira."),
                (.62, "Freno", "La cuna necesita subir 3,85 mm para soltarse.")):
    fig.text(x, .075, a, fontsize=14, color=TINTA, weight="bold"); fig.text(x, .045, b, fontsize=11.5, color=PIEDRA)
fig.savefig(D / "lamina_tope.png", facecolor=F)
