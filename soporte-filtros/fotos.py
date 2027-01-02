"""Fotos de estudio para la web (renders con Blender/Cycles): cada escena en 4:5 (2000 × 2500) y 1:1 (2000 × 2000, recorte centrado de la misma toma).
La pieza lleva la textura real de impresión: capas de 0,16 y los escalones del borde. Papel: 100 filtros 02 blancos, dos hojas cada uno.
Uso: python3 soporte-filtros/fotos.py borrador|final salida [escenas...]
"""
import sys, math
from pathlib import Path
import numpy as np, bpy
from mathutils import Vector
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent)); import soporte_filtros as s
CAPA, FONDO = 0.16, "#F2F2F0"
lin = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
# nombre: (filtros, azimut, elevación, ancho visible mm, objetivo mm, diafragma, goteador)
ESC = {"1_principal": (100, -30, 17, 226, (70, 40, 62), 16, 0), "2_vacio": (0, -30, 27, 208, (70, 40, 36), 16, 0), "3_perfil": (100, -74, 7, 200, (70, 46, 61), 16, 0),
       "4_detalle": (100, -38, 24, 92, (112, 18, 33), 22, 0), "5_en_la_barra": (100, -24, 12, 318, (121, 70, 66), 13, 1)}


def objeto(n, V, Fc, mat, suave=None):
    m = bpy.data.meshes.new(n); m.from_pydata(np.asarray(V, float).tolist(), [], np.asarray(Fc).tolist()); m.update(); o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o)
    o.scale = (.001,) * 3; m.materials.append(mat)
    if suave: m.shade_smooth(); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(suave)); o.select_set(False)
    return o


def mat(n, color, rug, esp=.5, extra=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rug
    b.inputs["Specular IOR Level"].default_value = esp
    if extra: extra(t, b)
    return m


def capas(t, b):
    """Normal inclinada por el lomo de cada capa + variación leve de una capa a otra (lo que da el brillo fino del PETG impreso)."""
    N = t.nodes.new; L = t.links.new; c = N("ShaderNodeTexCoord"); x = N("ShaderNodeSeparateXYZ"); L(c.outputs["Object"], x.inputs[0])
    def op(o, a, v=None, v2=None):
        q = N("ShaderNodeMath"); q.operation = o; L(a, q.inputs[0])
        if v is not None: q.inputs[1].default_value = v if not hasattr(v, "links") else 0
        if hasattr(v, "links"): L(v, q.inputs[1])
        return q.outputs[0]
    z = op("DIVIDE", x.outputs["Z"], CAPA); f = op("FRACT", z); k = op("FLOOR", z); w = N("ShaderNodeTexWhiteNoise"); w.noise_dimensions = "1D"; L(k, w.inputs["W"])
    lomo = op("MULTIPLY", op("POWER", op("MULTIPLY", op("SUBTRACT", f, .5), 2.0), 3.0), .55); var = op("MULTIPLY", op("SUBTRACT", w.outputs["Value"], .5), .10); tot = op("ADD", lomo, var)
    v = N("ShaderNodeCombineXYZ"); L(tot, v.inputs["Z"]); g = N("ShaderNodeNewGeometry"); a = N("ShaderNodeVectorMath"); L(g.outputs["Normal"], a.inputs[0]); L(v.outputs[0], a.inputs[1])
    q = N("ShaderNodeVectorMath"); q.operation = "NORMALIZE"; L(a.outputs[0], q.inputs[0]); L(q.outputs[0], b.inputs["Normal"])


def crepe(t, b):
    N = t.nodes.new; L = t.links.new; c = N("ShaderNodeTexCoord"); m = N("ShaderNodeMapping"); m.inputs["Scale"].default_value = (.35, .35, 1.5); L(c.outputs["Object"], m.inputs[0])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.0; n.inputs["Detail"].default_value = 3; L(m.outputs[0], n.inputs["Vector"]); u = N("ShaderNodeBump"); u.inputs["Strength"].default_value = .35; u.inputs["Distance"].default_value = .00012
    L(n.outputs[0], u.inputs["Height"]); L(u.outputs[0], b.inputs["Normal"])


def lamina(P, t):
    """Hoja de grosor t a partir de una rejilla de puntos (a, b, 3)."""
    a, b, _ = P.shape; i = np.arange(a * b).reshape(a, b); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); n = a * b; V = P.reshape(-1, 3); d = np.array([0, t / 2, 0])
    c = np.r_[i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]]; c2 = np.roll(c, -1); return np.vstack([V - d, V + d]), np.vstack([q, q[:, ::-1] + n, np.c_[c, c + n, c2 + n, c2]])


