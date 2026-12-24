"""Accesorios de café para HexaOrden — ronda 3: la misma familia de la ronda 2, con detalle.

Lenguaje común (pocos detalles, todos con función y todos imprimibles de pie sin soportes):
  1. Canto «gota»: todas las aristas vistas se redondean con una gota de r 1,6 (Minkowski):
     arriba son curvas, abajo terminan en 45°, así que el redondeo no crea voladizos.
  2. Línea de sombra: espalda y cuerpo se redondean por separado; donde se juntan queda
     un pliegue fino que separa visualmente el accesorio de la placa (parece flotar).
  3. Estriado solo donde se toca (labio de las fundas, frente del riel de bolsa, aro de cesta):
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


def caja_b(x0, x1, y0, y1, z0, z1, r):
    """caja_r con las dos esquinas de abajo a 45° tangentes al arco: de pie, un cuarto de círculo junto a la
    cama sería un voladizo casi horizontal en las primeras capas."""
    r = min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)      # mismo límite que caja_r
    assert x1 > x0 and y1 > y0 and z1 > z0, 'pieza más delgada que su redondeo: desaparecería'
    c = r * (2 - SQ2)
    cs = c1.poli([(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - r), (x0, y1 - r), (x0, y0 + c)])
    return caja_r(x0, x1, y0, y1, z0, z1, r) + cs.extrude(z1 - z0).translate([0, 0, z0])


def caja_in(x0, x1, y0, y1, z0, z1, r=R, rp=1.0):
    """Caja encogida lo justo para que, tras `suave`, mida x0..x1 · y0..y1 · z0..z1."""
    return caja_b(x0 + r, x1 - r, y0 + r * SQ2, y1 - r, z0 + r, z1 - r, max(rp - r, 0.2))


def semiespacio_z(z0=0.0):
    return Manifold.cube([2000, 2000, 1000]).translate([-1000, -1000, z0])


def espalda3(x0, x1, y0, y1, rp=6.0):
    """Espalda z 0..5: cara trasera plana contra el panel, cantos delanteros en gota."""
    m = suave(caja_b(x0 + R, x1 - R, y0 + R * SQ2, y1 - R, -3, AB - R, rp - R))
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
SUELO = 4.4                   # con el canto gota, menos de R·(1+√2) = 3,9 no deja suelo


def funda3(ancho, grosor, alto_lado, alto_labio, xs, y_esp=None, ventanas=((-7, 7, 5),)):
    e = 2 * R + 0.4                                         # pared 3,6: lo mínimo que admite el canto gota
    xi = ancho / 2
    zf = AB + grosor + e                                     # cara delantera del labio
    suelo = caja_in(-xi - e, xi + e, Y0, Y0 + SUELO, AB - 2, zf)
    for v0, v1, dz in ventanas:                                          # ranuras: cable, migas, dedo del seguro
        suelo -= caja_r(v0 - R, v1 + R, Y0 - 5, Y0 + 10, AB + dz - R, zf - e - 3 + R, 2)
    lados = union(Manifold.batch_hull([caja_in(s0, s1, Y0, Y0 + alto_lado, AB - 2, AB + 8),
                                       caja_in(s0, s1, Y0, Y0 + alto_labio + 8, zf - 8, zf)])
                  for s0, s1 in ((-xi - e, -xi), (xi, xi + e)))         # canto superior en pendiente
    labio = caja_in(-xi - e, xi + e, Y0, Y0 + alto_labio, zf - e, zf, rp=5)
    rm = 30.0                                                           # muesca: arco amplio y poco profundo
    labio -= Manifold.cylinder(20, rm + R, rm + R, 128).translate([0, Y0 + alto_labio + rm - 8, zf - 10])
    cuerpo = suave(suelo + lados + labio)
    cuerpo -= estrias_frente(-xi - e + 6, xi + e - 6, Y0 + 4, Y0 + alto_labio - 5, zf)
    esp = espalda3(-xi - e, xi + e, Y0, y_esp or max(14, alto_lado * 0.7))
    return con_anclajes(esp + cuerpo, xs)


def e_mini(y_esp=None):
    w, t = 102.0, 20.0
    return funda3(w, t, 62, 26, (-COL, COL), y_esp), c2.balanza(100, 100, 18, AB + 1).translate([0, SUELO - 3.0, 0])


def f_normal(y_esp=None):
    w, t = 164.0, 33.0
    return funda3(w, t, 80, 34, (-2 * COL, 0, 2 * COL), y_esp), c2.balanza(160, 130, 30, AB + 1.5).translate([0, SUELO - 3.0, 0])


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


# ---------- H  riel de cucharas de cata ---------------------------------------------------------
CU_R, CU_H, CU_L, CU_ANG = 21.0, 15.0, 125.0, 12.0   # cuenco Ø42 × 15 de hondo, mango 125 a 12° (a medir)
CU_RANURA = 9.5                                      # el mango pasa; la paleta (13) apoya


def ancho_mango(t):
    """Ancho del mango a lo largo (t 0 → cuello, 1 → punta): 7 → 8,5 y abre a paleta de 13."""
    return float(np.interp(t, [0, 0.72, 0.82, 1.0], [7.0, 8.5, 13.0, 13.0]))


def cuchara_cata():
    """Cuchara de cata genérica (acero): cuenco casi semiesférico y mango plano que sale del borde.
    Ejes locales: borde en z = 0, boca hacia +z, mango hacia +x subiendo CU_ANG."""
    rs = (CU_R ** 2 + CU_H ** 2) / (2 * CU_H)
    c = [0, 0, rs - CU_H]
    casco = Manifold.sphere(rs, 96).translate(c) - Manifold.sphere(rs - 1.2, 96).translate(c)
    casco ^= Manifold.cube([200, 200, 100]).translate([-100, -100, -100])            # z ≤ 0
    a = np.radians(CU_ANG); d = np.array([np.cos(a), 0, np.sin(a)])
    p0 = np.array([CU_R - 2.0, 0, -1.0])
    ts = np.linspace(0, 1, 14)
    discos = [Manifold.cylinder(2.4, ancho_mango(t) / 2, ancho_mango(t) / 2, 40, True)
              .rotate([0, -CU_ANG, 0]).translate(list(p0 + d * CU_L * t)) for t in ts]
    mango = union(Manifold.batch_hull([discos[i], discos[i + 1]]) for i in range(len(discos) - 1))
    return casco + mango


def cuchara_colgada(x, y_apoyo, z_mango):
    """Cuchara colgada boca abajo por la paleta: mango vertical hacia arriba, cuenco abajo mirando
    hacia fuera. El punto donde el mango mide CU_RANURA queda a la altura y_apoyo."""
    m = cuchara_cata().rotate([0, CU_ANG, 0])        # mango horizontal (+x local), boca 12° hacia el mango
    T = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float).T   # x local → +y guía, y local → −x, z → z
    m = m.transform(np.c_[T, np.zeros(3)])
    a = np.radians(CU_ANG)
    p0 = np.array([CU_R - 2.0, 0, -1.0])
    zr = -p0[0] * np.sin(a) + p0[2] * np.cos(a)       # z del eje del mango tras girar
    xr = p0[0] * np.cos(a) + p0[2] * np.sin(a)
    t_ap = float(np.interp(CU_RANURA, [8.5, 13.0], [0.72, 0.82]))
    y_loc = xr + CU_L * t_ap                         # altura (y guía) del apoyo antes de mover
    return m.translate([x, y_apoyo - y_loc, z_mango - zr])


def h_cucharas():
    """Riel en cuña: nace en la cama junto a la pared y sube a 45° hasta el frente. Cuatro ranuras
    abiertas al frente; el mango entra de frente, la paleta apoya arriba y el cuenco cuelga debajo
    mirando hacia fuera."""
    n, paso = 4, 48.0
    w = n * paso + 2
    zf, zh, yt, h_frente = 34.0, 24.0, 14.0, 9.0      # cara inferior a 44,7° (dy ≥ dz)
    yb_f = yt - h_frente                                         # canto inferior del frente
    perfil = [(Y0 + R * SQ2, AB - 2), (yt - R, AB - 2), (yt - R, zf - R), (yb_f + R * SQ2, zf - R)]
    yq = yb_f + R * SQ2 - (zf - R - (AB - 2))                    # la cara inferior baja a 45° hacia la pared
    if yq > Y0 + R * SQ2:
        perfil.append((yq, AB - 2))
    cuña = c1.prisma_yz(perfil, -w / 2 + R, w / 2 - R)
    xs = [(k - (n - 1) / 2) * paso for k in range(n)]
    for x in xs:                                                 # ranura cortada antes de redondear: boca abocinada
        cuña -= Manifold.cube([CU_RANURA + 2 * R, 80, 40]).translate([x - CU_RANURA / 2 - R, Y0 - 30, zh - 2.0 - R])
    cuña = suave(cuña)
    props = [cuchara_colgada(x, yt, zh) for x in xs]
    pieza = con_anclajes(espalda3(-w / 2, w / 2, Y0, yt) + cuña, (-2 * COL, 0, 2 * COL))
    return recorta(pieza), union(props)


# ---------- A  abanico de filtros V60 («rayos») ----------------------------------------------------
def a_filtros():
    """El abanico de la ronda 1 con el lenguaje de la ronda 3 y un gesto: 11 rayos calados en el
    frente, que nacen en el vértice como el pliegue del filtro y dejan ver el papel blanco."""
    from manifold3d import CrossSection
    apice = Y0 + 8.0
    S = c1.sector().translate([0, apice])
    lab_lado, hondo = apice + 56, 12.0                          # borde del frente: lados altos, centro bajo
    xs_b = np.linspace(-140, 140, 141)
    borde = [(x, lab_lado - hondo * np.exp(-(x / 34) ** 2)) for x in xs_b]
    bajo_borde = c1.poli(borde + [(140, -400), (-140, -400)])
    z_fr0 = AB + c1.PILA + 2                                      # cara trasera del frente
    zf = z_fr0 + 4.0
    esp_in = S.offset(8 - R).extrude(AB - R + 3).translate([0, 0, -3])
    bandas = ((S.offset(8 - R) - S.offset(0.8 + R)) ^ c1.bajo(lab_lado - R)).extrude(z_fr0 - (AB - 2)).translate([0, 0, AB - 2])
    frente = (S.offset(8 - R) ^ bajo_borde.offset(-R)).extrude(zf - R - (z_fr0 + R)).translate([0, 0, z_fr0 + R])
    cuerpo = suave(bandas + frente)
    # rayos: ranuras pasantes que se ensanchan de 1,6 a 3,4 mm hacia fuera
    rayos = []
    for ang in np.radians(np.linspace(-36, 36, 11)):
        u = np.array([np.sin(ang), np.cos(ang)])
        r0 = 17.0
        r1 = r0
        while True:                                               # alarga el rayo hasta 6 mm del borde
            p = np.array([0, apice]) + u * (r1 + 1)
            if p[1] + 7.5 > lab_lado - hondo * np.exp(-(p[0] / 34) ** 2):
                break
            r1 += 1
        a0 = np.array([0, apice]) + u * r0
        a1 = np.array([0, apice]) + u * r1
        cs = CrossSection.circle(0.8, 24).translate(list(a0)) + CrossSection.circle(1.7, 24).translate(list(a1))
        rayos.append(cs.hull().extrude(30).translate([0, 0, z_fr0 - 5]))
    cuerpo -= union(rayos)
    esp = suave(esp_in) ^ semiespacio_z(0)
    pieza = recorta(con_anclajes(esp + cuerpo, (0,)))
    filtros = S.extrude(c1.PILA).translate([0, 0, AB + 0.6])
    return pieza, filtros


# ---------- I  pinza de bolsa --------------------------------------------------------------------
def i_bolsa():
    """Riel de bolsa: la bolsa enrollada (con su alambre o una pinza, 4–10 mm de grueso) entra deslizando por la
    derecha en un canal; los hombros la sostienen y solo el cuello pasa por la ranura de 3 mm. La ranura recta de
    la primera versión no retenía nada: la bolsa se salía por su peso."""
    w, z_r, g, a = 150.0, 34.0, 3.0, 12.0
    zf = z_r + 10
    bloque = suave(caja_in(-w / 2, w / 2, Y0, 14, AB - 2, zf, rp=6))
    y_h, y_t = Y0 + 10, 2.0                                    # hombros de 10 mm; paredes del canal hasta y 2
    x0, x1 = -w / 2 + 6, w / 2 + 5                             # cerrado a la izquierda, abierto a la derecha
    canal = c1.prisma_yz([(Y0 - 1, z_r - 3), (Y0 - 0.5, z_r - 3), (Y0 + 4, z_r - g / 2), (y_h, z_r - g / 2), (y_h, z_r - a / 2),
                          (y_t, z_r - a / 2), (y_t + a / 2, z_r), (y_t, z_r + a / 2), (y_h, z_r + a / 2),   # techo a dos aguas, 45°
                          (y_h, z_r + g / 2), (Y0 + 4, z_r + g / 2), (Y0 - 0.5, z_r + 3), (Y0 - 1, z_r + 3)], x0, x1)
    bloque -= canal
    bloque -= estrias_frente(-w / 2 + 8, w / 2 - 8, Y0 + 4, 14 - 4, zf)
    caja = lambda dx, y0, y1, dz: Manifold.cube([dx, y1 - y0, dz]).translate([-dx / 2 + 3, y0, z_r - dz / 2])
    bolsa = caja(130, y_h + .1, y_h + 12, 8) + caja(130, Y0 - 14, y_h + 1, 1.2) + Manifold.batch_hull(
        [caja(130, Y0 - 210, Y0 - 209, 64), caja(130, Y0 - 14, Y0 - 13.5, 1.2)])
    return con_anclajes(espalda3(-w / 2, w / 2, Y0, 14) + bloque, (-COL, COL)), bolsa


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
    # pie: las dos tangentes a 45° de la curva se prolongan hasta la cama (el arco solo sería casi horizontal ahí)
    esf = [Manifold.sphere(r_fondo, 32).translate([x, cy + a * rc / SQ2, cz + b * rc / SQ2]) for a, b in ((-1, -1), (-2, 0), (-1, 1))]
    return varilla_t(pts, radios, 5.4) + Manifold.batch_hull(esf[:2]) + Manifold.batch_hull(esf[1:])


def pastilla3(w, alto=18.0):
    return espalda3(-w / 2, w / 2, Y0, alto, rp=6.0)


def recorta(m):
    return m ^ Manifold.cube([2000, 2000, 2000]).translate([-1000, Y0, -1000])


def j1_jota(alto=18.0):
    return con_anclajes(recorta(pastilla3(34, alto) + curva_j(0)), (0,)), None


def j2_doble(alto=18.0):
    return con_anclajes(recorta(pastilla3(58, alto) + curva_j(-16) + curva_j(16)), (0,)), None


def j3_clavijas(alto=16.0):
    w = 4 * 34.0
    pieza = pastilla3(w, alto)
    for k in range(4):
        x = -w / 2 + 17 + k * 34
        pts = [(x, -8.0 + d, 5.5 + d) for d in np.linspace(0, 34, 5)]
        esf = [Manifold.sphere(r, 32).translate(list(q)) for q, r in zip(pts, np.linspace(4.5, 3.4, 5))]
        pieza += union(Manifold.batch_hull([esf[i], esf[i + 1]]) for i in range(4))
        # remate: bola r 5 desplazada hacia arriba, enrasada con la cara inferior de la varilla (sin voladizo)
        c = np.array(pts[-1]) + (5.0 - 3.4) * np.array([0, 1, -1]) / SQ2 + np.array([0, 1, 1]) / SQ2 * 1.5
        pieza += Manifold.batch_hull([esf[-1], Manifold.sphere(5.0, 32).translate(list(c))])
    return con_anclajes(pieza, (-COL, COL)), None


CONCEPTOS = {"A_filtros": a_filtros, "E_balanza_mini": e_mini, "F_balanza_normal": f_normal, "G_filtros_cesta": g_cesta,
             "H_cucharas_cata": h_cucharas, "I_pinza_bolsa": i_bolsa,
             "J1_gancho_jota": j1_jota, "J2_gancho_doble": j2_doble, "J3_clavijas": j3_clavijas}
DOS = tuple(k for k in c2.DOS if k != "H_cucharas_cata")      # H pasa a 3 anclajes (0, ±2 col.)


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


POS3 = {"A_filtros": (4, 7), "F_balanza_normal": (4, 1), "H_cucharas_cata": (14, 9), "G_filtros_cesta": (14, 2),
        "I_pinza_bolsa": (23, 11), "E_balanza_mini": (30, 1), "J3_clavijas": (30, 6),
        "J1_gancho_jota": (29, 9), "J2_gancho_doble": (31, 11)}


def pared():
    """Pared de la ronda 3: panel 34 × 12 con los nueve accesorios (cajas comprobadas sin tocarse)."""
    pan = c1.panel(34, 12)
    piezas, props = [], []
    for k, (i, j) in POS3.items():
        p, prop = CONCEPTOS[k]()
        x, y = c1.lugar(i, j, k in DOS)
        q = p.translate([x, y, 0])
        assert (q ^ pan).volume() < 1e-3, k
        piezas.append(q)
        if prop is not None:
            props.append(prop.translate([x, y, 0]))
    c1.exportar("r3_pared", {"panel": pan, "pieza": union(piezas), "atrezo": union(props)})


if __name__ == "__main__":
    main()
