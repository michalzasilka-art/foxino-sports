"""start_rock.py: the terraces beside the steep start (set rock-start, COURSE.json version 3), Blender B. No bpy up here: layouts.py reads the levels too.

Five steps left, four right, each a lawn with a grass lip over a wall of round stones; between them the slab he rides on (built by the code).
A lawn begins 0.2 to 0.5 m over the slab, climbs gently outwards like the hill there and comes out of the hill at its back. Own space like every piece: x right (d), y along the ride (s - 13), z up from the slab at s 13.
"""
import math
import random

RIDE = (0.00, 0.00, 0.00, 0.00, -0.04, -0.28, -0.76, -1.35, -1.95, -2.55, -3.15, -3.75, -4.35, -4.95, -5.55, -6.15, -6.75, -7.35, -7.95, -8.55, -9.15,
        -9.73, -10.27, -10.76, -11.20, -11.58, -11.89, -12.14, -12.34, -12.48, -12.60, -12.69, -12.78, -12.87, -12.96, -13.04, -13.13)      # the slab over the start's platform, s -4, -3, ... 32 (sets_qa.py compares it)
# the hill beside the slab as the code builds it (Course.ground over the platform), rows s -4, -2, ... 30, columns GD metres from the middle (sets_qa.py compares it)
GD = (2.8, 4.0, 5.5, 7.0, 8.5, 10.0, 12.0, 14.0, 17.0)
GROUND_LEFT = (
    (0.00, 0.00, 0.00, 0.03, 0.07, 0.11, 0.19, 0.27, 0.44),
    (0.00, 0.02, 0.04, 0.09, 0.14, 0.20, 0.28, 0.37, 0.55),
    (-0.04, 0.10, 0.27, 0.42, 0.58, 0.72, 0.87, 1.01, 1.22),
    (-0.74, -0.44, -0.06, 0.25, 0.55, 0.83, 1.05, 1.27, 1.54),
    (-1.93, -1.48, -0.91, -0.46, -0.02, 0.37, 0.66, 0.95, 1.27),
    (-3.13, -2.61, -1.96, -1.44, -0.96, -0.51, -0.19, 0.13, 0.48),
    (-4.33, -3.81, -3.17, -2.66, -2.17, -1.72, -1.39, -1.06, -0.70),
    (-5.53, -5.03, -4.41, -3.90, -3.41, -2.96, -2.60, -2.23, -1.83),
    (-6.73, -6.25, -5.65, -5.14, -4.66, -4.20, -3.80, -3.40, -2.94),
    (-7.93, -7.47, -6.89, -6.39, -5.90, -5.44, -5.00, -4.57, -4.05),
    (-9.13, -8.68, -8.13, -7.63, -7.14, -6.67, -6.21, -5.74, -5.18),
    (-10.25, -9.81, -9.26, -8.76, -8.27, -7.81, -7.33, -6.85, -6.27),
    (-11.18, -10.76, -10.23, -9.75, -9.28, -8.82, -8.35, -7.87, -7.30),
    (-11.87, -11.50, -11.02, -10.58, -10.15, -9.73, -9.27, -8.81, -8.23),
    (-12.32, -12.01, -11.62, -11.24, -10.86, -10.48, -10.04, -9.60, -9.02),
    (-12.57, -12.33, -12.03, -11.71, -11.39, -11.07, -10.65, -10.23, -9.66),
    (-12.98, -12.69, -12.36, -12.10, -11.84, -11.57, -11.17, -10.77, -10.19),
    (-13.43, -13.02, -12.67, -12.46, -12.26, -12.02, -11.64, -11.26, -10.67),
)
GROUND_RIGHT = (
    (0.00, 0.00, 0.00, 0.03, 0.07, 0.11, 0.19, 0.27, 0.44),
    (0.00, 0.02, 0.04, 0.08, 0.13, 0.19, 0.27, 0.35, 0.51),
    (-0.04, 0.09, 0.24, 0.38, 0.52, 0.64, 0.73, 0.82, 0.94),
    (-0.74, -0.46, -0.11, 0.16, 0.41, 0.64, 0.74, 0.85, 0.91),
    (-1.93, -1.51, -0.99, -0.60, -0.23, 0.09, 0.20, 0.32, 0.33),
    (-3.13, -2.65, -2.05, -1.61, -1.19, -0.83, -0.71, -0.59, -0.61),
    (-4.33, -3.86, -3.27, -2.84, -2.44, -2.09, -1.98, -1.87, -1.90),
    (-5.53, -5.08, -4.52, -4.12, -3.74, -3.42, -3.33, -3.24, -3.32),
    (-6.73, -6.31, -5.79, -5.42, -5.08, -4.79, -4.73, -4.67, -4.82),
    (-7.93, -7.54, -7.05, -6.72, -6.42, -6.16, -6.13, -6.10, -6.31),
    (-9.13, -8.76, -8.30, -8.00, -7.72, -7.49, -7.49, -7.48, -7.74),
    (-10.25, -9.89, -9.44, -9.15, -8.89, -8.67, -8.67, -8.67, -8.95),
    (-11.19, -10.84, -10.41, -10.13, -9.89, -9.68, -9.69, -9.70, -9.99),
    (-11.88, -11.57, -11.19, -10.96, -10.76, -10.59, -10.62, -10.65, -10.96),
    (-12.33, -12.08, -11.77, -11.60, -11.46, -11.35, -11.41, -11.47, -11.80),
    (-12.58, -12.40, -12.17, -12.08, -12.00, -11.96, -12.06, -12.16, -12.52),
    (-12.50, -12.51, -12.50, -12.49, -12.48, -12.52, -12.65, -12.79, -13.18),
    (-12.41, -12.66, -12.83, -12.88, -12.93, -13.02, -13.19, -13.36, -13.78),
)
MID = 13.0
X0, R0, R1 = 3.40, 1.5, 2.6                                   # inner edge of the grass, its rounded corner, the corner far out


