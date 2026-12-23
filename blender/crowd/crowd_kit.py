"""The crowd of all games: twelve people (six in winter clothes, six in summer clothes), built once, packed into sports/toy/crowd/crowddata.js
blender -b --factory-startup -P crowd_kit.py -- <folder for the check models>

A person looks towards Blender's -Y and stands on z 0, about 1.8 m tall. Every corner has a ZONE (skin, coat, hat ...) and a height of light; the game puts the colours in.
Two poses in one: the points are the cheering pose, `calm` is the way from there to the quiet pose. The first `front` triangles are what you see from the front, the rest closes the back."""
import base64
import json
import math
import os
import struct
import sys

import bpy
from mathutils import Vector as V3

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import toy_lib as T

Geo, lathe = T.Geo, T.lathe
OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
ZONES = ['skin', 'coat', 'hat', 'accent', 'legs', 'hair', 'light', 'dark', 'mouth']
Z = {k: i for i, k in enumerate(ZONES)}
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
NO = V3((0, 0, 0))
P8, P6 = -math.pi / 2 + math.pi / 8, -math.pi / 2                  # eight sides: a flat side looks forward; six sides: a corner does


class Body:
    """front = what the lens sees, back = the rest"""

    def __init__(self):
        self.front, self.back = Geo(), Geo()

    def put(self, g, f, keep=None, calm=None):
        """f(point, normal) -> (zone, light 0 .. 1); keep(centre, normal) = belongs to the front; calm = list of ways, one for each point"""
        for i, (p, n) in enumerate(zip(g.V, g.N)):
            z, h = f(p, n)
            g.M[i] = (Z[z], clamp(h), calm[i] if calm else NO)
        a, b = Geo(), Geo()
        for q in (a, b):
            q.V, q.N, q.M = list(g.V), list(g.N), list(g.M)
        for t in g.F:
            c = (g.V[t[0]] + g.V[t[1]] + g.V[t[2]]) / 3
            n = (g.V[t[1]] - g.V[t[0]]).cross(g.V[t[2]] - g.V[t[0]]).normalized()
            q = a if keep is None or keep(c, n) else b
            q.F.append(t), q.mat.append('M_Toy')
        self.front.add(a), self.back.add(b)


# ---------------------------------------------------------------- the arms: shoulder, elbow, hand; cheering and calm
SH = 1.0
ARMS = {                                                           # name: (left cheering, left calm, right cheering, right calm), each (elbow, hand)
    'up': (((-.45, -.06, 1.30), (-.52, -.10, 1.82)), ((-.45, -.02, .80), (-.42, -.17, .52)), ((.45, -.06, 1.30), (.55, -.10, 1.76)), ((.45, -.02, .80), (.42, -.17, .52))),
    'wave': (((-.42, -.06, 1.38), (-.44, -.10, 1.98)), ((-.50, .02, .84), (-.27, -.27, .70)), ((.47, -.10, .94), (.30, -.40, 1.10)), ((.50, .02, .84), (.27, -.27, .70))),
    'clap': (((-.46, -.06, 1.38), (-.10, -.12, 1.94)), ((-.45, -.14, .86), (-.085, -.42, .98)), ((.46, -.06, 1.38), (.10, -.12, 1.94)), ((.45, -.14, .86), (.085, -.42, .98))),
    'scarf': (((-.45, -.06, 1.32), (-.47, -.14, 1.84)), ((-.47, -.10, .84), (-.44, -.33, 1.00)), ((.45, -.06, 1.32), (.47, -.14, 1.84)), ((.47, -.10, .84), (.44, -.33, 1.00))),
    'cup': (((-.46, -.06, 1.30), (-.56, -.10, 1.74)), ((-.46, -.02, .80), (-.43, -.17, .52)), ((.46, -.10, 1.24), (.40, -.24, 1.70)), ((.45, -.12, .84), (.20, -.42, 1.00))),
    'fists': (((-.50, -.08, 1.16), (-.40, -.20, 1.60)), ((-.48, -.06, .84), (-.22, -.36, .92)), ((.50, -.08, 1.16), (.40, -.20, 1.60)), ((.48, -.06, .84), (.22, -.36, .92))),
}


def frame(d):
    """across the arm: always turned the same way, so that both poses fit together point by point"""
    u = d.cross(V3((0, 1, 0)))
    u = u.normalized() if u.length > 1e-3 else V3((1, 0, 0))
    if u.x < 0:
        u = -u
    return u, d.cross(u).normalized()


