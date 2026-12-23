"""The arena's repeating pieces for the game (Blender H, HALFPIPE EXTREME): pipe, floodlight mast, stand with crowd, ring of light.
  blender -b --factory-startup -P kit.py -- <out folder>      -> arena-kit-full.glb + arena-kit.json (pack.cjs makes the small one)
All sizes and places come from Coder 4's COURSE.json. Steps of detail: name, name_LOD1, name_LOD2."""
import json
import math
import random
import sys

sys.path.insert(0, __file__.replace('\\', '/').rsplit('/', 1)[0])
from kit_lib import *

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
OBJ, INFO = [], {}


def add(o, **kw):
    OBJ.append(o)
    base, _, l = o.name.partition('_LOD')
    d = INFO.setdefault(base, dict(tris=[], points={}))
    d['tris'].append(len(o.data.polygons))
    if not l:
        V = np.array([v.co[:] for v in o.data.vertices])
        lo, hi = V.min(0), V.max(0)
        d['min'], d['max'] = [round(float(x), 3) for x in (lo[0], lo[2], -hi[1])], [round(float(x), 3) for x in (hi[0], hi[2], -lo[1])]
        d['materials'] = [m.name for m in o.data.materials]
        d.update(kw)
    return o


gl = lambda p: [round(float(x), 3) for x in (p[0], p[2], -p[1])]         # Blender -> the game's x, y, z

# ================================================================ the pipe
SNOW, HOLLOW = L('#E9F1FC'), L('#CBD9F2')
BLUE, BLUED = L('#2E9BFF'), L('#1D66E6')
PX, H, R0 = CO.PX, PI['H'], .11
BAND = .18                                                         # the blue: the last 18 cm of the wall, then over the round


def columns(arc=10):
    """half the pipe outwards from the middle: (d, h, nd, nh, paint 0 snow .. 1 blue, place in the picture of the grooves)"""
    P = [(PI['flat'], 0, 0, 1, 0, V_BOT), (PI['flat'], 0, 0, 1, 0, V_NONE)]      # (twice: here the bottom's part of the picture ends)
    for i in range(1, arc + 1):
        t = math.pi / 2 * i / arc
        r = PI['R'] + (.010 if i < arc else 0)                     # the corners lie 1 cm in the snow, the middles 1 cm over it: he always rides within 1 cm
        P.append((PI['flat'] + r * math.sin(t), PI['R'] - r * math.cos(t), -math.sin(t), math.cos(t), 0, (V_NONE, .50, .36)[i] if i < 3 else V_CUT))      # no lines in the first metre, all of them from the third
    P.append((PX, H - BAND, -1, 0, 0, V_CUT))
    P.append((PX, H - BAND, -1, 0, .7, V_NONE))
    P.append((PX, H, -1, 0, 1, V_NONE))
    P += [(PX + R0 * (1 - math.cos(a)), H + R0 * math.sin(a), -math.cos(a), math.sin(a), 1, V_NONE) for a in (math.pi / 4, math.pi / 2)]
    P.append((PX + .19, H + R0, 0, 1, 1, V_NONE))
    P.append((PX + .19, H + R0, 0, 1, 0, V_NONE))
    P += [(PX + 2.4, H + R0 - .01, 0, 1, 0, V_NONE), (PX + 2.95, H - .22, .35, .94, 0, V_NONE)]
    return P


def tone(d, a, blue):
    """near white; softly darker in broad hollows, so a long wall is never one flat colour"""
    k = .5 + .5 * math.sin(d * .9 + 1.7 * math.sin(a * math.tau / 10)) * math.cos(a * math.tau / 10 + d * .4)
    return SNOW * (1 - .22 * k) + HOLLOW * .22 * k if not blue else BLUED + (BLUE - BLUED) * (blue - .7) / .3


def fade(c, d, a, k):
    """the blue lip grows out of the snow: k 0 .. 1"""
    return tone(d, a, 0) * (1 - k) + tone(d, a, c[4]) * k


def sheet(name, cols, rows, point, col=None, a0=0.0):
    """cols from the middle outwards, rows along the course; point(c, side, a) -> (d, a, h), normal, both in course directions"""
    full = [(c, -1) for c in cols[::-1]] + [(c, 1) for c in cols]
    V, N, C, K, F = [], [], [], [], []
    for a in rows:
        for c, sd in full:
            (d, aa, h), n = point(c, sd, a)
            V.append((-d, -aa, h)), N.append(V3((-n[0], -n[1], n[2])).normalized()), K.append(((a - a0) / BOTTOM, c[5][sd > 0]) if isinstance(c[5], tuple) else ((a - a0) / 2.5, c[5])), C.append(col(c, d, a) if col else tone(d, a, c[4]))
    m = len(full)
    for j in range(len(rows) - 1):
        for i in range(m - 1):
            q = [j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i]
            face(F, V, N, q)
    return mesh(name, V, N, F, C, K, mats=('M_ToySnow',))


def face(F, V, N, q):
    for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
        A = np.cross(np.array(V[t[1]]) - V[t[0]], np.array(V[t[2]]) - V[t[0]])
        if np.linalg.norm(A) > 1e-6:                               # (no face where only the colour changes)
            F.append(t if A @ np.array(N[t[0]] + N[t[1]] + N[t[2]]) > 0 else (t[0], t[2], t[1]))


