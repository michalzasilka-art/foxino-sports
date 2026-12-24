# THE GECKO: a friendly train that holds on to its rail with its feet (Blender D, planet 4 of TINY TEAM 2; made for any game). python gecko.py <out> writes gecko.glb and prints the triangles.
# Metres, y up, it looks and runs to +z, +x is on its left. y 0 = the upper side of the beam (2.6 m wide), z 0 of every part = between its two feet. The parts hang on nothing: gecko.js puts each one on the rail, a ball joint between them.
# One tree of joints per part, under every joint its shapes <joint>_0 (near) and <joint>_1 (light). F_Colour = green, F_Colour-1 = lime: both can be tinted. Everything else is painted.
import sys
import numpy as np
from worlds import *

HON, HON2, INK, SMOKE, WARMW, PINK, PINK2, MOUTH, STEEL, SUNY = [hexc(h) for h in (0xFFB52E, 0xD8780A, 0x10142E, 0x2A3050, 0xFFF7E6, 0xFF8E86, 0xF2676B, 0x7A2038, 0xDCE4F2, 0xFFD24A)]
ONE = np.ones(3); DK, SH, MT, GL, CO = 'dark', 'shell', 'metal', 'glow', 'colour'
DECK = 1.86                                # the floor where they stand, over the beam
SKULL, HIP = (0, 1.50, 0.98), (0.92, 1.02)       # the skull turns here; the legs swing here (x to both sides)
GRIP = 0.742                               # the bar for the hands over the pivot of its lever: the numbers "touch.lever" of gadgets.json fit


def g(k=1.0): return ONE * k


def ringpt(row, a, pw):
    z, w, h, d, m = row[:5]; e = 2 / pw; s, c = np.sin(a), np.cos(a); return np.stack([w * np.sign(c) * np.abs(c) ** e, m + np.where(s > 0, h, d) * np.sign(s) * np.abs(s) ** e, np.full(np.shape(a), z)], -1)


def cutang(row, y, pw):
    z, w, h, d, m = row[:5]; k = np.clip((y - m) / (h if y > m else d), -0.98, 0.98); return np.arcsin(np.sign(k) * np.abs(k) ** (pw / 2))


def hull(rows, ys, nu, nl, pw=2.3):
    """a soft body along z, cut in two along a line: rows (z, half width, height above, depth below, middle y), ys = height of the cut in every row -> grids of points (above, below), both run round the outside"""
    U, L = [], []
    for r, y in zip(rows, ys): a = cutang(r, y, pw); U.append(ringpt(r, np.linspace(a, np.pi - a, nu + 1), pw)); L.append(ringpt(r, np.linspace(np.pi - a, 2 * np.pi + a, nl + 1), pw))
    return np.array(U), np.array(L)


ROUND = lambda q: q * [1, 1, 0]


def skin(P, col, mat, mid=0): return grid(P, None, col, mat, out=lambda q: (q - [0, mid, 0]) * [1, 1, 0])


def lids(P, i, sg, cy=None):      # closes an end of a hull (points round the whole ring) with a flat round cap, a little domed
    R = P[i]; c = R.mean(0) + [0, 0, sg * 0.10]; c[1] = c[1] if cy is None else cy; t = np.array([[c, R[j], R[(j + 1) % len(R)]] for j in range(len(R))]); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2]; return t if f.sum() * sg > 0 else t[:, ::-1]


def torso(rows, near, split=-0.10, pw=2.4, n=None):      # green back, a lime seam, a pearl belly, round ends
    nu, nl = n or ((12, 8) if near else (7, 5)); ys = [r[4] + split for r in rows]; U, L = hull(rows, ys, nu, nl, pw); m = []
    if near:      # the lime seam lies in the skin itself
        U2, L2 = hull(rows, [y + 0.075 * r[2] for y, r in zip(ys, rows)], nu, nl, pw)[0], hull(rows, [y - 0.055 * r[3] for y, r in zip(ys, rows)], nu, nl, pw)[1]; m = [skin(np.stack([L2[:, i], U2[:, j]], 1), g(), 'tint1', rows[1][4]) for i, j in ((0, -1), (-1, 0))]; U, L = U2, L2
    m += [skin(U, g(), 'tint', rows[1][4]), skin(L, WHITE, SH, rows[1][4])]
    for i, sg in ((0, -1), (-1, 1)):
        R = np.concatenate([U[i], L[i][1:-1]]); t = lids([R], 0, sg); up = t.mean(1)[:, 1] > ys[i]; m += [tris(t[up], None, g(0.8), 'tint'), tris(t[~up], None, WHITE, SH)]
    return smooth(join(m), 66)


