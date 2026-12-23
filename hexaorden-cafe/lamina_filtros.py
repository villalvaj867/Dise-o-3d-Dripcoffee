"""Lámina: tres alternativas nuevas de soporte de filtros V60 (K cono, L cuna, M varillas)."""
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


P = [("K", "Cono", "f_K_cono_34.png",
      ["Una copa cónica separada de la pared, como un gotero.",
       "Los filtros se guardan ya abiertos, uno dentro de otro:",
       "se saca uno con la forma lista para el V60.",
       "Estrías verticales por fuera y desagüe Ø6 en el fondo.",
       "1 anclaje · Ø63 × 50 alto · sale 98 mm del panel."]),
     ("L", "Cuna", "f_L_cuna_34.png",
      ["Solo la punta: una V baja recoge la pila de filtros planos,",
       "que se apoyan en el panel. El papel es el protagonista",
       "y el soporte casi desaparece.",
       "Lados de 42 mm y frente de 30 con canto gota.",
       "1 anclaje · 98 × 48 × 29 mm · la pieza más pequeña."]),
     ("M", "Varillas", "f_M_varillas_34.png",
      ["Tres varillas que salen del vértice, como las de un",
       "abanico de mano, sujetan la pila plana por delante.",
       "Abajo, una V corta; arriba, el papel queda libre.",
       "Varillas Ø6,4 → Ø5,6 con remate en gota, a ±30°.",
       "1 anclaje · 106 × 117 × 31 mm."])]

r = Image.open(H / "render/f_L_cuna_34.png").convert("RGB"); w, h = r.size
F = "#%02X%02X%02X" % r.getpixel((int(w * .5), int(h * .05)))
fig = plt.figure(figsize=(18, 9.6), dpi=170, facecolor=F)
fig.text(0.035, 0.935, "Soporte de filtros V60 · tres caminos nuevos", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.895, "Sustituyen al abanico «rayos». Mismo lenguaje de la familia (canto gota, línea de sombra); "
         "los tres imprimen de pie sin soportes. Sin carga probada; filtros V60 02 de atrezo.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.875, 0.875], color=LATON, lw=1.2))
for n, (k, nom, im_, t) in enumerate(P):
    x0 = 0.035 + n * 0.315
    img(fig, [x0, 0.27, 0.30, 0.58], im_, F)
    fig.text(x0 + 0.01, 0.235, f"{k}  {nom}", fontsize=18, color=TINTA, weight="bold")
    for j, l in enumerate(t):
        fig.text(x0 + 0.01, 0.195 - j * 0.033, l, fontsize=11.5, color=TINTA if j < 3 else PIEDRA)
fig.savefig(H / "propuestas_hexaorden_filtros_v60.png", facecolor=F)
print("ok")
