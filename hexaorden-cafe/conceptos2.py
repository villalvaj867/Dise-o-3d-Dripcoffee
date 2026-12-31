"""Accesorios de café para HexaOrden — ronda 2 (propuestas, solo presentación).

  E  Funda balanza mini      — la balanza de pie, con la pantalla a la vista (2 anclajes)
  F  Funda balanza normal    — igual, para balanza de vertido ~160 × 130 (3 anclajes)
  G  Cuna de filtros cesta   — aro cónico para una pila de filtros de fondo plano (tipo Wave 185)
  H  Cucharas de cata        — 4 ranuras: la cuchara cuelga con el cuenco arriba
  I  Pinza de bolsa          — la bolsa cerrada se cuelga por el borde doblado
  J1 Gancho Jota             — varilla Ø9 en J con remate de bola
  J2 Gancho Jota doble
  J3 Clavijas                — 4 varillas a 45° con remate cónico (tazas, paños)
  (A abanico de filtros V60, B gotero, C Mesetas, D tubos: conceptos.py)

Medidas de balanzas, filtros, cucharas y bolsa: genéricas, a confirmar con las del usuario.
Regla de impresión (de pie): el punto más bajo es y = −24.7 (nace en la cama), sin islas y sin
caras > 45°; `revisar_impresion()` lo comprueba capa a capa.

Uso: python3 hexaorden-cafe/conceptos2.py
"""
import importlib.util
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType

H = Path(__file__).parent
_s = importlib.util.spec_from_file_location("c1", H / "conceptos.py")
c1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(c1)
ib, Y0, COL, AB = c1.ib, c1.Y0, c1.COL, c1.ACC_BACK
union, espalda, con_anclajes, revolver_y, poli = c1.union, c1.espalda, c1.con_anclajes, c1.revolver_y, c1.poli


def caja_r(x0, x1, y0, y1, z0, z1, r=2.0):
    """Prisma con esquinas redondeadas en planta frontal (xy), extruido en z."""
    w, h = x1 - x0, y1 - y0
    r = min(r, w / 2 - 0.01, h / 2 - 0.01)
    cs = CrossSection.square([w - 2 * r, h - 2 * r]).offset(r, quality=32).translate([x0 + r, y0 + r])
    return cs.extrude(z1 - z0).translate([0, 0, z0])


# ---------- balanzas -------------------------------------------------------------------
def funda(ancho, grosor, alto_lado, alto_labio, xs, alto_esp=None):
    """Funda de pie: suelo en la cama, laterales, labio delantero con muesca para el dedo."""
    e = 3.0
    xi = ancho / 2
    z1 = AB + grosor + e
    suelo = caja_r(-xi - e, xi + e, Y0, Y0 + e, AB - 0.5, z1, 1)
    lados = union(caja_r(s * xi + (0 if s > 0 else -e), s * xi + (e if s > 0 else 0), Y0, Y0 + alto_lado, AB - 0.5, z1, 1.5)
                  for s in (-1, 1))
    labio = caja_r(-xi - e, xi + e, Y0, Y0 + alto_labio, z1 - e, z1, 4)
    labio -= Manifold.cylinder(10, 16, 16, 64).rotate([0, 0, 0]).translate([0, Y0 + alto_labio + 6, z1 - e - 1])
    esp = espalda(-xi - e, xi + e, Y0, max(14, alto_esp or alto_lado * 0.7))
    return con_anclajes(esp + suelo + lados + labio, xs)


def balanza(ancho, alto, grosor, z0):
    return caja_r(-ancho / 2, ancho / 2, Y0 + 3.2, Y0 + 3.2 + alto, z0, z0 + grosor, 10)


def e_mini():
    w, t = 102.0, 20.0
    return funda(w, t, 62, 26, (-COL, COL)), balanza(100, 100, 18, AB + 1)


def f_normal():
    w, t = 164.0, 33.0
    return funda(w, t, 80, 34, (-2 * COL, 0, 2 * COL)), balanza(160, 130, 30, AB + 1.5)


# ---------- filtros de cesta -----------------------------------------------------------------
R_C0, R_C1, H_C = 40.0, 72.0, 55.0          # pila de filtros de fondo plano (tipo Wave 185, a medir)


def estrella(r, n=20, a=1.6):
    t = np.linspace(0, 2 * np.pi, n * 12, endpoint=False)
    rr = r + a * np.cos(n * t)
    return poli(np.c_[rr * np.cos(t), rr * np.sin(t)])


def pila_cesta():
    ext = estrella(R_C0).extrude(H_C, 1, 0, [R_C1 / R_C0] * 2)
    inn = estrella(R_C0 - 8).extrude(H_C + 0.2, 1, 0, [(R_C1 - 3) / (R_C0 - 8)] * 2).translate([0, 0, 6])
    return (ext - inn).rotate([-90, 0, 0])            # eje z → y de la guía


