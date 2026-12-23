"""The rescue helicopter for ULTRA: today's script (../hp3-mountain/heli.py) with finer shapes: blender -b --factory-startup -P uheli.py -- <any> <out folder>
A hull of 44 sides on soft lines, round bars, chamfered boxes, blades with a real wing profile and root cuffs, seams with rows of rivets, bolts, hinges, handle, wiper, cable. Same nodes, sizes and places."""
import math
import os
import sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "hp3-mountain")]
import numpy as np  # noqa: E402
OUT = sys.argv[sys.argv.index("--") + 2]
src = open(os.path.join(HERE, "..", "hp3-mountain", "heli.py"), encoding="utf8").read().replace("\r", "")
src = src.replace('"helicopter.glb"', '"helicopter-u.glb"')
a = "    def blades(n, r0, r1, chord, th, droop, axis, c, tip):\n"
assert a in src and src.rstrip().endswith("\nbuild()")
src = src.replace(a, a + "        return UBLADES(n, r0, r1, chord, th, droop, axis, c, tip)\n").rstrip()[:-len("build()")]
H = {"__file__": os.path.join(HERE, "..", "hp3-mountain", "heli.py"), "__name__": "heli"}
src = src.replace("OUT = sys.argv[sys.argv.index(\"--\") + 1]", "OUT = sys.argv[sys.argv.index(\"--\") + 2]")
assert "math.sin(a) > 0 and y < 2.02" in src
src = src.replace("math.sin(a) > 0 and y < 2.02", "math.sin(a) > 0")                         # (the windscreen ends in one clean line)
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
        k = 1 if np.abs(A[i, 1:] - A[i + 1, 1:]).max() < 0.02 else 3 if A[i, 0] > -1.7 else 2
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
    return OLD["loft"](L, 36 if m == 16 else 20, colour, cz, skip, a0)


def tube(L, r, m, c, caps=True, ref=None):
    L = [np.array(q, float) for q in L]
    if m == 4 and r == 0.035:                                                          # (the coil of rope at the wall)
        return OLD["tube"](L, r, 6, c, caps, ref)
    if len(L) > 2 and r > 0.025:                                                       # bent bars: round corners
        P = [L[0]]
        for i in range(1, len(L) - 1):
            a, b = L[i] + (L[i - 1] - L[i]) * 0.30, L[i] + (L[i + 1] - L[i]) * 0.30
            P += [a, 0.25 * a + 0.5 * L[i] + 0.25 * b, b]
        L = P + [L[-1]]
    n = 24 if r > 0.2 else 16 if r > 0.1 else 10 if r > 0.045 else 7 if r > 0.02 else 5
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


def seam(L, N, w, c, h=0.008):
    """a thin raised strip along points on the skin"""
    P, F = [], []
    for i, (p, n) in enumerate(zip(L, N)):
        t = L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]
        s = np.cross(n, t)
        s /= np.linalg.norm(s) + 1e-9
        P += [p + s * w - n * 0.004, p + n * h, p - s * w - n * 0.004]
    for i in range(len(L) - 1):
        F += [(3 * i, 3 * i + 1, 3 * i + 4, 3 * i + 3), (3 * i + 1, 3 * i + 2, 3 * i + 5, 3 * i + 4)]
    P = np.array(P)
    q = P[list(F[0])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ N[0] < 0:
        F = [g[::-1] for g in F]
    return P, F, [c] * len(F)


def blades(n, r0, r1, chord, th, droop, axis, c, tip):
    """a wing profile, thinner towards the tip, a little twisted, with a cuff and a cut tip"""
    prof = [(0.50, 0.0), (0.42, 0.42), (0.20, 0.62), (-0.10, 0.52), (-0.36, 0.22), (-0.50, 0.0), (-0.30, -0.16), (0.10, -0.38), (0.38, -0.36)]
    out, m = [], len(prof)
    big = r1 > 2
    T = (0.0, 0.05, 0.12, 0.30, 0.50, 0.70, 0.88, 0.90, 0.985, 1.0) if big else (0.0, 0.15, 0.82, 1.0)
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


# ---- what one sees from 6 m (the start menu looks straight at the open door) ----
def rivet(p, n, r, c):
    """a round head: a low hill of 6 triangles (its shading makes it round)"""
    n = np.asarray(n, float)
    e = np.cross(n, (1.0, 0.1, 0.2))
    e /= np.linalg.norm(e)
    f = np.cross(n, e)
    P = np.array([p + 1.12 * r * (e * math.cos(math.pi * j / 3) + f * math.sin(math.pi * j / 3)) - n * 0.002 for j in range(6)] + [p + n * 0.52 * r])
    return P, [(j, (j + 1) % 6, 6) for j in range(6)], [c] * 6


RUBBER, INNER, LEATHER, STRAP, GREEN, SNOW = (H["hexl"](h) for h in ("#141724", "#2E3650", "#8E9ABA", "#E4571F", "#3E9C6A", "#FFFFFF"))
PADS = (H["PAD"], H["PAD"] * 0.86)
Z = CZ + 0.948                                                                         # the face of the sliding door
FRONT = np.array((0, 0, 1.0))
SIDES = 36


def at(x, y, side=1, out=0.0):
    """a place on the hull at this height, on the side of the door (1) or behind (-1)"""
    L = np.array(HULL[0])
    L = L[np.argsort(L[:, 0])]
    b, t, n = (float(np.interp(x, L[:, 0], L[:, i])) for i in (1, 2, 4))
    u = np.clip((y - (b + t) / 2) / ((t - b) / 2), -0.999, 0.999)
    a = math.asin(math.copysign(abs(u) ** (n / 2), u))
    return on(x, a if side > 0 else math.pi - a, out)


def along(pts, step=0.16):
    """points between the corners of a line"""
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        k = max(1, int(round(math.hypot(x1 - x0, y1 - y0) / step)))
        out += [(x0 + (x1 - x0) * i / k, y0 + (y1 - y0) * i / k) for i in range(k)]
    return out + [pts[-1]]


def line(pts, side=1, w=0.010, c=None, hgt=0.008, step=0.16):
    """a joint between two sheets of the hull: dark red on the red part, grey on the white belly"""
    A, out = along(pts, step), []
    for lo, hi, k in ((-9, 0.872, WHITE * 0.5), (0.872, 9, SEAM)):
        run = []
        for q in A + [None]:
            if q is not None and lo <= q[1] < hi:
                run.append(at(*q, side))
            else:
                if len(run) > 1:
                    out.append(seam([p for p, _ in run], [n for _, n in run], w, k if c is None else c, hgt))
                run = []
    return out


def rivets(pts, side=1, step=0.11, r=0.011):
    out = []
    for x, y in along(pts, step):
        p, n = at(x, y, side)
        out.append(rivet(p, n, r, (RED if y > 0.872 else WHITE) * 0.82))
    return out


def rr(x0, x1, y0, y1, r, k=3):
    """a rectangle with round corners"""
    out = []
    for cx, cy, a0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / k)), cy + r * math.sin(math.radians(a0 + 90 * i / k))) for i in range(k + 1)]
    return out