PL = 10.0                                                          # one piece of pipe: 10 m, as many as the straight part is long
sn = lambda c, sd: (sd * c[2], S * c[3], c[3])                     # the snow falls with the course
COLS = columns()
straight = lambda c, sd, a: ((sd * c[0], a, c[1] - S * a), sn(c, sd))
LAP = .02                                                          # every piece reaches 2 cm into the next one, or dark dots show in the joint
add(sheet('pipe', COLS, [0, PL / 2, PL + LAP], straight))
add(sheet('pipe_LOD1', COLS, [0, PL + LAP], straight))                    # far away: half the triangles, the same corners at both ends

# where the walls grow out of the slope, by the course's numbers
s0, s1 = PI['s0'], PI['full']
assert abs(CO.heading(s0) - CO.heading(PI['s1'])) < 1e-3, 'the pipe is bent now: rigid pieces no longer fit'
inside = lambda s: min(max(s, s0 + 1e-3), PI['s1'] - 1e-3)


def grown_at(c, s):
    g, hw = CO.grow(inside(s)), CO.hw(inside(s))
    return min(c[0], PX) * hw / PX + max(0, c[0] - PX), CO.y(s) + (g * c[1] if c[0] <= PX else g * H + (c[1] - H) * T.sstep(0, .25, g)), g


def grown(c, sd, a):
    s = s0 + a
    (d, h, g), a0, a1 = grown_at(c, s), max(s0, s - .4), min(s1, s + .4)
    g = max(.02, g)
    q = math.hypot(g * c[2], c[3])
    nd, nh = g * c[2] / q, c[3] / q
    fall = -(grown_at(c, a1)[1] - grown_at(c, a0)[1]) / (a1 - a0) if c[3] > .05 else 0
    return (sd * d, a, h - CO.y(s0)), V3((sd * nd, max(-.9, min(.9, fall)) * nh, max(nh, .02)))


add(sheet('pipe_in', COLS, [0, 1, 2.3, 4, 5.5, 7, 8.51, 9.7, 11.2, 13.2, 15.2, 17.4, 19.6, 22 + LAP], grown, col=lambda c, d, a: fade(c, d, a, T.sstep(.05, .45, CO.grow(inside(s0 + a)))), a0=22))
add(sheet('pipe_in_LOD1', COLS, [0, 2.3, 5.5, 8.51, 11.2, 15.2, 22 + LAP], grown, col=lambda c, d, a: fade(c, d, a, T.sstep(.05, .45, CO.grow(inside(s0 + a)))), a0=22))

# where it ends: the walls run down to the platform in 9 m instead of being cut off
OUTC = COLS[:-2] + [(d, H + u, 0, 1, 0, V_NONE) for d, u in ((PX + 2.4, .10), (13.0, .06), (17, .3), (22, .7), (28, 1.2), (34, 1.0))]
yo = CO.y(PI['s1'] - .01)


def ending_at(c, sd, a):
    if a <= 0:
        return c[1] - S * a
    out = max(0, c[0] - PX)
    run = 8.0 + 1.1 * math.sin(sd * 2 + c[0] * .5) * min(1, out / 5) + out * .12
    k = 1 - T.sstep(-.12, 1, a / run)
    return CO.y(PI['s1'] + a) - yo + (.16 + .03 * out) * min(1, out) * (1 - k) - .30 * T.sstep(.86, 1, a / run) * min(1, out / 2 + .1) + k / (1 - T.sstep(-.12, 1, 0)) * c[1]


def ending(c, sd, a):
    if a < .01:
        return (sd * c[0], a, c[1]), V3(sn(c, sd))
    fall = -(ending_at(c, sd, a + .3) - ending_at(c, sd, a - .3)) / .6
    q = max(c[3], .15)
    return (sd * c[0], a, ending_at(c, sd, a)), V3((sd * c[2], fall * q, q))


for name, rows in (('pipe_out', [0, 1.2, 2.6, 4, 5.4, 6.8, 8.4, 10.5, 12.6]), ('pipe_out_LOD1', [0, 2.6, 5.4, 8.4, 12.6])):
    add(sheet(name, OUTC, rows, ending, col=lambda c, d, a: fade(c, d, a, 1 - T.sstep(1.5, 6.5, a))))

# old tracks from wall to wall: thin cuts that lie exactly on the pipe's own faces
line = [(0, 0, 0, 1)] + [c[:4] for c in COLS[1:] if c[1] <= H - BAND + 1e-6][:-1]
arc = [0.0]
for p, q in zip(line, line[1:]):
    arc.append(arc[-1] + math.dist(p[:2], q[:2]))
AMAX = arc[-1]


def on(q, up):
    """the point q metres of snow away from the middle: d, h and the normal"""
    sd, q = (1 if q >= 0 else -1), min(abs(q), AMAX)
    i = next(i for i in range(1, len(arc)) if q <= arc[i] + 1e-9)
    t = (q - arc[i - 1]) / (arc[i] - arc[i - 1])
    d, h, nd, nh = (lerp(a, b, t) for a, b in zip(line[i - 1], line[i]))
    k = math.hypot(nd, nh)
    return sd * (d + nd / k * up), h + nh / k * up, sd * nd / k, nh / k


