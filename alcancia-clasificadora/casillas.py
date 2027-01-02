"""Segunda mitad del recorrido: de cada ventana a su casilla en la caja real. Capacidad por casilla y caída física (MuJoCo).
Uso: python3 casillas.py [monedas_por_tipo]"""
import sys, mujoco
from multiprocessing import Pool
import clasificadora as K
from clasificadora import *
SAL = [-64, -38, -17, 11, 33, 69]                                   # ángulo de salida de cada moneda medido en simular.py
VAL = [.10, .01, .05, .25, 1, .50]


def muros():
    """Tramos convexos de las divisiones (los mismos de caja()), más aletas, grapas y paredes, en cm."""
    o = []; fuera = CrossSection.batch_hull; orig = CrossSection.batch_hull
    def espia(l): r = orig(l); o.append(r); return r
    CrossSection.batch_hull = staticmethod(espia); C = caja(); CrossSection.batch_hull = orig
    lib = mundo(prisma(CrossSection.square([600, 600], True), W_E + .5, 400))
    return C, [p for c in o for p in [c.extrude(204) ^ lib] if p.volume() > 1]


def hueco_casillas(C):
    """Seis huecos cerrados bajo la tapa."""
    b = C.bounding_box(); blo = Manifold.cube([b[3] - b[0] - 2, 224, b[5]]).translate([b[0] + 1, b[1] + .8, 1.6])
    lib = mundo(prisma(CrossSection.square([600, 600], True), W_E + 1.0, 400))
    h = (blo ^ lib) - C; per = C.hull()                              # la caja es convexa por fuera
    return sorted([p for p in (h ^ per).decompose() if p.volume() > 2e4], key=lambda p: -p.volume())


def caida(a):
    i, n, sem = a; C, mu = muros(); H = hueco_casillas(C); r = np.random.default_rng(sem); g = []; as_ = []
    def malla(m):
        v = np.asarray(m.to_mesh().vert_properties)[:, :3]; as_.append(f'<mesh name="m{len(as_)}" vertex="{" ".join(f"{x * .1:.4f}" for x in v.ravel())}"/>'); g.append(f'<geom type="mesh" mesh="m{len(as_) - 1}"/>')
    for p in mu: malla(p)
    for f in (q.ALETA[1], q.ALETA[2], q.ALETA[5]): malla(mundo(prisma(caja2(-1, 1, 62, 104).rotate(-f), W_TR + .1, W_E)))
    for x in XB: malla(mundo(prisma(caja2(x - 3.6, x + 3.6, 50, 104), W_TR + .1, W_E)))
    malla(mundo(cil(63.4, -W_E, -W_TR - .1, n=48))); malla(mundo(prisma(rect(240, 240, 1), 0, W_TR - 3.2)))           # trasera y placa como tope
    b = C.bounding_box(); per = C.hull()
    for s in (-1, 1): malla(Manifold.cube([2, 260, 210]).translate([s * 122.1 - 1, -136, 0]))
    malla(Manifold.cube([250, 2, 210]).translate([-125, b[1] - .7, 0])); malla(Manifold.cube([250, 2, 60]).translate([-125, b[4] - 1.3, 0])); malla(Manifold.cube([250, 230, 2]).translate([-125, -136, -.4]))
    d, e = q.MON[i][1:3]; w = W_TR + e / 2 + .3; c = []
    for k in range(n):
        x, y = P(q.R0 + q.PISOS[i] + d / 2 + 1, SAL[i] + r.uniform(-4, 4)); yy, zz = fu(y, w); c.append(f'<body name="c{k}" pos="{x*.1} {yy*.1} {zz*.1}" euler="{-q.TILT if 0 else q.TILT - 90 + 90} 0 0"><freejoint/><geom class="c" type="cylinder" size="{d/20} {e/20}" mass="{q.MON[i][3]}"/></body>')
    x = f'''<mujoco><option timestep="0.0005" gravity="0 0 -981" integrator="implicitfast" cone="elliptic"/><size memory="200M"/><default><geom friction=".3 .001 .0001" condim="3" solref="0.002 1"/><default class="c"><geom contype="2" conaffinity="1"/></default></default>
<asset>{"".join(as_)}</asset><worldbody>{"".join(g)}{"".join(c)}</worldbody></mujoco>'''
    m = mujoco.MjModel.from_xml_string(x); D_ = mujoco.MjData(m)
    while D_.time < 1.6: mujoco.mj_step(m, D_)
    o = []
    for k in range(n):
        p = D_.body(f"c{k}").xpos * 10; z = max(p[2], 3); t = Manifold.cube([.4, .4, .4], True).translate([p[0], p[1], z])
        j = [n_ for n_, h in enumerate(H) if (h ^ t).volume() > .001]; o.append((j[0] if j else None, tuple(p.round())))
    return i, o


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    with Pool(4) as p: R = p.map(caida, [(i, n, i) for i in range(6)], chunksize=1)
    H = hueco_casillas(caja()); tot = 0
    for i, o in R:
        js = [j for j, _ in o]; j = max(set(js), key=js.count); v = H[j].volume() if j is not None else 0; d, e = q.MON[i][1:3]; nm = int(v * .6 * .55 / (np.pi * d * d / 4 * e)); tot += nm * VAL[i]
        print(f"{q.MON[i][0]:8s} casillas donde caen {sorted(js, key=str)} · {v/1e6:.2f} L · ≈ {nm} monedas (60 % de altura útil, empaque 55 %) = $ {nm * VAL[i]:.0f}", [x for x in o if x[0] != j][:3])
    print(f"total ≈ $ {tot:.0f} · huecos", [round(h.volume() / 1e6, 2) for h in H])
