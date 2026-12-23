"""PADDLING, the mountains on both sides of the water (Blender F).
    blender -b --factory-startup -P land.py -- <out folder> [piece names, e.g. R8 R9] [join]
Everything is worked out in "straight space": s = metres along the course, a = metres from the water's edge, y = height; at the end every piece is bent along the course.
A slope = a smooth sheet of snow with three steps in it (foot, top, ledge) and solid blocks of rock that stand in groups in front of the steps; between the groups the snow runs down.
Three versions of each piece of 60 m: near (soft edges), middle, far. What no lens on the water can see is taken away (cull). Ground_L / Ground_R = the heights for the game (never drawn)."""
import json
import math
import os
import pickle
import sys
import time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import stone  # noqa: E402
from stone import wedge  # noqa: E402
from vol import noise, sst, hexl  # noqa: E402
from pdl import write_glb, join, tidy  # noqa: E402

OUT, *ONLY = sys.argv[sys.argv.index("--") + 1:]
T0 = time.time()
C = json.load(open(os.path.join(HERE, "..", "course.json")))
R_ = np.array(C["rows"], float)
at_ = lambda s, k: np.interp(s, R_[:, 0], R_[:, k])
shore = lambda s, sd: at_(s, 4 if sd > 0 else 5)
S0, S1, SEG = -96.0, 624.0, 60.0
FALLS = [(188, 1, 40, 5.4), (132, -1, 30, 3.8), (236, 1, 34, 4.6), (350, -1, 30, 3.6)]                      # (as in pd2course.js: s, side, metres up the slope, width at the water)
mid = lambda f, up, a: f + 1.3 * math.sin(min(a, up) * 0.23 + f)                                            # (the water winds a little, as in pd2shore.js, makeFalls)
half = lambda w, up, a: 0.57 * w * (0.42 + 0.58 * (1 - (min(a, up) + 0.9) / (up + 0.9)))
SNOW, SNOW_A, SNOW_L = stone.SNOW, stone.SNOW_A, hexl("#FFFFFF")
stone.ROCK_D = hexl("#3A4384")


def world(s, d):
    a = at_(s, 3)
    o = s - np.clip(s, R_[0, 0], R_[-1, 0])                                                                 # (straight on behind both ends of the table: else the last rocks are squeezed flat)
    return at_(s, 1) + d * np.cos(a) + o * np.sin(a), at_(s, 2) - d * np.sin(a) + o * np.cos(a), a


# ---------------------------------------------------------------- the slope: [metres from the water, height] of its lines, for every kind of place
#          beach                                                     foot 1      top 1       ledge 1    foot 2     top 2      ledge 2    foot 3    top 3     crest
SHAPE = {
    "bay":    [(-3.2, -1.5), (0, .10), (1.4, .42), (4.0, .65), (8.5, .95), (13.5, 2.0), (17.5, 14.5), (24, 18.0), (31, 21.5), (37, 37), (46, 42), (55, 47), (65, 70), (84, 88)],
    "pine":   [(-3.2, -1.5), (0, .12), (1.4, .70), (3.6, 1.7), (6.0, 2.6), (8.6, 3.8), (12.5, 14.0), (18, 17.0), (25, 21.0), (31, 36), (39, 40.5), (48, 45), (58, 67), (80, 86)],
    "rapid":  [(-3.2, -1.5), (0, .15), (1.4, 1.5), (3.6, 4.0), (6.4, 7.0), (9.0, 9.2), (13.0, 18.5), (18.5, 21.5), (25, 25.5), (31, 39), (39, 43), (48, 47.5), (58, 69), (80, 88)],
    "narrow": [(-3.2, -1.5), (0, .10), (1.4, .28), (3.6, .55), (6.4, 5.0), (9.6, 14.0), (13.5, 18.8), (18.5, 22.0), (25, 27.0), (31, 41), (39, 45), (48, 49.5), (58, 71), (80, 88)],   # (flat at the water: between the columns of Blender D's walls a steep one shows as white teeth)
    "chute":  [(-3.2, -1.5), (0, .20), (1.4, 3.4), (3.6, 8.0), (6.4, 12.4), (9.6, 15.6), (13.5, 18.8), (18.5, 22.0), (25, 27.0), (31, 41), (39, 45), (48, 49.5), (58, 71), (80, 88)],
    "ice":    [(-3.2, -1.5), (0, -1.2), (1.4, -1.0), (3.6, -1.0), (6.4, -.8), (9.6, 4.0), (18.5, 23.5), (25, 27.5), (34, 31.0), (42, 41), (50, 45), (58, 50), (68, 69), (86, 82)],
}
along = lambda sd: [(-90, "bay"), (52, "bay"), (92, "pine"), (146, "pine"), (168, "rapid"), (204, "rapid"), (236, "pine" if sd > 0 else "ice"), (322, "pine" if sd > 0 else "ice"), (334, "narrow")] + ([(345, "narrow"), (348, "chute"), (352, "chute"), (355, "narrow")] if sd < 0 else []) + [(386, "narrow"), (404, "bay"), (560, "bay"), (640, "pine")]
NL = len(SHAPE["bay"])
F1, T1, L1, F2, T2, L2, F3, T3, CR = range(5, 14)
STEPS = ((F1, T1), (F2, T2), (F3, T3))


