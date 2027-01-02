"""Medidas del tambor clasificador. Eje del tambor = eje Z local; s = distancia desde la entrada (atrás) hacia el frente."""
import numpy as np
MON = [("10 ctvs", 17.91, 1.35, 2.27), ("1 ctvo", 19.05, 1.52, 2.5), ("5 ctvs", 21.21, 1.95, 5.0), ("25 ctvs", 24.26, 1.75, 5.67),
       ("1 dolar", 26.49, 2.0, 8.1), ("50 ctvs", 30.61, 2.15, 11.34)]         # de menor a mayor: nombre, Ø, espesor, gramos
D_ = [m[1] for m in MON]
AG = [18.7, 20.5, 23.0, 25.5, 28.6]          # Ø de los agujeros de cada tramo
LARGO = [42.0, 44.0, 48.0, 30.0, 32.0]       # largo de cada tramo
COLS = [2, 2, 2, 1, 1]; FILAS = [2, 2, 2, 1, 1]
N = 6                                        # caras
A0, A1 = 38.0, 50.0                          # apotema interior en la entrada y en el frente: la pendiente que hace avanzar
E = 2.4                                      # grosor
ENT = 14.0                                   # tramo ciego de entrada
S0 = np.r_[ENT, ENT + np.cumsum(LARGO)]      # donde empieza cada tramo; S0[-1] = fin
LT = S0[-1]
def apo(s): return A0 + (A1 - A0) * s / LT
def celdas(i):
    """Centros (u a lo ancho, s) y tamaño de celda de los agujeros del tramo i."""
    w = 2 * np.tan(np.pi / N) * apo(S0[i]); cu = w / COLS[i]; cs = LARGO[i] / FILAS[i]
    return [((c - (COLS[i] - 1) / 2) * cu, S0[i] + (f + .5) * cs) for c in range(COLS[i]) for f in range(FILAS[i])], cu, cs
if __name__ == "__main__":
    print("largo", LT, "pendiente", round(np.degrees(np.arctan((A1 - A0) / LT)), 2)); [print(MON[i][0], "celda", np.round(celdas(i)[1:], 1), "agujero", AG[i]) for i in range(5)]
