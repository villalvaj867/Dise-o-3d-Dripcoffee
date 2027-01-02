"""Cotopaxi: soporte de mesa para filtros V60. Los filtros, con la punta arriba, son la nieve; la pieza, de caras lisas, es la roca, y su borde deja bajar la nieve en puntas.
La línea de nieve es un dibujo propio, exagerado a propósito: puntas largas que se abren desde la cima como el hielo de un volcán.
Marco: x ancho, y atrás, z arriba; se imprime como se usa, sin soportes, con relleno «lightning». Uso: python3 cotopaxi.py [--01]  → stl/"""
import sys
from pathlib import Path
import numpy as np
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True); sys.path.insert(0, str(D.parent / "comunidad"))
from conceptos import R, HUECO, JUEGO, prisma, sector, hojas, tri, orient, Manifold, Polygon, box
from manifold3d import CrossSection
PARED, ZS, RE = 1.8, 1.2, 6.0        # paredes (4 líneas); suelo; radio de las esquinas en planta
XB, TAPA = 113.0, 1.5                # medio ancho; cuánto tapa la roca el borde del papel
# línea de nieve (talla 02, mm): punta de nieve abajo, pico de roca arriba; los extremos tocan el borde del papel
NIEVE = [(-40, 61), (-29.5, 79), (-20, 46), (-4.5, 97), (4, 60), (11, 88), (24, 44), (31.5, 79), (38.5, 59)]
ORILLA = (-46.5, 45.0)               # x donde la roca deja de seguir el borde del papel


def roca(r):
    """Cara de la pieza: sigue a 45° el borde del papel, de la línea de nieve a la base."""
    q = r / 128; H = r + ZS + TAPA * 2**.5; P = [(x * q, z * q) for x, z in NIEVE]; X = XB * q; a, b = (v * q for v in ORILLA)
    return Polygon([(-X, -5), (-X, H - X), (a, H + a), *P, (b, H - b), (X, H - X), (X, -5)]).buffer(-.7, quad_segs=12).buffer(1.4, quad_segs=12).buffer(-.7, quad_segs=12)
def planta(x, y, rr): return CrossSection([np.array(box(-x + rr, -y + rr, x - rr, y - rr).buffer(rr, quad_segs=32).exterior.coords)[:-1][::-1]]).extrude(300)


def pieza(r):
    q = r / 128; w = r / 2**.5 + JUEGO; a = HUECO / 2; rc = r + .4; th = np.linspace(-1, 1, 161) * np.arcsin(w / rc)
    ranura = Polygon([*zip(rc * np.sin(th), r + ZS - rc * np.cos(th)), (w, 400), (-w, 400)])              # el fondo sigue el arco del filtro: lo centra y no lo dobla
    o = (planta(XB * q, a + PARED, RE).translate([0, 0, -5]) ^ prisma(roca(r), -90, 90)) - prisma(ranura, -a, a)
    return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0]), hojas(sector(r, 225, 315, (0, r + ZS + .2)), g=38.)


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"; m, h = pieza(R[t]); g = tri(m); g.export(D / f"stl/cotopaxi_{t}.stl"); tri(h).export(D / f"stl/cotopaxi_{t}_papel.stl"); e = g.extents
    isl = max(len(m.slice(z).decompose()) for z in np.arange(.3, e[2], .8))
    print(f"{t} {e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {isl} · choque papel {(m ^ h).volume():.1f} mm³", flush=True)
