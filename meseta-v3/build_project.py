"""Arma el proyecto 3MF de la Meseta v3 y lamina con ElegooSlicer (perfil CC2 0.4 del proyecto original).

Uso:  ../../.venv/bin/python build_project.py          # bandeja texturizada (PEI texturizado)
      ../../.venv/bin/python build_project.py --lisa   # bandeja lisa (Smooth PEI / High Temp Plate)
      ../../.venv/bin/python build_project.py --fina   # capa 0,08 mm (perfil_capa_fina.py); combinable con --lisa
Requiere: meseta_v3_cuerpo.stl y meseta_v3_pomo.stl (de meseta_v3.py).
"""
import json
import re
import sys
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parents[1]
PY = ROOT / ".venv/bin/python"
P3MF = ROOT / ".claude/skills/3d-printing/scripts/project_3mf.py"
SRC = Path.home() / "Downloads/Dripcoffee-V60-Meseta-CC2.3mf"   # proyecto original: perfil CC2 del usuario
SLICER = "/Applications/ElegooSlicer.app/Contents/MacOS/ElegooSlicer"
LISA = "--lisa" in sys.argv
FINA = "--fina" in sys.argv
SUF = ("-LISA" if LISA else "") + ("-CAPA008" if FINA else "")
BED = "High Temp Plate" if LISA else "Textured PEI Plate"   # nombre interno del slicer
OUT = HERE / f"Dripcoffee-V60-Meseta-v3-CC2{SUF}.3mf"
GDIR = HERE / "gcode"
STRIDE = 307.2

PROC = {"layer_height": "0.12", "sparse_infill_density": "15%", "sparse_infill_pattern": "gyroid",
        "top_shell_layers": "6", "bottom_shell_layers": "5", "wall_loops": "3", "wall_generator": "arachne",
        "seam_position": "aligned", "outer_wall_speed": "40", "inner_wall_speed": "60",
        "sparse_infill_speed": "80", "internal_solid_infill_speed": "60", "top_surface_speed": "30",
        "ironing_type": "top", "enable_support": "0",
        "travel_speed": "400", "travel_acceleration": "5000", "reduce_crossing_wall": "1",
        "max_travel_detour_distance": "0", "wipe_on_loops": "1",
        "print_settings_id": "Dripcoffee Meseta v3 PETG 0.12 CC2",
        "curr_bed_type": BED}
if FINA:
    sys.path.insert(0, str(HERE))
    from perfil_capa_fina import CAPA_FINA
    PROC.update(CAPA_FINA)
ARR = {"fan_min_speed": "40", "fan_max_speed": "70", "slow_down_layer_time": "8", "slow_down_min_speed": "20",
       "nozzle_temperature": "230", "nozzle_temperature_initial_layer": "245",
       "retraction_length": "1.0", "retraction_speed": "40", "deretraction_speed": "30",
       "z_hop": "0.2", "wipe": "1", "wipe_distance": "1.5", "retract_before_wipe": "70%",
       "retract_when_changing_layer": "1"}

# centros en la cama (mm); la purga corre por el frente (y~0, x 82-127): todo a >=28 mm del frente
PLATES = {
    2: ("Meseta v3 PRUEBA x1", [("cuerpo", 128, 135), ("pomo", 190, 135)]),
    3: ("Meseta v3 x4", [("cuerpo", 85.5, 100), ("cuerpo", 170.5, 100), ("cuerpo", 85.5, 185),
                         ("cuerpo", 170.5, 185), ("pomo", 68, 40), ("pomo", 108, 40), ("pomo", 148, 40),
                         ("pomo", 188, 40)]),
}
NAMES = {2: "Meseta-v3-PRUEBA-x1-CC2", 3: "Meseta-v3-PRODUCCION-x4-CC2"}


def plate_offset(idx, n_plates):
    """Rejilla de placas del slicer: columnas = ceil(sqrt(n)); filas hacia -y."""
    import math
    cols = math.ceil(math.sqrt(n_plates))
    r, c = divmod(idx - 1, cols)
    return c * STRIDE, -r * STRIDE


def main():
    tmp = Path(tempfile.mkdtemp())
    cur = SRC
    for idx, (name, items) in PLATES.items():
        meshes = [str(HERE / f"meseta_v3_{k}.stl") for k, _, _ in items]
        nxt = tmp / f"p{idx}.3mf"
        subprocess.run([str(PY), "-W", "ignore", str(P3MF), "add-plate", "--project", str(cur), "--mesh", *meshes,
                        "--extruder", "1", "--name", name, "--out", str(nxt)], check=True, capture_output=True)
        cur = nxt
    zi = zipfile.ZipFile(cur)
    model = zi.read("3D/3dmodel.model").decode()
    ids = [int(x) for x in re.findall(r'<item objectid="(\d+)"', model)][1:]  # sin el objeto original (placa 1)
    n_plates = 1 + len(PLATES)
    k = 0
    for idx, (_, items) in PLATES.items():
        ox, oy = plate_offset(idx, n_plates)
        for _, x, y in items:
            oid = ids[k]; k += 1
            model, n = re.subn(rf'(<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 )[-0-9.]+ [-0-9.]+ ',
                               rf"\g<1>{ox + x:.5f} {oy + y:.5f} ", model)
            assert n == 1, oid
    cfg = json.loads(zi.read("Metadata/project_settings.config"))
    for kk, v in PROC.items():
        assert kk in cfg, kk; cfg[kk] = v
    for kk, v in ARR.items():
        assert isinstance(cfg[kk], list), kk; cfg[kk] = [v] * len(cfg[kk])
    zo = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
    for it in zi.infolist():
        if it.filename.startswith("Metadata/plate_1.gcode"):
            continue
        d = zi.read(it.filename)
        if it.filename == "3D/3dmodel.model":
            d = model.encode()
        elif it.filename == "Metadata/project_settings.config":
            d = json.dumps(cfg, indent=4).encode()
        elif it.filename == "Metadata/model_settings.config":
            d = d.replace(b'<metadata key="gcode_file" value="Metadata/plate_1.gcode"/>',
                          b'<metadata key="gcode_file" value=""/>')
        elif it.filename == "Metadata/_rels/model_settings.config.rels" and b"gcode" in d:
            continue
        zo.writestr(it, d)
    zo.close()
    print("proyecto:", OUT.name)
    GDIR.mkdir(exist_ok=True)
    for idx in PLATES:
        sd = tmp / f"s{idx}"; sd.mkdir()
        r = subprocess.run([SLICER, "--slice", str(idx), "--outputdir", str(sd), "--export-3mf", "laminado.3mf",
                            str(OUT)], cwd=sd, capture_output=True)
        g = sd / f"plate_{idx}.gcode"
        if r.returncode or not g.exists():
            raise SystemExit(f"placa {idx}: el laminado fallo (codigo {r.returncode})")
        shutil.copy(g, GDIR / f"{NAMES[idx]}{SUF}.gcode")
        shutil.copy(sd / "laminado.3mf", GDIR / f"{NAMES[idx]}{SUF}-laminado.3mf")
        hdr = {m.group(1): m.group(2) for m in re.finditer(r"^; ([a-z_ ()\[\]]+?) = (.+)$",
                                                           g.read_text(errors="ignore"), re.M)}
        print(f"placa {idx}: {hdr.get('estimated printing time (normal mode)')} | "
              f"{hdr.get('total filament used [g]')} g | boquilla {hdr.get('nozzle_diameter')} | "
              f"{hdr.get('nozzle_temperature')} C | cama {hdr.get('curr_bed_type')} | soportes {g.read_text(errors='ignore').count(';TYPE:Support')}")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
