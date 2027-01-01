"""Andén v2.1: estación de mesa para AeroPress (Original y Clear) y sus accesorios. Producto Dripcoffee, compatible, no oficial.

4 piezas sin tornillos ni pegamento:
  cuerpo   cubierta + faldón de listones. Se imprime BOCA ABAJO: la cubierta vista sale con la textura de la cama.
           Dos aros iguales al frente (cámara y émbolo), detrás ranura de tapa, vaso de filtros y guía del agitador.
  bandeja  recoge el agua de todo; sale por delante y su frente continúa los listones.
  vaso     filtros de papel, avellanado al ras de la cubierta; se levanta para rellenar.
  tapa     cubre los filtros y lleva el aro donde descansa la cuchara.

Medidas publicadas (sin calibrar con piezas reales; fuentes en FICHA.md):
  cámara 121 de alto, hexágono 107 entre vértices, entra en bocas desde 70; émbolo 134 de alto, Ø83,3
  tapa 75 x 15-18; tapa Flow Control 76,2 x 25,4; Prismo 70 x 25; cuchara Ø45 x 43; filtro Ø64-65; agitador 78-80 x 116-165 x 5
Palabras guía grabadas donde cada pieza las tapa al apoyarse. Ahorros solo en lo que no se ve: ver FICHA.md.
Ejes de uso: x = ancho, y = fondo (0 = frente), z = arriba.   python3 anden.py (incluye la auditoría de uso)
"""
import tempfile
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.affinity import translate
from shapely.geometry import LineString, Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import polygonize, unary_union

W, F, H = 244.0, 148.0, 57.0       # ancho, fondo, alto
R = 36.0                           # esquinas
CUB, PARED = 3.6, 1.26             # cubierta; faldón = 3 pasadas de 0,42, con costillas y dobladillo ocultos: cede menos que 1,68 liso (cálculo de placa)
DOB = 2.52                         # dobladillo del borde inferior, 6 pasadas justas (sin relleno): lo que se ve al darle la vuelta es una pared de 2,5 mm
PI, PV = 1.68, 1.26                # paredes con letras (aros, ranuras); paredes de vaso, guía y bandeja
PASO, REL = 7.0, 1.1               # listones: paso y relieve
EJE = W / 2; XA, YA = 63.5, 52.0   # los dos aros, simétricos: cámara a la izquierda, émbolo a la derecha
CAM, EMB = (EJE - XA, YA), (EJE + XA, YA)
AROS = {"CÁMARA": (CAM, 39.5, 5.5), "ÉMBOLO": (EMB, 35.0, 8.5)}   # centro, radio libre y embocadura a 45° que lleva el nombre. Cámara: pasan tapas de Ø76; émbolo: el borde Ø83 apoya en el cono y se centra
D_ARO = 2 * AROS["CÁMARA"][1]
ATRIL = 5.6                        # cara a 45° detrás de cada ranura, con el nombre: la pieza puesta la tapa
VASO = (EJE, 107.0); D_VASO, ALTO_VASO = 67.0, 46.0
AGIT_X, AGIT_Y, AGIT = EJE + 72, 121.0, (60.0, 14.0, 8.0, 43.0)   # guía en V: ancho arriba, ancho abajo, grosor, profundidad
TAPA_X, TAPA_Y, TAPAF = EJE - 72, 121.0, (60.0, 27.4, 18.0)       # ranura: largo (< Ø), grosor (admite 25,4), profundidad
BX = (16.2, W - 16.2); BH, BL = 13.0, 9.0   # bandeja: tramo en x; alto del frente y de los lados (pasa bajo el vaso)
BF = 1.28                          # fondo de la bandeja, macizo (10 capas), con canales que lo refuerzan
TIR = (62.0, 15.5, 5.8)            # tirador: ancho, alto total, desde z (mitad en la bandeja, mitad en el cuerpo)
HOLG = 0.5
COST = [(32, 0), (55, 0), (99, 0), (145, 0), (189, 0), (212, 0), (28, F), (66, F), (178, F), (216, F), (0, 44), (0, 74), (0, 102), (W, 44), (W, 74), (W, 102)]   # costillas ocultas (se ajustan al valle más cercano)
PIES = [(10.8, 25.0), (W - 10.8, 25.0), (10.8, F - 25.0), (W - 10.8, F - 25.0)]; R_PIE = 4.3   # topes de silicona Ø8


