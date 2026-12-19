"""Órbita — fidget planetario de bolsillo, en blanco y negro (Dripcoffee).

Se pellizca el centro (tapa negra arriba, botón blanco abajo) y se hace girar el anillo negro:
los cuatro planetas blancos ruedan entre el sol y la corona. Engranajes rectos de perfil evolvente.
El blanco va solo en lo que se mueve: los planetas destacan sobre el negro justo donde está el movimiento.

Piezas (todas sin soportes):
  anillo   negro   corona dentada interior (40 dientes) con suelo y agujero de eje; canto acanalado
  sol      negro   tapa Ø42 + piñón de 16 dientes + eje Ø12 + rosca Ø10 (se imprime con la tapa sobre la cama)
  planeta  blanco  ×4, 12 dientes, con tres ventanas
  boton    blanco  disco inferior con rosca interior; se enrosca al eje del sol y hace tope contra su hombro

Uniones: rosca FDM de la casa (paso 2, flancos 45°, holgura 0,25). Nada a presión.
Holguras: 0,3 axial en cada cara, 0,25 radial en el eje, juego de flanco 0,12 por diente.

Uso: python3 orbita/orbita.py   → orbita/stl/*.stl en orientación de impresión y orbita/stl/ensamble_*.stl
"""
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3d
from shapely.geometry import Polygon, Point
from shapely import affinity
from shapely.geometry.polygon import orient

# ---------------- parámetros (mm) ----------------
M, ALFA = 1.35, np.radians(25)        # módulo y ángulo de presión (25°: dientes robustos, sin socavado con 12 dientes)
ZS, ZP, ZR = 16, 12, 40               # sol, planeta, corona  (ZR = ZS + 2·ZP; (ZS+ZR)/4 entero → 4 planetas a 90°)
N_PLAN = 4
JUEGO = 0.12                          # reducción del grosor de diente en el primitivo (cada engranaje)
R_EXT = 32.0                          # radio exterior del anillo (Ø64)
ACANAL_N, ACANAL_P = 30, 0.6          # acanalado del canto: número de ondas y profundidad
CHAFLAN = 0.8                         # chaflán de cantos vistos
SUELO = 2.4                           # suelo del anillo
HOLG_AX = 0.3                         # holgura axial
H_PLAN = 6.0                          # grosor de los planetas
ZONA = 6.6                            # hueco entre suelo y tapa del sol
H_TAPA, R_TAPA = 2.0, 21.0            # tapa del sol (cubre la mitad interior de los planetas: los retiene)
R_EJE, HOLG_RAD = 6.0, 0.25           # eje liso Ø12 y holgura radial del agujero del suelo
R_ROSCA, PASO, PROF = 5.0, 2.0, 0.8   # rosca Ø10, paso 2, flancos 45° (profundidad 0,8)
L_ROSCA = 4.5
R_BOTON, H_BOTON = 14.0, 6.0          # botón Ø28
VENTANAS = (3, 3.3, 1.4)              # planeta: n.º, radio de posición, radio de la ventana

H_ANILLO = SUELO + ZONA + H_TAPA      # 11,0: la tapa queda enrasada con el anillo
A_CENT = (ZS + ZP) * M / 2            # distancia sol–planeta (18,9)
SAL = Path(__file__).parent / "stl"


# ---------------- engranajes evolventes 2D ----------------
def inv(a):
    return np.tan(a) - a


