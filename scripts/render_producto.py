"""Render de presentación de producto (estudio) para piezas STL/3MF.

Uso:
    python3 scripts/render_producto.py pieza.stl salida.png \
        --color "#111111" --acabado mate --fondo "#F2F2F0" --muestras 128
    Piezas de otro color en el mismo sistema de coordenadas (ensambles bicolor):
        --extra blanco.stl:#FFFFFF  (se puede repetir)

Fondo continuo (ciclorama), luz principal suave + contraluz,
cámara en tres cuartos. Pensado para fichas de producto y redes.
"""
import argparse
import math

import bpy
from mathutils import Vector


def hex_rgba(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    # sRGB -> lineal
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (lin(r), lin(g), lin(b), 1.0)


def material(nombre, color, rugosidad, especular=0.5):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = hex_rgba(color)
    bsdf.inputs["Roughness"].default_value = rugosidad
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = especular
    return m


def area(nombre, pos, energia, tam, objetivo):
    d = bpy.data.lights.new(nombre, "AREA")
    d.energy, d.size = energia, tam
    o = bpy.data.objects.new(nombre, d)
    bpy.context.collection.objects.link(o)
    o.location = pos
    o.rotation_euler = (Vector(objetivo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("salida")
    ap.add_argument("--color", default="#111111")  # tinta Dripcoffee
    ap.add_argument("--acabado", choices=["mate", "satin", "brillo"], default="mate")
    ap.add_argument("--fondo", default="#F2F2F0")  # gris cálido Dripcoffee
    ap.add_argument("--muestras", type=int, default=128)
    ap.add_argument("--ancho", type=int, default=1600)
    ap.add_argument("--alto", type=int, default=1600)
    ap.add_argument("--angulo", type=float, default=35, help="azimut de cámara en grados")
    ap.add_argument("--elevacion", type=float, default=28, help="elevación de cámara en grados")
    ap.add_argument("--distancia", type=float, default=3.2, help="distancia de cámara en tamaños de pieza (menor = más grande)")
    ap.add_argument("--exposicion", type=float, default=0.0, help="pasos de exposición (+1 = doble de luz)")
    ap.add_argument("--extra", action="append", default=[], help="otra.stl:#RRGGBB, en las mismas coordenadas")
    a = ap.parse_args()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene

    ext = a.entrada.lower().rsplit(".", 1)[-1]
    if ext == "stl":
        bpy.ops.wm.stl_import(filepath=a.entrada)
    elif ext == "obj":
        bpy.ops.wm.obj_import(filepath=a.entrada)
    elif ext in ("glb", "gltf"):
        bpy.ops.import_scene.gltf(filepath=a.entrada)
    else:
        raise SystemExit(f"Formato no soportado: {ext} (usa STL, OBJ o GLB)")

    piezas = [o for o in sc.objects if o.type == "MESH"]
    color_de = {o.name: a.color for o in piezas}
    for e in a.extra:
        ruta, col = e.rsplit(":", 1)
        antes = set(sc.objects)
        bpy.ops.wm.stl_import(filepath=ruta)
        for o in set(sc.objects) - antes:
            color_de[o.name] = col
            piezas.append(o)
    # STL viene en mm: escalar a metros para que la luz sea coherente
    for o in piezas:
        o.scale = (0.001, 0.001, 0.001)
    bpy.context.view_layer.update()

    pts = [o.matrix_world @ Vector(c) for o in piezas for c in o.bound_box]
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centro = (mn + mx) / 2
    for o in piezas:
        o.location -= Vector((centro.x, centro.y, mn.z))
    tam = max((mx - mn).length, 0.02)
    centro = Vector((0, 0, (mx.z - mn.z) / 2))

    rug = {"mate": 0.62, "satin": 0.38, "brillo": 0.15}[a.acabado]
    mats = {}
    for o in piezas:
        col = color_de[o.name]
        if col not in mats:
            mats[col] = material(f"Pieza {col}", col, rug)
        o.data.materials.clear()
        o.data.materials.append(mats[col])
        for poly in o.data.polygons:
            poly.use_smooth = False
        mod = o.modifiers.new("Bevel", "BEVEL")  # suaviza aristas vivas en el render
        mod.width, mod.segments, mod.limit_method = 0.15, 2, "ANGLE"

    # Ciclorama: suelo plano que se curva hacia arriba detrás de la pieza
    R, L, H = tam * 4, tam * 2, tam * 12   # radio de curva, suelo detrás, altura de pared
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=2, y_subdivisions=96, size=1)
    suelo = bpy.context.object
    for v in suelo.data.vertices:
        t = v.co.y + 0.5                  # 0 (delante) .. 1 (arriba)
        x = v.co.x * tam * 40
        s_len = t * (tam * 20 + L + math.pi / 2 * R + H) - tam * 20  # longitud de arco
        if s_len <= L:
            v.co = (x, s_len, 0)
        elif s_len <= L + math.pi / 2 * R:
            ang = (s_len - L) / R
            v.co = (x, L + R * math.sin(ang), R * (1 - math.cos(ang)))
        else:
            v.co = (x, L + R, R + (s_len - L - math.pi / 2 * R))
    bpy.ops.object.shade_smooth()
    suelo.data.materials.append(material("Fondo", a.fondo, 0.9, 0.1))
    suelo.rotation_euler.z = -math.radians(a.angulo)   # pared siempre opuesta a la cámara

    # Luces (potencia escalada al tamaño de la pieza: ley del inverso del cuadrado)
    d = tam * 3
    k = (d / 1.0) ** 2
    az0 = -math.radians(a.angulo)
    def rot(x, y, z):
        return (x * math.cos(az0) - y * math.sin(az0), x * math.sin(az0) + y * math.cos(az0), z)
    area("Principal", rot(-d, -d * 0.6, d * 1.2), 20 * k, tam * 2.5, centro)
    area("Relleno", rot(d, -d * 0.8, d * 0.5), 5 * k, tam * 3, centro)
    area("Contra", rot(d * 0.3, d * 1.2, d * 1.1), 15 * k, tam * 1.5, centro)

    w = bpy.data.worlds.new("Mundo")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.15
    sc.world = w

    # Cámara (teleobjetivo, poca distorsión, como foto de producto)
    cam_d = bpy.data.cameras.new("Cam")
    cam_d.lens = 85
    cam = bpy.data.objects.new("Cam", cam_d)
    bpy.context.collection.objects.link(cam)
    az, el = math.radians(a.angulo), math.radians(a.elevacion)
    dist = tam * a.distancia
    cam.location = centro + Vector((
        math.sin(az) * math.cos(el) * -dist,
        -math.cos(az) * math.cos(el) * dist,
        math.sin(el) * dist))
    cam.rotation_euler = (centro - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_d.dof.use_dof = True
    cam_d.dof.focus_distance = (centro - cam.location).length
    cam_d.dof.aperture_fstop = 16  # macro: f/16 mantiene toda la pieza nítida
    sc.camera = cam

    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.muestras
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = a.ancho, a.alto
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = a.exposicion
    sc.render.filepath = a.salida
    bpy.ops.render.render(write_still=True)
    print("Render guardado en", a.salida)


if __name__ == "__main__":
    main()
