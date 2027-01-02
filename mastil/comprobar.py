"""Comprobaciones de uso del Mástil (lo que no miran check_pieza.py ni check_limpieza.py). Uso: python3 comprobar.py → también escribe stl/uso/."""
from mastil import *
def vol(a, b): return round((a ^ b).volume(), 2)
KC, KB = 13, 8                                              # ranura del aro: cono sin base · dripper con base (jarra de 95 mm)
cara = lambda k: T + PI * (k + .5) - ZK + HM                # altura de la cara de arriba del aro
sil, pi_, mas = silla(), pie(), mastil(); bal = balanza(); jar, cafe = jarra(); ar = en_mastil(aro_uso(), KC, fase=FA); arb = en_mastil(aro_uso(), KB, fase=FA)
zv, zo = cara(KC) - apoyo_cono(VEC), cara(KC) - apoyo_cono(ORI); ve = vector(zv); D4 = {"Vector sin base": (une(ve), ar), "cono plisado tipo Origami": (origami(zo), ar), "Vector con base": (une(vector(cara(KB), True)), arb), "V60 con base": (v60(cara(KB)), arb)}
print("choques (mm³, deben ser 0):")
print("  silla-balanza", vol(sil, bal), "· silla-tramo", vol(sil, mas[0]), "· tramo-tramo", vol(mas[0], mas[1]), "· tramo-remate", vol(mas[1], mas[2]), "· pie-balanza", vol(pi_, bal), "· pie-tramo", vol(pi_, mas[0]))
print("  aro-mástil", vol(ar[0], une(mas)), "· perilla-manguito", vol(ar[0], ar[1]), "· perilla-mástil", vol(ar[1], une(mas)))
for n, (d, a) in D4.items():
    b = d.bounding_box(); dist = [round(vol(d.translate([0, 0, -e]), a[0]), 1) for e in (0, .5)]
    print(f"  {n}: con el aro {dist[0]} (bajado 0,5 mm: {dist[1]}, > 0 = apoya) · con el mástil {vol(d, une(mas))} · con la jarra {vol(d, jar)} · aro-jarra {vol(une(a), jar)} · pie del dripper {b[2] - 95.2:.1f} mm sobre la jarra")
co = rev([(0, 0)] + [(r, z) for z, r in VEC2] + [(0, VEC2[-1][0])]).translate([0, -BR, cara(KC) - apoyo_cono(VEC2)])
print(f"  Vector sin base, límite ancho: con el aro {vol(co, ar[0])} (bajado 0,5 mm: {vol(co.translate([0, 0, -.5]), ar[0])}) · con el mástil {vol(co, une(mas))} · pie {co.bounding_box()[2] - 95.2:.1f} mm sobre la jarra")
print("  giro del aro con la perilla aflojada ½ vuelta (1 mm):", [vol(ar[1].translate([0, 1, 0]).rotate([0, 0, g]), une(mas)) for g in (0, 45, 90)], "· manguito corrido 5 mm:", vol(ar[0].translate([0, 0, -5]), une(mas)))
r_ = reductor().rotate([0, 180, 0]).translate([0, -BR, cara(KB) + 3]); print("  reductor en el aro", vol(r_, arb[0]), "· bajado 0,5 mm", vol(r_.translate([0, 0, -.5]), arb[0]), "(> 0 = apoya)")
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
zd = zv
def caso(nom, base, apoyo, extra, giro=0):
    R = lambda p: np.array([p[0] * np.cos(np.radians(giro)) - p[1] * np.sin(np.radians(giro)), p[0] * np.sin(np.radians(giro)) + p[1] * np.cos(np.radians(giro)), p[2]])
    ms = [(g(base), cg(base))] + [(g(x), cg(x)) for x in mas] + [(g(x), R(cg(x))) for x in ar] + [(m, R(np.array(c)) if gi else np.array(c)) for m, c, gi in extra]; w, c = centro(ms); d = apoyo.exterior.distance(Point(c[:2])) * (1 if apoyo.contains(Point(c[:2])) else -1)
    print(f"  {nom}: {w:.0f} g · centro a {d:.0f} mm del borde de apoyo · vuelca con {w/1000*9.81*d/(zd+BZ+40):.1f} N empujando el dripper"); return w
fb = box(-54, YB - BY + 6, 54, YB - 6); fp = MultiPoint(np.concatenate(pi_.slice(-BZ + .5).to_polygons())).convex_hull
V = 390 + 60 + 15; vec = (V, (0, -BR, zv + 42), 1); ja = (230, (0, -BR, 30), 0); ag = (250, (0, -BR, 20), 0); ba = (300, (0, YB - 70, -10), 0)
print("vuelco (Vector 390 g + café mojado; jarra 230 g supuesta):")
caso("silla, todo puesto", sil, fb, [vec, ja, ag, ba]); caso("silla, sin jarra", sil, fb, [vec, ba]); caso("silla, sin jarra y aro girado 90°", sil, fb, [vec, ba], 90); caso("silla, sin jarra y aro girado 45°", sil, fb, [vec, ba], 45); caso("silla, con jarra y aro girado 90°", sil, fb, [vec, ja, ag, ba], 90)
caso("pie, Vector lleno", pi_, fp, [vec]); caso("pie, aro girado 45°", pi_, fp, [vec], 45); caso("pie, aro girado 90°", pi_, fp, [vec], 90)
print("  sobre la balanza (silla): soporte %.0f g + Vector 390 + jarra 230 + 300 de agua = %.0f g de 2000" % (sum(g(x) for x in [sil, *mas, *ar]), sum(g(x) for x in [sil, *mas, *ar]) + 920))
U = D / "stl/uso"; ex = lambda n, ms: tri(une(ms)).export(U / f"{n}.stl")
ex("silla", [sil]); ex("pie", [pi_]); ex("mastil", mas); ex("aro", ar); ex("nucleo", [sil, *mas, *ar]); ex("nucleo_pie", [pi_, *mas, *ar])
ex("balanza", [bal]); ex("pantalla", [pantalla()]); ex("vector", [ve[0]]); ex("vector_acero", [ve[1]]); ex("jarra", [jar]); ex("cafe", [cafe]); ex("origami", [D4["cono plisado tipo Origami"][0]])
vb = vector(cara(KB), True); ex("vector_base", [vb[0]]); ex("vector_base_acero", [vb[1]]); ex("v60", [D4["V60 con base"][0]]); ex("nucleo_bajo", [sil, *mas, *arb]); ex("nucleo_solo", [sil, *mas, *ar])