def ride(s):
    k = max(0.0, min(len(RIDE) - 1.001, s + 4.0))
    i = int(k)
    return RIDE[i] + (RIDE[i + 1] - RIDE[i]) * (k - i)


def ground(s, d):
    """the hill's height over the platform, d < 0 = left"""
    T, a = (GROUND_LEFT if d < 0 else GROUND_RIGHT), max(GD[0], min(GD[-1], abs(d)))
    k = max(0.0, min(len(T) - 1.001, (s + 4.0) / 2))
    i, j = int(k), max(q for q in range(len(GD) - 1) if GD[q] <= a)
    u = (a - GD[j]) / (GD[j + 1] - GD[j])
    row = [T[i + e][j] + (T[i + e][j + 1] - T[i + e][j]) * u for e in (0, 1)]
    return row[0] + (row[1] - row[0]) * (k - i)


STEPS = []                                                    # side, height at the slab, climb outwards, back, front, how far out, wave
for side, fronts, outs, rises in ((-1, (5.0, 9.6, 13.8, 18.2, 25.0), (8.4, 11.6, 13.2, 12.2, 13.4), (0.14, 0.21, 0.20, 0.17, 0.17)), (1, (6.0, 11.2, 16.8, 25.6), (8.8, 12.2, 13.4, 12.4), (0.14, 0.15, 0.08, 0.06))):
    lv, back = 0.20, 1.2
    for k, (f, x1) in enumerate(zip(fronts, outs)):
        STEPS.append(dict(side=side, k=k, level=lv, rise=rises[k], back=back - 2.7, front=f, out=x1, ph=(4.7, 4.0, 5.2, 4.4, 5.5)[k] + (0.4 if side > 0 else 0.0)))
        lv, back = ride(f) + (0.50 if k < len(fronts) - 2 else 0.35), f + 1.0


def height(t, x):
    return t["level"] + t["rise"] * (x - X0)


