"""Mástil: soporte de dripper para la TIMEMORE Basic 3, con la función y la silueta de la Black Mirror Duo (ver FICHA.md).

Núcleo      silla (abraza la balanza) · tramo ×2 (mástil Ø20) · remate · aro (cono del Vector sin base, y cualquier dripper con o sin base) · perilla
Accesorios  pie (apoya en la mesa: la balanza lee solo la taza) · reductor (bases pequeñas) · bandeja · peine · cuna (Meseta)

Norma del sistema (para todo accesorio nuevo): mástil Ø20 con ranuras en V cada 10 mm · manguito Ø20,4 · perilla Ø10 paso 2 cuya punta cónica
entra en la ranura · asiento cónico Ø84 → Ø75 y cara plana Ø110 en el aro · rosca Ø12 paso 2 en los extremos del mástil.
Ejes en uso: eje del mástil en x 0, y 0; frente = −Y; cara superior de la balanza en z 0, mesa en z −20. Uso: python3 mastil.py
→ stl/<pieza>.stl (orientación de impresión) y stl/uso/*.stl (montado y atrezo).
"""
import sys
from pathlib import Path
import numpy as np, trimesh, manifold3d
from manifold3d import Manifold, Mesh, OpType
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "orbita")); from orbita import rosca, PROF
D = Path(__file__).parent; Q = 48
# ---------- objetos reales ----------
BX, BY, BZ = 120.0, 140.0, 20.0             # Basic 3 (ficha oficial)
SW = (52.0, 70.0); USB = (89.0, 114.0)      # interruptor (lado derecho) y tapa USB-C (izquierdo), mm desde atrás: medidos en las fotos oficiales
RV, HV = 53.5, 76.0                         # dripper Vector: base Ø107, alto 76 (ficha oficial)
# ---------- sistema ----------
RM, LT, PI, PG = 10.0, 80.0, 10.0, 1.4      # mástil: radio, largo del tramo, paso y profundidad de las ranuras
RR, LR, HOLG = 6.0, 10.0, 0.25              # rosca de los extremos
RK, HB = 5.0, 0.2                           # rosca de la perilla; holgura radial manguito/mástil
T, YB, C = 5.0, -13.6, 0.4                  # grosor sobre la balanza, canto trasero de la balanza, holgura alrededor
BR = 78.0                                   # eje del mástil → centro del dripper
HM, ZK, RE, SB = 30.0, 15.0, 13.8, 22.0     # manguito: alto, altura de la perilla, radio exterior, cara trasera

def une(l): return Manifold.batch_boolean(list(l), OpType.Add)
def cil(r, z0, z1, r2=None, n=128): return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate([0, 0, z0])
def tri(m): g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
def circ(x, y, r): return Point(x, y).buffer(r, quad_segs=Q)
def suave(p, conv=0, conc=0):               # radio mínimo de esquinas salientes (conv) y entrantes (conc) de una planta
    if conc: p = p.buffer(conc, quad_segs=Q).buffer(-conc, quad_segs=Q)
    if conv: p = p.buffer(-conv, quad_segs=Q).buffer(conv, quad_segs=Q)
    return p
def perfilado(p, niveles):
    """Sólido de planta p con biseles reales: niveles = [(z, cuánto se mete el contorno), ...]. Cada vértice se mueve por su bisectriz."""
    p = orient(p.simplify(.004)); R = []
    for r in [p.exterior, *p.interiors]:
        a = np.asarray(r.coords)[:-1]; a = a[np.hypot(*(a - np.roll(a, 1, 0)).T) > 1e-3]; R.append(a)
    dentro = []
    for a in R:
        u = a - np.roll(a, 1, 0); v = np.roll(a, -1, 0) - a; u /= np.hypot(*u.T)[:, None]; v /= np.hypot(*v.T)[:, None]
        n = np.c_[-u[:, 1], u[:, 0]] + np.c_[-v[:, 1], v[:, 0]]; dentro.append(2 * n / (n * n).sum(1)[:, None])
    A, N = np.concatenate(R), np.concatenate(dentro); m = len(A); cap = np.asarray(manifold3d.triangulate([a.astype(float) for a in R]))
    V = np.concatenate([np.c_[A + N * d, np.full(m, z)] for z, d in niveles]); F = [cap[:, ::-1], cap + m * (len(niveles) - 1)]; i0 = 0
    for a in R:
        i = np.arange(len(a)) + i0; j = np.roll(i, -1); i0 += len(a)
        for k in range(len(niveles) - 1): F += [np.c_[i, j, j + m] + k * m, np.c_[i, j + m, i + m] + k * m]
    s = Manifold(Mesh(V.astype(np.float32), np.concatenate(F).astype(np.uint32))); assert s.status() == manifold3d.Error.NoError and s.volume() > 0, s.status(); return s
