"""Cuna de filtros V60 para HexaOrden — modelo final (elegida y agrandada por el usuario, 2026-12-23).

Pieza: `filtros_v60.l2_cuna_grande()` (lados 82, frente 62, 2 anclajes en columnas vecinas, espalda 72).
Salida en orientación de impresión (de pie, como se usa: y de uso → z de impresión; z de uso → −y):
  stl/cuna_v60.stl                pieza
  stl/cuna_v60_bloqueo_*.stl      bloqueadores de soporte dentro de las ranuras de cada anclaje (guía §8)
  stl/cuna_v60_uso*.stl           pieza, panel y filtros colgados, con la vertical en z (para renders)
Comprueba además el camino de montaje de la guía (§10): colgada, 5 mm arriba, acercar desde 12 mm, bajar.

AVISO: el anclaje es la reconstrucción de `conceptos.py` con las medidas de la guía v0.4; el CAD original
(`hexaorden/cad/hexaorden_cad.py`, H.anclaje / H.verify) no está en este repo.
"""
import importlib.util
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold

D = Path(__file__).parent
_s = importlib.util.spec_from_file_location("fv", D.parent / "filtros_v60.py")
fv = importlib.util.module_from_spec(_s); _s.loader.exec_module(fv)
c1, c2 = fv.c1, fv.c2
COL, Y0 = c1.COL, fv.Y0
ANCLAJES = (-COL, COL)
A_IMPRESION = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]], float)   # (x, y, z) → (x, −z, y)


def a_tri(m):
    return c1.ib.a_tri(m)


def bloqueadores():
    """Guía §8: x ±8 de cada anclaje; y −15 a 3,6 y y ≤ −21; z −4,15 a −0,05."""
    out = []
    for x in ANCLAJES:
        for y0, y1 in ((-15.0, 3.6), (Y0 - 0.5, -21.0)):
            out.append(Manifold.cube([16, y1 - y0, 4.1]).translate([x - 8, y0, -4.15]))
    return out


def montaje(p, pan):
    """Choques (mm³) en cada paso del camino de montaje de la guía, pasos de 0,5 mm."""
    pasos = [(0, 0, 0)] + [(0, dy, 0) for dy in np.arange(0.5, 5.01, 0.5)] + \
            [(0, 5, dz) for dz in np.arange(0.5, 12.01, 0.5)]
    return max(round((p.translate(list(t)) ^ pan).volume(), 3) for t in pasos)


def main():
    pieza, filtros = fv.l2_cuna_grande()
    sx, sy = c1.lugar(5, 3, True)
    pan = c1.panel(11, 8).translate([-sx, -sy, 0])
    vol, isl = c2.revisar_impresion(pieza)
    t = a_tri(pieza)
    print(f"cuna: {t.extents.round(1).tolist()} mm, {t.volume / 1000:.1f} cm³ ≈ {t.volume / 1000 * 1.27:.0f} g macizo, "
          f"estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}, voladizo>45° {vol} mm², islas {isl}")
    print(f"montaje (máx. choque en el camino): {montaje(pieza, pan)} mm³ · atrezo∩pieza {round((filtros ^ pieza).volume(), 2)}")
    bl = bloqueadores()
    print("bloqueadores ∩ pieza:", [round((b ^ pieza).volume(), 2) for b in bl], "mm³ (solape con el cuello del anclaje reconstruido: un bloqueador solo impide soporte)")
    for nom, mm in (("uso", pieza), ("uso_filtros", filtros), ("uso_panel", pan)):    # para renders (z arriba)
        a_tri(mm.transform(A_IMPRESION)).export(D / f"stl/cuna_v60_{nom}.stl")
    a_tri(pieza.transform(A_IMPRESION)).export(D / "stl/cuna_v60.stl")
    for k, b in enumerate(bl):
        a_tri(b.transform(A_IMPRESION)).export(D / f"stl/cuna_v60_bloqueo_{k + 1}.stl")


if __name__ == "__main__":
    main()