def track(name, qa, ya, qb, yb, w=.15):
    f = lambda t: (lerp(qa, qb, t * .85 + .15 * (.5 - .5 * math.cos(math.pi * t))), lerp(ya, yb, t - .10 * math.sin(math.tau * t)))
    ts = {0.0, 1.0}
    for g in [k for q in arc[1:] for k in (q, -q)]:                # one row wherever the pipe's faces meet
        if (f(0)[0] - g) * (f(1)[0] - g) < 0:
            lo, hi = 0.0, 1.0
            for _ in range(40):
                m = (lo + hi) / 2
                lo, hi = (m, hi) if (f(m)[0] - g) * (f(0)[0] - g) > 0 else (lo, m)
            ts.add(lo)
    ts = sorted(ts)
    V, N, C, F = [], [], [], []
    dark, lite = L('#BCC9F2'), L('#FFFFFF')
    for t in ts:
        q, y = f(t)
        (q0, y0), (q1, y1) = f(max(0, t - .01)), f(min(1, t + .01))
        e = V3((-(y1 - y0), q1 - q0, 0)).normalized()
        e = -e if e.y < 0 else e
        k = max(.12, math.sin(math.pi * t)) ** .35                 # thinner at both ends
        for o, c in ((-.5, dark), (.18, dark * .96), (.5, lite)):
            d, h, nd, nh = on(q + e.x * o * w * k, .016)
            a = y + e.y * o * w * k
            V.append((-d, -a, h - S * a)), N.append(V3((-nd, -S * nh, nh)).normalized()), C.append(c)
    for i in range(len(ts) - 1):
        for j in (0, 1):
            face(F, V, N, [i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3])
    return mesh(name, V, N, F, C, [(.1, V_NONE)] * len(V), mats=('M_ToySnow',))


add(track('pipe_track_a', AMAX * .97, -7, -AMAX * .97, 7))
add(track('pipe_track_b', -AMAX * .96, -5.5, AMAX * .90, 6.2, w=.12))

# ================================================================ boards, stand
SL, ROWN, DX, DH, X0, H1, SEATS = 8.0, 7, .86, 1.15, .12, 2.10, 6      # a stand is 8 m long: 7 steep rows, 6 people each
BACK = X0 + ROWN * DX


def boards(g, sd, a0, a1, n=2):
    """the barrier along the deck: deep blue boards, a coral edge on top"""
    for i in range(n):
        a, b = lerp(a0, a1, i / n), lerp(a0, a1, (i + 1) / n)
        ramp = 'ink2' if i % 2 else 'ink'
        strip4(g, [(0, a, -.7), (0, b, -.7), (0, b, 1.86), (0, a, 1.86)], [(-sd, 0, -.10)] * 2 + [(-sd, 0, .22)] * 2, ramp, lambda p, m, _, q, r=ramp: (r, clamp(.30 + .26 * p.z), 0), ao=0)
    c = Geo()                                                      # the edge: a rounded bar
    P = [(0, 1.84, -1, -.2), (-.05, 1.98, -1, .3), (.05, 2.06, -.1, 1), (.16, 2.06, .1, 1)]
    rows = [[c.v((sd * x, a, z), (sd * m, 0, k)) for x, z, m, k in P] for a in (a0, a1)]
    c.strip(rows[0], rows[1], closed=False)
    g.add(c.look('rail', ao=0, fn=lambda p, m, _, q: ('rail', .45 + .4 * max(0, m.z), 0)))
    return g


def seat_places(seed=0):
    """(row, distance outwards from the boards, metres ahead, height over the deck before the fall)"""
    r = random.Random(20 + seed)
    return [(k, X0 + DX * (k + .5) + r.uniform(-.07, .07), -SL / 2 + SL * (i + .25 + .5 * (k % 2)) / SEATS + r.uniform(-.16, .16), H1 + k * DH) for k in range(ROWN) for i in range(SEATS)]


def steps(g, sd):
    A, B = -SL / 2, SL / 2
    for k in range(ROWN):
        x, z = X0 + k * DX, H1 + k * DH
        lo = z - (DH if k else .25)                                # (the first one closes the gap over the boards)
        strip4(g, [(sd * x, A, lo), (sd * x, B, lo), (sd * x, B, z), (sd * x, A, z)], (-sd, 0, 0), 'step', lambda p, m, _, q, z=z: ('step', .12 + .34 * clamp((p.z - z + DH) / DH), 0), ao=0)
        strip4(g, [(sd * x, A, z), (sd * x, B, z), (sd * (x + DX), B, z), (sd * (x + DX), A, z)], (0, 0, 1), 'step', lambda p, m, _, q, x=x: ('step', .62 - .3 * clamp((abs(p.x) - x) / DX), 0), ao=0)


