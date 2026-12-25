"""Tarjetero de mesa para las postales que van en cada pedido (uso interno: lo más barato y rápido).

Peine de una sola línea: base + un respaldo inclinado por tipo de tarjeta. Las tarjetas van acostadas
(lado largo abajo), recostadas hacia atrás, y sobresalen por los dos lados: se toman por el canto y la
medida exacta de la tarjeta no importa. Se imprime DE LADO (el perfil sobre la cama): 0 voladizos, casi
sin retracciones (modo espiral: un trazo continuo) y con las capas a lo largo de los respaldos, que así no se parten al doblarse.

Tarjetas medidas en foto con el teclado como regla (paso de tecla 19,05): Navidad ~110 x 71, postal ~111 x 81.
  python3 tarjetero.py [--pared 1.2] [--ancho 45] [--salida x.stl]
Ejes del perfil: x = hacia atrás, y = arriba; la extrusión (z) es el ancho de la pieza.
"""
import argparse
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import LineString
from shapely.ops import unary_union

RANURAS = 5            # 4 postales de la serie (01/04 a 04/04) + 1 de temporada (Navidad)
HUECO = 18.0           # espacio libre por ranura, medido perpendicular a la tarjeta
INCLINACION = 25.0     # grados hacia atrás desde la vertical
RESPALDO = 50.0        # largo del respaldo (la tarjeta mide 71-81: su centro queda por debajo de la punta)
LABIO = 8.0            # tope delantero para que la primera ranura no resbale
COLA = 24.0            # base detrás del último respaldo: evita que vuelque con solo esa ranura llena
PARED, ANCHO = 1.15, 45.0   # 1,15 = dos pasadas de 0,62 juntas (la ida y la vuelta del trazo en espiral)
R_RAIZ = 2.0           # refuerzo en la raíz de cada respaldo


def perfil(pared=PARED):
    a = np.radians(INCLINACION)
    d = np.array([np.sin(a), np.cos(a)])
    paso = (HUECO + pared) / np.cos(a)
    raices = [paso * (k + 1) for k in range(RANURAS)]
    lineas = [LineString([(0, 0), (raices[-1] + COLA, 0)]),
              LineString([(0, 0), tuple(d * LABIO)])]
    lineas += [LineString([(x, 0), (x + d[0] * RESPALDO, d[1] * RESPALDO)]) for x in raices]
    p = unary_union([l.buffer(pared / 2, quad_segs=16) for l in lineas])
    return p.buffer(R_RAIZ, quad_segs=16).buffer(-R_RAIZ, quad_segs=16), raices, paso


def pieza(pared=PARED, ancho=ANCHO):
    p, _, _ = perfil(pared)
    assert p.geom_type == "Polygon" and not p.interiors
    c = np.array(p.simplify(0.01).exterior.coords)[:-1]
    if not p.exterior.is_ccw:
        c = c[::-1]
    me = m3.Manifold.extrude(m3.CrossSection([c]), ancho).to_mesh()
    t = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)
    t.apply_translation(-t.bounds[0])
    return t


def tarjetas():
    """Tarjetas de ejemplo para el render, en los ejes de la pieza exportada: [(malla, alto)]."""
    a = np.radians(INCLINACION); p, raices, _ = perfil(); x0, y0 = p.bounds[:2]
    out = []
    for k, x in enumerate(raices):
        largo, alto, gr = (110, 71, 12) if k == RANURAS - 1 else (111, 81, 7)
        b = trimesh.creation.box((gr, alto, largo))              # grosor, alto, largo
        b.apply_translation((-gr / 2 - PARED / 2 - 0.05, alto / 2 + 1.3, 0))
        b.apply_transform(trimesh.transformations.rotation_matrix(-a, (0, 0, 1)))
        b.apply_translation((x - x0, -y0, ANCHO / 2)); out.append(b)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pared", type=float, default=PARED); ap.add_argument("--ancho", type=float, default=ANCHO)
    ap.add_argument("--salida", default=str(Path(__file__).parent / "stl" / "tarjetero.stl"))
    a = ap.parse_args()
    t = pieza(a.pared, a.ancho); Path(a.salida).parent.mkdir(exist_ok=True); t.export(a.salida)
    _, r, paso = perfil(a.pared)
    print(f"{t.extents.round(1)} mm, {t.volume/1000:.1f} cm³, estanca={t.is_watertight}, paso {paso:.1f}")
    # vuelco hacia atrás: solo la última ranura llena (tarjeta de 81, 300 g/m² supuesto)
    al = np.radians(INCLINACION); g = 0.111 * 0.081 * 300; n = int(HUECO / 0.4)
    xc = r[-1] + 40.5 * np.sin(al) - HUECO / 2 / np.cos(al)
    xb = r[-1] + COLA; m_p = t.volume / 1000 * 1.25
    print(f"~{n} tarjetas/ranura ({n*g:.0f} g). Centro de la carga en x={xc:.0f}; la base llega a {xb:.0f}")
