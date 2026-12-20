"""Lámina de detalle: punta de aleta antes / después (malla 3D y trayectoria real del G-code).

Uso: python3 meseta-v3/detalle_punta.py antes.stl despues.stl antes.gcode despues.gcode salida.png
     [--antes "v3"] [--despues "v3.1"] [--sub "texto bajo el título"]
"""
import re, sys
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

TINTA, PIEDRA, GRIS, LATON = "#111111", "#5C5C58", "#F2F2F0", "#B39256"


def recorte(stl):
    m = trimesh.load(stl, process=False)
    v = m.vertices - [*m.bounds.mean(0)[:2], m.bounds[0, 2]]
    m = trimesh.Trimesh(v, m.faces, process=False)
    # aleta más cercana al eje +x: marco local por su punta en z = 3
    p = v[np.abs(v[:, 2] - 3.0) < 2][:, :2]
    a = np.arctan2(p[:, 1], p[:, 0]); r = np.hypot(*p.T)
    k = (np.abs(a) < 0.12) & (r > r.max() - 1)
    ang = np.arctan2(*p[k].mean(0)[::-1])
    R = np.array([[np.cos(-ang), -np.sin(-ang), 0], [np.sin(-ang), np.cos(-ang), 0], [0, 0, 1]])
    m = trimesh.Trimesh(m.vertices @ R.T, m.faces, process=False)
    for o, n in (([31, 0, 0], [1, 0, 0]), ([0, -3, 0], [0, 1, 0]), ([0, 3, 0], [0, -1, 0]), ([0, 0, 9], [0, 0, -1])):
        m = m.slice_plane(o, n)
    return m.triangles, m.face_normals


def malla(ax, stl, titulo):
    tri, n = recorte(stl)
    luz = np.array([0.3, -0.6, 0.75]); luz /= np.linalg.norm(luz)
    sh = 0.25 + 0.75 * np.clip(n @ luz, 0, 1)
    col = np.c_[np.repeat(sh[:, None] * 0.55 + 0.08, 3, 1), np.ones(len(sh))]
    ax.add_collection3d(Poly3DCollection(tri, facecolors=col, edgecolors=col, linewidths=0.4))
    ax.set_xlim(31.5, 38.5); ax.set_ylim(-3.5, 3.5); ax.set_zlim(0, 7)
    ax.set_box_aspect((1, 1, 1)); ax.view_init(elev=-28, azim=-58)  # mirada desde abajo: cara de cama
    ax.set_axis_off(); ax.set_title(titulo, color=TINTA, fontsize=13, fontweight="bold", loc="left")


def trazos(gcode, capas):
    c = np.array([127.865, 133.5]); x = y = 0.0; capa = 0; tipo = ""; out = {k: [] for k in capas}
    for ln in open(gcode, errors="ignore"):
        if ln.startswith(";LAYER_CHANGE"):
            capa += 1
            if capa > max(capas): break
        if ln.startswith(";TYPE:"): tipo = ln[6:].strip()
        if not ln.startswith("G1"): continue
        m = dict(re.findall(r"([XYE])(-?[\d.]+)", ln.split(";")[0]))
        nx, ny = float(m.get("X", x)), float(m.get("Y", y))
        if capa in out and "E" in m and float(m["E"]) > 0 and tipo == "Outer wall":
            out[capa].append((x - c[0], y - c[1], nx - c[0], ny - c[1]))
        x, y = nx, ny
    return out


def planta(ax, gcode, titulo):
    capas = {1: LATON, 12: PIEDRA, 40: TINTA}
    tr = trazos(gcode, list(capas))
    for k, col in capas.items():
        for x0, y0, x1, y1 in tr[k]:
            if max(x0, x1) > 25 and abs(y0) < 4:
                ax.plot([x0, x1], [y0, y1], color=col, lw=3.2, solid_capstyle="round")
    ax.set_xlim(33.4, 38.4); ax.set_ylim(-2.2, 2.2); ax.set_aspect("equal")
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor(GRIS)
    ax.set_title(titulo, color=PIEDRA, fontsize=10, loc="left")


a_stl, d_stl, a_g, d_g, out = sys.argv[1:6]
opc = dict(zip(sys.argv[6::2], sys.argv[7::2]))
N_A, N_D = opc.get("--antes", "v3"), opc.get("--despues", "v3.1")
SUB = opc.get("--sub", f"Meseta {N_A} → {N_D} · vista desde la cara de cama, donde salían las gotas")
fig = plt.figure(figsize=(12, 10), facecolor=GRIS)
fig.text(0.05, 0.94, "Punta de aleta · antes y después", fontsize=24, fontweight="heavy", color=TINTA)
fig.add_artist(plt.Line2D([0.05, 0.13], [0.925, 0.925], color=LATON, lw=2))
fig.text(0.05, 0.895, SUB, fontsize=11, color=PIEDRA)
for i, (stl, g, t) in enumerate([(a_stl, a_g, f"ANTES · {N_A}"), (d_stl, d_g, f"DESPUÉS · {N_D}")]):
    ax = fig.add_axes([0.03 + 0.48 * i, 0.38, 0.46, 0.48], projection="3d"); ax.set_facecolor(GRIS)
    malla(ax, stl, t)
    ax2 = fig.add_axes([0.06 + 0.48 * i, 0.07, 0.40, 0.27])
    planta(ax2, g, "pared exterior en el G-code · capas 1 / 12 / 40")
fig.text(0.05, 0.025, "latón = capa 1 (cama) · piedra = capa 12 (chaflán) · tinta = capa 40", fontsize=9, color=PIEDRA)
fig.savefig(out, dpi=110, facecolor=GRIS)
print("guardado", out)
