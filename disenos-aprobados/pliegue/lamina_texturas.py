"""Lámina para elegir textura (fotos de render_texturas.sh; tiempos medidos al laminar la talla 02 en PETG). Uso: python3 lamina_texturas.py"""
from PIL import Image, ImageDraw
from lamina import D, f, TINTA, PIEDRA, FONDO, LATON
T = [("anillo", "Anillo de latón", "Moleteado fino, como el mango de una\nherramienta de barra, y una línea de latón.", "1 h 53 min · 30 g"),
     ("linea", "Línea", "Cuerpo liso y un solo gesto: la línea\nde latón que repite la ola.", "1 h 50 min · 38 g"),
     ("aletas", "Aletas", "63 aletas de canto recto: tres veces\nlas 21 de la Meseta.", "2 h 03 min · 38 g"),
     ("duelas", "Duelas", "Franjas lisas separadas por una ranura\nfina y recta.", "1 h 45 min · 31 g"),
     ("moleteado", "Moleteado", "La misma trama fina del 1, sin latón.\nLa más discreta.", "1 h 54 min · 30 g"),
     ("corriente", "Corriente", "La ola del borde se repite hacia abajo,\ncomo en tu soporte de pared.", "1 h 31 min · 29 g")]
if __name__ == "__main__":
    W, M, G = 2100, 90, 36; c = (W - 2 * M - 2 * G) // 3; im = Image.new("RGB", (W, 260 + 2 * (c + 250)), FONDO); d = ImageDraw.Draw(im)
    d.text((M, 56), "Seis texturas, la misma forma", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Talla 02. Tiempo y gramos en PETG, medidos en el laminador.", font=f("Regular", 30), fill=PIEDRA)
    for i, (k, n, t, h) in enumerate(T):
        x, y = M + (i % 3) * (c + G), 260 + (i // 3) * (c + 250)
        im.paste(Image.open(D / f"render/texturas/{k}.png").convert("RGB").resize((c, c), Image.LANCZOS), (x, y)); y += c + 20
        d.text((x, y), str(i + 1), font=f("Bold", 38), fill=TINTA); d.text((x + 42, y), n, font=f("Bold", 38), fill=TINTA)
        d.multiline_text((x, y + 56), t, font=f("Regular", 25), fill=TINTA, spacing=8); d.text((x, y + 134), h, font=f("SemiBold", 25), fill=PIEDRA)
    im.save(D / "propuestas_texturas.png"); print(im.size)
