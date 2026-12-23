"""Quick checks without Blender. python -B check.py = the Grumpy Clockwork in his poses: can a lens see the back of a face (a hole)? do two faces lie in one plane (they would flicker)? does a piece touch nothing?"""
import sys
import numpy as np
import grump
from shape import MATS, rot
from worlds import world, quat, join


def holes(tag, items, n=4000, seed=2, gap0=0.06):
    P = np.concatenate([m.P for _, m in items]); nm = np.concatenate([[k] * len(m) for k, m in items]); a, e1, e2 = P[:, 0], P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; N = np.cross(e1, e2); L = np.maximum(np.linalg.norm(N, axis=1), 1e-12); rs = np.random.RandomState(seed); c = P.reshape(-1, 3).mean(0); R = np.linalg.norm(P.reshape(-1, 3) - c, axis=1).max(); hits = bad = 0; W = {}
    for _ in range(n):
        d0 = rs.normal(size=3); d0 /= np.linalg.norm(d0); d0[1] = abs(d0[1]) if d0[1] < -0.35 else d0[1]; o = c + d0 * R * 3; q = P[rs.randint(len(P))].mean(0) + rs.normal(0, 0.05, 3); d = q - o; d /= np.linalg.norm(d)
        h = np.cross(d, e2); det = np.sum(e1 * h, 1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a; u = f * np.sum(s * h, 1); qv = np.cross(s, e1); v = f * (qv @ d); t = f * np.sum(e2 * qv, 1); ix = np.flatnonzero(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6))
        if not len(ix): continue
        hits += 1; ix = ix[np.argsort(t[ix])]; front = (N[ix] @ d) < 0
        if front[0]: continue
        k = np.flatnonzero(front); g = 9 if not len(k) else t[ix[k[0]]] - t[ix[0]]
        if g < gap0: continue
        bad += 1; i = ix[0]; key = (str(nm[i]), ' '.join('%.1f' % x for x in P[i].mean(0)), 'n ' + ' '.join('%.1f' % x for x in N[i] / L[i])); W[key] = W.get(key, 0) + 1
    print('HOLES', tag, len(P), 'triangles, rays', hits, 'backs', bad, *sorted(W.items(), key=lambda q: -q[1])[:8], sep='\n   ' if bad else ' ')


def inside(p, T): v = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); s = [v(T[0], T[1], p), v(T[1], T[2], p), v(T[2], T[0], p)]; return min(s) > 1e-5 or max(s) < -1e-5


def flat(tag, items, tol=0.004):
    """pairs of faces that look the same way, lie in one plane (nearer than tol) and overlap"""
    P = np.concatenate([m.P for _, m in items]); C = np.concatenate([m.C for _, m in items]); nm = np.concatenate([[k] * len(m) for k, m in items]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; lo, hi = P.min(1), P.max(1); W = {}
    for i in range(len(P)):
        j = np.flatnonzero((n[i + 1:] @ n[i] > 0.9995) & (lo[i + 1:] < hi[i] - 1e-4).all(1) | False) + i + 1 if False else np.flatnonzero((n[i + 1:] @ n[i] > 0.9995) & ((lo[i + 1:] <= hi[i] + tol) & (hi[i + 1:] >= lo[i] - tol)).all(1)) + i + 1
        for k in j:
            if np.abs((P[k] - P[i, 0]) @ n[i]).max() > tol: continue
            u = P[i, 1] - P[i, 0]; u = u / np.linalg.norm(u); w = np.cross(n[i], u); f = lambda X: np.stack([X @ u, X @ w], -1); A, B = f(P[i]), f(P[k]); G = lambda T: [T.mean(0), *((T + T.mean(0)) / 2), *((T + T[[1, 2, 0]]) / 2 * 0.98 + T.mean(0) * 0.02)]
            if any(inside(p, B) for p in G(A)) or any(inside(p, A) for p in G(B)): q = (str(nm[i]), str(nm[k]), 'one colour' if np.abs(C[i] - C[k]).max() < 0.01 else 'TWO COLOURS', ' '.join('%.1f' % x for x in P[i].mean(0))); W[q] = W.get(q, 0) + 1
    print('FLAT', tag, 'pairs', sum(W.values()), *sorted(W.items(), key=lambda q: -q[1])[:10], sep='\n   ' if W else ' ')


def cross(A, B):
    E = np.concatenate([A[:, [0, 1]], A[:, [1, 2]], A[:, [2, 0]]]); a, e1, e2 = B[:, 0], B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]
    for o, w in zip(E[:, 0], E[:, 1] - E[:, 0]):
        h = np.cross(w, e2); det = np.sum(e1 * h, 1); ok = np.abs(det) > 1e-12; f = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o - a; u = f * np.sum(s * h, 1); q = np.cross(s, e1); v = f * (q @ w); t = f * np.sum(e2 * q, 1)
        if (ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t >= 0) & (t <= 1)).any(): return True
    return False


