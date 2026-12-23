"""The big air and the finish for the game (Blender H, HALFPIPE EXTREME): gate, scaffold of the in-run, dress of the big kicker, crowd's bridge, front of the
landing, finish gate, screens, podium, level stands for the pit and the finish.
  blender -b --factory-startup -P kit_big.py -- <out folder>      -> arena-big-full.glb + arena-big.json (kit_pack.cjs makes the small one)
Single pieces are built where they stand: at(s, d, height in the world) -> the piece's own frame (origin = the line at its station, he rides towards -Y)."""
import json
import math
import random
import sys

sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
from kit_lib import *

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
SRC = open(HERE + '/kit.py', encoding='utf8').read()              # the same builders as the first kit: add(), the stand, the people far away, put()
cut = lambda a, b: SRC[SRC.index(a):SRC.index(b)]
exec(cut('OBJ, INFO = [], {}', '# ================================================================ the pipe'), globals())
exec(cut('SL, ROWN, DX', "for sd, c in ((1, 'R'), (-1, 'L')):\n    add(solid('stand_'"), globals())
Z = CO.C['pipe']['s1']                                             # the end of the pipe: every place after it is counted from here
FLOOR = CO.ground((Z + 80), 30)                                        # the pit under the jump
PLACE = {}


def put(k, s, d, up=0.0, turn=0.0, base='line', **kw):
    PLACE.setdefault(k, []).append(dict(s=round(s, 3), d=round(d, 3), up=round(up, 3), turn=round(turn, 4), base=base, **kw))


def frame_at(s0):
    """-> at(s, d, h): a place of the course (h = height in the world) in the frame of a piece that stands at s0"""
    p0, h0, y0 = CO.pos(s0, 0), CO.heading(s0), CO.y(s0)
    sn, cs = math.sin(h0), math.cos(h0)

    def at(s, d, h):
        p = CO.pos(s, d)
        x, z = p[0] - p0[0], p[-1] - p0[-1]
        return V3((x * cs - z * sn, -(x * sn + z * cs), h - y0))   # (Blender: -X = his right, -Y = ahead)
    return at


def point(name, key, p, up, scale):
    INFO[name]['points'][key] = dict(at=gl(p), up=gl(V3(up).normalized()), scale=scale)


def bowl(c, r=.5, n=6):
    """a fire bowl; the flame starts at its rim"""
    g = lathe([(.10, 0), (r, r * .62)], n)                         # (outside and inside apart, or the rim's normals fight)
    g.add(lathe([(r, r * .62), (r * .82, r * .62), (0, r * .30)], n))
    return g.move(c).look('iron2', ao=0, fn=lambda p, k, _, q: ('iron2', clamp(.35 + .4 * k.z), 0))


def two(g, P, n, ramp, h):
    """a flat strip seen from both sides"""
    strip4(g, P, n, ramp, h, ao=0)
    strip4(g, [P[0], P[3], P[2], P[1]], tuple(-x for x in n), ramp, h, ao=0)


def rodn(a, b, r, n=3, ramp='steel', **kw):
    return rod(a, b, r, n, ramp, ao=0, **kw)


# ================================================================ the gate over the start of the in-run: two lattice towers with fire, a girder with lamps
GS = (Z + 19)


def gate(l):
    g, lamps = Geo(), Geo()
    at, y = frame_at(GS), CO.y(GS)
    top, fire = 13.0, []
    for sd in (-1, 1):
        B = [at(GS + a, sd * d, y - 2.2) for a, d in ((-1.1, 5.7), (-1.1, 8.3), (1.1, 8.3), (1.1, 5.7))]
        E = [at(GS + a, sd * d, y + top) for a, d in ((-.7, 5.5), (-.7, 7.1), (.7, 7.1), (.7, 5.5))]
        P = lambda i, t: B[i % 4].lerp(E[i % 4], t)
        for i in range(4):
            g.add(rodn(P(i, 0), P(i, 1), .16 if l == 0 else .20, 4 if l == 0 else 3, 'iron2'))
        n = 5 if l == 0 else 3
        for i in range(4) if l == 0 else (0, 3):
            for k in range(n):
                a, b = .12 + .88 * k / n, .12 + .88 * (k + 1) / n
                g.add(rodn(P(i + k % 2, a), P(i + 1 - k % 2, b), .075 if l == 0 else .10, 3, 'steel'))
                if l == 0 and i in (0, 3):
                    g.add(rodn(P(i, b), P(i + 1, b), .085, 3, 'iron2'))
        c = (E[0] + E[2]) / 2
        if l == 0:
            pl = Geo()                                             # the platform the bowl stands on
            pl.poly([pl.v(p + (p - c) * .25, (0, 0, 1)) for p in (E if sd < 0 else E[::-1])])
            g.add(pl.look('iron2', h=.6, ao=0))
        g.add(bowl(c + V3((0, 0, -.03)), 1.15, 8 if l == 0 else 5))
        fire.append(c + V3((0, 0, .75)))
    for h, z in ((9.4, 0), (10.6, 1)):                             # the girder
        for a in ((-.55, .55) if l == 0 else (0,)):
            g.add(rodn(at(GS + a, -6.2, y + h), at(GS + a, 6.2, y + h), .11 if l == 0 else .16, 3, 'iron2'))
    n = 10 if l == 0 else 6
    for a in ((-.55, .55) if l == 0 else (0,)):
        for k in range(n):
            q = (9.4, 10.6) if k % 2 else (10.6, 9.4)
            g.add(rodn(at(GS + a, -6.2 + 12.4 * k / n, y + q[0]), at(GS + a, -6.2 + 12.4 * (k + 1) / n, y + q[1]), .06 if l == 0 else .09, 3, 'steel'))
    for d in (-4.6, -2.76, -.92, .92, 2.76, 4.6):                   # six lamps look up the hill, at him
        c = at(GS - .72, d, y + 9.35)
        w = V3((0, 1, -.45)).normalized()                          # (Blender +Y = up the hill)
        Rm = X.frame(w, (0, 0, 1))
        m = 6 if l == 0 else 4
        lamps.poly([lamps.v(Rm @ V3((.45 * math.cos(math.tau * i / m), .45 * math.sin(math.tau * i / m), .01)) + c, w) for i in range(m)])
        if l == 0:
            g.add(X.aim(lathe([(.18, -.30), (.42, 0)], 6).look('iron2', h=.35, ao=0), c, Rm))
    return g, glow(lamps, '#FFFFFF'), fire


