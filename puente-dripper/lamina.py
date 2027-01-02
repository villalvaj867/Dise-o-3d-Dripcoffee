"""Lámina para elegir forma → propuestas_puente.png. Datos de tiempo y gramos leídos del G-code; rigidez, de rigidez.py (rigidez.txt)."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; T, P, L, B = "#111111", "#5C5C58", "#B39256", "#F2F2F0"
def F(w, px): f = ImageFont.truetype(str(D.parent / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(w); return f
Q = [("cinta", "A", "Cinta", "Una lámina que sube, cruza y baja. Los pliegues\nrodean el arco del costado, como agua que cae."),
     ("boveda", "B", "Bóveda", "Cuatro patas que nacen de la placa con arcos.\nLisa y la más estable de las tres."),
     ("biombo", "C", "Biombo", "Una pared acanalada rodea la taza y deja\nel frente abierto. La que más presencia tiene.")]
def gcode(n):
    t = (D / f"gcode/Puente-{n}-PETG-CC2.gcode").read_text(errors="ignore"); g = lambda k: re.search(rf"^; {re.escape(k)}\s*=\s*(.+)$", t, re.M).group(1)
    h, m = re.search(r"(\d+)h (\d+)m", g("estimated printing time (normal mode)")).groups(); return f"{h} h {int(m):02d} min", f"{float(g('total filament used [g]')):.0f} g"
R = {l.split("|")[0]: l.strip().split("|")[1:] for l in (D / "rigidez.txt").read_text().splitlines() if "|" in l}
m, w, g, h1, h2 = 90, 880, 50, 1012, 930; W = 2 * m + 3 * w + 2 * g; im = Image.new("RGB", (W, 290 + h1 + 30 + h2 + 470), B); d = ImageDraw.Draw(im)
d.text((m, 66), "Puente de dripper · tres formas", font=F("Bold", 70), fill=T); d.line((m, 166, m + 130, 166), fill=L, width=4)
d.text((m, 190), "Una sola pieza, sin soportes. Hueco de 65 mm y 105 mm libres para la taza. Dripper, taza y báscula: atrezo. Rigidez calculada.", font=F("Regular", 33), fill=P)
for i, (k, n, t, q) in enumerate(Q):
    x, y = m + i * (w + g), 280
    a = Image.open(D / f"render/{k}_uso.png").convert("RGB"); im.paste(a.resize((w, round(a.height * w / a.width)), 3).crop((0, 0, w, h1)), (x, y))
    a = Image.open(D / f"render/{k}_sola.png").convert("RGB").resize((w, round(1150 * w / 1000)), 3); o = (a.height - h2) // 2; im.paste(a.crop((0, o, w, o + h2)), (x, y + h1 + 20))
    y += h1 + h2 + 50; d.text((x, y), n, font=F("Bold", 48), fill=L); d.text((x + 56, y), t, font=F("Bold", 48), fill=T)
    d.multiline_text((x, y + 72), q, font=F("Regular", 30), fill=T, spacing=9)
    for j, (e, v) in enumerate([("TIEMPO", gcode(k)[0]), ("MATERIAL", gcode(k)[1]), ("CEDE CON 1,2 KG", R[k][0]), ("EMPUJE QUE LO VUELCA", "≈ %d g" % (round(float(R[k][1].split()[0].replace(",", ".")) / .00981 / 10) * 10))]):
        X = x + (j % 2) * 420; Y = y + 186 + (j // 2) * 92; d.text((X, Y), e, font=F("SemiBold", 22), fill=P); d.text((X, Y + 30), v, font=F("Medium", 36), fill=T)
im.save(D / "propuestas_puente.png"); print(im.size)
