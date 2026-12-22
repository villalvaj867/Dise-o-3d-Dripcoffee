"""Lámina de la ronda 3 HexaOrden: el lenguaje de detalle aplicado a la familia de la ronda 2."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"


def fundir(im, fondo, borde=.035):
    from PIL import ImageFilter, ImageDraw
    m = Image.new("L", im.size, 0); b = int(min(im.size) * borde)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    return Image.composite(im, Image.new("RGB", im.size, fondo), m.filter(ImageFilter.GaussianBlur(b / 2)))


def img(ax, nombre, fondo, recorte=.08):
    im = Image.open(H / "render" / nombre).convert("RGB"); w, h = im.size
    ax.axis("off")
    ax.imshow(fundir(im.crop((int(w * recorte), int(h * recorte), int(w * (1 - recorte)), int(h * (1 - recorte)))), fondo))


r = Image.open(H / "render/r3_pared.png").convert("RGB"); w, h = r.size
F = "#%02X%02X%02X" % r.getpixel((int(w * .5), int(h * .05)))
fig = plt.figure(figsize=(18, 25), dpi=160, facecolor=F)
fig.text(0.035, 0.968, "Café en la pared · ronda 3: detalle", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.951, "Misma forma y anclajes que la ronda 2. Cuatro detalles, los mismos en toda la familia, "
         "y todos imprimibles de pie sin soportes.", fontsize=12.5, color=PIEDRA)
fig.text(0.035, 0.939, "Anclaje reconstruido de la guía v0.4 (falta H.verify). Sin carga probada. Atrezo con medidas supuestas.",
         fontsize=11, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.930, 0.930], color=LATON, lw=1.2))

ax = fig.add_axes([0.035, 0.705, 0.93, 0.22]); ax.axis("off")
ax.imshow(fundir(r.crop((0, int(h * .06), w, int(h * .94))), F, .02))

DET = [("r3_detalle_funda.png", "1  Canto gota + 2  línea de sombra",
        ["Aristas redondas arriba y a 45° abajo: sin voladizos.", "Espalda y cuerpo se redondean aparte: el cuerpo flota."]),
       ("r3_detalle_pinza.png", "3  Estría solo donde se toca",
        ["Labio de las fundas, frente de la pinza, aro de cesta.", "Vertical en la impresión: esconde las líneas de capa."]),
       ("r3_detalle_jota.png", "4  Varilla afinada y remate en gota",
        ["Ø9 → Ø7 hacia la punta; la J pisa la cama con un pie", "plano de 1 mm. Las clavijas, bola enrasada por debajo."])]
for i, (im_, tit, lin) in enumerate(DET):
    x0 = 0.035 + i * 0.31
    img(fig.add_axes([x0, 0.47, 0.29, 0.21]), im_, F, .1)
    fig.text(x0 + 0.004, 0.455, tit, fontsize=15, color=TINTA, weight="bold")
    for j, t in enumerate(lin):
        fig.text(x0 + 0.004, 0.440 - j * 0.0135, t, fontsize=10.5, color=TINTA if j == 0 else PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.405, 0.405], color=LATON, lw=0.8))

P = [("A", "Abanico V60 «rayos»", "r3_A_filtros_34.png", "11 rayos calados: se ve el papel."),
     ("E", "Funda balanza mini", "r3_E_balanza_mini_34.png", "Laterales en pendiente; ranura para cable."),
     ("F", "Funda balanza normal", "r3_F_balanza_normal_34.png", "Muesca amplia, labio estriado. 3 anclajes."),
     ("G", "Aro de filtros de cesta", "r3_G_filtros_cesta_34.png", "24 estrías que repiten los pliegues."),
     ("H", "Riel de cucharas de cata", "r3_H_cucharas_cata_34.png", "Cuña a 45°: cuelgan por la paleta."),
     ("I", "Pinza de bolsa", "r3_I_pinza_bolsa_34.png", "Ranura 2,6 mm con boca a 23° y dientes."),
     ("J1", "Jota", "r3_J1_gancho_jota_34.png", "Pastilla 34 × 43; varilla Ø9 → Ø7."),
     ("J2", "Jota doble", "r3_J2_gancho_doble_34.png", "Dos jotas en una pastilla de 58."),
     ("J3", "Clavijas", "r3_J3_clavijas_34.png", "4 clavijas a 45°, bola enrasada.")]
for n, (k, nom, im_, t) in enumerate(P):
    fila, col = divmod(n, 5)
    x0 = 0.035 + col * 0.186; yb = 0.232 - fila * 0.19
    img(fig.add_axes([x0, yb, 0.176, 0.152]), im_, F)
    fig.text(x0 + 0.004, yb - 0.012, f"{k}  {nom}", fontsize=12.5, color=TINTA, weight="bold")
    fig.text(x0 + 0.004, yb - 0.026, t, fontsize=9.5, color=PIEDRA)
fig.savefig(H / "propuestas_hexaorden_ronda3.png", facecolor=F)
print("ok")
