"""Lámina de los seis bocetos. Uso: python3 lamina.py → propuestas_estilo_filtros.png"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; T, P, L, B = "#111111", "#5C5C58", "#B39256", (246, 245, 241)
def F(w, px): f = ImageFont.truetype(str(D.parents[1] / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(w); return f
Q = [("A", "Lámina", "Una hoja doblada en un solo trazo.\nLimpia, moderna, casi desaparece.", "127 × 170 mm"),
     ("B", "Monolito", "Volumen lleno de esquinas suaves,\ncomo una pieza de cerámica.", "134 × 170 mm"),
     ("C", "Costillas", "Líneas y aire, pariente de las aletas\nde la Meseta. La más ligera.", "127 × 176 mm"),
     ("D", "Refugio", "El propio filtro dibuja el tejado.\nSimétrica y con más carácter.", "179 × 139 mm · la más ancha"),
     ("E", "Estriado", "Cuenco con textura fina y una hoja\nlisa que nace de él. Más cálida.", "136 × 176 mm"),
     ("F", "Sobre", "Bolsillo alto con una sola curva.\nEl papel asoma como una carta.", "127 × 127 mm · sin techo")]
W, m, c, h = 2400, 90, 740, 1130
im = Image.new("RGB", (W, 330 + 2 * h), B); d = ImageDraw.Draw(im)
d.text((m, 70), "Filtros V60 para HexaOrden · seis estilos", font=F("Bold", 66), fill=T); d.line((m, 164, m + 130, 164), fill=L, width=4)
d.text((m, 188), "Misma función en todos: filtros recostados 9°, 40 mm de fondo, labio delantero y dos anclajes.", font=F("Regular", 32), fill=P)
for i, (k, n, t, q) in enumerate(Q):
    x, y = m + (i % 3) * c, 270 + (i // 3) * h
    a = Image.open(D / f"bocetos/{k}.png").convert("RGB"); a = a.crop((120, 40, 1300, 1420)).resize((700, 819), 3); im.paste(a, (x, y))
    d.text((x, y + 835), k, font=F("Bold", 44), fill=L); d.text((x + 52, y + 835), n, font=F("Bold", 44), fill=T)
    d.multiline_text((x, y + 902), t, font=F("Regular", 29), fill=T, spacing=9); d.text((x, y + 992), q, font=F("Medium", 26), fill=P)
im.save(D / "propuestas_estilo_filtros.png")
