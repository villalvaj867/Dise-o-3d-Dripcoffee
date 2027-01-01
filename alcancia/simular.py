"""Física del recorrido de la moneda (MuJoCo, unidades cm-g-s): ranura → bolsillo → vuelta por delante → conducto → bóveda.
La geometría se descompone en piezas convexas con las mismas medidas que alcancia.py.
Uso: python3 simular.py [segundos_por_vuelta] [roce] [pruebas] [--dos]"""
import sys, mujoco
from multiprocessing import Pool
from alcancia import *
S = .1


def malla(nombre, pts):
    return f'<mesh name="{nombre}" vertex="{" ".join(f"{x:.5f}" for x in (np.asarray(pts) * S).ravel())}"/>'


def borde(convexo, n):
    """Polígono convexo → n puntos equiespaciados por ángulo desde su centro."""
    p = np.array(convexo.to_polygons()[0]); return p


def complemento(pf, pb, zf, zb, c, R):
    """Cuñas convexas alrededor de un hueco convexo (contorno pf en zf y pb en zb), hasta la distancia R."""
    out = []
    for i in range(len(pf)):
        j = (i + 1) % len(pf); q = []
        for p, z in ((pf, zf), (pb, zb)):
            cc = c + p.mean(0) - pf.mean(0)                     # el centro sigue la inclinación del conducto
            for k in (i, j):
                u = p[k] - cc; q += [(*p[k], z), (*(cc + u / np.linalg.norm(u) * R), z)]
        out.append(q)
    return out


def modelo(mon, mu, n):
    asset, est, rot = [], [], []
    def pieza(l, tag, q):
        nm = f"{tag}{len(asset)}"; asset.append(malla(nm, q)); l.append(f'<geom type="mesh" mesh="{nm}"/>')
    # fondo del canal con el conducto inclinado
    W2 = W_DET + E_HUECO + E_ESC
    cs = CrossSection.batch_hull([CrossSection.circle(17.6, 28).translate(pol(R_B, A_OUT + d)) for d in (-5.5, 0, 5.5)])
    a = np.array(cs.to_polygons()[0]); b = a - [0, W2 - W_PL]
    for q in complemento(a, b, -W_PL, -W2, pol(R_B, A_OUT), 260): pieza(est, "f", q)
    # pared exterior, con la ranura abierta, y ranura del cuerpo
    x = pol(R_B, A_IN)[0]; t = np.radians(np.arange(0, 361, 5.0))
    for i in range(len(t) - 1):
        q = [(r * np.cos(s), r * np.sin(s)) for r in (R_CASA, 108) for s in (t[i], t[i + 1])]
        xs = [p[0] for p in q]; 
        if all(p[1] > 0 for p in q) and max(xs) > x - 16.3 and min(xs) < x + 16.3: continue
        pieza(est, "p", [(*p, z) for p in q for z in (-W_PL, -W_WEB)])
    for x0, x1, xr in ((x - 30, x - 16.3, x - 16.3), (x + 16.3, x + 34, x + 16.3)):
        y0 = np.sqrt(R_CASA**2 - xr**2); yo = np.sqrt(max(R_CASA**2 - (x0 if xr == x1 else x1)**2, 0))
        pieza(est, "s", [(X, Y, z) for X, Y in ((xr, y0), (xr, 140), (x0 if xr == x1 else x1, 140), (x0 if xr == x1 else x1, yo)) for z in (-W_PL, -W_WEB)])
    def caja(x0, x1, y0, y1, z0, z1):
        est.append(f'<geom type="box" pos="{(x0+x1)/2*S} {(y0+y1)/2*S} {(z0+z1)/2*S}" size="{(x1-x0)/2*S} {(y1-y0)/2*S} {(z1-z0)/2*S}"/>')
    caja(x - 30, x + 30, 95.4, 140, -W_WEB - .25, 2); caja(x - 30, x + 30, 95.4, 140, -12, -5.95)
    # corona: alma y paredes cónicas de los bolsillos
    for k in range(N_B):
        an = 360 / N_B * k; c0 = np.zeros(2); ca, sa = np.cos(np.radians(an)), np.sin(np.radians(an)); Rm = np.array([[ca, -sa], [sa, ca]])
        F, B = (petalo(r_, 15) + [R_B, 0] for r_ in (RB_F, RB_T))
        for i in range(1, len(F) - 2):                                          # fondo curvo
            q = []
            for p, z in ((F, -W_WEB), (B, -W_COR)):
                for m_ in (i, i + 1):
                    u = p[m_] - [R_B, 0]; q += [(*(Rm @ p[m_]), z), (*(Rm @ ([R_B, 0] + u / np.linalg.norm(u) * 21)), z)]
            pieza(rot, "b", q)
        for s_, i, j in ((1, 1, 0), (-1, -2, -1)):                              # flancos abiertos hasta el borde
            q = []
            for p, z in ((F, -W_WEB), (B, -W_COR)):
                u = p[j] - p[i]; A, Bq, Cq = u @ u, 2 * p[i] @ u, p[i] @ p[i] - R_COR**2
                E = p[i] + u * (-Bq + np.sqrt(Bq**2 - 4 * A * Cq)) / 2 / A
                q += [(*(Rm @ x_), z) for x_ in (p[i], E, pol(R_COR, s_ * 22.5), pol(63, s_ * 22.5))]
            pieza(rot, "v", q)
    rot.append(f'<geom type="cylinder" pos="0 0 {-W_WEB/2*S}" size="{R_COR*S} {W_WEB/2*S}"/>')
    coins = "".join(f'<body name="c{i}" pos="{(x + mon[i][2])*S} {(112 + 36*i)*S} {-4.3*S}"><freejoint name="j{i}"/><geom type="cylinder" size="{mon[i][0]/2*S} {mon[i][1]/2*S}" density="8.2"/></body>' for i in range(n))
    return f'''<mujoco><option timestep="0.0002" gravity="0 -981 0" integrator="implicitfast" cone="elliptic" iterations="30"/>
<size memory="200M"/><default><geom friction="{mu} 0.001 0.0001" condim="3" solref="0.001 1" solimp="0.95 0.99 0.005" margin="0"/>
<default class="e"><geom contype="1" conaffinity="2"/></default><default class="c"><geom contype="3" conaffinity="3"/></default></default>
<asset>{"".join(asset)}</asset><worldbody><body childclass="e">{"".join(est)}</body>
<body name="corona" childclass="e"><joint name="g" type="hinge" axis="0 0 1" damping="3e4"/>{"".join(rot)}</body>{coins.replace('<geom type="cylinder" size', '<geom class="c" type="cylinder" size')}</worldbody>
<actuator><velocity joint="g" kv="5e6" forcerange="-7.6e6 7.6e6"/></actuator></mujoco>'''


