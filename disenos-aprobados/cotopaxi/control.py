"""Control de calidad del Cotopaxi: comprueba modelo y G-code contra los requisitos de la casa y de uso.  Uso: python3 control.py  (≈ 40 s)
Cada línea dice OK o FALLA; termina con error si algo falla. Son cálculos y lecturas del laminado: no sustituyen a la impresión de la placa piloto."""
import re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import LineString, Point, Polygon
import cotopaxi as c
D = Path(__file__).parent; MAL = []
SIGMA, HOJA = 20.0, 1.4              # MPa entre capas (supuesto prudente para PLA y PETG); gramos por filtro (supuesto)
N_MIN, ANG_MIN, ENFRIA = 9.0, 20.0, 4.0   # fuerza mínima en la punta de un pico; inclinación antes de volcar; segundos por capa
PLACAS = {"1-PILOTO-01-y-02": 2, "2-PRODUCCION-02-x4": 4, "3-PRODUCCION-01-x5": 5}


def di(ok, txt): MAL.extend([] if ok else [txt]); print("OK   " if ok else "FALLA", txt, flush=True)
def picos(t):
    """Newtons en la punta de cada pico suelto que dan SIGMA entre capas (ménsula de ancho variable y grosor PICO)."""
    F = []
    for rumbo, s in ((c.RUMBO, 1), (c.RUMBO - 180, -1)):
        g = c.roca(c.R[t], rumbo, s); act = []
        for z in np.arange(g.bounds[3] - .15, 5, -.2):
            L = g.intersection(LineString([(-200, z), (200, z)])); n = []
            for a, _, b, _ in (q.bounds for q in getattr(L, "geoms", [L]) if q.length):
                h = [p for p in act if p[1] < b and p[2] > a]; q = [h[0][0], a, b, h[0][3] + [(h[0][0] - z, b - a)]] if len(h) == 1 else [z + .1, a, b, [(.1, b - a)]]
                if len(h) > 1: F += [min(SIGMA * w * c.PICO**2 / 6 / d for d, w in p[3] if d > 1.5) for p in h if p[3][-1][0] > 4]
                n.append(q)
            act = n
    return F
def modelo(t):
    r = c.R[t]; m = c.pieza(r); g = c.tri(m); n = g.face_normals; z = g.triangles_center[:, 2]; L = []; e = g.extents; w = r / 2**.5 + c.JUEGO
    _, k = np.unique(g.edges_sorted, axis=0, return_counts=True); vol = float(g.area_faces[(n[:, 2] < -.7072) & (z > .05)].sum())
    L.append((g.is_watertight and (k == 2).all() and len(m.decompose()) == 1, f"{t} malla estanca, 0 aristas no-manifold, 1 cuerpo · {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} mm")); L.append((vol < 1, f"{t} voladizo de más de 45°: {vol:.1f} mm² (sin soportes)"))
    h = c.filtros(r); x = sum((m ^ h.translate([0, 0, d])).volume() for d in (0, .5, 2, 10, 30, 60)); L.append((x < 1, f"{t} los filtros entran y salen hacia arriba sin rozar: {x:.1f} mm³ · admite papel de hasta {w * 2**.5:.0f} mm de lado (calculado para {r:.0f})"))
    # vuelco con la pila llena
    mp, mh = 52. if t == "01" else 70., 100 * HOJA; zc = (g.center_mass[2] * mp + float(c.tri(h).center_mass[2]) * mh) / (mp + mh); a = np.degrees(np.arctan(e[1] / 2 / zc)); L.append((a > ANG_MIN, f"{t} con 100 filtros aguanta {a:.0f}° de inclinación antes de volcar"))
    F = picos(t); L.append((min(F) > N_MIN, f"{t} pico más débil: {min(F):.1f} N en la punta (mediana {np.median(F):.0f} N, a {SIGMA:.0f} MPa entre capas)")); return L
def leer(f):
    x = y = z = lz = F = 0.; tipo = ""; nueva = False; S = []; T = Counter(); ret = 0; ymin = 999.
    for l in open(f):
        if l.startswith(";TYPE:"): tipo = l[6:].strip(); nueva = True; continue
        if l.startswith(";Z:"): lz = float(l[3:]); continue
        if not l.startswith(("G0 ", "G1 ")): continue
        p = {q[0]: float(q[1:]) for q in l.split(";")[0].split()[1:] if re.match(r"^[XYZEF]-?[\d.]+$", q)}; nx, ny, F, de = p.get("X", x), p.get("Y", y), p.get("F", F), p.get("E", 0.); d = np.hypot(nx - x, ny - y)
        if de > 0 and d > 0:
            if nueva and tipo == "Outer wall" and lz > .5: S.append((lz, x, y))
            if lz > .1 and tipo != "Custom": ymin = min(ymin, y, ny)
            nueva = False
        elif d or de < 0: nueva = True; ret += de < 0 and not d
        if d and F: T[lz] += d / F * 60
        x, y = nx, ny
    return S, T, ret, ymin
def laminado(a):
    n, m = a; f = D / f"gcode/Cotopaxi-{n}-{m}-CC2.gcode"; S, T, ret, ymin = leer(f); txt = f.read_text(); h, mi = map(int, re.search(r"normal mode\) = (\d+)h (\d+)m", txt).groups()); g = float(re.search(r"filament used .g. = ([\d.]+)", txt)[1]); u = PLACAS[n]; tu = (h * 60 + mi) / u
    z = sorted(k for k in T if k > .5); H = z[-1]; pocas = sum(T[k] < ENFRIA for k in z); tope = 25 if "PILOTO" in n else 3
    L = [(ymin >= 28, f"{n} {m}: {h} h {mi:02d} min, {g:.0f} g · por unidad {tu // 60:.0f} h {tu % 60:02.0f} min y {g / u:.0f} g · {H:.1f} mm, a {ymin:.0f} mm del frente · {ret} retracciones"),
         (pocas <= tope, f"{n} {m}: {pocas} capas de menos de {ENFRIA:.0f} s (las puntas necesitan enfriar; en las placas de producción no deben pasar de 3)")]
    if "PILOTO" in n:                                                                  # costuras: ninguna en mitad de una cara a la vista
        v = 0
        for t, cy in (("01", 75.), ("02", 150.)):
            g = trimesh.load(D / f"stl/cotopaxi_{t}.stl"); g.apply_translation([128, cy, 0]); q = {}; lado = g.extents[1] / 2 - .6
            for k, x, y in S:
                if abs(y - cy) < lado or abs(y - cy) > lado + 2: continue
                if k not in q: p = g.section([0, 0, 1], [0, 0, k - .1]); q[k] = np.concatenate([(lambda o: o[np.abs((np.degrees(np.diff(np.unwrap(np.arctan2(*np.diff(np.r_[o[-1:], o, o[:1]], axis=0).T[::-1]))))) ) > 25])(np.asarray(Polygon(d[:, :2]).simplify(.01).exterior.coords)[:-1]) for d in p.discrete])
                v += np.hypot(*(q[k] - [x, y]).T).min() > 1.2
        L.append((v <= 5, f"{n} {m}: {v} costuras en mitad de una cara a la vista, de {len(S)}"))
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor() as ex:
        A = [ex.submit(modelo, t) for t in ("01", "02")] + [ex.submit(laminado, (n, m)) for m in ("PLA", "PETG") for n in PLACAS]
        for a in A: [di(*q) for q in a.result()]
    print("\nTodo en orden." if not MAL else f"\n{len(MAL)} requisitos fallan."); sys.exit(bool(MAL))
