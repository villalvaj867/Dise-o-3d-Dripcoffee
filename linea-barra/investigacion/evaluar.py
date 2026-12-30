"""Matriz del best seller. Cada nota sale de una regla escrita aquí, no de una impresión. Uso: python3 evaluar.py [--csv cat.json]"""
import csv, json, sys, math
from pathlib import Path
import numpy as np
D = Path(__file__).parent
if "--csv" in sys.argv:                          # resumen por modelo desde la clasificación de Printables (2026-12-30)
    S = json.load(open(sys.argv[sys.argv.index("--csv") + 1]))
    with open(D / "printables_cafe_2026-12-30.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("categoria id nombre descargas likes makes publicado licencia url".split())
        for c, v in S.items():
            for x in sorted(v, key=lambda x: -x["downloadCount"]):
                w.writerow([c, x["id"], x["name"], x["downloadCount"], x["likesCount"], x["makesCount"], x["datePublished"][:10],
                            (x.get("license") or {}).get("name", ""), f"https://www.printables.com/model/{x['id']}-{x['slug']}"])
# pieza: descargas en Printables de su categoría, horas y gramos laminados,
#        pago 1-5, afinidad 1-5, contacto 1-5, universal 1-5 (razones al lado)
P = {
 "Valle":   (38530, 4.18, 76.2, 5, 5, 5, 4),   # tiendas con ~180 y ~1100 opiniones a 16-23 $; Hario cerámica 23,50 $ | V60, comprador de la Meseta | no toca café | hay que confirmar 01/02
 "Istmo":   (87890, 1.84, 31.0, 1, 5, 5, 5),   # sin venta comprobada | acompaña a cada bolsa | no toca café | cualquier bolsa hasta 140 mm
 "Surco":   (81258, 3.92, 53.6, 4, 2, 2, 3),   # 2400 opiniones pero a 9 $; con peana 15-16 $ | espresso | toca café molido | agujas compradas aparte
 "Cráter":  (40486, 6.28, 120.7, 3, 2, 5, 2),  # 15-30 $ | espresso | no toca café | depende del portafiltro
 "Cauce":   (35343, 2.02, 34.0, 2, 2, 2, 2),   # sin precio comprobado | espresso | toca café | depende de la cesta
 "Cuenca":  (7441, 1.74, 32.8, 2, 4, 2, 5),    # sin precio comprobado | filtro y espresso | toca grano | universal
 "Estrato": (11128, 9.23, 131.4, 4, 4, 1, 5),  # juegos impresos 32-33 $ | filtro y espresso | guarda grano días | universal
}
PESO = np.array([25, 25, 15, 10, 10, 15]) / 100   # demanda, pago, afinidad, contacto, universal, fabricación
n = list(P); a = np.array([P[k] for k in n], float)
esc = lambda x: 1 + 4 * (np.log(x) - np.log(x).min()) / np.ptp(np.log(x))      # 1-5 en escala logarítmica
M = np.c_[esc(a[:, 0]), a[:, 3:7], 6 - esc(a[:, 1])]
T = M @ PESO * 20
W = np.random.default_rng(1).dirichlet(np.ones(6), 20000); g = np.bincount((M @ W.T).argmax(0), minlength=len(n)) / 200
if __name__ == "__main__":
    print(f"{'':9}demanda pago afinidad contacto universal fabric.  TOTAL  1.º con pesos al azar")
    for i in np.argsort(-T): print(f"{n[i]:9}" + "  ".join(f"{v:6.1f}" for v in M[i]) + f"   {T[i]:5.0f}   {g[i]:5.0f} %")
    s = PESO.copy(); s[1] = 0; print("sin 'pago':", n[int((M @ s).argmax())], "| sin 'afinidad':", n[int((M @ (PESO * [1, 1, 0, 1, 1, 1])).argmax())])
