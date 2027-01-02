"""Hoja de revisión rápida de una impresión, a partir del G-code real.

Uso:
  python3 herramientas/hoja_impresion.py nuevo.gcode salida.png --titulo "..." \
      [--ref anterior.gcode] [--notas notas.txt] [--lateral X]
  --lateral X: en vez del corte radial (piezas redondas), corte de lado por x = X de la cama, con todas las trayectorias.

Paneles:
  1. Bandeja (vista superior): huella de las piezas, primera capa, línea de purga y límite de 28 mm.
  2. Corte lateral de la pieza más grande por su centro: capas reales de la pared exterior
     (y del G-code de referencia, si se da), con un zoom para ver el escalonado.
  3. Datos de la cabecera y notas (qué cambió / qué vigilar), una línea por nota; las líneas
     que empiezan con "#" son subtítulos.
"""
import argparse
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from scipy import ndimage

TINTA, PIEDRA, GRIS, LATON, ROJO = "#111111", "#5C5C58", "#F2F2F0", "#B39256", "#B5654A"


def leer(f):
    """Devuelve segmentos de extrusión [(x0,y0,x1,y1,z,tipo,capa,alto,ancho)], alturas de capa y cabecera."""
    # la altura se toma de ;HEIGHT: vigente en cada tramo (el relleno combinado usa otra altura en la misma capa)
    segs, x, y, z, tipo, capa, alto, h = [], 0.0, 0.0, 0.0, "", 0, {}, 0.1; w = 0.44
    texto = open(f, errors="ignore").read()
    for ln in texto.splitlines():
        if ln.startswith(";TYPE:"):
            tipo = ln[6:].strip()
        elif ln.startswith(";LAYER_CHANGE"):
            capa += 1
        elif ln.startswith(";HEIGHT:"):
            h = float(ln[8:])
        elif ln.startswith(";WIDTH:"):
            w = float(ln[7:])
        elif ln.startswith(("G1", "G0", "G2", "G3")):
            m = dict(re.findall(r"([XYZE])(-?[\d.]+)", ln.split(";")[0]))
            if "Z" in m:
                z = float(m["Z"])
            nx, ny = float(m.get("X", x)), float(m.get("Y", y))
            if "E" in m and float(m["E"]) > 0 and ("X" in m or "Y" in m):
                segs.append((x, y, nx, ny, z, tipo, capa, h, w))
            x, y = nx, ny
    hdr = dict(re.findall(r"^; (estimated printing time \(normal mode\)|total filament used \[g\]|total layer number"
                          r"|layer_height|nozzle_temperature|nozzle_temperature_initial_layer|curr_bed_type"
                          r"|filament_settings_id|print_settings_id|fan_min_speed|fan_max_speed|retraction_length"
                          r"|z_hop|sparse_infill_density|top_shell_layers|bottom_shell_layers|enable_support)"
                          r"\s*[=:]\s*(.+)$", texto, re.M))
    return segs, alto, hdr


