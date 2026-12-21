"""Accesorios de café para el panel HexaOrden — 4 conceptos (solo presentación).

Panel y anclaje reconstruidos con las medidas de «HexaOrden · Guía del sistema de ganchos v0.4»
(no está hexaorden_cad.py en este repo). Para el diseño final hay que usar H.anclaje() /
H.back_plate() del CAD original tal cual y pasar H.verify().

Ejes de la guía: x derecha, y arriba, z sale de la pared; frente del panel en z = 0,
placa de z −4 a 0; espalda del accesorio de z 0 a 5; cuerpo delante (z > 5).
Todas se imprimirían de pie (y de uso = altura de impresión): el punto más bajo de cada pieza es
y = −24.7 (la uña inferior nace en la cama) y todo lo demás crece desde ahí sin islas ni cornisas > 45°.

  A  Abanico de filtros — bolsillo con la silueta del filtro V60 02 (2 anclajes)
  B  Aro de gotero      — aro cónico de 60° en C (el asa sale por delante) para guardar y escurrir el V60
  C  Muelle de Mesetas  — dos cunas que copian el perfil real de las aletas (V60 30°, UFO 40°), abiertas abajo
  D  Tubos de dosis     — 5 tubos de pie en un bloque apoyado en la cama

Uso: python3 hexaorden-cafe/conceptos.py
"""
import importlib.util
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType

RAIZ = Path(__file__).resolve().parent.parent
OUT = Path(__file__).parent / "conceptos"
_s = importlib.util.spec_from_file_location("ib", RAIZ / "ideas-barista/conceptos.py")
ib = importlib.util.module_from_spec(_s); _s.loader.exec_module(ib)
union = lambda ms: Manifold.batch_boolean([m for m in ms], OpType.Add)

# --- Panel (guía §5) ----------------------------------------------------------------
PITCH, COL = 25.0, 25.0 * np.sqrt(3) / 2      # 21.65
HEX_AF, PLACA = 19.0, 4.0
R_HUECO = HEX_AF / np.sqrt(3)                  # 10.97
R_CELDA = PITCH / np.sqrt(3)                   # 14.43
ACC_BACK = 5.0
Y0 = -24.7                                     # punta de la uña inferior = punto más bajo = cama


def poli(pts):
    cs = CrossSection([[tuple(map(float, p)) for p in pts]])
    if cs.area() == 0:
        cs = CrossSection([[tuple(map(float, p)) for p in pts[::-1]]])
    return cs


def centro(i, j):
    return i * COL, j * PITCH + (PITCH / 2 if i % 2 else 0.0)


def slot(i, j):
    """Origen del anclaje (guía §2): punto medio del alma entre las filas j y j−1 de la columna i."""
    x, y = centro(i, j)
    return x, y - PITCH / 2


def lugar(i, j, dos_anclajes=True):
    """Origen local del accesorio. Con dos anclajes (columnas i−1 e i+1, misma paridad) el centro
    queda en la columna i, a la altura de las ranuras de las columnas vecinas."""
    x = centro(i, 0)[0]
    y = slot(i + 1, j)[1] if dos_anclajes else slot(i, j)[1]
    return x, y


def panel(nc, nf):
    celdas = [centro(i, j) for i in range(nc) for j in range(nf)]
    ext = CrossSection.batch_boolean([CrossSection.circle(R_CELDA, 6).translate(c) for c in celdas], OpType.Add)
    hue = CrossSection.batch_boolean([CrossSection.circle(R_HUECO, 6).translate(c) for c in celdas], OpType.Add)
    return (ext - hue).extrude(PLACA).translate([0, 0, -PLACA])


# --- Anclaje (guía §2–§4) --------------------------------------------------------------
def prisma_yz(pts_yz, x0, x1):
    """Perfil en (y, z) extruido en x de x0 a x1."""
    m = poli(pts_yz).extrude(x1 - x0)
    return m.transform([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0]])


