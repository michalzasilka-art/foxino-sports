# sd_food.py - the food and the things for the table: the words of planet 1. Colours as on the word cards (words.webp), so that a child finds the same thing.
# Longest side = LONG of level 1 (0.85 to 2.2 m), foot at y 0. Spoon, fork, plate and biscuit STAND with their face to +z: that is how one reads them from 10 m; to lay one down turn it by -90 degrees round x.
import math
import numpy as np
import sd_lib as K
from sd_lib import *

PI = math.pi
CRUST, CRUMB, LEAF, LEAF2, GOLD, WOOD, BLUE = '#C4742F', '#FFE3AE', '#4FB848', '#2F8F45', '#FFC928', '#7A4A2C', '#2F6FE8'
def curve(pts, n):
    P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; m = len(P) - 3; o = []
    for i in range(n + 1):
        t = i / n * m; k = min(m - 1, int(t)); t -= k; a, b, c, d = P[k:k + 4]; o.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o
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
    P = np.array(P); Q = P.copy(); Q[1::3] -= U * w * 0.12; return [Part(P, [U] * len(P), F).look('colour', tint), Part(Q, [-U] * len(P), F).look('colour', tint)]   # (both sides meet at the edge)


def egg():
    q = K.q; m = q(12, 6); pr = []
    for i in range(m + 1):
        a = PI * i / m; r = 0.32 * math.sin(a) * (1 + 0.14 * math.cos(a)); y = 0.425 - 0.425 * math.cos(a); e = 1e-3; dr = 0.32 * (math.sin(a + e) * (1 + 0.14 * math.cos(a + e)) - math.sin(a - e) * (1 + 0.14 * math.cos(a - e))); dy = 0.425 * (math.cos(a - e) - math.cos(a + e)); l = math.hypot(dr, dy); pr.append((r if 0 < i < m else 0, y, dy / l, -dr / l))
    return Node('Egg', [lathe(pr, q(22, 9)).look('shell', '#F3D9B4', lambda p, n: 0.86 + 0.14 * min(1, p[1] / 0.35))])

def cup():
    q = K.q; n = q(20, 11); R = '#EC3B2C'
    P = [turned([(0, 0.02), (0.27, 0), (0.42, 0.1), (0.45, 0.94)], 0 if K.L else [0, .04, .13, 0], n, [1, 1, 2, 1]).look('colour', R, lambda p, nn: 0.8 + 0.2 * min(1, p[1] / 0.4)), turned([(0.45, 0.94), (0.46, 1.0), (0.4, 1.0), (0.385, 0.94)], 0 if K.L else [0, .03, .03, 0], n, 1).look('colour', R),
         turned([(0.385, 0.94), (0.375, 0.84)], 0, n, 1).look('shell', CREAM), lathe([(0.377, 0.85, 0, 1), (0.29, 0.85, 0, 1)], n).look('colour', '#C58A4E'), lathe([(0.29, 0.85, 0, 1), (0, 0.85, 0, 1)], n).look('colour', '#5B2F18')]   # (full of coffee)
    m = q(8, 5); sec = [(x * 0.62, y, nx, ny * 0.62) for x, y, nx, ny in arc(0, 0, 0.09, 0, 360 - 360 / m, m - 1)]; path = curve([(0.4, 0.8, 0), (0.62, 0.8, 0), (0.76, 0.58, 0), (0.66, 0.3, 0), (0.39, 0.24, 0)], q(10, 5))
    P.append(sweep([(y, x, ny, nx) for x, y, nx, ny in sec][::-1], path, up=(0, 0, 1), caps=False).look('colour', R)); return Node('Cup', [p.at(-0.14, 0, 0) for p in P])

