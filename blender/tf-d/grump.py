# TINY TEAM 2: THE GRUMPY CLOCKWORK, the boss of planet 8 (Blender D). python grump.py <out> writes clock.glb: one tree of joints, under every joint the shapes for
# three distances (<joint>_0 near, _1 middle, _2 far), and three loose toothed wheels to stand on. Everything he does is moved by code: look/grump.js.
# Metres, y up, he looks to +z, his left is +x (names end with L), feet on y 0.
import sys
import numpy as np
from worlds import *

ROYAL3, STEEL, STEEL2, REDH, REDH2, BLUEH, BLUEH2, NAVY, CREAM, HONEY, HONEY2, INK, MOUTH, TONGUE, BIRD = [hexc(h) for h in (0x4F78EE, 0xDCE4F2, 0x9FB0CC, 0xEE3F2C, 0xB9261B, 0x2C5BEA, 0x1B3BAE, 0x1A2C74, 0xFFF1D6, 0xF6A91F, 0xC56F0C, 0x10142E, 0x5A1426, 0xFF7D8C, 0xFF8420)]
FY = 4.30          # the middle of the dial over the neck
NECK = 4.55        # the neck over the ground
ZD = 1.45          # the dial lies here (in the head)
EX, EY, ER, EC = 1.08, 0.78, 1.0, 0.60      # an eye: a cap of a ball of radius 1 whose middle lies 0.6 m behind the dial
Q = 0              # 0 near, 1 middle, 2 far
F90 = rot('x', 90)
COL, SH, DK, MT = 'colour', 'shell', 'dark', 'metal'


def pick(*a): return a[min(Q, len(a) - 1)]


# ---------- figures: soft bands that lie on the dial. Every figure is a few strokes of points in a box 1 high
B_ = 0.405
FIG = {
    '0': [('o', [(0, B_), (-0.17, 0.33), (-0.255, 0.12), (-0.255, -0.12), (-0.17, -0.33), (0, -B_), (0.17, -0.33), (0.255, -0.12), (0.255, 0.12), (0.17, 0.33)])],
    '1': [('l', [(-0.19, 0.20), (0.05, B_), (0.05, -B_)])],
    '2': [('s', [(-0.235, 0.20), (-0.17, 0.345), (0.0, B_), (0.17, 0.345), (0.235, 0.20), (0.17, 0.03), (0.0, -0.16)], 'l', [(-0.24, -B_), (0.27, -B_)])],
    '3': [('s', [(-0.22, 0.29), (-0.10, 0.39), (0.04, B_), (0.17, 0.34), (0.205, 0.21), (0.13, 0.08), (-0.05, 0.035)]), ('s', [(-0.05, 0.035), (0.13, 0.01), (0.235, -0.10), (0.24, -0.23), (0.15, -0.36), (0.0, -B_), (-0.14, -0.385), (-0.25, -0.28)])],
    '4': [('l', [(0.10, B_), (-0.28, -0.15), (0.31, -0.15)]), ('l', [(0.125, 0.13), (0.125, -B_)])],
    '5': [('l', [(0.23, B_), (-0.17, B_), (-0.215, 0.04)], 's', [(-0.09, 0.105), (0.06, 0.105), (0.19, 0.02), (0.245, -0.14), (0.19, -0.30), (0.05, -B_), (-0.11, -0.39), (-0.25, -0.29)])],
    '6': [('s', [(0.16, 0.39), (0.0, 0.33), (-0.15, 0.17), (-0.24, -0.04), (-0.24, -0.20), (-0.15, -0.36), (0.0, -B_), (0.16, -0.35), (0.24, -0.19), (0.17, -0.02), (0.01, 0.045), (-0.14, 0.0), (-0.215, -0.10)])],
    '7': [('l', [(-0.25, B_), (0.26, B_), (-0.05, -B_)])],
    '8': [('o', [(0, B_), (-0.15, 0.36), (-0.20, 0.215), (-0.14, 0.07), (0, 0.02), (0.14, 0.07), (0.20, 0.215), (0.15, 0.36)]), ('o', [(0, 0.02), (-0.18, -0.04), (-0.245, -0.19), (-0.18, -0.35), (0, -B_), (0.18, -0.35), (0.245, -0.19), (0.18, -0.04)])],
}
FIG['9'] = [('s', [(-x, -y) for x, y in FIG['6'][0][1]])]
AHEAD = lambda c: np.broadcast_to([0, 0, 1.0], c.shape)


def band(X, w, z0, z1, closed=False, walls=True, col=NAVY, mat=DK, ramp=0.014):
    """a flat band along the points X (x, y), its upper side at z1 (it climbs by `ramp`, so a stroke may cross itself), soft ends"""
    X = np.asarray(X, float); n = len(X)
    d = unit(np.roll(X, -1, 0) - X) if closed else unit(np.diff(X, axis=0)); a = np.roll(d, 1, 0) if closed else np.concatenate([d[:1], d]); b = d if closed else np.concatenate([d, d[-1:]])
    t = unit(a + b); k = np.minimum(1 / np.maximum(np.sum(t * a, 1), 0.5), 1.6); N = np.stack([-t[:, 1], t[:, 0]], 1) * k[:, None]; H = np.full(n, w / 2)
    if not closed:
        X = np.concatenate([[X[0] - d[0] * w * 0.42], [X[0] - d[0] * w * 0.10], X[1:-1], [X[-1] + d[-1] * w * 0.10], [X[-1] + d[-1] * w * 0.42]]); N = np.concatenate([N[:1], N, N[-1:]]); H = np.concatenate([[w * 0.26], H, [w * 0.26]])
    if Q == 2 and not closed: X, N, H = X[1:-1], N[1:-1], H[1:-1]
    m = len(X); z = z1 + ramp * np.arange(m) / m * (0 if closed else 1); L, R = X + N * H[:, None], X - N * H[:, None]
    p = lambda q, h: np.stack([q[:, 0], q[:, 1], np.broadcast_to(h, len(q))], 1)
    out = [grid(np.stack([p(L, z), p(R, z)]), closed=closed, col=col, mat=mat, out=AHEAD)]
    if walls:
        for q, s in ((L, 1), (R, -1)):
            g = grid(np.stack([p(q, z), p(q, z0)]), closed=closed, col=col, mat=mat); f = np.cross(g.P[:, 1] - g.P[:, 0], g.P[:, 2] - g.P[:, 0]); mid = g.P.mean(1)[:, :2]; i = np.argmin(np.linalg.norm(mid[:, None] - X[None], axis=2), 1)
            out.append(g.flip() if np.sum(f[:, :2] * N[i] * s) < 0 else g)
        if not closed:
            for i, e in ((0, -d[0]), (m - 1, d[-1])):
                g = tris([[(*L[i], z[i]), (*R[i], z[i]), (*R[i], z0)], [(*L[i], z[i]), (*R[i], z0), (*L[i], z0)]], None, col, mat); f = np.cross(g.P[0, 1] - g.P[0, 0], g.P[0, 2] - g.P[0, 0]); out.append(g if f[:2] @ e > 0 else g.flip())
    return join(out)


