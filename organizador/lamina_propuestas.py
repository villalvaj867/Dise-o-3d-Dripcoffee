"""Lámina de propuestas del organizador: 3 renders + una línea de función y compromiso cada uno."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, GRIS, PIEDRA, LATON = "#111111", "#F2F2F0", "#5C5C58", "#B39256"
C = [
    ("A", "Grada", "A_grada_34.png",
     ["Atril de filtros: UFO delante, V60 02 detrás.",
      "Se saca un filtro con una mano, sin mover la pila.",
      "200 × 100 × 70 mm · la pieza más grande."]),
    ("B", "Muelle", "B_muelle_34.png",
     ["Base para escurrir y guardar las dos Mesetas.",
      "Cada copa sigue el cono de su Meseta; 3 desagües.",
      "202 × 100 × 22 mm · la más rápida de imprimir."]),
    ("C", "Estación", "C_estacion_34.png",
     ["A + B en una sola base: todo el ritual en un sitio.",
      "Ocupa el fondo de la barra de un vistazo.",
      "210 × 200 × 70 mm · la impresión más larga."]),
]
# fondo de la lámina = tono real del ciclorama del render (borde superior), para que no se vea recuadro
_r = Image.open(H / "render" / C[0][2]).convert("RGB"); _w, _h = _r.size
FONDO = "#%02X%02X%02X" % _r.getpixel((int(_w * .5), int(_h * .1)))
GRIS = FONDO
fig = plt.figure(figsize=(18, 8.4), dpi=200, facecolor=GRIS)
fig.text(0.04, 0.93, "Organizador de barra · propuestas", fontsize=26, color=TINTA, weight="bold")
fig.text(0.04, 0.885, "Conceptos para elegir. Medidas de filtro aproximadas; aún sin verificar para impresión.",
         fontsize=13, color=PIEDRA)
fig.add_artist(plt.Line2D([0.04, 0.96], [0.86, 0.86], color=LATON, lw=1.2))
for i, (k, nom, img, lineas) in enumerate(C):
    x0 = 0.04 + i * 0.315
    ax = fig.add_axes([x0, 0.25, 0.29, 0.59]); ax.axis("off")
    im = Image.open(H / "render" / img); w, h = im.size
    im = im.convert("RGB").crop((int(w * .06), int(h * .1), int(w * .94), int(h * .9)))
    # funde los bordes del render con el fondo de la lámina (sin recuadro visible)
    m = Image.new("L", im.size, 0); b = int(min(im.size) * .035)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(b / 2))
    ax.imshow(Image.composite(im, Image.new("RGB", im.size, FONDO), m))
    fig.text(x0 + 0.005, 0.20, f"{k}  {nom}", fontsize=19, color=TINTA, weight="bold")
    for j, t in enumerate(lineas):
        fig.text(x0 + 0.005, 0.155 - j * 0.04, t, fontsize=12.5, color=TINTA if j < 2 else PIEDRA)
fig.savefig(H / "propuestas_organizador.png", facecolor=GRIS)
print("ok")
