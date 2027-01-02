"""Pliegue · soporte de mesa para filtros V60, tallas 01 y 02.

Una sola lámina de dos líneas de impresión con moleteado fino vertical (textura elegida por el usuario el 2027-01-02), inclinada
hacia atrás para que el papel descanse solo. La trama da rigidez (por eso la pared puede ser fina y se imprime rápido) y el borde es
una única ola: baja por delante de izquierda a derecha y vuelve a subir por detrás. Como el borde tiene un solo punto alto y uno solo
bajo, cada capa es un trazo continuo: sin saltos no hay hilos.

Marco: x a lo ancho, y hacia atrás, z arriba; z 0 = mesa = cama de impresión (se imprime tal como se usa).
Uso: python3 pliegue.py [01] [02]   → stl/pliegue_XX.stl y stl/uso/papel_XX.stl (atrezo)
"""
import sys
from pathlib import Path
import numpy as np, trimesh
from manifold3d import Manifold, Mesh, CrossSection, OpType, triangulate
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
D = Path(__file__).parent; (D / "stl/uso").mkdir(parents=True, exist_ok=True)

# ---------- parámetros (mm) ----------
TALLAS = {                       # papel: lado recto más largo que dan las tiendas (sin medida oficial de Hario)
    "01": dict(papel=107.0, atras=(79, 24), frente=(57, 16)),
    "02": dict(papel=128.0, atras=(94, 28), frente=(68, 19)),
}                                # atras/frente: altura del borde a la izquierda y a la derecha
JUEGO = 4.0                      # a lo ancho, en total, sobre el papel más grande
FONDO = 48.0                     # hueco libre por dentro de la trama; las esquinas redondas dejan 40 útiles
PARED = 0.92                     # 2 líneas de 0,46
PASO, HONDO = 2.9, 0.72          # moleteado: paso aproximado y profundidad (radio mínimo de la lámina 0,59 > media pared)
DU, DZ = 0.2, 1.2                # muestreo a lo largo del contorno y en altura
RD, RA = 16.0, 9.0               # radio de las esquinas de delante (suaves) y de atrás (donde descansa el papel)
INCL = 8.0                       # inclinación hacia atrás: con 10° y 50 filtros volcaba a 7,6°
SUELO = 0.8                      # 4 capas; a 1,2 el suelo solo eran 28 min
CH = 0.35                        # canto inferior (0,35 en 0,5 de alto, < 45° también en el lado inclinado): la primera capa no asoma
PIE, LABIO = 3.0, 5.0            # franjas lisas: la trama arranca sobre el pie y termina bajo el borde, en plano recto
COSTURA = 0.06                   # un nervio trasero sale esto más que los demás: fija ahí el inicio de todas las líneas (sin él, 1 salto por capa)
VUELO, TALON, ALTO_PIE = 2.0, 8.0, 17.0    # el pie se abre en curva: todo alrededor / además hacia atrás (base contra el vuelco) / altura


def base(t, hondo=HONDO, pared=PARED, du=DU):
    """Línea media lisa, con hueco interior libre = el del papel aunque la trama entre `hondo` → (puntos, normales, recorrido, largo)."""
    c = TALLAS[t]; a = (c["papel"] + JUEGO) / 2 + hondo + pared / 2; b = FONDO / 2 + hondo + pared / 2
    e = [Point(x * (a - r), y * (b - r)).buffer(r, quad_segs=90) for x in (-1, 1) for y, r in ((-1, RD), (1, RA))]
    l = unary_union(e).convex_hull.exterior; L = l.length; m = int(L / du); u = np.arange(m) / m * L
    q = np.array([l.interpolate(v).coords[0] for v in u]); d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[d[:, 1], -d[:, 0]]; n *= np.sign(np.sum(n * q))
    u0 = u[np.argmin(np.hypot(q[:, 0] + .2 * a, q[:, 1] + b))]      # el dibujo se reparte desde el frente
    return q, n, (u - u0) % L, L


def libre(b, z):
    """Pendiente que aún se puede hundir la lámina sin pasar de 45°, descontando la apertura del pie y la inclinación."""
    q, n, u, L = b; yb = q[:, 1].max(); s = np.pi / 2 / ALTO_PIE * np.cos(np.pi / 2 * min(z / ALTO_PIE, 1))
    return np.clip(.88 - s * (VUELO + TALON * (q[:, 1] + yb) / (2 * yb) * np.abs(n[:, 1])) + INC * n[:, 1], 0, .74)


