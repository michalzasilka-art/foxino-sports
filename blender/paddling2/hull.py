"""The hull of a dragon boat (PADDLING, Blender D): the fixed waterline, scales in real relief, the rail, the inside, decks, benches, the belly plates."""
import math
import numpy as np
from pdl import hexl, unit, lerp, sst, mesh, join, face, both, grid, sweep, slab, tuft, facet, tidy, UP, move, ring, tube

HALF, WIDE = 4.9, 0.66
WOOD, WOOD2, WOOD3 = hexl("#E2A861"), hexl("#C98945"), hexl("#8A5530")


def water(z):
    """half width at the waterline: Coder 1's sum (pd2water.js), never change it"""
    u = np.minimum(1, np.abs(z) / HALF)
    return WIDE * np.maximum(0, 1 - u ** 2.6) ** 0.8


def rail(z0):
    return 0.44 + 0.60 * (np.abs(z0) / HALF) ** 3.0


def flare(y):
    y = np.asarray(y, float)
    return np.where(y < 0, 0.10 * y, np.where(y < 0.3, 0.06 * y, 0.018 + 0.15 * (1 - np.exp(-np.maximum(y - 0.3, 0) / 0.36))))


def hull(z0, y, off=0.0):
    """a point of the left side: z0 = place along the waterline, y = height, off = outwards"""
    z0, y = np.broadcast_arrays(np.asarray(z0, float), np.asarray(y, float))
    u = np.abs(z0) / HALF
    rake = np.sign(z0) * 0.22 * np.maximum(0, (y - 0.2) / 0.8) ** 1.25 * u ** 7
    x = np.maximum(water(z0) + flare(y) * np.clip((1 - u) * 7, 0, 1) ** 0.6, 0.0)                    # (both sides meet at the ends)
    return np.stack([x + off, y, z0 + rake], -1)


def hull_n(z0, y):
    e = 0.02
    z0 = np.clip(z0, -HALF + 0.03, HALF - 0.03)
    a = hull(z0 + e, y) - hull(z0 - e, y)
    b = hull(z0, np.asarray(y) + e) - hull(z0, np.asarray(y) - e)
    n = unit(np.cross(b, a))
    return n * np.where(n[..., :1] < 0, -1, 1)


class Along:
    """metres along the rail <-> z0"""

    def __init__(self):
        self.z = np.linspace(-HALF, HALF, 801)
        P = hull(self.z, rail(self.z))
        self.a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        self.len = self.a[-1]
        self.a -= self.len / 2

    def z0(self, a):
        return np.interp(a, self.a, self.z)


AL = Along()


def scale_shape(kind, t):
    """how deep the lower edge hangs at t = 0..1 between the tips (0 at the tips, 1 in the middle)"""
    s = np.abs(2 * np.asarray(t, float) - 1)
    return {"round": np.sqrt(np.maximum(0, 1 - s ** 2.2)), "leaf": 1 - s ** 0.95 * (1 - 0.32 * np.sin(math.pi * s)), "tile": np.maximum(0, 1 - s ** 5) ** 0.55, "gem": 1 - s, "feather": np.maximum(0, 1 - s ** 1.6) ** 0.75}[kind]


def side(a, b):
    """the left side of the hull: a = metres along the rail, b = metres below it"""
    z0 = AL.z0(a)
    y = rail(z0) - b
    return hull(z0, y), hull_n(z0, y)


