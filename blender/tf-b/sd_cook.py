# sd_cook.py - the fine model of the ROBOT COOK and his things for alive.js (Coder 4): every node has the name of the part there and stands round the same joint (tinyteam/future/c4/ALIVE-PARTS.md). Name_low = the lighter one.
# alive.js moves the parts; nothing here is animated. Pearl body, red band, red scarf and gloves, one big warm eye, a moustache, a soft hat one can stand on.
import math
import numpy as np
import sd_lib as K
from sd_lib import *

PI = math.pi
SKY, HONEY, CRUST, SOUP, SMOKE, IRIS = '#CFE3F5', '#F6C56B', '#D98B35', '#FF9B3D', '#2C3247', '#7FB6F0'
def shade(y0, y1, a, b=1.0):
    return lambda p, n: a + (b - a) * max(0, min(1, (p[1] - y0) / (y1 - y0)))
def disc(r, n, z=0.0):
    """a flat round thing that looks to +z"""
    return lathe([(r, 0, 0, 1), (0, 0, 0, 1)], n).turn('x', 90).at(0, 0, z)
def soft(pts, n, ends=None):
    """a turned shape without hard corners: every point has the middle of the normals beside it (few triangles, round light). ends = its first and last normal"""
    P = [np.array(p, float) for p in pts]; E = []
    for a, b in zip(P, P[1:]): d = b - a; E.append(np.array([d[1], -d[0]]) / np.linalg.norm(d))
    N = [E[0]] + [(a + b) / np.linalg.norm(a + b) for a, b in zip(E, E[1:])] + [E[-1]]
    if ends: N[0], N[-1] = [np.array(e, float) if e else m for e, m in zip(ends, (N[0], N[-1]))]
    return lathe([(*p, *m) for p, m in zip(P, N)], n)
def lobes(rows, n, k, deep):
    """a turned shape whose skin has soft folds: rows of (r, y, how deep the folds are there)"""
    return [[(r * (1 + deep * f * math.cos(k * 2 * PI * i / n)) * math.sin(2 * PI * i / n), y, r * (1 + deep * f * math.cos(k * 2 * PI * i / n)) * math.cos(2 * PI * i / n)) for i in range(n)] for r, y, f in rows]


# ---------- the cook
def cbase():
    q = K.q; P = [slab(rect(0.68, 0.4, 0.13, q(2, 1)), 0.07, 0, 1, 0, caps=(0, 0)).lay().at(0, 0.075, 0).look('dark', SMOKE), slab(rect(0.78, 0.5, 0.17, q(3, 1)), 0.15, q(0.05, 0.03), 1, 0, caps=(1, 0)).lay().at(0, 0.165, 0).look('shell', PEARL, shade(0.09, 0.2, 0.84))]
    if K.L == 0: P.append(slab(rect(0.795, 0.515, 0.177, 3), 0.035, 0, 1, 0, caps=(0, 0)).lay().at(0, 0.155, 0).look('colour', RED))
    return Node('cbase', P + [soft([(0.21, 0.235), (0.15, 0.275), (0.185, 0.33), (0.14, 0.38), (0.18, 0.45)] if K.L == 0 else [(0.2, 0.235), (0.15, 0.3), (0.17, 0.45)], q(10, 7)).look('metal')])