def spot(p, d, r, near=True): return turned([(r, -0.05), (r * 0.94, 0.020), (0, 0.034)], [(g(), 'tint1')] * 2, 8 if near else 6, 60).turn(to(d)).move(*p)


def leg(s, near, ahead=0.0):      # hip at the origin; the foot holds the edge of the beam
    hx, hy = HIP; o = np.array([s * hx, hy, 0]); F = np.array([s * 1.24, 0.10, 0.12 + ahead]); K = np.array([s * 1.98, 0.92, -0.10 + ahead * 0.5])
    m = [tube(smoothpath([(s * 0.80, hy, 0), tuple(o + [s * 0.45, 0.05, -0.03]), tuple(K), tuple((K + F) / 2 + [s * 0.20, -0.06, 0.02]), tuple(F + [0, 0.10, 0])], 7 if near else 5), np.interp(np.linspace(0, 1, 7 if near else 5), [0, 0.45, 1], [0.44, 0.38, 0.27]), 8 if near else 6, col=g(), mat='tint'), ball(0.36, 8 if near else 7, 4 if near else 3, sy=0.42, col=g(0.86), mat='tint').move(*F)]
    for a in (-16, 34, 88) if near else (0, 85):
        r = 0.47 if near else 0.44; x = F[0] + s * r * np.sin(np.radians(a)); out = max(0, abs(x) - 1.28); m.append(ball(0.235 if near else 0.26, 8 if near else 6, 4 if near else 3, sy=0.72, col=g(), mat='tint1').turn(rot('z', -s * min(1, out * 3) * 50)).move(s * min(abs(x), 1.47), 0.09 - 0.42 * out, F[2] + r * np.cos(np.radians(a))))
    return join(m).move(-o[0], -o[1], 0)


# ---------- the head
#         z     w     h     d     mid
SK = [(-0.95, 0.86, 0.62, 0.56, -0.02), (-0.50, 1.40, 0.94, 0.78, 0.0), (0.06, 1.74, 1.10, 0.92, 0.0), (0.58, 1.76, 1.04, 0.92, 0.0), (1.04, 1.52, 0.84, 0.80, 0.0), (1.38, 1.14, 0.62, 0.60, 0.0), (1.60, 0.72, 0.39, 0.39, 0.0), (1.71, 0.30, 0.26, 0.15, -0.10)]
SKL = [SK[i] for i in (0, 1, 2, 3, 5, 7)]
def smile(z): return -0.25 + 0.53 * np.clip((1.71 - z) / 1.65, 0, 1) ** 1.6 if z > 0 else 0.28 - 0.42 * np.clip(-z / 0.95, 0, 1)      # the corners of the mouth go up