def figure(txt, h, w=0.19, z0=0.0, z1=0.05, n=(12, 8, 6), walls=True):
    """a number in real figures, h high, its middle at the origin"""
    two = len(txt) > 1; W = [{'1': 0.44}.get(c, 0.68) * (0.92 if two else 1) for c in txt]; x = -sum(W) / 2; out = []
    for c, wd in zip(txt, W):
        cx = x + wd / 2 + (0.055 if c == '1' else 0); x += wd
        for j, st in enumerate(FIG[c]):
            P = []; closed = st[0] == 'o'
            for kind, pts in zip(st[::2], st[1::2]):
                p = np.array([(a, b, 0) for a, b in pts], float); P.append(p[:, :2] if kind == 'l' else smoothpath(p, n[Q] if closed else max(pick(5, 5, 4), int(n[Q] * len(pts) / 10 + 0.5)), closed)[:, :2])
            P = np.concatenate(P) * [0.92 if two else 1, 1]; out.append(band((P + [cx, 0]) * h, w * h, z0, z1 + j * 0.018, closed, walls))
    return join(out)


# ---------- small tools
def slab(X, z0, z1, bev=0.0, col=WHITE_, mat=SH, back=True, deg=30):
    """a plate with the convex outline X (x, y), from z0 to z1, its front edge bevelled"""
    X = np.asarray(X, float); ar = 0.5 * np.sum(X[:, 0] * np.roll(X[:, 1], -1) - np.roll(X[:, 0], -1) * X[:, 1]); X = X if ar > 0 else X[::-1]; c = X.mean(0); r = np.linalg.norm(X - c, axis=1).min(); p = lambda q, z: np.stack([q[:, 0], q[:, 1], np.full(len(q), z)], 1)
    L = [p(X, z0), p(X, z1 - bev)] + ([p(c + (X - c) * (1 - bev / r), z1)] if bev else []); g = grid(np.stack(L), closed=True, col=col, mat=mat, out=lambda q: q - [c[0], c[1], (z0 + z1) / 2]); T = L[-1]
    out = [g, tris([[T[0], T[i], T[i + 1]] for i in range(1, len(T) - 1)], None, col, mat)]
    if back: B = L[0]; out.append(tris([[B[0], B[i + 1], B[i]] for i in range(1, len(B) - 1)], None, col, mat))
    return smooth(join(out), deg)


def coil(r, wire, y0, y1, turns, seg, sides, col=METAL, mat=MT):
    """a spring along y, both ends closed into flat rings"""
    n = int(turns * seg) + 1; t = np.linspace(0, 1, n); a = t * turns * 2 * np.pi; e = sst(0, 0.7 / turns, t) * (1 - sst(1 - 0.7 / turns, 1, t)); h = np.cumsum(0.12 + 0.88 * e); h = (h - h[0]) / (h[-1] - h[0])
    return tube(np.stack([r * np.sin(a), y0 + (y1 - y0) * h, r * np.cos(a)], 1), wire, sides, col=col, mat=mat)


def wheel(R, teeth, rings, tooth=0.15, k=4):
    """a toothed wheel round the y axis; rings = [(radius, y, colour, mat)] along the outside, radii near R get the teeth"""
    n = teeth * k; A = np.radians(np.arange(n) * 360 / n); o = 1 - tooth * (np.floor((np.arange(n) + 0.5) % k) >= k / 2); f = lambda r: o if r > R * 0.8 else np.ones(n)
    P = [np.stack([r * f(r) * np.sin(A), np.full(n, float(y)), r * f(r) * np.cos(A)], 1) for r, y, *_ in rings]
    return smooth(join([grid(np.stack(P[i:i + 2]), closed=True, col=rings[i][2], mat=rings[i][3]) for i in range(len(rings) - 1)]), 34)


def onface(m, x=0, y=0, z=0): return m.move(x, FY + y, ZD + z)


def lune(r, a0, a1, w, n, k, col, mat=COL):
    """a piece of a ball between two angles round the x axis (0 = ahead, 90 = up), w = how far it goes to the sides (degrees)"""
    B = np.radians(np.linspace(-w, w, n)); A = np.radians(np.linspace(a0, a1, k)); U = np.array([[(np.sin(b), np.sin(a) * np.cos(b), np.cos(a) * np.cos(b)) for b in B] for a in A]); return grid(U * r, U, col, mat)


