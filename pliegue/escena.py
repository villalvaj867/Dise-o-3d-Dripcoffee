"""Mallas para las fotos: las dos tallas juntas (con y sin papel) en la misma mesa. Uso: python3 escena.py"""
import pliegue as p
U = p.D / "stl/uso"; q = {t: (p.pieza(t), p.papel(t)) for t in p.TALLAS}; A = {"02": (0, 0, 0), "01": (146, -34, 0)}
for i, n in enumerate(("piezas", "papeles")): p.tri(p.une(q[t][i].translate(A[t]) for t in A)).export(U / f"duo_{n}.stl")
