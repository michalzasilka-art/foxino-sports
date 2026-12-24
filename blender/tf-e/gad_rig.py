import json, numpy as np
R = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'hands', 'rig.json'))); U = lambda v: np.asarray(v, float) / np.linalg.norm(v); rng = np.random.default_rng(3)
def qmat(q): x, y, z, w = U(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def axang(a, t): a = U(a); s = np.sin(t / 2); return np.array([a[0] * s, a[1] * s, a[2] * s, np.cos(t / 2)])
def qmul(a, b): ax, ay, az, aw = a; bx, by, bz, bw = b; return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])
def mq(m):
    t = np.trace(m); w = np.sqrt(max(0, 1 + t)) / 2
    if w > 1e-3: return np.array([m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], 4 * w * w]) / (4 * w)
    i = int(np.argmax(np.diag(m))); j, k = (i + 1) % 3, (i + 2) % 3; s = np.sqrt(1 + m[i, i] - m[j, j] - m[k, k]) * 2; q = np.zeros(4); q[i] = s / 4; q[j] = (m[j, i] + m[i, j]) / s; q[k] = (m[k, i] + m[i, k]) / s; q[3] = (m[k, j] - m[j, k]) / s; return q
class Hand:
    def __init__(s, w):
        s.w = w; o = R[w]; s.o = o; s.hand = 'mixamorigRightHand' if w == 'a' else 'HandR'; s.sc = o['scale']; s.B = {n: np.linalg.inv(np.array(j['inv']).reshape(4, 4).T) for n, j in o['joints'].items() if 'inv' in j}; s.I = {n: np.linalg.inv(m) for n, m in s.B.items()}
        s.par = {n: j['parent'] for n, j in o['joints'].items()}; s.key = {n: j['key'] for n, j in o['joints'].items()}; s.name = {v: k for k, v in s.key.items()}
        s.loc = {n: s.I[s.par[n]] @ m for n, m in s.B.items() if s.par[n] in s.B}; s.rest = {n: mq(m[:3, :3] / np.linalg.norm(m[:3, 0])) for n, m in s.loc.items()}
        s.order = [n for n in s.B if n in s.loc and n != s.hand and 'Wrist' not in n]; s.order.sort(key=s.depth)
        s.fd, s.ac = (np.array([0, 1., 0]), np.array([1., 0, 0])) if w == 'a' else (np.array([0, -1., 0]), np.array([-1., 0, 0])); s.sd = np.cross(s.ac, s.fd); s.F = np.stack([s.sd, s.ac, s.fd], 1)
        # skin samples: corners with weights, then points on the triangles
        V, J, W, T = [], [], [], []; names = list(s.B); s.names = names; ix = {n: i for i, n in enumerate(names)}; s.tri = []
        for k in o['skins']:
            off = len(V); V += k['V']; 
            for a, b in zip(k['J'], k['W']):
                m = np.zeros(len(names))
                for n, x in zip(a, b): m[ix[n] if n in ix else ix[s.hand]] += x
                W.append(m)
            T += (np.array(k['T']) + off).tolist()
        s.V = np.c_[np.array(V), np.ones(len(V))]; s.Wt = np.array(W); s.T = np.array(T); a, b, c = [s.V[s.T[:, i], :3] for i in range(3)]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); i = rng.choice(len(s.T), 16000, p=ar / ar.sum()); u, v = rng.random((2, len(i))); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]; s.si = s.T[i]; s.sb = np.stack([1 - u - v, u, v], 1); s.own = np.array([s.key[names[k]] for k in (s.Wt[s.si] * s.sb[:, :, None]).sum(1).argmax(1)])
        s.axes = {k: (np.array(v[:3]), v[3]) for k, v in (o.get('fingers') or {}).items()} if w == 'a' else {k: (np.array([1., 0, 0]) * -1, 95) for k in ('FingersR', 'TipsR')}
    def depth(s, n): d = 0; 
    def depth(s, n):
        d = 0
        while n in s.par and n != s.hand: n = s.par[n]; d += 1
        return d
    def pose(s, ang):   # ang: key -> quaternion laid on the rest turn; -> skin corners in the hand joint's frame (metres)
        M = {s.hand: np.diag([s.sc, s.sc, s.sc, 1.])}
        for n in s.names:
            if 'Wrist' in n or 'Fore' in n: M[n] = M[s.hand] @ s.I[s.hand] @ s.B[n]
        for n in s.order:
            L = s.loc[n].copy(); q = ang.get(s.key[n])
            if q is not None: L[:3, :3] = L[:3, :3] @ qmat(q)
            M[n] = M[s.par[n]] @ L
        K = np.stack([M[n] @ s.I[n] for n in s.names]); s.M = M; return np.einsum('vj,jab,vb->va', s.Wt, K, s.V)[:, :3]
    def samples(s, P): return (P[s.si] * s.sb[:, :, None]).sum(1)
if __name__ == '__main__':
    for w in 'ab':
        h = Hand(w); P = h.samples(h.pose({})) @ h.F; print(w, h.sc, 'samples ahead', P[:, 2].min().round(3), P[:, 2].max().round(3), 'joints', {h.key[n]: np.round(h.M[n][:3, 3] @ h.F, 3).tolist() for n in h.order}, 'rest dirs')
        for k in ('ThumbR', 'FingersR', 'TipsR') if w == 'b' else ('RightHandThumb1', 'RightHandIndex1'): n = h.name[k]; print('  ', k, 'axes in hand', np.round((h.M[n][:3, :3] / np.linalg.norm(h.M[n][:3, 0])).T @ h.F, 2).tolist())