def engranaje(z, add=1.0, ded=1.25, dt=-JUEGO, fase=0.0, n=24):
    """Contorno de un engranaje exterior (shapely). dt cambia el grosor del diente en el primitivo."""
    r = z * M / 2; rb = r * np.cos(ALFA); ra = r + add * M; rf = r - ded * M
    psi = np.pi / (2 * z) + dt / (2 * r)          # medio ángulo de diente en el primitivo
    rr = np.linspace(max(rb, rf), ra, n)
    lado = psi + inv(ALFA) - inv(np.arccos(np.clip(rb / rr, -1, 1)))   # ángulo del flanco (izq. = +)
    pts = []
    for k in range(z):
        c = 2 * np.pi * k / z + fase
        der = [(rf, c - lado[0])] if rf < rb else []
        der += list(zip(rr, c - lado))
        tip = np.linspace(c - lado[-1], c + lado[-1], 6)[1:-1]
        izq = list(zip(rr[::-1], c + lado[::-1])) + ([(rf, c + lado[0])] if rf < rb else [])
        siguiente = c + 2 * np.pi / z - lado[0]
        raiz = np.linspace(c + lado[0], siguiente, 8)[1:-1]
        for (q, a) in der + [(ra, t) for t in tip] + izq + [(rf, t) for t in raiz]:
            pts.append((q * np.cos(a), q * np.sin(a)))
    return Polygon(pts)


def fases():
    """Fases que hacen engranar sol (diente a 0°), planetas y corona."""
    return 0.0, np.pi / ZP, np.pi / ZR        # sol, planeta (hueco hacia el sol), cortador de corona


def corona_2d():
    _, _, fr = fases()
    cort = engranaje(ZR, add=1.25, ded=1.0, dt=+JUEGO, fase=fr)   # los huecos del cortador son los dientes
    ondas = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    rext = R_EXT - ACANAL_P * 0.5 * (1 - np.cos(ACANAL_N * ondas))
    return Polygon(np.c_[rext * np.cos(ondas), rext * np.sin(ondas)]).difference(cort)


# ---------------- utilidades 3D ----------------
def cs(poly):
    poly = orient(poly, 1.0)                     # exterior antihorario, huecos horarios (regla «Positive»)
    anillos = [np.asarray(poly.exterior.coords)[:-1]] + [np.asarray(i.coords)[:-1] for i in poly.interiors]
    return m3d.CrossSection(anillos)


def extruir(poly, h, z0=0.0):
    return cs(poly).extrude(h).translate([0, 0, z0])


def cilindro(r, h, z0=0.0, r2=None, n=128):
    return m3d.Manifold.cylinder(h, r, r if r2 is None else r2, n).translate([0, 0, z0])


def rosca(r_may, largo, holgura=0.0, z0=0.0, n_ang=160, dz=PASO / 40):
    """Rosca exterior paso 2, flancos 45° (perfil trapecial), con entrada de 45° en ambos extremos.
    Con holgura > 0 sirve de macho para tallar la rosca interior."""
    rmin = r_may - PROF
    cresta = (PASO - 2 * PROF) / 2
    th = np.linspace(0, 2 * np.pi, n_ang, endpoint=False)
    zs = np.arange(0, largo + 1e-9, dz); zs[-1] = largo
    T, Z = np.meshgrid(th, zs)
    u = np.mod(Z - PASO * T / (2 * np.pi), PASO)
    perf = np.where(u < cresta, PROF, np.where(u < cresta + PROF, PROF - (u - cresta),
                    np.where(u < 2 * cresta + PROF, 0, u - (2 * cresta + PROF))))
    perf = np.minimum(perf, np.minimum(Z, largo - Z))           # entradas a 45°
    R = rmin + np.clip(perf, 0, PROF) + holgura
    V = np.c_[(R * np.cos(T)).ravel(), (R * np.sin(T)).ravel(), Z.ravel() + z0]
    nz, nt = Z.shape
    idx = np.arange(nz * nt).reshape(nz, nt)
    a, b = idx[:-1], np.roll(idx[:-1], -1, 1)
    c, d = idx[1:], np.roll(idx[1:], -1, 1)
    caras = np.r_[np.c_[a.ravel(), b.ravel(), d.ravel()], np.c_[a.ravel(), d.ravel(), c.ravel()]]
    ib, it = len(V), len(V) + 1
    V = np.r_[V, [[0, 0, z0], [0, 0, z0 + largo]]]
    f0 = np.c_[np.full(nt, ib), idx[0][(np.arange(nt) + 1) % nt], idx[0]]
    f1 = np.c_[np.full(nt, it), idx[-1], idx[-1][(np.arange(nt) + 1) % nt]]
    malla = m3d.Mesh(vert_properties=V.astype(np.float32), tri_verts=np.r_[caras, f0, f1].astype(np.uint32))
    return m3d.Manifold(malla)


