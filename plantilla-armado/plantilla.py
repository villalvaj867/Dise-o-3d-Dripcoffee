"""Plantilla de armado para melamina de 15 mm: esquinero L (×4) y conector T (×2). No es de Dripcoffee.
Canal en U con placa de fondo: el canto del tablero entra por el frente y la pieza lo sujeta a 90° mientras se atornilla.
Se imprime con la placa en la cama y las paredes hacia arriba: 0 voladizos, sin soportes.
  · Las caras interiores de las paredes EXTERIORES son la referencia de la escuadra (rectas, sin nada encima).
  · Las paredes interiores llevan topes de presión de 0,5 mm que empujan el tablero contra la referencia.
  · Rombos del fondo: se ve si la junta cerró. Rombos de las paredes exteriores: eje del tornillo del tablero que llega a tope.
Uso: python3 plantilla.py [carpeta] [clave=valor ...] → stl/ y step/"""
import sys
from pathlib import Path
from build123d import *

P = dict(
    tablero=15.0,   # grosor nominal
    canal=15.6,     # ancho libre del canal; entre topes quedan 15,1
    tope=0.5,       # lo que asoma cada tope de presión
    pared=5.2,      # hueca: dos pieles de 2 líneas con relleno en medio (ver fem.py)
    fondo=3.28,     # 12 capas, maciza: con relleno en medio, la raíz de la pared quedaba en voladizo (ver construir.sh)
    prof=19.6,      # lo que entra el canto del tablero (70 capas de 0,28)
    brazo=60.0,     # largo exterior de cada brazo de la L
    largo_t=100.0,  # largo de la T
    alto_t=60.0,     # alto de la T
    r_ext=5.0, r_int=10.0, r_punta=4.0, cha=1.0, pie=0.5, rombo=4.0)


def caja(x0, x1, y0, y1, z0, z1): return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def tope(p, x, y, hacia):
    """Tope de presión: costilla vertical de 1 mm de cresta, con rampa de entrada en la boca; (x, y) en la cara, `hacia` = dirección al canal.
    Es larga en altura a propósito: cuanto más larga, menos se ladea el tablero (una corta dejaba caer la repisa 8 mm a 300 mm)."""
    n = Vector(*hacia, 0); t = Vector(-hacia[1], hacia[0], 0); f, h = p["fondo"], p["prof"]
    base, cresta = (f + 3.8, f + h - .9), (f + 7, f + h - 4.1)
    pl = lambda d, z: Plane(origin=Vector(x, y, sum(z) / 2) + n * d, x_dir=t, z_dir=n)
    return loft([pl(-.3, base) * Rectangle(3.4, base[1] - base[0]), pl(p["tope_h"], cresta) * Rectangle(1.0, cresta[1] - cresta[0])])


def rombo(p, x, y, z, eje, largo=12):
    r = p["rombo"]; s = Polyline((r, 0), (0, r), (-r, 0), (0, -r), close=True)
    pl = {"z": Plane.XY, "x": Plane.YZ, "y": Plane.XZ}[eje]
    return Pos(x, y, z) * extrude(pl * make_face(s), largo / 2, both=True)


def acabado(p, s, puntas, ext, intr):
    """ext / intr: esquinas (x, y) exterior e interior; puntas: extremos de brazo (caras a las que mira cada uno)."""
    H = p["fondo"] + p["prof"]; v = s.edges().filter_by(Axis.Z)
    en = lambda e, q: abs(e.center().X - q[0]) < .01 and abs(e.center().Y - q[1]) < .01
    s = fillet([e for e in v if any(en(e, q) for q in intr)], p["r_int"], ) if intr else s
    v = s.edges().filter_by(Axis.Z); e_ = [e for e in v if any(en(e, q) for q in ext)]
    if e_: s = fillet(e_, p["r_ext"])
    # esquina alta de cada pared, vista de lado (como en la foto)
    for eje, val in puntas:
        o = Axis.Y if eje == "X" else Axis.X
        es = [e for e in s.edges().filter_by(o) if abs(getattr(e.center(), eje) - val) < .01 and abs(e.center().Z - H) < .01]
        s = fillet(es, p["r_punta"])
    s = chamfer(s.faces().sort_by(Axis.Z)[-1].edges() if len(s.faces().filter_by(Plane.XY).group_by(Axis.Z)[-1]) == 1
                else [e for f in s.faces().filter_by(Plane.XY).group_by(Axis.Z)[-1] for e in f.edges() if not any(abs(getattr(e.center(), a) - (v - p["r_punta"] * (1 if v > 0 else -1))) < .01 for a, v in puntas)], p["cha"])
    return chamfer(s.faces().filter_by(Plane.XY).group_by(Axis.Z)[0][0].outer_wire().edges(), p["pie"])