def zone(s, sd, name):
    """0..1: how much of this kind of place is here"""
    K = along(sd)
    return np.interp(s, [k for k, _ in K], [1.0 if n == name or (n, name) == ("chute", "narrow") else 0.0 for _, n in K])


class Side:
    def __init__(self, sd):
        self.sd = sd
        self.s = np.arange(S0 - 6, S1 + 6.01, 1.0)
        s, K = self.s, along(sd)
        A, Y = np.empty((len(s), NL)), np.empty((len(s), NL))
        for i in range(NL):
            t = np.array([k for k, _ in K], float)
            j = np.clip(np.searchsorted(t, s, "right"), 1, len(t) - 1)
            u = sst(0, 1, np.clip((s - t[j - 1]) / (t[j] - t[j - 1]), 0, 1))
            for M, q in ((A, 0), (Y, 1)):
                v = np.array([SHAPE[n][i][q] for _, n in K])
                M[:, i] = v[j - 1] + (v[j] - v[j - 1]) * u
        # the walls step forward and back, every step in its own rhythm; near the ice, the rapids and the narrows the lowest one stays where other models stand
        o = 40 * sd
        calm = np.clip(zone(s, sd, "ice") + zone(s, sd, "narrow") + 0.7 * zone(s, sd, "rapid"), 0, 1)
        w1 = (2.6 * noise(s / 21, o + 1, seed=3) + 1.1 * noise(s / 8, o + 2, seed=4)) * (1 - calm)
        w2 = 4.2 * noise(s / 27, o + 3, seed=5) + 1.5 * noise(s / 10, o + 4, seed=6)
        w3 = 6.0 * noise(s / 38, o + 5, seed=7) + 2.0 * noise(s / 13, o + 6, seed=8)
        bay = zone(s, sd, "bay")
        w1 = np.maximum(w1, -1.6 * bay - 3.0 * (1 - bay))                                   # (never into the stands)
        for ks, w in (((F1, T1), w1), ((L1,), (w1 + w2) / 2), ((F2, T2), w2), ((L2,), (w2 + w3) / 2), ((F3, T3), w3)):
            for k in ks:
                A[:, k] += w
        h1, h2, h3 = 1 + 0.22 * noise(s / 31, o + 7, seed=9) * (1 - calm), 1 + 0.16 * noise(s / 36, o + 8, seed=10) * (1 - 0.6 * calm), 1 + 0.20 * noise(s / 47, o + 9, seed=11) * (1 - 0.6 * calm)
        cr = 1 + 0.34 * noise(s / 34, o + 10, seed=12) + 0.12 * noise(s / 14, o + 11, seed=13)
        for k, h in ((T1, h1), (L1, h1), (F2, 0.5 * h1 + 0.5 * h2), (T2, h2), (L2, h2), (F3, 0.5 * h2 + 0.5 * h3), (T3, h3), (CR, h3 * cr)):
            Y[:, k] *= h
        # the beds of the waterfalls: a trough that cuts into every step
        self.bed = np.zeros(len(s))
        for f, side, up, w in FALLS:
            if side == sd:
                b = np.exp(-((s - f) / (w * 0.5 + 1.6)) ** 4)
                self.bed = np.maximum(self.bed, b)
        for k in range(3, CR):
            b = np.zeros(len(s))
            for f, side, up, w in FALLS:
                if side == sd:
                    a = float(np.interp(f, s, A[:, k]))
                    b = np.maximum(b, np.exp(-((s - mid(f, up, a)) / (half(w, up, a) + 2.4)) ** 6))
            A[:, k] += b * (1.6 if k in (F1, T1, F2, T2) else 0.6)
            Y[:, k] -= b * (0.4 if k < F1 else 1.3)
        for i in range(1, NL):                                                             # (never backwards)
            A[:, i] = np.maximum(A[:, i], A[:, i - 1] + 0.8)
            Y[:, i] = np.maximum(Y[:, i], Y[:, i - 1] + 0.02) if i > 4 else Y[:, i]
        self.A, self.Y = A, Y

    def line(self, i, s):
        return np.interp(s, self.s, self.A[:, i]), np.interp(s, self.s, self.Y[:, i])

    def h(self, s, a):
        """height of the snow sheet: straight between the lines, a little rounded"""
        s, a = np.broadcast_arrays(np.asarray(s, float), np.asarray(a, float))
        f = np.clip(s - self.s[0], 0, len(self.s) - 1.001)
        i = f.astype(int)
        u = (f - i)[..., None]
        A, Y = self.A[i] * (1 - u) + self.A[i + 1] * u, self.Y[i] * (1 - u) + self.Y[i + 1] * u
        k = np.clip((a[..., None] >= A).sum(-1) - 1, 0, NL - 2)
        g = lambda M, k: np.take_along_axis(M, k[..., None], -1)[..., 0]
        a0, a1, y0, y1 = g(A, k), g(A, k + 1), g(Y, k), g(Y, k + 1)
        return y0 + (y1 - y0) * np.clip((a - a0) / (a1 - a0), 0, 1)