def scales(T, surf=side, w=0.5, h=0.19, rows=7, half=None, keep=None, rim=0.05, lift=0.018, seg=None, crumbs=0.0):
    """dragon scales. Every scale is a plate that rises towards its edge, and a bright rim that falls to the next plate; neighbours share their borders, so there are no gaps.
    surf(a, b) -> (points, normals); half(b) = how far the surface goes to both sides there; keep(a, j) -> does scale j-th row at a exist"""
    k = T["scale"]
    ts = np.linspace(0, 1, (seg or T.get("seg", 4)) + 1)
    if k == "gem":
        ts = np.array((0, 0.5, 1))
    if k == "tile":
        ts = np.array((0, 0.1, 0.5, 0.9, 1.0))
    m2 = len(ts) // 2
    D = lambda t: scale_shape(k, t) * h
    base, dark, light, g0, g1 = T["plate"], T["shade"], T["bright"], T["trim"], T["trim2"]
    half = half or (lambda b: np.full(np.shape(b), AL.len / 2 - 0.05))
    L, W = [], float(np.max(half(np.zeros(1))))

    def pts(Q, off, sid, down, clip=True):
        Q = Q.copy()
        e = half(Q[:, 1])
        Q[:, 0] = np.clip(Q[:, 0], -e, e)
        P, N = surf(Q[:, 0], Q[:, 1])
        dn = unit(surf(Q[:, 0], Q[:, 1] + 0.02)[0] - surf(Q[:, 0], Q[:, 1] - 0.0)[0])
        al = unit(surf(np.clip(Q[:, 0] + 0.02, -e, e), Q[:, 1])[0] - surf(np.clip(Q[:, 0] - 0.02, -e, e), Q[:, 1])[0])
        return P + N * np.asarray(off, float).reshape(-1, 1), unit(N + al * np.asarray(sid, float).reshape(-1, 1) + dn * np.asarray(down, float).reshape(-1, 1))
    cut = lambda Q: np.stack([np.clip(Q[:, 0], -half(Q[:, 1]), half(Q[:, 1])), Q[:, 1]], 1)
    s = 2 * ts - 1
    for j in range(rows):
        sh, n = 0.5 if j % 2 else 0.0, int(W / w) + 2
        for i in range(-n, n + 2):
            a0 = (i - sh) * w
            mid = a0 + w / 2
            if abs(mid) > float(half(np.array([(j + 0.4) * h]))[0]) + w * 0.32 or not keep(mid, j):
                continue
            lo = np.array([(a0 + t * w, j * h + D(t)) for t in ts])                                  # its lower edge, tip to tip
            up = np.array([(a0 + (t - 0.5) * w, (j - 1) * h + D(t)) for t in ts[m2:]] + [(a0 + (t + 0.5) * w, (j - 1) * h + D(t)) for t in ts[1:m2 + 1]])
            q = rim * (1.25 if k == "gem" else 1.0)
            c = lo[:-1] + np.diff(lo, axis=0) / 2                                                    # the inner edge runs beside the lower one
            nn = np.diff(lo, axis=0)[:, ::-1] * (1, -1)
            nn = unit(nn)
            inn = np.array([lo[r] + (nn[r - 1] + nn[r]) / (1 + nn[r - 1] @ nn[r]) * q for r in range(1, len(lo) - 1)])
            f = [min(0.45, q * 1.1 / np.linalg.norm(up[1] - up[0])), min(0.45, q * 1.1 / np.linalg.norm(up[-2] - up[-1]))]
            if j == 0:                                                                                # (the top row begins under the rail)
                up[:, 1] = np.maximum(up[:, 1], -0.02)
            nu = len(up)
            Pu, Nu = pts(up, np.zeros(nu), np.linspace(-1, 1, nu) * 0.4, np.full(nu, -0.30))
            Pe = np.array([lerp(Pu[0], Pu[1], f[0]), lerp(Pu[-1], Pu[-2], f[1])])                      # where the rims of two neighbours meet
            Pi, Ni = pts(inn, np.full(len(inn), lift), s[1:-1] * 0.40, np.full(len(inn), 0.10))
            Ku = np.array([dark] * nu)
            Ku[[0, -1]] = lerp(dark, base, 0.4)
            Ki = np.array([lerp(base, light, 0.5 + 0.5 * (1 - abs(v))) for v in s[1:-1]])
            top = np.concatenate([Pe[:1], Pu[1:-1], Pe[1:]])
            P = np.concatenate([top, Pi[::-1]])
            N = np.concatenate([Nu[:1], Nu[1:-1], Nu[-1:], Ni[::-1]])
            m = face(mesh(P, N, np.concatenate([Ku, Ki[::-1]]), fill(cut(np.concatenate([[lerp(up[0], up[1], f[0])], up[1:-1], [lerp(up[-1], up[-2], f[1])], inn[::-1]])), P)))                # the plate
            L.append(m)
            Po, No = pts(lo, np.zeros(len(lo)), s * 0.7, 0.7 * (1 - np.abs(s)) + 0.35)
            _, Ng = pts(inn, np.zeros(len(inn)), s[1:-1] * -0.05, np.full(len(inn), -0.2))
            A = np.concatenate([Pe[:1], Pi, Pe[1:]])
            no, ni = len(Po), len(A)
            P, N = np.concatenate([Po, A]), np.concatenate([No, Ng[:1], Ng, Ng[-1:]])
            K = np.concatenate([np.repeat(g1[None], no, 0), np.repeat(g0[None], ni, 0)])
            L.append(face(mesh(P, N, K, [t for r in range(no - 1) for t in ((r, r + 1, no + r + 1), (r, no + r + 1, no + r))])))
    P, N, K, I = join(L)
    f, c = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) / 2, P[I].mean(1)
    return tidy([P, N, K, I[(f > 6e-4) & (np.abs(c[:, 0]) > 0.055) | (np.abs(c[:, 2]) < 4.8) & (f > crumbs)]])                   # (no crumbs where the last scales end under the stem, the stern post and the rail)


