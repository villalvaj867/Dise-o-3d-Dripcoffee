"""Soporte de dripper, ronda 2: diseños propios sobre las dos formas que más repite la comunidad (ver FICHA.md).

  tripode  placa con tres casquillos + tres patas que se enroscan (rosca Ø10 paso 2 de la casa); patas cortas (taza) o largas (vaso alto, hasta Ø82)
  c        perfil en C con base, de una pieza; se imprime tumbado sobre un costado

Ejes en uso: X ancho, Y fondo (frente = −Y), Z arriba, báscula en z 0. Uso: python3 soporte.py [tripode|c] [--crudo]
→ stl/<pieza>.stl (orientación de impresión) y stl/uso/<forma>*.stl con el atrezo.
"""
import sys
import numpy as np
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[1] / "orbita"))
from orbita import rosca, PROF
from puente import *

# ---------- trípode ----------
RP, INC = 58.5, 8.0                        # radio del eje de las patas bajo la placa e inclinación hacia fuera (°)
TP, SOC = 4.0, 14.0                        # grosor de la placa y largo del casquillo
R1, R2 = 9.0, 5.2                          # radio de la pata arriba y abajo
RR, LR, HOLG = 5.0, 9.0, 0.25              # rosca Ø10: radio, largo del macho y holgura
ALTO = {"corta": 105.0, "larga": 165.0}    # hueco libre bajo la placa con cada juego de patas
def en_pata(m, k, libre):                  # marco de la pata (origen bajo la placa, z hacia abajo) → posición en uso
    return m.rotate([180 - INC, 0, 0]).translate([0, -RP, libre]).rotate([0, 0, 60 + 120 * k])
def placa():
    """Placa en marco de uso con la cara superior en z = TP y la inferior en z = 0 (se imprime boca abajo)."""
    Rb, rl = 158.5, 12.2; disco = lambda a: CrossSection.circle(Rb, 1440).translate([(Rb - 50.5) * np.cos(a), (Rb - 50.5) * np.sin(a)])     # lados: arcos tangentes al aro Ø101 y a las puntas
    c = CrossSection.batch_boolean([disco(a) for a in np.radians([-30, 90, 210])], OpType.Intersect).offset(-rl, RED, 2.0, 200).offset(rl, RED, 2.0, 200)
    m = une([c.offset(-1.8 + .2 * i, RED, 2.0, 160).extrude(TP - .2 * i).translate([0, 0, .2 * i]) for i in range(10)])                      # bisel de 45° por debajo: el canto se ve fino
    t = np.linspace(0, 1, 40); z = -2.5 + t * (SOC + 2.5); r = R1 + 2.7 * np.clip(1 - z / 11, 0, 1) ** 1.6 + 5 * np.clip(1 - z / 5, 0, 1) ** 2   # casquillo que se abre hacia la placa
    cas = une([en_pata(Manifold.revolve(cs(np.r_[[(0, z[0])], np.c_[r, z], [(0, z[-1])]]), 96), k, 0) for k in range(3)])
    m += cas ^ c.offset(-.6, RED, 2.0, 160).extrude(40).translate([0, 0, -40 + TP - 1.9])                                                       # por fuera queda a ras de la placa
    m -= asiento(TP)
    m = cantos(m, .6, [0, 0, 1])
    fino = Manifold.revolve(cs([(R1 - .5, SOC + .1), (R1 + 1, SOC + .1), (R1 + 1, SOC - 1)]), 96)     # línea de sombra en la junta
    mac = rosca(RR, LR + .5, z0=SOC - .5)
    return m + une([en_pata(mac, k, 0) for k in range(3)]) - une([en_pata(fino, k, 0) for k in range(3)])
def pata(cual="corta"):
    """Pata en su marco: z 0 = junta con el casquillo, sube hacia el pie (así se imprime: sobre la cara ancha)."""
    L = (ALTO[cual] + R1 * 0) / np.cos(np.radians(INC)) - SOC; n = 60; z = np.linspace(0, L - 4, n); t = z / L
    r = R1 + (R2 - R1) * t ** 1.25; q = np.radians(np.linspace(0, 90, 12)); pie = np.c_[1.6 + (r[-1] - 1.6) * np.cos(q), L - 4 + 4 * np.sin(q)]
    m = Manifold.revolve(cs(np.r_[[(0, 0), (r[0] - .5, 0)], np.c_[r, z][1:], pie[1:], [(0, L)]]), 128)
    h = rosca(RR, LR + 2, holgura=HOLG, z0=-.5) + cil(RR - PROF + HOLG, LR - 2, LR + 1.2, n=96) + cil(RR - PROF + HOLG, LR + 1.19, LR + 1.2 + RR - PROF + HOLG - .6, .6, 96) + cil(RR + HOLG + .4, -.5, .01, RR + HOLG + .4, 96) + cil(RR + HOLG + .4, 0, 1.2, RR + HOLG - .8, 96)
    return m - h, L
