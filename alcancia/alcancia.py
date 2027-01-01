"""Alcancía «Primos» — caja fuerte de monedas con cerradura de cuatro engranajes primos.

La corona (anillo con 8 bolsillos, se gira con el dedo como un disco de teléfono) recoge la moneda arriba a la
izquierda, la pasea por delante y la suelta arriba a la derecha hacia la bóveda. Sus 96 dientes interiores mueven
cuatro engranajes de 29, 37, 41 y 43 dientes, cada uno con UN hueco. La llave de cuatro puntas solo entra si los
cuatro huecos coinciden: cada 29·37·41·43 = 1 891 699 dientes = 19 705 vueltas.

Ejes: X derecha, Y arriba (en uso), Z hacia quien mira; z = 0 es el frente. «w» = profundidad = -z.
Uso: python3 alcancia.py  → stl/*.stl (orientación de impresión), stl/uso/*.stl (en posición) y comprobaciones.
"""
import sys
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3d
from manifold3d import Manifold, CrossSection
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "orbita"))
import orbita as orb

# ---------------- mecanismo ----------------
orb.M = M = 1.15                         # módulo; ángulo de presión 25° (dientes de la Órbita)
J = 0.13                                 # juego de flanco por diente
ZC = 96                                  # dientes interiores de la corona: 12 por bolsillo
PASO_C = 360 / ZC                        # 3,75°: los ejes van en múltiplos para que los 4 huecos coincidan a la vez
ENG = [(43, 112.5), (29, 195.0), (41, 273.75), (37, 11.25)]     # (dientes, ángulo del eje)
R_G = 48.7                               # radio donde están los cuatro huecos (igual para todos)
GT, GR = 5.7, 6.0                        # hueco: tangencial × radial
KT, KR = 4.4, 5.2                        # punta de la llave
R_POSTE, R_BORE = 5.7, 5.95
# ---------------- monedas ----------------
MONEDAS = {"1 ctvo": (19.05, 1.52), "5 ctvs": (21.21, 1.95), "10 ctvs": (17.91, 1.35), "25 ctvs": (24.26, 1.75),
           "50 ctvs": (30.61, 2.15), "1 dolar": (26.49, 2.0)}
N_B, R_B = 8, 76.0                       # bolsillos y radio de su centro
RB_F, RB_T = 15.7, 17.2                  # radio del bolsillo delante / detrás (cónico: empuja la moneda hacia atrás)
PETALO = 35.0                            # la boca del bolsillo abre 35° por lado: da tiempo a caer y no pellizca la moneda
A_IN, A_OUT = 120.0, 58.0                # ángulo de entrada (11 h) y de salida (1 h)
# ---------------- capas (w = profundidad) ----------------
W_WEB, W_COR, W_PL, W_DET = 2.4, 6.1, 6.4, 17.4      # alma de la corona, corona, cara de la puerta, trasera de la puerta
E_ESC, E_HUECO = 2.0, 10.0               # escudo interior: placa y hueco para los brazos
CUB0, CUB1 = 0.3, 3.9                    # puente delantero (z)
R_COR, R_CASA, R_PTA, R_BOCA = 91.2, 91.7, 95.0, 95.4
# ---------------- cierre ----------------
R_LUG = 92.3; W_LUG = (9.3, 11.3)        # uñas del cuerpo: punta 2 mm, flancos 45°
H_LUG, H_PEG = 8.0, 3.9                  # medio ancho (grados) de uña y de pestillo
A_LOCK, A_ENT = 12.4, -19.0              # uña respecto al pestillo: cerrada / en la entrada (deja 6° de pared que respalda al pestillo)
GIRO = A_LOCK - A_ENT
E_BRAZO, B_BRAZO = 2.6, 14.0
EMPUJE = 2.2                             # lo que asoma la punta de la llave tras la puerta
# ---------------- cuerpo ----------------
H, R_ESQ, FONDO, PARED = 104.0, 42.0, 150.0, 2.6
RR, PASO, PROF = 4.0, 2.0, 0.8           # rosca de la casa a Ø8


# ---------------- utilidades ----------------
def cil(r, w0, w1, r2=None, n=128):
    """Cilindro entre profundidades w0 < w1; r en w0, r2 en w1."""
    return Manifold.cylinder(w1 - w0, r if r2 is None else r2, r, n).translate([0, 0, -w1])


def prisma(cs, w0, w1):
    return cs.extrude(w1 - w0).translate([0, 0, -w1])


