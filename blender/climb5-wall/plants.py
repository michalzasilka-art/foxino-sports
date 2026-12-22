"""Small green things for the ledges, light and smooth: tufts, hanging ivy, flowers, a little pine. All in X (right), y (up), d (out of the wall); a mesh = [P, N, C (4: with openness), I]"""
import numpy as np
from vol import hexl

G0, G1, G2 = (hexl(h) for h in ("#1f5648", "#4b9142", "#9cc65a"))
IV0, IV1 = (hexl(h) for h in ("#1b4f49", "#3d8453"))
BARK, PIN0, PIN1 = (hexl(h) for h in ("#6b4a3c", "#17503f", "#3a8a52"))


class Bag:
    def __init__(self):
        self.L, self.k = [], 0

    def add(self, P, N, C, I, o=1.0):
        P, N, C = np.asarray(P, float), np.asarray(N, float), np.asarray(C, float)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        self.L.append((P, N, np.concatenate([C, np.full((len(P), 1), o)], 1), np.asarray(I) + self.k))
        self.k += len(P)

    def out(self):
        return [np.concatenate([a[i] for a in self.L]) for i in range(4)]


def frame(n):
    n = np.asarray(n, float) / np.linalg.norm(n)
    a = np.cross(n, (0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    return n, a, np.cross(n, a)


def tuft(b, p, rs, h=0.30, n=7, lean=(0, 0, 1), o=1.0):
    """broad soft blades that bend outward"""
    p = np.asarray(p, float)
    for i in range(n):
        a = 6.283 * i / n + rs.uniform(-0.4, 0.4)
        s = np.array((np.cos(a), 0, np.sin(a))) + 0.55 * np.asarray(lean, float)
        s[1] = 0
        s /= np.linalg.norm(s) + 1e-9
        H, w, bend = h * rs.uniform(0.7, 1.15), h * rs.uniform(0.15, 0.21), rs.uniform(0.6, 1.25)
        side = np.cross(s, (0, 1, 0))
        q = [p + s * 0.05 * h + s * bend * H * (0.35 * t + 0.65 * t * t) + np.array((0, H * (t - 0.40 * t * t), 0)) for t in (-0.24, 0.34, 0.72, 1.0)]
        W = (w * 0.45, w, w * 0.70, 0)
        P, C = [], []
        for t, c, k in zip((0.15, 0.6, 0.85, 1), q, W):
            col = G0 * (1 - t) + (G1 if t < 0.7 else G2) * t
            P += [c - side * k, c + side * k] if k else [c]
            C += [col, col] if k else [col]
        N = np.repeat((s * 0.35 + np.array((0, 0.75, 0.5)))[None], 7, 0) + np.array([-side, side, -side, side, -side, side, 0 * side]) * 0.35
        b.add(P, N, C, [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (4, 5, 6)], o)


def leaf(b, p, out, down, s, rs, c0=IV0, c1=IV1, o=1.0):
    """a leaf folded along its middle, its point hangs down"""
    n, _, _ = frame(out)
    d = np.asarray(down, float) - n * np.dot(down, n)
    d /= np.linalg.norm(d)
    a = np.cross(n, d)
    q = lambda u, v, w: p + d * u * s + a * v * s + n * w * s
    P = [q(0.0, 0, 0.0), q(-0.02, 0.24, 0.0), q(0.30, 0.44, -0.05), q(1.0, 0, 0.06), q(0.30, -0.44, -0.05), q(-0.02, -0.24, 0.0), q(0.40, 0, 0.13)]
    N = [n - d * 0.4, n + a * 0.4 - d * 0.3, n + a * 0.7, n + d * 0.4, n - a * 0.7, n - a * 0.4 - d * 0.3, n]
    t = rs.uniform(0.1, 1.0)
    c = c0 * (1 - t) + c1 * t
    b.add(P, N, [c * 0.7, c * 0.9, c, c * 1.25, c, c * 0.9, c * 1.12], [(0, 6, 1), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (5, 6, 0)], o)


def ivy(b, p, L, rs, face, size=0.27, o=1.0, free=lambda x, y: True):
    """a strand from a ledge down the rock. face(X, y): how far out the rock stands there"""
    p = np.asarray(p, float)
    x, n, dx, last, S = p[0], max(4, int(L / 0.15)), 0.0, p[2], []
    for i in range(n):
        t = i / (n - 1)
        y = p[1] - L * t
        dx = 0.7 * dx + rs.uniform(-0.05, 0.05)
        x += dx * 0.5
        d = last = max(face(x, y) + 0.035, last - 0.05)                               # it lies on the rock; where the rock falls back it hangs free; free(X, y): may it hang here?
        s = size * (1.1 - 0.5 * t) * rs.uniform(0.85, 1.2)
        if not free(x, y - 0.5 * s):
            break
        S.append((x, y, d + 0.012))
        sd = 1 if i % 2 else -1
        leaf(b, np.array((x + sd * 0.004, y + 0.01, d + 0.012 - 0.01 * s)), (sd * rs.uniform(0.15, 0.6), 0.25, 1), (sd * rs.uniform(0.2, 0.75), -1, 0.05), s, rs, o=o * (0.75 + 0.25 * (1 - t)))
    if len(S) > 1:                                                                                                    # its stem
        S = np.array([p - (0, 0.02, 0.05)] + S)
        P = np.concatenate([S - (0.008, 0, 0), S + (0.008, 0, 0)])
        m = len(S)
        b.add(P, [(0, 0, 1)] * (2 * m), [IV0] * (2 * m), [t for i in range(m - 1) for t in ((i, m + i, m + i + 1), (i, m + i + 1, i + 1))], o)


def flower(b, p, rs, col, s=0.085, h=0.2, o=1.0):
    p = np.asarray(p, float)
    top = p + np.array((rs.uniform(-0.05, 0.05), h, 0.06))
    n, a, c = frame((rs.uniform(-0.35, 0.35), 0.35, 1))
    b.add([p - (0.012, 0.09, 0), p + (0.012, -0.09, 0), top + n * 0.035 * s / 0.085], [(0, 0.3, 1)] * 3, [G0, G0, G1], [(0, 1, 2)], o)
    P, N, C, I = [top + n * 0.035 * s / 0.085], [n], [hexl("#f6b23c")], []
    r0 = rs.uniform(0, 1.2)
    for i in range(5):
        for t, r in ((-0.34, 0.80), (0, 1.12), (0.34, 0.80)):
            q = r0 + 6.283 * i / 5 + t
            v = a * np.cos(q) + c * np.sin(q)
            P.append(top + v * r * s + n * 0.012), N.append(n + v * 0.45), C.append(np.asarray(col) * (1.0 if r > 1 else 0.86))
        k = 1 + 3 * i
        I += [(0, k, k + 1), (0, k + 1, k + 2)]
    b.add(P, N, C, I, o)


def pine(b, p, H, rs, m=9, tiers=4, o=1.0):
    """layered skirts with a soft scalloped edge, darker underneath"""
    p = np.asarray(p, float)
    r = 0.035 * H
    P, N, C, I = [], [], [], []
    for y in (-0.1, 0.35 * H):
        for i in range(6):
            a = 6.283 * i / 6
            v = np.array((np.cos(a), 0, np.sin(a)))
            P.append(p + v * r + (0, y, 0)), N.append(v), C.append(BARK * (0.7 if y < 0 else 0.9))
    I = [(i, (i + 1) % 6, 6 + (i + 1) % 6) for i in range(6)] + [(i, 6 + (i + 1) % 6, 6 + i) for i in range(6)]
    b.add(P, N, C, I, o)
    for t in range(tiers):
        u = t / tiers
        y0, R, h = (0.16 + 0.70 * u) * H, 0.30 * H * (1 - 0.72 * u), 0.36 * H * (1 - 0.35 * u)
        off, ph = np.array((rs.uniform(-0.02, 0.02) * H, 0, rs.uniform(-0.02, 0.02) * H)), rs.uniform(0, 1)
        P, N, C = [p + off + (0, y0 + h, 0)], [(0, 1, 0)], [PIN1 * 1.1]
        for i in range(2 * m):
            a = ph + 6.283 * i / (2 * m)
            v = np.array((np.cos(a), 0, np.sin(a)))
            k = 1.0 if i % 2 else 0.78
            P.append(p + off + v * R * k + (0, y0 - (0.05 * H if i % 2 else 0), 0)), N.append(v + (0, 0.55, 0)), C.append(PIN0 * 0.5 + PIN1 * (0.75 if i % 2 else 0.35))
        c = len(P)
        P.append(p + off + (0, y0 + 0.10 * h, 0)), N.append((0, -1, 0)), C.append(PIN0 * 0.5)
        I = [(0, 1 + (i + 1) % (2 * m), 1 + i) for i in range(2 * m)] + [(c, 1 + i, 1 + (i + 1) % (2 * m)) for i in range(2 * m)]
        b.add(P, N, C, I, o)
