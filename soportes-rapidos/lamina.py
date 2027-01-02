"""Lámina para elegir: 4 bocetos con sus tiempos medidos.  python3 soportes-rapidos/lamina.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; F = D.parent / "marca/fuentes/Montserrat[wght].ttf"
TINTA, FONDO, GRIS, LATON = "#111111", "#F2F2F0", "#55554F", "#B39256"
def f(peso, px): q = ImageFont.truetype(str(F), px); q.set_variation_by_name(peso); return q
# capa 0,20, PETG probado (230 °C, 6 mm³/s): medir.sh y placas.sh, 2027-01-02
C = [("A", "Soporte de filtros", "1 h 28", "31 g", "146 × 58 × 64 mm", "Placa de 7: 10 h 05", ["Los filtros de cono, de pie y a la mano.", "Una pieza para 01, 02 y 03."]),
     ("B", "Posagotero", "1 h 04", "22 g", "Ø94 × 30 mm", "Placa de 4: 4 h 13", ["El gotero mojado descansa y escurre", "dentro, no sobre la mesa."]),
     ("C", "Base de molino", "1 h 12", "20 g", "Ø92 × 28 mm", "Placa de 4: 4 h 44", ["El molino manual queda de pie y firme.", "El plato recoge lo que cae."]),
     ("D", "Bandeja de tamper", "1 h 08", "24 g", "127 × 63 × 18 mm", "Placa de 3: 3 h 20", ["Tamper y distribuidor de 58 mm,", "juntos y sin rodar."])]
W, H, M, K = 2400, 1640, 90, 600
im = Image.new("RGB", (W, H), FONDO); d = ImageDraw.Draw(im)
d.text((M, 70), "Soportes de una hora · bocetos para elegir", font=f("Bold", 58), fill=TINTA)
d.text((M, 152), "Una sola pieza, sin soportes de impresión. Tiempos medidos en el laminador, con el PETG de la Meseta y capa de 0,20.", font=f("Regular", 29), fill=GRIS)
d.line((M, 218, W - M, 218), fill=LATON, width=3)
for i, (k, n, t, g, med, pl, fr) in enumerate(C):
    x = i * K; im.paste(Image.open(D / f"render/{k}.png").convert("RGB").resize((K, K), Image.LANCZOS), (x, 250))
    s = Image.open(D / f"render/{k}_sola.png").convert("RGB"); q = s.width // 7; b = 55 if k == "A" else 0; im.paste(s.crop((0, q + b, s.width, s.height - q + b)).resize((K, K * 5 // 7), Image.LANCZOS), (x, 250 + K))
    y = 250 + K + K * 5 // 7 + 34; x = i * K + 46
    d.text((x, y), k, font=f("Bold", 40), fill=TINTA); d.text((x + 50, y), n, font=f("SemiBold", 40), fill=TINTA)
    for j, l in enumerate(fr): d.text((x, y + 62 + 34 * j), l, font=f("Regular", 26), fill=GRIS)
    d.text((x, y + 150), t, font=f("Bold", 52), fill=TINTA); w = d.textlength(t, font=f("Bold", 52)); d.text((x + w + 22, y + 170), g, font=f("Medium", 32), fill=TINTA)
    d.text((x, y + 226), pl, font=f("Medium", 27), fill=TINTA); d.text((x, y + 264), med, font=f("Regular", 26), fill=GRIS)
im.save(D / "propuestas_soportes_rapidos.png"); print(im.size)
