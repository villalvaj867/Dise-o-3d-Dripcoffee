"""Accesorios de café para HexaOrden — ronda 3: la misma familia de la ronda 2, con detalle.

Lenguaje común (pocos detalles, todos con función y todos imprimibles de pie sin soportes):
  1. Canto «gota»: todas las aristas vistas se redondean con una gota de r 1,6 (Minkowski):
     arriba son curvas, abajo terminan en 45°, así que el redondeo no crea voladizos.
  2. Línea de sombra: espalda y cuerpo se redondean por separado; donde se juntan queda
     un pliegue fino que separa visualmente el accesorio de la placa (parece flotar).
  3. Estriado solo donde se toca (labio de las fundas, frente de la pinza, aro de cesta):
     estrías verticales de paso 3 mm, verticales también en la impresión, que esconden
     las líneas de capa.
  4. Ganchos: varilla que se afina de Ø9 a Ø7 y remate en gota; la J apoya un pie plano.

Forma, medidas y anclajes iguales a la ronda 2 (conceptos2.py). Atrezo con medidas supuestas.
Uso: python3 hexaorden-cafe/conceptos3.py
"""
import importlib.util
from pathlib import Path
import numpy as np
from manifold3d import Manifold

H = Path(__file__).parent
_s = importlib.util.spec_from_file_location("c2", H / "conceptos2.py")
c2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(c2)
c1, ib = c2.c1, c2.ib
Y0, COL, AB = c2.Y0, c2.COL, c2.AB
union, con_anclajes, revolver_y, caja_r = c2.union, c2.con_anclajes, c2.revolver_y, c2.caja_r
R = 1.6                      # radio del canto gota
SQ2 = np.sqrt(2)


# ---------- lenguaje común -----------------------------------------------------------------
def gota(r=R, seg=24):
    """Gota con la punta hacia −y (abajo en la impresión): esfera + cono tangente a 45°."""
    return Manifold.batch_hull([Manifold.sphere(r, seg),
                                Manifold.cube([0.02] * 3, True).translate([0, -r * SQ2, 0])])


def suave(m, r=R):
    return m.minkowski_sum(gota(r))


def caja_in(x0, x1, y0, y1, z0, z1, r=R, rp=1.0):
    """Caja encogida lo justo para que, tras `suave`, mida x0..x1 · y0..y1 · z0..z1."""
    return caja_r(x0 + r, x1 - r, y0 + r * SQ2, y1 - r, z0 + r, z1 - r, max(rp - r, 0.2))


def semiespacio_z(z0=0.0):
    return Manifold.cube([2000, 2000, 1000]).translate([-1000, -1000, z0])


def espalda3(x0, x1, y0, y1, rp=6.0):
    """Espalda z 0..5: cara trasera plana contra el panel, cantos delanteros en gota."""
    m = suave(caja_r(x0 + R, x1 - R, y0 + R * SQ2, y1 - R, -3, AB - R, rp - R))
    return m ^ semiespacio_z(0)


def capsula(p0, p1, r):
    return Manifold.batch_hull([Manifold.sphere(r, 20).translate(list(p0)), Manifold.sphere(r, 20).translate(list(p1))])


