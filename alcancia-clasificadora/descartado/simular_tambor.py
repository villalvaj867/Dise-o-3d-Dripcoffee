"""Física del puñado en el tambor (MuJoCo, cm-g-s).
Uso: [A0= A1= ...] python3 simular.py [monedas] [s_por_vuelta] [roce] [pruebas] [segundos]"""
import sys, os, mujoco, numpy as np
from multiprocessing import Pool
import medidas as q
for k in ("A0", "A1", "E"):
    if k in os.environ: setattr(q, k, float(os.environ[k]))
from medidas import *
S = .1
CH = float(os.environ.get('CH', 1.4))


def modelo(lista, mu, pos):
    asset, est, rot = [], [], []
    def pieza(l, p, extra=""):
        nm = f"m{len(asset)}"; asset.append(f'<mesh name="{nm}" vertex="{" ".join(f"{v:.5f}" for v in (np.asarray(p) * S).ravel())}"/>'); l.append(f'<geom type="mesh" mesh="{nm}" {extra}/>')
    def cara(k, poli_us, bisel=None):                       # polígono convexo (u, s) sobre la cara k → prisma de grosor E
        a = 2 * np.pi / N * k; p = []
        for u, s, g in [(u, s, g) for u, s in poli_us for g in (0, q.E)] + (bisel or []):
            for _ in (0,):
                x, y = u, -(q.apo(s) + g); p.append((x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), s))
        pieza(rot, p)
    for k in range(N):
        for s1_, s2_, h1, h2 in ((-3, 0, 12, 12), (0, 8, 12, 0)):        # labio de entrada con rampa
            a = 2 * np.pi / N * k; b_ = np.tan(np.pi / N) * (q.A0 + q.E)
            pts = [(sg * b_ * (q.A0 + 2 - h) / (q.A0 + q.E), -(q.A0 + 2 - h), s) for sg in (-1, 1) for s, h in ((s1_, 0), (s2_, 0), (s1_, h1 + 2), (s2_, h2 + 2))]
            pieza(rot, [(x * np.cos(a) - y * np.sin(a), x * np.sin(a) + y * np.cos(a), s) for x, y, s in pts])
        w = lambda s: np.tan(np.pi / N) * (q.apo(s) + q.E) 
        cara(k, [(-w(0), 0), (w(0), 0), (w(ENT), ENT), (-w(ENT), ENT)])
        for i in range(5):
            cs, cu, cl = celdas(i); r = AG[i] / 2 / np.cos(np.pi / 16)
            for c0, s0 in cs:
                t = np.radians(np.arange(0, 361, 22.5)); m = [(c0 + r * np.cos(a), s0 + r * np.sin(a)) for a in t]
                def borde(a): d = max(abs(np.cos(a)) / (cu / 2), abs(np.sin(a)) / (cl / 2)); return (c0 + np.cos(a) / d, s0 + np.sin(a) / d)
                for a, b, j in zip(t, t[1:], range(16)):
                    esq = np.arctan2(cl, cu); ex = [borde(x) for x in (esq, np.pi - esq, np.pi + esq, 2 * np.pi - esq) if a < x < b]
                    R2 = lambda x, g: (c0 + (r + CH) * np.cos(x), s0 + (r + CH) * np.sin(x), g)
                    cara(k, [borde(a), borde(b)] + ex, [R2(a, 0), R2(b, 0)] + [(*m[v], g) for v in (j, j + 1) for g in (CH, q.E)])
            for sg in (-1, 1):                  # lo que falta a los lados porque la cara se ensancha
                u0 = cu * COLS[i] / 2; s1, s2 = S0[i], S0[i + 1]
                cara(k, [(sg * u0, s1), (sg * w(s1), s1), (sg * w(s2), s2), (sg * u0, s2)])
    pieza_t = lambda p: pieza(est, p)
    # rampa de entrada: tolva con caída de 40° que termina dentro del tambor
    al = np.radians(40); y0 = -q.A0 + 17
    for s0, s1, x in ((6, -85, 1),):
        f = lambda s: y0 + (6 - s) * np.tan(al)
        pieza_t([(xx, f(s) - g, s) for xx in (-20, 20) for s in (s0, s1) for g in (0, 3)])
        for sg in (-1, 1): pieza_t([(sg * (20 + g), f(s) + h, s) for g in (0, 3) for s in (-3, s1) for h in (-3, 70)])
        for sg in (-1, 1): pieza_t([(sg * (20 + g), f(s) + h, s) for g in (0, 3) for s in (-3, s0) for h in (-3, 12)])
    coins = "".join(f'<body name="c{i}" pos="{p[0]*S} {p[1]*S} {p[2]*S}" euler="{p[3]} {p[4]} 0"><freejoint name="j{i}"/><geom class="c" type="cylinder" size="{MON[t][1]/2*S} {MON[t][2]/2*S}" mass="{MON[t][3]}"/></body>' for i, (t, p) in enumerate(zip(lista, pos)))
    return f'''<mujoco><option timestep="0.0005" gravity="0 -981 0" integrator="implicitfast" cone="elliptic" iterations="20"/><size memory="400M"/>
<default><geom friction="{mu} 0.001 0.0001" condim="3" solref="0.002 1" solimp="0.95 0.99 0.005"/><default class="e"><geom contype="1" conaffinity="2"/></default><default class="c"><geom contype="3" conaffinity="3"/></default></default>
<asset>{"".join(asset)}</asset><worldbody><body childclass="e">{"".join(est)}</body><body childclass="e"><joint name="g" type="hinge" axis="0 0 1" damping="3e4"/>{"".join(rot)}</body>{coins}</worldbody>
<actuator><velocity joint="g" kv="2e7" forcerange="-2e7 2e7"/></actuator></mujoco>'''


