"""Lámina de la ronda 2 → propuestas_soporte.png. Tiempo y gramos leídos del G-code; rigidez de rigidez.txt; empuje de soporte.py."""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; T, P, L, B = "#111111", "#5C5C58", "#B39256", "#F2F2F0"
def F(w, px): f = ImageFont.truetype(str(D.parent / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(w); return f
def g(n):
    t = (D / f"gcode/Soporte-{n}-PETG-CC2.gcode").read_text(errors="ignore"); q = lambda k: re.search(rf"^; {re.escape(k)}\s*=\s*(.+)$", t, re.M).group(1)
    h, m = re.search(r"(\d+)h (\d+)m", q("estimated printing time (normal mode)")).groups(); return f"{h} h {int(m):02d} min", f"{float(q('total filament used [g]')):.0f} g"
R = {l.split("|")[0]: l.strip().split("|")[1:] for l in (D / "rigidez.txt").read_text().splitlines() if "|" in l}
emp = lambda k: "≈ %d g" % (round(float(R[k][1].split()[0].replace(",", ".")) / .00981 / 10) * 10)
a, b, c = g("tripode"), g("tripode_largo"), g("c")
Q = [("tripode_uso", "tripode_sola", "1", "Trípode", "Placa y tres patas que se enroscan a mano.\nNo cojea y se guarda desmontado.",
      [("TIEMPO", a[0]), ("MATERIAL", a[1]), ("CEDE CON 1,2 KG", R["tripode"][0]), ("EMPUJE QUE LO VUELCA", emp("tripode"))]),
     ("largo_uso", "tripode_bicolor", "1", "Trípode, patas largas", "La misma placa con otro juego de patas, para\nvaso alto. Abajo, en dos colores.",
      [("SOLO LAS PATAS", b[0]), ("MATERIAL", b[1]), ("HUECO LIBRE", "165 mm"), ("EMPUJE QUE LO VUELCA", emp("largo"))]),
     ("c_uso", "c_sola", "2", "En C", "Una sola pieza, con base para la taza.\nLa silueta clásica; gasta el doble.",
      [("TIEMPO", c[0]), ("MATERIAL", c[1]), ("CEDE CON 1,2 KG", R["c"][0]), ("EMPUJE QUE LO VUELCA", emp("c"))])]
m, w, gp, h1, h2 = 90, 880, 50, 1012, 890; W = 2 * m + 3 * w + 2 * gp; im = Image.new("RGB", (W, 290 + h1 + 30 + h2 + 470), B); d = ImageDraw.Draw(im)
d.text((m, 66), "Soporte de dripper · a partir de la comunidad", font=F("Bold", 66), fill=T); d.line((m, 166, m + 130, 166), fill=L, width=4)
d.text((m, 190), "Diseño propio sobre las dos formas que más se repiten en Printables. Sin soportes. Dripper, taza y báscula: atrezo. Rigidez calculada.", font=F("Regular", 31), fill=P)
for i, (u, s, n, t, q, v) in enumerate(Q):
    x, y = m + i * (w + gp), 280
    z = Image.open(D / f"render/{u}.png").convert("RGB"); im.paste(z.resize((w, round(z.height * w / z.width)), 3).crop((0, 0, w, h1)), (x, y))
    z = Image.open(D / f"render/{s}.png").convert("RGB").resize((w, round(1150 * w / 1000)), 3); o = (z.height - h2) // 2; im.paste(z.crop((0, o, w, o + h2)), (x, y + h1 + 20))
    y += h1 + h2 + 50; d.text((x, y), n, font=F("Bold", 48), fill=L); d.text((x + 48, y), t, font=F("Bold", 48), fill=T); d.multiline_text((x, y + 72), q, font=F("Regular", 30), fill=T, spacing=9)
    for j, (e, k) in enumerate(v):
        X = x + (j % 2) * 420; Y = y + 186 + (j // 2) * 92; d.text((X, Y), e, font=F("SemiBold", 22), fill=P); d.text((X, Y + 30), k, font=F("Medium", 36), fill=T)
im.save(D / "propuestas_soporte.png"); print(im.size)
