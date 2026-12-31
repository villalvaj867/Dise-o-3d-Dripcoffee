"""K4 · Sobre «Corriente» para filtros V60 (sustituye a la K3: misma función, otra forma).

Un sobre con solapa: los filtros van recostados 9° en un bolsillo de 40 mm útiles; el respaldo se dobla hacia delante a 45° y los
cubre (sin soporte), unido al bolsillo por la pared izquierda. La derecha queda abierta: el filtro sube ~22 mm y sale por ahí.
La curva del borde se repite hacia abajo en nueve surcos que rodean las esquinas.
Se modela en el marco del filtro (x, s hacia arriba, w hacia fuera) y se recuesta al final. Seguro integrado en la celda central.
Uso: python3 filtros_k4.py [--01] [--sacar]   (comprueba y exporta stl/K4_sobre_seguro.stl + bloqueadores + mallas de uso)
  --01: K5, la versión pequeña para filtros V60 01 (stl/K5_sobre_mini_seguro.stl), aligerada para imprimir antes.
"""
import sys
from pathlib import Path
import numpy as np
from manifold3d import Manifold, CrossSection
from shapely.geometry import LineString, Polygon
sys.path.insert(0, str(Path(__file__).parent.parent / "estilos-filtros"))
MINI = "--01" in sys.argv
import filtros_k3 as k3
FILTRO = 107.0 if MINI else 118.0        # borde recto. 01: 100–107 según la tienda (107 = con costura); 02: supuesto, las tiendas dan 120–128
FONDO = 30.0 if MINI else 40.0
for a_ in sys.argv:
    if a_.startswith("--fondo="): FONDO = float(a_[8:])
k3.L_F, k3.FONDO = FILTRO, FONDO         # antes de importar estilos: de aquí salen el marco y las medidas
import estilos as e
s, c1, c3, d, F = e.s, e.c1, e.c3, e.d, e.F
F, UTIL = F + 3, F                       # 3 mm más de hueco: las esquinas redondas de delante no roban fondo útil
cs, ex, une, planta, curva, P = e.cs, e.ex, e.une, e.planta, e.curva, e.P
COL, Y0 = e.COL, e.Y0

T, TR, RG = 3.4, 2.0, 0.9                # pared del bolsillo (lleva los surcos); respaldo y solapa; radio de los cantos
H, R = 65.4, 12.0                        # medio ancho exterior; esquinas (con 15 la esquina interior quitaba 4 mm de fondo)
S0, S1 = 86.0, 20.0                      # altura del frente a la izquierda y a la derecha
SR, RS = 121.0, 20.0                     # hasta dónde sube recto el respaldo; radio del doblez
XI, G = -H + R + 1, 16.0                 # canto de la ventana y su radio
N, PROF = 9, 1.9                         # surcos y su profundidad máxima (V a 45°)
if MINI:                                 # misma forma a escala del 01; paredes de líneas exactas (0,42 × 4 y × 6), menos surcos y sin relleno
    T, TR, RG = 2.6, 1.7, 0.8
    H, R, S0, S1 = d["xR"] + T, 11.0, 76.0, 18.0
    SR, RS, XI, G = FILTRO + 3, 16.0, -H + R + 1, 14.0
    N, PROF = 8, 1.3
WF = F + T; k45 = (d["cA"] - d["sA"]) / (d["cA"] + d["sA"])          # 45° de la pared, visto en el marco recostado
_c = np.array([(-H, S0)] + curva((XI + G, S0), (H - 57.4, S0), (H - 59.4, S1), (H - R, S1)) + [(H, S1)])
frente = lambda x: np.interp(x, _c[:, 0], _c[:, 1])
arco = lambda a, b, n=20: np.linspace(a, b, n)