def prueba(a):
    n, T, mu, sem, dur = a; rng = np.random.default_rng(sem); lista = rng.integers(0, 6, n)
    pos = [(rng.uniform(-3, 3), 22 + 12 * (i // 3) + 16 * (i % 3), -30 - 18 * (i % 3), 90 + rng.uniform(-40, 40), rng.uniform(-40, 40)) for i in range(n)]
    m = mujoco.MjModel.from_xml_string(modelo(lista, mu, pos)); d = mujoco.MjData(m); om = -2 * np.pi / T
    sal = {}
    for k in range(int(dur / m.opt.timestep)):
        d.ctrl[0] = om; mujoco.mj_step(m, d)
        if k % 20: continue
        for i in range(n):
            if i in sal: continue
            p = d.body(f"c{i}").xpos / S
            if p[1] < -q.A1 * 1.16 - 12 or p[2] > LT + 12: sal[i] = (d.time, p[2])
        if len(sal) == n: break
    r = [(int(lista[i]), 5 if s > LT else int(np.searchsorted(S0, s)) - 1, t, s) for i, (t, s) in sal.items()]
    return r, [(MON[lista[i]][0], tuple(int(v) for v in d.body(f"c{i}").xpos / S)) for i in range(n) if i not in sal], d.time


if __name__ == "__main__":
    a = sys.argv[1:] + [None] * 5; n, T, mu, NP, dur = int(a[0] or 20), float(a[1] or 4), float(a[2] or .3), int(a[3] or 4), float(a[4] or 30)
    with Pool(min(4, NP)) as p: R = p.map(prueba, [(n, T, mu, s, dur) for s in range(NP)], chunksize=1)
    M = np.zeros((6, 7), int); P_ = [[] for _ in MON]
    for r, qd, t in R:
        for i, c, _, s in r: M[i, c if 0 <= c < 6 else 6] += 1; P_[i].append(round(s))
        print(f"  salen {len(r)}/{n} en {max([x[2] for x in r] + [0]):.1f} s, quedan {qd[:5]}")
    for i in range(6): print(f"  {MON[i][0]:8s}", M[i], sorted(P_[i]))
    print(f"bien clasificadas {np.trace(M[:, :6])}/{M.sum()}")