def ctorso():
    q = K.q; n = q(14, 9)
    P = [soft([(0, 0.44), (0.21, 0.455), (0.35, 0.545), (0.41, 0.69)], n, ((0, -1), (1, -.1))).look('shell', PEARL, shade(0.44, 0.66, 0.78)), turned([(0.405, 0.68), (0.428, 0.7), (0.428, 0.845), (0.405, 0.862)] if K.L == 0 else [(0.42, 0.685), (0.42, 0.86)], 0, n, 1).look('colour', RED),
         soft([(0.41, 0.855), (0.395, 0.94), (0.325, 1.055), (0.18, 1.15)] if K.L == 0 else [(0.41, 0.855), (0.36, 1.02), (0.18, 1.15)], n, ((1, .1), None)).look('shell')]
    P += [soft([(0.19, 1.1), (0.246, 1.15), (0.205, 1.215), (0.11, 1.235)] if K.L == 0 else [(0.19, 1.1), (0.24, 1.16), (0.11, 1.235)], q(11, 7), ((.6, -.8), (0, 1))).look('colour', RED)]                               # (the scarf)
    for s in (-1, 1): P.append(ball(0.135, n=q(8, 6), m=q(4, 3)).turn('z', 90).at(s * 0.41, 0.98, 0).look('metal').drop(lambda p, m, s=s: s * p[0] < 0.345))
    if K.L == 0:
        P += [lathe([(0.034, 0, 1, .3), (0.026, 0.016, .5, 1), (0, 0.02, 0, 1)], 7).turn('x', 90 - a).at(0, y, z).look('dark', SMOKE) for y, z, a in ((0.935, 0.389, 14), (1.02, 0.342, 36))]    # (two buttons)
        P += [slab(rnd([(0, 0), (s * 0.13, -0.075), (s * 0.115, 0.05)] if s > 0 else [(0, 0), (s * 0.115, 0.05), (s * 0.13, -0.075)], 0, 1, True), 0.04, 0, 1, 0, caps=(1, 0)).turn('x', -14).at(0, 1.13, 0.262).look('colour', RED) for s in (-1, 1)]
    return Node('ctorso', P)
def chead():
    q = K.q; P = [ball(0.36, 0.342, 0.36, n=q(14, 9), m=q(7, 5)).at(0, 0.3, 0).look('shell', PEARL, shade(-0.04, 0.3, 0.82))]
    for p in P[0].P: d = math.hypot(p[0], p[1] - 0.4); p[2] = min(p[2], 0.285 + 0.9 * max(0, d - 0.2))          # (a flat place for the eye, so that nothing of the round head comes through it)
    P.append(disc(0.16, q(9, 6)).at(0, 0.4, 0.3).look('shell', '#E7E1DA'))                                       # (his lid: seen for a moment when he blinks)
    P.append(lathe([(0.2, -0.075, 1, 0), (0.2, 0.035, 1, .3), (0.188, 0.055, .5, 1), (0.144, 0.05, 0, 1)] if K.L == 0 else [(0.2, -0.075, 1, 0), (0.2, 0.045, 1, .5), (0.144, 0.05, 0, 1)], q(14, 9)).turn('x', 90).at(0, 0.4, 0.29).look('metal'))
    for s in (-1, 1): P.append(soft([(0.1, 0), (0.09, 0.055), (0, 0.075)], q(8, 5), ((1, 0), (0, 1))).turn('z', -90 * s).at(s * 0.335, 0.3, 0).look('colour', RED))
    return Node('chead', P)
def ceye():
    e = lathe([(0.15, 0.0, .5, 1), (0.118, 0.03, .4, 1), (0, 0.044, 0, 1)], K.q(14, 9)).turn('x', 90); e.look('glow', '#FFFAF0', lambda p, n: '#BFE0FF' if math.hypot(p[0], p[1]) > 0.14 else '#FFFBF2'); return Node('ceye', [e])
def cpupil():
    p = lathe([(0.076, 0.044, .3, 1), (0.055, 0.058, .2, 1), (0, 0.062, 0, 1)], K.q(13, 9)).turn('x', 90).look('dark', '#1B2036'); return Node('cpupil', [p, disc(0.021, K.q(7, 5), 0.0665).at(0.026, 0.028, 0).look('glow', '#FFFFFF')])
def cstache():
    q = K.q; P = []
    for s in (-1, 1):
        way = [(0.0, 0.004, -0.004), (s * 0.075, -0.034, -0.002), (s * 0.165, -0.05, -0.014), (s * 0.245, -0.012, -0.045), (s * 0.3, 0.055, -0.085), (s * 0.302, 0.108, -0.1)]; way = way if K.L == 0 else [way[0], way[2], way[3], way[5]]
        P.append(tube(way, 0.07, q(7, 5), dome=0, taper=lambda t: 0.62 + 0.44 * math.sin(min(1, t * 2.1) * PI / 2) - 0.92 * max(0, t - 0.36) / 0.64).look('dark', SMOKE, lambda p, n: 1.0 if n[1] < 0.3 else 1.7))
    return Node('cstache', P)