def arm_points(m, e, h, bare):
    """-> [(points, normals) of the sleeve, of the forearm (summer: bare), of the hand]"""
    s, e, h = V3((m * .28, 0, SH)), V3(e), V3(h)
    d1, d2 = (e - s).normalized(), (h - e).normalized()
    ring = lambda c, d, r: [(c + (u * math.cos(a) + w * math.sin(a)) * r, u * math.cos(a) + w * math.sin(a)) for u, w in (frame(d),) for a in (math.pi / 4, math.pi * .75, math.pi * 1.25, math.pi * 1.75)]
    up = ring(s, d1, .105) + ring(e + d1 * .045, d1, .092 if bare else .09)        # (both halves run past the elbow and are closed there: no gap, however sharp the bend)
    lo = ring(e - d2 * .045, d2, .066 if bare else .088) + ring(h, d2, .054 if bare else .070)
    r = .074 if bare else .094                                     # a fist: a little wider than the arm, its top round
    soft = lambda R, k: [(p, (n + d2 * k).normalized()) for p, n in R]
    ha = soft(ring(h - d2 * .015, d2, r), -.4) + soft(ring(h + d2 * (.085 if bare else .11), d2, r * .74), .9)
    return up, lo, ha


def arms(b, name, bare, hand):
    A = ARMS[name]
    for m, joy, calm in ((-1, A[0], A[1]), (1, A[2], A[3])):
        for k, (P, Q) in enumerate(zip(arm_points(m, *joy, bare), arm_points(m, *calm, bare))):
            g = Geo()
            for p, n in P:
                g.v(p, n)
            if k < 2:
                g.strip([0, 1, 2, 3], [4, 5, 6, 7])
                n0, d = len(g.V), ((V3(joy[0]) - V3((m * .28, 0, SH))) if k == 0 else (V3(joy[0]) - V3(joy[1]))).normalized()
                for i in ((4, 5, 6, 7) if k == 0 else (0, 1, 2, 3)):
                    g.v(P[i][0], d)
                g.quad(n0, n0 + 1, n0 + 2, n0 + 3)
            else:
                g.strip([0, 1, 2, 3], [4, 5, 6, 7]), g.quad(4, 5, 6, 7), g.quad(3, 2, 1, 0)
            zone = 'coat' if k == 0 or (k == 1 and not bare) else 'skin' if bare else hand
            b.put(g, lambda p, n: (zone, .62 + .16 * n.z), None, [V3(q) - V3(p) for (p, _), (q, _) in zip(P, Q)] + ([V3(Q[i][0]) - V3(P[i][0]) for i in ((4, 5, 6, 7) if k == 0 else (0, 1, 2, 3))] if k < 2 else []))


# ---------------------------------------------------------------- heads
FRONT = lambda c, n: n.y < .75


def face(b, glasses=False):
    b.put(lathe([(.17, 1.20), (.24, 1.40), (.235, 1.52)] if glasses is None else [(.17, 1.20), (.24, 1.42)], 8, P8), lambda p, n: ('skin', .66 + .8 * (p.z - 1.22) - .25 * max(0, n.y)), lambda c, n: n.y < .4)
    f = Geo()
    S = lambda x, z: f.v((x, -(.17 + .07 * (z - 1.20) / .22) * math.cos(math.pi / 8) - .012, z), (0, -1, 0))
    if glasses:                                                    # sunglasses
        f.quad(S(-.112, 1.345), S(.112, 1.345), S(.122, 1.405), S(-.122, 1.405))
    else:
        for m in (-1, 1):
            f.quad(S(m * .076 - .021, 1.335), S(m * .076 + .021, 1.335), S(m * .076 + .021, 1.39), S(m * .076 - .021, 1.39))
    k = len(f.V)
    f.quad(S(-.034, 1.256), S(.034, 1.256), S(.064, 1.310), S(-.064, 1.310))
    at = {tuple(p) for p in f.V[k:]}
    b.put(f, lambda p, n: ('mouth', .55) if tuple(p) in at else ('dark', .5))