def rampa(b, z, alto, h, pie=PIE, labio=LABIO):
    """Hondura del dibujo: arranca y termina en plano recto, como los chaflanes de la Meseta, no fundida."""
    g = sum((libre(b, v) * .25 for v in np.arange(pie, min(z, ALTO_PIE + 8), .25)), np.zeros(len(alto)))
    return np.clip(np.minimum(g, (alto - labio - z) * .74), 0, h)


def moleteado(b, z, alto, labio=LABIO):
    """Cuánto se hunde la lámina en cada punto del contorno, a la altura z."""
    q, _, u, L = b; n = int(L / PASO)
    d = -np.minimum(HONDO / 2, rampa(b, z, alto, 9, labio=labio) / 2) * (1 - np.cos(2 * np.pi * u * n / L))
    x0 = -.76 * q[:, 0].max(); k = np.round(u[np.argmin(np.hypot(q[:, 0] - x0, q[:, 1] - q[:, 1].max()))] * n / L)     # atrás a la izquierda, donde el borde es más alto
    return d + COSTURA * np.cos(np.pi * np.clip(u * n / L - k, -.5, .5)) ** 2


def anillo(b, pared, disp, fuera, z, ch=0.):
    """Caras exterior e interior de la lámina a la altura z (grosor constante medido a través de la pared)."""
    q, n, u, L = b; yb = q[:, 1].max(); c = 1 - np.sin(np.pi / 2 * min(z / ALTO_PIE, 1))       # apertura del pie: curva cóncava, tangente a la pared
    m = q + n * (disp + VUELO * c)[:, None]; m[:, 1] += TALON * c * (q[:, 1] + yb) / (2 * yb)   # el talón estira el contorno hacia atrás sin deformar las esquinas
    d = np.roll(m, -1, 0) - np.roll(m, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]
    k = np.c_[d[:, 1], -d[:, 0]]; k *= np.sign(np.sum(k * n, 1))[:, None]
    return m + k * (pared / 2 - ch + fuera)[:, None] if np.ndim(fuera) else m + k * (pared / 2 - ch + fuera), m - k * pared / 2


def columna(niveles):
    """Sólido que pasa por curvas de igual número de puntos: [(z, puntos)] de abajo arriba."""
    n = len(niveles[0][1]); pts = [p if Polygon(p).exterior.is_ccw else p[::-1] for _, p in niveles]
    V = np.concatenate([np.c_[p, np.full(n, z)] for (z, _), p in zip(niveles, pts)]); i = np.arange(n); j = (i + 1) % n
    f = [np.r_[np.c_[i, j, j + n], np.c_[i, j + n, i + n]] + k * n for k in range(len(niveles) - 1)]
    f += [triangulate([pts[0]])[:, ::-1], triangulate([pts[-1]]) + (len(niveles) - 1) * n]
    m = Manifold(Mesh(V.astype(np.float32), np.concatenate(f).astype(np.uint32))); assert m.volume() > 0
    return m


def suave(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)


def media(x): return (1 - np.cos(np.pi * np.clip(x, 0, 1))) / 2


def borde(t, x, y):
    """Altura del borde: la misma ola delante y detrás, con una subida suave entre ambas."""
    c = TALLAS[t]; a = (c["papel"] + JUEGO) / 2
    ola = lambda h, x0, x1: h[0] + (h[1] - h[0]) * (.5 * suave((x / a - x0) / (x1 - x0)) + .5 * media((x / a - x0) / (x1 - x0)))
    return ola(c["frente"], -.86, .84) + (ola(c["atras"], -.8, 1.0) - ola(c["frente"], -.86, .84)) * suave((y / FONDO + .44) / .88)


INC = np.tan(np.radians(INCL))
def inclina(m): return m.transform(np.array([[1, 0, 0, 0], [0, 1, INC, 0], [0, 0, 1, 0]], float))
def une(l): return Manifold.batch_boolean(list(l), OpType.Add)


def bajo_borde(t, paso=.8):
    """Sólido bajo la superficie del borde (se aplica antes de inclinar)."""
    X = np.arange(-90, 90.1, paso); Y = np.arange(-40, 40.1, paso); gx, gy = np.meshgrid(X, Y, indexing="ij")
    nx, ny = gx.shape; top = np.c_[gx.ravel(), gy.ravel(), borde(t, gx, gy).ravel()]; bot = top.copy(); bot[:, 2] = -5
    i = np.arange(nx * ny).reshape(nx, ny); A, B, C, E = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); N = nx * ny
    f = [np.c_[A, B, C], np.c_[A, C, E], np.c_[A, C, B] + N, np.c_[A, E, C] + N]
    per = np.r_[i[:, 0], i[-1, 1:], i[-2::-1, -1], i[0, -2:0:-1]]; s = np.roll(per, -1)
    f += [np.c_[per, per + N, s + N], np.c_[per, s + N, s]]
    m = Manifold(Mesh(np.r_[top, bot].astype(np.float32), np.concatenate(f).astype(np.uint32)))
    assert m.volume() > 0, "superficie del borde invertida o abierta"
    return m