def papel(n=100, paso=.62, R=118.0, semilla=5):
    rng = np.random.default_rng(semilla); Vs, Fs, k = [], [], 0; r, th = np.meshgrid(np.r_[.5, np.linspace(8, 1, 15) * 0 + np.linspace(8, 1, 15), ][:1].tolist() + np.linspace(8, 118, 16).tolist(), np.radians(np.linspace(0, 91, 44)), indexing="ij")
    for i in range(n):
        g = i / 99; y0 = s.F - .25 - i * paso; rr = s.R - s.T; esq = rr - math.sqrt(max(0, rr * rr - max(0, rr - (s.F - y0)) ** 2)); da = math.radians(-abs(rng.normal(0, .28))); rad = r * (1 + rng.normal(0, .0016)); x = 2.6 + esq + abs(rng.normal(0, .35)); ab = .07 + .10 * rng.random()
        X = rad * np.cos(th - da); Z = rad * np.sin(th - da); h = np.clip(Z, 0, None) / 118
        ond = .30 * np.sin(2 * np.pi * (X / 105 + 1.1 * g + .15)) * h + .22 * np.sin(2 * np.pi * (X / 48 + Z / 90 + 2.3 * g)) * h; abre = -6.0 * g ** 1.3 * h ** 1.7
        for q in (-1, 1):
            Y = y0 + abre + ond + q * (.10 + ab * (rad / 118) ** 3); P = np.stack([x + X, Y, s.SUELO + 7.3 + Z], -1); V, Fc = lamina(P, .15); Vs.append(V); Fs.append(Fc + k); k += len(V)
        u, v = np.meshgrid(np.linspace(12, 117, 12), [0., 7.2], indexing="ij"); P = np.stack([x + u, np.full_like(u, y0), s.SUELO + .15 + v], -1); V, Fc = lamina(P, .36); Vs.append(V); Fs.append(Fc + k); k += len(V)
    V = np.vstack(Vs); V[:, 1] += s.K * V[:, 2]; return V, np.vstack(Fs)


