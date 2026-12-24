"""Bandeja de mesa para llaves (uso propio, lo más barato y rápido; PLA). Sin texto.

Rectángulo redondeado con un divisor bajo: zona grande para llaves y otra pequeña para monedas.
Todo es extrusión vertical: 0 voladizos. Paredes de 1,8 (2 perímetros por cara), suelo de 1,4.
  python3 bandeja-llaves/bandeja_llaves.py  ->  bandeja-llaves/stl/bandeja_llaves.stl
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import box, Polygon

LARGO, ANCHO, ALTO = 130.0, 85.0, 22.0
PARED, SUELO = 1.8, 1.4
R = 14.0                    # radio de las esquinas exteriores
DIVISOR_X = 88.0            # posición del divisor desde la izquierda (zona llaves 86 mm, monedas ~38)
DIVISOR_ALTO = 14.0         # más bajo que la pared: se ve y se limpia fácil
SALIDA = Path(__file__).parent / "stl"


def extruir(p, h):
    an = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]
    an = [a if Polygon(a).exterior.is_ccw == (k == 0) else a[::-1] for k, a in enumerate(an)]
    return m3.Manifold.extrude(m3.CrossSection(an), h)


ext = box(0, 0, LARGO, ANCHO).buffer(-R, join_style=2).buffer(R, 64)
interior = ext.buffer(-PARED, 64)
piezas = [extruir(ext, SUELO), extruir(ext.difference(interior), ALTO),
          extruir(box(DIVISOR_X, 1, DIVISOR_X + PARED, ANCHO - 1).intersection(interior.buffer(0.01)), DIVISOR_ALTO)]
man = m3.Manifold.batch_boolean(piezas, m3.OpType.Add)
me = man.to_mesh()
tm = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)
tm.apply_translation(-tm.bounds[0])
SALIDA.mkdir(exist_ok=True)
tm.export(SALIDA / "bandeja_llaves.stl")
print(f"bandeja_llaves: {tm.extents.round(1)} mm, {tm.volume / 1000:.1f} cm³, estanca={tm.is_watertight}")