# ---------- the head: a round case with the dial, bezel, eyes, nose, sockets
def head():
    n = pick(40, 22, 11)
    if Q < 2:
        T = [(0, -2.02, BRASS, COL), (1.25, -1.96, BRASS2, COL), (1.32, -1.86, ROYAL, COL), (2.75, -1.42, ROYAL, COL), (3.42, -0.72, ROYAL, COL), (3.56, -0.10, ROYAL, COL), (3.57, 0.02, ROYAL2, DK), (3.57, 0.14, ROYAL, COL),
             (3.56, 0.72, BRASS2, COL), (3.90, 0.84, BRASS, COL), (3.98, 1.18, BRASS, COL), (3.86, 1.56, BRASS, COL), (3.62, 1.66, BRASS2, COL), (3.46, ZD, WHITE_, SH), (2.46, ZD, CREAM, SH), (0, ZD, CREAM, SH)]
        if Q: T = [T[i] for i in (0, 3, 5, 8, 9, 10, 11, 13, 14, 15)]; T[0] = (0, -2.02, ROYAL, COL); T[6] = (3.80, 1.62, BRASS2, COL)
    else: T = [(0, -1.95, ROYAL, COL), (2.9, -1.3, ROYAL, COL), (3.56, 0.6, BRASS2, COL), (3.96, 0.9, BRASS, COL), (3.86, 1.6, BRASS, COL), (3.46, ZD, WHITE_, SH), (2.46, ZD, CREAM, SH), (0, ZD, CREAM, SH)]
    out = [low(turned([(r, y) for r, y, *_ in T], [(c, m) for _, _, c, m in T[:-1]], n, 34).turn(F90).move(0, FY, 0), 0.78, 0.0, 5.5)]
    w = 0.20 if Q < 2 else 0.22
    for i in range(1, 13): a = np.radians(30 * i); r = 3.00 if i < 10 else 2.95; out.append(onface(figure(str(i), 0.80 if i < 10 else 0.76, w, -0.02, 0.05, walls=Q == 0, n=(10, 7, 4)), r * np.sin(a), r * np.cos(a)))      # the twelve figures stand upright
    if Q == 0:
        L = []
        for i in range(60):
            w, r0, r1, c = (0.10, 3.32, 3.455, REDH) if i % 5 == 0 else (0.060, 3.34, 3.455, NAVY); w /= 2; L.append(tris([[(-w, r0, 0.018), (w, r0, 0.018), (w, r1, 0.018)], [(-w, r0, 0.018), (w, r1, 0.018), (-w, r1, 0.018)]], None, c, DK).turn(rot('z', -i * 6)))
        out.append(onface(join(L)))
    for s in (1, -1):      # the white of the eyes in a ring of brass
        if Q < 2:
            out.append(onface(ball(ER, pick(18, 12), pick(4, 2), lo=36.9 - 3, hi=90, col=WHITE_).turn(F90), s * EX, EY, -EC)); out.append(onface(ringof(0.83, 0.095, pick(20, 12), pick(4, 3), BRASS, COL).turn(F90), s * EX, EY, 0.03))
        else:
            out.append(onface(turned([(0.86, 0.0), (0.5, 0.34), (0.24, 0.40), (0, 0.42)], [(WHITE_, SH), (INK, DK), (INK, DK)], 7, 50).turn(F90), s * EX, EY))
    if Q == 0:
        for i in range(12): a = np.radians(15 + 30 * i); out.append(turned([(0.12, 0), (0.09, 0.07), (0, 0.09)], [(STEEL, SH)] * 2, 5, 60).turn(to((np.sin(a), np.cos(a), 0.55))).move(3.955 * np.sin(a), FY + 3.955 * np.cos(a), 1.24))   # screws on the rim
        for i in range(4): a = np.radians(45 + 90 * i); out.append(turned([(0.17, 0), (0.13, 0.08), (0, 0.10)], [(STEEL, SH)] * 2, 6, 60).turn(to((0, 0, -1), (0, 1, 0))).move(1.0 * np.sin(a), FY + 1.0 * np.cos(a), -1.95))
    for s in (1, -1):      # sockets of the arms and of the bells
        k = [(0.72, -0.35, BRASS, COL), (0.70, 0.12, BRASS, COL), (0.56, 0.30, BRASS2, COL), (0.42, 0.34, ROYAL2, DK), (0.40, 0.18, ROYAL2, DK), (0, 0.16)] if Q == 0 else [(0.70, -0.35, BRASS, COL), (0.66, 0.2, BRASS, COL), (0.42, 0.34, ROYAL2, DK), (0, 0.3)]
        out.append(turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(12, 7, 5), 40).turn(rot('z', -s * 98)).move(s * 3.50, FY - 1.15, 0.18))
        if Q == 2: continue
        a = np.radians(32) * s; out.append(turned([(0.46, -0.45), (0.44, 0.10), (0.24, 0.20), (0, 0.20)], [(BRASS2, COL)] * 3, pick(10, 6, 4), 40).turn(rot('z', -32 * s)).move(3.52 * np.sin(a), FY + 3.52 * np.cos(a), 0.25))
    if Q < 2: out.append(turned([(0, -0.45), (0.40, -0.42), (0.86, -0.12), (0.95, 0.42)], [(ROYAL, COL), (ROYAL, COL), (BRASS2, COL)], pick(14, 7), 50).move(0, 0.42, 0.0))      # where the neck goes in
    return join(out)


def hand_of_time(L, r, s, c0, c1, z):
    """a hand of the clock and half a moustache: the longest strand lies on the line and ends where it points; the short strands hang to the side s"""
    k = pick(8, 5, 4); t = np.linspace(0, 1, k); w = np.interp(t, [0, 0.12, 0.38, 0.72, 1], [0.55, 0.80, 1.0, 0.62, 0.07]) * r; bow = -s * 0.11 * L ** 0.5 * np.abs(np.sin(np.pi * t)) ** 1.2
    out = [tube(np.stack([bow, t * L, np.full(k, z)], 1), w, pick(6, 5, 3), col=c0, mat=COL, up=(0, 0, 1), flat=0.42)]
    for e, d, rr, dz in ((0.70, 0.30, 0.66, -0.055), (0.47, 0.40, 0.60, -0.100))[:pick(2, 2, 0)]:
        k = pick(6, 4); t = np.linspace(0, 1, k); y = e * L * t; x = s * (0.55 * r * np.sin(np.pi * 0.5 * np.minimum(t * 1.6, 1)) + (d * r * 1.6) * t ** 2.6)
        out.append(tube(np.stack([x, y, np.full(k, z + dz)], 1), np.interp(t, [0, 0.2, 0.55, 1], [0.6, 0.95, 0.85, 0.08]) * r * rr, pick(5, 4), col=c1, mat=COL, up=(0, 0, 1), flat=0.42))
    k = [(0.38, z - 0.13), (0.38, z + 0.13)] + ([(0, z + 0.13)] if Q == 0 else []); out.append(turned(k, [(c1, COL)] * (len(k) - 1), pick(12, 6, 4), 40).turn(F90)); return join(out)


def long_hand():
    """the long hand and the nose on the axle, one piece: the game lets the hands throw no shadow, and a shadow of the nose on the dial would look like a third hand"""
    nose = [(0.24, -0.03), (0.42, 0.64), (0.44, 0.86), (0.36, 1.06), (0.20, 1.17), (0, 1.20)] if Q < 2 else [(0.3, -0.03), (0.42, 0.9), (0, 1.15)]
    m = [hand_of_time(2.72, 0.27, 1, BLUEH, BLUEH2, 0.80), turned(nose, [(BRASS2, COL)] + [(BRASS, COL)] * (len(nose) - 2), pick(12, 7, 5), 50).turn(F90)]
    return join(m + ([rbox(0.36, 0.07, 0.10, 0.02, 1, ROYAL2, DK).move(0, 0, 1.17)] if Q == 0 else []))


