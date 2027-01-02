"""Crea un proyecto 3MF de ElegooSlicer (una o varias placas) con piezas STL, heredando el perfil de un 3MF probado.

No inventa ajustes: copia Metadata/project_settings.config del 3MF de referencia tal cual; solo cambia el
color del filamento (metadato de vista previa) si se pide.

Uso:
  python3 herramientas/proyecto_3mf.py referencia.3mf salida.3mf --placa "Nombre" [--color "#111111"] \
      [--ajuste clave=valor ...] [--bloqueador N:bloque.stl ...] pieza.stl@x,y [pieza.stl@x,y ...]
  --ajuste cambia una clave existente del perfil (se avisa de cada cambio); úsalo lo mínimo.
  --perfil ajustes.json cambia de una vez las claves de un perfil de fábrica ya resuelto (ver hexaorden-cafe/juego/perfil_pla.py).
  --bloqueador añade a la pieza N (0 = la primera) un bloqueador de soporte; el STL va en las mismas
    coordenadas que el STL de la pieza (se mueve con ella).
  --modificador N:zona.stl:clave=valor[,clave=valor] cambia ajustes de la pieza N solo dentro de esa malla (mismas coordenadas que su STL).
  --objeto N:clave=valor cambia un ajuste solo para la pieza N (p. ej. enable_support=0).
  Girar una pieza en la cama: pieza.stl@x,y,grados (las piezas repetidas pueden llevar cada una su giro).
  Varias placas: repetir --placa "Nombre" en orden y añadir #P a la pieza (pieza.stl@x,y#2 = placa 2).
  (x, y = centro de la pieza en su cama, mm; la pieza se apoya en z = 0)

Laminar después:
  xvfb-run -a /opt/elegooslicer/squashfs-root/AppRun --slice 1 --outputdir . --export-3mf laminado.3mf salida.3mf
"""
import argparse, json, zipfile
from pathlib import Path
import numpy as np, trimesh

CABECERA = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
            'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
            'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
            'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">\n')


def objeto_malla(oid, m):
    vs = "".join(f'     <vertex x="{a:.6f}" y="{b:.6f}" z="{c:.6f}"/>\n' for a, b, c in m.vertices)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>\n' for a, b, c in m.faces)
    return (f'  <object id="{oid}" type="model">\n   <mesh>\n    <vertices>\n{vs}    </vertices>\n'
            f'    <triangles>\n{ts}    </triangles>\n   </mesh>\n  </object>\n')


