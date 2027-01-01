"""Exploración de texturas sobre la forma aprobada de Pliegue (misma ola, pie, inclinación y hueco para el papel).
Todas son una lámina de grosor constante (2 líneas; «linea», 3) para que cada capa siga siendo un trazo continuo.
Uso: python3 texturas.py [aletas duelas moleteado corriente linea anillo]   → stl/texturas/<nombre>_<talla>.stl (talla 02; --01 para la otra)
"""
import sys
import numpy as np
from manifold3d import Manifold
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
import pliegue as p
S = p.D / "stl/texturas"; S.mkdir(parents=True, exist_ok=True)


def base(t, hondo, pared, du=.3):
    """Línea media lisa con hueco interior libre = el del papel, aunque la textura entre `hondo` hacia dentro."""
    c = p.TALLAS[t]; a = (c["papel"] + p.JUEGO) / 2 + hondo + pared / 2; b = p.FONDO / 2 + hondo + pared / 2
    e = [Point(x * (a - r), y * (b - r)).buffer(r, quad_segs=90) for x in (-1, 1) for y, r in ((-1, p.RD), (1, p.RA))]
    l = unary_union(e).convex_hull.exterior; L = l.length; m = int(L / du); u = np.arange(m) / m * L
    q = np.array([l.interpolate(v).coords[0] for v in u]); d = np.roll(q, -1, 0) - np.roll(q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]
    n = np.c_[d[:, 1], -d[:, 0]]; n *= np.sign(np.sum(n * q))
    u0 = u[np.argmin(np.hypot(q[:, 0] + .2 * a, q[:, 1] + b))]      # el dibujo se reparte desde el frente
    return q, n, (u - u0) % L, L


def libre(b, z):
    """Pendiente que aún se puede hundir la lámina sin pasar de 45°, descontando la apertura del pie y la inclinación."""
    q, n, u, L = b; yb = q[:, 1].max(); s = np.pi / 2 / p.ALTO_PIE * np.cos(np.pi / 2 * min(z / p.ALTO_PIE, 1))
    return np.clip(.88 - s * (p.VUELO + p.TALON * (q[:, 1] + yb) / (2 * yb) * np.abs(n[:, 1])) + p.INC * n[:, 1], 0, .74)


def rampa(b, z, alto, h, pie=3.0, labio=5.0):
    """Hondura del dibujo: arranca y termina en plano recto, como los chaflanes de la Meseta, no fundida."""
    g = sum((libre(b, v) * .25 for v in np.arange(pie, min(z, p.ALTO_PIE + 8), .25)), np.zeros(len(alto)))
    return np.clip(np.minimum(g, (alto - labio - z) * .74), 0, h)


def funde(x, paso, s):                                       # suaviza un perfil periódico lo justo para que la lámina doble (radio ≥ media pared)
    k = np.exp(-.5 * (np.arange(-40, 41) * paso / s) ** 2); return np.convolve(np.r_[x[-40:], x, x[:40]], k / k.sum(), "valid")


# Cada textura: f(b, z, alto) → (desplazamiento de la lámina, resalte solo por fuera); T: pared, entrada máxima hacia dentro, du, dz
def reparto(b, paso=None, n=None):
    u, L = b[2], b[3]; n = n or int(round(L / paso)); return np.abs((u * n / L + .5) % 1 - .5) * L / n, n
BAJA = 8.0                                                   # la línea de latón, bajo el borde
def aletas(b, z, alto, n=63):
    """63 aletas finas de canto recto (3 × las 21 de la Meseta), corridas de la mesa al borde: la ola las corta. Por dentro, liso."""
    f, _ = reparto(b, n=n); return 0 * f, np.where(f < .48, 2.5, 0)
def duelas(b, z, alto):
    f, _ = reparto(b, 7.6); g = funde(np.clip(1 - f / 1.5, 0, 1) ** .8, b[3] / len(f), .34); return -np.minimum(g * 1.6, rampa(b, z, alto, 9)), 0 * f
def moleteado(b, z, alto, labio=5.0):
    u, L = b[2], b[3]; n = int(L / 2.9); return -np.minimum(.36, rampa(b, z, alto, 9, labio=labio) / 2) * (1 - np.cos(2 * np.pi * u * n / L)), 0 * u