def front(t, x):
    """where the lawn of step t ends, x metres out"""
    a, b = X0 + R0, t["out"] - R1
    s = t["front"] + 0.40 * math.sin(0.62 * (max(a, min(b, x)) - a) + t["ph"]) - 0.40 * math.sin(t["ph"])
    if x < a:
        s -= R0 - math.sqrt(max(0.0, R0 * R0 - (a - x) ** 2))
    if x > b:
        s -= R1 - math.sqrt(max(0.0, R1 * R1 - (x - b) ** 2))
    return s


def level_at(s, d, edge=0.0):
    """the lawn's height over the platform at (s, d), or None beside the terraces; edge = metres kept free from its rim"""
    best = None
    for t in STEPS:
        x = d * t["side"]
        if X0 + edge <= x <= t["out"] - edge and t["back"] <= s <= front(t, x) - edge and (best is None or height(t, x) > best):
            best = height(t, x)
    return best


def outline(t, l):
    """points along the edge of the lawn, from the back at the slab round the front to the back far out: (x, s, outward x, outward s)"""
    b0 = t["back"] + (1.6 if t["k"] else 0.0)                 # (further back it lies inside the step above)
    a, b, x1 = X0 + R0, t["out"] - R1, t["out"]
    P = []
    e = front(t, X0)
    n = (3, 1, 1)[l]
    P += [(X0, b0 + (e - b0) * i / n, -1.0, 0.0) for i in range(n)]
    m = (4, 2, 1)[l]
    P += [(a - R0 * math.cos(q), front(t, a - R0 * math.cos(q)), -math.cos(q), math.sin(q)) for q in (math.pi / 2 * i / m for i in range(m))]
    m = (5, 2, 1)[l]
    for i in range(m + 1):
        x = a + (b - a) * i / m
        g = (front(t, x + 0.01) - front(t, x - 0.01)) / 0.02 if 0 < i < m else 0.0
        P.append((x, front(t, x), -g / math.hypot(1, g), 1 / math.hypot(1, g)))
    m = (3, 2, 1)[l]
    P += [(b + R1 * math.sin(q), front(t, b + R1 * math.sin(q)), math.sin(q), math.cos(q)) for q in (math.pi / 2 * i / m for i in range(1, m + 1))]
    P += [(x1, b0, 1.0, 0.0)]
    if t["k"] == 0:                                           # the top step has a back of its own: both strips end in the corner
        P[0], P[-1] = (X0, b0, -0.8, -0.8), (x1, b0, 0.8, -0.8)
    return P, b0


