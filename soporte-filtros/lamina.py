"""Lámina de revisión del soporte de filtros.  python3 soporte-filtros/lamina.py   (antes: fotos.py final soporte-filtros/fotos)"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; F = D.parent / "marca/fuentes/Montserrat[wght].ttf"
TINTA, FONDO, GRIS, LATON = "#111111", "#F2F2F0", "#55554F", "#B39256"
def f(peso, px): q = ImageFont.truetype(str(F), px); q.set_variation_by_name(peso); return q
def foto(n, w, h):
    i = Image.open(D / f"fotos/{n}_4x5.png").convert("RGB"); k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS)
    x, y = (i.width - w) // 2, (i.height - h) // 2; return i.crop((x, y, x + w, y + h))
W, H, M = 2400, 2060, 80; im = Image.new("RGB", (W, H), FONDO); d = ImageDraw.Draw(im)
d.text((M, 58), "Soporte de filtros V60 · para 100 filtros", font=f("Bold", 56), fill=TINTA)
d.text((M, 136), "Una sola pieza, sin soportes de impresión. Tiempos medidos en el laminador con el PETG de la Meseta, capa de 0,16.", font=f("Regular", 29), fill=GRIS)
d.line((M, 200, W - M, 200), fill=LATON, width=3)
for n, x, y, w, h, t in (("1_principal", M, 230, 1110, 960, "100 filtros 02"), ("5_en_la_barra", M + 1130, 230, 1110, 960, "En la barra"), ("2_vacio", M, 1210, 735, 640, "Vacío"), ("3_perfil", M + 755, 1210, 735, 640, "De lado: recostado 12°")):
    im.paste(foto(n, w, h), (x, y)); d.text((x + 24, y + 20), t, font=f("SemiBold", 30), fill=TINTA)
x = M + 1530; d.text((x, 1222), "Qué se tomó de cada referencia", font=f("Bold", 32), fill=TINTA); y = 1290
for a, b in (("Hario, soporte oficial", "Cuatro paredes que encierran el papel."), ("MakerWorld y Printables", "Hueco a medida del paquete de 100."), ("Soporte con marco inclinado", "Papel recostado, no en equilibrio."), ("Tus soportes K3 y K4", "Borde recto abajo, sobre todo el piso.")):
    d.text((x, y), a, font=f("SemiBold", 27), fill=TINTA); d.text((x, y + 36), b, font=f("Regular", 26), fill=GRIS); y += 100
d.line((x, y + 4, W - M, y + 4), fill=LATON, width=2)
d.text((x, y + 20), "Hueco de 64 mm de fondo", font=f("SemiBold", 27), fill=TINTA); d.text((x, y + 56), "El boceto anterior tenía 36.", font=f("Regular", 26), fill=GRIS)
for i, (a, b) in enumerate((("2 h 01", "una pieza, 33 g"), ("5 h 21", "placa de 3, 99 g"), ("1 h 47", "por unidad en placa de 3"), ("141 × 84 × 78", "mm, pieza vacía"))):
    q = M + i * 570; d.text((q, 1880), a, font=f("Bold", 54), fill=TINTA); d.text((q, 1952), b, font=f("Regular", 27), fill=GRIS)
im.save(D / "lamina_soporte_filtros.png"); print(im.size)
