"""Ronda «comunidad» (2027-01-02): soportes de mesa para filtros V60 a partir de lo que más gusta y más se imprime en Printables.
  gota     familia «arco / caballete»: el filtro en abanico cruza la cima de una tira cerrada en forma de gota
  cumbre   familia «montaña»: el filtro con la punta arriba es la cara de nieve; la pieza, la roca en sombra
  silueta  familia «bolsillo»: el cuarto de círculo del propio filtro con un bocado para el pulgar
Los modelos ajenos son solo referencia (referencias.csv, con licencia): no se ha usado ni medido ningún archivo suyo.
Marco: x ancho, y atrás, z arriba; se imprimen como se usan.
Uso: python3 conceptos.py [nombre ...] [--01]  → stl/<nombre>_<talla>.stl y _papel.stl
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
D = Path(__file__).parent; (D / "stl").mkdir(exist_ok=True)
R = {"01": 107.0, "02": 128.0}       # lado recto del filtro; en los comentarios de Printables el 02 mide 125–127
HUECO, JUEGO = 40.0, 2.0             # hueco para la pila (lo habitual en la comunidad para 100 filtros); holgura a lo ancho, por lado


def prisma(p, y0, y1):
    g = [p] if p.geom_type == "Polygon" else list(p.geoms); l = [np.array(c.coords)[:-1] for q in map(orient, g) for c in (q.exterior, *q.interiors)]
    return CrossSection(l).extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])
def canto(p, y0, y1, r=1.2): return prisma(p.buffer(-r, quad_segs=32), y0 + r, y1 - r).minkowski_sum(Manifold.sphere(r, 16))    # cantos exteriores redondos
def plano(m): return m ^ Manifold.cube([600, 400, 400]).translate([-300, -200, 0])
def une(l): return Manifold.batch_boolean(list(l), OpType.Add)
def sector(R, a0, a1, c=(0, 0), n=120):
    a = np.radians(np.linspace(a0, a1, n)); return Polygon([c] + [(c[0] + R * np.cos(t), c[1] + R * np.sin(t)) for t in a])
def hojas(p, n=30, g=32., y=0.):
    """Atrezo: pila de hojas sueltas con la forma del filtro."""
    k = np.random.default_rng(2); e = g / n
    return une(prisma(p, y - g / 2 + i * e, y - g / 2 + (i + .6) * e).translate([k.uniform(-.4, .4), 0, k.uniform(0, .5)]) for i in range(n))


def lagrima(r, zc, rc=0.):
    """Círculo con punta a 45° arriba: la gota, que es también el hueco que se imprime sin soporte."""
    p = unary_union([Point(0, zc).buffer(r, quad_segs=180), Polygon([(-r / 2**.5, zc + r / 2**.5), (r / 2**.5, zc + r / 2**.5), (0, zc + r * 2**.5)])])
    return p.buffer(-rc, quad_segs=90).buffer(rc, quad_segs=90) if rc else p


def gota(r):
    k = r / 128; A, T, W = 50 * k, 5.0, HUECO + 18; zc = A * np.cos(np.radians(48)); z0 = 9 * k    # base plana de 2·A·sen 48°: arranca a < 45°
    banda = lagrima(A, zc, 5).difference(lagrima(A - T, zc).intersection(box(-200, 3, 200, 400)))
    cuña = Polygon([(0, z0 - 2), (300, 298 + z0), (-300, 298 + z0)])                             # el corte sigue los bordes del filtro: apoya en los dos lados rectos
    return plano(canto(banda, -W / 2, W / 2) - prisma(cuña, -HUECO / 2, HUECO / 2)), hojas(sector(r, 45, 135, (0, z0)))


def cumbre(r):
    P, zs = 1.8, 1.6; w = r / 2**.5 + JUEGO; h = r + zs; e = 7.0; a = HUECO / 2                     # e: franja de papel que asoma en la ladera
    lad = lambda x: h - abs(x) - e * 2**.5                                                         # ladera paralela al borde del filtro
    b = r * (1 - 2**-.5) * .95; xb = h - e * 2**.5 - b
    tras = Polygon([(-w - P, -4), (w + P, -4), (w + P, b), (xb, b), (4, lad(4)), (-4, lad(4)), (-xb, b), (-w - P, b)])
    c1 = -w * .17; y1 = lad(c1); v = w * .15; yv = y1 - 1.6 * (v - c1); c2 = v + w * .15; y2 = yv + w * .15      # dos cimas de laderas paralelas: 45° a la izquierda, 58° a la derecha
    del_ = Polygon([(-300, -4), (300, -4), (300, b), (c2 + (y2 - b) / 1.6, b), (c2, y2), (v, yv), (c1, y1), (-300, y1)])
    o = canto(tras, -a - P, a + P) - prisma(box(-w, zs - .1, w, 400), -a, a) - prisma(box(-400, -5, 400, 400).difference(del_), -a - P - 1, 0)
    return plano(o), hojas(sector(r, 225, 315, (0, h)))


def silueta(r):
    P, zs = 1.4, 1.4; a = JUEGO + P; L = r - 3; g = HUECO / 2
    q = unary_union([sector(L, 0, 90, (0, zs), 200), box(-a, 0, 1, L + zs), box(-a, -4, L, zs)]).buffer(0)
    bo = Point(L * np.cos(np.radians(52)), L * np.sin(np.radians(52)) + zs).buffer(27 * r / 128, quad_segs=90)
    q = q.difference(bo).buffer(-4, quad_segs=32).buffer(4, quad_segs=32); q = unary_union([q, box(-a + .01, -4, L - 6, 3)]).buffer(2.5, quad_segs=32).buffer(-2.5, quad_segs=32)
    return plano(canto(q, -g - P, g + P) - prisma(box(-JUEGO, zs, 400, 400), -g, g)), hojas(sector(r, 0, 90, (0, zs + .05)))


N = dict(gota=gota, cumbre=cumbre, silueta=silueta)
def tri(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"
    for k in [a for a in sys.argv[1:] if a in N] or list(N):
        m, h = N[k](R[t]); q = tri(m); q.export(D / f"stl/{k}_{t}.stl"); tri(h).export(D / f"stl/{k}_{t}_papel.stl"); e = q.extents
        isl = max(len(m.slice(z).decompose()) for z in np.arange(.3, e[2], .8))
        print(f"{k:8s} {t} {e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {isl} · choque papel {(m ^ h).volume():.1f} mm³", flush=True)
