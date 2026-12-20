"""Organizador para barra de café — 3 conceptos para elegir (solo presentación).

NO son piezas para imprimir todavía: medidas de filtro aproximadas (sin medir),
sin chaflanes de cama, sin comprobar voladizos ni limpieza. Sirven para renderizar
y comparar. El concepto elegido se rehace con verificación completa.

  A  Grada     — atril escalonado para filtros: UFO delante (bajo), V60 02 detrás (alto)
  B  Muelle    — base de escurrido y guardado para la Meseta V60 y la Meseta UFO
  C  Estación  — A + B en una sola base

Salidas en organizador/conceptos/: <X>_organizador.stl (pieza), <X>_filtros.stl,
<X>_mesetas.stl (atrezo para el render, mismo sistema de coordenadas).

Uso: python3 organizador/conceptos.py
"""
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection

RAIZ = Path(__file__).resolve().parent.parent
OUT = Path(__file__).parent / "conceptos"

# --- Filtros aplanados (aprox., a confirmar con regla) -----------------------
V60_R, V60_ANG = 118.0, 91.0     # V60 02: lado ~118 mm, 90° aplanado (+1 de holgura visual)
UFO_R, UFO_ANG = 100.0, 117.0    # UFO: cono 80° → ~116° aplanado
PILA = 10.0                      # grosor de una pila de ~100 filtros
HOLGURA = 2.0                    # ranura = pila + holgura
INCL = 15.0                      # inclinación hacia atrás

# --- Grada ---------------------------------------------------------------------
ANCHO = 200.0
FONDO_1, ALTO_1 = 45.0, 40.0     # escalón delantero (UFO)
FONDO_2, ALTO_2 = 55.0, 70.0     # escalón trasero (V60)
R_ESQ = 8.0                      # radio de esquinas en planta
BISEL = 1.5

# --- Muelle ----------------------------------------------------------------------
D_ASIENTO, ALTO_ASIENTO = 86.0, 22.0
BASE_ALTO = 6.0
HOLGURA_MESETA = 1.0


def caja_redonda(x0, y0, x1, y1, h, r=R_ESQ, b=BISEL):
    """Prisma con esquinas redondeadas en planta y bisel en la arista superior."""
    def perfil(ins):
        cs = CrossSection.square([x1 - x0 - 2 * (r + ins), y1 - y0 - 2 * (r + ins)])
        cs = cs.offset(r, quality=48)
        return cs.translate([x0 + r + ins, y0 + r + ins])
    bajo = perfil(0).extrude(h - b)
    tapa = Manifold.batch_hull([perfil(0).extrude(0.01).translate([0, 0, h - b - 0.01]),
                                perfil(b).extrude(0.01).translate([0, 0, h - 0.01])])
    return bajo + tapa


def sector(R, ang, n=64):
    """Filtro aplanado: abanico con el vértice abajo, en el plano XY (Y arriba)."""
    a = np.radians(ang / 2)
    t = np.linspace(np.pi / 2 - a, np.pi / 2 + a, n)
    pts = [(0.0, 0.0)] + [(R * np.cos(x), R * np.sin(x)) for x in t]
    return CrossSection([pts])


def placa(cs, grosor, x, y, z):
    """Extruye la sección y la pone de pie inclinada INCL hacia atrás (+Y)."""
    m = cs.extrude(grosor).translate([0, 0, -grosor / 2])
    return m.rotate([90 - INCL, 0, 0]).translate([x, y, z])


def grada(oy=0.0):
    """Atril de filtros con su origen delantero en y = oy. Devuelve (pieza, filtros)."""
    y1, y2 = oy + FONDO_1, oy + FONDO_1 + FONDO_2
    cuerpo = caja_redonda(-ANCHO / 2, oy, ANCHO / 2, y2, ALTO_1) + \
             caja_redonda(-ANCHO / 2, y1 - R_ESQ * 2, ANCHO / 2, y2, ALTO_2)
    ufo = (sector(UFO_R, UFO_ANG), oy + 16.0, 6.0)
    v60 = (sector(V60_R, V60_ANG), y1 + 14.0, 22.0)
    filtros = Manifold()
    for cs, y, z in (ufo, v60):
        hueco = cs.offset(1.0)
        cuerpo -= placa(hueco, PILA + HOLGURA, 0, y, z - 1.0)
        filtros += placa(cs, PILA, 0, y, z)
    return cuerpo, filtros


