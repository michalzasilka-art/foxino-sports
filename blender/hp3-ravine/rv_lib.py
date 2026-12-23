"""Tools for part 2 of HALFPIPE EXTREME, THE RAVINE (Blender D). The rock, the snow, the colours and the GLB writer are Blender F's (../hp3-mountain: vol, mt_lib, stone), so that both parts are one mountain.
Everything is built in "straight space": x = metres to his LEFT of the middle line, h = metres over the line, z = metres along the course from the origin of the piece. Straight.bend() lays it on the course: it falls and turns with it."""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.environ.get("HP3_ROCK") or os.path.join(HERE, "..", "hp3-mountain"))
sys.path.insert(0, os.environ.get("HP3_COURSE") or os.path.join(HERE, "..", "hp3"))
import numpy as np  # noqa: E402
from vol import noise, sst, hexl  # noqa: E402
import mt_lib as M  # noqa: E402
import stone  # noqa: E402
from stone import wedge, spire, Block  # noqa: E402
from mt_lib import Place, write_glb, lerp  # noqa: E402
from hp3_course import Course  # noqa: E402
CP = os.path.join(os.environ.get("HP3_COURSE") or os.path.join(HERE, "..", "hp3"), "COURSE.json")
C = Course(CP)
MATS = {"M_ToyStone": {}, "M_ToySnow": {}, "M_ToyPearl": {}, "M_ToyShiny": {}, "M_ToyMetal": {}, "M_ToyPlastic": {}}
ICE_T, ICE_M, ICE_B = hexl("#BFE6F6"), hexl("#5CA6DC"), hexl("#16307A")                          # (Blender F's ice of the crevasse)
STEEL, DARK, CORAL = hexl("#8F9AB4"), hexl("#3A3F58"), hexl("#FF5A4A")                            # (the colours of hp3world.js)
UP = np.array((0, 1.0, 0))


class Straight:
    def __init__(self, id=None, s=None, d=0.0):
        self.p = Place(C, id, s, d)
        self.s = self.p.s

    def bend(self, m, line=True):
        """straight space -> the frame of the piece. line: heights are over the line (they fall with the course)"""
        P, N, K, I = m
        s = self.s + P[:, 2]
        Q = np.array([self.p.loc(float(a), float(-x), (C.y(float(a)) if line else self.p.y) + float(h)) for a, x, h in zip(s, P[:, 0], P[:, 1])], np.float32).reshape(-1, 3)
        dy = np.array([(C.y(float(a) + 0.4) - C.y(float(a) - 0.4)) / 0.8 if line else 0.0 for a in s])
        th = np.array([C.heading(float(a)) for a in s]) - self.p.h
        n = np.stack([N[:, 0], N[:, 1], N[:, 2] - N[:, 1] * dy], 1)
        c, k = np.cos(th), np.sin(th)
        n = np.stack([n[:, 0] * c + n[:, 2] * k, n[:, 1], -n[:, 0] * k + n[:, 2] * c], 1)
        return [Q, (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32), K, I]

    def ground(self, z0, z1, reach, ds=0.5, dd=0.5):
        """the snow of the hill in straight space: h over the line at (x, z)"""
        zs, xs = np.arange(z0, z1 + ds, ds), np.arange(-reach, reach + dd, dd)
        H = np.array([[C.ground(self.s + float(z), -float(x) or 1e-3) - C.y(self.s + float(z)) for x in xs] for z in zs], np.float32)

        def f(x, z):
            a, b = np.clip((np.asarray(z, float) - z0) / ds, 0, len(zs) - 1.001), np.clip((np.asarray(x, float) + reach) / dd, 0, len(xs) - 1.001)
            a, b = np.broadcast_arrays(a, b)
            i, j = a.astype(int), b.astype(int)
            u, v = a - i, b - j
            return (H[i, j] * (1 - v) + H[i, j + 1] * v) * (1 - u) + (H[i + 1, j] * (1 - v) + H[i + 1, j + 1] * v) * u
        return f


class Roof(Block):
    """a block one stands under: stone.build() leaves out what looks down, here it must stay"""

    def cut(self):
        side = next(i for i, n in enumerate(self.N) if abs(n[1]) < 0.6)
        return [(side if t is not None and self.N[t][1] < -0.70 else t, P, N) for t, P, N in Block.cut(self)]


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def turn_to(m, out):
    """every face looks the way its normals look (out: function of the points or None = the normals)"""
    P, N, K, I = m
    I = np.asarray(I).reshape(-1, 3)
    f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])
    w = N[I].sum(1) if out is None else out(P[I].mean(1))
    I = np.where((np.einsum("ij,ij->i", f, w) < 0)[:, None], I[:, ::-1], I)
    return stone.tidy([np.asarray(P, float), N, K, I])