def glass():
    """clear, so what one sees from far are its blue lines and the straw"""
    q = K.q; n = q(20, 11); R = lambda y: 0.3 + 0.09 * y / 1.2
    w = [lathe([(R(.13), 0.13, 1, -.07), (R(1.18), 1.18, 1, -.07)], n).look('glass'), lathe([(R(1.18) - .03, 1.18, -1, .07), (R(.13) - .03, 0.13, -1, .07)], n).look('glass')]
    band = lambda a, b, o: [turned([(R(a) - .028 - o, a), (R(a) + o, a), (R(b) + o, b), (R(b) - .028 - o, b), (R(a) - .028 - o, a)], 0, n, 1).look('colour', BLUE)]
    rim = [turned([(R(1.17), 1.17), (0.4, 1.25), (0.355, 1.25), (0.355, 1.17)], 0 if K.L else [0, .015, .015, 0], n, 1).look('colour', BLUE), turned([(0, 0), (0.3, 0), (0.312, 0.14), (0, 0.14)], 0 if K.L else [0, .04, .02, 0], n, 1).look('shell', '#D3ECFF')] + band(0.84, 0.94, .012)
    m = q(7, 4); a, b = np.array([-0.17, 0.16, 0.03]), np.array([0.3, 1.62, 0.0])
    for i in range(m): rim.append(tube([a + (b - a) * i / m, a + (b - a) * (i + 1) / m], 0.05, q(7, 4), dome=0).drop(lambda p, nn, i=i, t=(b - a) / np.linalg.norm(b - a): nn @ t > 0.9 and i < m - 1 or nn @ t < -0.9 and i > 0).look('shell' if i % 2 else 'colour', CREAM if i % 2 else '#EC3B2C'))
    return Node('Glass', rim, kids=[Node('Glass_Glass', w)])

def plate():
    q = K.q; n = q(28, 14); prof = [([(0, 0.0), (0.36, 0.0), (0.42, 0.035), (0.67, 0.12)], [0, .03, .08, 0], 'shell', PEARL, 1), ([(0.67, 0.12), (0.69, 0.135), (0.665, 0.15)], [0, .012, 0], 'shell', PEARL, 1), ([(0.665, 0.15), (0.53, 0.104)], 0, 'colour', '#EC3B2C', 1), ([(0.53, 0.104), (0.43, 0.07), (0.38, 0.045), (0, 0.045)], [0, .06, .05, 0], 'shell', CREAM, 1)]
    P = [turned(p, r if K.L == 0 else 0, n, 1).look(m, t).turn('x', 90).at(0, 0.688, 0) for p, r, m, t, _ in prof]; return Node('Plate', P)

def spoon():
    q = K.q; m = q(14, 7); k = q(10, 6); TT = [(1 - math.cos(PI * i / k)) / 2 for i in range(k + 1)]
    # the bowl: an egg shaped dish, front hollow; the handle: a flat bar that grows wider, with a red grip
    dish, back = [], []; rows = []
    f = lambda t, u, o: ((0.3 * math.sin(PI * min(1, t * 0.965 + 0.02)) ** 0.52 * (1.0 - 0.1 * t)) * u, 0.78 + 0.67 * t, 0.02 - (0.12 * (1 - u * u) * math.sin(PI * t) ** 0.7) + o)
    for o, sg in ((0.018, 1), (-0.018, -1)):
        P, F = [], []; us = np.linspace(-1, 1, q(9, 5))
        for t in TT: P += [f(t, u, o * (1 - 0.7 * abs(u) ** 6)) for u in us]
        c = len(us)
        for i in range(k):
            for j in range(c - 1): a = i * c + j; F += [(a, a + 1, a + c + 1), (a, a + c + 1, a + c)]
        P, F = np.array(P), np.array(F); N = np.zeros_like(P); g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        for i in range(3): np.add.at(N, F[:, i], g)
        dish.append(Part(P, N * sg, F).look('metal'))
    rim = [f(t, 1, 0) for t in TT] + [f(t, -1, 0) for t in TT[::-1]][1:-1]
    P = dish + [tube(rim, 0.03, q(6, 3), closed=True).look('metal')]
    return Node('Spoon', P + grip())
