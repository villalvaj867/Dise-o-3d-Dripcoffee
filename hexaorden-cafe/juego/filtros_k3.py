"""K3 · Caseta de filtros V60 recostada (sustituye a la K2: se imprimió mal, los filtros caían al frente y cabían pocos).

Misma idea que la K2 (filtro apoyado en un borde recto, punta abajo a la izquierda, techo a dos aguas), con tres cambios:
  1. Los filtros descansan RECOSTADOS 9° hacia la pared sobre un respaldo calado y un suelo a escuadra con él:
     la gravedad los lleva atrás; para caer al frente tendrían que pasar la vertical. Labio delantero de 22 mm.
  2. Fondo de 40 mm (antes 12): un paquete entero.
  3. Para imprimir: pared de 1,7 (antes 1,3), techo en pico sin puente, respaldo en celosía a 45° que arriostra
     paredes y techo, 2 anclajes y cartelas detrás. Todo nace de la cama; sin soportes salvo las uñas.
Seguro integrado en la celda central (seguro.py). Medidas del filtro V60 02 supuestas (R 118, 91°).
Uso: python3 filtros_k3.py      (comprueba y exporta stl/K3_filtros_seguro.stl + bloqueadores + mallas de uso)
"""
import sys
import numpy as np
from manifold3d import Manifold, CrossSection, JoinType

T, RG = 1.7, 0.5                 # pared y radio de los cantos
HOLG, FONDO = 2.0, 40.0          # holgura del filtro; grueso de la pila
LABIO, INCL, TF = 22.0, 9.0, 2.4 # labio delantero (con 30 el filtro de delante no salía sin doblarse); recostado (°); suelo mínimo
L_F, ANG = 118.0, 91.0           # V60 02 supuesto (medir)
Y_ESP = 14.0                     # la espalda termina aquí
RO = JoinType.Round


def of(c, d): return c.offset(d, RO, 2.0, 48)


def medidas(c3):
    sob = L_F * np.sin(np.radians(ANG - 90)); ancho = L_F + sob + 2 * HOLG
    xL, xR = -ancho / 2, ancho / 2; ax, ay = xL + HOLG + sob, 0.2
    k1 = ax + ay + (L_F + HOLG) * c3.SQ2; k2 = ay + L_F + sob - ax + HOLG * c3.SQ2
    a = np.radians(INCL); alto_f = ay + L_F + sob + HOLG
    return dict(xL=xL, xR=xR, ax=ax, ay=ay, k1=k1, k2=k2, cx=(k1 - k2) / 2, cy=(k1 + k2) / 2, sA=np.sin(a), cA=np.cos(a),
                yp=c3.Y0 + TF, zp=alto_f * np.sin(a) + T * np.cos(a) + 0.4, WF=FONDO + T)


def a_pared(c3, m):
    """Del marco de la caseta (x, s a lo largo del respaldo, w hacia fuera) al de la pared."""
    d = medidas(c3); return m.rotate([-INCL, 0, 0]).translate([0, d["yp"], d["zp"]])