SIDE = {1: Side(1), -1: Side(-1)}


def bare(sd, x, z):
    """height of the mountain at x, z; behind the crest it falls away: what stands there isn't buried"""
    a = np.abs(x) - shore(z, sd)
    return SIDE[sd].h(z, a) - 1.6 * np.maximum(a - SIDE[sd].line(CR, z)[0], 0)


def seat(b, sd, deep=1.0):
    """lets a block grow down until its whole foot is in the mountain (its sides slant: the deeper, the wider). -> how much of the foot is still in the air"""
    for _ in range(9):
        P = np.concatenate([p for _, p in stone.solid(b.planes)])
        lo = P[P[:, 1] < P[:, 1].min() + 0.02]
        lo = lo[np.abs(lo[:, 0]) - shore(lo[:, 2], sd) < SIDE[sd].line(CR, lo[:, 2])[0] + 2]
        over = float((lo[:, 1] - bare(sd, lo[:, 0], lo[:, 2])).max()) if len(lo) else -9.0
        if over <= -0.5 * deep:
            break
        n, dist = b.planes[-1]
        b.planes[-1] = (n, dist + over + deep)
        b.D[-1] = dist + over + deep
    return over


def top_of(b):
    """the outline of a block's flat top"""
    return max(((b.N[i][1], p) for i, p in stone.solid(b.planes) if i >= 0), key=lambda v: v[0])[1]


def inwater(b, sd):
    """does this block stand in a waterfall?"""
    t = top_of(b)
    q = np.stack([t[:, 2], np.abs(t[:, 0]) - shore(t[:, 2], sd)], 1)
    m = q.mean(0)
    q = m + (q - m) * (1 + 0.9 / np.maximum(np.linalg.norm(q - m, axis=1, keepdims=True), 0.1))          # (it is wider at its foot)
    e = np.roll(q, -1, 0) - q
    for f, side, up, w in FALLS:
        if side == sd and abs(m[0] - f) < 25:
            for a in np.arange(0, up + 1.5, 0.7):
                for x in (-1, -0.5, 0, 0.5, 1):
                    c = e[:, 0] * (a - q[:, 1]) - e[:, 1] * (mid(f, up, a) + x * half(w, up, a) - q[:, 0])
                    if (c > 0).all() or (c < 0).all():
                        return True
    return False


