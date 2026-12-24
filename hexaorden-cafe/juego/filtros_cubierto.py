"""K2 · Caseta de filtros V60: soporte cubierto y compacto para HexaOrden (sustituye a la cuna, demasiado grande).

El filtro aplanado (sector R 118 × 91°) se guarda apoyado en uno de sus bordes RECTOS, con la punta en la esquina
de abajo a la izquierda: ocupa 118 × 118 en vez de los 168 de ancho que pide con la punta abajo. Techo a dos aguas
a 45° que sigue la curva del filtro: cubre del polvo y se imprime de pie sin soportes (solo un puente corto arriba).
Abierto por delante: el filtro se inclina hacia fuera y sale por encima del labio.
Un anclaje central; espalda hasta y 26,5, el mismo tope de seguro que los ganchos J1 y J2.
Rígido con poco material: pared fina con un ala trasera contra el panel (sección en L).
"""
import numpy as np
from manifold3d import Manifold, CrossSection

T, RG = 1.3, 0.55                # pared (3 líneas) y radio de los cantos
HOLG, FONDO = 1.5, 12.0          # holgura del filtro; grueso de la pila (el de la cuna)
ALA, LABIO, PUENTE = 7.0, 20.0, 28.0
L_F, ANG = 118.0, 91.0           # V60 02 supuesto (medir)


def construye(c3, placa=None):
    c1, Y0, AB, SQ2 = c3.c1, c3.Y0, c3.AB, c3.SQ2
    sob = L_F * np.sin(np.radians(ANG - 90))                    # el sector abre 1° más que la escuadra
    ancho = L_F + sob + 2 * HOLG
    xL, xR, yF = -ancho / 2, ancho / 2, Y0 + T
    ax, ay = xL + HOLG + sob, yF + 0.2                          # punta del filtro
    k1 = ax + ay + (L_F + HOLG) * SQ2                           # agua derecha: x + y = k1 (tangente a la curva)
    k2 = ay + L_F + sob - ax + HOLG * SQ2                       # agua izquierda: y − x = k2 (esquina del filtro)
    cx, cy = (k1 - k2) / 2, (k1 + k2) / 2; yt = cy - PUENTE / 2
    punta = c1.poli([(xL, yF), (xR, yF), (xR, k1 - xR), (cx, cy), (xL, xL + k2)])
    dentro = punta ^ c1.bajo(yt)
    abajo = CrossSection.square([400, 40]).translate([-200, Y0 - 20])
    dentro = dentro.offset(-5).offset(5) + (dentro ^ abajo)     # esquinas de arriba redondeadas
    fuera = dentro.offset(T)
    zf = AB + FONDO + T
    aro = (fuera.offset(-RG) - dentro.offset(RG)).extrude(zf - RG + 3).translate([0, 0, -3])
    ala = (fuera.offset(-RG) - punta.offset(-ALA + RG)).extrude(3 + T - RG).translate([0, 0, -3])
    lab = (fuera.offset(-RG) ^ c1.bajo(Y0 + LABIO - RG)).extrude(T - 2 * RG).translate([0, 0, zf - T + RG])
    lab -= Manifold.cylinder(20, 34 + RG, 34 + RG, 128).translate([0, Y0 + LABIO + 34 - 8, zf - 10])
    cuerpo = c3.suave(aro + ala + lab, RG) ^ c3.semiespacio_z(0)
    for x0, x1 in ((xL + 12, -8), (8, xR - 12)):                # suelo abierto: menos material y no junta polvo
        cuerpo -= c3.c2.caja_r(x0, x1, 7.5, zf - T - 2.5, 0, 6, 3).rotate([90, 0, 0]).translate([0, Y0 + 4, 0])
    pieza = c3.recorta(c3.con_anclajes((placa or c3.espalda3(-17, 17, Y0, 26.5)) + cuerpo, (0,)))
    sector = c1.sector(L_F, ANG).rotate(-(90 - ANG / 2)).translate([ax, ay])
    return pieza, sector.extrude(FONDO - 1).translate([0, 0, AB + .5]), dict(ancho=ancho + 2 * T, yt=yt + T - Y0, zf=zf, punta=(ax, ay), sector=sector)


def sacar(c3, pieza, d):
    """Un filtro (1 mm) pegado atrás: ¿sale inclinándolo y subiéndolo por su plano, sin doblar? Choque máx. mejor ruta."""
    yb = d["punta"][1]; mejor = (1e9, None)
    f = d["sector"].extrude(1.0).translate([0, -yb, 0])
    for z0 in (6, 9, 12, 15):
        for a in (6, 8, 10, 12, 14):
            g = f.rotate([a, 0, 0]).translate([0, yb + .3, z0]); u = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))])
            ch = max((g.translate(list(u * s)) ^ pieza).volume() for s in np.arange(0, 60, 3))
            if ch < mejor[0]: mejor = (ch, (z0, a))
    return round(mejor[0], 2), mejor[1]
