"""Lámina de ideas para barista: 4 renders + función y compromiso de cada una."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
C = [
    ("A", "Descanso de tetera", "A_descanso_tetera_34.png",
     ["Donde dejas la tetera entre vertidos.",
      "21 nervios, como las aletas de la Meseta.",
      "Ø156 × 13 mm · requiere prueba de calor."]),
    ("B", "Soporte de vertido", "B_soporte_vertido_34.png",
     ["Gotero sobre la taza, todo encima de la báscula.",
      "Sirve para V60 y UFO; ves caer el café.",
      "144 × 110 × 112 mm · la más alta."]),
    ("C", "Bandeja de dosis", "C_bandeja_dosis_34.png",
     ["Pesa los granos y viértelos por el pico.",
      "Sin derramar en la tolva del molino.",
      "121 × 76 × 22 mm · la más rápida."]),
    ("D", "Estación de tampeo", "D_estacion_tampeo_34.png",
     ["Portafiltro nivelado para distribuir y tampear.",
      "Para espresso, cesta de 58 mm.",
      "96 × 112 × 42 mm · pieza compacta."]),
]
_r = Image.open(H / "render" / C[0][2]).convert("RGB"); _w, _h = _r.size
FONDO = "#%02X%02X%02X" % _r.getpixel((int(_w * .5), int(_h * .1)))
fig = plt.figure(figsize=(20, 7.6), dpi=200, facecolor=FONDO)
fig.text(0.035, 0.93, "Accesorios para barista · ideas", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.88, "Conceptos para elegir. Medidas orientativas; aún sin verificar para impresión. "
         "Tetera, gotero, taza y portafiltro: atrezo genérico para dar escala.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.85, 0.85], color=LATON, lw=1.2))
for i, (k, nom, img, lineas) in enumerate(C):
    x0 = 0.035 + i * 0.235
    ax = fig.add_axes([x0, 0.27, 0.22, 0.56]); ax.axis("off")
    im = Image.open(H / "render" / img).convert("RGB"); w, h = im.size
    im = im.crop((int(w * .08), int(h * .1), int(w * .92), int(h * .9)))
    m = Image.new("L", im.size, 0); b = int(min(im.size) * .035)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(b / 2))
    ax.imshow(Image.composite(im, Image.new("RGB", im.size, FONDO), m))
    fig.text(x0 + 0.004, 0.215, f"{k}  {nom}", fontsize=18, color=TINTA, weight="bold")
    for j, t in enumerate(lineas):
        fig.text(x0 + 0.004, 0.165 - j * 0.045, t, fontsize=12, color=TINTA if j < 2 else PIEDRA)
fig.savefig(H / "ideas_barista.png", facecolor=FONDO)
print("ok")
