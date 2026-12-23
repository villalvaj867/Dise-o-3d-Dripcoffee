"""Organizador de papel A4 de escritorio (2 compartimentos escalonados, paredes caladas) que cabe en la CC2.

El modelo de referencia (Paper_Inbox.stl, 300 × 63 × 155) pone el A4 apaisado: 300 mm no caben en la cama
de 256. Aquí el A4 va de pie sobre su lado corto (210): largo interior 216, paredes 220 / 185 / 150 de alto
(≈ 74 % del alto de la hoja, la misma proporción que el original con el A4 apaisado).

Calado: «hexágonos» alargados con punta a 45° arriba y abajo -> 0 voladizos > 45° sin soportes ni puentes.
Se imprime tal como se usa (base en la cama).

  python3 organizador-a4/organizador_a4.py  ->  organizador-a4/stl/organizador_a4.stl
Ejes: X = largo (a lo largo de la hoja), Y = fondo (frente -> atrás), Z = alto.
"""
from pathlib import Path
import numpy as np
import manifold3d as m3
import trimesh
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

# ---------------- parámetros (mm) ----------------
HOJA = 210.0                    # lado corto del A4 (la hoja apoya en él)
HOLGURA = 6.0                   # 3 mm por lado
T = 3.0                         # grosor de paredes y base
HUECO = 28.0                    # ancho interior de cada compartimento (~250 hojas de 80 g)
ALTOS = [150.0, 185.0, 220.0]   # pared delantera, central y trasera (A4 de pie = 297 de alto)
PESTANA = 8.0                   # la base sobresale por delante y por detrás (estabilidad)
R_BASE = 6.0                    # radio de las esquinas de la base
MARCO = 6.0                     # borde macizo alrededor del calado
CELDA_W, CELDA_H, NERVIO = 14.0, 10.0, 2.5   # celda: ancho, tramo recto vertical, nervio entre celdas
SALIDA = Path(__file__).parent / "stl"

LARGO = HOJA + HOLGURA + 2 * T                          # 222
Y_PAREDES = [0.0, T + HUECO, 2 * (T + HUECO)]           # cara delantera de cada pared
FONDO = Y_PAREDES[-1] + T                               # 65


def celda(cx, cy):
    w, h = CELDA_W / 2, CELDA_H / 2
    return Polygon([(cx, cy - h - w), (cx + w, cy - h), (cx + w, cy + h), (cx, cy + h + w),
                    (cx - w, cy + h), (cx - w, cy - h)])


def calado(zona):
    """Celdas completas dentro de `zona` (polígono), en tresbolillo con nervio constante a 45°."""
    px = CELDA_W + NERVIO
    py = NERVIO * np.sqrt(2) + CELDA_W + CELDA_H - px / 2
    x0, y0, x1, y1 = zona.bounds
    huecos, fila = [], 0
    y = y0 + CELDA_H / 2 + CELDA_W / 2
    while y < y1:
        desfase = (px / 2) if fila % 2 else 0
        # centrar el patrón en x
        n = int((x1 - x0 - CELDA_W) // px) + 1
        xs = x0 + (x1 - x0 - (n - 1) * px) / 2 + desfase + np.arange(-1, n + 1) * px
        for x in xs:
            c = celda(x, y)
            if zona.contains(c):
                huecos.append(c)
        y += py; fila += 1
    return unary_union(huecos)


def panel(contorno):
    """Contorno macizo menos el calado (que deja MARCO de borde)."""
    return contorno.difference(calado(contorno.buffer(-MARCO, join_style=2)))


def extruir(poly, grosor):
    secs = []
    for p in getattr(poly, "geoms", [poly]):
        anillos = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]
        anillos = [a if Polygon(a).exterior.is_ccw == (k == 0) else a[::-1] for k, a in enumerate(anillos)]
        secs.append(m3.Manifold.extrude(m3.CrossSection(anillos), grosor))
    return m3.Manifold.batch_boolean(secs, m3.OpType.Add) if len(secs) > 1 else secs[0]


def pared_frontal(y0, alto):
    """Pared en el plano XZ con su cara delantera en y = y0."""
    p = panel(box(0, 0, LARGO, alto))
    return extruir(p, T).rotate([90, 0, 0]).translate([0, y0 + T, 0])     # (a,b,c) -> (a, -c, b)


def pared_lateral(x0, ya, ha, yb, hb):
    """Pared en el plano YZ (cara en x = x0) entre dos paredes frontales, con el canto superior inclinado."""
    contorno = Polygon([(ya, 0), (yb, 0), (yb, hb), (ya, ha)])
    p = panel(contorno)
    return extruir(p, T).rotate([90, 0, 90]).translate([x0, 0, 0])       # (a,b,c) -> (c, a, b)


def base():
    contorno = box(0, -PESTANA, LARGO, FONDO + PESTANA).buffer(-R_BASE, join_style=2).buffer(R_BASE, 64)
    huecos = [calado(box(T + MARCO / 2, y + T + 2, LARGO - T - MARCO / 2, y + T + HUECO - 2))
              for y in Y_PAREDES[:-1]]
    return extruir(contorno.difference(unary_union(huecos)), T)


def organizador():
    piezas = [base()] + [pared_frontal(y, h) for y, h in zip(Y_PAREDES, ALTOS)]
    for k in range(len(Y_PAREDES) - 1):
        ya, yb = Y_PAREDES[k] + T, Y_PAREDES[k + 1]          # entre las caras interiores
        ha, hb = ALTOS[k], ALTOS[k + 1]
        for x0 in (0.0, LARGO - T):
            piezas.append(pared_lateral(x0, ya - 0.01, ha, yb + 0.01, hb))
    return m3.Manifold.batch_boolean(piezas, m3.OpType.Add)


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    me = organizador().to_mesh()
    tm = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)
    tm.apply_translation(-tm.bounds[0])
    tm.export(SALIDA / "organizador_a4.stl")
    print(f"organizador_a4: {tm.extents.round(1)} mm, {tm.volume / 1000:.1f} cm³, estanca={tm.is_watertight}")