def plate(P, n, col, inset=0.45, dark=0.45, fine=True, lift=0.0):
    """one big face with a dark crease round it and a light middle. P: points in order, n: its normal, col: function(points) -> colour"""
    P, m = np.asarray(P, float), len(P)
    c = P.mean(0)
    if not fine:
        return [P, np.repeat(n[None], m, 0), col(P) * 0.88, np.array([(0, i, i + 1) for i in range(1, m - 1)])]
    r = np.linalg.norm(P - c, axis=1, keepdims=True)
    Q = c + (P - c) * np.maximum(1 - inset / np.maximum(r, 1e-6), 0.35) + n * lift
    s = unit(P - c)
    V = np.concatenate([P, Q])
    N = np.concatenate([unit(n - s * 0.55), np.repeat(n[None], m, 0)])
    K = np.concatenate([col(P) * dark, col(Q)])
    I = [f for i in range(m) for f in ((i, (i + 1) % m, m + (i + 1) % m), (i, m + (i + 1) % m, m + i))] + [(m, m + i, m + i + 1) for i in range(1, m - 1)]
    return [V, N, K, np.array(I)]


def sheet(P, Col, out, close=False, N=None):
    """a grid of points (n, m, 3) with soft normals"""
    n, m = P.shape[:2]
    if N is None:
        du, dv = np.empty_like(P), np.empty_like(P)
        du[1:-1], du[0], du[-1] = P[2:] - P[:-2], P[1] - P[0], P[-1] - P[-2]
        dv[:, 1:-1], dv[:, 0], dv[:, -1] = P[:, 2:] - P[:, :-2], P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
        if close:
            dv[:, 0] = dv[:, -1] = P[:, 1] - P[:, -2]
        N = unit(np.cross(du, dv))
        o = out(P) if callable(out) else np.asarray(out, float)
        N = N * np.where((N * o).sum(2) < 0, -1, 1)[..., None]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = (i * m + j).ravel()
    I = np.concatenate([np.stack([a, a + m, a + m + 1], 1), np.stack([a, a + m + 1, a + 1], 1)])
    Q, n0 = P.reshape(-1, 3), N.reshape(-1, 3)
    f = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])
    if (f * n0[I].sum(1)).sum() < 0:                                                 # (all or none: neighbours always agree)
        I = I[:, ::-1]
    return stone.tidy([Q.astype(float), n0, Col.reshape(-1, 3), I])


def icicles(L, sides=4):
    """(x, y, z, radius, length): light at the root, blue at the tip"""
    out = []
    for x, y, z, r, h in L:
        a = np.arange(sides) / sides * 2 * math.pi + x * 7 + z
        d = np.stack([np.cos(a), np.zeros(sides), np.sin(a)], 1)
        P = np.concatenate([np.array((x, y, z)) + d * r, np.array((x, y - h * 0.45, z)) + d * r * 0.52, np.array([[x, y - h, z]])])
        N = unit(np.concatenate([d + (0, -0.1, 0), d + (0, -0.15, 0), [[0, -1.0, 0]]]))
        K = np.concatenate([np.repeat(ICE_T[None], sides, 0), np.repeat(lerp(ICE_M[None], ICE_T, [0.5]), sides, 0), ICE_M[None]])
        I = [f for i in range(sides) for f in ((i, i + sides, (i + 1) % sides + sides), (i, (i + 1) % sides + sides, (i + 1) % sides), (i + sides, 2 * sides, (i + 1) % sides + sides))]
        out.append(turn_to([P, N, K, np.array(I)], None))
    return out


def tube(P, r, col, sides=6, caps=True, end=None):
    """a round bar through the points P; r: number or one for each point"""
    P, n = np.asarray(P, float), len(P)
    r, T = np.broadcast_to(r, n), unit(np.gradient(P, axis=0))
    ref = np.array((0, 1.0, 0)) if abs(T[0][1]) < 0.9 else np.array((1.0, 0, 0))
    A = unit(np.cross(T, ref))
    B = np.cross(A, T)
    a = (np.arange(sides) + 0.5) / sides * 2 * math.pi
    n0 = A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]
    V, N = (P[:, None] + n0 * r[:, None, None]).reshape(-1, 3), n0.reshape(-1, 3)
    K = np.broadcast_to(col, (len(V), 3)).copy()
    I = [f for i in range(n - 1) for j in range(sides) for f in ((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides), (i * sides + j, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))]
    L = [turn_to([V, N, K, np.array(I)], None)]
    if caps:
        for i, sg in ((0, -1), (n - 1, 1)):
            Q = V[i * sides:(i + 1) * sides]
            L.append(turn_to([Q, np.repeat(T[i][None] * sg, sides, 0), np.broadcast_to(col if end is None else end, (sides, 3)).copy(), np.array([(0, j, j + 1) for j in range(1, sides - 1)])], None))
    return M.join(L)


