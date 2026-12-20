"""Ideas de accesorio para barista — 4 conceptos para elegir (solo presentación).

NO son piezas para imprimir: medidas orientativas, sin verificar voladizos, limpieza
ni laminado. El atrezo (tetera, gotero, taza, portafiltro) es genérico y solo da escala.

  A  Descanso de tetera  — base con 21 nervios (como las aletas de la Meseta) donde se deja
                           la tetera de cuello de cisne entre vertidos
  B  Soporte de vertido  — puente que sostiene el gotero sobre la taza, encima de la báscula
  C  Bandeja de dosis    — cuenco para pesar los granos de una dosis, con pico para la tolva
  D  Estación de tampeo  — cuna que deja el portafiltro nivelado para distribuir y tampear

Salidas en ideas-barista/conceptos/: <X>_pieza.stl y <X>_atrezo.stl (mismo sistema de coordenadas).
Uso: python3 ideas-barista/conceptos.py
"""
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection

OUT = Path(__file__).parent / "conceptos"
SEG = 96


# ---------- utilidades ----------------------------------------------------------
def rrect(w, d, r):
    return CrossSection.square([w - 2 * r, d - 2 * r]).offset(r, quality=48).translate([-w / 2 + r, -d / 2 + r])


def losa(w, d, h, r, bisel=1.2):
    bajo = rrect(w, d, r).extrude(h - bisel)
    tapa = Manifold.batch_hull([rrect(w, d, r).extrude(0.01).translate([0, 0, h - bisel - 0.01]),
                                rrect(w - 2 * bisel, d - 2 * bisel, r - bisel).extrude(0.01).translate([0, 0, h - 0.01])])
    return bajo + tapa


def cil(r, h, z=0.0, x=0.0, y=0.0, r2=None):
    return Manifold.cylinder(h, r, r if r2 is None else r2, SEG).translate([x, y, z])


def revolver(pts):
    """Perfil (r, z) → sólido de revolución alrededor de Z."""
    return CrossSection([[(float(r), float(z)) for r, z in pts]]).revolve(SEG)


def tubo(puntos, r0, r1=None):
    """Tubo por cadena de esferas (hull entre consecutivas)."""
    r1 = r0 if r1 is None else r1
    n = len(puntos)
    esf = [Manifold.sphere(r0 + (r1 - r0) * i / (n - 1), 24).translate(list(p)) for i, p in enumerate(puntos)]
    return Manifold.batch_boolean([Manifold.batch_hull([esf[i], esf[i + 1]]) for i in range(n - 1)],
                                  __import__("manifold3d").OpType.Add)


def bezier(p0, p1, p2, p3, n=16):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def a_tri(m):
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


def guardar(nombre, pieza, atrezo):
    OUT.mkdir(exist_ok=True)
    t = a_tri(pieza); t.export(OUT / f"{nombre}_pieza.stl")
    a_tri(atrezo).export(OUT / f"{nombre}_atrezo.stl")
    b = t.bounds
    print(f"{nombre}: {b[1][0]-b[0][0]:.0f} × {b[1][1]-b[0][1]:.0f} × {b[1][2]-b[0][2]:.0f} mm, "
          f"{t.volume/1000:.0f} cm³, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}")


# ---------- atrezo genérico -------------------------------------------------------
def tetera(z0):
    """Tetera de cuello de cisne genérica (base Ø140)."""
    cuerpo = revolver([(0, 0), (68, 0), (70, 4), (70, 95), (64, 108), (40, 116), (0, 116)])
    tapa = revolver([(0, 116), (40, 116), (36, 124), (20, 129), (0, 130)]) + cil(7, 12, 128) + cil(11, 5, 138)
    pico = tubo(bezier((55, 0, 18), (120, 0, 20), (115, 0, 120), (190, 0, 150), 18), 7.0, 3.5)
    asa = tubo(bezier((-60, 0, 105), (-125, 0, 120), (-130, 0, 40), (-66, 0, 30), 18), 8.0)
    return (cuerpo + tapa + pico + asa).translate([0, 0, z0])


