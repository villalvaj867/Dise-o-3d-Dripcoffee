"""Soporte de pared con pinza para el molino manual Timemore × Millab M01, en HexaOrden, con seguro integrado.

El peso descansa en una base con borde bajo; dos brazos abiertos por delante abrazan el cuerpo. El molino entra
levantado 1 cm y a presión: los brazos se abren, se cierran detrás y quedan apretando. Luego baja a la base.
Los brazos nacen del lomo y suben a 45° (sin soporte) y flexionan en el plano de las capas.
MEDIDAS: plano acotado del fabricante (PDF del usuario, pág. 18): tapa Ø66, vaso Ø58, alto 197, ~1,1 kg con mango. Pie y
cuerpo no vienen acotados: medidos en 4 fotos frontales y en el plano, escalados con el vaso Ø58: pie Ø61,2–61,8 y cuerpo
Ø59,0–60,5. Se comprueba con márgenes a ambos lados.
Uso: python3 molino.py [petg]
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "juego"))
import seguro as s
c1, c3, cu, COL, Y0, AB = s.c1, s.c3, s.cu, s.COL, s.Y0, s.c3.AB

D_M, H_M, PESO = 62.4, 197.0, 1.1           # pie: el mayor valor posible (nominal 61,6)
E_MIN, E_MAX = 0.985, D_M / 61.6            # molino más pequeño y más grande posibles, respecto al nominal
HOLG = 0.6                                  # holgura del pie en la base
PETG = "petg" in sys.argv                    # PETG: menos rígido → brazos más gruesos para apretar lo mismo
T, RG = (2.1 if PETG else 1.8), 0.65        # grueso de los brazos; canto
D_PINZA = 57.0                              # hueco libre de la pinza: menor que el cuerpo más fino (58,4) → siempre aprieta
BOCA = 66.0                                 # media apertura delantera (°)
TOPE, LABIO = 96.0, 7.0                     # altura de la pinza (desde la cama); borde de la base sobre el suelo
SUELO, HUECO = 3.2, 18.0
RI, RP = D_M / 2 + HOLG, D_PINZA / 2
ZC = AB + RI                                # eje de la base, lo más pegado posible a la pared
Z_L = AB + 0.5 + 1.25                       # apoyo trasero firme del cuerpo (el pie sobresale 1,15 del cuerpo y le quedan 0,6)
ZP = Z_L + RP                               # eje de la pinza en reposo
H1, H2 = 38.0, 45.0                         # hasta H1 el hueco deja pasar el pie (también levantado); desde H2, pinza
F0 = 150.0                                  # los brazos nacen en la cama hasta este ángulo (180 = pared) y luego suben a 45°
E_MOD = 1900.0 if PETG else 3000.0          # supuesto


def r_int(h):
    return float(np.interp(h, [H1, H2], [RI, RP]))


def z_int(h):
    return float(np.interp(h, [H1, H2], [ZC, ZP]))


def bajo_brazo(g):
    """Borde inferior del brazo (altura desde la cama) en el ángulo g°: sube algo más de 45°."""
    return max(0.0, np.radians(F0 - g) * (RI + T) * 1.06)


def alto_brazo(g):
    """Borde superior: cae suave hacia las puntas."""
    return TOPE - 14 * ((180 - g) / (180 - BOCA)) ** 2


def brazo(signo, dg=2.0):
    """Brazo = gajos convexos apilados; encogido RG para que `suave` lo devuelva a su medida."""
    P = lambda g, r, h: (signo * r * np.sin(np.radians(g)), Y0 + h, z_int(h) + r * np.cos(np.radians(g)))
    gs = np.linspace(BOCA, 180, int((180 - BOCA) / dg) + 1); m = []
    for a, b in zip(gs[:-1], gs[1:]):
        lo = {g: bajo_brazo(g) + RG * c3.SQ2 for g in (a, b)}; hi = {g: alto_brazo(g) - RG for g in (a, b)}
        cortes = [0.0, H1, H2, 200.0]
        for z0, z1 in zip(cortes[:-1], cortes[1:]):
            pts = []
            for g in (a, b):
                h0, h1 = max(lo[g], z0), min(hi[g], z1)
                if h1 <= h0: continue
                pts += [P(g, r_int(h) + d, h) for h in (h0, h1) for d in (RG, T - RG)]
            if len(pts) >= 6: m.append(Manifold.hull_points(np.array(pts)))
    return c1.union(m)


def punta(signo):
    """Remate redondo vuelto hacia fuera: guía el molino al entrar y no lo raya."""
    r = 2.6; g = np.radians(BOCA); c = RP + r
    e = c3.gota(r, 32); y = lambda h: (signo * c * np.sin(g), Y0 + h, ZP + c * np.cos(g))
    q = np.radians(BOCA + 1.5); ri = RP + T / 2; h0 = max(H2, bajo_brazo(BOCA)) + 1.6
    pie = c3.gota(.6, 16).translate([signo * ri * np.sin(q), Y0 + h0, ZP + ri * np.cos(q)])          # nace dentro del brazo
    return Manifold.batch_hull([pie, e.translate(list(y(h0 + 7))), e.translate(list(y(alto_brazo(BOCA) - r)))])


def hueco_interior():
    d = lambda r, z, h, e=.01: Manifold.cylinder(e, r, r, 180).rotate([-90, 0, 0]).translate([0, Y0 + h, z])
    return d(RI, ZC, SUELO, H1 - SUELO + .01) + Manifold.batch_hull([d(RI, ZC, H1), d(RP, ZP, H2)]) + d(RP, ZP, H2, 200)


def pieza(con_brazos=True):
    eje = lambda m: m.rotate([-90, 0, 0]).translate([0, Y0, ZC])
    # base: suelo en aro + borde bajo delante (donde no estorba a los brazos)
    suelo = eje(Manifold.cylinder(SUELO, RI - 1.2, RI - 1.2, 144))
    g = np.radians(np.linspace(-150, 150, 101)); ra, rb = RI + RG, RI + 2.6 - RG
    borde = c1.union(Manifold.hull_points(np.array([(r * np.sin(f), Y0 + h, ZC + r * np.cos(f)) for f in q for h in (RG * c3.SQ2, 1.99, 2.01, SUELO + LABIO - RG) for r in (ra - 3 * (h < 2), rb)]))
                     for q in zip(g[:-1], g[1:]))
    base = suelo + c3.suave(borde, RG)
    # lomo: columna apoyada en el panel, de la cama al borde de la pinza
    lomo = c3.suave(c3.caja_in(-13, 13, Y0, Y0 + TOPE, -3, Z_L + 2, r=1.2, rp=5), 1.2) ^ c3.semiespacio_z(0)
    esp = s.placa(33, 29, 14)
    sec = c1.poli([(-29, -4.6), (29, -4.6), (29, 0), (-29, 0)]) + CrossSection.circle(RI + T - .1, 144).translate([0, -ZC])
    acu = (sec.offset(5).offset(-5) - sec.offset(-.3)) ^ c1.poli([(-29, -14), (29, -14), (29, -2), (-29, -2)])
    cuerpo = lomo + acu.extrude(12.4 - Y0).rotate([-90, 0, 0]).translate([0, Y0, 0])
    # el suelo se une a la espalda por detrás
    cuerpo += Manifold.cube([44, SUELO, 14]).translate([-22, Y0, AB - 2]) ^ eje(Manifold.cylinder(SUELO, RI + 1, RI + 1, 144))
    if con_brazos: cuerpo += c1.union(c3.suave(brazo(k), RG) + punta(k) for k in (1, -1))
    cuerpo = (cuerpo - hueco_interior()) + (base - hueco_interior())
    cuerpo -= eje(Manifold.cylinder(40, HUECO, HUECO, 96).translate([0, 0, -10]))
    return c3.recorta(c3.con_anclajes(esp - hueco_interior() + cuerpo, (-COL, COL)))


RC = 29.65                                  # radio nominal del cuerpo
PERFIL = [(0, 0), (28.0, 0), (30.8, 3), (30.8, 17.5), (29.0, 25), (29.0, 58), (28.3, 60), (28.3, 62.5), (RC, 63), (RC, 166.5),
          (25, 167), (25, 172), (30, 172.5), (33, 192), (33, 196), (0, 196)]        # silueta escalada con el vaso Ø58


def molino(e=1.0):
    return c1.revolver_y([(x * e, y) for x, y in PERFIL], 0, Y0 + SUELO + .05, Z_L + RC * e)      # apoyado atrás


def atrezo():
    """Molino con mango, solo para el render."""
    y = Y0 + SUELO; m = molino()
    cil = lambda r0, r1, h, x, y0: Manifold.cylinder(h, r0, r1, 64).rotate([-90, 0, 0]).translate([x, y0, Z_L + RC])
    corte = lambda a, b: Manifold.cube([200, b - a, 200]).translate([-100, y + a, -60])
    varilla = c3.capsula((-12, y + 203, Z_L + RC), (128, y + 203, Z_L + RC), 3.6)
    manga = m ^ corte(63, 166.7)
    return (m - corte(62.8, 166.9)) + cil(9, 9, 9, 0, y + 193) + varilla + cil(3.5, 3.5, 24, 126, y + 192), manga + cil(11, 20, 26, 126, y + 215) + cil(20, 20, 6, 126, y + 240.9)


s.SEG["M_molino_m01"] = (lambda: (pieza(), molino(.925)), (-COL, COL), 0.0, 20.0, 4.8, s.Y_D - Y0)
if PETG: D = D / "petg"                      # sus STL van aparte: petg/stl/
s.D = D


def abierta(b, rb=RC + .1):
    """Solo para el render: los brazos flexionados alrededor de un cuerpo de radio rb."""
    def f(v):
        v = np.array(v); x, y, z = v.T; h = y - Y0; g = np.degrees(np.arctan2(np.abs(x), z - ZP)); r = np.hypot(x, z - ZP)
        w = np.clip((160 - g) / 40, 0, 1) * np.clip((h - 26) / 19, 0, 1) * (r > RP - 1.5) * (h > 13)
        zc = Z_L + rb; a = np.arctan2(x, z - ZP); q = r - RP + rb
        return np.c_[x + w * (q * np.sin(a) - x), y, z + w * (zc + q * np.cos(a) - z)]
    return b.warp_batch(f)


def pinza(d):
    """Un brazo como viga curva de altura variable, empotrada a 152° y cargada en la punta. Aproximado."""
    R = RP + T / 2; a = np.radians(np.linspace(BOCA, 152, 200)); H = np.array([alto_brazo(np.degrees(g)) - bajo_brazo(np.degrees(g)) for g in a])
    s_ = np.sin(a - a[0]); I = H * T ** 3 / 12; k = 1 / np.trapezoid((R * s_) ** 2 * R / (E_MOD * I), a)
    abre = d / 2 - RP * np.sin(np.radians(BOCA)); queda = d / 2 - RP
    eps = lambda x: float((k * x * R * s_ * T / 2 / (E_MOD * I)).max() * 100)
    f = lambda gr, mu=.3: np.tan(np.radians(90 - gr) + np.arctan(mu))        # rampa: ángulo de la normal en la punta
    n = lambda x, q=1: round(float(x), q)
    return dict(cuerpo=n(d), abre_cada_brazo=n(abre), saca_N=n(2 * k * abre * .6 * f(BOCA), 0), abraza_N=n(k * queda), def_max=n(eps(abre), 2), def_quieto=n(eps(queda), 2))


if __name__ == "__main__":
    for d in ("stl/bloqueo", "stl/uso"): (D / d).mkdir(parents=True, exist_ok=True)
    print(s.revisa("M_molino_m01"))
    b, l, _ = s.construye("M_molino_m01"); p = b + l; rig = pieza(False); SUBE = LABIO + 1
    bajo = Manifold.cube([200, H1 - 1, 300]).translate([-100, Y0, -50])
    for e in (E_MAX, 1.0, E_MIN):
        m = molino(e).translate([0, 0, .25]); v = lambda q, dy, dz: (m.translate([0, dy, dz]) ^ q).volume()
        zs = np.arange(0, 80, 2.); ys = np.arange(0, SUBE + .1, 1.)
        print(f"pie Ø{61.6*e:.1f}: choque con lo rígido al entrar levantado {SUBE:.0f} mm y bajar", round(max([v(rig, SUBE, z) for z in zs] + [v(rig, y, 0) for y in ys]), 2),
              "· pie contra toda la pieza", round(max([v(p ^ bajo, SUBE, z) for z in zs] + [v(p ^ bajo, y, 0) for y in ys]), 2),
              "· sin levantar, el borde lo frena", round(max(v(rig, 0, z) for z in zs)), "\n   pinza:", pinza(2 * RC * e))
    F = PESO * 9.81; W = 10 * 3.5 ** 2 / 6; br = 3.15 - Y0
    for n, M in (("en reposo", F * ZC), ("al sacarlo de un tirón", F * ZC + pinza(2 * RC * E_MAX)["saca_N"] * 75)):
        print(f"{n}: {M/br/2:.0f} N por uña, {M/br/2*4/W:.1f} MPa entre capas")
    m, negro = atrezo()
    for n, q in (("cuerpo", b), ("abierta", abierta(b)), ("lengua", l), ("molino", m), ("negro", negro)): cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{n}.stl")
