"""Lámina de aprobación de Pliegue (fotos de render_fotos.sh). Uso: python3 lamina.py "1 h 20 min" "1 h 45 min"  (tiempos PETG 01 y 02)"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; TTF = D.parents[1] / "marca/fuentes/Montserrat[wght].ttf"
TINTA, PIEDRA, FONDO, LATON = "#111111", "#5C5C58", "#F2F2F0", "#B39256"
def f(peso, px): q = ImageFont.truetype(str(TTF), px); q.set_variation_by_name(peso); return q
if __name__ == "__main__":
    W, M, G = 1920, 90, 30; im = Image.new("RGB", (W, 2230), FONDO); d = ImageDraw.Draw(im)
    d.text((M, 62), "Pliegue", font=f("Bold", 84), fill=TINTA); d.line([(M + 4, 176), (M + 150, 176)], fill=LATON, width=5)
    d.text((M, 200), "Tus filtros V60 de pie en la barra, listos para tomar uno con una mano.", font=f("Regular", 32), fill=PIEDRA)
    y = 275; a = W - 2 * M; hero = Image.open(D / "render/duo.png").convert("RGB"); h = int(a * 1080 / 1920); im.paste(hero.resize((a, h), Image.LANCZOS), (M, y)); y += h + G
    c = (a - 2 * G) // 3
    for i, (n, t) in enumerate((("vacio", "Vacío"), ("detras", "Por detrás: el pie da la base"), ("frente", "De frente"))):
        im.paste(Image.open(D / f"render/{n}.png").convert("RGB").resize((c, c), Image.LANCZOS), (M + i * (c + G), y)); d.text((M + i * (c + G), y + c + 14), t, font=f("Medium", 24), fill=TINTA)
    y += c + 84
    for i, (t, v) in enumerate((("TALLA 01", "118 × 64 × 79 mm"), ("TALLA 02", "139 × 66 × 94 mm"), ("IMPRESIÓN EN PETG", f"01 · {sys.argv[1]}\n02 · {sys.argv[2]}"), ("CAPACIDAD", "Pila de 37 mm"))):
        x = M + i * (a // 4 + 8); d.text((x, y), t, font=f("SemiBold", 21), fill=PIEDRA); d.multiline_text((x, y + 36), v, font=f("Medium", 32), fill=TINTA, spacing=10)
    im.crop((0, 0, W, y + 160)).save(D / "lamina_pliegue.png"); print(im.size, y)