def pol(r, a):
    return np.array([r * np.cos(np.radians(a)), r * np.sin(np.radians(a))])


def en(m, r, a, gira=True):
    """Lleva un sólido del origen al punto polar (r, a), con su X mirando hacia fuera."""
    p = pol(r, a)
    return (m.rotate([0, 0, a]) if gira else m).translate([p[0], p[1], 0])


def rect(x, y, c=0.0):
    s = CrossSection.square([x, y], True)
    return s.offset(-c, m3d.JoinType.Round, 2, 24).offset(c, m3d.JoinType.Round, 2, 24) if c else s


def poli(pts):
    """Polígono simple en sentido antihorario (manifold llena solo lo «positivo»)."""
    p = np.asarray(pts, float); x, y = p.T
    return CrossSection([p if np.dot(x, np.roll(y, -1)) > np.dot(y, np.roll(x, -1)) else p[::-1]])


def sector(r0, r1, a0, a1, n=48):
    t = np.radians(np.linspace(a0, a1, n))
    return poli(np.r_[np.c_[r0 * np.cos(t), r0 * np.sin(t)], np.c_[r1 * np.cos(t), r1 * np.sin(t)][::-1]])


def sector3(perfil, a0, a1):
    """Gira un perfil (r, w) entre dos ángulos."""
    cs = poli([(r, -w) for r, w in perfil])
    return cs.revolve(360, a1 - a0).rotate([0, 0, a0])


def rosca(largo, holgura, r=RR):
    """Rosca exterior de la casa (paso 2, flancos 45°), eje Z, de 0 a largo."""
    return orb.rosca(r, largo, holgura)


def hueco_rosca(w_boca, w_fin, r=RR):
    """Macho para tallar rosca interior: entra por w_boca (detrás) y avanza hacia el frente hasta w_fin; techo plano de Ø5 (puente)."""
    L = w_boca - w_fin
    m = rosca(L, 0.25).translate([0, 0, -w_boca])
    return m + Manifold.cylinder(1.0, r - PROF + .25, r - PROF - .75, 48).translate([0, 0, -w_fin]) \
             + cil(r - .2, w_boca - 1.0, w_boca + .01, r + .8)


def ejes():
    return [(z, a, (ZC - z) / 2 * M) for z, a in ENG]


