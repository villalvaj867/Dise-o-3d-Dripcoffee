"""Soporte de filtros V60 para HexaOrden — tres alternativas nuevas (sustituyen al abanico «rayos»).

  K  Cono     — una copa cónica separada de la pared, como un gotero: los filtros se guardan ya
                abiertos, encajados unos dentro de otros. Estrías verticales por fuera.
  L  Cuna     — solo la punta: una V baja recoge la pila de filtros planos, que se apoyan en el panel.
                El papel es el protagonista; el soporte casi desaparece.
  M  Varillas — tres varillas que salen del vértice como las varillas de un abanico de mano y
                sujetan la pila plana por delante; abajo, una V corta.

Lenguaje de la ronda 3 (canto gota, línea de sombra, remates en gota). Imprimen de pie: el punto
más bajo es y = −24,7 en la cama, sin islas ni caras > 45° salvo la punta de la uña del anclaje.
Medidas de filtro: V60 02 (aplanado: sector R 118 × 91°; abierto: cono de 60°, generatriz 118).
Uso: python3 hexaorden-cafe/filtros_v60.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from manifold3d import Manifold

H = Path(__file__).parent
_s = importlib.util.spec_from_file_location("c3", H / "conceptos3.py")
c3 = importlib.util.module_from_spec(_s); _s.loader.exec_module(c3)
c1, c2 = c3.c1, c3.c2
Y0, AB, R, SQ2 = c3.Y0, c3.AB, c3.R, c3.SQ2
union, suave, espalda3, capsula, recorta = c3.union, c3.suave, c3.espalda3, c3.capsula, c3.recorta
revolver_y, con_anclajes, varilla_t = c3.revolver_y, c3.con_anclajes, c3.varilla_t
T30 = np.tan(np.radians(30))
L_F = 118.0                                  # generatriz del filtro V60 02


# ---------- K  Cono ----------------------------------------------------------------------------
def filtros_abiertos(n_mm=12.0):
    """Pila de filtros abiertos encajados (cono de 60°), vértice en el origen, eje y."""
    h = L_F * np.cos(np.radians(30))
    ext = [(0, 0), (h * T30, h), (0, h)]
    inn = [(0, n_mm), (h * T30, h + n_mm), (0, h + n_mm)]
    return revolver_y(ext, 0, 0, 0) - revolver_y(inn, 0, 0, 0)


def k_cono():
    pared, alto, holg = 4.0, 50.0, 0.8
    suelo = 4.0                                              # fondo macizo bajo el vértice del filtro
    zc = AB + L_F * np.sin(np.radians(30)) + 3              # la boca del filtro (r 59) libra la pared
    ri = lambda h: max(h, 0) * T30 + holg / np.cos(np.radians(30))     # interior: filtro + holgura
    # copa: perfil (r, h) desde la cama; se encoge R para que `suave` la devuelva a su medida
    re0 = 10.0
    perfil = [(0, R * SQ2), (re0 - R, R * SQ2), (ri(alto - suelo) + pared - R, alto - R),
              (ri(alto - suelo) + R, alto - R), (ri(0) + R, suelo - R), (0, suelo - R)]
    copa = suave(revolver_y(perfil, 0, Y0, zc))
    copa -= Manifold.cylinder(30, 3.0, 3.0, 32).rotate([-90, 0, 0]).translate([0, Y0 - 5, zc])   # desagüe Ø6
    # estrías verticales por fuera (sobre la cara exterior real), ninguna hacia la pared
    ro = lambda h: re0 + (ri(alto - suelo) + pared - re0) * h / alto
    est = []
    for f in np.radians(np.arange(0, 360, 12)):
        if abs(np.degrees(f) - 180) < 50:
            continue
        p = lambda h: (np.sin(f) * (ro(h) + 0.35), Y0 + h, zc + np.cos(f) * (ro(h) + 0.35))
        est.append(capsula(p(14), p(alto - 4), 0.9))
    copa -= union(est)
    # alma: aleta vertical desde la cama hasta la espalda (sin voladizo: la cara inferior es la cama)
    alma = suave(Manifold.batch_hull([c3.caja_in(-7, 7, Y0, 14, AB - 2, AB + 4),
                                      c3.caja_in(-5, 5, Y0, Y0 + alto - 6, zc - ri(alto - suelo) - pared - 6, zc - 8)]))
    hueco = revolver_y([(0, suelo), (ri(0), suelo), (ri(alto + 40), alto + 40 + suelo), (0, alto + 40 + suelo)], 0, Y0, zc)
    pieza = recorta(con_anclajes(espalda3(-22, 22, Y0, 14) + (alma - hueco) + copa, (0,)))
    prop = filtros_abiertos().translate([0, Y0 + suelo + holg * 1.5, zc])
    return pieza, prop


# ---------- L  Cuna ----------------------------------------------------------------------------
def v_exterior(apice, t, alto, semi):
    """V exterior con semiángulo `semi` (≤ 44,5°: cara inferior a ≥ 45° en la impresión) que contiene al
    sector desplazado `t` hasta `alto` sobre el vértice. El sector V60 abre 91° (45,5° por lado): sin esto,
    la cara de abajo de cada lado queda 0,5° más tumbada que el límite de 45°."""
    a_s, b = np.radians(c1.ANG_F / 2), np.radians(semi)
    hondo = (alto * np.tan(a_s) + t / np.cos(a_s)) / np.tan(b) - alto       # vértice exterior más bajo
    h = alto + 20
    return c1.poli([(0, apice - hondo), (h * np.tan(b) + hondo * np.tan(b), apice + h),
                    (-(h + hondo) * np.tan(b), apice + h)])


def l_cuna(alto_v=42.0, alto_fr=30.0, xs=(0,), esp=24, semi=None):
    apice = Y0 + 6.0
    S = c1.sector().translate([0, apice])
    pila = c1.PILA
    z0, zf = AB - 2, AB + pila + 2 + 4
    ext = S.offset(6 - R) if semi is None else v_exterior(apice, 6 - R, alto_v, semi) ^ S.offset(40)
    lados = ((ext - S.offset(0.6 + R)) ^ c1.bajo(apice + alto_v - R)).extrude(zf - R - z0).translate([0, 0, z0])
    frente = (ext ^ c1.bajo(apice + alto_fr - R)).extrude(4 - 2 * R + 0.4).translate([0, 0, zf - 4 + R - 0.2])
    cuna = suave(lados + frente)
    esp = espalda3(-esp, esp, Y0, 14)
    pieza = recorta(con_anclajes(esp + cuna, xs))
    filtros = S.extrude(pila).translate([0, 0, AB + 0.6])
    return pieza, filtros


# ---------- M  Varillas ------------------------------------------------------------------------
def m_varillas():
    apice = Y0 + 6.0
    S = c1.sector().translate([0, apice])
    pila = c1.PILA
    z0, zf = AB - 2, AB + pila + 2 + 4
    alto_v = 22.0
    lados = ((S.offset(6 - R) - S.offset(0.6 + R)) ^ c1.bajo(apice + alto_v - R)).extrude(zf - R - z0).translate([0, 0, z0])
    frente = (S.offset(6 - R) ^ c1.bajo(apice + 16 - R)).extrude(4 - 2 * R + 0.4).translate([0, 0, zf - 4 + R - 0.2])
    base = suave(lados + frente)
    zr = zf - 1.4                                            # eje de las varillas: delante de la pila
    varillas = []
    for ang, largo in ((-30, 92.0), (0, 100.0), (30, 92.0)):   # radiales desde el vértice: ≤ 30° de la vertical
        u = np.array([np.sin(np.radians(ang)), np.cos(np.radians(ang))])
        r0 = 8.0
        pts = [(*(np.array([0, apice]) + u * (r0 + d)), zr) for d in np.linspace(0, largo, 6)]
        varillas.append(varilla_t(pts, np.linspace(3.2, 2.8, 6), 3.0))   # gota pequeña: su punta cae dentro de la varilla
    esp = espalda3(-24, 24, Y0, 14)
    pieza = recorta(con_anclajes(esp + base + union(varillas), (0,)))
    filtros = S.extrude(pila).translate([0, 0, AB + 0.6])
    return pieza, filtros


COL = c1.COL


def l2_cuna_grande():
    """Cuna más alta (pedido del usuario: la 1.ª dejaba mucho filtro al aire): abraza ~2/3 del filtro."""
    return l_cuna(alto_v=82.0, alto_fr=62.0, xs=(-COL, COL), esp=36, semi=44.5)


CONCEPTOS = {"K_cono": k_cono, "L_cuna": l_cuna, "M_varillas": m_varillas, "L2_cuna_grande": l2_cuna_grande}
DOS = ("L2_cuna_grande",)


def main(solo=None):
    pan9 = c1.panel(11, 11)
    for k, f in CONCEPTOS.items():
        if solo and k not in solo:
            continue
        p, prop = f()
        t = c1.ib.a_tri(p)
        vol, isl = c2.revisar_impresion(p)
        sx, sy = c1.lugar(5, 5, k in DOS)
        q = p.translate([sx, sy, 0])
        print(f"{k}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm, {t.volume/1000:.0f} cm³, "
              f"y min {p.bounding_box()[1]:.2f}, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}, "
              f"voladizo>45° {vol} mm², islas {isl}, panel {round((q ^ pan9).volume(), 2)}/{round((q.translate([0, 5, 0]) ^ pan9).volume(), 2)}, "
              f"atrezo∩pieza {round((prop ^ p).volume(), 2)}, atrezo∩panel {round((prop.translate([sx, sy, 0]) ^ pan9).volume(), 2)}")
        sx, sy = c1.lugar(3, 2, k in DOS)
        c1.exportar("f_" + k, {"panel": c1.panel(7, 7).translate([-sx, -sy, 0]), "pieza": p, "atrezo": prop})
        c1.exportar("f_" + k + "_sola", {"pieza": p})


if __name__ == "__main__":
    import sys
    main(sys.argv[1:] or None)