def bloque(p, z0, z1, arriba=.8, abajo=0.0):
    return perfilado(p, ([(z0, abajo), (z0 + abajo, 0)] if abajo else [(z0, 0)]) + ([(z1 - arriba, 0), (z1, arriba)] if arriba else [(z1, 0)]))
def rev(pts, n=128): return Manifold.revolve(manifold3d.CrossSection([np.asarray(orient(Polygon(pts)).exterior.coords)[:-1]]), n)
def macho(r, L, z): return rosca(r, L + .5, z0=z - .5)                                                  # espiga hacia +z desde la junta z
def hembra(r, L, pasa=0.0):                                                                          # hueco hacia +z desde la junta z 0; pasa = largo del agujero pasante
    i, e = r - PROF + HOLG, r + HOLG; m = rosca(r, L + 2, holgura=HOLG, z0=-.5) + cil(e + .6, -1, 0) + cil(e + .6, 0, 1.4, e - .8)
    return m + (cil(i, L, pasa) if pasa else cil(i, L - 1, L + 1.5) + cil(i, L + 1.49, L + 1.49 + i - .6, .6))

# ---------- mástil ----------
def tramo():
    """Impresión: la junta hembra abajo (en uso queda arriba) y la espiga arriba."""
    p = [(0, 0), (RM - .5, 0), (RM, .5)]
    for k in range(int(LT / PI)):
        z = PI * (k + .5); p += [(RM, z - .3 - PG), (RM - PG, z - .3), (RM - PG, z + .3), (RM, z + .3 + PG)]
    return rev(p + [(RM, LT - .5), (RM - .5, LT), (0, LT)]) + macho(RR, LR, LT) - hembra(RR, LR)
def remate(): return rev([(0, 0), (RM - 1.6, 0), (RM, 1.6), (RM, 5.5), (RM - .5, 6), (0, 6)]) + macho(RR, LR, 6)
def perilla():
    """Cabeza abajo; 21 lóbulos, como las aletas de la Meseta. La punta cónica de 45° asienta en los dos flancos de la ranura."""
    a = np.linspace(0, 2 * np.pi, 630, endpoint=False); r = 12.8 + .45 * np.cos(21 * a); cab = bloque(Polygon(np.c_[r * np.cos(a), r * np.sin(a)]), 0, 9, .8, .8)
    L = SB - 9.1 + 1.5; c = RK - PROF; con = c - .8
    return cab + cil(c, 8, 9 + L - con) + cil(c, 9 + L - con, 9 + L, .8) + macho(RK, L - con - .4, 9)
def manguito(h=HM, zk=ZK):
    """Cuerpo y huecos del collar que corre por el mástil; se imprime con el eje vertical. Devuelve (sólido, resta, planta)."""
    pl = suave(unary_union([circ(0, 0, RE), Polygon([(-RE, 0), (RE, 0), (8.8, SB), (-8.8, SB)])]), conv=3)
    s = bloque(pl, 0, h, .8, .4); b = RM + HB
    q = rev([(0, -1), (b + .6, -1), (b + .6, 0), (b, .6), (b, h - .6), (b + .6, h), (b + .6, h + 1), (0, h + 1)])
    e = RK + HOLG; got = Polygon([(e * np.cos(t), e * np.sin(t)) for t in np.radians(np.linspace(45, 135, 9))] + [(0, e * 2 ** .5)])      # arriba, gota a 45°: sin techo en voladizo
    t = hembra(RK, 12, SB - 5) + bloque(got, -1, SB - 5, 0)                                          # eje de la perilla: entra desde +Y hacia el mástil
    return s, q + t.rotate([90, 0, 0]).translate([0, SB, zk]), pl