for l in range(2):
    g, lp, fire = gate(l)
    add(pair('gate' + ('_LOD1' if l else ''), g, lp))
    if not l:
        for i, p in enumerate(fire):
            point('gate', f'Fire_{i + 1}', p, (0, 0, 1), 2.4)
put('gate', GS, 0)

# ================================================================ the scaffold: the in-run on steel pipes, up to 26 m over the pit
SS, W0, UND = (Z + 48), 3.72, .56                                    # its station; the legs' distance from the middle; how far under the ridden snow the steel begins
BENT = [(Z + 23.6), (Z + 26.8), (Z + 30.4), (Z + 35), (Z + 41.5), (Z + 48), (Z + 54.5), (Z + 61), (Z + 67.5), (Z + 74), (Z + 79.7)]


def scaffold(l):
    g, at, fire = Geo(), frame_at(SS), []
    leg = []
    for s in BENT:
        t, f = CO.y(s) - UND - .42, min(CO.ground(s, 4.6), CO.ground(s, -4.6)) - .6
        leg.append((s, t, f))
    P = lambda i, sd, z: at(leg[i][0], sd * (W0 + .055 * (leg[i][1] - z)), z)           # a point on a leg
    lv = lambda i, u: lerp(leg[i][2] + .6, leg[i][1], u)
    N = [max(1, round((t - f) / (4.4 if l == 0 else 8))) for _, t, f in leg]
    for i, (s, t, f) in enumerate(leg):
        for sd in (-1, 1):
            g.add(rodn(P(i, sd, f), P(i, sd, t), .15 if l == 0 else .19, 4 if l == 0 else 3))
        for k in range(N[i]):
            a, b = k / N[i], (k + 1) / N[i]
            g.add(rodn(P(i, -1, lv(i, b)), P(i, 1, lv(i, b)), .09 if l == 0 else .12, 3))
            if l == 0 or i % 2 == 0:
                m = 1 if (k + i) % 2 else -1
                g.add(rodn(P(i, -m, lv(i, a)), P(i, m, lv(i, b)), .065 if l == 0 else .10, 3))
        if i + 1 < len(leg):
            for sd in (-1, 1):
                n = N[i]
                for k in range(n):
                    a, b = k / n, (k + 1) / n
                    if k < n - 1:
                        g.add(rodn(P(i, sd, lv(i, b)), P(i + 1, sd, lv(i + 1, b)), .075 if l == 0 else .11, 3))
                    q = (a, b) if (k + i) % 2 else (b, a)
                    g.add(rodn(P(i, sd, lv(i, q[0])), P(i + 1, sd, lv(i + 1, q[1])), .065 if l == 0 else .10, 3))
    st = [(Z + 20.5), (Z + 23.6), (Z + 26.8), (Z + 30.4)] + [(Z + 35) + 4.45 * i for i in range(11)] if l == 0 else [(Z + 21), (Z + 26), (Z + 30.4), (Z + 40), (Z + 50), (Z + 60), (Z + 70), (Z + 79.6)]
    for s, q in zip(st, st[1:]):                                   # the deck from below: a dark tray, its sides
        y0, y1 = CO.y(s) - .46, CO.y(q) - .46
        for sd in (-1, 1):
            V = [at(s, sd * 4.06, y0 - .55), at(q, sd * 4.06, y1 - .55), at(q, sd * 4.06, y1), at(s, sd * 4.06, y0)]
            strip4(g, V if sd > 0 else V[::-1], (-sd, 0, 0), 'ink', .42, ao=0)
        strip4(g, [at(s, -4.06, y0 - .55), at(q, -4.06, y1 - .55), at(q, 4.06, y1 - .55), at(s, 4.06, y0 - .55)], (0, 0, -1), 'ink', .16, ao=0)
        for sd in (-1, 1):                                         # the rail: a coral band on posts
            if s < (Z + 23):
                continue
            a, b = at(s, sd * 4.32, CO.y(s)), at(q, sd * 4.32, CO.y(q))
            u = V3((0, 0, 1))
            two(g, [a + u * .55, b + u * .55, b + u * .95, a + u * .95], (sd, 0, .1), 'rail', .46)
            if l == 0:
                g.add(rodn(a - u * .75, a + u * 1.12, .045, 3, 'iron2'))
                g.add(rodn(a + u * 1.12, b + u * 1.12, .05, 3, 'iron2', h=.8))
    if l == 0:
        for s in ((Z + 30.4), (Z + 43.9), (Z + 57.3)):                         # fire all the way down
            for sd in (-1, 1):
                c = at(s, sd * 5.15, CO.y(s) + 1.0)
                g.add(rodn(at(s, sd * 4.06, CO.y(s) - .9), c + V3((0, 0, .05)), .07, 3, 'iron2'))
                g.add(bowl(c, .52))
                fire.append(c + V3((0, 0, .34)))
    return g, fire


