"""Seis lenguajes formales para la caseta de filtros V60 (función de la K3: recostados 9°, fondo 40, labio 22, cubierta,
2 anclajes). Son BOCETOS de forma: respetan voladizo ≤ 45° de pie, pero sin seguro, cantos finos ni laminado.
Uso: python3 estilos.py  → stl/<letra>_{pieza,papel,panel}.stl (x, y arriba, z hacia fuera)"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType
from shapely.geometry import LineString, Polygon
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "juego"))
import seguro as s, filtros_k3 as k3
c1, c3, COL, Y0 = s.c1, s.c3, s.COL, s.Y0
d = k3.medidas(c3); sA, cA, F = d["sA"], d["cA"], k3.FONDO; RO = JoinType.Round
W = 127.0                                                     # ancho exterior de A, B, C, F
of = lambda c, r: c.offset(r, RO, 2.0, 64)
une = lambda l: Manifold.batch_boolean(list(l), OpType.Add)
P = lambda S, w: (d["zp"] - S * sA + w * cA, d["yp"] + S * cA + w * sA)          # marco del filtro → (z, y) de la pared
def cs(g):
    g = g if hasattr(g, "geoms") else type("x", (), {"geoms": [g]}); r = CrossSection()
    for p in g.geoms:
        if p.geom_type != "Polygon": continue
        r += c1.poli(list(p.exterior.coords)[:-1])
        for h in p.interiors: r -= c1.poli(list(h.coords)[:-1])
    return r
def ex(c, x0, x1):                                            # perfil (z, y) extruido en x
    return c.extrude(x1 - x0).transform(np.array([[0, 0, -1, x1], [0, 1, 0, 0], [1, 0, 0, 0]], float))
def frente(c, z0=-1, z1=140): return c.extrude(z1 - z0).translate([0, 0, z0])     # silueta vista de frente
def rr(x0, x1, y0, y1, r): return of(CrossSection.square([x1 - x0 - 2 * r, y1 - y0 - 2 * r]).translate([x0 + r, y0 + r]), r)
def curva(p0, p1, p2, p3, n=40):
    t = np.linspace(0, 1, n)[:, None]; p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return [tuple(q) for q in (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3]
S_T = 123.0                                                   # hasta aquí sube recto el respaldo
def visera(L, r=26.0):
    """Eje del respaldo que se curva hacia delante hasta 45° y sigue L mm: la cubierta sale sin soporte."""
    z, y = P(S_T, -1.4); a = np.radians(90) + np.arcsin(sA); pts = [P(0, -1.4), (z, y)]
    for b in np.linspace(a, np.radians(45), 24)[1:]:
        c = (z + r * np.sin(a), y - r * np.cos(a)); pts.append((c[0] - r * np.sin(b), c[1] + r * np.cos(b)))
    e = pts[-1]; return pts + [(e[0] + L * .7071, e[1] + L * .7071)]
def base(x0=-COL - 17, x1=COL + 17): return c3.con_anclajes(c3.espalda3(x0, x1, Y0, 14.0), (-COL, COL))
def cuna_pie(x0, x1): return ex(c1.poli([(P(0, -2.8)[0], Y0), (P(0, F + 2.8)[0] + 1, Y0), P(0, F + 2.8), P(0, -2.8)]), x0, x1)
def brazos(xs=(-COL, COL), g=3.0, y1=12.0): return une(ex(c1.poli([(3, Y0), (P(0, 0)[0], Y0), P(y1 - Y0, -1), (3, y1)]), x - g / 2, x + g / 2) for x in xs)
def bajo(m): return m ^ Manifold.cube([600, 600, 600]).translate([-300, Y0, -40])


def papel(rot=0, dx=None, dy=None):
    q = c1.sector(k3.L_F, k3.ANG)
    q = q.rotate(-(90 - k3.ANG / 2)).translate([d["ax"], d["ay"]]) if not rot else q.rotate(180).translate([dx, dy])
    return k3.a_pared(c3, q.extrude(F - 6).translate([0, 0, .5]))


def planta(c, y0, y1): return c.extrude(y1 - y0).rotate([-90, 0, 0]).translate([0, y0, 0])      # contorno (x, −z) en vertical
def zocalo(g=2.8, s_=-0.0):                                   # cuña maciza bajo los filtros, con el frente en el plano del labio
    a, b = P(0, F + g), P(-60, F + g); k = (a[1] - Y0) / (a[1] - b[1])
    return Polygon([P(0, -g), a, (a[0] + (b[0] - a[0]) * k, Y0), (P(0, -g)[0], Y0)])


def a_lamina():
    """Una sola lámina doblada: labio, suelo, respaldo y visera en un trazo; costados bajos en curva."""
    g = LineString([P(22, F + 1.4), P(-1.4, F + 1.4), P(-1.4, 0)]).buffer(1.4).union(LineString(visera(32)).buffer(1.4)).union(zocalo()).union(Polygon([P(-1, F), P(6, F), P(6, F + 2.8), P(-1, F + 2.8)]))
    m = ex(cs(g), -W / 2, W / 2) ^ frente(rr(-W / 2, W / 2, Y0 - 40, 160, 26))
    lado = Polygon([P(-2, -1), P(-2, F + 2)] + curva(P(22.8, F + 2), P(25, F - 26), P(34, 8), P(92, -1)))
    lado = cs(lado.union(zocalo()))
    return bajo(m + ex(lado, -W / 2, -W / 2 + 2.6) + ex(lado, W / 2 - 2.6, W / 2) + brazos() + base()), papel()


def b_monolito():
    """Volumen lleno y liso, como cerámica: costados cerrados, esquinas de radio grande y una boca en curva continua."""
    h, T, r = 67.0, 2.8, 17.0; v = visera(24, 34); tip = v[-1]; zf = P(0, F)[0] + 5.5
    pl = lambda q: rr(-h + q, h - q, -zf + q, 60, r - q)
    lat = Polygon([(0, Y0), (90, Y0), (90, tip[1]), tip] + v[::-1][:-1] + [(0, v[1][1] - 4)]).buffer(0)
    lat = lat.intersection(Polygon([(0, Y0), (90, Y0), (90, P(24, F)[1])] + curva((90, P(24, F)[1]), (P(20, F)[0] - 34, P(24, F)[1] - 1), (tip[0] - 52, tip[1] - 62), (tip[0] - 14, tip[1] - 14)) + [(tip[0] + 2, tip[1] + 2), (0, tip[1] + 1)]).buffer(0))
    lat = lat.union(LineString(v).buffer(1.4))
    m = planta(pl(0), Y0, 175) ^ ex(cs(lat), -200, 200) ^ frente(rr(-h, h, Y0 - 60, tip[1] + .5, 24))
    din = Polygon([P(-1.4, -1.4), P(-1.4, 160), P(200, 160), P(200, -1.4)]).intersection(Polygon(v + [(300, tip[1] + 257), (300, -60)])).buffer(-1.4)
    m -= planta(pl(T), Y0, 175) ^ ex(cs(din), -200, 200) ^ frente(rr(-h + T, h - T, Y0 - 60, 300, 1))
    m -= ex(cs(Polygon([(-1, Y0 - 1), (P(0, -2.8)[0], Y0 - 1), P(0, -2.8), P(S_T - 8, -2.8), (-1, P(S_T - 8, -2.8)[1])])), -h + T, h - T)
    return bajo(m + brazos() + base()), papel()


def c_costillas():
    """Diez costillas iguales y aire entre ellas, atadas por barras finas: pariente directa de las aletas de la Meseta."""
    v = visera(30, 34); c = LineString(v); N, g = 10, 3.0; xs = np.linspace(-W / 2 + g / 2, W / 2 - g / 2, N)
    per = LineString([P(24, F + 2.2), P(2, F + 2.2)]).buffer(2.2).union(c.buffer(2.2)).union(zocalo(4.4)).buffer(4).buffer(-4)
    aire = Polygon([P(0, 0), P(0, F), P(60, F), P(S_T, 0)]).difference(c.buffer(2.2)); per = cs(per.difference(aire))
    lado = cs(Polygon([P(-1, -1), P(-1, F + 3)] + curva(P(24, F + 3), P(28, F - 26), P(36, 8), P(96, -1))).union(zocalo(4.4)))
    m = une([ex(per, x - g / 2, x + g / 2) for x in xs] + [ex(lado, x - g / 2, x + g / 2) for x in (xs[0], xs[-1])])
    barra = lambda q, r=2.2: ex(CrossSection.circle(r, 4 if r > 2.4 else 32).translate(list(q)), -W / 2, W / 2)
    m += barra(v[-1]) + barra(P(24, F + 2.2)) + barra(P(78, -1.4))
    m += une(ex(cs(zocalo(4.4).intersection(Polygon([P(-40, a), P(20, a), P(20, a + 9), P(-40, a + 9)]))), -W / 2, W / 2) for a in (2, 30))
    return bajo(m + brazos((xs[2], xs[7])) + base()), papel()


def d_refugio():
    """La punta del filtro mira arriba y dibuja el tejado: simétrica, cubierta de verdad y sin voladizo."""
    T = 2.6; R = k3.L_F; hS = R * np.sin(np.radians(45.5)); b = hS + 2.5; yS = 2 + R * (1 - np.cos(np.radians(45.5)))
    rect = lambda x0, x1, y0, y1: CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])
    casa = c1.poli([(-b, -60), (b, -60), (b, yS + 5), (0, yS + 5 + b), (-b, yS + 5)])
    dentro = of(of(casa, -20), 20) + (casa ^ rect(-40, 40, 0, 300)) + (casa ^ rect(-200, 200, -60, 10)); fuera = of(dentro, T)
    ext = lambda c, w0, w1: k3.a_pared(c3, c.extrude(w1 - w0).translate([0, 0, w0]))
    arco = CrossSection.circle(R + .6, 256).translate([0, R + 2]); lab = CrossSection.circle(R + 30, 256).translate([0, R + 50])
    m = ext(fuera - dentro, -34, F + T)
    m += ext((dentro ^ rect(-200, 200, -60, 60)) - arco, -T, F + T) + ext((dentro ^ rect(-200, 200, -60, 60)) - lab, F, F + T)
    m += une(ext(dentro ^ rect(x - 1.8, x + 1.8, -60, 300), -T, 0) for x in np.linspace(-66, 66, 9))
    m = m ^ c3.semiespacio_z(0)
    return bajo(m + brazos(y1=6) + base()), papel(1, 0, R + 2.3)


def e_estriado():
    """Dos gestos: un cuenco estriado que se agarra con los ojos y una hoja lisa que nace de él."""
    h, T, r = 68.0, 3.4, 20.0; v = visera(30, 34); zf = P(0, F)[0] + 9.5; yL = P(22, F)[1] + 7
    pl = rr(-h, h, -zf, -3, r) + CrossSection.square([2 * h, 10]).translate([-h, -13]); hueco = rr(-h + T, h - T, -zf + T, 40, r - T)
    m = planta(pl, Y0, yL)
    q = LineString([(-h, -4), (-h, -zf + r)] + [(-h + r - r * np.cos(a), -zf + r - r * np.sin(a)) for a in np.linspace(0, np.pi / 2, 24)] + [(h - r + r * np.sin(a), -zf + r - r * np.cos(a)) for a in np.linspace(0, np.pi / 2, 24)] + [(h, -4)]); N = 53
    pt = [q.interpolate((i + .5) / N, True) for i in range(N)]
    m -= une(planta(CrossSection.circle(1.75, 20).translate([p.x, p.y]), Y0 - 1, yL + 1) for p in pt)
    m -= planta(hueco, Y0, 200) ^ ex(cs(Polygon([P(0, 0), P(0, 120), P(200, 120), P(200, 0)])), -200, 200)
    m -= ex(cs(Polygon([(6, Y0 - 1), (P(0, -2.8)[0], Y0 - 1), P(0, -2.8), P(120, -2.8), (6, P(120, 0)[1])])), -h + T, h - T)
    hoja = ex(cs(LineString(v).buffer(1.4)), -h + 6, h - 6) ^ frente(rr(-h + 6, h - 6, Y0 - 60, 160, 40))
    return bajo(m + hoja + brazos() + base()), papel()


def f_sobre():
    """Un bolsillo alto cortado por una sola diagonal: el papel asoma como una carta en su sobre."""
    T = 2.6; o = rr(-W / 2, W / 2, -60, 126, 14); den = of(o, -T); ext = lambda c, w0, w1: k3.a_pared(c3, c.extrude(w1 - w0).translate([0, 0, w0]))
    x = W / 2 + 2; corte = c1.poli([(-x, 200)] + curva((-x, 104), (-8, 104), (4, 26), (W / 2 - 15, 26)) + [(x, 26), (x, 200)])
    m = ext(o, -T, F + T) - ext(den, 0, F) - ext(rr(-x, x, 104, 300, .1), 0, 200) - ext(corte, F - .01, 200)
    lat = c1.poli([P(-60, -60), P(200, -60), P(200, -T), P(102, -T)] + curva(P(102, -T), P(96, 22), P(27, 4), P(26.2, F - 4)) + [P(26.2, 200), P(-60, 200)])
    m -= ext(corte ^ rr(W / 2 - 17, x, -60, 200, .1), F - .01, 200)
    m = (m ^ Manifold.cube([200 + W / 2 - 15, 600, 600]).translate([-200, -300, -100])) + (m ^ ex(lat, W / 2 - 15, 200))
    m += ext(o, -T, 0) + ex(cs(zocalo(T)), -W / 2, W / 2)
    return bajo(m + brazos() + base()), papel()


T_ = {"A": a_lamina, "B": b_monolito, "C": c_costillas, "D": d_refugio, "E": e_estriado, "F": f_sobre}
def volad(m):
    t = s.cu.a_tri(m); n = t.face_normals; q = (n[:, 1] < -np.sin(np.radians(46))) & (t.triangles_center[:, 1] > Y0 + .1) & (t.triangles_center[:, 2] > .05); return t.area_faces[q].sum()
if __name__ == "__main__":
    (D / "stl").mkdir(exist_ok=True); pan = s.j.panel_de((-COL, COL))
    for k in sys.argv[1:] or T_:
        m, p = T_[k](); b = m.bounding_box()
        for n, q in (("pieza", m), ("papel", p), ("panel", pan)): s.cu.a_tri(q).export(D / f"stl/{k}_{n}.stl")
        print(f"{k}: {b[3]-b[0]:.0f} × {b[4]-b[1]:.0f} mm, asoma {b[5]:.0f} · {m.volume()/1000:.0f} cm³ · cuerpos {len(m.decompose())} · voladizo {volad(m):.0f} mm² · choque papel {(m^p).volume():.0f}", flush=True)
