"""Ceiba · árbol giratorio para llaveros. Seis ramas planas iguales; cada una es un haz de líneas que se separan y terminan en un gancho.
Marco: z = 0 en la cara superior de la base, r = distancia al eje. Uso: python3 ceiba.py → stl/ (orientación de impresión)"""
import hashlib, sys
from functools import lru_cache
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
import manifold3d as m3d
from manifold3d import Manifold, CrossSection
D = Path(__file__).resolve().parent
N = 6                                                     # ramas
E = 6.0                                                   # grosor de rama
PS = 4.8; R0 = 7.4                                        # paso de las líneas del tronco y hueco central
GAN = [(47, 106), (71, 145), (95, 184), (119, 223)]       # ganchos (r, z), del más bajo al más alto
ALT = [46, 68, 90, 111]                                   # cuánto antes del gancho se separa cada línea
TAL = 158.0                                               # alto del tallo central
HS = 4.5; R_G, E_G = 42.0, 6.0                            # ranura del plato; plato giratorio
R_B, H_B = 70.0, 20.0                                     # base
R_E, FL = 5.5, 3.85                                        # eje: radio y media altura entre planos (acostado: 45° máx.)
PASO, PROF, HOL = 2.0, .75, .25                           # rosca de la casa

def bez(a, b, c, d, n=36):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = map(np.array, (a, b, c, d)); return (1 - t)**3 * a + 3 * t * (1 - t)**2 * b + 3 * t * t * (1 - t) * c + t**3 * d
def trazo(P, w): return unary_union([unary_union([Point(*p).buffer(a / 2, 24), Point(*q).buffer(b / 2, 24)]).convex_hull for p, q, a, b in zip(P[:-1], P[1:], w[:-1], w[1:])])
def linea(k):
    R, Z = GAN[k]; c = R0 + PS * (4.5 - k); zp = Z - ALT[k]; d = R - c; s = min(26, d * .5)
    a = bez((c, zp), (c, zp + ALT[k] * .74), (R - s - d * .36, Z + .8), (R - s, Z + .9)); b = bez((R - s, Z + .9), (R - s * .6, Z + 1.0), (R - s * .4, Z), (R, Z), 14)
    g = bez((R, Z), (R + 5.5, Z), (R + 8.5, Z + 4), (R + 9, Z + 11.5), 16); return np.vstack([[(c, -HS + 3), (c, zp)], a[1:], b[1:], g[1:]]), zp
def ancho(k, L): return np.interp(L, [0, L[1], L[1] + .3 * (L[-1] - L[1]), L[-1]], [PS + .1, PS + .1, [5.0, 5.6, 6.2, 6.8][k], 4.5])      # más canto en la raíz de las largas
def perfil():
    g = [box(R0, -HS + .2, R0 + PS, TAL)]
    for k in range(4):
        P, zp = linea(k); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g.append(trazo(P, ancho(k, L)))
    rt = R0 + 5 * PS; t = np.linspace(0, 1, 24); raiz = Polygon([(R0, -HS + .2), (rt + 6, -HS + .2)] + [(rt + 6 * (1 - s)**2.4, 56 * s) for s in t] + [(R0, 56)])      # raíz en aleta
    u = unary_union(g + [raiz]).buffer(1.4, 16).buffer(-1.4, 16); return Polygon(u.exterior, [i for i in u.interiors if Polygon(i).area > 3])
def cs(p): p = orient(p, 1.0); return CrossSection([np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors])
def cil(r, z0, z1, r2=None, n=128): return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate([0, 0, z0])

