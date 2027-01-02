"""Terreno real del Cotopaxi visto desde la laguna de Limpiopungo (rumbo 330° desde la cima), para cotopaxi.py.
Datos de altitud cada 30 m: https://s3.amazonaws.com/elevation-tiles-prod/skadi/S01/S01W079.hgt.gz (SRTM, cortesía del U.S. Geological Survey; descomprimir, no se versiona).
Uso: python3 terreno.py carpeta_con_hgt  → terreno.npz: x (m, + = derecha del observador), q (m, hacia el observador), Z[q, x] y cumbre[x] (línea del cielo)"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
sys.path.insert(0, str(Path(__file__).parents[1] / "chimborazo")); from siluetas import terreno, M
if __name__ == "__main__":
    X, Y, Z = terreno(Path(sys.argv[1]) / "S01W079.hgt", -1, -0.6806, -78.4378); a = np.radians(330); u = np.sin(a), np.cos(a); k = Z.shape[0] // 2
    x, q = np.arange(-3600, 3601, 30.), np.arange(-6000, 7001, 30.); Q, G = np.meshgrid(q, x, indexing="ij"); E, N = Q * u[0] - G * u[1], Q * u[1] + G * u[0]
    H = map_coordinates(gaussian_filter(Z, .8), [k - N / M, k + E / M], order=1); D = 30000; e = D / (D - Q); c = np.full(len(x), 0.); j = np.round((G * e - x[0]) / 30).astype(int); ok = (j >= 0) & (j < len(x))
    np.maximum.at(c, j[ok], (3000 + (H - 3000) * e)[ok]); s = (q >= 600) & (q <= 6000); np.savez_compressed(Path(__file__).parent / "terreno.npz", x=x, q=q[s], Z=H[s].round().astype(np.int16), cumbre=c.round().astype(np.int16)); print(H[s].shape, c.max())
