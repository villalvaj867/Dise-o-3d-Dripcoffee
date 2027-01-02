"""¿Se caen los filtros? Simulación física (MuJoCo) del soporte y del boceto anterior en M, con pilas de 8, 52 y 100 filtros.
  inclinar: la mesa se inclina poco a poco; ángulo en que el primer filtro sale y toca la mesa.   golpe: empujón seco a media altura con el soporte suelto.
Filtros como fajos rígidos de 4 (1 g por filtro, 0,62 mm); soporte-mesa µ 0,25; papel µ 0,35. Uso: python3 soporte-filtros/prueba_caida.py [impulso N·s]
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, mujoco
sys.path.insert(0, str(Path(__file__).parent)); import soporte_filtros as s
MM, INC = 1e-3, np.radians(7)
def caja(c, h, e=(0, 0, 0)): return f'<geom type="box" pos="{c[0]*MM} {c[1]*MM} {c[2]*MM}" size="{h[0]*MM} {h[1]*MM} {h[2]*MM}" euler="{e[0]} {e[1]} {e[2]}" class="p"/>'


def nuevo():
    g, e, K = [caja((s.L / 2, s.F / 2 + 5, .6), (s.L / 2 + 2, s.F / 2 + 7, .6))], 1.5, s.K                   # paredes de 3 mm hacia fuera: misma cara interior
    for x in np.arange(4, s.L, 8):
        for y, f, q in ((s.F + e, s.respaldo, 1), (-e, s.frente, 0)): h = float(f(np.array(x))); g.append(caja((x, y + h / 2 * K, h / 2), (4, e, h / 2), (-s.INCL, 0, 0)))
    for y in np.arange(4, s.F, 8):
        for x in (-e, s.L + e): h = float(s.borde(np.array(0. if x < 0 else s.L), np.array(float(y)))); g.append(caja((x, y + h / 2 * K, h / 2), (e, 4, h / 2), (-s.INCL, 0, 0)))
    return g, .034, (s.L / 2, s.F * .55, 28), lambda i, n: ((4 + (5 if i < 4 else 0), s.F - 1.35 - i * 2.48, 1.5), 0), s.F, s.INCL


def boceto():                                                                                                 # cinta en M del 2027-01-02: V de 91°, tope 6, labio 3, hueco 36
    g = []; r = lambda x, y, z: (x, y * np.cos(INC) + z * np.sin(INC) - 7, -y * np.sin(INC) + z * np.cos(INC) + 6)        # y: del frente (0) al fondo (50)
    for q in (-1, 1):
        R = lambda a: (-7, q * a, 0)
        for y, hy, n, hn in ((25, 25, -.84, .84), (41, 1, 3, 3), (1.5, 1.5, 1.5, 1.5)):
            t = 37.5; g.append(caja(r(q * (t * .713 - n * .701), y, 7 + t * .701 + n * .713), (37.5, hy, hn), R(-44.5)))
        g.append(caja(r(q * 65, 25, 26), (.84, 25, 33), R(-12.5))); g.append(caja((q * 72, 18, .5), (1.5, 25, .5)))
    return g, .0342, (0, 18, 30), lambda i, n: (r(0, 39 - 1.3 - i * 2.48, 9.2), 45), 36, 7


def modelo(f, n, libre):
    g, m, cm, pos, hueco, rec = f(); a = np.radians(np.linspace(0, 90, 14)); k = int(round(n / 4)); k = min(k, int(hueco / 2.48)); cuerpos = ""
    v = np.array([(0, 0)] + [(118 * np.cos(t), 118 * np.sin(t)) for t in a]); pts = " ".join(f"{x*MM:.5f} {y*MM:.5f} {z*MM:.5f}" for z in (-1.2, 1.2) for x, y in v)
    for i in range(k):
        p, giro = pos(i, k); q = np.zeros(4); mujoco.mju_euler2Quat(q, np.radians([90 - rec, 0, giro]), "xyz")
        cuerpos += f'<body name="f{i}" pos="{p[0]*MM} {(p[1])*MM} {p[2]*MM}" quat="{q[0]} {q[1]} {q[2]} {q[3]}"><freejoint/><geom type="mesh" mesh="f" mass="0.004" class="f"/></body>'
    x = f'''<mujoco><compiler angle="degree"/><option timestep="0.0005" integrator="implicitfast" cone="elliptic" impratio="5"/><size memory="200M"/>
    <default><default class="p"><geom mass="0" friction="0.35" solref="0.003 1" contype="1" conaffinity="2"/></default><default class="f"><geom friction="0.35" solref="0.003 1" contype="2" conaffinity="3"/></default></default>
    <asset><mesh name="f" vertex="{pts}"/></asset><worldbody><geom name="mesa" type="plane" size="2 2 .1" friction="0.25" contype="3" conaffinity="3"/>
    <body name="soporte">{"<freejoint/>" if libre else ""}<inertial pos="{cm[0]*MM} {cm[1]*MM} {cm[2]*MM}" mass="{m}" diaginertia="4e-5 7e-5 8e-5"/>{"".join(g)}</body>{cuerpos}</worldbody></mujoco>'''
    M = mujoco.MjModel.from_xml_string(x); d = mujoco.MjData(M); return M, d, k


def fuera(M, d, k):
    """Filtros que salieron del soporte: los que tocan la mesa."""
    mesa = M.geom("mesa").id; t = set()
    for c in d.contact[:d.ncon]:
        if mesa in (c.geom1, c.geom2): t.add(M.geom_bodyid[c.geom1 + c.geom2 - mesa])
    return sum(M.body(f"f{i}").id in t for i in range(k))


def doblados(M, d, k):
    """Filtros que siguen dentro pero cayeron hacia delante (más de 25° respecto al respaldo)."""
    z = d.body("soporte").xmat.reshape(3, 3)[:, 1]; return sum(abs(d.body(f"f{i}").xmat.reshape(3, 3)[:, 2] @ z) < np.cos(np.radians(25)) for i in range(k))


def caso(a):
    nom, f, n, tipo, dirn = a; M, d, k = modelo(f, n, tipo == "golpe"); u = {"frente": (0, -1), "atras": (0, 1), "izq": (-1, 0), "der": (1, 0)}[dirn]
    for _ in range(1400): mujoco.mj_step(M, d)
    if tipo == "inclinar":
        for j in range(5000):
            t = np.radians(60 * j / 5000); M.opt.gravity[:] = 9.81 * np.array([u[0] * np.sin(t), u[1] * np.sin(t), -np.cos(t)]); mujoco.mj_step(M, d)
            if j % 50 == 0 and fuera(M, d, k): return nom, n, k * 4, tipo, dirn, f"{np.degrees(t):.0f}°"
        return nom, n, k * 4, tipo, dirn, ">60°"
    b = M.body("soporte").id; J = float(sys.argv[1]) if len(sys.argv) > 1 else .06                                                                         # N·s: una mano que topa de paso (≈ 0,3 kg a 0,2 m/s)
    for j in range(3600):
        d.xfrc_applied[b] = 0
        if j < 60: F = J / (60 * M.opt.timestep) * np.array([*u, 0]); c = d.xipos[b]; pt = np.array([c[0], c[1], .05]); d.xfrc_applied[b, :3] = F; d.xfrc_applied[b, 3:] = np.cross(pt - c, F)
        mujoco.mj_step(M, d)
    inc = np.degrees(np.arccos(np.clip(d.body("soporte").xmat[8], -1, 1))); return nom, n, k * 4, tipo, dirn, ("VUELCA" if inc > 30 else "en pie") + f", {4*fuera(M, d, k)} fuera" + (f" ({4*doblados(M, d, k)} se inclinan)" if doblados(M, d, k) else "")


if __name__ == "__main__":
    L = [(nm, f, n, t, q) for nm, f in (("boceto M", boceto), ("nuevo", nuevo)) for n in (8, 52, 100) for t in ("inclinar", "golpe") for q in ("frente", "atras", "izq", "der") if not (nm == "boceto M" and n == 100)]
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(caso, L))
    for nm in ("boceto M", "nuevo"):
        for n in (8, 52, 100):
            for t in ("inclinar", "golpe"):
                q = [r for r in R if r[0] == nm and r[1] == n and r[3] == t]
                if q: print(f"{nm:9} {n:3} filtros (entran {q[0][2]:3}) {t:9}", " · ".join(f"{r[4]}: {r[5]}" for r in q))
