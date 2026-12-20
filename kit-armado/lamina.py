"""Lámina de montaje: perfil de cada pieza (corte de la malla real) con los tableros de 15 mm en su sitio."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
import trimesh
import kit_armado as k

AQ = Path(__file__).parent
AZUL, MADERA, TINTA, PIEDRA, GRIS = "#1E4FB4", "#E9D9BC", "#111111", "#5C5C58", "#F2F2F0"
s, t, W = k.RANURA, k.PARED, k.RANURA + 2 * k.PARED


def perfil(nombre):
    m = trimesh.load(AQ / "stl" / f"{nombre}.stl", process=False)
    sec = m.section([0, 0, 1], [0, 0, k.ANCHO * 0.15])
    from shapely.ops import polygonize, unary_union
    from shapely.geometry import LineString
    lineas = [LineString(sec.vertices[e.points][:, :2]) for e in sec.entities]
    caras = list(polygonize(unary_union(lineas)))
    # los huecos salen como caras sueltas: XOR de todas da la pieza con sus huecos
    g = caras[0]
    for c in caras[1:]:
        g = g.symmetric_difference(c)
    return list(getattr(g, "geoms", [g])), m


def dibujar(ax, polys, tableros, titulo, cotas):
    for x, y, w, h in tableros:
        ax.add_patch(Rectangle((x, y), w, h, fc=MADERA, ec="#B8A27A", lw=1))
    for p in polys:
        ax.add_patch(MPoly(list(p.exterior.coords), fc=AZUL, ec=TINTA, lw=0.8))
        for i in p.interiors:
            ax.add_patch(MPoly(list(i.coords), fc="white", ec=TINTA, lw=0.8))
    for (x0, y0, x1, y1, txt) in cotas:
        ax.annotate("", (x0, y0), (x1, y1), arrowprops=dict(arrowstyle="<->", color=PIEDRA, lw=0.8))
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, txt, fontsize=9, color=PIEDRA, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=1))
    ax.set_aspect("equal"); ax.axis("off"); ax.autoscale_view()
    ax.set_title(titulo, fontsize=12, loc="left", color=TINTA, fontweight="bold")


fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=GRIS)
fig.text(0.03, 0.94, "Kit de armado · melamina 15 mm · cómo entran los tableros", fontsize=20, fontweight="bold")
fig.text(0.03, 0.905, "Corte de las piezas reales (visto desde el canto). Azul = pieza PETG, beige = tablero. "
         "Tornillos: aglomerado 4 × 16, cabeza redonda, por los agujeros del lado interior.", fontsize=10, color=PIEDRA)

# L: el perfil del STL está en (u, v) desplazado a origen 0; el bloque de esquina ocupa [0,W]x[BL-W, BL]
polys, m = perfil("esquinero_L"); BL = k.BRAZO_L
ax = fig.add_axes([0.03, 0.08, 0.30, 0.78])
dibujar(ax, polys, [(t, -25, s - 0.4, BL - W + 25), (W, BL - W + t, 60, s - 0.4)],
        "Esquinero L × 4", [(-6, 0, -6, BL, f"{BL:.0f}"), (t, BL + 5, t + s, BL + 5, f"{s}")])
ax.text(t + s / 2, -12, "lateral", rotation=90, ha="center", va="center", fontsize=10)
ax.text(BL + 30, BL - W / 2, "techo / base", ha="center", va="center", fontsize=10)
ax.set_xlim(-12, 125); ax.set_ylim(-28, BL + 10)

polys, m = perfil("conector_T"); L = k.PASANTE_T
ax = fig.add_axes([0.36, 0.08, 0.30, 0.78])
dibujar(ax, polys, [(-10, -s, L + 20, s), (L / 2 - s / 2 + 0.2, t, s - 0.4, k.BRAZO_T + 25)],
        "Conector T × 2", [(0, -s - 5, L, -s - 5, f"{L:.0f}")])
ax.text(L / 2, -s / 2, "tablero continuo (lateral o repisa)", ha="center", va="center", fontsize=10)
ax.text(L / 2, t + k.BRAZO_T + 12, "división / repisa", ha="center", va="center", fontsize=10, rotation=90)
ax.set_xlim(-12, L + 12); ax.set_ylim(-28, t + k.BRAZO_T + 30)

ax = fig.add_axes([0.70, 0.08, 0.28, 0.78]); ax.axis("off")
txt = [("MEDIDAS", ""), ("Ranura", f"{s} mm (tablero 15 + 0,4)"), ("Paredes", f"{t:.0f} mm"),
       ("Largo a lo largo del canto", f"{k.ANCHO:.0f} mm"), ("Profundidad de ranura", f"{BL - W:.1f} mm (L) · {k.BRAZO_T:.0f} mm (T)"),
       ("", ""), ("IMPRESIÓN", ""), ("Orientación", "perfil sobre la cama, sin soportes"), ("Capas", "paralelas al perfil: la ranura"),
       ("", "no se abre por las capas"), ("Perfil", "0,20 · 5 paredes · gyroid 40 %"),
       ("", ""), ("A TENER EN CUENTA", ""), ("L", "los tableros no se tocan: el bloque"), ("", "de 23,4 mm hace la esquina"),
       ("T", "el ala (4 mm) se atornilla a la cara"), ("", "del tablero continuo"),
       ("Ranura", "confirmar con la probeta antes")]
y = 0.98
for a, b in txt:
    if b == "" and a:
        ax.text(0, y, a, fontsize=10, fontweight="bold", transform=ax.transAxes)
    else:
        ax.text(0, y, a, fontsize=9.5, color=PIEDRA, transform=ax.transAxes)
        ax.text(0.42, y, b, fontsize=9.5, transform=ax.transAxes)
    y -= 0.045
fig.savefig(AQ / "lamina_kit_armado.png", facecolor=GRIS)
print("ok")
