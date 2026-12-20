"""Ensambla cuerpo + pomo en posición de uso (punta abajo, pomo arriba) para renders.

Las mallas de stl/ están en orientación de impresión: el cuerpo invertido (corona en la cama)
y el pomo con el disco abajo. Aquí se voltean ambos y el collar del pomo se apoya en la corona.
Salidas (solo para presentación, NO para imprimir):
  stl/meseta_v3_ensamble_uso.stl     conjunto montado
  stl/meseta_v3_despiece_uso.stl     pomo elevado DESPIECE_MM sobre su posición
Otro cuerpo (p. ej. la UFO): python3 meseta-v3/ensamble_render.py cuerpo.stl salida_prefijo
  -> salida_prefijo_ensamble_uso.stl y salida_prefijo_despiece_uso.stl
"""
import sys
from pathlib import Path
import numpy as np, trimesh

HERE = Path(__file__).parent
DESPIECE_MM = 28.0

def cargar(n):
    t = trimesh.load(n if str(n).endswith(".stl") else HERE / f"stl/meseta_v3_{n}.stl", process=False)
    c = t.bounds.mean(0); t.apply_translation([-c[0], -c[1], -t.bounds[0, 2]])
    return t

def voltear(t):
    t.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
    t.apply_translation([0, 0, -t.bounds[0, 2]])
    return t

CUERPO = sys.argv[1] if len(sys.argv) > 1 else "cuerpo"
PREF = sys.argv[2] if len(sys.argv) > 2 else str(HERE / "stl/meseta_v3")
cuerpo, pomo = cargar(CUERPO), cargar("pomo")
# collar: la cara más alta (en impresión) cuyo radio supera la espiga roscada
r = np.hypot(*pomo.vertices[:, :2].T)
z_collar = pomo.vertices[r > 6.0, 2].max()
alto_pomo = pomo.bounds[1, 2]
cuerpo, pomo = voltear(cuerpo), voltear(pomo)
z_corona = cuerpo.bounds[1, 2]
# tras voltear, el collar queda a (alto_pomo - z_collar) sobre la punta de la espiga
pomo.apply_translation([0, 0, z_corona - (alto_pomo - z_collar)])
trimesh.util.concatenate([cuerpo, pomo]).export(PREF + "_ensamble_uso.stl")
p2 = pomo.copy(); p2.apply_translation([0, 0, DESPIECE_MM])
trimesh.util.concatenate([cuerpo, p2]).export(PREF + "_despiece_uso.stl")
print(f"collar a {z_collar:.2f} mm (impresión); corona a {z_corona:.2f} mm; alto montado "
      f"{pomo.bounds[1,2]:.1f} mm; espiga dentro {alto_pomo - z_collar:.1f} mm")