def ring(pts, r, c, n=5):
    """a closed round edge"""
    P, m, F = [], len(pts), []
    pts = [np.array(q, float) for q in pts]
    for i, q in enumerate(pts):
        t = pts[(i + 1) % m] - pts[i - 1]
        t /= np.linalg.norm(t)
        a = np.cross(t, FRONT if abs(t[2]) < 0.8 else np.array((1.0, 0, 0)))
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        P += [q + r * (a * math.cos(2 * math.pi * j / n + 0.3) + b * math.sin(2 * math.pi * j / n + 0.3)) for j in range(n)]
    for i in range(m):
        F += [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for j in range(n)]
    return np.array(P), F, [c] * len(F)


def sheet(pts, z, c):
    """a flat plate looking out of the door side"""
    P = np.array([(x, y, z) for x, y in pts])
    f = tuple(range(len(pts)))
    q = np.cross(P[1] - P[0], P[2] - P[0])[2]
    return P, [f if q > 0 else f[::-1]], [c]


def lathe(p0, d, prof, n, cols):
    """a turned part: (how far along d, radius) ..., one colour or one for every step"""
    d = np.array(d, float)
    d /= np.linalg.norm(d)
    e = np.cross(d, (0, 1.0, 0) if abs(d[1]) < 0.8 else (1.0, 0, 0))
    e /= np.linalg.norm(e)
    f = np.cross(d, e)
    P = np.array([np.array(p0) + d * t + r * (e * math.cos(2 * math.pi * j / n) + f * math.sin(2 * math.pi * j / n)) for t, r in prof for j in range(n)])
    F, K = [], []
    for i in range(len(prof) - 1):
        for j in range(n):
            F.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
            K.append(cols[i] if isinstance(cols, (list, tuple)) else cols)
    if np.linalg.norm(P[0] - P[1]) > 1e-4:
        F.append(tuple(range(n - 1, -1, -1))), K.append(K[0])
    if np.linalg.norm(P[-1] - P[-2]) > 1e-4:
        F.append(tuple((len(prof) - 1) * n + j for j in range(n))), K.append(K[-1])
    return P, F, K


def pillow(L, W, h, seed):
    """snow lying along a line: thick, soft, a little over the edge"""
    R, L = np.random.RandomState(seed), [np.array(q, float) for q in L]
    prof = [(-1.0, -0.22), (-0.98, 0.42), (-0.42, 0.96), (0.42, 0.96), (0.98, 0.42), (1.0, -0.22)]
    m, P, F = len(L), [], []
    for i, q in enumerate(L):
        t = L[min(i + 1, m - 1)] - L[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        s = np.cross((0, 1.0, 0), t)
        s /= np.linalg.norm(s)
        g = min(1.0, 0.34 + 0.5 * min(i, m - 1 - i))
        w, hh = (W[i] if np.ndim(W) else W) * g * R.uniform(0.86, 1.10), h * (g ** 0.7) * R.uniform(0.72, 1.18)
        P += [q + s * (a * w) + np.array((0, 1.0, 0)) * (b * hh) for a, b in prof]
    n = len(prof)
    for i in range(m - 1):
        F += [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for j in range(n - 1)]
    F += [tuple(range(n - 1, -1, -1)), tuple((m - 1) * n + j for j in range(n))]
    P = np.array(P)
    q = P[list(F[2])]
    if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
        F = [f[::-1] for f in F]
    return P, F, [SNOW] * len(F)


def strap(L, w, c):
    """a flat band on the front"""
    P, F = [], []
    L = [np.array(q, float) for q in L]
    for i, q in enumerate(L):
        t = L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]
        s = np.cross(FRONT, t)
        s /= np.linalg.norm(s) + 1e-9
        n = np.cross(t, s)
        n /= np.linalg.norm(n) + 1e-9
        P += [q + s * w, q + s * w * 0.8 + n * 0.007, q - s * w * 0.8 + n * 0.007, q - s * w]
    for i in range(len(L) - 1):
        F += [(4 * i + j, 4 * i + j + 1, 4 * i + 5 + j, 4 * i + 4 + j) for j in range(3)]
    P = np.array(P)
    q = P[list(F[1])]
    if np.cross(q[1] - q[0], q[2] - q[0]) @ (FRONT + (0, 0.2, 0)) < 0:
        F = [f[::-1] for f in F]
    return P, F, [c] * len(F)


