"""Choques, engranes, llave, cerrojo y apertura de la tapa."""
from clasificadora import *
import itertools, sys
v = lambda a, b: (a ^ b).volume()
def bb(a, b):
    p, r = a.bounding_box(), b.bounding_box(); return all(p[i] < r[i + 3] and r[i] < p[i + 3] for i in range(3))
def choques(P, lim=.05):
    o = []
    for a, b in itertools.combinations(P, 2):
        if bb(P[a], P[b]):
            x = v(P[a], P[b])
            if x > lim and not ("tornillo" in a + b): o.append((a, b, round(x, 2), tuple(np.round(np.array((P[a] ^ P[b]).bounding_box()), 1))))
    return o
if __name__ == "__main__":
    k = np.linalg.det([[1, 0, 0], [0, ST, -CT], [0, CT, ST]])                                # diestro·mundo
    print("0. la tapa pasa al mundo sin espejo: det =", round(k, 3), "(+1)")
    P = montaje(0); C = caja(); dn = S_CER
    for n, p in P.items():
        if len(p.decompose()) > 1: print("CUERPOS", n, [(round(c.volume(), 1), np.round(c.bounding_box(), 1).tolist()) for c in p.decompose()])
    print("caja:", [(round(c.volume()), np.round(c.bounding_box(), 0).tolist()) for c in C.decompose()])
    L = P.pop("llave"); cer = P["cerrojo"]
    print("1. cerrada, sin llave:"); [print("   ", c) for c in choques(P)]
    for n in P:
        if "tornillo" in n: 
            x = {m: round(v(P[n], P[m]), 1) for m in P if m != n and "engranaje" not in m and bb(P[n], P[m]) and v(P[n], P[m]) > 1}
            if x: print("    rosca", n, x)
    print("2. llave dentro, cerrojo abajo:", {n: round(v(L, p), 2) for n, p in P.items() if n != "cerrojo" and v(L, p) > .02}, "cerrojo", round(v(L, cer.translate([0, -dn, 0])), 3), "| sin bajar", round(v(L, cer), 1))
    hojas = cer.translate([0, -dn, 0]); print("   cerrojo abajo contra trasera (solo hojas contra apoyos)", round(v(hojas, P["trasera"]), 2), np.round((hojas ^ P["trasera"]).bounding_box(), 1))
    w = lambda m: mundo(m)
    tapa = {n: w(p) for n, p in P.items()}
    print("3. tapa puesta contra caja:", {n: (round(v(p, C), 2), np.round((p ^ C).bounding_box(), 1).tolist()) for n, p in tapa.items() if v(p, C) > .05})
    juntas = Manifold.batch_boolean([p for n, p in tapa.items() if n in ("placa", "trasera", "cerrojo")], m3d.OpType.Add)
    nz = np.array([0, CT, ST])
    print("   levantar 0,8 mm sin llave:", round(v(juntas.translate(list(nz * .8)), C), 1), "mm³ (debe chocar)")
    ab = Manifold.batch_boolean([w(P["placa"]), w(P["trasera"]), w(cer.translate([0, -dn, 0]))] + [w(P[n]) for n in P if n.startswith("tornillo_")], m3d.OpType.Add)
    piv = fu(-119, W_TR); ny = np.array([0, -ST, CT]); pos = (0., 0.); print("   abrir con llave (ángulo: choque mínimo, corrimiento en mm):", end=" ")
    for a_ in (.5, 1, 2, 4, 8, 15, 30):
        g = ab.translate([0, -piv[0], -piv[1]]).rotate([-a_, 0, 0]).translate([0, piv[0], piv[1]])
        o = min((round(v(g.translate(list(ny * (pos[0] + i) + nz * (pos[1] + j))), C), 2), abs(i) + abs(j), pos[0] + i, pos[1] + j) for i in np.arange(-1, 2.6, .5) for j in np.arange(0, 2.1, .5))
        pos = o[2:]; print(f"{a_}°: {o[0]} {pos}", end=" · ")
    print()