# ---------- base sobre la balanza ----------
FR = 100.0                                  # largo de los brazos desde atrás
def silla():
    SK, LB, ZS = 1.65, 10.0, -14.0; xo = BX / 2 + C + SK; yt = YB + C                               # faldón, apoyo sobre el borde, fondo del faldón
    fuera = unary_union([box(-xo, YB - FR, xo, yt + 12), circ(0, 0, 15.5)]); fuera = suave(suave(fuera, conc=45), conv=4)
    xi = BX / 2 - LB; ven = suave(unary_union([box(-xi, YB - FR - 200, xi, YB - 11)]), conv=46)
    top = suave(fuera.difference(ven), conv=3.2)
    m = bloque(top, 0, T, .8)
    def falda(x0, x1, y0): return box(x0, YB - y0, x1, yt + 4)
    faldas = [falda(-xo, -BX / 2 - C, USB[0] - 6), falda(BX / 2 + C, xo, SW[0] - 8), fuera.intersection(box(-99, yt, 99, 99))]
    f = suave(unary_union(faldas).buffer(0), conc=.0)
    m += bloque(f, ZS, T - 1, 0, .5)
    return m - hembra(RR, LR, 30).rotate([180, 0, 0]).translate([0, 0, T])
# ---------- base sobre la mesa ----------
def pie():
    G, A, zt = 3.0, 12.0, -BZ; xi = BX / 2 + G; xo = xi + A; yi = YB + G; L = 126.0
    b = unary_union([box(-xo, YB - L, xo, yi + 13), box(-92, yi - 24, 92, yi + 13), circ(0, 0, 22)]); b = suave(suave(b, conc=40), conv=6.9); b = suave(b.difference(box(-xi, -400, xi, yi)), conv=2)      # talones de 92: aguantan el aro girado 90°
    m = bloque(b, zt, zt + 6.4, .8, .4)
    rampa = Manifold.extrude(manifold3d.CrossSection([np.array([(YB - 60, zt), (99, zt), (99, zt + 11), (YB - 24, zt + 11), (YB - 60, zt + 5.7)], float)]), 240).rotate([90, 0, 90]).translate([-120, 0, 0])
    m += bloque(b, zt, zt + 11, .8, .4) ^ rampa
    m += rev([(0, zt), (21, zt), (21, zt + 12), (RM + 1.2, T - 1), (RM + .2, T), (0, T)]) ^ Manifold.cube([99, 99, 99]).translate([-49, yi, zt])
    return m - hembra(RR, LR, 40).rotate([180, 0, 0]).translate([0, 0, T])
# ---------- accesorios de collar ----------
def brazo(forma, h, hm=HM, zk=ZK, cuello=26, abajo=1.2, arriba=.7):
    s, q, pl = manguito(hm, zk); p = suave(unary_union([forma, pl]), conc=cuello)
    cart = cil(RE + 4, h - .01, h + 4, RE) ^ bloque(p.buffer(-arriba), h - .1, h + 5, 0)             # cartela de 45°, solo donde hay placa debajo
    return bloque(p, 0, h, arriba, abajo) + s + cart, q
