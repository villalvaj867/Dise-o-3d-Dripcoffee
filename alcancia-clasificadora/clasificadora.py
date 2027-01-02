"""Alcancía clasificadora «Primos»: tiras un puñado, giras la manivela y cada moneda cae en su casilla.

Ejes de la cara: X derecha, Y hacia arriba de la cara, Z hacia quien mira; w = -z. La cara está recostada TILT grados.
Ángulo f: desde arriba, + a la derecha. Del mecanismo de ../alcancia se reutilizan puente, tornillos y los 4 engranajes primos.
Uso: python3 clasificadora.py → stl/*.stl (orientación de impresión) y medidas."""
import sys
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent / "alcancia"))
import alcancia as A
from alcancia import Manifold, CrossSection, m3d, cil, prisma, en, rect, poli, sector, ejes, numero, orb, cabeza, rosca, hueco_rosca, tm, R_G, KR, KT, RR, R_POSTE, M, ZC
import medidas as q
RN = m3d.JoinType.Round
MED = 120.0                          # media placa
W_TR = q.W_PL + q.E_CLAS             # trasera de la placa (9,4)
W_E = 18.0                           # trasera del conjunto de la tapa
W_B0, W_B1 = 12.7, 15.6              # pestillos
S_CER = 5.2                          # carrera del cerrojo
R_TIP, R_AL = 108.0, 108.4           # punta de diente exterior / alojamiento
Z_EXT, Z_PIN, M2 = 106, 24, 2.0      # corona exterior y piñones, módulo 2
CP = (Z_EXT + Z_PIN) / 2 * M2 / np.sqrt(2)                        # centro de los piñones (±CP, CP)
T_BAN = [(8.0, 113.6), (112.3, 12.0), (-112.3, 46.0), (86.0, -86.0), (-86.0, -86.0)]      # tornillos de la bandeja
XB = (-7.5, 28.7)                    # pestillos: dentro de las dos aletas centrales
R_FL = 107.0; F_FL = -78.0           # pivote de la paleta
P = lambda r, f: np.array([r * np.sin(np.radians(f)), r * np.cos(np.radians(f))])
L_EJE, L_BAN, L_PIN, L_MAN = 24.2, 17.8, 17.6, 32.0


def sec(r0, r1, f0, f1, n=64): return sector(r0, r1, 90 - f1, 90 - f0, n)
def caja2(x0, x1, y0, y1): return CrossSection.square([x1 - x0, y1 - y0]).translate([x0, y0])
def dientes(z, add, ded, dt): return orb.cs(orb.engranaje(z, add=add, ded=ded, dt=dt)).scale([M2 / M, M2 / M])
def pan(w): return cil(6.0, w - .01, w + 3, n=48) + cil(RR + .35, w - 1.9, w, 6.0, 48) + cil(RR + .35, -40, w, n=48)      # cabeza a la vista por detrás


def placa():
    m = prisma(rect(2 * MED, 2 * MED, 14), q.W_PL, W_TR) + (cil(112, 0, q.W_PL + .1, n=256) - cil(R_AL, -1, 9, n=256))
    for x, y in T_BAN: m += cil(7.5, 0, q.W_PL + .1, n=48).translate([x, y, 0]) - cil(R_AL, -1, 9, n=256)
    for s in (-1, 1): m -= cil(Z_PIN * M2 / 2 + M2 + .8, -1, q.W_PL, n=96).translate([s * CP, CP, 0])
    v = CrossSection()
    for i in range(6):
        f1 = (q.ESC + [q.FIN])[i + 1]
        v += sec(q.R0 + q.PISOS[i], q.R0 + q.ALT[i], q.ESC[i], f1 + (.05 if i < 5 else 0))
    m -= prisma(v.translate([0, -q.HOLG]), 0, 20)
    for z, a, d in ejes():
        m += en(cil(R_POSTE - 1.0, -1.3, -.3, R_POSTE, 64) + cil(R_POSTE, -.3, q.W_PL + .5, n=64), d, a)
        m -= en(cil(RR + .35, -3, 20, n=48), d, a) + en(prisma(rect(KR + .9, KT + .9, 1.2), 0, 20), R_G, a)
    for s, zt in ((-1, .6), (1, 15.0)):                                                     # ejes de los piñones
        m += cil(R_POSTE, -zt, q.W_PL + .5, n=64).translate([s * CP, CP, 0])
        m -= pan(W_TR).translate([s * CP, CP, 0])
    for x, y in T_BAN: m -= pan(W_TR).translate([x, y, 0])
    return m ^ prisma(rect(2 * MED, 2 * MED, 14), -20, 20)


