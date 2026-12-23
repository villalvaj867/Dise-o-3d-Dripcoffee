"""Lámina del juego: los ocho accesorios en el panel, cada uno con su tope puesto."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
from PIL import Image
D = Path(__file__).parent; TINTA, PIEDRA, LATON = "#111111", "#5C5C58", "#B39256"
F = "#%02X%02X%02X" % Image.open(D / "render/E_balanza_mini.png").convert("RGB").getpixel((20, 20))
P = [("E_balanza_mini", "Balanza mini", "Hueco 102 × 20 mm · placa 1"), ("F_balanza_normal", "Balanza normal", "Hueco 164 × 33 mm · placa 2"),
     ("G_filtros_cesta", "Filtros de cesta", "Pila Ø 80–144 mm · placa 3"), ("H_cucharas_cata", "Cucharas de cata", "4 ranuras de 9,5 mm · placa 2"),
     ("I_pinza_bolsa", "Bolsa de café", "Canal de 12, ranura de 3 mm · placa 4"), ("J1_gancho_jota", "Gancho jota", "Placa 1"),
     ("J2_gancho_doble", "Gancho doble", "Placa 1"), ("J3_clavijas", "Clavijas", "4 clavijas · placa 1")]
fig = plt.figure(figsize=(18, 11.2), dpi=130, facecolor=F)
fig.text(.035, .945, "HexaOrden · accesorios de café con tope de seguro", fontsize=26, color=TINTA, weight="bold")
fig.text(.035, .912, "El tope es el mismo en todos; en blanco solo para que se vea. Medidas de objetos supuestas, sin probar en el panel real.",
         fontsize=12.5, color=PIEDRA)
fig.add_artist(plt.Line2D([.035, .965], [.895, .895], color=LATON, lw=1.2))
for k, (n, t, d) in enumerate(P):
    x, y = .03 + (k % 4) * .2375, .53 - (k // 4) * .435
    ax = fig.add_axes([x, y, .2275, .345]); ax.axis("off"); ax.imshow(Image.open(D / f"render/{n}.png"))
    fig.text(x + .008, y - .022, t, fontsize=15, color=TINTA, weight="bold"); fig.text(x + .008, y - .046, d, fontsize=11.5, color=PIEDRA)
fig.savefig(D / "lamina_juego.png", facecolor=F)