def skull(near):
    R = SK if near else SKL; ys = [smile(r[0]) for r in R]; nu, nl = (14, 10) if near else (8, 6); U, L = hull(R, ys, nu, nl, 2.15); k = 2; jw = L[k:]
    parts = [skin(U, g(), 'tint'), skin(L[:k + 1], WHITE, SH), skin(jw, WHITE, SH)]; back = np.concatenate([U[0], L[0][1:-1]]); tip = np.concatenate([U[-1], L[-1][1:-1]]); tb = lids([back], 0, -1); cy = float(U[-1][0, 1]); tt = lids([tip], 0, 1, cy); up = tt.mean(1)[:, 1] > cy
    parts += [tris(tb, None, g(0.8), 'tint'), tris(tt[up], None, g(), 'tint'), tris(tt[~up], None, WHITE, SH)]; n = np.cumsum([0] + [len(p) for p in parts]); w = smooth(join(parts), 70); pick = lambda i: w.keep((np.arange(len(w)) >= n[i]) & (np.arange(len(w)) < n[i + 1])); S = [pick(0), pick(1), pick(3), pick(4)]; J = [pick(2), pick(5)]
    a, b = U[k:, 0], U[k:, -1]; t = np.linspace(0, 1, 5 if near else 3)[None, :, None]; web = a[:, None] * (1 - t) + b[:, None] * t; arch = (4 * t * (1 - t))[..., 0] * np.abs(a[:, 0])[:, None]
    pal = web.copy(); pal[..., 1] += arch * 0.16
    if near: S.append(smooth(grid(pal, None, MOUTH, CO, out=lambda q: q * 0 + [0, -1, 0]), 70)); flo = web.copy(); flo[..., 1] -= arch * 0.16; J.append(smooth(grid(flo, None, PINK2, CO, out=lambda q: q * 0 + [0, 1, 0]), 70))
    if near: S.append(grid(np.stack([pal[0], flo[0]]), None, MOUTH * 0.6, CO, out=lambda q: q * 0 + [0, 0, 1]))      # the back of the mouth
    Q = np.concatenate([a, [(a[-1] + b[-1]) / 2 + [0, 0, 0.07]], b[::-1]]) * [1.004, 1, 1.004]; Q = even(Q, 81) - [0, 0.022, 0]
    S.append(tube(even(Q, 33 if near else 11), 0.042, 4 if near else 3, col=INK, mat=DK, up=(0, 1, 0)))
    if near:
        for s in (1, -1):
            S.append(ball(0.075, 6, 4, col=INK, mat=DK).move(s * a[0, 0] * 1.004, a[0, 1], a[0, 2])); S.append(turned([(0.055, -0.03), (0.05, 0.012), (0, 0.016)], [(g(0.35), 'tint')] * 2, 8, 60).turn(to((s * 0.25, 0.35, 1))).move(s * 0.20, 0.135, 1.665))
            S.append(turned([(0.25, -0.06), (0.22, 0.022), (0, 0.045)], [(PINK, CO)] * 2, 14, 70).turn(to((s * 1.0, 0.16, 0.62))).move(s * 1.555, 0.30, 0.90))      # rosy cheeks
        for p, d, r in (((0, 1.055, 0.36), (0, 1, 0.10), 0.20), ((0.30, 0.985, -0.14), (0.15, 1, -0.2), 0.15), ((-0.30, 0.985, -0.14), (-0.15, 1, -0.2), 0.15), ((0, 0.90, 0.88), (0, 1, 0.42), 0.13)): S.append(spot(p, d, r))
    return join(S), join(J)


EYE, ER = (1.00, 0.86, 0.46), 0.70
def eyeball(near):
    n = 16 if near else 10; cap = lambda th, r, k: [(r * np.sin(np.radians(t)), r * np.cos(np.radians(t))) for t in np.linspace(th, 0, k)]; X = rot('x', 90); k = 20 if near else 9; m = [ball(ER, n, 6 if near else 4, lo=-32, col=WARMW, mat=CO).turn(X)]
    ir = lathe(cap(47, ER + 0.024, 3 if near else 2), k, HON, CO, 60); q = np.linalg.norm(ir.P[..., [0, 2]], axis=-1)[..., None] / ER; ir.C = HON2 * (1 - sst(0.42, 0.72, q)) + HON * sst(0.42, 0.72, q); m += [ir.turn(X), lathe(cap(31, ER + 0.036, 3 if near else 2), k, INK, DK, 60).turn(X)]
    for th, x, y in ((8.5, -0.17, 0.20), (4.2, 0.15, -0.16)) if near else ((9, -0.17, 0.20),): m.append(lathe(cap(th, ER + 0.046, 2), 8 if near else 5, WHITE, GL, 80).turn(X).turn(to((0, 1, 0)) @ rot('y', np.degrees(x)) @ rot('x', -np.degrees(y))))
    return join(m)


def lid(near):      # turns round the x axis of the eye: its edge looks ahead at 0, -1.0 = wide open, 0.6 = shut
    l = np.radians(np.linspace(3, 177, 13 if near else 8)); T = np.radians(np.linspace(0, 152, 7 if near else 4)); r = ER + 0.085; P = np.array([[(r * np.cos(x), r * np.sin(x) * np.sin(t), r * np.sin(x) * np.cos(t)) for x in l] for t in T]); m = smooth(grid(P, None, g(), 'tint', out=lambda q: q), 60)
    return join([m, tube(P[0], 0.05, 6 if near else 3, col=g(0.72), mat='tint', up=(0, 1, 0))])