def rueda():
    W1 = q.W_PL - .1; WL = W1 - q.E_RUE
    ext = dientes(Z_EXT, 1.0, 1.25, -.13 * M / M2)
    m = prisma(ext, WL - .1, W1) + prisma(ext - CrossSection.circle(q.R_ARO, 256), .4, WL)
    m += cil(61, .1, 5.3, 66.2, 256)                                                        # cubo cónico a 45°
    h = poli(q.hueco())
    for k in range(q.N_B):
        m -= prisma(h.rotate(-360 / q.N_B * k), -1, 10)
    for k in range(q.N_B):                                                                  # paletas inclinadas que remueven
        pts = [(x + s, y, -w) for x, y in q.PALETA for s, w in ((-2.2, WL + .1), (2.2, WL + .1), (-.8, WL - q.PAL), (.8, WL - q.PAL))]
        m += (Manifold.hull_points(np.array(pts)) ^ (cil(q.R_ARO + .5, .6, 10, n=128) + cil(q.R_LAB - .9, -5, .7, n=128))).rotate([0, 0, -360 / q.N_B * (k + .5)])
    return m - prisma(orb.cs(orb.engranaje(ZC, add=1.25, ded=1.0, dt=A.J, n=12)), -1, 10)


def bandeja():
    """Bandeja + cerco en una pieza; se atornilla desde atrás y retiene la rueda."""
    rl = q.R_LAB; f = 1.8
    perfil_b = [(rl, 0), (rl, -36), (rl - 14, -50), (rl - 11.6, -50), (rl + f, -36.6), (rl + f, 0)]
    per = lambda p, a0, a1: poli([(r, -w) for r, w in p]).revolve(256, a1 - a0).rotate([0, 0, a0])
    m = per(perfil_b, 180, 360) + per([(rl, 0), (rl, -3), (112, -3), (112, 0)], 178, 362)
    m += per([(106.5, 0), (106.5, -3), (110, -8), (111.8, -8), (111.8, 0)], -1, 181)
    for a in (180, 358): m += per([(rl, 0), (rl, -8), (111.8, -8), (111.8, 0)], a, a + 2)                                                # unión cerco-bandeja
    fl = (rect(2 * MED, 2 * MED, 14) - CrossSection.circle(106.5, 256)) - caja2(-130, 130, -130, -94) - caja2(-130, -119, -80, 20)
    for s in (-1, 1): fl -= CrossSection.circle(28.5, 96).translate([s * CP, CP])
    fl += CrossSection.circle(9, 48).translate([86, -86]) + CrossSection.circle(9, 48).translate([-86, -86]) + (sec(103, 120, 128, 142) + sec(103, 120, -142, -128))
    m += prisma(fl - CrossSection.circle(103, 256) , -3, 0)
    for x, y in T_BAN:
        m += (cil(6.3, -9.0, -8.2, 7.1, 48) + cil(7.1, -8.2, 0, n=48)).translate([x, y, 0]) - cil(106.5 if y > 0 else 102.5, -20, 1, n=256)
        m -= hueco_rosca(.01, -6.6).translate([x, y, 0])
    # paleta: eje, tope de reposo y apoyo del resorte
    px, py = P(R_FL, F_FL)
    zona = CrossSection.batch_hull([CrossSection.circle(9, 48).translate([px, py]), CrossSection.circle(4, 48).translate([px + 20, py + 4])]) + CrossSection.batch_hull([CrossSection.circle(3.5, 32).translate([px, py]), CrossSection.circle(3.5, 32).translate([px + 14, py + 15])])
    # junto a la cola del resorte el cerco pasa a r 103–104,8: la paleta llega a abrir 39° y la cola se comba hasta ahí
    m = m - prisma(sec(104.8, 116, -92.3, -82.5), -20, -3.02) + prisma(sec(103, 104.8, -92.1, -83.3), -8, 0)
    m -= prisma(zona, -20, -3.6)
    m += (rosca(5.6, 0.0).translate([0, 0, 10.9]) + cil(4.2, -11.0, -2.9, n=48) + cil(8, -4, -2.9, n=48)).translate([px, py, 0]) - cil(rl, -20, 1, n=256)
    m += cil(2.2, -9, -2, n=32).translate([*TOPE, 0]) + cil(2.2, -9, -2, n=32).translate([*APOYO, 0])
    for txt, x, y in (("10", -112.3, 46, ), ("1", *P(116, -30)), ("5", *P(115.5, -9)), ("25", *P(116, 15)), ("$1", *P(116.3, 60)), ("50", 112.3, 31)):
        m += prisma(numero(txt, 5.2).translate([x, y]), -9.7 if txt == "10" else -3.7, -8.9 if txt == "10" else -2.9)
    return max(m.decompose(), key=lambda c: c.volume())