def solapa(off):
    """Línea (w, s) del respaldo y la solapa, a `off` de la cara interior."""
    pts = [(-off, -60), (-off, SR)]
    for b in arco(np.pi / 2, np.arctan(k45), 16)[1:]: pts.append((RS - (RS + off) * np.sin(b), SR + (RS + off) * np.cos(b)))
    w, q = pts[-1]; return pts + [(80, q + (80 - w) * k45)]


def forma():
    pl = lambda q, w0: Polygon([(-H + q, -w0), (H - q, -w0)] + [(H - q - (R - q) * (1 - np.cos(a)), -(WF - q) + (R - q) * (1 - np.sin(a))) for a in arco(0, np.pi / 2, 14)]
                               + [(-H + q + (R - q) * (1 - np.sin(a)), -(WF - q) + (R - q) * (1 - np.cos(a))) for a in arco(0, np.pi / 2, 14)])
    so, si = solapa(TR), solapa(0)
    fuera = Polygon(so[1:] + [(80, -60), (-60, -60), (-60, SR - 7)]).buffer(0); dentro = Polygon(si[1:] + [(80, 0), (0, 0)]).buffer(0)
    m = planta(cs(pl(0, -40)), -60, 220) ^ ex(cs(fuera), -200, 200)
    m -= planta(cs(pl(T, 0)), 0, 220) ^ ex(cs(dentro), -200, 200)
    m -= ex(cs(Polygon([(-90, -60), (-TR, -60), (-TR, 220), (-90, 220)])), -H + T, H - T)
    ven = Polygon([(XI, 230), (XI, S0 + G)] + [(XI + G - G * np.cos(a), S0 + G - G * np.sin(a)) for a in arco(0, np.pi / 2, 14)]
                  + [(x, frente(x)) for x in np.linspace(XI + G, H, 40)] + [(H + 5, S1), (H + 5, 230)])
    corte = cs(ven).extrude(60).translate([0, 0, F - .5]) + ex(cs(Polygon([(12, S1), (90, S1), (90, 230), (0, 230), (0, S1 + 12), (.9, S1 + 7.4), (3.5, S1 + 3.5), (7.4, S1 + .9)])), H - R, H + 5)
    return m - (corte ^ ex(cs(dentro), -200, 200))


_L = LineString([(-H, -30), (-H, WF - R)] + [(-H + R - R * np.cos(a), WF - R + R * np.sin(a)) for a in arco(0, np.pi / 2)][1:]
                + [(H - R + R * np.sin(a), WF - R + R * np.cos(a)) for a in arco(0, np.pi / 2)] + [(H, -30)])
def punto(u): p = _L.interpolate(min(max(u, 0), _L.length)); return p.x, p.y


def corriente():
    """El borde del sobre repetido hacia abajo: surcos en V que rodean las esquinas y llegan hasta el panel."""
    us = np.r_[np.arange(0, 30 + WF - R, 4), np.arange(30 + WF - R, _L.length, 1.6)]; q = [punto(u) for u in us]; t = []
    alto = np.array([S0 if x < XI + G else frente(x) for x, _ in q]); cama = np.array([-w * d["sA"] + .6 for _, w in q]); g = (alto - cama) / (N + .6)
    for k in range(1, N + 1):
        b = [Manifold.sphere(min(PROF, .3 * gi), 4).translate([x, ci + gi * (k - .1), w]) for (x, w), ci, gi in zip(q, cama, g)]
        t += [Manifold.batch_hull([a, c]) for a, c in zip(b, b[1:])]
    return une(t)


