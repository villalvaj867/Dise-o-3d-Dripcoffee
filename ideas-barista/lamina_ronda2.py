"""Lámina de ideas para barista, ronda 2: 4 renders + función y compromiso de cada una."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter, ImageDraw

H = Path(__file__).parent
TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
C = [
    ("A", "Tubos de dosis", "r2_A_tubos_dosis_34.png",
     ["7 tubos con tapa: una dosis pesada por día.",
      "Del tubo al molino, sin volver a pesar.",
      "232 × 34 mm · tubos de 26 × 100 mm."]),
    ("B", "Embudo 58 mm", "r2_B_embudo_58_34.png",
     ["Se apoya en el portafiltro al moler y remover.",
      "Ni un gramo fuera de la cesta.",
      "Ø88 × 36 mm · la más rápida de imprimir."]),
    ("C", "WDT con peana", "r2_C_wdt_peana_34.png",
     ["Mango para 8 agujas de 0,3 mm (se compran).",
      "La peana protege las agujas y las guarda de pie.",
      "Ø62 × 52 mm · pieza pequeña."]),
    ("D", "Estación espresso", "r2_D_estacion_espresso_34.png",
     ["Tamper, WDT, embudo y puck screen en una base.",
      "Cada herramienta en su sitio junto al molino.",
      "206 × 104 × 51 mm · la más completa."]),
]
_r = Image.open(H / "render" / C[0][2]).convert("RGB"); _w, _h = _r.size
FONDO = "#%02X%02X%02X" % _r.getpixel((int(_w * .5), int(_h * .1)))
fig = plt.figure(figsize=(20, 7.6), dpi=200, facecolor=FONDO)
fig.text(0.035, 0.93, "Para barista de especialidad · ronda 2", fontsize=26, color=TINTA, weight="bold")
fig.text(0.035, 0.88, "Conceptos para elegir. Medidas orientativas; aún sin verificar para impresión. "
         "Portafiltro, tamper, agujas y puck screen: atrezo genérico para dar escala.", fontsize=12.5, color=PIEDRA)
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
fig.savefig(H / "ideas_barista_ronda2.png", facecolor=FONDO)
print("ok")
