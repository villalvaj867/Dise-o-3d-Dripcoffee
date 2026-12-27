"""Funda de pared para el molino manual Timemore × Millab M01, en HexaOrden, con seguro integrado.

Una sola pared cilíndrica que nace en la cama: baja delante (el molino entra y sale por ahí) y alta detrás.
El molino apoya en un aro; el centro abierto deja caer los restos de café y da paso al dedo para soltar el seguro.
Dos anclajes (±21,65) y el diente del seguro en medio (juego/seguro.py).
MEDIDAS del M01: Timemore da Ø66 × 197, mango 196, 1,1 kg con mango. Los 66 son los de la TAPA: la silueta sacada de las
fotos frontales oficiales da pie Ø58,5–61, vaso Ø55–57 y cuerpo Ø56–59 (según se escale por el alto o por la tapa).
El hueco sirve para todo ese margen. Sin medir con calibre.
Uso: python3 molino.py
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "juego"))
import seguro as s
c1, c3, cu, COL, Y0, AB = s.c1, s.c3, s.cu, s.COL, s.Y0, s.c3.AB

D_M, H_M, PESO = 61.0, 197.0, 1.1           # pie: el mayor valor posible
E_MIN = 58.5 / 61.0                         # el pie más pequeño posible
HOLG, T, RG = 0.7, 2.6, 0.9                 # holgura radial, pared, canto
FRENTE, FONDO = 38.0, 92.0                  # altura de la pared delante y detrás (desde la cama)
SUELO, HUECO = 3.2, 18.0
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


PERFIL = [(0, 0), (27.6, 0), (30.5, 3), (30.5, 17.5), (28.8, 25), (28.8, 58), (28.0, 60), (28.0, 62.5), (29.3, 63), (29.3, 166.5),
          (24.7, 167), (24.7, 172), (29.6, 172.5), (33, 192), (33, 196), (0, 196)]        # silueta de las fotos, escalada por la tapa Ø66


def molino(e=1.0):
    return c1.revolver_y([(x * e, y) for x, y in PERFIL], 0, Y0 + SUELO + .05, ZC)


def atrezo():
    """Molino con mango, solo para el render."""
    y = Y0 + SUELO; m = molino()
    cil = lambda r0, r1, h, x, y0: Manifold.cylinder(h, r0, r1, 64).rotate([-90, 0, 0]).translate([x, y0, ZC])
    corte = lambda a, b: Manifold.cube([200, b - a, 200]).translate([-100, y + a, -60])
    varilla = c3.capsula((-12, y + 203, ZC), (128, y + 203, ZC), 3.6)
    manga = m ^ corte(63, 166.7)
    return (m - corte(62.8, 166.9)) + cil(9, 9, 9, 0, y + 193) + varilla + cil(3.5, 3.5, 24, 126, y + 192), manga + cil(11, 20, 26, 126, y + 215) + cil(20, 20, 6, 126, y + 240.9)


s.SEG["M_molino_m01"] = (pieza, (-COL, COL), 0.0, 20.0, 4.8, s.Y_D - Y0)
s.D = D


def estabilidad(p, e):
    """¿Cuánto se inclina el molino (escala e) antes de tocar la funda y cuánto avanza su centro de masa (supuesto a 110 mm)?"""
    y = Y0 + SUELO; g = molino(e); rb = 27.6 * e; juego = RI - 30.5 * e; out = {}
    for n, d in {"delante": (0, 1), "derecha": (1, 0), "izquierda": (-1, 0)}.items():
        for a in np.arange(.5, 40, .5):
            piv = np.array([d[0] * rb, y, ZC + d[1] * rb])
            q = g.translate(list(-piv)).rotate([d[1] * a, 0, -d[0] * a]).translate(list(piv))
            if min((q.translate([-d[0] * k, .1, -d[1] * k]) ^ p).volume() for k in np.linspace(-juego, juego, 5)) > 1: break
        out[n] = (float(a), round(float(110 * np.sin(np.radians(a))), 1))
    return out


if __name__ == "__main__":
    for d in ("stl/bloqueo", "stl/uso"): (D / d).mkdir(parents=True, exist_ok=True)
    print(s.revisa("M_molino_m01"))
    b, l, _ = s.construye("M_molino_m01"); p = b + l
    for e in (1.0, E_MIN): print(f"pie Ø{61*e:.1f}: inclinación hasta tocar (°) y avance del centro de masa (vuelca si pasa de {27.6*e:.0f}):", estabilidad(p, e))
    a = [round((molino().translate([0, t, 0]) ^ p).volume(), 2) for t in np.arange(0, 95, 5.)]
    print("sacar recto hacia arriba, choque máx.:", max(a))
    F = PESO * 9.81; M = F * ZC; tira = M / (3.15 - Y0) / 2; W = 10 * 3.5 ** 2 / 6
    print(f"peso {F:.1f} N a {ZC:.0f} mm de la pared → cada uña tira {tira:.1f} N; tensión en su raíz {tira*4/W:.1f} MPa (entre capas)")
    m, pomo = atrezo()
    for n, q in (("cuerpo", b), ("lengua", l), ("molino", m), ("negro", pomo)): cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{n}.stl")