def stand(sd, l=0):
    g = Geo()
    A, B = -SL / 2, SL / 2
    top = H1 + (ROWN - 1) * DH
    if l == 0:
        boards(g, sd, A, B)
        steps(g, sd)
        for a in (A + 2, B - 2):                                   # the wall behind the last row: panels, posts, a rail
            g.add(rod((sd * (BACK + .05), a, top), (sd * (BACK + .05), a, top + 1.75), .06, 3, 'iron2', ao=0))
        g.add(rod((sd * (BACK + .05), A, top + 1.72), (sd * (BACK + .05), B, top + 1.72), .07, 3, 'iron2', h=.8, ao=0))
        strip4(g, [(sd * BACK, A, top), (sd * BACK, B, top), (sd * BACK, B, top + 1.2), (sd * BACK, A, top + 1.2)], (-sd, 0, .2), 'ink', lambda p, m, _, q: ('ink', .2 + .3 * (p.z - top), 0), ao=0)
        g.add(rod((sd * .30, A, H1 + .95), (sd * .30, B, H1 + .95), .035, 3, 'steel', h=.8, ao=0))
        for a in (A + 1.3, 0, B - 1.3):
            strip4(g, [(sd * .30, a - .03, H1), (sd * .30, a + .03, H1), (sd * .30, a + .03, H1 + .95), (sd * .30, a - .03, H1 + .95)], (-sd, 0, 0), 'steel', .6, ao=0)
    else:
        for z0, z1, ramp, h in ((-.7, 1.9, 'ink', .42), (1.9, 2.06, 'rail', .5)):
            strip4(g, [(0, A, z0), (0, B, z0), (0, B, z1), (0, A, z1)], (-sd, 0, .1), ramp, h, ao=0)
        strip4(g, [(0, A, 2.06), (0, B, 2.06), (sd * BACK, B, top + .4), (sd * BACK, A, top + .4)], (-sd * .8, 0, .6), 'step', .16, ao=0)
        strip4(g, [(sd * BACK, A, top + .4), (sd * BACK, B, top + .4), (sd * BACK, B, top + 1.6), (sd * BACK, A, top + 1.6)], (-sd, 0, .2), 'ink', .3, ao=0)
    return g


# ================================================================ people: round heads with woolly hats, shoulders, a scarf, mittens. They look towards Blender's -Y
# who sits on which seat is decided once, by the seat's number: near and far show the same person, so nobody changes when the picture switches
KIND = [('coatA', 'hatA', 'hatA', 0.0), ('coatB', 'hatC', 'rail', .06), ('coatC', 'hatD', 'hatD', -.05), ('coatD', 'hatB', 'hatB', 0.0)]      # coat, hat, scarf, how they lean
ARMS = [(((-.45, -.06, 1.30), (-.52, -.10, 1.82)), ((.45, -.06, 1.30), (.55, -.10, 1.76))),              # both arms up
        (((-.42, -.06, 1.38), (-.44, -.10, 1.98)), ((.47, -.10, .94), (.30, -.40, 1.10))),               # one waves, one fist in front
        (((-.46, -.06, 1.38), (-.10, -.12, 1.94)), ((.46, -.06, 1.38), (.10, -.12, 1.94))),              # claps over the head
        (((-.45, -.06, 1.32), (-.47, -.14, 1.84)), ((.45, -.06, 1.32), (.47, -.14, 1.84)))]              # holds a scarf up high
TINTS = ['#FFFFFF', '#FFEBD2', '#FFDCCB', '#EFE6F5', '#DDBFA8', '#B4907A']                      # only warm ones: the tint also colours the face, light to dark


def who(key):
    """seat number -> (kind, size, tint); every sixth is a child"""
    r = random.Random(7000 + key * 13)
    return r.choices((0, 1, 2, 3), (35, 30, 27, 8))[0], round(r.uniform(.70, .82) if r.random() < .17 else r.uniform(.92, 1.13), 3), r.randrange(len(TINTS))


def now(g, f):
    """paint at once: f(point, normal) -> (ramp, height on it)"""
    for i, (p, n) in enumerate(zip(g.V, g.N)):
        q, h = f(p, n)
        g.M[i] = (q, None, None, 0, 1, clamp(h), None)
    return g


