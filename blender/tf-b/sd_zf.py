# sd_zf.py [near|far] [Name,Name]: faces that lie on each other and look the same way (they would flicker), and parts that touch nothing; without Blender. Run it with Blender's python.exe
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sd_lib as K, sd_diner, sd_food, sd_cook
def tris(n, o=(0, 0, 0)):
    o = np.add(o, n.at); T = [(p.P[p.F] + o, [n.name + ':' + p.mat + str(i)] * len(p.F)) for i, p in enumerate(n.parts) if len(p.F)]
    for k in n.kids: T += tris(k, o)
    return T
def check(n, eps):
    L = tris(n); T = np.vstack([a for a, _ in L]); W = sum((w for _, w in L), []); a, b, c = T[:, 0], T[:, 1], T[:, 2]; N = np.cross(b - a, c - a); l = np.linalg.norm(N, axis=1); N /= np.maximum(l, 1e-12)[:, None]; cen = T.mean(1); key = np.round(T, 4); R = np.linalg.norm(T - cen[:, None], axis=2).max(1); out = {}
    for i in np.nonzero(l > 1e-7)[0]:
        J = np.nonzero((N @ N[i] > 0.999) & (np.abs(((a - cen[i]) * N).sum(1)) < eps * 6) & (np.linalg.norm(cen - cen[i], axis=1) < R + R[i]))[0]; J = J[J != i]
        if not len(J): continue
        J = J[[not any((key[j] == v).all(1).any() for v in key[i]) for j in J]]
        for p in [cen[i]] + [cen[i] * .4 + v * .6 for v in T[i]]:
            for j in J:
                if abs((p - a[j]) @ N[j]) > eps: continue
                s = [np.cross(T[j][(k + 1) % 3] - T[j][k], p - T[j][k]) @ N[j] for k in range(3)]
                if min(s) > -1e-9 and not any((key[j] == v).all(1).any() for v in key[i]): out[tuple(sorted((W[i], W[j])))] = out.get(tuple(sorted((W[i], W[j]))), 0) + 1
    return out
which = sys.argv[1] if len(sys.argv) > 1 else 'near,far'; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
for d, t in enumerate(('near', 'far')):
    if t not in which: continue
    K.L = d
    for m in (sd_diner, sd_food, sd_cook):
        for f in m.PIECES:
            n = f()
            if only and n.name not in only: continue
            size = np.ptp(n.boxed(), axis=0).max(); r = check(n, 0.002 if size > 1.2 else 0.0008)
            if r: print(t, n.name, {' / '.join(k): v for k, v in sorted(r.items(), key=lambda q: -q[1])[:6]}, flush=True)
print('done')