def g_cesta():
    r = lambda h: R_C0 + 1.6 + (R_C1 - R_C0) * h / H_C
    h0, h1, pared = 8.0, 24.0, 3.5
    zc = AB + R_C1 + 2 + 3
    anillo = revolver_y([(r(h0) + 1.0, 0), (r(h0) + 1.0 + pared, 0), (r(h1) + 1.0 + pared, h1 - h0), (r(h1) + 1.0, h1 - h0)], 0, Y0, zc)
    puente = Manifold.batch_hull([Manifold.cube([50, 14 - Y0, 1]).translate([-25, Y0, AB]),
                                  Manifold.cube([34, h1 - h0, 1]).translate([-17, Y0, zc - r(h0) - pared - 0.6])])
    hueco = revolver_y([(0, -10), (r(h0 - 10) + 0.6, -10), (r(h1 + 20) + 0.6, h1 - h0 + 20), (0, h1 - h0 + 20)], 0, Y0, zc)
    pieza = con_anclajes(espalda(-44, 44, Y0, 14) + (puente - hueco) + anillo)
    return pieza, pila_cesta().translate([0, Y0 - h0, zc])


# ---------- cucharas de cata -------------------------------------------------------------------
def cuchara():
    t = np.linspace(0, np.pi / 2, 12)
    ext = [(20 * np.sin(u), 20 - 20 * np.cos(u)) for u in t]
    inn = [(18.8 * np.sin(u), 20 - 18.8 * np.cos(u) + 1.2) for u in t[::-1]]
    cuenco = poli([(0, 0)] + ext[1:] + inn[:-1] + [(0, 1.2 + 1.2)]).revolve(64)
    mango = Manifold.cube([9, 2.6, 135], True).translate([0, 0, -135 / 2 + 2])
    return (cuenco + mango).rotate([-90, 0, 0])


def h_cucharas():
    n, paso, alto, fondo = 4, 30.0, 14 - Y0, 30.0
    w = n * paso + 4
    bloque = caja_r(-w / 2, w / 2, Y0, 14, AB - 0.5, AB + fondo, 3)
    props = []
    for k in range(n):
        x = -w / 2 + 2 + paso / 2 + k * paso
        zc = AB + 18
        bloque -= Manifold.cube([11, alto + 2, fondo]).translate([x - 5.5, Y0 - 1, zc - 2])      # ranura abierta al frente
        bloque -= Manifold.cylinder(6, 9, 15, 48).rotate([-90, 0, 0]).translate([x, 14 - 6 + 0.01, zc])  # avellanado del cuenco
        props.append(cuchara().translate([x, 14 - 6 + 4, zc]))
    return con_anclajes(espalda(-w / 2, w / 2, Y0, 14) + bloque, (-COL, COL)), union(props)


# ---------- bolsa de café ---------------------------------------------------------------------------
def i_bolsa():
    w, z_r, g = 150.0, 34.0, 2.6           # ranura de 2.6 mm a z = 34 (la bolsa cuelga sin tocar el panel)
    bloque = caja_r(-w / 2, w / 2, Y0, 14, AB - 0.5, z_r + 10, 6)
    bloque -= Manifold.cube([w - 12, 30, g]).translate([-(w - 12) / 2, Y0 - 1, z_r - g / 2])   # abierta abajo
    for k in range(-6, 7):                                   # dientes de agarre
        bloque += Manifold.cube([1.2, 26, 0.6]).translate([k * 10 - 0.6, Y0, z_r - g / 2 - 0.01])
    borde = Manifold.cube([130, 26 + 14, 1.6], True).translate([0, Y0 + 26 - 20, z_r + 0.3])      # borde doblado, plano
    bolsa = borde + Manifold.batch_hull([Manifold.cube([130, 1, 64], True).translate([0, Y0 - 210, z_r]),
                                         Manifold.cube([130, 1, 2.0], True).translate([0, Y0 - 14, z_r])])
    return con_anclajes(espalda(-w / 2, w / 2, Y0, 14) + bloque, (-COL, COL)), bolsa


# ---------- ganchos ----------------------------------------------------------------------------------
R_V = 4.5


def varilla(pts, r=R_V, r_fin=None):
    """Varilla por cadena de esferas (sección redonda); r_fin ensancha el último tramo (remate)."""
    esf = [Manifold.sphere(r, 32).translate(list(p)) for p in pts]
    if r_fin:
        esf[-1] = Manifold.sphere(r_fin, 32).translate(list(pts[-1]))
    return union(Manifold.batch_hull([esf[i], esf[i + 1]]) for i in range(len(esf) - 1))


def curva_j(x, rc=10.0):
    """J: sale de la espalda bajando a 45°, su fondo toca la cama (y = Y0) y sube vertical."""
    cy = Y0 + R_V + rc                       # centro del arco
    k = rc * np.cos(np.pi / 4)
    cz = 5.5 + k - (cy - k - 6.0)            # tangente a 45° desde (y 6, z 5.5): la varilla no pasa detrás de z = 0
    arco = [(x, cy + rc * np.sin(a), cz + rc * np.cos(a)) for a in np.radians(np.linspace(-135, 0, 10))]
    sube = [(x, cy + d, cz + rc) for d in (8.0, 16.0, 24.0)]
    return [(x, 6.0, 5.5)] + arco + sube