def person(k, near):
    coat, hat, scarf, lean = KIND[k]
    g, front = Geo(), lambda c, n: n.y < .75
    cloth = lambda p, n: (coat, .44 + .40 * clamp((p.z - .42) / .7) + .12 * n.z)
    if near:                                                       # 87 triangles (97 with the long scarf), open at the back
        g.add(now(lathe([(.21, 0), (.25, .47)], 6, -math.pi / 2, (1.0, .72)).cull(front), lambda p, n: ('ink2', .16 + .5 * p.z)))        # trousers, then a padded jacket with round shoulders
        g.add(now(lathe([(.315, .42), (.375, .90), (.275, 1.14)], 6, -math.pi / 2, (1.0, .72)).cull(front), cloth))
        g.add(now(lathe([(.27, 1.08), (.20, 1.235)], 6, -math.pi / 2, (1.0, .9)).cull(front), lambda p, n: (scarf, .66 if p.z > 1.2 else .34)))
        g.add(now(lathe([(.17, 1.20), (.24, 1.40)], 8, -math.pi / 2 + math.pi / 8).cull(lambda c, n: n.y < .4), lambda p, n: ('skin', .62 + .3 * (p.z - 1.22) / .2 - .25 * max(0, n.y))))
        g.add(now(lathe([(.258, 1.415), (.228, 1.61), (0, 1.735)], 8, -math.pi / 2 + math.pi / 8).cull(front), lambda p, n: (hat, .52 + .34 * n.z)))
        b = Geo()                                                  # the bobble
        b.poly([b.v((.092 * math.cos(a), -.10 - .03 * math.sin(a), 1.775 + .088 * math.sin(a)), (math.cos(a), -1, math.sin(a))) for a in [math.tau * i / 6 for i in range(6)]])
        g.add(now(b, lambda p, n: ('mitt', .66 + .2 * n.z)))
        f = Geo()                                                  # two eyes and a laughing mouth, 12 mm in front of the face
        S = lambda x, z: f.v((x, -(.17 + .07 * (z - 1.20) / .2) * math.cos(math.pi / 8) - .012, z), (0, -1, 0))
        for m in (-1, 1):
            f.quad(S(m * .076 - .021, 1.335), S(m * .076 + .021, 1.335), S(m * .076 + .021, 1.39), S(m * .076 - .021, 1.39))
        eyes = len(f.V)
        f.quad(S(-.034, 1.256), S(.034, 1.256), S(.064, 1.310), S(-.064, 1.310))
        now(f, lambda p, n: ('ink', .12))
        for i in range(eyes, len(f.V)):
            f.M[i] = ('mouth', None, None, 0, 1, .5, None)
        g.add(f)
        for m, (e, h) in zip((-1, 1), ARMS[k]):
            e, h = V3(e), V3(h)
            t = tube([(m * .28, 0, 1.0), e, h], [.105, .09, .07], 3, dome=False).cull(lambda c, n: n.y < .6 and n.z < .6)               # nobody sees them from above
            g.add(now(t, lambda p, n: (coat, .66 + .12 * (p.z - 1) + .12 * n.z)))
            d, w = (h - e).normalized(), Geo()                     # a round mitten
            u = d.cross(V3((0, 1, 0))).normalized()
            q = d.cross(u)
            c = h + d * .05
            O = [w.v(c + a * .10, a) for a in (d, -d, u, -u, q, -q)]
            for a in (0, 1):
                for x, y in ((2, 4), (4, 3), (3, 5), (5, 2)):
                    w.tri(O[a], O[x], O[y])
            g.add(now(w.cull(lambda c, n: n.y < .45), lambda p, n: ('mitt', .62 + .25 * n.z)))
    else:                                                          # 14 triangles: the same outline as a card, its light bent round
        P = lambda q, L, ny=-1: [q.v((x, y, z), (x * 2.2, ny, nz)) for x, y, z, nz in L]
        q = Geo()
        q.poly(P(q, [(-.24, 0, 0, 0), (.24, 0, 0, 0), (.375, 0, .92, .1), (.21, 0, 1.24, .6), (-.21, 0, 1.24, .6), (-.375, 0, .92, .1)]))
        g.add(now(q, lambda p, n: (coat, .30 + .50 * clamp(p.z / 1.1) + .10 * n.z)))
        q = Geo()
        q.poly(P(q, [(-.14, -.05, 1.22, -.2), (.14, -.05, 1.22, -.2), (.235, -.05, 1.43, .1), (-.235, -.05, 1.43, .1)]))
        g.add(now(q, lambda p, n: ('skin', .55 + .3 * (p.z - 1.22) / .2)))
        q = Geo()
        q.poly(P(q, [(-.255, -.06, 1.42, .1), (.255, -.06, 1.42, .1), (.215, -.06, 1.62, .6), (0, -.06, 1.76, 1.0), (-.215, -.06, 1.62, .6)]))
        g.add(now(q, lambda p, n: (hat, .50 + .30 * n.z)))
        for m, (e, h) in zip((-1, 1), ARMS[k]):
            e, h, q = V3(e), V3(h), Geo()
            s = [V3((m * .23, .02, 1.12)), V3((m * .36, .02, .92))]
            if k == 3:
                q.tri(*[q.v(p, (m * .4, -1, .1)) for p in (*s, h)])
            else:
                q.poly([q.v(p, (m * .4, -1, .1)) for p in (*s, h + V3((m * .07, 0, .05)), h + V3((-m * .07, 0, .07)))])
            g.add(now(q, lambda p, n, h=h: (coat, .80 if (p - h).length < .14 else .62)))
    if k == 3:                                                     # the scarf held high: stripes, no sign and no flag
        X = [(-.66, 1.56), (-.47, 1.90), (-.16, 1.83), (.16, 1.83), (.47, 1.90), (.66, 1.56)] if near else [(-.60, 1.80), (.60, 1.80)]
        for i in range(len(X) - 1):
            q, (x0, z0), (x1, z1) = Geo(), X[i], X[i + 1]
            o = lambda x: (.17 if abs(x) < .6 else .02) if near else 0
            q.quad(q.v((x0, -.17, z0 - .09), (x0 * .5, -1, 0)), q.v((x1, -.17, z1 - .09), (x1 * .5, -1, 0)), q.v((x1 + (.15 if near and x1 > .6 else 0), -.16, z1 + .09), (x1 * .5, -1, .3)), q.v((x0 - (.15 if near and x0 < -.6 else 0), -.16, z0 + .09), (x0 * .5, -1, .3)))
            c = ('rail', 'mitt')[i % 2]
            g.add(now(q, lambda p, n, c=c: (c, .62 + .15 * n.z)))
    for i, p in enumerate(g.V):
        g.V[i] = V3((p.x + lean * p.z, p.y - abs(lean) * .4 * p.z, p.z))
    return g