def ball(b, zone, at, r):
    """a round card: a bobble, a bun"""
    g = Geo()
    g.poly([g.v((at[0] + r * math.cos(a), at[1] - .03 * math.sin(a), at[2] + r * .96 * math.sin(a)), (math.cos(a), -1, math.sin(a))) for a in [math.tau * i / 6 for i in range(6)]])
    b.put(g, lambda p, n: (zone, .66 + .2 * n.z))
    g = Geo()                                                      # its back
    g.poly([g.v((at[0] + r * math.cos(a), at[1] + .02 - .03 * math.sin(a), at[2] + r * .96 * math.sin(a)), (math.cos(a), 1, math.sin(a))) for a in [math.tau * i / 6 for i in range(6)]])
    b.put(g, lambda p, n: (zone, .5 + .2 * n.z), lambda c, n: False)


def dome(b, zone, rings, lo=.52):
    b.put(lathe(rings, 8, P8), lambda p, n: (zone, lo + .34 * n.z), FRONT)


def bob_hair(b, low, hat=False):
    """hair to the chin: open in front of the face"""
    g = lathe([(.262, low), (.292, 1.40), (.262 if hat else .275, 1.46 if hat else 1.50)], 8, P8)
    g.cull(lambda c, n: n.y > -.80)
    b.put(g, lambda p, n: ('hair', .40 + .5 * clamp((p.z - low) / .4)), lambda c, n: n.y < .75)


def head(b, kind):
    if kind == 'bobble':                                           # a wool hat with a bobble
        face(b)
        dome(b, 'hat', [(.258, 1.415), (.228, 1.61), (0, 1.735)])
        ball(b, 'light', (0, -.10, 1.775), .092)
    elif kind == 'bobble-hair':
        face(b)
        dome(b, 'hat', [(.272, 1.43), (.232, 1.62), (0, 1.745)])
        ball(b, 'accent', (0, -.10, 1.785), .092)
        bob_hair(b, 1.17, True)
    elif kind == 'beanie':                                         # a turned-up rim in the second colour
        face(b)
        b.put(lathe([(.268, 1.41), (.268, 1.50)], 8, P8), lambda p, n: ('accent', .5 + .8 * (p.z - 1.41)), FRONT)
        dome(b, 'hat', [(.250, 1.49), (.205, 1.67), (0, 1.76)])
    elif kind == 'band':                                           # hair with a warm band over the ears
        face(b)
        b.put(lathe([(.270, 1.41), (.268, 1.51)], 8, P8), lambda p, n: ('hat', .55 + .9 * (p.z - 1.41)), FRONT)
        dome(b, 'hair', [(.258, 1.50), (.215, 1.66), (0, 1.75)])
    elif kind == 'cap':                                            # a cap with its peak
        face(b)
        dome(b, 'hat', [(.256, 1.42), (.225, 1.60), (0, 1.70)])
        g = Geo()
        E = [(.215, -.12), (.17, -.37), (-.17, -.37), (-.215, -.12)]
        g.poly([g.v((x, y, 1.445 - .10 * (-y - .12)), (0, -.3, 1)) for x, y in E])
        b.put(g, lambda p, n: ('accent', .72))
        g = Geo()
        g.poly([g.v((x, y, 1.435 - .10 * (-y - .12)), (0, -.3, -1)) for x, y in E])
        b.put(g, lambda p, n: ('accent', .22))
    elif kind == 'bob':
        face(b)
        dome(b, 'hair', [(.275, 1.50), (.235, 1.65), (0, 1.745)])
        bob_hair(b, 1.15)
        g = Geo()                                                  # the fringe
        g.poly([g.v((x, y, z), (x * 2, -1, .1)) for x, y, z in ((-.20, -.205, 1.44), (.20, -.205, 1.44), (.115, -.262, 1.51), (-.115, -.262, 1.51))])
        b.put(g, lambda p, n: ('hair', .6))
    elif kind in ('short', 'shades'):
        face(b, kind == 'shades')
        g = lathe([(.254, 1.44), (.245, 1.60), (.12, 1.72), (0, 1.735)], 8, P8 + .12)
        for i, p in enumerate(g.V):                                # not one straight line over the forehead
            if p.z < 1.5:
                p.z += .035 * math.sin(3.1 * math.atan2(p.x, -p.y) + .9) - (.10 if abs(p.x) > .2 else 0)
        b.put(g, lambda p, n: ('hair', .50 + .32 * n.z), FRONT)
    elif kind == 'bun':
        face(b)
        dome(b, 'hair', [(.256, 1.43), (.225, 1.61), (0, 1.715)])
        ball(b, 'hair', (0, -.02, 1.775), .105)
        b.put(lathe([(.262, 1.475), (.254, 1.525)], 8, P8), lambda p, n: ('accent', .72), FRONT)
    elif kind == 'sunhat':
        face(b)
        b.put(lathe([(.375, 1.415), (.235, 1.485)], 8, P8), lambda p, n: ('hat', .60 if p.z > 1.45 else .78), FRONT)
        g = lathe([(.375, 1.41), (.235, 1.48)], 8, P8)             # the shadow side of the brim
        g.N, g.F = [-n for n in g.N], [(a, c, d) for a, d, c in g.F]
        b.put(g, lambda p, n: ('hat', .18), lambda c, n: c.y < .1)
        b.put(lathe([(.238, 1.482), (.232, 1.53)], 8, P8), lambda p, n: ('accent', .6), FRONT)
        dome(b, 'hat', [(.232, 1.528), (.205, 1.66), (0, 1.715)])


