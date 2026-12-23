# sd_food.py - the food and the things for the table: the words of planet 1. Colours as on the word cards (words.webp), so that a child finds the same thing.
# Longest side = LONG of level 1 (0.85 to 2.2 m), foot at y 0. Spoon, fork, plate and biscuit STAND with their face to +z: that is how one reads them from 10 m; to lay one down turn it by -90 degrees round x.
import math
import numpy as np
import sd_lib as K
from sd_lib import *

PI = math.pi
CRUST, CRUMB, LEAF, LEAF2, GOLD, WOOD, BLUE = '#C4742F', '#FFE3AE', '#4FB848', '#2F8F45', '#FFC928', '#7A4A2C', '#2F6FE8'
def face(out, z, front=True, tint=None, mat='shell'):
    """only the flat face of an outline"""
    k = len(out); P = [(p[0], p[1], z) for p in out]; return Part(P, [(0, 0, 1 if front else -1)] * k, ears(out)).look(mat, tint)
def lobes(part, n, deep, y0=None):
    """n soft ribs round the upright axis"""
    return part.bend(lambda p: np.array([p[0], p[1], p[2]]) * np.array([1 + deep * math.cos(n * math.atan2(p[0], p[2])), 1, 1 + deep * math.cos(n * math.atan2(p[0], p[2]))]))
def leaf(pts, w, up, tint=LEAF):
    """a small leaf along pts (three or more points), seen from both sides; up = where its face looks"""
    n = len(pts); P, F = [], []; U = np.array(up, float) / np.linalg.norm(up); T = [np.subtract(pts[min(i + 1, n - 1)], pts[max(i - 1, 0)]) for i in range(n)]
    for i, p in enumerate(pts):
        t = i / (n - 1); ww = w * math.sin(PI * min(1, 0.12 + 0.88 * t)) ** 0.8 if i < n - 1 else 0.004; s = np.cross(T[i] / np.linalg.norm(T[i]), U); P += [np.array(p) + s * ww, np.array(p) - U * w * 0.16, np.array(p) - s * ww]
    for i in range(n - 1): a = i * 3; F += [(a, a + 1, a + 4), (a, a + 4, a + 3), (a + 1, a + 2, a + 5), (a + 1, a + 5, a + 4)]
    P = np.array(P); return [Part(P, [U] * len(P), F).look('colour', tint), Part(P - U * 0.012, [-U] * len(P), F).look('colour', tint)]


def egg():
    q = K.q; m = q(12, 6); pr = []
    for i in range(m + 1):
        a = PI * i / m; r = 0.32 * math.sin(a) * (1 + 0.14 * math.cos(a)); y = 0.425 - 0.425 * math.cos(a); e = 1e-3; dr = 0.32 * (math.sin(a + e) * (1 + 0.14 * math.cos(a + e)) - math.sin(a - e) * (1 + 0.14 * math.cos(a - e))); dy = 0.425 * (math.cos(a - e) - math.cos(a + e)); l = math.hypot(dr, dy); pr.append((r if 0 < i < m else 0, y, dy / l, -dr / l))
    return Node('Egg', [lathe(pr, q(22, 9)).look('shell', '#F3D9B4', lambda p, n: 0.86 + 0.14 * min(1, p[1] / 0.35))])