PL, RA = 5.6, 55.0                          # aro: grosor y radio exterior
RW, KW = 50.0, .22                         # nervio en cuña: dónde empieza y pendiente
ASI = [(0, 42.0), (1.6, 40.4), (4.0, 39.0), (PL, 38.3)]      # asiento (hondo bajo la cara de arriba, radio): facetas a 45°, 30° y 23°. Convexo: cualquier cono apoya en redondo
def aro():
    """Marco de impresión: la cara de arriba en la cama (z 0), el manguito hacia +z. En uso se da la vuelta: aro_uso()."""
    c = unary_union([circ(0, -BR, RA), circ(0, 0, RE)]).convex_hull; m, q = brazo(c, PL, abajo=1.0)      # planta en gota: los lados quedan unidos al manguito
    z = suave(c.difference(circ(0, -BR, RW)), conv=1.3); k = KW; cu = bloque(z, -60, 0, .7).transform(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, k, 1, PL + k * 60]], float))      # nervio en cuña, por debajo: arriba no estorba nada
    m += cu ^ bloque(c, 0, HM, 0, 1.0)
    return m - rev([(0, -1), (ASI[0][1] + 1, -1)] + [(b, a) for a, b in ASI[:-1]] + [(ASI[-1][1], PL - .01), (ASI[-1][1], PL - .6), (ASI[-1][1] + .7, PL + .1), (ASI[-1][1] + .7, 90), (0, 90)][1:]).translate([0, -BR, 0]) - q
FA = 265.0                                  # fase de la rosca de la perilla en el aro dado la vuelta
def aro_uso(): return aro().rotate([0, 180, 0]).translate([0, 0, HM])
def reductor():
    """Anillo que cae en el asiento y deja el hueco en Ø56, para bases de menos de Ø86. Se imprime con la cara de arriba en la cama."""
    return rev([(28.8, 0), (45.4, 0), (46, .6), (46, 3), (40.7, 3), (40.1, 3.6), (38.3, 6.7), (35.4, 6.7), (35.4, 3), (28, 3), (28, .8)])
def apoyo_cono(perfil):
    """Alto de la cara de arriba del aro sobre el pie de un cono de revolución apoyado en el asiento; perfil = [(z, radio), ...] creciente."""
    z, r = np.array(perfil, float).T; p = [(np.interp(t, *np.array(ASI).T), t) for t in np.linspace(0, PL, 200)]; return min(np.interp(b, r, z) + t for b, t in p if r[0] < b < r[-1])
def bandeja():
    c = circ(0, -56, 38); m, q = brazo(c, 9, 26, 12, 18); return m - rev([(0, 2), (33.4, 2), (35.8, 4.4), (35.8, 8.3), (36.6, 9.1), (0, 9.1)]).translate([0, -56, 0]) - q
def peine():
    p = suave(box(-44, -46, 44, -24), conv=7); p = unary_union([p, box(-9, -30, 9, 0)])
    m, q = brazo(p, 5, 26, 12, 12)
    for x, w in ((-29, 13), (0, 7), (29, 9.5)): q += bloque(unary_union([circ(x, -35, w / 2), Polygon([(x - w / 2, -35), (x + w / 2, -35), (x + w / 2, -41), (x + w / 2 + 4, -50), (x - w / 2 - 4, -50), (x - w / 2, -41)])]), -1, 6, 0)
    return m - q
def cuna():
    c = circ(0, -56, 35); m, q = brazo(c, 6, 26, 12, 18); return m - rev([(0, -1), (26.4, -1), (26.4, 0), (29.5, 6.1), (0, 6.1)]).translate([0, -56, 0]) - q

# ---------- atrezo ----------
def balanza():
    p = suave(box(-BX / 2, YB - BY, BX / 2, YB), conv=3); return bloque(p, 2.5 - BZ, 0, .4, .4) + bloque(p.buffer(-5), -BZ, 3 - BZ, 0) + Manifold.cube([1, 8, 3.5]).translate([BX / 2, YB - 66, -9])