def pupil():
    n = pick(14, 8); a = lambda r: np.sqrt(max(0, 1.02 ** 2 - r * r)); pts = [(0.44, a(0.44) - 0.10), (0.42, a(0.42)), (0.28, a(0.28) + 0.012), (0.275, a(0.27) + 0.03), (0.0, 1.055)]
    m = turned(pts, [(HONEY2, DK), (HONEY, COL), (INK, DK), (INK, DK)], n, 60); d = lambda r, x, y: turned([(r, 0), (0, 0.02)], [(WHITE_, 'glow')], pick(6, 4), 80).move(x, 1.045, y); return join([m, d(0.105, 0.13, -0.15), d(0.05, -0.12, 0.13)] if Q == 0 else [m, d(0.10, 0.13, -0.15)]).turn(F90)


def lid(top):
    r = 1.075 if top else 1.06; n = pick(11, 7); m = lune(r, 0 if top else -78, 78 if top else 0, 68, n, pick(4, 3), ROYAL3 if top else ROYAL)
    B = np.radians(np.linspace(-68, 68, n)); e = np.stack([np.sin(B), np.zeros(n), np.cos(B)], 1); return join([m, tube(e * (r - 0.02), 0.055, pick(4, 3), col=ROYAL2, mat=DK, up=(0, 1, 0), caps=False)])


def brow(s):
    if Q == 2: return brick(1.6, 0.36, 0.3, NAVY).move(0, -0.18, -0.10)
    k = pick(8, 5); t = np.linspace(0, 1, k); x = s * (-0.86 + 1.72 * t); y = 0.16 * np.sin(np.pi * t) - 0.05; r = np.interp(t, [0, 0.08, 0.35, 0.75, 1], [0.13, 0.24, 0.30, 0.22, 0.05]); out = [tube(np.stack([x, y, np.full(k, pick(0, -0.06))], 1), r, pick(7, 5), col=NAVY, mat=COL, up=(0, 0, 1), flat=0.85)]
    if Q == 0:
        for x0, l, a, q in ((-0.50, 0.42, 58, 0.13), (0.14, 0.50, 36, 0.13)):
            d = np.radians(a); out.append(tube([(s * x0, 0.02, 0.10), (s * (x0 + 0.5 * l * np.cos(d)), 0.02 + 0.62 * l * np.sin(d), 0.12), (s * (x0 + l * np.cos(d)), 0.02 + l * np.sin(d) * 0.86, 0.06)], [q, q * 0.8, 0.02], 4, col=ROYAL2, mat=COL))
    return join(out)


def swirl():      # for a dizzy eye: a spiral on the ball
    t = np.linspace(0, 1, pick(24, 14)); a = t * 2 * np.pi * 2.4; r = 0.06 + 0.56 * t; z = np.sqrt(1.03 ** 2 - r * r); P = np.stack([r * np.cos(a), r * np.sin(a), z], 1); return tube(P, np.interp(t, [0, 0.1, 0.9, 1], [0.05, 0.075, 0.075, 0.02]), 4, col=INK, mat=DK, up=unit(P), flat=0.5)


def smile():
    n = pick(12, 7, 5); t = np.linspace(0, 1, n); x = -1.12 + 2.24 * t; h = 0.10 * (2 * t - 1) ** 2; s = np.maximum(np.sin(np.pi * t), 0); p = lambda x, y, z: np.stack([x, y, np.full(n, z)], 1)
    m = [grid(np.stack([p(x, h, 0.05), p(x, h - 0.98 * s ** 0.72, 0.05)]), col=MOUTH, mat=DK, out=AHEAD), grid(np.stack([p(x * 0.9, h - 0.02, 0.075), p(x * 0.9, h - 0.02 - 0.22 * s ** 0.5, 0.075)]), col=WHITE_, mat=SH, out=AHEAD)]
    if Q == 2: return m[0]
    E = np.concatenate([p(x, h, 0.05), p(x, h - 0.98 * s ** 0.72, 0.05)[::-1][1:-1]]); m.append(tube(E, 0.06, pick(5, 3), True, NAVY, DK, up=(0, 0, 1))); return join(m)


def tongue():
    k = pick(7, 4); t = np.linspace(0, 1, k); P = np.stack([0 * t, -1.15 * t, 0.10 + 0.34 * np.sin(np.pi * 0.62 * t)], 1); m = [tube(P, np.interp(t, [0, 0.5, 0.86, 1], [0.30, 0.36, 0.33, 0.16]), pick(8, 5), col=TONGUE, mat=COL, up=(0, 0, 1), flat=0.34)]
    if Q == 0: m.append(tube(P[:-1] + [0, 0, 0.115], 0.028, 4, col=hexc(0xE4566C), mat=DK))
    return join(m)


def bell(s):
    k = [(0.0, 0.64, BRASS2, DK), (1.22, 0.52, BRASS2, COL), (1.34, 0.40, ROYAL, COL), (1.36, 0.58, ROYAL, COL), (1.24, 0.98, BRASS, COL), (0.95, 1.38, BRASS, COL), (0.24, 1.70, STEEL, SH), (0.22, 1.86, STEEL, SH), (0, 1.90)] if Q == 0 else \
        [(0, 0.6, BRASS2, DK), (1.34, 0.44, ROYAL, COL), (1.25, 0.98, BRASS, COL), (0.75, 1.52, BRASS, COL), (0, 1.78)] if Q == 1 else [(0, 0.6, BRASS2, DK), (1.32, 0.5, BRASS, COL), (0.9, 1.45, BRASS, COL), (0, 1.75)]
    return join([turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(20, 10, 7), 46), tube([(0, -0.15, 0), (0, 0.68, 0)], 0.15, pick(6, 4, 3), col=METAL, caps=False)])


