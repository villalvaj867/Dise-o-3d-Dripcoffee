"""Dice dónde nace cada isla (zona sin nada debajo) y cada voladizo > 45° del soporte, para distinguir anclajes de pieza."""
import numpy as np, molino as M
b, l, _ = M.s.construye("M_molino_m01")
m = (b + l).rotate([90, 0, 0]); bb = m.bounding_box(); prev = None; paso = .4
for z in np.arange(bb[2] + paso / 2, bb[5], paso):
    c = m.slice(float(z))
    if prev is not None:
        for q in c.decompose():
            if (q ^ prev).area() < .01: print("isla", round(z - bb[2], 1), "x/z", np.round(q.bounds(), 1), round(q.area(), 2))
        for q in (c - prev.offset(paso + .05)).decompose():
            if q.area() > .3: print("  voladizo", round(z - bb[2], 1), np.round(q.bounds(), 1), round(q.area(), 1))
    prev = c