def near(winter, pose, top):
    b = Body()
    b.put(lathe([(.21, 0), (.25, .47)], 6, P6, (1.0, .72)), lambda p, n: ('legs', .30 + .8 * p.z), FRONT)
    g = Geo()                                                      # the soles
    g.poly([g.v((.21 * math.cos(P6 + math.tau * i / 6), .1512 * math.sin(P6 + math.tau * i / 6), .002), (0, 0, -1)) for i in range(6)])
    b.put(g, lambda p, n: ('dark', .3), lambda c, n: False)
    g = Geo()                                                      # the gap between the legs
    g.poly([g.v((x, y - .012, z), (0, -1, 0)) for x, y, z in ((-.030, -.151, 0), (.030, -.151, 0), (.008, -.175, .40), (-.008, -.175, .40))])
    b.put(g, lambda p, n: ('dark', .35))
    J = [(.315, .42), (.375, .90), (.275, 1.14)] if winter else [(.300, .43), (.350, .92), (.225, 1.13)]
    b.put(lathe(J, 6, P6, (1.0, .72)), lambda p, n: ('coat', .44 + .40 * clamp((p.z - .42) / .7) + .12 * n.z), FRONT)
    if winter:
        b.put(lathe([(.27, 1.08), (.20, 1.235)], 6, P6, (1.0, .9)), lambda p, n: ('accent', .66 if p.z > 1.2 else .34), FRONT)
    else:                                                          # a neck and the edge of the shirt
        b.put(lathe([(.125, 1.10), (.125, 1.25)], 6, P6), lambda p, n: ('skin', .42), lambda c, n: n.y < .75)
        b.put(lathe([(.232, 1.105), (.150, 1.165)], 6, P6, (1.0, .74)), lambda p, n: ('accent', .66), FRONT)
    head(b, top)
    arms(b, pose, not winter, 'light')
    A = ARMS[pose]
    if pose == 'scarf':
        X = [(-.66, 1.56), (-.47, 1.90), (-.16, 1.83), (.16, 1.83), (.47, 1.90), (.66, 1.56)]
        for side in (0, 1):
            for i in range(5):
                q, (x0, z0), (x1, z1) = Geo(), X[i], X[i + 1]
                y, ny = (-.17, -1) if side == 0 else (-.155, 1)
                q.quad(q.v((x0, y, z0 - .09), (x0 * .5, ny, 0)), q.v((x1, y, z1 - .09), (x1 * .5, ny, 0)), q.v((x1 + (.15 if i == 4 else 0), y + .01, z1 + .09), (x1 * .5, ny, .3)), q.v((x0 - (.15 if i == 0 else 0), y + .01, z0 + .09), (x0 * .5, ny, .3)))
                b.put(q, lambda p, n: (('accent', 'light')[i % 2], .62 + .15 * n.z), lambda c, n: side == 0, [V3((0, -.19, -.84))] * 4)
    if pose == 'cup':
        h, c = V3(A[2][1]), V3(A[3][1])
        g = lathe([(.062, .02), (.085, .20)], 5, P6)
        for i in range(len(g.V)):
            g.V[i] = g.V[i] + h + V3((0, -.06, 0))
        q = Geo()                                                  # the cocoa
        q.poly([q.v(h + V3((.080 * math.cos(P6 + math.tau * i / 5), -.06 + .080 * math.sin(P6 + math.tau * i / 5), .17)), (0, 0, 1)) for i in range(5)])
        b.put(q, lambda p, n: ('dark', .6), None, [c - h] * 5)
        b.put(g, lambda p, n: ('accent', .5 + 1.6 * (p.z - h.z - .02)), None, [c - h] * len(g.V))
    return b