def cs(p):
    g = [p] if p.geom_type == "Polygon" else [q for q in p.geoms if q.geom_type == "Polygon"]
    return m3.CrossSection([np.array(r.coords)[:-1] for q in map(orient, g) for r in (q.exterior, *q.interiors)])


def prisma(p, z0, z1): return m3.Manifold.extrude(cs(p), z1 - z0).translate((0, 0, z0))


def cono(c, r0, r1, z0, z1, q=160): return m3.Manifold.cylinder(z1 - z0, r0, r1, q).translate((*c, z0))


def suma(ms): return m3.Manifold.batch_boolean(ms, m3.OpType.Add)


def malla(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def base(): return box(0, 0, W, F).buffer(-R).buffer(R, quad_segs=64).simplify(0.005)


def listones(rel=REL, mete=0.0, crudo=False):
    """Contorno exterior: listones convexos repartidos por igual en todo el perímetro. mete: cuánto se desplaza hacia dentro."""
    e = orient(base()).exterior; n = round(e.length / PASO); L = e.length; k = 10
    s = (np.arange(n * k) / (n * k)) * L
    p = np.array([e.interpolate(t).coords[0] for t in s])
    q = np.array([e.interpolate((t + .05) % L).coords[0] for t in s]) - np.array([e.interpolate((t - .05) % L).coords[0] for t in s])
    q /= np.linalg.norm(q, axis=1)[:, None]; nrm = np.c_[q[:, 1], -q[:, 0]]
    fondo = rel * (1 - np.abs(np.sin(np.pi * np.arange(n * k) / k)) ** .8)
    p = p - nrm * (fondo[:, None] + mete)
    return p if crudo else Polygon(p)


def loft(a, b, z0, z1):
    """Sólido entre dos contornos con los mismos puntos (rampas a 45° reales)."""
    n = len(a); i = np.arange(n); j = (i + 1) % n
    V = np.r_[np.c_[a, np.full(n, z0)], np.c_[b, np.full(n, z1)]]
    T = [np.c_[i, j, j + n], np.c_[i, j + n, i + n]]
    for q, d, inv in ((a, 0, True), (b, n, False)):
        t = m3.triangulate([q]); t = np.asarray(t) + d; T.append(t[:, ::-1] if inv else t)
    m = m3.Manifold(m3.Mesh(V.astype(np.float32), np.vstack(T).astype(np.uint32)))
    assert m.volume() > 0, m.status(); return m


def bisel(z0, z1, mete): return loft(listones(crudo=True), listones(mete=mete, crudo=True), z0, z1)   # canto de la cubierta


def valles():
    """Fondos de los listones: (punto, normal hacia dentro). Ahí van las costillas, donde su marca no se vería."""
    a, b = listones(crudo=True)[::10], listones(mete=1.0, crudo=True)[::10]; return a, b - a


_TT = {}
def glifo(ch, cap):
    """Contorno de una letra en Montserrat ExtraBold, con altura de mayúscula 'cap', y su avance."""
    if not _TT:
        from fontTools.ttLib import TTFont; from fontTools.varLib import instancer
        f = instancer.instantiateVariableFont(TTFont(Path(__file__).resolve().parents[1] / "marca/fuentes/Montserrat[wght].ttf"), {"wght": 800})
        t = tempfile.NamedTemporaryFile(suffix=".ttf", delete=False); f.save(t.name)
        from matplotlib.font_manager import FontProperties; _TT.update(fp=FontProperties(fname=t.name), f=f)
    from matplotlib.textpath import TextPath
    f = _TT["f"]; e = cap / (f["OS/2"].sCapHeight / f["head"].unitsPerEm)
    an = [np.array(q)[:-1] for q in TextPath((0, 0), ch, size=e, prop=_TT["fp"]).to_polygons() if len(q) > 3]
    def vueltas(p):                                            # regla de relleno «nonzero»: la fuente variable trae contornos solapados (P, R)
        n = 0
        for a in an:
            b = np.roll(a, -1, 0); iz = (b[:, 0] - a[:, 0]) * (p.y - a[:, 1]) - (p.x - a[:, 0]) * (b[:, 1] - a[:, 1])
            n += ((a[:, 1] <= p.y) & (b[:, 1] > p.y) & (iz > 0)).sum() - ((a[:, 1] > p.y) & (b[:, 1] <= p.y) & (iz < 0)).sum()
        return n
    caras = polygonize(unary_union([LineString(np.r_[a, a[:1]]) for a in an])); g = unary_union([c for c in caras if vueltas(c.representative_point())]).buffer(0)
    return g, f["hmtx"][f.getBestCmap()[ord(ch)]][0] / f["head"].unitsPerEm * e


def letras(txt, cap, aire=.14):
    """Lista de (letra centrada en su eje, posición del eje) con el texto centrado en 0."""
    x, out = 0.0, []
    for ch in txt: g, w = glifo(ch, cap); out.append((translate(g, -w / 2), x + w / 2)); x += w + aire * cap
    c = (x - aire * cap) / 2; return [(g, u - c) for g, u in out]


def graba_45(txt, cap, c, r, z, hondo=.5):
    """Texto en una cara a 45° que mira arriba y al frente. Cono de centro c (r = radio en la línea de base, a la altura z) o, si r es None, plano que pasa por c."""
    ms, k = [], np.sqrt(.5)
    for g, u in letras(txt, cap):
        t = u / r if r else 0.0; a, b = np.sin(t), np.cos(t); o = (c[0] + a * r, c[1] + b * r) if r else (c[0] + u, c[1])
        M = np.array([[b, a * k, a * k, o[0]], [-a, b * k, b * k, o[1]], [0, k, -k, z]]); M[:, 3] -= M[:, 2]
        ms.append(m3.Manifold.extrude(cs(g), hondo + 1).transform(M))
    return suma(ms)


def atril(x, y, w, z0=0.0):
    """Prisma triangular: cara a 45° desde la pared (y, H - ATRIL) hasta la cubierta. z0 > 0: el respaldo, z0 más grueso."""
    e = z0 * np.sqrt(2); f = 0 if z0 else 2.5; p = Polygon([(y - f, H - ATRIL - e - f), (y + ATRIL + e + .3, H + .3), (y - f, H + .3)])
    return m3.Manifold.extrude(cs(p), w).transform(np.array([[0, 0, 1, x - w / 2], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def graba_plano(txt, x, y, z, cap, hondo=.36):
    """Texto en una cara horizontal a la altura z, legible desde el frente; y = centro de las letras."""
    return prisma(unary_union([translate(g, x + u, y - cap / 2) for g, u in letras(txt, cap)]), z - hondo, z + 1)


def ranura(x, y, w, t): return box(x - w / 2, y - t / 2, x + w / 2, y + t / 2).buffer(-2).buffer(2, quad_segs=8)


def boca(x, y, w, t, c=1.3):
    """Canto a 45° en la entrada de una ranura."""
    g = ranura(x, y, w, t); return m3.Manifold.batch_hull([prisma(g, H - c - .001, H - c), prisma(g.buffer(c + .3, quad_segs=8), H + .3, H + .301)])


def tronco(x, y, w0, w1, t, z0, z1, mas=0.0):
    """Hueco que se estrecha hacia abajo: ancho w0 en z0 y w1 en z1, grosor t en y. 'mas' lo engrosa por igual (esquinas concéntricas: la pared sale de un trazo)."""
    f = lambda w: ranura(x, y, w, t).buffer(mas, quad_segs=8) if mas else ranura(x, y, w, t)
    return m3.Manifold.batch_hull([prisma(f(w0), z0, z0 + .01), prisma(f(w1), z1 - .01, z1)])


def tirador():
    """Óvalo en el frente, a caballo entre cuerpo y bandeja: entra la yema y tira de la bandeja por dentro."""
    w, h, z = TIR; g = box(EJE - w / 2, z, EJE + w / 2, z + h).buffer(-h / 2 + .05).buffer(h / 2 - .05, quad_segs=24)
    return m3.Manifold.extrude(cs(g), 11).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -4], [0, 1, 0, 0]], float))