def cup():
    q = K.q; n = q(26, 11); R = '#EC3B2C'
    P = [turned([(0, 0.02), (0.27, 0), (0.42, 0.1), (0.45, 0.94)], [0, .04, .13, 0], n, q(3, 1)).look('colour', R, lambda p, nn: 0.8 + 0.2 * min(1, p[1] / 0.4)), turned([(0.45, 0.94), (0.46, 1.0), (0.4, 1.0), (0.385, 0.94)], [0, .03, .03, 0], n, q(2, 1)).look('colour', R),
         turned([(0.385, 0.94), (0.36, 0.2), (0.26, 0.09), (0, 0.08)], [0, .1, .06, 0], n, q(2, 1)).look('shell', CREAM, lambda p, nn: 0.62 + 0.38 * min(1, p[1] / 0.8))]
    sec = [(x * 0.62, y, nx, ny * 0.62) for x, y, nx, ny in arc(0, 0, 0.085, 0, 360 - 360 / q(10, 5), q(10, 5) - 1)]; path = [(0.41, 0.78, 0), (0.62, 0.8, 0), (0.74, 0.68, 0), (0.75, 0.5, 0), (0.68, 0.33, 0), (0.55, 0.23, 0), (0.41, 0.24, 0)] if K.L == 0 else [(0.41, 0.78, 0), (0.7, 0.76, 0), (0.72, 0.34, 0), (0.41, 0.24, 0)]
    P.append(sweep([(y, x, ny, nx) for x, y, nx, ny in sec][::-1], path, up=(0, 0, 1), caps=False).look('colour', R)); return Node('Cup', [p.at(-0.14, 0, 0) for p in P])

def glass():
    q = K.q; n = q(26, 11)
    w = [turned([(0, 0), (0.3, 0), (0.39, 1.22)], [0, .04, 0], n, q(2, 1)).look('dark', '#CFEBFA'), turned([(0.36, 1.22), (0.275, 0.13), (0, 0.12)], [0, .05, 0], n, q(2, 1)).look('dark', '#CFEBFA')]
    rim = [turned([(0.39, 1.22), (0.392, 1.25), (0.358, 1.25), (0.36, 1.22)], [0, .012, .012, 0], n, 1).look('shell', '#EAF7FF'), turned([(0.29, 0.012), (0.306, 0.03), (0.306, 0.06)], [0, .01, 0], n, 1).look('shell', '#EAF7FF')]
    return Node('Glass', rim, kids=[Node('Glass_Glass', w)])

def plate():
    q = K.q; n = q(36, 14); prof = [([(0, 0.0), (0.36, 0.0), (0.42, 0.035), (0.67, 0.12)], [0, .03, .08, 0], 'shell', PEARL, 1), ([(0.67, 0.12), (0.69, 0.135), (0.665, 0.15)], [0, .012, 0], 'shell', PEARL, 1), ([(0.665, 0.15), (0.555, 0.112)], 0, 'colour', BLUE, 1), ([(0.555, 0.112), (0.43, 0.07), (0.38, 0.045), (0, 0.045)], [0, .06, .05, 0], 'shell', CREAM, 1)]
    P = [turned(p, r, n, q(2, 1)).look(m, t).turn('x', 90).at(0, 0.688, 0) for p, r, m, t, _ in prof]; return Node('Plate', P)

def spoon():
    q = K.q; m = q(14, 7); k = q(10, 5)
    # the bowl: an egg shaped dish, front hollow; the handle: a flat bar that grows wider, with a red grip
    dish, back = [], []; rows = [(t, 0.0) for t in np.linspace(0, 1, k + 1)]
    f = lambda t, u, o: ((0.235 * math.sin(PI * min(1, t * 0.97 + 0.015)) ** 0.62 * (1.06 - 0.22 * t)) * u, 0.85 + 0.6 * t, 0.02 - (0.10 * (1 - u * u) * math.sin(PI * t) ** 0.7) + o)
    for o, sg in ((0.018, 1), (-0.018, -1)):
        P, F = [], []; us = np.linspace(-1, 1, q(9, 5))
        for t in np.linspace(0, 1, k + 1): P += [f(t, u, o * (1 - 0.7 * abs(u) ** 6)) for u in us]
        c = len(us)
        for i in range(k):
            for j in range(c - 1): a = i * c + j; F += [(a, a + 1, a + c + 1), (a, a + c + 1, a + c)]
        P, F = np.array(P), np.array(F); N = np.zeros_like(P); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        for i in range(3): np.add.at(N, F[:, i], g)
        dish.append(Part(P, N * sg, F).look('metal'))
    rim = [f(t, 1, 0) for t in np.linspace(0, 1, k + 1)] + [f(t, -1, 0) for t in np.linspace(1, 0, k + 1)][1:-1]
    P = dish + [tube(rim, 0.022, q(6, 4), closed=True).look('metal')]
    return Node('Spoon', P + grip())
