"""Soporte de cada pieza: solo detrás de la espalda (z ≤ −2,6) y junto a sus dos anclajes."""
import re, trimesh, numpy as np
from pathlib import Path
D = Path(__file__).parent; H = D.parent; S = []; typ = ""; z = x = y = 0
for l in open(D / "gcode/HexaOrden-Molino-y-Mango-M01-v2-PETG-CC2.gcode"):
    if l.startswith(";TYPE:"): typ = l[6:]
    elif l.startswith(";Z:"): z = float(l[3:])
    elif l[:3] in ("G1 ", "G2 ", "G3 "):
        a = dict(re.findall(r"([XYE])(-?[\d.]+)", l.split(";")[0])); X, Y = float(a.get("X", x)), float(a.get("Y", y))
        if "upport" in typ and float(a.get("E", 0)) > 0 and ("X" in a or "Y" in a): S.append((X, Y, z))
        x, y = X, Y
S = np.array(S)
for n, f, cx in (("molino", "molino-m01/petg/stl/M_molino_m01.stl", 88), ("mango", "mango-m01/stl/N_mango_m01.stl", 170)):
    c = trimesh.load(H / f, process=False).bounds.mean(0); q = S[np.abs(S[:, 0] - cx) < 41]
    zg = -(q[:, 1] - 130 + c[1]); d = np.min([abs(q[:, 0] - cx + c[0] - a) for a in (-21.65, 21.65)], axis=0)
    print(n, len(q), "puntos de soporte, z máx", zg.max().round(2), "· fuera de sitio", ((zg > -2.6) | (d > 12)).sum())
print("sin asignar", (np.min([abs(S[:, 0] - c) for c in (88, 170)], axis=0) >= 41).sum())
