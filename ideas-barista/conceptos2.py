"""Ideas para barista de especialidad — ronda 2 (solo presentación, sin verificar para impresión).

  A  Tubos de dosis    — 7 tubos (uno por día) en un riel: cada tubo lleva una dosis pesada
                         de grano, con tapa; se vacía directo al molino single-dose
  B  Embudo 58 mm      — se apoya en el portafiltro: dosificar y remover (WDT) sin tirar café
  C  WDT con peana     — mango para 8 agujas de acupuntura 0,3 mm (compradas) + peana que las protege
  D  Estación espresso — una base para tamper, WDT, embudo y filtro de ducha (puck screen)

Atrezo genérico (portafiltro, tamper, agujas, puck screen) solo para escala.
Uso: python3 ideas-barista/conceptos2.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from manifold3d import Manifold, OpType

H = Path(__file__).parent
_s = importlib.util.spec_from_file_location("ib", H / "conceptos.py")
ib = importlib.util.module_from_spec(_s); _s.loader.exec_module(ib)
losa, cil, revolver, tubo, bezier, guardar = ib.losa, ib.cil, ib.revolver, ib.tubo, ib.bezier, ib.guardar
union = lambda ms: Manifold.batch_boolean(list(ms), OpType.Add)


# ---------- piezas reutilizables ---------------------------------------------------
def embudo():
    """Embudo dosificador para cesta de 58 mm: falda exterior + escalón sobre el aro + campana."""
    return revolver([(36.4, 0), (38.4, 0), (38.4, 10), (44.0, 34), (44.0, 36), (42.0, 36),
                     (36.8, 14), (30.0, 10), (30.0, 8), (36.4, 8)])


def mango_wdt():
    return revolver([(0, 0), (11, 0), (12, 2), (12, 48), (10.5, 62), (7, 70), (0, 72)])


def agujas(z0=0.0, largo=45.0):
    pts = [(r * np.cos(a), r * np.sin(a)) for r, n in ((0, 1), (4, 3), (7.5, 4)) for a in
           np.linspace(0, 2 * np.pi, n, endpoint=False) + 0.3]
    return union(cil(0.35, largo, z0 - largo, x, y) for x, y in pts[:8])


def wdt(z0):
    return mango_wdt().translate([0, 0, z0]), agujas(z0)


def tamper(z0):
    return (cil(29, 10, 0) + revolver([(0, 10), (12, 10), (10, 24), (16, 46), (16, 54), (12, 60), (0, 61)])).translate([0, 0, z0])


def puck_screen():
    return cil(29, 1.7, 0)


# ---------- conceptos -----------------------------------------------------------------
def a_tubos():
    n, paso, r_t, alto_t = 7, 33.0, 13.0, 96.0
    largo = (n - 1) * paso + 34
    riel = losa(largo, 34, 22, 16, bisel=1.5)
    tapas, tubos = [], []
    for i in range(n):
        x = -largo / 2 + 17 + i * paso
        riel -= cil(r_t + 0.4, 20, 4, x)
        tubos.append(revolver([(0, 0), (r_t, 0), (r_t, alto_t), (r_t - 1.5, alto_t), (r_t - 1.5, 1.5), (0, 1.5)]).translate([x, 0, 4]))
        tapas.append(revolver([(0, 0), (r_t + 1.2, 0), (r_t + 1.2, 12), (r_t + 0.4, 13), (0, 13)]).translate([x, 0, 4 + alto_t - 9]))
    return riel + union(tapas), union(tubos)


def b_embudo():
    pf = ib.portafiltro(0.0)
    return embudo().translate([0, 0, 26 - 8 + 0.1]), pf


def c_wdt():
    peana = revolver([(0, 0), (30, 0), (31, 1), (31, 6), (20, 46), (19, 52), (14.5, 52), (14.5, 4), (0, 4)])
    m, a = wdt(52 + 50)   # fuera de la peana, para que se vean las agujas
    return peana, m + a


def d_estacion():
    base = losa(206, 104, 18, 22, bisel=2.0)
    xt, xw, xe = -64, -8, 46
    base -= cil(30, 10, 10, xt)                                         # asiento del tamper
    base += revolver([(0, 0), (21, 0), (21, 18), (17, 48), (16, 50), (0, 50)]).translate([xw, 0, 0])  # torre WDT
    base -= cil(14.5, 50, 4, xw)                                        # pozo de las agujas
    base -= cil(38.9, 3.1, 15, xe) - cil(35.9, 3.1, 15, xe)             # surco donde apoya el embudo
    base -= Manifold.cube([3.0, 62, 14], True).translate([88, 0, 12])   # ranura del puck screen
    m, a = wdt(50)
    atrezo = tamper(10).translate([xt, 0, 0]) + m.translate([xw, 0, 0]) + a.translate([xw, 0, 0]) + \
        puck_screen().rotate([0, 90, 0]).translate([88 - 0.85, 0, 5 + 29.5])
    return base + embudo().translate([xe, 0, 15]), atrezo


def main():
    for nombre, f in (("r2_A_tubos_dosis", a_tubos), ("r2_B_embudo_58", b_embudo),
                      ("r2_C_wdt_peana", c_wdt), ("r2_D_estacion_espresso", d_estacion)):
        p, at = f(); guardar(nombre, p, at)


if __name__ == "__main__":
    main()
