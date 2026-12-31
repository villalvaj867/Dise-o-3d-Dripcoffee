"""Andén: estación de mesa para AeroPress (Original y Clear) y sus accesorios. Producto Dripcoffee, compatible, no oficial.

4 piezas sin tornillos ni pegamento:
  cuerpo   cubierta + faldón de listones. Se imprime BOCA ABAJO: la cubierta vista sale con la textura de la cama.
  bandeja  recoge el agua de la AeroPress, la tapa y el agitador; sale por delante y su frente continúa los listones.
  vaso     filtros de papel, avellanado al ras de la cubierta; se levanta para rellenar.
  tapa     cubre los filtros y lleva el aro donde descansa la cuchara.

Medidas publicadas (sin calibrar con piezas reales):
  AeroPress: entra en bocas desde 70 mm; hexágono 107 mm entre vértices; émbolo 134 de alto (help.aeropress.com)
  tapa portafiltro ~75 x 15-18; cuchara Ø45 x 43; filtro Ø64; agitador: mango 78-80, largo 116-165, grosor 5 (tiendas)
Donde las fuentes no coinciden, el apoyo se ajusta solo (guía en V, ranura más corta que el diámetro).
Ejes de uso: x = ancho, y = fondo (0 = frente), z = arriba.   python3 anden.py
"""
from pathlib import Path
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import Polygon, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

W, F, H = 202.0, 124.0, 58.0       # ancho, fondo, alto
R_DER = 18.0                       # esquinas derechas; el lado izquierdo es un semicírculo concéntrico con la AeroPress
CUB, PARED = 3.0, 1.68             # cubierta; paredes = 4 pasadas de 0,42
PASO, REL = 7.0, 0.9               # listones: paso y relieve
AERO = (F / 2, F / 2); D_AERO = 76.0       # aro: pasa lo que va bajo el hexágono (≤70), apoya el hexágono (≥92 entre caras)
XD = 158.0                         # eje de la columna derecha
VASO = (XD, 41.0); D_VASO, ALTO_VASO = 68.0, 40.0
AGIT_Y, AGIT = 88.6, (60.0, 14.0, 8.0, 43.0)     # guía en V: ancho arriba, ancho abajo, grosor, profundidad
TAPA_Y, TAPAF = 104.85, (60.0, 20.5, 18.0)        # ranura de la tapa portafiltro: largo (< Ø), grosor, profundidad
BX = (20.0, 187.0); BH = 12.6      # bandeja: tramo en x y alto
HOLG = 0.5
PIES = [(12.5, 44), (12.5, 80), (193.0, 28), (193.0, 98)]


def cs(p):
    g = [p] if p.geom_type == "Polygon" else [q for q in p.geoms if q.geom_type == "Polygon"]
    return m3.CrossSection([np.array(r.coords)[:-1] for q in map(orient, g) for r in (q.exterior, *q.interiors)])


def prisma(p, z0, z1): return m3.Manifold.extrude(cs(p), z1 - z0).translate((0, 0, z0))


def cono(c, r0, r1, z0, z1, q=160): return m3.Manifold.cylinder(z1 - z0, r0, r1, q).translate((*c, z0))


def suma(ms): return m3.Manifold.batch_boolean(ms, m3.OpType.Add)


def malla(m):
    me = m.to_mesh()
    return trimesh.Trimesh(np.array(me.vert_properties)[:, :3], np.array(me.tri_verts), process=False)


def base():
    izq = Point(*AERO).buffer(F / 2, quad_segs=64)
    der = box(F / 2, 0, W, F)
    der = der.intersection(unary_union([box(F / 2, 0, W - R_DER, F), box(F / 2, 0, W, F).buffer(-R_DER).buffer(R_DER, quad_segs=32)]))
    return unary_union([izq, der]).simplify(0.005)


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