def chaflan_anillo(r_ext, h, c, abajo=True, arriba=True):
    """Sólido a restar: cuña que achaflana el canto exterior (cilíndrico) a 45°."""
    out = m3d.Manifold()
    big = r_ext + 5
    if abajo:
        out += cilindro(big, c, 0, big) - cilindro(r_ext - c, c, 0, r_ext)
    if arriba:
        out += cilindro(big, c, h - c, big) - cilindro(r_ext, c, h - c, r_ext - c)
    return out


# ---------------- piezas (en orientación de USO, z = 0 en la base del anillo) ----------------
def anillo():
    a = extruir(corona_2d(), H_ANILLO)
    a += cilindro(R_EXT - ACANAL_P, SUELO)                              # suelo
    a -= cilindro(R_EJE + HOLG_RAD, SUELO + 2, -1)                      # agujero del eje
    a -= cilindro(R_EJE + HOLG_RAD + 0.6, 0.6, SUELO - 0.6 + 1e-3, R_EJE + HOLG_RAD + 1.2)  # chaflán borde del agujero (arriba)
    a -= chaflan_anillo(R_EXT, H_ANILLO, CHAFLAN)
    return a


def sol():
    s_fs, _, _ = fases()
    z_base = SUELO + HOLG_AX                                            # cara inferior del piñón
    z_tapa = SUELO + ZONA
    s = extruir(engranaje(ZS, fase=s_fs), z_tapa - z_base, z_base)
    t = cilindro(R_TAPA, H_TAPA, z_tapa)
    t -= chaflan_anillo(R_TAPA, H_TAPA, CHAFLAN, abajo=False).translate([0, 0, z_tapa])
    s += t
    z_hombro = -HOLG_AX                                                 # el botón hace tope aquí
    s += cilindro(R_EJE, z_base - z_hombro + 0.01, z_hombro)            # eje liso Ø12
    s += rosca(R_ROSCA, L_ROSCA, z0=z_hombro - L_ROSCA)                 # rosca Ø10 hacia abajo
    return s


def boton():
    z_top = -HOLG_AX
    b = cilindro(R_BOTON, H_BOTON, z_top - H_BOTON)
    b -= chaflan_anillo(R_BOTON, H_BOTON, CHAFLAN).translate([0, 0, z_top - H_BOTON])
    prof = L_ROSCA + 0.6                                                # el eje no toca fondo: aprieta el hombro
    # misma fase que la rosca del eje (mismo origen) para que el ensamble se compruebe sin choques
    macho = rosca(R_ROSCA, L_ROSCA + 2, holgura=HOLG_RAD, z0=z_top - L_ROSCA)
    macho += cilindro(R_ROSCA - PROF + HOLG_RAD, prof + 2, z_top - prof)
    macho += cilindro(R_ROSCA + HOLG_RAD + 0.5, 0.6, z_top - 0.6 + 1e-3, R_ROSCA + HOLG_RAD + 1.1)  # entrada
    return b - macho


def planeta(i=0):
    _, fp, _ = fases()
    g = engranaje(ZP, fase=fp)
    n, rp, rv = VENTANAS
    for k in range(n):
        a = 2 * np.pi * k / n + np.pi / 2
        g = g.difference(Point(rp * np.cos(a), rp * np.sin(a)).buffer(rv, 48))
    p = extruir(g, H_PLAN, SUELO)
    if i is None:
        return p
    ang = 2 * np.pi * i / N_PLAN
    return p.rotate([0, 0, np.degrees(ang)]).translate([A_CENT * np.cos(ang), A_CENT * np.sin(ang), 0])


