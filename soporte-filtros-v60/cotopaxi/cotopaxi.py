"""Cotopaxi: soporte de mesa para filtros V60. Los filtros, con la punta arriba, son la nieve; la pieza es la roca, con el relieve real de la ladera (terreno.npz).
Marco: x ancho, y atrás, z arriba; se imprime como se usa, sin soportes, con relleno «lightning». Uso: python3 cotopaxi.py [--01]  → stl/"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True); sys.path.insert(0, str(D.parent / "comunidad"))
from scipy.spatial import cKDTree
from shapely.geometry import LineString
from conceptos import R, HUECO, JUEGO, prisma, sector, hojas, tri, orient, Manifold, Polygon, box
from manifold3d import CrossSection, Mesh
EX, EZ = 50.0, 0.050            # mm por km a lo ancho; mm por m de altura: misma escala, la ladera no va estirada
Q0, EQ = 1300., 8.75            # m: dónde corta el papel la ladera; mm por km hacia delante (bajorrelieve)
NIEVE, FONDO = 65.0, 30.0       # mm: altura del borde de la nieve en el centro; cuánto sale la ladera por delante
ZOCALO, FALDA = 7.0, 3.6         # alto del canto de la base; pendiente máxima de la falda junto al borde (74°: sin soportes)
NERVIO = 2.0                    # realce de las quebradas (1 = real)
XB, PD, PT, ZS = 116.0, 1.35, 1.35, 1.2   # medio ancho de la base; pared mínima delante y detrás; suelo
CIMA = 92.0                     # alto de la pared de atrás: quedan 37 mm de papel libres por los dos lados para pinzar la punta con los dedos
T = np.load(D / "terreno.npz")


def relieve():
    Z = gaussian_filter(T["Z"].astype(float), (2.0, .7)); s = gaussian_filter(Z, 9); return s + NERVIO * (Z - s)
def campo(q):
    """Sólido cuya cara superior es la ladera: terreno real, limitado por la línea del borde del papel a los lados y por la falda junto al canto de la base."""
    Z = relieve(); cx, fq = len(T["x"]) // 2, lambda m: (m - T["q"][0]) / 30; y1, p = HUECO / 2 + PT, .4            # p: paso de la malla
    X = np.arange(-XB - 4, XB + 4.01, p); Y = np.arange(-HUECO / 2 - PD - FONDO - 2, y1 + 2.01, p); xx, yy = np.meshgrid(X, Y, indexing="ij")
    d = np.clip(-HUECO / 2 - PD - yy, 0, None)                                                     # distancia por delante del papel
    h = NIEVE + (map_coordinates(Z, [fq(Q0 + d / EQ * 1000), xx / EX * 1000 / 30 + cx], order=3, mode="nearest") - Z[round(fq(Q0)), cx]) * EZ; rel = h - gaussian_filter(h, 5.6 / p)
    menor = lambda a, b, k: -k * np.logaddexp(-a / k, -b / k)                                      # mínimo con transición suave
    h = menor(h, 42.5 - (abs(xx) - 92.0) * 1.05 + rel * .5, 1.5)                                   # a los lados sigue la línea de 45° del papel: un solo cono de la punta a la base
    c = borde(1); u = np.arange(y1, y1 + 12, .2); bd = np.r_[[c.interpolate(t).coords[0] for t in np.arange(0, c.length, .2)], np.c_[u * 0 - XB, u], np.c_[u * 0 + XB, u]]      # el canto sigue recto por detrás
    db = cKDTree(bd).query(np.c_[xx.ravel(), yy.ravel()])[0].reshape(xx.shape); h = menor(h, ZOCALO + FALDA * db + rel * .8 * np.clip(db / 10, 0, 1), 4.0)
    h = gaussian_filter(np.maximum(h, ZOCALO - 2), 1.3 / p) * q
    nx, ny = h.shape; gx = xx * q; arr = lambda z: np.c_[gx.ravel(), yy.ravel(), np.broadcast_to(z, gx.shape).ravel()]; V = np.r_[arr(h), arr(-5.)]
    i = np.arange(nx * ny).reshape(nx, ny); a, b, c, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); n = nx * ny; F = [np.c_[a, b, c], np.c_[a, c, e], np.c_[a, c, b] + n, np.c_[a, e, c] + n]
    bd = np.r_[i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]]; k = np.roll(bd, -1); F += [np.c_[bd, bd + n, k + n], np.c_[bd, k + n, k]]
    return Manifold(Mesh(V.astype(np.float32), np.concatenate(F).astype(np.uint32)))
def borde(q):
    """Media superelipse: el contorno de la base por delante y por los lados."""
    t = np.linspace(np.pi, 2 * np.pi, 721); c, s = np.cos(t), np.sin(t); n = 3.0
    return LineString(np.c_[XB * q * np.sign(c) * abs(c)**(2 / n), HUECO / 2 + PT - (HUECO + PD + PT + FONDO) * abs(s)**(2 / n)])
def planta(q): return Polygon(borde(q).coords).buffer(-3, quad_segs=24).buffer(3, quad_segs=24)      # recta por detrás, con esquinas redondas
def silueta_atras(q, r):
    """Línea del cielo real del Cotopaxi, con su cráter, más baja que el papel: desde delante no se ve."""
    c = gaussian_filter(T["cumbre"].astype(float), .6); x = T["x"] / 1000 * EX * q; z = (CIMA + (c - c.max()) * .06) * q
    k = r + ZS - 3; papel = Polygon([(-k + 25 * q, -5), (-k + 25 * q, 25 * q), (0, k), (k - 25 * q, 25 * q), (k - 25 * q, -5)])      # 3 mm por dentro del borde del papel; más afuera ya está la ladera
    return Polygon([(x[0], -5), *zip(x, z), (x[-1], -5)]).intersection(papel).buffer(-1).buffer(2, quad_segs=16).buffer(-1)


def pieza(r):
    q = r / 128; w = r / 2**.5 + JUEGO; a = HUECO / 2; p = orient(planta(q)); base = CrossSection([np.array(p.exterior.coords)[:-1]]).extrude(300)
    th = np.linspace(-1, 1, 121) * np.arcsin(w / (r + .4)); cuna = Polygon([*zip((r + .4) * np.sin(th), r + ZS - (r + .4) * np.cos(th) + 0), (w, 400), (-w, 400)])      # el fondo sigue el arco del filtro: lo centra y no lo dobla
    o = (campo(q) ^ base) - prisma(cuna, -a, a); o += prisma(silueta_atras(q, r), a, a + PT) ^ base
    return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0]), hojas(sector(r, 225, 315, (0, r + ZS + .2)), g=38.)


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"; m, h = pieza(R[t]); g = tri(m); g.export(D / f"stl/cotopaxi_{t}.stl"); tri(h).export(D / f"stl/cotopaxi_{t}_papel.stl"); e = g.extents
    isl = max(len(m.slice(z).decompose()) for z in np.arange(.3, e[2], .8))
    print(f"{t} {e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {isl} · choque papel {(m ^ h).volume():.1f} mm³", flush=True)