def construye():
    m = forma(); bola = Manifold.sphere(RG, 12)
    m = m.minkowski_difference(bola).minkowski_sum(bola)                       # cantos vivos → radio RG; los rincones no cambian
    m = k3.a_pared(c3, m - corriente())
    if MINI:                                                                    # suelo de 5 costillas de 1,7 (4 líneas): macizo gastaba 25 min en viajes
        z0, z1, r_, prof = d["zp"] + 1.5, d["zp"] + F * d["cA"] - 2.2, 1.0, 17
        cx = [-H + T] + [k * COL for k in (-2, -1, 0, 1, 2)] + [H - T]; tramos = [(p + .85, q - .85) for p, q in zip(cx, cx[1:])]
        tramos[0] = (cx[0] + .01, tramos[0][1]); tramos[-1] = (tramos[-1][0], cx[-1] - .01)
        tramos = [q for q in tramos if q[1] - q[0] > 6]
    else:                                                                       # ventanas del suelo: menos material y el polvo cae
        z0, z1, r_, prof = d["zp"] + 7, d["zp"] + (F - 7) * d["cA"], 3, 25
        tramos = ((-H + T + 9, -34), (-27, 27), (34, H - T - 9))
    for x0, x1 in tramos:
        m -= e.of(e.of(CrossSection.square([x1 - x0, z1 - z0]), -r_), r_).extrude(prof).rotate([-90, 0, 0]).translate([x0, Y0 - 5, z1])
    zr = lambda y: P((y - d["yp"]) / d["cA"], -TR)[0]                           # cartelas: del lomo de cada anclaje al respaldo
    for x in (-COL, COL): m += c1.prisma_yz([(Y0, c3.AB - 1), (Y0, zr(Y0) + 1), (12, zr(12) + 1), (12, c3.AB - 1)], x - 1.5, x + 1.5)
    pieza = c3.recorta(c3.con_anclajes(c3.espalda3(-COL - 17, COL + 17, Y0, 14.0) + (m ^ c3.semiespacio_z(0)), (-COL, COL)))
    pila = k3.a_pared(c3, sector().translate([0, d["ay"]]).extrude(UTIL - 1).translate([0, 0, .5]))
    return pieza, pila


def sector(): return c1.sector(k3.L_F, k3.ANG).rotate(-(90 - k3.ANG / 2)).translate([d["ax"], 0])
def sacar(pieza, w):
    """Filtro rígido de 1 mm a `w` del respaldo: se inclina `a`, sube S1 + 2 y sale por la derecha. (mm³ de roce, a) mínimo."""
    f0 = sector().extrude(1.0); mejor = (1e9, 0)
    for a in (0, 2, 4, 7, 10):
        g = f0.rotate([a, 0, 0]).translate([0, d["ay"] + .3, w]); ch = lambda q: (k3.a_pared(c3, g.translate(q)) ^ pieza).volume()
        v = max([ch([0, h, 0]) for h in range(0, 24, 4)] + [ch([x, S1 + 2, 0]) for x in range(0, 135, 9)]); mejor = min(mejor, (round(v, 1), a))
    return mejor


K = "K5_sobre_mini_seguro" if MINI else "K4_sobre_seguro"
s.SEG[K] = (construye, (-COL, COL), 0.0, 6.0, 9.0, s.Y_D - Y0)
if __name__ == "__main__":
    for q in ("bloqueo", "uso"): (s.D / "stl" / q).mkdir(exist_ok=True, parents=True)
    if "--sacar" in sys.argv:
        a = s.construye(K); m = a[0] + a[1]
        for w in (.5, 10, 20, UTIL - 1.5): print(f"      filtro a {w} mm del respaldo: roce {sacar(m, w)} (mm³, inclinación)", flush=True)
        sys.exit()
    print(s.revisa(K), flush=True)
    cuerpo, lengua, pila = s.construye(K); p = cuerpo + lengua; b = p.bounding_box()
    for n, m in (("cuerpo", cuerpo), ("lengua", lengua), ("vacio", p)): s.cu.a_tri(m.transform(s.cu.A_IMPRESION)).export(s.D / f"stl/uso/{K}_{n}.stl")
    print(f"      {b[3]-b[0]:.1f} × {b[4]-b[1]:.1f}, asoma {b[5]:.1f} mm · pila/pieza {(pila ^ p).volume():.2f} mm³")