def malla_meseta(nombre):
    t = trimesh.load(RAIZ / nombre, process=False)
    t.merge_vertices()
    return t


def asiento(meseta, x, y, z0):
    """Copa que recibe la Meseta de pie (punta abajo) con 1 mm de holgura y 3 desagües."""
    hull = meseta.convex_hull
    c = hull.bounds.mean(0)
    hull.apply_translation([-c[0], -c[1], 0])
    r = (hull.bounds[1, 0] - hull.bounds[0, 0]) / 2
    s = (r + HOLGURA_MESETA) / r
    hull.apply_scale([s, s, 1.0])
    hueco = Manifold(mesh=_mm(hull)).translate([x, y, z0])
    copa = Manifold.cylinder(ALTO_ASIENTO, D_ASIENTO / 2, D_ASIENTO / 2, 96).translate([x, y, 0])
    copa -= hueco
    for k in range(3):  # ranuras radiales abiertas por el lateral: el agua sale y se limpian con chorro
        ran = Manifold.cube([D_ASIENTO / 2 + 2, 5, 2.5]).translate([0, -2.5, 0]).rotate([0, 0, 90 + 120 * k])
        copa -= ran.translate([x, y, z0 - 2.5 + 0.01])
    m = meseta.copy(); m.apply_translation([x - c[0], y - c[1], z0])
    return copa, m


def _mm(t):
    from manifold3d import Mesh
    return Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32))


def a_trimesh(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


def guardar(nombre, pieza, filtros=None, mesetas=()):
    OUT.mkdir(exist_ok=True)
    t = a_trimesh(pieza)
    t.export(OUT / f"{nombre}_organizador.stl")
    if filtros is not None:
        a_trimesh(filtros).export(OUT / f"{nombre}_filtros.stl")
    if mesetas:
        trimesh.util.concatenate(list(mesetas)).export(OUT / f"{nombre}_mesetas.stl")
    b = t.bounds
    print(f"{nombre}: {b[1][0]-b[0][0]:.0f} × {b[1][1]-b[0][1]:.0f} × {b[1][2]-b[0][2]:.0f} mm, "
          f"{t.volume/1000:.0f} cm³ macizo, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}")


def main():
    v60 = malla_meseta("meseta-v3/stl/meseta_v3_2_ensamble_uso.stl")
    ufo = malla_meseta("meseta-ufo/stl/meseta_ufo_ensamble_uso.stl")

    # A — Grada
    a, fa = grada(0.0)
    guardar("A_grada", a, fa)

    # B — Muelle: bandeja + dos copas
    sep = D_ASIENTO / 2 + 8
    b = caja_redonda(-sep - D_ASIENTO / 2 - 7, 0, sep + D_ASIENTO / 2 + 7, D_ASIENTO + 14, BASE_ALTO, r=14)
    c1, m1 = asiento(v60, -sep, D_ASIENTO / 2 + 7, BASE_ALTO)
    c2, m2 = asiento(ufo, sep, D_ASIENTO / 2 + 7, BASE_ALTO)
    guardar("B_muelle", b + c1 + c2, None, (m1, m2))

    # C — Estación: copas delante, grada detrás, sobre una base común
    fondo_c = D_ASIENTO + 14 + FONDO_1 + FONDO_2
    base = caja_redonda(-ANCHO / 2 - 5, 0, ANCHO / 2 + 5, fondo_c, BASE_ALTO, r=14)
    gc, fc = grada(D_ASIENTO + 14 - 2)
    c1, m1 = asiento(v60, -sep, D_ASIENTO / 2 + 7, BASE_ALTO)
    c2, m2 = asiento(ufo, sep, D_ASIENTO / 2 + 7, BASE_ALTO)
    guardar("C_estacion", base + gc + c1 + c2, fc, (m1, m2))


if __name__ == "__main__":
    main()
