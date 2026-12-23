"""Organizador de papel A4 de escritorio (2 compartimentos escalonados, paredes caladas) que cabe en la CC2.

El modelo de referencia (Paper_Inbox.stl, 300 × 63 × 155) pone el A4 apaisado: 300 mm no caben en la cama
de 256. Aquí el A4 va de pie sobre su lado corto (210): largo 228, paredes 150 / 185 / 220 de alto
(≈ 74 % del alto de la hoja, la misma proporción que el original con el A4 apaisado).

Pared igual que el original (medida en su malla): panal regular de hexágonos con punta arriba, 11,85 mm
entre caras, nervio 2,0, filas cada 12; paredes y base de 5 mm; marco macizo de 6; extremos abiertos.
Los techos de los hexágonos quedan a 30° de la horizontal (como el original): puente corto, sin soportes.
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
HOLGURA = 6.0
T = 5.0                         # grosor de paredes y base (= original)
HUECO = 25.0                    # ancho interior de cada compartimento (original: 22–26)
ALTOS = [150.0, 185.0, 220.0]   # pared delantera, central y trasera (A4 de pie = 297 de alto)
PESTANA = 8.0                   # la base sobresale por delante y por detrás (estabilidad: 220 de alto)
R_BASE = 6.0
MARCO = 6.0                     # borde macizo arriba y en los extremos (= original)
# calado = el del original: hexágono regular con punta arriba, 11,85 entre caras, nervio 2,0, filas cada 12
HEX_CARAS = 11.85
NERVIO = 13.86 - HEX_CARAS
T_BASE = T
PUNTA_ARRIBA = True             # hexágonos de la pared con punta arriba (original)
NOMBRE = "organizador_a4"
SALIDA = Path(__file__).parent / "stl"

# Variante ECONÓMICA (--economico): lo más barato y rápido, sin importar el acabado (pedido 2026-12-23).
# Paredes de 1,8 (2 perímetros por cara), base de 1,4, menos alto, hexágonos grandes de cara plana arriba
# (el techo es un puente horizontal corto: con hexágonos grandes la punta a 30° colgaría demasiado).
ECONOMICO = dict(T=1.8, T_BASE=1.4, ALTOS=[90.0, 135.0, 180.0], PESTANA=5.0, R_BASE=4.0, MARCO=8.0,
                 HEX_CARAS=40.0, NERVIO=5.0, PUNTA_ARRIBA=False, LATERALES=True,
                 NOMBRE="organizador_a4_economico")
LATERALES = False               # marcos en los extremos que unen las 3 paredes (rigidez con paredes finas)


def derivadas():
    global LARGO, Y_PAREDES, FONDO
    LARGO = HOJA + HOLGURA + 2 * MARCO                       # la hoja cabe entre los marcos
    Y_PAREDES = [0.0, T + HUECO, 2 * (T + HUECO)]           # cara delantera de cada pared
    FONDO = Y_PAREDES[-1] + T


derivadas()


def hexagono(cx, cy, punta_arriba=True):
    r = HEX_CARAS / np.sqrt(3)                           # radio a los vértices (6,84)
    ang = np.radians(np.arange(6) * 60 + (90 if punta_arriba else 0))
    return Polygon(np.c_[cx + r * np.cos(ang), cy + r * np.sin(ang)])


def panal(zona, punta_arriba=True, origen=(0.0, 0.0)):
    """Panal regular recortado a `zona` (los hexágonos del borde quedan cortados, como en el original)."""
    p = HEX_CARAS + NERVIO                               # 13,86 entre centros de una fila
    q = p * np.sqrt(3) / 2                               # 12,0 entre filas
    x0, y0, x1, y1 = zona.bounds
    hs = []
    ox, oy = origen
    paso_x, paso_y = (p, q) if punta_arriba else (q, p)
    for j in range(int(np.floor((y0 - oy) / paso_y)) - 1, int(np.ceil((y1 - oy) / paso_y)) + 2):
        for i in range(int(np.floor((x0 - ox) / paso_x)) - 1, int(np.ceil((x1 - ox) / paso_x)) + 2):
            if punta_arriba:     # filas desplazadas medio paso
                hs.append(hexagono(ox + i * p + (p / 2 if j % 2 else 0), oy + j * q))
            else:                # columnas desplazadas medio paso
                hs.append(hexagono(ox + i * q, oy + j * p + (p / 2 if i % 2 else 0), False))
    return unary_union(hs).intersection(zona)


def panel(contorno, x_centro):
    """Pared: contorno menos el panal; marco macizo arriba y en los extremos, el panal llega a la base."""
    x0, y0, x1, y1 = contorno.bounds
    zona = box(x0 + MARCO, T_BASE, x1 - MARCO, y1 - MARCO)
    # panal centrado en el largo y con una fila de centros en z = base + 10,3 (como el original: 13,2 − 2,9)
    z0 = T_BASE + (10.26 if PUNTA_ARRIBA else MARCO + HEX_CARAS / 2)
    return contorno.difference(panal(zona, PUNTA_ARRIBA, (x_centro, z0)))


def extruir(poly, grosor):
    secs = []
    for p in getattr(poly, "geoms", [poly]):
        anillos = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]
        anillos = [a if Polygon(a).exterior.is_ccw == (k == 0) else a[::-1] for k, a in enumerate(anillos)]
        secs.append(m3.Manifold.extrude(m3.CrossSection(anillos), grosor))
    return m3.Manifold.batch_boolean(secs, m3.OpType.Add) if len(secs) > 1 else secs[0]


def pared_frontal(y0, alto):
    """Pared en el plano XZ con su cara delantera en y = y0."""
    p = panel(box(0, 0, LARGO, alto), LARGO / 2)
    return extruir(p, T).rotate([90, 0, 0]).translate([0, y0 + T, 0])     # (a,b,c) -> (a, -c, b)


def pared_lateral(x0, ya, ha, yb, hb):
    """Marco en el plano YZ (cara en x = x0) entre dos paredes, con el canto superior inclinado."""
    contorno = Polygon([(ya, 0), (yb, 0), (yb, hb), (ya, ha)])
    hueco = contorno.buffer(-MARCO, join_style=2)
    p = contorno.difference(hueco) if not hueco.is_empty else contorno
    return extruir(p, T).rotate([90, 0, 90]).translate([x0, 0, 0])       # (a,b,c) -> (c, a, b)


def base():
    contorno = box(0, -PESTANA, LARGO, FONDO + PESTANA).buffer(-R_BASE, join_style=2).buffer(R_BASE, 64)
    # panal con punta de lado (como la base del original) solo bajo los compartimentos, sin tocar las paredes
    zonas = unary_union([box(MARCO, y + T + 1, LARGO - MARCO, y + T + HUECO - 1) for y in Y_PAREDES[:-1]])
    return extruir(contorno.difference(panal(zonas, False, (LARGO / 2, 0))), T_BASE)


def organizador():
    piezas = [base()] + [pared_frontal(y, h) for y, h in zip(Y_PAREDES, ALTOS)]
    if LATERALES:
        for k in range(len(Y_PAREDES) - 1):
            ya, yb = Y_PAREDES[k] + T - 0.01, Y_PAREDES[k + 1] + 0.01
            for x0 in (0.0, LARGO - T):
                piezas.append(pared_lateral(x0, ya, ALTOS[k], yb, ALTOS[k + 1]))
    return m3.Manifold.batch_boolean(piezas, m3.OpType.Add)


def usar(variante):
    globals().update(variante); derivadas()


if __name__ == "__main__":
    import sys
    if "--economico" in sys.argv:
        usar(ECONOMICO)
    SALIDA.mkdir(exist_ok=True)
    me = organizador().to_mesh()
    tm = trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)
    tm.apply_translation(-tm.bounds[0])
    tm.export(SALIDA / f"{NOMBRE}.stl")
    print(f"{NOMBRE}: {tm.extents.round(1)} mm, {tm.volume / 1000:.1f} cm³, estanca={tm.is_watertight}")