def grip():
    q = K.q; sec = rnd([(-0.1, -0.05), (0.1, -0.05), (0.1, 0.05), (-0.1, 0.05)], 0.048, 2, True) if K.L == 0 else [(-0.1, 0, -1, 0), (0, -0.05, 0, -1), (0.1, 0, 1, 0), (0, 0.05, 0, 1)]
    return [sweep([(x * 0.62, y * 0.7, nx, ny) for x, y, nx, ny in sec], [(0, 0.5, 0), (0, 0.7, 0.0), (0, 0.9, 0.0)], up=(0, 0, 1)).look('metal'), sweep(sec, [(0, 0.03, 0), (0, 0.09, 0), (0, 0.3, 0), (0, 0.47, 0), (0, 0.53, 0)], up=(0, 0, 1), size=lambda t: [0.72, 1.12, 1.0, 0.86, 0.66][round(t * 4)]).look('colour', '#EC3B2C')]
def fork():
    q = K.q; P = []; z = lambda y: 0.05 * math.sin(PI * max(0, min(1, (y - 0.82) / 0.62)))
    o = rnd([(-0.07, 0.78), (0.07, 0.78), (0.26, 0.92), (0.26, 1.08), (-0.26, 1.08), (-0.26, 0.92)], [q(.02, 0), q(.02, 0), .13, q(.024, 0), q(.024, 0), .13], q(3, 1), True); P.append(slab(o, 0.075, q(0.018, 0), 1).look('metal'))
    for i in range(4):
        x = -0.215 + i * 0.1433; P.append(tube([(x, 1.03, 0), (x, 1.27, 0.012), (x, 1.41, 0.03)] if K.L == 0 else [(x, 1.03, 0), (x, 1.43, 0.02)], 0.044, q(6, 4), dome=1, taper=lambda t: 1 - 0.45 * t).look('metal'))
    return Node('Fork', P + grip())

def apple():
    q = K.q; n = q(18, 10); pr = rnd([(0, 0.09), (0.12, 0.02), (0.27, 0.05), (0.42, 0.3), (0.43, 0.52), (0.3, 0.72), (0.14, 0.73), (0, 0.6)], [0, .06, .14, .22, .2, .13, .07, 0], 2) if K.L == 0 else rnd([(0, 0.04), (0.3, 0.02), (0.46, 0.42), (0.28, 0.76), (0, 0.62)], [0, .16, .3, .14, 0], 1)
    b = lobes(lathe(pr, n), 5, 0.025).look('colour', '#E5272A', lambda p, nn: lin('#E5272A') * (0.8 + 0.2 * min(1, p[1] / 0.4)) + (lin('#FFC24A') - lin('#E5272A')) * (0.55 * max(0, math.cos(math.atan2(p[0], p[2]) - 0.7)) ** 3 * max(0, min(1, (p[1] - 0.25) / 0.4))))
    return Node('Apple', [b, tube([(0, 0.6, 0), (0.015, 0.74, 0), (0.07, 0.88, 0)], 0.026, q(6, 4), dome=1, taper=lambda t: 1 + 0.4 * t).look('colour', WOOD)] + leaf([(0.03, 0.78, 0), (0.13, 0.86, 0.03), (0.26, 0.88, 0.06), (0.38, 0.82, 0.08)] if K.L == 0 else [(0.03, 0.78, 0), (0.2, 0.88, 0.05), (0.38, 0.82, 0.08)], 0.09, (-0.15, 1, 0.35)))

def tomato():
    q = K.q; n = q(18, 12); pr = rnd([(0, 0.05), (0.16, 0.0), (0.36, 0.1), (0.44, 0.34), (0.34, 0.58), (0.14, 0.6), (0, 0.54)], [0, .08, .16, .2, .16, .07, 0], 2) if K.L == 0 else rnd([(0, 0.03), (0.3, 0.02), (0.47, 0.34), (0.3, 0.63), (0, 0.56)], [0, .14, .26, .14, 0], 1); T = '#F4452A'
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
    q = K.q; return rnd([(-0.40 * s, 0.0 + 0.04 * (1 - s)), (0.40 * s, 0.04 * (1 - s)), (0.41 * s, 0.46), (0.5 * s, 0.56), (0.42 * s, 0.86 * s + 0.03 * (1 - s)), (-0.42 * s, 0.86 * s + 0.03 * (1 - s)), (-0.5 * s, 0.56), (-0.41 * s, 0.46)], [.11 * s, .11 * s, .08, .13 * s, .24 * s, .24 * s, .13 * s, .08], q(3, 1), True)