# ---------------------------------------------------------------- the rock: groups of blocks in front of each step
def blocks(sd):
    """-> [(s of its middle, step 0..3, size, block)] in straight space x = sd (shore + a), z = s"""
    Q, rs, out = SIDE[sd], np.random.RandomState(7 if sd > 0 else 19), []
    d = lambda s, a: sd * (shore(s, sd) + a)
    wet = lambda s, m, a: any(side == sd and abs(s - mid(f, up, a)) < half(w, up, a) + m for f, side, up, w in FALLS)
    house = lambda s, r: sd > 0 and 54 - r < s < 72 + r
    G = []
    dip = lambda s: 0.20 * float(noise(s / 95.0, 3.7 + sd, seed=21)) + 0.10 * sd                      # (all layers of one neighbourhood lean the same way)
    face = math.pi if sd > 0 else 0.0

    def rock(q, a, r, y0, top, k, e, wide=1.25, c=None):
        l = dip(q) + rs.uniform(-0.035, 0.035)
        c = rs.uniform(0.25, 0.60) if c is None else c
        return (q, k, r, wedge(rs, d(q, a), q, r, y0, top - 0.5 * c * r, "step", 5, slope=(2.5, 9), turn=face + rs.uniform(-0.40, 0.40), lean=(sd * rs.uniform(0.04, 0.15), l), flat=(1.0, wide), snow=1.0, edge=e, cap=(sd * c, -1.6 * l + rs.uniform(-0.10, 0.10)), tone=rs.uniform(0.84, 1.14)))
    for k, (f, t) in enumerate(STEPS):
        s = S0 - 6 + rs.uniform(0, 10)
        while s < S1:
            ln, gap = rs.uniform(*((20, 36), (24, 44), (30, 52))[k]), rs.uniform(*((5, 11), (7, 14), (8, 17))[k])
            tp = rs.uniform(0.35, 0.65)                                                          # (where the group stands highest)
            G.append((k, s + (tp - 0.52 * tp) * ln, s + (tp + 0.52 * (1 - tp)) * ln))                       # (only behind the high ones the step itself is bare rock)
            q = s
            while q < s + ln:
                u = (q - s) / ln
                m = 1 - (abs(u - tp) / (tp if u < tp else 1 - tp)) ** 1.5                        # 1 in the middle of the group, 0 at its ends
                r = rs.uniform(*((2.3, 3.4), (3.2, 4.6), (4.4, 6.2))[k]) * (0.80 + 0.45 * m)
                q += r * 0.90
                (af, yf), (at, yt) = Q.line(f, q), Q.line(t, q)
                rise = yt - yf
                skip = any(wet(q, r * 1.32 + 0.7, v) for v in np.linspace(af - 1.3 * r, at + r, 7)) or (k == 0 and (zone(q, sd, "ice") > 0.25 or zone(q, sd, "narrow") > 0.45)) or (k == 1 and zone(q, sd, "ice") > 0.6 and rs.uniform() < 0.3)
                if not skip:
                    a = af + (at - af) * (0.10 + 0.40 * m) + r * 0.25 - (1.6, 2.6, 3.4)[k] * m * (1 - 0.7 * zone(q, sd, "bay") * (k == 0))
                    if k == 0 and house(q, r):                                                   # (the boathouse stands there)
                        a = max(a, 12.0 + r)
                    top = max(yf + rise * (0.36 + 0.80 * m + rs.uniform(-0.10, 0.12)), float(Q.h(q, a)) + 1.1 * r)      # (never just the tip of a buried stone)
                    out.append(rock(q, a, r, yf - 2.2, top, k, (0.24, 0.30, 0.42)[k]))
                    if k < 2 and rs.uniform() < 0.25 + 0.45 * m:                                 # a lower one at its foot
                        r2 = r * rs.uniform(0.45, 0.70)
                        a2, z2 = a - r * 0.75 - r2 * rs.uniform(0.0, 0.5), q + r * rs.uniform(-0.8, 0.8)
                        if not any(wet(z2, r2 * 1.32 + 0.6, v) for v in (a2 - r2, a2, a2 + r2)) and not (k == 0 and house(z2, r2)) and (k or not (zone(z2, sd, "bay") > 0.3 and a2 - r2 < 7.6)):
                            y = float(Q.h(z2, a2))
                            out.append(rock(z2, a2, r2, y - 2.5, y + max(rise * rs.uniform(0.18, 0.42), 1.25 * r2 + 0.8), k, 0.2, wide=1.05))
                q += r * 0.62
            s += ln + gap
    # guards of the waterfalls: a tall block on each side of every step
    for f, side, up, w in FALLS:
        if side != sd:
            continue
        for k, (i, t) in enumerate(STEPS[:2]):
            if k == 0 and zone(f, sd, "narrow") > 0.45:
                continue
            for e in (-1, 1):
                r = rs.uniform(2.3, 3.1) * (1 + 0.25 * k)
                am = float(Q.line(i, f)[0] + Q.line(t, f)[0]) / 2
                q = e * max(e * mid(f, up, v) + half(w, up, v) for v in np.linspace(am - 1.3 * r, am + 1.3 * r, 7)) + e * (r * 1.2 + 0.5)
                (af, yf), (at, yt) = Q.line(i, q), Q.line(t, q)
                out.append((q, k, r, wedge(rs, d(q, (af + at) / 2 - 0.6), q, r, yf - 2, yt + rs.uniform(0.6, 3.2), "step", 5, slope=(2, 7), turn=(math.pi if sd > 0 else 0) + rs.uniform(-0.3, 0.3), lean=(sd * 0.06, 0), snow=1.0, edge=0.24, cap=(sd * rs.uniform(0.2, 0.5), rs.uniform(-0.2, 0.2)))))
    # the summits: points on the crest
    s = S0 + rs.uniform(0, 14)
    while s < S1:
        r, e = rs.uniform(6.5, 11.0), 1 if rs.uniform() < 0.5 else -1
        (a3, y3), (a, y) = Q.line(T3, s), Q.line(CR, s)
        H = y + rs.uniform(4, 17)
        q = s + e * r * rs.uniform(1.1, 1.7)                                                     # the horn and its lower shoulder: both stand IN the mountain (blocks on blocks hang over in the air: with such sides the upper one is wider at its foot than the lower one at its top)
        (b3, z3), (b, z) = Q.line(T3, q), Q.line(CR, q)
        for x, z_, w, foot, top in ((a - 1, s, r, y3, H), (b - 2, q, r * rs.uniform(0.7, 0.95), z3, z + (H - y) * rs.uniform(0.1, 0.6))):
            b_ = wedge(rs, d(z_, x), z_, w, foot - 12, float(top), "point", 6, slope=(8, 18), lean=(sd * 0.05, rs.uniform(-0.12, 0.12)), snow=0.0, edge=0.6)
            if S0 + 27 < z_ < S1 - 27:                                                          # (not half beyond the end of the mountain)
                out.append((s, 3, w, b_))
        s += rs.uniform(19, 36)
    for o in out:
        if seat(o[3], sd) > 0:
            print("a foot in the air:", "LR"[sd < 0], "s %.0f step %d" % o[:2], flush=True)
    return [o for o in out if o[1] == 3 or not inwater(o[3], sd)], G


