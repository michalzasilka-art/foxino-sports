# p3_path.py - Ollie (otter) pass 3, trick_tabletop: the smoothest path through p3_grid.py's grids (dynamic programming:
# every frame picks a grid cell; the cost is the overlap left in it plus the squared change from the frame before, hips
# in 10 mm and knee swing in 10 deg units). The clip is mirror-symmetric in time, so the path runs from the clip's start
# to its middle and is mirrored; the frames before the first gridded one are zero (the ramp in). Writes curves for
# p3_run.py (P3_SPLINE_INIT), which fits its smooth window spline to them and refines it.
#   python p3_path.py <out curves.json> <clip> <n frames> <grid.json> [<grid.json> ...]
import json, sys, math, os
import numpy as np
out, cn, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
G = {}; meta = None
for fn in sys.argv[4:]:
    g = json.load(open(fn)); meta = g
    for f, D in g['frames'].items(): G[int(f)] = np.array(D)
GX, GY, GZ, GL = (np.array(meta[k]) for k in ('GX', 'GY', 'GZ', 'GL'))
fr = sorted(G); mid = (n - 1) // 2
assert fr[-1] == mid, (fr, mid)
X, Y, Z, L = np.meshgrid(GX, GY, GZ, GL, indexing='ij')
LLU = float(os.environ.get('P3_PATH_LLU', '10'))   # the knee swing's unit (deg): smaller = its changes cost more
TW = float(os.environ.get('P3_PATH_TW', '1'))       # the weight of the transition cost
S = np.stack([X.ravel() * 100, Y.ravel() * 100, Z.ravel() * 100, np.degrees(L.ravel()) / LLU], 1)   # 10 mm / LLU deg units
TARGET = 0.0033
LLSET = [float(x) for x in os.environ['P3_PATH_LLSET'].split(',')] if os.environ.get('P3_PATH_LLSET') else None   # knee swings (deg)
LLFROM = int(os.environ.get('P3_PATH_LLFROM', '0'))                                                                 # allowed from this frame on
BAN = np.zeros(X.size, bool)
if LLSET is not None: BAN = ~np.isin(np.round(np.degrees(L.ravel())), LLSET)
def node_cost(D, f=None):
    c = np.maximum(0.0, D.ravel() - TARGET) * 1000 * 20
    return np.where(BAN, 1e9, c) if (f is not None and f >= LLFROM) else c
def trans(a, b):            # squared distance between every pair of states, in steps
    return TW * ((a[:, None, :] - b[None, :, :]) ** 2).sum(-1)
T = trans(S, S)
zero = np.zeros((1, 4))
gap0 = fr[0]                 # frames 0 .. fr[0]-1 are zero: the first gridded frame starts from zero spread over gap0 frames
cost = node_cost(G[fr[0]], fr[0]) + trans(zero, S)[0] / max(gap0, 1)
back = []
for i in range(1, len(fr)):
    f0, f1 = fr[i - 1], fr[i]
    tot = cost[:, None] + T / (f1 - f0)
    b = tot.argmin(0); back.append(b)
    cost = tot[b, np.arange(len(S))] + node_cost(G[f1], f1)
# the middle frame: its mirror neighbour is the frame before it, so no extra term
end = int(cost.argmin()); path = [end]
for b in reversed(back): path.append(int(b[path[-1]]))
path = path[::-1]
cv = {k: np.zeros(n) for k in ('hx', 'hy', 'hz', 'LL')}
for f, s in zip(fr, path):
    i, j, k, l = np.unravel_index(s, X.shape)
    cv['hx'][f], cv['hy'][f], cv['hz'][f], cv['LL'][f] = GX[i], GY[j], GZ[k], GL[l]
# fill gaps between gridded frames linearly, the ramp in from 0, then mirror
for key in cv:
    v = cv[key]; known = [0] + fr; vals = [0.0] + [v[f] for f in fr]
    v[:mid + 1] = np.interp(np.arange(mid + 1), known, vals)
    v[mid + 1:] = v[:n - mid - 1][::-1]
rep = []
for f, s in zip(fr, path):
    rep.append((f, round(float(G[f].ravel()[s]) * 1000, 1), round(cv['hx'][f] * 1000), round(cv['hy'][f] * 1000), round(cv['hz'][f] * 1000), round(math.degrees(cv['LL'][f]))))
print('PATH (frame, depth mm, hx, hy, hz mm, LL deg)', rep)
print('PATH best clear per frame', [(f, round(float(G[f].min()) * 1000, 1)) for f in fr])
json.dump({cn: {k: [float(x) for x in v] for k, v in cv.items()}}, open(out, 'w'))
