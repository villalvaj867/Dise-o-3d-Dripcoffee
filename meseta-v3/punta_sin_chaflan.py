"""Meseta v3.2 — nariz de aleta recta desde la cama (sin chaflán de 45° en la punta).

Problema (2 impresiones reales a capa 0,08): v3 (punta cuadrada) y v3.1 (punta redonda) dejan la
misma marca en el mismo sitio: una gota con pelillos justo arriba del chaflán de 45° de la punta
(z de impresión ≈ 1-2 mm). El resto de la punta (tramo vertical e inclinado) sale limpio.
El G-code en la punta es una pared continua sin retracciones, viajes ni costuras: la única cosa
distinta en esa altura es que la nariz crece hacia fuera 0,08 mm por capa durante 18 capas, sobre el
voladizo, cerca de la cama caliente y con el ventilador al 40 % (apagado en las capas 1-3). El borde
del voladizo se riza un poco, se acumula hasta el final del chaflán y la boquilla lo arrastra.

Cambio: en la punta de las 21 aletas, de z 0 a z 1,5 la nariz es la misma que en z 1,5 (semicírculo
r 1 mm), así que la punta es vertical desde la cama hasta z 4,5 y no hay ningún voladizo en ella.
El resto queda igual: aletas, rosca, núcleo, corona y la nariz redonda de la v3.1.
Efecto en uso: la arista superior exterior de cada aleta queda viva (sin el bisel de 1,5 mm).
La banda que presiona el filtro (Ø40 -> Ø75) no cambia.

Uso: python3 meseta-v3/punta_sin_chaflan.py proyecto_v3_1.3mf proyecto_out.3mf stl_salida.stl
"""
import sys
import numpy as np, manifold3d as m3d

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import redondear_aletas as ra   # mismo lector/escritor de 3MF y mismo marco de aleta

R_NARIZ = 1.0
EXTRA_Z = 0.4                  # el bloque añadido sube un poco dentro del tramo vertical (forma idéntica)


def nariz(mid, u, d, h, z):
    """Sección de la nariz redonda (como la de la v3.1 en el tramo vertical, s = 0) a altura z."""
    st, r = 0.0, R_NARIZ
    pts = [(st - 2.5, -h), (st - 2.5, h)]
    for sg in (1, -1):
        cs, ct = st - r, sg * (h - r)
        ang = np.linspace(0, sg * np.pi / 2, ra.N_ARCO + 1)
        pts += [(cs + r * np.cos(t), ct + r * np.sin(t)) for t in ang]
    return [(*(mid + s * d + t * u), z) for s, t in pts]


REF = "meseta-v3/Dripcoffee-V60-Meseta-v3-CC2-capa008.3mf"   # v3 original: esquinas vivas para el marco


def marco_v3(v):
    """Marco de cada aleta tomado de la malla v3 original (misma posición): la v3.1 ya no tiene esquinas."""
    import zipfile
    z = zipfile.ZipFile(REF)
    for n in z.namelist():
        if n.startswith("3D/Objects/object_"):
            vr, _ = ra.leer_obj(z.read(n).decode())
            if len(vr) and abs(vr[:, 2].min() - v[:, 2].min()) < 1e-3 and np.allclose(np.median(vr, 0), np.median(v, 0), atol=0.5):
                return ra.aletas(vr)
    raise SystemExit("no encuentro la malla v3 de referencia")


def sin_chaflan(v, f):
    z0, fins = marco_v3(v)
    cuerpo = m3d.Manifold(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    # comprobación: es la v3.1 (punta redonda, chaflán de 45° hasta z 1,5)
    for fin in fins:
        for zz, esperado in ((0.001, -1.499), (0.75, -0.75), (2.0, 0.0), (4.0, 0.0)):
            err = ra.punta_real(cuerpo, z0 + zz, fin) - esperado
            assert abs(err) < 0.02, f"no es la punta de la v3.1 en z={zz}: {err:+.3f}"
    bloques = [m3d.Manifold.hull_points(nariz(*fin, z0) + nariz(*fin, z0 + ra.Z_A + EXTRA_Z)) for fin in fins]
    nuevo = cuerpo + m3d.Manifold.batch_boolean(bloques, m3d.OpType.Add)
    for fin in fins:                               # la punta ya es vertical desde la cama
        for zz in (0.001, 0.75, 1.5, 3.0):
            err = ra.punta_real(nuevo, z0 + zz, fin)
            assert abs(err) < 0.02, f"punta no vertical en z={zz}: {err:+.3f}"
    mm = nuevo.to_mesh()
    return np.asarray(mm.vert_properties)[:, :3].astype(float), np.asarray(mm.tri_verts).astype(int), cuerpo.volume() - nuevo.volume()


if __name__ == "__main__":
    ra.redondear = sin_chaflan                      # mismo flujo de 3MF, otra operación sobre la malla
    ra.main(*sys.argv[1:4])