def esquinero(p):
    t, c, f = p["pared"], p["canal"], p["fondo"]; H = f + p["prof"]; a = p["brazo"] - t; k = c + t
    s = caja(-t, k, -t, a, 0, H) + caja(-t, a, -t, k, 0, H)
    s -= caja(0, c, 0, a + 9, f, H + 9); s -= caja(0, a + 9, 0, c, f, H + 9)
    s = acabado(p, s, [("X", a), ("Y", a)], [(-t, -t)], [(k, k)])
    for u in (k + 2, a - 7):
        s += tope(p, c, u, (-1, 0)); s += tope(p, u, c, (0, -1))
    m = p["tablero"]; zr = f + p["prof"] * .42
    for x, y, z, e in ((m / 2, m, 0, "z"), (m, m / 2, 0, "z"), (-t, m / 2, zr, "x"), (m / 2, -t, zr, "y")): s -= rombo(p, x, y, z, e)
    return s


def conector(p):
    t, c, f = p["pared"], p["canal"], p["fondo"]; H = f + p["prof"]; L = p["largo_t"] / 2; a = p["alto_t"] - t; k = c + t; w = c / 2
    s = caja(-L, L, -t, k, 0, H) + caja(-w - t, w + t, -t, a, 0, H)
    s -= caja(-L - 9, L + 9, 0, c, f, H + 9); s -= caja(-w, w, 0, a + 9, f, H + 9)
    s = acabado(p, s, [("X", L), ("X", -L), ("Y", a)], [], [(w + t, k), (-w - t, k)])
    for u in (w + t + 2, L - 7):
        for q in (-1, 1): s += tope(p, q * u, c, (0, -1))
    for v in (k + 2, a - 7):                                   # en el pie los dos lados aprietan la mitad: el tablero queda centrado
        for q in (-1, 1): s += tope({**p, "tope_h": p["tope"] / 2}, q * w, v, (-q, 0))
    m = p["tablero"]; zr = f + p["prof"] * .42
    for x, y, z, e in ((0, m, 0, "z"), (0, -t, zr, "y")): s -= rombo(p, x, y, z, e)
    return s


def piezas(**kw):
    p = {**P, **kw}; p["tope_h"] = p["tope"]
    return {"esquinero_L": esquinero(p), "conector_T": conector(p)}


if __name__ == "__main__":
    D = Path(sys.argv[1]) if len(sys.argv) > 1 and "=" not in sys.argv[1] else Path(__file__).parent
    kw = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a)}
    for d in ("stl", "step"): (D / d).mkdir(parents=True, exist_ok=True)
    for n, s in piezas(**kw).items():
        s = s.solids()[0] if len(s.solids()) == 1 else s
        export_stl(s, str(D / "stl" / f"{n}.stl"), tolerance=.01, angular_tolerance=.15); export_step(s, str(D / "step" / f"{n}.step"))
        b = s.bounding_box(); print(f"{n}: {b.size.X:.1f} × {b.size.Y:.1f} × {b.size.Z:.1f} mm · {s.volume / 1000:.2f} cm³ · cuerpos {len(s.solids())} · válido {s.is_valid}")