def socket(near): m = ringof(ER * 0.96, 0.15, 16 if near else 9, 5 if near else 4, g(), 'tint').turn(rot('x', 90)).move(0, -0.02, -0.12); return m.keep(m.P[:, :, 1].min(1) > -0.42)      # (its lower part would come out in the mouth)


def tongue(near):      # out of the corner of the mouth, up to its own eye (geckos do that)
    Q = smoothpath([(0, 0, 0), (0.18, -0.03, 0.26), (0.50, 0.16, 0.36), (0.72, 0.56, 0.22), (0.70, 0.90, -0.02)], 9 if near else 5); return tube(Q, np.interp(np.linspace(0, 1, len(Q)), [0, 0.7, 1], [0.13, 0.17, 0.12]), 7 if near else 4, col=PINK2, mat=CO, up=np.array([[0, 0.3, 1]] * len(Q)), flat=0.45)


# ---------- the places where they stand and sit
def deck(near):
    n = 22 if near else 12; m = turned([(0, 0), (1.12, 0), (1.14, 0.09), (1.27, 0.09), (1.31, -0.04), (1.05, -0.62)] if near else [(0, 0), (1.14, 0), (1.28, 0.08), (1.05, -0.62)], [(STEEL, SH), (WHITE, SH), (WHITE, SH), (WHITE, SH), (g(0.8), 'tint')] if near else [(STEEL, SH), (WHITE, SH), (g(0.8), 'tint')], n, 40)
    return M(m.P[:, ::-1], m.N[:, ::-1], m.C[:, ::-1], m.m) if m.P[0].size and np.cross(m.P[0, 1] - m.P[0, 0], m.P[0, 2] - m.P[0, 0])[1] < 0 else m


def bench(near):      # for two; the seat is 0.34 over the floor, their legs lie ahead
    k = 1; m = [rbox(1.86, 0.30, 0.46, 0.09, k, WHITE, SH).move(0, 0.10, 0), rbox(1.86, 0.52, 0.16, 0.07, k, g(), 'tint').turn(rot('x', -10)).move(0, 0.50, -0.26)]
    for s in (1, -1): m.append(rbox(0.80, 0.12, 0.44, 0.05, k, g(), 'tint1').move(s * 0.45, 0.28, 0.02))
    return join(m)


def bar(near):      # the bar for two hands, middle at the origin: dark rubber where the hands go, a ring of light at both ends of it
    X = rot('z', -90); m = [tube([(-0.055, 0, 0), (0.055, 0, 0)], 0.046, 6 if near else 4, col=g(), mat='tint')]
    for s in (1, -1): d = lathe([(0.034, -0.105), (0.0255, -0.055), (0.0255, 0.055), (0.034, 0.105)] if near else [(0.030, -0.115), (0.030, 0.115)], 6 if near else 4, SMOKE, DK, 60); m += [d.turn(X).move(s * 0.17, 0, 0), ball(0.066, 6 if near else 5, 4 if near else 3, col=g(), mat='tint').move(s * 0.335, 0, 0)] + ([lathe([(0.046, -0.120), (0.034, -0.105)], 6, g(), 'use', 60).turn(X).move(s * 0.17, 0, 0), lathe([(0.034, 0.105), (0.046, 0.120)], 6, g(), 'use', 60).turn(X).move(s * 0.17, 0, 0)] if near else [])
    return join(m)


def lampfoot(near):      # turns round y; behind it the bar, at the same place as on the lever
    n = 14 if near else 7; m = [turned([(0.27, 0), (0.27, 0.05), (0.22, 0.09), (0.10, 0.15)], [(STEEL, MT), (g(), 'use'), (WHITE, SH)], n, 40), tube(smoothpath([(0, 0.08, 0), (0, 0.50, 0.04), (0, 0.80, 0.10), (0, 1.06, 0.13)], 6 if near else 3), 0.065, 8 if near else 4, col=WHITE, mat=SH), bar(near).move(0, 0.06 + GRIP, 0), tube([(0, 0.06 + GRIP, 0), (0, 0.80, 0.10)], 0.035, 6 if near else 4, col=STEEL, mat=MT)]
    return join(m + [tube([(s * 0.40, 1.24, 0.16), (s * 0.40, 1.10, 0.15), (s * 0.22, 1.03, 0.14), (0, 1.02, 0.13)], 0.045, 6 if near else 3, col=STEEL, mat=MT) for s in (1, -1)])


