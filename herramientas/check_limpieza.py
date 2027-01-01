# Uso: python check_limpieza.py pieza.stl [radio_bola_mm=2.0] [paso_mm=0.4]   (piezas de más de ~150 mm: paso 0.5)
"""Busca zonas vacias de la pieza donde no entra un cepillo/dedo: espacio vacio que
una bola de radio RB no alcanza desde fuera (apertura morfologica del vacio)."""
import sys, numpy as np, trimesh, manifold3d as m3
from PIL import Image, ImageDraw
from scipy import ndimage
f = sys.argv[1]; RB = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0; P = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
t = trimesh.load(f)
# Vóxeles por cortes horizontales rellenos: memoria proporcional a la pieza (trimesh.voxelized agotaba la memoria en piezas grandes)
m = m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32))); assert m.volume() > 0, "la malla no es un sólido válido"
pad = int(4 / P); lo = t.bounds[0] - pad * P; nx, ny, nz = np.ceil(t.extents / P).astype(int) + 2 * pad + 1
inside = np.zeros((nx, ny, nz), bool); tam = (int(nx), int(ny))
for k in range(nz):
    capa = np.zeros((ny, nx), bool); borde = Image.new("1", tam); db = ImageDraw.Draw(borde)
    for f_z in (.5, .02, .98):
        for pol in m.slice(lo[2] + (k + f_z) * P).to_polygons():
            q = (np.asarray(pol) - lo[:2]) / P - .5
            if f_z == .5: im = Image.new("1", tam); ImageDraw.Draw(im).polygon([tuple(v) for v in q], fill=1); capa ^= np.asarray(im)
            for d in ((-.3, -.3), (.3, -.3), (-.3, .3), (.3, .3)): pts = [tuple(v) for v in q + d]; db.line(pts + pts[:1], fill=1)
    inside[:, :, k] = (capa | np.asarray(borde)).T          # todo vóxel que toca la superficie cuenta como sólido (criterio conservador)
empty = ~inside
r = int(round(RB / P)); zz, yy, xx = np.ogrid[-r:r+1, -r:r+1, -r:r+1]
ball = xx**2 + yy**2 + zz**2 <= r * r
# border_value=1: fuera del dominio también es vacío (evita falsos positivos en las esquinas)
acc = ndimage.binary_opening(empty, structure=ball, border_value=1)
# alcanzable desde fuera: componente de la apertura conectada al borde del dominio
lab, n = ndimage.label(acc); edge = set(np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()]))) - {0}
reach = np.isin(lab, list(edge))
reach = ndimage.binary_dilation(reach, structure=ball) & empty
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