def estrias_frente(x0, x1, y0, y1, z_cara, paso=3.0, r=0.9, prof=0.55):
    """Estrías verticales (en y) sobre una cara frontal plana en z = z_cara."""
    n = int((x1 - x0) // paso)
    xs = (x0 + x1) / 2 + (np.arange(n) - (n - 1) / 2) * paso
    zc = z_cara + r - prof
    return union(capsula((x, y0, zc), (x, y1, zc), r) for x in xs)


# ---------- E · F  fundas de balanza -------------------------------------------------------------
def funda3(ancho, grosor, alto_lado, alto_labio, xs):
    e = 2 * R + 0.4                                         # pared 3,6: lo mínimo que admite el canto gota
    xi = ancho / 2
    zf = AB + grosor + e                                     # cara delantera del labio
    suelo = caja_in(-xi - e, xi + e, Y0, Y0 + e, AB - 2, zf)
    suelo -= caja_r(-7 - R, 7 + R, Y0 - 5, Y0 + 10, AB + 5 - R, zf - e - 3 + R, 2)     # ranura: cable y migas
    lados = union(Manifold.batch_hull([caja_in(s0, s1, Y0, Y0 + alto_lado, AB - 2, AB + 8),
                                       caja_in(s0, s1, Y0, Y0 + alto_labio + 8, zf - 8, zf)])
                  for s0, s1 in ((-xi - e, -xi), (xi, xi + e)))         # canto superior en pendiente
    labio = caja_in(-xi - e, xi + e, Y0, Y0 + alto_labio, zf - e, zf, rp=5)
    rm = 30.0                                                           # muesca: arco amplio y poco profundo
    labio -= Manifold.cylinder(20, rm + R, rm + R, 128).translate([0, Y0 + alto_labio + rm - 8, zf - 10])
    cuerpo = suave(suelo + lados + labio)
    cuerpo -= estrias_frente(-xi - e + 6, xi + e - 6, Y0 + 4, Y0 + alto_labio - 5, zf)
    esp = espalda3(-xi - e, xi + e, Y0, max(14, alto_lado * 0.7))
    return con_anclajes(esp + cuerpo, xs)


def e_mini():
    w, t = 102.0, 20.0
    return funda3(w, t, 62, 26, (-COL, COL)), c2.balanza(100, 100, 18, AB + 1)


def f_normal():
    w, t = 164.0, 33.0
    return funda3(w, t, 80, 34, (-2 * COL, 0, 2 * COL)), c2.balanza(160, 130, 30, AB + 1.5)


# ---------- G  aro de filtros de cesta -----------------------------------------------------------
def g_cesta():
    rr = lambda h: c2.R_C0 + 1.6 + (c2.R_C1 - c2.R_C0) * h / c2.H_C
    h0, h1, pared = 8.0, 24.0, 3.5
    alto = h1 - h0
    zc = AB + c2.R_C1 + 2 + 3
    ri0, ri1 = rr(h0) + 1.0, rr(h1) + 1.0
    anillo = suave(revolver_y([(ri0 + R, R * SQ2), (ri0 + pared - R, R * SQ2),
                               (ri1 + pared - R, alto - R), (ri1 + R, alto - R)], 0, Y0, zc))
    # 24 estrías sobre el exterior cónico (eco de los pliegues del filtro); ninguna mira a la pared
    ro0, ro1 = ri0 + pared, ri1 + pared
    est = []
    for f in np.radians(np.arange(0, 360, 15)):
        if abs(np.degrees(f) - 180) < 40:
            continue
        p = lambda rho, y: (rho * np.sin(f), y, zc + rho * np.cos(f))
        est.append(capsula(p(ro0 + 0.35 + (ro1 - ro0) * 2.5 / alto, Y0 + 2.5),
                           p(ro0 + 0.35 + (ro1 - ro0) * (alto - 3.5) / alto, Y0 + alto - 3.5), 0.9))
    anillo -= union(est)
    puente = suave(Manifold.batch_hull([caja_in(-25, 25, Y0, 14, AB - 2, AB + 2),
                                        caja_in(-17, 17, Y0, Y0 + alto, zc - ri0 - pared - 3, zc - ri0 - pared + 1)]))
    hueco = revolver_y([(0, -10), (rr(h0 - 10) + 0.6, -10), (rr(h1 + 20) + 0.6, alto + 20), (0, alto + 20)], 0, Y0, zc)
    pieza = con_anclajes(espalda3(-44, 44, Y0, 14) + (puente - hueco) + anillo)
    return pieza, c2.pila_cesta().translate([0, Y0 - h0, zc])


# ---------- H  atril de cucharas de cata --------------------------------------------------------
def h_cucharas():
    n, paso, fondo = 4, 30.0, 30.0
    w = n * paso + 4
    bloque = caja_in(-w / 2, w / 2, Y0, 14, AB - 2, AB + fondo, rp=4)
    xs = [-w / 2 + 2 + paso / 2 + k * paso for k in range(n)]
    zc = AB + 18
    for x in xs:                       # ranura cortada antes de redondear: la boca queda abocinada
        bloque -= Manifold.cube([11 + 2 * R, 60, fondo + 10]).translate([x - 5.5 - R, Y0 - 20, zc - 2 - R])
    bloque = suave(bloque)
    props = []
    for x in xs:
        bloque -= Manifold.cylinder(6, 9, 15, 48).rotate([-90, 0, 0]).translate([x, 14 - 6 + 0.01, zc])  # asiento del cuenco
        props.append(c2.cuchara().translate([x, 14 - 6 + 4, zc]))
    return con_anclajes(espalda3(-w / 2, w / 2, Y0, 14) + bloque, (-COL, COL)), union(props)


# ---------- I  pinza de bolsa --------------------------------------------------------------------
def i_bolsa():
    w, z_r, g = 150.0, 34.0, 2.6
    zf = z_r + 10
    bloque = suave(caja_in(-w / 2, w / 2, Y0, 14, AB - 2, zf, rp=6))
    ranura = Manifold.cube([w - 12, 30, g]).translate([-(w - 12) / 2, Y0 - 1, z_r - g / 2])
    boca = Manifold.batch_hull([Manifold.cube([w - 12, 0.01, 6.0]).translate([-(w - 12) / 2, Y0 - 0.5, z_r - 3.0]),
                                Manifold.cube([w - 12, 0.01, g]).translate([-(w - 12) / 2, Y0 + 4.0, z_r - g / 2])])
    bloque -= ranura + boca                                  # boca abocinada (≈ 23°): la bolsa entra sola
    for k in range(-6, 7):
        bloque += Manifold.cube([1.2, 22, 0.6]).translate([k * 10 - 0.6, Y0 + 4, z_r - g / 2 - 0.01])
    bloque -= estrias_frente(-w / 2 + 8, w / 2 - 8, Y0 + 4, 14 - 4, zf)
    a = c2.i_bolsa()[1]
    return con_anclajes(espalda3(-w / 2, w / 2, Y0, 14) + bloque, (-COL, COL)), a


# ---------- J  ganchos ---------------------------------------------------------------------------
def varilla_t(pts, radios, r_gota):
    """Varilla de radio variable por cadena de esferas; remate en gota (punta hacia abajo)."""
    esf = [Manifold.sphere(r, 32).translate(list(p)) for p, r in zip(pts, radios)]
    tramos = [Manifold.batch_hull([esf[i], esf[i + 1]]) for i in range(len(esf) - 1)]
    p = pts[-1]
    remate = Manifold.batch_hull([Manifold.sphere(r_gota, 32).translate(list(p)),
                                  Manifold.cube([0.02] * 3, True).translate([p[0], p[1] - r_gota * SQ2, p[2]])])
    return union(tramos + [remate])


def curva_j(x, r_fondo=4.5, rc=10.0, pie=1.0):
    """J: sale a 45° de la espalda, su fondo pisa la cama con un pie plano de `pie` mm y sube."""
    cy = Y0 + r_fondo + rc - pie
    k = rc * np.cos(np.pi / 4)
    cz = 5.5 + k - (cy - k - 6.0)
    arco = [(x, cy + rc * np.sin(a), cz + rc * np.cos(a)) for a in np.radians(np.linspace(-135, 0, 10))]
    sube = [(x, cy + d, cz + rc) for d in (8.0, 16.0, 24.0)]
    pts = [(x, 6.0, 5.5)] + arco + sube
    radios = [4.5] * (1 + len(arco)) + [4.2, 3.9, 3.6]
    return varilla_t(pts, radios, 5.4)


def pastilla3(w, alto=18.0):
    return espalda3(-w / 2, w / 2, Y0, alto, rp=6.0)


def recorta(m):
    return m ^ Manifold.cube([2000, 2000, 2000]).translate([-1000, Y0, -1000])


def j1_jota():
    return con_anclajes(recorta(pastilla3(34) + curva_j(0)), (0,)), None


def j2_doble():
    return con_anclajes(recorta(pastilla3(58) + curva_j(-16) + curva_j(16)), (0,)), None


def j3_clavijas():
    w = 4 * 34.0
    pieza = pastilla3(w, 16)
    for k in range(4):
        x = -w / 2 + 17 + k * 34
        pts = [(x, -8.0 + d, 5.5 + d) for d in np.linspace(0, 34, 5)]
        esf = [Manifold.sphere(r, 32).translate(list(q)) for q, r in zip(pts, np.linspace(4.5, 3.4, 5))]
        pieza += union(Manifold.batch_hull([esf[i], esf[i + 1]]) for i in range(4))
        # remate: bola r 5 desplazada hacia arriba, enrasada con la cara inferior de la varilla (sin voladizo)
        c = np.array(pts[-1]) + (5.0 - 3.4) * np.array([0, 1, -1]) / SQ2 + np.array([0, 1, 1]) / SQ2 * 1.5
        pieza += Manifold.batch_hull([esf[-1], Manifold.sphere(5.0, 32).translate(list(c))])
    return con_anclajes(pieza, (-COL, COL)), None


CONCEPTOS = {"E_balanza_mini": e_mini, "F_balanza_normal": f_normal, "G_filtros_cesta": g_cesta,
             "H_cucharas_cata": h_cucharas, "I_pinza_bolsa": i_bolsa,
             "J1_gancho_jota": j1_jota, "J2_gancho_doble": j2_doble, "J3_clavijas": j3_clavijas}
DOS = c2.DOS


def main():
    pan9 = c1.panel(9, 9)
    for k, f in CONCEPTOS.items():
        p, prop = f()
        t = ib.a_tri(p)
        vol, isl = c2.revisar_impresion(p)
        sx, sy = c1.lugar(4, 4, k in DOS)
        q = p.translate([sx, sy, 0])
        choque = [round((q ^ pan9).volume(), 2), round((q.translate([0, 5, 0]) ^ pan9).volume(), 2)]
        print(f"{k}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm, {t.volume/1000:.0f} cm³, "
              f"y min {p.bounding_box()[1]:.2f}, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}, "
              f"voladizo>45° {vol} mm², islas {isl}, choque panel {choque}")
        sx, sy = c1.lugar(3, 3, k in DOS)
        partes = {"panel": c1.panel(7, 7).translate([-sx, -sy, 0]), "pieza": p}
        if prop is not None:
            partes["atrezo"] = prop
        c1.exportar("r3_" + k, partes)
    pared()


def pared():
    """Misma pared que la ronda 2 (panel 28 × 10), con las piezas de la ronda 3."""
    pan = c1.panel(28, 10)
    piezas, props = [], []
    for k, (i, j) in c2.POS.items():
        p, prop = CONCEPTOS[k]()
        x, y = c1.lugar(i, j, k in DOS)
        piezas.append(p.translate([x, y, 0]))
        if prop is not None:
            props.append(prop.translate([x, y, 0]))
    c1.exportar("r3_pared", {"panel": pan, "pieza": union(piezas), "atrezo": union(props)})


if __name__ == "__main__":
    main()