def corriente(b, z, alto, N=8):
    g = (alto - 1.0) / (N + .25); v = (alto - z) / g; k = np.round(v); f = np.abs(v - k) * g; on = (k >= 1) & (k <= N)
    w = np.minimum(1.9, .42 * g); return -np.where(on, np.clip(w - f, 0, None) * libre(b, max(z - 1, 0)), 0), 0 * alto
def linea(b, z, alto):
    return -np.clip(1.25 - np.abs(z - alto + BAJA), 0, None) * np.minimum(.74, libre(b, max(z - 1, 0))), 0 * alto
def anillo_laton(b, z, alto):
    d, e = moleteado(b, z, alto, BAJA + 2.6); return d + linea(b, z, alto)[0], e
T = dict(aletas=(aletas, .92, 0, .12, 1.0), aletas42=(lambda *a: aletas(*a, n=42), .92, 0, .12, 1.0), duelas=(duelas, .92, 1.6, .25, 1.0), moleteado=(moleteado, .92, .72, .2, 1.2), corriente=(corriente, .92, 1.5, .7, .35),
         linea=(linea, 1.32, 1.0, .7, .3), anillo=(anillo_laton, .92, 1.0, .2, .4))


def anillo(b, pared, disp, fuera, z, ch=0.):
    q, n, u, L = b; yb = q[:, 1].max(); c = 1 - np.sin(np.pi / 2 * min(z / p.ALTO_PIE, 1))
    m = q + n * (disp + p.VUELO * c)[:, None]; m[:, 1] += p.TALON * c * (q[:, 1] + yb) / (2 * yb)
    d = np.roll(m, -1, 0) - np.roll(m, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]
    k = np.c_[d[:, 1], -d[:, 0]]; k *= np.sign(np.sum(k * n, 1))[:, None]
    return m + k * (pared / 2 - ch + fuera)[:, None], m - k * pared / 2


def solido(nombre, t="02"):
    f, pared, hondo, du, dz = T[nombre]; b = base(t, hondo, pared, du); q, n, u, L = b; alto = p.borde(t, q[:, 0], q[:, 1]); H = alto.max() + 2
    zs = np.r_[.5, np.arange(p.SUELO, H + dz, dz)]; o, i = [], []
    for z in np.r_[0, zs]:
        d, e = f(b, z, alto); A, B = anillo(b, pared, d, e, z, p.CH if z == 0 else 0); o.append((z, A))
        if z >= p.SUELO: i.append((z, B))
    return p.inclina((p.columna(o) - p.columna(i)) ^ p.bajo_borde(t))


def laton(nombre, t="02", r=.8):
    """El hilo de latón: sigue el borde dentro de su ranura."""
    f, pared, hondo, du, dz = T[nombre]; b = base(t, hondo, pared, du); q, n, u, L = b; z = p.borde(t, q[:, 0], q[:, 1]) - BAJA; P = []
    for k in range(len(q)):
        A = anillo(b, pared, 0 * u, 0 * u, z[k])[0] if z[k] < p.ALTO_PIE else q + n * pared / 2; P.append([A[k][0] - n[k][0] * .3, A[k][1] - n[k][1] * .3, z[k]])
    s = [Manifold.sphere(r, 8).translate(v) for v in np.array(P)[::max(1, int(1.4 / du))]]
    return p.inclina(p.une(Manifold.batch_hull([a, c]) for a, c in zip(s, s[1:] + s[:1])))


if __name__ == "__main__":
    t = "01" if "--01" in sys.argv else "02"
    for k in [a for a in sys.argv[1:] if a in T] or list(T):
        m = solido(k, t); q = p.tri(m); q.export(S / f"{k}_{t}.stl"); e = q.extents
        print(f"{k:10s} {e[0]:.1f} × {e[1]:.1f} × {e[2]:.1f} mm · {m.volume()/1000:.1f} cm³ · cuerpos {len(m.decompose())} · islas/capa {p.islas(m, e[2], .6)} · choque papel {(m ^ p.papel(t)).volume():.1f}", flush=True)
        if k in ("linea", "anillo"): p.tri(laton(k, t)).export(S / f"{k}_{t}_laton.stl")
