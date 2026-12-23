"""Checks of the Bips without Blender: triangles, faces against their own light direction, and backs that can be seen from outside (rays from all round).   python bip_check.py [shape …]"""
import sys; import bip as B; from bip_lib import *
def look(V, F, m, n=26, k=30):
    """parallel rays from n directions: how many see the back of a face, and of which material"""
    g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); c = (V.max(0) + V.min(0)) / 2; R = np.linalg.norm(V - c, axis=1).max(); bad = {}; hit = 0; w = (np.arange(k) + .5) / k * 2 - 1
    for i in range(n):
        y = 1 - 2 * (i + .5) / n; a = i * 2.39996; r = np.sqrt(1 - y * y); d = A(np.cos(a) * r, y, np.sin(a) * r); u, v, d = frame(d, Y3 if abs(y) < .95 else X3); P = V - c; x2, y2, z2 = P @ u, P @ v, P @ d; Z = np.full((k, k), -9.); I = np.full((k, k), -1)
        for t, f in enumerate(F):
            ax, ay = x2[f] / R, y2[f] / R; X = np.nonzero((w >= ax.min()) & (w <= ax.max()))[0]; Y = np.nonzero((w >= ay.min()) & (w <= ay.max()))[0]
            if not len(X) or not len(Y): continue
            gx, gy = np.meshgrid(w[X], w[Y]); D = (ay[1] - ay[2]) * (ax[0] - ax[2]) + (ax[2] - ax[1]) * (ay[0] - ay[2])
            if abs(D) < 1e-12: continue
            l0 = ((ay[1] - ay[2]) * (gx - ax[2]) + (ax[2] - ax[1]) * (gy - ay[2])) / D; l1 = ((ay[2] - ay[0]) * (gx - ax[2]) + (ax[0] - ax[2]) * (gy - ay[2])) / D; l2 = 1 - l0 - l1; ok = (l0 >= 0) & (l1 >= 0) & (l2 >= 0); z = l0 * z2[f[0]] + l1 * z2[f[1]] + l2 * z2[f[2]]; sub = Z[np.ix_(Y, X)]; si = I[np.ix_(Y, X)]; q = ok & (z > sub); sub[q] = z[q]; si[q] = t; Z[np.ix_(Y, X)] = sub; I[np.ix_(Y, X)] = si
        q = I[I >= 0]; hit += len(q); q = q[g[q] @ d < 0]
        for t in q: bad[m[t]] = bad.get(m[t], 0) + 1
    return hit, bad
def one(P, name):
    n = {k: len(q[0].F) for k, q in P.items() if k[0] != '_'}; bad = {}
    for k, (q) in P.items():
        if k[0] == '_': continue
        M = q[0]; g = unit(np.cross(M.V[M.F[:, 1]] - M.V[M.F[:, 0]], M.V[M.F[:, 2]] - M.V[M.F[:, 0]])); w = (g * M.N[M.F].mean(1)).sum(1) < .2
        if w.any(): bad[k] = {a: int((M.m[w] == a).sum()) for a in set(M.m[w])}
    J = join([q[0] for k, q in P.items() if k[0] != '_']); h, b = look(J.V, J.F, J.m); print(name, 'triangles', sum(n.values()), n, '| turned against their light:', bad or 'none', '| backs seen:', b or 'none', f'of {h}'); return J
if __name__ == '__main__':
    for w in sys.argv[1:] or B.SHAPES:
        for l in B.LOD: one(B.build(w, l), f'{w}{l}')
