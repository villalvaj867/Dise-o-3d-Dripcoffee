"""Copia un G-code con un nombre que dice todo lo necesario para imprimirlo. Los datos salen del propio G-code, no se escriben a mano.
Uso: python3 nombrar.py plate.gcode carpeta 1de6 COLOR Que-es"""
import re, shutil, subprocess, sys
from pathlib import Path
f, dst, n, color, que = sys.argv[1:]; t = Path(f).read_text(errors="ignore")
v = lambda k: re.search(rf"^; {k} = (.*)", t, re.M)[1].strip().split(",")[0]
tm = re.search(r"estimated printing time \(normal mode\) = (.*)", t)[1]; h, m, s = (int((re.search(rf"(\d+){u}", tm) or [0, 0])[1]) for u in "hms")
m += s >= 30; h, m = h + m // 60, m % 60; g = float(re.search(r"total filament used \[g\] = ([\d.]+)", t)[1])
assert v("curr_bed_type") == "Textured PEI Plate" and v("enable_support") == "0" and v("nozzle_temperature") == v("nozzle_temperature_initial_layer")
d = Path(dst) / (f"{n}_{color}_{v('filament_type')}_{que}_{h}h{m:02d}min_{g:.0f}g_Boq{v('nozzle_temperature')}C_Cama{v('textured_plate_temp')}C_PEI-texturizada_Sin-soportes_CC2-boquilla{v('nozzle_diameter')}.gcode")
shutil.copyfile(f, d); print(d.name, len(d.name), v("filament_colour"))
print("\n".join("    " + l.strip() for l in subprocess.run([sys.executable, str(Path(__file__).resolve().parent.parent / "herramientas/check_gcode.py"), str(d)], capture_output=True, text=True).stdout.splitlines()[1:4]))
