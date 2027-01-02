"""Lámina de la ronda «comunidad» (fotos de render.sh; tiempos medidos al laminar la talla 02 en PETG). Uso: python3 lamina.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; TTF = D.parents[1] / "marca/fuentes/Montserrat[wght].ttf"
TINTA, PIEDRA, FONDO, LATON = "#111111", "#5C5C58", "#F2F2F0", "#B39256"
def f(peso, px): q = ImageFont.truetype(str(TTF), px); q.set_variation_by_name(peso); return q
T = [("gota", "Gota", "Del arco, la segunda familia favorita", "Una tira cerrada en forma de gota.\nEl abanico cruza la cima y la punta\ndel papel cuelga dentro.", "100 × 58 × 102 mm\n2 h 00 min · 33 g"),
     ("cumbre", "Cumbre", "De la montaña, el modelo que más gusta", "El papel es la nieve y la pieza, la roca.\nDos cimas de laderas paralelas,\nsin adornos.", "189 × 44 × 116 mm\n3 h 10 min · 72 g"),
     ("silueta", "Silueta", "Del bolsillo, la que más se imprime", "El cuarto de círculo del propio filtro\ny un solo bocado para el pulgar.\nLa que más protege el papel.", "128 × 43 × 126 mm\n2 h 27 min · 55 g")]
if __name__ == "__main__":
    W, M, G = 2100, 90, 36; c = (W - 2 * M - 2 * G) // 3; y0 = 262; im = Image.new("RGB", (W, y0 + 2 * c + G + 360), FONDO); d = ImageDraw.Draw(im)
    d.text((M, 56), "Tres propuestas desde la comunidad", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Soporte de mesa para filtros V60, talla 02. Tiempo y gramos en PETG, medidos en el laminador.", font=f("Regular", 30), fill=PIEDRA)
    for i, (k, n, o, t, m) in enumerate(T):
        x, y = M + i * (c + G), y0
        for v in ("34", "frente"): im.paste(Image.open(D / f"render/{k}_{v}.png").convert("RGB").resize((c, c), Image.LANCZOS), (x, y)); y += c + (G if v == "34" else 20)
        d.text((x, y), str(i + 1), font=f("Bold", 42), fill=TINTA); d.text((x + 46, y), n, font=f("Bold", 42), fill=TINTA); d.text((x, y + 60), o, font=f("SemiBold", 25), fill=PIEDRA)
        d.multiline_text((x, y + 104), t, font=f("Regular", 26), fill=TINTA, spacing=8); d.multiline_text((x, y + 224), m, font=f("SemiBold", 25), fill=PIEDRA, spacing=8)
    im.save(D / "propuestas_comunidad.png"); print(im.size)