def lamphead(near):      # turns round x; the light goes to +z
    n = 18 if near else 9; X = rot('x', 90); lens = lathe([(0.34, 0.19), (0.25, 0.235), (0.12, 0.25), (0, 0.252)] if near else [(0.34, 0.19), (0, 0.25)], n, WHITE, GL, 70); k = sst(0.05, 0.33, np.linalg.norm(lens.P[..., [0, 2]], axis=-1))[..., None]; lens.C = hexc(0xF4FFFC) * (1 - k) + hexc(0x19F0DC) * k
    return join([turned([(0, -0.44), (0.17, -0.40), (0.26, -0.22), (0.34, 0.04), (0.37, 0.06), (0.38, 0.16), (0.34, 0.19)] if near else [(0, -0.44), (0.24, -0.28), (0.37, 0.08), (0.34, 0.19)], [(SMOKE, DK), (WHITE, SH), (WHITE, SH), (g(), 'tint'), (g(), 'tint'), (g(), 'tint')] if near else [(SMOKE, DK), (WHITE, SH), (g(), 'tint')], n, 45).turn(X), lens.turn(X)])


def lever(near): return join([tube([(0, 0, 0), (0, GRIP - 0.03, 0)], [0.044, 0.036], 8 if near else 4, col=STEEL, mat=MT), bar(near).move(0, GRIP, 0)])
def drum(near):
    d = lathe([(0.02, -0.13), (0.15, -0.13), (0.17, -0.10), (0.17, 0.10), (0.15, 0.13), (0.02, 0.13)] if near else [(0.02, -0.13), (0.17, -0.13), (0.17, 0.13), (0.02, 0.13)], 14 if near else 7, WHITE, SH, 40).turn(rot('z', -90)).move(0, 0.05, 0); return join([d, turned([(0.33, 0), (0.33, 0.04), (0.29, 0.07), (0, 0.08)], [(STEEL, MT), (g(), 'use'), (WHITE, SH)], 14 if near else 7, 40)])


TR = [(-1.72, 0.74, 0.58, 0.50, 0.98), (-1.40, 1.04, 0.80, 0.66, 0.98), (-0.50, 1.17, 0.88, 0.72, 0.98), (0.50, 1.17, 0.88, 0.72, 0.98), (1.32, 1.00, 0.76, 0.62, 0.98), (1.62, 0.74, 0.56, 0.48, 0.98)]
def trunk(near): return torso(TR if near else [TR[i] for i in (0, 2, 3, 5)], near)
def flank(near, L): return [spot((s * x, y, z), (s * 1.0, 0.55, 0), r, near) for x, y, z, r in L for s in (1, -1)] if near else []


def chest(near):
    m = [torso([(z, w, h, d, y) for z, w, h, d, y in ([(-1.74, 0.74, 0.58, 0.50, 0.98)] + TR[1:4] + [(0.74, 0.98, 0.62, 0.60, 0.96), (0.96, 0.62, 0.22, 0.40, 0.92)] if near else [TR[0], TR[2], TR[3], (0.96, 0.62, 0.22, 0.40, 0.92)])], near), deck(near).move(0, DECK, -0.42), bench(near).move(0, DECK, -1.24)]; return join(m + flank(near, ((1.03, 1.42, -0.95, 0.17), (1.13, 1.22, -0.55, 0.12))))


def middle(near):      # the waggon: a bowl for the cubes
    n = 22 if near else 12; b = turned([(0, 0), (0.98, 0.0), (1.08, 0.34), (1.22, 0.34), (1.26, 0.20), (1.03, -0.36)] if near else [(0, 0), (0.98, 0), (1.20, 0.34), (1.03, -0.36)], [(SMOKE, DK), (g(0.7), 'tint'), (WHITE, SH), (WHITE, SH), (WHITE, SH)] if near else [(SMOKE, DK), (g(0.7), 'tint'), (WHITE, SH)], n, 40); b = b if np.cross(b.P[0, 1] - b.P[0, 0], b.P[0, 2] - b.P[0, 0])[1] > 0 else M(b.P[:, ::-1], b.N[:, ::-1], b.C[:, ::-1], b.m)
    return join([trunk(near), b.scale((1, 1, 1.18)).move(0, DECK, 0)] + flank(near, ((1.10, 1.30, 0.98, 0.16), (1.12, 1.26, -1.0, 0.16))))


