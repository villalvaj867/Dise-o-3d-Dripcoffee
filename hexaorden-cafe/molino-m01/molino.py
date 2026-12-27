"""Funda de pared para el molino manual Timemore × Millab M01, en HexaOrden, con seguro integrado.

Una sola pared cilíndrica que nace en la cama: baja delante (el molino entra y sale por ahí) y alta detrás.
El molino apoya en un aro; el centro abierto deja caer los restos de café y da paso al dedo para soltar el seguro.
Dos anclajes (±21,65) y el diente del seguro en medio (juego/seguro.py).
MEDIDAS del M01 según tiendas (cuerpo Ø66 × 197, mango 196, 1,1 kg con mango): sin medir con calibre.
Uso: python3 molino.py
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "juego"))
import seguro as s
c1, c3, cu, COL, Y0, AB = s.c1, s.c3, s.cu, s.COL, s.Y0, s.c3.AB

D_M, H_M, PESO = 66.0, 197.0, 1.1
HOLG, T, RG = 1.2, 2.6, 0.9                 # holgura radial, pared, canto
FRENTE, FONDO = 28.0, 92.0                  # altura de la pared delante y detrás (desde la cama)
SUELO, HUECO = 3.2, 21.0
RI = D_M / 2 + HOLG
ZC = AB + RI                                # lo más pegado posible a la pared


def alto(f):
    """Borde superior según el ángulo (0 = frente, π = pared)."""
    return FRENTE + (FONDO - FRENTE) * ((1 - np.cos(f)) / 2) ** 1.6


def pared(r0, r1, dy, n=144):
    """Cilindro hueco r0..r1 con el borde de arriba en alto(f) − dy, de y = Y0 + dy0."""
    gajos = []
    for k in range(n):
        a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        pts = [(r * np.sin(f), y, ZC + r * np.cos(f)) for f in (a, b) for r in (r0, r1) for y in (Y0 + RG * c3.SQ2, Y0 + alto(f) - dy)]
        gajos.append(Manifold.hull_points(np.array(pts)))
    return s.c1.union(gajos)


def pieza():
    cuerpo = c3.suave(pared(RI + RG, RI + T - RG, RG), RG)
    est = []                                                        # estrías finas que siguen la curva del borde
    for g in range(-126, 127, 9):
        f = np.radians(g); r = RI + T + .45
        est.append(c3.capsula((r * np.sin(f), Y0 + 4, ZC + r * np.cos(f)), (r * np.sin(f), Y0 + alto(f) - 5, ZC + r * np.cos(f)), .9))
    cuerpo -= c1.union(est)
    suelo = (Manifold.cylinder(SUELO, RI + T - .8, RI + T - .8, 144) - Manifold.cylinder(20, HUECO, HUECO, 96).translate([0, 0, -5]))
    cuerpo += suelo.rotate([-90, 0, 0]).translate([0, Y0, ZC])
    base = s.placa(33, 29, 14)
    # acuerdo entre la espalda y la pared curva (sin él queda una cuña estrecha donde se mete el polvo)
    sec = c1.poli([(-29, -4.6), (29, -4.6), (29, 0), (-29, 0)]) + CrossSection.circle(RI + T - .1, 144).translate([0, -ZC])
    acu = (sec.offset(5).offset(-5) - sec.offset(-.3)) ^ c1.poli([(-29, -14), (29, -14), (29, -2), (-29, -2)])
    cuerpo += acu.extrude(12.4 - Y0).rotate([-90, 0, 0]).translate([0, Y0, 0])
    libre = Manifold.cylinder(200, RI, RI, 144).rotate([-90, 0, 0]).translate([0, Y0 + SUELO, ZC])
    return c3.recorta(c3.con_anclajes((base + cuerpo) - libre, (-COL, COL))), molino()


def molino():
    m = c1.revolver_y([(0, 0), (D_M / 2 - 1, 0), (D_M / 2, 1), (D_M / 2, H_M - 1), (D_M / 2 - 1, H_M), (0, H_M)], 0, Y0 + SUELO + .05, ZC)
    return m


def atrezo():
    """Molino con mango, solo para el render (forma aproximada)."""
    y = Y0 + SUELO + H_M
    cil = lambda r, h, x, y0: Manifold.cylinder(h, r, r, 64).rotate([-90, 0, 0]).translate([x, y0, ZC])
    m = molino() - (Manifold.cylinder(1.2, 34, 34, 96) - Manifold.cylinder(1.2, 32.4, 32.4, 96)).rotate([-90, 0, 0]).translate([0, Y0 + 62, ZC])
    m -= (Manifold.cylinder(1.2, 34, 34, 96) - Manifold.cylinder(1.2, 32.4, 32.4, 96)).rotate([-90, 0, 0]).translate([0, Y0 + 176, ZC])
    brazo = Manifold.batch_hull([cil(8, 6, 0, y + 6), cil(5, 6, 165, y + 6)])
    return m + cil(6, 14, 0, y - 2) + brazo, cil(4, 12, 165, y + 10) + c3.suave(cil(12, 34, 165, y + 24), 3)


s.SEG["M_molino_m01"] = (pieza, (-COL, COL), 0.0, 20.0, 4.8, s.Y_D - Y0)
s.D = D


def estabilidad(p):
    """¿Cuánto se inclina el molino antes de tocar la funda, y dónde queda su centro de masa? (radio de apoyo ~ 33)"""
    y = Y0 + SUELO; g = molino(); out = {}
    for n, (ax, sg) in {"delante": ("x", 1), "derecha": ("z", -1), "izquierda": ("z", 1)}.items():
        for a in np.arange(.5, 40, .5):
            rot = [sg * a, 0, 0] if ax == "x" else [0, 0, sg * a]
            piv = [0, y, ZC + D_M / 2] if ax == "x" else [-sg * D_M / 2, y, ZC]
            # el pie puede correrse la holgura hacia el lado contrario
            q = [g.translate([-piv[0], -piv[1], -piv[2]]).rotate(rot).translate(piv).translate([t * (sg if ax == "z" else 0), .1, -t if ax == "x" else 0]) for t in (0, HOLG, 2 * HOLG)]
            if min((k ^ p).volume() for k in q) > 1: break
        out[n] = (float(a), round(110 * np.sin(np.radians(a)), 1))
    return out


if __name__ == "__main__":
    for d in ("stl/bloqueo", "stl/uso"): (D / d).mkdir(parents=True, exist_ok=True)
    print(s.revisa("M_molino_m01"))
    b, l, _ = s.construye("M_molino_m01"); p = b + l
    print("inclinación hasta tocar (°) y avance del centro de masa a 110 mm (vuelca si pasa de ~33):", estabilidad(p))
    a = [round((molino().translate([0, t, 0]) ^ p).volume(), 2) for t in np.arange(0, 95, 5.)]
    print("sacar recto hacia arriba, choque máx.:", max(a))
    F = PESO * 9.81; M = F * ZC; tira = M / (3.15 - Y0) / 2; W = 10 * 3.5 ** 2 / 6
    print(f"peso {F:.1f} N a {ZC:.0f} mm de la pared → cada uña tira {tira:.1f} N; tensión en su raíz {tira*4/W:.1f} MPa (entre capas)")
    m, pomo = atrezo()
    for n, q in (("cuerpo", b), ("lengua", l), ("molino", m), ("pomo", pomo)): cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{n}.stl")