# resorte de la paleta: cola de 0,8 mm apoyada a la DERECHA en un pivote (≈ 28 N·mm/rad en PLA). Al subir la paleta la cola va a la
# derecha, contra el pivote, y éste la devuelve. Se imprime abierta PREC rad: al montarla hay que doblarla para pasarla a la izquierda del pivote.
PX, PY = P(R_FL, F_FL)
U = -P(1, F_FL); V = np.array([-U[1], U[0]])                                  # hacia dentro / giro positivo (sube)
L_RES = 82.0; X_COLA = -14.2; E_COLA = .8; PREC = .15
APOYO = (PX + X_COLA + E_COLA + 2.2, PY - 2 - L_RES)


def cola(giro=None):
    """Cola en el marco de la paleta. giro=None: libre, como se imprime; si no, montada con la paleta levantada 'giro' rad."""
    s = np.linspace(0, L_RES + 4, 44); l = L_RES
    g = PREC * s if giro is None else (PREC + giro) * np.where(s < l, s - 1.5 * s**2 / l + .5 * s**3 / l**2, -.5 * (s - l)) - giro * s
    o = CrossSection()
    for a, b, c, d in zip(s, s[1:], g, g[1:]): o += caja_q(PX + X_COLA, PY - 2, a, b + .01, c, d)
    return prisma(o, -10.5, -4.2)
def caja_q(x, y, a, b, c, d): return poli([(x + c, y - a), (x + c + E_COLA, y - a), (x + d + E_COLA, y - b), (x + d, y - b)])
TOPE = tuple(np.array([PX, PY]) + U * 2.0 - V * 11.0)


def paleta(giro=None):
    def hoja(d0, d1, w0, w1, e=1.2): return prisma(poli([np.array([PX, PY]) + U * d + V * s for d, s in ((d0, -e), (d1, -e), (d1, e), (d0, e))]), w0, w1)
    m = cil(7.4, -10.5, -4.2, n=64).translate([PX, PY, 0])
    m += hoja(3, R_FL - 62.5, -10.5, -4.2) + hoja(R_FL - 91, R_FL - 62.5, -10.5, q.W_PL - q.RAS)
    m += cola(giro) + prisma(CrossSection.batch_hull([caja2(PX + X_COLA, PX + X_COLA + 1.6, PY - 2, PY + 3.5), CrossSection.circle(3, 32).translate([PX - 3, PY])]), -10.5, -4.2)
    for s in (-1, 1):                                                                       # bisel del filo: una moneda inclinada pasa por debajo
        b = Manifold.cube([60, 3, 3], True).rotate([45, 0, 0]).rotate([0, 0, np.degrees(np.arctan2(U[1], U[0]))]); o = np.array([PX, PY]) + U * 32 + V * s * 1.9
        m -= (b.translate([o[0], o[1], -(q.W_PL - q.RAS) - .55])) ^ cil(92, -5, 20, n=128)
    m += prisma(CrossSection.circle(2.3, 32).translate(list(np.array([PX, PY]) + U * 2 - V * 6.6)), -10.5, -4.2)
    return m - cil(4.5, -20, 0, n=48).translate([PX, PY, 0]) - cil(62.2, .1 - 20, .1, n=128) - cil(62.2, .1, 5.3, 67.4, 128)


