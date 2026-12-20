"""Kit de armado para muebles de melamina de 15 mm: esquinero L, conector T y probeta de ajuste.

Cada pieza es un PERFIL 2D (corte visto desde el canto del tablero) extruido a lo largo del canto.
Se imprime con el perfil apoyado en la cama: todas las paredes suben rectas (0 voladizos, sin soportes)
y las capas quedan paralelas al plano en el que las paredes de la ranura trabajan a flexión.
Los agujeros para tornillo son horizontales en la impresión: forma de gota con techo a 45°.

  python3 kit-armado/kit_armado.py  ->  kit-armado/stl/*.stl  (en orientación de impresión)

Ejes del perfil: u = horizontal, v = vertical del mueble. En la impresión: X = u, Y = v, Z = canto.
"""
from pathlib import Path
import numpy as np
import manifold3d as m3
import trimesh
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union

# ---------------- parámetros (mm) ----------------
TABLERO = 15.0      # grosor nominal de la melamina
RANURA = 15.4       # ancho de ranura (holgura 0,4). Ajustar con la probeta: medir y elegir la que entre firme
PARED = 4.0         # grosor de pared
ANCHO = 35.0        # largo de la pieza a lo largo del canto (= alto de impresión)
BRAZO_L = 60.0      # largo exterior de cada brazo del esquinero
BRAZO_T = 40.0      # profundidad de la ranura del conector T (desde el ala)
PASANTE_T = 100.0   # largo del ala del conector T, apoyada en la cara del tablero continuo
R_EXT = 8.0         # radio de la esquina exterior vista
R_INT = 4.0         # radio de refuerzo en esquinas cóncavas exteriores
R_CANTO = 1.2       # redondeo de aristas vivas convexas
TORNILLO = 4.5      # agujero pasante para tornillo de aglomerado 4 × 16 (cabeza redonda)
PROBETA = [15.0, 15.2, 15.4, 15.6, 15.8]
SALIDA = Path(__file__).parent / "stl"


def suavizar(p, r_cerrar=0.0, r_abrir=R_CANTO):
    if r_cerrar:
        p = p.buffer(r_cerrar, join_style=1).buffer(-r_cerrar, join_style=1)
    return p.buffer(-r_abrir, join_style=1).buffer(r_abrir, join_style=1)


def esquina_redonda(p, cx, cy, r, sx, sy):
    """Redondea la esquina convexa (cx, cy); sx, sy = hacia dónde está el interior de la pieza."""
    cuadro = box(min(cx, cx + sx * r), min(cy, cy + sy * r), max(cx, cx + sx * r), max(cy, cy + sy * r))
    return p.difference(cuadro).union(Point(cx + sx * r, cy + sy * r).buffer(r, 128).intersection(cuadro))


def extruir(poly, alto):
    poly = poly.simplify(0.01)
    anillos = [np.array(poly.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in poly.interiors]
    anillos = [a if Polygon(a).exterior.is_ccw == (k == 0) else a[::-1] for k, a in enumerate(anillos)]
    return m3.Manifold.extrude(m3.CrossSection(anillos), alto)


def gota(d, largo):
    """Prisma de agujero horizontal en forma de gota (techo a 45°) a lo largo de +X, centrado en el origen."""
    r = d / 2
    c = Point(0, 0).buffer(r, 64).union(Polygon([(-r / np.sqrt(2), r / np.sqrt(2)), (0, r * np.sqrt(2)),
                                                 (r / np.sqrt(2), r / np.sqrt(2))]))
    sec = m3.CrossSection([np.array(c.exterior.coords)[:-1]])          # en (y, z)
    return m3.Manifold.extrude(sec, largo).translate([0, 0, -largo / 2]).rotate([0, 90, 0])  # eje -> X


def agujero(x, y, eje):
    """Agujero en el punto (x, y) del perfil, a media altura de la pieza; eje 'u' o 'v' del perfil."""
    g = gota(TORNILLO, 3 * PARED)                       # eje X, punta hacia +Z
    if eje == "v":
        g = g.rotate([0, 0, 90])                        # eje Y, punta sigue hacia +Z
    return g.translate([x, y, ANCHO / 2])


def esquinero_l():
    """Bloque de esquina con dos ranuras en U a 90° (una hacia abajo, otra hacia el lado).
    Los tableros no se tocan: entre ellos queda el bloque. Tornillos desde el interior del mueble."""
    s, t = RANURA, PARED
    W = s + 2 * t
    vertical = box(0, W - BRAZO_L, W, W)
    horizontal = box(0, 0, BRAZO_L, W)
    p = suavizar(vertical.union(horizontal), r_cerrar=R_INT, r_abrir=0.01)
    p = esquina_redonda(p, 0, W, R_EXT, +1, -1)
    ranuras = box(t, W - BRAZO_L - 1, t + s, 0).union(box(W, t, BRAZO_L + 1, t + s))
    p = suavizar(p.difference(ranuras))
    pieza = extruir(p, ANCHO)
    return (pieza - agujero(t + s + t / 2, (W - BRAZO_L) / 2, "u")
                  - agujero((W + BRAZO_L) / 2, t / 2, "v"))


def conector_t():
    """Ranura en U para el tablero que llega (repisa o división) + ala que se atornilla a la cara
    del tablero continuo. El tablero que llega queda a 4 mm (grosor del ala) del continuo."""
    s, t, L = RANURA, PARED, PASANTE_T / 2
    ala = box(-L, 0, L, t)
    alma = box(-s / 2 - t, 0, s / 2 + t, t + BRAZO_T)
    p = suavizar(ala.union(alma), r_cerrar=R_INT, r_abrir=0.01)
    p = suavizar(p.difference(box(-s / 2, t, s / 2, t + BRAZO_T + 1)))
    pieza = extruir(p, ANCHO)
    u_h = (s / 2 + t + L) / 2
    pieza = pieza - agujero(-u_h, t / 2, "v") - agujero(u_h, t / 2, "v")
    return pieza - agujero(s / 2 + t / 2, t + BRAZO_T / 2 + 2, "u")


def probeta():
    t, prof, base, alto = PARED, 15.0, 4.0, 12.0
    u, partes, ranuras = 0.0, [], []
    for r in PROBETA:
        ranuras.append(box(u + t, base, u + t + r, base + prof + 1))
        u += t + r
    p = suavizar(box(0, 0, u + t, base + prof).difference(unary_union(ranuras)))
    pieza = extruir(p, alto)
    # marcas en la cara superior: 1 a 5 hoyos sobre la pared izquierda de cada ranura (ranura 1 = 15,0)
    u = 0.0
    for k, r in enumerate(PROBETA):
        for j in range(k + 1):
            pieza -= m3.Manifold.cube([1.4, 1.4, 1.0]).translate([u + 1.3, base + 1.5 + j * 2.6, alto - 0.6])
        u += t + r
    return pieza


def a_trimesh(man):
    me = man.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    for nombre, f in [("esquinero_L", esquinero_l), ("conector_T", conector_t), ("probeta_ranuras", probeta)]:
        tm = a_trimesh(f())
        tm.apply_translation(-tm.bounds[0])
        tm.export(SALIDA / f"{nombre}.stl")
        print(f"{nombre}: {tm.extents.round(1)} mm, {tm.volume / 1000:.1f} cm³, estanca={tm.is_watertight}")
