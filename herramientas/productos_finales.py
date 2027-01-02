#!/usr/bin/env python3
"""Arma la carpeta Productos-finales/ para la USB de la impresora con los G-code definitivos de TODAS las ramas.
Uso: git fetch origin && python3 herramientas/productos_finales.py [carpeta de salida]      (≈ 1 min; crea también un ZIP por grupo)
Una carpeta por producto y material («…-Final-PETG», «…-Final-PLA»). El nombre de cada archivo sale de los datos del propio G-code.
Al aprobar o sustituir un producto, cambiar LISTA."""
import re, shutil, subprocess, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
R = Path(__file__).resolve().parents[1]; O = Path(sys.argv[1] if len(sys.argv) > 1 else R / "Productos-finales").resolve()
A = "HEAD"; r = "origin/claude/"; N, M, K, E, C = r + "nifty-sagan-gjtjib", r + "hopeful-maxwell-hp0x14", r + "happy-clarke-so23lj", r + "ecstatic-bohr-8dr0ff", r + "bold-hamilton-pqz5d5"
V, D, B, H, T, P = "1-Venta-Dripcoffee", "2-Aprobado-aun-sin-vender", "3-Bodega-uso-interno", "4-HexaOrden", "5-Otros-productos", "6-En-prueba-NO-final"
BO = "Archivos de impresion para bodega/"; CO = "disenos-aprobados/cotopaxi/gcode/Cotopaxi-"; PL = "disenos-aprobados/pliegue/gcode/Pliegue-V60-"; HX = "hexaorden-cafe/"; MA = "mastil/gcode/Mastil-"
LISTA = [  # carpeta, orden, color, pieza, rama, archivo
 (f"{V}/Soporte-filtros-V60-Final-PETG", "", "NEGRO", "Soporte-filtros-x1", A, "soporte-filtros/gcode/Soporte-filtros-x1-PETG-CC2-CAPA016.gcode"),
 (f"{V}/Soporte-filtros-V60-Final-PETG", "", "NEGRO", "Soporte-filtros-x3", A, "soporte-filtros/gcode/Soporte-filtros-x3-PETG-CC2-CAPA016.gcode"),
 (f"{V}/Meseta-prensador-Final-PETG", "", "NEGRO", "Meseta-V60-x1-y-UFO-x1", A, "plantillas/gcode/Meseta-V60-y-UFO-v3.2-x1-CC2-CAPA008.gcode"),
 (f"{V}/Meseta-prensador-Final-PETG", "", "NEGRO", "Meseta-V60-x4", A, "produccion/gcode/Meseta-V60-v3.2-PRODUCCION-x4-CC2-CAPA008.gcode"),
 (f"{V}/Cotopaxi-Final-PETG", "", "NEGRO", "Cotopaxi-01-x2-y-02-x2", N, CO + "1-VENTA-01x2-y-02x2-PETG-CC2.gcode"),
 (f"{V}/Cotopaxi-Final-PETG", "", "NEGRO", "Cotopaxi-02-x4", N, CO + "2-PRODUCCION-02-x4-PETG-CC2.gcode"),
 (f"{V}/Cotopaxi-Final-PETG", "", "NEGRO", "Cotopaxi-01-x5", N, CO + "3-PRODUCCION-01-x5-PETG-CC2.gcode"),
 *[(f"{V}/Pliegue-Final-{m}", "", "NEGRO", f"Pliegue-V60-{t}-x1", N if m == "PETG" else A, f"{PL}{t}-{m}-CC2.gcode") for m in ("PETG", "PLA") for t in ("01", "02")],
 (f"{D}/Anden-AeroPress-Final-PETG", "0-PRUEBA", "NEGRO", "Anden-prueba-de-medidas", A, "anden-aeropress/gcode/Anden-v2.1-0-Prueba-CC2.gcode"),
 (f"{D}/Anden-AeroPress-Final-PETG", "1de2", "NEGRO", "Anden-cuerpo", A, "anden-aeropress/gcode/Anden-v2.1-1-Cuerpo-CC2.gcode"),
 (f"{D}/Anden-AeroPress-Final-PETG", "2de2", "NEGRO", "Anden-bandeja-vaso-tapa", A, "anden-aeropress/gcode/Anden-v2.1-2-Bandeja-vaso-tapa-CC2.gcode"),
 (f"{D}/Soporte-tripode-dripper-Final-PETG", "", "NEGRO", "Soporte-tripode-dripper-x1", M, "puente-dripper/gcode/Soporte-tripode-PETG-CC2.gcode"),
 *[(f"{B}/Cajonera-Final-{m}", f"{o}de3", "", q, A, f"{BO}{c}-Cajonera-{f}.gcode") for m, c in (("PETG", "PETG-normal"), ("PLA", "PLA"))
   for o, f, q in ((1, "1-Cajon-x6", "Cajon-IMPRIMIR-6-VECES"), (2, "2-Centro-x2", "Centro-IMPRIMIR-2-VECES"), (3, "3-Rieles-x1", "Rieles-IMPRIMIR-1-VEZ"))],
 (f"{B}/Tarjetero-caja-Final-PETG", "", "", "Tarjetero-caja-x1", A, BO + "PETG-normal-Tarjetero-caja-x1.gcode"),
 (f"{B}/Tarjetero-caja-Final-PLA", "", "", "Tarjetero-caja-x1", A, "empaque/tarjetero-caja/gcode/Tarjetero-caja-PLA-CC2.gcode"),
 *[(f"{B}/Soporte-carrete-5kg-Final-{m}", "", "", "Soporte-carrete-5kg-x1", C, f"soporte-carrete-5kg/gcode/Soporte-Carrete-5kg-{m}-CC2.gcode") for m in ("PETG", "PLA")],
 # HexaOrden: accesorios vigentes. El panel (hexaorden/cad/hexaorden_cad.py) no está en este repositorio.
 (f"{H}/Panel-Final-PETG", "1", "", "Balanza-ganchos-y-4-topes", N, HX + "juego/gcode/HexaOrden-Balanza-normal-y-ganchos-CC2.gcode"),
 (f"{H}/Panel-Final-PETG", "2", "", "Molino-y-mango-M01", N, HX + "molino-y-mango/gcode/HexaOrden-Molino-y-Mango-M01-v2-PETG-CC2.gcode"),
 (f"{H}/Panel-Final-PETG", "3", "", "Topes-de-repuesto-x2", N, HX + "tope-seguro/gcode/Tope-Seguro-HexaOrden-x2-CC2.gcode"),
 (f"{H}/Panel-Final-PLA", "1", "", "Balanza-y-ganchos-con-seguro", A, HX + "juego/gcode/HexaOrden-Balanza-y-ganchos-SEGURO-PLA-CC2.gcode"),
 (f"{H}/Panel-Final-PLA", "2", "", "Filtros-V60-01", N, HX + "juego/gcode/HexaOrden-Sobre-V60-01-K5-PLA-CC2.gcode"),
 (f"{H}/Panel-Final-PLA", "3", "", "Filtros-V60-02-MEDIR-FILTRO-ANTES", N, HX + "juego/gcode/HexaOrden-Sobre-V60-K4-PLA-CC2.gcode"),
 *[(f"{T}/Clasificadora-monedas-Final-{m}", *x.split("_")[:2], x.split("_")[3], K, f"alcancia-clasificadora/gcode/{m}/{x}") for m in ("PETG", "PLA")
   for x in subprocess.run(["git", "-C", R, "ls-tree", "--name-only", f"{K}:alcancia-clasificadora/gcode/{m}"], capture_output=True, text=True, check=True).stdout.split() if x.endswith(".gcode")],
 *[(f"{T}/Alcancia-Primos-Final-PLA", f"{i}de6", c, q, K, f"alcancia/gcode/Alcancia-{i}-{q}-PLA-CC2.gcode") for i, c, q in
   ((1, "NEGRO", "Cuerpo"), (2, "NEGRO", "Puerta"), (3, "NEGRO", "Escudo"), (4, "NARANJA", "Corona"), (5, "NEGRO", "Puente-y-llave"), (6, "BLANCO", "Engranajes-brazos-tornillos"))],
 (f"{T}/Kit-armado-melamina-Final-PETG", "1-PRUEBA", "", "Kit-armado-probeta", A, "kit-armado/gcode/Kit-armado-PROBETA-CC2.gcode"),
 (f"{T}/Kit-armado-melamina-Final-PETG", "2", "", "Kit-armado-x6", A, "kit-armado/gcode/Kit-armado-x6-CC2.gcode"),
 (f"{T}/Plantilla-armado-melamina-Final-PLA", "1-PRUEBA", "", "Plantilla-armado-una-L", E, "plantilla-armado/gcode/Plantilla-armado-PRUEBA-1L-PLA-CC2.gcode"),
 (f"{T}/Plantilla-armado-melamina-Final-PLA", "2", "", "Plantilla-armado-kit-x6", E, "plantilla-armado/gcode/Plantilla-armado-KIT-x6-PLA-CC2.gcode"),
 (f"{T}/Organizador-A4-Final-PLA", "", "", "Organizador-A4-x1", A, "organizador-a4/gcode/Organizador-A4-ECONOMICO-PLA-CC2.gcode"),
 (f"{T}/Bandeja-llaves-Final-PLA", "", "", "Bandeja-llaves-x1", A, "bandeja-llaves/gcode/Bandeja-llaves-PLA-CC2.gcode"),
 (f"{P}/Mastil-PETG", "1-PRUEBA", "", "Mastil-aro-y-perilla", M, MA + "aro-PETG-CC2.gcode"),
 (f"{P}/Mastil-PETG", "2", "", "Mastil-nucleo", M, MA + "nucleo-PETG-CC2.gcode"),
 *[(f"{P}/Mastil-PETG", "3-OPCIONAL", "", f"Mastil-{x}", M, f"{MA}{x}-PETG-CC2.gcode") for x in ("pie", "reductor", "bandeja", "peine", "cuna", "tramo")],
 (f"{P}/Orbita-fidget-PETG", "1de2", "NEGRO", "Orbita-anillo-y-sol", A, "orbita/gcode/Orbita-NEGRO-anillo-sol-CC2.gcode"),
 (f"{P}/Orbita-fidget-PETG", "2de2", "BLANCO", "Orbita-planetas-y-boton", A, "orbita/gcode/Orbita-BLANCO-planetas-boton-CC2.gcode")]