def grip():
    q = K.q; sec = [(x, y, nx, ny) for x, y, nx, ny in rnd([(-0.07, -0.035), (0.07, -0.035), (0.07, 0.035), (-0.07, 0.035)], 0.034, q(3, 1), True)]
    return [sweep([(x * 0.62, y * 0.7, nx, ny) for x, y, nx, ny in sec], [(0, 0.5, 0), (0, 0.7, 0.0), (0, 0.9, 0.0)], up=(0, 0, 1)).look('metal'), sweep(sec, [(0, 0.03, 0), (0, 0.09, 0), (0, 0.3, 0), (0, 0.47, 0), (0, 0.53, 0)], up=(0, 0, 1), size=lambda t: [0.72, 1.12, 1.0, 0.86, 0.66][round(t * 4)]).look('colour', '#EC3B2C')]
def fork():
    q = K.q; P = []; z = lambda y: 0.05 * math.sin(PI * max(0, min(1, (y - 0.82) / 0.62)))
    o = rnd([(-0.05, 0.84), (0.05, 0.84), (0.2, 0.98), (0.2, 1.1), (-0.2, 1.1), (-0.2, 0.98)], [.01, .01, .12, .02, .02, .12], q(3, 1), True); P.append(slab(o, 0.05, 0.016, 1).look('metal'))
    for i in range(4):
        x = -0.17 + i * 0.1133; P.append(tube([(x, 1.07, 0), (x, 1.3, 0.012), (x, 1.43, 0.03)], 0.034, q(7, 4), dome=q(2, 1), taper=lambda t: 1 - 0.45 * t).look('metal'))
    return Node('Fork', P + grip())

def apple():
    q = K.q; n = q(24, 10); pr = rnd([(0, 0.09), (0.12, 0.02), (0.27, 0.05), (0.42, 0.3), (0.43, 0.52), (0.3, 0.72), (0.14, 0.73), (0, 0.6)], [0, .06, .14, .22, .2, .13, .07, 0], q(3, 1))
    b = lobes(lathe(pr, n), 5, 0.025).look('colour', '#E5272A', lambda p, nn: lin('#E5272A') * (0.8 + 0.2 * min(1, p[1] / 0.4)) + (lin('#FFC24A') - lin('#E5272A')) * (0.55 * max(0, math.cos(math.atan2(p[0], p[2]) - 0.7)) ** 3 * max(0, min(1, (p[1] - 0.25) / 0.4))))
    return Node('Apple', [b, tube([(0, 0.6, 0), (0.015, 0.74, 0), (0.07, 0.88, 0)], 0.026, q(6, 4), dome=1, taper=lambda t: 1 + 0.4 * t).look('colour', WOOD)] + leaf([(0.03, 0.78, 0), (0.13, 0.86, 0.03), (0.26, 0.88, 0.06), (0.38, 0.82, 0.08)] if K.L == 0 else [(0.03, 0.78, 0), (0.2, 0.88, 0.05), (0.38, 0.82, 0.08)], 0.09, (-0.15, 1, 0.35)))