def chat():
    q = K.q; n = q(20, 10); P = [turned([(0.226, 0.0), (0.24, 0.02), (0.24, 0.17), (0.2, 0.19)] if K.L == 0 else [(0.235, 0), (0.235, 0.19)], 0, q(14, 9), 1).look('colour', RED)]
    R = [(0.215, 0.175, 0), (0.285, 0.235, 1), (0.318, 0.325, 1), (0.29, 0.42, .9), (0.2, 0.495, .5), (0.09, 0.517, 0)] if K.L == 0 else [(0.215, 0.175, 0), (0.31, 0.29, 0), (0.27, 0.45, 0), (0.11, 0.515, 0)]
    puff = loft(lobes(R, n, 5, q(0.13, 0.09)), cap=(False, True)); return Node('chat', P + [lathe([(0, 0.004, 0, -1), (0.232, 0.004, 0, -1)], q(9, 6)).look('dark', SMOKE)] + [puff.look('shell', PEARL, lambda p, m: (0.8 + 0.2 * min(1, max(0, (p[1] - 0.17) / 0.12))) * (1 - 0.13 * max(0, -math.cos(5 * math.atan2(p[0], p[2]))) * (math.hypot(p[0], p[2]) > 0.12)))])
def bone(name, l, fore):
    q = K.q; n = q(8, 6)
    P = [soft(([(0, -0.07), (0.056, -0.05), (0.076, 0.0), (0.069, l), (0.05, l + 0.045)] if K.L == 0 else [(0.04, -0.06), (0.076, 0.0), (0.06, l + 0.03)]) if not fore else [(0, -0.078), (0.06, -0.055), (0.083, 0.0), (0.05, 0.07)][K.L:], n).look('metal' if fore else 'shell')]
    if fore: P += [soft([(0.048, 0.05), (0.068, 0.11), (0.08, l - 0.1)][0 if K.L == 0 else 1:], n).look('shell'), soft([(0.076, l - 0.13), (0.1, l - 0.09), (0.096, l - 0.04), (0.06, l - 0.015)][:4 - K.L], n).look('colour', RED)]
    else: P += [soft([(0.07, 0.17), (0.095, 0.21), (0.093, 0.27), (0.07, 0.31)] if K.L == 0 else [(0.07, 0.17), (0.096, 0.24), (0.07, 0.31)], n).look('colour', RED)]
    return Node(name, P)
def cupper(): return bone('cupper', 0.52, False)
def cfore(): return bone('cfore', 0.50, True)
def cmitt():
    q = K.q; n = q(10, 7); oval = lambda y, x, z, cx=0.0: [(cx + x * math.sin(2 * PI * i / n), y, z * math.cos(2 * PI * i / n)) for i in range(n)]
    R = [oval(0.0, 0.075, 0.07), oval(0.05, 0.115, 0.095), oval(0.13, 0.132, 0.1, -0.006), oval(0.205, 0.108, 0.08, -0.012), oval(0.245, 0.055, 0.04, -0.014)] if K.L == 0 else [oval(0.0, 0.08, 0.075), oval(0.1, 0.13, 0.1), oval(0.215, 0.1, 0.07, -0.01)]
    P = [loft(R, cap=(False, True)).look('colour', RED, shade(0.0, 0.18, 0.86)), ball(0.058, 0.092, 0.056, n=q(7, 5), m=q(4, 3)).turn('z', -42).at(0.128, 0.105, 0.012).look('colour', RED)]
    return Node('cmitt', P + [soft([(0.08, -0.06), (0.114, -0.04), (0.112, 0.012), (0.08, 0.035)] if K.L == 0 else [(0.08, -0.055), (0.116, -0.01), (0.08, 0.03)], q(9, 6)).look('shell', CREAM)])