def puente():
    return A.puente() + (cil(60.5, -8.4, -3.5, n=256) - cil(58.2, -9, 0, n=256))


def engranaje(z, a, d):
    """Como el original pero con los números al revés: aquí la rueda gira en sentido horario y la aguja cuenta lo que falta."""
    g = prisma(orb.cs(orb.engranaje(z, add=1.0, ded=1.25, dt=-A.J)), 0.1, 6.0); rho = R_G - d
    g -= cil(A.R_BORE, -1, 10) + prisma(rect(A.GR, A.GT, 1.2).translate([rho, 0]), -1, 10)
    rf = z * M / 2 - 1.25 * M; rn = (A.R_BORE + rf) / 2 + .3; alto = min(4.6, rf - A.R_BORE - 3.6); k = A.aguja(z)
    for e in range(0, z, 5):
        j = (k - e) % z; dj = min(j, z - j)
        if dj * 2 * np.pi * rn / z < A.GT / 2 + 3.4 or z - e < 3: continue
        g -= en(prisma(numero(str(e), alto).rotate(-90), -1, .7), rn, j * 360 / z)
    ra = z * M / 2 + M
    return g ^ (cil(ra - .5, 0.1, .6, ra) + cil(ra, .6, 5.5) + cil(ra, 5.5, 6.0, ra - .5))


def cavidad():
    """Hueco del cerrojo dentro de la trasera (vista en planta)."""
    return CrossSection.circle(61, 192) + caja2(-52, 52, -74, -20)


def aletas():
    c = CrossSection()
    for f in (q.ALETA[1], q.ALETA[2], q.ALETA[5]): c += caja2(-1.0, 1.0, 62, 104).rotate(-f)
    for x in XB: c += caja2(x - 3.6, x + 3.6, 50, 104)
    return c


def trasera():
    cav = cavidad(); ext = cav.offset(2.4, RN, 2, 96)
    patas = caja2(-50, -32, -119, -60) + caja2(32, 50, -119, -60)
    m = prisma(ext + aletas(), W_TR + .1, W_E) - prisma(cav, 0, 15.8)
    m += prisma(patas, 12.8, W_E) - prisma(cav, 0, 15.8)
    for x in XB: m -= prisma(caja2(x - 2.4, x + 2.4, 40, 130), W_B0 - .3, 15.8)                # canal del pestillo
    for z, a, d in ejes():
        m += en(cil(7.6, W_TR + .1, W_E, n=64), d, a); m -= en(cil(RR + .35, 0, 30, n=48) + cabeza(W_E), d, a)
        m -= prisma(rect(8, 8, 1.5).translate([*A.pol(R_G, a)]), 10, 16.9) ^ cil(60, 0, 30)
    for s in (-1, 1): m += cil(2.6, W_TR + .2, W_E, n=32).translate([s * 46, Y_HOJA - .7 + 2.0 - 2.6, 0])
    # bisel inferior de las patas para enganchar inclinando la tapa
    return m


Y_HOJA = -58.0                       # hojas del resorte del cerrojo