# ---------------- comprobación cinemática 2D ----------------
def comprobar_engrane(pasos=40):
    fs, fp, fr = fases()
    sol2 = engranaje(ZS, fase=fs)
    pl = engranaje(ZP, fase=fp)
    cor = corona_2d()
    peor_sol, peor_cor, sep = 0.0, 0.0, []
    for k in range(pasos):
        th = (2 * np.pi / ZS) * k / pasos                 # giro del sol con el portasatélites fijo
        s = affinity.rotate(sol2, th, origin=(0, 0), use_radians=True)
        p = affinity.translate(affinity.rotate(pl, -th * ZS / ZP, origin=(0, 0), use_radians=True), A_CENT, 0)
        c = affinity.rotate(cor, -th * ZS / ZR, origin=(0, 0), use_radians=True)
        peor_sol = max(peor_sol, s.intersection(p).area)
        peor_cor = max(peor_cor, c.intersection(p).area)
        sep.append((s.distance(p), c.distance(p)))
    sep = np.array(sep)
    return peor_sol, peor_cor, sep[:, 0].min(), sep[:, 0].max(), sep[:, 1].min(), sep[:, 1].max()


def a_trimesh(man):
    mm = man.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def girar_para_imprimir(man):
    """Volteo 180° sobre X y apoyo en z = 0."""
    t = man.rotate([180, 0, 0])
    return t.translate([0, 0, -t.bounding_box()[2]])


def apoyar(man):
    return man.translate([0, 0, -man.bounding_box()[2]])


def main():
    SAL.mkdir(exist_ok=True)
    i_s, i_c, s0, s1, c0, c1 = comprobar_engrane()
    print(f"engrane: solape sol-planeta {i_s:.4f} mm², corona-planeta {i_c:.4f} mm²; "
          f"holgura sol {s0:.3f}–{s1:.3f}, corona {c0:.3f}–{c1:.3f} mm")
    assert i_s < 1e-3 and i_c < 1e-3, "los engranajes se interfieren"
    g = engranaje(ZP)
    print(f"planeta: punta Ø{2 * (ZP * M / 2 + M):.2f}, grosor de punta {2 * (ZP*M/2 + M) * np.sin(np.pi/ZP/2):.2f} aprox")

    A, B, S = anillo(), boton(), sol()
    P = [planeta(i) for i in range(N_PLAN)]
    # comprobación 3D de choques en el ensamble
    piezas = {"anillo": A, "boton": B, "sol": S, **{f"planeta{i}": p for i, p in enumerate(P)}}
    nombres = list(piezas)
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            v = (piezas[nombres[i]] ^ piezas[nombres[j]]).volume()
            if v > 1e-3:
                raise SystemExit(f"choque {nombres[i]}–{nombres[j]}: {v:.3f} mm³")
    print("ensamble sin choques")

    imp = {"orbita_anillo": apoyar(A), "orbita_boton": apoyar(B),
           "orbita_sol": girar_para_imprimir(S), "orbita_planeta": apoyar(planeta(None))}
    for k, v in imp.items():
        a_trimesh(v).export(SAL / f"{k}.stl")
    negro = A + S
    blanco = B
    for p in P:
        blanco += p
    a_trimesh(negro).export(SAL / "ensamble_negro.stl")
    a_trimesh(blanco).export(SAL / "ensamble_blanco.stl")
    # despiece vertical para fotos
    d_negro = A + S.translate([0, 0, 18])
    d_blanco = B.translate([0, 0, -14])
    for p in P:
        d_blanco += p.translate([0, 0, 9])
    a_trimesh(d_negro).export(SAL / "despiece_negro.stl")
    a_trimesh(d_blanco).export(SAL / "despiece_blanco.stl")
    for k, v in imp.items():
        bb = v.bounding_box()
        print(f"{k:16s} {bb[3]-bb[0]:.1f} × {bb[4]-bb[1]:.1f} × {bb[5]-bb[2]:.1f} mm  vol {v.volume()/1000:.2f} cm³")


if __name__ == "__main__":
    main()
