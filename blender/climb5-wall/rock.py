"""The climbing wall as one solid volume: convex blocks with round edges -> a distance grid -> a light mesh with smooth normals, soft shade in its colours.
Axes here: X to the right of the picture, y up, d out of the wall toward the camera (0 = the plane his holds sit on). In the game: x = -X, z = -d."""
import numpy as np
from vol import Grid, noise, smax, sst, hexl, decimate
import openvdb as vdb


class Block:
    """a slab of rock, its front at depth d between x0..x1, y0..y1. tx, ty: the front leans (metres out per metre right / up). sl, sr, st, sb: how far each side opens toward us
    (metres in per metre deep, 0 = straight back). fac: the front is not one plane but nf big ones that fall back this far to the edges. rl, rr, rt, rb: those edges run aslant. cut: corners taken off, {'tl': 0.4, ..}. e: how round the edges are"""

    def __init__(self, x0, x1, y0, y1, d, tx=0.0, ty=0.0, sl=0.30, sr=0.30, st=0.25, sb=0.25, rl=0.0, rr=0.0, rt=0.0, rb=0.0, cut=None, e=0.11, swell=0.0, back=-3.2, more=(), fac=0.10, nf=3, seed=None):
        cx, cy, self.c = (x0 + x1) / 2, (y0 + y1) / 2, ((x0 + x1) / 2, (y0 + y1) / 2, max((x1 - x0) / 2, 0.3), max((y1 - y0) / 2, 0.3))
        self.e, self.swell, pl = e, swell, []

        def add(n, p):
            n = np.array(n, float)
            n /= np.linalg.norm(n)
            pl.append((n, float(n @ np.array(p, float))))
        add((-tx, -ty, 1), (cx, cy, d))
        self.front = 0
        rs = np.random.RandomState(int(abs(x0 * 131 + y0 * 977 + d * 57) * 10) % 99991 if seed is None else seed)
        hx, hy, a0 = (x1 - x0) / 2, (y1 - y0) / 2, rs.uniform(0, 6.28)
        for i in range(nf if fac > 0 else 0):                                          # each leans its own way from a point a little off the middle
            a = a0 + 6.283 * i / nf + rs.uniform(-0.45, 0.45)
            ux, uy = np.cos(a), np.sin(a)
            far = abs(ux) * hx + abs(uy) * hy
            off = rs.uniform(-0.05, 0.38) * far
            t = fac * rs.uniform(0.75, 1.15) / (far - off)
            add((ux * t + -tx, uy * t - ty, 1), (cx + ux * off, cy + uy * off, d + tx * ux * off + ty * uy * off))
        self.nfr = len(pl)
        add((-1, -rl, sl), (x0, cy, d)), add((1, -rr, sr), (x1, cy, d))
        add((-rt, 1, st), (cx, y1, d)), add((rb, -1, sb), (cx, y0, d))
        for k, s in (cut or {}).items():
            sy, sx = (1 if k[0] == "t" else -1), (1 if k[1] == "r" else -1)
            a, b = s if isinstance(s, tuple) else (s, s)
            add((sx * b, sy * a, 0.35 * (a + b) / 2), ((x1 if sx > 0 else x0) - sx * a, y1 if sy > 0 else y0, d))
        for n, p in more:
            add(n, p)
        self.pl, m = pl, 1.4
        dm = d + abs(tx) * (x1 - x0) / 2 + abs(ty) * (y1 - y0) / 2
        w = lambda s: max(0.0, s) * (d - back)
        self.box = (x0 - w(sl) - abs(rl) * (y1 - y0) / 2 - m, x1 + w(sr) + abs(rr) * (y1 - y0) / 2 + m, y0 - w(sb) - abs(rb) * (x1 - x0) / 2 - m, y1 + w(st) + abs(rt) * (x1 - x0) / 2 + m, back - m, dm + m)

    def __call__(self, X, Y, Z):
        r = None
        for i, (n, o) in enumerate(self.pl):
            q = X * n[0] + Y * n[1] + Z * n[2] - o
            if i == self.front and self.swell:
                q = q + self.swell * np.minimum(((X - self.c[0]) / self.c[2]) ** 2 + ((Y - self.c[1]) / self.c[3]) ** 2, 2.5)
            r = q if r is None else smax(r, q, self.e if i >= self.nfr else 0.035)
        return r