def construye(c3):
    c1, Y0, AB, COL = c3.c1, c3.Y0, c3.AB, c3.COL
    d = medidas(c3); xL, xR, WF = d["xL"], d["xR"], d["WF"]
    rect = lambda x0, x1, s0, s1: CrossSection.square([x1 - x0, s1 - s0]).translate([x0, s0])
    punta = c1.poli([(xL, 0), (xR, 0), (xR, d["k1"] - xR), (d["cx"], d["cy"]), (xL, xL + d["k2"])])
    dentro = of(of(punta, -6), 6) + (punta ^ rect(-200, 200, -1, 20))            # esquinas de arriba redondas…
    dentro += punta ^ rect(d["cx"] - 9, d["cx"] + 9, d["cy"] - 9, d["cy"] + 1)   # …menos el pico: redondo dejaba un arco plano de 8 mm
    fuera = of(dentro, T)
    dentro_b, fuera_b = dentro + rect(xL, xR, -60, 5), fuera + rect(xL - T, xR + T, -60, 5)
    ext = lambda cs, w0, w1: cs.extrude(w1 - w0).translate([0, 0, w0])
    # celosía a 45°: todos los cantos de los huecos se imprimen solos y arriostra en las dos direcciones
    p = 30.0; rombo = c1.poli([(-12, 0), (0, -12), (12, 0), (0, 12)])
    red = CrossSection.batch_boolean([rombo.translate([i * p / 2, j * p / 2 + 4]) for i in range(-6, 7) for j in range(0, 12) if (i + j) % 2 == 0], __import__("manifold3d").OpType.Add)
    huecos = [h for h in (red ^ of(dentro, -8) ^ rect(-200, 200, 10, 300)).decompose() if h.area() > 60]
    huecos = CrossSection.batch_boolean(huecos, __import__("manifold3d").OpType.Add)
    piezas = [
        ext(of(fuera_b, -RG) - of(dentro_b, RG), -32, 0),                         # paredes y techo hasta el panel
        ext(of(fuera, -RG) - of(dentro, RG), -1, WF - RG),                        # caseta
        ext(of(fuera, -RG) - of(huecos, RG), -T + RG, -RG),                       # respaldo
        ext(rect(xL - T + RG, xR + T - RG, -60, -RG), -T + RG, WF - RG),          # suelo: cuña maciza hasta la cama
        ext(rect(xL - T + RG, xR + T - RG, -60, LABIO - RG) - CrossSection.circle(34 + RG, 128).translate([0, LABIO + 24]), WF - T + RG, WF - RG),   # labio
    ]
    cuerpo = a_pared(c3, c3.suave(Manifold.batch_boolean(piezas, __import__("manifold3d").OpType.Add), RG))
    # ventanas en el suelo (verticales en la impresión): menos material, y el polvo de papel cae
    z0, z1 = d["zp"] + 7, d["zp"] + (FONDO - 7) * d["cA"]
    for x0, x1 in ((xL + 9, -34), (-27, 27), (34, xR - 9)):
        cuerpo -= of(of(CrossSection.square([x1 - x0, z1 - z0]), -3), 3).extrude(60).rotate([-90, 0, 0]).translate([x0, Y0 - 5, z1])
    # cartelas: del lomo de cada anclaje al respaldo
    zr = lambda y: d["zp"] - (y - d["yp"] + T * d["sA"]) / d["cA"] * d["sA"] - T * d["cA"]
    for x in (-COL, COL):
        cuerpo += c1.prisma_yz([(Y0, AB - 1), (Y0, zr(Y0) + 1), (Y_ESP - 2, zr(Y_ESP - 2) + 1), (Y_ESP - 2, AB - 1)], x - 1.5, x + 1.5)
    pieza = c3.recorta(c3.con_anclajes(c3.espalda3(-COL - 17, COL + 17, Y0, Y_ESP) + (cuerpo ^ c3.semiespacio_z(0)), (-COL, COL)))
    sector = c1.sector(L_F, ANG).rotate(-(90 - ANG / 2)).translate([d["ax"], d["ay"]])
    pila = a_pared(c3, sector.extrude(FONDO - 5).translate([0, 0, .5]))
    return pieza, pila, dict(d, sector=sector, alto=d["cy"] + T + TF, huecos=huecos)


def sacar(c3, pieza, d, w0):
    """Un filtro (1 mm) a `w0` del respaldo: se inclina hacia fuera sobre su canto de abajo y sube por su plano, o sube recto 33 mm y sale. Choque mínimo."""
    f = d["sector"].extrude(1.0).translate([0, -d["ay"], 0]); mejor = (1e9, None)
    for a in (3, 6, 10, 15, 20, 25, 30, 35, 40):
        g = f.rotate([a, 0, 0]).translate([0, d["ay"] + .3, w0])
        for n, u in (("plano", np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))])), ("recto", np.array([0, 1., 0]))):
            ruta = [u * s for s in np.arange(0, 130, 4)] if n == "plano" else [u * s for s in np.arange(0, LABIO + 3, 3)] + [u * (LABIO + 3) + np.array([0, 0, w]) for w in np.arange(4, 70, 4)]
            ch = max((a_pared(c3, g.translate(list(q))) ^ pieza).volume() for q in ruta)
            if ch < mejor[0]: mejor = (ch, (a, n))
    return round(mejor[0], 2), mejor[1]


if __name__ == "__main__":
    import seguro as s
    c3, K = s.c3, "K3_filtros_seguro"
    s.SEG[K] = (lambda: construye(c3)[:2], (-s.COL, s.COL), 0.0, 6.0, 9.0, s.Y_D - s.Y0)
    for q in ("bloqueo", "uso"): (s.D / "stl" / q).mkdir(exist_ok=True, parents=True)
    print(s.revisa(K), flush=True)
    cuerpo, lengua, pila = s.construye(K); d = construye(c3)[2]; p = cuerpo + lengua
    for n, m in (("cuerpo", cuerpo), ("lengua", lengua), ("vacio", p)): s.cu.a_tri(m.transform(s.cu.A_IMPRESION)).export(s.D / f"stl/uso/{K}_{n}.stl")
    b = p.bounding_box()
    print(f"      asoma {b[5]:.1f} mm del panel · alto {b[4]-b[1]:.1f} · fondo útil {FONDO:.0f} mm (K2: 12) · recostado {INCL:.0f}°: el canto alto del filtro queda {L_F*d['sA']:.1f} mm detrás del de abajo")
    print(f"      choque pila/pieza {(pila ^ p).volume():.2f} · sacar el de atrás {sacar(c3, p, d, .5)} · el de delante {sacar(c3, p, d, FONDO - 2)}  (mm³, ángulo)")
