"""Lámina del sobre con solapa y sus cuatro superficies → propuestas_sobre_superficies.png (renders de render_sobre.sh)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; T, P, L, B = "#111111", "#5C5C58", "#B39256", "#F2F2F0"
def F(w, px): f = ImageFont.truetype(str(D.parents[1] / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(w); return f
Q = [("S4", "1", "Corriente", "La curva del borde se repite hacia abajo,\ncomo agua que cae, y rodea la esquina."),
     ("S2", "2", "Rayos", "Nervios curvos que nacen en la punta\ndel filtro, como los de un gotero cónico."),
     ("S1", "3", "Estrías", "Canales verticales parejos, clásicos.\nLa curva del borde los va cortando."),
     ("S3", "4", "Panal", "La celda de tu panel como huella:\ngrande abajo, se desvanece al subir.")]
m, w, h, g = 90, 1080, 1010, 60; im = Image.new("RGB", (2 * m + 2 * w + g, 300 + 2 * (h + 240)), B); d = ImageDraw.Draw(im)
d.text((m, 70), "Sobre con solapa · cuatro superficies", font=F("Bold", 66), fill=T); d.line((m, 164, m + 130, 164), fill=L, width=4)
d.text((m, 188), "Cubierto por arriba y a la izquierda; el filtro sale por la derecha. 130 × 173 mm.", font=F("Regular", 32), fill=P)
for i, (k, n, t, q) in enumerate(Q):
    x, y = m + (i % 2) * (w + g), 270 + (i // 2) * (h + 240)
    a = Image.open(D / f"render/{k}.png").convert("RGB"); im.paste(a.resize((w, round(a.height * w / a.width)), 3).crop((0, 40, w, 40 + h)), (x, y))
    d.text((x, y + h + 24), n, font=F("Bold", 44), fill=L); d.text((x + 48, y + h + 24), t, font=F("Bold", 44), fill=T)
    d.multiline_text((x, y + h + 88), q, font=F("Regular", 30), fill=T, spacing=9)
im.save(D / "propuestas_sobre_superficies.png")