def seats():
    out, DB = [], H["DB"]
    zf = CZ - 0.10                                                                     # the front edge of the cushions
    for i, x in enumerate((-0.72, -0.10, 0.52)):
        out.append(OLD["box"](x - 0.25, x + 0.25, DB - 0.02, 0.70, CZ - 0.54, zf - 0.08, INNER, drop=("b", "k")))                                              # the foot
        out += [tube([(x + e, DB, zf - 0.03), (x + e, 0.86, zf - 0.03)], 0.016, 5, STEEL, False) for e in (-0.22, 0.22)]
        out += [OLD["box"](x - 0.26, x + 0.26, 0.84, 0.90, CZ - 0.58, zf, STEEL, drop=("k", "t")), box(x - 0.165, x + 0.165, 0.90, 0.995, CZ - 0.56, zf + 0.02, PADS[i % 2], drop=("b", "k"))]
        out += [box(x + e - 0.05, x + e + 0.05, 0.90, 1.035, CZ - 0.56, zf + 0.03, LEATHER, drop=("b", "k")) for e in (-0.212, 0.212)]                # cushion with two side rolls
        for y0, y1 in ((1.02, 1.19), (1.20, 1.37), (1.38, 1.55)):                      # back in three quilted fields
            out.append(box(x - 0.150, x + 0.150, y0, y1, CZ - 0.60, CZ - 0.435, PADS[i % 2], drop=("k",)))
        out += [box(x + e - 0.05, x + e + 0.05, 1.00, 1.56, CZ - 0.60, CZ - 0.395, LEATHER, drop=("b", "k")) for e in (-0.202, 0.202)]
        out += [tube([(x + e, 1.54, CZ - 0.52), (x + e, 1.62, CZ - 0.52)], 0.011, 5, STEEL, False) for e in (-0.06, 0.06)]
        out.append(box(x - 0.135, x + 0.135, 1.60, 1.755, CZ - 0.585, CZ - 0.465, SEAT))                                                              # head rest
        b = np.array((x, 1.13, CZ - 0.405))                                            # the belts: two over the shoulders, two over the lap, one round buckle
        for e in (-1, 1):
            out.append(strap([(x + e * 0.10, 1.57, CZ - 0.47), (x + e * 0.095, 1.50, CZ - 0.412), (x + e * 0.075, 1.30, CZ - 0.405), b + (e * 0.02, 0.02, 0)], 0.024, STRAP))
            out.append(strap([(x + e * 0.24, 1.00, CZ - 0.37), (x + e * 0.13, 1.05, CZ - 0.385), b + (e * 0.02, -0.01, 0)], 0.024, STRAP))
        out.append(lathe(b - (0, 0, 0.005), FRONT, [(0, 0.044), (0.022, 0.044), (0.030, 0.034), (0.030, 0.0)], 8, [STEEL, TIP, TIP]))
        hx = x + (-0.01, 0.012, -0.015)[i]                                             # a headset over the head rest
        out.append(tube([(hx + 0.165 * math.cos(t), 1.655 + 0.150 * math.sin(t), CZ - 0.50) for t in np.linspace(0.05, math.pi - 0.05, 7)], 0.013, 4, RUBBER, False))
        for e in (-1, 1):
            out.append(lathe((hx + e * 0.142, 1.635, CZ - 0.50), (e, 0, 0), [(0, 0.052), (0.045, 0.055), (0.062, 0.036), (0.062, 0.0)], 8, [RUBBER, TIP, TIP]))
        out.append(tube([(hx + 0.17, 1.62, CZ - 0.46), (hx + 0.13, 1.575, CZ - 0.42), (hx + 0.05, 1.565, CZ - 0.40)], 0.008, 4, RUBBER))              # its microphone
    return out


