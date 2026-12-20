"""Pedestal para la base de la tetera eléctrica, con cajón — 3 conceptos (solo presentación).

La base eléctrica se asienta en un rebaje de la tapa (no se desliza) y el cable sale por
una ranura trasera. El cajón guarda los filtros planos (V60 02 / UFO, ~170 mm de ancho).
NO son piezas para imprimir: la base eléctrica es genérica (Ø170) hasta medir la del
usuario; sin verificar voladizos, limpieza ni laminado.

Impresión prevista (para el concepto elegido): carcasa tumbada sobre la cara trasera
(la boca del cajón queda arriba: sin puentes largos ni soportes) y cajón de pie.

  A  Pedestal        — un cajón para filtros
  B  Pedestal doble  — dos cajones: V60 02 arriba, UFO abajo
  C  Pedestal lateral— un cajón + hueco vertical para cuchara, termómetro y brocha

Uso: python3 base-tetera/conceptos.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection

RAIZ = Path(__file__).resolve().parent.parent
_s = importlib.util.spec_from_file_location("ib", RAIZ / "ideas-barista/conceptos.py")
ib = importlib.util.module_from_spec(_s); _s.loader.exec_module(ib)
losa, cil, revolver, tetera, a_tri = ib.losa, ib.cil, ib.revolver, ib.tetera, ib.a_tri

OUT = Path(__file__).parent / "conceptos"

# --- medidas (mm) -----------------------------------------------------------------
BASE_D, BASE_H = 170.0, 18.0          # base eléctrica genérica: MEDIR la real
REBAJE = 3.0                          # profundidad del asiento de la base
ANCHO, FONDO = 210.0, 200.0
PARED, SUELO = 3.0, 3.0
CAJON_W, CAJON_D, CAJON_H = 186.0, 190.0, 38.0   # hueco del cajón (boca)
JUEGO = 0.4                           # holgura por lado del cajón
TAPA = 14.0                           # espesor sobre el cajón (incluye el rebaje)
SALIDA = 75.0                         # cuánto se ve el cajón abierto en el render


def caja(ancho, alto, n_cajones, cubo=False):
    pieza = losa(ancho, FONDO, alto, 10).translate([0, FONDO / 2, 0])
    x_caj = -(ancho - ANCHO) / 2 if cubo else 0.0
    zs = [SUELO + i * (CAJON_H + PARED) for i in range(n_cajones)]
    for z in zs:
        pieza -= Manifold.cube([CAJON_W, CAJON_D + 1, CAJON_H]).translate([x_caj - CAJON_W / 2, -1, z])
    pieza -= cil(BASE_D / 2 + 1, REBAJE + 1, alto - REBAJE, x_caj, FONDO / 2)          # asiento
    pieza -= Manifold.cube([14, FONDO / 2, 8]).translate([x_caj - 7, FONDO / 2, alto - 8])  # salida de cable
    if cubo:  # hueco vertical abierto arriba, a la derecha
        pieza -= losa(30, 150, alto, 6).translate([ancho / 2 - 22, FONDO / 2 + 10, SUELO + 6])
    return pieza, x_caj, zs


def cajon(x, z, y_abierto):
    w, d, h = CAJON_W - 2 * JUEGO, CAJON_D - 4, CAJON_H - 2 * JUEGO
    c = Manifold.cube([w, d, h]).translate([-w / 2, 0, 0])
    c -= Manifold.cube([w - 4.8, d - 4.8, h]).translate([-(w - 4.8) / 2, 2.4, 2.4])
    frente = losa(w + 6, 6, h + 3, 2.5, bisel=1.0).translate([0, -3 + 1.5, -1.5])
    frente -= Manifold.cylinder(20, 18, 18, 96).rotate([-90, 0, 0]).translate([0, -10, h + 11.5])  # tirador cóncavo
    c = c + frente
    return c.translate([x, JUEGO - y_abierto, z + JUEGO])


def filtros(x, z, y_abierto):
    """Pila de filtros V60 02 aplanados tumbada en el cajón."""
    a = np.radians(45.5); t = np.linspace(np.pi / 2 - a, np.pi / 2 + a, 48)
    pts = [(0.0, 0.0)] + [(118 * np.cos(u), 118 * np.sin(u)) for u in t]
    s = CrossSection([pts]).extrude(10).translate([x, 22 - y_abierto, z + JUEGO + 2.4])
    return s


def montar(nombre, ancho, n, cubo=False):
    alto = SUELO + n * CAJON_H + (n - 1) * PARED + TAPA
    pieza, xc, zs = caja(ancho, alto, n, cubo)
    cajones = Manifold()
    for i, z in enumerate(zs):
        cajones += cajon(xc, z, SALIDA if i == n - 1 else 0.0)
    prop = ib.Manifold()
    prop += filtros(xc, zs[-1], SALIDA)
    base = revolver([(0, 0), (BASE_D / 2, 0), (BASE_D / 2, BASE_H - 4), (BASE_D / 2 - 5, BASE_H), (0, BASE_H)])
    base = base.translate([xc, FONDO / 2, alto - REBAJE])
    cable = ib.tubo([(xc, FONDO / 2 + 80, alto - REBAJE + 4), (xc, FONDO / 2 + 100, alto - 4),
                     (xc, FONDO + 30, alto - 4), (xc, FONDO + 70, 3)], 2.5)
    prop += base + cable + tetera(alto - REBAJE + BASE_H).translate([xc, FONDO / 2, 0])
    if cubo:
        prop += ib.tubo([(ancho / 2 - 7, FONDO / 2 - 40, SUELO + 10), (ancho / 2 - 7, FONDO / 2 - 46, alto + 55)], 4)
        prop += ib.tubo([(ancho / 2 - 7, FONDO / 2 + 30, SUELO + 10), (ancho / 2 - 9, FONDO / 2 + 25, alto + 70)], 2.0)
    OUT.mkdir(exist_ok=True)
    a_tri(pieza).export(OUT / f"{nombre}_carcasa.stl")
    a_tri(cajones).export(OUT / f"{nombre}_cajon.stl")
    a_tri(prop).export(OUT / f"{nombre}_atrezo.stl")
    t = a_tri(pieza)
    print(f"{nombre}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm, carcasa {t.volume/1000:.0f} cm³, "
          f"cajones {a_tri(cajones).volume/1000:.0f} cm³, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}")


def main():
    montar("A_pedestal", ANCHO, 1)
    montar("B_pedestal_doble", ANCHO, 2)
    montar("C_pedestal_lateral", 250.0, 1, cubo=True)


if __name__ == "__main__":
    main()