def cerrojo():
    """Una pieza: cuatro ventanas que la llave empuja hacia abajo, dos pestillos arriba y cuatro hojas de resorte."""
    c = CrossSection.circle(60, 192) ^ CrossSection.circle(60, 192).translate([0, 5.6]); c -= CrossSection.circle(17, 64)
    c ^= caja2(-61, 61, -51, 61)
    for z, a, d in ejes():
        p = A.pol(d, a); c -= CrossSection.batch_hull([CrossSection.circle(8.2, 48).translate([p[0], p[1] + t]) for t in (-.3, S_CER + .6)])
        g = A.pol(R_G, a); c -= rect(8.4, 7.3, .8).translate([g[0], g[1] + 1.9 + 3.65])
    c += caja2(-6, 6, -64, -46)
    for y in (Y_HOJA, Y_HOJA - 5.0 + 0):
        c += caja2(-50, 50, y - .7, y + .7) if y == Y_HOJA else CrossSection()
    m = prisma(c, W_TR + .4, W_B1)
    for z, a, d in ejes():                                                                  # bisel en el borde que recibe la punta
        g = A.pol(R_G, a); b = Manifold.cube([8.4, 3, 3], True).rotate([45, 0, 0]).translate([g[0], g[1] + 1.9, -(W_TR + .4)]); m -= b
    for x in XB:
        b = prisma(caja2(x - 2.0, x + 2.0, 45, 118.5), W_B0, W_B1)
        m += b - Manifold.cube([10, 8, 8], True).rotate([45, 0, 0]).translate([x, 118.5 + 3.2, -W_B1 - .6])
    return m


def llave():
    z0 = 8.8; fin = 16.2
    c = CrossSection.circle(57, 128) - CrossSection.circle(44, 128) + CrossSection.circle(13, 64)
    for z, a, d in ejes(): c += caja2(0, 50, -5.5, 5.5).rotate(a) + CrossSection.circle(10, 64).translate(A.pol(55, a))
    c = c.offset(-3, RN, 2, 32).offset(6, RN, 2, 32).offset(-3, RN, 2, 32)
    m = prisma(c, -(z0 + 6), -z0)
    for z, a, d in ejes():
        m += en(prisma(rect(KR + 2.6, KT + 4, 1.0).translate([1.3, 0]), -z0 - 1, -A.CUB1), R_G, a)
        g = A.pol(R_G, a); pr = en(prisma(rect(KR, KT, 1.0), -z0, fin), R_G, a)
        m += pr - Manifold.cube([20, 20, 20]).translate([-10, -20, -20]).rotate([-45, 0, 0]).translate([g[0], g[1] + 2.0, -fin])
    return m - prisma(numero("1891699", 5.0), -(z0 + 8), -(z0 + 5.4)).translate([0, -50.4, 0])


def pinon(manivela):
    g = prisma(dientes(Z_PIN, 1.0, 1.25, -.13 * M / M2), .2, 6.2)
    if manivela: g += prisma(CrossSection.circle(10, 6), -9.4, .3) + cil(17, -.5, .3, 18, 64)
    else:
        for k in range(6): g -= en(cil(3.4, -1, 9, n=32), 13.2, 60 * k)
    return g - cil(R_POSTE + .3, -20, 10, n=64)


def manivela():
    c = CrossSection.batch_hull([CrossSection.circle(15, 64), CrossSection.circle(9, 64).translate([38, 0])])
    m = prisma(c, -14.4, -9.6) + cil(7.5, -40, -14, n=64).translate([38, 0, 0]) + cil(6.3, -41.2, -40, 7.5, 64).translate([38, 0, 0])
    return m - prisma(CrossSection.circle(10.25, 6), -20, 0)


def tapon(w0):
    """Tapa roscada de los piñones; w0 = su cara trasera."""
    return cil(9.6, w0 - 9, w0 - 8, 10.6, 64) + cil(10.6, w0 - 8, w0, n=64) - hueco_rosca(w0 + .01, w0 - 7.2)


# ---------------- caja ----------------
CT, ST = np.cos(np.radians(q.TILT)), np.sin(np.radians(q.TILT))
U0 = 129.0                                                                                  # altura del centro de la cara
def mundo(m):
    """Cara → mundo (X, F hacia quien mira, U arriba). OJO: este marco es zurdo (espejo); solo sirve para comparar piezas entre sí.
    Para imprimir o dibujar hay que pasar por diestro(), que lo deshace."""
    return m.transform([[1, 0, 0, 0], [0, -ST, CT, 0], [0, CT, ST, U0]])