def pantalla():
    q = []
    def seg(x, y, w, h): q.append(Manifold.cube([w, h, .25]).translate([x, y, 0]))
    def dig(x, y, s=1.0):
        for a, b, w, h in ((.9, 0, 2.6, .6), (.9, 3.9, 2.6, .6), (.9, 7.8, 2.6, .6), (0, .8, .6, 2.9), (3.8, .8, .6, 2.9), (0, 4.7, .6, 2.9), (3.8, 4.7, .6, 2.9)):
            if not (a == .9 and b == 3.9): seg(x + a * s, y + b * s, w * s, h * s)
    y = YB - 130
    for x in (-40, -33, -24, -17): dig(x, y)
    seg(-26.8, y + 2, .8, .8); seg(-26.8, y + 5.6, .8, .8)
    for x in (-2, 6): dig(x, y, .75)
    seg(3, y, .8, .8)
    for x in (29, 37): dig(x, y)
    seg(34.9, y, .8, .8); return une(q)
VEC = [(0, 16.5), (6, 16.5), (6.5, 19), (17, 21), (27, 25), (33.9, 30), (33.95, 34.1), (69.05, 49.5), (70.6, 50.2)]        # cono del Vector sin base, medido en fotos: nervios Ø68 → Ø100, unos 23,5° por lado
VEC2 = [(0, 16), (3, 16.1), (16.3, 19.5), (21.5, 22.3), (29.3, 26.6), (31.9, 29), (34.5, 34), (37.1, 35.8), (73.5, 51.3), (76, 52.7)]   # el mismo cono en la vista lateral oficial, escalada con el borde Ø107: límite ancho
def vector(z, base=False):                  # z = pie del cono (o de la base); alto total 76
    cono = rev([(0, 6), (19, 6), (21, 17), (25, 27), (30.5, 34), (48.5, 70.6), (0, 70.6)]); cos = []
    for k in range(18):
        g = Manifold.batch_hull([Manifold.cube([5, 1, .1], True).translate([0, 33.5, 34]), Manifold.cube([5, 6, .1], True).translate([0, 29, 34]), Manifold.cube([5, 1, .1], True).translate([0, 48.9, 69]), Manifold.cube([5, 1, .1], True).translate([0, 46, 69])]); cos.append(g.rotate([0, 0, 20 * k + 10]))
    c = cono + une(cos)
    if base: c += rev([(0, .6), (48, .6), (50, 0), (53.1, 0), (53.5, .6), (52.5, 4.6), (51.5, 5.2), (24, 5.6), (21.5, 9), (0, 9)]) + rev([(24, 2), (24, -7), (29, -7), (31, -5), (34, 1), (34, 2)])
    c = c - rev([(0, 8), (8, 8), (47.5, 76.1), (0, 76.1)]) - cil(10, -9, 9)
    metal = rev([(44.5, 69.5), (52.6, 70.6), (53.5, 72), (53.5, 75.3), (52.9, 76), (47.5, 76), (8.6, 9), (6.6, 9)]) + (rev([(6.6, 0), (16, 0), (16.5, .5), (16.5, 6.5), (6.6, 6.5)]) if not base else Manifold())
    for k in range(24): metal += Manifold.batch_hull([Manifold.cube([1.6, .5, .1], True).translate([0, 13, 18]), Manifold.cube([2.4, .5, .1], True).translate([0, 40, 65]), Manifold.cube([1, .5, .1], True).translate([0, 10.6, 18]), Manifold.cube([1.2, .5, .1], True).translate([0, 37.4, 65])]).rotate([0, 0, 15 * k])
    return [x.translate([0, -BR, z]) for x in (c, metal)]
def v60(z):                                 # dripper con base plana y asa (proporciones de un V60 02)
    from shapely.geometry import LineString
    t = np.linspace(0, 1, 40)[:, None]; p = [np.array(v, float) for v in ((40, 30), (100, 46), (96, 80), (58, 73))]
    asa = LineString((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1] + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3]).buffer(4)
    a = Manifold.extrude(manifold3d.CrossSection([np.asarray(orient(asa).exterior.coords)[:-1]]), 9).translate([0, 0, -4.5]).rotate([90, 0, 0])
    m = rev([(0, 0), (49, 0), (49, 3.5), (31, 5), (28, 9), (60, 80), (60, 84), (0, 84)]) + cil(26, -5, 1) + a - rev([(0, -6), (9, -6), (9, 3), (57.6, 84.2), (0, 84.2)]) - (cil(23.5, -6, 0) - cil(11, -6, 1)); return m.translate([0, -BR, z])
