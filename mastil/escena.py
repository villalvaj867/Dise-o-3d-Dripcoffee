"""Escena con todos los accesorios (solo para fotos y para comprobar que conviven): pie en la mesa, 3 tramos y cada accesorio en su ranura → stl/uso/acc_*.stl."""
from mastil import *
import subprocess, tempfile
sys.path.insert(0, str(D.parent / "puente-dripper"))
def lee(f): t = trimesh.load(f, process=False); t.merge_vertices(); return Manifold(Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32)))
KA = 11; U = D / "stl/uso"; za = T + PI * (KA + .5) - ZK
M = {"aro": (aro(), KA, 0, ZK), "bandeja": (bandeja(), 14, 88, 12), "cuna": (cuna(), 18, -90, 12), "peine": (peine(), 21, 130, 12)}
puesto = {n: en_mastil(m, k, g, True, zk) for n, (m, k, g, zk) in M.items()}
mas = mastil(3); base = pie(); ve = vector(za + PISO)
p = tempfile.mkdtemp(); subprocess.run([sys.executable, D.parent / "meseta-v3/ensamble_render.py", D.parent / "meseta-v3/stl/meseta_v3_2_cuerpo.stl", p + "/m"], check=True, capture_output=True)
mes = trimesh.load(p + "/m_ensamble_uso.stl", process=False); k, g = 18, -90; z = T + PI * (k + .5) - 12
# la Meseta baja por la cuna hasta que su radio (banda de contacto) toca el hueco cónico de 52,8 a 59 mm
V = mes.vertices; r = np.hypot(V[:, 0], V[:, 1]); q = lambda h: np.interp(h, (0, 6.1), (26.4, 29.5))
dz = max((zz - 0) * 0 + (6.1 - zz if rr > 29.5 else (rr - 26.4) / .508 - zz) for zz, rr in zip(V[:, 2], r) if rr > 26.4 and zz < 40); mes.apply_translation([0, -56, dz])
mes.apply_transform(trimesh.transformations.rotation_matrix(np.radians(g), [0, 0, 1])); mes.apply_translation([0, 0, z]); mes.export(U / "acc_meseta.stl")
t = mes.copy(); hull = Manifold(Mesh(t.convex_hull.vertices.astype(np.float32), t.convex_hull.faces.astype(np.uint32)))
L = dict(vector=une(ve), balanza=balanza(), jarra=jarra()[0], base=base, **{n: une(o) for n, o in puesto.items()}); N = list(L)
ch = [(a, b, round((L[a] ^ L[b]).volume(), 1)) for i, a in enumerate(N) for b in N[i + 1:] if {a, b} != {"vector", "x"}]; print("choques entre piezas:", [c for c in ch if c[2] > .05] or "ninguno")
print("Meseta con el resto:", [(n, round((hull ^ m).volume(), 1)) for n, m in L.items() if n != "cuna" and (hull ^ m).volume() > .05] or "ninguno")
tri(une([base, *mas, *[x for o in puesto.values() for x in o]])).export(U / "acc_todo.stl")
# utensilios del peine: atrezo (cuchara de cata, varilla WDT, brocha)
x = une([cil(3, -70, 14).translate([-29, -35, 0]) + cil(7.5, 5.2, 22).translate([-29, -35, 0]), cil(3, -85, 5).translate([0, -35, 0]) + cil(5.5, 5.2, 34).translate([0, -35, 0]), cil(4, -75, 5).translate([29, -35, 0]) + cil(6.6, 5.2, 40).translate([29, -35, 0])])
tri(x.rotate([0, 0, 130]).translate([0, 0, T + PI * 21.5 - 12])).export(U / "acc_utensilios.stl")
import puente as P; dr = P.atrezo(0.0, 0.0)["dripper"]; b = dr.bounding_box(); print("dripper V60 de atrezo:", [round(v, 1) for v in b])
tri(une([silla(), *mastil(), *en_mastil(aro(), KA), disco().translate([0, -BR, za + PISO])])).export(U / "v60_soporte.stl"); tri(dr.translate([0, -BR, za + PISO + LAB + 1.0])).export(U / "v60_dripper.stl")
