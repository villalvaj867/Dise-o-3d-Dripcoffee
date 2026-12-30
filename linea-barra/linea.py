"""Línea de barra Dripcoffee: versiones propias de los accesorios de café más impresos por la comunidad.

Lenguaje común, tomado de la Meseta: 21 aletas (o 21/42 ranuras) donde se agarra o se apoya, una sola idea por pieza,
sin logo, sin soportes, sin huecos donde no entre un cepillo de Ø4. Geometría original; no parte de ningún archivo ajeno.

  istmo    pinza de bolsa de una sola pieza            valle    soporte de filtros V60 (01/02)
  surco    WDT con peana, agujas cambiables            crater   estación de tampeo para portafiltro de 58
  cauce    embudo dosificador de 58                    cuenca   bandeja de dosis en gota
  estrato  dosis apilables que se enroscan entre sí

Medidas de objetos ajenos (portafiltro, cesta, filtro, bolsa) SUPUESTAS o de fichas: medir con calibre antes de vender.
Uso: python3 linea.py [pieza ...]      → stl/<pieza>_*.stl (orientación de impresión) y stl/uso/ (montaje y atrezo)
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, JoinType, OpType
D = Path(__file__).parent; sys.path.insert(0, str(D.parent / "orbita"))
from orbita import rosca
N = 21                                   # la firma de la Meseta
RED = JoinType.Round


# ---------- utilidades ----------
def poli(p):
    p = np.asarray(p, float); a = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    return CrossSection([p if a > 0 else p[::-1]])
def rev(p, n=192): return poli(p).revolve(n)                             # perfil (r, z) → sólido de eje z
def cil(r, z0, z1, r2=None, n=128): return Manifold.cylinder(z1 - z0, r, r if r2 is None else r2, n).translate([0, 0, z0])
def une(l): return Manifold.batch_boolean(list(l), OpType.Add)
def caja(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def redondo(cs, r): return cs.offset(-r, RED, 2.0, 48).offset(2 * r, RED, 2.0, 48).offset(-r, RED, 2.0, 48)      # esquinas convexas y cóncavas a r
def alrededor(m, n=N, a0=0.0): return une(m.rotate([0, 0, a0 + 360 * k / n]) for k in range(n))
def ranura(r0, r1, z0, z1, w=2.2, prof=0.9):
    """Ranura vertical sobre un cono (r0 en z0, r1 en z1), con las dos puntas a 45°: sin voladizos."""
    f = lambda r, z, q: Manifold.cylinder(.01, q, q, 24).translate([r + w / 2 - prof, 0, z])
    k = (r1 - r0) / (z1 - z0); e = w / 2; p = 1.15 * (prof + e + .2)
    return Manifold.batch_hull([f(r0 + e + .2, z0, .02), f(r0 + k * p, z0 + p, e), f(r1 - k * p, z1 - p, e), f(r1 + e + .2, z1, .02)])
def estria(m, r0, r1, z0, z1, n=2 * N, **k): return m - alrededor(ranura(r0, r1, z0, z1, **k), n)
def tri(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)
def choque(a, b): return round((a ^ b).volume(), 2)
def volteado(m):
    m = m.rotate([180, 0, 0]); return m.translate([0, 0, -m.bounding_box()[2]])


# ---------- ISTMO · pinza de bolsa ----------
def istmo(cerrada=False):
    """Una pieza: dos brazos, un anillo que hace de muelle (y de colgador) y un cierre. El brazo fino nace curvado: al cerrar
    se endereza y aprieta igual en todo el ancho, no solo junto a la bisagra. Todo flexiona en el plano de las capas."""
    L, H, C = 142.0, 15.0, 0.7               # boca útil, ancho de la pinza, chaflán
    RA, TA = 11.5, 2.4                       # anillo muelle
    TB, S, ANG = 4.6, 0.0 if cerrada else 2.6, 0.0 if cerrada else 6.0
    arco = lambda r: CrossSection.circle(r, 128)
    x0 = 9.0; xf = x0 + L
    anillo = arco(RA + TA / 2) - arco(RA - TA / 2) - poli([(0, -3.2), (40, -3.2), (40, .25), (0, .25)])
    # brazo A (rígido, arriba): 9 mm con lengüeta de cierre separada por una ranura
    A = poli([(x0 - 1.5, .25), (xf, .25), (xf, 9.2), (x0 + 6, 9.2), (x0 - 1.5, 5.5)])
    A += poli([(x0 - 4.5, 9.8), (x0 + 6, 9.2), (x0 + 6, .25), (x0, .25), (x0 - 1, 4)])
    xs = xf - 34
    gx = xf + 3.4                            # cara interior del gancho
    gancho = poli([(xf - 3, 7.0), (gx - 1, 7.0), (gx, 6.0), (gx, -TB - .85), (gx - 1.6, -TB - .85), (gx - 1.6, -TB - 1.5), (gx + .6, -TB - 3.7),
                   (gx + 2.6, -TB - 3.7), (gx + 3.0, 5.0)] + [(gx + 3 + 7 * (1 - np.cos(a)), 7 + 8 * np.sin(a)) for a in np.radians(np.linspace(0, 70, 12))]
                  + [(gx + 5.2, 16.0)] + [(gx + .6 + 4.0 * (1 - np.cos(a)), 9.2 + 6.6 * np.sin(a)) for a in np.radians(np.linspace(70, 0, 12))] + [(xf - 3, 9.2)])
    # brazo B (flexible, abajo), curvado hacia A
    t = np.linspace(0, 1, 61); y = S * 4 * t * (1 - t)
    X = x0 - 1.5 + t * (L + 4.6)
    B = poli(np.r_[np.c_[X, y - .25], np.c_[X, y - .25 - TB][::-1]])
    B += poli([(x0 - 4.5, -9.8), (x0 + 6, -TB - .25), (x0 + 6, -.25), (x0, -.25), (x0 - 1, -4)])
    giro = lambda c: c.translate([RA, 0]).rotate(-ANG).translate([-RA, 0])
    p = redondo(anillo + A + gancho, .35) + giro(B)
    if not cerrada: p = p.offset(.6, RED, 2.0, 48).offset(-.6, RED, 2.0, 48)      # sin esquinas interiores vivas
    # la ranura que deja flexionar el cierre se corta al final: el redondeo anterior la soldaría
    p -= poli([(xs, 5.8), (xf + .5, 5.8), (xf + .5, 7.0), (xs, 7.0)]) + CrossSection.circle(1.0, 32).translate([xs, 6.4])
    # 21 ranuras en el lomo del brazo A
    paso = 4.6; xm = x0 + 6 + (xs - x0 - 6) / 2
    p -= CrossSection.batch_boolean([CrossSection.circle(1.1, 24).translate([xm + (k - (N - 1) / 2) * paso, 9.2 + .35]) for k in range(N)], OpType.Add)
    bic = Manifold.cylinder(C, 0.001, C, 16) + Manifold.cylinder(C, C, 0.001, 16).translate([0, 0, C])
    m = p.offset(-C, RED, 2.0, 48).simplify(.01).extrude(H - 2 * C).minkowski_sum(bic)
    return m.translate([0, 0, -m.bounding_box()[2]])


# ---------- VALLE · soporte de filtros V60 ----------
VN, VP, VT = 11, 13.0, 2.4                # aletas, paso y grosor (con 21 aletas: 8 h 12 min, 107 g y 37 000 retracciones)
V_Z0 = 9.0                               # altura de la punta del filtro
def valle_suelo(x): return V_Z0 + abs(x) / np.tan(np.radians(45.5))      # el filtro plano abre 91°
def valle():
    """11 aletas paralelas; el canto de cada una es un punto de la V. El filtro queda de pie, con la punta en el valle."""
    base = redondo(poli([(-72, -32), (72, -32), (72, 32), (-72, 32)]), 14)
    m = Manifold.batch_hull([base.offset(-1, RED, 2.0, 48).extrude(.01), base.extrude(2.2).translate([0, 0, 1]), base.offset(-.8, RED, 2.0, 48).extrude(.01).translate([0, 0, 3.99])])
    for k in range(VN):
        x = (k - (VN - 1) / 2) * VP; f = valle_suelo(x); b = 58 + .46 * abs(x); l = f + 12
        cs = poli([(-27, 1), (27, 1), (27, 20), (29.5, b), (22.5, b), (18.5, f), (-19.5, f), (-21, l), (-27, l)])
        cs = cs.offset(-1.4, RED, 2.0, 48).offset(1.4, RED, 2.0, 48)                        # cantos vivos fuera
        cs = cs.offset(3, RED, 2.0, 48).offset(-3, RED, 2.0, 48)                            # fondo con radio 3
        h = f - 7                                                         # arco apuntado bajo la V: aligera y deja ver
        if h > 16:
            w = min(15, (h - 5) * .62)
            cs -= poli([(-w, 5), (w, 5), (w, h - 1.1 * w), (0, h), (-w, h - 1.1 * w)])
        m += cs.extrude(VT).rotate([90, 0, 90]).translate([x - VT / 2, 0, 0])
    return m
def filtros(n=30.0, R=118.0):
    a = np.radians(np.linspace(44.5, 135.5, 60)); c = poli([(0, 0)] + [(R * np.cos(t), R * np.sin(t)) for t in a])
    return c.extrude(n).rotate([90, 0, 0]).translate([0, 15.0, V_Z0 + 1.2])


# ---------- SURCO · WDT ----------
S_L, S_R0, S_R1 = 16.0, 7.0, 5.5         # cono que aprieta las agujas: largo, radio abajo y arriba
def surco_tapon():
    """Cono con 8 surcos en V para las agujas. Al enroscar sube y las pellizca contra el mango: sin pegamento."""
    m = cil(S_R0, 0, S_L, S_R1) + rosca(5.0, 11.0, z0=S_L - .01)
    v = Manifold.batch_hull([Manifold.cube([.95, .95, .02], True).rotate([0, 0, 45]).translate([r, 0, z]) for r, z in ((S_R0 + .2, -.1), (S_R1 + .2, S_L + .1))])
    m -= alrededor(v, 8)
    return m - caja(-1.1, 1.1, -20, 20, -1, 2.2)                          # ranura para moneda
def surco_mango():
    p = [(0, 0), (13.2, 0), (14, .8), (14, 9), (8.5, 21), (8.5, 33), (17, 45), (17, 53), (15.4, 54.6), (0, 54.6)]
    m = rev(p); m = estria(m, 17, 17, 45.3, 52.8, n=N, w=2.0, prof=.7)
    m -= cil(S_R0 + .12, -.01, S_L, S_R1 + .12) + cil(S_R0 + .75, -.01, .6, S_R0 + .15)
    # el tapón queda 0,6 hundido al apretar; la rosca hembra va en fase con él
    return m - rosca(5.0, 13.0, holgura=.25, z0=S_L - 2.01) - cil(5.0, S_L + 10.9, S_L + 15.9, 0)
def surco_peana():
    m = cil(22, 1, 47, 18.6) + cil(33, 1.2, 4) + cil(31.8, 0, 1.2, 33)
    al = poli([(12.5, 1), (32.4, 1), (32.4, 6), (20, 44), (17, 47), (12.5, 47)]).extrude(2.0).rotate([90, 0, 0]).translate([0, 1.0, 0])
    m += alrededor(al)
    return m - cil(12, 4, 60) - cil(14.35, 44, 60) - cil(12, 41.65, 44.01, 14.35)
def agujas(largo=52.0):
    a = np.degrees(np.arctan((S_R0 - S_R1) / S_L)); g = Manifold.cylinder(largo, .3, .3, 10).translate([0, 0, -largo + S_L]).rotate([0, -a, 0])
    return alrededor(g.translate([S_R1 + .15 + (S_R0 - S_R1) , 0, 0]), 8)


# ---------- CRÁTER · estación de tampeo ----------
def crater(boca=73.0, gap=36.0, h=64.0):
    """Cono ancho abajo: al tampear no vuelca. 21 aletas llevan la fuerza a la base; el portafiltro apoya sus orejas en el aro."""
    r = boca / 2; w = r + 2.8; rt = r + 9
    m = rev([(r, 1), (w, 1), (w, h - 11), (rt, h - 11 + (rt - w)), (rt, h - 1.2), (rt - 1.2, h), (r + 1.2, h), (r, h - 1.2)])
    m += rev([(0, 0), (60.8, 0), (62, 1.2), (62, 2.8), (61.2, 3.6), (0, 3.6)])
    al = poli([(w - 1, 1), (60.5, 1), (60.5, 8), (rt - .4, h - 3), (w - 1, h - 3)]).extrude(2.6).rotate([90, 0, 0]).translate([0, 1.3, 0])
    m += alrededor(al, a0=180)
    paso = redondo(poli([(-gap / 2, 20), (gap / 2, 20), (gap / 2, h + 40), (-gap / 2, h + 40)]), 9).extrude(80).rotate([90, 0, 90])
    return m - paso
def portafiltro():
    c = cil(34, 28, 64) + cil(29, 14, 28.01, 34) + cil(6, 6, 15)
    c += (cil(35.5, 64, 72) - cil(29.3, 50, 80)) + (cil(42, 64.05, 68) ^ (caja(-50, 50, -14, 14, 60, 70).rotate([0, 0, 90])))
    c -= cil(29.3, 34, 80)
    mango = Manifold.cylinder(26, 8, 7, 48).rotate([0, 84, 0]).translate([32, 0, 55]) , Manifold.cylinder(108, 13, 15.5, 64).rotate([0, 84, 0]).translate([57, 0, 52.4])
    return c + mango[0], mango[1]


# ---------- CAUCE · embudo 58 ----------
def cauce(cesta=58.6, aro=71.0):
    """El escalón de abajo abraza el aro de la cesta; por dentro no queda repisa donde se junte café. Se imprime con la boca en la cama."""
    ri, ra = cesta / 2, aro / 2; re = ra + 3.2; H = 32.0
    m = rev([(ra, -2.4), (re - .8, -2.4), (re, -1.6), (re, 6), (43.6, H - 6), (43.6, H - 1), (42.6, H), (41.2, H), (40.4, H - .8), (ri, .6), (ri, 0), (ra, 0)])
    return m - alrededor(ranura(re + .15, 43.45, 6.3, H - 6.3, w=2.5, prof=.95), 2 * N)


# ---------- CUENCA · bandeja de dosis ----------
def gota(r, z, q=14.0, x=74.0, d=0.0):
    c = CrossSection.batch_hull([CrossSection.circle(r - d, 160), CrossSection.circle(q - d, 96).translate([x, 0])])
    return c.extrude(.01).translate([0, 0, z])
def cuenca_hueco(z):
    a = np.radians(np.linspace(0, 90, 19))                               # cuarto de elipse continuo entre suelo y pared
    return Manifold.batch_hull([gota(43, 2.2 + 11 * (1 - np.cos(k)), d=4.4 + 9.2 * (1 - np.sin(k))) for k in a] + [gota(43, z, d=4.4 - (z - 13.2) * .088)])
def cuenca():
    """Planta de gota: la punta es el vertedor. Atrás alta para agarrarla; delante baja para verter."""
    fuera = Manifold.batch_hull([gota(43, 0, d=6.6), gota(43, 3.2, d=3.6), gota(43, 40)])
    dentro = cuenca_hueco(40.1)
    g = [ranura(40.0, 42.6, 5.5, 31.0, w=2.6, prof=.75).rotate([0, 0, 180 + (k - 10) * 6.0]) for k in range(N)]
    m = fuera - une(g) - dentro
    corte = poli([(-60, 37), (100, 20.5), (100, 80), (-60, 80)]).extrude(200).rotate([90, 0, 0]).translate([0, 100, 0])
    return m - corte


# ---------- ESTRATO · dosis apilables ----------
E_R, E_T, E_LR, E_P = 28.0, 24.0, 7.0, 34.0      # radio, rosca, largo de rosca, paso entre pisos
E_M = E_T - .8                                   # radio menor de la rosca
E_C = E_LR + (E_R - E_M)                         # donde el macho llega al radio completo (cono a 45°)
def e_macho(): return rosca(E_T, E_LR, n_ang=240) + rev([(0, E_LR - .01), (E_M, E_LR - .01), (E_R, E_C), (0, E_C)])
def e_hembra(z):
    """Vaciado que recibe el macho cuyo z = 0 cae en z: rosca con holgura 0,25 y asiento cónico."""
    return rosca(E_T, E_LR + 4, holgura=.25, z0=z - 2, n_ang=240) + rev([(0, z + E_LR - .2), (E_M + .15, z + E_LR - .2), (E_R + .6, z + E_C + .25), (0, z + E_C + .25)])
def estrato_piso():
    m = e_macho() + cil(E_R, E_C - .01, E_C + E_P); q = 25.4; zt = E_C + E_P
    m = m - e_hembra(E_P)                                                   # el macho de arriba cae un paso E_P más alto
    m -= rev([(0, 1.8), (20.0, 1.8), (21.4, 3.2), (21.4, E_LR + .6), (q, E_LR + .6 + q - 21.4), (q, E_P - 3.6), (E_M + .25, E_P - 1.45), (E_M + .25, E_P + 1), (0, E_P + 1)])
    return estria(m, E_R, E_R, E_C + 2.6, zt - 2.6, w=2.3)
def estrato_tapa():
    m = e_macho() + rev([(0, E_C - .01), (E_R, E_C - .01), (E_R, E_C + 6.4), (E_R - 1.6, E_C + 8), (0, E_C + 8)])
    return estria(m, E_R, E_R, E_C + .9, E_C + 6.1, w=2.2, prof=.7)
def estrato_base():
    zb = 2.6; h = zb + E_C
    m = cil(E_R, 0, h) + rev([(0, 0), (40.8, 0), (42, 1.2), (42, 3), (41.2, 3.8), (0, 3.8)])
    al = poli([(E_R - 2, 1), (41.4, 1), (41.4, 4.5), (E_R + .4, h - 1), (E_R - 2, h - 1)]).extrude(2.4).rotate([90, 0, 0]).translate([0, 1.2, 0])
    return m + alrededor(al) - e_hembra(zb) - cil(E_M + .25, zb - .2, h)


# ---------- exportar ----------
def g(m): return m.volume() * 1.27 / 1000
def exporta(nombre, partes, uso, notas=""):
    (D / "stl/uso").mkdir(parents=True, exist_ok=True)
    for n, m in partes.items():
        assert len(m.decompose()) == 1, f"{nombre}_{n}: {len(m.decompose())} cuerpos"
        tri(m).export(D / f"stl/{nombre}{'_' + n if n else ''}.stl")
    for n, m in uso.items(): tri(m).export(D / f"stl/uso/{nombre}_{n}.stl")
    print(f"{nombre}: " + " · ".join(f"{n or 'pieza'} {np.round(np.diff(np.reshape(m.bounding_box(), (2, 3)), axis=0)[0], 1).tolist()} {g(m):.0f} g macizo" for n, m in partes.items()), "|", notas)

def h_istmo():
    m, c = istmo(), istmo(True)
    exporta("istmo", {"": m}, {"negro": c.rotate([90, 0, 0]), "abierta": m})
def h_valle():
    m, f = valle(), filtros(); exporta("valle", {"": m}, {"negro": m, "papel": f}, f"choque con 30 mm de filtros {choque(m, f)}")
def h_surco():
    t, m, p, a = surco_tapon(), surco_mango(), surco_peana(), agujas()
    print("  tapón contra mango:", choque(t, m), "· mango en peana:", choque(m.translate([0, 0, 44.05]), p), "· agujas en peana:", choque(a.translate([0, 0, 44.05]), p))
    exporta("surco", {"mango": volteado(m), "tapon": t, "peana": p}, {"negro": p + (m + t).translate([0, 0, 44.05]), "peana": p.translate([0, 0, 0]), "herramienta": (m + t).translate([62, 0, 40]), "agujas": a.translate([62, 0, 40])})
def h_crater():
    m = crater(); pf, mg = portafiltro(); exporta("crater", {"": m}, {"negro": m, "metal": pf, "mango": mg}, f"portafiltro supuesto: choque {choque(m, pf + mg)}")
def h_cauce():
    m = cauce(); pf, mg = portafiltro(); exporta("cauce", {"": volteado(m)}, {"negro": m.translate([0, 0, 72]), "metal": pf, "mango": mg}, f"choque {choque(m.translate([0, 0, 72.02]), pf)}")
def h_cuenca():
    m = cuenca(); lleno = cuenca_hueco(20)
    exporta("cuenca", {"": m}, {"negro": m}, f"{lleno.volume()/1000:.0f} ml hasta 20 mm")
def h_estrato():
    p, t, b = estrato_piso(), estrato_tapa(), estrato_base(); z0 = 2.6
    pila = [b] + [p.translate([0, 0, z0 + k * E_P]) for k in range(4)] + [t.translate([0, 0, z0 + 4 * E_P])]
    print("  choques entre pisos:", [choque(pila[k], pila[k + 1]) for k in range(5)])
    hueco = cil(60, 0, E_C + E_P) - p; hueco = [q for q in (cil(E_R - .5, .5, E_C + E_P) - p - e_macho().translate([0, 0, E_P])).decompose()]
    v = max(q.volume() for q in hueco) / 1000
    exporta("estrato", {"piso": p, "tapa": t, "base": b}, {"negro": une(pila[:1] + pila[1::2] ), "claro": une(pila[2::2]), "todo": une(pila)}, f"{v:.0f} ml por piso (≈ {v*.34:.0f}-{v*.40:.0f} g de grano a 0,34-0,40 g/ml)")

if __name__ == "__main__":
    for n in sys.argv[1:] or ["istmo", "valle", "surco", "crater", "cauce", "cuenca", "estrato"]: globals()["h_" + n]()