def diestro(m): return m.transform([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, 1, 0]])              # F → -Y: marco derecho, frente hacia -Y
def fu(y, w): return np.array([-ST * y - CT * w, CT * y - ST * w + U0])
ANCHO = 244.8; PAR = 1.3; F_ATR = -134.0


def caja():
    ext = lambda pts, w, x0=0.0: poli(pts).extrude(w).transform([[0, 0, 1, x0 - w / 2], [1, 0, 0, 0], [0, 1, 0, 0]])   # perfil (F,U) → X
    yb = MED + 2.4
    a, b = fu(-yb, 4.0), fu(yb, 4.0)                                                        # borde: la tapa queda metida 5,4 mm
    c = np.array([F_ATR, b[1] - (b[0] - F_ATR)])
    per = [(F_ATR, 0), (a[0], 0), a, b, c]
    m = ext(per, ANCHO)
    i = lambda g, p: poli(p).offset(-g, m3d.JoinType.Miter, 4)
    den = i(PAR, per) ^ caja2(-400, 400, 1.6, 400)
    m -= den.extrude(ANCHO - 2 * PAR).transform([[0, 0, 1, -ANCHO / 2 + PAR], [1, 0, 0, 0], [0, 1, 0, 0]])
    m -= mundo(prisma(rect(2 * MED + 1.2, 2 * MED + 1.2, 14), -60, W_TR))                       # hueco donde apoya la tapa
    # repisa de apoyo y divisiones
    lib = mundo(prisma(CrossSection.square([600, 600], True), W_E + .5, 400))
    def muro(pts, e=.9):
        s = CrossSection()
        for p0, p1 in zip(pts, pts[1:]): s += CrossSection.batch_hull([CrossSection.circle(e / 2, 12).translate(list(p)) for p in (p0, p1)])
        return s.extrude(260)
    fw = lambda r, f: (P(r, f)[0], fu(P(r, f)[1], W_E)[0]); xf = lambda x, y: (x, fu(y, W_E)[0])
    fr = a[0] - 1; A1, A2, A3 = q.ALETA[1], q.ALETA[2], q.ALETA[5]; W = ANCHO / 2 - 1
    i1, i2, i3, i4, i5 = fw(63, A1), fw(63, A2), xf(XB[0], 62), xf(XB[1], 56), fw(63, A3)
    o1, o5 = fw(150, A1), fw(150, A3)
    dv = [[i1, fw(104, A1), (-W, fw(104, A1)[1] - (W + fw(104, A1)[0]) * .6)], [i2, fw(104, A2), (-74, F_ATR + 1)], [i3, xf(XB[0], 112), (-26, F_ATR + 1)],
          [i4, xf(XB[1], 112), (52, F_ATR + 1)], [i5, fw(104, A3), (W, fw(104, A3)[1] - (W - fw(104, A3)[0]) * .6)], [i1, i2, i3, (-32, -8), (-32, fr)], [i5, i4, (46, -8), (46, fr)]]
    lleno = ext(per, ANCHO) - ext([(F_ATR - 1, -1), (400, -1), (400, .5), (F_ATR - 1, .5)], 400)
    for p in dv: m += muro(p) ^ lib ^ lleno
    # grapas de los pestillos (sobre las divisiones centrales) y repisa delantera para las patas
    for x in XB:
        f0, f1 = -91.6, -101.5
        g = Manifold.batch_hull([Manifold.cube([15, f0 - f1, 60]).translate([x - 7.5, f1, 145]), Manifold.cube([1.3, f0 - f1, 1]).translate([x - .65, f1, 135])])
        m += g ^ lleno ^ mundo(prisma(caja2(-300, 300, 113.9, 300), W_TR + .05, 60)) + (g ^ lleno ^ mundo(prisma(CrossSection.square([600, 600], True), W_E + .5, 400)))
        m -= mundo(prisma(caja2(x - 2.6, x + 2.6, 60, 119.3), W_B0 - .4, W_B1 + .8))
        m -= mundo(prisma(caja2(x - 4.4, x + 4.4, 60, 105), W_TR - 1, W_E + .5))
    rep = mundo(prisma(caja2(-60, -22, -130, -114.5) + caja2(22, 60, -130, -114.5), W_TR + .05, 12.4))
    m += rep ^ lleno
    return m


