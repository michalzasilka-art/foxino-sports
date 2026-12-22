"""The forest on the walls of the ravine: where a spruce can stand on the rocks and in the gaps between them. Only places are made here (Blender G's spruces draw them): [s, d, height of the foot over the line, scale, turn]"""
import numpy as np
from rv_lib import C, stone

# no tree here: [from s, to s, from d, to d] (rivers, waterfall, tunnel with its hill, last gorge, first houses)
FREE = [(359, 380, -99, 99), (437, 464, -99, 99), (497, 575, -18, 18), (555, 640, 6, 99), (588, 640, -99, 6)]
STEP, S0, S1, REACH = 0.25, 306.0, 590.0, 40.0


def heights(chunks):
    """the highest of snow and rock on a grid over (s, d), as height over the line, and where it is rock. chunks: [(s of the middle, blocks)]"""
    ss, dd = np.arange(S0, S1 + STEP, STEP), np.arange(-REACH, REACH + STEP, STEP)
    H = np.empty((len(ss), len(dd)))
    cs, cd = ss[::4], dd[::4]
    G = np.array([[C.ground(float(s), float(d) or 1e-3) - C.y(float(s)) for d in cd] for s in cs])
    for i, s in enumerate(ss):
        a = min(i / 4, len(cs) - 1.001)
        k = int(a)
        H[i] = np.interp(dd, cd, G[k] * (1 - a + k) + G[k + 1] * (a - k))
    rock = np.zeros(H.shape, bool)
    for mid, B in chunks:
        for b in B:
            N, D = np.asarray(b.N, float), np.asarray(b.D, float)
            P = np.array([p for _, Q in stone.solid(b.planes) for p in Q], float)
            i0, i1 = np.searchsorted(ss, [mid + P[:, 2].min(), mid + P[:, 2].max()])
            j0, j1 = np.searchsorted(dd, [-P[:, 0].max(), -P[:, 0].min()])
            if i0 >= i1 or j0 >= j1:
                continue
            Z, X = np.meshgrid(ss[i0:i1] - mid, -dd[j0:j1], indexing="ij")
            up = N[:, 1] > 0.3
            T = np.min([(d - n[0] * X - n[2] * Z) / n[1] for n, d in zip(N[up], D[up])], axis=0)
            ok = np.all([n[0] * X + n[1] * T + n[2] * Z <= d for n, d in zip(N[~up], D[~up]) if n[1] > -0.75], axis=0)
            T = np.where(ok, T, -1e9)
            better = T > H[i0:i1, j0:j1]
            H[i0:i1, j0:j1] = np.where(better, T, H[i0:i1, j0:j1])
            rock[i0:i1, j0:j1] |= better
    return ss, dd, H, rock


def plant(chunks, seed=9):
    ss, dd, H, rock = heights(chunks)
    rs, trees = np.random.RandomState(seed), []

    def around(s, d, r, n=8):
        a = np.arange(n) * 2 * np.pi / n
        i, j = np.rint((s + r * np.cos(a) - S0) / STEP).astype(int), np.rint((d + r * np.sin(a) + REACH) / STEP).astype(int)
        return H[np.clip(i, 0, len(ss) - 1), np.clip(j, 0, len(dd) - 1)]

    def seen(s, d, y, k):
        """does the lens (2 to 5 m over the line, up to 70 m before) see the upper half of the tree over snow and rock?"""
        n = 0
        for back in (12, 22, 36, 55, 75):
            s0 = max(S0, s - back)
            for up in (2.2, 5.0):
                t = np.linspace(0.04, 0.96, 40)
                fall = C.y(s0) - C.y(s)                                                    # (heights are over the line: the line falls)
                h = (up + fall) * (1 - t) + (y + 7.0 * k) * t
                q = s0 + (s - s0) * t
                line = np.array([C.y(float(a)) for a in q]) - C.y(s)
                i, j = np.rint((q - S0) / STEP).astype(int), np.rint((d * t + REACH) / STEP).astype(int)
                n += bool((H[np.clip(i, 0, len(ss) - 1), np.clip(j, 0, len(dd) - 1)] + line < h).all())
        return n
    cand = []
    for i in range(0, len(ss), 3):
        for j in range(0, len(dd), 3):
            s, d = float(ss[i] + rs.uniform(-0.3, 0.3)), float(dd[j] + rs.uniform(-0.3, 0.3))
            e = abs(d) - C.half_all(s)
            if e < 0.8 or any(a < s < b and p < d < q for a, b, p, q in FREE):
                continue
            on = rock[i, j]
            cand.append(((0 if on else 1) + 0.03 * e + 0.25 * rs.uniform(), s, d, on))    # rocks first, near ones first
    cand.sort()
    for _, s, d, on in cand:
        for k in ((rs.uniform(0.62, 0.98), 0.5) if on else (rs.uniform(0.85, 1.35), 0.6)):
            foot = np.append(around(s, d, 0.3 * k), around(s, d, 0))
            y = float(foot.min())
            if foot.max() - y > (0.9 if on else 1.3) * k:
                continue                                                                  # (half of the foot would hang in the air)
            if (around(s, d, 0.95 * k) > y + 2.2 * k).any():
                continue                                                                  # (stands in a rock)
            e = abs(d) - C.half_all(s)
            if any((s - q[0]) ** 2 + (d - q[1]) ** 2 < ((1.5 + 0.05 * max(0.0, e - 8)) * (k + q[3])) ** 2 for q in trees):
                continue
            if C.blocked(s, d, 0.32, y + 9.4 * k, y) or C.blocked(s, d, 1.6 * k, y + 9.4 * k, y + 0.7 * k):
                continue
            if seen(s, d, y, k) < 3:
                break
            trees.append((round(float(s), 1), round(float(d), 1), round(y - 0.05, 2), round(float(k), 2), round(float(rs.uniform(0, 6.28)), 1), int(on)))
            break
    trees.sort()
    print("spruces", len(trees), "on rocks", sum(t[5] for t in trees), flush=True)
    return [t[:5] for t in trees]