def bread():
    q = K.q; P = []; O = bread_out(); dark = lambda p, n: 0.72 + 0.28 * min(1, max(0, p[1] / 0.5)) + 0.06 * max(0, n[1])
    # the loaf along x: its heel round, its cut side to the right; two slices lie beside it
    body = slab(O, 1.18, 0.0, q(3, 1), 0.105, caps=(0, 1)); P.append(body.turn('y', 90).at(-0.33, 0, 0).look('colour', CRUST, dark)); P.append(face(O, 0.59).turn('y', 90).at(-0.33, 0, 0).look('shell', CRUMB, lambda p, n: lin(CRUMB)))
    for i in range(q(3, 2)):                                          # (three cuts in the crust: pale and a little proud)
        x = -0.7 + i * q(0.32, 0.45); P.append(tube([(x - 0.1, 0.842, -0.26), (x, 0.875, 0), (x + 0.1, 0.842, 0.26)], 0.045, q(6, 3), dome=1).look('shell', '#F2C88A'))
    for x, r, dy in ((0.42, 6, 0), (0.72, 13, 0)):
        s = [slab(O, 0.15, q(0.025, 0), 1, q(0.025, 0), caps=(0, 0)).look('colour', CRUST, dark), face([(px - nx * q(.025, 0), py - ny * q(.025, 0), nx, ny) for px, py, nx, ny in O], 0.075, True, CRUMB), face([(px - nx * q(.025, 0), py - ny * q(.025, 0), nx, ny) for px, py, nx, ny in O], -0.075, False, CRUMB)]
        P += [p.turn('y', 90).turn('z', -r).at(x, dy + 0.0, 0) for p in s]
    lo = min(p.P[:, 1].min() for p in P); return Node('Bread', [p.at(0, -lo, 0) for p in P])

def milk():
    q = K.q; w = 0.92; O = rect(w, w, q(0.1, 0.07), q(2, 1)); W = '#FBFAF6'
    ring = lambda y0, y1, b0, m, t: slab(O, y1 - y0, 0, q(2, 1), b0, caps=(0, 1 if b0 else 0)).lay().at(0, (y0 + y1) / 2, 0).look(m, t)
    P = [ring(0, 0.62, 0.06, 'colour', BLUE), ring(0.62, 1.5, 0, 'shell', W), None if K.L else slab(O, 0.1, 0, 1, 0, caps=(1, 0)).drop(lambda p, n: abs(n[2]) < .5).lay().at(0, 1.45, 0).look('shell', W)]
    wave = rnd([(-w / 2 + 0.1, 0.08)] + [(-w / 2 + 0.1 + (w - 0.2) * i / q(18, 8), 0.621 + 0.07 * (1 - math.cos(i / q(18, 8) * 4 * PI))) for i in range(q(18, 8) + 1)][::-1][:0] + [(w / 2 - 0.1, 0.08)] + [(w / 2 - 0.1 - (w - 0.2) * i / q(18, 8), 0.621 + 0.07 * (1 - math.cos(i / q(18, 8) * 4 * PI))) for i in range(q(18, 8) + 1)], 0.004, 1, True)
    for a in (0, 180): P.append((slab(wave, 0.02, 0.003, 1, 0, caps=(1, 0)).at(0, 0, w / 2 + 0.01) if K.L == 0 else face(wave, w / 2 + 0.02)).turn('y', a).look('colour', BLUE))
    d = [(0, 1.42)] + [(0.13 * math.cos(b), 1.1 + 0.13 * math.sin(b)) for b in (math.radians(20 - 220 * i / q(9, 5)) for i in range(q(9, 5) + 1))]; d = rnd(d[::-1], [0.03] * (len(d) - 1) + [0.022], 1, True)
    for a in (0, 180): P.append((slab(d, 0.05, 0.02, 1, 0, caps=(1, 0)).at(0, 0, w / 2 + 0.02) if K.L == 0 else face(d, w / 2 + 0.03)).turn('y', a).look('colour', BLUE))
    g = rnd([(-w / 2, 1.5), (w / 2, 1.5), (w / 2, 1.53), (0.05, 1.93), (0.05, 2.16), (-0.05, 2.16), (-0.05, 1.93), (-w / 2, 1.53)], [.014, .014, .014, .03, .03, .03, .03, .014] if K.L == 0 else 0, q(2, 1), True); P.append(slab(g, w, q(0.013, 0), 1).drop(lambda p, n: n[1] < -0.95).look('shell', W))
    cap = [turned([(0.15, 0), (0.15, 0.03), (0.12, 0.04), (0.12, 0.15), (0, 0.16)], [0, .01, 0, .03, 0] if K.L == 0 else 0, q(14, 7), q(2, 1)).look('colour', '#EC3B2C')]; P += [c.turn('z', -48.5).at(0.27, 1.73, 0) for c in cap]
    return Node('Milk', P)

