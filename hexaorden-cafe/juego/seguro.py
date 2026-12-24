"""Seguro integrado en la espalda (sustituye al tope suelto): balanza normal, J1, J2, J3 y filtros K2.

Una lengüeta horizontal al pie de la espalda lleva un diente que entra 1,6 mm en la celda vecina al anclaje, justo bajo
su borde de arriba. Al colgar la pieza cede contra el panel y, al bajar los 5 mm, hace clic: ya no puede subir.
Para soltarla se tira de la pestaña hacia fuera y se sube. Nace en la cama (sin soporte) y todo su perfil es el mismo
en cada capa: flexiona en el plano de las capas, nunca entre ellas.
Uso: python3 seguro.py [nombres]   (comprueba y exporta stl/<nombre>.stl)
"""
import sys
from multiprocessing import Pool
import numpy as np
from manifold3d import Manifold
import juego as j

c1, c2, c3, cu, COL, Y0, D = j.c1, j.c2, j.c3, j.cu, j.COL, j.Y0, j.D
E_LEN, DIENTE = 1.2, 1.6                       # grueso de la lengüeta; entrada del diente en la celda
Y_D, Y_T = -15.8, -14.6                        # canto del diente (el alma del panel empieza en −15,5); techo del hueco
X_R, X_E = -14.6, 9.5                          # raíz y final del hueco, respecto al centro de la celda del diente
L = 4.4 - X_R                                  # de la raíz al punto del diente que apoya
E_MOD = 3000.0                                 # PLA, supuesto


def lengua(xc, sale, alto):
    """Lengüeta + diente + pestaña (hasta z = sale; `alto` = altura de la pestaña desde la cama)."""
    ex = lambda pts, y1: c1.poli([(x + xc, -z) for x, z in pts]).extrude(y1 - Y0).rotate([-90, 0, 0]).translate([0, Y0, 0])
    brazo = ex([(X_R - 1, 0), (X_R - 1, 2.6), (X_R, 2.6), (X_R + 1.6, 1.5), (X_R + 4, E_LEN), (7.5, E_LEN), (7.5, 0)], Y_D)
    diente = ex([(-.6, .2), (0.2, -.8), (4.4, -DIENTE), (5.0, -1.0), (5.0, .2)], Y_D)
    pest = ex([(3.4, E_LEN - .2), (3.4, sale - .6), (4.0, sale), (6.9, sale), (7.5, sale - .6), (7.5, sale - 1.5), (4.9, sale - 1.5), (4.9, E_LEN - .2)], Y0 + alto)
    return brazo + diente + pest


def placa(b0, b1, y1):
    """Espalda en A: base ancha (aloja la lengüeta) y remate estrecho."""
    q = lambda b, y0, y1: c3.caja_b(-b + c3.R, b - c3.R, y0 + c3.R * c3.SQ2, y1 - c3.R, -3, c3.AB - c3.R, 1.2)
    return c3.suave(Manifold.batch_hull([q(b0, Y0, -8), q(b1, y1 - 14, y1)])) ^ c3.semiespacio_z(0)


BASE = 34.0
j1 = lambda: (c3.con_anclajes(c3.recorta(placa(BASE, 15, 18) + c3.curva_j(0)), (0,)), None)
j2 = lambda: (c3.con_anclajes(c3.recorta(placa(BASE, 26, 18) + c3.curva_j(-17) + c3.curva_j(17)), (0,)), None)
def f():
    v = (COL + X_R, COL + X_E, 0)
    return c3.funda3(164.0, 33.0, 80, 34, (-2 * COL, 0, 2 * COL), 51.5, (v, (-v[1], -v[0], 5))), c3.f_normal()[1]


# nombre: (constructor, anclajes, celda del diente, z del hueco, pestaña: z, alto)
SEG = {
    "F_balanza_seguro": (f, (-2 * COL, 0, 2 * COL), COL, 6.0, 9.0, 3.8),
    "J1_jota_seguro": (j1, (0,), COL, 6.0, 9.0, Y_D - Y0),
    "J2_doble_seguro": (j2, (0,), COL, 6.0, 9.0, Y_D - Y0),
    "J3_clavijas_seguro": (lambda: c3.j3_clavijas(16.0), (-COL, COL), 0.0, 6.0, 9.0, Y_D - Y0),
    "K2_filtros_seguro": (lambda: j.fc.construye(c3, placa(BASE, 13, 14))[:2], (0,), COL, 9.0, 4.8, Y_D - Y0),
}


def construye(k):
    fn, anc, xc, zh, sale, alto = SEG[k]
    p, prop = fn()
    p -= Manifold.cube([X_E - X_R, Y_T - Y0 + 1, zh + 1]).translate([xc + X_R, Y0 - 1, -1])
    if k[:2] in ("J1", "J2", "K2"):                       # pie de la columna junto a la pestaña: sin él nace en una sola línea
        p += Manifold.cube([BASE - .3 - xc - X_E, 5.0, 4.4]).translate([xc + X_E, Y0, 0])
    return p, lengua(xc, sale, alto), prop


