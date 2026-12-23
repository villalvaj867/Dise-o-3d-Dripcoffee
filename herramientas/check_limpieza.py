# Uso: python check_limpieza.py pieza.stl [radio_bola_mm=2.0]
"""Busca zonas vacias de la pieza donde no entra un cepillo/dedo: espacio vacio que
una bola de radio RB no alcanza desde fuera (apertura morfologica del vacio)."""
import sys, numpy as np, trimesh
from scipy import ndimage
f = sys.argv[1]; RB = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0; P = 0.4
t = trimesh.load(f)
# vóxeles por cortes horizontales rellenos (la voxelización de trimesh agota tiempo y memoria en piezas > 100 mm)
from manifold3d import Manifold, Mesh
from PIL import Image, ImageDraw
pad = int(4 / P)
tm = t.copy(); tm.merge_vertices()
mf = Manifold(Mesh(tm.vertices.astype(np.float32), tm.faces.astype(np.uint32)))
nx, ny, nz = (np.ceil(t.extents / P).astype(int) + 1)
b0 = t.bounds[0] + P / 2
mat = np.zeros((nx, ny, nz), bool)
for k in range(nz):
    im = Image.new("L", (int(nx), int(ny)))
    for c in sorted(mf.slice(float(b0[2] + k * P)).to_polygons(), key=lambda q: -abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1)))):
        horario = np.dot(c[:, 0], np.roll(c[:, 1], -1)) - np.dot(c[:, 1], np.roll(c[:, 0], -1)) < 0
        ImageDraw.Draw(im).polygon([tuple(q) for q in (c - b0[:2]) / P], fill=0 if horario else 1)
    mat[:, :, k] = np.asarray(im).T
inside = np.pad(mat, pad)
lo = b0 - pad * P
empty = ~inside
r = RB / P + 0.5                # medio vóxel de más: la malla se muestrea en el centro (lado seguro)
R_ = int(np.ceil(r)) + 1
# border_value=1: fuera del dominio también es vacío (evita falsos positivos en las esquinas)
lejos = lambda m, d: ndimage.distance_transform_edt(m) > d
hueco = np.pad(empty, R_, constant_values=True)
centros = lejos(hueco, r)                                  # aquí cabe el centro de la bola
acc = (ndimage.distance_transform_edt(~centros) <= r)[(slice(R_, -R_),) * 3]
# alcanzable desde fuera: componente de la apertura conectada al borde del dominio
lab, n = ndimage.label(acc); edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))) - {0}
reach = np.isin(lab, list(edge))
reach = (ndimage.distance_transform_edt(~reach) <= r) & empty if reach.any() else reach
bad = empty & ~reach
lab2, n2 = ndimage.label(bad)
sizes = ndimage.sum(bad, lab2, range(1, n2 + 1)) * P**3
zr = (t.bounds[0][2], t.bounds[1][2])
def real(i):  # descarta artefactos del relleno del dominio (fuera del alto de la pieza)
    z = np.argwhere(lab2 == i)[:, 2] * P + lo[2]
    return z.min() > zr[0] - 0.2 and z.max() < zr[1] + 0.2
big = [(s, i + 1) for i, s in enumerate(sizes) if s > 20 and real(i + 1)]
print(f, f"bola r={RB}: zonas inaccesibles reales >20mm3: {len(big)}, total {sum(b[0] for b in big):.0f} mm3")
for s, i in sorted(big, reverse=True)[:6]:
    c = np.argwhere(lab2 == i) * P + lo
    rr = np.hypot(c[:, 0], c[:, 1])
    print(f"  {s:.0f} mm3  r {rr.min():.1f}-{rr.max():.1f}  z {c[:,2].min():.1f}-{c[:,2].max():.1f}")
# Cámaras totalmente cerradas: fill() las rellena y el análisis de arriba no las ve.
# En la malla aparecen como cáscaras internas con volumen negativo (normales hacia dentro).
cerradas = [c for c in t.split(only_watertight=False) if c.is_watertight and c.volume < -1]
print(f"  cámaras cerradas internas: {len(cerradas)}" + (f", total {-sum(c.volume for c in cerradas):.0f} mm3" if cerradas else ""))