def torno(perfil, c, n=160):
    p = np.array(perfil, float); m = len(p); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([c[0] + p[None, :, 0] * np.cos(a)[:, None], c[1] + p[None, :, 0] * np.sin(a)[:, None], c[2] + np.repeat(p[None, :, 1], n, 0)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij"); i2, j2 = (i + 1) % n, (j + 1) % m; return V, np.stack([i * m + j, i2 * m + j, i2 * m + j2, i * m + j2], -1).reshape(-1, 4)


def redondo(pts, r, k=6):
    """Redondea las esquinas de un perfil cerrado."""
    from shapely.geometry import Polygon
    q = Polygon(pts); q = q.buffer(-r * .49, 8).buffer(r * .98, 8).buffer(-r * .49, 8); return np.array(q.exterior.coords)[:-1]


def goteador(c, blanco, papel_m):
    """Gotero cónico genérico de cerámica sobre una taza lisa, con un filtro puesto."""
    objeto("taza", *torno(redondo([(0, 0), (40, 0), (41, 54), (37.5, 54), (36.5, 5), (0, 5)][1:5] + [(0.01, 5), (0.01, 0)], 1.6), c), blanco, 40); z = 54; t = math.tan(math.radians(30)); H = 76
    g = [(9, 0), (47, 0), (47, 4.5), (9 + 4.5 + 6.5 * t, 6.5), (9 + 4.5 + H * t, H), (9 + H * t, H)]; objeto("gotero", *torno(redondo(g, 1.8), (c[0], c[1], c[2] + z)), blanco, 40)
    u = np.linspace(-15.2, 87.5, 30); a = np.linspace(0, 2 * np.pi, 201); U, A = np.meshgrid(u, a, indexing="ij"); Rr = (U + 15.2) * t + .2; Rr = Rr * (1 + .006 * np.sin(3 * A) * (U / 90)) - .9; P = np.stack([c[0] + Rr * np.cos(A), c[1] + Rr * np.sin(A), c[2] + z + U + .9 * np.sin(2 * A + 1) * (U / 90)], -1)
    i = np.arange(P.shape[0] * P.shape[1]).reshape(P.shape[:2]); o = objeto("filtro", P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), papel_m, 60); m = o.modifiers.new("g", "SOLIDIFY"); m.thickness = .22


def luz(n, pos, e, sx, sy, obj):
    d = bpy.data.lights.new(n, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y, d.energy = sx, sy, e; o = bpy.data.objects.new(n, d); bpy.context.collection.objects.link(o); o.location = pos; o.rotation_euler = (Vector(obj) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); return d


def escena(nom, final, sal):
    nf, az, el, ancho, obj, f, got = ESC[nom]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; W, H, mu = (2000, 2500, 72) if final else (480, 600, 40)
    k = s.malla(s.pieza(paso=.25, arco=72, capa=CAPA)); negro = mat("petg", "#1A1A1A", .38, .5, capas); pap = mat("papel", "#F6F3EC", .95, .15, crepe); objeto("pieza", k.vertices, k.faces, negro, 30)
    if nf: objeto("papel", *papel(nf), pap, 30)
    if got: goteador((188, 126, 0), mat("ceramica", "#E9E7E2", .16, .5), pap)
    c = Vector(obj) / 1000; a = math.radians(az); rot = lambda x, y, z: Vector((x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a), z))      # x derecha, y hacia el fondo, vistos desde la cámara
    y = np.r_[np.linspace(-3, .9, 20), .9 + .9 * np.sin(np.linspace(0, np.pi / 2, 40)[1:]), np.full(8, 1.8)]; z = np.r_[np.zeros(20), .9 * (1 - np.cos(np.linspace(0, np.pi / 2, 40)[1:])), np.linspace(1, 4, 8)]; n = len(y)
    V = np.array([[*(rot(x, yy, zz) * 1000)] for x in (-5, 5) for yy, zz in zip(y, z)]); objeto("fondo", V, [[i, i + n, i + n + 1, i + 1] for i in range(n - 1)], mat("fondo", FONDO, .9, .08), 60)
    o = Vector((c.x, c.y, .05)); luz("contra", o + rot(-.70, .60, .80), 13, .9, .9, o); luz("cenital", o + rot(.05, .15, 1.25), 11, 1.3, 1.1, o); luz("canto", o + rot(.85, .30, .50), 6, .35, .9, o)
    luz("frente", o + rot(-1.0, -.62, .24 if nf else .75), 4.0 if nf else 11, .45, .75, o); lf = luz("pared", o + rot(0, .55, 1.9), 20, 3.5, .6, o + rot(0, 1.9, .5))                          # la pared se iguala con el suelo: fondo sin degradado
    w = bpy.data.worlds.new("m"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1); w.node_tree.nodes["Background"].inputs["Strength"].default_value = .30; sc.world = w
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); bpy.context.collection.objects.link(cam); sc.camera = cam; cd.lens, cd.sensor_width, cd.sensor_fit = 100, 36, "HORIZONTAL"; e = math.radians(el); d = ancho / 1000 * 100 / 36
    cam.location = c + rot(0, -math.cos(e) * d, math.sin(e) * d); cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler(); cd.dof.use_dof = True; cd.dof.focus_distance = d * .985 if nom != "4_detalle" else (Vector((.124, .006, .024)) - cam.location).dot((c - cam.location).normalized()); cd.dof.aperture_fstop = f      # detalle: foco en la esquina
    r = sc.render; r.engine = "CYCLES"; cy = sc.cycles; cy.device = "CPU"; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.max_bounces = 6; sc.view_settings.view_transform = "Khronos PBR Neutral"; r.image_settings.file_format = "PNG"
    def saca(w, h, m, p, q=.02): r.resolution_x, r.resolution_y, cy.samples, cy.adaptive_threshold, r.filepath = w, h, m, q, str(p); bpy.ops.render.render(write_still=True); return np.asarray(Image.open(p).convert("RGB"), float) / 255
    sal.mkdir(parents=True, exist_ok=True); p = sal / f"{nom}_4x5.png"                                                       # exposición: el fondo junto al borde de la foto debe quedar en #F2F2F0
    L = lambda v: max(((v + .055) / 1.055) ** 2.4, .01); med = lambda q: L(float(np.median(q.reshape(-1, 3).mean(1))))
    for _ in range(5):
        q = saca(160, 200, 24, sal / f"_{nom}.png", .05); suelo = med(np.r_[q[120:, :8], q[120:, -8:]]); arriba = med(q[:14]); sc.view_settings.exposure += math.log2(L(.945) / suelo) * .8
        if el < 24: lf.energy = float(np.clip(lf.energy * (1 + 1.6 * (L(.925) / L(.945) - arriba / suelo)), 1, 200))
    saca(W, H, mu, p, .03 if final else .05); (sal / f"_{nom}.png").unlink(); im = Image.open(p).convert("RGB"); im.save(p); m = (H - W) // 2; im.crop((0, m, W, m + W)).save(sal / f"{nom}_1x1.png"); print(nom, "exposición %.2f · pared %.0f W · suelo %.3f arriba %.3f (lineal)" % (sc.view_settings.exposure, lf.energy, suelo, arriba), flush=True)


if __name__ == "__main__":
    for n in sys.argv[3:] or ESC: escena(n, sys.argv[1] == "final", Path(sys.argv[2]))