class Stone(Block):
    """a loose block: planes round a middle point, turned and squashed; seeds give the shape"""

    def __init__(self, x, y, d, rx, ry, rz, seed, e=0.16, n=11):
        rs = np.random.RandomState(seed)
        self.e, self.swell, self.front, self.pl, self.nfr = e, 0, -1, [], 0
        g = (1 + 5 ** 0.5) / 2
        for i in range(n):                                                             # even directions on a ball, shaken
            t, z = 2 * np.pi * i / g + rs.uniform(-0.25, 0.25), 1 - (2 * i + 1) / n
            s = (1 - z * z) ** 0.5
            v = np.array((s * np.cos(t), z, s * np.sin(t))) + rs.uniform(-0.18, 0.18, 3)
            v /= np.array((rx, ry, rz))
            L = np.linalg.norm(v)
            self.pl.append((v / L, float((v / L) @ np.array((x, y, d)) + rs.uniform(0.84, 1.05) / L)))
        m = 1.2
        self.box = (x - rx * 1.4 - m, x + rx * 1.4 + m, y - ry * 1.4 - m, y + ry * 1.4 + m, d - rz * 1.4 - m, d + rz * 1.4 + m)


class Wall:
    def __init__(self, lo, hi, vox):
        self.g = Grid(lo, hi, vox)
        self.g.D = np.full(self.g.n, 1.6, np.float32)
        self.ax = [(self.g.lo[i] + np.arange(self.g.n[i]) * self.g.v).astype(np.float32) for i in range(3)]

    def part(self, box):
        i = []
        for k in range(3):
            a, b = np.searchsorted(self.ax[k], box[2 * k]), np.searchsorted(self.ax[k], box[2 * k + 1], "right")
            i.append(slice(int(a), int(max(a, b))))
        i = tuple(i)
        return i, (self.ax[0][i[0]][:, None, None], self.ax[1][i[1]][None, :, None], self.ax[2][i[2]][None, None, :])

    def add(self, *blocks, k=0.05):
        for b in blocks:
            i, q = self.part(b.box)
            if min(s.stop - s.start for s in i) > 0:
                D = self.g.D[i]
                self.g.D[i] = -smax(-D, -b(*q), k) if k else np.minimum(D, b(*q))
        return self

    def cut(self, *blocks, k=0.12):
        for b in blocks:
            i, q = self.part(b.box)
            if min(s.stop - s.start for s in i) > 0:
                self.g.D[i] = smax(self.g.D[i], -b(*q), k)
        return self

    def over(self, f, k=0.1, sign=1):
        """nothing in front of depth f(X, y) (sign 1), or rock at least up to it (sign -1)"""
        X, Y = np.meshgrid(self.ax[0], self.ax[1], indexing="ij")
        L = f(X, Y).astype(np.float32)[:, :, None]
        q = self.ax[2][None, None, :] - L
        self.g.D = smax(self.g.D, q, k) if sign > 0 else -smax(-self.g.D, -q, k)
        return self

    def soften(self, amp=0.03, size=1.3, seed=3):
        X, Y, Z = self.ax[0][:, None, None], self.ax[1][None, :, None], self.ax[2][None, None, :]
        for a in range(0, len(self.ax[0]), 32):
            self.g.D[a:a + 32] += amp * noise(X[a:a + 32] / size, Y / size, Z / size, seed)
        return self

    def cushion(self, t, inset, where, puff=0.10):
        """what lies thick on every step: the rock moved up by t and drawn in by inset, so walls carry nothing. where(X, y, d) > 0: here it grows"""
        g = Grid.__new__(Grid)
        g.lo, g.v, g.n = self.g.lo, self.g.v, self.g.n
        m = int(round(t / g.v))
        D = np.full_like(self.g.D, 1.6)
        D[:, m:] = self.g.D[:, :-m]
        X, Y, Z = self.ax[0][:, None, None], self.ax[1][None, :, None], self.ax[2][None, None, :]
        for a in range(0, len(self.ax[0]), 32):
            x = X[a:a + 32]
            n = noise(x / 0.42, Y / 0.6, Z / 0.42, 9)
            q = smax(D[a:a + 32] + inset, -self.g.D[a:a + 32] - 0.02, 0.05)
            D[a:a + 32] = smax(q - puff - 0.045 * n, -where(x, Y, Z), 0.18)
        g.D = D
        return g.blur(3)


def shade(g, P, N, reach=(0.12, 0.3, 0.7, 1.4)):
    """how open every point is, 0..1: looked up in the distance grid along eleven directions round its normal; up and out count more (the sky is there)"""
    P, N, o, wt = P.astype(np.float32), N.astype(np.float32), 0, 0
    a = np.cross(N, np.where(np.abs(N[:, 1:2]) < 0.9, (0, 1, 0), (1, 0, 0)))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(N, a)
    for i in range(11):
        th, ph = (0.0, 0.0) if i == 0 else ((0.75, i * 1.2566) if i < 6 else (1.2, i * 1.2566 + 0.6))
        v = N * np.cos(th) + (a * np.cos(ph) + b * np.sin(ph)) * np.sin(th)
        w = 0.55 + 0.45 * np.clip(v @ np.array((0.0, 0.75, 0.66)), -1, 1)
        q = np.ones(len(P))
        for r in reach:
            q = np.minimum(q, np.clip(g.at(P + N * 0.03 + v * r) / (0.62 * r), 0, 1))
        o, wt = o + w * q, wt + w
    return o / wt
