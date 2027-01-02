"""Lámina del sistema Mástil → lamina_mastil.png. Tiempo y gramos leídos del G-code."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; T, P, L, B = "#111111", "#5C5C58", "#B39256", "#F2F2F0"
def F(w, px): f = ImageFont.truetype(str(D.parent / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(w); return f
def g(n):
    t = (D / f"gcode/Mastil-{n}-PETG-CC2.gcode").read_text(errors="ignore"); q = lambda k: re.search(rf"^; {re.escape(k)}\s*=\s*(.+)$", t, re.M).group(1)
    s = q("estimated printing time (normal mode)"); h = int((re.search(r"(\d+)h", s) or [0, 0])[1]); m = int(re.search(r"(\d+)m", s)[1]) + (int(re.search(r"(\d+)s", s)[1]) >= 30)
    if m == 60: h, m = h + 1, 0
    return (f"{h} h {m:02d} min" if h else f"{m} min") + f" · {float(q('total filament used [g]')):.0f} g"
M, W = 90, 2700; im = Image.new("RGB", (W, 4300), B); d = ImageDraw.Draw(im)
def foto(n, x, y, w, h, dy=.5, zoom=1.0):
    z = Image.open(D / f"render/{n}.png").convert("RGB"); k = zoom * max(w / z.width, h / z.height); z = z.resize((round(z.width * k), round(z.height * k)), 3); a = (z.width - w) // 2; o = round((z.height - h) * dy); im.paste(z.crop((a, o, a + w, o + h)), (x, y))
def tx(x, y, s, w, px, c=T, e=9): d.multiline_text((x, y), s, font=F(w, px), fill=c, spacing=e)
tx(M, 66, "Mástil", "Bold", 92); d.line((M, 196, M + 130, 196), fill=L, width=4)
tx(M, 222, "Un poste regulable y giratorio para la TIMEMORE Basic 3, al estilo de la Black Mirror Duo.", "Regular", 35, P)
w1 = 1400; foto("uso", M, 300, w1, 1560, .5); x2 = M + w1 + 40; w2 = W - M - x2; foto("atras", x2, 300, w2, 1130, .45)
y = 1464; tx(x2, y, "Núcleo", "Bold", 48); tx(x2 + 210, y + 11, g("nucleo"), "Medium", 36, P)
tx(x2, y + 78, "El cono del Vector entra sin su base en el asiento\ndel aro, que sube y baja cada 10 mm y gira.\nDeja libres la pantalla, el interruptor y el USB-C.\nSe arma a rosca, sin tornillos ni pegamento.", "Regular", 31)
tx(x2, y + 284, "LA BALANZA LEE", "SemiBold", 24, P); tx(x2, y + 316, "Toda el agua vertida", "Medium", 38)
w3 = (W - 2 * M - 80) // 3
def fila(y, Q):
    for i, (f, t, n, q) in enumerate(Q):
        x = M + i * (w3 + 40); foto(f, x, y, w3, 900, .8); Y = y + 928; tx(x, Y, t, "Bold", 42)
        if n: tx(x + d.textlength(t, font=F("Bold", 42)) + 28, Y + 9, g(n), "Medium", 32, P)
        if q: tx(x, Y + 68, q, "Regular", 29)
    return x, Y
fila(1900, [("base", "Con base redonda", None, "El mismo aro, sin adaptador: la base del Vector\ndescansa en la cara plana."), ("v60", "Con base y asa", None, "V60 y similares, de base mayor de Ø84. Arriba\nno hay labio ni nervio que estorbe."),
  ("origami", "Cono suelto", None, "Origami, Crystal Eye sin base y otros conos\nde más de Ø84 de boca.")])
x, Y = fila(3060, [("solo", "El asiento", None, "Un cono de Ø84 a Ø77. Para bases más pequeñas,\nun reductor aparte lo cierra a Ø56: " + g("reductor") + "."), ("pie", "Pie de mesa", "pie", "Cambia la base: el soporte se apoya en la mesa y\nla balanza lee solo la bebida que va cayendo."), ("todo", "Accesorios", None, None)])
for j, (a, b) in enumerate((("Bandeja de dosis", "bandeja"), ("Peine de utensilios", "peine"), ("Cuna para la Meseta", "cuna"), ("Tramo extra de mástil", "tramo"))): tx(x, Y + 68 + 41 * j, a, "Regular", 29); tx(x + 400, Y + 68 + 41 * j, g(b), "Medium", 29, P)
tx(M, 4232, "Impreso en PETG, sin soportes. Balanza, drippers, jarra y utensilios: atrezo. Diseño compatible, sin relación con TIMEMORE. Medidas tomadas de fichas y fotos oficiales.", "Regular", 26, P)
im.save(D / "lamina_mastil.png"); print(im.size)
