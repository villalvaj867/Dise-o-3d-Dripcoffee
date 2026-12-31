"""Sobre con solapa: la forma F cubierta por arriba, con cuatro acabados de superficie (bocetos).
El respaldo se dobla hacia delante a 45° hasta el plano del frente (cubierta sin soporte) y una sola pared, la izquierda, la
une al bolsillo. Derecha abierta por encima del labio: el filtro se levanta un poco y sale de lado o al frente.
Todo se construye en el marco del filtro (x, s hacia arriba, w hacia fuera) y se recuesta 9° al final.
Uso: python3 sobre.py S1|S2|S3|S4|S0   → stl/<letra>_{pieza,papel,panel}.stl"""
import sys
import numpy as np
from manifold3d import Manifold, CrossSection
from shapely.geometry import LineString, Polygon
import estilos as e
F, P, d, cs, ex, une, planta, curva = e.F, e.P, e.d, e.cs, e.ex, e.une, e.planta, e.curva
T, H, R = 3.6, 65.0, 12.0                                     # pared, medio ancho, radio de las esquinas
S0, S1 = 86.0, 20.0                                           # altura del frente a la izquierda y a la derecha
WF = F + T
k45 = (d["cA"] - d["sA"]) / (d["cA"] + d["sA"])               # 45° de la pared, visto en el marco recostado
XI, G = -H + R + 1, 16.0                                      # canto izquierdo de la ventana y su radio
_c = np.array([(-H, S0)] + curva((XI + G, S0), (8, S0), (6, S1), (H - R, S1)) + [(H, S1)])
frente_s = lambda x: np.interp(x, _c[:, 0], _c[:, 1])


def solapa(off):
    """Línea (w, s) del respaldo y la solapa, a `off` de la cara interior."""
    r = 20.0; a1 = np.arctan(k45); pts = [(-off, -60), (-off, 119)]
    for b in np.linspace(np.pi / 2, a1, 20)[1:]: pts.append((r - (r + off) * np.sin(b), 119 + (r + off) * np.cos(b)))
    w, s = pts[-1]; return pts + [(80, s + (80 - w) * k45)]


def forma():
    pl = lambda q, w0: Polygon([(-H + q, -w0), (H - q, -w0)] + [(H - q - (R - q) * (1 - np.cos(a)), -(WF - q) + (R - q) * (1 - np.sin(a))) for a in np.linspace(0, np.pi / 2, 16)]
                               + [(-H + q + (R - q) * (1 - np.sin(a)), -(WF - q) + (R - q) * (1 - np.cos(a))) for a in np.linspace(0, np.pi / 2, 16)])
    so, si = solapa(T), solapa(0)
    fuera = Polygon(so[1:] + [(80, -60), (-60, -60), (-60, 112)]).buffer(0); bajo_s = Polygon(si[1:] + [(80, 0), (0, 0)]).buffer(0)
    m = planta(cs(pl(0, -40)), -60, 220) ^ ex(cs(fuera), -200, 200)
    hueco = planta(cs(pl(T, 0)), 0, 220) ^ ex(cs(bajo_s), -200, 200)
    m -= hueco + ex(cs(Polygon([(-90, -60), (-T, -60), (-T, 220), (-90, 220)])), -H + T, H - T)
    # ventana del frente: una sola curva, con radio donde sube por el canto izquierdo
    xi, g = XI, G
    ven = Polygon([(xi, 230), (xi, S0 + g)] + [(xi + g - g * np.cos(a), S0 + g - g * np.sin(a)) for a in np.linspace(0, np.pi / 2, 16)] + [(x, frente_s(x)) for x in np.linspace(xi + g, H, 60)] + [(H + 5, S1), (H + 5, 230)])
    corte = cs(ven).extrude(60).translate([0, 0, F - .5]) + ex(cs(Polygon([(12, S1), (90, S1), (90, 230), (0, 230), (0, S1 + 12), (.9, S1 + 7.4), (3.5, S1 + 3.5), (7.4, S1 + .9)])), H - R, H + 5)
    return m - (corte ^ ex(cs(bajo_s), -200, 200))


# --- superficie: surcos en V a 45° que siguen caminos (u = recorrido por el contorno en planta, s)
_L = LineString([(-H, -30), (-H, WF - R)] + [(-H + R - R * np.cos(a), WF - R + R * np.sin(a)) for a in np.linspace(0, np.pi / 2, 20)][1:]
                + [(H - R + R * np.sin(a), WF - R + R * np.cos(a)) for a in np.linspace(0, np.pi / 2, 20)] + [(H, -30)])
U0 = 30 + WF - R + R * np.pi / 4                                # arista izquierda (centro de la esquina)
def punto(u): p = _L.interpolate(min(max(u, 0), _L.length)); return p.x, p.y
_so = np.array(solapa(T)[1:])
def base_s(w): return -(w * d["sA"]) + .6                       # la cama, vista en este marco
def techo(u, alto):
    """Hasta dónde llega la superficie: el borde del sobre o, en la pared izquierda, la solapa."""
    x, w = punto(u)
    if not alto: return S0 if x < XI + G else frente_s(x)
    return np.interp(w, _so[:, 0], _so[:, 1]) - (0 if w > 0 else 6) if x < XI - 2 else frente_s(x)
