# sd_diner.py - the pieces of the SPACE DINER (planet 1 of TINY TEAM). Each function gives one Node (pivot on the floor, front +z) for the distance sd_lib.L.
# Sizes: Foxino 1.6 m, a stool 6 m, the counter 8 m high and 5.5 m deep. Light: turquoise = you can use it, yellow = the way, magenta = careful, warm white = only light.
import math
import numpy as np
import sd_lib as K
from sd_lib import *

PI = math.pi
def shade(y0, y1, a, b=1.0):
    """a soft shade over the height: factor a at y0, b at y1"""
    return lambda p, n: a + (b - a) * max(0, min(1, (p[1] - y0) / (y1 - y0)))
def wrap(part, r):
    """bends a flat piece (its back at z 0) round an upright pole; r = radius or r(y)"""
    R = r if callable(r) else (lambda y: r)
    return part.bend(lambda p: np.array([math.sin(p[0] / R(p[1])) * (R(p[1]) + p[2]), p[1], math.cos(p[0] / R(p[1])) * (R(p[1]) + p[2])]))
def light_ring(r, y, t=0.07, tint=TURQ, n=None):
    if K.L: return lathe([(r + t, y - t, 1, 0), (r + t, y + t, 1, .4), (r - t, y + t, .2, 1)], n or 12).look('glow', tint)
    return torus(r, t, n or 24, 4).at(0, y, 0).look('glow', tint)


# ---------- the counter: one profile (d = how far out from its middle line, y), drawn along a line, a bend, round an end or all the way round a hall
OUT = 2.75                                                           # (the outermost edge of the top)
def counter_rows():
    q = K.q
    if K.L == 1: return [('dark', RUBBER, [(1.72, 0, 1, 0), (1.72, 0.86, 1, 0)]), ('metal', STEEL, rnd([(1.72, 0.82), (2.16, 0.82), (2.16, 1.16), (2.0, 1.16)], 0, 1)), ('red', RED, rnd([(2.02, 1.12), (2.22, 2.6), (2.06, 5.0)], [0, .8, 0], 1)),
                         ('metal', STEEL, rnd([(2.04, 5.0), (2.27, 5.06), (2.27, 6.12), (2.06, 6.18)], 0, 1)), ('shell', PEARL, rnd([(2.06, 6.18), (2.3, 6.98)], 0, 1)), ('glow', WARM, [(2.27, 6.98, 1, 0), (2.27, 7.16, 1, 0)]), ('shell', PEARL, rnd([(2.2, 7.16), (2.75, 7.16), (2.75, 8.0), (2.34, 8.0)], [0, 0, .3, 0], 1))]
    rows = [('dark', RUBBER, [(1.72, 0, 1, 0), (1.72, 0.86, 1, 0)]), ('metal', STEEL, rnd([(1.72, 0.82), (2.16, 0.82), (2.16, 1.16), (2.0, 1.16)], [0, .1, .1, 0], 1)),
            ('red', RED, rnd([(2.02, 1.12), (2.22, 2.0), (2.22, 3.9), (2.1, 5.0)], [0, .8, .8, 0], 1))]
    rows.append(('dark', INK, [(2.09, 5.0, 1, 0), (2.09, 6.2, 1, 0)]))
    for y in (5.0, 5.42, 5.84): rows.append(('metal', STEEL, rnd([(2.06, y), (2.27, y + 0.03), (2.27, y + 0.33), (2.06, y + 0.36)], [0, .12, .12, 0], 1)))
    rows += [('shell', PEARL, rnd([(2.06, 6.18), (2.06, 6.62), (2.3, 6.9), (2.3, 6.98)], [0, .15, .1, 0], 1)), ('glow', WARM, [(2.27, 6.98, 1, 0), (2.27, 7.16, 1, 0)]),
             ('shell', PEARL, rnd([(2.2, 7.16), (2.75, 7.16), (2.75, 8.0), (2.34, 8.0)], [0, .2, .38, 0], [1, 1, 3, 1]))]
    return rows
def pads(u0, u1, length, wide=1.34, deep=0.2):
    """round upholstered pads side by side between u0 and u1 (length metres): rows of (u, how far out, slope)"""
    n = max(1, round(length / wide)); w = length / n; k = 3; o = []
    for i in range(n):
        for j in range(k + 1):
            t = j / k; o.append((u0 + (u1 - u0) * (i + t) / n, deep * math.sin(PI * t) ** 0.7 if 0 < t < 1 else 0, deep * PI / w * (math.cos(PI * t) if 0 < t < 1 else math.copysign(1.3, 0.5 - t))))
    return o
def counter_skin(place, us, pad=None, hole=None):
    """place(u, d, side) -> point, out, along; us = the steps along the way"""
    out = []; us = [(u, 0, 0) for u in us]; pad = pad if pad and K.L == 0 else us
    def skin(U, side, mat, tint, pr, red):
        P, N, F = [], [], []; m = len(pr)
        for u, o, sl in U:
            for d, y, nr, ny in pr:
                k = max(0.0, min(1, (y - 1.12) / 0.5, (5.0 - y) / 0.5)) ** 0.5 if red else 1.0; c, e, a = place(u, d + o * k, side); P.append((c[0], y, c[1])); f = sl * k * nr; N.append((e[0] * nr - a[0] * f, ny, e[1] * nr - a[1] * f))
        for i in range(len(U) - 1):
            if abs(U[i][0] - U[i + 1][0]) < 1e-9: continue
            for j in range(m - 1): a, b = i * m + j, (i + 1) * m + j; F += [(a, b, b + 1), (a, b + 1, a + 1)]
        out.append(Part(P, N, F).look(mat, tint, shade(1.1, 4.6, 0.72) if red else None))
    def flat_(s0, d0, s1, d1, mat, tint=None):
        P = [(c[0], 8.0, c[1]) for u, _, _ in us for c in (place(u, d0, s0)[0], place(u, d1, s1)[0])]; out.append(Part(P, [(0, 1, 0)] * len(P), [t for i in range(len(us) - 1) for t in ((i * 2, i * 2 + 2, i * 2 + 3), (i * 2, i * 2 + 3, i * 2 + 1))]).look(mat, tint))
    for side in place.sides:
        for mat, tint, pr in counter_rows(): skin(pad if mat == 'red' else us, side, 'colour' if mat == 'red' else mat, tint, pr, mat == 'red')
        flat_(side, 2.34, side, 2.14, 'colour', RED)
        if place.fill == 'fan': flat_(side, 2.14, side, 0, 'shell')
    if place.fill == 'strip': flat_(1, 2.14, -1, 2.14, 'shell')
    if place.fill == 'loop':
        c = [place(u, 2.14, 1)[0] for u, _, _ in us][:-1]; T = ears([(x, -z) for x, z in c]); h = hole or []; t = ears([(x, -z) for x, z in c], [[(x, -z) for x, z in h]]) if h else T; out.append(Part([(x, 8.0, z) for x, z in c + h], [(0, 1, 0)] * len(c + h), t).look('shell'))
        c = [place(u, 1.72, 1)[0] for u, _, _ in us][:-1]; out.append(Part([(x, 0, z) for x, z in c], [(0, -1, 0)] * len(c), T).look('dark', RUBBER))
    return out
class Line:
    sides, fill = (1, -1), 'strip'
    def __call__(s, u, d, side): return (u, d * side), (0, side), (1, 0)
class Bend:
    sides, fill = (1, -1), 'strip'
    def __init__(s, R, a): s.R, s.a, s.len = R, math.radians(a), R * math.radians(a)
    def __call__(s, u, d, side):
        w = u / s.R + s.a / 2; r = s.R + d * side; e = (math.sin(w), math.cos(w)); return (r * e[0], r * e[1]), (e[0] * side, e[1] * side), (e[1], -e[0])
class Round:
    sides, fill = (1,), 'fan'
    def __call__(s, u, d, side):
        w = u / 2.2 + PI / 2; e = (math.sin(w), math.cos(w)); return (d * e[0], d * e[1]), e, (e[1], -e[0])
