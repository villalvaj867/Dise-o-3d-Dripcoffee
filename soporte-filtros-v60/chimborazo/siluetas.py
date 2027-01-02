"""Siluetas reales de los volcanes a partir de datos de altitud cada 30 m (Terrain Tiles en AWS, formato skadi; fuente SRTM, cortesía del U.S. Geological Survey).
Teselas: https://s3.amazonaws.com/elevation-tiles-prod/skadi/S02/S02W079.hgt.gz y S01/S01W079.hgt.gz (descomprimir; no se versionan).
  cumbre: línea del cielo vista a 30 km desde el rumbo indicado (en perspectiva)
  ladera: perfil del terreno cortado unos 2 km por delante de la cima: el borde de roca bajo la nieve
Uso: python3 siluetas.py carpeta_con_hgt  → siluetas.csv (x en metros, + = derecha del observador; alturas en metros)"""
import sys, csv
from pathlib import Path
import numpy as np
V = {"chimborazo": ("S02W079.hgt", -2, -1.4692, -78.8175, 205, 2000), "cotopaxi": ("S01W079.hgt", -1, -0.6806, -78.4378, 300, 2000)}   # tesela, lat sur, cima, rumbo del observador, corte
M, RA, PASO = 111195 / 3600, 13000, 40


def terreno(t, la0, la, lo):
    Z = np.fromfile(t, ">i2").reshape(3601, 3601).astype(float); i, j, k = round((la0 + 1 - la) * 3600), round((lo + 79) * 3600), int(RA / M)
    w = Z[i - 40:i + 41, j - 40:j + 41]; a, b = np.unravel_index(w.argmax(), w.shape); i += a - 40; j += b - 40      # centrado en el punto más alto
    g = np.arange(-k, k + 1) * M; X, Y = np.meshgrid(g, -g); return X, Y, Z[i - k:i + k + 1, j - k:j + k + 1]


def siluetas(dirc, n, D=30000, h0=3000):
    f, la0, la, lo, az, q0 = V[n]; X, Y, Z = terreno(Path(dirc) / f, la0, la, lo); a = np.radians(az); u = np.sin(a), np.cos(a)
    q, x = X * u[0] + Y * u[1], -X * u[1] + Y * u[0]; e = D / (D - q); N = 4000 // PASO; r = []
    for ok, xs, zs in ((abs(q) < 9000, x * e, h0 + (Z - h0) * e), (abs(q - q0) < 25, x, Z)):
        b = np.round(xs / PASO).astype(int); s = ok & (abs(b) <= N); o = np.full(2 * N + 1, -1.); np.maximum.at(o, b[s] + N, zs[s])
        g = np.arange(2 * N + 1); r.append(np.interp(g, g[o > 0], o[o > 0]))
    return np.arange(-N, N + 1) * PASO, *r


if __name__ == "__main__":
    with open(Path(__file__).parent / "siluetas.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["volcan", "x_m", "cumbre_m", "ladera_m"])
        for n in V:
            for x, c, l in zip(*siluetas(sys.argv[1], n)): w.writerow([n, x, f"{c:.0f}", f"{l:.0f}"])