def tomato():
    q = K.q; n = q(24, 12); pr = rnd([(0, 0.05), (0.16, 0.0), (0.36, 0.1), (0.44, 0.34), (0.34, 0.58), (0.14, 0.6), (0, 0.54)], [0, .08, .16, .2, .16, .07, 0], q(3, 1)); T = '#F4452A'
    P = [lobes(lathe(pr, n), 6, 0.035).look('colour', T, lambda p, nn: 0.8 + 0.2 * min(1, p[1] / 0.3))]
    for i in range(6):
        a = 2 * PI * i / 6 + 0.26; s, c = math.sin(a), math.cos(a); P += leaf([(s * 0.02, 0.6, c * 0.02), (s * 0.13, 0.655, c * 0.13), (s * 0.25, 0.625, c * 0.25), (s * 0.34, 0.565, c * 0.34)] if K.L == 0 else [(s * 0.02, 0.61, c * 0.02), (s * 0.18, 0.65, c * 0.18), (s * 0.34, 0.565, c * 0.34)], 0.055, (s * 0.25, 1, c * 0.25))
    P.append(tube([(0, 0.56, 0), (0.01, 0.68, 0), (0.05, 0.78, 0.01)], 0.032, q(6, 4), dome=1).look('colour', LEAF2)); return Node('Tomato', P)

def banana():
    q = K.q; k = q(13, 6); th = lambda t: math.radians(218 + 112 * t); path = [(math.cos(th(i / k)) * 0.68, 0.79 + math.sin(th(i / k)) * 0.66, 0) for i in range(k + 1)]
    sz = lambda t: 0.4 + 0.6 * math.sin(PI * min(1, max(0, 0.06 + 0.9 * t))) ** 0.55
    sec = rnd([(0.15 * math.cos(a), 0.15 * math.sin(a)) for a in (2 * PI * (i + 0.5) / 5 for i in range(5))], 0.09, q(2, 1), True)
    b = sweep(sec, path, up=(0, 0, 1), size=sz).look('colour', GOLD, lambda p, n: lin(GOLD) * (0.84 + 0.16 * min(1, max(0, n[1] + 0.6))) + (lin('#A9C63A') - lin(GOLD)) * 0.5 * max(0, (abs(p[0]) - 0.4) / 0.2))
    tips = [tube([path[-1], np.add(path[-1], np.multiply(np.subtract(path[-1], path[-2]), 0.9 if K.L == 0 else 0.5)) + np.array([0.03, 0.02, 0])], 0.062, q(6, 5), dome=1, taper=lambda t: 1 - 0.1 * t).look('colour', '#7F8F2C'), ball(0.066, n=q(7, 5)).at(*path[0]).look('colour', '#5B3A22')]
    lo = min(p.P[:, 1].min() for p in [b]); return Node('Banana', [p.at(-0.03, -lo, 0) for p in [b] + tips])

def bread_out(s=1.0):
    q = K.q; return rnd([(-0.40 * s, 0.0 + 0.04 * (1 - s)), (0.40 * s, 0.04 * (1 - s)), (0.41 * s, 0.46), (0.5 * s, 0.56), (0.42 * s, 0.86 * s + 0.03 * (1 - s)), (-0.42 * s, 0.86 * s + 0.03 * (1 - s)), (-0.5 * s, 0.56), (-0.41 * s, 0.46)], [.07 * s, .07 * s, .08, .13 * s, .24 * s, .24 * s, .13 * s, .08], q(3, 1), True)
def bread():
    q = K.q; P = []; O = bread_out(); dark = lambda p, n: 0.72 + 0.28 * min(1, max(0, p[1] / 0.5)) + 0.06 * max(0, n[1])
    # the loaf along x: its heel round, its cut side to the right; two slices lie beside it
    body = slab(O, 1.18, 0.0, 1, 0.16, caps=(0, 1)); body = slab(O, 1.18, 0.0, q(3, 1), 0.2, caps=(0, 1)); P.append(body.turn('y', 90).at(-0.33, 0, 0).look('colour', CRUST, dark)); P.append(face(O, 0.59).turn('y', 90).at(-0.33, 0, 0).look('shell', CRUMB, lambda p, n: lin(CRUMB)))
    for i in range(q(3, 2)):                                          # (three cuts in the crust: pale and a little proud)
        x = -0.7 + i * q(0.32, 0.45); P.append(tube([(x - 0.1, 0.842, -0.26), (x, 0.875, 0), (x + 0.1, 0.842, 0.26)], 0.045, q(6, 4), dome=1).look('shell', '#F2C88A'))
    for x, r, dy in ((0.42, 6, 0), (0.72, 13, 0)):
        s = [slab(O, 0.15, 0.025, 1, 0.025, caps=(0, 0)).look('colour', CRUST, dark), face([(px - nx * 0.025, py - ny * 0.025, nx, ny) for px, py, nx, ny in O], 0.075, True, CRUMB), face([(px - nx * 0.025, py - ny * 0.025, nx, ny) for px, py, nx, ny in O], -0.075, False, CRUMB)]
        P += [p.turn('y', 90).turn('z', -r).at(x, dy + 0.0, 0) for p in s]
    lo = min(p.P[:, 1].min() for p in P); return Node('Bread', [p.at(0, -lo, 0) for p in P])

