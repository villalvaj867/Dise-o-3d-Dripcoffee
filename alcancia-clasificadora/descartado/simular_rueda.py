"""Física del puñado (MuJoCo, cm-g-s): bandeja → rueda → ventanas → salidas.
Uso: python3 simular.py [monedas] [s_por_vuelta] [roce] [pruebas] [segundos]"""
import sys, os, mujoco, numpy as np
from multiprocessing import Pool
from medidas import *
S = .1
PAL, PR, CONO = (float(os.environ.get(k, v)) for k, v in (('PAL', 8), ('PR', 90), ('CONO', 0)))
REP = float(os.environ.get('REP', .3)); PISOS = [max(1.3, REP * d) for d in D_]; SK = float(os.environ.get('SK', 10.5)); PALETA = [(-1.5, 88), (-1.5 + SK, 101.9)]
E_RUE = float(os.environ.get('ERUE', E_RUE))
TILT = float(os.environ.get('TILT', TILT))


def modelo(lista, mu, pos):
    asset, est, rot = [], [], []
    def pieza(l, q):
        nm = f"m{len(asset)}"; asset.append(f'<mesh name="{nm}" vertex="{" ".join(f"{v:.5f}" for v in (np.asarray(q) * S).ravel())}"/>'); l.append(f'<geom type="mesh" mesh="{nm}"/>')
    P = lambda r, f: (r * np.sin(np.radians(f)), r * np.cos(np.radians(f)))    # f desde arriba, + derecha
    def anillo(l, r0, r1, f0, f1, z0, z1, paso=5, dy=0, r1b=None):
        n = max(1, int(np.ceil((f1 - f0) / paso))); f = np.linspace(f0, f1, n + 1)
        for a, b in zip(f, f[1:]):
            k = 1 / np.cos(np.radians((b - a) / 2)) ** .5
            pieza(l, [(x, y + dy, z) for z, R1, R0_ in ((z0, r1, r0), (z1, r1b[1] if r1b else r1, r1b[0] if r1b else r0)) for r in (R0_ * k, R1 * k) for x, y in (P(r, a), P(r, b))])
    # placa: repisa interior completa, exterior según ventana
    z1, z0 = -W_PL, -W_PL - E_CLAS
    anillo(est, 55, R0 + PISOS[0], 0, 360, z0, z1, dy=-HOLG)
    anillo(est, R0 + PISOS[0], 108, FIN, 360 + ESC[0], z0, z1, dy=-HOLG)
    for a, b, h in zip(ESC[1:], ESC[2:] + [FIN], PISOS[1:]): anillo(est, R0 + PISOS[0], R0 + h, a, b, z0, z1, dy=-HOLG)
    for a, b, h in zip(ESC, ESC[1:] + [FIN], ALT): anillo(est, R0 + h, 108, a, b, z0, z1, dy=-HOLG)
    anillo(est, 61, 64, 0, 360, -30, -8.8, 12)                                 # escudo, cara de arriba
    for f in ALETA:
        u, v = np.array(P(1, f)), np.array([P(1, f)[1], -P(1, f)[0]])
        pieza(est, [(*(u * r + v * s), z) for r in (64, 106) for s in (-.5, .5) for z in (-32, -8.9)])
    anillo(est, 108.5, 112, 0, 360, -32, 0, 6)                                 # pared
    anillo(est, R_LAB, 109, 90, 270, .5, 36, 6, r1b=(R_LAB + CONO, 109 + CONO))                                # bandeja: piso recto, a ras del hueco
    anillo(est, R_LAB, 109, 90, 270, 36, 50, 6, r1b=(R_LAB + CONO - 14, 109 + CONO))         # labio a 45° hacia dentro
    anillo(est, R_LAB, 109, -90, 90, .5, 14, 6)                                # cerco
    est.append(f'<geom type="cylinder" pos="0 0 {(-W_PL+10)/2*S}" size="{60.5*S} {(W_PL+10)/2*S}"/>')      # centro con borde
    # rueda
    zr0, zr1 = -W_PL + .1, -W_PL + .1 + E_RUE; H = hueco(7); c = np.array([0, R0 + AB / 2])
    anillo(rot, R_ARO, 107, 0, 360, zr0, 0, 6)                                 # aro grueso: piso giratorio y dientes
    for k in range(N_B):
        a = np.radians(360 / N_B * k); M = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        for i in range(len(H)):
            q = []; p0, p1 = H[i], H[(i + 1) % len(H)]
            if np.linalg.norm(p1 - p0) < .05: continue
            n_ = np.array([(p1 - p0)[1], -(p1 - p0)[0]]); n_ /= np.linalg.norm(n_)
            for p in (p0, p1, p0 + n_ * 2.4, p1 + n_ * 2.4): q += [(*(M @ p), z) for z in (zr0, zr1)]
            pieza(rot, q)
        b = a + np.pi / N_B; B = np.array([[np.cos(b), np.sin(b)], [-np.sin(b), np.cos(b)]])
        pieza(rot, [(*(B @ np.array(p)), z) for p in ((-2, 76), (2, 76), (-8, 102.5), (8, 102.5)) for z in (zr0, zr1)])
        if PAL: pieza(rot, [(*(B @ (np.array(p) + [s_, 0])), z) for p in PALETA for s_, z in ((-2.2, zr1 - .2), (2.2, zr1 - .2), (-.8, zr1 + PAL), (.8, zr1 + PAL))])
    g = f"0 {-981*np.cos(np.radians(TILT)):.2f} {-981*np.sin(np.radians(TILT)):.2f}"
    coins = "".join(f'<body name="c{i}" pos="{p[0]*S} {p[1]*S} {p[2]*S}" euler="{p[3]} {p[4]} 0"><freejoint name="j{i}"/><geom class="c" type="cylinder" size="{MON[t][1]/2*S} {MON[t][2]/2*S}" mass="{MON[t][3]}"/></body>' for i, (t, p) in enumerate(zip(lista, pos)))
    return f'''<mujoco><option timestep="0.0005" gravity="{g}" integrator="implicitfast" cone="elliptic" iterations="20"/><size memory="400M"/>
<default><geom friction="{mu} 0.001 0.0001" condim="3" solref="0.002 1" solimp="0.95 0.99 0.005"/><default class="e"><geom contype="1" conaffinity="2"/></default><default class="c"><geom contype="3" conaffinity="3"/></default></default>
<asset>{"".join(asset)}</asset><worldbody><body childclass="e">{"".join(est)}</body><body childclass="e"><joint name="g" type="hinge" axis="0 0 1" damping="3e4"/>{"".join(rot)}</body>{coins}</worldbody>
<actuator><velocity joint="g" kv="2e7" forcerange="-2e7 2e7"/></actuator></mujoco>'''


