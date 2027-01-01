"""Andén v2: estación de mesa para AeroPress (Original y Clear) y sus accesorios. Producto Dripcoffee, compatible, no oficial.

4 piezas sin tornillos ni pegamento:
  cuerpo   cubierta + faldón de listones. Se imprime BOCA ABAJO: la cubierta vista sale con la textura de la cama.
           Dos aros iguales al frente (cámara y émbolo), detrás ranura de tapa, vaso de filtros y guía del agitador.
  bandeja  recoge el agua de todo; sale por delante y su frente continúa los listones.
  vaso     filtros de papel, avellanado al ras de la cubierta; se levanta para rellenar.
  tapa     cubre los filtros y lleva el aro donde descansa la cuchara.

Medidas publicadas (sin calibrar con piezas reales; fuentes en FICHA.md):
  cámara 121 de alto, hexágono 107 entre vértices, entra en bocas desde 70; émbolo 134 de alto, Ø83,3
  tapa 75 x 15-18; tapa Flow Control 76,2 x 25,4; Prismo 70 x 25; cuchara Ø45 x 43; filtro Ø64-65; agitador 78-80 x 116-165 x 5
Ejes de uso: x = ancho, y = fondo (0 = frente), z = arriba.   python3 anden.py (incluye la auditoría de uso)
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

W, F, H = 244.0, 148.0, 62.0       # ancho, fondo, alto
R = 36.0                           # esquinas
CUB, PARED = 3.6, 1.68             # cubierta; faldón = 4 pasadas de 0,42 (macizo). Con 2,52: +45 g y +3 h
PI = 1.68                          # paredes interiores, vaso y bandeja
PASO, REL = 7.0, 1.1               # listones: paso y relieve
EJE = W / 2; XA, YA = 67.0, 54.5   # los dos aros, simétricos: cámara a la izquierda, émbolo a la derecha
CAM, EMB = (EJE - XA, YA), (EJE + XA, YA)
D_ARO, CONO = 79.0, 4.0            # aro y embocadura a 45° (Ø79 -> Ø87): centra el borde Ø83 del émbolo; el hexágono apoya en la cubierta
VASO = (EJE, 105.6); D_VASO, ALTO_VASO = 67.0, 46.0
AGIT_X, AGIT_Y, AGIT = EJE + 72, 121.0, (60.0, 14.0, 8.0, 43.0)   # guía en V: ancho arriba, ancho abajo, grosor, profundidad
TAPA_X, TAPA_Y, TAPAF = EJE - 72, 121.0, (60.0, 27.4, 18.0)       # ranura: largo (< Ø), grosor (admite 25,4), profundidad
BX = (17.0, 227.0); BH = 13.0      # bandeja: tramo en x y alto
TIR = (62.0, 15.5, 5.8)            # tirador: ancho, alto total, desde z (mitad en la bandeja, mitad en el cuerpo)
HOLG = 0.5
PIES = [(10.4, 20.0), (W - 10.4, 20.0), (22.0, F - 11.2), (W - 22.0, F - 11.2)]; R_PIE = 4.3   # topes de silicona Ø8


def cs(p):
    g = [p] if p.geom_type == "Polygon" else [q for q in p.geoms if q.geom_type == "Polygon"]
    return m3.CrossSection([np.array(r.coords)[:-1] for q in map(orient, g) for r in (q.exterior, *q.interiors)])


def prisma(p, z0, z1): return m3.Manifold.extrude(cs(p), z1 - z0).translate((0, 0, z0))


def cono(c, r0, r1, z0, z1, q=160): return m3.Manifold.cylinder(z1 - z0, r0, r1, q).translate((*c, z0))


def suma(ms): return m3.Manifold.batch_boolean(ms, m3.OpType.Add)


def malla(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def base(): return box(0, 0, W, F).buffer(-R).buffer(R, quad_segs=64).simplify(0.005)


def listones(rel=REL, mete=0.0, crudo=False):
    """Contorno exterior: listones convexos repartidos por igual en todo el perímetro. mete: cuánto se desplaza hacia dentro."""
    e = orient(base()).exterior; n = round(e.length / PASO); L = e.length; k = 10
    s = (np.arange(n * k) / (n * k)) * L
    p = np.array([e.interpolate(t).coords[0] for t in s])
    q = np.array([e.interpolate((t + .05) % L).coords[0] for t in s]) - np.array([e.interpolate((t - .05) % L).coords[0] for t in s])
    q /= np.linalg.norm(q, axis=1)[:, None]; nrm = np.c_[q[:, 1], -q[:, 0]]
    fondo = rel * (1 - np.abs(np.sin(np.pi * np.arange(n * k) / k)) ** .8)
    p = p - nrm * (fondo[:, None] + mete)
    return p if crudo else Polygon(p)


def bisel(z0, z1, mete):
    """Tramo del contorno que se cierra 'mete' mm entre z0 y z1 (canto de la cubierta, a 45° reales)."""
    a, b = listones(crudo=True), listones(mete=mete, crudo=True); n = len(a); i = np.arange(n); j = (i + 1) % n
    V = np.r_[np.c_[a, np.full(n, z0)], np.c_[b, np.full(n, z1)]]
    T = [np.c_[i, j, j + n], np.c_[i, j + n, i + n]]
    for q, d, inv in ((a, 0, True), (b, n, False)):
        t = m3.triangulate([q]); t = np.asarray(t) + d; T.append(t[:, ::-1] if inv else t)
    m = m3.Manifold(m3.Mesh(V.astype(np.float32), np.vstack(T).astype(np.uint32)))
    assert m.volume() > 0, m.status(); return m


def ranura(x, y, w, t): return box(x - w / 2, y - t / 2, x + w / 2, y + t / 2).buffer(-2).buffer(2, quad_segs=8)


def boca(x, y, w, t, c=1.3):
    """Canto a 45° en la entrada de una ranura."""
    return m3.Manifold.batch_hull([prisma(ranura(x, y, w, t), H - c - .01, H - c), prisma(ranura(x, y, w, t).buffer(c + .28, quad_segs=8), H + .29, H + .3)])


def tronco(x, y, w0, w1, t, z0, z1):
    """Prisma en x-z: ancho w1 arriba (z1), w0 abajo (z0); grosor t en y."""
    p = Polygon([(x - w0 / 2, z0), (x + w0 / 2, z0), (x + w1 / 2, z1), (x - w1 / 2, z1)])
    m = m3.Manifold.extrude(cs(p), t)                         # (x, z, y)
    return m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, y - t / 2], [0, 1, 0, 0]], float))


def tirador():
    """Óvalo en el frente, a caballo entre cuerpo y bandeja: entra la yema y tira de la bandeja por dentro."""
    w, h, z = TIR; g = box(EJE - w / 2, z, EJE + w / 2, z + h).buffer(-h / 2 + .05).buffer(h / 2 - .05, quad_segs=24)
    return m3.Manifold.extrude(cs(g), 11).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -4], [0, 1, 0, 0]], float))


def cuerpo():
    ext = listones(); dentro = ext.buffer(-PARED, quad_segs=8); vive = prisma(ext.buffer(-.3), 0, H)
    q = prisma(ext, 0, H - 1.2) + bisel(H - 1.2, H, 1.2) - prisma(dentro, -1, H - CUB)
    p = PI; a0, a1, at, ah = AGIT; tl, tt, th = TAPAF; r = D_ARO / 2; rv = D_VASO / 2 + PI + HOLG
    mas = [tronco(AGIT_X, AGIT_Y, a1 + 2 * p, a0 + 2 * p + 1, at + 2 * p, H - ah, H - 1), prisma(ranura(TAPA_X, TAPA_Y, tl + 2 * p, tt + 2 * p), H - th, H - 1)]
    mas += [cono(c, r + 2.1, r + 2.1, H - 13, H - 7) + cono(c, r + 2.1, r + CONO + 2.1, H - 7, H - 7 + CONO) + cono(c, r + CONO + 2.1, r + CONO + 2.1, H - 3, H - 1) for c in (CAM, EMB)]   # labio de los aros: guía el agua a la bandeja
    for x, y in PIES:                                          # apoyos para los topes, crecen a 45° desde el faldón
        d = 1 if x < EJE else -1; u = np.array([-d, 0.0]) if y < 40 else np.array([-d * .5, .87])
        mas.append(m3.Manifold.batch_hull([cono((x, y), 5.4, 5.4, 0, 2.4, 48), cono((x + u[0] * 11, y + u[1] * 11), 1, 1, 23, 23.5, 24)]))
    q += suma(mas) ^ vive
    menos = [cono(c, r, r, -1, H + 1) + cono(c, r, r + CONO + .4, H - CONO, H + .4) for c in (CAM, EMB)]
    menos += [cono(VASO, rv, rv, 0, H + 1), cono(VASO, rv, rv + 3.0, H - 2.6, H + .4),
              tronco(AGIT_X, AGIT_Y, a1, a0, at, H - ah - .01, H + .01), boca(AGIT_X, AGIT_Y, a0 - 1.4, at), boca(TAPA_X, TAPA_Y, tl, tt),
              prisma(ranura(TAPA_X, TAPA_Y, tl, tt), 0, H + 1), prisma(box(BX[0], -5, BX[1], F / 2), -1, BH + .6), tirador()]
    menos += [cono(c, R_PIE, R_PIE, -1, 1.5, 48) for c in PIES]   # tope de 2 mm: levanta 0,5
    return q - suma(menos)


def bandeja():
    ext = listones(); atras = ext.buffer(-PARED - HOLG)
    t = unary_union([ext.intersection(box(-9, -9, 999, 30)), atras.intersection(box(-9, 29, 999, 999))])
    t = t.intersection(box(BX[0] + HOLG, -9, BX[1] - HOLG, 999))
    t = max(getattr(t, "geoms", [t]), key=lambda g: g.area)
    pies = unary_union([Point(*c).buffer(5.4 + HOLG + .6) for c in PIES] + [box(c[0] - 6.5, c[1], c[0] + 6.5, F) for c in PIES if c[1] > 40])
    t = t.difference(pies).buffer(-3).buffer(3, quad_segs=12)
    return prisma(t, 0, BH) - prisma(t.buffer(-PI, quad_segs=8), 1.68, BH + 1) - tirador()


def vaso():
    r = D_VASO / 2; e = r + PI; z1 = H; z0 = H - ALTO_VASO
    q = cono(VASO, e, e, z0, z1) + cono(VASO, e, e + 2.6, z1 - 2.6, z1)
    q -= cono(VASO, r, r, z0 + 1.6, z1 + 1)
    q -= cono(VASO, r, r + 1.2, z1 - 2.6, z1 - 1.4) + cono(VASO, r + 1.2, r + 1.2, z1 - 1.4, z1 + 1)   # asiento a 45°, paralelo al borde exterior: pared 1,68 en toda la altura
    return q - cono(VASO, 11, 11, z0 - 1, z0 + 3)              # orificio: empuja la pila desde abajo


def tapa():
    r = D_VASO / 2 + .9; z = H - 1.9
    q = cono(VASO, r - .2, r, z, z + .2) + cono(VASO, r, r, z + .2, H) + cono(VASO, 28.7, 28.2, z + .5, H + 6)
    return q - cono(VASO, 26.5, 26.5, H, H + 9)


def piezas(): return {"cuerpo": cuerpo(), "bandeja": bandeja(), "vaso": vaso(), "tapa": tapa()}


def atrezo():
    """AeroPress y accesorios aproximados (medidas publicadas), en el orden de reposo normal."""
    (x, y), e = CAM, EMB
    hx = lambda r, h: m3.Manifold.cylinder(h, r, r, 6)
    cam = suma([hx(53.6, 3.2).translate((x, y, H + .05)), cono(CAM, 34.5, 34.5, H - 15, H + 1), cono(CAM, 34.5, 33.5, H + 1, H + 106), cono(CAM, 36.5, 36.5, H + 101, H + 106)]) - cono(CAM, 31, 31, H - 20, H + 120)
    ze = H - 1.9
    emb = suma([cono(e, 41.6, 41.6, ze, ze + 3.5), cono(e, 29, 29, ze, ze + 118)]) - cono(e, 26.5, 26.5, ze - 1, ze + 112)
    sello = cono(e, 29.5, 30.8, ze + 118, ze + 124) + cono(e, 30.8, 24, ze + 124, ze + 134)
    def disco(d, g):
        t = m3.Manifold.cylinder(g, d / 2, d / 2, 120) - m3.Manifold.cylinder(g, d / 2 - 3.5, d / 2 - 3.5, 120).translate((0, 0, 2.5))
        hoy = [m3.Manifold.cylinder(5, 1.6, 1.6, 16).translate((q * np.cos(k * 2 * np.pi / n), q * np.sin(k * 2 * np.pi / n), -1)) for q, n in ((8, 6), (16, 12), (24, 18)) for k in range(n)]
        return (t - suma(hoy)).rotate((90, 0, 0)).translate((TAPA_X, TAPA_Y + g / 2, H + np.sqrt((d / 2)**2 - (TAPAF[0] / 2)**2) + .1))
    zf = H - AGIT[3] + 16                                      # agitador: pala de 30, se asienta en la V
    ag = m3.Manifold.cube((30, 5, 112)).translate((AGIT_X - 15, AGIT_Y - 2.5, zf)) + m3.Manifold.cube((79, 5, 14)).translate((AGIT_X - 39.5, AGIT_Y - 2.5, zf + 108))
    cu = m3.Manifold.cylinder(43, 20, 22.5, 120) - m3.Manifold.cylinder(43, 18.4, 20.9, 120).translate((0, 0, 1.8))
    mg = prisma(box(20, -7, 72, 7).buffer(-4).buffer(4), 0, 2.4) - prisma(Point(64, 0).buffer(3), -1, 4)
    cu += mg.rotate((0, -12, 0)).translate((1.5, 0, 35)) - m3.Manifold.cylinder(60, 20, 20, 60)
    cu = cu.rotate((0, 0, -90)).translate((*VASO, H + .1))
    fi = cono(VASO, 32.5, 32.5, H - ALTO_VASO + 1.7, H - 2.2)
    return {"camara": cam, "embolo": emb, "sello": sello, "portafiltro": disco(75, 18), "agitador": ag, "cuchara": cu, "filtros": fi}


def auditoria(ps, at):
    """Cada caso de uso como sólido real contra el producto: qué entra, qué no y cuánto espacio queda para la mano."""
    todo = suma(list(ps.values())); ok = lambda m: (m ^ todo).volume() < .05
    def fila(n, v, extra=""): print(f"  {'SÍ' if v else 'NO':3} {n}{'  · ' + extra if extra else ''}")
    hx = lambda c, a: m3.Manifold.cylinder(4, 53.6, 53.6, 6).rotate((0, 0, a)).translate((*c, H + .05))
    fuera = lambda ms, c: cono(c, ms[0], ms[0], H - ms[1], H)
    fila("cámara sola, hexágono girado en cualquier posición", all(ok(hx(CAM, a)) for a in range(0, 60, 5)) and ok(fuera((35, 15), CAM)))
    fila("AeroPress armada, émbolo pasado hasta abajo", ok(fuera((35, 40), CAM)), "baja hasta 40 mm; libre hasta %.0f" % (H - 2.0))
    for n, d, g in (("tapa normal 75 x 18", 75, 18), ("tapa Flow Control 76,2 x 25,4", 76.2, 25.4), ("Prismo 70 x 25", 70, 25)):
        fila(f"{n}: puesta en la cámara", ok(fuera((d / 2, 12 + g), CAM)), f"juego {D_ARO - d:.1f} mm")
        fila(f"{n}: de pie en la ranura", ok(m3.Manifold.cylinder(g, d / 2, d / 2, 160).rotate((90, 0, 0)).translate((TAPA_X, TAPA_Y + g / 2, H + np.sqrt((d / 2)**2 - 900) + .1))))
    fila("émbolo de pie, borde Ø83,3", ok(at["embolo"] + at["sello"]))
    for L, a in ((78, 30), (80, 30), (80, 45)): z = H - AGIT[3] + (a - 14) / 46 * 43 + .8; fila(f"agitador, pala de {a}", ok(m3.Manifold.cube((a, 5, 90)).translate((AGIT_X - a / 2, AGIT_Y - 2.5, z))), f"mete {H - z:.0f} mm")
    util = ALTO_VASO - 1.6 - 1.9; fila("filtros Ø65 bajo la tapa", ok(at["filtros"]), f"{util:.1f} mm de pila; la caja de 350 mide 43 por fuera")
    d2 = lambda a, b: float(np.hypot(a[0] - b[0], a[1] - b[1]))
    print("  espacio para la mano: cámara-émbolo %.0f mm · cuchara-cámara %.0f · cuchara-émbolo %.0f · tapa-cámara %.0f · tirador %.1f de alto" % (
        d2(CAM, EMB) - 36.5 - 30.8, d2(VASO, CAM) - 22.5 - 36.5, d2(VASO, EMB) - 22.5 - 30.8, TAPA_Y - 12.7 - CAM[1] - 36.5, TIR[1]))
    V = [malla(m) for m in ps.values()]; c = sum(t.center_mass * t.volume for t in V) / sum(t.volume for t in V); m = sum(t.volume for t in V) * 1.18e-3
    px, py = zip(*PIES)
    for n, cargas in (("armada a la izquierda", [(170, *CAM)]), ("todo puesto", [(95, *CAM), (80, *EMB), (45, *VASO)])):
        M = m + sum(q[0] for q in cargas); g = (m * c[:2] + sum(q[0] * np.array(q[1:]) for q in cargas)) / M
        k = min(g[1] - min(py), max(py) - g[1], g[0] - 15, W - 15 - g[0]); print(f"  vuelco, {n}: aguanta {M * 9.81e-3 * k / 150:.1f} N a 150 mm de alto (antes desliza a ~{.3 * M * 9.81e-3:.1f} N)")


def impresion(ps):
    """Orientación de impresión: el cuerpo boca abajo, lo demás tal cual."""
    out = {}
    for n, m in ps.items():                                    # la bandeja girada 90° para caber junto al vaso
        t = malla(m.rotate((180, 0, 0)) if n == "cuerpo" else m.rotate((0, 0, 90)) if n == "bandeja" else m); b = t.bounds
        t.apply_translation((-(b[0][0] + b[1][0]) / 2, -(b[0][1] + b[1][1]) / 2, -b[0][2])); out[n] = t
    return out


def comprobar(ps, at):
    ns = list(ps); peor = 0
    for i, a in enumerate(ns):
        for b in ns[i + 1:]: v = (ps[a] ^ ps[b]).volume(); peor = max(peor, v); v > .01 and print("  CHOQUE", a, b, round(v, 2))
    for k, m in at.items():
        for n in ns: v = (m ^ ps[n]).volume(); peor = max(peor, v); v > .01 and print("  CHOQUE", k, n, round(v, 2))
    ks = list(at)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]: v = (at[a] ^ at[b]).volume(); v > .01 and print("  CHOQUE", a, b, round(v, 2))
    for d in range(0, 151, 6):                                 # la bandeja sale recta por delante
        v = (ps["bandeja"].translate((0, -d, 0)) ^ ps["cuerpo"]).volume(); peor = max(peor, v); assert v < .01, (d, v)
    print(f"choque máximo {peor:.2f} mm³; la bandeja sale libre")


if __name__ == "__main__":
    ps = piezas(); at = atrezo(); comprobar(ps, at); auditoria(ps, at); d = Path(__file__).parent / "stl"
    im = impresion(ps)                                         # plantilla: solo 1,12 mm de la cubierta, para probar el ajuste
    c = m3.Manifold(m3.Mesh(im["cuerpo"].vertices.astype(np.float32), im["cuerpo"].faces.astype(np.uint32)))
    im["plantilla"] = malla(c.trim_by_plane((0, 0, 1), .9).trim_by_plane((0, 0, -1), -2.02)); im["plantilla"].apply_translation((0, 0, -im["plantilla"].bounds[0][2]))
    for n, t in im.items():
        t.export(d / f"anden_{n}.stl"); print(f"{n:8} {t.extents.round(1)} {t.volume/1000:.1f} cm³ estanca={t.is_watertight}")
