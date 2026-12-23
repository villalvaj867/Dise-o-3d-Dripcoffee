"""Tope de seguro para la cuna V60 (HexaOrden): clip de una pieza en la celda central (x = 0), encima de la
espalda. La cuna necesita subir 3,85 mm para soltarse (traslape uña/alma, guía §2); el tope la frena antes.

Ejes de la guía (x, y, z). Se imprime sobre la cara frontal (z guía 4,8 = cama), sin soportes; la pata flexible
trabaja en el plano de las capas.
  - cuerpo rígido con la forma de la celda; por delante baja hasta 0,3 mm de la espalda de la cuna (y 14);
  - columna rígida (derecha) hasta 0,3 mm del alma de arriba: es lo que frena la cuna;
  - pata flexible que sigue el contorno de la celda, con un diente a 45° detrás del alma de arriba;
  - lengüeta: asoma sobre el frente de la cuna (y 43,3). Se aprieta hacia abajo para meterlo y para sacarlo
    (entre el tope y el frente de la cuna quedan 12 mm: no cabe el dedo para empujar más abajo).
Solo se engancha en almas HORIZONTALES (4 mm de fondo, 12 mm libres entre nervaduras): los lados inclinados
de la celda son nervaduras macizas hasta la pared (figura de la pág. 10 de la guía).
"""
import importlib.util
from pathlib import Path
import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from manifold3d import Manifold, CrossSection

D = Path(__file__).parent
_s = importlib.util.spec_from_file_location("cu", D.parent / "cuna-v60/cuna_v60.py")
cu = importlib.util.module_from_spec(_s); _s.loader.exec_module(cu)

E_PETG = 1900.0                       # MPa, valor típico (sin ensayar)
YC, AP = 25.0, 9.5                    # centro y apotema de la celda central (y 15,5 a 34,5)
HOLG = 0.3                            # cuerpo rígido / celda
T = 1.4                               # espesor de la pata flexible
RECORRIDO = 2.3                       # hueco libre bajo la pata
Z0, Z1, Z_F, Z_T = 4.8, 0.2, -7.8, -4.1   # cara frontal, cara contra el panel, fondo, inicio del diente en el alma
TRASLAPE = 1.1                        # diente detrás del alma
X_FIN = 2.4                           # extremo libre de la pata
X_DIE = -0.4                          # el diente va solo en la punta (X_DIE a X_FIN), donde más baja la pata
HOLG_COL = 1.1                        # hueco pata / columna
Y_PAD = 50.0


def hexa(ap):
    r = ap / np.cos(np.pi / 6)
    return Polygon([(r * np.cos(a), YC + r * np.sin(a)) for a in np.radians(np.arange(0, 360, 60))])


def eje():
    v = (AP - .4 - T / 2) / np.cos(np.pi / 6); h = v / 2; k = AP - .4 - T / 2
    ini = np.array([-h, YC - k]); esq = np.array([-v, YC])
    pts = [tuple(ini + (esq - ini) * .35), tuple(esq), (-h, YC + k), (X_FIN - T / 2, YC + k)]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):            # esquinas redondeadas
        a, b, c = map(np.array, (a, b, c)); u = (a - b) / np.linalg.norm(a - b); w = (c - b) / np.linalg.norm(c - b)
        out += [tuple(b + u * 2.2 * (1 - t) ** 2 + w * 2.2 * t ** 2) for t in np.linspace(0, 1, 12)]
    return LineString(out + [pts[-1]])


def perfiles():
    """(x, y): rígido y flexible, dentro de la celda y delante del panel."""
    L = eje(); pata = L.buffer(T / 2)
    y_leg = YC + AP - .4 - T                              # cara de abajo de la pata
    # zona de la pata y su recorrido: todo lo que queda a la izquierda y arriba
    hueco = LineString(list(L.coords)[2:]).buffer(T / 2 + RECORRIDO, cap_style="flat")
    fuera = Polygon(list(L.coords)[2:] + [(X_FIN, 40), (-30, 40), (-30, L.coords[2][1])])
    # al ceder, la punta baja y va hacia la derecha: la columna se retira por debajo
    xc = X_FIN + HOLG_COL
    paso = Polygon([(-4, y_leg - RECORRIDO), (4.9, y_leg - RECORRIDO), (4.9, y_leg - .5), (xc, y_leg + 1.0), (xc, 40), (-4, 40)])
    rig = hexa(AP - HOLG).difference(unary_union([hueco, fuera, paso]))
    rig = max(getattr(rig, "geoms", [rig]), key=lambda g: g.area).buffer(-.4).buffer(.4)
    raiz = LineString(list(L.coords)[:3]).buffer(T / 2)
    rig_f = unary_union([rig, box(-5.2, 14.3, 5.2, YC - AP + 1.5), 
                          Polygon([(5.6, 29), (9.0, 27), (8.6, 39.0), (6.9, 39.0), (4.6, YC + AP + .3), (xc, YC + AP - .3), (xc, y_leg + 1.0), (5.6, y_leg - .9)])]).buffer(-.6).buffer(.6)
    len_ = box(-3.0, y_leg, 1.4, Y_PAD).union(box(-4.6, Y_PAD - 4, 7.4, Y_PAD))
    len_ = len_.buffer(-1.2).buffer(1.2).buffer(1.2).buffer(-1.2)
    return rig, rig_f, pata, unary_union([pata, len_]), raiz