# ---------------- piezas ----------------
def numero(txt, alto):
    """Texto → CrossSection en negrita, centrado, con la altura pedida."""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), txt, size=10, prop=FontProperties(family="DejaVu Sans", weight="bold"))
    cs = CrossSection([p[:-1][::-1] for p in tp.to_polygons() if len(p) > 3])   # TrueType: exteriores horarios
    b = cs.bounds(); s = alto / (b[3] - b[1]) if txt.strip() else 1
    return cs.translate([-(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2]).scale([s, s])


def aguja(z):
    """Dientes entre el hueco y la aguja de lectura (≈ 90° a la izquierda del radio, mirando hacia fuera)."""
    return round(z / 4)


def engranaje(z, a, d):
    """En el origen, diente 0 (el del hueco) hacia +X. Números cada 5 dientes: lo que marca la aguja son los dientes que faltan."""
    g = prisma(orb.cs(orb.engranaje(z, add=1.0, ded=1.25, dt=-J)), 0.1, 6.0)
    rho = R_G - d
    g -= cil(R_BORE, -1, 10)
    g -= prisma(rect(GR, GT, 1.2).translate([rho, 0]), -1, 10)
    rf = z * M / 2 - 1.25 * M
    r_num = (R_BORE + rf) / 2 + .3
    alto = min(4.6, rf - R_BORE - 3.6)
    q = aguja(z)
    for e in range(0, z, 5):
        j = (e + q) % z; dj = min(j, z - j)
        if dj * 2 * np.pi * r_num / z < GT / 2 + 3.4 or z - e < 3: continue
        g -= en(prisma(numero(str(e), alto).rotate(-90), -1, 0.1 + .6), r_num, j * 360 / z)
    # bisel de entrada en los dientes por las dos caras
    ra = z * M / 2 + M
    return g ^ (cil(ra - .5, 0.1, .6, ra) + cil(ra, .6, 5.5) + cil(ra, 5.5, 6.0, ra - .5))


def petalo(r, n=48, largo=45.0):
    """Contorno del bolsillo (centro en el origen, boca hacia +X): arco + dos tangentes abiertas."""
    g = np.radians(np.linspace(90 + PETALO, 270 - PETALO, n)); a = np.c_[r * np.cos(g), r * np.sin(g)]
    e = largo * np.array([np.cos(np.radians(PETALO)), np.sin(np.radians(PETALO))])
    return np.vstack([a[:1] + e, a, a[-1:] + e * [1, -1]])


def corona():
    m = cil(R_COR - .8, 0, .8, R_COR, 256) + cil(R_COR, .8, W_COR, n=256)
    m -= prisma(orb.cs(orb.engranaje(ZC, add=1.25, ded=1.0, dt=+J, n=12)), -1, W_COR + 1)
    for k in range(N_B):
        b = Manifold.hull_points(np.vstack([np.c_[petalo(q), np.full(len(petalo(q)), -w)] for q, w in ((RB_F, W_WEB), (RB_T, W_COR + .01))]))
        dedo = cil(8.1, -1, W_WEB + 1, n=64) + cil(9.7, -.01, 1.6, 8.1, 64)              # Ø16,2 < 17,9: retiene la de 10
        for s_ in (-1, 1):                                                                   # rendijas de 5 mm para ver pasar la moneda
            dedo += prisma(rect(15, 5, 2.49), -1, W_WEB + 1).translate([79.5, 0, 0]).rotate([0, 0, s_ * 10.9]).translate([-R_B, 0, 0])
        m -= en(b, R_B, 360 / N_B * k) + en(dedo, R_B, 360 / N_B * k)
    # flecha de giro grabada entre dos bolsillos
    for k in range(0, N_B, 2):
        f = poli([(-3.0, -5), (0, -3.2), (3.0, -5), (0, 5)])
        m -= en(prisma(f, -1, .6), 80, 360 / N_B * (k + .5))
    return m


def conducto(w0, w1, g=0.0):
    """Salida de la moneda: óvalo que abarca 11° de giro, inclinado 45° hacia abajo para que no haya línea recta a la bóveda."""
    r = 17.6 + g
    c = CrossSection.batch_hull([CrossSection.circle(r, 64).translate(pol(R_B, A_OUT + da)) for da in (-5.5, 0, 5.5)])
    m = c.extrude(w1 - w0)                                                                   # z 0 = w1
    return m.transform([[1, 0, 0, 0], [0, 1, 1, -(w1 - W_PL)], [0, 0, 1, -w1]])


def perfil_uña(h):
    """Perfil (r, w) de la uña; h = holgura del canal."""
    a, b = W_LUG; rt, rx = R_LUG - h, 99.0
    k = h * np.sqrt(2) - h * 1.0 + 0
    return [(rt, a - k), (rx, a - k - (rx - rt)), (rx, b + k + (rx - rt)), (rt, b + k)]


def puerta():
    m = cil(R_PTA, 0, W_DET, n=256)
    m -= cil(R_CASA, -1, W_PL, n=256)
    for z, a, d in ejes():
        p = cil(R_POSTE - 1.0, -1.3, -.3, R_POSTE, 64) + cil(R_POSTE, -.3, W_PL + .5, n=64)
        m += en(p, d, a)
        m -= en(cil(RR + .35, -3, W_DET + 1, n=48) + cabeza(W_DET), d, a)
        m -= en(prisma(rect(KR + .9, KT + .9, 1.2), W_PL - 1, W_DET + 1), R_G, a)              # paso de la llave
        # canal de bayoneta, entrada y ranura del pestillo
        m -= sector3(perfil_uña(.35), a + A_ENT - H_LUG - .7, a + A_LOCK + H_LUG + .3)
        m -= prisma(sector(R_LUG - .4, 99, a + A_ENT - H_LUG - .7, a + A_ENT + H_LUG + .7), W_LUG[0], W_DET + 1)
        m -= prisma(sector(90.6, 99, a - H_PEG - .25, a + H_PEG + .25), W_LUG[0] - .6, W_DET + 1)
    m -= conducto(W_PL - 4, W_DET + .01)
    s = Manifold.cube([33.0, 40, W_COR - W_WEB - .1]).translate([pol(R_B, A_IN)[0] - 16.5, 70, -W_COR])
    m -= s - cil(R_CASA - 2, -1, 30)                                                        # ventana de entrada en la pared
    m -= hueco_rosca(W_DET, W_DET - 8.2)                                                    # tornillo central
    for s_ in (-1, 1):
        m -= cil(2.75, W_DET - 4, W_DET + 1, n=32).translate(list(pol(9.5, 45 + 90 * s_)) + [0])
    return m


def puente():
    """Cubierta tipo puente de reloj: aro + cruz. Impresa con la cara trasera en la cama."""
    aro = CrossSection.circle(60.5, 256) - CrossSection.circle(55.0, 256)
    c = aro + CrossSection.circle(9, 64)
    for z, a, d in ejes():
        c = c + CrossSection.square([58, 12.5]).translate([0, -6.25]).rotate(a) + CrossSection.circle(9.2, 64).translate(pol(d, a))
    c = c.offset(-2.0, m3d.JoinType.Round, 2, 32).offset(4.0, m3d.JoinType.Round, 2, 32).offset(-2.0, m3d.JoinType.Round, 2, 32)
    agujas = CrossSection()
    for z, a, d in ejes():
        q = aguja(z) * 360 / z
        agujas = agujas + poli([(7.5, -2.6), (11.4 if z > 30 else 10.6, 0), (7.5, 2.6)]).rotate(a + q).translate(pol(d, a))
    c = c + agujas
    m = Manifold.batch_boolean([prisma(c, -(CUB1 - .8), -CUB0), prisma(c.offset(-.4, m3d.JoinType.Round, 2, 32), -(CUB1 - .4), -CUB0),
                                prisma(c.offset(-.8, m3d.JoinType.Round, 2, 32), -CUB1, -CUB0)], m3d.OpType.Add)
    for z, a, d in ejes():
        m += en(cil(5.4, -8.2, -6.8, 6.8, 64) + cil(6.8, -6.8, -CUB0 - 1, n=64), d, a)        # «rubíes»
        m -= en(cil(R_POSTE - .75, -1.55, -CUB0 + .01, R_POSTE + .5, 64), d, a)              # asiento cónico del poste
        m -= en(hueco_rosca(-CUB0 - .6, -6.2), d, a)
        m -= en(prisma(rect(KR + .5, KT + .5, 1.2), -9, 2), R_G, a)
    return m


def cabeza(w):
    """Avellanado para la cabeza del tornillo, a ras de la cara trasera w."""
    return cil(6.1, w - 2.7, w + .01, n=64) + cil(RR + .3, w - 4.55, w - 2.69, 6.1, 64)


def tornillo(largo):
    """Cabeza cónica a ras con ranura para una moneda. Origen: cara de la cabeza en z 0, rosca hacia +z."""
    m = Manifold.cylinder(2.4, 5.7, 5.7, 64) + Manifold.cylinder(1.9, 5.7, 3.8, 64).translate([0, 0, 2.39]) + rosca(largo, 0.0)
    return m - Manifold.cube([20, 2.2, 2.0], True).translate([0, 0, 1.0 - .01])


def estrella():
    c = CrossSection.circle(14, 64)
    for z, a, d in ejes():
        c = c + CrossSection.square([R_LUG, B_BRAZO]).translate([0, -B_BRAZO / 2]).rotate(a)
    c = c.offset(5, m3d.JoinType.Round, 2, 32).offset(-5, m3d.JoinType.Round, 2, 32) ^ CrossSection.circle(94.6, 256)
    w0 = W_DET + .1
    m = prisma(c, w0, w0 + E_BRAZO)
    for z, a, d in ejes():
        p = prisma(sector(90.9, 94.6, a - H_PEG, a + H_PEG), W_LUG[0] + .3, w0 + E_BRAZO)
        b = prisma(sector(88, 94.6, a - H_PEG, a + H_PEG), w0, w0 + E_BRAZO)
        # rampa a 45° en el lado de la entrada: al cerrar, la uña aparta el pestillo sola
        t = Manifold.cube([30, 30, 30]).translate([-15, -30, 0]).rotate([45, 0, 0]).translate([92.7, -93 * np.radians(H_PEG) + .8, -(w0 - 1.6)])
        m += (p - t.rotate([0, 0, a])) + b
    m -= cil(RR + .5, 0, 40, n=48)
    for s_ in (-1, 1):
        m -= cil(2.75, 0, 40, n=32).translate(list(pol(9.5, 45 + 90 * s_)) + [0])
    return m


def escudo():
    """Tapa interior: deja sitio a los brazos aunque la bóveda esté llena y continúa el conducto inclinado."""
    w0 = W_DET + .15; w1 = w0 + E_HUECO; w2 = w1 + E_ESC
    R = 90.0
    m = cil(R, w1, w2, n=256) + (cil(R, w0, w1 + .1, n=256) - cil(R - 2.0, 0, w1 + .1, n=256))
    for z, a, d in ejes():
        m -= prisma(CrossSection.square([40, B_BRAZO + 1.2]).translate([70, -(B_BRAZO + 1.2) / 2]).rotate(a), 0, w1)
    tubo = conducto(w0, w2, 1.9)
    m += (tubo ^ cil(R, w0, w2, n=256))
    m -= conducto(w0 - .01, w2 + .01)
    ws = W_DET + .1 + E_BRAZO + .05
    m += cil(14, ws, w2, n=64)
    for s_ in (-1, 1):
        m += cil(2.5, W_DET - 3.4, w2, n=32).translate(list(pol(9.5, 45 + 90 * s_)) + [0])
    m -= cil(RR + .35, 0, 60, n=48) + cabeza(w2)
    return m


def llave():
    """Rueda con cuatro puntas; los hombros hacen tope en el puente."""
    z0 = 8.8
    c = CrossSection.circle(57, 128) - CrossSection.circle(44, 128) + CrossSection.circle(13, 64)
    for z, a, d in ejes():
        c = c + CrossSection.square([50, 11]).translate([0, -5.5]).rotate(a) + CrossSection.circle(10, 64).translate(pol(55, a))
    c = c.offset(-3, m3d.JoinType.Round, 2, 32).offset(6, m3d.JoinType.Round, 2, 32).offset(-3, m3d.JoinType.Round, 2, 32)
    m = prisma(c, -(z0 + 6), -z0) + Manifold.batch_boolean([prisma(c.offset(-.2 * i, m3d.JoinType.Round, 2, 32), -(z0 + 6 + .2 * i), -z0) for i in range(1, 6)], m3d.OpType.Add)
    fin = W_DET + EMPUJE
    for z, a, d in ejes():
        hombro = prisma(rect(KR + 2.6, KT + 4, 1.0).translate([1.3, 0]), -z0 - 1, -CUB1)
        punta = prisma(rect(KR, KT, 1.0), -z0, fin - 1.6)
        fina = Manifold.batch_hull([prisma(rect(KR, KT, 1.0), fin - 1.7, fin - 1.6), prisma(rect(KR - 2, KT - 2.2, .5), fin - .1, fin)])
        m += en(hombro + punta + fina, R_G, a)
    m -= prisma(numero("1891699", 5.0).mirror([1, 0]).mirror([1, 0]), -(z0 + 8), -(z0 + 6.4)).translate([0, -50.4, 0])
    return m


def contorno(h, r, g=0.0):
    return CrossSection.square([2 * (h - r), 2 * (h - r)], True).offset(r - g, m3d.JoinType.Round, 2, 192)


def onda(amp, paso=15.0):
    """Contorno del cuerpo con una onda suave hacia dentro (radio de curva > 7 mm: la boquilla no frena)."""
    p = np.array(contorno(H, R_ESQ).to_polygons()[0]); cer = np.r_[p, p[:1]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cer, axis=0), axis=1))]; n = round(s[-1] / paso / 4) * 4
    u = np.linspace(0, s[-1], n * 16, endpoint=False)
    q = np.c_[np.interp(u, s, cer[:, 0]), np.interp(u, s, cer[:, 1])]
    nor = q - np.clip(q, -(H - R_ESQ), H - R_ESQ); nor /= np.linalg.norm(nor, axis=1)[:, None]
    u0 = s[np.argmin(np.abs(cer[:, 0]) + (cer[:, 1] > 0) * 1e3)]                             # simétrica respecto al eje vertical
    return poli(q - nor * (amp * .5 * (1 - np.cos(2 * np.pi * n * (u - u0) / s[-1])))[:, None])


