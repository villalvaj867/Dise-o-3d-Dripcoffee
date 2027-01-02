"""Cálculo por elementos finitos de la L (ladrillos rectos de 8 nudos con modos incompatibles, malla que calza con las caras).
Compara secciones de pared con la misma carga: el ángulo de la esquina se abre o se cierra, o el tablero se vuelca.
Uso: python3 fem.py → tabla. Módulo E 2800 MPa supuesto (PLA impreso); las tensiones no dependen de E."""
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu, cg, LinearOperator
from functools import lru_cache
E, NU = 2800., .35
C = E / ((1 + NU) * (1 - 2 * NU)) * np.block([[np.full((3, 3), NU) + np.eye(3) * (1 - 2 * NU), np.zeros((3, 3))], [np.zeros((3, 3)), np.eye(3) * (1 - 2 * NU) / 2]])
SG = np.array([[i, j, k] for k in (-1, 1) for j in (-1, 1) for i in (-1, 1)], float)   # nudos del ladrillo


def bmat(dN):
    B = np.zeros((6, 3 * len(dN)))
    for a, (x, y, z) in enumerate(dN):
        B[:, 3 * a:3 * a + 3] = [[x, 0, 0], [0, y, 0], [0, 0, z], [y, x, 0], [0, z, y], [z, 0, x]]
    return B


@lru_cache(None)
def elem(hx, hy, hz):
    J = np.array([2 / hx, 2 / hy, 2 / hz]); vol = hx * hy * hz / 8; K = np.zeros((33, 33)); g = 1 / 3 ** .5
    def B(p):
        q = 1 + SG * p
        dN = np.stack([SG[:, 0] * q[:, 1] * q[:, 2], SG[:, 1] * q[:, 0] * q[:, 2], SG[:, 2] * q[:, 0] * q[:, 1]], 1) / 8 * J
        return np.hstack([bmat(dN), bmat(np.diag(-2 * p * J))])                       # + modos 1 - ξ²
    for p in SG * g: b = B(p); K += b.T @ C @ b * vol
    X = -np.linalg.solve(K[24:, 24:], K[24:, :24]); b0 = B(np.zeros(3))
    return K[:24, :24] + K[:24, 24:] @ X, C @ (b0[:, :24] + b0[:, 24:] @ X)


def lineas(cortes, h):
    c = sorted(set(np.round(cortes, 4))); out = [c[0]]
    for a, b in zip(c, c[1:]): out += list(np.linspace(a, b, max(1, int(np.ceil((b - a) / h - 1e-6))) + 1)[1:])
    return np.array(out)


