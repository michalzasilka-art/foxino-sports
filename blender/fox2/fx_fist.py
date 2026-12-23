"""finds the place of the racket in the new right hand and the bend of its fingers round the handle -> grip.json {grip: [x,y,z, qx,qy,qz,qw] in RightHand, fist: {bone: turn on top of its rest pose}}. python fx_fist.py <folder>"""
import sys, json, numpy as np, fx_rig as R
from fx_see import MOVES
D = sys.argv[1]; Q = np.load(D + '/parts-tennis.npz'); V, N, T, p, J, Wt = [Q[k] for k in ('V', 'N', 'T', 'p', 'J', 'W')]; mv = R.Moves(R.REPO + '/' + MOVES['tennis']); g = np.array(mv.H['grip'], float); fur = np.unique(T[p == 'fur']); dom = np.array(R.NAMES)[J[np.arange(len(V)), Wt.argmax(1)]].astype(str); H = fur[np.char.startswith(dom[fur], 'RightHand')]; dh = dom[H]
B = R.W0['RightHand']; K = R.A(-.2385, .3585, -.006); Hd = R.W0['RightHand'][:3, 3] - R.C; d3 = R.unit(K - Hd); n3 = R.unit(np.cross(d3, [0, 0, 1.])); u = R.unit(B[:3, :3] @ R.quatm(g[3:]) @ [0, 1, 0]); G0 = (B @ np.append(g[:3], 1))[:3] - R.C; n3 = n3 * np.sign(n3 @ [-.8, .5, 0]); print('back of the hand', n3.round(2), 'handle', u.round(2), 'handle under the middle of the hand', ((G0 - K) @ n3 * 1000).round(1))
FN = ['Index', 'Middle', 'Ring', 'Pinky']; ax = {k: R.unit(np.array(v[:3])) for k, v in mv.H['fingers'].items()}
def rot(a, t): t = t / 2; return np.append(a * np.sin(t), np.cos(t))
def qmul(a, b): x, y, z, w = a; X, Y, Z, W = b; return np.array([w * X + x * W + y * Z - z * Y, w * Y - x * Z + y * W + z * X, w * Z + x * Y - y * X + z * W, w * W - x * X - y * Y - z * Z])
# the thumb: bend (axis of the file) and closing across the palm (a turn about the handle's own direction, in the bone's axes)
cross = R.unit(np.linalg.inv(R.W0['RightHandThumb1'][:3, :3]) @ d3); near = {}
def fist(x):
    a = np.radians(x[2:]); q = {}
    for i, f in enumerate(FN):
        k = min(i, 2); 
        for j in (1, 2, 3): n = f'RightHand{f}{j}'; q[n] = rot(ax[n], a[3 * k + j - 1])
    q['RightHandThumb1'] = qmul(rot(cross, a[9]), rot(ax['RightHandThumb1'], a[10])); q['RightHandThumb2'] = rot(ax['RightHandThumb2'], a[11]); q['RightHandThumb3'] = rot(ax['RightHandThumb3'], a[12]); return q
seg = {s: np.isin(dh, [f'RightHand{f}{j}' for f in ([s[:-1]] if s[:-1] != 'Pinky' else ['Pinky', 'Ring'])]) for s in [f + j for f in ('Index', 'Middle', 'Pinky', 'Thumb') for j in '123'] for j in [s[-1]]}; seg['palm'] = dh == 'RightHand'
def dist(x):
    q = fist(x); L = {}
    for k, r in q.items(): M = np.eye(4); M[:3, :3] = R.quatm(r); L[k] = R.LOC[k] @ M
    v, _ = R.skin(V[H], N[H], J[H], Wt[H], R.pose(L)); o = G0 + n3 * x[0] / 1000 + d3 * x[1] / 1000; s = (v - o) @ u; d = np.linalg.norm(v - o - s[:, None] * u, axis=1) * 1000; return d, v, (v - o) @ -n3 * 1000
START = np.array([-9, 12, 55, 60, 45, 55, 60, 45, 50, 60, 45, 0, 20, 20, 20.]); LO = np.array([-16, -8, 15, 20, 10, 15, 20, 10, 15, 20, 10, -70, -20, 0, 0.]); HI = np.array([0, 34, 85, 95, 75, 85, 95, 75, 85, 95, 75, 70, 60, 60, 60.])
def cost(x):
    d, v, h = dist(x); c = 0.
    for f in ('Index', 'Middle', 'Pinky', 'Thumb'): c += max(0, (15 if f != 'Thumb' else 11) - h[seg[f + '3']].mean()) ** 2 * .35          # the tips come round to the far side
    for s, m in seg.items():
        if not m.any(): continue
        w = d[m].min(); lo, hi = (9.5, 16.5) if s == 'palm' else (12.5, 18.) if s[-1] == '1' else (13.5, 17.5) if s[-1] == '2' else (15.6, 17.); e = min(w - lo, 0) * 2 + max(w - hi, 0) * (.15 if s[-1] == '1' else 1); c += e * e
    return c + (((x - START) / (HI - LO)) ** 2).sum() * 6 + (np.maximum(LO - x, 0) ** 2 + np.maximum(x - HI, 0) ** 2).sum()
rng = np.random.default_rng(5)
def search(x, n):
    c = cost(x); step = (HI - LO) * .12
    for it in range(n):
        y = x + rng.normal(size=15) * step * (rng.random(15) < .35); k = cost(y)
        if k < c: c, x = k, y; step = np.minimum(step * 1.25, (HI - LO) * .2)
        else: step = step * .997 + (HI - LO) * 2e-6
    return c, x
L = []
for d0 in (-4, 4, 12, 20):
    for a0 in (30, 45, 60):
        for th in (-45, 40): q = START.copy(); q[1] = d0; q[2:11] = [a0, 50, 40] * 3; q[11] = th; L.append(search(q, 700))
L.sort(key=lambda q: q[0]); print([round(q[0]) for q in L][:12]); L = [search(q[1], 3000) for q in L[:3]]; L.sort(key=lambda q: q[0]); c, x = search(L[0][1], 3000)
d, v, h = dist(x); print({f: round(float(h[seg[f + '3']].mean()), 1) for f in ('Index', 'Middle', 'Pinky', 'Thumb')}); print('cost', round(c, 2), 'x', x.round(1).tolist()); print({s: round(float(d[m].min()), 1) for s, m in seg.items() if m.any()})
M = np.linalg.inv(B); o = G0 + n3 * x[0] / 1000 + d3 * x[1] / 1000 + R.C; gp = (M @ np.append(o, 1))[:3]; json.dump(dict(grip=[round(float(a), 5) for a in [*gp, *g[3:]]], fist={k: [round(float(a), 4) for a in q] for k, q in fist(x).items()}), open(D + '/grip.json', 'w'))