def cabin():
    out, D0, D1, DB = [], H["D0"], H["D1"], H["DB"]
    for x in (-0.41, 0.21, 0.76):                                                      # rubber round the small windows behind
        out.append(ring([(p, q, CZ - 0.606) for p, q in rr(x - 0.135, x + 0.135, 1.275, 1.865, 0.05, 2)], 0.016, RUBBER, 4))
    for x in np.arange(D0 + 0.10, D1, 0.21):                                           # grooves of the floor
        out.append(box(x - 0.015, x + 0.015, DB - 0.05, DB - 0.034, CZ - 0.05, CZ + 0.76, INNER * 1.7, drop=("b", "k", "f", "l", "r")))
    # a net under the ceiling with rolled blankets
    zn, yn, rn = CZ - 0.20, 1.862, 0.105
    for x, l, r, c in ((-0.74, 0.40, 0.070, STRAP), (-0.24, 0.44, 0.078, GREEN), (0.26, 0.38, 0.068, PADS[0]), (0.64, 0.26, 0.080, TIP)):
        out.append(lathe((x - l / 2, yn, zn), (1, 0, 0), [(0, 0.3 * r), (0.004, 0.75 * r), (0.03, r), (l - 0.03, r), (l - 0.004, 0.75 * r), (l, 0.3 * r)], 9, c))
        for e in (-0.28, 0.28):
            out.append(lathe((x + e * l - 0.012, yn, zn), (1, 0, 0), [(0, r + 0.006), (0.024, r + 0.006)], 9, RUBBER))
    for k in range(5):                                                                 # (its threads run round below the rolls)
        a = math.radians(-168 + 39 * k)
        out.append(tube([(D0 + 0.02, yn + rn * math.sin(a), zn + rn * math.cos(a)), (D1 - 0.02, yn + rn * math.sin(a), zn + rn * math.cos(a))], 0.0055, 3, WHITE, False))
    for x in np.linspace(D0 + 0.06, D1 - 0.06, 12):
        out.append(tube([(x, yn + rn * math.sin(a), zn + rn * math.cos(a)) for a in np.radians((-190, -125, -60, 10))], 0.0055, 3, WHITE, False))
    # two bags for the rescue on the floor
    for x0, x1, y1, z0, z1, c in ((0.42, 0.80, 0.86, CZ + 0.20, CZ + 0.52, STRAP), (-0.96, -0.66, 0.82, CZ + 0.18, CZ + 0.46, GREEN)):
        out.append(box(x0, x1, DB - 0.02, y1, z0, z1, c, drop=("b",)))
        out.append(box(x0 + 0.05, x1 - 0.05, DB + 0.05, y1 - 0.09, z1 - 0.01, z1 + 0.035, c * 0.8, drop=("k",)))
        for u in (0.24, 0.76):
            x = x0 + (x1 - x0) * u
            out.append(strap([(x, DB, z1 + 0.040), (x, y1 - 0.05, z1 + 0.040), (x, y1 + 0.006, z1 - 0.03)], 0.016, RUBBER))
        m, z = (x0 + x1) / 2, (z0 + z1) / 2
        out.append(tube([(m - 0.07, y1, z), (m - 0.05, y1 + 0.055, z), (m + 0.05, y1 + 0.055, z), (m + 0.07, y1, z)], 0.013, 5, RUBBER))
    out.append(lathe((D1 + 0.005, 1.02, CZ + 0.30), (0, 1, 0), [(0, 0.05), (0.01, 0.06), (0.30, 0.06), (0.35, 0.03), (0.37, 0.03), (0.40, 0.0)], 9, [RED, RED, RED, STEEL, RUBBER]))      # a fire bottle at the wall
    return out


def doorway():
    out, D0, D1, DB, DT = [], H["D0"], H["D1"], H["DB"], H["DT"]
    out.append(ring([(p, q, Z + 0.004) for p, q in rr(D0 + 0.012, D1 - 0.012, DB + 0.022, DT - 0.008, 0.09, 3)], 0.017, RUBBER, 5))                    # the rubber round the opening
    for x in (D0 - 0.024, D1 + 0.024):                                                 # bolts of the frame
        for y in np.arange(DB + 0.10, DT, 0.145):
            out.append(rivet(np.array((x, y, Z)), FRONT, 0.014, STEEL))
    a, b = D0 - 0.02, D1 + 0.02                                                        # the sill: dark stripes across it, a grip on top
    for x in np.arange(a + 0.04, b - 0.09, 0.115):
        P = np.array([(x, DB - 0.040, Z + 0.0105), (x + 0.05, DB - 0.040, Z + 0.0105), (x + 0.085, DB + 0.010, Z + 0.0105), (x + 0.035, DB + 0.010, Z + 0.0105)])
        out.append((P, [(0, 1, 2, 3)], [RUBBER]))
    out += [box(x, x + 0.03, DB + 0.014, DB + 0.022, CZ + 0.79, CZ + 0.94, RUBBER, drop=("b", "k")) for x in np.arange(a + 0.05, b - 0.04, 0.115)]
    # the sliding door: window in rubber, pressed ribs, a handle in its pocket, a small pane that slides
    out.append(ring([(p, q, Z + 0.010) for p, q in rr(-2.63, -1.33, 1.23, 1.85, 0.085, 4)], 0.024, RUBBER, 5))
    out += [box(-2.005, -1.975, 1.25, 1.83, Z + 0.008, Z + 0.020, RUBBER, drop=("k", "b", "t")), box(-1.93, -1.85, 1.50, 1.53, Z + 0.010, Z + 0.026, STEEL, drop=("k",))]
    for y in (0.725, 0.805, 1.135):
        out.append(ring([(p, q, Z) for p, q in rr(-2.68, -1.50 if y > 1 else -1.28, y - 0.017, y + 0.017, 0.016, 2)], 0.010, RED * 0.88, 4))
    out.append(sheet(rr(-1.39, -1.16, 1.075, 1.205, 0.03, 2), Z + 0.004, RUBBER))
    out.append(ring([(p, q, Z + 0.004) for p, q in rr(-1.39, -1.16, 1.075, 1.205, 0.03, 2)], 0.009, STEEL, 4))
    out.append(tube([(-1.36, 1.14, Z), (-1.345, 1.14, Z + 0.024), (-1.205, 1.14, Z + 0.024), (-1.19, 1.14, Z)], 0.013, 6, TIP))
    out += [box(-2.84, -2.80, 0.63, 1.97, Z - 0.002, Z + 0.008, RED * 0.8, drop=("k",)), box(-1.16, -1.12, 0.63, 1.97, Z - 0.002, Z + 0.008, RED * 0.8, drop=("k",))]
    for x in (-2.755, -1.195):
        for y in np.arange(0.70, 1.95, 0.135):
            if not (x > -2 and 1.05 < y < 1.24) and not 0.89 < y < 1.06:
                out.append(rivet(np.array((x, y, Z)), FRONT, 0.0125, RED * 0.8))
    for x in np.arange(-2.65, -1.25, 0.14):
        out += [rivet(np.array((x, y, Z)), FRONT, 0.0125, RED * 0.8) for y in (0.655, 1.925)]
    for x in (-2.45, -1.52):                                                           # wagons of the door in its rail, stops at both ends of the rail
        out.append(box(x - 0.09, x + 0.09, 1.955, 1.995, Z - 0.004, Z + 0.016, STEEL, drop=("k",)))
        out += [tube([(x + e, 2.022, Z - 0.030), (x + e, 2.022, Z + 0.012)], 0.027, 8, TIP) for e in (-0.045, 0.045)]
    out += [box(x - 0.02, x + 0.02, 1.985, 2.062, CZ + 0.79, Z - 0.004, TIP, drop=("k",)) for x in (-2.95, 0.90)]
    for x in np.arange(-0.90, 0.80, 0.21):
        out.append(rivet(np.array((x, 2.025, CZ + 0.930)), FRONT, 0.012, STEEL))
    out.append(box(-2.88, -1.06, 0.584, 0.616, CZ + 0.86, CZ + 0.938, RUBBER, drop=("k",)))                                                           # the lower rail
    out.append(tube([(D1 + 0.10, 1.05, Z - 0.006), (D1 + 0.10, 1.07, Z + 0.026), (D1 + 0.10, 1.63, Z + 0.026), (D1 + 0.10, 1.65, Z - 0.006)], 0.016, 6, TIP))      # a long handle to climb in
    return out