def biscuit():
    q = K.q; n = q(30, 16); o = arc(0, 0.5, 0.5, 0, 360 - 360 / n, n - 1); B = '#DE9C50'
    P = [slab(o, 0.2, 0.075, q(2, 1)).look('colour', B, lambda p, nn: 1.0 if nn[2] > 0.5 else 0.8)]
    for i, (x, y, r) in enumerate([(0.02, 0.52, 0.07), (0.23, 0.7, 0.062), (-0.21, 0.72, 0.066), (0.2, 0.3, 0.066), (-0.17, 0.28, 0.06), (0.35, 0.5, 0.05), (-0.36, 0.48, 0.055), (0.02, 0.86, 0.05), (0.04, 0.13, 0.05)][:q(9, 7)]):
        P.append(ball(r, r * 0.9, r * 0.75, q(8, 5), 2 if K.L == 0 else 1, 0, 90).turn('x', 90).turn('z', i * 37).at(x, y, 0.094).look('colour', '#4E2A1A'))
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

def toast():
    """a slice that stands with its face to +z: dark crust, golden middle on both sides, butter that melts in front"""
    q = K.q; O = bread_out(1.05); b = q(.03, 0); far = lambda k, y=0.45: [(x * k, (yy - y) * k + y, nx, ny) for x, yy, nx, ny in O]; ins = [(x - nx * b, y - ny * b, nx, ny) for x, y, nx, ny in O] if K.L == 0 else far(0.92)
    P = [slab(O, q(0.17, 0.15), b, 1, b, caps=(0, 0) if K.L == 0 else (1, 1)).look('colour', CRUST, lambda p, n: 0.72 + 0.28 * min(1, max(0, p[1] / 0.5)))]
    for f in (1, -1):
        P.append(face(ins, 0.085 * f, f > 0, '#FFDC9E')); m = far(0.78)
        P.append((slab(m, 0.03, 0.012, 1, 0, caps=(1, 0)) if K.L == 0 else face(m, 0.009)).at(0, 0, 0.087).look('shell', '#EBA94E')); P[-1].size(1, 1, f)
    melt = rnd([(-0.2, 0.36), (-0.13, 0.27), (-0.03, 0.31), (0.06, 0.13), (0.14, 0.15), (0.17, 0.3), (0.25, 0.4), (0.22, 0.62), (0.05, 0.69), (-0.16, 0.63)], [.05, .04, .04, .035, .035, .05, .06, .08, .08, .08] if K.L == 0 else 0, 2, True)
    P.append((slab(melt, 0.03, 0.014, 1, 0, caps=(1, 0)) if K.L == 0 else face(melt, 0.015)).at(0, 0, 0.112).look('shell', '#FFD23E'))
    P.append(slab(rect(0.29, 0.29, 0.045, q(2, 1)), 0.1, 0.03 if K.L == 0 else 0, q(2, 1), 0, caps=(1, 0)).turn('z', 14).at(0.02, 0.47, 0.17).look('shell', '#FFF0A0')); return Node('Toast', P)

