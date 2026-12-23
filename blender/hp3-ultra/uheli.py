"""The rescue helicopter for ULTRA: today's script (../hp3-mountain/heli.py) with finer shapes: blender -b --factory-startup -P uheli.py -- <any> <out folder>
A hull of 44 sides on soft lines, round bars, chamfered boxes, blades with a real wing profile and root cuffs, seams with rows of rivets, bolts, hinges, handle, wiper, cable. Same nodes, sizes and places."""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "hp3-mountain")]
import numpy as np  # noqa: E402
OUT = sys.argv[-1]
src = open(os.path.join(HERE, "..", "hp3-mountain", "heli.py"), encoding="utf8").read().replace("\r", "")
src = src.replace('"helicopter.glb"', '"helicopter-u.glb"')
a = "    def blades(n, r0, r1, chord, th, droop, axis, c, tip):\n"
assert a in src and src.rstrip().endswith("\nbuild()")
src = src.replace(a, a + "        return UBLADES(n, r0, r1, chord, th, droop, axis, c, tip)\n").rstrip()[:-len("build()")]
H = {"__file__": os.path.join(HERE, "..", "hp3-mountain", "heli.py"), "__name__": "heli"}
exec(compile(src, "heli.py", "exec"), H)
CZ, RED, WHITE, DARK, STEEL, TIP, SEAT, GLASS = (H[k] for k in ("CZ", "RED", "WHITE", "DARK", "STEEL", "TIP", "SEAT", "GLASS"))
OLD = {k: H[k] for k in ("loft", "tube", "box", "many")}
SEAM = RED * 0.45
HULL = []


def lines(S):
    """the ribs of a body -> three times as many on soft lines (the straight cabin stays straight)"""
    A = np.array(S, float)
    out = []
    for i in range(len(A) - 1):
        k = 1 if np.abs(A[i, 1:] - A[i + 1, 1:]).max() < 0.02 else 3
        p, q, r, s = A[max(i - 1, 0)], A[i], A[i + 1], A[min(i + 2, len(A) - 1)]
        for t in np.arange(k) / k:
            h = r[0] - q[0]
            m0, m1 = [(y - x) / ((y - x)[0] or 1) * h for x, y in ((p, r), (q, s))]
            m0, m1 = [np.where(np.abs(m) > 2.2 * np.abs(r - q), (r - q), m) for m in (m0, m1)]
            z = (2 * t ** 3 - 3 * t * t + 1) * q + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * r + (t ** 3 - t * t) * m1
            z[0] = q[0] + h * t
            out.append(tuple(z))
    return out + [tuple(A[-1])]


def loft(S, m, colour, cz=CZ, skip=None, a0=0.0):
    L = lines(S)
    if m == 16:
        HULL.append(L)
    return OLD["loft"](L, 44 if m == 16 else 30, colour, cz, skip, a0)


def tube(L, r, m, c, caps=True, ref=None):
    L = [np.array(q, float) for q in L]
    if len(L) > 2 and r > 0.025:                                                       # bent bars: round corners
        P = [L[0]]
        for i in range(1, len(L) - 1):
            a, b = L[i] + (L[i - 1] - L[i]) * 0.30, L[i] + (L[i + 1] - L[i]) * 0.30
            P += [a, 0.25 * a + 0.5 * L[i] + 0.25 * b, b]
        L = P + [L[-1]]
    n = 28 if r > 0.2 else 20 if r > 0.1 else 14 if r > 0.045 else 8 if r > 0.02 else 5
    if caps and len(L) == 2 and r > 0.1:                                               # discs: a chamfer at both rims
        d = (L[1] - L[0]) / np.linalg.norm(L[1] - L[0])
        e = min(0.25 * r, 0.25 * np.linalg.norm(L[1] - L[0]))
        A, B, C = OLD["tube"]([L[0] + d * e, L[1] - d * e], r, n, c, True, ref), OLD["tube"]([L[0], L[1]], r - e, n, c, True, ref), []
        P = np.concatenate([A[0], B[0]])
        F = A[1][:n] + [(2 * n + j, 2 * n + (j + 1) % n, (j + 1) % n, j) for j in range(n)] + [(n + j, n + (j + 1) % n, 3 * n + (j + 1) % n, 3 * n + j) for j in range(n)] + [tuple(2 * n + q for q in f) for f in B[1][n:]]
        return P, F, [c] * len(F)
    return OLD["tube"](L, r, n, c, caps, ref)


