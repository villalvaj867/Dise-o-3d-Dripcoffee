"""Puente de dripper: sostiene cualquier dripper sobre la taza, encima de la báscula. Tres formas, una pieza cada una, sin soportes.

  cinta    lámina que sube, cruza y baja; se imprime tumbada sobre su canto trasero (capas a lo largo de la lámina)
  boveda   cáscara de cuatro patas con arcos; se imprime boca abajo
  biombo   pared acanalada en U con el frente abierto; se imprime boca abajo

Ejes en uso: X ancho, Y fondo (frente = −Y), Z arriba, pies en z 0. Uso: python3 puente.py [cinta|boveda|biombo ...]
→ stl/<forma>.stl (orientación de impresión), stl/uso/<forma>.stl y el atrezo (dripper, taza y báscula de medidas supuestas).
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.geometry.polygon import orient
D = Path(__file__).parent; RED = JoinType.Round
A, LIBRE, RH = 120.0, 105.0, 32.5          # ancho entre pies, hueco libre bajo la placa, radio del hueco (Origami S/M: Ø65)
G4, G6, G8 = 1.65, 2.47, 3.28              # grosores de 4, 6 y 8 trazos de pared exactos: sin huecos que rellenar
TAZA = (41.0, 95.0)                        # radio y alto de la taza que debe entrar de frente
CRUDO = "--crudo" in sys.argv              # sin redondear cantos: segundos en vez de minutos
PASO, AS, PS = 7.2, 4.2, 1.1               # pliegues: paso, ancho, profundidad (V abierta: 28° de voladizo como mucho)
FIN = 18.0                                 # los pliegues se afinan hasta desaparecer en los últimos 18 mm


# ---------- utilidades ----------
def une(l): return Manifold.batch_boolean(list(l), OpType.Add)
def cil(r, z0, z1, r2=None, n=128): return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate([0, 0, z0])
def caja(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def sh(g): g = orient(g); return CrossSection([np.asarray(r.coords)[:-1] for r in [g.exterior, *g.interiors]])
def cs(p): return sh(Polygon(p))
def redondo(c, r): return c.offset(-r, RED, 2.0, 64).offset(2 * r, RED, 2.0, 64).offset(-r, RED, 2.0, 64)
def rrect(a, b, r, n=96): return CrossSection.square([a - 2 * r, b - 2 * r], True).offset(r, RED, 2.0, n)
def arco(cx, cy, r, a0, a1, n=24): t = np.radians(np.linspace(a0, a1, n)); return np.c_[cx + r * np.cos(t), cy + r * np.sin(t)]
def en_x(c, x0, x1): return c.extrude(x1 - x0).rotate([90, 0, 90]).translate([x0, 0, 0])       # contorno (y, z) → sólido a lo largo de X
def en_y(c, y0, y1): return c.extrude(y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])        # contorno (x, z) → sólido a lo largo de Y
def tri(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
def cantos(m, r, abajo):
    """Apertura con una gota (redonda, con punta a 45° hacia la cama): cantos suaves sin voladizo. `abajo` = dirección de la cama en uso."""
    if CRUDO: return m
    a = np.asarray(abajo, float); e = Manifold.sphere(r, 12); m = m.simplify(.02)
    p = a * r * 2 ** .5; gota = Manifold.hull_points(np.r_[np.asarray(e.to_mesh().vert_properties)[:, :3], [p]])
    return m.minkowski_difference(gota.scale([-1, -1, -1])).minkowski_sum(gota)               # el hueco de la resta va reflejado
def surcos(curvas, mapa, w=AS, p0=PS, T=None):
    """Surcos en V sobre una superficie: cada curva es una lista de (u, v) y mapa(u, v) → (punto, normal exterior).
    Con T(u) = grosor da la nervadura gemela de la cara interior: la lámina se pliega en vez de adelgazar y la pared mide siempre lo mismo."""
    e = .4; k = p0 / (w / 2); g = T or (lambda u: 0.0)
    o = []; t = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    for c in curvas:
        K = []; l = np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(c), axis=0).T))]; f = np.clip(np.minimum(l, l[-1] - l) / FIN, 0, 1); f = f * f * (3 - 2 * f)
        for (u, v), p in zip(c, p0 * np.maximum(f, .02)):
            tu = g(u); pp = p + tu * ((1 + k * k) ** .5 - 1) * p / p0; q = (pp + e) / k                 # flancos paralelos: grosor normal constante
            P, n = mapa(u, v); n = n / np.linalg.norm(n); a = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < .9 else np.array([1.0, 0, 0])
            a = a - n * (a @ n); a /= np.linalg.norm(a); b = np.cross(n, a); P = P - n * tu
            K.append(np.r_[[P - n * pp], [P + n * e + q * (np.cos(s) * a + np.sin(s) * b) for s in t]])
        o += [Manifold.hull_points(np.r_[x, y]) for x, y in zip(K, K[1:])]
    return une(o)
def paralelas(linea, ds, caja_, n=1.5):
    """Curvas paralelas a una línea a las distancias ds, remuestreadas y recortadas a caja_ (polígono)."""
    o = []
    for d in ds:
        g = linea.offset_curve(d, quad_segs=32, join_style="round").intersection(caja_)
        for h in getattr(g, "geoms", [g]):
            if h.length > 6: o.append([h.interpolate(s).coords[0] for s in np.linspace(0, h.length, max(3, int(h.length / n)))])
    return o
def asiento(z1, yc=0.0, b=1.8):
    """Hueco Ø65 con la boca a 45°: los conos de 60° y 80° apoyan en la arista baja."""
    return (cil(RH, -1, z1 + 1) + cil(RH, z1 - b, z1 + .5, RH + b + .5)).translate([0, yc, 0])


# ---------- A · cinta ----------
op = lambda k, d: float(next((a[len(k) + 1:] for a in sys.argv if a.startswith(k + "=")), d))
def cinta():
    T, TS = op("T", G6), op("TS", G8)                   # grosor de las patas y de la placa (pasa de uno a otro en lo alto de la pata)
    F, R, B, yb = 92.0, 27.0, op("B", 30), 46.0         # fondo, radio de esquina, ancho de la espalda de la pata, canto trasero
    gr = lambda u: T + (TS - T) * (lambda k: k * k * (3 - 2 * k))(np.clip((u - 48) / 30, 0, 1))
    H = LIBRE + TS; yc = yb - 50.0                       # alto total, centro del hueco (50 mm por delante del canto trasero)
    h, rp = T / 2, 7.0; x = A / 2 - h; zt = H - h
    eje = np.r_[[(x - 13, h)], arco(x - rp, h + rp, rp, -90, 0, 12), arco(x - R + h, zt - R + h, R - h, 0, 90, 40)]
    eje = np.r_[eje, (eje * [-1, 1])[::-1]]
    rf = rp + h                                          # radio exterior del pie
    Lp = zt - R + h; La = np.pi / 2 * R                  # u = alto hasta el arranque de la esquina; luego longitud de arco; luego hacia el centro
    def mapa(u, v, s=1):
        if u <= rf: q = (rf - u) / rf; nn = np.array([s * np.cos(q), 0, -np.sin(q)]); return np.array([s * (A / 2 - rf), v, rf]) + rf * nn, nn
        if u <= Lp: return np.array([s * A / 2, v, u]), np.array([s, 0, 0.0])
        if u <= Lp + La: q = (u - Lp) / R; nn = np.array([s * np.cos(q), 0, np.sin(q)]); return np.array([s * (A / 2 - R), v, H - R]) + R * nn, nn
        return np.array([s * (A / 2 - R - (u - Lp - La)), v, H]), np.array([0, 0, 1.0])
    banda = LineString(eje).buffer(h, quad_segs=24)
    U = np.linspace(40, Lp + La + A / 2 - R, 90); pn = [mapa(u, 0) for u in U]                 # refuerzo por dentro: de T a TS
    lado = Polygon([*[(p - n * (T - .3))[[0, 2]] for p, n in pn], *[(p - n * gr(u))[[0, 2]] for u, (p, n) in zip(U, pn)][::-1]]).buffer(.01)
    banda = banda.union(lado).union(Polygon([(-x_, z_) for x_, z_ in lado.exterior.coords]))
    m = en_y(sh(banda), yb - F, yb)
    marco = Polygon(eje).buffer(h) - Polygon(eje).buffer(h - 11.5, quad_segs=24)                # nervio trasero: rigidez lateral
    marco = marco - Polygon([(-48.5, -5), (48.5, -5), (48.5, 60), (-48.5, 60)])
    m += en_y(sh(max(getattr(marco, "geoms", [marco]), key=lambda g: g.area)), yb - 3.0, yb) if marco.geom_type == "Polygon" else \
        une(en_y(sh(g), yb - 3.0, yb) for g in marco.geoms)
    # costados: arco tumbado, abierto al frente
    a, b0, zc, n = F - B, 37.0, 48.5, 2.5; t = np.linspace(-np.pi / 2, np.pi / 2, 81); y0 = yb - F
    c, s = np.cos(t), np.sin(t); arc = np.c_[y0 + a * np.abs(c) ** (2 / n), zc + b0 * np.sign(s) * np.abs(s) ** (2 / n)]
    ra, rb = 10.0, 6.0; mid = arc[arc[:, 0] > y0 + ra + .5]                                     # radios de las puntas de la placa y del pie
    corte = cs(np.r_[[(y0 - 30, zc - b0 - rb)], arco(y0 + rb, zc - b0 - rb, rb, 180, 90, 14), mid, arco(y0 + ra, zc + b0 + ra, ra, 270, 180, 20), [(y0 - 30, zc + b0 + ra)]])
    m -= en_x(corte, 30, 90) + en_x(corte, -90, -30)
    # hueco en C: 270° de apoyo y salida de 46 mm al frente (lo que sube en la impresión nunca pasa de 45°)
    w = RH * 2 ** .5 / 2
    c2 = CrossSection.circle(RH, 160).translate([0, yc]) + CrossSection.square([2 * w, 80]).translate([-w, yc - RH * .7071 - 80])
    placa = CrossSection.square([A + 20, F]).translate([-A / 2 - 10, y0])
    fuera = redondo(placa - c2, 4.0) ^ placa; fuera = placa - fuera - CrossSection.square([30, 200], True).translate([A / 2 + 5, 0]) - CrossSection.square([30, 200], True).translate([-A / 2 - 5, 0])
    m -= fuera.extrude(60).translate([0, 0, H - 30])
    m -= cil(RH, H - 1.8, H + .5, RH + 2.3).translate([0, yc, 0]) ^ caja(-90, 90, yc - RH * .72, 90, 0, 200)
    m = cantos(m, .8, [0, 1, 0])
    # surcos «Corriente»: el arco del costado se repite hacia fuera y cruza la placa de delante a atrás
    L = LineString(np.c_[arc[:, 1], arc[:, 0]][::1]); L = LineString([(zc - b0, y0 - 20), *L.coords, (zc + b0, y0 - 20)])
    umax = Lp + La + A / 2 - R - RH - 6
    ZONA = Polygon([(rf + .5, y0 + 2), (umax, y0 + 2), (umax, yb + 25), (rf + .5, yb + 25)])
    cv = paralelas(L, [-(PASO * (k + .75)) for k in range(7)], ZONA)
    if not cv or max(u for c_ in cv for u, _ in c_) < zc + b0: cv = paralelas(L, [PASO * (k + .75) for k in range(7)], ZONA)
    izq = lambda u, v: mapa(u, v, -1)
    dentro = caja(-90, 90, y0 + .6, yb - .6, 0, 200) - en_x(corte, -90, 90) - cil(RH + 2, 0, 200).translate([0, yc, 0]) - caja(-w - 2, w + 2, y0 - 1, yc, 0, 200)
    m = m + ((surcos(cv, mapa, T=gr) + surcos(cv, izq, T=gr)) ^ dentro) - surcos(cv, mapa) - surcos(cv, izq)
    return m, H, yc, lambda q: q.rotate([-90, 0, 0])      # de espaldas a la cama


# ---------- B · bóveda ----------
def boveda():
    T, TP, R, xa = G6, 3.2, 34.0, 44.0; H = LIBRE + TP
    c = rrect(A, A, R); cin = c.offset(-T, RED, 2.0, 96)
    m = (c - cin).extrude(H - TP + .5) + Manifold.batch_hull([c.extrude(.01).translate([0, 0, H - 2.4]), c.offset(-2.0, RED, 2.0, 96).extrude(.01).translate([0, 0, H - .01])]) + c.extrude(TP - 2.4 + .01).translate([0, 0, H - TP])
    t = np.linspace(0, np.pi, 91); n = 2.35; zb = 94.0
    arc = np.c_[xa * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / n), zb * np.sin(t) ** (2 / n)]
    hueco = cs(np.r_[arc, [(-xa, -5), (xa, -5)]][::1])
    m -= en_x(hueco, -90, 90) + en_y(hueco, 0, 90)
    frente = rrect(2 * xa, 2 * LIBRE, 20); m -= en_y(frente, -90, 0)
    m -= asiento(H)
    m = cantos(m, .8, [0, 0, 1])
    return m, H, 0.0, lambda q: q.rotate([180, 0, 0])


# ---------- C · biombo ----------
def biombo(T=G4, n=17, amp=1.7):
    TP = 3.0; H = LIBRE + TP; yf, r = -46.0, A / 2        # el frente de los costados
    def U(r_, e=0.0): return np.r_[[(r_, yf - e)], arco(0, 0, r_, 0, 180, 120), [(-r_, yf - e)]]
    base = LineString(U(r - amp - T / 2 - 1.4)); s = np.linspace(0, base.length, 24 * n + 1); P = np.array([base.interpolate(v).coords[0] for v in s])
    d = np.gradient(P, axis=0); nn = np.c_[d[:, 1], -d[:, 0]] / np.hypot(*d.T)[:, None]
    onda = LineString(P + nn * (-amp * np.cos(2 * np.pi * n * s / base.length))[:, None])
    pared = sh(onda.buffer(T / 2, quad_segs=8)) + une2([CrossSection.circle(2.3, 48).translate(list(q)) for q in (onda.coords[0], onda.coords[-1])])
    c = redondo(sh(Polygon(U(r, 5.0)).buffer(0)), 5.0)
    m = pared.simplify(.01).extrude(H - 1) + Manifold.batch_hull([c.extrude(.01).translate([0, 0, H - 2.2]), c.offset(-2.0, RED, 2.0, 96).extrude(.01).translate([0, 0, H - .01])]) + c.extrude(.81).translate([0, 0, H - TP])
    m -= asiento(H)
    return m, H, 0.0, lambda q: q.rotate([180, 0, 0])
def une2(l): return CrossSection.batch_boolean(list(l), OpType.Add)


# ---------- atrezo ----------
def atrezo(H, yc):
    g = Manifold.revolve(cs([(0, 0), (49, 0), (49, 3.5), (31, 5), (28, 9), (60, 80), (60, 84), (57.5, 84), (9, 3), (9, -5), (0, -5)]), 160)
    lab = cil(26, -5, 0) - cil(23.5, -6, 0); hueco = Manifold.revolve(cs([(0, -6), (9, -6), (9, 3), (57.6, 84.2), (0, 84.2)]), 160)
    q = np.linspace(0, 1, 40)[:, None]; p = [np.array(v, float) for v in ((40, 30), (100, 46), (96, 80), (58, 73))]
    asa = en_y(sh(LineString((1 - q) ** 3 * p[0] + 3 * q * (1 - q) ** 2 * p[1] + 3 * q * q * (1 - q) * p[2] + q ** 3 * p[3]).buffer(4)), -4.5, 4.5)
    dr = ((g + lab + asa) - hueco).rotate([0, 0, 0]).translate([0, yc, H])
    rt, ht = TAZA; tz = Manifold.revolve(cs([(0, 0), (30, 0), (rt - 2, 9), (rt, 20), (rt, ht - 1), (rt - 1, ht), (rt - 3, ht), (rt - 4, ht - 1), (rt - 4, 20), (rt - 12, 6), (0, 6)]), 160)
    e = np.r_[[(rt - 2, 74)], arco(rt + 6, 50, 22, 70, -70, 20), [(rt - 2, 26)]]
    tz += en_y(sh(LineString(e).buffer(4.2)), -5, 5).rotate([0, 0, -62])
    b = rrect(132, 156, 14); bas = Manifold.batch_hull([b.extrude(18).translate([0, 0, -21]), b.offset(-1.5, RED).extrude(21).translate([0, 0, -21])]).translate([0, -6, 0])
    return {"dripper": dr, "taza": tz.translate([0, yc, .2]), "bascula": bas}


def revisa(n, m, H, yc):
    """Comprobaciones de uso: taza que entra de frente, conos en el hueco, apoyo y margen de vuelco con 1 kg arriba."""
    rt, ht = TAZA; paso = (cil(rt, .1, ht) + caja(-rt, rt, -200, 0, .1, ht)).translate([0, yc, 0]); ch = (m ^ paso).volume()
    h = MultiPoint(np.concatenate(m.slice(.3).to_polygons())).convex_hull
    marg = h.exterior.distance(Point(0, yc)); apoyo = (m ^ caja(-90, 90, -90, 90, H - .3, H + 1)).volume() / .3
    b = m.bounding_box(); print(f"{n}: {b[3]-b[0]:.1f} × {b[4]-b[1]:.1f} × {b[5]-b[2]:.1f} mm · {m.volume()/1000:.1f} cm³ ({m.volume()/1000*1.27:.0f} g macizo) · choque taza {ch:.1f} mm³ · "
          f"margen al borde de apoyo {marg:.0f} mm (vuelca con {9.81*marg/150:.1f} N a 150 mm, 1 kg) · cara de apoyo {apoyo:.0f} mm² · cuerpos {len(m.decompose())}")


if __name__ == "__main__":
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    for n in [a for a in sys.argv[1:] if a in ("cinta", "boveda", "biombo")] or ["cinta", "boveda", "biombo"]:
        m, H, yc, gira = globals()[n](); revisa(n, m, H, yc); tri(m).export(D / f"stl/uso/{n}.stl")
        q = gira(m); b = q.bounding_box(); tri(q.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])).export(D / f"stl/{n}.stl")
        for k, v in atrezo(H, yc).items(): tri(v).export(D / f"stl/uso/{n}_{k}.stl")