def prueba(a):
    n, T, mu, sem, dur = a; rng = np.random.default_rng(sem); lista = rng.integers(0, 6, n)
    pos = [(rng.uniform(-45, 45), -62 + 13 * (i // 3), 8 + 9 * (i % 3), rng.uniform(-40, 40), rng.uniform(-40, 40)) for i in range(n)]
    m = mujoco.MjModel.from_xml_string(modelo(lista, mu, pos)); d = mujoco.MjData(m); om = -2 * np.pi / T
    sal = {}; fmax = 0
    for k in range(int(dur / m.opt.timestep)):
        d.ctrl[0] = om if d.time > .7 else 0
        mujoco.mj_step(m, d)
        if k % 20: continue
        fmax = max(fmax, abs(d.actuator_force[0]))
        for i in range(n):
            if i in sal: continue
            p = d.body(f"c{i}").xpos / S
            if p[2] < -W_PL - 14: sal[i] = (d.time, np.degrees(np.arctan2(p[0], p[1])))
            elif np.hypot(p[0], p[1]) > 130 or p[2] > 90 : sal[i] = (d.time, None)
        if len(sal) == n: break
    r = []
    for i, (t, f) in sal.items():
        c = None if f is None else int(np.searchsorted(ALETA, f)) - 1
        r.append((int(lista[i]), c, t, f))
    quedan = [(MON[lista[i]][0], tuple((d.body(f"c{i}").xpos / S).round().astype(int))) for i in range(n) if i not in sal]
    return r, quedan, fmax / 1e7, d.time


if __name__ == "__main__":
    a = sys.argv[1:] + [None] * 5; n, T, mu, N, dur = int(a[0] or 20), float(a[1] or 8), float(a[2] or .3), int(a[3] or 4), float(a[4] or 30)
    with Pool(4) as p: R = p.map(prueba, [(n, T, mu, s, dur) for s in range(N)], chunksize=1)
    M = np.zeros((6, 8), int); ANG = [[] for _ in MON]
    for r, q, f, t in R:
        for i, c, _, f_ in r:
            M[i, 7 if c is None else (c if 0 <= c < 6 else 6)] += 1; ANG[i].append(999 if f_ is None else round(f_))
        print(f"  salen {len(r)}/{n} en {max([x[2] for x in r] + [0]):.1f} s (fin {t:.1f}), par máx. {f:.2f} N·m, quedan {q[:5]}")
    print("fila = moneda, columna = salida (6 = fuera de rango, 7 = se cayó)"); 
    for i in range(6): print(f"  {MON[i][0]:8s}", M[i], sorted(ANG[i]))
    print(f"bien clasificadas {np.trace(M[:, :6])}/{M.sum()}")