class Loop:
    """all the way round a hall w x d (edge to edge), its corners round with r; u = number of the stretch + 0..1: side, corner, side …"""
    sides, fill = (1,), 'loop'
    def __init__(s, w, d, r):
        s.r, s.S = r, []; X, Z = w / 2 - r, d / 2 - r; c = [(X, Z), (X, -Z), (-X, -Z), (-X, Z)]
        for i in range(4):                                           # (front side from -x to +x, then the corner at +x +z, and on to the right)
            a = i * 90.0; p0, p1 = c[i - 1], c[i]; s.S += [('s', p0, p1, a), ('c', p1, a, math.dist(p0, p1))]
        s.L = [math.dist(q[1], q[2]) if q[0] == 's' else PI / 2 * (r - OUT + 2.2) for q in s.S]
    def __call__(s, u, d, side):
        i = min(7, int(u + 1e-9)); t = u - i; k, *v = s.S[i]; w = math.radians(v[2] if k == 's' else v[1] + 90 * t); e = (math.sin(w), math.cos(w)); b = (v[0][0] + (v[1][0] - v[0][0]) * t, v[0][1] + (v[1][1] - v[0][1]) * t) if k == 's' else v[0]
        o = d - OUT + s.r; return (b[0] + e[0] * o, b[1] + e[1] * o), e, (e[1], -e[0])
    def steps(s, n): return [i + t for i in range(8) for t in ((0,) if i % 2 == 0 else [j / n for j in range(n)])] + [8.0]
    def pads(s, wide=1.34): return [p for i in range(8) for p in pads(i, i + 1 - 1e-7, s.L[i], wide)]
