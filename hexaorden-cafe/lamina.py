"""Lámina de propuestas: accesorios de café para el panel HexaOrden (pared completa + 4 conceptos)."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
C = [
    ("A", "Abanico de filtros", "A_filtros_34.png",
     ["Bolsillo con la silueta del V60 02.", "1 anclaje central · 184 × 134 × 28 mm."]),
    ("B", "Aro de gotero", "B_gotero_34.png",
     ["Aro de 60° en C: el asa sale por delante.", "2 anclajes · escurre sobre la barra."]),
    ("C", "Muelle de Mesetas", "C_mesetas_34.png",
     ["Cunas con el perfil real de las aletas.", "V60 + UFO · 2 anclajes · abiertas abajo."]),
    ("D", "Tubos de dosis", "D_tubos_34.png",
     ["5 tubos de pie; cara inferior a 45°.", "3 anclajes · 156 × 121 × 46 mm."]),
]


def fundir(im, fondo, borde=.035):
    m = Image.new("L", im.size, 0); b = int(min(im.size) * borde)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    return Image.composite(im, Image.new("RGB", im.size, fondo), m.filter(ImageFilter.GaussianBlur(b / 2)))


_r = Image.open(H / "render" / C[0][2]).convert("RGB"); _w, _h = _r.size
FONDO = "#%02X%02X%02X" % _r.getpixel((int(_w * .5), int(_h * .1)))
fig = plt.figure(figsize=(18, 14), dpi=200, facecolor=FONDO)
fig.text(0.035, 0.955, "Café en la pared · accesorios para HexaOrden", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.928, "Propuestas. Anclaje reconstruido de la guía v0.4 (falta pasar H.verify con el CAD original). "
         "Sin carga probada. Gotero, filtros, tubos y Mesetas: atrezo.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.912, 0.912], color=LATON, lw=1.2))
ax = fig.add_axes([0.035, 0.40, 0.93, 0.50]); ax.axis("off")
im = Image.open(H / "render/pared_cafe.png").convert("RGB"); w, h = im.size
ax.imshow(fundir(im.crop((0, int(h * .04), w, int(h * .96))), FONDO, .02))
for i, (k, nom, img, lineas) in enumerate(C):
    x0 = 0.035 + i * 0.235
    ax = fig.add_axes([x0, 0.10, 0.22, 0.27]); ax.axis("off")
    im = Image.open(H / "render" / img).convert("RGB"); w, h = im.size
    ax.imshow(fundir(im.crop((int(w * .1), int(h * .1), int(w * .9), int(h * .9))), FONDO))
    fig.text(x0 + 0.004, 0.072, f"{k}  {nom}", fontsize=17, color=TINTA, weight="bold")
    for j, t in enumerate(lineas):
        fig.text(x0 + 0.004, 0.047 - j * 0.022, t, fontsize=11.5, color=TINTA if j == 0 else PIEDRA)
fig.savefig(H / "propuestas_hexaorden_cafe.png", facecolor=FONDO)
print("ok")
