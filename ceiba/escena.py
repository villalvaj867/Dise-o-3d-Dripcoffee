"""Piezas en posición de uso para scripts/render_producto.py. Uso: python3 escena.py carpeta [--llaveros] [--acento "#FF5A0A"] [--color "#111111"] [--despiece]
Los llaveros son atrezo con medidas supuestas: aro Ø28, caída total ≈ 100 mm."""
from ceiba import *
from shapely import affinity as af
TI, NA, AZ, BL, AC = "#111111", "#FF5A0A", "#1B3FA8", "#F3F2EE", "#9A9B9E"
def toro(R, r, n=48, m=12): a = np.linspace(0, 2 * np.pi, m, endpoint=False); return Manifold.revolve(CrossSection([np.c_[R + r * np.cos(a), r * np.sin(a)]]), n)
def estrella(): a = np.linspace(0, 2 * np.pi, 10, endpoint=False) + np.pi / 2; q = np.where(np.arange(10) % 2, 9, 19); return Polygon(np.c_[q * np.cos(a), q * np.sin(a)]).buffer(1.5)
def formas():                                             # siluetas de viaje, arriba en y = 0
    rr = lambda w, h, c: box(-w / 2 + c, -h + c, w / 2 - c, -c).buffer(c, 12)
    av = unary_union([rr(7, 44, 3.4), Polygon([(-20, -28), (-20, -24), (0, -13), (20, -24), (20, -28), (0, -23)]).buffer(.8), Polygon([(-8, -43), (-8, -40), (0, -35), (8, -40), (8, -43), (0, -40)]).buffer(.8)])
    torre = Polygon([(-2, 0), (2, 0), (4, -18), (7, -32), (14, -48), (7, -48), (3.5, -38), (-3.5, -38), (-7, -48), (-14, -48), (-7, -32), (-4, -18)]).buffer(1)
    monte = Polygon([(0, -2), (10, -20), (14, -15), (23, -34), (-23, -34), (-8, -12)]).buffer(1.5)
    vela = unary_union([Polygon([(1, -2), (1, -30), (18, -30)]).buffer(.9), Polygon([(-2, -8), (-2, -30), (-13, -30)]).buffer(.9), Polygon([(-18, -33), (18, -33), (11, -42), (-11, -42)]).buffer(1), box(-1.4, -34, 1.4, 0)])
    sol = af.translate(estrella(), 0, -20); globo = af.translate(Point(0, 0).buffer(19, 48), 0, -20).difference(unary_union([af.translate(Point(0, 0).buffer(15, 32), 0, -20)]).difference(unary_union([box(-20, -21.3, 20, -18.7), box(-1.3, -40, 1.3, 0), af.translate(af.scale(Point(0, 0).buffer(15, 32).difference(Point(0, 0).buffer(11.5, 32)), .5, 1), 0, -20)])))
    casa = unary_union([Polygon([(0, -2), (17, -16), (-17, -16)]).buffer(1.2), rr(26, 22, 1).buffer(0) if False else box(-12, -36, 12, -15)]); placa_ = rr(24, 46, 5); moneda = af.translate(Point(0, 0).buffer(17, 48), 0, -18); gota = af.translate(Point(0, 0).buffer(15, 48), 0, -30).union(Polygon([(0, -2), (13, -24), (-13, -24)])).buffer(1)
    return [av, torre, monte, vela, sol, globo, casa, placa_, moneda, gota]
def llavero(f, e=3.2):                                    # cuelga de (0,0,0); plano tangencial-vertical, mira hacia fuera (+x)
    aro = toro(14, 1.1).rotate([0, 90, 0]).translate([0, 0, -12.5]); z = -29.5; cad = []
    es = toro(2.9, .75, 20, 8).scale([1.35, 1, 1])
    for i in range(4): cad.append((es.rotate([0, 90, 0]) if i % 2 else es.rotate([0, 90, 0]).rotate([0, 0, 90])).translate([0, 0, z])); z -= 6
    p = cs(f.simplify(.05)).extrude(e).translate([0, 0, -e / 2]).rotate([90, 0, 90]).translate([0, 0, z + 1.5]); return [aro] + cad, [p]
def puestos():                                            # (r, z, ángulo) de los 24 ganchos: el aro apoya en la cara de arriba de la línea
    return [(R, Z + 2.3, i * 360 / N) for i in range(N) for R, Z in GAN]
if __name__ == "__main__":
    a = sys.argv; op = lambda k, d: a[a.index(k) + 1] if k in a else d
    dst = Path(a[1]); dst.mkdir(parents=True, exist_ok=True); c0 = op("--color", TI); ac = op("--acento", c0); w = montaje(); C = {n: (ac if n == "pomo" else c0) for n in w}
    if "--despiece" in a:
        for i in range(N): g = np.radians(i * 60); w[f"rama_{i}"] = w[f"rama_{i}"].translate([34 * np.cos(g), 34 * np.sin(g), 62])
        w["plato"] = w["plato"].translate([0, 0, 30]); w["arana"] = w["arana"].translate([0, 0, 118]); w["pomo"] = w["pomo"].translate([0, 0, 145]); w["eje"] = w["eje"].translate([0, 0, 14]); w["tuerca"] = w["tuerca"].translate([0, 0, -26])
    if "--llaveros" in a:
        F = formas(); r = np.random.default_rng(5); T = [NA, BL, AZ, "#B39256", AC, BL, "#2B2C30", NA, BL, AZ]; met = []; gr = {}
        for k, (R, Z, g) in enumerate(puestos()):
            m, p = llavero(F[(k * 7 + k // 4) % len(F)]); t = T[(k * 3 + k // 4 * 2) % len(T)]; q = lambda m: m.rotate([0, 0, g]).translate([R * np.cos(np.radians(g)), R * np.sin(np.radians(g)), Z]); met += [q(x) for x in m]; gr.setdefault(t, []).append(q(p[0].rotate([0, 0, r.uniform(-35, 35)])))
        w["aros"] = met; C["aros"] = AC
        for i, (t, m) in enumerate(gr.items()): w[f"fig{i}"] = m; C[f"fig{i}"] = t
    s = []
    for n, m in w.items(): f = dst / f"{n}.stl"; trimesh.util.concatenate([tm(x.rotate([0, 0, -12])) for x in (m if isinstance(m, list) else [m])]).export(f); s.append((f, C[n]))
    s.sort(key=lambda x: "base" not in x[0].name); print(s[0][0], "SALIDA --color", s[0][1], " ".join(f"--extra {f}:{c}" for f, c in s[1:]))