def cockpit():
    out, k6 = [], 5 * 2 * math.pi / SIDES

    def run(Q, w, c, h=0.012):
        out.append(seam([p for p, _ in Q], [n for _, n in Q], w, c, h))
    for sd in (1, -1):
        f = (lambda a: a) if sd > 0 else (lambda a: math.pi - a)
        run([on(x, f(0.0)) for x in list(np.linspace(0.945, 2.66, 13 if sd > 0 else 8)) + [2.82, 2.94]], 0.020, RUBBER)                               # rubber under the glass
        run([on(x, f(k6)) for x in np.linspace(0.945, 1.50, 4)], 0.018, RUBBER)
        run([on(0.945, f(a)) for a in np.linspace(0, k6, 5)], 0.018, RUBBER)
        run([on(1.50, f(a)) for a in np.linspace(0, k6, 5)], 0.030, RED * 0.92, 0.016)                                                               # the post between door and windscreen
        run([on(1.50, f(a)) for a in np.linspace(k6, math.pi / 2, 7)], 0.022, RUBBER)
        out.extend(line([(1.94, 1.235), (1.93, 0.80), (1.84, 0.60), (1.06, 0.58), (0.985, 0.66), (0.985, 1.235)], sd, 0.010))                          # the door of the pilot
        if sd < 0:
            continue
        out.extend(rivets([(1.99, 1.20), (1.98, 0.80), (1.90, 0.62)], 1, 0.105))
        for y in (0.78, 1.10):                                                         # hinges, a handle
            p, n = at(1.965, y)
            out.append(tube([p + n * 0.012 - (0, 0.045, 0), p + n * 0.012 + (0, 0.045, 0)], 0.017, 6, STEEL))
        p, n = at(1.10, 1.12)
        out.append(lathe(p - n * 0.006, n, [(0, 0.055), (0.012, 0.055), (0.016, 0.046), (0.010, 0.040), (0.010, 0.0)], 10, [STEEL, STEEL, RUBBER, RUBBER]))
        out.append(tube([p + n * 0.020 - (0.045, 0, 0), p + n * 0.020 + (0.075, 0, 0)], 0.012, 5, TIP))
        out.extend(line([(2.30, 0.98), (2.30, 0.78), (2.60, 0.80), (2.60, 1.00), (2.30, 0.98)], 1, 0.007))                                             # a small lid in the nose with four screws
        for q in ((2.34, 0.945), (2.34, 0.82), (2.56, 0.835), (2.56, 0.965)):
            p, n = at(*q)
            out.append(rivet(p, n, 0.013, STEEL))
        p, n = at(1.72, 0.70)                                                          # a green light on the right side, as every aircraft has
        out.append(lathe(p - n * 0.01, n, [(0, 0.045), (0.018, 0.045), (0.022, 0.034), (0.045, 0.026), (0.056, 0.0)], 9, [STEEL, STEEL, GREEN, GREEN]))
    for a0, a1 in ((0.10, 0.36), (-0.36, -0.10)):                                      # two wipers
        out.append(tube([(2.36, 1.835, CZ + a0 * 0.4), (2.70, 1.600, CZ + (a0 + a1) * 0.62)], 0.011, 4, RUBBER))
        out.append(tube([(2.50, 1.752, CZ + (a0 + a1) * 0.30), (2.83, 1.475, CZ + (a0 + a1) * 0.76)], 0.009, 4, STEEL))
    out.append(tube([(3.05, 1.06, CZ), (3.36, 1.06, CZ)], 0.013, 6, STEEL))            # the pipe that feels the wind
    out.append(box(1.95, 2.15, 0.28, 0.47, CZ - 0.012, CZ + 0.012, WHITE * 0.9, drop=("t",)))                                                          # an aerial under the belly
    return out