for l in range(2):
    g, fire = scaffold(l)
    add(solid('scaffold' + ('_LOD1' if l else ''), g))
    if not l:
        for i, p in enumerate(fire):
            point('scaffold', f'Fire_{i + 1}', p, (0, 0, 1), 1.3)
put('scaffold', SS, 0)

# ================================================================ the big kicker: the world draws its snow (|d| 3.28); this is the steel round it, the coral edge and the two big fires
KS = (Z + 72)


def kicker():
    g, at, fire = Geo(), frame_at(KS), []
    prof = lambda s: 5.4 * max(0, (s - (Z + 64)) / 16) ** 1.5
    st = [(Z + 64.4), (Z + 68), (Z + 71.4), (Z + 74.6), (Z + 77.4), (Z + 80)]
    line = CO.y
    for sd in (-1, 1):
        Ps = [at(s, sd * 3.56, line(min(s, (Z + 79.99))) + prof(s)) for s in st]
        for a, b in zip(Ps, Ps[1:]):                               # the edge of light coral along the ramp, 25 cm beside the snow
            q = Geo()
            u, r = V3((0, 0, 1)), V3((-sd, 0, 0))
            rows = [[q.v(p + r * x + u * z, r * nx + u * nz) for x, z, nx, nz in ((-.14, -.30, -1, 0), (-.14, .02, -.7, .7), (.12, .02, .7, .7), (.12, -.30, 1, 0))] for p in (a, b)]
            q.strip(rows[0], rows[1], closed=False)
            q.F = [i if (q.V[i[1]] - q.V[i[0]]).cross(q.V[i[2]] - q.V[i[0]]).dot(q.N[i[0]] + q.N[i[1]] + q.N[i[2]]) > 0 else tuple(i[::-1]) for i in q.F]
            g.add(q.look('rail', ao=0, fn=lambda p, m, _, k: ('rail', .42 + .4 * max(0, m.z), 0)))
        for i, s in enumerate(st[1:], 1):                          # the frame: posts and a zigzag from the deck to the edge
            lo = at(s, sd * 3.72, line(min(s, (Z + 79.99))) - .5)
            g.add(rodn(lo, Ps[i] - V3((0, 0, .25)), .10, 4, 'iron2'))
            if i > 1:
                lo0 = at(st[i - 1], sd * 3.72, line(st[i - 1]) - .5)
                g.add(rodn(lo0, Ps[i] - V3((0, 0, .35)), .065, 3))
                if i > 2:
                    g.add(rodn(Ps[i - 1] - V3((0, 0, .35)), lo, .065, 3))
        c = at((Z + 79.2), sd * 5.5, line((Z + 79)) + 4.6)                 # the two big fires beside the lip, on lattice arms
        for z in (-.4, 2.6):
            g.add(rodn(at((Z + 79.2), sd * 3.75, line((Z + 79)) + z), c, .09, 4, 'iron2'))
        g.add(rodn(at((Z + 79.2), sd * 3.75, line((Z + 79)) + 1.1), (at((Z + 79.2), sd * 3.75, line((Z + 79)) - .4) + c) / 2, .06, 3))
        g.add(bowl(c, .85, 8))
        fire.append(c + V3((0, 0, .55)))
    y = line((Z + 79.9))
    n = 6                                                          # under the lip: a lattice before the snow's front
    for z in (.3, 2.4, 4.7):
        g.add(rodn(at((Z + 80.22), -3.5, y + z), at((Z + 80.22), 3.5, y + z), .10, 4, 'iron2'))
    for z0, z1 in ((.3, 2.4), (2.4, 4.7)):
        for k in range(n):
            q = (z0, z1) if k % 2 else (z1, z0)
            g.add(rodn(at((Z + 80.22), -3.5 + 7 * k / n, y + q[0]), at((Z + 80.22), -3.5 + 7 * (k + 1) / n, y + q[1]), .06, 3))
    return g, fire


g, fire = kicker()
add(solid('big-kicker', g))
for i, p in enumerate(fire):
    point('big-kicker', ('Fire_R', 'Fire_L')[i], p, (0, 0, 1), 2.6)
put('big-kicker', KS, 0)

# ================================================================ the crowd's bridge across the gap
BR = CO.C['moments']['big']['bridge']
BSP = [(-1.32, 0.0, math.pi), (-.42, .38, math.pi), (1.32, 0.0, 0.0)]   # rows on it: metres ahead, up, the way they look (pi = up the hill, at him)