def mid(winter, pose, top):
    """17 triangles: the same outline as a card, its light bent round"""
    b = Body()
    P = lambda q, L: [q.v((x, y, z), (x * 2.2, -1, nz)) for x, y, z, nz in L]
    parts = []
    w = .375 if winter else .350
    q = Geo()
    q.poly(P(q, [(-.21, .01, 0, 0), (.21, .01, 0, 0), (.25, .01, .47, 0), (-.25, .01, .47, 0)]))
    parts.append((q, lambda p, n: ('legs', .30 + .8 * p.z), None))
    q = Geo()
    q.poly(P(q, [(-.31, 0, .43, 0), (.31, 0, .43, 0), (w, 0, .92, .1), (.21, 0, 1.22, .6), (-.21, 0, 1.22, .6), (-w, 0, .92, .1)]))
    parts.append((q, lambda p, n: ('coat', .42 + .40 * clamp((p.z - .42) / .7) + .10 * n.z), None))
    q = Geo()
    q.poly(P(q, [(-.14, -.05, 1.20, -.2), (.14, -.05, 1.20, -.2), (.235, -.05, 1.43, .1), (-.235, -.05, 1.43, .1)]))
    parts.append((q, lambda p, n: ('skin', .55 + 1.5 * (p.z - 1.22)), None))
    q = Geo()
    zone = {'bob': 'hair', 'short': 'hair', 'shades': 'hair', 'bun': 'hair', 'band': 'hair'}.get(top, 'hat')
    lo, wi = (1.27, .275) if top == 'bob' else (1.42, .34) if top == 'sunhat' else (1.42, .255)
    q.poly(P(q, [(-wi, -.045 if lo < 1.4 else -.06, lo, .1), (wi, -.045 if lo < 1.4 else -.06, lo, .1), (.215, -.06, 1.62, .6), (0, -.06, 1.80 if top in ('bobble', 'bobble-hair', 'bun') else 1.75, 1.0), (-.215, -.06, 1.62, .6)]))
    if lo < 1.4:                                                   # (long hair hangs beside the face, so the face lies in front of it)
        for i, p in enumerate(parts[2][0].V):
            p.y = -.07
            if p.z > 1.3:
                p.x, p.z = p.x * .8, 1.45
    parts.append((q, lambda p, n: (zone, .50 + .30 * n.z), None))
    A = ARMS[pose]
    for m, joy, calm in ((-1, A[0], A[1]), (1, A[2], A[3])):
        h, c, q = V3(joy[1]), V3(calm[1]), Geo()

        def card(e, y):                                            # shoulder to hand, always as wide; turned with the arm, so its front stays its front
            a = V3((m * .29, 0, 1.03))
            d = V3((e.x - a.x, 0, e.z - a.z)).normalized()
            l = V3((-d.z, 0, d.x)) * m
            return [a + l * .10 + V3((0, y, 0)), a - l * .10 + V3((0, y, 0)), e - l * .065, e + l * .065]
        pts, to = card(h, .015), card(c, -.03)
        q.poly([q.v(p, (m * .4, -1, .1)) for p in pts])
        parts.append((q, lambda p, n, h=h: (('coat' if winter else 'skin') if (p - h).length < .14 else 'coat', .70 if (p - h).length < .14 else .50), [b_ - a_ for a_, b_ in zip(pts, to)]))
    q = Geo()                                                      # the same eyes and the same open smile as the near one
    for m in (-1, 1):
        q.quad(*[q.v((m * .076 + x, -.085, z), (0, -1, 0)) for x, z in ((-.023, 1.333), (.023, 1.333), (.023, 1.392), (-.023, 1.392))])
    q.quad(*[q.v((x, -.085, z), (0, -1, 0)) for x, z in ((-.036, 1.252), (.036, 1.252), (.068, 1.308), (-.068, 1.308))])
    parts.append((q, lambda p, n: ('dark', .5) if p.z > 1.32 else ('mouth', .55), None))
    if pose == 'scarf':
        q = Geo()
        q.quad(*[q.v((x, -.17, z), (x * .5, -1, 0)) for x, z in ((-.60, 1.71), (.60, 1.71), (.60, 1.89), (-.60, 1.89))])
        parts.append((q, lambda p, n: ('accent', .66), [V3((0, -.19, -.84))] * 4))
    for q, f, way in parts:
        b.put(q, f, None, way)
        if f is parts[-1 if pose != 'scarf' else -2][1]:
            continue                                               # (no eyes at the back)
        r = Geo()                                                  # its back: the same card turned round
        r.V, r.N = [V3((p.x, .02 - p.y * .4, p.z)) for p in q.V], [V3((n.x, -n.y, n.z)) for n in q.N]
        r.M = [None] * len(r.V)
        r.F, r.mat = [(a, d, c) for a, c, d in q.F], list(q.mat)
        back = (lambda p, n: ('hair' if top in ('bob', 'short', 'shades', 'bun', 'band') else 'accent', .5)) if q is parts[2][0] else f
        b.put(r, back, lambda c, n: False, way)
    return b


