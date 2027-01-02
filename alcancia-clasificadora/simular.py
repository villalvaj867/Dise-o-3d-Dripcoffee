"""Física del puñado (MuJoCo, cm-g-s): bandeja → rueda → ventanas → salidas.
Uso: python3 simular.py [monedas] [s_por_vuelta] [roce] [pruebas] [segundos]"""
import sys, os, mujoco, numpy as np
from multiprocessing import Pool
from medidas import *
S = .1
K0 = float(os.environ.get('K0', .7))
R_CONO, RF2, PARM = float(os.environ.get('CON', 67)), float(os.environ.get('RF2', 110)), float(os.environ.get('PARM', .6))    # cono del centro, cerco abierto, par que aguanta la mano (N·m)
KF, PRE, R_FLAP = float(os.environ.get('KF', 26)), float(os.environ.get('PRE', .15)), 107.0     # resorte N·mm/rad, precarga rad, pivote
PAL, PR, CONO = (float(os.environ.get(k, v)) for k, v in (('PAL', 6), ('PR', 90), ('CONO', 0)))
REP = float(os.environ.get('REP', .18)); PISOS = [max(1.3, REP * d * k) for d, k in zip(D_, (K0, .85, 1, 1.2, 1.2, 1.2))]; RAS = float(os.environ.get('RAS', 2.5)); FR = float(os.environ.get('FR', -78)); SK = float(os.environ.get('SK', 10.5)); PR = float(os.environ.get('PR', 94)); PALETA = [(-1.5, PR), (-1.5 + SK * (101.9 - PR) / 14, 101.9)]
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
    anillo(est, 60, 63.4, 0, 360, -18, -9.5, 12)                               # trasera: canto por el que resbalan
    for f in (ALETA[1], ALETA[2], ALETA[5]):
        u, v = np.array(P(1, f)), np.array([P(1, f)[1], -P(1, f)[0]])
        pieza(est, [(*(u * r + v * s), z) for r in (62, 104) for s in (-1, 1) for z in (-45, -9.5)])
    for x in (-7.5, 28.7): pieza(est, [(x + s, y, z) for s in (-3.6, 3.6) for y in (55, 104) for z in (-18, -9.5)] + [(x + s, y, -45) for s in (-.5, .5) for y in (40, 104)])
    anillo(est, 108.5, 112, 0, 360, -32, 0, 6)                                 # pared
    anillo(est, R_LAB, 109, 90, 270, .5, 36, 6, r1b=(R_LAB + CONO, 109 + CONO))                                # bandeja: piso recto, a ras del hueco
    anillo(est, R_LAB, 109, 90, 270, 36, 50, 6, r1b=(R_LAB + CONO - 14, 109 + CONO))         # labio a 45° hacia dentro
    anillo(est, 103.2, 104.8, -92, -82.5, .5, 8, 6)                                           # cerco estrecho junto a la cola
    anillo(est, 106.5, 112, -82.5, 90, .5, 8, 6, r1b=(RF2, 120))                                # cerco
    flap = []; px, py = P(R_FLAP, FR)
    u = np.array(P(1, FR)); v = np.array([-u[1], u[0]])                          # u hacia fuera, v a un lado: marco local con origen en el pivote
    bl = lambda l, d0, d1, z0_, z1_, e0=1.2, e1=1.2: pieza(l, [(*(-u * d + v * s), z) for d, e in ((d0, e0), (d1, e1)) for s in (-e, e) for z in (z0_, z1_)])
    bl(flap, R_FLAP - 91, R_FLAP - 62.5, -W_PL + RAS + 1.0, 8)
    pieza(flap, [(*(-u * d + v * s), z) for d in (R_FLAP - 91, R_FLAP - 62.5) for s, z in ((-1.2, -W_PL + RAS + 1.0), (-.2, -W_PL + RAS), (.2, -W_PL + RAS), (1.2, -W_PL + RAS + 1.0))])
    bl(flap, 0, R_FLAP - 88, PAL - 3.5, 8)
    est.append(f'<geom type="cylinder" pos="0 0 {(-W_PL+8.4)/2*S}" size="{60.5*S} {(W_PL+8.4)/2*S}"/>')      # centro con borde
    # rueda
    for a in range(0, 360, 30): pieza(rot, [(*P(r_, a + b), z) for b in (0, 30) for r_, z in ((60, -5.2), (R_CONO, -5.2), (60, -5.2 + R_CONO - 61), (61, -5.2 + R_CONO - 61))])   # cono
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
<asset>{"".join(asset)}</asset><worldbody><body childclass="e">{"".join(est)}</body><body childclass="e"><joint name="g" type="hinge" axis="0 0 1" damping="3e4"/>{"".join(rot)}</body><body childclass="e" pos="{px*S} {py*S} 0"><joint name="fz" type="slide" axis="0 0 1" stiffness="3e6" damping="2e3" limited="true" range="0 .3"/><joint name="f" type="hinge" axis="0 0 1" stiffness="{KF*1e4}" springref="{-np.degrees(PRE)}" damping="6e3" limited="true" range="0 {os.environ.get('FMAX', 50)}"/>{"".join(flap)}</body>{coins}</worldbody>
<actuator><velocity joint="g" kv="3e7" forcerange="-{PARM*1e7} {PARM*1e7}"/></actuator></mujoco>'''


def casilla(p):
    f = np.degrees(np.arctan2(p[0], p[1])); c = 0 if f < ALETA[1] else 1 if f < ALETA[2] else 2 if p[0] < -7.5 else 3 if p[0] < 28.7 else 4 if f < ALETA[5] else 5
    return c, f


def prueba(a, rec=None):
    n, T, mu, sem, dur = a; rng = np.random.default_rng(sem); lista = rng.integers(0, 6, n)
    pos = [(rng.uniform(-45, 45), -62 + 13 * (i // 3), 8 + 9 * (i % 3), rng.uniform(-40, 40), rng.uniform(-40, 40)) for i in range(n)]
    m = mujoco.MjModel.from_xml_string(modelo(lista, mu, pos)); d = mujoco.MjData(m); om = -2 * np.pi / T
    sal = {}; fmax = 0; atr = 0; lento = 0; hasta = -1
    for k in range(int(dur / m.opt.timestep)):
        d.ctrl[0] = 0 if d.time < .7 else (-om if d.time < hasta else om)
        mujoco.mj_step(m, d)
        if rec is not None and len(rec) <= d.time * 24:                                       # grabación a 24 fps: rueda, paleta y monedas
            rec.append((d.joint('g').qpos[0], d.joint('f').qpos[0], np.array([np.r_[d.body(f'c{i}').xpos / S, d.body(f'c{i}').xquat] for i in range(n)])))
        if k % 20: continue
        lento = lento + 1 if d.time > 1.2 and d.time > hasta + .3 and abs(d.joint('g').qvel[0]) < .35 * abs(om) else 0
        if lento > 30: atr += 1; hasta = d.time + .8; lento = 0
        fmax = max(fmax, abs(d.actuator_force[0]))
        for i in range(n):
            if i in sal: continue
            p = d.body(f"c{i}").xpos / S
            if p[2] < -24: sal[i] = (d.time, casilla(p))
            elif np.hypot(p[0], p[1]) > 130 or p[2] > 90 : sal[i] = (d.time, None)
        if len(sal) == n: break
    r = []
    for i, (t, f) in sal.items():
        c, f = f if f else (None, None)
        r.append((int(lista[i]), c, t, f))
    quedan = [(MON[lista[i]][0], tuple((d.body(f"c{i}").xpos / S).round().astype(int))) for i in range(n) if i not in sal]
    return r, quedan, atr, d.time


if __name__ == "__main__":
    if "--grabar" in sys.argv:                                                                 # --grabar salida.npy monedas semilla segundos
        k = sys.argv.index("--grabar"); n, se, du = (int(v) for v in sys.argv[k + 2:k + 5]); g = []
        print(prueba((n, 9, .3, se, du), g)[0]); li = np.random.default_rng(se).integers(0, 6, n)
        np.save(sys.argv[k + 1], np.array([(a, b, c, li) for a, b, c in g], object), allow_pickle=True); print(len(g), "cuadros"); sys.exit()
    a = sys.argv[1:] + [None] * 5; n, T, mu, N, dur = int(a[0] or 20), float(a[1] or 8), float(a[2] or .3), int(a[3] or 4), float(a[4] or 30)
    with Pool(4) as p: R = p.map(prueba, [(n, T, mu, s, dur) for s in range(N)], chunksize=1)
    M = np.zeros((6, 8), int); ANG = [[] for _ in MON]
    for r, q, f, t in R:
        for i, c, _, f_ in r:
            M[i, 7 if c is None else (c if 0 <= c < 6 else 6)] += 1; ANG[i].append(999 if f_ is None else round(f_))
        print(f"  salen {len(r)}/{n} en {max([x[2] for x in r] + [0]):.1f} s (fin {t:.1f}), regresos {f}, quedan {q[:5]}")
    print("fila = moneda, columna = salida (6 = fuera de rango, 7 = se cayó)"); 
    for i in range(6): print(f"  {MON[i][0]:8s}", M[i], sorted(ANG[i]))
    print(f"bien clasificadas {np.trace(M[:, :6])}/{M.sum()}")
