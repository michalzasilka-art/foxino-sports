"""The rules every world's wall keeps, so that climbers, holds, answers and the question slab of the game fit on it.
X = right on the screen, y = up from the bottom of this world (0 .. 17.5), d = out of the wall, 0 = the plane the holds sit on. (Game: x = -X, z = -d, y + 17.5 for every world under it.)"""
import numpy as np
from vol import sst
ROW, H, ME, LANES = 17.5 / 48, 17.5, 1.7, (1.7, -1.7, 4.65, -4.65)                                    # hands take a hold every 2nd row; his route, his neighbour's, far right, far left
STOPS = {1: (12, 24, 36), 2: (12, 24, 36), 3: (8, 34, 40), 4: (12, 24, 36)}                          # the rows where his questions wait (counted from the bottom of the world)
SPARE = {1: (), 2: (4, 18, 34), 3: (4,), 4: (4, 20)}                                                 # after a fall a question may come at these instead


class Rules:
    """ledges: [(bottom, top)] steps ON the routes, up to 17 cm deep; hollows: [(y0, y1)] on HIS route, nothing to hold there: he leaps over it"""

    def __init__(self, world, ledges=(), hollows=(), roof=16.95):
        self.pill = [(s + 2) * ROW for s in STOPS[world]]                                            # the three answers hang at this height, 1 m apart, the slab over them (up to +1.65 m)
        self.spare = [(s + 2) * ROW for s in SPARE[world]]
        self.ledges, self.hollows, self.roof = list(ledges), list(hollows), roof

    def ledge(self, y):
        r = sst(self.roof - 0.1, self.roof + 0.1, y)
        for a, b in self.ledges:
            r = np.maximum(r, sst(a - 0.18, a + 0.02, y) * (1 - sst(b, b + 0.1, y)))
        return r

    def hollow(self, y):
        r = 0 * y
        for a, b in self.hollows:
            r = np.maximum(r, sst(a - 0.10, a + 0.04, y) * (1 - sst(b, b + 0.12, y)))
        return r

    def front(self, X, Y):
        """how far the rock may stand out: 3 cm on a route (a ledge 18), then 2.6 m more for every metre away from it; a wide calm field round every question"""
        L = np.full(X.shape, 9.0)
        for q in LANES:
            me = q == ME
            w = np.full(X.shape, 0.74 if me else 0.66)
            for p in self.pill:
                t = p + (1.72 if me else 0.40)
                w = np.maximum(w, sst(p - 0.55, p - 0.35, Y) * (1 - sst(t, t + 0.2, Y)) * (1.50 if me else 0.92))
            L = np.minimum(L, 0.035 + 2.6 * np.maximum(np.abs(X - q) - w, 0))
        for p in self.spare:
            in_y = sst(p - 0.55, p - 0.35, Y) * (1 - sst(p + 1.72, p + 1.92, Y))
            L = np.minimum(L, np.where(in_y > 0.01, 0.20 + 2.6 * np.maximum(np.abs(X - ME) - 1.45, 0) + 3 * (1 - in_y), 9.0))
        return L + 0.15 * self.ledge(Y)

    def deep(self, X, Y):
        """how deep it may fall back: 15 cm on a route, 1.5 m more in a hollow"""
        L = np.full(X.shape, -9.0)
        for q in LANES:
            L = np.maximum(L, -0.15 - 3.5 * np.maximum(np.abs(X - q) - 0.70, 0) - (1.5 * self.hollow(Y) if q == ME else 1.5 * self.hollow(Y)))
        return L

    def apply(self, W, k=0.06):
        W.over(self.front, k, 1).over(self.deep, k, -1)

    def free(self, x, y):
        """may a plant (or an icicle, a rag of snow ..) hang here in front of the rock? The slab grows to 1.9 m each side and is seen from the left"""
        return not any(ME - 1.75 < x < ME + 2.05 and p - 0.45 < y < p + 1.95 for p in self.pill + self.spare)

    def no_cushion(self, x, y, d):
        """> 0 where a cushion may lie: not on a route, not in front of a question"""
        r = 9.0
        for q in LANES:
            r = np.minimum(r, np.abs(x - q))
        f = np.where(r > 0.80, 0.4, 0.5 * (r - 0.72) + 0.0 * d)
        for p in self.pill + self.spare:
            f = np.minimum(f, np.maximum(np.maximum(np.abs(x - ME) - 1.55, np.abs(y - p - 0.62) - 1.12), 0.05 - d))
        return f

    def check(self, W):
        for q in LANES:
            X, Y = np.meshgrid(np.arange(q - 0.6, q + 0.61, 0.1), np.arange(0.3, 17.3, 0.1), indexing="ij")
            top = np.full(X.shape, -3.0)
            for d in np.arange(0.6, -2.4, -0.02):
                v = W.g.at(np.stack([X.ravel(), Y.ravel(), np.full(X.size, d)], 1)).reshape(X.shape)
                top = np.where((top < -2.9) & (v < 0), d, top)
            ok = (self.hollow(Y) < 0.02) & (self.ledge(Y) < 0.02)
            print("route %5.2f: rock from %.2f to %.2f m; without hollows and ledges %.2f to %.2f (allowed -0.17 to 0.07)" % (q, top.min(), top.max(), top[ok].min(), top[ok].max()), flush=True)
