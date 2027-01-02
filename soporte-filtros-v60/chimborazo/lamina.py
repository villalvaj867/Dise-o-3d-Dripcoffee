"""Lámina de propuestas (fotos de render.sh; tiempos medidos al laminar la talla 02 en PETG) con el perfil real del Chimborazo. Uso: python3 lamina.py"""
import sys, csv
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "comunidad"))
from lamina import f, TINTA, PIEDRA, FONDO, LATON
T = [("chimborazo", "Chimborazo", "La silueta entera, de lado a lado", "El filtro va con la punta abajo y el\nabanico asoma detrás de la cumbre.\nCuerpo ovalado, sin huecos.", "190 × 48 × 86 mm · altura × 1,6\n2 h 13 min · 43 g"),
     ("chimborazo_nevado", "Chimborazo nevado", "El papel es la nieve", "Detrás, la línea de la cumbre;\ndelante, la ladera de roca real.\nEl papel lleva la punta arriba.", "188 × 43 × 136 mm · altura × 2\n3 h 17 min · 73 g"),
     ("cotopaxi_nevado", "Cotopaxi nevado", "El cono que mejor calza con el papel", "La misma idea con el Cotopaxi:\nsus laderas siguen casi exactas\nlos bordes del filtro.", "188 × 43 × 136 mm · altura × 2\n3 h 08 min · 69 g")]
if __name__ == "__main__":
    W, M, G = 2100, 90, 36; c = (W - 2 * M - 2 * G) // 3; y0 = 262; yp = y0 + 2 * c + G + 390; im = Image.new("RGB", (W, yp + 420), FONDO); d = ImageDraw.Draw(im)
    d.text((M, 56), "El Chimborazo en la barra", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Soporte de mesa para filtros V60, talla 02. Silueta tomada de datos de altitud. Tiempo y gramos en PETG.", font=f("Regular", 30), fill=PIEDRA)
    for i, (k, n, o, t, m) in enumerate(T):
        x, y = M + i * (c + G), y0
        for v in ("34", "frente"): im.paste(Image.open(D / f"render/{k}_{v}.png").convert("RGB").resize((c, c), Image.LANCZOS), (x, y)); y += c + (G if v == "34" else 20)
        d.text((x, y), str(i + 1), font=f("Bold", 42), fill=TINTA); d.text((x + 46, y), n, font=f("Bold", 42), fill=TINTA); d.text((x, y + 60), o, font=f("SemiBold", 25), fill=PIEDRA)
        d.multiline_text((x, y + 104), t, font=f("Regular", 26), fill=TINTA, spacing=8); d.multiline_text((x, y + 224), m, font=f("SemiBold", 25), fill=PIEDRA, spacing=8)
    r = [q for q in csv.DictReader(open(D / "siluetas.csv")) if q["volcan"] == "chimborazo"]; X = np.array([float(q["x_m"]) for q in r]); Z = np.array([float(q["cumbre_m"]) for q in r])
    e, cx, b = .225, 1290, yp + 350; px = lambda x, z: (cx + x * e, b - (z - 5000) * e); s = (X >= -3200) & (X <= 2900)                         # misma escala a lo ancho y a lo alto
    S = 4; cap = Image.new("L", (W * S, 420 * S), 0); P = [(a * S, (q - yp) * S) for a, q in (px(x, max(z, 5000)) for x, z in zip(X[s], Z[s]))]; ImageDraw.Draw(cap).polygon([(P[0][0], 350 * S), *P, (P[-1][0], 350 * S)], fill=255)
    im.paste(Image.new("RGB", (W, 420), TINTA), (0, yp), cap.resize((W, 420), Image.LANCZOS))
    for n, x0, x1, dx, an in (("Veintimilla", -700, -400, -60, "rs"), ("Whymper, 6263 m", -100, 200, 20, "ls"), ("Politécnica", 1350, 1700, 20, "ls"), ("Nicolás Martínez", 2050, 2350, 20, "ls")):
        q = (X >= x0) & (X <= x1); j = np.argmax(np.where(q, Z, 0)); a, h = px(X[j], Z[j]); d.line([(a, h - 8), (a, h - 34)], fill=LATON, width=3); d.text((a + (dx if an == "rs" else -4) * (an != "rs") + (10 if an == "rs" else 0), h - 44), n, font=f("SemiBold", 24), fill=TINTA, anchor=an)
    d.text((M, yp + 96), "El perfil real", font=f("Bold", 42), fill=TINTA)
    d.multiline_text((M, yp + 160), "Chimborazo visto desde el suroeste,\nsin estirar. En la pieza, la altura se\nexagera para que se lea en pequeño.", font=f("Regular", 26), fill=TINTA, spacing=8)
    im.save(D / "propuestas_chimborazo.png"); print(im.size)