def bridge(l):
    g, lamps, at, y = Geo(), Geo(), frame_at(BR['s']), CO.y(BR['s'])
    s, z, W = BR['s'], y + BR['up'] - 3.55, 20.5                   # z = where they stand
    f = 1.75
    for e in (-1, 1):                                              # its sides: deep blue boards with a coral edge, a rail
        V = [at(s + e * f, -W, z - .75), at(s + e * f, W, z - .75), at(s + e * f, W, z + .02), at(s + e * f, -W, z + .02)]
        strip4(g, V if e < 0 else V[::-1], (0, -e, 0), 'ink', .42, ao=0)
        U = [at(s + e * (f + .02), -W, z - .02), at(s + e * (f + .02), W, z - .02), at(s + e * (f + .02), W, z + .34), at(s + e * (f + .02), -W, z + .34)]
        two(g, U, (0, -e, .1), 'rail', .5)
        if l == 0:
            g.add(rodn(at(s + e * f, -W, z + 1.08), at(s + e * f, W, z + 1.08), .045, 3, 'steel', h=.8))
            for i in range(11):
                d = -W + 2 * W * i / 10
                g.add(rodn(at(s + e * f, d, z), at(s + e * f, d, z + 1.08), .035, 3))
        for i in range(20 if l == 0 else 10):                      # a string of warm lamps under the edge
            d, n = -W + 1 + 2 * (W - 1) * i / (19 if l == 0 else 9), V3((0, -e, 0))
            c = at(s + e * (f + .05), d, z - .32)
            q = [lamps.v(c + V3((x, 0, h)), n) for x, h in ((0, -.13), (.13, 0), (0, .13), (-.13, 0))]
            lamps.poly(q if e < 0 else q[::-1])
    strip4(g, [at(s - f, -W, z), at(s - f, W, z), at(s + f, W, z), at(s + f, -W, z)], (0, 0, 1), 'step', .5, ao=0)
    for e in (-1, 1):                                              # its ends
        U = [at(s - f, e * W, z - .75), at(s + f, e * W, z - .75), at(s + f, e * W, z + 1.0), at(s - f, e * W, z + 1.0)]
        two(g, U, (-e, 0, 0), 'ink', .36)
    strip4(g, [at(s + f, -W, z - .75), at(s + f, W, z - .75), at(s - f, W, z - .75), at(s - f, -W, z - .75)], (0, 0, -1), 'ink', .14, ao=0)
    if l == 0:                                                     # the step for the second row
        strip4(g, [at(s - .75, -W, z + .38), at(s - .75, W, z + .38), at(s - .05, W, z + .38), at(s - .05, -W, z + .38)], (0, 0, 1), 'step', .6, ao=0)
        strip4(g, [at(s - .75, -W, z), at(s - .75, W, z), at(s - .75, W, z + .38), at(s - .75, -W, z + .38)], (0, 1, 0), 'step', .3, ao=0)
    for d in (-19, -9.5, 9.5, 19):                                 # lattice legs down to the pit
        A = lambda i, h: at(s + (-1.2, 1.2)[i % 2], d, h)
        for i in (0, 1):
            g.add(rodn(A(i, FLOOR - .6), A(i, z - .7), .15 if l == 0 else .2, 4 if l == 0 else 3, 'iron2'))
        for k in range(4 if l == 0 else 2):
            n = 4 if l == 0 else 2
            g.add(rodn(A(k, lerp(FLOOR, z - .8, k / n)), A(k + 1, lerp(FLOOR, z - .8, (k + 1) / n)), .075, 3))
    if l:                                                          # far away the people are painted
        for r, (a, u, w) in enumerate(BSP + [(1.24, 0.0, math.pi), (-.34, .38, 0.0)]):       # (cards have no back: the rows seen from behind get a second one)
            for i in range(28):
                q = Geo()
                far_fan(q, 1, 0, 0, 0, 900 + 40 * r + i, 2)
                y0 = math.radians(38)                              # (far_fan looks 38 degrees off: turned back to straight ahead)
                p = at(s + a, -W + 1.2 + (2 * W - 2.4) * (i + .5 * (r % 2)) / 28, z + u)
                q.move((0, 0, 0), (0, 0, 0))
                c, e = V3((-math.cos(y0), -math.sin(y0), 0)), V3((0, 1 if w else -1, 0))
                an = math.atan2(e.y, e.x) - math.atan2(c.y, c.x)
                R = Matrix.Rotation(an, 3, 'Z')
                q.V, q.N = [R @ v + p for v in q.V], [R @ n for n in q.N]
                g.TT = {**getattr(g, 'TT', {}), **{i + len(g.V): t for i, t in q.TT.items()}}
                g.add(q)
    return g, glow(lamps, '#FFC46A'), at, z, W


from mathutils import Matrix

for l in range(2):
    g, lp, at, z, W = bridge(l)
    add(pair('crowd-bridge' + ('_LOD1' if l else ''), g, lp))
    if not l:
        r = random.Random(5)
        ppl = []
        for k, (a, u, w) in enumerate(BSP):
            for i in range(30):
                p = at(BR['s'] + a + r.uniform(-.08, .08), -W + 1.0 + (2 * W - 2) * (i + .5 * (k % 2) + r.uniform(-.2, .2)) / 30, z + u)
                ppl.append([*[round(v, 2) for v in gl(p)], round(w, 2)])
        INFO['crowd-bridge']['people'] = ppl                       # [x, y, z in the piece's own frame, the way they look: 0 = ahead, pi = back up the hill]
put('crowd-bridge', BR['s'], 0)

# ================================================================ the front of the landing: its edge at s (Z + 112), 11 m over the pit
LS = (Z + 112)