def dobladillo(z, alto):
    """Refuerzo interior de grosor constante DOB (6 pasadas que siguen los listones), que se afina a 45° hasta el faldón."""
    ext = listones(); c = orient(ext.buffer(-DOB, quad_segs=8).simplify(.01).segmentize(.6), 1.0); a = np.array(c.exterior.coords)[:-1]
    t = np.roll(a, -1, 0) - np.roll(a, 1, 0); n = np.c_[t[:, 1], -t[:, 0]] / np.hypot(*t.T)[:, None]; k = DOB - PARED + .1
    return prisma(ext, z, z + alto + k) - prisma(c, z - 1, z + alto) - loft(a, a + n * k, z + alto, z + alto + k + .001)


def cuerpo():
    ext = listones(); dentro = ext.buffer(-PARED, quad_segs=8); vive = prisma(ext.buffer(-.3), 0, H)
    q = prisma(ext, 0, H - 1.2) + bisel(H - 1.2, H, 1.2) - prisma(dentro, -1, H - CUB)
    p = PI; a0, a1, at, ah = AGIT; tl, tt, th = TAPAF; rv = D_VASO / 2 + PV + HOLG; g = PARED
    mas = [dobladillo(0, 2.4), dobladillo(BH + .6, 2.0) ^ prisma(box(12, -9, W - 12, 30), 0, H)]   # borde inferior y dintel de la bandeja
    mas += [tronco(AGIT_X, AGIT_Y, a1, a0, at, H - ah, H, PV) ^ prisma(ext, 0, H - 1), atril(AGIT_X, AGIT_Y + at / 2, a0 - 1.4 + 2 * p, p) ^ prisma(ext, 0, H - 1), atril(TAPA_X, TAPA_Y + tt / 2, tl + 2 * p, p) ^ prisma(ext, 0, H - 1),
            prisma(ranura(TAPA_X, TAPA_Y, tl, tt).buffer(PV, quad_segs=8), H - th, H - 1)]
    for c, r, k in AROS.values(): mas += [cono(c, r + .5, r + p, H - k - 2.5, H - k - 2.5 + p - .5), cono(c, r + p, r + p, H - k - 2.5 + p - .5, H - k), cono(c, r + p, r + k + p, H - k, H), cono(c, r + k + p, r + k + p, H - 3, H - 1)]   # embocadura y labio con filo: la gota cae por dentro, sobre la bandeja
    v, nv = valles()                                           # costillas de 2 pasadas, de la cubierta hacia abajo
    for c in COST:
        k = np.argmin(np.hypot(*(v - c).T)); m = m3.Manifold.extrude(cs(Polygon([(.7, H - 1), (12, H - 1), (12, H - CUB), (.7, H - CUB - 36)])), .84).translate((0, 0, -.42))
        u = nv[k] / np.hypot(*nv[k]); mas.append(m.transform(np.array([[u[0], 0, -u[1], v[k][0]], [u[1], 0, u[0], v[k][1]], [0, 1, 0, 0]], float)))
    for x, y in PIES:                                          # apoyos para los topes, crecen a 45° desde el faldón
        d = 1 if x < EJE else -1; u = np.array([-d, 0.0])
        mas.append(m3.Manifold.batch_hull([cono((x, y), 5.4, 5.4, 0, 2.4, 48), cono((x + u[0] * 11, y + u[1] * 11), 1, 1, 23, 23.5, 24)]))
    q += suma(mas) ^ vive
    menos = [cono(c, r, r, -1, H + 1) + cono(c, r, r + k + .4, H - k, H + .4) for c, r, k in AROS.values()]
    menos += [cono(VASO, rv, rv, H - ALTO_VASO - 2, H + 1), cono(VASO, rv, rv + 3.0, H - 2.6, H + .4),
              tronco(AGIT_X, AGIT_Y, a1, a0, at, H - ah - .01, H + .01), boca(AGIT_X, AGIT_Y + (ATRIL - 1.3) / 2, a0 - 1.4, at + ATRIL - 1.3), boca(TAPA_X, TAPA_Y + (ATRIL - 1.3) / 2, tl, tt + ATRIL - 1.3),
              prisma(ranura(TAPA_X, TAPA_Y, tl, tt), 0, H + 1), prisma(box(BX[0], -5, BX[1], F / 2), -1, BH + .6), tirador()]
    menos += [cono(c, R_PIE, R_PIE, -1, 1.5, 48) for c in PIES]   # tope de 2 mm: levanta 0,5
    y0 = AGIT_Y + at / 2; recto = m3.Manifold.batch_hull([prisma(box(AGIT_X - w / 2, y0 - 3, AGIT_X + w / 2, y0), z, z + .01) for w, z in ((a1, H - ah), (a0, H - .01))])
    menos += [atril(AGIT_X, y0, a0 + 9) ^ prisma(ranura(AGIT_X, AGIT_Y + (ATRIL - 1.3) / 2, a0 - 1.4, at + ATRIL - 1.3), 0, H - 1.3) ^ (prisma(box(0, y0, W, F), 0, H) + recto), atril(TAPA_X, TAPA_Y + tt / 2, tl + 9) ^ prisma(ranura(TAPA_X, TAPA_Y + (ATRIL - 1.3) / 2, tl, tt + ATRIL - 1.3), 0, H - 1.3)]
    menos += [graba_45("CÁMARA", 4.6, CAM, AROS["CÁMARA"][1] + .8, H - AROS["CÁMARA"][2] + .8), graba_45("ÉMBOLO", 5.6, EMB, AROS["ÉMBOLO"][1] + .8, H - AROS["ÉMBOLO"][2] + .8),
              graba_45("TAPA", 5.4, (TAPA_X, TAPA_Y + tt / 2 + 1.0), None, H - ATRIL + 1.0), graba_45("PALETA", 5.0, (AGIT_X, AGIT_Y + at / 2 + 1.1), None, H - ATRIL + 1.1)]
    return q - suma(menos)