def hammer():
    k = [(0, -0.42, ROYAL2, DK), (0.30, -0.42, ROYAL, COL), (0.36, -0.30, ROYAL, COL), (0.36, 0.30, ROYAL, COL), (0.30, 0.42, ROYAL2, DK), (0, 0.42)] if Q == 0 else [(0, -0.42, ROYAL2, DK), (0.35, -0.42, ROYAL, COL), (0.35, 0.42, ROYAL2, DK), (0, 0.42)]
    return join([tube([(0, -0.2, 0), (0, 0.90, 0)], [0.09, 0.07], pick(7, 4), col=METAL, caps=False), turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(12, 6), 40).turn(rot('z', 90)).move(0, 1.02, 0)])


def cog():
    if Q == 0: return wheel(4.45, 14, [(2.5, -0.30, BRASS2, COL), (4.18, -0.34, BRASS2, COL), (4.45, -0.20, BRASS, COL), (4.45, 0.30, BRASS, COL), (2.5, 0.30, BRASS, COL)], 0.13).turn(F90)
    return wheel(4.45, pick(14, 14, 10), [(2.5, -0.3, BRASS2, COL), (4.45, -0.26, BRASS, COL), (4.45, 0.26, BRASS, COL), (2.5, 0.3, BRASS, COL)], 0.13, 2).turn(F90)


def key():
    m = [tube([(0, 0, 0.3), (0, 0, -1.75)], 0.20, pick(6, 4), col=METAL, caps=False), turned([(0.46, -0.05), (0.46, 0.22), (0.30, 0.34), (0.2, 0.34)], [(STEEL, SH)] * 3, pick(10, 5), 40).turn(rot('x', -90)).move(0, 0, -0.02)]
    for s in (1, -1): m.append(ringof(0.78, 0.21, pick(12, 8), pick(5, 3), BRASS, COL).turn(F90).scale((1.15, 0.92, 1)).turn(rot('z', 9 + 9 * s)).move(s * 0.92, 0, -1.72 + s * 0.05))
    return join(m)


def stars():
    out = []
    for i in range(5):
        a = np.radians(72 * i); k = 10; b = np.radians(np.arange(k) * 36); r = np.where(np.arange(k) % 2 == 0, 0.52, 0.22); R = np.stack([r * np.sin(b), r * np.cos(b), 0 * b], 1); T = np.array([[(0, 0, z), R[j], R[(j + 1) % k]] for z in (0.16, -0.16) for j in range(k)], float)
        bad = np.sum(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * T.mean(1), 1) < 0; T[bad] = T[bad][:, ::-1]; out.append(tris(T, None, BRASS if i % 2 else hexc(0xFFE98A), 'glow').turn(rot('y', 72 * i)).move(4.1 * np.sin(a), 0.35 * (i % 2), 4.1 * np.cos(a)))
    return join(out)


# ---------- the belly: its joint lies in the middle (HIP over the ground); the door is an arch 1.6 wide and 1.8 high
HIP = 2.60; DW, DY0, DY1, DZ = 0.80, -0.87, 0.13, 2.62


def arch(w, y0, y1, n): a = np.radians(np.linspace(0, 180, n)); return np.concatenate([[(w, y0)], np.stack([w * np.cos(a), y1 + w * np.sin(a)], 1), [(-w, y0)]])


def belly():
    n = pick(30, 18, 8); prof = [(0, -1.22), (1.0, -1.28), (1.14, -1.14), (1.90, -0.94), (2.32, -0.42), (2.50, 0.20), (2.44, 0.78), (2.10, 1.28), (1.60, 1.52)]; cs = [(ROYAL2, DK), (BRASS2, COL)] + [(ROYAL, COL)] * 6
    if Q: prof = [(0, -1.24), (1.12, -1.2), (1.95, -0.88), (2.46, 0.0), (2.40, 0.85), (1.60, 1.52)][Q - 1:]; prof[0] = (0, prof[0][1]); cs = [(ROYAL2, DK)] + [(ROYAL, COL)] * (len(prof) - 2)
    m = turned(prof, cs, n, 40)
    if Q < 2:
        w = DW + 0.10
        def f(p): x, y, z = p[:, 0], p[:, 1], p[:, 2]; a = np.where(y > DY1, np.hypot(x, y - DY1) - w, np.maximum(np.abs(x) - w, DY0 - 0.10 - y)); return np.where(z > 0, -a, -1.0)
        m = cut(m, f, 0.03)
    out = [low(m, 0.80, -1.3, 1.2)]; k = pick(9, 6, 5); A = arch(DW, DY0, DY1, k); p = lambda X, z: np.stack([X[:, 0], X[:, 1], np.full(len(X), z)], 1); O = lambda e: arch(DW + e, DY0 - e, DY1, k)
    if Q < 2:
        L = [p(O(0.30), 1.55), p(O(0.30), DZ - 0.02), p(O(0.24), DZ + 0.08), p(O(0.06), DZ + 0.08), p(A, DZ - 0.02)]; out.append(smooth(grid(np.stack(L), closed=True, col=BRASS, mat=COL, out=lambda q: q - [0, 0, 2.2]), 40))
        B = p(A, 0.75); out += [grid(np.stack([p(A, DZ - 0.02), B]), closed=True, col=ROYAL2, mat=DK, out=lambda q: (np.array([0, -0.2, 0]) - q) * [1, 1, 0]), tris([[B[0], B[i], B[i + 1]] for i in range(1, len(B) - 1)], None, NAVY, DK)]
    else: out.append(slab(O(0.22), 1.8, DZ, 0, BRASS, COL, False)); out.append(slab(A, 2.0, DZ + 0.05, 0, WHITE_, SH, False))
    if Q == 0:
        for s in (1, -1):
            for th in (50, 82, 114, 146): d = way(s * th, 6); out.append(turned([(0.13, -0.02), (0.10, 0.07), (0, 0.09)], [(BRASS, COL)] * 2, 5, 60).turn(to(d)).move(*(d * 2.478 * [1, 0, 1] + [0, 0.35, 0])))
        for i in range(3): out.append(brick(1.6 - 0.2 * i, 0.12, 0.30, ROYAL2, DK, True).move(0, 0.20 - 0.26 * i, -2.36))
    for s in (1, -1) if Q < 2 else (): out.append(ball(0.52, pick(10, 6, 4), pick(5, 3, 2), col=BRASS2, mat=COL).move(s * 1.18, -0.98, 0.10))
    return join(out)