def pieza(t, **k):
    b = base(t, **k); q = b[0]; alto = borde(t, q[:, 0], q[:, 1]); o, i = [], []
    for z in np.r_[0, .5, np.arange(SUELO, alto.max() + 2 + DZ, DZ)]:
        A, B = anillo(b, PARED, moleteado(b, z, alto), 0, z, CH if z == 0 else 0); o.append((z, A))
        if z >= SUELO: i.append((z, B))
    return inclina((columna(o) - columna(i)) ^ bajo_borde(t))


def papel(t, n=34):
    """Atrezo: hojas sueltas de un cuarto de círculo recostadas hacia atrás, en el fondo que dejan libre las esquinas."""
    R = TALLAS[t]["papel"] - 2; rng = np.random.default_rng(3); f, yc = fondo_util(t); f -= .6; e = f / n
    a = np.radians(np.linspace(0, 90, 60)); pts = np.r_[[(0, 0)], np.c_[R * np.cos(a), R * np.sin(a)]]
    return inclina(une(CrossSection([pts]).extrude(e * .62).rotate([90, 0, 0]).translate([-R / 2 + rng.uniform(-.3, .3), yc + f / 2 - k * e, SUELO + .05 + rng.uniform(0, .5)])
                       for k in range(n)))


def tri(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


# ---------- comprobaciones ----------
def islas(m, h, dz=.2):
    return max(len(m.slice(z).decompose()) for z in np.arange(dz / 2, h, dz))


def fondo_util(t, w=None):
    """Mayor pila de papel de canto recto que entra por dentro de la trama → (grueso, centro en y). Atrás cabe más: esquinas más cerradas."""
    b = base(t); P = Polygon(anillo(b, PARED, moleteado(b, ALTO_PIE + 8, np.full(len(b[0]), 200.)), 0, ALTO_PIE + 8)[1]); w = w or TALLAS[t]["papel"]; ys = np.arange(-FONDO / 2 - 1, FONDO / 2 + 1, .25)
    ok = [y for y in ys if P.contains(box(-w / 2, y - .01, w / 2, y + .01))]
    return ok[-1] - ok[0], (ok[-1] + ok[0]) / 2


def vuelco(m, t, gramo_hoja=1.4, rho=1.27):
    """Con n filtros contra el respaldo: (grados que hay que ladearla hacia atrás, gramos-fuerza empujando en lo más alto) para volcarla."""
    T = tri(m); cg = T.center_mass; pm = T.volume / 1000 * rho; R = TALLAS[t]["papel"]; f, yc = fondo_util(t); e = f / 100
    yb = T.vertices[T.vertices[:, 2] < .6][:, 1].max(); out = {}
    for n in (0, 10, 50, 100):
        zf = SUELO + .424 * R; yf = yc + f / 2 - n * e / 2 + INC * zf; w = n * gramo_hoja * (R / 128) ** 2
        y = (pm * cg[1] + w * yf) / (pm + w); z = (pm * cg[2] + w * zf) / (pm + w)
        out[n] = (round(float(np.degrees(np.arctan2(yb - y, z))), 1), round(float((pm + w) * (yb - y) / T.bounds[1][2])))
    return out


if __name__ == "__main__":
    for t in [a for a in sys.argv[1:] if a in TALLAS] or list(TALLAS):
        m = pieza(t); T = tri(m); T.export(D / f"stl/pliegue_{t}.stl"); tri(papel(t)).export(D / f"stl/uso/papel_{t}.stl")
        e = T.extents; k = islas(m, e[2]); f = fondo_util(t)[0]; v = vuelco(m, t)
        print(f"{t}: {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} mm · {m.volume()/1000:.1f} cm³ ({m.volume()/1000*1.27:.0f} g PETG) · cuerpos {len(m.decompose())} · islas/capa máx {k}"
              f" · nervios {int(base(t)[3] / PASO)} · pila real {f:.1f} mm · vuelca atrás (grados, gf arriba) {v}", flush=True)
        ok = T.is_watertight and len(m.decompose()) == 1 and k == 1 and (m ^ papel(t)).volume() < .5 and min(a for a, _ in v.values()) > 15
        print("   estanca", T.is_watertight, "· choque con el papel", round((m ^ papel(t)).volume(), 2), "→", "BIEN" if ok else "FALLA")