def jam():
    """a jar: glass foot, red jam, cream label with a strawberry in front and behind, a cloth over the lid in red and white"""
    q = K.q; n = q(20, 10); J = '#CC1B36'; P = [turned([(0, 0), (0.37, 0), (0.405, 0.09)], [0, q(.05, 0), 0], n, 2).look('shell', '#D3ECFF')]
    P.append((turned([(0.405, 0.09), (0.415, 0.64), (0.35, 0.76)], [0, .09, 0], n, 3) if K.L == 0 else soft([(0.405, 0.09), (0.415, 0.62), (0.35, 0.76)], n)).look('colour', J, lambda p, m: 0.78 + 0.22 * min(1, p[1] / 0.4)))
    P.append((turned([(0.405, 0.2), (0.43, 0.2), (0.43, 0.57), (0.405, 0.57)], 0, n, 1) if K.L == 0 else soft([(0.424, 0.2), (0.424, 0.57)], n)).look('shell', '#FFF6E2'))
    berry = rnd([(0, 0.245), (0.125, 0.375), (0.095, 0.485), (-0.095, 0.485), (-0.125, 0.375)], [.045, .07, .05, .05, .07] if K.L == 0 else 0, q(3, 1), True); crown = [(-0.115, 0.52), (-0.07, 0.445), (-0.035, 0.485), (0, 0.435), (0.035, 0.485), (0.07, 0.445), (0.115, 0.52), (0, 0.545)]
    for a in (0, 180):
        P.append((slab(berry, 0.05, 0.02, 1, 0, caps=(1, 0)) if K.L == 0 else face(berry, 0.02)).at(0, 0, 0.433).turn('y', a).look('colour', RED))
        P.append((slab(rnd(crown, 0, 1, True), 0.05, 0, 1, 0, caps=(1, 0)) if K.L == 0 else face(rnd(crown, 0, 1, True), 0.025)).at(0, 0, 0.445).turn('y', a).look('colour', LEAF))
        if K.L == 0:
            for x, y in ((-0.05, 0.4), (0.05, 0.4), (0, 0.345)): P.append(Part([(x, y - 0.022, 0.4595), (x + 0.011, y, 0.4595), (x, y + 0.022, 0.4595), (x - 0.011, y, 0.4595)], [(0, 0, 1)] * 4, [(0, 1, 2), (0, 2, 3)]).turn('y', a).look('shell', '#FFE27A'))
    # the cloth: ten stripes, each hangs down in a small wave
    pr = rnd([(0.5, 0.71), (0.4, 0.83), (0.41, 0.95), (0.3, 1.0), (0, 1.005)], [0, .05, .06, .1, 0], [1, 1, 1, 2, 1]) if K.L == 0 else [(0.49, 0.71, .8, .6), (0.4, 0.84, 1, .1), (0.38, 0.965, .6, .8), (0, 1.005, 0, 1)]
    wave = lambda p: np.array([p[0], p[1], p[2]]) * (lambda k: np.array([k, 1, k]))(1 + 0.07 * math.cos(10 * math.atan2(p[0], p[2])) * min(1, max(0, (0.84 - p[1]) / 0.1)))
    for i in range(10):
        c = lathe(pr, q(2, 1), i * 36 - 18, i * 36 + 18); P.append((c.bend(wave) if K.L == 0 else c).look('shell' if i % 2 else 'colour', '#FFF6E8' if i % 2 else RED))
    u = lathe([(0.36, 0.755, 0, -1), (q(0.5, 0.49), 0.71, -.3, -1)], q(20, 10)).turn('y', 18); P.append((u.bend(wave) if K.L == 0 else u).look('shell', '#E9D9C6')); P.append((torus(0.405, 0.024, 20, 4).at(0, 0.825, 0) if K.L == 0 else lathe([(0.436, 0.8, 1, 0), (0.412, 0.86, 1, 0)], 10).turn('y', 18)).look('colour', GOLD))
    return Node('Jam', P)