def planta_bandeja():
    """Contorno exterior e interior de la bandeja."""
    ext = listones(); atras = base().buffer(-DOB - REL - HOLG)
    t = unary_union([ext.intersection(box(-9, -9, 999, 30)), atras.intersection(box(-9, 29, 999, 999))]).intersection(box(BX[0] + HOLG, -9, BX[1] - HOLG, 999))
    t = max(getattr(t, "geoms", [t]), key=lambda g: g.area).buffer(-3).buffer(3, quad_segs=12)
    return t, t.buffer(-PV, quad_segs=8).intersection(ext.buffer(-PI, quad_segs=8))


def bandeja():
    t, hueco = planta_bandeja()
    q = prisma(t, 0, BH) - prisma(hueco, BF, BH + 1) - tirador()
    baja = Polygon([(8, BH + 1), (8, BH), (8 + BH - BL, BL), (F + 9, BL), (F + 9, BH + 1)])   # lados y fondo más bajos que el frente
    q -= m3.Manifold.extrude(cs(baja), W).transform(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]], float))
    for x, d in ((BX[0] + HOLG + PV, -1), (BX[1] - HOLG - PV, 1)):   # canto de los lados biselado hacia dentro: la gota resbala a la bandeja
        b = Polygon([(x - .2 * d, BL - .84 - .2), (x - .2 * d, BL + .1), (x + .94 * d, BL + .1)])
        q -= m3.Manifold.extrude(cs(b), 76).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 28], [0, 1, 0, 0]], float))
    can = unary_union([box(x - .63, 0, x + .63, F).buffer(0) for x in np.arange(EJE - 98, EJE + 99, 14)]).intersection(hueco.buffer(-5))
    return q + prisma(can, BF - .1, BF + 1.08)                 # canales de 14 mm (dos listones): refuerzan el fondo y reparten el agua


