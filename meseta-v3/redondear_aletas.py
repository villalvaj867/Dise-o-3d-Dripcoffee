"""Meseta v3 — punta de aleta redondeada en planta (corrige las gotas de las esquinas).

Problema (impresión real, capa 0,08): gotas con pelillos en la esquina exterior de cada aleta,
justo donde la cara de cama (texturizada) da paso al chaflán de 45° de la punta, y algunas en los
quiebres del chaflán. La punta de la aleta era un rectángulo de 2 mm con dos esquinas de 90°: en las
primeras capas el perímetro exterior gira 90° dos veces sobre un voladizo de 45°, sin ventilador
(capas 1-3) y a 245 °C la primera capa; la esquina se abomba, se riza y la boquilla la arrastra.

Cambio: la nariz de cada aleta pasa a ser un semicírculo de r = 1 mm (media aleta) en toda su altura.
El perímetro ya no tiene esquinas en la punta (arco continuo), el chaflán de 45° se convierte en una
superficie cónica de 45° sin aristas, y el borde que toca el filtro queda romo.
Cerca del anillo inferior (z de impresión 30 -> 33,6 mm) el radio baja a 0 para no tocar el anillo
ni crear voladizos: ahí la punta vuelve a ser la original.

No se toca nada más: rosca, núcleo, corona, rendijas y el resto de la aleta quedan con sus vértices.

Uso: python3 meseta-v3/redondear_aletas.py proyecto_in.3mf proyecto_out.3mf stl_salida.stl
     (reemplaza la malla del cuerpo en todos los objetos de cuerpo del proyecto: placas 2 y 3)
"""
import re, sys, zipfile
from pathlib import Path
import numpy as np, trimesh, manifold3d as m3d

# Perfil de la punta de la aleta (medido en la malla, z de impresión desde la cama):
# (z, desplazamiento radial de la punta respecto a la punta en z=1,5)
Z_A, Z_B = 1.5, 4.5                        # fin del chaflán, fin del tramo vertical
PEND = None                                # mm radiales por mm de z del borde inclinado: se mide en la malla
Z_TAPER0, Z_TAPER1 = 30.0, 33.6            # el radio baja de 1 a 0 antes de llegar al anillo (z 34,2)
N_ARCO = 32                                # segmentos por cuarto de círculo


def s_punta(z):
    if z <= Z_A:
        return z - Z_A                     # chaflán 45° (en z=0 la punta está 1,5 mm más adentro)
    if z <= Z_B:
        return 0.0
    return (z - Z_B) * PEND


def rho(z, h):
    if z <= Z_TAPER0:
        return h
    return max(h * (Z_TAPER1 - z) / (Z_TAPER1 - Z_TAPER0), 1e-3)


def leer_obj(xml):
    v = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', xml), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml), int)
    return v, f


def aletas(v):
    """Marco local de cada aleta a partir de las esquinas de la punta en z = 1,5 (cara vertical)."""
    z0 = v[:, 2].min()
    p = v[np.abs(v[:, 2] - (z0 + Z_A)) < 1e-3][:, :2]
    c = p.mean(0)
    r = np.hypot(*(p - c).T)
    p = np.unique(p[r > r.max() - 0.5].round(5), axis=0)
    c = p.mean(0)
    a = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0])
    p = p[np.argsort(a)]
    a = np.sort(a)
    if a[1] - a[0] > a[2] - a[1]:          # que cada pareja sean las dos esquinas de la misma aleta
        p = np.roll(p, -1, axis=0)
    assert len(p) == 42, f"esperaba 42 esquinas de punta, hay {len(p)}"
    out = []
    for i in range(0, 42, 2):
        c1, c2 = p[i], p[i + 1]
        mid = (c1 + c2) / 2
        u = (c2 - c1) / np.linalg.norm(c2 - c1)
        d = np.array([u[1], -u[0]])
        if d @ (mid - c) < 0:
            d = -d
        out.append((mid, u, d, np.linalg.norm(c2 - c1) / 2))
    return z0, out


def punta_real(man, z, fin):
    """Desplazamiento radial de la punta de la aleta en la sección real a altura z."""
    mid, u, d, h = fin
    pol = np.vstack([np.array(p) for p in man.slice(z).to_polygons()])
    q = pol - mid
    k = np.abs(q @ u) < h + 0.05
    return (q @ d)[k].max()


