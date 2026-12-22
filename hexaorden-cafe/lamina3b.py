"""Lámina de cambios de la ronda 3: abanico de filtros V60 «rayos» y riel de cucharas de cata."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"


def fundir(im, fondo, borde=.035):
    m = Image.new("L", im.size, 0); b = int(min(im.size) * borde)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    return Image.composite(im, Image.new("RGB", im.size, fondo), m.filter(ImageFilter.GaussianBlur(b / 2)))


def img(fig, rect, nombre, fondo, rec=.06):
    ax = fig.add_axes(rect); ax.axis("off")
    im = Image.open(H / "render" / nombre).convert("RGB"); w, h = im.size
    ax.imshow(fundir(im.crop((int(w * rec), int(h * rec), int(w * (1 - rec)), int(h * (1 - rec)))), fondo))


r = Image.open(H / "render/r3_A_frente.png").convert("RGB"); w, h = r.size
F = "#%02X%02X%02X" % r.getpixel((int(w * .5), int(h * .05)))
fig = plt.figure(figsize=(18, 13.5), dpi=170, facecolor=F)
fig.text(0.035, 0.955, "Ronda 3 · abanico de filtros y riel de cata", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.928, "Mismo lenguaje que el resto de la familia (canto gota, línea de sombra). "
         "Sin carga probada; filtros y cucharas de atrezo con medidas supuestas.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.912, 0.912], color=LATON, lw=1.2))

img(fig, [0.02, 0.21, 0.40, 0.66], "r3_A_frente.png", F, .03)
img(fig, [0.40, 0.45, 0.20, 0.42], "r3_A_filtros_34.png", F)
fig.text(0.04, 0.17, "A  Abanico V60 «rayos»", fontsize=18, color=TINTA, weight="bold")
for j, t in enumerate(["11 rayos calados que nacen en el vértice, como el pliegue del filtro:",
                       "el papel blanco se ve a través del negro. Se lee desde lejos.",
                       "El frente baja en curva al centro (12 mm) para sacar un filtro con dos dedos.",
                       "Rayos de 1,6 a 3,4 mm, todos a menos de 36° de la vertical: imprimen de pie.",
                       "1 anclaje central · 184 × 134 × 21 mm · filtros V60 02 aplanados."]):
    fig.text(0.04, 0.14 - j * 0.022, t, fontsize=11.5, color=TINTA if j < 2 else PIEDRA)

img(fig, [0.60, 0.20, 0.38, 0.68], "r3_H_cucharas_cata_34.png", F)
fig.text(0.62, 0.17, "H  Riel de cucharas de cata", fontsize=18, color=TINTA, weight="bold")
for j, t in enumerate(["Cuchara de cata de verdad: cuenco hondo Ø42 × 15 y mango plano de 125",
                       "que sale del borde y abre a una paleta de 13 mm.",
                       "Cuelgan boca abajo por la paleta: el mango entra de frente en una ranura",
                       "de 9,5 mm y el cuenco queda abajo, mirando hacia fuera, escurriendo.",
                       "Riel en cuña a 45° (nace en la cama) · 3 anclajes · 194 mm, paso 48."]):
    fig.text(0.62, 0.14 - j * 0.022, t, fontsize=11.5, color=TINTA if j < 2 else PIEDRA)
fig.savefig(H / "propuestas_hexaorden_ronda3_cambios.png", facecolor=F)
print("ok")