def une(a, b):
    p = unary_union([a, b]).buffer(.4).buffer(-.4)        # rincón de la raíz redondeado
    assert p.geom_type == "Polygon", p.geom_type
    return p


# --- Flexión: pórtico plano lineal; carga en la lengüeta, reacción del alma en el diente ---------------------
def flexion(f, en, n=160):
    L = eje(); s = np.linspace(0, L.length, n); P = np.array([L.interpolate(v).coords[0] for v in s])
    b = Z0 - Z_F; N = 3 * n; K = np.zeros((N, N)); A, I = b * T, b * T ** 3 / 12
    for i in range(n - 1):
        d = P[i + 1] - P[i]; l = np.hypot(*d); c, sn = d / l; e, g = E_PETG * A / l, E_PETG * I / l ** 3
        k = np.array([[e, 0, 0, -e, 0, 0], [0, 12*g, 6*g*l, 0, -12*g, 6*g*l], [0, 6*g*l, 4*g*l*l, 0, -6*g*l, 2*g*l*l],
                      [-e, 0, 0, e, 0, 0], [0, -12*g, -6*g*l, 0, 12*g, -6*g*l], [0, 6*g*l, 2*g*l*l, 0, -6*g*l, 4*g*l*l]])
        R = np.zeros((6, 6))
        for o in (0, 3): R[o:o+3, o:o+3] = [[c, sn, 0], [-sn, c, 0], [0, 0, 1]]
        q = slice(3 * i, 3 * i + 6); K[q, q] += R.T @ k @ R
    F = np.zeros(N); j = int(np.argmin(np.hypot(*(P - en).T)))
    F[3*j:3*j+3] = f[0], f[1], (en[0] - P[j, 0]) * f[1] - (en[1] - P[j, 1]) * f[0]
    U = np.zeros(N); U[3:] = np.linalg.solve(K[3:, 3:], F[3:]); U = U.reshape(-1, 3)
    eps = np.max(np.abs(np.diff(U[:, 2])) / np.hypot(*np.diff(P, axis=0).T)) * T / 2
    return P, U, eps


def mueve(P, U, x, y):
    i = np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - y)); d = np.array([x, y]) - P[i]
    return U[i, 0] - U[i, 2] * d[1], U[i, 1] + U[i, 2] * d[0]


def ceder(en, baja):
    """Fuerza vertical en `en` para que TODO el diente baje al menos `baja`."""
    P, U, e = flexion((0, -1), en); yd = YC + AP + TRASLAPE
    k = -baja / max(mueve(P, U, x, yd)[1] for x in (X_DIE, X_FIN))
    return k, e * k, P, U * k


def deforma(g, P, U):
    return Polygon([(x + a, y + b) for x, y in g.segmentize(.3).exterior.coords for a, b in [mueve(P, U, x, y)]]).buffer(0)


# --- Sólido ----------------------------------------------------------------------------------------------------
def prisma(p, z0, z1, c):
    """Extruye p entre z0 < z1 con chaflán c a 45° en los dos cantos."""
    q = p.buffer(-c, join_style="mitre")
    cs = CrossSection([np.array(orient(g, 1.0).exterior.coords[:-1]) for g in getattr(q, "geoms", [q])])
    k = Manifold.cylinder(c, c, 0, 16); k = k + k.rotate([180, 0, 0])
    return cs.extrude(z1 - z0 - 2 * c).translate([0, 0, z0 + c]).minkowski_sum(k)


def solido():
    rig, rig_f, pata, flex_f, raiz = perfiles()
    frente = prisma(une(unary_union([rig_f, raiz]), flex_f), Z1, Z0, .4)
    dentro = prisma(une(unary_union([rig, raiz]), pata), Z_F, Z1 + 1.5, .3)
    yb, yt, yd = YC + AP - .4 - .8, YC + AP, YC + AP + TRASLAPE       # diente: 45° por los dos lados
    diente = cu.c1.prisma_yz([(yb, Z_T + (yt - yb)), (yd, Z_T - TRASLAPE), (yd, Z_T - TRASLAPE - .5),
                              (yd - (Z_T - TRASLAPE - .5 - Z_F), Z_F), (yb, Z_F)], X_DIE, X_FIN)
    return (frente + dentro + diente).simplify(.004)


