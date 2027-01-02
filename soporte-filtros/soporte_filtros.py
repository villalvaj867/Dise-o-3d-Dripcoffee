"""Soporte de mesa para 100 filtros de cono V60 01 y 02 (producto de venta, una pieza, se imprime de pie, sin soportes).

Un bolsillo cerrado por los cuatro lados: el filtro doblado (un cuarto de círculo) apoya TODO su borde recto en el piso y su esquina en la
pared izquierda; el respaldo, inclinado 12°, sube hasta 3/4 del papel y sigue su curva, así asoma parejo para tomarlo.
Referencias: Hario VPS-100W (caja de 4 paredes, 165 × 68 × 100, 100 hojas), Printables/MakerWorld (caja de 144,5 × 64,5 × 46,5 para 100; marco inclinado).
Uso: python3 soporte-filtros/soporte_filtros.py [carpeta_mallas]
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, Mesh, OpType
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient

D = Path(__file__).parent
L, F = 136.0, 64.0                 # hueco: largo (filtro 02 hasta 136 con costura) y fondo (100 filtros sueltos: la caja de 100 mide 71 por fuera)
T, R = 1.15, 10.0                  # pared de 2 pasadas de 0,60; esquina exterior
ONDA, PASO = 0.0, 17.0             # acanalado opcional de grosor constante (probado a 1,2: el canto se ve casero y no ahorra nada)
SUELO, INCL = 1.0, 12.0            # piso de 5 capas; inclinación de todo el bolsillo hacia atrás
RADIO, ESCALA, BAJO, FR = 118.0, 0.70, 22.0, 33.0   # curva del papel 02; el respaldo llega al 70 %; altura a la derecha; frente a la izquierda
RECTO = True                       # borde a nivel donde la caída era suave (frente y derecha a 27, respaldo a 78): sin escalones de capa a la vista. False = primera versión, curva
LABIO, ALTO_LABIO = 1.15, 5.0     # canto engrosado por fuera
TALON = 14.0                       # el piso sale por detrás: no se vuelca al tocar los papeles
K = np.tan(np.radians(INCL))


def cs(g): return CrossSection([np.array(r.coords)[:-1] for q in map(orient, getattr(g, "geoms", [g])) for r in (q.exterior, *q.interiors)])
def malla(m): k = m.to_mesh(); return trimesh.Trimesh(k.vert_properties[:, :3], k.tri_verts, process=False)
def junta(ms): return trimesh.util.concatenate([malla(q) for q in ms])
def planta(off): return box(-T + R, -T + R, L + T - R, F + T - R).buffer(R + off, 32)
def recuesta(m): return m.transform(np.array([[1, 0, 0, 0], [0, 1, K, 0], [0, 0, 1, 0]], float))


def respaldo(x):
    if RECTO:                                                                                                  # a nivel, arco de radio 105 (eco de la curva del papel), arco cóncavo de 14 y a nivel
        fi = np.radians(55); r = 14.0; Rg = 51 / (1 - np.cos(fi)) - r; x0 = 126 - (Rg + r) * np.sin(fi); x1 = x0 + Rg * np.sin(fi); x = np.asarray(x, float)
        a = 78 - Rg + np.sqrt(np.clip(Rg ** 2 - np.clip(x - x0, 0, Rg) ** 2, 0, None)); b = 27 + r - np.sqrt(np.clip(r * r - np.clip(126 - x, 0, r) ** 2, 0, None)); return np.where(x < x1, a, b)
    c = ESCALA * RADIO * (1 - (np.clip(x, 0, None) / L) ** 2.3); return (c + BAJO + np.sqrt((c - BAJO) ** 2 + 120)) / 2
def frente(x): return np.full_like(np.asarray(x, float), 27.) if RECTO else BAJO + (FR - BAJO) * (.5 + .5 * np.cos(np.pi * np.clip(x, 0, L) / L))
def borde(x, y): w = np.clip(y / F, 0, 1); w = w * w * (3 - 2 * w); return frente(x) * (1 - w) + respaldo(x) * w


def barrido(perfil, paso=1.0, arco=17, capa=0):
    """Sólido anular: recorre la planta con un perfil cerrado (desfase hacia fuera, altura) que cambia con la altura del borde en cada punto."""
    a = np.linspace(0, np.pi / 2, arco); esq = [(L + T - R, F + T - R, 0), (-T + R, F + T - R, 1), (-T + R, -T + R, 2), (L + T - R, -T + R, 3)]; c, n = [], []
    for (x, y, q), (x2, y2, _) in zip(esq, esq[1:] + esq[:1]):
        u = np.c_[np.cos(a + q * np.pi / 2), np.sin(a + q * np.pi / 2)]; c.append(np.array([x, y]) + R * u); n.append(u)
        v = u[-1]; p0, p1 = c[-1][-1], np.array([x2, y2]) + R * v; k = max(2, int(np.hypot(*(p1 - p0)) / paso)); w = np.linspace(0, 1, k + 1)[1:-1, None]; c.append(p0 + (p1 - p0) * w); n.append(np.repeat(v[None], k - 1, 0))
    c, n = np.vstack(c), np.vstack(n); h = borde(*(c - n * T / 2).T); h = np.round(h / capa) * capa if capa else h; d = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]; w = ONDA * (.5 - .5 * np.cos(2 * np.pi * d[:-1] / d[-1] * round(d[-1] / PASO))); q = [perfil(z) for z in h]; m, k = len(c), len(q[0])
    V = np.array([[*(ci + ni * o), z] for ci, ni, pf in zip(c + n * w[:, None], n, q) for o, z in pf]); i, j = np.meshgrid(np.arange(m), np.arange(k), indexing="ij"); i2, j2 = (i + 1) % m, (j + 1) % k
    A, B, C_, E = (i * k + j).ravel(), (i2 * k + j).ravel(), (i2 * k + j2).ravel(), (i * k + j2).ravel()
    return Manifold(Mesh(V.astype(np.float32), np.vstack([np.c_[A, B, C_], np.c_[A, C_, E]]).astype(np.uint32)))


def pared(z): return [(-.5, 0), (0, .5), (0, z - ALTO_LABIO), (LABIO, z - ALTO_LABIO + 1.4 * LABIO), (LABIO, z - .35), (LABIO - .35, z), (-T + .35, z), (-T, z - .35), (-T, 0)]


def ranuras(n=6, ancho=14.0, largo=50.0):
    xs = np.linspace(18, L - 18, n); return [LineString([(x, F / 2 - (largo - ancho) / 2), (x, F / 2 + (largo - ancho) / 2)]).buffer(ancho / 2, 24) for x in xs]


def pieza(**k):
    """k (solo para fotos): paso y arco más finos, capa = escalones reales de impresión en el borde."""
    base = planta(ONDA).union(box(-T + R, F - 20, L + T - R, F + T - R + TALON).buffer(R + ONDA, 32)).convex_hull                          # el talón alarga el piso por detrás
    capa = lambda q, z: cs(base.buffer(q)).extrude(.01).translate([0, 0, z])
    piso = Manifold.batch_hull([capa(-.5, 0), capa(0, .5), capa(0, SUELO - .01)])
    for g in ranuras(): piso -= cs(g).extrude(9).translate([0, 0, -1])
    return recuesta(barrido(pared, **k)) + piso


def filtros(n=100, paso=0.62, grosor=0.46, radio=RADIO, costura=7.0, semilla=3):
    """n filtros doblados, de canto y recostados en el respaldo, con el desorden normal de una pila."""
    rng = np.random.default_rng(semilla); a = np.radians(np.linspace(0, 91, 40)); s = []
    forma = Polygon([(0, 0)] + [(radio * np.cos(t), radio * np.sin(t)) for t in a]).union(Polygon([(0, 0), (radio, 0), (radio - 1, -costura), (12, -costura)])); forma = Polygon(forma.exterior)
    for i in range(n):
        q = cs(forma).extrude(grosor).rotate([90, 0, 0]).translate([0, 0, costura]).rotate([0, -abs(rng.normal(0, .3)), 0])
        y = .1 + i * paso; r = R - T; esq = r - np.sqrt(max(0, r * r - max(0, r - y) ** 2))             # la esquina redonda corre los últimos a la derecha
        s.append(q.translate([2.5 + esq + abs(rng.normal(0, .5)), F - y, SUELO + .6 + abs(rng.normal(0, .25))]))
    return [recuesta(q) for q in s]


if __name__ == "__main__":
    m = pieza(); k = malla(m); k.export(D / "stl/soporte_filtros.stl"); b = m.bounding_box()
    print(f"{m.status()} · {len(m.decompose())} cuerpo · estanca {k.is_watertight} · {b[3]-b[0]:.1f} × {b[4]-b[1]:.1f} × {b[5]-b[2]:.1f} mm · {m.volume()/1000:.1f} cm³ · {m.volume()*1.27e-3:.0f} g")
    f = filtros(); print("choque con 100 filtros: %.1f mm³ · pila de 100 sueltos: %.0f mm de %.0f" % (sum((m ^ q).volume() for q in f), 100 * .62, F))
    if len(sys.argv) > 1:
        Tt = Path(sys.argv[1]); Tt.mkdir(parents=True, exist_ok=True); k.export(Tt / "pieza.stl")
        junta(f).export(Tt / "papel100.stl"); junta(filtros(8)).export(Tt / "papel8.stl"); junta(filtros(100, radio=107)).export(Tt / "papel01.stl")