def anclaje():
    sup = prisma_yz([(11, 0.5), (3.15, 0.5), (3.15, -4.25), (-0.85, -4.25), (-0.85, -6.25),
                     (0.65, -7.75), (11, -7.75)], -5, 5)
    asiento = poli([(-5.57, 3.15), (5.57, 3.15), (6.48, 4.74), (4.98, 6.24), (-4.98, 6.24), (-6.48, 4.74)])
    asiento = asiento.extrude(3.2).translate([0, 0, -3.8])
    inf = prisma_yz([(-15.7, 0.5), (-21.7, 0.5), (-21.7, -4.25), (-24.7, -4.25), (-24.7, -6.25),
                     (-23.2, -7.75), (-15.7, -7.75)], -5.5, 5.5)
    return sup + asiento + inf


def espalda(x0, x1, y0, y1, r=3.0):
    w, h = x1 - x0, y1 - y0
    cs = CrossSection.square([w - 2 * r, h - 2 * r]).offset(r, quality=32).translate([x0 + r, y0 + r])
    return cs.extrude(ACC_BACK)


def con_anclajes(cuerpo, xs=(-COL, COL)):
    return cuerpo + union(anclaje().translate([x, 0, 0]) for x in xs)


def revolver_y(pts_rz, x=0.0, y=0.0, z=0.0):
    """Sólido de revolución con eje vertical (y de la guía); acepta el perfil en cualquier sentido."""
    return poli(pts_rz).revolve(ib.SEG).rotate([-90, 0, 0]).translate([x, y, z])


# --- Atrezo -------------------------------------------------------------------------------
R_F, ANG_F = 118.0, 91.0
PILA = 10.0
R_GOT0 = 22.0          # radio exterior del cono del gotero junto al disco


def sector(R=R_F, ang=ANG_F):
    a = np.radians(ang / 2); t = np.linspace(np.pi / 2 - a, np.pi / 2 + a, 96)
    return poli([(0.0, 0.0)] + [(R * np.cos(u), R * np.sin(u)) for u in t])


def bajo(y):
    return CrossSection.square([800, y + 400]).translate([-400, -400])


def gotero_v60():
    """V60 02 genérico (eje y): disco Ø100 + cono de 60° (boca Ø~119, alto 75) + asa."""
    t = np.tan(np.radians(30))
    perfil = [(0, 0), (50, 0), (50, 5), (R_GOT0, 5), (R_GOT0 + 65 * t, 70), (R_GOT0 + 65 * t - 3, 70), (R_GOT0 - 3, 9), (0, 9)]
    m = ib.revolver(perfil) + Manifold.cube([24, 9, 30]).translate([R_GOT0 + 22 * t - 2, -4.5, 22])
    return m.rotate([-90, 0, 0])


# --- Conceptos (coordenadas locales: anclajes en (±21.65, 0)) ----------------------------
def a_filtros():
    apice = Y0 + 8.0                  # el contorno (offset 8) toca la cama en y = Y0
    S = sector().translate([0, apice])
    lab = apice + 46
    esp = (S.offset(8)).extrude(ACC_BACK)
    bandas = ((S.offset(8) - S.offset(0.8)) ^ bajo(lab)).extrude(PILA + 2).translate([0, 0, ACC_BACK])
    labio = (S.offset(8) ^ bajo(lab)).extrude(3).translate([0, 0, ACC_BACK + PILA + 2])
    pieza = con_anclajes(esp + bandas + labio, xs=(0,))   # 1 anclaje central (cabe en la punta)
    filtros = S.extrude(PILA).translate([0, 0, ACC_BACK + 0.6])
    return pieza, filtros


def cuna(r_in, z0, z1, pared=4.0):
    """Banda cónica (eje y) con radio interior r_in(h) entre alturas z0 y z1."""
    return [(r_in(z0), z0), (r_in(z0) + pared, z0), (r_in(z1) + pared, z1), (r_in(z1), z1)]


