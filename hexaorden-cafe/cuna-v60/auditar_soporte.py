"""Audita el soporte del G-code de la cuna en ejes de uso (guía §8): solo bajo la punta de la uña superior,
a ≥ 2,6 mm de la espalda (z ≤ −2,6) y nada dentro de las ranuras. Uso: python3 auditar_soporte.py archivo.gcode"""
import re, sys, numpy as np, trimesh
from pathlib import Path
D = Path(__file__).parent
g = open(sys.argv[1]).read().splitlines()
m = trimesh.load(D / "stl/cuna_v60.stl", process=False); cb = m.bounds.mean(0)
typ, z, x, y, pts = None, 0.0, 0.0, 0.0, []
for l in g:
    if l.startswith(";TYPE:"): typ = l[6:]
    elif l.startswith(";Z:"): z = float(l[3:])
    elif l[:3] in ("G1 ", "G0 ", "G2 ", "G3 "):
        mx = re.search(r"X([-\d.]+)", l); my = re.search(r"Y([-\d.]+)", l); me = re.search(r" E([-\d.]+)", l)
        nx = float(mx.group(1)) if mx else x; ny = float(my.group(1)) if my else y
        if typ and "upport" in typ and me and float(me.group(1)) > 0 and (mx or my):   # solo tramos con movimiento
            pts.append((nx, ny, z))
        x, y = nx, ny
P = np.array(pts)
xu = P[:, 0] - 128 + cb[0]; zu = -(P[:, 1] - 128 + cb[1]); yu = P[:, 2] + m.bounds[0, 2]
print(f"puntos de soporte: {len(P)} · x {xu.min():.1f}..{xu.max():.1f} · z {zu.min():.2f}..{zu.max():.2f} · y {yu.min():.1f}..{yu.max():.1f}")
cerca = zu > -2.6
print(f"a menos de 2,6 mm de la espalda (z > −2,6): {cerca.sum()} puntos")
if cerca.any():
    for lo, hi in ((-2.6, -0.05), (-0.05, 5), (5, 99)):
        k = (zu > lo) & (zu <= hi)
        if k.any():
            print(f"   z {lo}..{hi}: {k.sum()} pts · x {xu[k].min():.1f}..{xu[k].max():.1f} · y {yu[k].min():.1f}..{yu[k].max():.1f}")
print(f"soporte de los anclajes: z máx. {zu[zu < 0].max():.2f} → a {-zu[zu < 0].max():.2f} mm de la espalda (guía: ≥ 2,6)")
ran = (zu > -2.6) & (zu < -0.05) & (np.abs(np.abs(xu) - 21.65) < 8) & (((yu > -15) & (yu < 3.6)) | (yu < -21))
print(f"en las ranuras a menos de 2,6 mm de la espalda: {ran.sum()} puntos")
if ran.any() and "-v" in sys.argv:
    for nom, k in (("y < −21", ran & (yu < -21)), ("y −15..3,6", ran & (yu > -15))):
        if k.any():
            print(f"   {nom}: {k.sum()} pts · x {xu[k].min():.1f}..{xu[k].max():.1f} · z {zu[k].min():.2f}..{zu[k].max():.2f} · y {yu[k].min():.2f}..{yu[k].max():.2f}")