def gotero(z0):
    """Gotero cónico 60° genérico: disco base Ø100 + cono."""
    base = cil(50, 5, 0)
    cono = revolver([(0, 5), (30, 5), (62, 85), (66, 90), (59, 90), (27, 9), (0, 9)])
    asa = Manifold.cube([30, 10, 40]).translate([60, -5, 30])
    salida = cil(10, 8, -8)
    return (base + cono + asa + salida).translate([0, 0, z0])


def taza():
    return revolver([(0, 0), (40, 0), (42, 95), (38, 95), (36, 4), (0, 4)]) + \
        tubo(bezier((40, 0, 75), (70, 0, 78), (70, 0, 28), (40, 0, 25), 12), 5.0)


def portafiltro(z0):
    """Portafiltro 58 mm genérico: grupo Ø72 con orejetas, mango y caños."""
    cesta = revolver([(0, 0), (36, 0), (36, 26), (33, 26), (31, 4), (0, 4)])
    orejas = Manifold.cube([86, 10, 6], True).translate([0, 0, 22])
    mango = tubo(bezier((34, 0, 13), (80, 0, 10), (130, 0, 0), (175, 0, -8), 10), 11.0, 13.0)
    canos = cil(9, 14, -14) + cil(4, 8, -20, 6) + cil(4, 8, -20, -6)
    return (cesta + orejas + mango + canos).translate([0, 0, z0])


# ---------- conceptos -----------------------------------------------------------------
def a_descanso():
    R, H = 78.0, 9.0
    base = revolver([(0, 0), (R - 2, 0), (R, 2), (R, H - 1.5), (R - 1.5, H), (R - 8, H), (R - 8, H - 3), (0, H - 3)])
    nervios = []
    for k in range(21):
        n = Manifold.cube([R - 24, 2.4, 7]).translate([16, -1.2, H - 3])
        n = Manifold.batch_hull([n, Manifold.cube([R - 30, 1.2, 0.01]).translate([19, -0.6, H + 3.99])])
        nervios.append(n.rotate([0, 0, 360 * k / 21]))
    pieza = base + Manifold.batch_boolean(nervios, __import__("manifold3d").OpType.Add)
    return pieza, tetera(H + 4)


def b_soporte():
    alto, ancho = 112.0, 130.0
    pata = lambda x: losa(14, 110, alto, 6).rotate([0, 0, 0]).translate([x, 0, 0])
    puente = losa(ancho + 14, 110, 10, 14).translate([0, 0, alto - 10])
    pieza = pata(-ancho / 2) + pata(ancho / 2) + puente
    pieza -= cil(31, 30, alto - 20)            # paso para la salida del gotero
    pieza -= cil(51, 3, alto - 2.5)            # asiento rebajado del disco del gotero
    return pieza, gotero(alto - 2.5) + taza()


def c_bandeja():
    def planta(ins):
        a = CrossSection.circle(38 - ins, SEG).translate([-22, 0])
        b = CrossSection.circle(13 - ins, SEG).translate([48, 0])
        return CrossSection.batch_hull([a, b])
    ext = Manifold.batch_hull([planta(4).extrude(0.01), planta(0).extrude(0.01).translate([0, 0, 22])])
    int_ = Manifold.batch_hull([planta(6.5).extrude(0.01).translate([0, 0, 2.4]),
                                planta(2.2).extrude(0.01).translate([0, 0, 22.5])])
    return ext - int_, Manifold()


def d_tampeo():
    alto = 42.0
    pieza = losa(96, 112, alto, 16)
    pieza -= cil(37, 30, alto - 18)                       # cuna del grupo del portafiltro
    pieza -= Manifold.cube([90, 26, 30]).translate([0, -13, alto - 18])  # salida del mango
    pieza -= cil(14, alto, 4)                             # pozo para los caños
    pieza -= Manifold.cube([50, 8, 2]).translate([-25, -4, alto - 20]).rotate([0, 0, 90])  # orejetas
    return pieza, portafiltro(alto - 18 + 0.2)


def main():
    a, ta = a_descanso(); guardar("A_descanso_tetera", a, ta)
    b, tb = b_soporte(); guardar("B_soporte_vertido", b, tb)
    c, _ = c_bandeja(); guardar("C_bandeja_dosis", c, cil(0.5, 0.5, 0))  # sin atrezo (el render no lo usa)
    d, td = d_tampeo(); guardar("D_estacion_tampeo", d, td)


if __name__ == "__main__":
    main()