JUSTAS = ("1de6_BLANCO_PLA_Placa-frontal", "1de6_BLANCO_PETG_Placa-frontal", "5de6_NEGRO_PLA_Cubierta", "5de6_NEGRO_PETG_Cubierta")   # miden 240: a 11,7 y 19,4 mm del frente, a ≥ 12 de la purga (y −1,2)
def uno(x):
    dst, o, col, que, rama, f = x; b = subprocess.run(["git", "-C", R, "show", f"{rama}:{f}"], capture_output=True, check=True).stdout; t = b[:20000].decode(errors="ignore") + "\n" + b[-400000:].decode(errors="ignore")
    v = lambda k: re.search(rf"^; {k} = (.*)", t, re.M)[1].strip().split(",")[0].strip('"')
    tm = re.search(r"estimated printing time \(normal mode\) = (.*)", t)[1]; d, h, m, s = (int((re.search(rf"(\d+){u}", tm) or [0, 0])[1]) for u in "dhms"); mi = d * 1440 + h * 60 + m + (s >= 30)
    g = float(re.search(r"total filament used \[g\] = ([\d.]+)", t)[1]); mat = v("filament_type"); so = v("enable_support") == "1"
    assert v("curr_bed_type") == "Textured PEI Plate" and v("printer_model") == "Elegoo Centauri Carbon 2" and v("nozzle_diameter") == "0.4", f
    assert dst.endswith(mat), f"{f} es {mat} y va a {dst}"                                     # el material de la carpeta es el del archivo
    assert so == (dst.startswith(H) and "Topes" not in que), f"soportes inesperados en {f}"     # solo los anclajes del panel llevan soporte
    assert "EXECUTABLE_BLOCK_END" in t or "CONFIG_BLOCK_END" in t[-2000:], "cortado " + f
    n = "_".join(filter(None, (o, col, mat, que, f"{mi // 60}h{mi % 60:02d}min", f"{g:.0f}g", f"Boq{v('nozzle_temperature')}C", f"Cama{v('textured_plate_temp')}C",
        "PEI-texturizada", "Con-soportes-arbol" if so else "Sin-soportes", "CC2-boquilla0.4"))) + ".gcode"
    assert re.fullmatch(r"[A-Za-z0-9._-]+", n) and len(n) < 200, n
    p = O / dst / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
    c = subprocess.run([sys.executable, R / "herramientas/check_gcode.py", p], capture_output=True, text=True).stdout
    return f"{dst}/{n}", len(b), "dentro de la cama 256×256: True" in c and ("≥28 mm del frente: True" in c or n.startswith(JUSTAS))
def comprimir(g):
    z = O.parent / f"{O.name}_{g}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as a:
        for p in sorted((O / g).rglob("*.gcode")): a.write(p, Path(O.name) / p.relative_to(O))
    with zipfile.ZipFile(z) as a: assert a.testzip() is None, z
    return f"{z.name}: {z.stat().st_size / 1e6:.0f} MB"
if __name__ == "__main__":
    if O.exists():
        assert O.name.startswith("Productos-finales"), O
        shutil.rmtree(O)
    with ProcessPoolExecutor(4) as e:
        res = list(e.map(uno, LISTA)); mal = [a[0] for a in res if not a[2]]
        for a in res: print("bien " if a[2] else "MAL  ", a[0])
        assert len({a[0] for a in res}) == len(LISTA), "nombres repetidos"
        print(len(res), "archivos,", round(sum(a[1] for a in res) / 1e6), "MB;", "fuera de cama o del margen:", mal or "ninguno")
        if mal: sys.exit(1)
        for z in e.map(comprimir, sorted({x[0].split("/")[0] for x in LISTA})): print(z)
