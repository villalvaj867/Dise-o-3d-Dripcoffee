"""Comprueba el encaje con tableros reales y monta las escenas de render.
Uso: python3 escena.py → tabla de encaje + render/escena_*.stl (kit de pie como en la foto, mueble de 450 × 600 × 300 armado)."""
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3
D = Path(__file__).resolve().parent
from plantilla import P
c, t, f, h = P["canal"], P["pared"], P["fondo"], P["prof"]
L, T = (trimesh.load(D / "stl" / f"{n}.stl", process=False) for n in ("esquinero_L", "conector_T"))
for m in (L, T): m.merge_vertices()
man = lambda m: m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
caja = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
choque = lambda a, b: (man(a) ^ man(b)).volume()


def encaje():
    a = 200
    for g in (15.0, 15.1, 15.3, 15.5):
        z = (f, f + 300)
        casos = {"L, el vertical llega al piso": (L, [caja(0, g, 0, a, *z), caja(g, a, 0, g, *z)]),
                 "L, el vertical va encima": (L, [caja(0, a, 0, g, *z), caja(0, g, g, a, *z)]),
                 "T": (T, [caja(-a, a, 0, g, *z), caja(-g / 2, g / 2, g, a, *z)])}
        print(f"tablero {g:4.1f}: " + " · ".join(f"{n} {sum(choque(p, b) for b in bs):.1f} mm³" for n, (p, bs) in casos.items()))
    # sujeta: con tablero de 15,0, cuánto se mueve hacia dentro antes de tocar, y que no atraviese la placa
    b = caja(0, 15, 0, a, f, f + 300)
    for n, v in (("hacia la pared interior 0,1", (.1, 0, 0)), ("hacia la pared interior 0,2", (.2, 0, 0)), ("hacia la pared interior 0,7", (.7, 0, 0)), ("hacia la pared exterior 0,1", (-.1, 0, 0)), ("contra el fondo 0,1", (0, 0, -.1))):
        q = b.copy(); q.apply_translation(v); print(f"   {n}: {choque(L, q):.1f} mm³")


def ladeo(g):
    """Cuánto cae atrás, a 300 mm, una repisa de grosor g sujeta solo por la T (mayor ángulo sin choque, girando con el mejor apoyo)."""
    def cabe(ang):
        r = np.radians(ang); mejor = 9e9
        for dx in np.linspace(-.6, .6, 25):
            b = caja(-g / 2, g / 2, P["canal"] + t + 1, 200, f, f + 60); b.apply_translation([0, 0, -f]); b.apply_transform(trimesh.transformations.rotation_matrix(r, [0, 1, 0]))
            b.apply_translation([dx - np.sin(r) * 9, 0, f - b.bounds[0][2] + .01]); mejor = min(mejor, choque(T, b))
        return mejor < .05
    a, b = 0., 4.
    for _ in range(9): m = (a + b) / 2; a, b = (m, b) if cabe(m) else (a, m)
    return a


def mapa(m, ejes, sig, o):
    """Lleva la pieza a la escena: eje k de la escena = sig[k] · coordenada ejes[k] + o[k]."""
    M = np.eye(4); M[:3, :3] = 0
    for k in range(3): M[k, ejes[k]] = sig[k]; M[k, 3] = o[k]
    q = m.copy(); q.apply_transform(M); return q


if __name__ == "__main__":
    encaje(); print("ladeo de la repisa en la T:", " · ".join(f"tablero {g}: {ladeo(g):.2f}° = {300 * np.sin(np.radians(ladeo(g))):.1f} mm a 300" for g in (15.0, 15.1))); R = D / "render"; R.mkdir(exist_ok=True)
    pie = lambda m, x, y, g=0: (lambda q: (q.apply_transform(trimesh.transformations.rotation_matrix(np.radians(g), [0, 0, 1])), q.apply_translation([x, y, 0]), q)[2])(mapa(m, (0, 2, 1), (1, -1, 1), (0, 0, t)))
    kit = [pie(L, -128, 62, 8), pie(L, -78, 2, 5), pie(L, -40, 78, 8), pie(L, -14, -62, 5), pie(T, 112, 70, -12), pie(T, 120, -18, -14)]
    trimesh.util.concatenate(kit).export(R / "escena_kit.stl")
    W, H, Z, F, g = 450, 600, 330, 300, 15                       # mueble: ancho, alto, altura de la repisa, fondo
    y = lambda m, e, s, o: mapa(m, e, s, (o[0], -f, o[1]))
    pz = [y(L, (0, 2, 1), (a, 1, b), (0 if a > 0 else W, 0 if b > 0 else H)) for a in (1, -1) for b in (1, -1)]
    pz += [y(T, (1, 2, 0), (a, 1, 1), (0 if a > 0 else W, Z)) for a in (1, -1)]
    tb = [caja(0, W, 0, F, 0, g), caja(0, W, 0, F, H - g, H), caja(0, g, 0, F, g, H - g), caja(W - g, W, 0, F, g, H - g), caja(g, W - g, 0, F, Z - g / 2, Z + g / 2)]
    print("mueble: choque piezas/tableros", round(sum(choque(p, b) for p in pz for b in tb), 2), "mm³")
    trimesh.util.concatenate(pz).export(R / "escena_mueble_piezas.stl"); trimesh.util.concatenate(tb).export(R / "escena_mueble_tableros.stl")
    # detalle: una L con dos tableros cortos, el horizontal a medio entrar
    d = [caja(0, g, 0, 130, f, f + 90), caja(g, 150, 0, g, f + 24, f + 114)]
    gi = lambda m: pie(m, 0, 0)
    gi(L).export(R / "escena_detalle_pieza.stl"); trimesh.util.concatenate([gi(x) for x in d]).export(R / "escena_detalle_tableros.stl")