def far_fan(g, sd, x, a, z, key, tris, way=1):
    """a person of the painted crowd: 13, 4 or 1 triangles, turned up the hill, where he comes from (way -1: down the hill, for a camera that looks back up)"""
    k, s, tint = who(key)
    y = math.radians(38 + random.Random(key).uniform(-14, 14)) * way
    f = V3((-sd * math.cos(y), -math.sin(y), 0))                   # where the person looks
    u, o, q = V3((-f.y, f.x, 0)), V3((sd * x, a, z)), Geo()
    if tris > 2:
        q = person(k, False)
        for i, p in enumerate(q.V):                                # (-Y becomes f, X becomes u)
            n = q.N[i]
            q.V[i], q.N[i] = o + (u * p.x - f * p.y + V3((0, 0, p.z))) * s, u * n.x - f * n.y + V3((0, 0, n.z))
    else:
        coat, hat = KIND[k][:2]
        P = lambda i, j, e=0.0, b=0.0: q.v(o + (u * i + V3((0, 0, j)) + f * e) * s, f + u * b + V3((0, 0, .3)))
        if tris == 1:
            q.tri(P(-.40, 1.62), P(.40, 1.62), P(0, .1))
            now(q, lambda p, n: (hat, .6) if p.z - z > 1.3 * s else (coat, .4))
        else:
            q.poly([P(-.27, .2, 0, -.3), P(.27, .2, 0, .3), P(.38, 1.2, 0, .3), P(-.38, 1.2, 0, -.3)])
            q.poly([P(-.18, 1.22, .05, -.3), P(.18, 1.22, .05, .3), P(.20, 1.70, .05, .3), P(-.20, 1.70, .05, -.3)])
            now(q, lambda p, n: (coat, .38 + .3 * (p.z - z) / s) if p.z - z < 1.21 * s else ('skin', .62) if p.z - z < 1.4 * s else (hat, .66))
    if not hasattr(g, 'TT'):
        g.TT = {}
    g.TT.update({i + len(g.V): L(TINTS[tint]) for i in range(len(q.V))})
    g.add(q)


for sd, c in ((1, 'R'), (-1, 'L')):
    add(solid('stand_' + c, course(stand(sd), S)))
    for way, bk in ((1, ''), (-1, 'back_')):                       # back_ = the same stand for a camera further down the hill
        for n, name in ((2, f'stand_{c}_LOD1' if way > 0 else f'stand_back_{c}'), (1, f'stand_{c}_LOD2' if way > 0 else f'stand_back_{c}_LOD1')):
            far = stand(sd, 1)
            for i, (k, x, a, z) in enumerate(seat_places()):
                far_fan(far, sd, x, a, z, 100 * k + i, n, way)
            add(solid(name, course(far, S)))
        for part in (0, 1):                                        # the crowd in the middle distance: two halves that hop in turns
            g = Geo()
            for i, (k, x, a, z) in enumerate(seat_places()):
                if (i + k) % 2 == part:
                    far_fan(g, sd, x, a, z, 100 * k + i, 5, way)
            add(solid(f'crowd_{bk}{c}_' + 'ab'[part], course(g, S)))

for m, name in ((-1, 'stand_end_a'), (1, 'stand_end_b')):          # closes the right stand (a = up the hill, b = down the hill); turned round they close the left one
    g, q = Geo(), Geo()
    top = H1 + ROWN * DH
    q.poly([q.v((x, 0, z), (0, m, 0)) for x, z in ((-.02, -.7), (BACK + .06, -.7), (BACK + .06, top + .45), (0, 1.95))])
    q.poly([q.v((x, -m * .02, z), (0, -m, 0)) for x, z in ((0, 1.5), (BACK + .06, top - 1.2), (BACK + .06, top + .45), (0, 1.95))])     # its inner side shows over the people
    g.add(q.look('ink', ao=0, fn=lambda p, n, _, k: ('ink', clamp(.10 + .055 * p.z + .02 * p.x), 0)))
    for (x, z), (x2, z2), r, ramp in (((0, 1.95), (BACK + .06, top + .45), .10, 'rail'), ((BACK + .06, -.7), (BACK + .06, top + .5), .07, 'iron2'), ((1.2, -.5), (BACK, top - 4.2), .07, 'iron2'), ((BACK, .8), (1.7, 3.6), .06, 'iron2'), ((BACK, 4.6), (3.4, 6.0), .06, 'iron2')):
        g.add(rod((x, m * .05, z), (x2, m * .05, z2), r, 4 if ramp == 'rail' else 3, ramp, ao=0))
    add(solid(name, course(g)))


for k, n in enumerate('abcd'):
    add(solid('fan_' + n, person(k, True))), add(solid(f'fan_{n}_LOD1', person(k, False)))

