"""Lámina del kit: render, mueble armado, corte real con cotas y datos del G-code. Uso: python3 lamina.py"""
import re
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np, trimesh
from shapely.geometry import LineString
from shapely.ops import polygonize, unary_union
from plantilla import P
D = Path(__file__).resolve().parent
plt.rcParams["font.family"] = ["DejaVu Sans"]
TI, GR, AZ, MA, FO = "#14181F", "#5D636E", "#1E4FB4", "#E6D3AE", "#F4F4F2"
g = (D / "gcode/Plantilla-armado-KIT-x6-PLA-CC2.gcode").read_text(errors="ignore")
tm = re.search(r"estimated printing time \(normal mode\) = (\d+)h (\d+)m (\d+)s", g); gr = float(re.search(r"total filament used \[g\] = ([\d.]+)", g)[1])


def corte(n, origen, normal, ejes):
    s = trimesh.load(D / "stl" / f"{n}.stl").section(plane_origin=origen, plane_normal=normal)
    ls = [LineString(s.vertices[e.points][:, ejes]) for e in s.entities]
    g_ = None
    for c in polygonize(unary_union(ls)): g_ = c if g_ is None else g_.symmetric_difference(c)
    return list(getattr(g_, "geoms", [g_]))


def pintar(ax, ps, c):
    from matplotlib.path import Path as MP; from matplotlib.patches import PathPatch
    for p in ps:
        v, k = [], []
        for r in [p.exterior, *p.interiors]: q = list(r.coords); v += q; k += [MP.MOVETO] + [MP.LINETO] * (len(q) - 2) + [MP.CLOSEPOLY]
        ax.add_patch(PathPatch(MP(v, k), fc=c, ec="none", zorder=3))


def cota(ax, a, b, t, d=(0, 0), ha="center", va="center"):
    ax.annotate("", a, b, arrowprops=dict(arrowstyle="<->", color=GR, lw=.9, shrinkA=0, shrinkB=0), zorder=5)
    ax.text((a[0] + b[0]) / 2 + d[0], (a[1] + b[1]) / 2 + d[1], t, fontsize=11, color=TI, ha=ha, va=va, zorder=6)


fig = plt.figure(figsize=(16, 13.4), dpi=110, facecolor=FO)
fig.text(.04, .958, "Plantilla de armado", fontsize=34, weight="bold", color=TI); fig.text(.04, .934, "4 esquineros L + 2 conectores T · PLA · tablero de 15 mm", fontsize=15, color=GR)
fig.text(.96, .958, f"{tm[1]} h {int(tm[2]) + (int(tm[3]) >= 30)} min", fontsize=34, weight="bold", color=AZ, ha="right"); fig.text(.96, .934, f"el kit completo · {gr:.0f} g", fontsize=15, color=GR, ha="right")


def foto(caja, ruta, cx, cy, ancho):
    """Recorte centrado en (cx, cy) con la proporción del recuadro, sin deformar."""
    a = fig.add_axes(caja); im = plt.imread(D / "render" / ruta); h, w = im.shape[:2]; r = caja[3] * fig.get_figheight() / (caja[2] * fig.get_figwidth())
    an = ancho * w; al = an * r; x0, y0 = int(cx * w - an / 2), int(cy * h - al / 2); a.imshow(im[max(y0, 0):int(y0 + al), max(x0, 0):int(x0 + an)]); a.axis("off")


foto([.04, .475, .60, .42], "kit.png", .535, .5, .90); foto([.66, .475, .30, .42], "mueble.png", .5, .535, .86)

c, t, f, pr, L = (P[k] for k in ("canal", "pared", "fondo", "prof", "brazo"))
ax = fig.add_axes([.04, .04, .29, .38]); ax.set_title("Esquinero L, de frente", loc="left", fontsize=14, weight="bold", color=TI)
m = trimesh.load(D / "stl/esquinero_L.stl"); ox, oy = m.bounds[0][:2]                                     # exterior de la esquina
q = corte("esquinero_L", [0, 0, f + 14], [0, 0, 1], [0, 1]); pintar(ax, q, AZ)
ax.add_patch(Rectangle((0, 0), 15, 78, fc=MA, ec="#C4AA78", lw=.8)); ax.add_patch(Rectangle((15, 0), 63, 15, fc=MA, ec="#C4AA78", lw=.8))
for y in (7.5,): ax.plot([-t - 9, 30], [y, y], color="#F2541B", lw=1, ls=(0, (5, 3)), zorder=7)
ax.text(-t - 10, 7.5, "eje del\ntornillo", fontsize=10, color="#C23D0B", ha="right", va="center")
cota(ax, (-t, -t - 6), (L - t, -t - 6), f"{L:.0f}", (0, -4)); cota(ax, (0, 62), (c, 62), "canal 15,6", (0, 3.5)); cota(ax, (50, c), (50, c + t), ""); ax.text(52, c + t + 3, f"pared {t:.1f}".replace(".", ","), fontsize=11, color=TI)
ax.set_xlim(-32, 80); ax.set_ylim(-18, 80); ax.set_aspect("equal"); ax.axis("off")

ax = fig.add_axes([.36, .04, .25, .38]); ax.set_title("Cómo agarra el canto", loc="left", fontsize=14, weight="bold", color=TI)
k = [v for v in (L - t - 7,)][0]; pintar(ax, corte("esquinero_L", [0, k, 0], [0, 1, 0], [0, 2]), AZ)
ax.add_patch(Rectangle((0, f), 15, 26, fc=MA, ec="#C4AA78", lw=.8, zorder=2)); ax.text(7.5, f + 23, "tablero 15", fontsize=11, color="#7A6233", ha="center", va="center")
cota(ax, (-t - 2, f), (-t - 2, f + pr), "entra\n19,6", (-1, 0), ha="right"); cota(ax, (-t - 2, 0), (-t - 2, f), "3,3", (-1, 0), ha="right")
ax.annotate("tope de presión:\nempuja el tablero\ncontra la pared recta", (c - .2, f + 12), (c + t + 2, f + 24), fontsize=10.5, color=TI, arrowprops=dict(arrowstyle="-", color=GR, lw=.9), va="center")
ax.set_xlim(-14, 39); ax.set_ylim(-4, 32); ax.set_aspect("equal"); ax.axis("off")

x = .66; y = .435
for tit, tx in (("Dura", "Placa y raíz macizas, pared hueca de 5,2 mm.\nCalculada, aguanta lo mismo que una maciza\nde 4 mm con 30 % menos de plástico."),
                ("A escuadra", "La pared exterior es la referencia recta.\nLos topes absorben la variación del tablero."),
                ("Rombos", "En el fondo se ve si la junta cerró.\nEn el costado, sus puntas marcan el eje\npara el tornillo (7,5 mm)."),
                ("Uso", "Sujeta mientras se atornilla; después se retira.\nEl mueble no debe quedar solo con la plantilla.")):
    n = tx.count("\n") + 1; fig.text(x, y, tit, fontsize=14, weight="bold", color=AZ, va="top"); fig.text(x, y - .021, tx, fontsize=11.5, color=TI, va="top", linespacing=1.45); y -= .042 + .0165 * n
fig.savefig(D / "lamina_plantilla.png"); print("ok")