def ladle():
    q = K.q; n = q(8, 6); return Node('ladle', [tube([(0, -0.15, 0.0), (0, 0.34, 0.0)], 0.022, q(5, 3), dome=0).look('metal'), tube([(0, 0.33, 0), (0, 0.52, 0)], 0.036, q(6, 5), dome=0).look('colour', RED),
                 lathe([(0, -0.2, 0, -1), (0.085, -0.182, .5, -.8), (0.127, -0.09, 1, 0)], n).look('metal'), lathe([(0.127, -0.09, -.6, 1), (0.075, -0.158, -.5, .8), (0, -0.172, 0, 1)], n).look('metal', '#AEB7C6')])
def pan():
    q = K.q; n = q(14, 9); return Node('pan', [turned([(0, 0), (0.262, 0), (0.33, 0.085)], 0, n, 1).look('colour', RED), lathe([(0.33, 0.085, .3, 1), (0.306, 0.085, -.3, 1), (0.252, 0.022, -.4, 1), (0, 0.022, 0, 1)], n).look('dark', SMOKE),
                 tube([(0, 0.066, -0.29), (0, 0.082, -0.44)], 0.024, q(5, 3), dome=0).look('metal'), tube([(0, 0.08, -0.42), (0, 0.098, -0.7)], 0.034, q(6, 4), dome=0).look('dark', RUBBER)])
def cake():
    c = lambda p, n: CRUST if math.hypot(p[0], p[2]) < 0.15 and abs(p[1]) > 0.02 else HONEY
    q = K.q; return Node('cake', [lathe([(0, -0.022, 0, -1), (0.188, -0.022, .2, -1), (0.222, 0, 1, 0), (0.188, 0.022, .2, 1), (0, 0.022, 0, 1)], q(14, 8)).look('soft', HONEY, c)])
def rail():
    """1 m along x (alive.js stretches it): a metal head on a dark foot, a thin line of light in front and behind"""
    P = [slab(rnd([(-0.5, 0.0), (0.5, 0.0), (0.5, 0.05), (-0.5, 0.05)], 0, 1, True), 0.16, 0, 1, 0, caps=(1, 1)).look('dark', SMOKE)]; e = lambda r: [(x, y, nx, ny) for x, y, nx, ny in rnd(r, 0, 1)]
    top = [(-0.1, 0.045, -1, 0), (-0.1, 0.075, -1, .4), (-0.08, 0.09, -.4, 1), (0.08, 0.09, .4, 1), (0.1, 0.075, 1, .4), (0.1, 0.045, 1, 0)]
    M = Part([(x, y, z) for x in (-0.5, 0.5) for z, y, _, _ in top], [(0, ny, nz) for _ in (0, 1) for _, _, nz, ny in top], [t for i in range(5) for t in ((i, i + 1, i + 7), (i, i + 7, i + 6))]).look('metal')
    C = [Part([(s * 0.5, y, z) for z, y, _, _ in top], [(s, 0, 0)] * 6, [(0, i, i + 1) for i in range(1, 5)]).look('metal') for s in (-1, 1)]
    return Node('rail', P + [M] + C)

# ---------- what stands on his counter
def pot():
    q = K.q; n = q(14, 9); P = [soft([(0.29, 0.0), (0.352, 0.05), (0.378, 0.41)], n, ((.8, -.6), None)).look('colour', RED, shade(0, 0.25, 0.82)), turned([(0.37, 0.4), (0.41, 0.41), (0.41, 0.46), (0.36, 0.46), (0.35, 0.33)][q(0, 1):], 0, n, 1).look('metal')]
    P += [lathe([(0.355, 0.335, 0, 1), (0, 0.338, 0, 1)], n).look('soft', SOUP)]
    for s in (-1, 1): P.append(tube([(s * 0.36, 0.27, 0.085), (s * 0.47, 0.285, 0.075), (s * 0.47, 0.285, -0.075), (s * 0.36, 0.27, -0.085)], 0.025, q(5, 3), dome=0).look('dark', RUBBER))
    if K.L == 0: P += [ball(0.055, 0.03, 0.055, 6, 2, 0, 90).at(x, 0.334, z).look('soft', c) for x, z, c in ((0.16, 0.1, '#7CC64A'), (-0.13, 0.17, '#E8392A'), (-0.06, -0.19, '#7CC64A'))]
    return Node('pot', P)
