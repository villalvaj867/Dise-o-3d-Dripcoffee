"""Ficha visual de producto de la Meseta v3, en estética Dripcoffee (ver BRAND.md).

Uso: python3 meseta-v3/ficha_meseta.py foto.png salida.png [--formato 4x5|1x1]
     La foto debe tener el formato de la ficha (1600×2000 o 1600×1600), con la pieza centrada
     y aire arriba y abajo para el texto (ver render_fotos.sh).

Estructura (BRAND.md): marca → nombre → beneficio → producto en grande → datos → llamada a la acción.
Una sola idea, sin marcos ni degradados; el latón solo como línea fina bajo el título.
Gilroy no está disponible: los pares etiqueta–valor usan Montserrat.
"""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
FUENTE = RAIZ / "marca/fuentes/Montserrat[wght].ttf"
TINTA, PIEDRA, GRIS, LATON = "#111111", "#5C5C58", "#F2F2F0", "#B39256"

# Solo datos reales del proyecto (TRASPASO.md y mallas verificadas). Nada inventado.
TEXTO = {
    "marca": "dripcoffee",
    "nombre": "Meseta",
    "beneficio": "Asienta el filtro de papel contra el V60\nantes de purgarlo.",
    "datos": [
        ("DISEÑADA PARA", "V60 01 · 02 · 03"),
        ("MEDIDAS", "Ø 75 × 51 mm"),
        ("PIEZAS", "Cuerpo y pomo roscado"),
        ("MATERIAL", "PETG"),
    ],
    "cta": "Pregúntanos por la Meseta",
}


def fuente(peso, px):
    f = ImageFont.truetype(str(FUENTE), px)
    f.set_variation_by_name(peso)
    return f


def texto_espaciado(d, xy, s, f, fill, track):
    """Mayúsculas con letras espaciadas (track en px)."""
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + track
    return x


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("foto"); ap.add_argument("salida")
    ap.add_argument("--formato", choices=["4x5", "1x1"], default="4x5")
    a = ap.parse_args()

    W = 1600
    H = 2000 if a.formato == "4x5" else 1600
    m = 120  # margen

    # Foto: el render ya tiene fondo #F2F2F0 aprox.; se recorta en cuadrado y se coloca grande
    # Foto a sangre completa: un render con el mismo formato que la ficha hace de fondo (sin recuadro).
    # Se ajustan niveles para que el fondo de la parte superior quede en el gris exacto de la marca.
    foto = Image.open(a.foto).convert("RGB").resize((W, H), Image.LANCZOS)
    arr = np.asarray(foto).astype(float)
    ref = np.median(arr[: H // 10].reshape(-1, 3), axis=0)
    objetivo = np.array(Image.new("RGB", (1, 1), GRIS).getpixel((0, 0)), float)
    img = Image.fromarray(np.clip(arr * (objetivo / ref), 0, 255).astype("uint8"))
    d = ImageDraw.Draw(img)

    # Marca (firma pequeña) arriba a la izquierda
    d.text((m, m - 20), TEXTO["marca"], font=fuente(b"Bold", 34), fill=TINTA)

    # Nombre: ExtraBold, poco espacio entre letras
    f_nom = fuente(b"ExtraBold", 132)
    x = m; y = 165
    for ch in TEXTO["nombre"]:
        d.text((x, y), ch, font=f_nom, fill=TINTA)
        x += d.textlength(ch, font=f_nom) - 4
    # Línea de latón fina bajo el título
    d.rectangle((m, y + 175, m + 96, y + 178), fill=LATON)

    # Beneficio, a la derecha del nombre
    d.multiline_text((W - m, 205), TEXTO["beneficio"], font=fuente(b"Medium", 34),
                     fill=PIEDRA, anchor="ra", align="right", spacing=12)

    # Datos: pares etiqueta–valor alineados a la izquierda, en dos columnas
    f_et, f_val = fuente(b"SemiBold", 22), fuente(b"Medium", 34)
    y0 = H - m - 6 - 70 - 2 * 118
    col = (W - 2 * m) // 2
    for i, (et, val) in enumerate(TEXTO["datos"]):
        cx = m + (i % 2) * col
        cy = y0 + (i // 2) * 118
        texto_espaciado(d, (cx, cy), et, f_et, PIEDRA, 4)
        d.text((cx, cy + 34), val, font=f_val, fill=TINTA)

    # Llamada a la acción: etiqueta en mayúsculas espaciadas, abajo
    f_cta = fuente(b"Bold", 26)
    texto_espaciado(d, (m, H - m - 6), TEXTO["cta"].upper(), f_cta, TINTA, 5)

    img.save(a.salida, optimize=True)
    print("ficha guardada en", a.salida)


if __name__ == "__main__":
    main()
