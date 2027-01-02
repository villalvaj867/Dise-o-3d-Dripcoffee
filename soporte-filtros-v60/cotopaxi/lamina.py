"""Láminas del Cotopaxi v3 (fotos de render_fotos.sh; datos leídos de los G-code en PETG).
lamina_cotopaxi_v3.png: producto y origen de las puntas.  comparacion_v2_v3.png: dibujo propio frente a glaciar real.  Uso: python3 lamina.py"""
import sys, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "comunidad"))
from lamina import f, TINTA, PIEDRA, FONDO, LATON
import cotopaxi as c
MED = {"01": "189 × 44 × 82 mm", "02": "226 × 44 × 99 mm"}
def datos(t, v="v3-"):
    g = (D / f"gcode/Cotopaxi-{v}V60-{t}-PETG-CC2.gcode").read_text(); h, m = re.search(r"estimated printing time \(normal mode\) = (\d+)h (\d+)m", g).groups(); return f"{h} h {int(m):02d} min · {float(re.search(r'filament used .g. = ([\d.]+)', g)[1]):.0f} g"
def foto(n, w, h, b=.5):
    i = Image.open(D / f"render/{n}.png").convert("RGB"); k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - w) // 2, round((i.height - h) * b); return i.crop((x, y, x + w, y + h))
def marca(d, x, y, n):
    d.ellipse([x - 19, y - 19, x + 19, y + 19], fill=FONDO, outline=LATON, width=3); d.text((x, y), str(n), font=f("Bold", 24), fill=TINTA, anchor="mm")
def satelite(w, h):
    """El volcán desde arriba, girado para que quien mira la cara de delante quede abajo; puntas numeradas."""
    R = np.loadtxt(D / "nieve_cotopaxi.csv", delimiter=",", skiprows=1)[:, 1]; i = Image.open(D / "nieve_satelite.jpg"); q = i.width / 8000; i = i.rotate(c.RUMBO - 180, resample=Image.BICUBIC)
    a = 5100 * q; k = w / a; cx = cy = i.width / 2; sy = .37 * h; i = i.crop((round(cx - a / 2), round(cy - sy / k), round(cx + a / 2), round(cy + (h - sy) / k))).resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(i)
    def p(g, r): t = np.radians(g - c.RUMBO); return w / 2 - r * q * k * np.sin(t), sy + r * q * k * np.cos(t)
    d.line([p(g, R[g % 360]) for g in range(c.RUMBO - 88, c.RUMBO + 89)], fill=LATON, width=4, joint="curve")
    for n, (t, _) in enumerate(c.nieve(c.RUMBO)[::2], 1): g = c.RUMBO - 2 * t; marca(d, *p(g + {3: 3, 4: -3}.get(n, 0), R[round(g) % 360] + 210), n)
    return i
def frente(w, h):
    i = foto("v3_frente", w, h); a = np.asarray(i.convert("L")).astype(int); m = a < 90; f0 = np.where(m.sum(1) > w * .5)[0]; y0 = f0.max(); xs = np.where(m[y0 - 12])[0]; k = (xs.max() - xs.min()) / (2 * c.XB); x0 = (xs.max() + xs.min()) / 2; d = ImageDraw.Draw(i)
    for n, (t, u) in enumerate(c.nieve(c.RUMBO)[::2], 1): r = u + 9; marca(d, x0 + r * np.sin(np.radians(t)) * k + {3: -12, 4: 14}.get(n, 0), y0 - (129.2 - r * np.cos(np.radians(t))) * k, n)
    return i
def producto():
    W, M, G, A = 2100, 90, 36, 1272; B = W - 2 * M - G - A; H = 954; h = (H - G) // 2; y0 = 262; y1 = y0 + H + G; H2 = 640; im = Image.new("RGB", (W, y1 + H2 + 90), FONDO); d = ImageDraw.Draw(im); x = M + A + G
    d.text((M, 56), "Cotopaxi", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Soporte de mesa para filtros V60. La nieve baja por donde baja el glaciar.", font=f("Regular", 30), fill=PIEDRA)
    im.paste(foto("v3_34", A, H), (M, y0)); im.paste(satelite(B, h), (x, y0)); im.paste(frente(B, h), (x, y0 + h + G)); im.paste(foto("v3_duo", A, H2), (M, y1)); y = y1 - 6
    for t in ("01", "02"):
        d.text((x, y), f"V60 {t}", font=f("Bold", 42), fill=TINTA); d.multiline_text((x, y + 62), f"{MED[t]}\n{datos(t)} en PETG", font=f("SemiBold", 26), fill=PIEDRA, spacing=10); y += 166
    d.multiline_text((x, y + 2), "Cada punta está en el rumbo real de una\nlengua del glaciar; el largo está exagerado.\nDelante, la cara noroeste, hacia la laguna\nde Limpiopungo. Detrás, la cara sureste.\n\nFoto: 6 de diciembre de 2025.", font=f("Regular", 26), fill=TINTA, spacing=8)
    d.text((x, y1 + H2), "Contiene datos Copernicus Sentinel modificados (2025)", font=f("Regular", 19), fill=PIEDRA, anchor="ls"); im.save(D / "lamina_cotopaxi_v3.png"); print(im.size)
def comparacion():
    W, M, G = 2100, 90, 40; A = (W - 2 * M - G) // 2; h1, h2 = 690, 560; im = Image.new("RGB", (W, 262 + h1 + G + h2 + 90), FONDO); d = ImageDraw.Draw(im)
    for k, (p, a, b, v) in enumerate((("", "Dibujo propio", "Puntas inventadas, como en los ejemplos.", ""), ("v3_", "Glaciar real", "Puntas en el rumbo de las lenguas del Cotopaxi.", "v3-"))):
        x = M + k * (A + G); d.text((x, 60), a, font=f("Bold", 54), fill=TINTA); d.line([(x + 3, 138), (x + 120, 138)], fill=LATON, width=5); d.text((x, 156), b, font=f("Regular", 28), fill=PIEDRA); d.text((x, 200), f"Talla 02: {datos('02', v)} en PETG", font=f("SemiBold", 26), fill=PIEDRA)
        im.paste(foto(p + "frente", A, h1), (x, 262)); im.paste(foto(p + "34", A, h2), (x, 262 + h1 + G))
    im.save(D / "comparacion_v2_v3.png"); print(im.size)
if __name__ == "__main__": producto(); comparacion()