def vaso():
    r = D_VASO / 2; e = r + PV; z1 = H; z0 = H - ALTO_VASO
    q = cono(VASO, e, e, z0, z1) + cono(VASO, e, e + 2.6, z1 - 2.6, z1)
    q -= cono(VASO, r, r, z0 + 1.28, z1 + 1)
    q -= cono(VASO, r, r + 1.2, z1 - 2.6, z1 - 1.4) + cono(VASO, r + 1.2, r + 1.2, z1 - 1.4, z1 + 1)   # asiento a 45°, paralelo al borde exterior: pared 1,68 en toda la altura
    return q - cono(VASO, 11, 11, z0 - 1, z0 + 3) - graba_plano("FILTROS", VASO[0], VASO[1] - 20.5, z0 + 1.28, 6.4)   # orificio: empuja la pila desde abajo


def tapa():
    r = D_VASO / 2 + .9; z = H - 1.9
    q = cono(VASO, r - .2, r, z, z + .2) + cono(VASO, r, r, z + .2, H) + cono(VASO, 28.7, 28.2, z + .5, H + 6)
    return q - cono(VASO, 26.5, 26.5, H, H + 9) - graba_plano("CUCHARA", *VASO, H, 5.2, .48)


def piezas(): return {"cuerpo": cuerpo(), "bandeja": bandeja(), "vaso": vaso(), "tapa": tapa()}


