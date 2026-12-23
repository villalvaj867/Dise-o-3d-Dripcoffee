"""Lámina: organizador A4 con hojas dentro + comparación en la cama de la CC2 con el modelo original (300 mm)."""
from pathlib import Path
import sys
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
sys.path.insert(0, str(Path(__file__).parent)); import organizador_a4 as o

AQ = Path(__file__).parent
ECO = "--economico" in sys.argv
if ECO:
    o.usar(o.ECONOMICO)
TINTA, PIEDRA, GRIS = "#111111", "#5C5C58", "#F2F2F0"
m = trimesh.load(AQ / "stl" / f"{o.NOMBRE}.stl", process=False)
fig = plt.figure(figsize=(16, 9), dpi=120, facecolor=GRIS)
titulo = "Organizador A4 ECONÓMICO · PLA · lo más barato y rápido" if ECO else "Organizador A4 · 2 compartimentos · cabe en la Centauri Carbon 2"
fig.text(0.03, 0.94, titulo, fontsize=20, fontweight="bold")
alt = " / ".join(f"{h:.0f}" for h in o.ALTOS)
fig.text(0.03, 0.905, f"El A4 va de pie sobre su lado corto (210 mm). Paredes {alt} mm de {o.T:g} mm con panal hexagonal "
         f"({o.HEX_CARAS:g} mm), sin soportes. Hojas en beige (semitransparentes).", fontsize=10, color=PIEDRA)

ax = fig.add_axes([0.0, 0.02, 0.58, 0.86], projection="3d")
L = np.array([0.4, -0.6, 0.7]); L /= np.linalg.norm(L)
sh = 0.45 + 0.55 * np.abs(m.face_normals @ L)
ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolors=plt.cm.Blues(0.35 + 0.5 * sh), edgecolor="none"))
for y in o.Y_PAREDES[:-1]:                                    # un taco de hojas A4 en cada compartimento
    x0, x1, y0, z1 = o.MARCO + 3, o.MARCO + 3 + 210, y + o.T + o.PESTANA + 4, 297 + o.T
    v = [[(x0, y0, o.T), (x1, y0, o.T), (x1, y0, z1), (x0, y0, z1)]]
    ax.add_collection3d(Poly3DCollection(v, facecolors="#E9D9BC", edgecolor="#B8A27A", alpha=0.45))
ax.set_xlim(0, m.extents[0]); ax.set_ylim(-40, 120); ax.set_zlim(0, 300); ax.set_box_aspect((m.extents[0], 160, 300))
ax.view_init(18, -58); ax.axis("off")

ax2 = fig.add_axes([0.62, 0.12, 0.34, 0.6])
ax2.add_patch(Rectangle((0, 0), 256, 256, fc="white", ec=PIEDRA))
ax2.add_patch(Rectangle((0, 0), 256, 28, fc="#F7E9E4", ec="none"))
ax2.add_patch(Rectangle((-22, 96), 300, 63, fc="none", ec="#B5654A", lw=1.5, ls="--"))
ax2.text(128, 205, "original 300 × 63: no cabe", color="#B5654A", ha="center", fontsize=10)
ex, ey = m.extents[:2]
ax2.add_patch(Rectangle((128 - ex / 2, 128 - ey / 2), ex, ey, fc="#9A9A96", ec=TINTA))
ax2.text(128, 128, f"nuevo {ex:.0f} × {ey:.0f}", ha="center", va="center", fontsize=10)
ax2.set_xlim(-30, 285); ax2.set_ylim(-10, 266); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title("Cama 256 × 256 (vista superior)", loc="left", fontsize=11, color=PIEDRA)
fig.text(0.62, 0.08, f"Medidas: {m.extents[0]:.0f} × {m.extents[1]:.0f} × {m.extents[2]:.0f} mm · compartimentos de "
         f"{o.HUECO:.0f} mm (~250 hojas c/u)", fontsize=10)
fig.savefig(AQ / ("lamina_organizador_a4_economico.png" if ECO else "lamina_organizador_a4.png"), facecolor=GRIS); print("ok")
