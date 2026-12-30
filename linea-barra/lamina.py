"""Lámina de la línea y comparación del best seller, en la identidad de BRAND.md. Usa render/ y investigacion/evaluar.py."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).parent; sys.path.insert(0, str(D / "investigacion")); import evaluar as ev
T, P, G, L = "#111111", "#5C5C58", "#F2F2F0", "#B39256"
def F(peso, px):
    f = ImageFont.truetype(str(D.parent / "marca/fuentes/Montserrat[wght].ttf"), px); f.set_variation_by_name(peso); return f
C = [("valle", "Valle", "Soporte de filtros V60 01 y 02", "4 h 11 · 76 g"), ("istmo", "Istmo", "Pinza de bolsa de una sola pieza", "1 h 50 · 31 g"),
     ("surco", "Surco", "WDT con peana, agujas cambiables", "3 h 55 · 54 g"), ("crater", "Cráter", "Estación de tampeo de 58", "6 h 17 · 121 g"),
     ("cauce", "Cauce", "Embudo dosificador de 58", "2 h 01 · 34 g"), ("cuenca", "Cuenca", "Bandeja de dosis en gota", "1 h 44 · 33 g"),
     ("estrato", "Estrato", "Dosis que se enroscan entre sí", "9 h 14 · 131 g (4 pisos)")]
W, m, c, s = 2400, 80, 560, 0
im = Image.new("RGB", (W, 1880), G); d = ImageDraw.Draw(im)
d.text((m, 70), "Línea de barra", font=F("Bold", 76), fill=T); d.line((m, 172, m + 130, 172), fill=L, width=4)
d.text((m, 192), "Siete accesorios que la comunidad imprime, diseñados de nuevo. PETG, sin soportes. Propuesta sin imprimir.", font=F("Regular", 31), fill=P)
for i, (r, n, q, t) in enumerate(C):
    x, y = m + (i % 4) * c, 290 + (i // 4) * 790
    im.paste(Image.open(D / f"render/{r}.png").convert("RGB").resize((c - 20, c - 20), 3), (x, y))
    d.text((x, y + 565), n, font=F("Bold", 40), fill=T); d.text((x, y + 620), q, font=F("Regular", 26), fill=T); d.text((x, y + 660), t, font=F("Regular", 25), fill=P)
im.save(D / "lamina_linea.png")

o = sorted(range(7), key=lambda i: -ev.T[i]); im = Image.new("RGB", (2000, 1250), G); d = ImageDraw.Draw(im)
d.text((m, 70), "Valle queda primero; Istmo, a cinco puntos", font=F("Bold", 58), fill=T); d.line((m, 156, m + 130, 156), fill=L, width=4)
d.text((m, 176), "Puntuación sobre 100. Notas de 1 a 5 por criterio; el número pequeño es su peso.", font=F("Regular", 29), fill=P)
col = ["Demanda", "Pago", "Afinidad", "Contacto", "Universal", "Fabricación"]; x0 = 1010
for j, h in enumerate(col):
    d.text((x0 + j * 160 + 60, 262), h, font=F("SemiBold", 23), fill=T, anchor="mm"); d.text((x0 + j * 160 + 60, 292), f"{ev.PESO[j]*100:.0f} %", font=F("Regular", 20), fill=P, anchor="mm")
for k, i in enumerate(o):
    y = 330 + k * 108; w = ev.T[i] / 100 * 620
    d.text((m, y + 26), ev.n[i], font=F("Bold", 34), fill=T, anchor="lm"); d.rectangle((270, y + 4, 270 + w, y + 50), fill=T if k < 2 else "#B9B9B4")
    d.text((270 + w + 18, y + 27), f"{ev.T[i]:.0f}", font=F("Bold", 32), fill=T, anchor="lm")
    for j in range(6): d.text((x0 + j * 160 + 60, y + 27), f"{ev.M[i][j]:.1f}".replace(".", ","), font=F("Regular", 28), fill=T, anchor="mm")
    d.line((m, y + 80, 2000 - m, y + 80), fill="#DADAD6", width=1)
for k, t in enumerate(["Demanda: descargas en Printables, 30-12-2026. Pago: ventas y precios vistos en tiendas. Contacto: 5 si no toca café.",
                       "Fabricación: horas de impresora por unidad. Las notas de pago, afinidad, contacto y universal son criterio del diseñador."]):
    d.text((m, 1120 + k * 38), t, font=F("Regular", 24), fill=P)
im.save(D / "lamina_best_seller.png")

f = D / "render/valle_ficha.png"
if f.exists():
    im = Image.open(f).convert("RGB").resize((1600, 2000), 3); d = ImageDraw.Draw(im); m = 120
    d.text((m, 110), "dripcoffee", font=F("SemiBold", 40), fill=T); d.text((m, 190), "Valle", font=F("Bold", 150), fill=T); d.line((m, 385, m + 150, 385), fill=L, width=5)
    d.text((m, 415), "Tus filtros V60 de pie, a la vista\ny al alcance de una mano.", font=F("Regular", 44), fill=P, spacing=12)
    for k, (a, b) in enumerate([("DISEÑADO PARA", "Filtros V60 01 y 02"), ("MEDIDAS", "144 × 64 × 88 mm"), ("PIEZAS", "Una sola"), ("MATERIAL", "PETG")]):
        x, y = m + (k % 2) * 720, 1640 + (k // 2) * 120; d.text((x, y), a, font=F("SemiBold", 24), fill=P); d.text((x, y + 34), b, font=F("Medium", 38), fill=T)
    im.save(D / "ficha_valle.png")
