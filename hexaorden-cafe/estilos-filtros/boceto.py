"""Dibuja un modelo como boceto a tinta y rotulador: líneas de las discontinuidades de normal/profundidad (dos trazos con
pulso) y sombra a marcador. Uso: python3 boceto.py LETRA [azimut elevacion]  → bocetos/LETRA.png"""
import sys, math, tempfile
from pathlib import Path
import numpy as np, bpy
from mathutils import Vector
from scipy import ndimage as nd
from PIL import Image
D = Path(__file__).parent; k = sys.argv[1]; az, el = (float(v) for v in (sys.argv[2:4] or (32, 16))); W, H = 1400, 1500
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; ob = {}
for i, n in enumerate(("panel", "pieza", "papel"), 1):
    bpy.ops.wm.stl_import(filepath=str(D / f"stl/{k}_{n}.stl")); o = bpy.context.object; ob[n] = o; o["id"] = i
# el STL viene con y arriba y z hacia fuera: la cámara se coloca en esos ejes
c = Vector((0, 52, 24)); a, e = math.radians(az), math.radians(el)
v = Vector((-math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam)
cam.data.lens = 85; cam.data.clip_end = 5000; cam.location = c + v * 640; r = Vector((0, 1, 0)).cross(v).normalized(); u = v.cross(r)
from mathutils import Matrix
cam.matrix_world = Matrix(((r.x, u.x, v.x, cam.location.x), (r.y, u.y, v.y, cam.location.y), (r.z, u.z, v.z, cam.location.z), (0, 0, 0, 1)))
sc.camera = cam; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
def emite(tipo, i=0):
    m = bpy.data.materials.new(tipo + str(i)); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new
    out = t.nodes.new("ShaderNodeOutputMaterial"); em = t.nodes.new("ShaderNodeEmission"); L(em.outputs[0], out.inputs[0])
    if tipo == "n":
        g = t.nodes.new("ShaderNodeNewGeometry"); q = t.nodes.new("ShaderNodeVectorMath"); q.operation = "MULTIPLY_ADD"; q.inputs[1].default_value = q.inputs[2].default_value = (.5, .5, .5)
        L(g.outputs["Normal"], q.inputs[0]); L(q.outputs[0], em.inputs[0])
    else:
        g = t.nodes.new("ShaderNodeCameraData"); q = t.nodes.new("ShaderNodeCombineColor"); L(g.outputs["View Z Depth"], q.inputs[0]); q.inputs[1].default_value = i; L(q.outputs[0], em.inputs[0])
    return m
def rinde(mats, n, fondo):
    for (nm, o), m in zip(ob.items(), mats): o.data.materials.clear(); o.data.materials.append(m)
    bg.inputs[0].default_value = (*fondo, 1); sc.cycles.samples = n; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; f = tempfile.mktemp(suffix=".exr"); sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); im.colorspace_settings.name = "Non-Color"; p = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(H, W, 4)[::-1, :, :3]
sc.cycles.pixel_filter_type = "BOX"; sc.cycles.filter_width = .01; sc.cycles.use_denoising = False
N = rinde([emite("n")] * 3, 1, (0, 0, 0)) * 2 - 1; Z = rinde([emite("z", i) for i in (1, 2, 3)], 1, (2000, 0, 0)); ID = np.round(Z[..., 1]); Z = Z[..., 0]
sc.cycles.pixel_filter_type = "BLACKMAN_HARRIS"; sc.cycles.filter_width = 1.5; sc.cycles.use_denoising = True
cl = bpy.data.materials.new("c"); cl.use_nodes = True; cl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.8, .8, .8, 1); cl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1
sol = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sol.data.energy = 2.4; sol.data.angle = .15; sc.collection.objects.link(sol)
sol.rotation_euler = Vector((-.62, 1.0, .85)).to_track_quat("Z", "Y").to_euler(); S = rinde([cl] * 3, 24, (.42, .42, .42)).mean(-1)
# --- líneas
def lineas(dn, dz):
    E = np.zeros((H, W), bool); sil = E.copy()
    for ax in (0, 1):
        sh = lambda q: np.roll(q, -1, ax)
        E |= (N * sh(N)).sum(-1) < dn; s2 = (np.abs(Z + np.roll(Z, -2, ax) - 2 * sh(Z)) > dz) | (ID != sh(ID)); sil |= s2
    return E | sil, sil
E, sil = lineas(.93, 2.2); E[[0, -1]] = 0; E[:, [0, -1]] = 0; sil[[0, -1]] = 0; sil[:, [0, -1]] = 0
rng = np.random.default_rng(sum(map(ord, k))); yy, xx = np.mgrid[0:H, 0:W].astype(float)
def pulso(m, amp, esc, gr):
    dx, dy = (nd.zoom(rng.normal(0, 1, (H // esc + 3, W // esc + 3)), esc, order=3)[:H, :W] * amp for _ in range(2))
    g = nd.gaussian_filter(m.astype(float), gr); return nd.map_coordinates(g / max(g.max(), 1e-6), [yy + dy, xx + dx], order=1)
pie = nd.binary_dilation(ID >= 2, iterations=2)                              # pieza y papel; el panel, solo insinuado
tinta = np.maximum(pulso(E & pie, 1.1, 90, 1.0), .55 * pulso(E & pie, 2.6, 130, .8)); borde = pulso(nd.binary_dilation(sil & pie, iterations=1), 1.1, 90, 1.3)
fon = pulso(E & ~pie, 1.5, 100, .8) * nd.gaussian_filter(nd.binary_dilation(ID == 2, iterations=150).astype(float), 60)
# --- color
C = np.ones((H, W, 3)) * np.array([246, 245, 241]) / 255
g = np.clip(nd.gaussian_filter(rng.normal(0, 1, (H, W)), (1, 14)) * 1.3, -1, 1) * .02                  # veta del marcador
tono = np.select([S > .74, S > .5, S > .27], [.40, .31, .22], .13); tono = nd.gaussian_filter(tono, .9) + g
C = np.where((ID == 2)[..., None], tono[..., None] * np.array([1.0, .99, .965]), C)
pap = np.select([S > .62, S > .34], [1., .93], .82) + g * .6; C = np.where((ID == 3)[..., None], pap[..., None] * np.array([.995, .985, .955]), C)
sombra = (ID == 1) & (S < .45); C = np.where(sombra[..., None], C * .86, C)
luz = pulso(E & nd.binary_erosion(ID == 2, iterations=3), .9, 90, .9)                                    # aristas interiores: lápiz blanco sobre tinta
C = C * (1 - .62 * luz[..., None]) + .62 * luz[..., None] * .86
tm = np.where(ID == 3, tinta, borde)[..., None]; C = C * (1 - np.clip(tm * 1.15, 0, 1)) + np.clip(tm * 1.15, 0, 1) * .09
C = C * (1 - .42 * np.clip(fon, 0, 1)[..., None]) + .42 * np.clip(fon, 0, 1)[..., None] * .45
(D / "bocetos").mkdir(exist_ok=True); Image.fromarray((np.clip(C, 0, 1) * 255).astype("uint8")).save(D / f"bocetos/{k}.png"); print(k, "S", np.percentile(S[ID == 2], [5, 50, 95]).round(2))
