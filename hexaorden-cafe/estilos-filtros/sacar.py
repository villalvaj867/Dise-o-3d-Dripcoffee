"""¿Sale un filtro rígido (1 mm) del sobre con solapa? Se inclina `a`, sube 22 mm y va a la derecha o al frente. mm³ de choque."""
import numpy as np, sobre as s
m = s.forma(); d = s.d; k3 = s.e.k3
f0 = s.e.c1.sector(k3.L_F, k3.ANG).rotate(-(90 - k3.ANG / 2)).translate([d["ax"], 0]).extrude(1.0)
for w in (.5, 18, 36):
    r = {}
    for a in (0, 2, 4, 7, 10, 14, 18):
        g = f0.rotate([a, 0, 0]).translate([0, d["ay"] + .3, w]); ch = lambda q: (g.translate(q) ^ m).volume()
        sube = max(ch([0, h, 0]) for h in range(0, 24, 3))
        r[a] = (round(max([sube] + [ch([x, 22, 0]) for x in range(0, 135, 6)])), round(max([sube] + [ch([.6 * x, 22, x]) for x in range(0, 70, 5)])))
    print("a", w, "mm del respaldo → {ángulo: (de lado, al frente)}", r, flush=True)
