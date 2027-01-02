"""Comprobaciones de uso del Mástil (lo que no miran check_pieza.py ni check_limpieza.py). Uso: python3 comprobar.py → también escribe stl/uso/."""
from mastil import *
def vol(a, b): return round((a ^ b).volume(), 2)
KA = 11                                                     # ranura del aro para la jarra de 95 mm
sil, pi_, mas = silla(), pie(), mastil(); ar = en_mastil(aro(), KA); za = T + PI * (KA + .5) - ZK; piso_aro = za + PISO
bal = balanza(); ve = vector(piso_aro); jar, cafe = jarra()
print("choques (mm³, deben ser 0):")
print("  silla-balanza", vol(sil, bal), "· silla-tramo", vol(sil, mas[0]), "· tramo-tramo", vol(mas[0], mas[1]), "· tramo-remate", vol(mas[1], mas[2]), "· pie-balanza", vol(pi_, bal), "· pie-tramo", vol(pi_, mas[0]))
print("  aro-mástil", vol(ar[0], une(mas)), "· perilla-manguito", vol(ar[0], ar[1]), "· perilla-mástil", vol(ar[1], une(mas)), "· aro-Vector", vol(ar[0], une(ve)), "· manguito/mástil-Vector", vol(une(mas + ar), une(ve)), "· aro-jarra", vol(une(ar + ve), jar))
print("  giro del aro con la perilla aflojada ½ vuelta (1 mm):", [vol(ar[1].translate([0, 1, 0]).rotate([0, 0, g]), une(mas)) for g in (0, 45, 90)], "· manguito corrido 5 mm:", vol(ar[0].translate([0, 0, 5]), une(mas)))
print("  disco en el aro", vol(en_mastil(disco().translate([0, -BR, PISO]), KA, con=False)[0], ar[0]))
# interruptor y USB-C: un dedo de Ø12 y el enchufe de 12 × 7 deben entrar de lado
dedo = Manifold.cylinder(40, 6, 6, 48).rotate([0, 90, 0]).translate([BX / 2, YB - sum(SW) / 2, -6]); ench = Manifold.cube([40, 13, 7]).translate([-BX / 2 - 40, YB - sum(USB) / 2 - 6.5, -12])
ver = Manifold.cube([BX, 32, 30]).translate([-BX / 2, YB - BY, .5])
for n, b in (("silla", sil), ("pie", pi_)): print(f"  {n}: dedo en el interruptor {vol(b, dedo)} · enchufe USB-C {vol(b, ench)} · tapa la pantalla {vol(b, ver)}")
print("retención: el aro no baja (perilla en ranura):", vol(ar[1].translate([0, 0, -.6]), une(mas)), "· no sube:", vol(ar[1].translate([0, 0, .6]), une(mas)), "· la silla no avanza:", vol(sil.translate([0, -1, 0]), bal), "· no va a los lados:", vol(sil.translate([1, 0, 0]), bal), vol(sil.translate([-1, 0, 0]), bal), "(> 0 = retenido)")
print("silla a la mesa: %.1f mm libres" % (sil.bounding_box()[2] + BZ), "· pie a la balanza: 3.0 mm por lado")
# pesos y vuelco. Masa impresa ≈ 62 % del macizo (piezas pequeñas de 3 paredes); se corrige con el G-code
g = lambda m: m.volume() / 1000 * 1.27 * .62
from shapely.geometry import MultiPoint
def centro(ms): w = sum(a for a, _ in ms); return w, sum(a * np.array(c) for a, c in ms) / w
def cg(m): t = tri(m); return t.center_mass
def caso(nom, base, apoyo, extra, giro=0):
    R = lambda p: np.array([p[0] * np.cos(np.radians(giro)) - p[1] * np.sin(np.radians(giro)), p[0] * np.sin(np.radians(giro)) + p[1] * np.cos(np.radians(giro)), p[2]])
    ms = [(g(base), cg(base))] + [(g(x), cg(x)) for x in mas] + [(g(x), R(cg(x))) for x in ar] + [(m, R(np.array(c)) if gi else np.array(c)) for m, c, gi in extra]; w, c = centro(ms); d = apoyo.exterior.distance(Point(c[:2])) * (1 if apoyo.contains(Point(c[:2])) else -1)
    print(f"  {nom}: {w:.0f} g · centro a {d:.0f} mm del borde de apoyo · vuelca con {w/1000*9.81*d/(piso_aro+BZ+40):.1f} N empujando el dripper"); return w
fb = box(-54, YB - BY + 6, 54, YB - 6); fp = MultiPoint(np.concatenate(pi_.slice(-BZ + .5).to_polygons())).convex_hull
V = 390 + 60 + 15; vec = (V, (0, -BR, piso_aro + 35), 1); ja = (230, (0, -BR, 30), 0); ag = (250, (0, -BR, 20), 0); ba = (300, (0, YB - 70, -10), 0)
print("vuelco (Vector 390 g + café mojado; jarra 230 g supuesta):")
caso("silla, todo puesto", sil, fb, [vec, ja, ag, ba]); caso("silla, sin jarra", sil, fb, [vec, ba]); caso("silla, sin jarra y aro girado 90°", sil, fb, [vec, ba], 90); caso("silla, sin jarra y aro girado 45°", sil, fb, [vec, ba], 45); caso("silla, con jarra y aro girado 90°", sil, fb, [vec, ja, ag, ba], 90)
caso("pie, Vector lleno", pi_, fp, [vec]); caso("pie, aro girado 45°", pi_, fp, [vec], 45); caso("pie, aro girado 90°", pi_, fp, [vec], 90)
print("  sobre la balanza (silla): soporte %.0f g + Vector 390 + jarra 230 + 300 de agua = %.0f g de 2000" % (sum(g(x) for x in [sil, *mas, *ar]), sum(g(x) for x in [sil, *mas, *ar]) + 920))
U = D / "stl/uso"; ex = lambda n, ms: tri(une(ms)).export(U / f"{n}.stl")
ex("silla", [sil]); ex("pie", [pi_]); ex("mastil", mas); ex("aro", ar); ex("nucleo", [sil, *mas, *ar]); ex("nucleo_pie", [pi_, *mas, *ar])
ex("balanza", [bal]); ex("pantalla", [pantalla()]); ex("vector", [ve[0]]); ex("vector_acero", [ve[1]]); ex("jarra", [jar]); ex("cafe", [cafe])
