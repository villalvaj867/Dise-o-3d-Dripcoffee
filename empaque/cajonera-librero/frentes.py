"""Variantes del frente del cajón (mismo cuerpo que cajonera.py). Desplazamiento siempre hacia afuera (-y).
El período de los dibujos es el paso entre cajones (210 x 136,5): siguen de un cajón al otro con una sola pieza."""
import numpy as np, manifold3d as m3, trimesh
from shapely.geometry import Polygon
import cajonera as c

PX, PZ = c.HUECO_W / 2, c.PASO
LABIO, LABIO_H = 9.5, 10.5            # pestaña de lado a lado para tirar (43°)

DIBUJO = {
    "A_listones": lambda x, z: 3.5 * np.sqrt(np.clip(1 - (((x + PX / 2) % 15 - 7.5) / 7.5) ** 2, 0, 1)),
    "B_curvo": lambda x, z: 6.0 * (1 - (x / (c.FRENTE / 2)) ** 2),
    "C_dunas": lambda x, z: 2.75 * (1 + np.sin(2 * np.pi * (2 * x / PX + z / PZ))),
}


def anillos(nombre, fondo=229.0):
    """Contornos [n x 2] del cajón a cada altura."""
    f = DIBUJO[nombre]; F, C, O = c.FRENTE / 2, c.CUERPO / 2, c.OREJA
    x = np.arange(-F, F + 1e-6, 0.75 if nombre[0] == "A" else 1.25)
    P, _ = c.contorno(); i0 = np.where(np.isclose(P[:, 0], C) & np.isclose(P[:, 1], O + .6))[0][0]
    i1 = np.where(np.isclose(P[:, 0], -C) & np.isclose(P[:, 1], O + .6))[0][0]
    cuerpo = P[i0:i1 + 1].copy(); y0 = O + .6; cuerpo[:, 1] = y0 + (cuerpo[:, 1] - y0) * (fondo - y0) / (c.FONDO - y0)
    zs = np.unique(np.r_[np.linspace(0, c.ALTO - LABIO_H, 50 if nombre[0] == "C" else 2), np.linspace(c.ALTO - LABIO_H, c.ALTO, 13)])
    an = []
    for z in zs:
        lab = LABIO * max(0, (z - (c.ALTO - LABIO_H)) / LABIO_H)
        y = -f(x, z) - lab; yd, yi = y[-1] + O, y[0] + O
        an.append(np.vstack([np.c_[x, y], [[F, yd], [C + .5, yd], [C, yd + .5]], cuerpo, [[-C, yi + .5], [-C - .5, yi], [-F, yi]]]))
    assert all(Polygon(a).is_valid for a in an), nombre
    return an, zs


def cajon(nombre, fondo=229.0):
    an, zs = anillos(nombre, fondo); n = len(an[0]); V = np.vstack([np.c_[a, np.full(n, z)] for a, z in zip(an, zs)]); T = []
    for k in range(len(zs) - 1):
        a = k * n + np.arange(n); b = k * n + (np.arange(n) + 1) % n
        T += [np.c_[a, b, b + n], np.c_[a, b + n, a + n]]
    T.append(np.array(m3.triangulate([an[0]]))[:, ::-1]); T.append(np.array(m3.triangulate([an[-1]])) + (len(zs) - 1) * n)
    return trimesh.Trimesh(V, np.vstack(T), process=False)
