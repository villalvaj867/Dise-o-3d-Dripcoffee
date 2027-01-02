"""Cuna de rodillos para el carrete de 5 kg (Elegoo Rapid PLA+): el carrete rueda apoyado en sus dos bordes, sin eje.

Por qué rodillos y no eje: no depende del hueco del carrete, el peso queda a 2 cm de la mesa y cada punto de giro
lleva solo una cuarta parte de la carga. Base de una pieza + 2 rodillos (cada uno: 2 mitades iguales + unión roscada)
+ 4 rodamientos 608 (8×22×7). Con la placa salen 4 casquillos del mismo tamaño para usarlo mientras llegan.

Ejes: X = hacia donde rueda, Y = eje del carrete, Z arriba; z = 0 mesa.
Uso: python3 soporte.py → stl/*.stl (orientación de impresión), stl/uso/*.stl (montado) y comprobaciones.
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "orbita"))
import orbita as orb

# ---- carrete: Ø300 (soporte de Elegoo) · 156 de ancho (tabla de Nexprint, aproximada) · 5,602 kg lleno, 0,602 vacío
CARRETES = {"5 kg": (150.0, 156.0), "1 kg": (100.0, 64.0)}
LLENO, VACIO, G = 5.602, 0.602, 9.81
# ---- rodillos
R, R_PEST = 17.0, 22.0                   # radio del rodillo y de la pestaña que guía el borde
LIBRE = 83.0                             # medio largo liso: entran carretes de hasta 166 mm
PARED = 0.9                              # 2 líneas: en medio solo une las dos puntas
PARED_C, Z_CARGA = 2.2, 56.0             # donde rueda el borde del carrete de 5 kg (anchos de 120 a 166 mm)
DX, ZA = 84.0, 26.0                      # ejes de los rodillos: 168 mm entre sí, a 26 de la mesa
# ---- rodamiento 608
RB, WB = 11.0, 7.0
R_MU, R_HOM = 3.9, 5.5                   # muñón Ø7,8 (agujero 8) y hombro contra el aro interior
Y_PEST = 89.5                            # cara final de la pestaña
Y_HOM = 92.9                             # cara del hombro = cara interior del rodamiento
L_MU = 6.6
# ---- base
Y0, YB0, YB1, YR, Y1 = 90.5, 92.6, 100.4, 101.2, 103.6    # cara interior · asiento · alivio · cara exterior
H_BARRA, X_PIE, X_BAR, A_BAR, Z_ALTO = 8.0, 100.6, 53.0, 11.0, 32.0
CH = 1.2                                 # canto a 45°
# ---- unión roscada
RU, L_U, HOLG = 13.5, 12.0, 0.35         # holgura 0,35 (la de la casa es 0,25): va a capa 0,28
N = 160


def cil(r, z0, z1, r2=None, n=N):
    return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate([0, 0, z0])


def rev(pts):
    p = np.asarray(pts, float); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return CrossSection([p if a > 0 else p[::-1]]).revolve(N)


def medio_rodillo():
    """Junta central en z = 0 (cama), muñón arriba. Tubo fino en medio (no carga); donde rueda el borde del carrete
    de 5 kg (z 74-78) ya empieza el cono de 45° que cierra la punta y lleva la carga al muñón."""
    f = rev([(0, 0), (R - .5, 0), (R, .5), (R, LIBRE), (R_PEST, LIBRE + R_PEST - R), (R_PEST, Y_PEST - .6), (R_PEST - .6, Y_PEST), (R_PEST - 1.8, Y_PEST),
             (R_PEST - 7.4, Y_PEST - 5.6), (R_PEST - 8.4, Y_PEST - 5.6),                # valle entre pestaña y cono: quita lo que no trabaja
             (R_HOM, Y_PEST + 2.5), (R_HOM, Y_HOM), (R_MU, Y_HOM), (R_MU, Y_HOM + L_MU - .8), (R_MU - .8, Y_HOM + L_MU), (0, Y_HOM + L_MU)])
    ri, rc, zr = R - PARED, R - PARED_C, L_U / 2 + .6                  # interior en medio, interior bajo el borde, fin de la rosca
    za = Y_HOM - 1.6                                                   # punta del hueco; el cono queda de 3,6 mm
    h = rev([(0, zr - .01), (RU + HOLG, zr - .01), (ri, zr + ri - RU - HOLG), (ri, Z_CARGA), (rc, Z_CARGA + ri - rc), (rc, za - rc + 1), (1, za), (0, za)])
    h += orb.rosca(RU, zr + 2, HOLG).translate([0, 0, -.8]) ^ cil(30, -1, zr)
    h += cil(RU + .65, -.01, 1.2, RU - .56)                            # entrada
    return f - h


def union_():
    m = orb.rosca(RU, L_U) - cil(10.8, -1, L_U + 1)
    return m - cil(11.4, -.01, .6, 10.8) - cil(10.8, L_U - .6, L_U + .01, 11.4)


def anillo(ri, ro=RB - .05, w=WB, c=.5):
    return rev([(ri + c, 0), (ro - c, 0), (ro, c), (ro, w - c), (ro - c, w), (ri + c, w), (ri, w - c), (ri, c)])


def casquillo(): return anillo(4.2)
def rodamiento(): return anillo(4.0, RB, WB, .3)


def lado(cs, y0, y1):
    """Perfil (x, z) llevado a placa entre y0 e y1."""
    return cs.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def circ(r, x, z): return CrossSection.circle(r, 128).translate([x, z])
def caja(x0, x1, z0, z1): return CrossSection.square([x1 - x0, z1 - z0]).translate([x0, z0])
def cerrar(cs, r): return cs.offset(r, JoinType.Round, 2, 96).offset(-r, JoinType.Round, 2, 96)


def espejo_y(m): return m + m.mirror([0, 1, 0])


def base():
    p = caja(-X_PIE, X_PIE, 0, H_BARRA)
    for s in (1, -1): p += circ(16.6, s * DX, ZA) + caja(s * DX - 16.6, s * DX + 16.6, 0, ZA)
    p = cerrar(p, 12) ^ caja(-X_PIE, X_PIE, 0, Z_ALTO)
    p = p.offset(-3, JoinType.Round, 2, 64).offset(3 - CH, JoinType.Round, 2, 64) ^ caja(-200, 200, CH, 200)
    p += caja(-X_PIE + CH, X_PIE - CH, CH, CH + 3)                      # pie recto abajo
    planta = CrossSection()
    for s in (1, -1): planta += CrossSection.square([A_BAR, 2 * Y0 + 8], True).translate([s * X_BAR, 0])
    for s in (1, -1): planta += CrossSection.square([2 * X_PIE, Y1 - Y0], True).translate([0, s * (Y0 + Y1) / 2])
    planta = cerrar(planta, 9) ^ CrossSection.square([2 * (X_BAR + 24), 2 * Y0 + 8], True)
    nucleo = espejo_y(lado(p, Y0 + CH, Y1 - CH)) + planta.offset(-CH, JoinType.Round).extrude(H_BARRA - 2 * CH).translate([0, 0, CH])
    bico = Manifold.cylinder(CH, CH, 0, 24) + Manifold.cylinder(CH, 0, CH, 24).translate([0, 0, -CH])
    m = nucleo.minkowski_sum(bico)
    for s in (1, -1):
        def U(r, y0, y1, b=0.0):
            c = circ(r, s * DX, ZA) + caja(s * DX - r, s * DX + r, ZA, 60)
            if b: c += CrossSection([np.array([(s * DX - r, Z_ALTO - b), (s * DX + r, Z_ALTO - b), (s * DX + r + b + 1, Z_ALTO + 1), (s * DX - r - b - 1, Z_ALTO + 1)])])
            return espejo_y(lado(c, y0, y1))
        m -= U(RB + .2, YB0, YB1, 1.0)                                  # asiento del rodamiento
        m -= U(R_HOM + 2, Y0 - 5, YB0 + .1)                             # paso del hombro
        m -= U(8.0, YB1 - .1, YR)                                       # alivio: nada roza el aro interior ni el muñón
    return m


def al_eje(m, s, lado_y):
    """Pieza de eje z llevada al eje del rodillo s, del lado ±y."""
    return m.rotate([-90 * lado_y, 0, 0]).translate([s * DX, 0, ZA])


def centro_carrete(Rc): return ZA + np.sqrt((Rc + R) ** 2 - DX ** 2)


def carrete(Rc, a, simple=True):
    e, n = 4.0, 220
    t = lambda m, y: m.rotate([-90, 0, 0]).translate([0, y, centro_carrete(Rc)])
    tapa = cil(Rc, 0, e, n=n) - cil(16, -1, e + 1)
    if not simple:
        for k in range(6): tapa -= cil(Rc * .17, -1, e + 1).translate([Rc * .62 * np.cos(k * np.pi / 3), Rc * .62 * np.sin(k * np.pi / 3), 0])
    bob = cil(Rc * .93, 0, a - 2 * e, n=n) - cil(16, -1, a)
    return t(tapa, -a / 2) + t(tapa, a / 2 - e), t(bob, -a / 2 + e)


def tm(m):
    q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)


def comprobar(P, uso):
    print("— choques (mm³, deben ser 0)")
    ks = list(uso)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            v = (uso[a] ^ uso[b]).volume()
            if v > .01: print("   CHOQUE", a, b, round(v, 2))
    for n, (Rc, an) in CARRETES.items():
        for dy in (-(LIBRE - an / 2), 0, LIBRE - an / 2):
            t, b = carrete(Rc, an); c = (t + b).translate([0, dy, .02])
            print(f"   carrete {n} desplazado {dy:+.0f}: base {(c ^ uso['base']).volume():.2f}, rodillos {sum((c ^ uso[k]).volume() for k in ks if 'rodillo' in k):.2f}"
                  f" · hueco a la mesa {centro_carrete(Rc) - Rc:.1f}, base-carrete {c.min_gap(uso['base'], 60):.1f}")
    print("— estabilidad del carrete de 5 kg")
    Rc, an = CARRETES["5 kg"]; zc = centro_carrete(Rc); th = np.arcsin(DX / (Rc + R))
    print(f"   centro a {zc:.0f} mm · para salirse rodando hay que inclinarlo {np.degrees(th):.0f}° · de lado, {np.degrees(np.arctan(an / 2 / (zc - ZA + R * np.cos(th)))):.0f}°")
    for n, kg in (("lleno", LLENO), ("vacío", VACIO)):
        W = kg * G; Nr = W / 2 / np.cos(th); rf = 140 if n == "lleno" else 65
        xa = Rc * np.sin(th)
        tir = lambda mu, r: W / np.cos(th) * mu * r / R * Rc / rf
        print(f"   {n}: empuje en el centro para sacarlo {W * np.tan(th):.0f} N · tirón hacia arriba que lo levanta {W * xa / (rf + xa):.1f} N"
              f" · hilo cuesta ≈{tir(.005, 4):.2f} N con 608, ≈{tir(.3, 4):.1f} N con casquillos (roce 0,3 supuesto)")
    print("— resistencia (muñón Ø7,8, impreso de pie)")
    Nr = LLENO * G / 2 / np.cos(th); q = Nr * (.5 + 5 / 190)                # un borde desplazado 5 mm carga algo más ese lado
    M = q * (WB / 2); s = M / (np.pi * (2 * R_MU) ** 3 / 32)
    print(f"   carga por apoyo {q:.0f} N · flexión {s:.1f} MPa entre capas (rompe a ~25 supuesto) → aguanta ≈{25 / s:.0f} veces el peso del carrete")
    print(f"   si un muñón fallara, el rodillo baja {ZA - R_PEST:.0f} mm hasta la mesa: el carrete no tiene de dónde caer")
    Jt = np.pi / 64 * ((2 * R) ** 4 - (2 * (R - PARED)) ** 4); Mr = Nr / 2 * (Y_HOM + 3.5 - an / 2)
    print(f"   tubo del rodillo {Mr * R / Jt:.2f} MPa")


def main():
    P = {"base": base(), "medio_rodillo": medio_rodillo(), "union": union_(), "casquillo": casquillo()}
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    uso = {"base": P["base"]}
    for s, a in ((1, "der"), (-1, "izq")):
        for l, b in ((1, "a"), (-1, "b")):
            uso[f"rodillo_{a}_{b}"] = al_eje(P["medio_rodillo"], s, l)
            uso[f"rodamiento_{a}_{b}"] = al_eje(rodamiento().translate([0, 0, Y_HOM]), s, l)
    for n, p in P.items():
        tm(p).export(D / f"stl/{n}.stl"); print(f"{n}: {p.volume() / 1000:.1f} cm³, piezas {len(p.decompose())}, {np.round(np.array(p.bounding_box()), 1).tolist()}")
    # zonas reforzadas al laminar: muñón macizo y relleno denso bajo los cuatro asientos
    tm(cil(8.5, 86, Y_HOM + L_MU + .5)).export(D / "stl/zona_munon.stl")
    a = CrossSection.square([27, Y1 - Y0 + 1], True); zonas = Manifold()
    for i in (1, -1):
        for j in (1, -1): zonas += a.translate([i * DX, j * (Y0 + Y1) / 2]).extrude(Z_ALTO)
    tm(zonas).export(D / "stl/zona_asientos.stl")
    # despiece: rodillo izquierdo puesto, derecho abierto encima de su asiento
    up = [0, 0, 62]; m, u, b = P["medio_rodillo"], P["union"], rodamiento().translate([0, 0, Y_HOM])
    sep = lambda q, d: sum((al_eje(q.translate([0, 0, d]), 1, l).translate(up) for l in (1, -1)), Manifold())
    tm(sep(m, 16)).export(D / "stl/uso/despiece_mitades.stl"); tm(sep(b, 34)).export(D / "stl/uso/despiece_rodamientos.stl")
    tm(al_eje(u.translate([0, 0, -L_U / 2]), 1, 1).translate(up)).export(D / "stl/uso/despiece_union.stl")
    for n, p in uso.items(): tm(p).export(D / f"stl/uso/{n}.stl")
    for n, (Rc, an) in CARRETES.items():
        t, b = carrete(Rc, an, False); k = n.replace(" ", ""); tm(t).export(D / f"stl/uso/carrete_{k}_tapas.stl"); tm(b).export(D / f"stl/uso/carrete_{k}_hilo.stl")
    comprobar(P, uso)
    # unión dentro de una mitad: rosca sin interferencia en la fase correcta
    u = P["union"]; mejor = min(((P["medio_rodillo"] ^ u.rotate([0, 0, a]).translate([0, 0, -L_U / 2])).volume(), a) for a in range(0, 360, 10))
    print(f"— rosca: interferencia mínima {mejor[0]:.3f} mm³")


if __name__ == "__main__": main()