def door(s):      # hinge at x = s * DW; the leaf reaches to the middle
    k = pick(5, 4); a = np.radians(np.linspace(0, 90, k)); w = DW - 0.02; X = np.concatenate([[(w, DY0 + 0.02)], np.stack([w * np.cos(a), DY1 + w * np.sin(a)], 1)[:-1], [(0.012, DY1 + w), (0.012, DY0 + 0.02)]]); g = [slab(X, DZ - 0.13, DZ - 0.01, 0.03 if Q == 0 else 0, WHITE_, SH)]
    if Q == 0:
        Y = np.concatenate([[(0.64, DY0 + 0.18)], np.stack([0.17 + 0.47 * np.cos(a), DY1 + 0.02 + 0.52 * np.sin(a)], 1), [(0.17, DY0 + 0.18)]]); g.append(slab(Y, DZ - 0.03, DZ + 0.03, 0.02, ROYAL3, COL, False)); g.append(ball(0.09, 6, 4, col=BRASS, mat=COL).move(0.10, -0.30, DZ + 0.05))
    else: g.append(slab([(0.2, DY0 + 0.2), (0.64, DY0 + 0.2), (0.64, 0.2), (0.2, 0.55)], DZ - 0.03, DZ + 0.03, 0, ROYAL3, COL, False))
    m = join(g).move(-DW, 0, -(DZ - 0.07)); return m if s > 0 else mirror(m)


def cuckoo():      # orange, with a cream tummy, a blue tuft and honey wings; his left wing is a joint of its own (wing) and waves
    m = [ball(0.46, pick(12, 7), pick(7, 4), sy=1.08, col=BIRD, mat=COL), coil(0.24, 0.05, -2.9, -0.30, 5, pick(6, 5), 3).turn(F90), tube([(0, 0.02, 0.36), (0, -0.02, 0.62), (0, -0.05, 0.80)], [0.19, 0.12, 0.02], pick(6, 4), col=HONEY, mat=COL, up=(0, 1, 0), flat=0.7)]
    m.append(ball(0.34, pick(10, 6), pick(6, 4), sx=1.0, sy=0.86, sz=0.80, col=CREAM, mat=SH).move(0, -0.20, 0.20))
    for s in (1, -1):
        e = way(s * 27, 22); m.append(turned([(0.13, 0), (0.12, 0.05), (0, 0.06)], [(WHITE_, SH)] * 2, pick(8, 5), 60).turn(to(e)).move(*(e * [0.44, 0.475, 0.44]))); e = way(s * 24, 22); m.append(turned([(0.07, 0), (0, 0.03)], [(INK, DK)], pick(6, 4), 60).turn(to(e)).move(*(e * [0.505, 0.54, 0.505])))
    m.append(mirror(wing()).turn(rot('z', 62)).move(-WING[0], WING[1], WING[2]))
    for a, l, z in ((0, 0.40, 0), (-28, 0.30, 0.045), (28, 0.30, -0.05))[:pick(3, 1)]: a = np.sin(np.radians(a)); m.append(tube([(0.10 * a, 0.40 + z, z), (0.6 * l * a, 0.44 + 0.7 * l, z - 0.02), (l * a, 0.44 + l, z - 0.10)], [0.07, 0.07, 0.015], pick(4, 3), col=ROYAL3, mat=COL))
    return join(m)


WING = (0.40, 0.08, 0.06)


def wing():      # straight out to his left at 0 degrees; + = up
    return join([tube([(-0.08, 0, 0), (0.22, 0.02, 0), (0.44, 0.0, 0), (0.62, -0.02, 0)], [0.09, 0.20, 0.17, 0.03], pick(7, 4), col=HONEY, mat=COL, up=(0, 1, 0)).scale((1, 1, 0.36))] + ([tube([(0.20, -0.08, 0), (0.34, -0.24, 0), (0.40, -0.34, 0)], [0.09, 0.09, 0.02], 5, col=HONEY, mat=COL, up=(0, 0, 1)).scale((1, 1, 0.30))] if Q == 0 else []))


def skirt():      # the big flat wheel round his waist: one walks on it (upper side = its joint + 0.25)
    deck = lambda n: turned([(3.06, 0.21), (0.55, 0.21)], [(WHITE_, SH)], n)
    if Q == 0: return join([wheel(3.95, 16, [(1.25, -0.25, BRASS2, COL), (3.74, -0.25, BRASS2, COL), (3.95, -0.10, BRASS, COL), (3.95, 0.14, BRASS, COL), (3.78, 0.25, BRASS, COL), (3.08, 0.25, BRASS2, DK), (3.02, 0.16)], 0.14), deck(32)])
    if Q == 1: return join([wheel(3.95, 16, [(1.25, -0.25, BRASS2, COL), (3.95, -0.2, BRASS, COL), (3.95, 0.25, BRASS, COL), (3.02, 0.25)], 0.14, 2), turned([(3.10, 0.27), (0.55, 0.27)], [(WHITE_, SH)], 20)])
    return wheel(3.95, 10, [(1.25, -0.25, BRASS2, COL), (3.95, -0.2, BRASS, COL), (3.95, 0.25, WHITE_, SH), (0.60, 0.25)], 0.14, 2)


def neck(): return join([coil(0.86, 0.15, 0.02, 1.0, 2.6, pick(11, 7), pick(5, 3)), turned([(0.60, -0.1), (0.60, 1.05)], [(ROYAL2, DK)], pick(12, 6), 40)]) if Q < 2 else turned([(0.8, -0.1), (0.8, 1.05)], [(STEEL2, COL)], 5, 40)


# ---------- arms of spring, gloves of steel, legs, feet
ARM = 4.2


def arm():      # along +y from the shoulder to the wrist
    if Q == 2: k = 8; return turned([(0.44 if i % 2 else 0.26, ARM * i / (k - 1)) for i in range(k)], [(STEEL, SH) if i % 2 else (STEEL2, COL) for i in range(k - 1)], 4, 60)
    return coil(0.40, 0.115, 0.0, ARM, 8, pick(9, 6), pick(4, 3), STEEL, SH)


