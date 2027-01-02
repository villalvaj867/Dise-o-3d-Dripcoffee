"""Perfil RÁPIDO (uso interno): proceso «0.20mm Standard» y filamento de fábrica de ElegooSlicer para la CC2, a velocidad de fábrica.
Uso: python3 perfil_rapido.py "Elegoo PLA @ECC2" salida.json"""
import json, sys, zipfile
from pathlib import Path
B = Path("/opt/elegooslicer/squashfs-root/resources/profiles/Elegoo")
IDX = {}
for f in B.rglob("*.json"):
    d = json.loads(f.read_text())
    if isinstance(d, dict) and "name" in d: IDX[(d.get("type"), d["name"])] = d


def res(t, n):
    d = IDX[(t, n)]; r = res(t, d["inherits"]) if d.get("inherits") else {}
    return {**r, **d}


MEJORAS = {"wall_generator": "arachne", "seam_position": "back", "enable_prime_tower": "0", "enable_support": "0", "reduce_crossing_wall": "0",
           "gap_fill_target": "nowhere", "ensure_vertical_shell_thickness": "none", "minimum_sparse_infill_area": "0", "ironing_type": "no ironing"}


def main(filamento, salida, proceso="0.20mm Standard"):
    base = json.loads(zipfile.ZipFile(Path(__file__).parents[1] / "orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf").read("Metadata/project_settings.config"))
    nop = {"name", "type", "from", "inherits", "instantiation", "setting_id", "filament_id", "compatible_printers", "compatible_prints", "version", "is_custom_defined",
           "printer_settings_id", "best_object_pos", "thumbnails"}
    out = {}
    for t, n in (("machine", "Elegoo Centauri Carbon 2 0.4 nozzle"), ("process", proceso + " @Elegoo CC2 0.4 nozzle"), ("filament", filamento)):
        for k, v in res(t, n).items():
            if k in nop or k not in base: continue
            if isinstance(base[k], list) and not isinstance(v, list): v = [v] * max(1, len(base[k]))
            if isinstance(v, list) and not isinstance(base[k], list): v = v[0]
            out[k] = v
    out.update(MEJORAS)
    out["filament_settings_id"] = [filamento]
    out["print_settings_id"] = "Alcancia_rapido_" + filamento.split(" @")[0].replace(" ", "_")
    Path(salida).write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(len(out), "claves →", salida)
    for k in ("layer_height", "nozzle_temperature", "textured_plate_temp", "retraction_length", "z_hop", "filament_max_volumetric_speed", "curr_bed_type", "ironing_type", "enable_overhang_speed", "sparse_infill_pattern"):
        print("  ", k, "base", base.get(k), "→", out.get(k, "(sin cambio)"))


main(*sys.argv[1:3])
