"""Ficha 4:5 del Andén con la plantilla de la Meseta.  python3 anden-aeropress/ficha_anden.py"""
import sys
from pathlib import Path
from PIL import Image
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "meseta-v3"))
import ficha_meseta as f
f.TEXTO = {"marca": "dripcoffee", "nombre": "Andén",
           "beneficio": "La AeroPress y sus accesorios\nescurren y esperan en su sitio.",
           "datos": [("COMPATIBLE CON", "AeroPress Original y Clear"), ("MEDIDAS", "202 × 124 × 58 mm"),
                     ("PIEZAS", "Cuerpo, bandeja, vaso y tapa"), ("MATERIAL", "PETG")],
           "cta": "Pregúntanos por el Andén"}
Image.open(D / "render/ficha_base.png").crop((110, 150, 1150, 1450)).save(D / "render/ficha_recorte.png")
sys.argv = ["", str(D / "render/ficha_recorte.png"), str(D / "ficha_anden.png")]; f.main(); (D / "render/ficha_recorte.png").unlink()
