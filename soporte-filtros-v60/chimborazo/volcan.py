"""Soporte de mesa para filtros V60 con la silueta real de un volcán (siluetas.csv, de datos de altitud).
  nevado   filtro con la punta arriba: el papel es la nieve; detrás, la línea de la cumbre; delante, la ladera de roca
  abanico  la montaña es un cuerpo lleno de planta ovalada con una ranura en V: el filtro va con la punta abajo y el abanico asoma detrás de la cumbre.
           Laminar con relleno «lightning» al 10 %: 2 h 13 min y 43 g; hueco por dentro tardaba 3 h 05 min y 60 g
Marco: x ancho, y atrás, z arriba; se imprime como se usa, sin soportes. Uso: python3 volcan.py [pieza ...] [--01]"""
import sys, csv
from pathlib import Path
import numpy as np
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True); sys.path.insert(0, str(D.parent / "comunidad"))
from conceptos import R, HUECO, JUEGO, prisma, une, sector, hojas, tri, orient, Manifold, Polygon, box
from manifold3d import CrossSection
# volcán, tipo, escala mm/km, vertical ×, cima z, ladera z, corrimiento km, pared delante, pared detrás
T = {"chimborazo_nevado": ("chimborazo", "nevado", 38, 2.0, 136, 70, .35, 1.35, 1.7),
     "chimborazo": ("chimborazo", "abanico", 30, 1.6, 86, None, .35, 1.35, 1.35),
     "cotopaxi": ("cotopaxi", "abanico", 30, 1.6, 86, None, .1, 1.35, 1.35),
     "cotopaxi_nevado": ("cotopaxi", "nevado", 38, 2.0, 136, 70, .15, 1.35, 1.7)}
RE = 3.0                                                                                          # radio de las esquinas en planta


def linea(v, col, esc, ex, top, x0, W, s_=.8):
    """Perfil del volcán en mm como polígono hasta z −5, con picos y valles redondeados con radio s_."""
    f = [r for r in csv.DictReader(open(D / "siluetas.csv")) if r["volcan"] == v]; x = np.array([float(r["x_m"]) for r in f]) / 1000; z = np.array([float(r[col]) for r in f]); x = (x - x0) * esc
    s = abs(x) <= W + 8; x, z = x[s], top - (z[s].max() - z[s]) / 1000 * esc * ex
    return Polygon([(x[0], -5), *zip(x, z), (x[-1], -5)]).buffer(-s_, quad_segs=16).buffer(2 * s_, quad_segs=16).buffer(-s_, quad_segs=16)
def alto(p, x): return p.intersection(box(x - .05, -5, x + .05, 400)).bounds[3]
def planta(w, h, r, z): return CrossSection([np.array(box(-w / 2 + r, -h / 2 + r, w / 2 - r, h / 2 - r).buffer(r, quad_segs=24).exterior.coords)[:-1][::-1]]).extrude(z)


def barco(X, H, n=2.5):
    """Planta de la versión abanico: superelipse, ancha en el centro y cerrada en los extremos (ahí el papel ya va por encima)."""
    t = np.linspace(0, 2 * np.pi, 361)[:-1]; c, s = np.cos(t), np.sin(t); return Polygon(np.c_[X * np.sign(c) * abs(c)**(2 / n), H * np.sign(s) * abs(s)**(2 / n)])
def abanico(r, v, esc, ex, top, x0, P):
    q = r / 128; X, a = 95 * q, HUECO / 2; cum = linea(v, "cumbre_m", esc, ex, top, x0, X, 1.6); pl = barco(X, a + 4)
    sube = lambda g: CrossSection([np.array(orient(g).exterior.coords)[:-1]]).extrude(200); fuera, dentro = sube(pl), sube(pl.buffer(-P, quad_segs=32))
    zs, m = 1.8, 90 * q; ve = [(-m, zs + m), (0, zs), (m, zs + m), (m, 400), (-m, 400)]
    o = (fuera ^ prisma(cum, -90, 90)) - (dentro ^ prisma(Polygon(ve), -90, 90))      # cuerpo lleno (el laminador lo aligera); solo se vacía la V del papel
    return o, hojas(sector(r, 45, 135, (0, zs + .6)), g=38.)


def pieza(k, r):
    v, tipo, esc, ex, top, rz, x0, Pd, Pt = T[k]; q = r / 128; esc, top = esc * q, top * q
    if tipo != "nevado": o, h = abanico(r, v, esc, ex, top, x0, Pd); return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0]), h
    w = r / 2**.5 + JUEGO; a = HUECO / 2; X = w + Pd
    cum = linea(v, "cumbre_m", esc, ex, top, x0, X); lad = linea(v, "ladera_m", esc, ex, rz * q, x0, X)
    c = (Pt - Pd) / 2; anillo = planta(2 * X, HUECO + Pd + Pt, RE, 200).translate([0, c, 0]) - planta(2 * w, HUECO, RE - Pd, 201).translate([0, 0, -.5])
    lados = []
    for s in (-1, 1):                                                                             # los costados suben en curva suave de la ladera a la cumbre
        h0, h1 = alto(lad, s * (X - 1)), alto(cum, s * (X - 1)); y = np.linspace(-a - 4, a + 4, 60); t = np.clip((y + a) / (2 * a), 0, 1); z = h0 + (h1 - h0) * (3 * t**2 - 2 * t**3)
        l = [np.array([(y[0], -5), *zip(y, z), (y[-1], -5)])[::-1]]; l = l if CrossSection(l).area() > 0 else [l[0][::-1]]
        lados.append(CrossSection(l).extrude(20).rotate([90, 0, 90]).translate([s * X - 10, 0, 0]))
    L = 300; franja = lambda y0, y1: Manifold.cube([2 * L, y1 - y0, 400]).translate([-L, y0, -5]); ends = Manifold.cube([2 * L, 2 * a, 400]).translate([-L, -a, -5]) - Manifold.cube([2 * (w - 2), 2 * a + 2, 420]).translate([-w + 2, -a - 1, -10])
    o = une([anillo ^ franja(-a - 9, -a + 1.0) ^ prisma(lad, -a - 9, a + 9), anillo ^ franja(a - 1.0, a + 9) ^ prisma(cum, -a - 9, a + 9), anillo ^ ends ^ une(lados)])
    zs = 1.2; o += planta(2 * X, HUECO + Pd + Pt, RE, zs).translate([0, c, 0]); h = hojas(sector(r, 225, 315, (0, r + zs)))
    return o ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0]), h


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"
    for k in [a for a in sys.argv[1:] if a in T] or list(T):
        m, h = pieza(k, R[t]); q = tri(m); q.export(D / f"stl/{k}_{t}.stl"); tri(h).export(D / f"stl/{k}_{t}_papel.stl"); e = q.extents
        isl = max(len([c for c in m.slice(z).decompose()]) for z in np.arange(.3, e[2], .8))
        print(f"{k:19s} {t} {e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {isl} · choque papel {(m ^ h).volume():.1f} mm³", flush=True)
