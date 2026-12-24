"""Vista rápida 3D de la bandeja (revisión)."""
from pathlib import Path
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
AQ = Path(__file__).parent
m = trimesh.load(AQ / "stl" / "bandeja_llaves.stl", process=False)
fig = plt.figure(figsize=(16, 7), dpi=110, facecolor="#F2F2F0")
fig.text(0.03, 0.92, "Bandeja de llaves · 130 × 85 × 22 mm · PLA · sin texto", fontsize=20, fontweight="bold")
fig.text(0.03, 0.87, "Zona grande para llaves (86 mm) y pequeña para monedas (38 mm); divisor de 14 mm de alto. "
         "Paredes 1,8, suelo 1,4, sin soportes.", fontsize=10, color="#5C5C58")
L = np.array([0.4, -0.6, 0.7]); L /= np.linalg.norm(L)
for i, (el, az) in enumerate([(35, -55), (80, -90)]):
    ax = fig.add_axes([0.02 + i * 0.49, 0.02, 0.47, 0.8], projection="3d")
    sh = 0.45 + 0.55 * np.abs(m.face_normals @ L)
    ax.add_collection3d(Poly3DCollection(m.vertices[m.faces], facecolors=plt.cm.Blues(0.35 + 0.5 * sh), edgecolor="none"))
    b = m.bounds; ax.set_xlim(b[0, 0], b[1, 0]); ax.set_ylim(b[0, 1], b[1, 1]); ax.set_zlim(0, 22)
    ax.set_box_aspect(tuple(m.extents.tolist())); ax.view_init(el, az); ax.axis("off")
fig.savefig(AQ / "vista_bandeja_llaves.png", facecolor="#F2F2F0"); print("ok")