def body():
    out = []
    for x, a0, a1, back in ((1.50, -1.5, -0.24, 0), (-1.60, -1.5, 1.35, 1), (-2.95, -1.5, 1.45, 1), (-3.75, -1.5, 1.5, 1), (-5.0, -1.5, 1.5, 0)):      # ribs of the body with rivets; plain on the side nobody sees
        for u0, u1, c in ((a0, -0.305, WHITE * 0.55), (-0.305, a1, SEAM)):
            if u1 - u0 > 0.05:
                Q = [on(x, a) for a in np.linspace(u0, min(u1, a1), max(3, int((u1 - u0) * 6)))]
                out.append(seam([p for p, _ in Q], [n for _, n in Q], 0.012, c if x > -5.0 else WHITE * 0.6))
        if back:
            Q = [on(x, a) for a in np.linspace(math.pi - a1, math.pi + 0.3, 7)]
            out.append(seam([p for p, _ in Q], [n for _, n in Q], 0.012, SEAM))
        for dx in (-0.050, 0.050):
            for a in np.linspace(-0.85, a1 - 0.08, 11 if x > -3 else 8):
                if x == -1.60 or (x == 1.50 and a > -0.1):                             # (there stands the open door, there is the glass)
                    continue
                p, n = on(x + dx, a)
                out.append(rivet(p, n, 0.0125 if x > -3 else 0.010, RED * 0.8 if math.sin(a) > -0.3 else WHITE * 0.8))
    for a in (0.30, -0.36, math.pi - 0.30):                                            # long joints down the tail
        Q = [on(x, a) for x in np.linspace(-2.95, -4.95, 7)]
        out.append(seam([p for p, _ in Q], [n for _, n in Q], 0.009, SEAM if a > -0.3 else WHITE * 0.55))
    out.extend(line([(-3.10, 1.52), (-3.10, 1.80), (-3.60, 1.84), (-3.60, 1.58), (-3.10, 1.52)], 1, 0.007))                                            # a lid with screws in the tail
    for q in ((-3.14, 1.57), (-3.14, 1.76), (-3.56, 1.80), (-3.56, 1.63)):
        p, n = at(*q)
        out.append(rivet(p, n, 0.013, STEEL))

    # the engine house: joints, latches, a grille, the ring of the air inlet
    def top(x):
        return float(np.interp(x, (-2.7, -1.9, -1.0, 0.0, 0.75, 1.12), (0.20, 0.40, 0.52, 0.56, 0.50, 0.30)))
    for x in (-1.25, 0.95):
        out.append(tube([(x, y, CZ + top(x) * w + 0.004) for y, w in ((2.06, 0.92), (2.20, 1.0), (2.34, 0.985), (2.46, 0.90))], 0.010, 4, SEAM, False))
    for x in (-1.10, -0.88):
        out.append(box(x - 0.03, x + 0.03, 2.13, 2.16, CZ + top(x) - 0.02, CZ + top(x) + 0.018, STEEL, drop=("k",)))
    out.append(ring([(p, q, CZ + 0.602) for p, q in rr(0.235, 0.665, 2.165, 2.425, 0.05, 2)], 0.018, STEEL, 5))
    out += [box(x, x + 0.012, 2.185, 2.405, CZ + 0.598, CZ + 0.610, STEEL * 1.5, drop=("k", "b", "t")) for x in np.arange(0.30, 0.64, 0.055)]
    out += [box(0.25, 0.65, y, y + 0.012, CZ + 0.598, CZ + 0.608, STEEL * 1.5, drop=("k", "l", "r")) for y in np.arange(2.225, 2.40, 0.055)]
    for sd in (-1, 1):                                                                 # rims of the exhaust pipes
        out.append(tube([(-1.95, 2.466, CZ + sd * 0.611), (-2.00, 2.472, CZ + sd * 0.624)], 0.135, 14, STEEL))
    out.append(tube([(-5.35, 2.17, CZ), (-3.9, 2.50, CZ), (-1.95, 2.44, CZ)], 0.007, 3, RUBBER, False))                                               # a wire over the tail
    # the winch: two flanges, the wound rope, its motor, a hook with a weight
    z = CZ + 1.04
    out.append(lathe((0.385, 2.31, z), (1, 0, 0), [(0, 0.0), (0, 0.145), (0.03, 0.145), (0.03, 0.10)] + [(0.045 + 0.024 * k, 0.108 + 0.012 * (k % 2)) for k in range(9)] + [(0.285, 0.10), (0.285, 0.145), (0.315, 0.145), (0.315, 0.0)], 12, [TIP] * 3 + [DARK] * 10 + [TIP] * 4))
    out.append(lathe((0.70, 2.31, z), (1, 0, 0), [(0, 0.0), (0, 0.085), (0.15, 0.085), (0.17, 0.06), (0.17, 0.0)], 10, STEEL))
    out.append(lathe((0.55, 2.000, z), (0, 1, 0), [(0, 0.0), (0.005, 0.03), (0.03, 0.045), (0.07, 0.045), (0.10, 0.012)], 9, [TIP, TIP, STRAP, STRAP]))
    out.append(tube([(0.55, 2.00, z), (0.55, 1.955, z), (0.575, 1.915, z), (0.605, 1.935, z), (0.60, 1.965, z)], 0.0115, 5, STEEL))
    return out