def montaje(R=0.0, lleva=True):
    """Tapa montada, en ejes de la cara. R = dientes de la cerradura que faltan."""
    gi = R * 360 / ZC
    p = {"placa": placa(), "rueda": rueda().translate([0, 0, 0]).rotate([0, 0, gi]), "bandeja": bandeja(), "paleta": paleta(0), "puente": puente(), "trasera": trasera(), "cerrojo": cerrojo()}
    for z, a, d in ejes():
        p[f"engranaje_{z}"] = en(engranaje(z, a, d).rotate([0, 0, R * 360 / z]), d, a)
        p[f"tornillo_{z}"] = en(A.tornillo(L_EJE).translate([0, 0, -W_E + .25]), d, a, False)
    for s, n in ((-1, "pinonL"), (1, "pinonR")):
        fase = 45 if s > 0 else 135                                                         # diente contra hueco en la línea de centros
        tz = Z_EXT * (fase - gi) / 360; f0 = (tz % 1) * 360 / Z_PIN
        p[n] = pinon(s > 0).rotate([0, 0, fase + 180 + f0 + 180 / Z_PIN]).translate([s * CP, CP, 0])
        if s > 0: p["manivela"] = manivela().rotate([0, 0, fase + 180 + f0 + 180 / Z_PIN]).translate([CP, CP, 0])
    p["tapon_L"] = tapon(-.6).translate([-CP, CP, 0]); p["tapon_R"] = tapon(-15.0).translate([CP, CP, 0]); p["tapon_F"] = tapon(-10.8).translate([PX, PY, 0])
    p["tornillo_pL"] = A.tornillo(L_PIN).translate([-CP, CP, -W_TR - 2.3]); p["tornillo_pR"] = A.tornillo(L_MAN).translate([CP, CP, -W_TR - 2.3])
    for k, (x, y) in enumerate(T_BAN): p[f"tornillo_b{k}"] = A.tornillo(L_BAN).translate([x, y, -W_TR - 2.3])
    if lleva: p["llave"] = llave()
    return p


BOCA_ABAJO = ("llave", "paleta")
def imprimir(n, p):
    if n == "caja": p = diestro(p)
    if n.split("_")[0] in ("llave", "paleta", "tapon"): p = p.rotate([180, 0, 0])
    b = p.bounding_box(); return p.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])


def piezas():
    d = {n: f() for n, f in (("caja", caja), ("placa", placa), ("trasera", trasera), ("cerrojo", cerrojo), ("rueda", rueda), ("bandeja", bandeja), ("paleta", paleta), ("puente", puente), ("llave", llave), ("manivela", manivela))}
    for z, a, dd in ejes(): d[f"engranaje_{z}"] = engranaje(z, a, dd)
    d |= {"pinon_L": pinon(False), "pinon_R": pinon(True), "tapon_x3": tapon(0), "tornillo_eje_x4": A.tornillo(L_EJE), "tornillo_ban_x5": A.tornillo(L_BAN), "tornillo_pinon": A.tornillo(L_PIN), "tornillo_manivela": A.tornillo(L_MAN)}
    return d


if __name__ == "__main__":
    (D / "stl").mkdir(exist_ok=True)
    for n, p in piezas().items():
        p = imprimir(n, p); tm(p).export(D / f"stl/{n}.stl"); b = p.bounding_box()
        print(f"{n:18s} cuerpos {len(p.decompose())}  {b[3]-b[0]:6.1f} × {b[4]-b[1]:6.1f} × {b[5]-b[2]:6.1f}  {p.volume()/1000:7.1f} cm³")
