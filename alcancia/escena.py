"""Exporta el montaje (Z arriba, frente hacia -Y) para scripts/render_producto.py.
Uso: python3 escena.py carpeta [dientes_que_faltan] [--abierta] [--sin pieza,pieza]  → imprime los argumentos del render"""
import sys
from alcancia import *
COL = {"cuerpo": "#26282C", "puerta": "#1B1C1F", "corona": "#F2541B", "puente": "#1B1C1F", "escudo": "#1B1C1F", "llave": "#1B1C1F", "engranaje": "#F3F1EA", "tornillo": "#F3F1EA", "estrella": "#F3F1EA", "moneda": "#C4C3BE"}


def zup(m): return m.transform([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0]])


def exporta(P, dst, extra=""):
    dst = Path(dst); dst.mkdir(parents=True, exist_ok=True); a = []
    for n, p in P.items():
        f = dst / f"{n}.stl"; tm(zup(p)).export(f); a.append((f, COL[n.split("_")[0]]))
    return f"{a[0][0]} SALIDA --color {a[0][1]} " + " ".join(f"--extra {f}:{c}" for f, c in a[1:])


def moneda(n, ang, r=None):
    dm, e = MONEDAS[n]; r = r or R_CASA - dm / 2 - .5
    return cil(dm / 2, W_PL - e - .2, W_PL - .2, n=96).translate([*pol(r, ang), 0])


if __name__ == "__main__":
    R = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2][0] != "-" else 0
    P = montaje(R)
    if "--sin" in sys.argv:
        for n in sys.argv[sys.argv.index("--sin") + 1].split(","): P = {k: v for k, v in P.items() if not k.startswith(n)}
    b0 = -R * PASO_C
    if "--monedas" in sys.argv:
        for n, k in (("25 ctvs", 4), ("50 ctvs", 5), ("10 ctvs", 6), ("1 dolar", 3)):
            an = (b0 + 45 * k) % 360; dm = MONEDAS[n][0]
            P[f"moneda_{k}"] = moneda(n, an, 76 if an < 120 or an > 350 else None)
    if "--despiece" in sys.argv:
        dz = {"llave": 175, "puente": 105, "corona": 62, "engranaje": 62, "puerta": 0, "estrella": -48, "escudo": -82, "tornillo": -25, "cuerpo": -150}
        P = {n: p.translate([0, 0, dz["escudo"] - 30 if n == "tornillo_c" else dz[n.split("_")[0]]]) for n, p in P.items()}
    print(exporta(P, sys.argv[1]))