def box(x0, x1, y0, y1, z0, z1, c, inside=False, drop=()):
    s = min(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
    if inside or s < 0.04:
        return OLD["box"](x0, x1, y0, y1, z0, z1, c, inside, drop)
    e, lo, hi = min(0.030, 0.24 * s), np.minimum((x0, y0, z0), (x1, y1, z1)), np.maximum((x0, y0, z0), (x1, y1, z1))
    P, F, at = [], [], {}
    name = {(0, -1): "l", (0, 1): "r", (1, -1): "b", (1, 1): "t", (2, -1): "k", (2, 1): "f"}
    for ax in range(3):
        for sg in (-1, 1):
            u, v = [q for q in range(3) if q != ax]
            f = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3)
                p[ax] = lo[ax] if sg < 0 else hi[ax]
                p[u] = lo[u] + e if a < 0 else hi[u] - e
                p[v] = lo[v] + e if b < 0 else hi[v] - e
                k = [0, 0, 0]
                k[ax], k[u], k[v] = sg, a, b
                at[(ax, *k)] = len(P)
                f.append(len(P)), P.append(p)
            if name[(ax, sg)] not in drop:
                F.append(tuple(f))
    for u, v in ((0, 1), (0, 2), (1, 2)):
        w = 3 - u - v
        for a in (-1, 1):
            for b in (-1, 1):
                k0, k1 = [0, 0, 0], [0, 0, 0]
                k0[u] = k1[u] = a
                k0[v] = k1[v] = b
                k0[w], k1[w] = -1, 1
                if name[(u, a)] in drop and name[(v, b)] in drop:
                    continue
                F.append((at[(u, *k0)], at[(u, *k1)], at[(v, *k1)], at[(v, *k0)]))
    for a in (-1, 1):
        for b in (-1, 1):
            for d in (-1, 1):
                F.append((at[(0, a, b, d)], at[(1, a, b, d)], at[(2, a, b, d)]))
    P = np.array(P)
    m = (lo + hi) / 2
    G = []
    for f in F:
        q = P[list(f)]
        G.append(f if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - m) > 0 else f[::-1])
    return P, G, [c] * len(G)


def on(x, a, out=0.0):
    """a place on the hull: x and the angle round it"""
    L = np.array(HULL[0])
    L = L[np.argsort(L[:, 0])]
    b, t, w, n = (float(np.interp(x, L[:, 0], L[:, i])) for i in (1, 2, 3, 4))
    f = lambda a: np.array((x, (b + t) / 2 + (t - b) / 2 * math.copysign(abs(math.sin(a)) ** (2 / n), math.sin(a)), CZ + w * math.copysign(abs(math.cos(a)) ** (2 / n), math.cos(a))))
    p, q = f(a), f(a + 0.01) - f(a - 0.01)
    nn = np.array((0, -q[2], q[1]))
    nn = nn / (np.linalg.norm(nn) + 1e-9)
    if nn @ (p - (x, (b + t) / 2, CZ)) < 0:
        nn = -nn
    return p + nn * out, nn


