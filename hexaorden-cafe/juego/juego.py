"""Juego de accesorios de café para HexaOrden, listos para el tope de seguro (tope-seguro/, sin cambios).

Ocho piezas de la ronda 3 (el abanico V60 lo sustituye la cuna, ya impresa). El tope va en una celda libre,
apoyado sobre la espalda del accesorio, y mide lo mismo para todos; por eso la espalda termina siempre en
y = 14 + 12,5·k (k entero): 0,3 mm bajo el tope. Cambia solo la altura de la espalda en E, F, J1, J2 y J3.

  pieza                 anclajes (x)     tope en (x, +y)   espalda hasta (antes)
Uso: python3 juego.py        (comprueba y exporta stl/, en orientación de impresión: de pie)
AVISO: anclaje y panel reconstruidos de la guía v0.4; medidas de los objetos supuestas (ver MEDIDAS).
"""
import importlib.util, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from manifold3d import Manifold

D = Path(__file__).parent


def _mod(n, f):
    s = importlib.util.spec_from_file_location(n, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


c3 = _mod("c3", D.parent / "conceptos3.py")
tp = _mod("tp", D.parent / "tope-seguro/tope.py")
fc = _mod("fc", D / "filtros_cubierto.py")
c1, c2, cu, COL, Y0 = c3.c1, c3.c2, tp.cu, c3.COL, c3.Y0

# nombre: (constructor, anclajes, (x, dy) del tope)
JUEGO = {
    "E_balanza_mini": (lambda: c3.e_mini(39.0), (-COL, COL), (0, 25.0)),
    "F_balanza_normal": (lambda: c3.f_normal(51.5), (-2 * COL, 0, 2 * COL), (0, 37.5)),
    "G_filtros_cesta": (c3.g_cesta, (-COL, COL), (0, 0)),
    "H_cucharas_cata": (c3.h_cucharas, (-2 * COL, 0, 2 * COL), (COL, 0)),
    "I_pinza_bolsa": (c3.i_bolsa, (-COL, COL), (0, 0)),
    "J1_gancho_jota": (lambda: c3.j1_jota(26.5), (0,), (0, 12.5)),
    "J2_gancho_doble": (lambda: c3.j2_doble(26.5), (0,), (0, 12.5)),
    "K2_filtros_cubierto": (lambda: fc.construye(c3)[:2], (0,), (0, 12.5)),
    "J3_clavijas": (lambda: c3.j3_clavijas(14.0), (-COL, COL), (0, 0)),
}


def panel_de(anc):
    sx, sy = c1.lugar(5, 3, 0 not in anc)
    return c1.panel(11, 9).translate([-sx, -sy, 0])


def revisa(k):
    f, anc, (tx, dy) = JUEGO[k]
    p, prop = f(); t = cu.a_tri(p); pan = panel_de(anc); v = lambda a, b: round((a ^ b).volume(), 3)
    tope = tp.solido().translate([tx, dy, 0]); alto = tope.translate([0, 0.2, 0])      # 0,2 = juego del tope
    vol, isl = c2.revisar_impresion(p); n = len(anc)
    sube = lambda q: v(q, alto) > .02
    c = next(a for a in np.arange(0, 4, .05) if sube(p.translate([0, a, 0]))) - .05
    # girar en el plano de la pared sobre un anclaje extremo: ¿cuánto sube el más lejano? (0,3 = roce admitido)
    giro = 0.0
    if n > 1:
        for piv, otro in ((anc[0], anc[-1]), (anc[-1], anc[0])):
            L = abs(otro - piv); sg = np.sign(otro - piv)
            a = next(a for a in np.arange(0, 5, .1) if sube(p.translate([-piv, -3, 0]).rotate([0, 0, sg * np.degrees(a / L)]).translate([piv, 3, 0]))) - .1
            giro = max(giro, a)
    # poner/quitar el tope con el accesorio colgado (pata cedida): sale recto y luego hacia arriba
    # voladizo real del cuerpo: caras que miran abajo a > 46° (sin las uñas, z < 0, ni la cama)
    q_ = t.face_normals[:, 1] < -np.sin(np.radians(46)); cen = t.triangles_center
    q_ &= (cen[:, 2] > 0.01) & (cen[:, 1] > Y0 + .05)
    if k.startswith("K2"): q_ &= cen[:, 1] < 104                          # puente de 28 mm del techo, a propósito
    peor = t.area_faces[q_].sum()
    donde = f" en y {cen[q_, 1].min():.1f}..{cen[q_, 1].max():.1f}, z {cen[q_, 2].min():.1f}..{cen[q_, 2].max():.1f}" if q_.any() else ""
    fz, e, P, U = tp.ceder((1.4, tp.Y_PAD), tp.TRASLAPE + .1)
    rig, rig_f, pata, flex_f, raiz = tp.perfiles()
    ced = tp.prisma(tp.une(tp.unary_union([rig_f, raiz]), tp.deforma(flex_f, P, U)), tp.Z1, tp.Z0, .4) + \
        tp.prisma(tp.une(tp.unary_union([rig, raiz]), tp.deforma(pata, P, U)), tp.Z_F, tp.Z1 + 1.5, .3)
    ced = ced.translate([tx, dy, 0]); amb = pan + p
    sal = max([v(ced.translate([0, 0, z]), amb) for z in np.arange(0, 8.3, 1)] + [v(ced.translate([0, y, 8.2]), amb) for y in np.arange(0, 60, 3.)])
    # si hay techo no se puede subir: ¿sale recto hacia fuera?
    sal = min(sal, max(v(ced.translate([0, 0, z]), amb) for z in np.arange(0, 40, 2.)))
    b = p.bounding_box()
    cae = None if prop is None else v(prop.translate([0, -4, 0]), p) - v(prop, p)     # el objeto baja 4 mm: ¿lo para la pieza?
    cu.a_tri(p.transform(cu.A_IMPRESION)).export(D / f"stl/{k}.stl")
    for j, x in enumerate(anc):
        for q, (y0, y1) in enumerate(((-15.0, 3.6), (Y0 - 0.5, -21.0))):
            cu.a_tri(Manifold.cube([16, y1 - y0, 4.1]).translate([x - 8, y0, -4.15]).transform(cu.A_IMPRESION)).export(D / f"stl/bloqueo/{k}_{2*j+q}.stl")
    # el cuerpo no necesita soporte: un bloqueador lo cubre entero desde 2,7 mm detrás de la espalda
    cu.a_tri(Manifold.cube([b[3] - b[0] + 30, b[4] - b[1] + 10, b[5] + 7.7]).translate([b[0] - 15, b[1] - 5, -2.7])
             .transform(cu.A_IMPRESION)).export(D / f"stl/bloqueo/{k}_cuerpo.stl")
    for s, q in (("tope", tope), ("panel", pan), ("atrezo", prop)):
        if q is not None: cu.a_tri(q.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{k}_{s}.stl")
    ok = (t.is_watertight and len(t.split(only_watertight=False)) == 1 and isl <= n and v(p, tope) == v(p, pan) == v(tope, pan) == 0
          and (prop is None or v(prop, tope) == 0) and (prop is None or (cae > 5 and v(prop, p) < 150)) and c < 2 and giro < 3 and sal < .02 and cu.montaje(p, pan) == 0)
    return (f"{'OK ' if ok else 'MAL'} {k}: {t.extents.round(1).tolist()} mm (z {b[2]:.1f}..{b[5]:.1f}), {t.volume/1000:.0f} cm³, estanca {t.is_watertight}, "
            f"cuerpos {len(t.split(only_watertight=False))}, voladizo {vol} mm² / {isl} islas ({n} anclajes), y mín {b[1]:.2f}\n"
            f"      choques: panel {v(p, pan)}, tope {v(p, tope)}, tope/panel {v(tope, pan)}, tope/objeto {v(prop, tope) if prop is not None else '—'}, "
            f"objeto/pieza {v(prop, p) if prop is not None else '—'}, al caer 4 mm la pieza lo frena {cae} mm³, montaje {cu.montaje(p, pan)}, sacar tope {sal}\n"
            f"      caras del cuerpo > 46°: {peor:.1f} mm²{donde}\n"
            f"      con tope sube {c:.2f} mm; ladeado {giro:.2f} mm (se suelta a 3,85)")


if __name__ == "__main__":
    for d in ("bloqueo", "uso"): (D / "stl" / d).mkdir(exist_ok=True, parents=True)
    with Pool(4) as pool:
        for r in pool.imap(revisa, sys.argv[1:] or list(JUEGO)):
            print(r, flush=True)
