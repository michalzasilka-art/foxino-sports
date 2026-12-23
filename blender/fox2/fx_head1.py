"""Foxino's head, step 1 (plain python): the head of his podium figure (sports/art/podium/3d/foxino.glb), turned to look straight ahead (-6 degrees), its ragged neck opening cut to a clean oval and closed down to a neck.
Shape of the face, ears and curl: untouched. python fx_head1.py <podhead.npz> <out.npz>   (podhead.npz: P, I, uv, h, bone = the faces that follow the Head bone)"""
import sys, numpy as np
from fx_lib import normals, unit
Q = np.load(sys.argv[1]); P, I, uv, b = Q['P'], Q['I'], Q['uv'].astype(float), Q['bone']; a = np.radians(-6.); p = P - b; P = np.stack([p[:, 0] * np.cos(a) + p[:, 2] * np.sin(a), p[:, 1], -p[:, 0] * np.sin(a) + p[:, 2] * np.cos(a)], 1)
_, fi, at = np.unique(np.round(P, 5), axis=0, return_index=True, return_inverse=True); at = at.ravel(); V = P[fi]; F = at[I]; UV = uv[I]; k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, UV = F[k], UV[k]
def rim(F):
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); s = set(map(tuple, e.tolist())); o = [q for q in s if (q[1], q[0]) not in s]; nx = {}
    for x, y in o: nx.setdefault(x, []).append(y)
    L = []; seen = set()
    for x in list(nx):
        if x in seen: continue
        l = [x]; seen.add(x)
        while True:
            c = [y for y in nx.get(l[-1], []) if y not in seen]
            if not c: break
            l.append(c[0]); seen.add(c[0])
        L.append(l)
    return sorted(L, key=len, reverse=True)
L = rim(F); print('open edges before', [(len(l), V[l].min(0).round(3).tolist(), V[l].max(0).round(3).tolist()) for l in L[:6]]); l = np.array(L[0]); lo, hi = V[l].min(0), V[l].max(0)
# the oval that takes away the ragged edge: just wide enough
c = np.array([0., 0., (lo[2] + hi[2]) / 2]); ax = max(-lo[0], hi[0]) + .004; az = (hi[2] - lo[2]) / 2 + .004; ex = 2.3
s = max((((abs(V[l][:, 0]) / ax) ** ex + (abs(V[l][:, 2] - c[2]) / az) ** ex) ** (1 / ex)).max(), 1.); ax *= s; az *= s; print('oval', ax.round(4), az.round(4), 'z', c[2].round(4))
g = 1 - ((abs(V[:, 0]) / ax) ** ex + (abs(V[:, 2] - c[2]) / az) ** ex) ** (1 / ex); low = V[:, 1] < hi[1] + .012; g = np.where(low, g, -1.)
near = np.zeros(len(V), bool); near[l] = True          # only what hangs together with the opening (not the floor of the mouth above it)
while True:
    m = near.copy(); q = F[(near[F] & (g[F] > 0)).any(1)]; m[q[g[q] > 0]] = True
    if (m == near).all(): break
    near = m
g = np.where(near, g, np.minimum(g, -1e-3))
nV, nF, nU, cut = list(V), [], [], {}
for f, u in zip(F, UV):
    q = g[f]
    if (q <= 0).all(): nF.append(f); nU.append(u); continue
    if (q > 0).all(): continue
    P2, U2 = [], []
    for i in range(3):
        j = (i + 1) % 3
        if q[i] <= 0: P2.append(int(f[i])); U2.append(u[i])
        if (q[i] <= 0) != (q[j] <= 0):
            t = q[i] / (q[i] - q[j]); key = (min(f[i], f[j]), max(f[i], f[j]))
            if key not in cut: cut[key] = len(nV); nV.append(V[f[i]] + (V[f[j]] - V[f[i]]) * t)
            P2.append(cut[key]); U2.append(u[i] + (u[j] - u[i]) * t)
    for i in range(1, len(P2) - 1): nF.append(np.array([P2[0], P2[i], P2[i + 1]])); nU.append(np.array([U2[0], U2[i], U2[i + 1]]))
