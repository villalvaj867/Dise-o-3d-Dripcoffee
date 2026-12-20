"""Meseta UFO v3.2 — prensador de filtro para el gotero UFO (cono de 80°), con las mejoras de la V60 v3.2.

El generador paramétrico original (meseta_v3.py / meseta_ufo.py) no está en el repo. Este script
construye la variante UFO a partir de la malla de la V60 v3.2, que ya está probada:

  - NÚCLEO y ROSCA: se copian tal cual de la V60 v3.2 (cilindro r 16,8, z 0-16, con el agujero roscado),
    así que el MISMO pomo sirve en las dos.
  - ALETAS: 21, mismos ángulos y ancho 2 mm, nariz redonda r 1 mm (v3.1) y recta desde la cama, sin
    chaflán (v3.2). Tramo vertical z 0-4,5 y después el borde inclinado 40° (semiángulo del cono UFO),
    paralelo a la pared del gotero.
  - BANDA de contacto Ø72 -> Ø36 (configure(HALF_ANGLE=40, D_LOW=36, D_HIGH=72) del traspaso, §8).
  - ANILLO inferior (arriba en la impresión): rellena las rendijas con un fondo a 40° de la vertical
    (≤ 45°, sin soportes), como la V60; chaflán de 0,8 mm en la punta.

Las cotas que en la V60 v3 se leen de la malla (núcleo 16,8; tramo vertical 4,5; punta justo en la
banda; rendija cerrada 1,5 mm antes del final; fondo a 40°; chaflán 0,8) se repiten aquí.

Uso: python3 meseta-ufo/meseta_ufo.py v3_2.3mf v3_ref.3mf salida.stl
     v3_2.3mf  = meseta-v3/Dripcoffee-V60-Meseta-v3.2-CC2-capa008.3mf (núcleo y rosca)
     v3_ref.3mf = meseta-v3/Dripcoffee-V60-Meseta-v3-CC2-capa008.3mf (marco de las aletas)
"""
import math, re, sys, zipfile
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3d

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "meseta-v3"))
import redondear_aletas as ra

HALF_ANGLE, D_LOW, D_HIGH = 40.0, 36.0, 72.0
R_NUCLEO = 16.8          # radio del núcleo macizo (fondo de las rendijas)
Z_NUCLEO = 16.0          # se copia de la V60 hasta aquí: contiene todo el agujero roscado (acaba en z 15)
Z_VERT = 4.5             # tramo vertical de la punta
SOBRA = 0.0              # la punta de la V60 está justo en la banda (r 37,50 desde el eje)
CIERRE = 1.5             # la rendija se cierra 1,5 mm antes del final (V60: 33,3 de 34,8)
FONDO = 40.0             # ángulo del fondo de rendija respecto a la vertical (≤ 45°)
CHAFLAN = 0.8
R_NARIZ = 1.0
N_ARCO = 24
N_CIRC = 256

PEND = math.tan(math.radians(HALF_ANGLE))          # mm radiales por mm de z
R_TOP = D_HIGH / 2 + SOBRA
Z_BANDA = Z_VERT + (R_TOP - D_LOW / 2) / PEND      # donde el borde llega a Ø36
H = Z_BANDA + CHAFLAN


def r_borde(z):
    return R_TOP if z <= Z_VERT else R_TOP - (z - Z_VERT) * PEND


def malla_3mf(path, objeto):
    z = zipfile.ZipFile(path)
    return ra.leer_obj(z.read(objeto).decode())


def manifold(v, f):
    return m3d.Manifold(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))


def revolucion(perfil):
    """Sólido de revolución de un perfil (r, z) cerrado, eje z."""
    cs = m3d.CrossSection([[(r, z) for r, z in perfil]])
    return m3d.Manifold.revolve(cs, N_CIRC)


def seccion_aleta(c, d, u, h, z, s_punta):
    pts = [(R_NUCLEO - 1.5, -h), (R_NUCLEO - 1.5, h)]
    for sg in (1, -1):
        cs, ct = s_punta - R_NARIZ, sg * (h - R_NARIZ)
        ang = np.linspace(0, sg * np.pi / 2, N_ARCO + 1)
        pts += [(cs + R_NARIZ * np.cos(t), ct + R_NARIZ * np.sin(t)) for t in ang]
    return [(*(c + s * d + t * u), z) for s, t in pts]