class Malla:
    def __init__(s, cx, cy, cz, dentro, h=1.5, factor=None):
        s.g = [lineas(c, h if i < 2 else 1.6) for i, c in enumerate((cx, cy, cz))]
        n = [len(a) for a in s.g]; s.n = n; m = [(a[1:] + a[:-1]) / 2 for a in s.g]
        X, Y, Z = np.meshgrid(*m, indexing="ij"); ok = dentro(X, Y, Z); s.ijk = np.argwhere(ok)
        s.cen = np.stack([X[ok], Y[ok], Z[ok]], 1); s.d = np.stack([np.diff(s.g[a])[s.ijk[:, a]] for a in range(3)], 1).round(4)
        o = ((SG + 1) / 2).astype(int); nid = lambda q: (q[..., 0] * n[1] + q[..., 1]) * n[2] + q[..., 2]
        con = nid(s.ijk[:, None, :] + o[None]); s.u, inv = np.unique(con, return_inverse=True); s.con = inv.reshape(con.shape)
        s.xyz = np.stack([s.g[0][s.u // (n[1] * n[2])], s.g[1][s.u // n[2] % n[1]], s.g[2][s.u % n[2]]], 1)
        s.f = factor(*s.cen.T) if factor else np.ones(len(s.cen)); s.vol = (s.d.prod(1) * np.where(s.f < 1, 2 * s.f, 1)).sum(); dof = (s.con[:, :, None] * 3 + np.arange(3)).reshape(len(con), 24); s.dof = dof
        Ke = np.stack([elem(*t)[0] for t in map(tuple, s.d)]) * s.f[:, None, None]
        s.K = sp.csc_matrix((Ke.ravel(), (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())), shape=(3 * len(s.u),) * 2)
        s.S = np.stack([elem(*t)[1] for t in map(tuple, s.d)]) * s.f[:, None, None]

    def presion(s, eje, valor, peso):
        """Fuerza total 1 repartida en los nudos de la cara (eje = valor) con el peso dado."""
        w = np.zeros(len(s.u)); i = np.abs(s.xyz[:, eje] - valor) < 1e-3; w[i] = np.maximum(peso(s.xyz[i]), 0)
        return w / w.sum()

    def resolver(s, F, fijos):
        libre = np.ones(3 * len(s.u), bool); libre[fijos] = False; K = s.K[libre][:, libre]
        U = np.zeros((3 * len(s.u), F.shape[1])); U[libre] = splu(K, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0, options=dict(SymmetricMode=True)).solve(F[libre]); return U

    def tension(s, U): return np.einsum("eij,ej->ei", s.S, U[s.dof])


def caso_L(tp=3.36, tw=4., h=24., L=60., s=15.6, rib=0., paso=16., wr=1.7, M=1000., malla=1.5, piel=0., rho=.3, tapa=(0., 0.), g=0., pie=0., ventanas=False, donde=False):
    """piel > 0: pared hueca con dos pieles de ese grosor y relleno rho en hilos verticales a 45° (rigidez efectiva supuesta rho/2);
    tapa = (abajo, arriba) macizo de la placa de fondo, con el mismo relleno en medio; (0, 0) = placa maciza.
    pie = altura maciza de la pared sobre la placa (raíz).
    g = radio del refuerzo del rincón interior (media caña exterior al canal).
    L con brazos de largo exterior L. rib > 0: costillas exteriores de ese fondo y ancho wr cada `paso`."""
    a = L - tw - rib                                                       # extremo del brazo desde la cara interior del canal
    rs = [a - wr / 2 - k * paso for k in range(20) if a - wr / 2 - k * paso > (0)] if rib else []
    ri = [r for r in rs if r > s + tw + 4]
    def dentro(x, y, z):
        pl = (x > -tw) & (y > -tw) & (x < a) & (y < a) & ((x < s + tw) | (y < s + tw))
        can = ((x > 0) & (x < s) & (y > 0)) | ((y > 0) & (y < s) & (x > 0))
        sol = pl & ((z < tp) | ~can)
        for lst, ext in ((rs, True), (ri, False)):
            for r in lst:
                for u, v in ((x, y), (y, x)):
                    b = (np.abs(v - r) < wr / 2)
                    sol = sol | b & (((u > -tw - rib) & (u < -tw)) if ext else ((u > s + tw) & (u < s + tw + rib)))
        if g: k = s + tw; sol = sol | ((x > k) & (y > k) & (x < k + g) & (y < k + g) & (np.hypot(k + g - x, k + g - y) > g))
        if ventanas:                                                        # rombos del fondo (junta) y de las paredes exteriores (tornillo)
            zr = tp + h * .42; ro = lambda a, b: np.abs(a) + np.abs(b) < 4
            sol = sol & ~((z < tp) & (ro(x - 7.5, y - 15) | ro(x - 15, y - 7.5))) & ~((x < 0) & ro(y - 7.5, z - zr)) & ~((y < 0) & ro(x - 7.5, z - zr))
        return sol
    c = [-tw, 0, s, s + tw, a] + ([-tw - rib, s + tw + rib] if rib else []) + [r + q * wr / 2 for r in rs for q in (-1, 1)]
    if g: c += list(np.linspace(s + tw, s + tw + g, max(2, int(round(g / 1.1))) + 1))
    cz = [0, tp, tp + h] + ([tp + pie] if pie else []); factor = None
    if piel:
        c += [-tw + piel, -piel, s + piel, s + tw - piel, a - piel]; cz += [tapa[0], tp - tapa[1]] if tapa[0] else []
        def factor(x, y, z):
            d = np.minimum.reduce([np.maximum(a - x, 0), np.maximum(a - y, 0)])                          # distancia al extremo del brazo
            ext = ((x > -tw + piel) & (x < -piel) & (y > -tw + piel)) | ((y > -tw + piel) & (y < -piel) & (x > -tw + piel))
            inn = ((x > s + piel) & (x < s + tw - piel) & (y > s + piel)) | ((y > s + piel) & (y < s + tw - piel) & (x > s + piel))
            hueco = (z > tp) & (ext | inn) & (d > piel)
            if g:
                k = s + tw; en = (x > s + piel) & (y > s + piel) & (x < k + g) & (y < k + g)
                hueco = np.where(en & (z > tp), (np.hypot(k + g - x, k + g - y) > g + piel), hueco)
            if tapa[0]: hueco |= (z < tp) & (z > tapa[0]) & (z < tp - tapa[1])
            return np.where(hueco & ~((z > tp) & (z < tp + pie)), rho / 2, 1.)
    m = Malla(c, c, cz, dentro, malla, factor); x = m.xyz; z = lambda p: p[:, 2] >= tp - 1e-6
    res = {}; Fs = []
    def par(ext, intr):
        """Brazo 1 (a lo largo de y): presión en la cara exterior (ext) e interior (intr) con momento M; brazo 2 simétrico."""
        F = np.zeros((len(x), 3))
        for e in (0, 1):
            o = 1 - e; we = m.presion(e, 0., lambda p: ext(p[:, o]) * z(p)); wi = m.presion(e, s, lambda p: intr(p[:, o]) * (p[:, o] >= s - 1e-6) * z(p))
            f = M / abs((we * x[:, o]).sum() - (wi * x[:, o]).sum()); F[:, e] += f * (wi - we)
        return F.ravel()
    mi = (a + s) / 2
    Fs.append(par(lambda t: t - mi, lambda t: mi - t)); Fs.append(par(lambda t: a * .5 - t, lambda t: t - mi))      # abre, cierra
    # vuelco: tablero del brazo 1 empuja la boca de la pared exterior y el pie de la interior; placa apoyada en la mesa
    F = np.zeros((len(x), 3)); zz = lambda p: p[:, 2] - tp
    we = m.presion(0, 0., lambda p: zz(p) - h / 2); wi = m.presion(0, s, lambda p: (h / 2 - zz(p)) * z(p) * (p[:, 1] >= s - 1e-6))
    f = M / abs((we * x[:, 2]).sum() - (wi * x[:, 2]).sum()); F[:, 0] = f * (wi - we)
    i0 = np.argmin(np.abs(x - [-tw, -tw, 0]).sum(1)); i1 = np.argmin(np.abs(x - [a, -tw, 0]).sum(1)); i2 = np.argmin(np.abs(x - [-tw, a, 0]).sum(1))
    U = m.resolver(np.stack(Fs, 1), [3 * i0, 3 * i0 + 1, 3 * i0 + 2, 3 * i1 + 1, 3 * i1 + 2, 3 * i2 + 2])
    base = np.where(x[:, 2] < 1e-6)[0]; V = m.resolver(F.ravel()[:, None], np.concatenate([3 * base, 3 * base + 1, 3 * base + 2]))
    for n, u in zip(("abre", "cierra", "vuelca"), (*U.T, V[:, 0])):
        t = m.tension(u); w = m.cen[:, 2] > tp + .8; p = m.cen[:, 2] < tp
        res[n] = (t[w, 2].max(), np.abs(t[p][:, :2]).max(), np.abs(u.reshape(-1, 3)).max())
        if donde: q = np.abs(t[p][:, :2]).max(1); i = np.argsort(-q)[:3]; print(n, "placa", m.cen[p][i].round(1).tolist(), q[i].round(2).tolist(), "| capas", m.cen[w][t[w, 2].argmax()].round(1).tolist())
    return m.vol / 1000, res


def tabla(V, n=4):
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(n) as ex:
        fs = {k: ex.submit(caso_L, **v) for k, v in V.items()}
        print(f"{'con 1 N·m por esquina':34s}  cm³  | abre: capas / placa MPa, mm | cierra | vuelca")
        for k, f in fs.items():
            v, r = f.result(); print(f"{k:34s} {v:5.1f} | " + " | ".join(f"{a:5.2f} /{b:5.2f} {c:.3f}" for a, b, c in r.values()), flush=True)


def patron():
    """Comprobación del elemento: placa en voladizo 40 × 20 × 4 con 1 N/mm en la punta, contra la teoría de vigas."""
    m = Malla([0, 40], [0, 4], [0, 20], lambda x, y, z: x > -1, 1.5); x = m.xyz; F = np.zeros((len(x), 3)); F[:, 1] = 40 * m.presion(2, 20., lambda p: np.ones(len(p)))
    b = np.where(x[:, 2] < 1e-6)[0]; U = m.resolver(F.ravel()[:, None], np.concatenate([3 * b, 3 * b + 1, 3 * b + 2])).reshape(-1, 3)
    I = 40 * 4 ** 3 / 12; d = 40 * 20 ** 3 / (3 * E * I) + 1.2 * 40 * 20 / (E / (2 + 2 * NU) * 160)
    i = np.argmin(np.abs(m.cen - [20, .7, 10.4]).sum(1)); s = m.tension(U.ravel())[i, 2]; z, y = m.cen[i, 2], m.cen[i, 1]
    print(f"patrón: flecha {U[:, 1].max():.4f} mm (teoría {d:.4f}) · tensión {abs(s):.2f} MPa (teoría {40 * (20 - z) * (2 - y) / I:.2f})")


if __name__ == "__main__":
    patron()
    v = dict(L=60., tw=5.2, h=19.6, tp=3.28, piel=1.04, rho=.1, pie=1.12, g=10., ventanas=True)          # = plantilla.py + perfil de construir.sh
    tabla({"plantilla (hueca 5,2)": v, "sin rombos": dict(v, ventanas=False), "maciza 4, fondo 24 (foto)": dict(tw=4., L=60., h=24.), "maciza 3, fondo 24": dict(tw=3., L=60., h=24., tp=3.)})
