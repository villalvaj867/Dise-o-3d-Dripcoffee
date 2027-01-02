"""Lámina del Cotopaxi: producto y origen de las puntas (fotos de render_fotos.sh; tiempos y gramos leídos de los G-code de producción).
Uso: python3 lamina.py  → lamina_cotopaxi.png"""
import sys, re
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import cotopaxi as c
D = Path(__file__).parent; TINTA, PIEDRA, FONDO, LATON = "#111111", "#5C5C58", "#F2F2F0", "#B39256"
def f(peso, px): q = ImageFont.truetype(str(D.parents[1] / "marca/fuentes/Montserrat[wght].ttf"), px); q.set_variation_by_name(peso); return q
MED = {"01": "189 × 44 × 81 mm", "02": "226 × 44 × 98 mm"}; PL = {"01": ("3-PRODUCCION-01-x5", 5), "02": ("2-PRODUCCION-02-x4", 4)}
def datos(t, m):
    n, u = PL[t]; g = (D / f"gcode/Cotopaxi-{n}-{m}-CC2.gcode").read_text(); a, b = map(int, re.search(r"normal mode\) = (\d+)h (\d+)m", g).groups()); x = round((a * 60 + b) / u); return f"{m}: {x // 60} h {x % 60:02d} min · {float(re.search(r'filament used .g. = ([0-9.]+)', g)[1]) / u:.0f} g"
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
    i = foto("frente", w, h); a = np.asarray(i.convert("L")).astype(int); m = a < 90; f0 = np.where(m.sum(1) > w * .5)[0]; y0 = f0.max(); xs = np.where(m[y0 - 12])[0]; k = (xs.max() - xs.min()) / (2 * c.XB); x0 = (xs.max() + xs.min()) / 2; d = ImageDraw.Draw(i)
    for n, (t, u) in enumerate(c.nieve(c.RUMBO)[::2], 1): r = u + 9; marca(d, x0 + r * np.sin(np.radians(t)) * k + {3: -12, 4: 14}.get(n, 0), y0 - (129.2 - r * np.cos(np.radians(t))) * k, n)
    return i
def producto():
    W, M, G, A = 2100, 90, 36, 1272; B = W - 2 * M - G - A; H = 954; h = (H - G) // 2; y0 = 262; y1 = y0 + H + G; H2 = 640; im = Image.new("RGB", (W, y1 + H2 + 90), FONDO); d = ImageDraw.Draw(im); x = M + A + G
    d.text((M, 56), "Cotopaxi", font=f("Bold", 72), fill=TINTA); d.line([(M + 4, 158), (M + 150, 158)], fill=LATON, width=5)
    d.text((M, 182), "Soporte de mesa para filtros V60. La nieve baja por donde baja el glaciar.", font=f("Regular", 30), fill=PIEDRA)
    im.paste(foto("34", A, H), (M, y0)); im.paste(satelite(B, h), (x, y0)); im.paste(frente(B, h), (x, y0 + h + G)); im.paste(foto("duo", A, H2), (M, y1)); y = y1 - 6
    for t in ("01", "02"):
        d.text((x, y), f"V60 {t}", font=f("Bold", 42), fill=TINTA); d.multiline_text((x, y + 62), f"{MED[t]}\n{datos(t, 'PLA')}\n{datos(t, 'PETG')}", font=f("SemiBold", 25), fill=PIEDRA, spacing=8); y += 186
    d.multiline_text((x, y + 2), "Cada punta está en el rumbo real de una\nlengua del glaciar; el largo está exagerado.\nDelante, la cara noroeste, hacia la laguna\nde Limpiopungo. Detrás, la cara sureste.", font=f("Regular", 26), fill=TINTA, spacing=8)
    d.text((x, y1 + H2), "Foto: 6-12-2025. Contiene datos Copernicus Sentinel modificados (2025)", font=f("Regular", 17), fill=PIEDRA, anchor="ls"); im.save(D / "lamina_cotopaxi.png"); print(im.size)
if __name__ == "__main__": producto()