def main():
    rig, rig_f, pata, flex_f, raiz = perfiles(); celda = hexa(AP)
    m = solido(); t = cu.a_tri(m)
    en = (1.4, Y_PAD)
    print(f"pata: {eje().length:.1f} mm de largo × {T}")
    for nom, donde in (("apretar la lengüeta", en), ("apretar en su borde izq.", (-4, Y_PAD)), ("apretar en su borde der.", (7, Y_PAD))):
        f, e, P, U = ceder(donde, TRASLAPE + .1); d = deforma(pata, P, U)
        mn = min(mueve(P, U, x, 33.3)[1] for x in (X_DIE, X_FIN))
        print(f"  {nom}: {f:.1f} N, deformación {100*e:.2f} %, baja como mucho {-mn:.2f} (hueco {RECORRIDO}); "
              f"fuera de la celda {d.difference(celda).area:.3f} mm², sobre el cuerpo {d.intersection(rig.difference(raiz.buffer(.6))).area:.3f}")
    f, e, P, U = ceder(en, TRASLAPE + .1)
    for nom, q in (("al soltar", 1.0), ("a fondo", RECORRIDO / max(-mueve(P, U, X_FIN, 33.3)[1], 1e-9))):
        g = deforma(flex_f, P, U * q)
        print(f"  lengüeta {nom}: choque con el cuerpo por delante {g.intersection(rig_f.difference(raiz.buffer(.6))).area:.3f} mm², deformación {100*e*q:.2f} %; por dentro {deforma(pata, P, U * q).intersection(rig.difference(raiz.buffer(.6))).area:.3f} mm²")
    f, e, P, U = ceder((1.0, YC + AP + .5), TRASLAPE + .1)
    print(f"  al empujar para poner: ≈{f*np.tan(np.pi/4+np.arctan(.3)):.0f} N de frente (rozamiento 0,3), deformación {100*e:.2f} %")
    pieza, fil = cu.fv.l2_cuna_grande(); sx, sy = cu.c1.lugar(5, 3, True)
    pan = cu.c1.panel(11, 8).translate([-sx, -sy, 0]); v = lambda a, b: round((a ^ b).volume(), 3)
    # detrás del panel: nervaduras supuestas en todos los lados inclinados y en los nodos, hasta la pared (z −12)
    atras = pan.scale([1, 1, 2]).translate([0, 0, -4])
    for k in (-2, -1, 0, 1, 2):
        for j in range(-3, 9):
            x, y = k * cu.COL, 12.5 + j * 25 + (12.5 if k % 2 else 0)
            atras = atras - Manifold.cube([12, 6.02, 9]).translate([x - 6, y - 3.01, -12.9])
    print("reposo: ∩cuna", v(m, pieza), "∩panel", v(m, pan), "∩filtros", v(m, fil), "∩nervaduras", v(m, atras), "z mín", round(m.bounding_box()[2], 2), "(pared −12)")
    # subida máxima de la cuna, con el tope empujado hacia arriba por ella
    s = next(a for a in np.arange(0, 4, .05) if v(m.translate([0, a, 0]), pan) > .02) - .05
    c = next(a for a in np.arange(0, 4, .05) if v(pieza.translate([0, a, 0]), m.translate([0, s, 0])) > .02) - .05
    r = cu.c1.con_anclajes(Manifold(), cu.ANCLAJES).translate([0, c, .6])
    print(f"tope sube {s:.2f}; la cuna sube como mucho {c:.2f} mm (se suelta a 3,85); al tirar de ella ahí, retiene: {v(r, pan) > 0}")
    # quitar: pata cedida, sacar recto 12,9 mm y subir por encima del frente de la cuna
    f, e, P, U = ceder(en, TRASLAPE + .1)
    ced = prisma(une(unary_union([rig_f, raiz]), deforma(flex_f, P, U)), Z1, Z0, .4) + \
        prisma(une(unary_union([rig, raiz]), deforma(pata, P, U)), Z_F, Z1 + 1.5, .3)
    di = unary_union([deforma(box(X_DIE, 33, X_FIN, YC + AP + TRASLAPE), P, U)]); ced += prisma(di, Z_F, Z_T - .3, .1)
    amb = pan + pieza
    print("salida recta con la pata cedida, choque máx.:", max(v(ced.translate([0, 0, z]), amb) for z in np.arange(0, 8.3, .5)),
          "· luego hacia arriba:", max(v(ced.translate([0, y, 8.2]), amb) for y in np.arange(0, 32, 1.)))
    print("sin apretar, tirando recto, choca:", v(m.translate([0, 0, 1]), pan) > 0)
    imp = m.rotate([180, 0, 0]); b = imp.bounding_box(); imp = imp.translate([0, 0, -b[2]])
    cu.a_tri(imp).export(D / "stl/tope_seguro.stl")
    for n, q in (("uso_tope", m), ("uso_cuna", pieza), ("uso_panel", pan), ("uso_filtros", fil)):
        cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/{n}.stl")
    print("pieza", t.extents.round(1), f"{t.volume/1000:.2f} cm³")


if __name__ == "__main__":
    main()