def cuerpo():
    A, w1, w2 = 1.6, 18.0, FONDO - 9.0                                                       # onda entre la banda lisa del frente y la de atrás
    capa = lambda w0, w1, g: prisma(contorno(H, R_ESQ, g), w0, w1)
    liso = Manifold.batch_hull([capa(1.0, FONDO - 2.4, 0), capa(0, .01, 1.0), capa(FONDO - .01, FONDO, 2.4)])
    k = 8; paso = A / k                                                                      # transición a 45°
    m = prisma(onda(A), 1, FONDO - 2.5) + (liso ^ (cil(300, 0, w1) + cil(300, w2, FONDO)))
    for i in range(1, k): m += prisma(onda(A * i / k), w1 - .1, w1 + paso * (k - i)) + prisma(onda(A * i / k), w2 - paso * (k - i), w2 + .1)
    # bóveda: la pared sigue la onda (2,6 mm parejos = 6 líneas) y se cierra a 45° hacia la boca redonda
    w_b = W_DET + .6
    dentro = onda(A).offset(-PARED, m3d.JoinType.Round, 2, 32)
    cav = prisma(dentro, w_b, FONDO - 3.6) ^ (cil(R_BOCA, w_b, w_b + 60, R_BOCA + 60, 256) + cil(R_BOCA + 60, w_b + 60, FONDO))
    m -= cav + cil(R_BOCA, -1, w_b + .1, n=256)
    for z, a, d in ejes():
        m += sector3(perfil_uña(0), a + A_LOCK - H_LUG, a + A_LOCK + H_LUG) ^ cil(R_BOCA + 1.5, 0, w_b + 4, n=256)
    x = pol(R_B, A_IN)[0]
    ra = Manifold.cube([32.6, 60, 3.3]).translate([x - 16.3, 60, -5.95]) - cil(R_BOCA - 1, -5, 30, n=256)
    emb = Manifold.batch_hull([Manifold.cube([32.6, .1, 3.3]).translate([x - 16.3, H - 1.6, -5.95]), Manifold.cube([35.6, .1, 4.8]).translate([x - 17.8, H, -7.45])])
    # muesca para el dedo: se ve la moneda y se puede sacar si se metieron dos en el mismo bolsillo
    mues = Manifold.cylinder(13.5, 9.5, 9.5, 64).translate([x, H - 2.5, -13.4]) + Manifold.cube([19, 20, 13.5]).translate([x - 9.5, H - 2.5, -13.4])
    mues += Manifold.batch_hull([Manifold.cylinder(.1, 9.5, 9.5, 64).translate([x, H - 2.5, -.1]), Manifold.cylinder(.1, 11.5, 11.5, 64).translate([x, H - 2.5, 1.9])])
    return m - ra - emb - mues


