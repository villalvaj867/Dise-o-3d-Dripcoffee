"""Rigidez por piezas (cubos de ../puente-dripper/rigidez.py). Uso: python3 rigidez.py aro|silla|pie [h] (segundos por pieza; lanzarlas en paralelo).
Carga: Vector 390 g + papel, café y agua = 7 N, a 78 mm del mástil. E 1900 MPa supuesto, a temperatura ambiente; piezas huecas (0,82 mm de piel = 2 trazos,
relleno al 4 %: del lado seguro); juntas apretadas = unidas. aro: fijo en el agujero del mástil. silla/pie: con un trozo de mástil que recibe 7 N y 0,55 N·m;
apoyan solo en la franja de los brazos bajo el centro del dripper y en el canto de atrás. El mástil se suma como viga Ø17,2."""
import sys
a = sys.argv[1:]; sys.argv = ["x"]; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "puente-dripper")); import rigidez as Z
import scipy.ndimage as nd, scipy.sparse as sp, scipy.sparse.linalg as sl, pyamg
from mastil import *
def malla(m, macizo=None):
    import tempfile; f = tempfile.mktemp(suffix=".stl"); tri(m).export(f); V, b0 = Z.voxeles(f); h = Z.h; X = np.indices(V.shape).reshape(3, -1).T * h + b0 + h / 2
    hue = nd.binary_erosion(np.pad(V, 1), np.ones((3, 3, 3)), 1)[1:-1, 1:-1, 1:-1]
    if macizo: hue &= ~macizo(X).reshape(V.shape)
    e = np.where(hue, .04, 1.0)[V]; n = np.array(V.shape) + 1; c = np.argwhere(V); off = np.array([[i, j, l] for i in (0, 1) for j in (0, 1) for l in (0, 1)])
    u, inv = np.unique(np.ravel_multi_index((c[:, None] + off).reshape(-1, 3).T, n), return_inverse=True); ids = inv.reshape(-1, 8); P = np.array(np.unravel_index(u, n)).T * h + b0
    E = (ids[:, :, None] * 3 + np.arange(3)).reshape(-1, 24); N = len(u) * 3
    return sp.coo_matrix((np.outer(e, Z.Ke().ravel()).ravel(), (np.repeat(E, 24, 1).ravel(), np.tile(E, (1, 24)).ravel())), (N, N)).tocsr(), P, len(c)
def resuelve(K, P, fijo, cargas):
    N = len(P) * 3; L = ~np.repeat(fijo, 3); R = np.zeros((N, 6)); w = P - P.mean(0); R[0::3, 0] = R[1::3, 1] = R[2::3, 2] = 1
    R[1::3, 3], R[2::3, 3], R[0::3, 4], R[2::3, 4], R[0::3, 5], R[1::3, 5] = -w[:, 2], w[:, 1], w[:, 2], -w[:, 0], -w[:, 1], w[:, 0]
    A = K[L][:, L].tobsr((3, 3)); M = pyamg.smoothed_aggregation_solver(A, B=R[L], strength=("symmetric", {"theta": .0}), max_coarse=400).aspreconditioner(); o = []
    for F in cargas: x = np.zeros(N); x[L], ok = sl.cg(A, F.ravel()[L], rtol=1e-4, maxiter=900, M=M); assert ok == 0; o.append(x.reshape(-1, 3))
    return o
def caso(n):
    if n == "aro":
        K, P, nc = malla(aro()); rr = np.hypot(P[:, 0], P[:, 1] + BR); se = (P[:, 2] < PL) & (rr < 41.5)          # el dripper carga en todo el asiento (marco de impresión: +z es hacia abajo en uso)
        F = np.zeros_like(P); F[se, 2] = 7 / se.sum(); x, = resuelve(K, P, np.hypot(P[:, 0], P[:, 1]) < RM + HB + Z.h, [F]); A = np.c_[np.ones(se.sum()), P[se, 0], P[se, 1] + BR]; c = np.linalg.lstsq(A, x[se, 2], rcond=None)[0]
        print(f"aro: {nc} cubos · el centro del dripper baja {c[0]:.2f} mm y se inclina {np.degrees(np.hypot(*c[1:])):.2f}°")
    else:
        b = silla() if n == "silla" else pie(); H = 30; K, P, nc = malla(une([b, cil(RR, T - 14, T + 2), cil(RM - 1, T, T + H)]), lambda X: np.hypot(X[:, 0], X[:, 1]) < RM)
        fr = (P[:, 1] < YB - 50) & (P[:, 1] > YB - 79); tr = P[:, 1] > YB - 3
        fijo = (np.abs(P[:, 2]) < Z.h * .55) & fr & (np.abs(P[:, 0]) < BX / 2) if n == "silla" else (P[:, 2] < P[:, 2].min() + .1) & (fr | tr)
        m = (P[:, 2] > T + 4) & (np.hypot(P[:, 0], P[:, 1]) < RM); q = P - P[m].mean(0); I = (q[m, 1] ** 2 + q[m, 2] ** 2).sum(); J = (q[m, 0] ** 2 + q[m, 2] ** 2).sum(); G = []
        for My, Mx in ((546.0, 0), (0, 546.0)):                                                     # N·mm: aro al frente · aro girado 90°
            F = np.zeros_like(P); F[m, 2] = -7 / m.sum(); F[m, 1] += -My * q[m, 2] / I; F[m, 2] += My * q[m, 1] / I; F[m, 0] += -Mx * q[m, 2] / J; F[m, 2] += Mx * q[m, 0] / J; G.append(F)
        x, y = resuelve(K, P, fijo, G); gi = abs((x[m, 1] * q[m, 2] - x[m, 2] * q[m, 1]).sum() / I); g2 = abs((y[m, 0] * q[m, 2] - y[m, 2] * q[m, 0]).sum() / J)
        print(f"{n}: {nc} cubos · el mástil se inclina {np.degrees(gi):.2f}° (baja {gi*BR:.2f} mm el dripper) · con el aro girado 90°: {np.degrees(g2):.2f}°")
if a[1:]: Z.h = float(a[1])
if __name__ == "__main__":
    I = np.pi * 8.6 ** 4 / 4; f = 546 * 130 / 1900 / I; print(f"mástil (viga, 130 mm): {np.degrees(f):.2f}°, baja {f*BR:.2f} mm el dripper") if a[0] == "aro" else None; caso(a[0])