def loose(tag, items):
    P = np.concatenate([m.P for _, m in items]); nm = np.concatenate([[k] * len(m) for k, m in items]); _, i = np.unique(np.round(P.reshape(-1, 3), 3), axis=0, return_inverse=True); i = i.reshape(-1, 3); p = np.arange(i.max() + 1)
    def f(x):
        while p[x] != x: p[x] = p[p[x]]; x = p[x]
        return x
    for t in i:
        for q in t[1:]: p[f(q)] = f(t[0])
    c = np.array([f(t[0]) for t in i]); lo, hi = P.min(1), P.max(1); bad = []
    for k in np.unique(c):
        me = c == k; near = ~me & (lo <= P[me].max((0, 1)) + 0.01).all(1) & (hi >= P[me].min((0, 1)) - 0.01).all(1)
        if not near.any() or not (cross(P[me], P[near]) or cross(P[near], P[me])): bad.append((str(nm[me][0]), int(me.sum()), ' '.join('%.2f' % x for x in P[me].mean((0, 1)))))
    print('LOOSE', tag, len(np.unique(c)), 'pieces, touching nothing:', bad)


def pose(N, turns, moves={}):
    """a copy of the tree with some joints turned (axis, degrees) and moved"""
    M = [dict(o) for o in N]
    for o in M:
        if o['name'] in turns: ax, a = turns[o['name']]; o['rot'] = quat(world(M[:0] + [dict(name='q', rot=o.get('rot'))], dict(name='q', rot=o.get('rot')))[0] @ rot(ax, a))
        if o['name'] in moves: o['at'] = (np.array(o['at']) + moves[o['name']]).tolist()
    return M


def shapes(N, q, hide=grump.HIDDEN):
    out = []
    for o in N:
        if o.get('mesh') is None or not o['name'].endswith('_%d' % q) or o['name'].startswith('Wheel') or o['parent'] in hide: continue
        R, t = world(N, o); out.append((o['parent'], o['mesh'].turn(R).move(*t)))
    return out


if __name__ == '__main__':
    N, _ = grump.build(); S = lambda k: 1 if k == 'L' else -1; op, fist, shut = {}, {}, {}
    for k in 'LR':
        op['wing'] = ('z', 60); op['door' + k] = ('y', S(k) * 118); shut['lidT' + k] = ('x', 18); shut['lidB' + k] = ('x', 14); op['lidT' + k] = ('x', -56); op['lidB' + k] = ('x', 58); fist['fingers' + k] = ('x', 70); fist['fingersTip' + k] = ('x', 72); fist['index' + k] = ('x', 80); fist['indexTip' + k] = ('x', 82)
    A, B = pose(N, {**op, 'hour': ('z', -217), 'minute': ('z', -84)}, {'cuckoo': [0, 0.24, 2.0]}), pose(N, {**shut, **fist, 'hour': ('z', -250), 'minute': ('z', -120)})
    for q in range(3):
        for tag, T in (('open', A), ('shut', B)): holes('%d %s' % (q, tag), shapes(T, q), 3000)
        flat('%d' % q, shapes(B, q)); loose('%d' % q, shapes(B, q))
        for i in (1, 2, 3): m = [(o['name'], o['mesh']) for o in N if o['name'] == 'Wheel%d_%d' % (i, q)]; holes(m[0][0], m, 500); flat(m[0][0], m)
    H = [(o['name'], o['mesh']) for o in N if o.get('parent') in grump.HIDDEN]
    for h in H: holes(h[0], [h], 400); flat(h[0], [h])
