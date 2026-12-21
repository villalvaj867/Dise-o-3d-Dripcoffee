"""Láminas de la ronda 2 HexaOrden: soportes (E–I + A corregido) y ganchos (J1–J3)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
SOPORTES = [
    ("E", "Funda balanza mini", "E_balanza_mini_34.png",
     ["La balanza entra de pie y descansa", "en su canto. 2 anclajes · 108 mm."]),
    ("F", "Funda balanza normal", "F_balanza_normal_34.png",
     ["Misma funda para una de 160 × 130.", "3 anclajes · labio con muesca."]),
    ("A", "Filtros V60 (corregido)", "A_filtros_34.png",
     ["El abanico de la ronda 1, ahora con", "1 anclaje central y vértice en cama."]),
    ("G", "Aro de filtros de cesta", "G_filtros_cesta_34.png",
     ["La pila plisada se apoya en un aro", "cónico Ø120. 2 anclajes."]),
    ("H", "Atril de cucharas de cata", "H_cucharas_cata_34.png",
     ["El cuenco asienta en un avellanado;", "el mango cuelga. 4 ranuras abiertas."]),
    ("I", "Pinza de bolsa", "I_pinza_bolsa_34.png",
     ["El borde doblado entra en una ranura", "de 2,6 mm con dientes. 150 mm."]),
]
GANCHOS = [
    ("J1", "Jota", "J1_gancho_jota_34.png",
     ["Varilla Ø9 con remate de bola.", "1 anclaje · lo más discreto."]),
    ("J2", "Jota doble", "J2_gancho_doble_34.png",
     ["Dos jotas sobre una pastilla.", "1 anclaje · paños, jarras."]),
    ("J3", "Clavijas", "J3_clavijas_34.png",
     ["4 clavijas a 45°, punta de bola.", "2 anclajes · tazas, bolsas, llaves."]),
]


def fundir(im, fondo, borde=.035):
    m = Image.new("L", im.size, 0); b = int(min(im.size) * borde)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    return Image.composite(im, Image.new("RGB", im.size, fondo), m.filter(ImageFilter.GaussianBlur(b / 2)))


def fondo_de(nombre):
    r = Image.open(H / "render" / nombre).convert("RGB"); w, h = r.size
    return "#%02X%02X%02X" % r.getpixel((int(w * .5), int(h * .1)))


def mosaico(fig, items, y0, alto, cols, fondo, dx=0.0, esc=1.0):
    ancho = 0.93 / cols
    for n, (k, nom, img, lineas) in enumerate(items):
        fila, col = divmod(n, cols)
        x0 = 0.035 + dx + col * ancho; yb = y0 - fila * (alto + 0.085 * esc)
        ax = fig.add_axes([x0, yb, ancho - 0.015, alto]); ax.axis("off")
        im = Image.open(H / "render" / img).convert("RGB"); w, h = im.size
        ax.imshow(fundir(im.crop((int(w * .08), int(h * .08), int(w * .92), int(h * .92))), fondo))
        fig.text(x0 + 0.004, yb - 0.022 * esc, f"{k}  {nom}", fontsize=16, color=TINTA, weight="bold")
        for j, t in enumerate(lineas):
            fig.text(x0 + 0.004, yb - (0.043 + j * 0.019) * esc, t, fontsize=11, color=TINTA if j == 0 else PIEDRA)


def cabecera(fig, titulo, sub):
    fig.text(0.035, 0.962, titulo, fontsize=26, color=TINTA, weight="bold")
    fig.text(0.035, 0.937, sub, fontsize=12.5, color=PIEDRA)
    fig.add_artist(plt.Line2D([0.035, 0.965], [0.923, 0.923], color=LATON, lw=1.2))


AVISO = ("Propuestas. Anclaje reconstruido de la guía v0.4 (falta H.verify con el CAD original). "
         "Sin carga probada. Balanzas, filtros, cucharas y bolsa: atrezo con medidas supuestas.")

# lámina 1: pared + 6 soportes
F = fondo_de("pared2_cafe.png")
fig = plt.figure(figsize=(18, 20), dpi=170, facecolor=F)
cabecera(fig, "Café en la pared · ronda 2", AVISO)
ax = fig.add_axes([0.035, 0.635, 0.93, 0.275]); ax.axis("off")
im = Image.open(H / "render/pared2_cafe.png").convert("RGB"); w, h = im.size
ax.imshow(fundir(im.crop((0, int(h * .06), w, int(h * .94))), F, .02))
mosaico(fig, SOPORTES, 0.385, 0.205, 3, F)
fig.savefig(H / "propuestas_hexaorden_ronda2.png", facecolor=F)

# lámina 2: ganchos
F = fondo_de("J3_clavijas_34.png")
fig = plt.figure(figsize=(18, 8.6), dpi=170, facecolor=F)
fig.text(0.035, 0.92, "Ganchos HexaOrden", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.87, "Varilla redonda Ø9 que sale a 45° y toca la cama: imprimen de pie sin soportes extra. "
         "Sin carga probada.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.845, 0.845], color=LATON, lw=1.2))
mosaico(fig, GANCHOS, 0.25, 0.57, 3, F, esc=20 / 8.6)
fig.savefig(H / "propuestas_hexaorden_ganchos.png", facecolor=F)
print("ok")
