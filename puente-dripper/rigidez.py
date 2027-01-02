"""Rigidez por elementos finitos (cubos de 0,8 mm, pies articulados en la báscula). E 1900 MPa supuesto para PETG impreso, a temperatura ambiente.
Casos: 1,2 kg repartidos en la placa · empujón de 3 N hacia un lado y hacia el frente, arriba. Uso: python3 rigidez.py stl/uso/cinta.stl ...
Con pieza.stl:N la pieza se calcula hueca: N cubos de pared y, dentro, relleno al 15 % con el 4 % de la rigidez (del lado seguro)."""
import sys, numpy as np, trimesh, pyamg, scipy.ndimage as nd, scipy.sparse as sp, scipy.sparse.linalg as sl
from PIL import Image, ImageDraw
E, NU, h = 1900.0, 0.38, 0.82           # 3 cubos en los 2,47 mm de pared
def voxeles(f):
    t = trimesh.load(f, process=False); t.merge_vertices(); b0, b1 = t.bounds; n = np.ceil((b1 - b0) / h).astype(int); S = 4; V = np.zeros(n, bool)
    zs = b0[2] + (np.arange(n[2]) + .5) * h
    for k, s in enumerate(t.section_multiplane([0, 0, 0], [0, 0, 1], zs)):
        if s is None: continue
        im = Image.new("L", (n[0] * S, n[1] * S)); d = ImageDraw.Draw(im); T = s.metadata["to_3D"]
        for p in s.polygons_full:
            q = lambda r: [tuple((np.array([x, y]) + T[:2, 3] - b0[:2]) / h * S) for x, y in r.coords]
            d.polygon(q(p.exterior), fill=1); [d.polygon(q(r), fill=0) for r in p.interiors]
        V[:, :, k] = np.asarray(im).T.reshape(n[0], S, n[1], S).mean((1, 3)) >= .5
    return V, b0
def Ke():
    g = np.array([-1, 1]) / 3 ** .5; C = np.zeros((6, 6)); l = E * NU / (1 + NU) / (1 - 2 * NU); G = E / 2 / (1 + NU); C[:3, :3] = l; C[range(3), range(3)] += 2 * G; C[range(3, 6), range(3, 6)] = G
    N = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]); K = np.zeros((24, 24))
    def B(x, sh=True):
        d = np.array([[N[a, i] / 8 * np.prod([1 + N[a, j] * x[j] for j in range(3) if j != i]) for a in range(8)] for i in range(3)]) * 2 / h; b = np.zeros((6, 24))
        for a in range(8):
            X, Y, Z = d[:, a]; c = 3 * a; b[0, c] = X; b[1, c + 1] = Y; b[2, c + 2] = Z; b[3, c:c + 2] = Y, X; b[4, c + 1:c + 3] = Z, Y; b[5, [c, c + 2]] = Z, X
        return b
    for p in g:                                                    # cortante integrado en el centro de su plano: sin bloqueo a flexión
        for q in g:
            for r in g:
                b = B((p, q, r)); b[3] = B((0, 0, r))[3]; b[4] = B((p, 0, 0))[4]; b[5] = B((0, q, 0))[5]; K += b.T @ C @ b * (h / 2) ** 3
    return K
def calcula(f):
    f, _, hu = f.partition(":"); V, b0 = voxeles(f); e = np.ones(V.shape) if not hu else np.where(nd.binary_erosion(np.pad(V, 1), np.ones((3, 3, 3)), int(hu))[1:-1, 1:-1, 1:-1], .04, 1.0); e = e[V]; n = np.array(V.shape) + 1; c = np.argwhere(V); off = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    ids = np.ravel_multi_index((c[:, None] + off).reshape(-1, 3).T, n).reshape(-1, 8); u, inv = np.unique(ids, return_inverse=True); ids = inv.reshape(-1, 8)
    P = np.array(np.unravel_index(u, n)).T * h + b0; D = (ids[:, :, None] * 3 + np.arange(3)).reshape(-1, 24); k = Ke(); m = len(u) * 3
    K = sp.coo_matrix((np.outer(e, k.ravel()).ravel(), (np.repeat(D, 24, 1).ravel(), np.tile(D, (1, 24)).ravel())), (m, m)).tocsr()
    fijo = np.zeros(m, bool); pie = P[:, 2] < P[:, 2].min() + .1; fijo[np.flatnonzero(np.repeat(pie, 3))] = True
    top = P[:, 2] > P[:, 2].max() - .1; ap = top & (np.hypot(P[:, 0], P[:, 1] - (-4 if "cinta" in f else 0)) < 49); L = ~fijo; A = K[L][:, L]; 
    R = np.zeros((m, 6)); q = P - P.mean(0); R[0::3, 0] = R[1::3, 1] = R[2::3, 2] = 1                # movimientos rígidos: multimalla para elasticidad
    R[1::3, 3], R[2::3, 3], R[0::3, 4], R[2::3, 4], R[0::3, 5], R[1::3, 5] = -q[:, 2], q[:, 1], q[:, 2], -q[:, 0], -q[:, 1], q[:, 0]
    A = A.tobsr((3, 3)); M = pyamg.smoothed_aggregation_solver(A, B=R[L], strength=("symmetric", {"theta": .0}), max_coarse=400).aspreconditioner(); r = []
    for d, F in ((2, -11.8), (0, 3.0), (1, -3.0)):
        q = np.zeros(m); i = np.flatnonzero(ap) * 3 + d; q[i] = F / len(i); x = np.zeros(m); x[L], ok = sl.cg(A, q[L], rtol=1e-4, maxiter=600, M=M); x = x.reshape(-1, 3); r.append((np.abs(x[ap, d]).max(), ok))
    print(f"{f}: {len(c)} cubos · 1,2 kg: baja {r[0][0]:.2f} mm · 3 N de lado: {r[1][0]:.2f} mm · 3 N al frente: {r[2][0]:.2f} mm · convergió {all(o == 0 for _, o in r)}")
for f in sys.argv[1:]: calcula(f)
