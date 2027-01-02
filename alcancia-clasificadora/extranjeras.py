"""¿Se atora con monedas que no son de Ecuador? Puñado i = 13 monedas normales + la extraña i de EX. Medidas aproximadas.
Uso: python3 extranjeras.py primera [cuántas]"""
import sys
from multiprocessing import Pool
import numpy as np, simular as s
EX = [("1 cent euro", 16.25, 1.67, 2.3), ("20 cent euro", 22.25, 2.14, 5.74), ("1 euro", 23.25, 2.33, 7.5), ("50 cent euro", 24.25, 2.38, 7.8), ("2 euros", 25.75, 2.20, 8.5),
      ("50 pesos CO", 17.0, 1.3, 2.0), ("100 pesos CO", 20.3, 1.55, 3.3), ("1000 pesos CO", 26.7, 2.5, 9.95), ("2 libras", 28.4, 2.5, 12.0), ("1 libra", 23.4, 2.8, 8.75),
      ("gruesa 3 mm", 25.0, 3.0, 11.0), ("gigante 38 mm", 38.1, 2.58, 24.0)]
N = 6; s.MON = list(s.MON) + [(n, d, e, m) for n, d, e, m in EX]


class R:                                                             # generador que fija la lista
    def __init__(self, sem): self.r = np.random.default_rng(100 + sem); self.s = sem
    def integers(self, a, b, n):
        l = np.r_[self.r.integers(0, 6, n - 1), N + self.s % len(EX)]; self.r.shuffle(l); return l
    def uniform(self, *a): return self.r.uniform(*a)


def una(sem):
    falso = type("G", (), {"default_rng": staticmethod(R)}); np_ = type("NP", (), {"__getattr__": lambda _, k: falso if k == "random" else getattr(np, k)})()
    s.np = np_; return sem, s.prueba((14, 10, .3, sem, 26))


if __name__ == "__main__":
    a, n = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 4; esp = lambda i: next((k for k, h in enumerate(s.ALT) if s.MON[i][1] < h), "no cabe")
    with Pool(4) as p:
        for sem, (r, q, atr, t) in p.map(una, range(a, a + n), chunksize=1):
            ok = sum(i == c for i, c, *_ in r if i < N); nn = sum(i < N for i, *_ in r)
            print(f"{s.MON[N + sem % len(EX)]}: normales {ok}/{nn} bien, regresos {atr}, fin {t:.0f} s | extrañas:", [(s.MON[i][0], "casilla", c, "esperada", esp(i)) for i, c, *_ in r if i >= N], "| quedan en la bandeja:", [(x[0], *map(int, x[1])) for x in q])
