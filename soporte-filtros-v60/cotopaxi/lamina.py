"""Lámina del Cotopaxi (fotos de render_fotos.sh; datos leídos de los G-code en PETG). Uso: python3 lamina.py"""
import sys, re
from pathlib import Path
from PIL import Image, ImageDraw
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "comunidad"))
from lamina import f, TINTA, PIEDRA, FONDO, LATON
MED = {"01": "194 × 73 × 77 mm", "02": "232 × 73 × 92 mm"}
def datos(t):
    g = (D / f"gcode/Cotopaxi-V60-{t}-PETG-CC2.gcode").read_text(); h, m = re.search(r"estimated printing time \(normal mode\) = (\d+)h (\d+)m", g).groups(); return f"{h} h {int(m):02d} min · {float(re.search(r'filament used .g. = ([\d.]+)', g)[1]):.0f} g"
def foto(n, w, h, b=.5):
    i = Image.open(D / f"render/{n}.png").convert("RGB"); k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - w) // 2, round((i.height - h) * b); return i.crop((x, y, x + w, y + h))
if __name__ == "__main__":
    W, M, G, A = 2100, 90, 36, 1272; B = W - 2 * M - G - A; H = 954; h = (H - G) // 2; y0 = 262; y1 = y0 + H + G; H2 = 636; im = Image.new("RGB", (W, y1 + H2 + 90), FONDO); d = ImageDraw.Draw(im); x = M + A + G
    d.text((M, 56), "Cotopaxi", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Soporte de mesa para filtros V60. Los filtros son la nieve; la pieza, la roca.", font=f("Regular", 30), fill=PIEDRA)
    im.paste(foto("34", A, H), (M, y0)); im.paste(foto("frente", B, h), (x, y0)); im.paste(foto("atras", B, h, .95), (x, y0 + h + G)); im.paste(foto("duo", A, H2), (M, y1))
    y = y1 - 6
    for t in ("01", "02"):
        d.text((x, y), f"V60 {t}", font=f("Bold", 42), fill=TINTA); d.multiline_text((x, y + 62), f"{MED[t]}\n{datos(t)} en PETG", font=f("SemiBold", 26), fill=PIEDRA, spacing=10); y += 172
    d.multiline_text((x, y + 4), "Ladera hecha con datos de altitud del\nCotopaxi, con las quebradas realzadas.\n\nEl fondo sigue el arco del filtro: lo centra\ny no lo dobla. Ranura de 40 mm.\n\nLa punta queda libre por delante y por\ndetrás para tomarla con dos dedos.", font=f("Regular", 26), fill=TINTA, spacing=8)
    im.save(D / "lamina_cotopaxi.png"); print(im.size)
