"""Extrae las mallas de un 3MF (ElegooSlicer/Orca/Bambu) a STL, sin tocar vértices.

Uso: python3 herramientas/extraer_3mf.py proyecto.3mf carpeta_salida [filtro_nombre]
"""
import re, sys, zipfile
from pathlib import Path
import numpy as np, trimesh

src, out = Path(sys.argv[1]), Path(sys.argv[2]); filtro = sys.argv[3] if len(sys.argv) > 3 else ""
out.mkdir(parents=True, exist_ok=True)
z = zipfile.ZipFile(src)
for n in z.namelist():
    if not (n.startswith("3D/Objects/") and n.endswith(".model")) or filtro not in n:
        continue
    x = z.read(n).decode()
    v = np.array(re.findall(r'<vertex x="([-\d.e]+)" y="([-\d.e]+)" z="([-\d.e]+)"', x), float)
    f = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', x), int)
    m = trimesh.Trimesh(v, f, process=False)
    nombre = Path(n).name.replace(".model", "")
    # "meseta_v3_cuerpo_2" -> "meseta_v3_cuerpo"; "object_4" se conserva (el número es lo único que lo distingue)
    if not re.fullmatch(r"object_\d+", nombre):
        nombre = re.sub(r"_\d+$", "", nombre)
    m.export(out / f"{nombre}.stl")
    print(f"{nombre}.stl  {len(f)} triángulos  estanca={m.is_watertight}  vol={m.volume/1000:.1f} cm3  "
          f"bbox={np.round(m.extents, 1).tolist()} mm")
