"""Crea un proyecto 3MF de ElegooSlicer (una placa) con piezas STL, heredando el perfil de un 3MF probado.

No inventa ajustes: copia Metadata/project_settings.config del 3MF de referencia tal cual; solo cambia el
color del filamento (metadato de vista previa) si se pide.

Uso:
  python3 herramientas/proyecto_3mf.py referencia.3mf salida.3mf --placa "Nombre" [--color "#111111"] \
      [--ajuste clave=valor ...] pieza.stl@x,y [pieza.stl@x,y ...]
  --ajuste cambia una clave existente del perfil (se avisa de cada cambio); úsalo lo mínimo.
  --costura pieza.stl:x0,x1,y0,y1  pinta la costura (como en el programa) en las caras exteriores de ese recuadro, en coordenadas del STL
  (x, y = centro de la pieza en la cama, mm; la pieza se apoya en z = 0)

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


def malla_xml(oid, m, costura=None):
    marca = [' paint_seam="4"' if costura is not None and q else '' for q in (costura if costura is not None else np.zeros(len(m.faces), bool))]
    vs = "".join(f'     <vertex x="{a:.6f}" y="{b:.6f}" z="{c:.6f}"/>\n' for a, b, c in m.vertices)
    ts = "".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"{q}/>\n' for (a, b, c), q in zip(m.faces, marca))
    return (CABECERA + ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n'
            f'  <object id="{oid}" type="model">\n   <mesh>\n    <vertices>\n{vs}    </vertices>\n'
            f'    <triangles>\n{ts}    </triangles>\n   </mesh>\n  </object>\n </resources>\n <build/>\n</model>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("referencia"); ap.add_argument("salida")
    ap.add_argument("--placa", default="")
    ap.add_argument("--color", default=None)
    ap.add_argument("--ajuste", action="append", default=[])
    ap.add_argument("--costura", action="append", default=[])
    ap.add_argument("piezas", nargs="+")
    a = ap.parse_args()

    ref = zipfile.ZipFile(a.referencia)
    ajustes = json.loads(ref.read("Metadata/project_settings.config"))
    if a.color:
        ajustes["filament_colour"] = [a.color] * len(ajustes.get("filament_colour", [a.color]))
    for kv in a.ajuste:
        k, v = kv.split("=", 1)
        assert k in ajustes, f"clave inexistente en el perfil: {k}"
        print(f"  ajuste {k}: {ajustes[k]} -> {v}")
        ajustes[k] = v
    archivos, objetos, items, rels, inst = {}, [], [], [], []
    for k, p in enumerate(a.piezas):
        ruta, pos = p.rsplit("@", 1)
        x, y = map(float, pos.split(","))
        m = trimesh.load(ruta, process=False)
        m.merge_vertices()                                     # malla indexada (no cambia posiciones)
        c = m.bounds.mean(0); pinta = None
        for q in a.costura:
            f0, caja = q.rsplit(":", 1)
            if f0 == ruta:
                x0, x1, y0, y1 = map(float, caja.split(",")); t, nn = m.triangles_center, m.face_normals
                pinta = (t[:, 0] > x0) & (t[:, 0] < x1) & (t[:, 1] > y0) & (t[:, 1] < y1) & (np.abs(nn[:, 2]) < .7) & (((t - c)[:, :2] * nn[:, :2]).sum(1) > 0)
                print(f"  costura pintada en {Path(ruta).name}: {pinta.sum()} caras"); assert pinta.any()
        m.apply_translation([-c[0], -c[1], -m.bounds[0, 2] - m.extents[2] / 2])   # centrada, como el slicer
        nombre = Path(ruta).stem
        oid_malla, oid = 2 * k + 1, 2 * k + 2
        f = f"3D/Objects/{nombre}_{oid}.model"
        archivos[f] = malla_xml(oid_malla, m, pinta)
        objetos.append(f'  <object id="{oid}" type="model">\n   <components>\n'
                       f'    <component p:path="/{f}" objectid="{oid_malla}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
                       '   </components>\n  </object>\n')
        items.append(f'  <item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {x:.4f} {y:.4f} {m.extents[2] / 2:.6f}" '
                     'printable="1"/>\n')
        rels.append(f' <Relationship Target="/{f}" Id="rel-{k + 1}" '
                    'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n')
        objetos_cfg = (f'  <object id="{oid}">\n    <metadata key="name" value="{nombre}"/>\n'
                       '    <metadata key="extruder" value="1"/>\n'
                       f'    <part id="{oid_malla}" subtype="normal_part">\n      <metadata key="name" value="{nombre}"/>\n'
                       '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                       f'      <metadata key="source_file" value="{Path(ruta).name}"/>\n'
                       '      <metadata key="source_object_id" value="0"/>\n      <metadata key="source_volume_id" value="0"/>\n'
                       '    </part>\n  </object>\n')
        inst.append((objetos_cfg, f'    <model_instance>\n      <metadata key="object_id" value="{oid}"/>\n'
                     f'      <metadata key="instance_id" value="0"/>\n      <metadata key="identify_id" value="{100 + k}"/>\n'
                     '    </model_instance>\n'))

    modelo = (CABECERA + ' <metadata name="Application">ElegooSlicer-1.5.3.5</metadata>\n'
              ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n <resources>\n' + "".join(objetos) +
              ' </resources>\n <build>\n' + "".join(items) + ' </build>\n</model>\n')
    cfg = ('<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "".join(o for o, _ in inst) +
           '  <plate>\n    <metadata key="plater_id" value="1"/>\n'
           f'    <metadata key="plater_name" value="{a.placa}"/>\n    <metadata key="locked" value="false"/>\n'
           '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n    <metadata key="filament_maps" value="1"/>\n'
           '    <metadata key="gcode_file" value=""/>\n' + "".join(i for _, i in inst) +
           '  </plate>\n  <assemble>\n  </assemble>\n</config>\n')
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