KINDS = [                                                          # name, winter, pose, head
    ('w-up', 1, 'up', 'bobble'), ('w-wave', 1, 'wave', 'bobble-hair'), ('w-clap', 1, 'clap', 'beanie'), ('w-scarf', 1, 'scarf', 'bobble'), ('w-cup', 1, 'cup', 'band'), ('w-fists', 1, 'fists', 'beanie'),
    ('s-up', 0, 'up', 'cap'), ('s-wave', 0, 'wave', 'bob'), ('s-clap', 0, 'clap', 'short'), ('s-scarf', 0, 'scarf', 'shades'), ('s-cup', 0, 'cup', 'sunhat'), ('s-fists', 0, 'fists', 'bun')]


def pack(b):
    """-> (V, calm, N, zone, light, faces, number of front faces), every corner once"""
    key, L, F = {}, [], []
    for g in (b.front, b.back):
        for t in g.F:
            f = []
            for i in t:
                z, h, c = g.M[i]
                k = (*(round(v * 1000) for v in g.V[i]), *(round(v * 1000) for v in c), *(round(v * 127) for v in g.N[i]), z, round(h * 255))
                if k not in key:
                    key[k] = len(L)
                    L.append(k)
                f.append(key[k])
            if len(set(f)) == 3:
                F.append(f)
        if g is b.front:
            nf = len(F)
    assert len(L) < 256, len(L)
    return L, F, nf


def model(name, L, F, calm=False):
    """for the asset check and for looking at it"""
    me = bpy.data.meshes.new(name)
    s = 1 if calm else 0
    me.from_pydata([tuple((k[i] + s * k[3 + i]) / 1000 for i in range(3)) for k in L], [], F)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.get('M_Toy') or bpy.data.materials.new('M_Toy')
    me.materials.append(m)
    return o


blob, head_ = bytearray(), []
for name, winter, pose, top in KINDS:
    row = dict(name=name, winter=winter, pose=pose)
    for lod, make in (('near', near), ('mid', mid)):
        L, F, nf = pack(make(winter, pose, top))
        o = len(blob)
        for k in L:
            x, y, z, cx, cy, cz, nx, ny, nz, zo, h = k
            blob += struct.pack('<6h3b2B', x, z, -y, cx, cz, -cy, nx, nz, -ny, zo, h) + b'\0'           # Blender (x, y, z) = game (x, z, -y)
        for f in F:
            blob += bytes(f)
        while len(blob) % 2:
            blob += b'\0'
        row[lod] = [o, len(L), len(F), nf]
        model(f'{name}_{lod}', L, F), model(f'{name}_{lod}_calm', L, F, True)
    head_.append(row)
print('PEOPLE', [(r['name'], r['near'][3], r['near'][2], r['mid'][3]) for r in head_], len(blob), 'bytes')
js = os.path.join(HERE, '../../sports/toy/crowd/crowddata.js')
with open(js, 'w', encoding='utf8', newline='\n') as f:
    f.write('// The twelve people of the crowd, made by blender/crowd/crowd_kit.py (do not edit by hand). For each: near and mid = [first byte, corners, triangles, triangles seen from the front].\n'
            '// A corner is 18 bytes: place (3 x 16 bit, mm), way to the calm pose (3 x 16 bit, mm), direction (3 x 8 bit), zone, light, 0. Then the triangles, 3 bytes each.\n')
    f.write('export const ZONES = ' + json.dumps(ZONES) + ';\nexport const PEOPLE = ' + json.dumps(head_) + ';\nexport const BYTES = "' + base64.b64encode(bytes(blob)).decode() + '";\n')
bpy.ops.export_scene.gltf(filepath=OUT + '/crowd-people.glb', export_format='GLB', export_apply=False)
