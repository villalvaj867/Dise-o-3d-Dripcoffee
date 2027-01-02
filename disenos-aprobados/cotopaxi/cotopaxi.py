"""Cotopaxi: soporte de mesa para filtros V60 (producto de venta). Los filtros, con la punta arriba, son la nieve; la pieza, de caras lisas, es la roca.
La línea de nieve sale del glaciar real (nieve_cotopaxi.csv, foto de satélite; ver nieve.py): el filtro aplanado es medio cono desplegado, así que cada
lengua de hielo va en el abanico del papel según su rumbo. Delante, la cara noroeste (el lado de la laguna de Limpiopungo); detrás, la sureste.
Es real el rumbo de cada punta; su largo está exagerado (LARGO) y solo se dibujan las PUNTAS más marcadas de cada cara.
Marco: x ancho, y atrás, z arriba; se imprime como se usa, sin soportes, con relleno «lightning».
Uso: python3 cotopaxi.py [--01]  → stl/cotopaxi_<talla>.stl, _picos.stl (zona con líneas de dentro anchas, para el laminador) y _papel.stl (fotos)"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True)
R = {"01": 107.0, "02": 128.0}       # lado recto del filtro plegado (supuesto; en comentarios de usuarios el 02 mide 125–127)
HUECO, JUEGO = 40.0, 2.0             # hueco para la pila (unos 100 filtros); holgura a lo ancho, por lado
PARED, PICO, ZS, RE = 1.8, 2.2, 1.2, 6.0   # pared de abajo (4 líneas de 0,45); pared de los picos (4 líneas, las dos de dentro de 0,65: macizos); suelo; radio de las esquinas en planta
ZREF, CONO = 50.0, 8.0               # altura (talla 02) desde la que la pared ya es PICO, por debajo de donde nacen los picos sueltos; crece por dentro en los CONO mm de antes
PUNTA = 1.2                          # radio de las puntas de roca: romas al tacto
XB, TAPA = 113.0, 1.5                # medio ancho; cuánto tapa la roca el borde del papel
# línea de nieve (medidas de la talla 02)
RUMBO, PUNTAS, SEP = 327, 5, 6       # desde dónde se mira la cara de delante; lenguas por cara; grados mínimos de punta a pico (más juntos salen rendijas)
ESC, LARGO, FORMA = 32.0, 3.5, .6    # mm por km; exageración de las puntas; cuánto pesa la forma general del glaciar
RM, RL = 60.0, (33.0, 90.0)          # de la punta del papel al borde medio de la nieve, y límites


def prisma(p, y0, y1):
    g = [p] if p.geom_type == "Polygon" else list(p.geoms); l = [np.array(c.coords)[:-1] for q in map(orient, g) for c in (q.exterior, *q.interiors)]
    return CrossSection(l).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])
def planta(x, y, rr): return CrossSection([np.array(box(-x + rr, -y + rr, x - rr, y - rr).buffer(rr, quad_segs=32).exterior.coords)[:-1][::-1]]).extrude(300)
def tri(m): g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
def filtros(r, g=38., n=30):
    """Pila de n hojas de lado r, con la punta arriba, apoyada en el fondo de la ranura."""
    k = np.random.default_rng(2); e = g / n; a = np.radians(np.linspace(225, 315, 120)); p = Polygon([(0, r)] + [(r * np.cos(t), r + r * np.sin(t)) for t in a])
    return Manifold.batch_boolean([prisma(p, -g / 2 + i * e, -g / 2 + (i + .6) * e).translate([k.uniform(-.4, .4), 0, ZS + .2 + k.uniform(0, .5)]) for i in range(n)], OpType.Add)


def nieve(rumbo):
    """Puntas de hielo y picos de roca de una cara, de izquierda a derecha de quien la mira: (ángulo en el papel, distancia a su punta)."""
    R = np.loadtxt(D / "nieve_cotopaxi.csv", delimiter=",", skiprows=1)[:, 1]; t = gaussian_filter1d(R, 22, mode="wrap"); d = R - t; T = np.r_[d, d, d]; c = rumbo + 360
    p, q = find_peaks(T, distance=12, prominence=40); o = abs(p - c) < 80; p = np.sort(p[o][np.argsort(-q["prominences"][o])[:PUNTAS]]); m = t[np.arange(c - 90, c + 90) % 360].mean()
    f = lambda i: float(np.clip(RM + ESC / 1000 * (FORMA * (t[i % 360] - m) + LARGO * d[i % 360]), *RL)); V = [p[0]]
    for a, b in zip(p, p[1:]): V += [a + SEP + int(T[a + SEP:b - SEP + 1].argmin()), b]
    N = [(-(i - c) / 2, f(i)) for i in V][::-1]; h = lambda k: N[k][1] * np.cos(np.radians(N[k][0])); i, j = sorted(range(1, len(N), 2), key=h)[:2]
    N[i] = (N[i][0], h(j) / np.cos(np.radians(N[i][0]))); return N        # los dos picos de roca más altos acaban a la vez: uno solo no se enfría entre capa y capa
def roca(r, rumbo, s=1):
    """Cara de la pieza: sigue a 45° el borde del papel, de la línea de nieve a la base. s = -1 para la de atrás."""
    q = r / 128; H = r + ZS + TAPA * 2**.5; X = XB * q; e = RM * q / 2**.5; N = [(u * q * np.sin(np.radians(a)), r + ZS - u * q * np.cos(np.radians(a))) for a, u in nieve(rumbo)]
    P = [(-X, -5), (-X, H - X), (-e, H - e), *N, (e, H - e), (X, H - X), (X, -5)]; g = Polygon([(s * x, z) for x, z in P]); assert g.is_valid
    return orient(g.buffer(-PUNTA, quad_segs=12).buffer(PUNTA + .7, quad_segs=12).buffer(-.7, quad_segs=12))
def refuerzo(r):
    """Alturas entre las que la pared pasa de PARED a PICO."""
    return ZREF * r / 128 - CONO, ZREF * r / 128
def pieza(r):
    q = r / 128; w = r / 2**.5 + JUEGO; a = HUECO / 2; rc = r + .4; th = np.linspace(-1, 1, 161) * np.arcsin(w / rc)
    ranura = Polygon([*zip(rc * np.sin(th), r + ZS - rc * np.cos(th)), (w, 400), (-w, 400)])              # el fondo sigue el arco del filtro: lo centra y no lo dobla
    z1, z0 = refuerzo(r); b = a + PICO - PARED; hueco = CrossSection([[(-b, -9), (b, -9), (b, z1), (a, z0), (a, 400), (-a, 400), (-a, z0), (-b, z1)]]).extrude(600).translate([0, 0, -300]).rotate([90, 0, 90])
    o = (planta(XB * q, a + PICO, RE).translate([0, 0, -5]) ^ (prisma(roca(r, RUMBO), -90, 0) + prisma(roca(r, RUMBO - 180, -1), 0, 90))) - (prisma(ranura, -b, b) ^ hueco)
    return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0])


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"; m, h, z = pieza(R[t]), filtros(R[t]), refuerzo(R[t])[0]; g = tri(m); e = g.extents
    g.export(D / f"stl/cotopaxi_{t}.stl"); tri(h).export(D / f"stl/cotopaxi_{t}_papel.stl"); tri(Manifold.cube([e[0] + 4, e[1] + 4, e[2]]).translate([-e[0] / 2 - 2, -e[1] / 2 - 2, z])).export(D / f"stl/cotopaxi_{t}_picos.stl")
    print(f"{t} {e[0]:.0f} × {e[1]:.1f} × {e[2]:.0f} mm · {m.volume() / 1000:.1f} cm³ · cuerpos {len(m.decompose())} · choque con 38 mm de papel {(m ^ h).volume():.1f} mm³", flush=True)
