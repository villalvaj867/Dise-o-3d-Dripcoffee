"""Pone un preset DE FÁBRICA de ElegooSlicer (proceso y/o filamento) sobre el perfil de un proyecto 3MF.

No inventa ajustes: resuelve la herencia del preset de fábrica (resources/profiles/Elegoo/...) y copia sus
valores en Metadata/project_settings.config, solo en las claves que ya existen. El resto del proyecto
(impresora CC2, cama, G-code de inicio) queda igual.

Uso:
  python3 herramientas/perfil_fabrica.py proyecto.3mf [--proceso "0.28mm Extra Draft @Elegoo CC2 0.4 nozzle"] \
      [--filamento "Elegoo PLA Basic @ECC2"] [--ajuste clave=valor ...]
"""
import argparse, glob, json, shutil, tempfile, zipfile
from pathlib import Path

PERFILES = Path("/opt/elegooslicer/squashfs-root/resources/profiles/Elegoo")
META = {"name", "inherits", "from", "instantiation", "setting_id", "type", "version", "is_custom_defined",
        "compatible_printers", "compatible_printers_condition", "compatible_prints", "compatible_prints_condition",
        "filament_id", "description"}


def resolver(carpeta, nombre):
    idx = {}
    for f in glob.glob(str(PERFILES / carpeta / "**" / "*.json"), recursive=True):
        try:
            d = json.load(open(f)); idx[d.get("name")] = d
        except Exception:
            pass
    def r(n):
        d = idx[n]; b = dict(r(d["inherits"])) if d.get("inherits") else {}
        b.update(d); return b
    return r(nombre)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proyecto"); ap.add_argument("--proceso"); ap.add_argument("--filamento")
    ap.add_argument("--ajuste", action="append", default=[])
    a = ap.parse_args()
    z = zipfile.ZipFile(a.proyecto)
    cfg = json.loads(z.read("Metadata/project_settings.config"))
    cambios = 0
    for carpeta, nombre, id_clave in [("process", a.proceso, "print_settings_id"),
                                      ("filament", a.filamento, "filament_settings_id")]:
        if not nombre:
            continue
        p = resolver(carpeta, nombre)
        for k, v in p.items():
            if k in META or k not in cfg:
                continue
            if isinstance(cfg[k], list) and isinstance(v, list) and len(v) == 1:
                v = v * len(cfg[k])
            if cfg[k] != v:
                cambios += 1; cfg[k] = v
        cfg[id_clave] = [nombre] * len(cfg[id_clave]) if isinstance(cfg[id_clave], list) else nombre
        print(f"  {carpeta}: {nombre}")
    for kv in a.ajuste:
        k, v = kv.split("=", 1)
        assert k in cfg, f"clave inexistente: {k}"
        print(f"  ajuste {k}: {cfg[k]} -> {v}"); cfg[k] = v; cambios += 1
    tmp = Path(tempfile.mkdtemp()) / "p.3mf"
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as out:
        for it in z.infolist():
            datos = json.dumps(cfg, indent=4).encode() if it.filename == "Metadata/project_settings.config" else z.read(it)
            out.writestr(it, datos)
    z.close(); shutil.move(tmp, a.proyecto)
    print(f"  {cambios} valores cambiados en {a.proyecto}")


if __name__ == "__main__":
    main()
