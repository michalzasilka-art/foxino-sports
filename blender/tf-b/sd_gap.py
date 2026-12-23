# python -B sd_gap.py [Names]: does a part of a piece hang free? For every part the true distance (points of the one to the triangles of the other, both ways) to its nearest neighbour; prints those over 1 % of the piece
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sd_lib as K, sd_diner as D, sd_food as F, sd_cook as C
def walk(n, o=np.zeros(3)):
    o = o + np.asarray(n.at, float); yield n, o
    for k in n.kids: yield from walk(k, o)
def near(p, T):
    """smallest distance of the points p to the triangles T (n, 3, 3)"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b - a, c - a); l = np.linalg.norm(n, axis=1); ok = l > 1e-12; a, b, c, n = a[ok], b[ok], c[ok], n[ok] / l[ok][:, None]; best = 9e9
    for i in range(0, len(p), 200):
        q = p[i:i + 200, None]; d = ((q - a) * n).sum(2); s = np.stack([(np.cross(v - u, q - u) * n).sum(2) for u, v in ((a, b), (b, c), (c, a))]).min(0); inn = np.where(s >= -1e-9, np.abs(d), 9e9); best = min(best, inn.min())
        for u, v in ((a, b), (b, c), (c, a)): e = v - u; t = np.clip(((q - u) * e).sum(2) / np.maximum((e * e).sum(1), 1e-12), 0, 1); best = min(best, np.linalg.norm(q - u - e * t[..., None], axis=2).min())
    return best
if __name__ == '__main__':
    want = sys.argv[1].split(',') if len(sys.argv) > 1 else None; bad = 0
    for f in D.PIECES + F.PIECES + C.PIECES:
        for lv in (0, 1):
            K.L = lv; r = f()
            if want and r.name not in want: continue
            G = [(n.name, i, p.mat, (np.asarray(p.P, float) + o)[np.asarray(p.F)]) for n, o in walk(r) for i, p in enumerate(n.parts) if len(p.F)]
            if len(G) < 2: continue
            A = np.concatenate([g[3].reshape(-1, 3) for g in G]); size = np.ptp(A, 0).max(); lim = max(0.01, size * 0.01)
            for a, ga in enumerate(G):
                pa = ga[3].reshape(-1, 3); lo, hi = pa.min(0), pa.max(0); best = 9e9
                for b, gb in enumerate(G):
                    if a == b or best < lim: continue
                    pb = gb[3].reshape(-1, 3)
                    if (pb.min(0) - best > hi).any() or (pb.max(0) + best < lo).any(): continue
                    best = min(best, near(np.unique(pa.round(5), axis=0), gb[3]), near(np.unique(pb.round(5), axis=0), ga[3]))
                if best > lim: bad += 1; print('far' if lv else 'near', r.name, ga[0], ga[1], ga[2], 'hangs', round(best, 3), 'm free, piece', round(size, 1), 'm')
    print('FREE PARTS', bad)