def glove(s):     # joint = the wrist, +y = the fingers, the palm looks to +z, the thumb to his middle
    k = [(0.30, -0.10, STEEL2, DK), (0.46, -0.16, STEEL2, DK), (0.80, -0.24, BRASS, COL), (0.88, -0.16, STEEL, MT), (0.62, 0.30, STEEL, MT), (0.52, 0.52, STEEL, MT), (0, 0.58)] if Q == 0 else [(0.30, -0.1, STEEL2, DK), (0.85, -0.2, BRASS, COL), (0.54, 0.45, STEEL, MT), (0, 0.5)][:pick(4, 4, 2)] + [(0, 0.55)] * (Q == 2)
    m = [turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(14, 8, 5), 42), (rbox(1.34, 1.14, 0.62, 0.24, pick(2, 1), STEEL, MT) if Q < 2 else brick(1.3, 1.1, 0.6, STEEL, MT, True).move(0, -0.55, 0)).move(0, 0.92, 0)]
    if Q == 0:
        m.append(ringof(0.60, 0.085, 14, 4, ROYAL, COL).move(0, 0.34, 0)); m.append(rbox(1.04, 0.72, 0.16, 0.07, 1, STEEL2, COL).move(0, 0.84, -0.33))
        for x in (-0.42, 0.0, 0.42): m.append(turned([(0.15, 0), (0.12, 0.08), (0, 0.11)], [(BRASS, COL)] * 2, 6, 60).turn(rot('x', -90)).move(x, 1.28, -0.30))
    if Q == 2: m += [brick(1.26, 1.05, 0.42, STEEL, MT).move(0, 1.42, 0)] + [seg(0.9, 0.24, 0.2, True).turn(rot('z', 52)).move(-0.60, 0.66, 0.10)]
    return join(m) if s > 0 else mirror(join(m))


KN = dict(index=(-0.45, 1.42, 0.0), fingers=(0.21, 1.44, 0.0), thumb=(-0.60, 0.66, 0.10)); L1, L2 = 0.62, 0.62


def seg(l, r0, r1, tip, base=False):      # one part of a finger: a round knuckle ball below, a round end above
    if Q == 2: return turned([(r0, -0.05), (r1, l), (0, l + r1 * 0.6)], [(STEEL, MT)] * 2, 4, 50)
    g = [(0, -r0 * 0.74, STEEL2, DK), (r0 * 0.70, -r0 * 0.60, STEEL2, DK)] if base and Q == 0 else [(0, -r0 * 0.86, STEEL2, DK)]      # closed below: a bent finger shows its foot
    k = g + [(r0 * 0.99, -r0 * 0.05, STEEL, MT), (r0 * 1.05, l * 0.45, STEEL, MT), (r1 * 0.94, l - r1 * 0.12, STEEL, MT), (r1 * 0.58, l + r1 * 0.42, STEEL, MT), (0, l + r1 * 0.62)] if tip else g + [(r0 * 0.99, -r0 * 0.05, STEEL, MT), (r1 * 1.02, l - r1 * 0.45, STEEL2, DK), (r1 * 0.72, l - r1 * 0.05)]
    return turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(9, 6), 66)


def fingers(s, which, part):
    r = 0.235
    if which == 'thumb': m = join([seg(0.42, 0.25, 0.23, False), seg(0.48, 0.23, 0.20, True).turn(rot('z', -24)).move(0, 0.44, 0)]).turn(rot('z', 52))
    else: m = join([(seg(L1, r, r * 0.95, False, True) if part == 0 else seg(L2 * (0.94 if x > 0 else 1), r * 0.95, r * 0.80, True)).move(x, 0, 0) for x in ((0,) if which == 'index' else (-0.21, 0.23))])
    return m if s > 0 else mirror(m)


def leg():
    k = [(0.30, -0.10, ROYAL2, DK), (0.42, 0.24, BRASS, COL), (0.40, 0.40, BRASS2, COL), (0.26, 0.50, BRASS, COL), (0.24, 0.92, BRASS2, COL), (0.34, 1.02, BRASS, COL), (0.24, 1.24)] if Q == 0 else [(0.36, -0.1, BRASS, COL), (0.40, 0.35, BRASS, COL), (0.26, 0.85, BRASS, COL), (0.30, 1.24)] if Q == 1 else [(0.38, -0.1, BRASS, COL), (0.28, 1.24)]
    return turned([q[:2] for q in k], [q[2:] for q in k[:-1]], pick(11, 6, 4), 36)


def foot(s):      # joint = the ground under the ankle; a round knob as on an alarm clock, a little longer to the front
    k = pick(4, 3, 1); a = np.radians(np.linspace(6, 90, k + 1)); dome = [(0.95 * np.cos(x), 0.24 + 0.66 * np.sin(x)) for x in a]; dome = dome if Q < 2 else [(0, 0), (0.62, 0.76), (0, 0.9)]; k = k if Q < 2 else 2
    pts, cs = ([(0.0, 0.0), (0.92, 0.0), (1.0, 0.08), (1.0, 0.22)] + dome, [(ROYAL2, DK)] * 2 + [(BRASS, COL)] * 2 + [(ROYAL, COL)] * k) if Q == 0 else ([(0, 0), (1.0, 0.02), (0.98, 0.24)] + dome[1:], [(ROYAL2, DK), (BRASS, COL)] + [(ROYAL, COL)] * k)
    m = turned(pts, cs, pick(18, 10, 7), 44); m.P[..., 2] = m.P[..., 2] * np.where(m.P[..., 2] > 0, 1.42, 0.98); m.P[..., 0] *= 0.98
    if Q == 0: m = join([m, turned([(0.34, 0), (0.40, 0.10), (0.30, 0.20), (0, 0.22)], [(BRASS, COL)] * 3, 11, 50).move(0, 0.80, 0)])
    return m


def platform(R, d, teeth, c, hub):      # a loose wheel: one stands on its upper side (y 0), he throws it
    t = 0.16 if R > 2 else 0.19; a, b = c
    if Q == 0:
        w = wheel(R, teeth, [(0, -d, b, COL), (R * 0.93, -d, b, COL), (R, -d * 0.75, a, COL), (R, -d * 0.22, a, COL), (R * 0.94, 0, a, COL), (R * 0.70, 0, b, DK), (R * 0.67, -0.06, WHITE_, SH), (R * 0.36, -0.06, WHITE_, SH), (R * 0.33, 0, hub, COL), (0, 0.02, hub, COL)], t)
        return join([w, turned([(0, -0.12), (R * 0.30, -0.10), (R * 0.33, 0)], [(hub, COL)] * 2, teeth, 40).move(0, -d, 0)])
    return wheel(R, teeth, [(0, -d, b, COL), (R, -d * 0.85, a, COL), (R, 0, a, COL), (R * 0.70, 0, WHITE_, SH), (0, 0, WHITE_, SH)], t) if Q == 1 else wheel(R, teeth, [(0, -d, b, COL), (R, -d, a, COL), (R, 0, a, COL), (0, 0, a, COL)], t, 2)