def fill(U, P):
    """triangles that fill a flat outline U (n, 2) without folds, as compact as possible in space (P)"""
    n = len(U)
    x, y = U[:, 0], U[:, 1]
    s = np.sign(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))
    ar = lambda a, b, c: s * ((x[b] - x[a]) * (y[c] - y[a]) - (x[c] - x[a]) * (y[b] - y[a]))
    d = np.linalg.norm(P[:, None] - P[None], axis=2)
    C, W = np.zeros((n, n)), np.zeros((n, n), int)
    for g in range(2, n):
        for i in range(n - g):
            j = i + g
            q = [C[i, k] + C[k, j] + d[i, k] + d[k, j] + d[i, j] + (1e3 if ar(i, k, j) < 1e-7 else 0) for k in range(i + 1, j)]
            W[i, j] = i + 1 + int(np.argmin(q))
            C[i, j] = min(q)
    I, st = [], [(0, n - 1)]
    while st:
        i, j = st.pop()
        if j - i > 1:
            k = W[i, j]
            I.append((i, k, j))
            st += [(i, k), (k, j)]
    return I


def zs(n, e=HALF):
    """places along the hull, closer at the ends"""
    t = np.linspace(-1, 1, n)
    return e * np.sign(t) * (1 - (1 - np.abs(t)) ** 1.35)


def below(T, n=11):
    """under the scales: the deep colour, down to the keel, and the bottom"""
    z = zs(n)
    P = np.array([[hull(a, float(rail(a)) - 0.01, -0.045), hull(a, 0.16, -0.045), hull(a, -0.04, -0.014), hull(a, -0.23, -0.03 * min(1, water(a) * 6)), hull(a, -0.3)] for a in z])
    P[..., 0] = np.maximum(P[..., 0], 0)
    P[:, 4, 0] = P[:, 3, 0] * 0.62
    K = np.array([[T["deep"], T["deep"], T["deep"] * 0.9, T["deep"] * 0.6, T["deep"] * 0.5]] * n)
    side = grid(P, K, (1.0, -0.2, 0))
    B = np.array([[P[i, 4], (0, -0.31, P[i, 4, 2])] for i in range(n)])
    return join([side, grid(B, np.array([[T["deep"] * 0.5, T["deep"] * 0.45]] * n), -UP)])