V, F, UV = np.array(nV), np.array(nF), np.array(nU)
# short edges on the rim are pulled together
for _ in range(3):
    l = np.array(rim(F)[0]); d = np.linalg.norm(V[l] - V[np.roll(l, -1)], axis=1); m = np.arange(len(V)); used = set()
    for i in np.argsort(d):
        x, y = l[i], l[(i + 1) % len(l)]
        if d[i] < .006 and x not in used and y not in used: m[y] = x; V[x] = (V[x] + V[y]) / 2; used |= {x, y}
    F = m[F]; k = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, UV = F[k], UV[k]
L = rim(F); l = np.array(L[0]); print('open edges after', [(len(q), V[q].min(0).round(3).tolist(), V[q].max(0).round(3).tolist()) for q in L[:4]])
# the rim's height is evened out a little, then rings lead in to the neck and down
R = V[l].copy()
for _ in range(4): R[:, 1] = R[:, 1] * .5 + (np.roll(R[:, 1], 1) + np.roll(R[:, 1], -1)) * .25
V[l] = R; n0 = len(F); V = list(V); F = list(F); kind = [0] * n0; n = 24; prev = list(l)
if ((V[l[0]][0]) * (V[l[len(l) // 4]][2] - c[2]) - (V[l[0]][2] - c[2]) * V[l[len(l) // 4]][0]) > 0: pass
ang = lambda q: np.arctan2(q[0], q[2] - c[2]); nc = np.array([0., 0., -.006])
def ring(rx, rzf, rzb, y, cz, dy=0.): return [np.array([rx * np.sin(t), y + dy * np.cos(t), cz + (rzf if np.cos(t) > 0 else rzb) * np.cos(t)]) for t in 2 * np.pi * np.arange(n) / n]
ym = R[:, 1].mean(); print('rim height', R[:, 1].min().round(4), R[:, 1].max().round(4))
rows = [ring(ax * .74, az * .78, az * .78, ym + .0035, c[2] * .8, .001), ring(.0470, .0450, .0430, ym + .0035, -.004, .001), ring(.0375, .0365, .0340, ym - .0045, -.004), ring(.0335, .0335, .0310, ym - .0170, -.003), ring(.0325, .0325, .0300, -.0500, -.002), ring(.0330, .0330, .0300, -.0760, -.002)]
def zipper(A_, B_, flip):
    """triangles between two rings of different size, by angle"""
    aa = sorted(A_, key=lambda i: ang(V[i]) % (2 * np.pi)); bb = sorted(B_, key=lambda i: ang(V[i]) % (2 * np.pi)); ta = [ang(V[i]) % (2 * np.pi) for i in aa]; tb = [ang(V[i]) % (2 * np.pi) for i in bb]; i = j = 0; out = []
    while i < len(aa) or j < len(bb):
        x = ta[i + 1] if i + 1 < len(aa) else (ta[0] + 2 * np.pi if i < len(aa) else 99); y = tb[j + 1] if j + 1 < len(bb) else (tb[0] + 2 * np.pi if j < len(bb) else 99)
        A0, B0 = aa[i % len(aa)], bb[j % len(bb)]
        if j >= len(bb) or (i < len(aa) and x <= y): out.append((A0, aa[(i + 1) % len(aa)], B0)); i += 1
        else: out.append((A0, bb[(j + 1) % len(bb)], B0)); j += 1
    return [t[::-1] for t in out] if flip else out
for r in rows:
    k = list(range(len(V), len(V) + n)); V += r; t = zipper(prev, k, False); nn = np.cross(V[t[0][1]] - V[t[0][0]], V[t[0][2]] - V[t[0][0]]); F += t; kind += [1] * len(t); prev = k
V, F, kind = np.array(V), np.array(F), np.array(kind); UV = np.concatenate([UV, np.zeros((len(F) - n0, 3, 2))])
# the new faces must run the same way round as the old rim
e = set(map(tuple, np.concatenate([F[:n0][:, [0, 1]], F[:n0][:, [1, 2]], F[:n0][:, [2, 0]]]).tolist())); bad = sum((x, y) in e for t in F[n0:] for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])))
if bad: F[n0:] = F[n0:][:, ::-1]
e2 = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); _, ct = np.unique(e2, axis=0, return_counts=True); print('faces', len(F), 'new', len(F) - n0, 'edges used twice in one direction', (ct > 1).sum(), 'turned', bool(bad)); print('open now', [len(q) for q in rim(F)][:6])
u = np.unique(F); m = np.zeros(len(V), int); m[u] = np.arange(len(u)); np.savez(sys.argv[2], V=V[u], F=m[F], old=UV, kind=kind)
