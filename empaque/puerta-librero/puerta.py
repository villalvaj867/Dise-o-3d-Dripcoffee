"""Herrajes impresos para tapar un cuadro del librero con una lámina de 3 mm (uso interno: barato y rápido).

Puerta SOBREPUESTA: tapa el hueco y pisa el canto de las tablas, así una medida aproximada no importa.
Todas las piezas (menos el pasador) son un perfil extruido que se imprime sobre su perfil: sin soportes y con
las capas en el plano en que trabajan. Son simétricas en altura: sirven para bisagra a la izquierda o a la derecha.

Ejes en planta: x = ancho (pared interior izquierda en 0), y = hacia afuera (canto de las tablas en 0), z = alto.
  python3 puerta.py    -> stl/ + comprobaciones de giro y de ajuste
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.affinity import rotate
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

HUECO, HUECO_H = 420.0, 410.0   # ancho y alto del cuadro, medidos por el usuario (42 x 41 cm)
TABLA = 15.0                   # grosor de tabla supuesto (15-16 en foto): dos puertas vecinas la comparten
LAMINA, RANURA = 3.0, 3.3
PUERTA_W, PUERTA_H = 423.0, 421.0
XA, YA, R_BARRIL, R_HOYO, R_PASADOR = -3.9, 5.4, 4.8, 2.7, 2.5
X0, Y0 = 1.4, 3.0              # canto izquierdo y cara trasera de la lámina
ALTO_FIJA, ALTO_MOVIL, ALTO_TIRADOR = 18.0, 24.0, 36.0   # paredes de 2,4 y 1,2 = 4 y 2 pasadas de 0,6
LENGUA = 1.2                   # espesor de la lengüeta que mantiene cerrada la puerta
X1 = X0 + PUERTA_W             # canto libre de la lámina


def p_fija():
    """Escuadra: se apoya sola en la pared interior y en el canto de la tabla; 2 tornillos hacia la pared."""
    g = unary_union([Point(XA, YA).buffer(R_BARRIL, 32), box(XA - R_BARRIL, 0, 1.0, YA - 2), box(-1, 0, 2.4, 2.4),
                     box(0, -40, 2.4, 2.4)])
    return g.difference(Point(XA, YA).buffer(R_HOYO, 32))


def p_movil():
    """Pinza que abraza el canto de la lámina."""
    g = unary_union([Point(XA, YA).buffer(R_BARRIL, 32), box(XA, 0.6, 30, Y0 + RANURA + 2.4)])
    g = g.intersection(unary_union([Point(XA, YA).buffer(R_BARRIL, 32), box(XA, 0.6, 30, 20)]))
    return g.difference(box(X0, Y0, 40, Y0 + RANURA)).difference(Point(XA, YA).buffer(R_HOYO, 32))


def p_tirador():
    """Pinza del canto libre + aleta para tirar + lengüeta que aprieta contra la pared y mantiene cerrado."""
    g = box(X1 - 28, 0.6, X1 + 2.0, Y0 + RANURA + 2.4).difference(box(X1 - 40, Y0, X1 + 0.1, Y0 + RANURA))
    aleta = unary_union([LineString([(X1 - 12, 7.5), (X1 - 12, 26)]).buffer(1.2, 16), Point(X1 - 12, 26).buffer(2.6, 16)])
    xb = HUECO + 2.75 - LENGUA / 2                 # cresta libre 2,75 mm más allá de la pared: tolera ±2 mm
    lengua = LineString([(HUECO - 5, 1.5), (xb - 0.6, -29), (xb, -32), (xb - 0.6, -34), (HUECO - 6, -42)]).buffer(LENGUA / 2, 16)
    g = unary_union([g, aleta, lengua])
    return g.buffer(1.2, 16).buffer(-1.2, 16).difference(box(X1 - 40, Y0, X1 + 0.1, Y0 + RANURA))


def extruir(p, h):
    assert p.geom_type == "Polygon", p.geom_type
    p = orient(p.simplify(0.01))
    cs = [np.array(r.coords)[:-1] for r in [p.exterior, *p.interiors]]
    return m3.Manifold.extrude(m3.CrossSection(cs), h)


def hoyo(largo, d):
    """Agujero horizontal en gota (a lo largo de x), centrado en el origen."""
    r = d / 2
    g = unary_union([Point(0, 0).buffer(r, 24), Polygon([(-r * .7071, r * .7071), (r * .7071, r * .7071), (0, r * 1.4142)])])
    return extruir(g, largo).rotate((90, 0, 90)).translate((-largo / 2, 0, 0))


def pasador():
    """Pasador acostado (capas a lo largo del eje: no se parte), base plana a 45°, cabeza que hace de tope."""
    L = ALTO_FIJA + ALTO_MOVIL + 1
    zc = R_PASADOR * np.cos(np.pi / 4)
    c = m3.Manifold.cylinder(L, R_PASADOR, quality=48).rotate((0, 90, 0))
    c += m3.Manifold.cube((2.5, 8, zc + R_PASADOR)).translate((-2.5, -4, -zc))
    return c ^ m3.Manifold.cube((200, 20, 20)).translate((-50, -10, -zc))


def malla(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def piezas():
    """Solidos en ejes de planta, z desde 0."""
    fija = extruir(p_fija(), ALTO_FIJA)
    for y in (-14, -31):
        fija -= hoyo(20, 3.6).translate((0, y, ALTO_FIJA / 2))
    movil = extruir(p_movil(), ALTO_MOVIL)
    movil -= hoyo(40, 3.4).rotate((0, 0, 90)).translate((20, 0, ALTO_MOVIL / 2))
    return {"bisagra_fija": fija, "bisagra_puerta": movil, "tirador": extruir(p_tirador(), ALTO_TIRADOR), "pasador": pasador()}


def comprobar():
    tablas = unary_union([box(-TABLA, -300, 0, 0), box(HUECO, -300, HUECO + TABLA, 0)])
    lam = box(X0, Y0, X1, Y0 + LAMINA)
    fija, movil, tir = p_fija(), p_movil(), p_tirador()
    lengua = tir.intersection(box(0, -100, 1000, 0.59))
    puerta = unary_union([lam, movil, tir.difference(lengua.buffer(1e-6))])
    peor = 0
    for a in range(0, 111, 1):
        q = rotate(puerta.difference(Point(XA, YA).buffer(R_BARRIL + .05)), a, origin=(XA, YA))
        ql = rotate(lam, a, origin=(XA, YA))
        peor = max(peor, q.intersection(tablas).area, ql.intersection(fija).area)
    print(f"giro 0-110°: choque máximo {peor:.3f} mm²"); assert peor < 0.01
    print(f"solape: libre {X1 - HUECO:.1f}, arriba/abajo {(PUERTA_H - HUECO_H) / 2:.1f}; tabla de {TABLA:.0f} compartida deja "
          f"{TABLA - (X1 - HUECO) - (R_BARRIL - XA):.1f} mm entre puertas")
    # lengüeta: deflexión al entrar/salir (la cresta describe un arco) para huecos de ±2 mm
    cresta = lengua.bounds[2]; yb = -32
    for d in (-2, 0, 2):
        pared = HUECO + d; m = 0
        for a in np.linspace(0, 8, 161):
            r = np.radians(a); dx, dy = cresta - XA, yb - YA
            if YA + dx * np.sin(r) + dy * np.cos(r) < 0:
                m = max(m, XA + dx * np.cos(r) - dy * np.sin(r) - pared)
        e = lambda f: 1.5 * LENGUA * f / 33 ** 2 * 100
        s = max(cresta - pared, 0); F = 3000 * ALTO_TIRADOR * LENGUA ** 3 * s / (4 * 33 ** 3)
        print(f"  hueco {pared:.1f}: aprieta {s:.1f} mm ({F:.1f} N, {e(s):.2f} %), máximo al pasar {m:.1f} mm ({e(m):.2f} %)")
        assert e(m) < 1.3


if __name__ == "__main__":
    comprobar()
    out = Path(__file__).parent / "stl"; out.mkdir(exist_ok=True)
    for n, s in piezas().items():
        t = malla(s); t.apply_translation(-t.bounds[0]); t.export(out / f"{n}.stl")
        print(f"{n}: {t.extents.round(1)} · {t.volume/1000:.1f} cm³ · estanca {t.is_watertight}")