def landing():
    g, at, y = Geo(), frame_at(LS), CO.y((Z + 112.2))
    lo = FLOOR - .5
    q = Geo()                                                      # the edge
    rows = [[q.v(at(LS - .12 + a, d, y + h), (0, ny, nz)) for a, h, ny, nz in ((-.10, -.95, 1, 0), (-.10, -.02, .8, .5), (.16, .07, 0, 1), (.62, .035, 0, 1))] for d in (-4.0, 4.0)]
    q.strip(rows[0], rows[1], closed=False)
    q.F = [i if (q.V[i[1]] - q.V[i[0]]).cross(q.V[i[2]] - q.V[i[0]]).dot(q.N[i[0]] + q.N[i[1]] + q.N[i[2]]) > 0 else tuple(i[::-1]) for i in q.F]
    g.add(q.look('rail', ao=0, fn=lambda p, m, _, k: ('rail', .45 + .35 * max(0, m.z), 0)))
    X4 = (-4.0, -1.35, 1.35, 4.0)
    for d in X4:
        g.add(rodn(at(LS - .55, d, lo), at(LS - .30, d, y - .5), .15, 4, 'iron2'))
    ZH = [FLOOR + .3, FLOOR + 3.9, FLOOR + 7.4, y - .8]
    for i, h in enumerate(ZH):
        o = .24 if i == 3 else 0
        g.add(rodn(at(LS - .5 + o, -4.0, h), at(LS - .5 + o, 4.0, h), .10, 4, 'iron2'))
        if i:
            for k in range(3):
                for m in (0, 1):
                    g.add(rodn(at(LS - .5 - .07 * m, X4[k + m], ZH[i - 1]), at(LS - .5 - .07 * m, X4[k + 1 - m], h), .06, 3))
    for sd in (-1, 1):                                             # its sides run back into the hill
        st = [LS - .5, (Z + 115), (Z + 118), (Z + 121)]
        T_ = lambda s: CO.y(max(s, (Z + 112.2))) - .7
        G_ = lambda s: CO.ground(max(s, (Z + 112.2)), sd * 4.8) - .4
        for a, b in zip(st, st[1:]):
            g.add(rodn(at(b, sd * 4.45, G_(b)), at(b, sd * 4.35, T_(b)), .13, 4, 'iron2'))
            g.add(rodn(at(a, sd * 4.35, T_(a)), at(b, sd * 4.35, T_(b)), .10, 3, 'iron2'))
            for m in (0, 1):
                n = 2 if T_(b) - G_(b) > 5 else 1
                for k in range(n):
                    u = (k + (0, 1)[m]) / n, (k + (1, 0)[m]) / n
                    g.add(rodn(at(a, sd * (4.40 + .08 * m), lerp(G_(a), T_(a), u[0])), at(b, sd * (4.40 + .08 * m), lerp(G_(b), T_(b), u[1])), .06, 3))
    return g


add(solid('landing', landing()))
put('landing', LS, 0)

# ================================================================ the finish: a gate of steel, an empty plate for the word, searchlights, fire
FS = CO.C['finish']['s']