def tripode(cual="corta"):
    p, L = pata(cual); pl = placa(); lib = ALTO[cual]
    return pl.translate([0, 0, lib]), [en_pata(p.translate([0, 0, SOC]), k, lib) for k in range(3)], lib + TP, pl, p

# ---------- soporte en C ----------
W, ALZA, E0, E1 = 104.0, 112.0, 5.0, 12.0  # ancho, hueco libre, grosor en las puntas y en la espalda
def c():
    yi, yp, yb_ = 48.0, -51.0, -56.0; H = E0 + ALZA + E0; yo = yi + E1                                # cara interior de la espalda, punta de la placa y de la base
    Ro, Ri = 26.0, 17.0
    ext = Polygon([(-120, 0), (yo, 0), (yo, H), (-120, H)]).buffer(-Ro, quad_segs=48).buffer(Ro, quad_segs=48)
    inn = Polygon([(-130, E0), (yi - 62, E0), (yi, E0 + 5), (yi, H - E0 - 5), (yi - 62, H - E0), (-130, H - E0)]).buffer(-Ri, quad_segs=48).buffer(Ri, quad_segs=48)
    per = ext.difference(inn); m = en_x(sh(per), -W / 2, W / 2)
    def planta(y0, r=17):                                                                              # contorno visto desde arriba: esquinas con 45° (sin voladizo al imprimir de lado)
        b = Polygon([(-W / 2, 90), (-W / 2, y0 + r), (-W / 2 + r, y0), (W / 2 - r, y0), (W / 2, y0 + r), (W / 2, 90)]); return b.buffer(-12, quad_segs=32).buffer(12, quad_segs=32)
    arriba = sh(planta(yp)).extrude(H).translate([0, 0, 0]) ^ caja(-90, 90, -90, 90, H / 2, H + 1); abajo = sh(planta(yb_)).extrude(H) ^ caja(-90, 90, -90, 90, -1, H / 2)
    m = m ^ (arriba + abajo)
    g = np.r_[arco(0, 0, RH, 45, -45 - 180 - 90 + 0, 97)]                                              # hueco en gota: la punta mira al costado que queda arriba al imprimir
    tope = 40.0; lado = RH * 2 ** .5 - tope; gota = np.r_[g, [(tope, -lado), (tope, lado)]]
    G = sh(Polygon(gota).buffer(0)); B = 1.6
    m -= G.extrude(40).translate([0, 0, H - 20]) + Manifold.batch_hull([G.extrude(.01).translate([0, 0, H - B]), G.offset(B + .5, RED, 2.0, 96).extrude(.01).translate([0, 0, H + .5])])
    m = cantos(m, 1.0, [-1, 0, 0])
    return m, H

def imprime(n, m):
    b = m.bounding_box(); tri(m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])).export(D / f"stl/{n}.stl")
if __name__ == "__main__":
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    q = [a for a in sys.argv[1:] if a in ("tripode", "c")] or ["tripode", "c"]
    if "tripode" in q:
        pl, pt, H, p0, l0 = tripode(); todo = pl + une(pt); revisa("trípode", todo, H, 0.0)
        mac = pl.translate([0, 0, 0]); print("  choque rosca", round((pl ^ une(pt)).volume(), 2), "mm³ · pata", round(pata()[1], 1), "mm ·", [round(x.volume() / 1000, 1) for x in (p0, l0)], "cm³")
        tri(pl).export(D / "stl/uso/tripode_placa.stl"); tri(une(pt)).export(D / "stl/uso/tripode_patas.stl"); tri(todo).export(D / "stl/uso/tripode.stl")
        imprime("tripode_placa", p0.rotate([180, 0, 0])); imprime("tripode_pata", l0); ll = pata("larga")[0]; imprime("tripode_pata_larga", ll)
        for k, v in atrezo(H, 0.0).items(): tri(v).export(D / f"stl/uso/tripode_{k}.stl")
        pl, pt, H, _, _ = tripode("larga"); tri(pl).export(D / "stl/uso/largo_placa.stl"); tri(une(pt)).export(D / "stl/uso/largo_patas.stl"); tri(pl + une(pt)).export(D / "stl/uso/largo.stl")
        revisa("trípode con patas largas", pl + une(pt), H, 0.0); tri(atrezo(H, 0.0)["dripper"]).export(D / "stl/uso/largo_dripper.stl")
        tri(Manifold.revolve(cs([(0, 0), (31, 0), (33, 2), (41, 150), (42.5, 152), (42.5, 156), (39.5, 156), (30, 6), (0, 6)]), 160)).export(D / "stl/uso/largo_vaso.stl")       # vaso alto supuesto
    if "c" in q:
        m, H = c(); revisa("c", m, H, 0.0); tri(m).export(D / "stl/uso/c.stl"); imprime("c", m.rotate([0, -90, 0]))
        for k, v in atrezo(H, 0.0).items(): tri(v.translate([0, 0, E0 if k == "taza" else 0])).export(D / f"stl/uso/c_{k}.stl")