def malla_xml(mallas):
    """mallas: [(oid, malla)] — una pieza y sus volúmenes (bloqueadores) en el mismo archivo."""
    return (CABECERA + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            + "".join(objeto_malla(o, m) for o, m in mallas) + ' </resources>\n <build/>\n</model>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("referencia"); ap.add_argument("salida")
    ap.add_argument("--placa", action="append", default=[])
    ap.add_argument("--color", default=None)
    ap.add_argument("--ajuste", action="append", default=[])
    ap.add_argument("--perfil", default=None)
    ap.add_argument("--bloqueador", action="append", default=[])
    ap.add_argument("--modificador", action="append", default=[])
    ap.add_argument("--objeto", action="append", default=[])
    ap.add_argument("piezas", nargs="+")
    a = ap.parse_args()

    ref = zipfile.ZipFile(a.referencia)
    ajustes = json.loads(ref.read("Metadata/project_settings.config"))
    if a.perfil:
        nuevo = json.loads(Path(a.perfil).read_text())
        n = sum(ajustes.get(k) != v for k, v in nuevo.items())
        ajustes.update(nuevo)
        print(f"  perfil {a.perfil}: {n} claves distintas de la referencia")
    if a.color:
        ajustes["filament_colour"] = [a.color] * len(ajustes.get("filament_colour", [a.color]))
    for kv in a.ajuste:
        k, v = kv.split("=", 1)
        assert k in ajustes, f"clave inexistente en el perfil: {k}"
        print(f"  ajuste {k}: {ajustes[k]} -> {v}")
        ajustes[k] = [v] * len(ajustes[k]) if isinstance(ajustes[k], list) else v
    bloq = {}
    for b in a.bloqueador:
        n, ruta_b = b.split(":", 1)
        bloq.setdefault(int(n), []).append(ruta_b)
    modif = {}
    for b in a.modificador:
        n, ruta_b, kvs = b.split(":", 2)
        kvs = [kv.split("=", 1) for kv in kvs.split(",")]
        assert all(k in ajustes for k, _ in kvs), f"clave inexistente en el perfil: {kvs}"
        modif.setdefault(int(n), []).append((ruta_b, kvs))
    por_obj = {}
    for o in a.objeto:
        n, kv = o.split(":", 1)
        k, v = kv.split("=", 1)
        assert k in ajustes, f"clave inexistente en el perfil: {k}"
        por_obj.setdefault(int(n), []).append((k, v))
    placas = a.placa or [""]
    cols = int(np.ceil(np.sqrt(len(placas))))                  # rejilla de placas del slicer: paso 1,2 × 256 mm
    en_placa = [[] for _ in placas]
    archivos, objetos, items, rels, inst = {}, [], [], [], []
    sig = 1
    for k, p in enumerate(a.piezas):
        ruta, pos = p.rsplit("@", 1)
        pos, _, np_ = pos.partition("#")
        ip = int(np_ or 1) - 1
        x, y, *giro = map(float, pos.split(","))
        co, se = (float(np.round(f(np.radians(giro[0] if giro else 0)), 9)) for f in (np.cos, np.sin))
        x += 307.2 * (ip % cols); y -= 307.2 * (ip // cols)
        m = trimesh.load(ruta, process=False)
        m.merge_vertices()                                     # malla indexada (no cambia posiciones)
        c = m.bounds.mean(0)
        mov = [-c[0], -c[1], -m.bounds[0, 2] - m.extents[2] / 2]
        alto = m.extents[2]
        m.apply_translation(mov)                                # centrada, como el slicer
        nombre = Path(ruta).stem
        vols = [(sig, m, "normal_part", nombre, [])]
        for rb, st, kvs in [(r, "support_blocker", []) for r in bloq.get(k, [])] + [(r, "modifier_part", q) for r, q in modif.get(k, [])]:
            mb = trimesh.load(rb, process=False); mb.merge_vertices(); mb.apply_translation(mov)
            vols.append((sig + len(vols), mb, st, Path(rb).stem, kvs))
        oid = sig + len(vols); sig = oid + 1
        f = f"3D/Objects/{nombre}_{oid}.model"
        archivos[f] = malla_xml([(o, mm) for o, mm, *_ in vols])
        objetos.append(f'  <object id="{oid}" type="model">\n   <components>\n' + "".join(
                       f'    <component p:path="/{f}" objectid="{o}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                       for o, *_ in vols) + '   </components>\n  </object>\n')
        items.append(f'  <item objectid="{oid}" transform="{co:g} {se:g} 0 {0 - se:g} {co:g} 0 0 0 1 {x:.4f} {y:.4f} {alto / 2:.6f}" '
                     'printable="1"/>\n')
        rels.append(f' <Relationship Target="/{f}" Id="rel-{k + 1}" '
                    'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
        objetos_cfg = (f'  <object id="{oid}">\n    <metadata key="name" value="{nombre}"/>\n'
                       '    <metadata key="extruder" value="1"/>\n' + "".join(
                       f'    <metadata key="{c}" value="{v}"/>\n' for c, v in por_obj.get(k, [])) + "".join(
                       f'    <part id="{o}" subtype="{st}">\n      <metadata key="name" value="{nm}"/>\n'
                       '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                       f'      <metadata key="source_file" value="{nm}.stl"/>\n'
                       f'      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="{j}"/>\n'
                       + "".join(f'      <metadata key="{c}" value="{v}"/>\n' for c, v in kvs)
                       + '    </part>\n' for j, (o, _, st, nm, kvs) in enumerate(vols)) + '  </object>\n')
        inst.append((objetos_cfg, f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                     f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100 + k}"/>\n'
                     '    </model_instance>\n'))
        en_placa[ip].append(inst[-1][1])

    modelo = (CABECERA + ' <metadata name="Application">ElegooSlicer-1.5.3.5</metadata>\n'
              ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n' + "".join(objetos) +
              ' </resources>\n <build>\n' + "".join(items) + ' </build>\n</model>\n')
    cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(o for o, _ in inst) +
           "".join(f'  <plate>\n    <metadata key="plater_id" value="{n + 1}"/>\n'
           f'    <metadata key="plater_name" value="{nom}"/>\n    <metadata key="locked" value="false"/>\n'
           '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <metadata key="filament_maps" value="1"/>\n'
           '    <metadata key="gcode_file" value=""/>\n' + "".join(en_placa[n]) + '  </plate>\n'
           for n, nom in enumerate(placas)) +
           '  <assemble>\n  </assemble>\n</config>\n')
    with zipfile.ZipFile(a.salida, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ref.read("[Content_Types].xml"))
        z.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n</Relationships>\n')
        z.writestr("3D/3dmodel.model", modelo)
        z.writestr("3D/_rels/3dmodel.model.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
                   + "".join(rels) + '</Relationships>\n')
        for f, x in archivos.items():
            z.writestr(f, x)
        z.writestr("Metadata/project_settings.config", json.dumps(ajustes, indent=4))
        z.writestr("Metadata/model_settings.config", cfg)
    print("proyecto:", a.salida, "·", len(a.piezas), "piezas")


if __name__ == "__main__":
    main()