def box(c, size, col, R=None, drop=()):
    """a box: c = its middle, size = whole lengths along x, y, z"""
    R, L = np.eye(3) if R is None else np.asarray(R, float), []
    for ax in range(3):
        for sg in (-1, 1):
            if (ax, sg) in drop:
                continue
            n, a, b = np.zeros(3), np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]
            n[ax] = sg
            h = np.asarray(size, float) / 2
            Q = np.array([(n + a * u + b * v) * h for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) @ R.T + c
            L.append(turn_to([Q, np.repeat((R @ n)[None], 4, 0), np.broadcast_to(col, (4, 3)).copy(), np.array([(0, 1, 2), (0, 2, 3)])], None))
    return M.join(L)


def parts(*L):
    """[(material, mesh) ..] -> one mesh for each material"""
    bag = {}
    for a, m in L:
        if m is not None and len(m[3]):
            bag.setdefault(a, []).append(m)
    return [(a, stone.tidy(M.join(v))) for a, v in bag.items()]


def voronoi(S, box):
    """cells of the points S inside the box (a0, a1, b0, b1): one polygon for each point (after Blender F's)"""
    out = []
    for p in S:
        P = [np.array(q, float) for q in ((box[0], box[2]), (box[1], box[2]), (box[1], box[3]), (box[0], box[3]))]
        for j in np.argsort(((S - p) ** 2).sum(1))[1:18]:
            if len(P) < 3:
                break
            n, m, Q = S[j] - p, (S[j] + p) / 2, []
            e = [float((q - m) @ n) for q in P]
            for a in range(len(P)):
                b = (a + 1) % len(P)
                if e[a] <= 1e-9:
                    Q.append(P[a])
                if (e[a] < -1e-9 and e[b] > 1e-9) or (e[a] > 1e-9 and e[b] < -1e-9):
                    Q.append(P[a] + (P[b] - P[a]) * e[a] / (e[a] - e[b]))
            P = Q
        out.append(np.array(P))
    return out


def snap(cells, e=0.28):
    """corners of neighbours that lie nearer than e become one corner: no tiny sides, no gaps"""
    A, L = [], []
    for Q in cells:
        R = []
        for q in Q:
            k = next((i for i, a in enumerate(A) if (a[0] - q[0]) ** 2 + (a[1] - q[1]) ** 2 < e * e), None)
            if k is None:
                k = len(A)
                A.append(q)
            if not R or (R[-1] != k and R[0] != k):
                R.append(k)
        L.append(R)
    return [np.array([A[k] for k in R]) if len(R) > 2 else np.zeros((0, 2)) for R in L]


def scatter(rs, box, size, jitter=0.32):
    """points in rows that are not rows any more, about `size` apart"""
    a0, a1, b0, b1 = box
    n, m = max(1, round((a1 - a0) / size)), max(1, round((b1 - b0) / (size * 0.9)))
    return np.array([(a0 + (a1 - a0) * (i + 0.5 + (0.25 if j % 2 else -0.25) * (n > 1) + rs.uniform(-jitter, jitter)) / n, b0 + (b1 - b0) * (j + 0.5 + rs.uniform(-jitter, jitter)) / m) for j in range(m) for i in range(n)])


def bent(S, L, line=True):
    return [(a, S.bend(m, line)) for a, m in L]


def tris(L):
    return sum(len(m[3]) for _, m in L)


def asked(S, P, s0, s1, slack=0.3):
    """an honest check of finished corners: (nearest to the edge of the run, corners that are really in a keep-out). slack: a corner this near to the border of a box is not counted"""
    c, ss = 9.0, np.arange(s0, s1, 0.25)
    A = np.array([S.p.loc(float(a), 0, C.y(float(a))) for a in ss])
    H = [C.heading(float(a)) - S.p.h for a in ss]
    bad = {}
    for x, y, z in np.unique(np.round(np.asarray(P, float), 2), axis=0):
        i = int(np.argmin((A[:, 0] - x) ** 2 + (A[:, 2] - z) ** 2))
        a, dx, dz = float(ss[i]), x - A[i, 0], z - A[i, 2]
        d, up = float(-(dx * math.cos(H[i]) - dz * math.sin(H[i]))), float(y - A[i, 1])
        if up > max(C.ground(a, d) - C.y(a), -0.5) + 0.03 and up > 0.03:
            c = min(c, abs(d) - C.half_all(a))
            why = C.blocked(a, d, 0.02, up, 0)
            if why and all(C.blocked(a + q, d + math.copysign(e, d), 0.02, up - 0.1, 0) for q in (-slack, slack) for e in (0, slack)):
                bad.setdefault(why, []).append((round(a, 1), round(d, 1), round(up, 1)))
    print("   nearest to the edge of the run", round(c, 2), "| in a keep-out:", {k: (len(v), v[:4]) for k, v in bad.items()} or "nothing", flush=True)


def points(L):
    return np.concatenate([m[0] for _, m in L])


def save(out, name, nodes):
    used = [m for m in MATS if any(m == a for n in nodes for a, _ in n.get("mesh") or [])]
    return write_glb(os.path.join(out, "rv-" + name + ".glb"), nodes, {m: MATS[m] for m in used})


def moved(L, at):
    """the piece gets its own origin at `at`, so that it is drawn lighter by its own distance"""
    return [(a, [m[0] - np.asarray(at, np.float32), *m[1:]]) for a, m in L]