def ranura(x, y, w, t): return box(x - w / 2, y - t / 2, x + w / 2, y + t / 2).buffer(-min(t, w) * .2).buffer(min(t, w) * .2, quad_segs=8)


def tronco(y, w0, w1, t, z0, z1):
    """Prisma en x-z: ancho w1 arriba (z1), w0 abajo (z0); grosor t en y."""
    p = Polygon([(XD - w0 / 2, z0), (XD + w0 / 2, z0), (XD + w1 / 2, z1), (XD - w1 / 2, z1)])
    m = m3.Manifold.extrude(cs(p), t)                         # (x, z, y)
    return m.transform(np.array([[1, 0, 0, 0], [0, 0, 1, y - t / 2], [0, 1, 0, 0]], float))


def cuerpo():
    ext = listones(); dentro = ext.buffer(-PARED, quad_segs=8)
    q = prisma(ext, 0, H - .8) + bisel(H - .8, H, .8) - prisma(dentro, -1, H - CUB)
    p = PARED
    a0, a1, at, ah = AGIT; tl, tt, th = TAPAF
    mas = [tronco(AGIT_Y, a1 + 2 * p, a0 + 2 * p + 1, at + 2 * p, H - ah, H - 1), prisma(ranura(XD, TAPA_Y, tl + 2 * p, tt + 2 * p).union(box(XD - 25, AGIT_Y, XD + 25, TAPA_Y)), H - th, H - 1)]   # pared común con la guía: sin rendijas
    for x, y in PIES:                                          # apoyos para topes de silicona Ø10, crecen a 45° desde el faldón
        d = 1 if x < W / 2 else -1
        col = m3.Manifold.batch_hull([cono((x, y), 6.4, 6.4, 0, 2.4, 48), cono((x - d * 11, y), 1, 1, 23, 23.5, 24)])
        mas.append(col ^ prisma(ext.buffer(-.3), 0, H))
    q += suma(mas) ^ prisma(ext.buffer(-.3), 0, H)
    r = D_AERO / 2
    menos = [cono(AERO, r, r, H - 9, H + 1), cono(AERO, r, r + 2.2, H - 1.8, H + .4),
             cono(VASO, D_VASO / 2 + PARED + HOLG, D_VASO / 2 + PARED + HOLG, H - 9, H + 1),
             cono(VASO, D_VASO / 2 + PARED + HOLG, D_VASO / 2 + PARED + HOLG + 3.0, H - 2.6, H + .4),
             tronco(AGIT_Y, a1, a0, at, H - ah - .01, H + .01), prisma(ranura(XD, TAPA_Y, tl, tt), 0, H + 1),
             prisma(box(BX[0], -5, BX[1], F / 2 + 1), -1, BH + .6)]
    n = 6; w = PASO * n * .5                                   # paso para el dedo: engancha el borde de la bandeja
    ux = F / 2 + PASO * 6.5; g = box(ux - w, -9, ux + w, BH + 7.5).buffer(-5).buffer(5, quad_segs=16)
    menos.append(m3.Manifold.extrude(cs(g), 9).transform(np.array([[1, 0, 0, 0], [0, 0, 1, -4], [0, 1, 0, 0]], float)))
    menos += [cono(c, 5.3, 5.3, -1, .8, 48) for c in PIES]
    return q - suma(menos)


def bandeja():
    ext = listones(); atras = ext.buffer(-PARED - HOLG)
    t = unary_union([ext.intersection(box(-9, -9, 999, F / 2)), atras.intersection(box(-9, F / 2 - 1, 999, 999))])
    t = t.intersection(box(BX[0] + HOLG, -9, BX[1] - HOLG, 999))
    t = max(getattr(t, "geoms", [t]), key=lambda g: g.area)
    return prisma(t, 0, BH) - prisma(t.buffer(-PARED, quad_segs=8), 1.6, BH + 1)


