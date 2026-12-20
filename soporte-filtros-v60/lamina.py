"""Lámina del soporte de filtros V60: 3 renders + función y compromiso de cada una."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
C = [
    ("A", "Uve", "A_uve_34.png",
     ["Dos raíles en V abrazan solo los bordes.",
      "El papel queda a la vista; casi no hay pieza.",
      "179 × 61 × 89 mm · la más ligera (73 cm³)."]),
    ("B", "Abanico", "B_abanico_dorso.png",
     ["La silueta del filtro, inclinada 15°.",
      "Detrás, 21 nervios radiales: el motivo de la Meseta.",
      "186 × 70 × 133 mm · la más escultórica."]),
    ("C", "Cono", "C_cono_34.png",
     ["Medio cono de 60°, la forma del gotero.",
      "Guarda los filtros ya abiertos, listos para usar.",
      "Ø133 × 103 mm · ocupa poca barra."]),
]
_r = Image.open(H / "render" / C[0][2]).convert("RGB"); _w, _h = _r.size
FONDO = "#%02X%02X%02X" % _r.getpixel((int(_w * .5), int(_h * .1)))
fig = plt.figure(figsize=(18, 8.4), dpi=200, facecolor=FONDO)
fig.text(0.035, 0.93, "Soporte de filtros V60 · direcciones de diseño", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.88, "Conceptos para elegir. Medidas orientativas; aún sin verificar para impresión. "
         "Filtro V60 02 a medir con regla.", fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([0.035, 0.965], [0.85, 0.85], color=LATON, lw=1.2))
for i, (k, nom, img, lineas) in enumerate(C):
    x0 = 0.035 + i * 0.315
    ax = fig.add_axes([x0, 0.26, 0.30, 0.57]); ax.axis("off")
    im = Image.open(H / "render" / img).convert("RGB"); w, h = im.size
    im = im.crop((int(w * .08), int(h * .1), int(w * .92), int(h * .9)))
    m = Image.new("L", im.size, 0); b = int(min(im.size) * .035)
    ImageDraw.Draw(m).rectangle([b, b, im.size[0] - b, im.size[1] - b], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(b / 2))
    ax.imshow(Image.composite(im, Image.new("RGB", im.size, FONDO), m))
    fig.text(x0 + 0.004, 0.205, f"{k}  {nom}", fontsize=18, color=TINTA, weight="bold")
    for j, t in enumerate(lineas):
        fig.text(x0 + 0.004, 0.155 - j * 0.042, t, fontsize=12, color=TINTA if j < 2 else PIEDRA)
fig.savefig(H / "propuestas_soporte_v60.png", facecolor=FONDO)
print("ok")