# ---------- the tree: (joint, parent, place, turn, shape, distances it has)
def tree():
    J = [('hips', 'Grump', (0, HIP, 0), None, belly, 3), ('skirt', 'hips', (0, NECK - 0.25 - HIP, 0), None, skirt, 3), ('neck', 'hips', (0, NECK - HIP - 0.05, 0), None, neck, 3), ('cuckoo', 'hips', (0, -0.22, 1.55), None, cuckoo, 2), ('wing', 'cuckoo', WING, None, wing, 2), ('head', 'hips', (0, NECK - HIP, 0), None, head, 3)]
    f = lambda x, y, z=0: (x, FY + y, ZD + z)
    J += [('cog', 'head', (0, FY + 0.5, -0.85), None, cog, 3), ('key', 'head', (0, FY, -1.95), None, key, 2), ('hammer', 'head', (0, FY + 3.45, 0.25), None, hammer, 2), ('smile', 'head', f(0, -0.86), None, smile, 3), ('tongue', 'head', f(0.05, -1.38, 0.02), None, tongue, 2), ('stars', 'head', (0, FY + 4.75, 0.3), None, stars, 1),
          ('hour', 'head', f(0, 0), None, lambda: hand_of_time(1.78, 0.36, -1, REDH, REDH2, 0.56), 3), ('minute', 'head', f(0, 0), None, long_hand, 3)]
    for s, k in ((1, 'L'), (-1, 'R')):
        e = f(s * EX, EY, -EC); a = 32 * s; ar = np.radians(a)
        J += [('door' + k, 'hips', (s * DW, 0, DZ - 0.07), None, lambda s=s: door(s), 2), ('pupil' + k, 'head', e, None, pupil, 2), ('swirl' + k, 'head', e, None, swirl, 2), ('lidT' + k, 'head', e, None, lambda: lid(True), 2), ('lidB' + k, 'head', e, None, lambda: lid(False), 2), ('brow' + k, 'head', f(s * 1.08, EY + 0.99, 0.27), None, lambda s=s: brow(s), 3),
              ('bell' + k, 'head', (3.62 * np.sin(ar), FY + 3.62 * np.cos(ar), 0.25), rot('z', -a), lambda s=s: bell(s), 3)]
        sh = np.array([s * 3.80, NECK + FY - 1.20, 0.18]); d = np.array([s * 5.55, 3.75, 1.1]) - sh; d = d / np.linalg.norm(d) * ARM; R = to(d, (0, 0, 1))
        J += [('shoulder' + k, 'head', (s * 3.80, FY - 1.20, 0.18), None, None, 0), ('arm' + k, 'Grump', sh, R, arm, 3), ('hand' + k, 'Grump', sh + d, R @ rot('y', -s * 70), lambda s=s: glove(s), 3)]
        for nm in ('index', 'fingers', 'thumb'):
            p = KN[nm]; J.append((nm + k, 'hand' + k, (s * p[0], p[1], p[2]), None, lambda s=s, nm=nm: fingers(s, nm, 0), 2))
            if nm != 'thumb': J.append((nm + 'Tip' + k, nm + k, (0, L1, 0), None, lambda s=s, nm=nm: fingers(s, nm, 1), 2))
        hp, an = np.array([s * 1.18, HIP - 0.98, 0.10]), np.array([s * 1.72, 0.92, 0.12]); J += [('leg' + k, 'hips', hp - [0, HIP, 0], to(an - hp, (0, 0, 1)), leg, 3), ('foot' + k, 'Grump', (s * 1.72, 0, 0.12), rot('y', s * 12), lambda s=s: foot(s), 3)]
    return J


REST = dict(fingers=18, index=8, fingersTip=26, indexTip=16)               # the hands rest a little open
HIDDEN = ('smile', 'tongue', 'stars', 'swirlL', 'swirlR')                  # the game shows them when he feels like it


def build():
    global Q
    J = tree(); N = [dict(name='Grump', mesh=None)]; n = {}
    for name, par, at, R, shape, k in J:
        b = REST.get(name[:-1]); R = rot('x', b) if b else R; N.append(dict(name=name, parent=par, at=[float(v) for v in at], rot=None if R is None else quat(R)))
        for q in range(k): Q = q; m = shape(); N.append(dict(name='%s_%d' % (name, q), parent=name, mesh=m)); n[(name, q)] = len(m)
    for i in range(1, 13): a = np.radians(30 * i); N.append(dict(name='at_%d' % i, parent='head', at=[3.0 * np.sin(a), FY + 3.0 * np.cos(a), ZD + 0.1]))
    N += [dict(name='throw', parent='hips', at=[0, -0.25, 3.1]), dict(name='deck', parent='skirt', at=[0, 0.25, 0])]
    for i, (R, d, t, c, h) in enumerate(((1.5, 0.45, 9, (BRASS, BRASS2), ROYAL), (2.3, 0.5, 12, (ROYAL, ROYAL2), BRASS), (3.2, 0.55, 16, (BRASS, BRASS2), ROYAL))):
        w = 'Wheel%d' % (i + 1); N.append(dict(name=w, mesh=None))
        for q in range(3): Q = q; m = platform(R, d, t, c, h); N.append(dict(name='%s_%d' % (w, q), parent=w, mesh=m)); n[(w, q)] = len(m)
    return N, n


if __name__ == '__main__':
    N, n = build(); write_glb(sys.argv[1] + '/clock.glb', N)
    for q in range(3): print('distance', q, 'him', sum(v for (a, b), v in n.items() if b == q and not a.startswith('Wheel') and a not in HIDDEN), '+ hidden', sum(v for (a, b), v in n.items() if b == q and a in HIDDEN), '| parts', sum(1 for (a, b) in n if b == q and not a.startswith('Wheel') and a not in HIDDEN), '| wheels', [v for (a, b), v in n.items() if b == q and a.startswith('Wheel')])
    print({a: [n.get((a, q), 0) for q in range(3)] for a, b in n if b == 0})
