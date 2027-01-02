"""Borde real de la nieve del Cotopaxi, de una foto de satélite sin nubes (Sentinel-2, 6 de diciembre de 2025, 10 m por píxel).
Guarda en nieve_cotopaxi.csv, grado a grado, hasta qué distancia de la cima llega el hielo, y el recorte en nieve_satelite.jpg.
Contiene datos Copernicus Sentinel modificados (2025). Requiere: pip install rasterio. Uso: python3 nieve.py"""
from pathlib import Path
import numpy as np
from scipy import ndimage as nd
D = Path(__file__).parent
FOTO = "https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/17/M/QV/2025/12/S2B_17MQV_20251206_0_L2A/TCI.tif"
E, N, W = 785257, 9924389, 4000      # cima en UTM 17S (m) y medio lado del recorte

if __name__ == "__main__":
    import rasterio
    from rasterio.windows import from_bounds
    from PIL import Image
    with rasterio.open("/vsicurl/" + FOTO) as d:
        w = from_bounds(E - W, N - W, E + W, N + W, d.transform).round_offsets().round_lengths(); a = d.read(window=w); T = d.window_transform(w)
    j, i = np.meshgrid(np.arange(a.shape[2]), np.arange(a.shape[1])); e = T.c + (j + .5) * T.a; n = T.f + (i + .5) * T.e
    l, _ = nd.label(a.min(0) > 150); m = l == np.bincount(l.ravel())[1:].argmax() + 1; m = nd.binary_fill_holes(nd.binary_closing(m, iterations=2))      # mancha blanca mayor, sin el hueco del cráter
    ce, cn = E, N; x, y = e - ce, n - cn; t = np.degrees(np.arctan2(x, y)) % 360; r = np.hypot(x, y)
    R = np.zeros(360); np.maximum.at(R, np.round(t[m]).astype(int) % 360, r[m])
    np.savetxt(D / "nieve_cotopaxi.csv", np.c_[np.arange(360), R.round()], fmt="%d", delimiter=",", header="rumbo_grados,distancia_m", comments="")
    Image.fromarray(np.moveaxis(a, 0, 2)).resize((1600, 1600), Image.LANCZOS).save(D / "nieve_satelite.jpg", quality=90)      # norte arriba, cima en el centro
    print("distancia del hielo a la cima: de", int(R.min()), "a", int(R.max()), "m")