@lru_cache
def rama():                                               # acostada: x = r, y = z de uso, grosor hacia arriba
    f = D / '__pycache__' / f"rama_{hashlib.md5(Path(__file__).read_bytes()).hexdigest()[:10]}.npz"                   # el redondeo tarda ~20 s: se guarda
    if f.exists(): q = np.load(f); return Manifold(m3d.Mesh(q['v'], q['t']))
    c = 1.3; n = 12; a = np.linspace(0, 2 * np.pi, n, endpoint=False); q = [np.c_[c * np.cos(f) * np.cos(a), c * np.cos(f) * np.sin(a), np.full(n, c * np.sin(f))] for f in np.radians([0, 30, 60])]
    bola = Manifold.hull_points(np.vstack(q + [[(0, 0, c), (0, 0, -c)]]))                                 # canto redondo arriba, 45° abajo
    p = perfil().buffer(-c, 16).simplify(.04); m = cs(p).extrude(E - 2 * c).translate([0, 0, c]).minkowski_sum(bola)
    for i in range(1, 5):                                 # surcos: cada línea se lee desde la raíz
        x = R0 + PS * i; z1 = TAL - 3 if i == 1 else GAN[4 - i][1] - 6
        v = CrossSection([[[-1, 0], [0, -1], [1, 0], [0, 1]]]).extrude(z1 - 1).rotate([-90, 0, 0]).translate([x, 1, 0]); m = m - v - v.translate([0, 0, E])
    m = m.simplify(.01); q = m.to_mesh(); f.parent.mkdir(exist_ok=True); np.savez(f, v=q.vert_properties, t=q.tri_verts); return m

def rosca(r, largo, hol=0.0, n=128):
    rmin = r - PROF; cr = (PASO - 2 * PROF) / 2; th = np.linspace(0, 2 * np.pi, n, endpoint=False); zs = np.linspace(0, largo, int(largo / .1) + 1); T, Z = np.meshgrid(th, zs)
    u = np.mod(Z - PASO * T / (2 * np.pi), PASO); f = np.where(u < cr, PROF, np.where(u < cr + PROF, PROF - (u - cr), np.where(u < 2 * cr + PROF, 0, u - (2 * cr + PROF))))
    f = np.minimum(f, np.minimum(Z, largo - Z)) if not hol else f; Rr = rmin + np.clip(f, 0, PROF) + hol
    V = np.c_[(Rr * np.cos(T)).ravel(), (Rr * np.sin(T)).ravel(), Z.ravel()]; m = len(zs); i = np.arange(m - 1)[:, None] * n + np.arange(n); j = np.arange(m - 1)[:, None] * n + (np.arange(n) + 1) % n
    F = np.vstack([np.c_[i.ravel(), j.ravel(), (j + n).ravel()], np.c_[i.ravel(), (j + n).ravel(), (i + n).ravel()]]); V = np.vstack([V, [0, 0, 0], [0, 0, largo]]); b = len(V) - 2; a = np.arange(n); k = (a + 1) % n
    F = np.vstack([F, np.c_[np.full(n, b), k, a], np.c_[np.full(n, b + 1), (m - 1) * n + a, (m - 1) * n + k]]); return Manifold(m3d.Mesh(V.astype(np.float32), F.astype(np.uint32)))
def hueco(r, largo, z0): return rosca(r, largo + 3, HOL).translate([0, 0, z0 - 2]) + cil(r + HOL + .6, z0 - .01, z0 + 1, r - PROF + HOL, 96)

Z_AR = TAL + 1.6 + .2                                     # cara superior de la araña
def eje():                                                # de pie; se imprime acostado sobre un plano
    z1 = Z_AR + 8.5; m = cil(R_E - .1, -E_G, Z_AR - 1) + rosca(R_E, z1 - Z_AR + 4).translate([0, 0, Z_AR - 4]) + cil(10, -E_G - 3.5, -E_G) + cil(4.9, -E_G - 7.0, -E_G - 3.5) + rosca(4.0, 5.0).translate([0, 0, -E_G - 11.8]) + cil(3.2, -E_G - 7.1, -E_G - 6.7)
    return m ^ Manifold.cube([60, 2 * FL, 400], True).translate([0, 0, 80])
def ranuras(r0, r1, z0, z1, w=E + .2):
    o = Manifold()
    for i in range(N): o += Manifold.cube([r1 - r0, w, z1 - z0]).translate([r0, -w / 2, z0]).rotate([0, 0, i * 360 / N])
    return o
def plato():
    m = Manifold.revolve(CrossSection([[[0, -E_G], [R_G - .6, -E_G], [R_G, -E_G + .6], [R_G, -.8], [R_G - .8, 0], [0, 0]]]), 192)
    return m - ranuras(R0 - .2, R0 + 5 * PS + 6.2, -HS, 1) - (cil(R_E + .2, -20, 20) ^ Manifold.cube([60, 2 * FL + .4, 60], True))