def orange():
    """round, with a small green star and one leaf on top (a tomato has six long leaves, an apple a brown stem)"""
    q = K.q; C = '#FF8514'; dip = lambda p: np.array([p[0], p[1] - np.sign(p[1]) * 0.045 * math.exp(-(p[0] ** 2 + p[2] ** 2) / 0.012), p[2]])
    b = ball(0.42, 0.405, 0.42, q(20, 11), q(10, 6)); b = b.bend(dip) if K.L == 0 else b; P = [b.at(0, 0.405, 0).look('colour', C, lambda p, n: lin(C) * (0.78 + 0.22 * min(1, p[1] / 0.4)) + (lin('#FFC04A') - lin(C)) * 0.45 * max(0, n[1]) ** 2)]
    if K.L == 0:                                                     # (small pores: a ball without them looks like a toy ball)
        g = PI * (3 - math.sqrt(5))
        for i in range(34):
            y = 1 - 2 * (i + 0.5) / 34; r = math.sqrt(1 - y * y); d = np.array([r * math.sin(g * i), y, r * math.cos(g * i)])
            if abs(y) > 0.9: continue
            u = np.cross(d, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); m = np.array([0, 0.405, 0]) + d * np.array([.42, .405, .42]) * 1.004; P.append(Part([m + (u * math.cos(w) + v * math.sin(w)) * 0.014 for w in (0, PI / 2, PI, PI * 1.5)], [d] * 4, [(0, 1, 2), (0, 2, 3)]).look('colour', '#DD6206'))
    P.append((slab(rnd(star(5, 0.12, 0.055), 0, 1, True), 0.03, 0, 1, 0, caps=(1, 0)) if K.L == 0 else face(rnd(star(5, 0.12, 0.055), 0, 1, True), 0.012)).lay().at(0, q(0.79, 0.807), 0).look('colour', LEAF2)); P.append(tube([(0, 0.78, 0), (0.005, 0.845, 0)], 0.03, q(6, 4), dome=q(1, 0)).look('colour', WOOD))
    P += leaf([(0.02, 0.81, 0.02), (0.1, 0.885, 0.05), (0.22, 0.9, 0.09), (0.33, 0.845, 0.12)] if K.L == 0 else [(0.02, 0.81, 0.02), (0.17, 0.905, 0.07), (0.33, 0.845, 0.12)], 0.08, (-0.1, 1, 0.4)); lo = P[0].P[:, 1].min(); return Node('Orange', [p.at(0, -lo, 0) for p in P])

def lemon():
    """it lies along x: a point at one end, a green stem with a leaf at the other"""
    q = K.q; C = '#FFE12E'; pr = [(0, -0.5), (0.055, -0.49), (0.08, -0.43), (0.105, -0.375), (0.2, -0.3), (0.285, -0.17), (0.315, 0), (0.285, 0.17), (0.2, 0.31), (0.11, 0.375), (0.07, 0.42), (0, 0.41)] if K.L == 0 else [(0, -0.5), (0.085, -0.46), (0.11, -0.365), (0.265, -0.21), (0.315, 0), (0.25, 0.25), (0.08, 0.41), (0, 0.41)]
    b = soft(pr, q(18, 10), ((0, -1), (0, 1))); P = [b, tube([(0, 0.4, 0), (0.01, 0.47, 0)], 0.032, q(6, 4), dome=q(1, 0)).look('colour', LEAF2)]; b.look('colour', C)
    P = [p.turn('z', 90).turn('z', 7).at(0, 0.33, 0) for p in P]; b.look('colour', C, lambda p, n: lin(C) * (0.8 + 0.2 * min(1, max(0, p[1] / 0.3))) + (lin('#B9D23C') - lin(C)) * 0.6 * max(0, (abs(p[0]) - 0.36) / 0.13))
    return Node('Lemon', P + leaf([(-0.42, 0.29, 0.01), (-0.4, 0.47, 0.03), (-0.31, 0.6, 0.06), (-0.17, 0.7, 0.1)] if K.L == 0 else [(-0.42, 0.29, 0.01), (-0.37, 0.53, 0.05), (-0.17, 0.7, 0.1)], 0.09, (-0.6, 0.7, 0.6)))

