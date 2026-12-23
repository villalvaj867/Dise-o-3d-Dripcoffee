"""Lámina: cuna de filtros V60 agrandada (L2) frente a la primera cuna (L)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from lamina_filtros import fundir, TINTA, PIEDRA, LATON

H = Path(__file__).parent


def img(fig, rect, nombre, fondo, rec=.04):
    ax = fig.add_axes(rect); ax.axis("off")
    im = Image.open(H / "render" / nombre).convert("RGB"); w, h = im.size
    ax.imshow(fundir(im.crop((int(w * rec), int(h * rec), int(w * (1 - rec)), int(h * (1 - rec)))), fondo))


r = Image.open(H / "render/f_L2_cuna_grande_frente.png").convert("RGB"); w, h = r.size
F = "#%02X%02X%02X" % r.getpixel((int(w * .5), int(h * .04)))
fig = plt.figure(figsize=(18, 10.5), dpi=170, facecolor=F)
fig.text(0.035, 0.94, "Cuna de filtros V60 · más grande", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.905, "La primera cuna dejaba casi todo el filtro al aire. Ahora los lados suben 82 mm y el frente 62: "
         "abraza más de la mitad del filtro. Sin carga probada; filtros V60 02 de atrezo.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.887, 0.887], color=LATON, lw=1.2))
img(fig, [0.02, 0.22, 0.19, 0.42], "f_L_cuna_34.png", F, .08)
fig.text(0.04, 0.19, "Antes", fontsize=15, color=PIEDRA, weight="bold")
fig.text(0.04, 0.16, "Lados 42 · frente 30 · 1 anclaje", fontsize=11, color=PIEDRA)
img(fig, [0.22, 0.17, 0.37, 0.70], "f_L2_cuna_grande_34.png", F)
img(fig, [0.58, 0.17, 0.40, 0.70], "f_L2_cuna_grande_frente.png", F)
fig.text(0.24, 0.13, "Ahora", fontsize=18, color=TINTA, weight="bold")
for j, t in enumerate(["Lados 82 mm y frente 62 mm (antes 42 y 30): el filtro solo asoma por la boca.",
                       "Pieza de 179 × 88 × 29 mm con 2 anclajes (columnas vecinas) y espalda de 72 mm.",
                       "Imprime de pie sin soportes; sin recovecos; el papel se apoya en el panel."]):
    fig.text(0.24, 0.095 - j * 0.03, t, fontsize=12, color=TINTA if j == 0 else PIEDRA)
fig.savefig(H / "propuestas_hexaorden_cuna_grande.png", facecolor=F)
print("ok")