def cede(m, xc, d):
    """Lengüeta flexionada: `d` mm en el diente (viga en voladizo; recta más allá)."""
    def w(v):
        s = max(0.0, v[0] - xc - X_R); u = min(s, L); z = d * (3 * L * u * u - u ** 3) / (2 * L ** 3) + d * 1.5 / L * max(0, s - L)
        return (v[0], v[1], v[2] + z)
    return m.refine_to_length(1.0).warp(w)


def revisa(k):
    fn, anc, xc, zh, sale, alto = SEG[k]; n = len(anc)
    cuerpo, len_, prop = construye(k); p = cuerpo + len_; t = cu.a_tri(p); pan = j.panel_de(anc)
    v = lambda a, b: round((a ^ b).volume(), 3)
    vol, isl = c2.revisar_impresion(p)
    choca = lambda q: v(q, pan) > .02
    sube = next(a for a in np.arange(0, 6, .05) if choca(p.translate([0, a, 0])))
    # ladear sobre cada extremo: cuánto sube el otro lado (con un anclaje, el borde de la pieza)
    b = p.bounding_box(); ext = (anc[0], anc[-1]) if n > 1 else (-15., 15.); giro = 0
    for piv, otro in (ext, ext[::-1]):
        LL = abs(otro - piv); s = np.sign(otro - piv)
        giro = max(giro, next(a for a in np.arange(0, 6, .1) if choca(p.translate([-piv, -3, 0]).rotate([0, 0, s * np.degrees(a / LL)]).translate([piv, 3, 0])) or a > 5.8))
    fl = cede(len_, xc, DIENTE + .1); q = cuerpo + fl
    libre = cu.montaje(q, pan)                                               # poner y quitar con la lengüeta cedida
    propio = v(cede(len_, xc, DIENTE + .5) - Manifold.cube([3, 60, 60]).translate([xc + X_R - 2.9, -40, -30]), cuerpo)
    entra = v(p.translate([0, 5, 0]), pan)                                    # sin ceder choca: el diente se apoya en el panel
    cae = None if prop is None else v(prop.translate([0, -4, 0]), p) - v(prop, p)
    def caras(t):                                                             # mm² que miran abajo a > 46°
        q_ = t.face_normals[:, 1] < -np.sin(np.radians(46)); cen = t.triangles_center
        q_ &= (cen[:, 2] > 0.01) & (cen[:, 1] > Y0 + .05) & (np.abs(cen[:, 1] - Y_T) > .01)      # el techo del hueco es un puente
        if k[0] == "K": q_ &= cen[:, 1] < 104
        return t.area_faces[q_].sum()
    eps = 1.5 * E_LEN * DIENTE / L ** 2; F = 3 * E_MOD * (Y_D - Y0) * E_LEN ** 3 / 12 * DIENTE / L ** 3
    cu.a_tri(p.transform(cu.A_IMPRESION)).export(D / f"stl/{k}.stl")
    for a, x in enumerate(anc):
        for h, (y0, y1) in enumerate(((-15.0, 3.6), (Y0 - 0.5, -21.0))):
            cu.a_tri(Manifold.cube([16, y1 - y0, 4.1]).translate([x - 8, y0, -4.15]).transform(cu.A_IMPRESION)).export(D / f"stl/bloqueo/{k}_{2*a+h}.stl")
    cu.a_tri(Manifold.cube([b[3] - b[0] + 30, b[4] - b[1] + 10, b[5] + 7.7]).translate([b[0] - 15, b[1] - 5, -2.7]).transform(cu.A_IMPRESION)).export(D / f"stl/bloqueo/{k}_cuerpo.stl")
    for s, m in (("panel", pan), ("atrezo", prop)):
        if m is not None: cu.a_tri(m.transform(cu.A_IMPRESION)).export(D / f"stl/uso/{k}_{s}.stl")
    nc = len(t.split(only_watertight=False)); mal = caras(t) - caras(cu.a_tri(fn()[0]))     # solo lo que añade el seguro
    ok = t.is_watertight and nc == 1 and isl <= n and v(p, pan) == 0 and .2 <= sube <= .6 and giro < 3 and libre == 0 and propio == 0 and entra > 1 \
        and mal < 1 and (prop is None or (cae > 5 and v(prop, q) < 150))
    return (f"{'OK ' if ok else 'MAL'} {k}: {t.extents.round(1).tolist()} mm, {t.volume/1000:.1f} cm³, estanca {t.is_watertight}, cuerpos {nc}, voladizo {vol} mm² / {isl} islas ({n} anclajes), y mín {b[1]:.2f}\n"
            f"      panel {v(p, pan)} · sube {sube:.2f} mm (se suelta a 3,85) · ladeado {giro:.1f} · montar/quitar cedida {libre} · lengüeta cedida/cuerpo {propio} · diente contra panel al entrar {entra}\n"
            f"      objeto/pieza {v(prop, q) if prop else '—'}, al caer 4 mm lo frena {cae} · caras > 46° añadidas: {mal:.1f} mm² · deformación {eps*100:.2f} %, fuerza ≈ {F:.1f} N")


if __name__ == "__main__":
    for d in ("bloqueo", "uso"): (D / "stl" / d).mkdir(exist_ok=True, parents=True)
    with Pool(4) as pool:
        for r in pool.imap(revisa, sys.argv[1:] or list(SEG)): print(r, flush=True)