def engine(near):
    m = [trunk(near), deck(near).move(0, DECK, 0.02), bench(near).move(0, DECK, -0.86), drum(near).move(0, DECK, 0.62)]; n = 14 if near else 7; X = rot('x', 90)
    for s in (1, -1): m += [turned([(0.10, -0.60), (0.24, -0.62), (0.31, -0.50), (0.36, 0.05), (0.27, 0.48), (0, 0.62)] if near else [(0.10, -0.60), (0.28, -0.60), (0.36, 0.05), (0, 0.62)], [(SMOKE, DK), (g(), 'tint1'), (WHITE, SH), (WHITE, SH), (g(), 'tint')] if near else [(SMOKE, DK), (WHITE, SH), (g(), 'tint')], n, 45).turn(X).move(s * 1.30, 1.18, -1.02)]
    return join(m)


def jets(near):      # two flames behind the engines: scale z with the speed
    X = rot('x', 90); f = lathe([(0.02, -1.0), (0.13, -0.60), (0.20, -0.12), (0.12, 0.0)], 9 if near else 5, SUNY, GL, 80); k = sst(-1.0, -0.1, f.P[..., 1])[..., None]; f.C = SUNY * (1 - k) + WARMW * k; return join([f.turn(X).move(s * 1.30, 0, 0) for s in (1, -1)])


TRA = [0.66, 0.60, 0.40, 0.07]
def tail(k, near):      # fat and soft, like the tail of a gecko that has eaten well
    a, b = TRA[k], TRA[k + 1]; f = [1.0, 1.08, 1.0][k]; rows = [(-1.34, b, b * 0.92, b * 0.80, 0), (-0.90, (b * 2 + a) / 3 * f, (b * 2 + a) / 3 * f * 0.94, (b * 2 + a) / 3 * f * 0.80, 0), (-0.40, (b + a * 2) / 3 * f, (b + a * 2) / 3 * f * 0.94, (b + a * 2) / 3 * f * 0.80, 0), (0.10, a * 0.97, a * 0.90, a * 0.78, 0), (0.30, a * 0.74, a * 0.68, a * 0.58, 0)]
    rows = rows if near else [rows[0], rows[2], rows[4]]; m = torso(rows, near, -0.08, n=(8, 5) if near else (6, 4)); return join([m] + ([spot((0, a * (0.95 if k < 2 else 0.86), -0.36), (0, 1, 0.08), 0.16 - 0.035 * k)] if near else []))


def knuckle(near):      # the ball between two parts
    b = ball(0.72, 14 if near else 9, 7 if near else 4, 1.0, 0.95, 0.84, col=g(0.62), mat='tint').turn(rot('x', 90)); z = b.P.mean(1)[:, 2]; k = (np.abs(np.abs(z) - 0.30) < 0.14) if near else np.abs(z) < 0; b.C[k] = 1; b.m[k] = MATS.index('tint1'); return b.move(0, 0.98, 0)      # (lime rings are painted on it)


