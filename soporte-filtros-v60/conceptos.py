"""Soporte de filtros V60 02 — 3 direcciones de diseño (solo presentación).

La forma nace del propio filtro: aplanado es un abanico de ~90° (V60 02: lado ~118 mm,
sin medir aún); abierto, un cono de 60°.

  A  Uve      — dos raíles en V que abrazan solo los bordes del filtro; el papel queda a la vista
  B  Abanico  — placa con la silueta del filtro, inclinada 15°, labio delantero bajo y
                21 nervios radiales detrás (el motivo de las aletas de la Meseta)
  C  Cono     — medio cono de 60° (la forma del gotero) que guarda los filtros ya abiertos

NO son piezas para imprimir todavía: sin verificar voladizos, limpieza ni laminado.
Uso: python3 soporte-filtros-v60/conceptos.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection, OpType

RAIZ = Path(__file__).resolve().parent.parent
_s = importlib.util.spec_from_file_location("ib", RAIZ / "ideas-barista/conceptos.py")
ib = importlib.util.module_from_spec(_s); _s.loader.exec_module(ib)
ib.OUT = Path(__file__).parent / "conceptos"
losa, cil, revolver, guardar = ib.losa, ib.cil, ib.revolver, ib.guardar
union = lambda ms: Manifold.batch_boolean(list(ms), OpType.Add)

R_F, ANG_F = 118.0, 91.0     # filtro V60 02 aplanado (a medir)
PILA = 10.0                  # ~100 filtros
INCL = 15.0                  # inclinación hacia atrás


def sector(R=R_F, ang=ANG_F, n=96):
    a = np.radians(ang / 2)
    t = np.linspace(np.pi / 2 - a, np.pi / 2 + a, n)
    return CrossSection([[(0.0, 0.0)] + [(R * np.cos(u), R * np.sin(u)) for u in t]])


def bajo(y):
    """Semiplano y < y (como sección grande)."""
    return CrossSection.square([600, y + 300]).translate([-300, -300])


def de_pie(cs, grosor, y0=0.0):
    """Sección XY → placa vertical en XZ (Y de la sección = altura), grosor hacia +Y desde y0."""
    return cs.extrude(grosor).rotate([90, 0, 0]).translate([0, y0 + grosor, 0])


def inclinar(m, z_suelo):
    m = m.rotate([-INCL, 0, 0])
    return m.translate([0, 0, z_suelo - m.bounding_box()[2]])


def a_uve():
    S = sector()
    banda = (S.offset(7) - S.offset(-6)) ^ bajo(78)
    ranura = S.offset(1.0)
    canal = de_pie(banda, PILA + 10, -5) - de_pie(ranura, PILA + 2, -1)
    base = losa(118, 52, 6, 24, bisel=1.5)
    canal = canal.rotate([-INCL, 0, 0])
    dz = 1.5 - canal.bounding_box()[2]
    canal = canal.translate([0, 0, dz])
    filtros = de_pie(S, PILA, 0).rotate([-INCL, 0, 0]).translate([0, 0, dz])
    return base + canal, filtros


def b_abanico():
    S = sector()
    placa = de_pie(S.offset(9) ^ bajo(R_F + 4), 5, -5)
    labio = de_pie(S.offset(9) ^ bajo(46), 4, PILA + 2)
    fondo = de_pie((S.offset(9) - S.offset(0.8)) ^ bajo(46), PILA + 2, 0)
    nerv = []
    for k in range(21):
        a = np.radians(-ANG_F / 2 + 4 + (ANG_F - 8) * k / 20)
        n = CrossSection.square([1.6, R_F - 22]).translate([-0.8, 14]).rotate(np.degrees(-a))
        nerv.append(de_pie(n, 2.0, -7))
    # construido con el filtro en +Y; se refleja para que el filtro quede delante (−Y, hacia quien lo usa)
    cuerpo = (placa + labio + fondo + union(nerv)).mirror([0, 1, 0])
    cuerpo = cuerpo.rotate([-INCL, 0, 0])
    dz = 6 - 0.5 - cuerpo.bounding_box()[2]
    cuerpo = cuerpo.translate([0, 0, dz])
    bb = cuerpo.bounding_box()
    base = losa(150, 70, 6, 14, bisel=1.5).translate([0, (bb[1] + bb[4]) / 2, 0])
    filtros = de_pie(S, PILA, 0.6).mirror([0, 1, 0]).rotate([-INCL, 0, 0]).translate([0, 0, dz])
    return base + cuerpo, filtros


def c_cono():
    # cono de 60° (semiángulo 30°): r = z·tan30
    t = np.tan(np.radians(30))
    alto, pared = 100.0, 3.5
    r_ext = lambda z: (z + 9) * t + pared
    r_int = lambda z: (z + 9) * t
    perfil = [(0, 0), (r_ext(0), 0)] + [(r_ext(z), z) for z in (alto,)] + [(r_int(alto), alto), (r_int(4), 4), (0, 4)]
    cono = revolver(perfil)
    # medio cono trasero + aro delantero de 26 mm
    mitad = Manifold.cube([300, 300, 300]).translate([-150, 0, -10])
    aro = Manifold.cube([300, 300, 26]).translate([-150, -300, -10])
    cuna = cono ^ (mitad + aro)
    pie = revolver([(0, 0), (34, 0), (36, 2), (36, 5), (34, 7), (0, 7)])
    # filtros abiertos, anidados
    f = revolver([(0, 4.2), (r_int(4.2) - 0.4, 4.2), (r_int(alto + 4) - 0.4, alto + 4),
                  (r_int(alto + 4) - 6, alto + 4), (r_int(10) - 6, 10), (0, 10)])
    cuna = cuna.translate([0, 0, 6]); f = f.translate([0, 0, 6])
    giro = lambda m: m.rotate([-INCL, 0, 0])
    return pie + giro(cuna).translate([0, 0, 1.0]), giro(f).translate([0, 0, 1.0])


def main():
    for nombre, fn in (("A_uve", a_uve), ("B_abanico", b_abanico), ("C_cono", c_cono)):
        p, f = fn(); guardar(nombre, p, f)


if __name__ == "__main__":
    main()
