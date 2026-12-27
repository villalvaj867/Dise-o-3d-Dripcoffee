"""Soporte de pared macizo para el MANGO del molino Timemore × Millab M01, en HexaOrden, con seguro integrado. PETG.

El eje del pomo (horizontal) descansa en una U de 12 mm de hondo, por delante y por detrás de la varilla; la varilla
cuelga entre dos placas. Entra por la derecha, levantado, y baja: no puede salir hacia delante ni hacia los lados.
Todo nace en la cama o sube a 45° desde el pilar izquierdo: la carga se apoya en las capas, no las separa.
MEDIDAS del mango sacadas de las fotos frontales de Timemore. En el plano del fabricante (PDF) los 196 mm van del borde de
la tapa al borde del pomo, no son el largo del mango; escalado con la tapa Ø66 da: varilla Ø7,5, casquillo Ø8,5, eje Ø10,4,
cuello casquillo-pomo 6,5, pomo Ø48,7. Los valores de abajo son algo mayores (holgura extra); comprobado que encaja con ambos.
Sin medir con calibre. Peso supuesto: 0,3 kg.
Uso: python3 mango.py
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "juego"))
import seguro as s
c1, c3, cu, COL, Y0, R = s.c1, s.c3, s.cu, s.COL, s.Y0, s.c3.R

Z_V = 30.0                                  # eje de la varilla: deja 30 mm hasta el panel para el cubo
R_EJE, R_VAR, R_CAS = 5.5, 3.9, 4.2
CUELLO, COLA = 11.0, 12.3                   # del eje de la varilla al pomo / al extremo trasero del eje
HU = 6.1                                    # media anchura de la U
Y_E, LABIO = Y0 + 50.0, 6.5                 # altura del eje; labios de la U por encima de su centro
G0, G1 = Z_V - 4.7, Z_V + 4.9               # hueco de la varilla (z)
FRENTE = 40.3                               # cara delantera (el pomo empieza en 41)
X0, X1, XP = -19.0, 15.0, -9.0              # ancho del cuerpo; cara interior del pilar
SUBE = R_EJE + LABIO + 1.0                  # cuánto se levanta el mango para entrar o salir


def corte_xy(pts, z0, z1):
    return c1.poli(pts).extrude(z1 - z0).translate([0, 0, z0])


def planta(e):
    """Contorno visto desde arriba: esquina delantera izquierda r 11 (pilar), derecha r 4; encogido e."""
    c = lambda x, z, q: CrossSection.circle(q - e, 96).translate([x, -z])
    return CrossSection.batch_hull([c(X0 + 11, FRENTE - 11, 11), c(X1 - 4, FRENTE - 4, 4), c1.poli([(X0 + e, 5), (X1 - e, 5), (X1 - e, 0), (X0 + e, 0)])]).extrude(200).rotate([-90, 0, 0]).translate([0, -100, 0])


def pieza():
    # cuerpo encogido R; los cortes, agrandados R; luego `suave` redondea todos los cantos a la vez
    m = c3.caja_in(X0, X1, Y0, Y_E + LABIO, -3, FRENTE, rp=6)
    m ^= planta(R)
    m -= Manifold.cube([80, 200, G1 - G0 + 2 * R]).translate([XP - R, -100, G0 - R])                    # hueco de la varilla, abierto a la derecha
    u = Manifold.cylinder(80, HU + R, HU + R, 96).translate([0, Y_E - R_EJE + HU, Z_V - COLA - 1.2 - R])
    m -= u + Manifold.cube([2 * (HU + R), 60, 80]).translate([-HU - R, Y_E - R_EJE + HU, Z_V - COLA - 1.2 - R])
    # bajo el cuerpo: cara a 45° que sube hacia la derecha; deja sitio al dedo para el seguro
    xd, yd = -5.0 - R, Y0 + 8.0
    bajo = lambda x, y: corte_xy([(x, Y0 - 9), (60, Y0 - 9), (60, y + (60 - x) * 1.03), (x, y)], 3.0, 90)
    m = c3.suave(m - bajo(xd, yd))
    # curva de unión con la espalda (cóncava, r 7): nace en la cama a la izquierda y sigue la cara a 45° a la derecha
    sec = c1.poli([(-29, -4.6), (29, -4.6), (29, 0), (-29, 0)]) + c1.poli([(X0, -30), (X1, -30), (X1, 0), (X0, 0)])
    acu = (sec.offset(7).offset(-7) - sec.offset(-.4)) ^ c1.poli([(-28, -14), (28, -14), (28, -2), (-28, -2)])
    cola = c1.poli([(-28, Y0), (28, Y0), (28, 4), (20, 12), (-20, 12), (-28, 4)]).extrude(20)
    m += (acu.extrude(40).rotate([-90, 0, 0]).translate([0, Y0, 0]) ^ cola) - bajo(xd + R, yd) - Manifold.cube([80, 200, 40]).translate([X1 - 1, -190 + Y0 + 32, 3])
    m ^= c3.semiespacio_z(0)
    return c3.recorta(c3.con_anclajes(s.placa(33, 29, 14) + m, (-COL, COL)))


def mango(disco=22.0):
    """Mango colgado (pomo hacia la sala). `disco`: cuánto se supone que sobresale el cubo hacia la pared."""
    ez = lambda r0, r1, z0, z1, y=0.0: Manifold.cylinder(z1 - z0, r0, r1, 72).translate([0, Y_E + y, z0])
    ey = lambda r, y0, y1: Manifold.cylinder(y1 - y0, r, r, 48).rotate([-90, 0, 0]).translate([0, Y_E + y0, Z_V])
    metal = ez(R_EJE, R_EJE, Z_V - COLA, Z_V + CUELLO) + ey(R_VAR, -172, 0) + ey(R_CAS, -21, 0) + ez(17.5, 17.5, Z_V - disco, Z_V, -141)
    z = Z_V + CUELLO
    return metal, ez(10.2, 24.5, z, z + 26) + ez(24.5, 24.5, z + 26, z + 38)


s.D = D
s.SEG["N_mango_m01"] = (lambda: (pieza(), mango()[0] + mango()[1]), (-COL, COL), 0.0, 6.5, 10.0, 8.9)

if __name__ == "__main__":
    for d in ("stl/bloqueo", "stl/uso"): (D / d).mkdir(parents=True, exist_ok=True)
    print(s.revisa("N_mango_m01"))
    b, l, _ = s.construye("N_mango_m01"); p = b + l; metal, pomo = mango(); h = metal + pomo
    v = lambda dx, dy, dz: (h.translate([dx, dy, dz]) ^ p).volume()
    entra = max([v(x, SUBE, 0) for x in np.arange(0, 45, 1.)] + [v(0, y, 0) for y in np.arange(0, SUBE + .1, .5)])
    print(f"entrar de lado levantado {SUBE:.1f} mm y bajar: choque {entra:.2f} mm³ · en reposo {v(0, 0.05, 0):.2f}")
    fr = lambda d: next((float(a) for a in np.arange(0, 15, .1) if v(*(np.array(d) * a)) > 1), None)
    print("juego hasta tocar (mm): delante", fr((0, .001, 1)), "· atrás", fr((0, .001, -1)), "· derecha", fr((1, .001, 0)), "· izquierda", fr((-1, .001, 0)))
    pan = s.j.panel_de((-COL, COL)); print("cubo contra el panel:", round((metal ^ pan).volume(), 2))
    # rigidez: con 0,3 kg (uso) y 50 N (tirón) en el eje, a 30 mm del panel. E PETG 1900 supuesto
    for n, F in (("mango colgado", 3.0), ("tirón de 5 kg", 50.0)):
        una = F * Z_V / (3.15 - Y0) / 2; W = 10 * 3.5 ** 2 / 6
        placa = F / 2 * 24; Wp = 38 * (FRENTE - G1) ** 2 / 6; fl = F / 2 * 24 ** 3 / (3 * 1900 * 38 * (FRENTE - G1) ** 3 / 12)
        print(f"{n}: {una:.1f} N por uña, {una*4/W:.1f} MPa entre capas · placa delantera, empujada hacia fuera: {placa/Wp:.2f} MPa, cede {fl:.3f} mm")
    for n, q in (("cuerpo", p), ("metal", metal), ("pomo", pomo)): cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{n}.stl")
