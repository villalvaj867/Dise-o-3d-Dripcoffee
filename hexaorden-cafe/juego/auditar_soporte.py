"""Soporte de cada pieza del juego en ejes de uso: solo se admite detrás de la espalda, a ≥ 2,6 mm (guía §8),
bajo las uñas superiores; nada dentro del cuerpo ni en los topes. Dibuja además las 4 bandejas (bandejas.png)."""
import re, sys
from pathlib import Path
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
D = Path(__file__).parent; C21 = 21.650635
# sin argumentos: las 4 placas; con  guion.sh archivo.gcode salida.png : una sola placa
txt = (D / (sys.argv[1] if len(sys.argv) > 1 else "construir.sh")).read_text()
gs = [Path(sys.argv[2])] if len(sys.argv) > 1 else [next((D / "gcode").glob(f"HexaOrden-Placa{i}-*.gcode")) for i in (1, 2, 3, 4)]
ANC = {"E": (-C21, C21), "F": (-2*C21, 0, 2*C21), "G": (-C21, C21), "H": (-2*C21, 0, 2*C21), "I": (-C21, C21), "K2": (0,), "K3": (-C21, C21), "K4": (-C21, C21), "K5": (-C21, C21), "J1": (0,), "J2": (0,), "J3": (-C21, C21)}
piezas = re.findall(r"([A-Z]\d?_[a-z_]+)@([\d.]+),([\d.]+)#(\d)", txt)
fig, axs = plt.subplots(1, len(gs), figsize=(20, 5.6) if len(gs) > 1 else (9, 9), dpi=110, squeeze=False, facecolor="#F2F2F0"); mal = 0
for ip, ax in enumerate(axs[0], 1):
    f = gs[ip - 1]; typ, z, x, y = "", 0., 0., 0.; seg, sop = [], []
    for l in open(f, errors="ignore"):
        if l.startswith(";TYPE:"): typ = l[6:].strip()
        elif l.startswith(";Z:"): z = float(l[3:])
        elif l[:3] in ("G1 ", "G2 ", "G3 ", "G0 "):
            a = dict(re.findall(r"([XYE])(-?[\d.]+)", l.split(";")[0])); X, Y = float(a.get("X", x)), float(a.get("Y", y))
            if float(a.get("E", 0)) > 0 and ("X" in a or "Y" in a):
                if "upport" in typ: sop.append((X, Y, z)); seg.append(((x, y), (X, Y), "#B5654A"))
                elif typ == "Outer wall": seg.append(((x, y), (X, Y), "#111111" if z < .3 else "#9a9a96"))
            x, y = X, Y
    seg = seg[::1 if len(seg) < 4e5 else 2]
    ax.add_collection(LineCollection([s[:2] for s in seg], colors=[s[2] for s in seg], linewidths=.35))
    ax.set_xlim(0, 256); ax.set_ylim(0, 256); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([]); ax.axhspan(0, 28, color="#B5654A", alpha=.08)
    ax.set_title(f"Placa {ip}", fontsize=13, color="#111111"); S = np.array(sop); usados = np.zeros(len(S), bool)
    for n, px, py, q in piezas:
        if int(q) != ip: continue
        m = trimesh.load(D / f"stl/{n}.stl", process=False); c = m.bounds.mean(0); px, py = float(px), float(py)
        xu, zu, yu = S[:, 0] - px + c[0], -(S[:, 1] - py + c[1]), S[:, 2] + m.bounds[0, 2]
        k = (np.abs(S[:, 0] - px) < m.extents[0] / 2 + 5) & (S[:, 1] - py < m.extents[1] / 2 + (6 if 'pla' not in ''.join(sys.argv[1:2]) and n[0] in 'FJ' and n[:2] != 'J1' else 9)) & (S[:, 1] - py > -m.extents[1] / 2 - 2); usados |= k
        lejos = np.min([np.abs(xu - a) for a in ANC[n.split("_")[0]]], axis=0) > 12
        e = k & ((zu > -2.6) | lejos); mal += e.sum()
        print(f"{n}: {k.sum()} puntos de soporte, z máx {zu[k].max():.2f}, fuera de sitio {e.sum()}" +
              (f"  → x {xu[e].min():.1f}..{xu[e].max():.1f}, y {yu[e].min():.1f}..{yu[e].max():.1f}, z {zu[e].min():.1f}..{zu[e].max():.1f}" if e.any() else ""))
    if (~usados).any(): print(f"placa {ip}: {(~usados).sum()} puntos de soporte sin pieza"); mal += (~usados).sum()
fig.tight_layout(); fig.savefig(sys.argv[3] if len(sys.argv) > 3 else D / "bandejas.png", facecolor=fig.get_facecolor()); print("TOTAL fuera de sitio:", mal)