def build():
    """joints: name -> (parent, place, turn, near shape, light shape)"""
    J = []; add = lambda n, p=None, at=None, rot=None, a=None, b=None: J.append((n, p, at, rot, a, b)); sk, jw = skull(True); ls, lj = skull(False); X = lambda s: quat(rot('y', s * 14) @ rot('z', -s * 11) @ rot('x', -4)); hx, hy = HIP
    eL = lambda s, near: join([socket(near)]); low = [ls, lj]
    for s in (1, -1): R = rot('y', s * 14) @ rot('z', -s * 11) @ rot('x', -4); low += [socket(False).turn(R).move(s * EYE[0], EYE[1], EYE[2])]
    lg = lambda s, a: leg(s, False, a).move(s * hx, hy, 0)
    add('Head', a=chest(True), b=join([chest(False), lg(1, 0.06), lg(-1, 0.06)])); add('Head_skull', 'Head', SKULL, None, join([sk] + [socket(True).turn(rot('y', s * 14) @ rot('z', -s * 11) @ rot('x', -4)).move(s * EYE[0], EYE[1], EYE[2]) for s in (1, -1)]), join(low)); add('Head_jaw', 'Head_skull', (0, 0.10, 0.10), None, jw.move(0, -0.10, -0.10), None)
    for s, k in ((1, 'L'), (-1, 'R')): add('Head_brow' + k, 'Head_skull', (s * EYE[0], EYE[1], EYE[2]), X(s)); add('Head_eye' + k, 'Head_brow' + k, None, None, eyeball(True), eyeball(False)); add('Head_lid' + k, 'Head_brow' + k, None, quat(rot('x', -42)), lid(True), lid(False)); add('Head_leg' + k, 'Head', (s * hx, hy, 0), None, leg(s, True, 0.06), None)
    add('Head_throat', 'Head_skull', (0, -0.66, 0.0), None, ball(0.72, 12, 6, 1.15, 0.50, 0.95, col=WARMW, mat=SH), None); add('Head_tongue', 'Head_skull', (0.42, -0.14, 1.42), None, tongue(True), None)
    add('Head_lamp', 'Head', (0, DECK, 0.30), None, lampfoot(True), lampfoot(False)); add('Head_lampgrip', 'Head_lamp', (0, 0.06, 0)); add('Head_lamphead', 'Head_lamp', (0, 1.24, 0.16), None, lamphead(True), lamphead(False)); add('Head_light', 'Head_lamphead', (0, 0, 0.25))
    add('Body', a=middle(True), b=join([middle(False), lg(1, 0), lg(-1, 0)])); add('Body_load', 'Body', (0, DECK, 0))
    add('Rear', a=engine(True), b=join([engine(False), lg(1, -0.05), lg(-1, -0.05)])); add('Rear_lever', 'Rear', (0, DECK + 0.06, 0.62), None, lever(True), lever(False)); add('Rear_jets', 'Rear', (0, 1.18, -1.60), None, jets(True), jets(False))
    for n in ('Body', 'Rear'):
        for s, k in ((1, 'L'), (-1, 'R')): add(n + '_leg' + k, n, (s * hx, hy, 0), None, leg(s, True, 0 if n == 'Body' else -0.05), None)
    for k in range(3): add('Rear_tail%d' % (k + 1), 'Rear' if k == 0 else 'Rear_tail%d' % k, (0, 1.0, -1.62) if k == 0 else (0, 0, -1.30), None, tail(k, True), tail(k, False))
    for n, z in (('Head', -1.24), ('Rear', -0.86)):
        for s, k in ((1, 1), (-1, 2)): add('%s_seat%d' % (n, k), n, (s * 0.45, DECK + 0.34, z + 0.04))
    add('Head_stand', 'Head_lamp', (0, 0, -0.61)); add('Rear_stand', 'Rear', (0, DECK, 0.62 - 0.61)); add('Joint', a=knuckle(True), b=knuckle(False)); return J


def nodes(J):
    N = []
    for n, p, at, r, a, b in J:
        N.append(dict(name=n, parent=p, at=at, rot=r))
        if n.endswith('R'): a, b = [m if m is None else m.scale((1.002, 1.002, 1.002)) for m in (a, b)]      # (two nodes with the very same shape would share it in the packed file, and fit() of future.js loses the second one)
        for k, m in ((0, a), (1, b)):
            if m is not None: N.append(dict(name='%s_%d' % (n, k), parent=n, mesh=m))
    return N


if __name__ == '__main__':
    J = build(); write_glb(sys.argv[1] + '/gecko.glb', nodes(J)); tot = [0, 0]; dr = [0, 0]
    for n, p, at, r, a, b in J:
        if a is not None or b is not None: print('%-14s %5d %5d' % (n, len(a) if a is not None else 0, len(b) if b is not None else 0))
        for i, m in enumerate((a, b)):
            if m is not None: k = 2 if n == 'Joint' else 1; tot[i] += len(m) * k; dr[i] += k
    print('one gecko with one waggon and two joints: near', tot[0], 'light', tot[1], 'drawings', dr)