# ================================================================ the floodlight mast: it stands behind the stands, so its lowest 8 m are only four legs
MH, FOOT, HID, TILT = CO.C['masts'][0]['h'], 1.5, 8.0, 38.0


def mast(l):
    g = Geo()
    top, w0, w1 = MH - 1.5, 1.0, .42
    w = lambda z: lerp(w0, w1, (z + FOOT) / (top + FOOT))
    C = lambda i, z: V3(((1, 1, -1, -1)[i] * w(z), (-1, 1, 1, -1)[i] * w(z), z))
    if l < 2:
        for i in range(4):
            g.add(rod(C(i, -FOOT), C(i, top), .075 if l == 0 else .10, 4 if l == 0 else 3, 'steel'))
        n = 5
        for f in range(4) if l == 0 else (0, 2):
            for k in range(n):
                s, e = (f, (f + 1) % 4) if (k + f) % 2 else ((f + 1) % 4, f)
                g.add(rod(C(s, lerp(HID, top, k / n)), C(e, lerp(HID, top, (k + 1) / n)), .045 if l == 0 else .06, 3, 'steel'))
    else:
        g.add(lathe([(w0 * .8, -FOOT), (w1 * .8, top)], 4, math.pi / 4))
    g.M = [None] * len(g.V)
    g.look('steel', ao=0, fn=lambda p, n, _, q: ('steel', clamp(.40 + .30 * n.z + .22 * (p.z / MH)), 0))
    a = math.radians(TILT)                                         # the head: a dark frame that looks down on the pipe, 12 lamps
    way = V3((0, -math.cos(a), -math.sin(a)))
    Rm, at = X.frame(way, (0, 0, 1)), V3((0, -.95, MH))
    WW, HH = 3.9, 2.5
    if l == 0:
        box = rbox(WW, HH, .30, .07)
    else:
        box = Geo()
        P = [box.v((x * WW / 2, y * HH / 2, z), (x * .5, y * .5, 1 if z else -1)) for z in (0, .30) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        box.quad(*P[4:]), box.quad(*P[:4][::-1]), box.strip(P[:4], P[4:])
    g.add(X.aim(box.move((0, 0, -.32)).look('iron2', h=.32, ao=0), at, Rm))
    lp, r, n = Geo(), .42, (6, 4, 4)[l]
    for i in range(4):
        for j in range(3):
            x, y, z = (i - 1.5) * WW / 4, (j - 1) * HH / 3, -.03 if l == 0 else .03 + .03 * l
            rg = [lp.v((x + r * math.cos(math.tau * (q + .5) / n), y + r * .92 * math.sin(math.tau * (q + .5) / n), z), (0, 0, 1)) for q in range(n)]
            lp.fan(lp.v((x, y, .10), (0, 0, 1)), rg) if l == 0 else lp.poly(rg)
    glow(X.aim(lp, at, Rm), '#FFFFFF')
    if l == 0:
        for m in (-1, 1):
            g.add(rod((m * w1, 0, top - .1), Rm @ V3((m * 1.1, .3, -.30)) + at, .07, 3, 'iron2', ao=0))
            g.add(rod((m * w1, 0, top - 1.6), Rm @ V3((m * 1.1, -.9, -.30)) + at, .055, 3, 'iron2', ao=0))
        g.add(rbox(1.7, 1.5, .10, .02, skip='t').move((0, .1, top - .05)).look('iron2', h=.6, ao=0))      # where the technician stands
    elif l == 1:
        for m in (-1, 1):
            g.add(rod((m * w1, 0, top - .3), Rm @ V3((m * 1.0, -.2, -.30)) + at, .09, 3, 'iron2', ao=0))
    return g, lp, at, way


for l in range(3):
    g, lp, at, way = mast(l)
    add(pair('mast' + (f'_LOD{l}' if l else ''), g, lp))
    if l == 0:
        INFO['mast']['points'] = {'Lamp_1': dict(at=gl(at + way * .15), up=gl(way), scale=2.2)}

# ================================================================ the rings of light: he flies through, inner radius 5
RI = 5.0


def ring(l):
    n = (40, 20)[l]
    g, b = Geo(), Geo()
    P = [(RI, 0, -1, 0), (RI + .30, .17, .35, .9), (RI + .30, -.17, .35, -.9)]     # the tube of light: a wedge, its edge looks inwards
    U = lambda k, m: V3((math.cos(math.tau * k / m), 0, math.sin(math.tau * k / m)))
    rows = [[b.v(U(k, n) * r + V3((0, y, 0)), U(k, n) * a + V3((0, c, 0))) for r, y, a, c in P] for k in range(n)]
    for k in range(n):
        for i in range(3):
            q = (rows[k][i], rows[k][(i + 1) % 3], rows[(k + 1) % n][(i + 1) % 3], rows[(k + 1) % n][i])
            m = (b.V[q[0]] + b.V[q[1]] + b.V[q[2]] + b.V[q[3]]) / 4
            out, w = m - V3((m.x, 0, m.z)).normalized() * (RI + .2), (b.V[q[1]] - b.V[q[0]]).cross(b.V[q[3]] - b.V[q[0]])
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                b.F.append(t if w.dot(out) > 0 else (t[0], t[2], t[1])), b.mat.append('x')
    glow(b, lambda p, n, a=L('#FFFFFF'), c=L('#9CCBFF'): a if V3((p.x, 0, p.z)).length < RI + .15 else c)
    m, RO = (16, 12)[l], RI + 1.0                                  # the steel hoop outside, held by a zigzag
    for k in range(m):
        g.add(rod(U(k, m) * RO, U(k + 1, m) * RO, .085, 3, 'steel', ao=0))
        if l == 0:
            g.add(rod(U(k if k % 2 else k + 1, m) * RO, U(k + .5, m) * (RI + .26), .05, 3, 'steel', ao=0))
    return g, b


for l in range(2):
    add(pair('ring' + (f'_LOD{l}' if l else ''), *ring(l)))
g = Geo()                                                          # what it hangs on: two masts beside it, 24 m down into the snow; upright, the ring itself is tilted
for sd in (-1, 1):
    A = lambda i, z: V3((sd * (6.55 + (.0, .9)[i]), 0, z))
    for i in (0, 1):
        g.add(rod(A(i, -24), A(i, 1.6 - i * .8), .10, 4, 'steel', ao=0))
    for k in range(9):
        g.add(rod(A(k % 2, -24 + 24.6 * k / 9), A((k + 1) % 2, -24 + 24.6 * (k + 1) / 9), .06, 3, 'steel', ao=0))
    g.add(rod((sd * 5.98, 0, 0), (sd * 6.6, 0, 0), .12, 5, 'iron2', ao=0))
add(solid('ring_legs', g))

# ================================================================ places, all from the course
FENCE = 12.5
PLACE = {k: [] for k in INFO}


def put(k, s, d, up=0.0, turn=0.0, base='line', **kw):
    """turn = on top of the course's own heading there; base line = up is measured from the middle of the course"""
    PLACE[k].append(dict(s=round(s, 3), d=round(d, 3), up=round(up, 3), turn=round(turn, 4), base=base, **kw))


for i in range(round((PI['s1'] - PI['full']) / PL)):
    put('pipe', PI['full'] + i * PL, 0)
put('pipe_in', PI['s0'], 0), put('pipe_out', PI['s1'] - .01, 0)
rnd = random.Random(8)
NT = round((PI['s1'] - PI['full'] - 18) / 12.6)
for i in range(NT):
    put('pipe_track_' + 'ab'[i % 2], PI['full'] + 9 + i * 12.6 + rnd.uniform(-2.5, 2.5), 0)
N = int((PI['s1'] - PI['full'] - 1) // SL)                          # stands along the whole pipe, without a gap
for sd, c in ((1, 'R'), (-1, 'L')):
    a = PI['full'] + .5
    for i in range(N):
        put('stand_' + c, a + (i + .5) * SL, sd * FENCE, DECK)
    put('stand_end_a' if sd > 0 else 'stand_end_b', a, sd * FENCE, DECK, 0 if sd > 0 else math.pi)
    put('stand_end_b' if sd > 0 else 'stand_end_a', a + N * SL, sd * FENCE, DECK, 0 if sd > 0 else math.pi)
for M in CO.C['masts']:                                            # behind the last row, turned a little up the hill: he sees the lamps, not their backs
    put('mast', M['s'], M['d'], H, math.copysign(math.pi / 2 + math.radians(28), M['d']))
BJ = next(j['id'] for j in CO.C['jumps'] if j.get('big'))                       # the big air, whatever its number
F = CO.flight(BJ)
for k, u in enumerate(CO.jump(BJ)['rings']):
    s, e = F['s0'] + F['D'] * u, .005
    tilt = math.atan2(F['y'](u + e) - F['y'](u - e), F['D'] * 2 * e)
    h = F['y'](u) + .7 - CO.y(s)
    put('ring', s, 0, h, 0, name=f'Ring_{k + 1}', tilt=round(tilt, 4)), put('ring_legs', s, 0, h)
for k, v in PLACE.items():
    INFO[k]['place'] = v
seats = lambda: [[k, round(x, 2), round(a, 2), round(z, 2), *who(100 * k + i)] for i, (k, x, a, z) in enumerate(seat_places())]
print('PIECES', {k: v['tris'] for k, v in INFO.items()})
print('MASTS', len(PLACE['mast']), 'STANDS', [PLACE['stand_R'][i]['s'] for i in (0, -1)])
DETAIL = {k: dict(stand=a, fan=b, mast=c, pipe=d, pipe_in=e, pipe_out=e, ring=f, pipe_track=g) for k, a, b, c, d, e, f, g in (('high', [24, 50, 110], 15, [62, 110], 45, 60, 40, 45), ('low', [20, 45, 90], 0, [0, 90], 35, 45, 30, 35))}
json.dump(dict(detail=DETAIL, course=CO.C['version'], fall=S, deck=DECK, seats=dict(note='people of one stand: [row, metres outwards from the boards, metres ahead of the middle, height over the deck, which person (fan_a .. d), size, tint]; minus fall x metres ahead', at=seats(), tint=TINTS), pieces=INFO), open(OUT + '/arena-kit.json', 'w'))
export(OUT + '/arena-kit-full.glb', OBJ)