def snow():
    out, zf, zb = [], 0.1, 2 * CZ - 0.1

    def R(x0, x1, n, y, z):
        return [(x, y(x) if callable(y) else y, z) for x in np.linspace(x0, x1, n)]

    def roof(x):
        return float(np.interp(x, (-1.9, -1.0, 0.0, 0.75), (2.42, 2.62, 2.66, 2.48))) - 0.012

    def tail(x):
        return float(np.interp(x, (-5.0, -3.75, -2.95), (2.15, 2.11, 2.13)))

    def tip(x):
        return float(np.interp(x, (2.45, 2.75, 3.0), (-0.006, 0.066, 0.300)))
    out.append(pillow(R(-2.90, -1.30, 10, 2.055, CZ + 0.855), 0.105, 0.125, 1))        # on the rail over the door, hanging a little over it
    out.append(pillow(R(-1.05, 0.30, 8, 2.055, CZ + 0.855), 0.098, 0.105, 2))
    out.append(pillow(R(0.98, 1.44, 5, 2.075, CZ + 0.66), 0.170, 0.085, 3))
    out.append(pillow(R(-1.85, -0.20, 8, roof, CZ + 0.03), [0.16, 0.22, 0.28, 0.31, 0.32, 0.31, 0.28, 0.22], 0.085, 4))
    for x, h in ((-2.74, 0.10), (-2.62, 0.17), (-2.53, 0.08), (-2.05, 0.12), (-1.97, 0.07), (-1.42, 0.09), (-0.80, 0.07), (-0.30, 0.09), (-0.22, 0.05)):      # small icicles
        P = np.array([(x + 0.016 * math.cos(q), 2.050, CZ + 0.950 + 0.012 * math.sin(q)) for q in (0.5, 2.6, 4.7)] + [(x, 2.050 - h, CZ + 0.952)])
        out.append((P, [(j, (j + 1) % 3, 3)[::1 if x > 9 else -1] for j in range(3)], [SNOW] * 3))
    out.append(pillow(R(0.34, 0.80, 5, roof, CZ - 0.02), 0.26, 0.060, 5))
    out.append(pillow(R(-4.60, -3.98, 5, tail, CZ), 0.090, 0.050, 6))
    out.append(pillow(R(-3.80, -2.80, 6, tail, CZ), 0.125, 0.060, 7))
    out.append(pillow([(-5.50, 2.02, z) for z in np.linspace(CZ + 0.14, CZ + 0.86, 5)], 0.19, 0.065, 8))
    out.append(pillow([(-5.50, 2.02, z) for z in np.linspace(CZ - 0.86, CZ - 0.14, 5)], 0.19, 0.065, 9))
    for z, s in ((zf, 10), (zb, 11)):
        out.append(pillow(R(2.46, 2.86, 5, tip, z), 0.062, 0.050, s))
        out.append(pillow(R(-2.58, -2.44 if z > 0 else -1.5, 4 if z > 0 else 7, -0.006, z), 0.062, 0.045, s + 4))
    out.append(pillow(R(-0.9, 1.05, 6, -0.006, zb), 0.066, 0.048, 17))
    for x, s in ((-1.35, 20), (1.30, 21)):                                             # on the bows between the skids
        out.append(pillow([(x, y, z) for y, z in ((0.300, -0.20), (0.375, -0.34), (0.455, -0.50), (0.490, -0.62))], 0.052, 0.040, s))
    return out


def skid_parts():
    out, zf, zb = [], 0.1, 2 * CZ - 0.1
    out.append(box(-2.42, 2.40, -0.034, -0.004, zf - 0.105, zf + 0.105, STEEL * 1.25, drop=("b",)))                                                                # the board they stand on: grip stripes across it, bolts at its edge
    out += [box(x - 0.022, x + 0.022, -0.006, 0.001, zf - 0.088, zf + 0.088, RUBBER, drop=("b", "l", "r")) for x in np.arange(-2.32, 2.36, 0.155)]
    out += [rivet(np.array((x, -0.019, zf + 0.105)), FRONT, 0.0105, TIP) for x in np.arange(-2.27, 2.36, 0.26)]
    for z in (zf, zb):
        for x in (-1.35, 1.30):                                                        # clamps where the bows hold the skids
            out.append(tube([(x - 0.11, -0.085, z), (x + 0.11, -0.085, z)], 0.080, 12, DARK))
            if z == zf:
                out += [rivet(np.array((x + e, -0.085, z + 0.080)), FRONT, 0.016, TIP) for e in (-0.075, 0.075)]
        out.append(tube([(-2.66, -0.07, z), (-2.58, -0.07, z)], 0.080, 12, RUBBER))
        out.append(tube([(2.955, 0.198, z), (3.012, 0.252, z)], 0.080, 12, RUBBER))
    for x in (-1.35, 1.30):                                                            # a sleeve on each bow and the plate at the belly
        out.append(tube([(x, 0.245, -0.215), (x, 0.310, -0.350)], 0.064, 10, DARK))
        out.append(box(x - 0.13, x + 0.13, 0.405, 0.475, CZ - 0.55, CZ + 0.62, STEEL * 0.8, drop=("t",)))
        out += [rivet(np.array((x + e, 0.44, CZ + 0.62)), FRONT, 0.015, TIP) for e in (-0.09, 0.09)]
    out.append(lathe((2.27, 0.560, CZ), (0.14, -0.06, 0), [(0, 0.05), (0.02, 0.12), (0.10, 0.158), (0.225, 0.158), (0.235, 0.140), (0.215, 0.128)], 16, [DARK, DARK, DARK, STEEL * 1.4, STEEL * 1.4]))      # the house of the landing light
    p = np.array((1.62, 0.36, CZ + 0.50))                                              # a search light under the cabin
    out.append(tube([(1.62, 0.47, CZ + 0.50), (1.62, 0.36, CZ + 0.50)], 0.030, 8, DARK, False))
    out.append(lathe(p - (0.06, -0.02, 0.09), (0.55, -0.15, 0.80), [(0, 0.03), (0.015, 0.075), (0.07, 0.10), (0.17, 0.10), (0.178, 0.088), (0.162, 0.082)], 12, [DARK, DARK, DARK, TIP, TIP]))
    return out