def vaso():
    r = D_VASO / 2; e = r + PARED; z1 = H; z0 = H - ALTO_VASO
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
    """AeroPress y accesorios aproximados, solo para vistas y para comprobar holguras."""
    x, y = AERO
    hexa = m3.Manifold.cylinder(4, 53.6, 53.6, 6).translate((x, y, H + .1))
    a = suma([hexa, cono(AERO, 36.5, 36.5, H + 93, H + 97), cono(AERO, 34.5, 34.5, H - 24, H + 1), cono(AERO, 34.5, 34, H + 1, H + 97), cono(AERO, 30, 30, H + 90, H + 106),
              cono(AERO, 41.6, 41.6, H + 106, H + 110)])
    tf = m3.Manifold.cylinder(18, 37.5, 37.5, 120) - m3.Manifold.cylinder(18, 34, 34, 120).translate((0, 0, 2.5))
    hoy = [m3.Manifold.cylinder(5, 1.6, 1.6, 16).translate((r * np.cos(k * 2 * np.pi / n), r * np.sin(k * 2 * np.pi / n), -1)) for r, n in ((8, 6), (16, 12), (24, 18)) for k in range(n)]
    tf = (tf - suma(hoy)).rotate((90, 0, 0)).translate((XD, TAPA_Y + 9, H + np.sqrt(37.5**2 - (TAPAF[0] / 2)**2) + .8))
    zf = H - AGIT[3]; za = zf + 16                             # agitador: pala de 30, se asienta en la V
    ag = (m3.Manifold.cube((30, 5, 112)).translate((XD - 15, AGIT_Y - 2.5, za)) + m3.Manifold.cube((79, 5, 14)).translate((XD - 39.5, AGIT_Y - 2.5, za + 108)))
    cz = H + .1
    cu = m3.Manifold.cylinder(43, 20, 22.5, 120) - m3.Manifold.cylinder(43, 18.4, 20.9, 120).translate((0, 0, 1.8))
    mg = prisma(box(20, -7, 62, 7).buffer(-4).buffer(4), 0, 2.4) - prisma(Point(54, 0).buffer(3), -1, 4)
    cu += mg.rotate((0, -12, 0)).translate((1.5, 0, 35)) - m3.Manifold.cylinder(60, 20, 20, 60)
    cu = cu.rotate((0, 0, -50)).translate((*VASO, cz))
    fi = cono(VASO, 32, 32, H - ALTO_VASO + 1.7, H - ALTO_VASO + 32)
    return {"aeropress": a, "portafiltro": tf, "agitador": ag, "cuchara": cu, "filtros": fi}


def impresion(ps):
    """Orientación de impresión: el cuerpo boca abajo, lo demás tal cual."""
    out = {}
    for n, m in ps.items():
        t = malla(m.rotate((180, 0, 0)) if n == "cuerpo" else m); b = t.bounds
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
    for d in range(0, 126, 5):                                 # la bandeja sale recta por delante
        v = (ps["bandeja"].translate((0, -d, 0)) ^ ps["cuerpo"]).volume(); peor = max(peor, v); assert v < .01, (d, v)
    print(f"choque máximo {peor:.2f} mm³; la bandeja sale libre")


if __name__ == "__main__":
    ps = piezas(); comprobar(ps, atrezo()); d = Path(__file__).parent / "stl"
    im = impresion(ps)                                         # plantilla: solo 1,12 mm de la cubierta, para probar el ajuste
    c = m3.Manifold(m3.Mesh(im["cuerpo"].vertices.astype(np.float32), im["cuerpo"].faces.astype(np.uint32)))
    im["plantilla"] = malla(c.trim_by_plane((0, 0, 1), .9).trim_by_plane((0, 0, -1), -2.02)); im["plantilla"].apply_translation((0, 0, -im["plantilla"].bounds[0][2]))
    for n, t in im.items():
        t.export(d / f"anden_{n}.stl"); print(f"{n:8} {t.extents.round(1)} {t.volume/1000:.1f} cm³ estanca={t.is_watertight}")
