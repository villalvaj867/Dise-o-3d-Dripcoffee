"""Cajonera impresa que tapa un cuadro del librero (420 x 410): 2 columnas x 3 filas, sin láminas ni cortes.

- cajon (x6): se imprime como sale en uso, en modo espiral (un trazo). Paredes acanaladas: rígidas con una sola pasada.
  El frente es más ancho que el cuerpo (tapa los costados) y arriba se abre a 43° como uñero para tirar.
- centro (x2): perfil en I hueco, parado, en espiral. Va entre las dos columnas; se apilan dos.
- riel (x4): escuadra para las paredes, atornillada o con cinta doble faz; ala arriba a 137,5 y 273 mm del piso.
Ejes del cajón: x ancho, y fondo (frente en 0, uñero hacia -y), z alto.
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HUECO_W, HUECO_H = 420.0, 410.0
FILAS, PASO = 3, 136.5
LINEA = 0.5                          # ancho de la pasada en espiral
CUERPO, FRENTE, FONDO, ALTO = 201.0, 207.5, 232.0, 131.5
OREJA = 2 * LINEA                    # el frente sobresale del cuerpo como doble pasada
UNA, UNA_W, UNA_H = 12.0, 100.0, 13.0  # uñero: cuánto sale, ancho y alto (43° de voladizo)
ALMA, ALA, ESP = 6.0, 14.0, 2 * LINEA
LARGO = 200.0                        # largo de centro y rieles
RIEL_T, RIEL_ALTO = 2.0, 18.0


def onda(s, largo, prof, paso):
    """Canal hacia adentro que empieza y termina en 0."""
    n = max(1, round(largo / paso))
    return prof * (1 - np.cos(2 * np.pi * n * s / largo)) / 2


def contorno():
    """Puntos (x, y) del contorno exterior y peso del uñero en cada uno (sentido antihorario visto de arriba)."""
    P, W = [], []
    def add(xs, ys, w=None):
        for i, (x, y) in enumerate(zip(xs, ys)):
            P.append((x, y)); W.append(0 if w is None else w[i])
    F, C = FRENTE / 2, CUERPO / 2
    # frente (de -F a F): orejas lisas, canales, y centro liso de 70 mm para pegar la etiqueta
    x = np.arange(-F, F + 1e-6, 1.0); y = np.zeros_like(x)
    for s in (-1, 1):
        m = (s * x > 35) & (s * x < 98); y[m] = onda(s * x[m] - 35, 63, 1.8, 21)
    a = np.clip((UNA_W / 2 - np.abs(x)) / 16, 0, 1); w = a * a * (3 - 2 * a)
    add(x, y, w)
    add([F, C + .6, C + .15, C], [OREJA, OREJA, OREJA + .15, OREJA + .6])
    s = np.arange(6, FONDO - 6, 1.5); L = FONDO - 12
    add(C - onda(s - 6, L, 3.0, 38), s)
    t = np.linspace(0, np.pi / 2, 9); r = 5
    add(C - r + r * np.cos(t), FONDO - r + r * np.sin(t))
    s = np.arange(-C + 6, C - 6, 1.5); L2 = CUERPO - 12
    add(-s, FONDO - onda(s + C - 6, L2, 3.0, 38))
    add(-C + r - r * np.sin(t), FONDO - r + r * np.cos(t))
    s = np.arange(6, FONDO - 6, 1.5)[::-1]
    add(-C + onda(s - 6, L, 3.0, 38), s)
    add([-C, -C - .15, -C - .6, -F], [OREJA + .6, OREJA + .15, OREJA, OREJA])
    return np.array(P), np.array(W)


def cajon():
    P, W = contorno(); n = len(P)
    zs = [0, ALTO - UNA_H, *np.linspace(ALTO - UNA_H, ALTO, 14)[1:]]
    an = [np.c_[P[:, 0], P[:, 1] - W * UNA * max(0, (z - (ALTO - UNA_H)) / UNA_H), np.full(n, z)] for z in zs]
    for a in (an[0], an[-1]): assert Polygon(a[:, :2]).is_valid
    V = np.vstack(an); T = []
    for k in range(len(zs) - 1):
        a = k * n + np.arange(n); b = k * n + (np.arange(n) + 1) % n
        T += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
    T.append(np.array(m3.triangulate([an[0][:, :2]]))[:, ::-1])
    T.append(np.array(m3.triangulate([an[-1][:, :2]])) + (len(zs) - 1) * n)
    return trimesh.Trimesh(V, np.vstack(T), process=False)


def extruir(p, h):
    p = orient(p.simplify(0.01)); cs = [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
    return m3.Manifold.extrude(m3.CrossSection(cs), h)


def malla(m):
    me = m.to_mesh(); return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def centro():
    """Perfil I: alma hueca de 6 mm (dos pasadas separadas) y alas de doble pasada."""
    w = ALMA / 2 + ALA
    g = unary_union([box(-ALMA / 2, 0, ALMA / 2, PASO), box(-w, 0, w, ESP), box(-w, PASO - ESP, w, PASO)])
    return malla(extruir(g.buffer(1, 16).buffer(-1, 16).buffer(-.2, 8).buffer(.2, 8), LARGO))


def riel():
    """Se imprime con la cara de la pared en la cama; 3 agujeros avellanados para tornillo 3 x 12."""
    g = unary_union([box(0, 0, RIEL_ALTO, RIEL_T), box(0, 0, 1.6, ALA + RIEL_T)])
    s = extruir(g, LARGO).rotate((90, 0, 0))
    for y in (-20, -LARGO / 2, -LARGO + 20):
        s -= m3.Manifold.cylinder(10, 1.8, quality=32).translate((10.5, y, -1))
        s -= m3.Manifold.cylinder(1.8, 1.7, 3.4, quality=32).translate((10.5, y, RIEL_T - 1.7))
    return malla(s)


def montaje(abierto=None, sale=110):
    """Todo en posición de uso. Ejes: x ancho, y fondo (borde de las tablas en 0), z alto. [(nombre, malla)]"""
    out = []; m = RIEL_T; y0 = 5.0                     # soportes a 5 mm del borde; el frente queda en y = 3
    xs = [HUECO_W / 4 + d for d in (-.9, HUECO_W / 2 + .9)]
    rot = lambda a, e: trimesh.transformations.rotation_matrix(np.radians(a), e)
    for k in range(2):
        c = centro(); c.apply_transform(rot(90, (1, 0, 0))); c.apply_translation((HUECO_W / 2, y0 + LARGO, k * PASO)); out.append(("centro", c))
    pisos = [ESP, PASO + ESP, 2 * PASO]
    for i, z in enumerate(pisos):
        for lado in (0, 1) if i else ():   # la fila de abajo va directo sobre el piso (1 mm de desnivel)
            # marco de uso: la cara de pared (z=0 al imprimir) contra la pared; el ala (x=0..1,6) arriba
            r = riel(); T = np.eye(4)
            T[:3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
            r.apply_transform(T)
            if lado: r.apply_transform(np.diag([-1, 1, 1, 1]))
            r.apply_translation((0 if not lado else HUECO_W, y0 - r.bounds[0][1], z - r.bounds[1][2])); out.append(("riel", r))
        for j, x in enumerate(xs):
            q = cajon(); q.apply_translation((x, y0 - OREJA - .2 - (sale if abierto == (i, j) else 0), z + .05)); out.append(("cajon", q))
    return out


def comprobar_montaje():
    M = lambda t: m3.Manifold(m3.Mesh(np.array(t.vertices, np.float32), np.array(t.faces, np.uint32)))
    ps = [(n, M(t)) for n, t in montaje()]; peor = 0
    for n, a in ps: assert a.volume() > 0, (n, a.status())
    for i in range(len(ps)):
        for j in range(i): peor = max(peor, (ps[i][1] ^ ps[j][1]).volume())
        b = ps[i][1].bounding_box(); assert b[0] > -.01 and b[3] < HUECO_W + .01 and b[5] < HUECO_H, (ps[i][0], b)
    print(f"montaje: {len(ps)} piezas dentro del cuadro, choque máximo {peor:.2f} mm³"); assert peor < 1


def comprobar():
    libre = HUECO_W - 2 * RIEL_T - ALMA - 2 * CUERPO
    print(f"cuerpo: quedan {libre:.1f} mm repartidos en 4 holguras; frentes: {HUECO_W - 2*FRENTE:.1f} mm en 3 rendijas")
    print(f"apoyo por lado {ALA - libre/4 - 2:.1f} mm; alto libre fila 1-2: {PASO - 2*ESP - ALTO:.1f}, fila 3: {HUECO_H - (FILAS-1)*PASO - ALTO:.1f}")
    tapa = FILAS * ALTO * 2 * FRENTE / (HUECO_W * HUECO_H); print(f"los frentes tapan {tapa*100:.1f} % del cuadro")
    assert libre > 4 and HUECO_W > 2 * FRENTE + 3


if __name__ == "__main__":
    comprobar(); comprobar_montaje(); out = Path(__file__).parent / "stl"
    for n, t in (("cajon", cajon()), ("centro", centro()), ("riel", riel())):
        if n == "cajon": t.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 0, 1)))   # fondo a lo largo de X
        t.apply_translation(-t.bounds[0]); t.export(out / f"{n}.stl"); print(n, t.extents.round(1), "estanca", t.is_watertight, "volumen", round(t.volume/1000,1))
