"""Frozen water for a wall: falls made of round pillars side by side, in tiers, with a wavy hem; and icicles. Same axes as rock.py (X right, y up, d out)"""
import numpy as np
from vol import noise, smax, sst, hexl


class Falls:
    """a frozen fall between x0..x1 and y0..y1, its ridges at depth d. w: how wide a pillar is, amp: how deep the grooves between them, swell: how much further out it stands at its hem than at its top, tip: how round and pointed each pillar ends (for falls that hang free)"""

    def __init__(self, x0, x1, y0, y1, d, w=0.5, amp=0.14, swell=0.08, hem=0.35, thick=0.6, seed=1, e=0.10, side=0.5, tip=0.0):
        rs = np.random.RandomState(seed)
        self.a = (x0, x1, y0, y1, d, amp, swell, thick, e, side)
        self.tip = tip
        c, self.c = x0 - w, []
        while c < x1 + w:
            r = w * rs.uniform(0.62, 1.25)
            self.c.append((c + r / 2, r * 0.62, rs.uniform(-1, 1), rs.uniform(0, hem), rs.uniform(0, 99)))   # middle, half width, how far out, how low its hem, its own wander
            c += r
        m = 1.4
        self.box = (x0 - m - 0.5, x1 + m + 0.5, y0 - hem - m, y1 + m, d - thick - m, d + m)

    def __call__(self, X, Y, Z):
        x0, x1, y0, y1, d, amp, swell, thick, e, side = self.a
        x, y = X[:, :, 0], Y[:, :, 0]
        f, h = None, None
        for c, r, o, k, q in self.c:
            u = (x - c - 0.10 * noise(y / 1.7, 0 * y + q, 0 * y, 3) - 0.03 * noise(y / 0.6, 0 * y + q, 0 * y, 4)) / r
            g = amp * (np.sqrt(np.clip(1.15 - u * u, 0.0, 2)) - 1.07 - 0.9 * np.clip(np.abs(u) - 1.0, 0, 3)) + 0.025 * o + 0.012 * noise(0 * y + q, y / 0.45, 0 * y, 5)
            f = g if f is None else smax(f, g, 0.035)
            v = y0 - k + (0.5 * np.clip(np.abs(u) - 0.55, 0, 1.5) + self.tip * np.clip(np.abs(u), 0, 1.6) ** 2) * r
            h = v if h is None else np.minimum(h, v)
        f = d + f + swell * (np.clip((y1 - y) / (y1 - y0), 0, 1) - 1)
        q = (Z - f[:, :, None]) * 0.80
        q = smax(q, (h - y)[:, :, None] + 0.0 * Z, e)                                                       # the hem hangs down in points
        q = smax(q, (y - y1)[:, :, None] + 0.25 * (Z - d), e)
        q = smax(q, np.maximum(x0 - x, x - x1)[:, :, None] + side * (Z - d), e)
        return smax(q, d - thick - Z + 0 * q, 0.05)


def icicle(b, p, L, r, rs, c0, c1, n=5, o=1.0, lean=0.0):
    """hangs from p, thick at its root, with a soft wave in it; L < 0: it stands up from p"""
    p = np.asarray(p, float)
    P, N, C = [], [], []
    w = rs.uniform(0, 1.2)
    T = (-0.10, 0.16, 0.55)
    for t, k in zip(T, (1.25, 0.86 * rs.uniform(0.9, 1.1), 0.52 * rs.uniform(0.85, 1.2))):
        for i in range(n):
            a = w + 6.283 * i / n
            v = np.array((np.cos(a), 0, np.sin(a)))
            P.append(p + v * r * k + (lean * t * L, -t * L, 0)), N.append(v + (0, 0.15, 0)), C.append(c0 * (1 - t) + c1 * t)
    P.append(p + (lean * L, -L, 0)), N.append((0, -0.3, 0.6)), C.append(c1)
    I = [f for j in range(2) for i in range(n) for f in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    if L < 0:
        I, N = [f[::-1] for f in I], [np.array(v) * (1, -1, 1) for v in N]
    b.add(P, N, C, I, o)