def pieza_principal(segs):
    """Centro (x, y) y radio del objeto más grande, según la huella de todas sus capas."""
    g = np.zeros((260, 260), bool)
    for x0, y0, x1, y1, *_ in segs[::2]:
        n = int(max(abs(x1 - x0), abs(y1 - y0)) / 0.5) + 1
        xs = np.clip(np.linspace(x0, x1, n).astype(int), 0, 259)
        ys = np.clip(np.linspace(y0, y1, n).astype(int), 0, 259)
        g[xs, ys] = True
    lab, n = ndimage.label(ndimage.binary_closing(g, iterations=2))
    k = np.argmax(ndimage.sum(g, lab, range(1, n + 1))) + 1
    xs, ys = np.where(lab == k)
    return (xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2, (xs.max() - xs.min() + 1) / 2 + 2


def corte(segs, alto, xc, yc, radio):
    """Cruces de la pared exterior con el plano y = yc, solo dentro de la pieza principal -> [(x, z, h)]."""
    out = []
    for x0, y0, x1, y1, z, t, c, hh, _ in segs:
        if t != "Outer wall" or (y0 - yc) * (y1 - yc) > 0 or y0 == y1:
            continue
        u = (yc - y0) / (y1 - y0)
        xi = x0 + u * (x1 - x0)
        if abs(xi - xc) <= radio:
            out.append((xi, z, hh))
    return out


def dibujar_corte(ax, pts, xc, color, xlim, zlim, ancho=0.44):
    for x, z, h in pts:
        if x >= xc and xlim[0] - 1 <= x - xc <= xlim[1] + 1 and zlim[0] - 1 <= z <= zlim[1] + 1:
            ax.add_patch(Rectangle((x - xc - ancho / 2, z - h), ancho, h, fc=color, ec=GRIS, lw=0.3))
    ax.set_xlim(*xlim); ax.set_ylim(*zlim); ax.set_aspect("equal")
    ax.set_facecolor("white")
    for s in ax.spines.values():
        s.set_color("#D6D6D2")
    ax.tick_params(colors=PIEDRA, labelsize=7)


def paneles_radial(fig, a, pts, xc, hdr, rpts, rxc, rhdr):
    zmax = max(p[1] for p in pts)
    rmax = max(p[0] - xc for p in pts)
    ax2 = fig.add_axes([0.43, 0.47, 0.25, 0.38])
    dibujar_corte(ax2, pts, xc, TINTA, (0, rmax + 2), (0, zmax + 1))
    ax2.set_title("Corte de la pared exterior · pieza principal · recuadro = zoom", fontsize=10, color=PIEDRA, loc="left")
    ax2.set_xlabel("radio (mm)", fontsize=8, color=PIEDRA); ax2.set_ylabel("altura (mm)", fontsize=8, color=PIEDRA)
    # zona de zoom: tramo inclinado a media altura
    zz = zmax * 0.55
    cerca = [p for p in pts if abs(p[1] - zz) < 0.3 and p[0] > xc]
    rz = max(p[0] for p in cerca) - xc if cerca else rmax / 2
    zx, zy = (rz - 2.0, rz + 2.0), (zz - 2.0, zz + 2.0)
    ax2.add_patch(Rectangle((zx[0], zy[0]), 4, 4, fc="none", ec=LATON, lw=1.5))

    paneles = [(pts, xc, f"Nueva · {hdr.get('layer_height','?')} mm")]
    if a.ref:
        paneles.insert(0, (rpts, rxc, f"Antes · {rhdr.get('layer_height','?')} mm"))
    for i, (P, cx, tit) in enumerate(paneles):
        w = 0.25 / len(paneles)
        axz = fig.add_axes([0.43 + i * (w + 0.01), 0.07, w - 0.005, 0.33])
        dibujar_corte(axz, P, cx, TINTA if "Nueva" in tit else "#8C8C88", zx, zy)
        axz.set_title(f"Zoom · {tit}", fontsize=9, color=PIEDRA, loc="left")


def paneles_lateral(fig, segs, X):
    """Perfil de lado (y de la cama, altura) por x = X: pared exterior en tinta, resto en gris, soporte en rojo."""
    P = []
    for x0, y0, x1, y1, z, t, c, h, w in segs:
        if (x0 - X) * (x1 - X) > 0 or x0 == x1 or max(y0, y1) < 10:          # fuera la purga
            continue
        P.append((y0 + (X - x0) / (x1 - x0) * (y1 - y0), z, h, ROJO if "upport" in t else TINTA if t in ("Outer wall", "Overhang wall") else "#A9A9A5", w))
    ys, zs = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    ax = fig.add_axes([0.42, 0.07, 0.13, 0.78]); ax2 = fig.add_axes([0.575, 0.07, 0.115, 0.78])
    z0, an, al = 24.0, 9.0, 24.0                                     # zoom: la pared de delante entre 24 y 48 mm de altura
    y0 = min(p[0] for p in P if p[3] == TINTA and z0 < p[1] < z0 + al) - 1.5
    for q, (yl, zl) in ((ax, ((ys.min() - 3, ys.max() + 3), (0, zs.max() + 2))), (ax2, ((y0, y0 + an), (z0, z0 + al)))):
        for y, z, h, col, ancho in P:
            if yl[0] <= y <= yl[1] and zl[0] <= z <= zl[1]:
                q.add_patch(Rectangle((y - ancho / 2, z - h), ancho, h, fc=col, ec="none"))
        q.set_xlim(*yl); q.set_ylim(*zl); q.set_aspect("equal"); q.set_facecolor("white"); q.tick_params(colors=PIEDRA, labelsize=7)
        for s in q.spines.values():
            s.set_color("#D6D6D2")
    ax.add_patch(Rectangle((y0, z0), an, al, fc="none", ec=LATON, lw=1.5))
    ax.set_title(f"Corte de lado (x = {X:.0f})", fontsize=10, color=PIEDRA, loc="left")
    ax2.set_title("Zoom del recuadro", fontsize=9, color=PIEDRA, loc="left")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("gcode"); ap.add_argument("salida")
    ap.add_argument("--titulo", default="Hoja de impresión")
    ap.add_argument("--ref"); ap.add_argument("--notas"); ap.add_argument("--lateral", type=float)
    a = ap.parse_args()

    segs, alto, hdr = leer(a.gcode)
    xc, yc, rad = pieza_principal(segs)
    pts = corte(segs, alto, xc, yc, rad)
    if a.ref:
        rsegs, ralto, rhdr = leer(a.ref)
        rxc, ryc, rrad = pieza_principal(rsegs)
        rpts = corte(rsegs, ralto, rxc, ryc, rrad)

    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": TINTA})
    fig = plt.figure(figsize=(16, 9.6), dpi=120, facecolor=GRIS)
    fig.text(0.035, 0.94, a.titulo, fontsize=22, fontweight="bold")
    fig.add_artist(plt.Line2D([0.035, 0.085], [0.925, 0.925], color=LATON, lw=2))
    fig.text(0.035, 0.895, f"{a.gcode.split('/')[-1]}", fontsize=10, color=PIEDRA)

    # 1. Bandeja
    ax = fig.add_axes([0.035, 0.07, 0.36, 0.78])
    ax.add_patch(Rectangle((0, 0), 256, 256, fc="white", ec=PIEDRA, lw=1))
    ax.add_patch(Rectangle((0, 0), 256, 28, fc="#F7E9E4", ec="none"))
    ax.text(4, 14, "zona < 28 mm del frente (purga)", fontsize=8, color=ROJO, va="center")
    ax.plot([82, 127], [-1.2, -1.2], color=ROJO, lw=3, solid_capstyle="butt")
    ax.text(129, -1.2, "purga", fontsize=8, color=ROJO, va="center")
    huella = np.array([(s[2], s[3]) for s in segs[::3] if s[6] >= 2])
    ax.scatter(huella[:, 0], huella[:, 1], s=0.2, color="#9A9A96", lw=0)
    c1 = np.array([(s[2], s[3]) for s in segs if s[6] == 1])
    ax.scatter(c1[:, 0], c1[:, 1], s=0.4, color=TINTA, lw=0)
    ax.set_xlim(-6, 262); ax.set_ylim(-8, 262); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Bandeja · negro = primera capa, gris = resto", fontsize=10, color=PIEDRA, loc="left")

    # 2. Corte lateral
    if a.lateral is not None:
        paneles_lateral(fig, segs, a.lateral)
    else:
        paneles_radial(fig, a, pts, xc, hdr, *((rpts, rxc, rhdr) if a.ref else (None,) * 3))

    # 3. Datos y notas
    ax3 = fig.add_axes([0.71, 0.07, 0.27, 0.78]); ax3.axis("off")
    filas = [("Tiempo", hdr.get("estimated printing time (normal mode)", "?")),
             ("Filamento", f"{hdr.get('total filament used [g]', '?')} g"),
             ("Capas", f"{hdr.get('total layer number', '?')} × {hdr.get('layer_height', '?')} mm"),
             ("Boquilla", f"{hdr.get('nozzle_temperature', '?')} °C (1.ª capa {hdr.get('nozzle_temperature_initial_layer', '?')})"),
             ("Cama", hdr.get("curr_bed_type", "?")),
             ("Ventilador", f"{hdr.get('fan_min_speed', '?')}–{hdr.get('fan_max_speed', '?')} %"),
             ("Soportes", "no" if hdr.get("enable_support") == "0" else "SÍ"),
             ("Filamento", hdr.get("filament_settings_id", "?").strip('"').split(" @")[0])]
    if a.ref:
        filas.insert(1, ("Antes", f"{rhdr.get('estimated printing time (normal mode)', '?')} · "
                                  f"{rhdr.get('total filament used [g]', '?')} g · {rhdr.get('total layer number', '?')} capas"))
    y = 0.99
    for k, v in filas:
        ax3.text(0, y, k.upper(), fontsize=8, color=PIEDRA, transform=ax3.transAxes)
        ax3.text(0.30, y, v, fontsize=10, transform=ax3.transAxes)
        y -= 0.045
    if a.notas:
        y -= 0.02
        for ln in open(a.notas, encoding="utf-8").read().strip().splitlines():
            if ln.startswith("#"):
                y -= 0.015
                ax3.text(0, y, ln.lstrip("# ").upper(), fontsize=8.5, fontweight="bold", transform=ax3.transAxes)
            elif ln.strip():
                ax3.text(0, y, "· " + ln.strip(), fontsize=9, transform=ax3.transAxes, wrap=True)
            y -= 0.038
    fig.savefig(a.salida, facecolor=GRIS)
    print("hoja guardada en", a.salida, f"| pieza principal en ({xc:.0f}, {yc:.0f}) | {len(pts)} cruces de pared")


if __name__ == "__main__":
    main()