def stoolleg():
    return Node('stoolleg', [soft([(0.3, 0), (0.28, 0.05), (0.1, 0.09), (0.07, 0.16), (0.07, 1.0)][K.L:], K.q(11, 7), (None, (1, 0))).look('metal')])
def stoolseat():
    q = K.q; P = [soft([(0.09, -0.1), (0.3, -0.09), (0.408, -0.035), (0.375, 0.012)], q(14, 9), ((0, -1), (.5, .8))).look('metal')]
    for i in range(6): P.append(lathe([(0.375, 0.0, 1, .1), (0.37, 0.05, .8, .6), (0, 0.087, 0, 1)], q(3, 1), i * 60, i * 60 + 60).look('colour' if i % 2 else 'shell', RED if i % 2 else CREAM))
    return Node('stoolseat', P)
def s_glass():
    q = K.q; n = q(9, 7); return Node('s-glass', [soft([(0.09, 0), (0.028, 0.045), (0.028, 0.1), (0.095, 0.16), (0.115, 0.3)], n, ((.4, .9), None)).look('shell', SKY), lathe([(0.115, 0.3, 0, 1), (0.098, 0.3, 0, 1), (0.095, 0.27, -1, .1)][K.L:] if K.L == 0 else [(0.115, 0.3, 0, 1), (0.095, 0.28, 0, 1)], n).look('shell', SKY), lathe([(0.1, 0.278, 0, 1), (0, 0.285, 0, 1)], n).look('soft', '#FFD9E4')] + ([ball(0.03, n=5, m=3).at(0.03, 0.3, 0.02).look('colour', RED)] if K.L == 0 else []))
def s_plate():
    q = K.q; n = q(12, 8); P = [soft([(0.12, 0), (0.1, 0.05), (0, 0.055)], q(8, 5), ((1, 0), (0, 1))).look('dark', SMOKE)]
    d = [lathe([(0, -0.012, 0, -1), (0.105, -0.012, 0, -1), (0.192, 0.02, .5, -1)], n).look('shell'), lathe([(0.192, 0.02, -.1, 1), (0.158, 0.01, -.3, 1)], n).look('colour', RED), lathe([(0.158, 0.01, -.3, 1), (0, 0.0, 0, 1)], n).look('shell')]
    return Node('s-plate', P + [p.turn('x', 90 - 10).at(0, 0.215, 0.0) for p in d])
def s_salt():
    q = K.q; return Node('s-salt', [soft([(0.09, 0), (0.062, 0.19)], q(8, 6)).look('shell', CREAM), soft([(0.072, 0.185), (0.072, 0.22), (0.045, 0.268), (0, 0.278)], q(8, 6), (None, (0, 1))).look('metal')])

# ---------- the big shaker of alive.js: base, cup and lid jump apart
def shbase():
    n = K.q(16, 10); return Node('shbase', [soft([(0.85, 0), (0.83, 0.12), (0.7, 0.2), (0.6, 0.21)], n, (None, (0, 1))).look('shell'), lathe([(0.71, 0.185, 1, .3), (0.71, 0.228, .5, 1), (0.63, 0.228, -.3, 1), (0.62, 0.2, -1, 0)][K.L:4 - K.L], n).look('glow', WARM), soft([(0.6, 0.2), (0.48, 0.26), (0.48, 0.34), (0.6, 0.42)], n, ((.3, 1), None)).look('metal'), lathe([(0.6, 0.42, 0, 1), (0, 0.42, 0, 1)], n).look('metal')])
def shcup():
    q = K.q; n = q(16, 10); r = lambda y: 0.48 + (y - 0.05) * 0.15; P = [soft([(0, 0), (0.41, 0), (0.48, 0.05), (r(0.41), 0.41)], n, ((0, -1), None)).look('shell', PEARL, shade(0, 0.3, 0.84)), turned([(r(.4), 0.4), (r(.4) + 0.025, 0.42), (r(.8) + 0.025, 0.8), (r(.8), 0.82)][K.L:4 - K.L], 0, n, 1).look('colour', RED), turned([(r(.8), 0.8), (0.675, 1.32), (0.69, 1.4), (0.6, 1.4)], 0, n, 1).look('shell'), lathe([(0.6, 1.4, -1, .1), (0.59, 1.3, -1, .1)], n).look('shell'), lathe([(0.595, 1.3, 0, 1), (0, 1.315, 0, 1)], n).look('soft', '#FFB9CE')]
    if K.L == 0:
        for a in range(0, 360, 72): P.append(slab(rnd(star(5, 0.12, 0.055), 0, 1, True), 0.02, 0, 1, 0, caps=(1, 0)).drop(lambda p, m: m[2] < 0.5).turn('x', -8.5).at(0, 0.61, r(.61) + 0.03).turn('y', a).look('shell', CREAM))
    return Node('shcup', P)