L_EJE, L_CEN = 23.0, 19.4                # largo de los tornillos (de eje ×4, central ×1)


def montaje(R=0.0, abierto=0.0):
    """Piezas en posición de uso. R = dientes que faltan para abrir."""
    p = {"cuerpo": cuerpo(), "puerta": puerta(), "corona": corona().rotate([0, 0, -R * PASO_C]), "puente": puente(),
         "estrella": estrella(), "escudo": escudo(), "llave": llave()}
    for z, a, d in ejes():
        p[f"engranaje_{z}"] = en(engranaje(z, a, d).rotate([0, 0, -R * 360 / z]), d, a)
        p[f"tornillo_{z}"] = en(tornillo(L_EJE).translate([0, 0, -W_DET + .25]), d, a, False)
    p["tornillo_c"] = tornillo(L_CEN).translate([0, 0, -(W_DET + .15 + E_HUECO + E_ESC) + .25])
    return p


def tm(m):
    q = m.to_mesh(); return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=False)


def imprimir(n, p):
    """Orientación de impresión: corona y llave boca abajo; el resto con la trasera en la cama."""
    if n in ("corona", "llave"): p = p.rotate([180, 0, 0])
    if n == "cuerpo": p = p.rotate([0, 0, 180])                                             # costura (atrás en la cama) en la base de la alcancía
    b = p.bounding_box(); return p.translate([0, 0, -b[2]])


if __name__ == "__main__":
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    P = montaje(0)
    for n, p in P.items():
        tm(p).export(D / f"stl/uso/{n}.stl")
        b = p.bounding_box()
        print(f"{n:14s} cuerpos {len(p.decompose())}  {b[3]-b[0]:6.1f} × {b[4]-b[1]:6.1f} × {b[5]-b[2]:6.1f}  {p.volume()/1000:7.1f} cm³")
    for n in ("cuerpo", "puerta", "corona", "puente", "estrella", "escudo", "llave"):
        tm(imprimir(n, P[n])).export(D / f"stl/{n}.stl")
    for z, a, d in ejes(): tm(imprimir("engranaje", engranaje(z, a, d))).export(D / f"stl/engranaje_{z}.stl")
    tm(imprimir("t", tornillo(L_EJE))).export(D / "stl/tornillo_eje.stl"); tm(imprimir("t", tornillo(L_CEN))).export(D / "stl/tornillo_central.stl")