def build(l, T):
    """T = Blender C's toy_lib"""
    G, V3 = T.Geo, T.V3
    g = G()
    z13 = ride(MID)
    for q, t in enumerate(STEPS):
        r = random.Random(40 + q)
        sd = t["side"]
        up = V3((-sd * t["rise"], 0.0, 1.0)).normalized()
        top = lambda x: height(t, x) - z13
        P, b0 = outline(t, l)
        at = lambda x, s, z: (sd * x, s - MID, z)
        # -- the lip: grass hangs over the stones
        lip = ((0.0, 0.0, 0.25, 1.0), (0.17, -0.15, 1.0, 0.25), (0.05, -0.44, 0.7, -0.75)) if l == 0 else ((0.0, 0.0, 0.6, 0.8), (0.10, -0.42, 1.0, -0.3)) if l == 1 else ((0.0, 0.0, 0.7, 0.7),)
        k = G()
        rows = [[k.v(at(x + ox * o, s + os * o, top(x) + dz), (sd * ox * no, os * no, nz)) for x, s, ox, os in P] for o, dz, no, nz in lip]
        for a, b in zip(rows, rows[1:]):
            k.strip(a, b, closed=False)
        if len(rows) > 1:
            h = {id(row): v for row, v in zip(rows, (0.74, 0.62, 0.30))}
            hh = {i: h[id(row)] for row in rows for i in row}
            for i, v in hh.items():
                k.M[i] = ("lime", None, None, 0.0, 1.0, v, None)
            g.add(k.look("lime", mat="M_ToyCloth_Ground"))
        # -- the lawn: from the rim back to the wall of the step above
        k = G()
        rim = [(x, s) for x, s, _, _ in P[(3, 1, 1)[l]:-1]]
        R = [[k.v(at(x, s, top(x)), up) for x, s in rim]]
        if l == 0:
            R.append([k.v(at(x, min(s - 0.25, b0 + 1.9), top(x)), up) for x, s in rim])
        R.append([k.v(at(x, min(s - 0.35, b0), top(x)), up) for x, s in rim])
        n0 = len(R)
        if t["k"] == 0:                                       # its back: the grass bends down into the clearing
            for o, dz, no, nz in ((0.17, -0.15, 1.0, 0.25), (0.05, -0.85, 1.0, 0.0))[2 * l // 3:]:
                R.append([k.v(at(x + c * o, b0 - (0.8 if c else 1.0) * o, top(x) + dz), (sd * c * no, -no, nz)) for x, c in ((x, -0.8 if i == 0 else 0.8 if i == len(rim) - 1 else 0.0) for i, (x, _) in enumerate(rim))])
        for row, v in zip(R, ((0.70, 0.62, 0.46 if t["k"] else 0.62) if l == 0 else (0.70, 0.52 if t["k"] else 0.62)) + (0.56, 0.30)[2 * l // 3:]):
            for i in row:
                k.M[i] = ("lime", None, None, 0.0, 1.0, v, None)
        for a, b in zip(R, R[1:]):
            k.strip(a, b, closed=False)
        g.add(k.look("lime", mat="M_ToyCloth_Ground"))
        # -- the wall: round stones, two layers, each stone bulges out between darker joints
        o0, d0 = lip[-1][0], lip[-1][1]
        lv = ((0.0, 0), (0.36, 1), (0.70, 2), (1.0, 3)) if l == 0 else ((0.0, 0), (0.5, 1), (1.0, 3)) if l == 1 else ((0.0, 0), (1.0, 3))
        W, O = [], []
        for f, j in lv:
            row, off = [], []
            for i, (x, s, ox, os) in enumerate(P):
                bot = min(ride(s), ride(s + 0.8)) - z13 - 0.45
                z = top(x) + d0 + (bot - top(x) - d0) * f
                u = 0.0 if j == 0 else (0.20 if (i + j) % 2 else -0.06) + r.uniform(-0.06, 0.06) if l < 2 else 0.05
                if j == 3:
                    u = 0.10
                if t["k"] == 0 and i in (0, len(P) - 1):
                    u = 0.0
                if x < X0 + 0.02:                             # beside the slab nothing comes nearer than 3.25 m
                    u = min(u, 0.06)
                off.append(u)
                row.append(V3(at(x + ox * (o0 + u), s + os * (o0 + u), z)))
            W.append(row)
            O.append(off)
        k = G()
        n, m = len(P), len(W)
        idx = []
        for j in range(m):
            row = []
            for i in range(n):
                a = W[j][min(n - 1, i + 1)] - W[j][max(0, i - 1)]
                b = W[min(m - 1, j + 1)][i] - W[max(0, j - 1)][i]
                c = a.cross(b).normalized()
                out = V3((sd * P[i][2], P[i][3], 0.0))
                c = c if c.dot(out) > 0 else -c
                v = k.v(W[j][i], c)
                k.M[v] = ("stone", None, None, 0.55 if l < 2 else 0.0, 1.0, max(0.12, min(0.95, 0.60 - 0.22 * lv[j][0] + 1.1 * O[j][i] + 0.20 * c.z)) if j else 0.30 if l < 2 else 0.62, None)
                row.append(v)
            idx.append(row)
        for a, b in zip(idx, idx[1:]):
            k.strip(a, b, closed=False)
        g.add(k.look("stone", mat="M_ToyStone"))
    low = lambda i: g.V[i].z < ground(g.V[i].y + MID, g.V[i].x) - z13 - 0.35      # what lies well inside the hill nobody sees
    keep = [i for i, f in enumerate(g.F) if not all(low(k) for k in f)]
    g.F, g.mat = [g.F[i] for i in keep], [g.mat[i] for i in keep]
    return g