def atrezo():
    """AeroPress y accesorios aproximados (medidas publicadas), en el orden de reposo normal."""
    (x, y), e = CAM, EMB
    hx = lambda r, h: m3.Manifold.cylinder(h, r, r, 6)
    cam = suma([hx(53.6, 3.2).translate((x, y, H + .05)), cono(CAM, 34.5, 34.5, H - 15, H + 1), cono(CAM, 34.5, 33.5, H + 1, H + 106), cono(CAM, 36.5, 36.5, H + 101, H + 106)]) - cono(CAM, 31, 31, H - 20, H + 120)
    ze = H - AROS["ÉMBOLO"][2] + 41.7 - AROS["ÉMBOLO"][1]          # el borde apoya donde el cono mide Ø83,3
    emb = suma([cono(e, 41.6, 41.6, ze, ze + 3.5), cono(e, 29, 29, ze, ze + 118)]) - cono(e, 26.5, 26.5, ze - 1, ze + 112)
    sello = cono(e, 29.5, 30.8, ze + 118, ze + 124) + cono(e, 30.8, 24, ze + 124, ze + 134)
    def disco(d, g):
        t = m3.Manifold.cylinder(g, d / 2, d / 2, 120) - m3.Manifold.cylinder(g, d / 2 - 3.5, d / 2 - 3.5, 120).translate((0, 0, 2.5))
        hoy = [m3.Manifold.cylinder(5, 1.6, 1.6, 16).translate((q * np.cos(k * 2 * np.pi / n), q * np.sin(k * 2 * np.pi / n), -1)) for q, n in ((8, 6), (16, 12), (24, 18)) for k in range(n)]
        return (t - suma(hoy)).rotate((90, 0, 0)).translate((TAPA_X, TAPA_Y + g / 2, H + np.sqrt((d / 2)**2 - (TAPAF[0] / 2)**2) + .1))
    zf = H - AGIT[3] + 16.2                                      # agitador: pala de 30, se asienta en la V
    ag = m3.Manifold.cube((30, 5, 112)).translate((AGIT_X - 15, AGIT_Y - 2.5, zf)) + m3.Manifold.cube((79, 5, 14)).translate((AGIT_X - 39.5, AGIT_Y - 2.5, zf + 108))
    cu = m3.Manifold.cylinder(43, 20, 22.5, 120) - m3.Manifold.cylinder(43, 18.4, 20.9, 120).translate((0, 0, 1.8))
    mg = prisma(box(20, -7, 72, 7).buffer(-4).buffer(4), 0, 2.4) - prisma(Point(64, 0).buffer(3), -1, 4)
    cu += mg.rotate((0, -12, 0)).translate((1.5, 0, 35)) - m3.Manifold.cylinder(60, 20, 20, 60)
    cu = cu.rotate((0, 0, -90)).translate((*VASO, H + .1))
    fi = cono(VASO, 32.5, 32.5, H - ALTO_VASO + 1.7, H - 2.2)
    return {"camara": cam, "embolo": emb, "sello": sello, "portafiltro": disco(75, 18), "agitador": ag, "cuchara": cu, "filtros": fi}