def b_gotero():
    t = np.tan(np.radians(30))
    r_cono = lambda h: R_GOT0 + (h - 5) * t      # exterior del gotero
    h0, h1 = 30.0, 44.0                           # banda de apoyo sobre el cono (bajo el borde)
    zc = ACC_BACK + r_cono(70) + 4                # la boca del gotero libra la pared
    yb = Y0                                       # la banda del aro nace en la cama (sin islas)
    anillo = revolver_y([(r_cono(h0) + 0.5, 0), (r_cono(h0) + 4.5, 0), (r_cono(h1) + 4.5, h1 - h0),
                         (r_cono(h1) + 0.5, h1 - h0)], 0, yb, zc)
    puente = Manifold.batch_hull([Manifold.cube([44, 14 - Y0, 1]).translate([-22, Y0, ACC_BACK]),
                                  Manifold.cube([30, h1 - h0, 1]).translate([-15, yb, zc - r_cono(h0) - 1])])
    esp = espalda(-40, 40, Y0, 14)
    hueco = revolver_y([(0, -50), (r_cono(h0 - 50) + 0.5, -50), (r_cono(h1 + 30) + 0.5, h1 - h0 + 30), (0, h1 - h0 + 30)], 0, yb, zc)
    anillo -= Manifold.cube([30, 60, 80]).translate([-15, yb - 20, zc])   # boca en C para el asa (va hacia fuera)
    pieza = con_anclajes(esp + puente - hueco + anillo)
    prop = gotero_v60().rotate([0, -90, 0]).translate([0, yb - h0, zc])
    return pieza, prop


def radio_aletas(mesh, hs):
    """Radio máximo de la Meseta (puntas de aleta) a cada altura h, medido en la malla."""
    c = mesh.bounds.mean(0)
    out = []
    for h in hs:
        sec = mesh.section([0, 0, 1], [0, 0, h])
        out.append(float(np.linalg.norm(sec.vertices[:, :2] - c[:2], axis=1).max()))
    return out


def c_mesetas():
    v60 = trimesh.load(RAIZ / "meseta-v3/stl/meseta_v3_2_ensamble_uso.stl", process=False)
    ufo = trimesh.load(RAIZ / "meseta-ufo/stl/meseta_ufo_ensamble_uso.stl", process=False)
    yb, h0, h1, pared, holg = Y0, 9.0, 17.0, 3.5, 0.6   # cunas desde la cama
    zc = ACC_BACK + 38 + 4
    partes, props = [espalda(-88, 88, Y0, 14)], []
    for x, mesh in ((-44.0, v60), (44.0, ufo)):
        hs = np.linspace(h0, h1, 9)
        rs = [r + holg for r in radio_aletas(mesh, hs)]
        perfil = [(r, h - h0) for r, h in zip(rs, hs)] + [(r + pared, h - h0) for r, h in zip(rs[::-1], hs[::-1])]
        partes.append(revolver_y(perfil, x, yb, zc))
        puente = Manifold.batch_hull([
            Manifold.cube([30, 14 - Y0, 1]).translate([x - 15, Y0, ACC_BACK]),
            Manifold.cube([18, h1 - h0, 1]).translate([x - 9, yb, zc - rs[0] - pared])])
        hs2 = list(np.linspace(h0 - 2, mesh.bounds[1, 2] - 1.0, 24))
        rs2 = list(np.maximum.accumulate([r + holg for r in radio_aletas(mesh, hs2)]))   # envolvente que solo crece
        hs2.append(h1 + 60); rs2.append(rs2[-1])
        hueco = revolver_y([(0, hs2[0] - h0)] + [(r, h - h0) for r, h in zip(rs2, hs2)] + [(0, hs2[-1] - h0)], x, yb, zc)
        partes.append(puente - hueco)
        m = mesh.copy(); m.merge_vertices()
        c = m.bounds.mean(0)
        m.apply_translation([-c[0], -c[1], 0])
        m.apply_transform(trimesh.transformations.rotation_matrix(-np.pi / 2, [1, 0, 0]))
        m.apply_translation([x, yb - h0, zc])
        props.append(m)
    pieza = con_anclajes(union(partes))
    return pieza, trimesh.util.concatenate(props)


