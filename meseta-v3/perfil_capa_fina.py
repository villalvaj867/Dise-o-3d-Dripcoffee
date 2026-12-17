"""Perfil de capa fina (0,08 mm) para la Meseta v3, sobre el perfil probado de 0,12 mm.

0,08 mm es el mínimo que admite el perfil de la CC2 con boquilla 0,4 (`min_layer_height = 0.08`).
Se cambia SOLO la altura de capa y lo que depende de ella; temperatura, anti-hilos,
ventilador y velocidades quedan como en la prueba v3 que salió bien.

Uso (aquí o en el equipo del usuario):
    python3 meseta-v3/perfil_capa_fina.py  [proyecto_entrada.3mf]  [proyecto_salida.3mf]
Por defecto parte de meseta-v3/Dripcoffee-V60-Meseta-v3-CC2.3mf (placas 2 = prueba x1, 3 = producción x4)
y escribe meseta-v3/Dripcoffee-V60-Meseta-v3-CC2-capa008.3mf, listo para abrir y laminar en ElegooSlicer.
build_project.py importa CAPA_FINA con la opción --fina.
"""
import json
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).parent

CAPA_FINA = {
    "layer_height": "0.08",            # antes 0.12; mínimo del perfil CC2 0.4
    # Mismo grosor físico de pieles que la v3 probada:
    "top_shell_layers": "9",           # 9 × 0,08 = 0,72 mm  (antes 6 × 0,12)
    "bottom_shell_layers": "7",        # 0,2 + 6 × 0,08 = 0,68 mm  (antes 0,2 + 4 × 0,12)
    # El relleno interior (invisible) se imprime cada 2 capas (0,16 mm): recupera parte del tiempo extra
    # sin tocar paredes ni caras vistas, y reduce viajes y retracciones dentro de la pieza.
    "infill_combination": "1",
    "print_settings_id": "Dripcoffee Meseta v3 PETG 0.08 CC2",
    # Se mantiene a propósito: initial_layer_print_height 0.2 (adherencia en PEI texturizado),
    # 230/245 °C, retracción 1,0 @ 40, z-hop 0,2, wipe 1,5, ventilador 40–70 %, planchado.
}


def aplicar(entrada: Path, salida: Path):
    zi = zipfile.ZipFile(entrada)
    cfg = json.loads(zi.read("Metadata/project_settings.config"))
    for k, v in CAPA_FINA.items():
        assert k in cfg, f"clave inexistente en el perfil: {k}"
        antes = cfg[k]
        cfg[k] = v
        print(f"  {k}: {antes} -> {v}")
    min_capa = float(cfg["min_layer_height"][0])
    assert float(CAPA_FINA["layer_height"]) >= min_capa, "por debajo del mínimo de la impresora"
    with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zi.infolist():
            if ".gcode" in it.filename:   # un G-code viejo no corresponde al perfil nuevo
                continue
            d = zi.read(it.filename)
            if it.filename == "Metadata/project_settings.config":
                d = json.dumps(cfg, indent=4).encode()
            zo.writestr(it, d)
    print("proyecto:", salida)


if __name__ == "__main__":
    ent = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "Dripcoffee-V60-Meseta-v3-CC2.3mf"
    sal = Path(sys.argv[2]) if len(sys.argv) > 2 else HERE / "Dripcoffee-V60-Meseta-v3-CC2-capa008.3mf"
    aplicar(ent, sal)