def finish(l):
    g, lamps, at, y = Geo(), Geo(), frame_at(FS), CO.y(FS)
    x0, x1, top = 8.1, 9.5, 11.6
    pts = {}
    for sd in (-1, 1):
        C = [(-.7, x0), (-.7, x1), (.7, x1), (.7, x0)]
        P = lambda i, h: at(FS + C[i % 4][0], sd * C[i % 4][1], y + h)
        for i in range(4):
            g.add(rodn(P(i, -.8), P(i, top), .12 if l == 0 else .16, 4 if l == 0 else 3, 'iron2'))
        n = 7 if l == 0 else 4
        for i in range(4) if l == 0 else (0, 3):
            for k in range(n):
                g.add(rodn(P(i + k % 2, top * k / n), P(i + 1 - k % 2, top * (k + 1) / n), .06 if l == 0 else .09, 3))
        c = at(FS, sd * (x0 + x1) / 2, y + top)
        cap = Geo()
        cap.poly([cap.v(p + (p - c) * .2 + V3((0, 0, .05)), (0, 0, 1)) for p in ([P(i, top) for i in range(4)] if sd < 0 else [P(3 - i, top) for i in range(4)])])
        g.add(cap.look('iron2', h=.6, ao=0))
        g.add(bowl(c + V3((0, 0, .02)), .95, 8 if l == 0 else 5))
        pts['Fire_' + 'LR'[sd > 0]] = (c + V3((0, 0, .66)), (0, 0, 1), 2.2)
        pts['Search_' + 'LR'[sd > 0]] = (at(FS + 1.6, sd * 10.6, y + .8), (0, 0, 1), 1.0)
        for i in (0, 1):
            pts[f'Rocket_{"LR"[sd > 0]}{i + 1}'] = (at(FS + 20 + 26 * i, sd * 25, CO.y(FS + 20)), (0, 0, 1), 1.0)
        if l == 0:                                                 # the searchlight's drum
            d = at(FS + 1.6, sd * 10.6, y - .1)
            g.add(lathe([(.62, 0), (.62, .18), (.36, .24), (.46, .80), (.40, .80), (.36, .60), (0, .56)], 8).move(d).look('iron2', ao=0, fn=lambda p, k, _, q: ('iron2', clamp(.40 + .35 * k.z), 0)))
    for h in (8.3, 10.9):                                          # the girder behind the plate
        for a in ((-.7, .7) if l == 0 else (.7,)):
            g.add(rodn(at(FS + a, -x0, y + h), at(FS + a, x0, y + h), .11 if l == 0 else .15, 3, 'iron2'))
    n = 12 if l == 0 else 6
    for k in range(n):
        q = (8.3, 10.9) if k % 2 else (10.9, 8.3)
        g.add(rodn(at(FS + .7, -x0 + 2 * x0 * k / n, y + q[0]), at(FS + .7, -x0 + 2 * x0 * (k + 1) / n, y + q[1]), .06 if l == 0 else .09, 3))
    pw, p0, p1 = 7.3, 8.5, 10.7                                     # the plate, on both sides of the gate
    for e in (-1, 1):
        s = FS + e * .86
        g.add(rodn(at(s - e * .05, -x0, y + p0 - .5), at(s - e * .05, x0, y + p0 - .5), .06, 3, 'iron2'))      # the rail the lamps sit on
        V = [at(s, -pw, y + p0), at(s, pw, y + p0), at(s, pw, y + p1), at(s, -pw, y + p1)]
        strip4(g, V if e < 0 else V[::-1], (0, -e, 0), 'ink', lambda p, m, _, q, z0=V[0].z: ('ink', clamp(.22 + .16 * (p.z - z0)), 0), ao=0)
        for z0, z1 in ((p0 - .22, p0), (p1, p1 + .22)):
            U = [at(s, -pw - .2, y + z0), at(s, pw + .2, y + z0), at(s, pw + .2, y + z1), at(s, -pw - .2, y + z1)]
            strip4(g, U if e < 0 else U[::-1], (0, -e, .1), 'rail', .52, ao=0)
        for m in (-1, 1):
            U = [at(s, m * pw - (.2 if m < 0 else 0), y + p0), at(s, m * pw + (.2 if m > 0 else 0), y + p0), at(s, m * pw + (.2 if m > 0 else 0), y + p1), at(s, m * pw - (.2 if m < 0 else 0), y + p1)]
            strip4(g, U if e < 0 else U[::-1], (0, -e, .1), 'rail', .52, ao=0)
        pts['Sign_' + ('front' if e < 0 else 'back')] = (at(s - .03 if e < 0 else s + .03, 0, y + (p0 + p1) / 2), (0, -e, 0), [2 * pw, p1 - p0])
        for i in range(12 if l == 0 else 8):                       # lamps under the plate
            d = -pw + .5 + (2 * pw - 1) * i / (11 if l == 0 else 7)
            q = [lamps.v(at(s, d + a, y + p0 - .50 + h), (0, -e, 0)) for a, h in ((-.17, 0), (0, -.17), (.17, 0), (0, .17))]
            lamps.poly(q if e < 0 else q[::-1])
    for z0, n in ((p0 - .20, -1), (p1 + .20, 1)):                  # shut between the two plates, below and above
        U = [at(FS - .84, -pw - .2, y + z0), at(FS - .84, pw + .2, y + z0), at(FS + .84, pw + .2, y + z0), at(FS + .84, -pw - .2, y + z0)]
        strip4(g, U if n > 0 else U[::-1], (0, 0, n), 'ink', .2, ao=0)
    return g, glow(lamps, '#FFF3D6'), pts


for l in range(2):
    g, lp, pts = finish(l)
    add(pair('finish' + ('_LOD1' if l else ''), g, lp))
    if not l:
        for k, (p, u, s) in pts.items():
            point('finish', k, p, u, s)
put('finish', FS, 0)

# a big screen: its picture is light without words; the code may lay a live picture on Screen_1
g, lp = Geo(), Geo()
SW, SH, SZ = 4.6, 2.6, 13.4                                        # half its width, half its height, its middle over the snow
for x in (-3.2, 3.2):
    for a in (.45, 1.35):
        g.add(rodn((x, -a, -.8), (x, -a, SZ + 1.6), .13, 4, 'iron2'))
    for k in range(5):
        g.add(rodn((x, -(.45, 1.35)[k % 2], 1 + 2.7 * k), (x, -(1.35, .45)[k % 2], 3.7 + 2.7 * k), .06, 3))
for k in range(4):
    g.add(rodn((-3.2, -.45, 1 + 2.4 * k), (3.2, -.45, 3.4 + 2.4 * k) if k % 2 else (3.2, -.45, 1 + 2.4 * k), .07, 3))
b = rbox(2 * SW + .5, .40, 2 * SH + .5, .10, skip='').move((0, -.02, SZ - SH - .25))
g.add(b.look('ink', h=.3, ao=0))
C3_ = [L('#2A3BE0'), L('#7A2FF0'), L('#FF4FA0'), L('#FF9A3C')]
for i in range(12):                                                # slanting beams of colour from blue to coral
    x = lambda t, z: clamp(-SW + 2 * SW * t + .55 * z, -SW, SW)
    a, c = i / 12, (i + 1) / 12
    P = [(x(a, -1), -1), (x(c, -1), -1), (x(c, 1), 1), (x(a, 1), 1)]
    if i == 0:
        P[3] = (-SW, 1)
    if i == 11:
        P[1] = (SW, -1)
    lp.poly([lp.v((px, .245, SZ + SH * pz), (0, 1, 0)) for px, pz in P][::-1])