def d_tubos():
    n, paso, r_t, alto_t = 5, 30.0, 13.0, 96.0
    w = n * paso + 6
    top, fondo, frente_h = 12.0, 34.0, 22.0
    bloque = Manifold.cube([w, top - Y0, fondo]).translate([-w / 2, Y0, ACC_BACK - 0.5])   # macizo desde la cama
    zc = ACC_BACK + fondo / 2 + 1
    tapas, tubos = [], []
    for k in range(n):
        x = -w / 2 + 3 + paso / 2 + k * paso
        bloque -= revolver_y([(0, 0), (r_t + 0.4, 0), (r_t + 0.4, 30), (0, 30)], x, top - 16, zc)
        tubos.append(revolver_y([(0, 0), (r_t, 0), (r_t, alto_t), (0, alto_t)], x, top - 16, zc))
        tapas.append(revolver_y([(0, 0), (r_t + 1.2, 0), (r_t + 1.2, 12), (r_t + 0.4, 13), (0, 13)], x, top - 16 + alto_t - 9, zc))
    pieza = con_anclajes(bloque + espalda(-w / 2, w / 2, -24.7, top), xs=(-2 * COL, 0, 2 * COL))
    return pieza + union(tapas), union(tubos)


# --- Exportación (y de la guía → z del mundo para el render) ------------------------------
def a_mundo(m):
    if isinstance(m, trimesh.Trimesh):
        m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0])); return m
    return ib.a_tri(m.rotate([90, 0, 0]))


def exportar(nombre, partes):
    OUT.mkdir(exist_ok=True)
    for sufijo, m in partes.items():
        a_mundo(m).export(OUT / f"{nombre}_{sufijo}.stl")


CONCEPTOS = {"A_filtros": a_filtros, "B_gotero": b_gotero, "C_mesetas": c_mesetas, "D_tubos": d_tubos}


def main():
    hechos = {}
    for k, f in CONCEPTOS.items():
        p, prop = f(); hechos[k] = (p, prop)
        t = ib.a_tri(p)
        print(f"{k}: {t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm (x·y·z guía), "
              f"{t.volume/1000:.0f} cm³, estanca {t.is_watertight}, cuerpos {len(t.split(only_watertight=False))}")
        # vista individual: el accesorio sobre un trozo de panel 7 × 7 centrado en su anclaje
        i0, j0 = 3, (2 if k == "A_filtros" else 3)
        sx, sy = lugar(i0, j0, k not in ("D_tubos", "A_filtros"))
        pan = panel(7, 7).translate([-sx, -sy, 0])
        exportar(k, {"panel": pan, "pieza": p, "atrezo": prop})
    # pared completa: dos paneles 10 × 9 unidos (20 × 9), los cuatro accesorios colgados
    pan = panel(20, 9)
    pos = {"A_filtros": lugar(5, 7, False), "B_gotero": lugar(5, 1), "C_mesetas": lugar(15, 6), "D_tubos": lugar(15, 1, False)}
    piezas, props = [], []
    for k, (p, prop) in hechos.items():
        x, y = pos[k]
        piezas.append(p.translate([x, y, 0]))
        if isinstance(prop, trimesh.Trimesh):
            q = prop.copy(); q.apply_translation([x, y, 0]); props.append(q)
        else:
            props.append(prop.translate([x, y, 0]))
    exportar("pared", {"panel": pan, "pieza": union(piezas)})
    tri = [a_mundo(q) for q in props]
    trimesh.util.concatenate(tri).export(OUT / "pared_atrezo.stl")


if __name__ == "__main__":
    main()