def auditoria(ps, at):
    """Cada caso de uso como sólido real contra el producto: qué entra, qué no y cuánto espacio queda para la mano."""
    todo = suma(list(ps.values())); ok = lambda m: (m ^ todo).volume() < .05
    def fila(n, v, extra=""): print(f"  {'SÍ' if v else 'NO':3} {n}{'  · ' + extra if extra else ''}")
    hx = lambda c, a: m3.Manifold.cylinder(4, 53.6, 53.6, 6).rotate((0, 0, a)).translate((*c, H + .05))
    fuera = lambda ms, c: cono(c, ms[0], ms[0], H - ms[1], H)
    fila("cámara sola, hexágono girado en cualquier posición", all(ok(hx(CAM, a)) for a in range(0, 60, 5)) and ok(fuera((35, 15), CAM)))
    fila("AeroPress armada, émbolo pasado hasta abajo", ok(fuera((35, 40), CAM)), "baja hasta 40 mm; libre hasta %.0f" % (H - 2.0))
    for n, d, g in (("tapa normal 75 x 18", 75, 18), ("tapa Flow Control 76,2 x 25,4", 76.2, 25.4), ("Prismo 70 x 25", 70, 25)):
        fila(f"{n}: puesta en la cámara", ok(fuera((d / 2, 12 + g), CAM)), f"juego {D_ARO - d:.1f} mm")
        fila(f"{n}: de pie en la ranura", ok(m3.Manifold.cylinder(g, d / 2, d / 2, 160).rotate((90, 0, 0)).translate((TAPA_X, TAPA_Y + g / 2, H + np.sqrt((d / 2)**2 - 900) + .1))))
    fila("émbolo de pie, borde Ø83,3", ok(at["embolo"] + at["sello"]))
    for L, a in ((78, 30), (80, 30), (80, 45)): z = H - AGIT[3] + (a - 14) / 46 * 43 + .8; fila(f"agitador, pala de {a}", ok(m3.Manifold.cube((a, 5, 90)).translate((AGIT_X - a / 2, AGIT_Y - 2.5, z))), f"mete {H - z:.0f} mm")
    util = ALTO_VASO - 1.28 - 1.9; fila("filtros Ø65 bajo la tapa", ok(at["filtros"]), f"{util:.1f} mm de pila; la caja de 350 mide 43 por fuera")
    d2 = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
    print("  espacio para la mano: cámara-émbolo %.0f mm · cuchara-cámara %.0f · cuchara-émbolo %.0f · tapa-cámara %.0f · tirador %.1f de alto" % (
        d2(CAM, EMB) - 36.5 - 30.8, d2(VASO, CAM) - 22.5 - 36.5, d2(VASO, EMB) - 22.5 - 30.8, TAPA_Y - 12.7 - CAM[1] - 36.5, TIR[1]))
    V = [malla(m) for m in ps.values()]; c = sum(t.center_mass * t.volume for t in V) / sum(t.volume for t in V); m = sum(t.volume for t in V) * 1.18e-3
    hueco = planta_bandeja()[1].buffer(.84); bordes = {"cámara": Point(CAM).buffer(AROS["CÁMARA"][1]), "émbolo": Point(EMB).buffer(AROS["ÉMBOLO"][1]), "tapa": ranura(TAPA_X, TAPA_Y, *TAPAF[:2]), "paleta": ranura(AGIT_X, AGIT_Y, AGIT[1], AGIT[2])}
    for n, g in bordes.items(): fila(f"gotea dentro de la bandeja: {n}", hueco.contains(g), f"margen {g.distance(hueco.exterior):.1f} mm")
    px, py = zip(*PIES)
    for n, cargas in (("armada a la izquierda", [(170, *CAM)]), ("todo puesto", [(95, *CAM), (80, *EMB), (45, *VASO)])):
        M = m + sum(q[0] for q in cargas); g = (m * c[:2] + sum(q[0] * np.array(q[1:]) for q in cargas)) / M
        k = min(g[1] - min(py), max(py) - g[1], g[0] - 15, W - 15 - g[0]); print(f"  vuelco, {n}: aguanta {M * 9.81e-3 * k / 150:.1f} N a 150 mm de alto (antes desliza a ~{.3 * M * 9.81e-3:.1f} N)")