def rails(T, n=16):
    """the rail on the edge: a fat round bar that sweeps up into the neck and the tail"""
    z = zs(n)
    P = hull(z, rail(z))
    t = unit(np.gradient(P, axis=0))
    o = unit(np.cross(UP, t))
    o *= np.where(o[:, :1] < 0, -1, 1)
    v = np.cross(t, o)
    v *= np.where(v[:, 1:2] < 0, -1, 1)
    sec = [(0.050, -0.045), (0.058, 0.022), (0.008, 0.062), (-0.052, 0.030), (-0.050, -0.030)]
    G = np.array([[P[i] + o[i] * a * (1 if abs(z[i]) < 4.7 else 0.9) + v[i] * b for a, b in sec] for i in range(n)])
    G[..., 0] = np.maximum(G[..., 0], 0.012)
    N = np.array([[unit(o[i] * a + v[i] * b) for a, b in ((1, -0.55), (0.85, 0.5), (0.05, 1), (-0.85, 0.5), (-1, -0.3))] for i in range(n)])
    K = np.array([[T["trim2"], T["trim"], np.minimum(T["trim"] * 1.12 + 0.03, 1), T["trim"], T["trim2"]]] * n)
    return grid(G, K, None, N=N)


def inside(T, z0=-3.75, z1=3.62, n=11):
    """the inner side (the colour of the boat, darker towards the floor), the floor of planks"""
    z = np.linspace(z0, z1, n)
    t = np.array([(0.0, 1.0), (0.5, 0.75), (1.0, 0.42)])
    P = np.array([[hull(a, lerp(rail(a) - 0.01, 0.112, q), -0.040 if q < 1 else -0.10) for q, _ in t] for a in z])                     # (its foot runs in under the planks)
    K = np.array([[T["inner"] * k for _, k in t]] * n)
    wall = grid(P, K, (-1.0, 0.15, 0))
    L, f = [both(wall)], np.linspace(-1, 1, 6)
    for i in range(5):                                                                                # five planks
        a, b = f[i], f[i + 1]
        X = np.array([max(float(hull(q, 0.12, -0.062)[0]), 0.03) for q in z])
        c = [WOOD, WOOD2, WOOD, WOOD2 * 1.08, WOOD * 0.94][i]
        G = np.array([[(X[k] * a, 0.12, z[k]), (X[k] * lerp(a, b, 0.5), 0.126, z[k]), (X[k] * b, 0.12, z[k])] for k in range(0, n, 2)])
        K = np.array([[c * 0.55, c, c * 0.55]] * len(G))
        N = np.array([[unit((-0.35, 1, 0)), UP, unit((0.35, 1, 0))]] * len(G))
        L.append(grid(G, K, None, N=N))
    return join(L)


def ribs(T, at=(-3.25, -1.95, -0.35, 1.05)):
    """bent timbers on the inner side"""
    L = []
    for z in at:
        r = float(rail(z))
        P = [hull(z, y, o) for y, o in ((r - 0.03, -0.068), (lerp(r - 0.01, 0.112, 0.5), -0.070), (0.125, -0.124))]
        for s, n in ((-1, (0, 0, -1.0)), (1, (0, 0, 1.0))):
            Q = [p + np.array((q, 0, s * 0.045)) for p in P for q in (0.03, 0)]
            L.append(mesh(Q, n, [WOOD2 * k for k in (1, 1, 0.8, 0.8, 0.5, 0.5)], [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5)]))
        Q = [p + np.array((0, 0, s * 0.045)) for p in P for s in (-1, 1)]
        L.append(mesh(Q, (-1.0, 0.1, 0), [WOOD * k for k in (1.05, 1.05, 0.85, 0.85, 0.55, 0.55)], [(0, 1, 2), (1, 2, 3), (2, 3, 4), (3, 4, 5)]))
    return both(join([face(m) for m in L]))


def benches(T):
    L = []
    for z, y, d, w in ((1.75, 0.34, 0.30, None), (0.35, 0.34, 0.30, None), (-1.05, 0.34, 0.30, None), (-2.75, 0.42, 0.36, None)):
        w = 2 * float(hull(z, y)[0] - 0.035)
        L.append(slab((0, y, z), (w, 0.075, d), WOOD2, 0.022, drop="xXb", light=WOOD * 1.05))
    return join(L)


