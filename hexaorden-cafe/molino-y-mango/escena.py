"""Los dos soportes en la misma pared, para el render: python3 escena.py petg"""
import sys
from pathlib import Path
D = Path(__file__).parent; sys.path[:0] = [str(D.parent / "molino-m01"), str(D.parent / "mango-m01")]
import molino as M
b, l, _ = M.s.construye("M_molino_m01"); mol = M.abierta(b) + l
import mango as N
nb, nl, _ = N.s.construye("N_mango_m01"); dx, dy = 4 * M.COL, 75.0; mv = lambda m: m.translate([dx, dy, 0])
g = M.molino(); banda = M.Manifold.cube([200, 103.7, 200]).translate([-100, M.Y0 + M.SUELO + 63, -60]); metal, pomo = N.mango()
sx, sy = M.c1.lugar(5, 3, True); pan = M.c1.panel(15, 11).translate([-sx, -sy, 0])
(D / "stl").mkdir(exist_ok=True)
print("choque de los dos conjuntos:", round(((mol + g) ^ mv(nb + nl + metal + pomo)).volume(), 2), "· piezas contra el panel:", round(((mol + mv(nb + nl)) ^ pan).volume(), 2))
for n, m in (("panel", pan), ("soportes", mol + mv(nb + nl)), ("claro", (g - banda) + mv(metal)), ("oscuro", (g ^ banda)), ("pomo", mv(pomo))):
    M.cu.a_tri(m.transform(M.cu.A_IMPRESION)).export(D / f"stl/{n}.stl")