def lamps():
    d = np.array((0.14, -0.06, 0)) / math.hypot(0.14, 0.06)
    warm, cool = H["hexl"]("#FFE2A0"), H["hexl"]("#FFF6DC")
    e = np.array((0.55, -0.15, 0.80)) / np.linalg.norm((0.55, -0.15, 0.80))
    p = np.array((1.62, 0.36, CZ + 0.50)) - (0.06, -0.02, 0.09)
    return [lathe(np.array((2.27, 0.560, CZ)) + d * 0.205, d, [(0, 0.130), (0.012, 0.126), (0.030, 0.085), (0.038, 0.045), (0.041, 0.0)], 16, [warm, warm, cool, cool]),
            lathe(p + e * 0.155, e, [(0, 0.084), (0.012, 0.078), (0.026, 0.045), (0.031, 0.0)], 12, [warm, cool, cool])]


def head():
    """the head of the rotor from below: bolts, rods with round ends, dampers"""
    out = []
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.35
        T = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a))))
        for x in (0.30, 0.52, 0.70):
            out.append(rivet(T @ np.array((x, -0.055, 0.0)), np.array((0, -1.0, 0)), 0.026, TIP))
        P, F, K = lathe((0.17, -0.02, 0.16), (1, 0, -0.10), [(0, 0.0), (0, 0.036), (0.20, 0.036), (0.21, 0.020), (0.40, 0.020), (0.40, 0.0)], 7, [RED, RED, RED, STEEL * 1.4, STEEL * 1.4])
        out.append((P @ T.T, F, K))
        b = 2 * math.pi * k / 4 + 0.75
        for r, y in ((0.20, -0.40), (0.32, -0.04)):
            out.append(lathe((r * math.cos(b), y - 0.034, r * math.sin(b)), (0, 1, 0), [(0, 0.0), (0.010, 0.030), (0.034, 0.040), (0.058, 0.030), (0.068, 0.0)], 6, STEEL * 1.4))
    out.append(lathe((0, -0.56, 0), (0, 1, 0), [(0, 0.10), (0.02, 0.17), (0.06, 0.17), (0.08, 0.10)], 14, STEEL))
    return out


calls = [0]


def many(parts, limit=35):
    calls[0] += 1
    parts, k = list(parts), calls[0]
    if k == 1:                                                                         # the body: finer seats, the plain landing lamp and winch go
        assert len(parts) == 53, len(parts)
        parts = parts[:2] + parts[17:27] + parts[28:29] + parts[30:] + seats() + cabin() + doorway() + cockpit() + body()
    elif k == 2:
        parts += skid_parts()
    elif k == 3:
        parts = parts[1:] + lamps()
    elif k == 4:
        parts += head()
    if "-v" in sys.argv:
        if k == 1:
            for n, g in dict(seats=seats, cabin=cabin, doorway=doorway, cockpit=cockpit, body=body).items():
                print("  ", n, sum(len(f) - 2 for q in g() for f in q[1]))
            print("   old", sum(len(f) - 2 for q in parts[:36] for f in q[1]))
        for n, c in sorted(((sum(len(f) - 2 for f in q[1]), i) for i, q in enumerate(parts)), reverse=True)[:12]:
            print("   call", k, "part", c, "of", len(parts), "triangles", n)
    return OLD["many"](parts, limit)


# today's body for the distance
FAR = {}
MW = H["M"].write_glb
o = open(os.path.join(HERE, "..", "hp3-mountain", "heli.py"), encoding="utf8").read().replace("\r", "")
G = {"__file__": H["__file__"], "__name__": "heli"}
H["M"].write_glb = lambda path, nodes, mats: FAR.update(nodes[0])
exec(compile(o, "heli.py", "exec"), G)


def write(path, nodes, mats):
    b = nodes[0]
    b["mesh"].append(("M_ToySnow", OLD["many"](snow(), 70)))
    MW(path, [b, dict(name="helicopter_LOD1", mesh=FAR["mesh"])], {**mats, "M_ToySnow": {}})


H["M"].write_glb = write
H.update(loft=loft, tube=tube, box=box, many=many, UBLADES=blades)
H["build"]()
