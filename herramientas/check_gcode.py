"""Chequeos de un G-code laminado antes de imprimir (TRASPASO §7).

Uso: python3 herramientas/check_gcode.py archivo.gcode [otro.gcode ...]
Informa: posición de la primera capa y de la pieza (frente de la cama ≥ 28 mm, purga en y≈-1,2),
altura impresa, retracciones sueltas y viajes (indicadores de riesgo de hilos;
las retracciones hechas durante el wipe no se cuentan).
"""
import re, sys

for f in sys.argv[1:]:
    layer = 0; x = y = 0.0; e_prev = None
    pts = {}; retr = travels = 0; zmax = 0.0; z = 0.0
    for ln in open(f, errors="ignore"):
        if ln.startswith(";LAYER_CHANGE"):
            layer += 1
        if not ln.startswith(("G1", "G0")):
            continue
        m = dict(re.findall(r"([XYZEF])(-?[\d.]+)", ln.split(";")[0]))
        if "Z" in m:
            z = float(m["Z"])
        nx, ny = float(m.get("X", x)), float(m.get("Y", y))
        e = float(m["E"]) if "E" in m else None
        if e is not None and e < 0 and "X" not in m and "Y" not in m:
            retr += 1
        if ("X" in m or "Y" in m):
            if e is not None and e > 0:
                pts.setdefault(layer, []).append((nx, ny)); zmax = max(zmax, z)
            elif e is None:
                travels += 1
        x, y = nx, ny
    caja = lambda P: (min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P))
    pieza = [p for l, P in pts.items() if l >= 1 for p in P]
    c1 = caja(pts.get(1, [])); cp = caja(pieza)
    hdr = {k: v for k, v in re.findall(r"^; (estimated printing time \(normal mode\)|total filament used \[g\]|total layer number|layer_height)\s*[=:]\s*(.+)$", open(f, errors="ignore").read(), re.M)}
    print(f)
    print(f"  {hdr.get('total layer number','?')} capas · capa {hdr.get('layer_height','?')} · {hdr.get('estimated printing time (normal mode)','?')} · {hdr.get('total filament used [g]','?')} g · altura impresa {zmax:.2f} mm")
    print(f"  capa 1: X {c1[0]:.1f}–{c1[1]:.1f}  Y {c1[2]:.1f}–{c1[3]:.1f} | pieza: X {cp[0]:.1f}–{cp[1]:.1f}  Y {cp[2]:.1f}–{cp[3]:.1f}")
    print(f"  dentro de la cama 256×256: {cp[0] >= 0 and cp[1] <= 256 and cp[2] >= 0 and cp[3] <= 256} · ≥28 mm del frente: {cp[2] >= 28}")
    print(f"  retracciones {retr} · viajes {travels}")
