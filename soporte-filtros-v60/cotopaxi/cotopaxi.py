"""Cotopaxi: soporte de mesa para filtros V60. Los filtros, con la punta arriba, son la nieve; la pieza, de caras lisas, es la roca.
La línea de nieve sale del glaciar real (nieve_cotopaxi.csv, foto de satélite; ver nieve.py): el filtro aplanado es medio cono desplegado, así que cada
lengua de hielo va en el abanico del papel según su rumbo. Delante, la cara noroeste (el lado de la laguna de Limpiopungo); detrás, la sureste.
Es real el rumbo de cada punta; su largo está exagerado (LARGO) y solo se dibujan las PUNTAS más marcadas de cada cara.
Marco: x ancho, y atrás, z arriba; se imprime como se usa, sin soportes, con relleno «lightning». Uso: python3 cotopaxi.py [--01]  → stl/"""
import sys
from pathlib import Path
import numpy as np
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True); sys.path.insert(0, str(D.parent / "comunidad"))
from conceptos import R, HUECO, JUEGO, prisma, sector, hojas, tri, orient, Manifold, Polygon, box
from manifold3d import CrossSection
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
PARED, ZS, RE = 1.8, 1.2, 6.0        # paredes (4 líneas); suelo; radio de las esquinas en planta
XB, TAPA = 113.0, 1.5                # medio ancho; cuánto tapa la roca el borde del papel
# línea de nieve (medidas de la talla 02)
RUMBO, PUNTAS, SEP = 327, 5, 6       # desde dónde se mira la cara de delante; lenguas por cara; grados mínimos de punta a pico (más juntos salen rendijas)
ESC, LARGO, FORMA = 32.0, 3.5, .6    # mm por km; exageración de las puntas; cuánto pesa la forma general del glaciar
RM, RL = 60.0, (33.0, 90.0)          # de la punta del papel al borde medio de la nieve, y límites


def nieve(rumbo):
    """Puntas de hielo y picos de roca de una cara, de izquierda a derecha de quien la mira: (ángulo en el papel, distancia a su punta)."""
    R = np.loadtxt(D / "nieve_cotopaxi.csv", delimiter=",", skiprows=1)[:, 1]; t = gaussian_filter1d(R, 22, mode="wrap"); d = R - t; T = np.r_[d, d, d]; c = rumbo + 360
    p, q = find_peaks(T, distance=12, prominence=40); o = abs(p - c) < 80; p = np.sort(p[o][np.argsort(-q["prominences"][o])[:PUNTAS]]); m = t[np.arange(c - 90, c + 90) % 360].mean()
    f = lambda i: float(np.clip(RM + ESC / 1000 * (FORMA * (t[i % 360] - m) + LARGO * d[i % 360]), *RL)); V = [p[0]]
    for a, b in zip(p, p[1:]): V += [a + SEP + int(T[a + SEP:b - SEP + 1].argmin()), b]
    return [(-(i - c) / 2, f(i)) for i in V][::-1]
def roca(r, rumbo, s=1):
    """Cara de la pieza: sigue a 45° el borde del papel, de la línea de nieve a la base. s = -1 para la de atrás."""
    q = r / 128; H = r + ZS + TAPA * 2**.5; X = XB * q; e = RM * q / 2**.5; N = [(u * q * np.sin(np.radians(a)), r + ZS - u * q * np.cos(np.radians(a))) for a, u in nieve(rumbo)]
    P = [(-X, -5), (-X, H - X), (-e, H - e), *N, (e, H - e), (X, H - X), (X, -5)]; g = Polygon([(s * x, z) for x, z in P]); assert g.is_valid
    return orient(g.buffer(-.7, quad_segs=12).buffer(1.4, quad_segs=12).buffer(-.7, quad_segs=12))
def planta(x, y, rr): return CrossSection([np.array(box(-x + rr, -y + rr, x - rr, y - rr).buffer(rr, quad_segs=32).exterior.coords)[:-1][::-1]]).extrude(300)


def pieza(r):
    q = r / 128; w = r / 2**.5 + JUEGO; a = HUECO / 2; rc = r + .4; th = np.linspace(-1, 1, 161) * np.arcsin(w / rc)
    ranura = Polygon([*zip(rc * np.sin(th), r + ZS - rc * np.cos(th)), (w, 400), (-w, 400)])              # el fondo sigue el arco del filtro: lo centra y no lo dobla
    o = (planta(XB * q, a + PARED, RE).translate([0, 0, -5]) ^ (prisma(roca(r, RUMBO), -90, 0) + prisma(roca(r, RUMBO - 180, -1), 0, 90))) - prisma(ranura, -a, a)
    return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0]), hojas(sector(r, 225, 315, (0, r + ZS + .2)), g=38.)


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"; m, h = pieza(R[t]); g = tri(m); g.export(D / f"stl/cotopaxi_v3_{t}.stl"); tri(h).export(D / f"stl/cotopaxi_v3_{t}_papel.stl"); e = g.extents
    isl = max(len(m.slice(z).decompose()) for z in np.arange(.3, e[2], .8))
    print(f"{t} {e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {isl} · choque papel {(m ^ h).volume():.1f} mm³", flush=True)
