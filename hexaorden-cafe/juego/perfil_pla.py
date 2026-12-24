"""Perfil PLA para el juego HexaOrden: los perfiles DE FÁBRICA de ElegooSlicer 1.5.3.5 para la Centauri Carbon 2
(máquina 0.4, proceso y filamento «Elegoo PLA @ECC2») resueltos, más los pocos cambios de MEJORAS.
Uso: python3 perfil_pla.py "0.16mm Optimal" salida.json"""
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


MEJORAS = {                               # lo que se ve va más despacio; lo que no se ve, a velocidad de fábrica
    "outer_wall_speed": "120",            # fábrica 160
    "outer_wall_acceleration": "3000",    # fábrica 5000: menos ondas en las paredes altas y finas
    "top_surface_speed": "120",           # fábrica 200
    "wall_generator": "arachne",          # paredes de 1,3 mm: 3 líneas exactas, sin relleno de huecos
    "seam_position": "back",              # costura hacia la pared
    "reduce_crossing_wall": "1",          # como en el perfil probado: sin viajes que rayen las paredes
    "enable_prime_tower": "0",            # un solo color
    # interior como en el perfil de la cuna (impresa): menos retracciones, sin parches macizos sueltos
    "sparse_infill_pattern": "gyroid", "ensure_vertical_shell_thickness": "none", "minimum_sparse_infill_area": "0", "gap_fill_target": "nowhere",
    "infill_combination": "1",            # relleno cada 2 capas (0,32 ≤ boquilla 0,4), como la Meseta 0,08: −1 h 08 min
    "z_hop": ["0.2"],                     # fábrica 0,4; 0,2 es el del perfil probado
    "enable_support": "1", "support_on_build_plate_only": "1",
}


def main(proceso, salida):
    base = json.loads(zipfile.ZipFile(Path(__file__).parents[2] / "orbita/Dripcoffee-Orbita-NEGRO-CC2.3mf").read("Metadata/project_settings.config"))
    nop = {"name", "type", "from", "inherits", "instantiation", "setting_id", "filament_id", "compatible_printers", "compatible_prints", "version", "is_custom_defined",
           "printer_settings_id", "best_object_pos", "thumbnails"}
    out = {}
    for t, n in (("machine", "Elegoo Centauri Carbon 2 0.4 nozzle"), ("process", proceso + " @Elegoo CC2 0.4 nozzle"), ("filament", "Elegoo PLA @ECC2")):
        for k, v in res(t, n).items():
            if k in nop or k not in base: continue
            if isinstance(base[k], list) and not isinstance(v, list): v = [v] * max(1, len(base[k]))
            if isinstance(v, list) and not isinstance(base[k], list): v = v[0]
            out[k] = v
    out.update(MEJORAS)
    out["filament_settings_id"] = ["Elegoo PLA @ECC2"]
    out["print_settings_id"] = "Dripcoffee_HexaOrden_PLA_" + proceso.split("mm")[0] + "_CC2"
    Path(salida).write_text(json.dumps(out, indent=1, ensure_ascii=False)); print(len(out), "claves →", salida)
    for k in ("layer_height", "nozzle_temperature", "textured_plate_temp", "retraction_length", "z_hop", "filament_max_volumetric_speed", "curr_bed_type", "ironing_type", "enable_overhang_speed", "sparse_infill_pattern"):
        print("  ", k, "base", base.get(k), "→", out.get(k, "(sin cambio)"))


main(*sys.argv[1:3])