ORI = [(0, 12), (66, 51)]
def origami(z):                             # cono plisado sin base: 20 pliegues, boca Ø102, alto 66 (proporciones de un Origami S)
    a = np.linspace(0, 2 * np.pi, 400, endpoint=False); f = lambda r, d: np.c_[(r + d * np.cos(20 * a)) * np.cos(a), (r + d * np.cos(20 * a)) * np.sin(a)]
    def s(o):
        C = manifold3d.CrossSection([f(11.25 - o, .75)]); k = (47.81 - o) / (11.25 - o); return Manifold.extrude(C, 66, 0, 0, (k, k))
    return (s(0) - s(3).translate([0, 0, .01]) - cil(7, -1, 20)).translate([0, -BR, z])
def jarra():                                # proporciones medidas en la foto oficial con la base de 107: cuerpo Ø103, alto ~95
    f = [(0, 0), (38, 0), (46, 3), (51, 12), (51.3, 20), (49, 32), (37.5, 84), (38.5, 92), (39.5, 95), (37, 95), (35.2, 84), (46.5, 32), (48.8, 20), (48.5, 13), (44, 5.5), (37, 3), (0, 3)]
    from shapely.geometry import LineString
    asa = LineString([(36, 80), (70, 80), (74, 76), (80, 40), (77, 33), (47, 27)]).buffer(-0.0).buffer(4.2, quad_segs=12)
    h = Manifold.extrude(manifold3d.CrossSection([np.asarray(orient(asa).exterior.coords)[:-1]]), 8).translate([0, 0, -4]).rotate([90, 0, 0]).rotate([0, 0, -35])
    c = rev(f); return (c + (h - rev([(0, 0), (38, 0), (46, 3), (51, 12), (51.3, 20), (49, 32), (37.5, 84), (38.5, 95), (0, 95)]))).translate([0, -BR, .2]), rev([(0, 3.2), (37, 3.2), (43.8, 5.7), (48.2, 13), (48.4, 20), (46, 31), (43.6, 42), (0, 42)]).translate([0, -BR, .2])

# ---------- montaje ----------
def volteo(m, z): return m.rotate([180, 0, 0]).translate([0, 0, z])
def mastil(n=2): t = tramo(); return [volteo(t, T + LT * (k + 1)) for k in range(n)] + [volteo(remate(), T + LT * n + 6)]
FASE = 70.0                                 # giro con el que la rosca de la perilla casa en el montaje
def en_mastil(m, k, giro=0, con=True, zk=ZK, fase=FASE):  # k = n.º de ranura contando desde abajo; con = con su perilla
    z = T + PI * (k + .5) - zk; L = SB + 1.5; p = perilla().rotate([0, 0, fase]).rotate([90, 0, 0]).translate([0, SB + 1.5 + 9, zk]); o = [m] + ([p] if con else [])
    return [x.rotate([0, 0, giro]).translate([0, 0, z]) for x in o]
PIEZAS = dict(silla=lambda: silla().rotate([180, 0, 0]), tramo=tramo, remate=remate, perilla=perilla, aro=aro, pie=pie, reductor=reductor, bandeja=bandeja, peine=peine, cuna=cuna)
def piso(m): b = m.bounding_box(); return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
if __name__ == "__main__":
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    for n, f in PIEZAS.items():
        m = piso(f()); b = m.bounding_box(); tri(m).export(D / f"stl/{n}.stl"); print(f"{n:8s} {b[3]-b[0]:6.1f} × {b[4]-b[1]:6.1f} × {b[5]:5.1f} mm · {m.volume()/1000:5.1f} cm³ · cuerpos {len(m.decompose())} · apoyo {m.slice(.05).area():5.0f} mm²")