def milk():
    q = K.q; w = 0.92; O = rect(w, w, 0.1, q(3, 1)); W = '#FBFAF6'
    ring = lambda y0, y1, b0, m, t: slab(O, y1 - y0, 0, q(2, 1), b0, caps=(0, 1 if b0 else 0)).lay().at(0, (y0 + y1) / 2, 0).look(m, t)
    P = [ring(0, 0.62, 0.06, 'colour', BLUE), ring(0.62, 1.5, 0, 'shell', W)]
    wave = rnd([(-w / 2 + 0.1, 0.6)] + [(-w / 2 + 0.1 + (w - 0.2) * i / q(12, 6), 0.7 + 0.055 * math.sin(i / q(12, 6) * 4 * PI)) for i in range(q(12, 6) + 1)][::-1][:0] + [(w / 2 - 0.1, 0.6)] + [(w / 2 - 0.1 - (w - 0.2) * i / q(12, 6), 0.7 + 0.055 * math.sin(i / q(12, 6) * 4 * PI)) for i in range(q(12, 6) + 1)], 0.004, 1, True)
    for a in (0, 180): P.append(slab(wave, 0.02, 0.008, 1, 0, caps=(1, 0)).at(0, 0, w / 2 + 0.01).turn('y', a).look('colour', BLUE))
    d = [(0, 1.42)] + [(0.13 * math.cos(b), 1.1 + 0.13 * math.sin(b)) for b in (math.radians(20 - 220 * i / q(9, 5)) for i in range(q(9, 5) + 1))]; d = rnd(d[::-1], 0.012, 1, True)
    for a in (0, 180): P.append(slab(d, 0.05, 0.02, 1, 0, caps=(1, 0)).at(0, 0, w / 2 + 0.02).turn('y', a).look('colour', BLUE))
    g = rnd([(-w / 2, 1.5), (w / 2, 1.5), (w / 2, 1.53), (0.05, 1.93), (0.05, 2.16), (-0.05, 2.16), (-0.05, 1.93), (-w / 2, 1.53)], [.01, .01, .02, .03, .03, .03, .03, .02], q(2, 1), True); P.append(slab(g, w, 0.03, 1).look('shell', W))
    cap = [turned([(0.15, 0), (0.15, 0.03), (0.12, 0.04), (0.12, 0.15), (0, 0.16)], [0, .01, 0, .03, 0], q(14, 7), q(2, 1)).look('colour', '#EC3B2C')]; P += [c.turn('z', -48.5).at(0.27, 1.73, 0) for c in cap]
    return Node('Milk', P)

def biscuit():
    q = K.q; n = q(36, 16); o = rnd([((0.485 + 0.015 * math.cos(9 * a)) * math.cos(a), 0.5 + (0.485 + 0.015 * math.cos(9 * a)) * math.sin(a)) for a in (2 * PI * i / n for i in range(n))], 1e-6, 1, True); B = '#DE9C50'
    P = [slab(o, 0.2, 0.075, q(3, 1)).look('colour', B, lambda p, nn: 1.0 if nn[2] > 0.5 else 0.8)]
    for i, (x, y, r) in enumerate([(0.02, 0.52, 0.07), (0.23, 0.7, 0.062), (-0.21, 0.72, 0.066), (0.2, 0.3, 0.066), (-0.17, 0.28, 0.06), (0.35, 0.5, 0.05), (-0.36, 0.48, 0.055), (0.02, 0.86, 0.05), (0.04, 0.13, 0.05)][:q(9, 7)]):
        P.append(ball(r, r * 0.9, r * 0.75, q(9, 5), q(3, 2), 0 if K.L else -0, 90).turn('x', 90).turn('z', i * 37).at(x, y, 0.094).look('colour', '#4E2A1A'))
    return Node('Biscuit', P)