def rivet(p, n, r, c):
    """a round head, 10 triangles"""
    e = np.cross(n, (1.0, 0.1, 0.2))
    e /= np.linalg.norm(e)
    f = np.cross(n, e)
    k = 5
    P = [p + r * (e * math.cos(2 * math.pi * j / k) + f * math.sin(2 * math.pi * j / k)) * s + n * h for s, h in ((1, -0.002), (0.62, 0.42 * r)) for j in range(k)]
    F = [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [tuple(k + j for j in range(k))]
    P = np.array(P)
    q = P[list(F[-1])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ n < 0:
        F = [g[::-1] for g in F]
    return P, F, [c] * len(F)


def seam(L, N, w, c):
    """a thin raised strip along points on the skin"""
    P, F = [], []
    for i, (p, n) in enumerate(zip(L, N)):
        t = L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]
        s = np.cross(n, t)
        s /= np.linalg.norm(s) + 1e-9
        P += [p + s * w - n * 0.004, p + n * 0.008, p - s * w - n * 0.004]
    for i in range(len(L) - 1):
        F += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    P = np.array(P)
    q = P[list(F[0])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ N[0] < 0:
        F = [g[::-1] for g in F]
    return P, F, [c] * len(F)


def details():
    out = []
    for x, a0, a1 in ((1.50, -2.9, -0.24), (-1.60, -2.95, 2.95), (-2.95, -3.0, 3.0), (-3.75, -3.0, 3.0), (-5.0, -3.0, 3.0), (-5.75, -3.0, 3.0)):      # ribs of the body, a row of rivets on both sides
        A = np.linspace(a0, a1, 22)
        Q = [on(x, a) for a in A]
        out.append(seam([p for p, _ in Q], [n for _, n in Q], 0.014, SEAM if x > -5.0 else WHITE * 0.6))
        for dx in (-0.055, 0.055):
            for a in np.linspace(a0 + 0.08, a1 - 0.08, 15 if x > -3 else 9):
                p, n = on(x + dx, a)
                if not (x == -1.60 and dx > 0 and -1.0 < a < 1.0):                      # (there the open door stands before it)
                    out.append(rivet(p, n, 0.014 if x > -3 else 0.011, RED * 0.8 if math.sin(a) > -0.3 else WHITE * 0.8))
    for a in (0.30, math.pi - 0.30, -0.36, math.pi + 0.36):                            # long seams down the tail
        X = np.linspace(-1.75, -4.95, 12)
        Q = [on(x, a) for x in X]
        out.append(seam([p for p, _ in Q], [n for _, n in Q], 0.010, SEAM))
    d = np.array((0, 0, 1.0))
    for x in np.arange(-2.78, -1.14, 0.18):                                            # rivets round the open door
        for y in (0.68, 1.92):
            out.append(rivet(np.array((x, y, CZ + 0.948)), d, 0.013, RED * 0.8))
    for y in np.arange(0.84, 1.80, 0.18):
        for x in (-2.80, -1.16):
            out.append(rivet(np.array((x, y, CZ + 0.948)), d, 0.013, RED * 0.8))
    for x in np.arange(H["D0"] + 0.06, H["D1"], 0.20):                                 # and along the sill
        out.append(rivet(np.array((x, H["DB"] - 0.015, CZ + 0.955)), d, 0.010, STEEL))
    out.append(tube([(-1.36, 1.06, CZ + 0.94), (-1.36, 1.06, CZ + 0.99), (-1.20, 1.06, CZ + 0.99), (-1.20, 1.06, CZ + 0.94)], 0.016, 5, STEEL))      # its handle
    for x in (-2.3, -1.7):                                                             # rollers in the rail
        out.append(tube([(x, 2.025, CZ + 0.90), (x, 2.025, CZ + 0.955)], 0.035, 8, STEEL))
    out.append(tube([(2.30, 1.86, CZ + 0.10), (2.62, 1.70, CZ + 0.34)], 0.011, 4, DARK))                                                            # wiper
    out.append(tube([(3.05, 1.06, CZ), (3.36, 1.06, CZ)], 0.013, 6, STEEL))            # the pipe that feels the wind
    out.append(tube([(-5.35, 2.17, CZ), (-3.9, 2.50, CZ), (-1.95, 2.44, CZ)], 0.007, 3, DARK, False))                                                # a wire over the tail
    for sd in (-1, 1):                                                                 # rims of the exhaust pipes
        out.append(tube([(-1.95, 2.466, CZ + sd * 0.611), (-2.00, 2.472, CZ + sd * 0.624)], 0.135, 14, STEEL))
    return out


def blades(n, r0, r1, chord, th, droop, axis, c, tip):
    """a wing profile, thinner towards the tip, a little twisted, with a cuff and a cut tip"""
    prof = [(0.50, 0.0), (0.42, 0.42), (0.20, 0.62), (-0.10, 0.52), (-0.36, 0.22), (-0.50, 0.0), (-0.30, -0.16), (0.10, -0.38), (0.38, -0.36)]
    out, m = [], len(prof)
    big = r1 > 2
    T = (0.0, 0.05, 0.12, 0.30, 0.50, 0.70, 0.88, 0.90, 0.985, 1.0) if big else (0.0, 0.12, 0.45, 0.80, 0.82, 1.0)
    for k in range(n):
        P, F, K = [], [], []
        for t in T:
            x = r0 + (r1 - r0) * t
            ch = chord * (0.55 + 0.45 * min(1, t / 0.12)) * (1 if t < 0.97 else 1 - 0.35 * (t - 0.97) / 0.03)
            tw = math.radians(11 - 9 * t) if big else math.radians(16 - 10 * t)
            for u, v in prof:
                z, y = u * ch, v * th * 1.35 * (1 - 0.35 * t)
                P.append((x, -droop * (x / r1) ** 2 + y * math.cos(tw) - z * math.sin(tw), z * math.cos(tw) + y * math.sin(tw)))
        for i in range(len(T) - 1):
            for j in range(m):
                F.append((i * m + j, i * m + (j + 1) % m, i * m + m + (j + 1) % m, i * m + m + j)), K.append(tip if T[i] >= (0.90 if big else 0.82) else c)
        F += [tuple(range(m - 1, -1, -1)), tuple((len(T) - 1) * m + j for j in range(m))]
        K += [c, tip]
        a = 2 * math.pi * k / n + 0.35
        P = np.array(P) @ np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))).T
        if axis == "z":
            P = np.stack([P[:, 0], P[:, 2], P[:, 1]], 1)
        q, mid = P[list(F[0])], P[:2 * m].mean(0)
        if np.cross(q[1] - q[0], q[2] - q[0]) @ (q.mean(0) - mid) < 0:
            F = [g[::-1] for g in F]
        out.append((P, F, K))
        if big:                                                                        # two bolts on each cuff
            R = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
            for x in (0.36, 0.62):
                out.append(rivet(R @ np.array((x, 0.05, 0.0)), np.array((0, 1.0, 0)), 0.032, TIP))
    return out


calls = [0]


def many(parts, limit=35):
    calls[0] += 1
    return OLD["many"](list(parts) + (details() if calls[0] == 1 else []), limit)


H.update(loft=loft, tube=tube, box=box, many=many, UBLADES=blades)
H["build"]()
