"""Comprueba el mecanismo de la alcancía con volúmenes de choque (mm³). Uso: python3 comprobar.py"""
import itertools, random
from alcancia import *
P = montaje(0)
FIJAS = ["puerta", "corona", "puente", "estrella", "escudo", "tornillo_c"] + [f"engranaje_{z}" for z, *_ in ENG] + [f"tornillo_{z}" for z, *_ in ENG]
v = lambda a, b: (a ^ b).volume()


def giro_mec(R):
    q = dict(P); q["corona"] = P["corona"].rotate([0, 0, -R * PASO_C])
    for z, a, d in ejes(): q[f"engranaje_{z}"] = en(G[z].rotate([0, 0, -R * 360 / z]), d, a)
    return q


G = {z: engranaje(z, a, d) for z, a, d in ejes()}


def flexion(r, tope):
    """Deformada de un brazo empotrado en r 14 y empujado en R_G, con «tope» en el punto de empuje."""
    a = R_G - 14; x = np.clip(r - 14, 0, None)
    return tope * np.where(x < a, x**2 * (3 * a - x), a**2 * (3 * x - a)) / (2 * a**3)


print("1. Choques entre piezas montadas y cerradas (rosca: contacto normal)")
for a, b in itertools.combinations(["cuerpo"] + FIJAS, 2):
    c = v(P[a], P[b])
    if "tornillo" in b and c > .01:            # un tornillo puesto gira hasta su paso: se busca el ángulo sin roce
        z = b.split("_")[1]; p = (0, 0) if z == "c" else next(pol(d, an) for q, an, d in ejes() if str(q) == z)
        c = min(v(P[a], P[b].translate([-p[0], -p[1], 0]).rotate([0, 0, g]).translate([p[0], p[1], 0])) for g in range(0, 360, 12))
    if c > .01: print(f"   {a} / {b}: {c:.2f}")
print("2. Engrane en 24 posiciones (peor caso)")
peor = {}
for R in np.linspace(0, 12, 24, endpoint=False) + .013:
    q = giro_mec(R + random.randrange(5000) * 12)
    for z, *_ in ENG:
        for o in ("corona", "puente", "puerta"): peor[z, o] = max(peor.get((z, o), 0), v(q[f"engranaje_{z}"], q[o]))
    for o in ("puente", "puerta"): peor["corona", o] = max(peor.get(("corona", o), 0), v(q["corona"], q[o]))
    for (z1, *_), (z2, *_) in itertools.combinations(ENG, 2): peor[z1, z2] = max(peor.get((z1, z2), 0), v(q[f"engranaje_{z1}"], q[f"engranaje_{z2}"]))
print("   ", {k: round(x, 3) for k, x in peor.items() if x > .001} or "0 en todos")
print("3. Llave")
K = P["llave"]
print("    alineados:", {n: round(v(K, P[n]), 2) for n in FIJAS if n != "estrella" and v(K, P[n]) > .005} or "entra sin tocar", "· empuja los brazos:", round(v(K, P["estrella"]), 1))
tol = {}
for z, a, d in ejes():
    for s in (1, -1):
        for R in np.arange(.02, 1, .02):
            if v(K, en(G[z].rotate([0, 0, -s * R * 360 / z]), d, a)) > .01: break
        tol[z] = max(tol.get(z, 0), R)