def cheese():
    """a wedge that shows its cut side to the front: height 0.66, with real round holes"""
    q = K.q; Y, H = '#FFC72E', 0.66; A, B, C = np.array([-0.55, 0.0, 0.30]), np.array([0.55, 0.0, 0.10]), np.array([-0.40, 0.0, -0.42]); P = []; b = 0.045
    o = rnd([(A[0], -A[2]), (B[0], -B[2]), (C[0], -C[2])], [.05, .07, .05], q(3, 1), True); full = slab(o, H, b, q(2, 1)).lay().at(0, H / 2, 0).look('shell', Y, lambda p, n: 0.86 + 0.14 * p[1] / H)
    # the front side gets holes: its flat part goes and comes back with holes and bowls
    m = np.array([B[2] - A[2], 0, -(B[0] - A[0])]); m = -m / np.linalg.norm(m) if m[2] > 0 else m / np.linalg.norm(m); m = m if m[2] > 0 else -m; u = (B - A) / np.linalg.norm(B - A)
    side = lambda p, n: abs(n @ m - 1) < 1e-3
    F0 = [t for t, bad in zip(full.F, [side(p, n) for p, n in zip(full.P[full.F].mean(1), full.N[full.F].mean(1))]) if bad]; V = full.P[np.unique(F0)]; full.drop(side); P.append(full)
    x = (V - A) @ u; x0, x1, y0, y1 = x.min(), x.max(), V[:, 1].min(), V[:, 1].max(); w0 = ((V - A) @ m).mean(); to = lambda a, c, d=0.0: A + u * a + np.array([0, c, 0]) + m * (w0 + d)
    hs = [(0.22, 0.42, 0.095), (0.47, 0.2, 0.075), (0.6, 0.46, 0.062), (0.83, 0.28, 0.07), (0.2, 0.15, 0.05)][:q(5, 3)]; k = q(12, 7); hl = [[(cx + r * math.cos(2 * PI * i / k), cy + r * math.sin(2 * PI * i / k)) for i in range(k)] for cx, cy, r in hs]
    rect_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; pts = rect_ + [p for h in sorted(hl, key=lambda h: -max(p[0] for p in h)) for p in h[::-1]]; T = ears(rect_, [h[::-1] for h in hl]); P.append(Part([to(*p) for p in pts], [m] * len(pts), T).look('shell', Y, lambda p, n: 0.86 + 0.14 * p[1] / H))
    for (cx, cy, r), h in zip(hs, hl):
        rows = [(1.0, 0.0), (0.86, 0.5), (0.5, 0.86)][:q(3, 2)]; Pp = [to(cx + (px - cx) * s, cy + (py - cy) * s, -d * r * 0.8) for s, d in rows for px, py in h] + [to(cx, cy, -r * 0.8)]; Nn = [(np.array(to(cx, cy, r * 0.25)) - p) for p in Pp]; F = []
        for i in range(len(rows) - 1):
            for j in range(k): F += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k), (i * k + j, (i + 1) * k + (j + 1) % k, (i + 1) * k + j)]
        F += [((len(rows) - 1) * k + j, (len(rows) - 1) * k + (j + 1) % k, len(rows) * k) for j in range(k)]; P.append(Part(Pp, Nn, F).look('shell', '#E89A18'))
    return Node('Cheese', P)

PIECES = [egg, cup, spoon, fork, apple, bread, milk, biscuit, glass, plate, cheese, banana, tomato]
