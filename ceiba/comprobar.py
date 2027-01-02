"""Estabilidad, resistencia, espacio entre llaveros y acomodo en la cama. Uso: python3 comprobar.py"""
from ceiba import *
from shapely import affinity as af
P = perfil()
# --- resistencia: cada línea como viga en su plano, sección más floja entre el tronco y el gancho
for k, (R, Z) in enumerate(GAN):
    pts, zp = linea(k); pts = np.array(pts); L = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; w = ancho(k, L); i = (pts[:, 0] < R) & (pts[:, 1] > zp + 8)
    M = R - pts[i, 0]; W = E * w[i]**2 / 6; seg = np.diff(np.r_[0, L])[i]; I = E * w[i]**3 / 12
    print(f"gancho {k+1}: con 1 kg colgado {9.81*(M/W).max():.0f} MPa en la raíz · con 60 g baja {.06*9.81*(M**2*seg/I).sum()/3000:.1f} mm (E 3000 supuesto)")
# --- estabilidad: todo el peso en un solo lado (3 ramas seguidas = medio árbol, 12 llaveros)
m_arbol, r_ap = .24, R_B - 6
for g in (40, 60, 80):
    x = sum(R * np.cos(np.radians(a)) for a in (-60, 0, 60) for R, _ in GAN) * g / 1000; m = m_arbol + 12 * g / 1000
    print(f"12 llaveros de {g} g en un lado: centro de masa a {x/m:.0f} mm del eje (vuelca a {r_ap:.0f})")
# --- espacio libre: aro Ø28 y figura de 36 mm de ancho, 100 mm de caída
c = [(R * np.cos(a), R * np.sin(a), Z) for a in np.radians(np.arange(6) * 60) for R, Z in GAN]
d = [(np.hypot(a[0] - b[0], a[1] - b[1]), abs(a[2] - b[2])) for i, a in enumerate(c) for b in c[i + 1:]]; print("separación mínima entre ganchos del mismo nivel:", round(min(x for x, z in d if z < 1)), "mm · entre niveles vecinos:", round(min(x for x, z in d if 1 < z < 60)), "mm")
print("altura libre bajo el gancho más bajo:", GAN[0][1], "mm hasta la base ·", "alto total:", round(P.bounds[3] + H_B), "mm · diámetro:", round(2 * P.bounds[2]), "mm")
# --- acomodo: dos ramas al derecho y una de cabeza, encajadas
b = P.bounds; A = af.translate(P, 0, -(b[1] + b[3]) / 2); B = af.rotate(A, 180, origin=(0, 0)); H = []
for X in (A, B):
    a = H[-1] if H else None
    if a is None: H.append(A); X = A
    lo, hi = a.bounds[0] if a else 0, 420
    while hi - lo > .1:
        m = (lo + hi) / 2; ok = all(af.translate(X, m + e, 0).distance(H[-1]) >= 3.5 for e in (0, 15, 30)); lo, hi = (lo, m) if ok else (m, hi)
    H.append(af.translate(X, hi, 0))
u = unary_union(H).bounds; print("3 ramas:", round(u[2] - u[0], 1), "×", round(u[3] - u[1], 1), "· centros:", [(round((h.bounds[0] + h.bounds[2]) / 2 - (u[0] + u[2]) / 2 + 128, 1), g) for h, g in zip(H, (0, 0, 180))], "aire mínimo", round(min(H[i].distance(H[j]) for i in range(3) for j in range(i)), 1))