def construir(v32, f32, vref):
    z0 = vref[:, 2].min()
    _, fins = ra.aletas(vref)
    mids = np.array([m for m, *_ in fins])
    # centro del eje: el que hace radiales las 21 aletas (mínimos cuadrados sobre las rectas mid + k·d)
    A = np.zeros((2, 2)); b = np.zeros(2)
    for mid, u, d, h in fins:
        P = np.eye(2) - np.outer(d, d); A += P; b += P @ mid
    c = np.linalg.solve(A, b)
    radial = max(abs(float(d[0] * (mid - c)[1] - d[1] * (mid - c)[0])) for mid, u, d, h in fins)
    assert radial < 0.02, f"aletas no radiales respecto al centro: {radial:.3f}"
    print(f"  centro del eje ({c[0]:.3f}, {c[1]:.3f}); punta V60 a r {np.hypot(*(mids - c).T).mean():.2f}")

    # todo en coordenadas centradas: eje en (0,0), cama en z = 0
    v32c = v32 - [c[0], c[1], z0]
    v32m = manifold(v32c, f32)
    cil = m3d.Manifold.cylinder(Z_NUCLEO, R_NUCLEO, R_NUCLEO, N_CIRC)
    nucleo_v60 = v32m ^ cil
    nucleo = nucleo_v60 + m3d.Manifold.cylinder(H - Z_NUCLEO + 0.5, R_NUCLEO, R_NUCLEO, N_CIRC).translate((0, 0, Z_NUCLEO - 0.5))

    aletas = []
    zs = [0.0, Z_VERT, H + 0.5]
    for mid, u, d, h in fins:
        cc = np.zeros(2)
        for za, zb in zip(zs[:-1], zs[1:]):
            aletas.append(m3d.Manifold.hull_points(seccion_aleta(cc, d, u, h, za, r_borde(za))
                                                   + seccion_aleta(cc, d, u, h, zb, r_borde(zb))))
    aletas = m3d.Manifold.batch_boolean(aletas, m3d.OpType.Add)

    # anillo: fondo de rendija a FONDO° de la vertical, que se cierra en z = Z_BANDA + CHAFLAN - CIERRE
    k = 1 / math.tan(math.radians(FONDO))           # dz/dr del fondo
    z_cierre = H - CIERRE
    r_cierre = r_borde(z_cierre)
    z_f0 = z_cierre - k * (r_cierre - R_NUCLEO)
    anillo = revolucion([(R_NUCLEO - 0.5, z_f0 - 0.5 * k), (r_cierre + 0.6, z_cierre + 0.6 * k),
                         (r_cierre + 0.6, H + 1), (R_NUCLEO - 0.5, H + 1)])

    # envolvente: tramo vertical, cono de 40° y chaflán final
    env = revolucion([(0, -1), (R_TOP, -1), (R_TOP, Z_VERT), (r_borde(Z_BANDA), Z_BANDA),
                      (r_borde(Z_BANDA) - CHAFLAN, H), (0, H)])
    cuerpo = (nucleo + aletas + anillo) ^ env
    print(f"  UFO: Ø{2 * R_TOP:.2f} × {H:.2f} mm, banda Ø{D_HIGH:.0f} -> Ø{D_LOW:.0f}, borde {HALF_ANGLE:.0f}°, "
          f"rendija cerrada en z {z_cierre:.2f} (fondo desde z {z_f0:.2f})")
    return cuerpo


def main(p32, pref, salida):
    cfg = zipfile.ZipFile(p32).read("Metadata/model_settings.config").decode()
    oid = re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="meseta_v3_cuerpo"', cfg)[0]
    modelo = zipfile.ZipFile(p32).read("3D/3dmodel.model").decode()
    ruta = re.search(r'<component p:path="/(3D/Objects/[^"]+)"', modelo[modelo.index(f'<object id="{oid}"'):]).group(1)
    v32, f32 = malla_3mf(p32, ruta)
    vref, _ = malla_3mf(pref, ruta)
    assert abs(vref[:, 2].min() - v32[:, 2].min()) < 1e-6
    cuerpo = construir(v32, f32, vref)
    mm = cuerpo.to_mesh()
    v = np.asarray(mm.vert_properties)[:, :3].astype(float); f = np.asarray(mm.tri_verts).astype(int)
    trimesh.Trimesh(v, f, process=False).export(salida)
    print("  escrito", salida, f"volumen {cuerpo.volume() / 1000:.2f} cm3")


if __name__ == "__main__":
    main(*sys.argv[1:4])