# ---------- for a Bip who is a guest (Blender A's bips.glb: metres, he looks to +z)
WIN = (.029, .181, .0255)                                             # half the width, the height and half the height of the window for his heart
BIP = lambda y: float(np.interp(y, [.14, .16, .18, .20, .22, .24], [.0935, .116, .129, .135, .137, .140]))      # the skin of his belly at the height y
def bip_napkin():
    """a napkin tied round him under the eye, one bib in front with a red hem; a round window lets his heart shine through like the picture on the bib. Child of his node body, at 0, 0, 0"""
    q = K.q; n = q(20, 10); P = []; k = lambda y, d: BIP(y) + d
    pr = [(k(.21, .002), .206, .3, -1), (k(.215, .016), .213, 1, -.4), (k(.222, .016), .226, 1, .4), (k(.23, .002), .233, .3, 1)] if K.L == 0 else [(k(.21, .003), .206, 1, -.5), (k(.22, .017), .22, 1, 0), (k(.23, .003), .233, 1, .5)]
    for i in range(10): P.append(lathe(pr, n // 10, i * 36, i * 36 + 36).look('shell' if i % 2 else 'colour', '#FFF6E8' if i % 2 else RED))
    # the bib: upright columns that follow his curve; in every column from the foot: red hem, white, red ring, window, red ring, white
    X = [0, .0145, .025, WIN[0], .0345, .05, .065, .078, .0865, .092] if K.L == 0 else [0, WIN[0], .092]; X = [-x for x in X[:0:-1]] + X; r = .1445; oval = lambda x, a, b: b * math.sqrt(max(0, 1 - (x / a) ** 2)); g = q(.0055, 0)
    def rows(x):
        b = .137 + .02 * (1 - math.sqrt(1 - min(1, max(0, abs(x) - .06) / .032) ** 2)) if K.L == 0 else .137 + .012 * (abs(x) > .06); H, R = oval(x, WIN[0], WIN[2]), oval(x, WIN[0] + g, WIN[2] + g); return [b, b + .0055, WIN[1] - R, WIN[1] - H, WIN[1] + H, WIN[1] + R, .216]
    V, F = [], {RED: [], '#FFF6E8': []}
    for x in X: V += [(math.sin(x / .135) * r, y, math.cos(x / .135) * r) for y in rows(x)]
    for i in range(len(X) - 1):
        side = max(abs(X[i]), abs(X[i + 1])) > .0866 and K.L == 0
        for j, t in enumerate((RED, '#FFF6E8', RED, None, RED, '#FFF6E8')):
            a, b = i * 7 + j, i * 7 + 7 + j
            if t: F[RED if side else t] += [(a, b, b + 1), (a, b + 1, a + 1)]
    for t, f in F.items(): P.append(Part(V, [(v[0], 0.03, v[2]) for v in V], f).look('colour' if t == RED else 'shell', t))
    return Node('BipNapkin', P)
def bip_spoon():
    """a small spoon, 0.21 long; 0, 0, 0 = where he holds it, the bowl at +y, its hollow side to +z"""
    if K.L == 0:
        K.L = 1; P = spoon().parts; K.L = 0; return Node('BipSpoon', [p.at(0, -0.28, 0).size(0.175, 0.15, 0.2) for p in P])
    o = rnd([(0, 0.078), (0.036, 0.105), (0.036, 0.145), (0, 0.176), (-0.036, 0.145), (-0.036, 0.105)], 0, 1, True)
    return Node('BipSpoon', [face(o, 0.004, True, STEEL, 'metal'), face(o, -0.004, False, STEEL, 'metal'), tube([(0, 0.03, 0), (0, 0.085, 0)], 0.009, 3, dome=0).look('metal'), tube([(0, -0.04, 0), (0, 0.035, 0)], 0.016, 4, dome=0).look('colour', '#EC3B2C')])

PIECES = [egg, cup, spoon, fork, apple, bread, milk, biscuit, glass, plate, cheese, banana, tomato, toast, jam, orange, lemon, bip_napkin, bip_spoon]