def seccion(mid, u, d, h, z, sz, r, caja):
    """Puntos 3D de la sección a altura z: rectángulo redondeado (nariz) o caja de corte."""
    st = s_punta(z - sz)
    if caja:
        a = st - r - 0.02                  # solo la zona de las esquinas: nunca toca el anillo ni el núcleo
        pts = [(a, -h - 0.5), (st + 1.0, -h - 0.5), (st + 1.0, h + 0.5), (a, h + 0.5)]
    else:
        pts = [(st - 3.0, -h), (st - 3.0, h)]
        for sg in (1, -1):
            cs, ct = st - r, sg * (h - r)
            ang = np.linspace(0, sg * np.pi / 2, N_ARCO + 1)
            pts += [(cs + r * np.cos(t), ct + r * np.sin(t)) for t in ang]
    return [(*(mid + s * d + t * u), z) for s, t in pts]


def redondear(v, f):
    global PEND
    z0, fins = aletas(v)
    cuerpo = m3d.Manifold(m3d.Mesh(vert_properties=v.astype(np.float32), tri_verts=f.astype(np.uint32)))
    for fin in fins:
        p = (punta_real(cuerpo, z0 + 30, fin) - punta_real(cuerpo, z0 + Z_B, fin)) / (30 - Z_B)
        PEND = p if PEND is None else PEND
        assert abs(p - PEND) < 1e-3, "las aletas no son iguales"
        for zz in (0.0, 0.75, 1.5, 3.0, 4.5, 16.0, 33.6):   # el perfil supuesto coincide con la malla
            err = punta_real(cuerpo, z0 + zz + (1e-3 if zz == 0 else 0), fin) - s_punta(zz)
            assert abs(err) < 0.01, f"perfil de punta distinto en z={zz}: {err:+.3f} mm"
    print(f"  pendiente del borde: {PEND:.4f} mm/mm  ({np.degrees(np.arctan(-PEND)):.2f}° respecto a la vertical)")
    cortes = [z0 - 0.3, z0 + Z_A, z0 + Z_B, z0 + Z_TAPER0, z0 + Z_TAPER0 + 1.2, z0 + Z_TAPER0 + 2.4, z0 + Z_TAPER1]
    T, N = [], []
    for mid, u, d, h in fins:
        for za, zb in zip(cortes[:-1], cortes[1:]):
            ra, rb = rho(za - z0, h), rho(zb - z0, h)
            T.append(m3d.Manifold.hull_points(seccion(mid, u, d, h, za, z0, ra, True) + seccion(mid, u, d, h, zb, z0, rb, True)))
            N.append(m3d.Manifold.hull_points(seccion(mid, u, d, h, za, z0, ra, False) + seccion(mid, u, d, h, zb, z0, rb, False)))
    quitar = m3d.Manifold.batch_boolean(T, m3d.OpType.Add) - m3d.Manifold.batch_boolean(N, m3d.OpType.Add)
    nuevo = cuerpo - quitar
    mm = nuevo.to_mesh()
    return np.asarray(mm.vert_properties)[:, :3].astype(float), np.asarray(mm.tri_verts).astype(int), cuerpo.volume() - nuevo.volume()


def xml_malla(xml, v, f):
    cab = xml[: xml.index("<vertices>")]
    pie = xml[xml.index("</triangles>") + len("</triangles>"):]
    vs = "".join(f'     <vertex x="{a:.6f}" y="{b:.6f}" z="{c:.6f}"/>\n' for a, b, c in v)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in f)
    return f"{cab}<vertices>\n{vs}    </vertices>\n    <triangles>\n{ts}    </triangles>{pie}"


def main(src, dst, stl):
    z = zipfile.ZipFile(src)
    cfg = z.read("Metadata/model_settings.config").decode()
    # objetos de cuerpo: los que el model_settings nombra «meseta_v3_cuerpo» (placas 2 y 3)
    ids = re.findall(r'<object id="(\d+)">\s*<metadata key="name" value="meseta_v3_cuerpo"', cfg)
    modelo = z.read("3D/3dmodel.model").decode()
    rutas = {oid: re.search(rf'<component p:path="/(3D/Objects/[^"]+)" objectid="\d+"[^>]*/>\s*</components>\s*</object>', modelo[modelo.index(f'<object id="{oid}"'):]).group(1) for oid in ids}
    print("objetos de cuerpo:", rutas)
    nuevos, hecho = {}, None
    for oid, ruta in rutas.items():
        xml = z.read(ruta).decode()
        v, f = leer_obj(xml)
        if hecho is None or not np.array_equal(v, hecho[0]):
            v2, f2, dv = redondear(v, f)
            hecho = (v, v2, f2)
            print(f"  {ruta}: {len(f)} -> {len(f2)} triángulos, material quitado {dv:.1f} mm3")
        nuevos[ruta] = xml_malla(xml, hecho[1], hecho[2])
    trimesh.Trimesh(hecho[1], hecho[2], process=False).export(stl)
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as o:
        for it in z.infolist():
            o.writestr(it, nuevos.get(it.filename, z.read(it.filename)))
    print("escrito", dst, "y", stl)


if __name__ == "__main__":
    main(*sys.argv[1:4])
