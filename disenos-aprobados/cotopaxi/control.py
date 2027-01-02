"""Control de calidad del Cotopaxi: comprueba modelo y G-code contra los requisitos de la casa, de uso y de acabado.  Uso: python3 control.py  (≈ 15 s)
Cada línea dice OK o FALLA; termina con error si algo falla. Son cálculos y lecturas del laminado: no sustituyen a una impresión."""
import re, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import LineString, Point, Polygon
import cotopaxi as c
D = Path(__file__).parent; MAL = []
SIGMA, HOJA = 20.0, 1.4              # MPa entre capas (supuesto prudente para PLA y PETG); gramos por filtro (supuesto)
N_MIN, ANG_MIN = 9.0, 20.0           # fuerza mínima en la punta de un pico; inclinación antes de volcar
SUBE = .0262                         # mm/s: lo más deprisa que ha crecido una pieza en PETG que salió «perfecta» (tope de seguro: 0,20 mm cada 7,8 s)
BOQUILLA = np.array([0., -1.5])      # el G-code lleva restado el desfase de la boquilla (extruder_offset)
PLACAS = {l.split()[0]: [(p.split("@")[0], *map(float, (p.split("@")[1] + ",0").split(",")[:3])) for p in l.split()[1:]] for l in (D / "placas.txt").read_text().splitlines() if l.strip()}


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
    """Arranques de pared exterior, segundos por capa, retracciones, lo más cerca del frente, y tramos largos de pared exterior (z, x0, y0, x1, y1, ancho)."""
    x = y = z = lz = F = w = 0.; tipo = ""; nueva = False; S = []; T = Counter(); ret = 0; ymin = 999.; E = []
    for l in open(f):
        if l[0] == ";":
            if l.startswith(";TYPE:"): tipo = l[6:].strip(); nueva = True
            elif l.startswith(";Z:"): lz = float(l[3:])
            elif l.startswith(";WIDTH:"): w = float(l[7:])
            continue
        if not l.startswith(("G0 ", "G1 ")): continue
        p = {q[0]: float(q[1:]) for q in l.split(";")[0].split()[1:] if re.match(r"^[XYZEF]-?[\d.]+$", q)}; nx, ny, F, de = p.get("X", x), p.get("Y", y), p.get("F", F), p.get("E", 0.); d = np.hypot(nx - x, ny - y)
        if de > 0 and d > 0:
            if tipo == "Outer wall" and lz > .5:
                if nueva: S.append((lz, x, y))
                if d > 1.5: E.append((lz, x, y, nx, ny, w))
            if lz > .1 and tipo != "Custom": ymin = min(ymin, y, ny)
            nueva = False
        elif d or de < 0: nueva = True; ret += de < 0 and not d
        if d and F: T[lz] += d / F * 60
        x, y = nx, ny
    return np.array(S), T, ret, ymin, np.array(E)
def esquinas(d):
    """Vértices de un contorno donde gira más de 25°."""
    o = np.asarray(Polygon(d[:, :2]).simplify(.01).exterior.coords)[:-1]; u, v = o - np.roll(o, 1, 0), np.roll(o, -1, 0) - o
    return o[np.degrees(np.abs(np.arctan2(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0], (u * v).sum(1)))) > 25]
def laminado(n):
    f = D / f"gcode/Cotopaxi-{n}-PETG-CC2.gcode"; S, T, ret, ymin, E = leer(f); txt = f.read_text(); h, mi = map(int, re.search(r"normal mode\) = (\d+)h (\d+)m", txt).groups()); g = float(re.search(r"filament used .g. = ([\d.]+)", txt)[1]); u = len(PLACAS[n]); tu = (h * 60 + mi) / u
    z = sorted(k for k in T if k > .5); sube = np.diff(z) / [T[k] for k in z[1:]]; r = np.array(z[1:])[sube > SUBE]; fin = z[-1] - r.min() + .12 if len(r) else 0
    L = [(ymin >= 28, f"{n}: {h} h {mi:02d} min, {g:.0f} g · por unidad {tu // 60:.0f} h {tu % 60:02.0f} min y {g / u:.0f} g · {z[-1]:.1f} mm, a {ymin:.0f} mm del frente · {ret} retracciones"),
         (fin <= 1.2, f"{n}: cada punta enfría como en las piezas que salieron perfectas, salvo los últimos {fin:.1f} mm ({len(r)} capas; tope 1,2 mm)")]
    plano = []; ancho = set(); mal = esq = tot = 0
    for t, cx, cy, gi in PLACAS[n]:
        m = trimesh.load(D / f"stl/cotopaxi_{t}.stl"); hx, hy = m.extents[:2] / 2; a = np.radians(gi); R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]); o = np.array([cx, cy]) + BOQUILLA; q = {}      # pasa del G-code al marco de la pieza
        for s in (-1, 1):                                                              # la línea a la vista, capa a capa: siempre en el mismo plano y del mismo ancho
            p, k = (E[:, 1:3] - o) @ R.T, (E[:, 3:5] - o) @ R.T; i = (abs(p[:, 1] * s - hy) < .6) & (abs(k[:, 1] * s - hy) < .6) & (abs(p[:, 0]) < hx) & (abs(p[:, 1] - k[:, 1]) < .05); plano.append(np.ptp(p[i, 1])); ancho |= set(E[i, 5].round(2))
        P = (S[:, 1:] - o) @ R.T; i = (abs(abs(P[:, 1]) - hy) < .6) & (abs(P[:, 0]) < hx); tot += int(((abs(P) < [hx + 1, hy + 1]).all(1)).sum())
        for k, x, y in np.c_[S[i, 0], P[i]]:                                           # costuras en las caras de delante y de detrás, lejos de un canto
            if k not in q: q[k] = np.concatenate([esquinas(d) for d in m.section([0, 0, 1], [0, 0, k - .06]).discrete])
            if not len(q[k]) or np.hypot(*(q[k] - [x, y]).T).min() > 1.2: e = abs(x) > hx - c.RE - .8; esq += e; mal += not e
    L.append((max(plano) < .03 and len(ancho) == 1, f"{n}: la línea a la vista no se sale del plano más de {max(plano):.3f} mm en ninguna capa · ancho único {sorted(ancho)} mm"))
    L.append((mal <= 10 * u, f"{n}: {mal} costuras en mitad de una cara, de {tot} ({esq} más junto a una esquina redonda de atrás)"))
    return L


if __name__ == "__main__":
    with ProcessPoolExecutor() as ex:
        A = [ex.submit(modelo, t) for t in ("01", "02")] + [ex.submit(laminado, n) for n in PLACAS]
        for a in A: [di(*q) for q in a.result()]
    print("\nTodo en orden." if not MAL else f"\n{len(MAL)} requisitos fallan."); sys.exit(bool(MAL))
