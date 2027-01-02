"""Soportes rápidos de imprimir para vender — BOCETOS para elegir (2027-01-02). Una pieza, sin soportes.

  A  Filtros       cinta en M: la V de 91° recoge los filtros cónicos doblados por la punta (01, 02 y 03)
  B  Posagotero    taza baja: el gotero mojado descansa y escurre dentro
  C  Base molino   aro Ø54,5 con plato, para Timemore C2/C3/C5 (Ø52–53)
  D  Tamper 58     dos cunas unidas para tamper y distribuidor de 58 mm
Cada función devuelve (pieza en posición de impresión, pieza en uso, atrezo en uso).  Uso: python3 soportes-rapidos/bocetos.py [carpeta_render]
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, Mesh
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.polygon import orient
D = Path(__file__).parent; P = 0.42                            # ancho de una pasada: las paredes son múltiplos exactos


def cs(g):
    g = getattr(g, "geoms", [g])
    return CrossSection([np.array(r.coords)[:-1] for q in map(orient, g) for r in (q.exterior, *q.interiors)])
def malla(m):
    k = m.to_mesh(); return trimesh.Trimesh(k.vert_properties[:, :3], k.tri_verts, process=False)
def giro(perfil): return Manifold.revolve(cs(Polygon(perfil)), 160)
def cil(h, r0, r1=None): return Manifold.cylinder(h, r0, r1 or r0, 160)
def estriado(r, n, prof): a = np.linspace(0, 2 * np.pi, n * 16, endpoint=False); q = r - prof * (.5 - .5 * np.cos(n * a)); return Polygon(np.c_[q * np.cos(a), q * np.sin(a)])


def filtros(fondo=50.0, brazo=75.0, t=4 * P, incl=7.0, semi=45.5, tras=10.0, tope=6.0):
    s, c = np.sin(np.radians(semi)), np.cos(np.radians(semi))
    xt, yt, y0 = brazo * s, brazo * c, 7.0                     # punta de la V a 7 mm de la mesa
    eje = [(-xt - 24, -30), (-xt - 3.5, y0 + yt + 2.5), (0, y0), (xt + 3.5, y0 + yt + 2.5), (xt + 24, -30)]
    def red(p, r, n=14):                                       # codos redondos: la cinta mantiene el grosor
        o = [p[0]]
        for a, b, d in zip(p, p[1:], p[2:]):
            a, b, d = map(np.array, (a, b, d)); u, v = (a - b) / np.linalg.norm(a - b), (d - b) / np.linalg.norm(d - b)
            m = np.arccos(u @ v) / 2; l = r / np.tan(m); ce = b + (u + v) / np.linalg.norm(u + v) * r / np.sin(m); p0, p1 = b + u * l, b + v * l
            w0, w1 = np.arctan2(*(p0 - ce)[::-1]), np.arctan2(*(p1 - ce)[::-1]); dw = (w1 - w0 + np.pi) % (2 * np.pi) - np.pi
            o += [tuple(ce + r * np.array([np.cos(w0 + dw * i / n), np.sin(w0 + dw * i / n)])) for i in range(n + 1)]
        return o + [p[-1]]
    eje = LineString(red(eje, 4.5)); cinta = eje.buffer(t / 2, cap_style=2, join_style=1)
    V = Polygon([(0, y0), (xt, y0 + yt), (-xt, y0 + yt)])
    dentro = V.buffer(8).difference(cinta.buffer(.001)); dentro = max(getattr(dentro, "geoms", [dentro]), key=lambda g: g.contains(Point(0, y0 + 20)))
    arriba = Polygon([(-xt + 1, y0 - 20), (xt - 1, y0 - 20), (xt - 1, y0 + yt - 6), (-xt + 1, y0 + yt - 6)])
    labio = lambda d: cinta.buffer(d, join_style=1).intersection(dentro).intersection(arriba).buffer(.02).union(cinta)
    m = cs(cinta).extrude(fondo)
    for i in range(20): m += cs(labio(tope * (i + 1) / 20)).extrude(tope / 20 + .001).translate([0, 0, tras - tope - .8 + tope * i / 20])   # tope trasero a 45°, 10 mm hacia dentro: la huella queda detrás de los filtros
    m += cs(labio(tope)).extrude(.8).translate([0, 0, tras - .8])
    for i in range(12): m += cs(labio(.25 * (i + 1))).extrude(.3).translate([0, 0, fondo - 3.6 + .3 * i])        # labio delantero a 45°
    m -= Manifold.cube([400, 200, 400], True).translate([0, -100, 0]).rotate([incl, 0, 0])
    en_uso = lambda q: q.rotate([90 - incl, 0, 0])
    def sector(R, e, z):
        a = np.radians(np.linspace(90 - semi, 90 + semi, 40)); return Manifold.extrude(cs(Polygon([(0, 0)] + [(R * np.cos(x), R * np.sin(x)) for x in a])), e).translate([0, y0 + 2.6, z])
    atz = {"papel": en_uso(sector(118, 26, tras + .2))}
    return m, en_uso(m), atz


def posagotero(boca=82.0, pie=94.0, alto=30.0, t=3 * P, n=48, prof=0.9):
    h = np.linspace(0, alto, 26); r = lambda z: boca / 2 + (pie - boca) / 2 * (1 - z / alto) ** 1.5
    def piel(off):
        V, a = [], np.linspace(0, 2 * np.pi, n * 12, endpoint=False)
        for z in h: q = r(z) - off - prof * min(1, (alto - z) / 6) * (.5 - .5 * np.cos(n * a)); V.append(np.c_[q * np.cos(a), q * np.sin(a), np.full(len(a), z)])
        return V, len(a)
    def solido(off, z0=None, z1=None):
        V, k = piel(off); V[0][:, 2] = h[0] if z0 is None else z0; V[-1][:, 2] = h[-1] if z1 is None else z1
        W = np.vstack(V + [[[0, 0, V[0][0, 2]], [0, 0, V[-1][0, 2]]]]); f = []; i = np.arange(k); j = (i + 1) % k
        for c in range(len(h) - 1): f += [np.c_[c * k + i, c * k + j, (c + 1) * k + j], np.c_[c * k + i, (c + 1) * k + j, (c + 1) * k + i]]
        b, u = len(W) - 2, len(W) - 1; f += [np.c_[j, i, np.full(k, b)], np.c_[(len(h) - 1) * k + i, (len(h) - 1) * k + j, np.full(k, u)]]
        return Manifold(Mesh(W.astype(np.float32), np.vstack(f).astype(np.uint32)))
    suelo = 1.2; m = solido(0) - (solido(t, z1=alto + 5) ^ Manifold.cube([200, 200, 100], True).translate([0, 0, 50 + suelo]))
    m += giro([(boca / 2 - t, alto - .01), (boca / 2, alto - .01), (boca / 2 - .25, alto + .5), (boca / 2 - t + .25, alto + .5)])
    z = alto + .6; g = [(7, -9), (10, -9), (13, 0), (47, 0), (47, 3.5), (15.5, 3.5), (58.5, 80), (58.5, 82), (56, 82), (11, 2), (7, 0)]
    v60 = giro(g)
    asa = Manifold.extrude(cs(LineString([(44, 20), (78, 26), (74, 62), (48, 66)]).buffer(4, join_style=1).buffer(1.5).buffer(-1.5)), 9).translate([0, 0, -4.5]).rotate([90, 0, 0])
    asa -= cil(90, 13, 61)
    gota = (v60 + asa).rotate([0, 0, 25]).translate([0, 0, z])
    return m, m, {"gotero": gota}


def molino(hueco=54.5, alto=28.0, plato=92.0, t=3 * P, n=32, prof=1.2):
    onda = estriado(hueco / 2 + t + prof, n, prof)             # pared ondulada de grosor constante: el molino toca 32 crestas
    aro = cs(onda).extrude(alto) - cs(onda.buffer(-t)).extrude(100).translate([0, 0, 1.2])
    rp = plato / 2; t = 4 * P; pl = giro([(0, 0), (rp - 5, 0), (rp, 5), (rp, 6.4), (rp - .3, 7), (rp - t + .3, 7), (rp - t, 6.4), (rp - t, 5.7), (rp - 6.2, 1.2), (0, 1.2)])
    m = aro + pl
    c = giro([(0, 0), (26, 0), (26.5, .8), (26.5, 62), (25.6, 62.6), (25.6, 63.4), (26.5, 64), (26.5, 158), (25.5, 160), (0, 160)])
    tapa = giro([(0, 160), (22, 160), (22, 170), (20.5, 172), (0, 172)])
    brazo = Manifold.extrude(cs(LineString([(0, 0), (118, 0)]).buffer(6)), 4).translate([0, 0, 172]) + cil(9, 7).translate([0, 0, 172])
    pomo = giro([(0, 0), (11, 0), (15, 6), (17, 22), (13, 33), (0, 36)]).translate([118, 0, 176])
    return m, m, {"cuerpo": c.translate([0, 0, 1.3]), "mango": (tapa + brazo + pomo).rotate([0, 0, 20]).translate([0, 0, 1.3])}


def tamper(d=59.5, alto=18.0, paso=64.0, t=4 * P):
    r = d / 2; hue = Point(-paso / 2, 0).buffer(r, 64).union(Point(paso / 2, 0).buffer(r, 64))
    ext = hue.buffer(t + 9).buffer(-9, 64) ; ext = ext.union(hue.buffer(t, 64))
    a = [Point(s * paso / 2, 0) for s in (-1, 1)]
    dos = hue
    m = cs(ext).extrude(alto) - cs(dos).extrude(100).translate([0, 0, 1.2])
    def t58(x, mango):
        b = giro([(0, 0), (28.6, 0), (29.2, .6), (29.2, 9), (28, 10.5), (12, 13), (0, 13)])
        k = giro([(0, 12), (11, 12), (9.5, 24), (12, 40), (16.5, 52), (16, 62), (10, 68), (0, 69)]) if mango else giro([(0, 10), (29.2, 10), (29.2, 30), (27.5, 32), (0, 32)])
        return (b + k).translate([x, 0, 1.3])
    return m, m, {"tamper": t58(-paso / 2, True), "distribuidor": t58(paso / 2, False)}


TODO = {"A_filtros": filtros, "B_posagotero": posagotero, "C_molino": molino, "D_tamper": tamper}
if __name__ == "__main__":
    for n, f in TODO.items():
        m, u, atz = f(); b = m.bounding_box(); k = malla(m); k.export(D / f"stl/{n}.stl"); ub = u.bounding_box()
        print(f"{n}: estado {m.status()} · {len(m.decompose())} cuerpo · {k.is_watertight} · uso {ub[3]-ub[0]:.0f} × {ub[4]-ub[1]:.0f} × {ub[5]-ub[2]:.0f} · {m.volume()/1000:.1f} cm³ · {m.volume()*1.27/1000:.0f} g")
        for q, a in atz.items(): print(f"    choque con {q}: {(u ^ a).volume():.1f} mm³")
        if len(sys.argv) > 1:
            T = Path(sys.argv[1]); T.mkdir(exist_ok=True, parents=True); z = -ub[2]; malla(u.translate([0, 0, z])).export(T / f"{n}.stl")
            for q, a in atz.items(): malla(a.translate([0, 0, z])).export(T / f"{n}__{q}.stl")