ROCKS = {sd: blocks(sd) for sd in (1, -1)}


# ---------------------------------------------------------------- the snow sheet
COLS = {0: list(range(NL)), 1: [0, 1, 3, F1, T1, L1, F2, T2, L2, F3, T3, CR], 2: [1, F1, T1, F2, T2, F3, T3, CR]}


def covered(sd, k, s):
    """is there a group of rocks in front of this step?"""
    return any(q == k and a < s < b for q, a, b in ROCKS[sd][1])


def sheet(sd, s0, s1, lod, near):
    """-> [(material, mesh)] ; near = the blocks round here (they shade the snow)"""
    Q = SIDE[sd]
    n = {0: 12, 1: 6, 2: 3}[lod]
    S = np.concatenate([[s0 - 1.4], np.linspace(s0, s1, n + 1), [s1 + 1.4]])
    if lod == 0:                                                                            # (the bed of a waterfall gets its own rows)
        for f, side, up, w in FALLS:
            if side == sd and s0 - 8 < f < s1 + 8:
                S = np.unique(np.round(np.concatenate([S[np.abs(S - f) > w / 2 + 3.4], [q for q in f + np.array((-1, -0.55, -0.2, 0.2, 0.55, 1)) * (w / 2 + 2.9) if s0 < q < s1]]), 3))
    cols = COLS[lod]
    A, Y = np.stack([Q.line(i, S)[0] for i in cols], 1), np.stack([Q.line(i, S)[1] for i in cols], 1)
    drop = ((S < s0) | (S > s1))[:, None] * np.linspace(0.05, 0.9, len(cols))[None]                 # (both ends dive under the neighbour)
    P = np.stack([sd * (shore(S, sd)[:, None] + A), Y - drop, np.repeat(S[:, None], len(cols), 1)], -1)
    # soft normals from the sheet itself, looked at with wide steps
    e = 1.6
    s_, a_ = P[..., 2], A
    hs, ha = (Q.h(s_ + 3, a_) - Q.h(s_ - 3, a_)) / 6, (Q.h(s_, a_ + e) - Q.h(s_, a_ - e)) / (2 * e)
    N = np.stack([-sd * ha, np.ones_like(ha), -hs], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    occ = np.zeros(P.shape[:2])
    if len(near):
        q = P.reshape(-1, 3) + N.reshape(-1, 3) * 1.5
        dd = np.min([b.at(q) for b in near], 0)
        occ = np.clip(1 - dd / 3.2, 0, 1).reshape(P.shape[:2])
    light = (1 - 0.62 * occ) * (0.55 + 0.45 * sst(0.55, 0.96, N[..., 1]))
    K = SNOW_A + (SNOW - SNOW_A) * light[..., None]
    K[:, 0 if cols[0] == 0 else 1] = hexl("#A9D6EC") if cols[0] == 0 else K[:, 1]
    out = {"M_ToySnow": [], "M_ToyStone": []}
    m = len(cols)
    base = stone.ROCK * 0.62 + stone.ROCK_D * 0.38
    for j in range(m - 1):
        step = next((k for k, (f, t) in enumerate(STEPS) if cols[j] == f), None)
        for i in range(len(S) - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            if sd < 0:
                q = q[::-1]
            sm = (S[i] + S[i + 1]) / 2
            bed = float(np.interp(sm, Q.s, Q.bed))
            rock = step is not None and (covered(sd, step, sm) or bed > 0.3)
            p, nn, kk = (np.array([M[x] for x in q]) for M in (P, N, K))
            if rock:                                                                         # bare rock behind the blocks and under the falling water, in one plane
                f = np.cross(p[1] - p[0], p[3] - p[0]) + np.cross(p[3] - p[2], p[1] - p[2])
                f /= np.linalg.norm(f)
                f *= 1 if f @ (-sd, 0.4, 0) > 0 else -1
                nn = np.repeat(f[None], 4, 0)
                kk = np.repeat((base * (0.72 if bed > 0.3 else 0.9))[None], 4, 0) * (0.8 + 0.2 * np.array([x[1] - j for x in q]))[:, None]
            out["M_ToyStone" if rock else "M_ToySnow"].append([p, nn, kk, np.array([(0, 1, 2), (0, 2, 3)])])
    r = []
    for mat, L in out.items():
        if L:
            M = join(L)
            I = M[3]
            f = np.cross(M[0][I[:, 1]] - M[0][I[:, 0]], M[0][I[:, 2]] - M[0][I[:, 0]])
            bad = np.einsum("ij,ij->i", f, M[1][I].sum(1)) < 0
            M[3] = np.where(bad[:, None], I[:, ::-1], I)
            r.append((mat, weld(M)))
    return r


def weld(m):
    P, N, K, I = m
    key = np.round(np.concatenate([P, N * 20, K * 40], 1), 2)
    _, i, j = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return tidy([P[i], N[i], K[i], j.reshape(-1)[I]])


# ---------------------------------------------------------------- one piece
def capsnow(P, N, c, A, edge):
    """far away a flat top is simply white"""
    w = sst(0.62, 0.78, N[:, 1])[:, None]
    return c + (SNOW * (0.86 + 0.14 * np.clip(A, 0, 1)[:, None]) - c) * w


def summit(P, N, c, A, edge):
    """summits: snow lies on everything that isn't steep"""
    w = sst(0.33, 0.45, N[:, 1] + 0.05 * noise(P[:, 0] / 7, P[:, 1] / 9, P[:, 2] / 7, seed=5))[:, None]
    return c + (SNOW * (0.80 + 0.20 * np.clip(A, 0, 1)[:, None]) - c) * w


def on_edges(P, a, b, eps=2e-3):
    """which points lie on the edge a-b, between its ends? -> their numbers in order"""
    e = b - a
    l = float(np.linalg.norm(e))
    u = (P - a) @ e / max(l * l, 1e-9)
    k = np.nonzero((u * l > 2 * eps) & ((1 - u) * l > 2 * eps) & (np.linalg.norm(P - a - u[:, None] * e, axis=1) < eps))[0]
    return k[np.argsort(u[k])]


def fan(V):
    """a convex face, perhaps with points in the middle of its edges -> triangles, none of them empty"""
    best = {}

    def go(i, j):
        if j - i < 2:
            return 1e9, []
        if (i, j) not in best:
            L = []
            for k in range(i + 1, j):
                q, r = go(i, k), go(k, j)
                h = np.linalg.norm(np.cross(V[k] - V[i], V[j] - V[i])) / max(np.linalg.norm(V[k] - V[i]), np.linalg.norm(V[j] - V[i]), np.linalg.norm(V[j] - V[k]))
                L.append((min(q[0], r[0], h), q[1] + r[1] + [(i, k, j)]))
            best[i, j] = max(L, key=lambda x: x[0])
        return best[i, j]
    return np.array(go(0, len(V) - 1)[1])


def snowline(m, sd):
    """the summits: every face is cut in a slant, white above, rock below (each face a little higher or lower: a zigzag round the horn)"""
    P, N, K, I = [np.asarray(v, float) for v in m[:3]] + [m[3]]
    out, by = [], {}
    for f in I:
        by.setdefault((tuple(np.round(N[f[0]], 3)), round(float(P[f[0]] @ N[f[0]]), 1)), []).append(f)
    for (n, w), F in by.items():
        n, rs = np.array(n), np.random.RandomState(int(abs(w * 131 + n[0] * 977 + n[2] * 389)) % 99991)
        c = P[np.concatenate(F)].mean(0)
        tan = np.array((n[2], 0, -n[0])) / max(math.hypot(n[0], n[2]), 1e-6)
        y0, g = float(SIDE[sd].line(CR, c[2])[1]) + rs.uniform(-3.0, 5.0), rs.uniform(0.30, 0.75) * (1 if rs.uniform() < 0.5 else -1)
        line = lambda q: y0 + g * ((q - c) @ tan)
        for f in F:
            v = [(P[k], N[k], K[k]) for k in f]
            h = [q[0][1] - line(q[0]) for q in v]
            for top in (True, False):
                L = []
                for i in range(3):
                    j = (i + 1) % 3
                    if (h[i] >= 0) == top:
                        L.append(v[i])
                    if (h[i] >= 0) != (h[j] >= 0):
                        u = h[i] / (h[i] - h[j])
                        L.append(tuple(a + (b - a) * u for a, b in zip(v[i], v[j])))
                if len(L) > 2:
                    q = [np.array(x) for x in zip(*L)]
                    if top:
                        q[2] = np.repeat((SNOW_A + (SNOW - SNOW_A) * (0.45 + 0.55 * np.clip(n @ stone.SKY, 0, 1)))[None], len(L), 0)
                    out.append(q)
    A, seen = np.concatenate([q[0] for q in out]), []                                          # a new point on an edge goes into the neighbour's edge too: the piece is bent along the course afterwards, and an edge with a point in its middle then parts from one without (a crack of 8 cm)
    A = A[np.unique(np.round(A, 2), axis=0, return_index=True)[1]]
    for q in out:
        V = [[], [], []]
        for i in range(len(q[0])):
            j = (i + 1) % len(q[0])
            a, b = q[0][i], q[0][j]
            for x, y in zip(V, q):
                x.append(y[i])
            for k in on_edges(A, a, b):
                u = np.linalg.norm(A[k] - a) / np.linalg.norm(b - a)
                for x, y in zip(V, (A[k], q[1][i], q[2][i] + (q[2][j] - q[2][i]) * u)):
                    x.append(y)
        V = [np.array(x) for x in V]
        seen.append([*V, fan(V[0])])
    return tidy(join(seen))


EYES = [(-9.5, 0.8), (-9.5, 7.0), (0, 2.75), (9.5, 0.8), (9.5, 7.0)]


def cull(parts, sd, s0, s1, snow=0):
    """takes away what no lens on the water can see: from s - 260 to s + 110, up to 8.5 m high. The first `snow` parts are the sheet: there the neighbours of what is seen stay too (no pinholes behind the rocks)"""
    M = [(m, q) for m, q in parts if len(q[3])]
    V = np.concatenate([q[0] for _, q in M])
    o = np.cumsum([0] + [len(q[0]) for _, q in M])
    F = np.concatenate([q[3] + k for (_, q), k in zip(M, o)])
    T = BVHTree.FromPolygons(V.tolist(), F.tolist())
    T3_ = V[F]
    n = np.cross(T3_[:, 1] - T3_[:, 0], T3_[:, 2] - T3_[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    c = T3_.mean(1)
    ar = np.linalg.norm(np.cross(T3_[:, 1] - T3_[:, 0], T3_[:, 2] - T3_[:, 0]), axis=1) / 2
    pts = []
    for q, a in zip(T3_, ar):                                                                # (a big face is asked at many places: a small part of it may show through a gap)
        g = int(np.clip(math.sqrt(a) * 0.9, 2, 9))
        w = np.array([(i + 1 / 3, j + 1 / 3) for i in range(g) for j in range(g - i)] + [(i + 2 / 3, j + 2 / 3) for i in range(g) for j in range(g - 1 - i)]) / g
        pts.append(q[0] + w[:, :1] * (q[1] - q[0]) + w[:, 1:] * (q[2] - q[0]))
    E = np.array([(d, y, z) for z in np.concatenate([np.arange(s0 - 260, s0 - 60, 40), np.arange(s0 - 60, s1 + 111, 19)]) if -30 < z < 500 for d, y in EYES])      # (no lens is ever farther behind the start or the finish)
    see = np.zeros(len(F), bool)
    rs = np.random.RandomState(1)
    for e in E[rs.permutation(len(E))]:
        for k in np.nonzero(~see & (np.einsum("ij,ij->i", n, e - c) > 0.01))[0]:
            for p in pts[k]:
                v = e - p
                l = np.linalg.norm(v)
                h = T.ray_cast(Vector(p + n[k] * 0.02 + v / l * 0.02), Vector(v / l), l)
                if h[0] is None:
                    see[k] = True
                    break
    front = np.zeros(len(F), bool)
    for e in E:
        front |= np.einsum("ij,ij->i", n, e - c) > 0.01
    ns = sum(len(q[3]) for _, q in M[:snow])
    if ns:
        key = {}
        ids = np.array([key.setdefault(tuple(np.round(v, 2)), len(key)) for v in V[F[:ns]].reshape(-1, 3)]).reshape(-1, 3)
        hot = np.zeros(len(key), bool)
        hot[ids[see[:ns]]] = True
        see[:ns] |= hot[ids].any(1) & front[:ns]
    out, k = [], 0
    for m, q in M:
        out.append((m, tidy([q[0], q[1], q[2], q[3][see[k:k + len(q[3])]]])))
        k += len(q[3])
    return out


def merge(L):
    r = {}
    for m, q in L:
        if q is not None and len(q[3]):
            r.setdefault(m, []).append([np.asarray(q[0], float), np.asarray(q[1], float), np.asarray(q[2], float), np.asarray(q[3])])
    return [(m, join(v)) for m, v in r.items()]


def bend(parts, sc):
    x0, z0, _ = world(sc, 0)
    out = []
    for m, (P, N, K, I) in parts:
        x, z, a = world(P[:, 2], P[:, 0])
        c, k = np.cos(a), np.sin(a)
        out.append((m, [np.stack([x - x0, P[:, 1], z - z0], 1), np.stack([N[:, 0] * c + N[:, 2] * k, N[:, 1], -N[:, 0] * k + N[:, 2] * c], 1), K, I]))
    return out, (float(x0), 0.0, float(z0))


def piece(sd, i):
    s0, s1 = S0 + i * SEG, S0 + (i + 1) * SEG
    B = ROCKS[sd][0]
    Q = SIDE[sd]
    mine, near = [b for b in B if s0 <= b[0] < s1], [b[3] for b in B if s0 - 14 < b[0] < s1 + 14]
    gr = lambda x, z: bare(sd, x, z)
    out = {}
    for lod in (0, 1, 2):
        W = sheet(sd, s0, s1, lod, near)
        L = []
        for k in range(4):                                                                 # (3 = the summits)
            use = [b[3] for b in mine if b[1] == k and not (lod == 2 and k < 3 and b[2] < (2.6, 3.6, 5.0)[k])]
            if not use:
                continue
            for b in use:
                b.small = lod == 0 and k > 1
            if k == 3:
                L += [(m, snowline(q, sd)) for m, q in stone.build(use, gr, 1.0, 11 + i * 4 + k, fine=False, warm=0.35, bed=2.6, paint=summit)]
            elif lod < 2:
                L += stone.build(use, gr, 1.0, 11 + i * 4 + k, fine=lod == 0 and k < 2, snow_h=0.62, warm=0.35, bed=2.6, light=0.9)
            else:
                L += stone.build([plain(b) for b in use], gr, 1.0, 11 + i * 4 + k, fine=False, warm=0.35, bed=2.6, paint=capsnow)
        out[lod] = merge(cull(W + merge(L), sd, s0, s1, len(W)))
    return out


def plain(b):
    q = stone.Block(list(zip(b.N, b.D)), 0, 0.0, b.tone, b.light)
    return q


def ground(sd):
    """the heights for the game: the sheet and the flat tops of the rocks, simple and complete"""
    Q = SIDE[sd]
    S = np.unique(np.concatenate([np.arange(S0 - 4, S1 + 4.01, 3.0)] + [np.arange(f - 9, f + 9.1, 1.0) for f, side, up, w in FALLS if side == sd]))
    P = np.stack([np.stack([sd * (shore(S, sd) + Q.line(i, S)[0]), Q.line(i, S)[1], S], 1) for i in range(NL)], 1)
    I = [((i * NL + j), (i * NL + j + 1), (i + 1) * NL + j + 1) for i in range(len(S) - 1) for j in range(NL - 1)] + [((i * NL + j), (i + 1) * NL + j + 1, (i + 1) * NL + j) for i in range(len(S) - 1) for j in range(NL - 1)]
    V, F, o = [P.reshape(-1, 3)], [np.array(I)], len(S) * NL
    for q, k, r, b in ROCKS[sd][0]:
        if k > 2:
            continue
        t = top_of(b)
        V.append(t), F.append(np.array([(0, i, i + 1) for i in range(1, len(t) - 1)]) + o)
        o += len(t)
    V = np.concatenate(V)
    return [("M_ToySnow", [V, np.repeat([[0, 1.0, 0]], len(V), 0), np.ones((len(V), 3)), np.concatenate(F)])]


PART = os.path.join(OUT, "parts")
os.makedirs(PART, exist_ok=True)
ALL = [(n, sd, i) for sd, n in ((1, "L"), (-1, "R")) for i in range(int((S1 - S0) / SEG))]
for n, sd, i in ALL:
    if "%s%d" % (n, i) in ONLY:
        P = piece(sd, i)
        pickle.dump([bend(P[lod], S0 + (i + 0.5) * SEG) for lod in (0, 1, 2)], open(os.path.join(PART, "%s%d.pkl" % (n, i)), "wb"))
        print("%s%d s %d..%d triangles %s  [%.0f s]" % (n, i, S0 + i * SEG, S0 + (i + 1) * SEG, [sum(len(q[3]) for _, q in P[lod]) for lod in (0, 1, 2)], time.time() - T0), flush=True)
if "join" in ONLY or len(ONLY) < 4:
    NODES, tab = [], []
    for n, sd, i in ALL:
        f = os.path.join(PART, "%s%d.pkl" % (n, i))
        if os.path.exists(f):
            L = pickle.load(open(f, "rb"))
            NODES += [dict(name="Land_%s%d%s" % (n, i, ("", "_LOD1", "_LOD2")[lod]), at=at, mesh=b) for lod, (b, at) in enumerate(L)]
            tab.append([sum(len(q[3]) for _, q in b) for b, at in L])
    for sd, n in ((1, "L"), (-1, "R")):
        b, at = bend(ground(sd), 0)
        NODES.append(dict(name="Ground_" + n, at=at, mesh=b))
    print(len(tab), "pieces, in the middle", np.mean(tab, 0).round())
    write_glb(os.path.join(OUT, "fjord-land.glb"), NODES, {"M_ToySnow": {}, "M_ToyStone": {}})