glow(lp, lambda p, n: (lambda u: C3_[int(u)] + (C3_[min(3, int(u) + 1)] - C3_[int(u)]) * (u - int(u)))(clamp((p.x + SW) / (2 * SW), 0, .999) * 3) * (.55 + .35 * abs(math.sin(p.x * 2.1 + p.z * .8))))
add(pair('screen', g, lp))
point('screen', 'Screen_1', (0, .27, SZ), (0, 1, 0), [2 * SW, 2 * SH])
yF = CO.y((Z + 200))
for sd in (-1, 1):
    put('screen', (Z + 229.5), sd * 9.5, yF - CO.y((Z + 229.5)), -sd * .16)

# ================================================================ the podium: three blocks of pressed snow in steel, a light in the medal's colour (front = +z in the game, steps as STUMPS in podium-hp3.js)
STUMPS = [(0, 1.30, .98, '#FFC928'), (-1.95, .92, .88, '#DFE9FF'), (1.95, .62, .88, '#FF9A4A')]
g, lp = Geo(), Geo()
for x, h, r, c in STUMPS:
    w, dp = r * 2.02, r * 1.86
    g.add(rbox(w, dp, h, .10, seg=2, skip='b').move((x, 0, 0)).look('pack', ao=.25, fn=lambda p, n, _, q, h=h: ('pack', clamp(.42 + .45 * n.z + .12 * p.z / h), 0)))
    for z in (.10, h - .22):                                       # two steel bands
        b = Geo()
        k = [(w / 2 + .025, dp / 2 - .08), (w / 2 - .08, dp / 2 + .025), (-w / 2 + .08, dp / 2 + .025), (-w / 2 - .025, dp / 2 - .08), (-w / 2 - .025, -dp / 2 + .08), (-w / 2 + .08, -dp / 2 - .025), (w / 2 - .08, -dp / 2 - .025), (w / 2 + .025, -dp / 2 + .08)]
        rows = [[b.v((x + a, d, zz), V3((a, d, 0)).normalized()) for a, d in k] for zz in (z, z + .09)]
        b.strip(rows[0], rows[1])
        g.add(b.look('iron2', ao=0, fn=lambda p, n, _, q: ('iron2', clamp(.55 - .3 * n.y), 0)))
    for dz, hh, m in ((h * .5 - .02, min(.17, h * .16), .33),):    # the light: a wide bar on the front
        lp2 = Geo()
        lp2.poly([lp2.v((x + a, -dp / 2 - .012, dz + b_), (0, -1, 0)) for a, b_ in ((-w * m, -hh), (w * m, -hh), (w * m + .10, 0), (w * m, hh), (-w * m, hh), (-w * m - .10, 0))])
        glow(lp2, c)
        lp.add(lp2) if False else None
        n0 = len(lp.V)
        lp.V += lp2.V; lp.N += lp2.N; lp.F += [tuple(i + n0 for i in f) for f in lp2.F]; lp.mat += lp2.mat
        lp.paint_glow = getattr(lp, 'paint_glow', []) + lp2.paint_glow
A = 4.7                                                            # an arch of light behind them
N_ = 14
arc = lambda i, r: V3((-math.cos(math.pi * i / N_) * r * 1.0, 1.75, math.sin(math.pi * i / N_) * r * .98 - .1))
for i in range(N_):
    g.add(rodn(arc(i, A), arc(i + 1, A), .09, 4, 'iron2'))
    g.add(rodn(arc(i, A + .55) + V3((0, .25, 0)), arc(i + 1, A + .55) + V3((0, .25, 0)), .07, 3, 'iron2'))
    g.add(rodn(arc(i + i % 2, A + (.0, .55)[0]), arc(i + 1 - i % 2, A + .55) + V3((0, .25, 0)), .045, 3))
    lp2 = Geo()
    lp2.poly([lp2.v(p + V3((0, -.12, 0)), (0, -1, 0)) for p in (arc(i, A - .16), arc(i, A + .04), arc(i + 1, A + .04), arc(i + 1, A - .16))])
    n = (lp2.V[1] - lp2.V[0]).cross(lp2.V[2] - lp2.V[0])
    lp2.F = [f if n.y < 0 else f[::-1] for f in lp2.F]
    glow(lp2, '#8FD0FF')
    n0 = len(lp.V)
    lp.V += lp2.V; lp.N += lp2.N; lp.F += [tuple(k + n0 for k in f) for f in lp2.F]; lp.mat += lp2.mat; lp.paint_glow += lp2.paint_glow
lp.M = [None] * len(lp.V)
add(pair('podium', g, lp))

# ================================================================ level stands: two rows of them down in the pit, a stadium round the finish
for sd, c in ((1, 'R'), (-1, 'L')):
    add(solid('level_' + c, course(stand(sd))))
    for way, bk in ((1, ''), (-1, 'back_')):
        for n, name in ((2, f'level_{c}_LOD1' if way > 0 else f'level_back_{c}'), (1, f'level_{c}_LOD2' if way > 0 else f'level_back_{c}_LOD1')):
            far = stand(sd, 1)
            for i, (k, x, a, z) in enumerate(seat_places()):
                far_fan(far, sd, x, a, z, 100 * k + i, n, way)
            add(solid(name, course(far)))
        for part in (0, 1):
            g = Geo()
            for i, (k, x, a, z) in enumerate(seat_places()):
                if (i + k) % 2 == part:
                    far_fan(g, sd, x, a, z, 100 * k + i, 5, way)
            add(solid(f'levelcrowd_{bk}{c}_' + 'ab'[part], course(g)))