print("    holgura en dientes antes de que un engranaje la bloquee:", {z: round(x, 2) for z, x in tol.items()}, "(< 0,5 → alineación única en todo el ciclo)")
N = np.prod([z for z, *_ in ENG]); print(f"    ciclo {N} dientes = {N/ZC:.0f} vueltas = {N/12:.0f} bolsillos")
print("    sin alinear, choque mínimo en 200 posiciones al azar:", round(min(sum(v(K, en(G[z].rotate([0, 0, -R * 360 / z]), d, a)) for z, a, d in ejes()) for R in random.sample(range(2, N - 2), 200)), 1), "mm³")
print("4. Abrir con la llave puesta")
tope = EMPUJE - .1
E = P["estrella"].warp_batch(lambda p: np.c_[p[:, :2], p[:, 2] - flexion(np.hypot(p[:, 0], p[:, 1]), tope)])
print(f"    la punta del brazo retrocede {flexion(np.array([92.]), tope)[0]:.1f} mm; roce llave/brazo {v(K, E):.2f}, brazo/escudo {v(E, P['escudo']):.2f}, brazo/puerta {v(E, P['puerta']):.2f}")
L = 92 - 14; a_ = R_G - 14; I = B_BRAZO * E_BRAZO**3 / 12; F = 3 * 3000 * I * tope / a_**3
print(f"    fuerza por punta ≈ {F:.0f} N, deformación ≈ {100 * 1.5 * tope * E_BRAZO / a_**2:.2f} % (PLA, E 3000 supuesto)")
grupo = [P[n] for n in ("puerta", "escudo")] + [E]
mx = max(sum(v(P["cuerpo"], g.rotate([0, 0, t])) for g in grupo) for t in np.linspace(0, GIRO, 14))
print(f"    girar {GIRO:.1f}°: choque máx. {mx:.3f};", end=" ")
mx = max(sum(v(P["cuerpo"], g.rotate([0, 0, GIRO]).translate([0, 0, z])) for g in grupo) for z in np.linspace(0, 40, 21))
print(f"sacar 40 mm: {mx:.3f}")
print("5. Sin la llave")
for t in np.arange(0, 6, .25):
    if v(P["cuerpo"], P["estrella"].rotate([0, 0, t])) > .5: print(f"    el pestillo topa a {t:.2f}° de {GIRO:.1f}°"); break
for z in np.arange(0, 4, .1):
    if v(P["cuerpo"], P["puerta"].translate([0, 0, z])) > 1: print(f"    tirando de frente topa a {z:.1f} mm"); break
print("    hacia dentro topa a", next(z for z in np.arange(0, 4, .1) if v(P["cuerpo"], P["puerta"].translate([0, 0, -z])) > 1), "mm")
# cerrar de golpe: rampa del pestillo
ap = next((t for t in np.arange(GIRO, 0, -.5) if v(P["cuerpo"], P["estrella"].rotate([0, 0, t])) > .01), None)
print(f"    al cerrar, la uña toca la rampa a {ap:.1f}°")
print("6. Monedas: pasa por la ranura, cabe en el bolsillo, no sale por el agujero del dedo, pasa por el conducto")
for n, (dm, e) in MONEDAS.items():
    print(f"    {n:8s} Ø{dm:5.2f} × {e:.2f}  ranura {32.6-dm:5.2f} × {3.3-e:.2f} · bolsillo {2*RB_F-dm:5.2f} × {W_PL-W_WEB-e:.2f} · dedo Ø16,2 {'retiene' if dm > 16.2 else 'ESCAPA'} · conducto {35.2-dm:.2f}")
V = (prisma(contorno(H - PARED, R_ESQ - PARED), W_DET + E_HUECO + E_ESC + .3, FONDO - 3.6) ^ (cil(R_BOCA, W_DET + .6, W_DET + 60.6, R_BOCA + 60) + cil(200, W_DET + 60.5, FONDO)))
lleno = V ^ Manifold.cube([300, 200, 300], True).translate([0, pol(R_B, A_OUT)[1] - 23 - 100, 0])
print(f"7. Bóveda {V.volume()/1e6:.2f} L; hasta la boca del conducto {lleno.volume()/1e6:.2f} L")
for n, (dm, e) in MONEDAS.items():
    vol = np.pi * dm**2 / 4 * e; print(f"    {n:8s} {0.55*lleno.volume()/vol:6.0f}–{0.62*lleno.volume()/vol:6.0f} monedas", end="")
print()
