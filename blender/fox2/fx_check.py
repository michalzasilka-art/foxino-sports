"""does anything come through the cloth? python fx_check.py <folder> [tennis|ball|tennis-low|ball-low]: every hidden point keeps its partner on the cloth over it; in every move it has to stay behind it (in 1/1000 of his height). Also: the lowest point under the ground."""
import sys, numpy as np, fx_rig as R
from fx_see import MOVES
D = sys.argv[1]; Q = dict(np.load(D + '/' + 'parts-' + (sys.argv[2] if len(sys.argv) > 2 else 'tennis') + '.npz')); V, N, T, p, J, Wt = Q['V'], Q['N'], Q['T'], Q['p'], Q['J'], Q['W']; nh = int(Q['nh'])
def tri_near(P, tr):
    """nearest point on triangles for each P: (triangle, bary, distance vector)"""
    a, b, c = V[tr[:, 0]], V[tr[:, 1]], V[tr[:, 2]]; ab, ac = b - a, c - a; o = []
    for q in P:
        ap = q - a; d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1); d00 = (ab * ab).sum(1); d01 = (ab * ac).sum(1); d11 = (ac * ac).sum(1); den = np.maximum(d00 * d11 - d01 * d01, 1e-15); v = (d11 * d1 - d01 * d2) / den; w = (d00 * d2 - d01 * d1) / den; v = np.clip(v, 0, 1); w = np.clip(w, 0, 1); s = np.maximum(v + w, 1); v /= s; w /= s; r = a + ab * v[:, None] + ac * w[:, None] - q; k = np.argmin((r ** 2).sum(1)); o.append((k, 1 - v[k] - w[k], v[k], w[k], *r[k]))
    o = np.array(o); return o[:, 0].astype(int), o[:, 1:4], o[:, 4:]
def pair(name, inner, outer, reach):
    iv = np.unique(T[inner]); tr = T[outer]; tr = tr[(np.linalg.norm(V[tr].mean(1)[:, None] - V[iv].mean(0), axis=2) < 9).any(1)]; k, b, r = tri_near(V[iv], tr); nn = (N[tr[k]] * b[..., None]).sum(1); d = (r * nn).sum(1); flat = np.linalg.norm(r - nn * d[:, None], axis=1); m = (d > .0004) & (flat < .0015) & (d < reach); return name, iv[m], tr[k[m]], b[m], -d[m]
part = lambda *a: np.isin(p, a); i = np.arange(len(T)); cen = V[T].mean(1); fur = part('fur'); right = cen[:, 0] < 0; arm = fur & (cen[:, 1] > .33) & (abs(cen[:, 0]) > .09); leg = fur & (cen[:, 1] < .36) & (abs(cen[:, 0]) < .115); L = []
for s, n in ((0, 'left'), (1, 'right')): h = right == s; L += [pair(n + ' arm in sleeve', arm & h, part('shirt', 'trim') & h & (cen[:, 1] < .60), .03), pair(n + ' leg in shorts', leg & h, part('shorts', 'stripe') & h & (cen[:, 1] < .40) & (cen[:, 1] > .24), .03), pair(n + ' leg in sock', leg & h, part('socks') & h, .02), pair(n + ' sock in shoe', part('socks') & h, part('boots', 'tongue', 'accent') & h, .02)]
L += [pair('shorts under shirt', part('shorts', 'stripe') & (cen[:, 1] > .355), part('shirt', 'trim') & (cen[:, 1] > .355) & (cen[:, 1] < .45), .03), pair('neck in shirt', (p == 'head') & (cen[:, 1] < .665), part('shirt', 'trim') & (cen[:, 1] > .55), .03)]
part_of = np.empty(len(V), object); part_of[T.ravel()] = np.repeat(p, 3); worst = {}; low = []
for w in MOVES:
    mv = R.Moves(R.REPO + '/' + MOVES[w])
    for n, m in mv.m.items():
        for t in np.linspace(0, m['T'], 13):
            v, nn = R.skin(V, N, J, Wt, mv.at(n, t)); kk = int(v[:, 1].argmin()); low.append((round(float(v[kk, 1]) * 1000, 1), w + ' ' + n, round(float(t), 2), part_of[kk], V[kk].round(3).tolist()))
            for a, iv, tr, b, d0 in L:
                if not len(iv): continue
                q = (v[tr] * b[..., None]).sum(1); u = (nn[tr] * b[..., None]).sum(1); u /= np.linalg.norm(u, axis=1, keepdims=True); d = ((v[iv] - q) * u).sum(1); f = np.linalg.norm(v[iv] - q - u * d[:, None], axis=1); d = np.where(f < .02, d, -1); k = np.argmax(d); o = worst.setdefault(a, dict(n=len(iv), mx=-1, cnt=0, frames=0, per={})); c = int((d > .0008).sum()); o['cnt'] += c; o['frames'] += c > 0
                if c: o['per'][w + ' ' + n] = max(o['per'].get(w + ' ' + n, 0), round(float(d[k]) * 1000, 1))
                if d[k] > o['mx']: o['mx'] = d[k]; o['at'] = (w, n, round(float(t), 2), V[iv[k]].round(3).tolist())
for a, o in worst.items(): print(f"{a:20s} points {o['n']:4d}  worst {o['mx'] * 1000:6.1f}  frames with skin through {o['frames']:3d}/585  {o.get('at')}  {sorted(o['per'].items(), key=lambda q: -q[1])[:5]}")
by = {}
for q in low: by.setdefault(q[1], []).append(q)
print('lowest point of every move (1/1000):'); print('\n'.join(f'{k:22s} lowest {min(v)[0]:6.1f} at {min(v)[2]:4.2f} {min(v)[3]:7s} {min(v)[4]}   highest of the low {max(v)[0]:6.1f}' for k, v in sorted(by.items(), key=lambda q: min(q[1])[0])))