def deck_at(x, z):
    """the short deck at each end, between the rails"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    e = hull(z, rail(z) - 0.035, -0.035)
    w = np.maximum(e[..., 0], 0.012)
    q = np.clip(x / w, -1, 1)
    return np.stack([q * w, e[..., 1] + 0.055 * (1 - q * q) * np.minimum(1, w * 4), e[..., 2]], -1)


def deck_side(z):
    return np.maximum(hull(z, rail(z) - 0.035, -0.035)[..., 0], 0.012)


def deck(T, stern=True):
    """hides where head and tail grow out of the hull. At the stern (he sees it all race long) it is the back of the dragon, with scales"""
    s, z = (1, np.array((-3.72, -4.2, -4.6, -4.86))) if stern else (-1, np.array((3.6, 4.1, 4.5, 4.86)))
    L = []
    if stern and T.get("deckscales"):
        def surf(a, b):
            zz = -3.70 - np.asarray(b, float)
            P, e = deck_at(a, zz), 0.01
            n = unit(np.cross(deck_at(a, zz - e) - deck_at(a, zz + e), deck_at(np.asarray(a) + e, zz) - deck_at(np.asarray(a) - e, zz)))
            return P + (0, 0.006, 0), n * np.where(n[..., 1:2] < 0, -1, 1)
        L.append(scales(T, surf, w=0.34, h=0.17, rows=7, half=lambda b: deck_side(-3.70 - np.asarray(b, float)), keep=lambda a, j: True, rim=0.034, lift=0.012, crumbs=3e-4))
    else:
        G = np.array([[deck_at(q * float(deck_side(a)), a) for q in (1, 0.45, 0, -0.45, -1)] for a in z])
        L.append(grid(G, np.array([[T["plate"] * 0.62, T["plate"], T["bright"], T["plate"], T["plate"] * 0.62]] * 4), UP))
    F = np.array([deck_at(q * float(deck_side(z[0])), z[0]) for q in (1, 0.45, 0, -0.45, -1)])
    L.append(grid(np.array([[p, (p[0] * 0.92, 0.12, p[2])] for p in F]), np.array([[T["deep"], T["deep"] * 0.5]] * 5), (0, 0, float(s))))
    L.append(sweep(F, [(0.035, -0.03), (0.035, 0.03), (-0.035, 0.03), (-0.035, -0.03)], T["trim"]))
    return join(L)


def seat_drummer(T):
    L = [slab((0, 0.72, 3.17), (0.52, 0.60, 0.34), T["plate"], 0.03, drop="b", light=T["trim"])]
    return join(L)


def drum(T, sides=11):
    """the drum on its foot, in its own space (origin = the middle of its underside on the floor)"""
    a = (np.arange(sides + 1)) / sides * 2 * math.pi
    c = np.stack([np.cos(a), np.zeros(sides + 1), np.sin(a)], 1)
    R, L = lambda r, y: c * r + (0, y, 0), []
    red, red2 = T["drum"], T["drum"] * 0.55
    top, y0 = 0.93, 0.46                                                                              # (floor 0.12: the skin lies at 1.05)
    L.append(grid(np.array([R(0.235, y0), R(0.29, (y0 + top) / 2 - 0.01), R(0.262, top - 0.055)]), np.array([[red2] * (sides + 1), [red] * (sides + 1), [red * 0.9] * (sides + 1)]), lambda X: X * (1, 0, 1), close=True))
    L.append(grid(np.array([R(0.268, top - 0.06), R(0.285, top - 0.03), R(0.262, top)]), np.array([[T["trim2"]] * (sides + 1), [T["trim"]] * (sides + 1), [T["trim"] * 1.1] * (sides + 1)]), lambda X: X * (1, 0, 1) + (0, 0.05, 0), close=True))
    skin, skin2 = hexl("#FFF1D6"), hexl("#EBCB97")
    P = np.concatenate([[(0, top - 0.004, 0)], R(0.262, top - 0.004)[:-1]])
    L.append(face(mesh(P, UP, np.concatenate([[skin], np.repeat(skin2[None], sides, 0)]), [(0, 1 + i, 1 + (i + 1) % sides) for i in range(sides)])))
    L.append(grid(np.array([R(0.245, y0 - 0.03), R(0.255, y0 + 0.03)]), np.array([[T["trim2"]] * (sides + 1), [T["trim"]] * (sides + 1)]), lambda X: X * (1, 0, 1), close=True))
    for x in (-1, 1):                                                                                 # two crossed feet
        L.append(move(slab((0, 0, 0), (0.07, 0.46, 0.34), WOOD2, 0, drop="b", light=WOOD), (x * 0.15, y0 - 0.01, 0)))
    return join(L)


def belly(Q, wid, thick, T, K=None, plates=True, over=(0, 0, -1.0), back=1.2):
    """the golden belly of the dragon: plates one behind the other along the way Q (from the hull up to the chin). wid = half width at every ring, thick = how far it stands out"""
    Q = np.asarray(Q, float)
    n = len(Q)
    t = unit(np.gradient(Q, axis=0))
    A = np.array((1.0, 0, 0))
    B = unit(np.cross(A, t))
    B = B * np.where((B * np.asarray(over, float)).sum(1, keepdims=True) < 0, -1, 1)
    L = []
    sec = [(-0.92, -back), (-0.84, 0.50), (0, 1.0), (0.84, 0.50), (0.92, -back)]
    for i in range(n - 1):
        P, N, KK = [], [], []
        for e, k, lift, tl in ((i, 1.0, 1.0, -0.12), (i + 1, 0.93, 0.62, 0.55)):                       # the lower end of a plate lies over the next one
            for s, o in sec:
                P.append(Q[e] + A * s * wid[e] * k + B[e] * thick[e] * (o if o < 0 else o * lift))
                N.append(unit(A * s * 0.9 + B[e] * max(o, 0.05) - t[e] * tl * 0.9))
                KK.append(lerp(T["trim2"], T["trim"], 1.0 if lift == 1.0 else 0.25) * (0.80 if abs(s) == 0.92 else 1.0))
        I = [f for j in range(4) for f in ((j, j + 1, 6 + j), (j, 6 + j, 5 + j))]
        ax = (Q[i] + Q[i + 1]) / 2 - B[i] * thick[i] * (back + 1.5)
        L.append(face(mesh(P, N, KK, I), out=lambda X: (X - ax) - t[i] * ((X - ax) @ t[i])[:, None]))
    return join(L)


# ---- from 22 m on
def far_hull(T, keep, w, h, low):
    """the same pattern with few triangles: a bright side with a dark waterline, the plates of the scales as plain colour cells on it, a top edge, a floor"""
    z = zs(11)
    P = np.array([[hull(a, float(rail(a)) + 0.05, 0.05), hull(a, float(rail(a)) - 0.05, 0.045), hull(a, low(a), 0.0), hull(a, -0.3, -0.05)] for a in z])
    P[..., 0] = np.maximum(P[..., 0], 0.02)
    n = len(z)
    L = [grid(P[:, :2], np.array([[T["trim"], T["trim"] * 0.8]] * n), (1.0, 0, 0)), grid(P[:, 1:3] - (0.03, 0, 0), np.array([[T["trim2"], lerp(T["trim"], T["trim2"], 0.5)]] * n), (1.0, 0, 0)), grid(P[:, 2:], np.array([[T["deep"], T["deep"] * 0.6]] * n), (1.0, 0, 0))]
    Q = np.array([[p, p * (1, 1, 1) - (min(0.10, p[0]), 0, 0)] for p in P[:, 0]])
    L.append(grid(Q, np.array([[T["trim"]] * 2] * n), UP, N=np.array([[UP] * 2] * n)))
    y = zs(11)[1:-1]                                                                                  # (the same places as the rail: no slits between them)
    R = np.array([[hull(q, float(rail(q)) + 0.05, 0.05) - (0.10, 0, 0), hull(q, 0.12, -0.05), (0, 0.12, q)] for q in y])
    L += [grid(R[:, :2], np.array([[T["inner"], T["inner"] * 0.5]] * len(y)), (-1.0, 0, 0)), grid(R[:, 1:], np.array([[WOOD2, WOOD]] * len(y)), UP)]
    k = T["scale"]
    D = lambda t: float(scale_shape(k, np.array([t]))[0]) * h
    n = int(AL.len / 2 / w) + 2
    for j in range(7):
        sh = 0.5 if j % 2 else 0.0
        for i in range(-n, n + 2):
            m = (i - sh) * w + w / 2
            if abs(m) > AL.len / 2 - w * 0.35 or not keep(m, j):
                continue
            q = [(-0.43, 0.06 * h), (0, -0.80 * h), (0.43, 0.06 * h), (0.21, D(0.71) - 0.03), (-0.21, D(0.29) - 0.03)]
            U = np.array([(np.clip(m + a_ * w, -AL.len / 2 + 0.03, AL.len / 2 - 0.03), max(j * h + b_, 0.03)) for a_, b_ in q])
            p, nn = side(U[:, 0], U[:, 1])
            L.append(face(mesh(p + nn * 0.05, nn, [T["plate"], T["shade"], T["plate"], T["bright"], T["bright"]], [(0, 1, 2), (0, 2, 3), (0, 3, 4)])))
    return both(join(L))


def far_rest(T, stem=((0, -0.29, 4.5), (0, 0.02, 4.93), (0, 0.80, 5.09))):
    L = [belly(stem, [0.14, 0.075, 0.13], [0.05] * 3, T, over=(0, -0.6, 1), back=3.0)] + [slab((0, y, z), (2 * float(hull(z, y)[0]) - 0.1, 0.07, d), WOOD2, 0, drop="xXbZ", light=WOOD * 1.05) for z, y, d in ((1.75, 0.34, 0.30), (0.35, 0.34, 0.30), (-1.05, 0.34, 0.30), (-2.75, 0.42, 0.36))]
    a = np.arange(7) / 6 * 2 * math.pi
    c = np.stack([np.cos(a), np.zeros(7), np.sin(a)], 1)
    L.append(grid(np.array([c * 0.22 + (0, 0.12, 2.6), c * 0.28 + (0, 1.05, 2.6)]), np.array([[T["drum"] * 0.6] * 7, [T["drum"]] * 7]), lambda X: (X - (0, 0.8, 2.6)) * (1, 0, 1)))
    L.append(face(mesh(c[:-1] * 0.28 + (0, 1.05, 2.6), UP, hexl("#FFF1D6"), [(0, i, i + 1) for i in range(1, 5)])))
    for z0, z1, s in ((-3.72, -4.9, 1), (3.6, 4.75, -1)):
        e, p, zz = float(deck_side(z0)), float(rail(z0)), np.array([z0, lerp(z0, z1, 0.45), lerp(z0, z1, 0.8), z1])
        w = [np.array(hull(a, float(rail(a)) + 0.02)) for a in zz]                                      # (as wide as the rail, so no water shows between them)
        L.append(grid(np.array([[(k * max(v[0] - 0.02, 0.02), v[1] + (0.04 if k == 0 else 0.0), v[2]) for k in (1, 0, -1)] for v in w]), np.array([[T["plate"], T["bright"], T["plate"]]] * 4), UP))
        e, p = w[0][0] - 0.02, w[0][1]
        L.append(face(mesh([(0, p + 0.04, z0), (e, p, z0), (-e, p, z0), (-e * 0.9, 0.12, z0), (e * 0.9, 0.12, z0)], (0, 0, float(s)), T["deep"], [(0, 1, 2), (1, 2, 3), (1, 3, 4)])))
    return join(L)
