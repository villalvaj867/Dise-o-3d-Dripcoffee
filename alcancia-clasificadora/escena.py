"""Piezas en posición de uso para scripts/render_producto.py. Uso: python3 escena.py carpeta [--sin a,b] [--monedas] [--abierta]"""
import sys, os
from clasificadora import *
AZ, NE, BL, NA = "#1B3FA8", "#17181B", "#F3F2EE", "#FF5A0A"                                     # los cuatro filamentos disponibles
if os.environ.get("ESQUEMA", "A") == "B": AZ, NE = NE, AZ                                     # B: caja negra y bandeja azul
COL = {"caja": AZ, "cerrojo": AZ, "llave": AZ, "pinonL": AZ, "pinonR": AZ, "engranaje_43": AZ, "placa": BL, "trasera": BL, "tornillo": BL, "paleta": BL, "tapon": BL,
       "bandeja": NE, "puente": NE, "engranaje_37": NE, "engranaje_29": NE, "rueda": NA, "engranaje_41": NA, "manivela": NA, "moneda": "#85878C"}
MET = {1: "#A8512A", 4: "#B8892B"}                                # 1 ctvo cobre, 1 dólar dorado; las demás, plata
color = lambda n: MET.get(int(n[-1]), COL["moneda"]) if n.startswith("moneda") else COL.get(n) or COL[n.split("_")[0]]     # moneda_*_tipo
zup = diestro
def monedas(n=22, sem=3):
    r = np.random.default_rng(sem); o = {}
    for k, (i, f) in enumerate(((3, -130), (0, -102), (4, -75), (5, -47), (2, -20), (5, 36))):                       # en los huecos
        d, e = q.MON[i][1:3]; f = round(f / (360 / q.N_B)) * 360 / q.N_B
        o[f"moneda_h{k}_{i}"] = cil(d / 2, q.W_PL - e - .1, q.W_PL - .1, n=64).translate([*P(q.R0 + d / 2 if abs(f) < 90 else q.R_ARO - 1 - d / 2, f), 0])
    for k in range(n):                                                                       # montón en la bandeja
        i = r.integers(0, 6); d, e = q.MON[i][1:3]; f = 180 + r.uniform(-38, 38); rr = q.R_LAB - 3 - d / 2 - r.uniform(0, 10)
        o[f"moneda_m{k}_{i}"] = Manifold.cylinder(e, d / 2, d / 2, 64).rotate([r.uniform(-25, 25), r.uniform(-25, 25), 0]).translate([*P(rr, f), 4 + 1.1 * k * (1 - abs(f - 180) / 60)])
    return o
if __name__ == "__main__":
    dst = Path(sys.argv[1]); dst.mkdir(parents=True, exist_ok=True); M_ = montaje(1234.0, "--llave" in sys.argv)
    if "--monedas" in sys.argv: M_ |= monedas()
    if "--sin" in sys.argv:
        for n in sys.argv[sys.argv.index("--sin") + 1].split(","): M_ = {k: v for k, v in M_.items() if not k.startswith(n)}
    w = {n: mundo(p) for n, p in M_.items()}
    if "--abierta" in sys.argv:
        pv = fu(-119, W_TR); w = {n: p.translate([0, -pv[0], -pv[1]]).rotate([-62, 0, 0]).translate([0, pv[0] + 3, pv[1] + 4]) for n, p in w.items()}
    w = {"caja": caja()} | w; a = []
    for n, p in w.items(): f = dst / f"{n}.stl"; tm(zup(p)).export(f); a.append(f"{f}:{color(n)}")
    print(a[0][:-8], "SALIDA --color", a[0][-7:], " ".join("--extra " + x for x in a[1:]))
