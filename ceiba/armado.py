"""Simula el armado y el giro: cada pieza recorre su camino sin chocar. Uso: python3 armado.py"""
from ceiba import *
M = montaje(); v = lambda a, b: (a ^ b).volume()
def barrido(nombre, mov, fijos, hs): print(f"{nombre:34s} choque máx. {max(v(M[mov].translate([0, 0, h]), M[f]) for h in hs for f in fijos):.2f} mm³")
barrido("plato baja por el eje", "plato", ["eje"], range(0, 190, 6))
barrido("rama baja a su ranura", "rama_0", ["plato", "eje", "rama_1", "rama_5"], [0, 1, 3, 5, 10, 40, 100, 180])
barrido("araña baja sobre las puntas", "arana", [f"rama_{i}" for i in range(N)] + ["eje"], [0, 1, 2, 4, 6, 10, 20, 40])
print("giro: choque máx.", round(max(v(montaje(g)[a], M["base"]) for g in (7, 23, 41) for a in ("plato", "eje")), 2), "mm³")
p = perfil()
for z in (Z_AR + 2, Z_AR + 9, Z_AR + 17):
    c = p.intersection(box(0, z - .1, 200, z + .1)); print(f"pomo a z {z:.0f}: líneas más cercanas al eje a r {c.bounds[0] if not c.is_empty else 999:.0f} (pomo r 11)")
t = M["tuerca"].bounding_box(); e = M["eje"].bounding_box(); print(f"tuerca: cara de abajo z {t[2]:.1f}; punta del eje z {e[2]:.1f}; fondo de la ranura z {t[2]+1.5:.1f} → {'la moneda ENTRA' if e[2] >= t[2] + 1.5 else 'el eje TAPA la ranura'}; base z {-H_B}")