def span(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
def counter8(): return Node('Counter8', [counter_skin(Line(), [-4, 4], pads(-4, 4, 8))])
def counter4(): return Node('Counter4', [counter_skin(Line(), [-2, 2], pads(-2, 2, 4))])
def counter_bend(): b = Bend(8.0, 90); h = b.len / 2; return Node('CounterBend', [counter_skin(b, span(-h, h, K.q(9, 5)), pads(-h, h, b.len, 1.8))])
def counter_end(): h = 1.1 * PI; return Node('CounterEnd', [counter_skin(Round(), span(-h, h, K.q(12, 6)), pads(-h, h, 2.2 * PI))])
def hall():
    """the counter as an island: the hall of the level, 18 x 15 m; here y 0 is the TOP (one walks on it), it hangs 8 m down"""
    q = K.q; o = Loop(18, 15, 1.6); n = q(48, 24); R = 6.35; circle = [(R * math.sin(2 * PI * i / n), R * math.cos(2 * PI * i / n)) for i in range(n)]
    P = counter_skin(o, o.steps(q(4, 2)), o.pads(1.5), circle[::-1])
    P += [wheel(6.05, R, n, 8.0, [('colour', RED)]), wheel(4.5, 6.05, n, 8.0, [('shell', COOL)] * (n // 24) + [('shell', PEARL)] * (n // 24)), wheel(0, 4.5, n, 8.0, [('shell', PEARL)])]
    way = [slab(rect(w, d, 0.1, 1), 0.03, 0.012, 1, 0, caps=(1, 0)).lay().at(x, 0.015, z).look('glow', WAY) for x, z, w, d in ((0, -5.85, 0.26, 2.0), (0, 5.85, 0.26, 2.0), (6.4, -2, 3.8, 0.26), (-6.4, -2, 3.8, 0.26))]
    return Node('Hall', [p.at(0, -8, 0) for p in flat(P)] + hover(12, 9, -8), kids=[Node('Hall_Way', way)])
def wheel(r0, r1, n, y, looks):
    """a flat ring (or a disc) of n pieces that looks up, the pieces in turn in the given looks"""
    out = []
    for k, (mat, tint) in enumerate(looks):
        P, F = [], []
        for i in range(k, n, len(looks)):
            a, b = 2 * PI * i / n, 2 * PI * (i + 1) / n; j = len(P); P += [(r * math.sin(w), y, r * math.cos(w)) for r, w in ((r0, a), (r1, a), (r1, b), (r0, b))]; F += [(j, j + 1, j + 2)] + ([(j, j + 2, j + 3)] if r0 > 0 else [])
        out.append(Part(P, [(0, 1, 0)] * len(P), F).look(mat, tint))
    return out
def hall_stage():
    """the round place in the middle of the hall: two steps of 0.15 m (r 4.7 and r 4.0, together 0.3 m high), a low ring of light under each edge; the tray stands on it"""
    q = K.q; n = q(48, 24); P = []
    for r, y, mat, tint, glow in ((4.7, 0.0, 'shell', PEARL, WARM), (4.0, 0.15, 'colour', RED, WARM)):
        P += [lathe([(r - 0.05, y, 1, 0), (r - 0.05, y + 0.07, 1, 0)], n).look('glow', glow), turned([(r - 0.05, y + 0.065), (r, y + 0.065), (r, y + 0.15), (r - 0.26, y + 0.15)], [0, 0, 0.035, 0], n, q(2, 1)).look(mat, tint)]
    P += [wheel(3.94, 4.44, n, 0.15, [('shell', PEARL)]), wheel(3.42, 3.74, n, 0.3, [('shell', PEARL)]), wheel(3.3, 3.42, n, 0.3, [('glow', WARM)]), wheel(0, 3.3, n, 0.3, [('shell', COOL)] * (n // 12) + [('shell', PEARL)] * (n // 12))]; return Node('HallStage', P)
def hall_kitchen():
    o = Loop(13.5, 6.5, 1.6); P = counter_skin(o, o.steps(K.q(3, 2)), o.pads(2.2)); return Node('HallKitchen', [p.at(0, -8, 0) for p in flat(P)] + hover(8, 1.6, -8))
def hover(w, d, y):
    """what keeps it up: a flat dark ring under the foot with a soft light"""
    q = K.q; o = rect(w, d, 0.75, q(4, 2)); return [slab(rect(w + 1.2, d + 1.2, 1.3, q(4, 2)), 0.5, 0.2, 1, 0, caps=(1, 0)).turn('x', 90).at(0, y - 0.25, 0).look('metal'), slab(o, 0.12, 0, 1, 0, caps=(1, 0)).turn('x', 90).at(0, y - 0.55, 0).look('glow', WARM)]
def bar():
    """the small counter for the small guests: 4.8 m long, 1.1 m high, 1 m deep"""
    o = Loop(30, 5.5, 2.4); P = flat(counter_skin(o, o.steps(K.q(2, 1)), None)); return Node('Bar', [p.size(0.16, 0.1375, 1 / 5.5) for p in P])


def stool_far():
    """the same stool with a third of the triangles: they float round the whole hall, and tiny ones stand at the bars"""
    foot = [soft([(1.72, 0), (1.72, 0.24), (1.45, 0.44)], 9, ((1, 0), None)).look('shell'), soft([(1.45, 0.44), (0.95, 0.68)], 9).look('colour'), soft([(0.95, 0.68), (0.5, 0.95), (0.36, 1.24)], 9).look('shell'), lathe([(0.36, 1.2, 1, 0), (0.36, 4.7, 1, 0)], 6).look('metal'),
            lathe([(1.36, 1.94, 1, -.3), (1.3, 2.12, .6, 1), (1.14, 2.02, -1, .2), (1.36, 1.94, -.2, -1)], 9).look('metal'), slab(rect(2.5, 0.13, 0, 1, 2.03), 0.13, 0, 1, 0, caps=(0, 0)).look('metal'), soft([(0.36, 4.3), (0.62, 4.4), (0.62, 4.85)], 6, (None, (1, 0))).look('dark')]
    seat = [soft([(0.5, 0.0), (1.6, 0.3)], 12).look('shell'), lathe([(1.6, 0.28, 1, 0), (1.6, 0.44, 1, 0)], 12).look('glow', TURQ), lathe([(1.55, 0.42, 0, -1), (1.86, 0.42, .6, -.8), (1.86, 0.62, 1, .2)], 12).look('metal'),
            soft([(1.76, 0.6), (1.95, 0.76), (1.87, 1.08), (1.2, 1.2), (0, 1.13)], 14, ((1, -.6), (0, 1))).look('colour', RED, lambda p, nn: 0.78 + 0.22 * min(1, max(0, (p[1] - 0.62) / 0.4))), lathe([(0.3, 1.12, .6, 1), (0, 1.23, 0, 1)], 8).look('metal')]
    return Node('Stool', foot, kids=[Node('Stool_Seat', seat, (0, 4.8, 0))])
def stool():
    if K.L: return stool_far()
    q = K.q; n = q(20, 9)
    foot = [turned([(0, 0), (1.72, 0), (1.72, 0.26), (1.5, 0.42)], [0, 0, .12, 0], n, 1).look('shell'), turned([(1.5, 0.42), (0.95, 0.68)], 0, n, 1).look('colour'),
            turned([(0.95, 0.68), (0.55, 0.86), (0.5, 1.2), (0.38, 1.24)], 0 if K.L else [0, .25, .05, 0], n, q(2, 1)).look('shell')]
    foot += [lathe([(0.36, 1.2, 1, 0), (0.36, 4.7, 1, 0)], q(12, 6)).look('metal'), None if K.L else turned([(0.36, 1.86), (0.52, 1.86), (0.52, 2.18), (0.36, 2.18)], [0, .07, .07, 0], 12, 1).look('dark'), torus(1.25, 0.11, q(20, 9), q(5, 3)).at(0, 2.02, 0).look('metal')]
    foot += [tube([(0.45, 2.02, 0), (1.2, 2.02, 0)], 0.075, q(5, 3), dome=0).turn('y', a).look('metal') for a in ((90, 210, 330) if K.L == 0 else (90,))]
    foot += [turned([(0.36, 4.3), (0.62, 4.36), (0.62, 4.74), (0, 4.76)], 0 if K.L else [0, .12, .06, 0], q(12, 7), 1).look('dark')]
    seat = [turned([(0, 0), (0.8, 0.0), (1.55, 0.3)], [0, .3, 0], n, q(2, 1)).look('shell'), lathe([(1.6, 0.28, 1, 0), (1.6, 0.44, 1, 0)], n).look('glow', TURQ),
            turned([(1.55, 0.42), (1.86, 0.42), (1.86, 0.62), (1.74, 0.62)], 0 if K.L else [0, .08, .06, 0], n, 1).look('metal'),
            turned([(1.74, 0.62), (1.95, 0.72), (1.9, 1.08), (1.2, 1.2), (0.3, 1.13), (0.2, 1.1)], [0, .14, .24, .6, .2, 0], n, [1, q(2, 1), q(3, 1), 1, 1, 1]).look('colour', RED, lambda p, nn: 0.78 + 0.22 * min(1, max(0, (p[1] - 0.62) / 0.4))),
            turned([(0.3, 1.1), (0.24, 1.2), (0, 1.22)], [0, .06, 0], q(10, 6), 1).look('metal')]
    return Node('Stool', foot, kids=[Node('Stool_Seat', seat, (0, 4.8, 0))])


def cooker():
    """9.9 x 9.5 x 8 m: its hob is the upper floor of the kitchen (put it at y 2.6 - 8). In the middle of the hob a round place, 6.4 m wide, for the carousel; the four rings stand in the corners"""
    q = K.q; W, D = 9.9, 9.5; f = D / 2 - 0.35; P = [box(W - 0.6, 0.95, D - 1.0, 0.1).look('dark', RUBBER)]
    P += [slab(rect(W - 0.2, 6.2, 0.35, q(2, 1), 3.95), D - 0.7, 0.3, q(2, 1)).look('shell')]
    P += [slab(rect(W, D, 0.6, q(3, 2)), 0.95, 0.22, q(2, 1), 0.2).lay().at(0, 7.44, 0).look('metal'), slab(rect(W - 0.6, D - 0.6, 0.45, q(3, 2)), 0.06, 0, 1, 0, caps=(1, 0)).lay().at(0, 7.93, 0).look('dark'), slab(rect(W - 0.8, D - 0.8, 0.38, q(3, 2)), 0.1, 0.03, 1, 0, caps=(1, 0)).lay().at(0, 7.95, 0).look('shell', COOL),
          turned([(3.3, 7.99), (3.28, 8.03), (3.14, 8.03), (3.12, 7.99)], 0, 32, 1).look('glow', WARM) if K.L == 0 else lathe([(3.3, 8.03, 0, 1), (3.12, 8.03, 0, 1)], 18).look('glow', WARM)]
    P += [slab(rect(6.2, 3.7, 0.5, q(3, 2), 3.0), 0.36, 0.14, q(2, 1), 0, caps=(1, 0)).at(0, 0, f + 0.16).look('colour', RED, shade(1.2, 4.6, 0.8)), slab(rect(4.6, 2.2, 0.55, q(3, 2), 2.75), 0.2, q(0.09, 0), 1, 0, caps=(1, 0)).at(0, 0, f + 0.4).look('metal'),
          slab(rect(4.2, 1.8, 0.42, q(3, 2), 2.75), 0.1, 0, 1, 0, caps=(1, 0)).at(0, 0, f + 0.52).look('glow', '#FFB45A')]
    grip = [(-2.3, 0.34), (-2.3, 0.78), (2.3, 0.78), (2.3, 0.34)] if K.L else [(-2.3, 0.3), (-2.3, 0.66), (-2.1, 0.8), (2.1, 0.8), (2.3, 0.66), (2.3, 0.3)]
    P += [tube([(x, 4.28, f + z) for x, z in grip], 0.13, q(6, 4), dome=0).look('metal')]
    if K.L == 0:
        for s in (-1, 1): P += [slab(rect(1.0, 0.16, 0.079, 2, 2.1 + i * 0.46), 0.08, 0.03, 1, 0, caps=(1, 0)).at(s * 4.05, 0, f + 0.03).look('dark') for i in range(4)]
    kn = []
    for i, x in enumerate((-3.6, -1.2, 1.2, 3.6)):                   # (they stand high: on the lower floor of the kitchen one looks at them, 1.3 m wide)
        k = [(turned([(0.66, 0), (0.66, 0.12), (0.52, 0.14)], [0, .06, 0], 14, 1) if K.L == 0 else lathe([(0.66, 0.1, 0, 1), (0.48, 0.1, 0, 1)], 8)).turn('x', 90).look('metal'), turned([(0.5, 0.1), (0.45, 0.5), (0, 0.52)], [0, .12, 0], q(14, 8), 1).turn('x', 90).look('colour'), None if K.L else box(0.14, 0.66, 0.14, 0.05).at(0, -0.33, 0.55).look('shell')]
        kn.append(Node('Cooker_Knob%d' % (i + 1), k, (x, 6.1, f + 0.03)))
    rings = []
    for i, (x, z) in enumerate(((-3.35, 3.15), (3.35, 3.15), (-3.35, -3.15), (3.35, -3.15))):
        r = [lathe([(a, 0.03, 0, 1), (b, 0.03, 0, 1)], q(20, 12)).look('glow', '#FF5A4E') for a, b in (((0.98, 0.74), (0.56, 0.3)) if K.L == 0 else ((0.95, 0.5),))] + [turned([(1.2, 0), (1.14, 0.06), (1.06, 0.06), (1.02, 0)], [0, .02, .02, 0], 20, 1).look('metal') if K.L == 0 else lathe([(1.2, 0.03, 0, 1), (1.02, 0.03, 0, 1)], 12).look('metal')]
        rings.append(Node('Cooker_Ring%d' % (i + 1), [p.size(0.9, 1, 0.9) for p in r], (x, 8.0, z)))
    return Node('Cooker', P, kids=kn + rings)


def shaker():
    q = K.q; n = q(26, 11); R = lambda y: 2.3 + (y - 0.9) * 0.1
    band = lambda y: (turned([(R(y) - .02, y), (R(y) + 0.12, y + .04), (R(y + .3) + 0.12, y + .3), (R(y + .3), y + .34)], [0, .08, .08, 0], n, 1) if K.L == 0 else soft([(R(y), y), (R(y) + 0.14, y + .17), (R(y + .3), y + .34)], n)).look('metal')
    P = [turned([(0, 0), (2.55, 0), (2.55, 0.5), (2.35, 0.6)], 0 if K.L else [0, 0, .12, 0], n, 1).look('dark', RUBBER), (turned([(2.35, 0.55), (2.62, 0.62), (2.62, 0.95), (2.3, 1.0)], [0, .1, .1, 0], n, 1) if K.L == 0 else soft([(2.52, 0.5), (2.64, 0.78), (2.3, 1.0)], n)).look('metal')]
    P += [turned([(2.28, 0.96), (R(5.2), 5.2)], 0, n).look('shell'), band(5.2), turned([(R(5.5) + 0.02, 5.52), (R(7.1) + 0.02, 7.12)], 0, n).look('colour'), band(7.1), turned([(R(7.4), 7.42), (R(8.1), 8.1), (R(8.1) - 0.3, 8.14)], [0, .08, 0], n, 1).look('shell')]
    P += [wrap(slab(rect(1.3, 3.3, 0.64, q(5, 2), 3.0), 0.24, 0.1, 1, 0, caps=(1, 0)).at(0, 0, 0.1), R).look('metal'), wrap(slab(rect(0.95, 2.95, 0.47, q(5, 2), 3.0), 0.1, q(0.05, 0), 1, 0, caps=(1, 0)).at(0, 0, 0.24), R).look('dark')]
    P += [wrap(slab(rect(0.6, 2.0, 0.29, q(5, 2), 2.72), 0.1, q(0.04, 0), 1, 0, caps=(1, 0)).at(0, 0, 0.3), R).look('glow', '#FF9CB8')]
    for a in (0, 120, 240): P.append(wrap(slab(rnd(star(5, 0.66, 0.31), 0.07 if K.L == 0 else 0, 1, True), 0.16, q(0.07, 0), 1, 0, caps=(1, 0)).at(0, 6.32, 0.08), lambda y: R(y) + 0.02).turn('y', a).look('shell'))
    lid = [turned([(R(8.1) - 0.32, -0.1), (R(8.1) + 0.14, 0.0), (R(8.1) + 0.14, 0.5), (R(8.1) - 0.1, 0.56)], [0, .12, .14, 0], n, 1).look('metal'), turned([(R(8.1) - 0.14, 0.52), (2.9, 1.1), (2.0, 1.9), (1.0, 2.2)], [0, .5, 1.0, 0], n, q(3, 2)).look('shell'),
           turned([(1.02, 2.16), (1.2, 2.2), (1.2, 2.9), (0.9, 3.2), (0, 3.25)], [0, .06, .3, .25, 0], q(20, 11), [1, 1, q(2, 1), q(2, 1), 1]).look('colour'), light_ring(1.12, 2.2, q(0.08, 0.12), TURQ, q(20, 11))]
    if K.L: lid = [soft([(R(8.1) - 0.1, -0.06), (R(8.1) + 0.14, 0.08), (R(8.1) + 0.12, 0.5), (R(8.1) - 0.14, 0.58)], n).look('metal'), soft([(R(8.1) - 0.14, 0.52), (2.86, 0.98), (2.0, 1.86), (1.0, 2.2)], n).look('shell'), soft([(1.02, 2.16), (1.2, 2.4), (1.16, 2.95), (0.8, 3.2), (0, 3.25)], 11, ((1, 0), (0, 1))).look('colour'), light_ring(1.12, 2.2, 0.12, TURQ, 11)]
    straw = []; H = 6.2; m = q(9, 5)
    for i in range(m): straw.append(lathe([(0.3, H * i / m, 1, 0), (0.3, H * (i + 1) / m, 1, 0)], q(8, 5)).look('colour' if i % 2 else 'shell', RED if i % 2 else CREAM))
    straw.append(turned([(0.3, H), (0.31, H + 0.03), (0.24, H + 0.03), (0.24, H - 0.5)], 0, q(8, 5)).look('shell', CREAM)); straw.append(lathe([(0.24, H - 0.4, 0, 1), (0, H - 0.4, 0, 1)], q(8, 5)).look('dark'))
    return Node('Shaker', P, kids=[Node('Shaker_Lid', lid, (0, 8.14, 0)), Node('Shaker_Straw', [s.turn('z', -9) for s in straw], (1.55, 9.2, -0.3))])


# ---------- the belts: they run to +z. 1.5 m of belt between two low sides, 1.9 m over all; the belt lies 0.5 m over the foot, the sides are 0.62 m high (sunk into a floor by 0.44 they stand 6 cm proud of it, over open space they show a clean underside)
BW, BY = 0.75, 0.5
def belt(n):
    q = K.q; P = [slab(rnd([(-0.62, 0), (0.62, 0), (0.78, 0.3), (-0.78, 0.3)], [.1, .1, 0, 0], 1, True), n - 0.03, 0, 1, 0).look('dark', RUBBER)]
    for s in (-1, 1):
        sec = rnd([(-0.1, 0.12), (0.1, 0.12), (0.1, 0.62), (-0.1, 0.62)], [.05, .05, .08, .08], q(2, 1), True); P.append(sweep(sec, [(s * (BW + 0.1), 0, -n / 2), (s * (BW + 0.1), 0, n / 2)], up=(0, 1, 0)).look('shell'))
        P.append(Part([(s * (BW + 0.203), y, z) for y, z in ((0.3, -n / 2), (0.3, n / 2), (0.4, n / 2), (0.4, -n / 2))], [(s, 0, 0)] * 4, [(0, 1, 2), (0, 2, 3)]).look('glow', WAY))
    B = []; w, t = BW, 0.2                                           # (one step of 1 m: rubber with a chevron laid into it, no face lies on another)
    for i in range(n):
        z = -n / 2 + i; a = [(-w, z), (0, z), (w, z)]; f = lambda x, o: (x, z + 0.36 + o - abs(x) * 0.42)
        for A, E, m, c in ((a, [f(-w, 0), f(0, 0), f(w, 0)], 'dark', INK), ([f(-w, 0), f(0, 0), f(w, 0)], [f(-w, t), f(0, t), f(w, t)], 'glow', WAY), ([f(-w, t), f(0, t), f(w, t)], [(-w, z + 1), (0, z + 1), (w, z + 1)], 'dark', INK)):
            V = A + E; p = Part([(x, BY, zz) for x, zz in V], [(0, 1, 0)] * 6, [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)], [(x / (2 * w) + 0.5, zz + n / 2) for x, zz in V]); B.append(p.look(m, c))
    return Node('Belt%d' % n, P, kids=[Node('Belt%d_Belt' % n, B)])
def belt_end():
    """a round nose for the start and the end of a belt: the belt goes over a roller and under it"""
    q = K.q; k = q(5, 3); P = []; r = 0.3; A = [math.radians(90 - 180 * i / k) for i in range(k + 1)]
    P.append(Part([(x, 0.25 + r * math.sin(a) * 0.8333, r * math.cos(a)) for a in A for x in (-BW, BW)], [(0, math.sin(a), math.cos(a)) for a in A for _ in (0, 1)], [t for i in range(k) for t in ((i * 2, i * 2 + 1, i * 2 + 3), (i * 2, i * 2 + 3, i * 2 + 2))]).look('dark', INK))
    for s in (-1, 1):
        o = rnd([(-0.001, 0.0), (0.3, 0.0), (0.36, 0.62), (-0.001, 0.62)], [0, .28, .3, 0], q(4, 1), True); P += [slab(o, 0.2, q(0.05, 0), 1, q(0.05, 0)).turn('y', -90).at(s * (BW + 0.1), 0, 0).look('colour'), None if K.L else turned([(0.15, 0), (0.15, 0.05), (0, 0.07)], [0, .03, 0], q(10, 6), 1).turn('z', -90 * s).at(s * (BW + 0.2), 0.3, 0.08).look('metal')]
    return Node('BeltEnd', P)


# ---------- the robot cook: it drives along x on its rail
def rail():
    q = K.q; P = [slab(rect(4.0, 2.2, 0.05, 1), 0.3, 0.1, 1, 0).lay().at(0, 0.15, 0).look('shell')]
    for s in (-1, 1): P.append(sweep(rnd([(-0.14, 0), (0.14, 0), (0.14, 0.26), (-0.14, 0.26)], [.02, .02, .08, .08], q(2, 1), True), [(-2, 0.29, s * 0.75), (2, 0.29, s * 0.75)], up=(0, 1, 0)).look('metal'))
    P += [box(0.16, 0.1, 0.9, 0.03).at(-1.75 + i * 0.5, 0.29, 0).look('dark') for i in range(q(8, 0))]
    return Node('ArmRail4', P)
def joint(r, w, tint=RED):
    """a round joint lying along x with a cap and a light ring on both sides"""
    q = K.q; n = q(16, 8); o = [turned([(r, -w / 2 + 0.1), (r, w / 2 - 0.1)], 0, n).turn('z', 90).look('colour', tint)]
    if K.L: return [turned([(r, -w / 2), (r, w / 2)], 0, n).turn('z', 90).look('colour', tint)] + [turned([(r, w / 2), (0, w / 2 + 0.06)], 0, n).turn('z', -90 * s).look('metal') for s in (-1, 1)]
    for s in (-1, 1):
        o += [turned([(r, w / 2 - 0.1), (r - 0.1, w / 2), (r * 0.72, w / 2)], [0, .06, 0], n, 1).look('colour', tint), turned([(r * 0.72, w / 2), (r * 0.6, w / 2)], 0, n).look('glow', WARM), turned([(r * 0.6, w / 2), (r * 0.52, w / 2 + 0.1), (0, w / 2 + 0.12)], [0, .06, 0], n, 1).look('metal')]
        for p in o[-3:]: p.turn('z', -90 * s)
    return o
def arm():
    q = K.q; n = q(18, 9)
    base = [slab(rect(2.7, 2.5, 0.5, q(3, 1)), 0.7, 0.16, q(2, 1), 0.1 if K.L == 0 else 0).lay().at(0, 0.9, 0).look('shell'), None if K.L else slab(rect(2.74, 2.54, 0.52, 3), 0.16, 0.04, 1, 0.04).lay().at(0, 0.74, 0).look('colour'), turned([(1.05, 1.24), (1.0, 1.42), (0.9, 1.44)], [0, .05, 0], n, 1).look('metal')]
    turn = [(turned([(1.0, 0), (0.95, 0.35), (0.7, 0.8), (0.62, 1.1), (0, 1.12)], [0, .15, .4, .06, 0], n, [1, 1, 3, 1, 1]) if K.L == 0 else soft([(1.0, 0), (0.92, 0.45), (0.62, 1.1)], n)).look('shell'), light_ring(1.0, 0.06, 0.06, TURQ, n)]
    turn += [slab(rnd([(-0.55, 0.4), (0.55, 0.4), (0.62, 1.9), (0.3, 2.35), (-0.3, 2.35), (-0.62, 1.9)], [.1, .1, .3, .3, .3, .3] if K.L == 0 else 0, [1, 1, 2, 2, 2, 2], True), 0.24, q(0.08, 0), 1).turn('y', 90).at(s * 0.68, 0, 0).look('shell') for s in (-1, 1)]
    up = joint(0.6, 1.06) + [(turned([(0.2, 0.3), (0.3, 0.45), (0.46, 0.7), (0.5, 1.4), (0.42, 3.1), (0.34, 3.5)], [0, 0.01, .2, .6, .4, 0], 14, 2) if K.L == 0 else soft([(0.3, 0.45), (0.5, 1.0), (0.42, 3.1), (0.34, 3.5)], 8)).look('shell'), (turned([(0.5, 1.5), (0.55, 1.54), (0.54, 1.84), (0.48, 1.88)], [0, .04, .04, 0], 14, 1) if K.L == 0 else soft([(0.48, 1.46), (0.57, 1.68), (0.46, 1.9)], 8)).look('colour')]
    fore = joint(0.52, 0.95) + [(turned([(0.26, 0.4), (0.42, 0.62), (0.4, 1.3), (0.3, 2.5), (0.26, 2.8)], [0, .2, .5, .4, 0], 14, 2) if K.L == 0 else soft([(0.26, 0.4), (0.42, 0.7), (0.4, 1.3), (0.27, 2.7)], 7)).look('shell')] + ([torus(0.33, 0.07, 12, 3).at(0, 2.62 + i * 0.12, 0).look('dark') for i in range(3)] if K.L == 0 else [lathe([(0.37, 2.56, 1, 0), (0.37, 2.94, 1, 0)], 7).look('dark')])
    hat = [turned([(q(0.44, 0.47), 0), (q(0.44, 0.47), 0.42), (0.4, 0.46)], 0 if K.L else [0, .06, 0], q(14, 7), 1).look('shell', CREAM), (turned([(0.4, 0.4), (0.68, 0.66), (0.6, 1.0), (0, 1.06)], [0, .24, .28, 0], 14, 3) if K.L == 0 else soft([(0.4, 0.4), (0.67, 0.68), (0.56, 0.98), (0, 1.06)], 8, (None, (0, 1)))).look('shell', CREAM), None if K.L else lathe([(0.455, 0.04, 1, 0), (0.455, 0.2, 1, 0)], 14).look('colour')]
    hand = [ball(0.42, n=q(14, 7), m=q(7, 3), y1=60).look('colour'), turned([(0.3, 0.3), (0.62, 0.42), (0.62, 0.7), (0.4, 0.78), (0, 0.8)], [0, .1, .12, .1, 0] if K.L == 0 else 0, q(14, 8), [1, 1, 2, 1, 1]).look('shell'), light_ring(0.6, 0.56, 0.06, TURQ, q(14, 8))]
    F = [Node('Arm_Finger%s' % 'RL'[s > 0], [tube([(0, 0, 0), (s * 0.28, 0.35, 0), (s * 0.3, 0.8, 0), (s * 0.08, 1.15, 0)], 0.17, q(6, 4), dome=q(1, 0)).size(1, 1, 1.7).look('dark', RUBBER), None if K.L else ball(0.24, 0.24, 0.32, q(8, 6)).look('metal')], (s * 0.4, 0.72, 0)) for s in (-1, 1)]
    return Node('Arm', base, kids=[Node('Arm_Turn', turn, (0, 1.42, 0), [Node('Arm_Upper', up, (0, 1.75, 0), [Node('Arm_Fore', fore, (0, 3.9, 0), [Node('Arm_Hat', hat, (0, 0.48, -0.1)), Node('Arm_Hand', hand, (0, 3.2, 0), F)])])])])


def leaf_(w, h, s, name, bars=True):
    """half a door: from x 0 to w (s = side), round window, chrome bars, a long grip"""
    q = K.q; o = rnd([(0.02, 0.05), (w, 0.05), (w, h), (0.02, h)], [0.05, 0.05, 0.05, 0.05], 1, True); o = o if s > 0 else [(-x, y, -nx, ny) for x, y, nx, ny in reversed(o)]; c = s * w * 0.55
    g = [slab(o, 0.26, q(0.06, 0), 1, q(0.06, 0)).look('colour', RED, shade(0, h * 0.7, 0.8))]
    if K.L: return Node(name, g + [turned([(0.68, 0), (0, 0.05)], 0, 10).turn('x', 90).at(c, h * 0.63, 0.135).size(1, 1, f).look('dark') for f in (1, -1)])
    for f in (1, -1):
        e = [turned([(0.72, 0), (0.7, 0.09), (0.58, 0.09), (0.55, 0.02)], [0, .04, .04, 0], q(16, 10), 1).turn('x', 90).at(c, h * 0.63, 0.13), turned([(0.6, 0), (0, 0.05)], 0, q(16, 10)).turn('x', 90).at(c, h * 0.63, 0.13).look('dark')] + [slab(rect(w * 0.72, 0.11, 0.05, 1, y), 0.07, 0.03, 1, 0, caps=(1, 0)).at(c, 0, 0.165).look('metal') for y in ((0.55, 0.78, 1.01) if K.L == 0 and bars else ())]
        e[0].look('metal'); e += [tube([(s * 0.26, h * 0.42, 0.12), (s * 0.26, h * 0.42, 0.3), (s * 0.26, h * 0.72, 0.3), (s * 0.26, h * 0.72, 0.12)], 0.05, q(6, 4), dome=0).look('metal')] if bars else []
        g += [p.size(1, 1, f) for p in e]
    return Node(name, g)
def door():
    """the entrance, 6.4 m wide and 3.4 m high inside; its two halves slide to the side by 3.2 m (Door_L to +x, Door_R to -x)"""
    q = K.q; w, h = 6.4, 3.4; n = q(6, 3); a, b = w / 2, w / 2 + 0.7; out = rnd([(-b, 0), (-a, 0), (-a, h), (a, h), (a, 0), (b, 0), (b, h + 0.75), (-b, h + 0.75)], [0, 0, 1.3, 1.3, 0, 0, 1.9, 1.9], n, True)   # (an arch without a threshold)
    line = [(x, y, 0) for x, y, _, _ in rnd([(w / 2 + .35, 0.2), (w / 2 + .35, h + .36), (-w / 2 - .35, h + .36), (-w / 2 - .35, 0.2)], 1.6, n)]
    P = [slab(out, 0.95, q(0.14, 0.08), 1, q(0.14, 0.08)).look('shell')] + [tube(line, 0.07, q(4, 3), dome=1, up=(0, 0, 1)).at(0, 0, z).look('glow', TURQ) for z in (0.48, -0.48)]
    return Node('Door', P, kids=[leaf_(3.2, 3.3, 1, 'Door_L'), leaf_(3.2, 3.3, -1, 'Door_R')])
def door_up():
    """the kitchen door, 4 m wide, 2.8 m high: it goes up and down between two posts; its lower edge is magenta = careful"""
    q = K.q; w, h = 4.0, 2.8; P = [box(0.42, 3.3, 0.7, 0.12, q(2, 1)).at(s * (w / 2 + 0.23), 0, 0).look('shell') for s in (-1, 1)]; o = rect(w - 0.06, h - 0.24, 0.1, 1, h / 2 + 0.12)
    g = [slab(o, 0.3, q(0.07, 0), 1, q(0.07, 0)).look('colour', RED, shade(0, 2, 0.8)), box(w - 0.1, 0.2, 0.34, q(0.06, 1e-3)).at(0, 0.02, 0).look('glow', CARE) if K.L == 0 else slab(rect(w - 0.1, 0.2, 0, 1, 0.12), 0.34).look('glow', CARE)]
    if K.L: return Node('DoorUp', P, kids=[Node('DoorUp_Leaf', g + [turned([(0.6, 0), (0, 0.05)], 0, 10).turn('x', 90).at(0, 1.8, 0.155).size(1, 1, f).look('dark') for f in (1, -1)])])
    for f in (1, -1): g += [p.size(1, 1, f) for p in (turned([(0.66, 0), (0.64, 0.09), (0.52, 0.09), (0.49, 0.02)], [0, .04, .04, 0], q(16, 10), 1).turn('x', 90).at(0, 1.8, 0.15).look('metal'), turned([(0.53, 0), (0, 0.05)], 0, q(16, 10)).turn('x', 90).at(0, 1.8, 0.15).look('dark'))] + [slab(rect(w * 0.8, 0.12, 0.05, 1, y), 0.07, 0.03, 1, 0, caps=(1, 0)).at(0, 0, 0.185).size(1, 1, f).look('metal') for y in ((0.6, 0.86) if K.L == 0 else ())]
    return Node('DoorUp', P, kids=[Node('DoorUp_Leaf', g)])


def window():
    """a round window, 20 m wide inside; its middle 11.6 m over its foot"""
    q = K.q; n = q(40, 18); R = 10.0; ring = lambda pts, r, m, t=None, s=2: turned(pts, r, n, q(s, 1)).turn('x', 90).look(m, t)
    P = [ring([(R, -1.2), (R + 1.6, -1.2), (R + 1.6, 0.9), (R + 0.95, 1.3), (R + 0.6, 1.3)], [0, .2, .3, .2, 0] if K.L == 0 else 0, 'shell', s=1), ring([(R + 0.6, 1.3), (R + 0.55, 1.18), (R + 0.4, 1.18), (R + 0.35, 1.3)] if K.L == 0 else [(R + 0.6, 1.3), (R + 0.35, 1.3)], 0, 'glow', WARM), ring([(R + 0.35, 1.3), (R + 0.1, 1.3), (R, 1.0), (R, -1.2)], [0, .12, .2, 0] if K.L == 0 else 0, 'colour', s=1)]
    P += [turned([(0.34, 0), (0.3, 0.16), (0, 0.2)], [0, .08, 0], 7, 1).turn('x', 90).at(math.sin(a) * (R + 1.2), math.cos(a) * (R + 1.2), 1.13).look('metal') for a in (2 * PI * (i + 0.5) / 12 for i in range(12))] if K.L == 0 else []
    return Node('WindowRing', [p.at(0, R + 1.6, 0) for p in P])


# ---------- the picture signs: bent tubes of light on a clear glass plate in a thin pearl frame, held by four chrome studs
def sign(name, w, h, lines, r=0.16):
    q = K.q; o = rect(w, h, 1.1, q(4, 2), h / 2 + 0.25); g = lambda z, nz: Part([(x, y, z) for x, y, _, _ in o], [(0, 0, nz)] * len(o), ears(o)).look('glass')
    P = [sweep(rnd([(-0.16, -0.22), (0.16, -0.22), (0.16, 0.22), (-0.16, 0.22)], 0.1, 1, True) if K.L == 0 else ring_pts(0.21, 4), [(x + nx * 0.09, y + ny * 0.09, 0) for x, y, nx, ny in o], True, (0, 0, 1)).look('shell')]
    for k, (pts, tint, closed) in enumerate(lines): P.append(tube([(x, y + 0.25, 0.09 + r + k * 0.02) for x, y in pts], r, q(6, 3), closed=closed, dome=1).look('glow', tint))
    if K.L == 0:
        for s in (-1, 1): P += [turned([(0.2, 0), (0.2, 0.1), (0, 0.16)], [0, .06, 0], 8, 1).turn('x', 90).at(s * (w / 2 - 0.62), y, 0.06).look('metal') for y in (0.9, h - 0.4)]
    return Node(name, P, kids=[Node(name + '_Glass', [g(0.05, 1), g(-0.05, -1)])])
def bow(cx, cy, rx, ry, a0, a1, n):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def rounded(pts, r, n):
    return [(x, y) for x, y, _, _ in rnd(pts, r, n, True)]
def sign_burger():
    q = K.q; m = q(24, 12); wave = [(-3.5 + 7.0 * i / m, 4.62 + 0.26 * math.sin(i * 2 * PI * 4 / m)) for i in range(m + 1)]
    return sign('SignBurger', 10, 9, [(rounded([(-3.5, 5.6), (3.5, 5.6), (3.1, 7.9), (-3.1, 7.9)], [.5, .5, 1.9, 1.9], q(6, 3)), '#FFB347', True), (wave, '#7CF26A', False), (rounded([(-3.4, 3.2), (3.4, 3.2), (3.4, 3.95), (-3.4, 3.95)], .36, q(4, 2)), '#FF5548', True),
        (rounded([(-3.3, 1.2), (3.3, 1.2), (3.5, 2.55), (-3.5, 2.55)], [1.0, 1.0, .3, .3], q(5, 2)), '#FFB347', True)] + [([(x, y), (x + 0.28, y + 0.14)], '#FFF0D0', False) for x, y in ((-1.7, 6.6), (-0.2, 7.1), (1.3, 6.6)) if K.L == 0])
def sign_shake():
    q = K.q; return sign('SignShake', 8, 11, [([(-2.0, 6.4), (-1.25, 1.2), (1.25, 1.2), (2.0, 6.4)], '#FFF0D0', False), ([(-2.6, 6.4), (2.6, 6.4)], '#FFF0D0', False), (bow(-1.05, 7.0, 1.0, 0.9, 200, 20, q(8, 4)) + bow(0.95, 7.0, 1.0, 0.9, 160, -20, q(8, 4)), '#FF8FB0', False),
        (bow(0, 8.0, 0.95, 0.8, 200, -20, q(8, 4)), '#FF8FB0', False), ([(1.0, 8.4), (1.7, 9.9), (2.7, 9.9)], '#FF5548', False), (bow(-0.35, 9.25, 0.4, 0.4, 0, 330, q(9, 5)), '#FF5548', True)])
def sign_star():
    q = K.q; return sign('SignStar', 9, 9, [([(x, y + 4.3) for x, y in rounded(star(5, 3.6, 1.6), .3, q(3, 1))], '#FFF0D0', True), ([(x, y + 4.3) for x, y in rounded(star(5, 2.2, 0.98), .2, q(2, 1))], '#FF6A5C', True)])
def sign_arrow():
    q = K.q; return sign('SignArrow', 10, 6, [(rounded([(-4.0, 2.1), (0.6, 2.1), (0.6, 0.9), (4.1, 3.0), (0.6, 5.1), (0.6, 3.9), (-4.0, 3.9)], .28, q(3, 1)), WAY, True), ([(-3.1, 3.0), (2.6, 3.0)], WAY, False)])


def capsule():
    q = K.q; n = q(20, 10)
    P = [turned([(0, 0), (0.8, 0), (1.0, 0.3), (1.0, 0.8), (0.9, 0.86)], [0, .25, .15, .06, 0] if K.L == 0 else [0, .25, 0, 0, 0], n, [1, q(2, 1), q(2, 1), 1, 1]).look('shell'), light_ring(0.94, 0.88, 0.05, TURQ, n), lathe([(0.92, 0.84, 0, 1), (0, 0.84, 0, 1)], n).look('shell', COOL)]
    g = [(-0.36, 0.9), (-0.36, 1.3), (0.36, 1.3), (0.36, 0.9)] if K.L else [(-0.4, 0.88), (-0.4, 1.16), (-0.26, 1.34), (0.26, 1.34), (0.4, 1.16), (0.4, 0.88)]
    top = [turned([(0.9, 0), (1.0, 0.04), (1.0, 0.45), (0.62, 0.92), (0, 1.0)], [0, q(.05, 0), .3, .3, 0], n, [1, 1, q(3, 1), q(2, 1), 1]).look('colour'), tube([(x, y, 0) for x, y in g], 0.09, q(6, 4), dome=0).look('metal')]
    return Node('Capsule', P, kids=[Node('Capsule_Glass', [lathe([(0.9, 0.86, 1, 0), (0.9, 2.3, 1, 0)], n).look('glass'), lathe([(0.88, 0.86, -1, 0), (0.88, 2.3, -1, 0)], n).look('glass')]), Node('Capsule_Lid', top, (0, 2.3, 0))])
def tray():
    """the serving tray for two: 5.4 x 3.6 m with its two grips, 0.13 m high where one stands on it"""
    q = K.q; o = rect(4.5, 3.6, 0.8, q(5, 2)); P = [slab(o, 0.13, 0.05, 1, 0, caps=(1, 0)).lay().at(0, 0.065, 0).look('metal'), slab(rect(3.6, 2.7, 0.5, q(4, 2)), 0.02, 0.01, 1, 0, caps=(1, 0)).lay().at(0, 0.139, 0).look('shell'), sweep(arc(0, 0, 0.1, 0, 360 - 360 / q(6, 4), q(6, 4) - 1), [(x, 0.17, z) for x, z, _, _ in rect(4.4, 3.5, 0.75, q(5, 2))], True, (0, 1, 0)).look('colour')]
    for s in (-1, 1): P += [tube([(s * 2.2, 0.17, -0.9), (s * 2.58, 0.36, -0.9), (s * 2.58, 0.36, 0.9), (s * 2.2, 0.17, 0.9)], 0.075, q(6, 4), dome=0).look('metal'), tube([(s * 2.58, 0.36, -0.6), (s * 2.58, 0.36, 0.6)], 0.12, q(8, 5), dome=1).look('dark')]
    return Node('Tray', P)
def bell():
    q = K.q; n = q(22, 11)
    return Node('Bell', [turned([(0, 0), (1.25, 0), (1.25, 0.22), (1.05, 0.34), (0.95, 0.36)], [0, .06, .1, .06, 0] if K.L == 0 else 0, n, 1).look('dark', RUBBER), torus(1.12, 0.07, n, 4).at(0, 0.32, 0).look('colour') if K.L == 0 else lathe([(1.19, 0.26, 1, .3), (0.97, 0.4, .5, 1)], n).look('colour'),
                         turned([(0.98, 0.42), (1.02, 0.46), (0.92, 1.0), (0.4, 1.34), (0.07, 1.39)], [0, .05, .5, .5, 0], n, [1, 1, q(3, 1), q(3, 2), 1]).look('metal'), light_ring(0.94, 0.4, 0.05, TURQ, n)],
                kids=[Node('Bell_Button', [lathe([(0.09, -0.12, 1, 0), (0.09, 0.14, 1, 0)], 8).look('metal'), turned([(0.09, 0.12), (0.26, 0.14), (0.26, 0.26), (0, 0.32)], [0, .05, .1, 0] if K.L == 0 else 0, q(14, 7), 1).look('colour')], (0, 1.38, 0))])
def menu():
    q = K.q; W, H = 9.0, 6.0; o = rect(W, H, 0.8, q(4, 2), 4.6); i = rect(W - 0.7, H - 0.7, 0.5, q(4, 2), 4.6)
    P = [slab(o, 0.5, q(0.16, 0), 1, q(0.16, 0), holes=(i,)).look('shell'), None if K.L else sweep(arc(0, 0, 0.055, 0, 270, 3), [(x, y, 0.2) for x, y, _, _ in i], True, (0, 0, 1)).look('glow', WARM)]
    for s in (-1, 1): P += [tube([(s * 3.2, 0.2, 0), (s * 3.2, 1.7, 0)], 0.16, q(8, 5), dome=0).look('metal'), turned([(0, 0), (0.7, 0), (0.7, 0.18), (0.2, 0.32)], [0, 0, .08, 0], q(14, 8), 1).at(s * 3.2, 0, 0).look('colour')]
    return Node('Menu', P, kids=[Node('Menu_Glass', [Part([(x, y, z) for x, y, _, _ in o], [(0, 0, z)] * len(o), ears(o), [(x * (1 if z > 0 else -1) / (W - 0.66) + 0.5, 0.5 - y / (H - 0.66)) for x, y, _, _ in o]).look('glass') for o in [rect(W - 0.66, H - 0.66, 0.5, q(4, 2))] for z in (0.06, -0.06)], (0, 4.6, 0))])


# ---------- for the walls of the kitchen and the shelves: both have their BACK at z 0 and look to -z (as Coder 1 places them)
def drawers():
    """two giant drawers, 2 x 2 m, 0.3 m deep; stands side by side without a gap"""
    q = K.q; P = [slab(rnd([(-1, 0), (1, 0), (1, 2), (-1, 2)], 0, 1, True), 0.06, 0, 1, 0, caps=(1, 0)).at(0, 0, 0.03).look('dark')]
    for y, h, m, t in ((0.62, 1.12, 'shell', PEARL), (1.58, 0.72, 'colour', RED)):
        P += [slab(rect(1.93, h, q(0.09, 0), q(2, 1), y), 0.16, q(0.05, 0), q(2, 1), 0, caps=(1, 0)).at(0, 0, 0.13).look(m, t, shade(y - h / 2, y + h * 0.3, 0.86))]
        g = y + h * 0.22; P += [tube([(-0.52, g, 0.255), (0.52, g, 0.255)], 0.045, 6, dome=1).look('metal')] + [slab(rect(0.1, 0.07, 0.02, 1, g), 0.05, 0, 1, 0, caps=(0, 0)).at(x, 0, 0.23).look('metal') for x in (-0.42, 0.42)] if K.L == 0 else [ slab(rect(1.1, 0.09, 0, 1, g), 0.08, 0, 1, 0, caps=(1, 0)).at(0, 0, 0.25).look('metal')]
    return Node('Drawers2', [p.turn('y', 180) for p in P])
def pan(r, d, mat, tint, inner, h):
    """a frying pan that hangs on its handle; y 0 = the hook, its inside looks to the front"""
    q = K.q; n = q(18, 9); y = -h - r
    return [turned([(0, 0), (r * 0.82, 0), (r, d), (r * 0.93, d)], 0 if K.L else [0, .05, .012, 0], n, 1).turn('x', 90).at(0, y, 0).look(mat, tint), turned([(r * 0.93, d), (r * 0.76, 0.03), (0, 0.03)], 0 if K.L else [0, .05, 0], n, 1).turn('x', 90).at(0, y, 0).look('dark' if inner == INK else 'shell', inner),
            slab(rnd([(-0.045, -h - 0.02), (0.045, -h - 0.02), (0.06, 0.07), (-0.06, 0.07)], q(0.04, 0), 1, True), 0.05, q(0.015, 0), 1).at(0, 0, d * 0.6).look('dark', RUBBER)]
def back_wall():
    """the wall behind the cooker, 10 x 2.5 m: pearl, a red band, pans on their hooks, a round window into space"""
    q = K.q; P = [slab(rect(10, 2.5, q(0.12, 0), q(2, 1), 1.25), 0.14, q(0.05, 0), q(2, 1), 0, caps=(1, 0)).at(0, 0, 0.07).look('shell', PEARL, shade(0, 1.6, 0.88)), slab(rect(9.7, 0.5, 0.2, q(3, 1), 0.42), 0.1, q(0.04, 0), 1, 0, caps=(1, 0)).at(0, 0, 0.18).look('colour', RED), slab(rect(9.4, 0.06, 0, 1, 0.76), 0.04, 0, 1, 0, caps=(1, 0)).at(0, 0, 0.155).look('glow', WARM)]
    y = 2.05; P += [tube([(-4.4, y, 0.32), (1.1, y, 0.32)], 0.05, q(6, 4), dome=1).look('metal')] + [tube([(x, y, 0.13), (x, y, 0.32)], 0.045, q(6, 4), dome=0).look('metal') for x in (-3.9, 0.6)]
    for x, a in ((-3.3, (0.42, 0.13, 'colour', RED, CREAM, 0.42)), (-2.1, (0.34, 0.11, 'metal', STEEL, INK, 0.36)), (-1.1, (0.26, 0.1, 'colour', '#FFC928', CREAM, 0.3))): P += [p.at(x, y - 0.05, 0.27) for p in pan(*a)]
    P += [turned([(0, 0), (0.1, 0.02), (0.16, 0.12), (0.15, 0.13), (0, 0.06)], 0, q(12, 6), 1).turn('x', 90).at(-0.1, y - 0.98, 0.26).look('metal'), slab(rect(0.05, 0.86, 0, 1, -0.42), 0.04).at(-0.1, y + 0.05, 0.31).look('metal')]   # (a ladle)
    w = [turned([(0.98, 0), (0.98, 0.1), (0.74, 0.1), (0.74, 0.02)], 0 if K.L else [0, .06, .04, 0], q(28, 14), 1).look('shell', CREAM), turned([(0.76, 0.09), (0.76, 0.14), (0.68, 0.14), (0.68, 0.02)], 0 if K.L else [0, .03, .03, 0], q(28, 14), 1).look('colour', RED), lathe([(0.7, 0.03, 0, 1), (0, 0.03, 0, 1)], q(28, 14)).look('dark', '#25337A')]
    P += [p.turn('x', 90).at(3.1, 1.5, 0.148) for p in w]
    P += [slab(rnd(star(5, 0.2, 0.09), 0, 1, True), 0.02, 0, 1, 0, caps=(1, 0)).at(2.88, 1.66, 0.193).look('glow', WARM), lathe([(0.17, 0, 0, 1), (0, 0, 0, 1)], q(14, 8)).turn('x', 90).at(3.36, 1.28, 0.193).look('glow', '#FF9C6A')] + ([lathe([(0.03, 0, 0, 1), (0, 0, 0, 1)], 6).turn('x', 90).at(x, yy, 0.193).look('glow', WARM) for x, yy in ((3.3, 1.9), (3.02, 1.12), (2.66, 1.32), (3.52, 1.64))] if K.L == 0 else [])
    return Node('BackWall', [p.turn('y', 180) for p in P])


# ---------- the roof over the hall: a ring on four posts and four petals that open like a flower. Middle = middle of the hall
RR, RY = 11.0, 7.6
def roof_frame():
    q = K.q; n = q(40, 20); P = [turned([(RR - 0.35, RY - 0.35), (RR + 0.35, RY - 0.35), (RR + 0.35, RY + 0.3), (RR - 0.35, RY + 0.3), (RR - 0.35, RY - 0.35)], 0 if K.L else [0, .16, .16, .16, 0], n, 1).look('shell'), lathe([(RR - 0.36, RY + 0.02, -1, 0), (RR - 0.36, RY - 0.14, -1, 0)], n).look('glow', WARM), lathe([(RR + 0.36, RY - 0.14, 1, 0), (RR + 0.36, RY + 0.02, 1, 0)], n).look('colour')]
    for x in (-8.4, 8.4):
        for z in (-6.9, 6.9):
            P += [turned([(0.62, 0), (0.62, 0.2), (0.34, 0.5)], [0, .08, 0], q(12, 7), 1).at(x, 0, z).look('metal'), lathe([(0.32, 0.45, 1, 0), (0.32, 2.42, 1, 0)], q(12, 6)).at(x, 0, z).look('colour'), lathe([(0.32, 2.68, 1, 0), (0.32, RY - 0.6, 1, 0)], q(12, 6)).at(x, 0, z).look('shell'), turned([(0.3, 2.38), (0.4, 2.42), (0.4, 2.68), (0.3, 2.72)], 0 if K.L else [0, .05, .05, 0], q(12, 6), 1).at(x, 0, z).look('metal'), turned([(0.3, RY - 0.8), (0.6, RY - 0.35), (0, RY - 0.34)], 0, q(12, 6)).at(x, 0, z).look('metal')]
    for a in range(4): P += [tube([(-1.1, 0, 0), (1.1, 0, 0)], 0.24, q(8, 5), dome=q(1, 0)).at(0, RY + 0.42, RR).turn('y', a * 90).look('metal')]
    return Node('RoofFrame', P)
def petal():
    """a quarter of the roof; its pivot is the hinge in the middle of its outer edge (put it 11 m from the middle, y 8.02). Turn it round its x to open it: 0 = closed, 1.9 = open"""
    q = K.q; m, k = q(6, 3), 6; r0, r1, H = 1.3, RR - 0.1, 3.0; f = lambda t: (r1 + (r0 - r1) * t, H * math.sin(t * PI / 2)); g = lambda t: math.atan2(H * PI / 2 * math.cos(t * PI / 2), r1 - r0); P = []
    c = lambda t, a, o=0.0: np.array([math.sin(a) * (f(t)[0] + o * math.sin(g(t))), f(t)[1] + o * math.cos(g(t)), math.cos(a) * (f(t)[0] + o * math.sin(g(t))) - RR]); nn = lambda t, a: np.array([math.sin(a) * math.sin(g(t)), math.cos(g(t)), math.cos(a) * math.sin(g(t))]); A = [math.radians(-44.6 + 89.2 * i / k) for i in range(k + 1)]; T = [i / m for i in range(m + 1)]
    for i in range(k):                                               # (outside pearl, inside an awning: red and cream stripes)
        for o, sg, mt, tint in ((0.12, 1, 'shell', PEARL), (-0.12, -1, *(('colour', RED) if i % 2 else ('shell', CREAM)))):
            V = [c(t, a, o) for t in T for a in (A[i], A[i + 1])]; P.append(Part(V, [nn(t, a) * sg for t in T for a in (A[i], A[i + 1])], [x for j in range(m) for x in ((j * 2, j * 2 + 1, j * 2 + 3), (j * 2, j * 2 + 3, j * 2 + 2))]).look(mt, tint))
    sec = rnd([(-0.2, -0.24), (0.2, -0.24), (0.2, 0.24), (-0.2, 0.24)], q(0.09, 0), 1, True)
    for a, off in ((A[0], 0.2), (A[-1], -0.2)): v = np.array([math.cos(a) * off, 0, -math.sin(a) * off]); P.append(sweep(sec, [c(t, a) + v for t in T], up=(0, 1, 0)).look('colour'))
    for t in (0, 1): P.append(sweep(sec, [c(t, a) for a in A], up=(0, 1, 0)).look('metal' if t else 'colour'))
    return Node('RoofPetal', P)

PIECES = [hall, hall_stage, hall_kitchen, roof_frame, petal, counter8, counter4, counter_bend, counter_end, bar, stool, shaker, cooker, lambda: belt(2), lambda: belt(4), belt_end, rail, arm, door, door_up, window, sign_burger, sign_shake, sign_star, sign_arrow, capsule, tray, bell, menu, drawers, back_wall]