def shlid():
    n = K.q(18, 10); return Node('shlid', [soft([(0.7, 0), (0.71, 0.1), (0.655, 0.21), (0.44, 0.41), (0.25, 0.48)], n, ((1, 0), None)).look('metal'), soft([(0.262, 0.46), (0.285, 0.52), (0.28, 0.69), (0.22, 0.765), (0, 0.78)], K.q(12, 8), (None, (0, 1))).look('colour', RED), lathe([(0, 0.02, 0, -1), (0.7, 0, 0, -1)], n).look('dark', SMOKE)])
def flap():
    q = K.q; return Node('flap', [slab(rnd([(-0.5, -0.62), (0.5, -0.62), (0.5, -0.03), (-0.5, -0.03)], 0, 1, True), 0.07, q(0.02, 0), 1, 0, caps=(1, 1)).lay().at(0, -0.035, 0).look('colour', RED), tube([(-0.52, -0.02, 0), (0.52, -0.02, 0)], 0.06, q(6, 5), dome=0).look('metal')])

# ---------- small food without weight (soft light colours: the food of the task must stand out)
def f_ball():
    q = K.q; return Node('f-ball', [ball(0.235, 0.215, 0.235, q(8, 6), q(5, 4)).look('soft', '#A9D98A', shade(-0.2, 0.1, 0.86)), tube([(0, 0.2, 0), (0.03, 0.29, 0)], 0.022, 3, dome=0).look('soft', '#9A7A58')])
def f_egg():
    return Node('f-egg', [soft([(0, -0.22), (0.115, -0.19), (0.19, -0.07), (0.175, 0.07), (0.1, 0.205), (0, 0.255)], K.q(9, 7), ((0, -1), (0, 1))).look('soft', '#FFF1DF')])
def f_ring():
    q = K.q; n = q(11, 8); c = lambda p, m: '#F6B8CF' if m[1] > 0.1 else '#F0C48A'; t = torus(0.19, 0.095, n, q(5, 4)); return Node('f-ring', [t.look('soft', '#F0C48A', c)])
def f_bun():
    q = K.q; n = q(10, 7); return Node('f-bun', [soft([(0, -0.17), (0.23, -0.165), (0.28, -0.045)], n, ((0, -1), (1, 0))).look('soft', '#EDBE80'), soft([(0.24, -0.075), (0.318, -0.035), (0.27, 0.0)], n).look('soft', '#B7DC8E'), soft([(0.285, -0.022), (0.27, 0.1), (0.16, 0.2), (0, 0.24)], n, ((1, 0), (0, 1))).look('soft', '#F0C48A')])
def f_cube():
    return Node('f-cube', [box(0.38, 0.28, 0.38, 0.045, 1).at(0, -0.14, 0).look('soft', '#FFE39A')])
def f_cup():
    n = K.q(10, 7); return Node('f-cup', [turned([(0, -0.22), (0.13, -0.22), (0.2, 0.22)], 0, n, 1).look('soft', '#CFE6F7'), lathe([(0.2, 0.22, 0, 1), (0.17, 0.22, 0, 1), (0.145, 0.08, -1, .2), (0, 0.08, 0, 1)], n).look('soft', '#FFF6E4')])

PIECES = [cbase, ctorso, chead, ceye, cpupil, cstache, chat, cupper, cfore, cmitt, ladle, pan, cake, rail, pot, stoolleg, stoolseat, s_glass, s_plate, s_salt, shbase, shcup, shlid, flap, f_ball, f_egg, f_ring, f_bun, f_cube, f_cup]