def valido(u, s, m=4.0, alto=True): return 0 < u < _L.length and base_s(punto(u)[1]) + 3 < s < techo(u, alto) - m
def surcos(caminos, r=1.15):
    pz = {}; t = []
    for c in caminos:
        c = [(q + (r,))[:3] for q in c]
        for a, b in zip(c, c[1:]):
            if not (valido(*a[:2]) and valido(*b[:2])): continue
            q = [Manifold.sphere(k[2], 4).translate([punto(k[0])[0], k[1], punto(k[0])[1]]) for k in (a, b)]
            t.append(Manifold.batch_hull(q))
    return une(t)
def paso(us, ss): return list(zip(us, ss))


def s1_estrias():
    n = 40; return surcos([[(u, s) for s in np.arange(-8, 170, 1.5)] for u in np.linspace(5, _L.length - 5, n)], 1.9)
def s2_espiral():
    """Los nervios curvos del V60, naciendo en la punta del filtro (abajo a la izquierda)."""
    out = []
    for a in np.radians(np.arange(-14, 176, 9.5)):
        rr_ = np.arange(17, 190, 2.5); th = a + .0045 * (rr_ - 17)
        l = [(U0 + 6 + q * np.cos(h), q * np.sin(h) - 1, min(1.95, .7 + .018 * q)) for q, h in zip(rr_, th)]
        fin = next((i for i, k in enumerate(l) if i > 2 and not valido(*k[:2])), len(l)); out.append(l[:fin])   # un rayo no reaparece tras la ventana
    return surcos(out)
def s3_celdas():
    """La celda del panel como huella: grande abajo, se desvanece hacia arriba."""
    a = 6.7; out = []
    for i in range(0, 24):
        for j in range(-1, 16):
            u, s = 6 + i * 1.5 * a, j * a * np.sqrt(3) + (i % 2) * a * np.sqrt(3) / 2
            q = 5.7 * (1 - .8 * np.clip((s - 4) / 128, 0, 1)); mg = q + 2.4
            if not (valido(u, s + q, 2.4) and valido(u, s - q, 0) and valido(u - mg, s, 2) and valido(u + mg, s, 2)): continue
            x, w = punto(u); x1, w1 = punto(u + .5); x0, w0 = punto(u - .5); n = np.degrees(np.arctan2(-(w1 - w0), x1 - x0))
            h = min(1.7, q * .5); c = Manifold.cylinder(h + 1, q - 1.45 * h, q + 1.45, 6).translate([0, 0, -h])     # flancos a 45°
            out.append(c.rotate([0, n, 0]).translate([x, s, w]))
    return une(out)
def s4_curvas():
    """Curvas de nivel: el borde del sobre se repite hacia abajo y rodea la esquina, como el agua que cae."""
    us = np.r_[np.arange(3, U0, 3), np.arange(U0, _L.length - 2, 1.8)]; out = []; N = 9
    lim = np.array([(techo(u, False), base_s(punto(u)[1])) for u in us]); gap = (lim[:, 0] - lim[:, 1]) / (N + .6)
    for k in range(1, N + 1): out.append([(u, b + g * k - .1 * g, min(2.0, .3 * g)) for u, b, g in zip(us, lim[:, 1], gap)])
    global valido; v0 = valido; valido = lambda u, s: 0 < u < _L.length
    m = surcos(out); valido = v0; return m


T_ = {"S0": None, "S1": s1_estrias, "S2": s2_espiral, "S3": s3_celdas, "S4": s4_curvas}
def construye(k):
    m = forma()
    if T_[k]: m -= T_[k]()
    return e.bajo(e.k3.a_pared(e.c3, m) ^ e.c3.semiespacio_z(0)) + e.bajo(e.brazos() + e.base())
if __name__ == "__main__":
    pan = e.s.j.panel_de((-e.COL, e.COL)); p = e.papel()
    for k in sys.argv[1:]:
        m = construye(k); b = m.bounding_box()
        for n, q in (("pieza", m), ("papel", p), ("panel", pan)): e.s.cu.a_tri(q).export(e.D / f"stl/{k}_{n}.stl"); e.s.cu.a_tri(q.rotate([90, 0, 0])).export(e.D / f"stl/{k}_{n}_r.stl")
        print(f"{k}: {b[3]-b[0]:.0f} × {b[4]-b[1]:.0f} mm, asoma {b[5]:.0f} · {m.volume()/1000:.0f} cm³ · cuerpos {len(m.decompose())} · voladizo {e.volad(m):.0f} mm² · choque papel {(m^p).volume():.0f}", flush=True)