g = Geo()                                                          # what a stand on the hillside stands on: a steel front, 16 m down into the snow
for y in (-3.9, 0, 3.9):
    g.add(rodn((-.10, y, -16), (-.10, y, -.6), .12, 4, 'iron2'))
for z in (-4.4, -8.6, -12.8):
    g.add(rodn((-.10, -3.9, z), (-.10, 3.9, z), .08, 3, 'iron2'))
for k in range(4):
    for m in (0, 1):
        g.add(rodn((-.10, -3.9 + 3.9 * m, -.6 - 4.1 * (k + m * (k % 2 == 0) + (1 - m) * (k % 2))), (-.10, 3.9 * m, -.6 - 4.1 * (k + 1 - m * (k % 2 == 0) - (1 - m) * (k % 2))), .06, 3))
add(solid('stilts', g))
MORE = {}                                                          # more places for pieces of the first kit


def more(k, *a, **kw):
    put('+' + k, *a, **kw)


def row(c, S0, n, d, floor):
    """n level stands along the course from S0 on, closed at both ends"""
    sd = 1 if c == 'R' else -1
    up = lambda s: floor - CO.y(s)
    for i in range(n):
        s = S0 + (i + .5) * SL
        put('level_' + c, s, sd * d, up(s))
    more('stand_end_a' if sd > 0 else 'stand_end_b', S0, sd * d, up(S0), 0 if sd > 0 else math.pi)
    more('stand_end_b' if sd > 0 else 'stand_end_a', S0 + n * SL, sd * d, up(S0 + n * SL), 0 if sd > 0 else math.pi)


for c in 'RL':
    row(c, (Z + 44), 8, 30, FLOOR)                                     # the pit
    row(c, (Z + 176), 5, 11.8, yF)                                      # beside the run-out
# the big flight: the lens swings to one side of him (pickSide in hp3act.js: where no rival flies, so it can be either), looks 30 to 60 degrees across, a little down:
# there, on both hillsides, a curved stand climbs the snow and he flies in front of it
AC, AR_, AN_ = (Z + 100), 45.0, [28.5, 38.9, 49.3, 59.7, 70.1, 80.5]
for sd in (1, -1):
    for a in AN_:
        t = math.radians(a)
        s, d = AC + AR_ * math.cos(t), AR_ * math.sin(t)
        G_ = max(CO.ground(s + u * math.cos(t) + v * math.sin(t), sd * (d + u * math.sin(t) - v * math.cos(t))) for u in (0, 3, 6) for v in (-4, 0, 4))
        fl = max(23.5, G_ - .6)
        tn = sd * (math.pi / 2 - t)
        back = 0 if sd > 0 else math.pi                            # (pieces that exist for the right side only)
        put('level_' + 'LR'[sd > 0], s, sd * d, fl - CO.y(s), tn), put('stilts', s, sd * d, fl - CO.y(s), tn + back)
        for v in (-4, 4):                                          # (ahead of the turned stand = v)
            more('stand_end_' + 'ab'[(v > 0) == (sd > 0)], s + v * math.sin(t), sd * (d - v * math.cos(t)), fl - CO.y(s + v * math.sin(t)), tn + back)
        print('ARC', 'LR'[sd > 0], a, round(s, 1), round(sd * d, 1), 'floor', round(fl, 1), 'ground', round(G_, 1))
    a = math.radians(44)
    more('mast', AC + 56 * math.cos(a), sd * 56 * math.sin(a), max(27, CO.ground(AC + 56 * math.cos(a), sd * 56 * math.sin(a)) - 1.2) - CO.y(AC + 56 * math.cos(a)), sd * (math.pi / 2 - a))
for i in range(3):                                                 # and behind the podium, across the way
    put('level_R', (Z + 219.2), (1 - i) * SL, yF - CO.y((Z + 219.2)), math.pi / 2)
more('stand_end_a', (Z + 219.2), 12, yF - CO.y((Z + 219.2)), math.pi / 2), more('stand_end_b', (Z + 219.2), -12, yF - CO.y((Z + 219.2)), math.pi / 2)
for s, d, f in (((Z + 64), 40, FLOOR), ((Z + 92), -40, FLOOR), ((Z + 186), 23, yF), ((Z + 198), -23, yF)):
    more('mast', s, d, f - CO.y(s), math.copysign(math.pi / 2 + math.radians(28), d))
for k in list(PLACE):
    if k[0] == '+':
        MORE[k[1:]] = PLACE.pop(k)
for k, v in PLACE.items():
    INFO[k]['place'] = v
print('PIECES', {k: v['tris'] for k, v in INFO.items()})
DETAIL = {k: dict(zip(('gate', 'scaffold', 'crowd-bridge', 'finish'), v)) for k, v in (('high', (45, 70, 42, 50)), ('low', (30, 45, 34, 36)))}
json.dump(dict(detail=DETAIL, course=CO.C['version'], floor=round(FLOOR, 3), more=MORE, pieces=INFO), open(OUT + '/arena-big.json', 'w'), separators=(',', ':'))
export(OUT + '/arena-big-full.glb', OBJ)