def prueba(a):
    nombre, T, mu, fase, semilla, dos = a
    rng = np.random.default_rng(semilla)
    dm, e = MONEDAS[nombre]; lib = 16.3 - dm / 2 - .1
    mon = [(dm, e, rng.uniform(-lib, lib)) for _ in range(2 if dos else 1)]
    m = mujoco.MjModel.from_xml_string(modelo(mon, mu, len(mon))); d = mujoco.MjData(m)
    d.joint("g").qpos[0] = np.radians(fase); om = 2 * np.pi / T; d.ctrl[0] = om; d.joint("g").qvel[0] = om
    sal = {}; fmax = 0; ang = []; freno = 0
    for k in range(int(2.3 * abs(T) / m.opt.timestep)):
        mujoco.mj_step(m, d)
        if k % 25: continue
        fmax = max(fmax, abs(d.actuator_force[0] - 3e4 * om))
        freno += d.joint("g").qvel[0] < .3 * om
        for i in range(len(mon)):
            p = d.body(f"c{i}").xpos / S
            if i == 0: ang.append((np.degrees(np.arctan2(p[1], p[0])) % 360, np.hypot(p[0], p[1])))
            if i not in sal and p[2] < -W_DET - 8: sal[i] = d.time
        if len(sal) == len(mon): break
    dentro = [x for x, r in ang if r < 85]
    return nombre, fase, len(sal) == len(mon), max(sal.values(), default=np.nan), fmax / 7.6 / 1e5, freno, (dentro[0] if dentro else np.nan, ang[-1]), [tuple(np.round(d.body(f"c{i}").xpos / S, 1)) for i in range(len(mon))]


def grabar(salida, T=6.0, fps=24, dur=9.0):
    """Recorrido real de cuatro monedas para la animación: posición y giro por fotograma."""
    plan = [("25 ctvs", 0), ("50 ctvs", 1), ("1 dolar", 2), ("10 ctvs", 3)]
    mon = [(*MONEDAS[n], 0.0) for n, _ in plan]
    m = mujoco.MjModel.from_xml_string(modelo(mon, .3, 4)); d = mujoco.MjData(m); om = 2 * np.pi / T; d.ctrl[0] = om
    d.joint("g").qpos[0] = np.radians(96); x = pol(R_B, A_IN)[0]; out = []; libre = [False] * 4; d.joint("g").qvel[0] = om
    for k in range(int(dur / m.opt.timestep)):
        for i, (_, b) in enumerate(plan):                                       # cada una cuando pasa su bolsillo
            if libre[i]: continue
            libre[i] = np.degrees(d.joint("g").qpos[0]) >= 103 + 45 * b
            d.joint(f"j{i}").qpos[:] = [x * S, (118 if libre[i] else 300 + 60 * i) * S, -4.3 * S, 1, 0, 0, 0]; d.joint(f"j{i}").qvel[:] = 0
        mujoco.mj_step(m, d)
        if k % round(1 / fps / m.opt.timestep) == 0:
            out.append([d.joint("g").qpos[0]] + [v for i in range(4) for v in (*(d.body(f"c{i}").xpos / S), *d.body(f"c{i}").xquat)])
    np.save(salida, np.array(out)); print("fotogramas", len(out), "profundidad final", [round(out[-1][1 + 7 * i + 2]) for i in range(4)])


if __name__ == "__main__" and sys.argv[1:2] == ["--grabar"]: grabar(sys.argv[2])
elif __name__ == "__main__":
    T = float(sys.argv[1]) if len(sys.argv) > 1 else 4; mu = float(sys.argv[2]) if len(sys.argv) > 2 else .3; n = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    casos = [(c, T, mu, 45 / n * k, 100 * i + k, "--dos" in sys.argv) for i, c in enumerate(MONEDAS) for k in range(n)]
    with Pool(4) as p: R = p.map(prueba, casos, chunksize=1)
    print(f"{T} s/vuelta, roce {mu}{', dos monedas seguidas' if '--dos' in sys.argv else ''}")
    for c in MONEDAS:
        r = [x for x in R if x[0] == c]
        print(f"  {c:8s} llegan a la bóveda {sum(x[2] for x in r)}/{len(r)} · en {np.nanmin([x[3] for x in r] + [99]):.1f}–{np.nanmax([x[3] for x in r] + [0]):.1f} s · fuerza extra máx. en el dedo {max(x[4] for x in r):.1f} N · frenazos {max(x[5] for x in r)}")
        for x in r:
            if not x[2]: print("     no salió: fase", x[1], "posición", x[7])
