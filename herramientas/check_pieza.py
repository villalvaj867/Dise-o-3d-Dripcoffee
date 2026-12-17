"""Chequeos estándar antes de laminar (TRASPASO §7), sobre un STL en orientación de impresión.

Uso: python3 herramientas/check_pieza.py pieza.stl [densidad_g_cm3=1.27]
"""
import sys, numpy as np, trimesh
t = trimesh.load(sys.argv[1], process=False)
rho = float(sys.argv[2]) if len(sys.argv) > 2 else 1.27
tm = t.copy(); tm.merge_vertices()   # solo para topología (no se exporta)
edges = np.sort(tm.edges, axis=1)
_, counts = np.unique(edges, axis=0, return_counts=True)
nm = int((counts != 2).sum())
cuerpos = len(tm.split(only_watertight=False))
zmin = t.bounds[0][2]
n, a, c = t.face_normals, t.area_faces, t.triangles_center
# voladizo: caras que miran hacia abajo con más de 45° respecto a la vertical, sin contar la cara apoyada en la cama
# 0,5° de tolerancia: una cara a 45° exactos es imprimible
over = (n[:, 2] < -np.cos(np.radians(44.5))) & (c[:, 2] > zmin + 0.05)
cama = (n[:, 2] < -0.999) & (c[:, 2] <= zmin + 0.05)
print(f"{sys.argv[1]}")
print(f"  estanca={tm.is_watertight}  aristas no-manifold={nm}  cuerpos={cuerpos}")
print(f"  medidas {np.round(t.extents, 2).tolist()} mm  volumen {t.volume/1000:.2f} cm3  (macizo {t.volume/1000*rho:.1f} g)")
print(f"  apoyo en cama {a[cama].sum():.0f} mm2   voladizo >45°: {a[over].sum():.1f} mm2")
print(f"  cabe en 256x256x256: {bool((t.extents <= 256).all())}")