def impresion(ps):
    """Orientación de impresión: el cuerpo boca abajo, lo demás tal cual."""
    out = {}
    for n, m in ps.items():                                    # la bandeja girada 90° para caber junto al vaso
        t = malla(m.rotate((180, 0, 0)) if n == "cuerpo" else m.rotate((0, 0, 90)) if n == "bandeja" else m); b = t.bounds
        t.apply_translation((-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2])); out[n] = t
    return out


def comprobar(ps, at):
    ns = list(ps); peor = 0
    for i, a in enumerate(ns):
        for b in ns[i + 1:]: v = (ps[a] ^ ps[b]).volume(); peor = max(peor, v); v > .01 and print("  CHOQUE", a, b, round(v, 2))
    for k, m in at.items():
        for n in ns: v = (m ^ ps[n]).volume(); peor = max(peor, v); v > .01 and print("  CHOQUE", k, n, round(v, 2))
    ks = list(at)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]: v = (at[a] ^ at[b]).volume(); v > .01 and print("  CHOQUE", a, b, round(v, 2))
    for d in range(0, 151, 6):                                 # la bandeja sale recta por delante
        v = (ps["bandeja"].translate((0, -d, 0)) ^ ps["cuerpo"]).volume(); peor = max(peor, v); assert v < .01, (d, v)
    print(f"choque máximo {peor:.2f} mm³; la bandeja sale libre")


if __name__ == "__main__":
    ps = piezas(); at = atrezo(); comprobar(ps, at); auditoria(ps, at); d = Path(__file__).parent / "stl"
    im = impresion(ps)
    # prueba previa: aros y ranuras a tamaño real (1,16 mm) y dos esquinas iguales con listones, letras y costillas: una a capa 0,12 y otra a 0,16 (la del agujero)
    b = ps["cuerpo"]; bocas = [Point(c).buffer(r + k + 5) for c, r, k in AROS.values()] + [Point(VASO).buffer(D_VASO / 2 + PV + HOLG + 7)]
    bocas += [box(TAPA_X - 35, TAPA_Y - 19, TAPA_X + 35, TAPA_Y + 24), box(AGIT_X - 35, AGIT_Y - 9, AGIT_X + 35, AGIT_Y + 14)]
    e = b ^ prisma(box(EJE + 36, 101, W + 9, F + 9), H - 14, H + 1)
    im |= impresion({"ajuste": (b ^ prisma(unary_union(bocas).intersection(listones()), H - 1.16, H + 1)).rotate((180, 0, 0)),
                     "esquina12": e.rotate((180, 0, 0)), "esquina16": (e - cono((EJE + 44, 109), 3, 3, 0, H + 1)).rotate((180, 0, 0))})
    for n, t in im.items():
        t.export(d / f"anden_{n}.stl"); print(f"{n:8} {t.extents.round(1)} {t.volume/1000:.1f} cm³ estanca={t.is_watertight}")
