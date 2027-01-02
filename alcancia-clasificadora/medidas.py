"""Medidas del clasificador. Ejes locales: X derecha, Y arriba (a lo largo de la cara), Z hacia quien mira; w = -z.
La cara se reclina TILT grados hacia atrás: la gravedad aprieta la moneda contra la placa y la baja hacia el centro de la rueda."""
import numpy as np
TILT = 50.0
MON = [("10 ctvs", 17.91, 1.35, 2.27), ("1 ctvo", 19.05, 1.52, 2.5), ("5 ctvs", 21.21, 1.95, 5.0), ("25 ctvs", 24.26, 1.75, 5.67),
       ("1 dolar", 26.49, 2.0, 8.1), ("50 ctvs", 30.61, 2.15, 11.34)]         # de menor a mayor: nombre, Ø, espesor, gramos
W_PL = 6.4                       # cara de la placa clasificadora
E_CLAS = 3.0                     # su grosor
E_RUE = 1.4                      # lámina de la rueda: la 2.ª moneda apilada no engancha y resbala
N_B, R0, AB = 13, 70.3, 31.4     # huecos de la rueda, radio de su piso, ancho
R_RUE, R_CASA = 104.3, 104.7     # rueda y pared que la guía
R_ARO, R_LAB = 102.0, 101.6       # cara interior del aro giratorio y labio fijo de la bandeja
PISO = 1.3                       # repisa interior de las ventanas
HOLG = 0.35                      # la rueda descansa abajo: las ventanas bajan lo mismo
D_ = [m[1] for m in MON]
ALT = [(a + b) / 2 + s for a, b, s in zip(D_, D_[1:], (.3, .1, 0, 0, 0))] + [31.5]                       # altura de cada ventana desde el piso
REP = [.126, .153, .18, .216, .216, .216]; PISOS = [round(r * d, 2) for r, d in zip(REP, D_)]      # repisa interior por ventana
PAL = 6.0; PALETA = [(-1.5, 94.0), (4.4, 101.9)]; RAS = 2.5       # paletas de la rueda y paso bajo la paleta con resorte
# escalones (ángulo desde arriba, + = derecha) donde empieza cada ventana y dónde acaba la última
R_M = 82.0
def _pasos(ini=-65.0, extra=(18, 9, 9, 9, 9)):
    p = [ini]
    for a, b, x in zip(D_, D_[1:], extra): p.append(p[-1] + np.degrees(((a + b) / 2 + x) / R_M))
    return p
ESC = _pasos()
FIN = ESC[-1] + np.degrees((30.61 + 8) / R_M)
ALETA = [ESC[0] - 9.5] + [e - np.degrees((d / 2 + .5) / R_M) for e, d in zip(ESC[1:], D_[1:])] + [FIN + 2]   # límites entre salidas


def hueco(n=10, g=0.0):
    """Contorno del hueco (x = tangencial, y = radial desde el centro de la rueda): piso concéntrico, esquinas R7, arriba medio círculo."""
    h = AB / 2 + g; c = R0 + AB / 2; r = 7.0
    t = np.radians(np.linspace(0, 180, 2 * n)); arr = np.c_[h * np.cos(t), c + h * np.sin(t)]
    t = np.radians(np.linspace(180, 270, n)); iz = np.c_[-h + r + r * np.cos(t), R0 - g + r + r * np.sin(t)]
    iz[:, 1] += np.hypot(R0, 0) * 0 + (np.sqrt(np.maximum(R0**2 - iz[:, 0]**2, 0)) - R0) * (t > np.radians(225))
    de = iz[::-1] * [-1, 1]
    return np.vstack([arr, iz, de])
if __name__ == "__main__":
    print("escalones", np.round(ESC, 1), "fin", round(FIN, 1)); print("aletas", np.round(ALETA, 1)); print("alturas", np.round(ALT, 2))