def pastilla(w, r=8.0):
    return caja_r(-w / 2, w / 2, Y0, 16, 0, AB, r)


def j1_jota():
    return con_anclajes(pastilla(30) + varilla(curva_j(0), r_fin=6.5), (0,)), None


def j2_doble():
    return con_anclajes(pastilla(56) + varilla(curva_j(-16), r_fin=6.5) + varilla(curva_j(16), r_fin=6.5), (0,)), None


def j3_clavijas():
    w = 4 * 34.0
    pieza = caja_r(-w / 2, w / 2, Y0, 16, 0, AB, 8)
    for k in range(4):
        x = -w / 2 + 17 + k * 34
        pieza += varilla([(x, -8.0, 5.5), (x, 26.0, 39.5)], r_fin=6.0)     # 45° hacia arriba y afuera
    return con_anclajes(pieza, (-COL, COL)), None


CONCEPTOS = {"E_balanza_mini": e_mini, "F_balanza_normal": f_normal, "G_filtros_cesta": g_cesta,
             "H_cucharas_cata": h_cucharas, "I_pinza_bolsa": i_bolsa,
             "J1_gancho_jota": j1_jota, "J2_gancho_doble": j2_doble, "J3_clavijas": j3_clavijas}


# ---------- comprobación de impresión (de pie: y = altura) ------------------------------------------
def revisar_impresion(m, paso=0.4):
    """Recorre capas en y: área nueva sin apoyo (> 45°) e islas (regiones sin nada debajo).
    Cuenta solo el cuerpo principal (las tapas de D se imprimen aparte)."""
    m = max(m.decompose(), key=lambda q: q.volume())
    mz = m.rotate([90, 0, 0])                      # y de la guía → z (altura de impresión)
    bb = mz.bounding_box(); z0, z1 = bb[2], bb[5]
    prev, voladizo, islas = None, 0.0, 0
    for z in np.arange(z0 + paso / 2, z1, paso):
        cs = mz.slice(float(z))
        if prev is not None and not cs.is_empty():
            apoyo = prev.offset(paso + 0.05)       # 45°: cada capa puede salir tanto como sube
            nuevo = cs - apoyo
            voladizo += nuevo.area() * 1.0
            for pieza in cs.decompose():
                if pieza.area() > 0.05 and (pieza ^ prev).area() < 0.01:   # < 0,05 mm² son astillas de la malla, no se imprimen
                    islas += 1
        prev = cs
    return round(voladizo, 1), islas


def main():
    for k, f in CONCEPTOS.items():
        p, prop = f()
        t = ib.a_tri(p)
        vol, isl = revisar_impresion(p)
        print(f"{k}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm, {t.volume/1000:.0f} cm³, "
              f"y min {p.bounding_box()[1]:.1f}, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}, "
              f"voladizo>45° {vol} mm², islas {isl}")
        pan = c1.panel(7, 7)
        dos = k in ("E_balanza_mini", "G_filtros_cesta", "H_cucharas_cata", "I_pinza_bolsa", "J3_clavijas")
        sx, sy = c1.lugar(3, 3, dos)
        partes = {"panel": pan.translate([-sx, -sy, 0]), "pieza": p}
        if prop is not None:
            partes["atrezo"] = prop
        c1.exportar(k, partes)
    pared()


DOS = ("E_balanza_mini", "G_filtros_cesta", "H_cucharas_cata", "I_pinza_bolsa", "J3_clavijas")
POS = {"F_balanza_normal": (4, 1), "J3_clavijas": (4, 7), "G_filtros_cesta": (12, 7), "H_cucharas_cata": (12, 3),
       "J1_gancho_jota": (17, 7), "J2_gancho_doble": (19, 7), "E_balanza_mini": (18, 1), "I_pinza_bolsa": (24, 9)}


def pared():
    """Pared de la ronda 2: panel 28 × 10 con los ocho accesorios colgados."""
    import trimesh
    pan = c1.panel(28, 10)
    piezas, props, cajas = [], [], []
    for k, (i, j) in POS.items():
        p, prop = CONCEPTOS[k]()
        x, y = c1.lugar(i, j, k in DOS)
        q = p.translate([x, y, 0]); piezas.append(q)
        assert (q ^ pan).volume() < 1e-3, k
        u = q if prop is None else q + prop.translate([x, y, 0])
        if prop is not None:
            props.append(prop.translate([x, y, 0]))
        cajas.append((k, u.bounding_box()))
    for a in range(len(cajas)):
        for b in range(a + 1, len(cajas)):
            (ka, A), (kb, B) = cajas[a], cajas[b]
            if all(A[d] < B[d + 3] and B[d] < A[d + 3] for d in (0, 1)):
                print("¡se tocan!", ka, kb)
    c1.exportar("pared2", {"panel": pan, "pieza": union(piezas), "atrezo": union(props)})


if __name__ == "__main__":
    main()
