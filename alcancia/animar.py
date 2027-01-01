"""Animación del mecanismo con el recorrido físico grabado por simular.py --grabar.
Uso: python3 animar.py grabacion.npy carpeta_png inicio paso [lado] [muestras]"""
import sys, math, numpy as np, bpy
from pathlib import Path
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import render_producto as rp, escena
from alcancia import *
rec = np.load(sys.argv[1]); out = Path(sys.argv[2]); ini, paso = int(sys.argv[3]), int(sys.argv[4])
lado = int(sys.argv[5]) if len(sys.argv) > 5 else 720; mues = int(sys.argv[6]) if len(sys.argv) > 6 else 16
out.mkdir(parents=True, exist_ok=True); tmp = out / f"stl{ini}"; tmp.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; mats = {}
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # modelo (Y arriba) → escena (Z arriba)


def pon(n, m, sin_bisel=False):
    tm(m).export(tmp / f"{n}.stl"); antes = set(sc.objects); bpy.ops.wm.stl_import(filepath=str(tmp / f"{n}.stl"))
    o = (set(sc.objects) - antes).pop(); o.rotation_mode = "QUATERNION"; o.scale = (.001,) * 3; c = escena.COL[n.split("_")[0]]
    if c not in mats: mats[c] = rp.material(c, c, .38)
    o.data.materials.clear(); o.data.materials.append(mats[c])
    b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method = .15, 2, "ANGLE"
    return o


fijo = Quaternion(C.to_4x4().to_quaternion())
def coloca(o, pos, giro=0.0, q=None):
    o.location = C @ Vector(pos) * .001 + Vector((0, 0, .104)); o.rotation_quaternion = fijo @ (q or Quaternion((0, 0, 1), giro))


for n, m in (("cuerpo", cuerpo()), ("puerta", puerta()), ("puente", puente()), ("escudo", escudo())): coloca(pon(n, m), (0, 0, 0))
cor = pon("corona", corona()); en_ = [(z, a, d, pon(f"engranaje_{z}", engranaje(z, a, d))) for z, a, d in ejes()]
mon = [pon(f"moneda_{i}", cil(MONEDAS[n][0] / 2, -MONEDAS[n][1] / 2, MONEDAS[n][1] / 2, n=96)) for i, n in enumerate(("25 ctvs", "50 ctvs", "1 dolar", "10 ctvs"))]
T = .33
pf = [(-3, 0), (.35, 0)] + [(.35 + 1.5 * math.sin(t), 1.5 - 1.5 * math.cos(t)) for t in np.linspace(.03, math.pi / 2, 40)] + [(1.85, 6)]
me = bpy.data.meshes.new("fondo"); me.from_pydata([(x, y, z) for y, z in pf for x in (-9, 9)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pf) - 1)])
fo = bpy.data.objects.new("fondo", me); bpy.context.collection.objects.link(fo); me.materials.append(rp.material("f", "#E9E8E4", .9, .1))
for p in me.polygons: p.use_smooth = True
cen = Vector((0, -.02, .106)); d = T * 3; k = d * d
rp.area("P", (-d, -d * .9, d * 1.2), 24 * k, T * 2.5, cen); rp.area("R", (d, -d * .9, d * .5), 9 * k, T * 3, cen); rp.area("C", (d * .3, d * 1.0, d * 1.2), 12 * k, T * 1.5, cen)
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Strength"].default_value = .35; sc.world = w
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); cam.data.lens = 85; bpy.context.collection.objects.link(cam); sc.camera = cam
az, el, D_ = math.radians(14), math.radians(13), .66
cam.location = cen + Vector((-math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * D_
cam.rotation_euler = (cen - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.render.engine = "CYCLES"; sc.cycles.samples = mues; sc.cycles.use_denoising = True; sc.render.threads_mode = "FIXED"; sc.render.threads = 2
sc.render.use_persistent_data = True; sc.render.resolution_x = sc.render.resolution_y = lado; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = 1.0
# la corona grabada arranca en rec[0]; el engranaje gira lo mismo × 96/z desde una fase que engrana
for f in range(ini, len(rec), paso):
    t = rec[f, 0]; coloca(cor, (0, 0, 0), t)
    R = -t / math.radians(PASO_C) + 1203 * 0
    for z, a, dd, o in en_: coloca(o, (*pol(dd, a), 0), math.radians(a) - R * 2 * math.pi / z)
    for i, o in enumerate(mon): p = rec[f, 1 + 7 * i:8 + 7 * i]; coloca(o, p[:3], q=Quaternion(p[3:])); o.hide_render = bool(p[1] > 145 or p[2] < -60)
    sc.render.filepath = str(out / f"f{f:04d}.png"); bpy.ops.render.render(write_still=True)