def arana():                                              # abraza la punta de los seis tallos
    r = R0 + PS + 2.4; z0 = TAL - 5; m = Manifold.revolve(CrossSection([[[0, z0], [r - .5, z0], [r, z0 + .5], [r, Z_AR - .8], [r - .8, Z_AR], [0, Z_AR]]]), 128)
    return m - ranuras(R0 - .2, R0 + PS + .2, z0 - 1, TAL + .2) - cil(R_E + .3, 0, 300)
def pomo():
    r, h = 11.0, 17.0; a = np.linspace(0, 2 * np.pi, 24 * 12, endpoint=False); rr = r - .4 * (1 - np.cos(24 * a)) / 2 * 1.6; c = CrossSection([np.c_[rr * np.cos(a), rr * np.sin(a)]])
    env = Manifold.revolve(CrossSection([[[0, 0], [r - .8, 0], [r, .8], [r, h - 3]] + [[r - 3 + 3 * np.cos(t), h - 3 + 3 * np.sin(t)] for t in np.linspace(.1, np.pi / 2, 12)] + [[0, h]]]), 128)
    return ((c.extrude(h) ^ env) - hueco(R_E, 8.9, 0) - cil(R_E - PROF + HOL, 9.8, 9.8 + 1.1 * (R_E - PROF), .1)).translate([0, 0, Z_AR])
def base():
    zb = -H_B; m = Manifold.revolve(CrossSection([[[0, zb], [R_B - 6, zb], [R_B, zb + 6], [R_B, -1.2], [R_B - 1.2, 0], [0, 0]]]), 256)
    z3 = -E_G - 6.6; m -= cil(R_G + .6, -E_G - .6, 1, n=192) + cil(11, -E_G - 4.0, 0) + cil(5.2, zb - 1, 0) + cil(10.5, z3 - 5.3, z3, 5.2) + cil(10.5, zb - 1, z3 - 5.29)
    return m + (cil(37, -E_G - 1, -E_G) - cil(35, -E_G - 2, 1))                                         # pista fina: gira sobre un anillo
def tuerca():                                             # cierra contra el hombro del eje, no contra la base: no frena el giro
    zt = -E_G - 7.0; m = cil(9.9, zt - 4.8, zt, 5.1) + cil(9.9, zt - 6.8, zt - 4.79)                # la ranura para la moneda queda por debajo de la punta del eje
    return m - rosca(4.0, 11, HOL).translate([0, 0, zt - 8.8]) - Manifold.cube([30, 2.4, 3.0], True).translate([0, 0, zt - 6.8])

def montaje(g=0.0):
    w = rama().translate([0, 0, -E / 2]).rotate([90, 0, 0]); o = {f"rama_{i}": w.rotate([0, 0, i * 360 / N + g]) for i in range(N)}
    return o | {"plato": plato().rotate([0, 0, g]), "arana": arana().rotate([0, 0, g]), "eje": eje().rotate([0, 0, g]), "pomo": pomo(), "base": base(), "tuerca": tuerca()}
def tm(m): q = m.to_mesh(); return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)
def suelo(m): b = m.bounding_box(); return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])
def piezas():
    return {"rama_derecha": suelo(rama()), "rama_cabeza": suelo(rama().rotate([0, 0, 180])), "plato": suelo(plato()), "arana": suelo(arana().rotate([180, 0, 0])), "pomo": suelo(pomo()), "eje": suelo(eje().rotate([0, 90, 0]).rotate([90, 0, 0])),
            "base": suelo(base()), "tuerca": suelo(tuerca())}
if __name__ == "__main__":
    (D / "stl").mkdir(exist_ok=True)
    for n, m in piezas().items():
        b = m.bounding_box(); tm(m).export(D / "stl" / f"{n}.stl"); print(f"{n:9s} {b[3]-b[0]:6.1f} × {b[4]-b[1]:6.1f} × {b[5]-b[2]:5.1f} mm · {m.volume()/1000:6.1f} cm³ · {len(m.decompose())} cuerpo")
    M = montaje(); k = list(M); print("choques:", [(a, b, round(v, 2)) for i, a in enumerate(k) for b in k[i + 1:] if (v := (M[a] ^ M[b]).volume()) > .05])
