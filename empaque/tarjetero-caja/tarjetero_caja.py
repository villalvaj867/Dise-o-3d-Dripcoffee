"""Tarjetero de caja: reemplaza al peine (empaque/tarjetero), donde las tarjetas quedaban expuestas y se caían.

Caja cerrada por los 4 lados con 5 ranuras inclinadas hacia atrás. Los costados llegan casi al alto de la tarjeta:
el golpe lo recibe la caja. El piso de cada ranura cae hacia atrás (perpendicular a la tarjeta), así la gravedad
las lleva contra el respaldo y no resbalan. Base ancha con 4 agujeros para tornillo y fondo liso para cinta doble.
Se imprime de pie, sin soportes. Uso interno: lo más barato que siga siendo firme.

Tarjetas medidas en foto: Navidad ~110 x 71, postal ~111 x 81.  Ejes: x = ancho, y = hacia atrás, z = arriba.
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import Polygon, box, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

RANURAS = 5                       # 4 postales de la serie + 1 de temporada
ANCHO_IN = 117.0                  # tarjeta de 111 + 3 por lado
HUECO = 20.0                      # libre por ranura, perpendicular a la tarjeta (~50 tarjetas)
A = np.radians(18.0)              # inclinación hacia atrás
CASCO, DIV = 1.15, 1.15           # dos pasadas de 0,60 exactas: con 1,30 rellena huecos y tarda 20 min más
BASE = 1.4                        # 5 capas
ALTO_LADO, ALTO_DIV = 78.0, 50.0  # costados y fondo / frente y divisores
MUESCA = (56.0, 24.0)             # paso para los dedos al centro de frente y divisores: ancho, profundidad
ALA, FRENTE = 16.0, 10.0          # cuánto sale la base a los lados y adelante
COSTILLAS = (-40.0, 0.0, 40.0)    # apoyos inclinados del piso
TAN, COS = np.tan(A), np.cos(A)
PASO = HUECO / COS + DIV
FONDO = CASCO + RANURAS * HUECO / COS + (RANURAS - 1) * DIV + CASCO   # de cara a cara, a cualquier altura
LARGO = FRENTE + FONDO + ALTO_LADO * TAN                              # la base llega hasta debajo del respaldo


def prisma(p, h):
    """Polígono shapely extruido h en z."""
    g = [p] if p.geom_type == "Polygon" else list(p.geoms)
    cs = []
    for q in map(orient, g):
        for r in [q.exterior, *q.interiors]:
            cs.append(np.array(r.coords)[:-1])
    return m3.Manifold.extrude(m3.CrossSection(cs), h)


def perfil_x(puntos, x0, x1):
    """Perfil (y, z) extruido de x0 a x1."""
    q = prisma(Polygon(puntos), x1 - x0)                 # (y, z, x)
    return q.transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]], float))


def pared(y, t, alto, muesca):
    """Pared inclinada de lado a lado, cara delantera en y (a z = 0), con paso para los dedos."""
    w = perfil_x([(y, 0), (y + t, 0), (y + t + alto * TAN, alto), (y + alto * TAN, alto)],
                 -ANCHO_IN / 2 - CASCO / 2, ANCHO_IN / 2 + CASCO / 2)
    if muesca:
        b, h = MUESCA
        p = unary_union([box(-b / 2, alto - h, b / 2, alto + 20)]).buffer(-8).buffer(8, quad_segs=12)
        p = p.union(Polygon([(-b / 2, alto - 6), (-b / 2 - 6, alto + .01), (b / 2 + 6, alto + .01), (b / 2, alto - 6)]))
        q = prisma(p, 400).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -50], [0, 1, 0, 0]], float))
        w -= q
    return w


def frentes_ranura():
    """y (a z = 0) donde empieza el hueco de cada ranura."""
    return [CASCO + k * PASO for k in range(RANURAS)]


def pieza(ligera=False):
    """ligera: ventanas en el piso (las tarjetas apoyan en las costillas); mismas paredes, menos plástico."""
    xe = ANCHO_IN / 2 + CASCO
    planta = box(-xe - ALA, -FRENTE, xe + ALA, LARGO - FRENTE).buffer(-10).buffer(10, quad_segs=16)
    hoyos = [(s * (xe + ALA / 2 + 1), y) for s in (-1, 1) for y in (4.0, LARGO - FRENTE - 14)]
    partes = [prisma(planta, BASE)] + [prisma(Point(h).buffer(6.5, 24), 3.0) for h in hoyos]
    s = ALTO_LADO; f = 12.0                              # costado: esquina delantera rebajada a 45°
    lado = [(0, 0), (FONDO, 0), (FONDO + s * TAN, s), (ALTO_DIV * TAN + f + s - ALTO_DIV, s), (ALTO_DIV * TAN, ALTO_DIV)]
    partes += [perfil_x(lado, -xe, -xe + CASCO), perfil_x(lado, xe - CASCO, xe)]
    partes += [pared(0, CASCO, ALTO_DIV, True), pared(FONDO - CASCO, CASCO, ALTO_LADO, False)]
    ys = frentes_ranura()
    partes += [pared(y - DIV, DIV, ALTO_DIV, True) for y in ys[1:]]
    sube = HUECO * np.sin(A)                             # piso perpendicular a la tarjeta
    for y in ys:                                         # del pie del respaldo (bajo) al frente de la ranura (alto)
        y1 = y + HUECO / COS + BASE * TAN
        cuna = [(y1 + .3, 0), (y1 + .3, BASE), (y1 - HUECO * COS, BASE + sube), (y1 - HUECO * COS - .8, 0)]
        partes += [perfil_x(cuna, c - DIV / 2, c + DIV / 2) for c in COSTILLAS]
    for sg in (-1, 1):                                   # escuadras entre costado y ala
        for y in (FONDO * .27, FONDO * .5, FONDO * .73):
            t = prisma(Polygon([(sg * (xe - .5), 0), (sg * (xe + 11), 0), (sg * (xe + 11), BASE), (sg * (xe - .5), 13)][::sg]), CASCO)
            partes.append(t.transform(np.array([[1, 0, 0, 0], [0, 0, 1, y - CASCO / 2], [0, 1, 0, 0]], float)))
    q = m3.Manifold.batch_boolean(partes, m3.OpType.Add)
    for h in hoyos:                                      # tornillo de cabeza plana hasta 4 mm
        q -= prisma(Point(h).buffer(2.25, 24), 9).translate((0, 0, -1))
    if ligera:
        for y in ys:
            for x in (-20, 20):
                v = box(x - 16, y + 3.5, x + 16, y + HUECO / COS - 3.5).buffer(-3).buffer(3)
                q -= prisma(v, 9).translate((0, 0, -1))
    me = q.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def tarjetas(n_mm=(16, 16, 16, 16, 16)):
    """Montones de ejemplo apoyados en el respaldo de su ranura (la última, Navidad). [malla]"""
    out = []
    for y, g, k in zip(frentes_ranura(), n_mm, range(RANURAS)):
        largo, alto = (110, 71) if k == RANURAS - 1 else (111, 81)
        b = trimesh.creation.box((largo, g, alto)); b.apply_translation((0, -g / 2 - .05, alto / 2 + .1))
        b.apply_transform(trimesh.transformations.rotation_matrix(-A, (1, 0, 0)))
        b.apply_translation((0, y + HUECO / COS + BASE * TAN, BASE)); out.append(b)
    return out


def comprobar(p):
    cs = tarjetas((19.5,) * RANURAS)
    v = max(trimesh.boolean.intersection([p, c]).volume for c in cs); assert v < 1, v
    tope = [c.bounds[1][2] for c in cs]
    print(f"tarjetas: choque {v:.2f} mm³; sobresalen del costado: postal {tope[0]-ALTO_LADO:.0f}, Navidad {tope[-1]-ALTO_LADO:.0f} mm")
    # vuelco: empuje horizontal a la altura del borde, comparado con el peine anterior (131 x 45 mm, 23 g)
    g = .111 * .081 * 300                                # g por tarjeta, 300 g/m² supuesto
    for n in (10, 45):
        w = 105 + n * RANURAS * g; print(f"  {n} tarj./ranura: {w:.0f} g; vuelca de lado con {w*(ANCHO_IN/2+CASCO+ALA)/ALTO_LADO:.0f} gf (peine: {(23+n*RANURAS*g)*22.5/70:.0f} gf)")


if __name__ == "__main__":
    for nombre, ligera, base in (("tarjetero_caja", False, 1.4), ("tarjetero_caja_ligera", True, 1.12)):
        BASE = base                                      # ligera: 4 capas en vez de 5
        t = pieza(ligera); t.apply_translation((0, 0, -t.bounds[0][2]))
        print(nombre, t.extents.round(1), f"{t.volume/1000:.1f} cm³"); comprobar(t)
        t.export(Path(__file__).parent / "stl" / f"{nombre}.stl")
