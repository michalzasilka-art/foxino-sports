"""Halfpipe EXTREME (Blender H): the night arena in real sizes, first version for the picture Michal decides on.
  blender -b --factory-startup -P arena.py -- <out.scn> <fox.npz> [clip:share]
Axes: he rides along +y (down the hill), x = his right, z up. The slope drops S metres per metre; G(x, y, h) = h metres over the slope.
Numbers a course file will bring later stand in K.
"""
import math
import os
import random
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from mathutils import Matrix, Vector, noise

import ex_lib as X
import toy_lib as T
from ex_lib import BOX, V3, beam, cable, clamp, crossed, flame, lerp, plate, rod, truss
from nl_io import Scene
from toy_lib import Geo, lathe, paint, rbox, tube

out, foxfile, *rest = sys.argv[sys.argv.index('--') + 1:]
import os
NOTES = os.environ.get('HP3', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3')
sys.path.insert(0, NOTES)
from hp3_course import Course                                       # Coder 4's course: every height and place comes from there
CO = Course(NOTES + '/COURSE.json')
Y0, HZ = 1080.0, CO.y(1120) + 12.0                                  # my y = s - 1080, my z = his height - HZ; the bends of the course are pulled straight
cz = lambda y, x=0.0: CO.ride(y + Y0, x) - HZ
cg = lambda y, x=0.0: CO.ground(y + Y0, x) - HZ
S = 0.30
G = lambda x, y, h: V3((x, y, h - S * y))


class K:
    flat, R, deg, vert = CO.pipe['flat'], CO.pipe['R'], 90.0, CO.pipe['vert']   # the pipe of the course: 7.0 m high, 17.2 m from lip to lip
    y0, y1 = -26.0, 40.0                                          # the piece of pipe in the picture
    deck = 7.1
    fence = 12.5                                                  # the barrier in front of the stand
    gate = 50.0                                                   # the big-air gate, the scaffold's head
    seat = 13.05                                                  # the first row of the stand
    edge = 56.0                                                   # where the platform ends and the in-run falls away
    fox = (6.7, 13.4, 12.0)                                      # 5 m over the lip


T.RAMPS.update({
    'ink': ('#5663A8', '#343C7C', '#23265C', '#171742'),           # dark blue boards, the night's own colour
    'ink2': ('#7582C4', '#4A559C', '#2E3474', '#1C1D50'),
    'snowt': ('#FFFFFF', '#EEF2FC', '#B9C4F0', '#8088CC'),
    'cloth1': ('#6C7BC0', '#3F4C94', '#2B2F6C', '#1B1B48'),         # the crowd: quiet, dark, bluish
    'cloth2': ('#8A74B8', '#574488', '#392C64', '#231B46'),
    'cloth3': ('#5F98A8', '#35687E', '#26455E', '#182C44'),
    'cloth4': ('#A8708C', '#74405F', '#4A2A4C', '#2C1B38'),
    'cloth5': ('#8C94B4', '#5D6488', '#3E4266', '#26284A'),
    'fan': ('#E89A4C', '#C96C34', '#9C4246', '#6A2A58'),
    'face': ('#E8BE9C', '#B98A74', '#855E68', '#553C58'),
    'iron2': ('#A6AEC8', '#6A7298', '#454A74', '#2A2C54'),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}
L = lambda h: np.array(T.s2l(T.hexrgb(h)))
SC = Scene()


def arrays(g, ground=False, reach=0.6):
    C = paint(g, ground=ground, reach=reach)
    return np.array([tuple(v) for v in g.V], 'f4'), np.array([tuple(n) for n in g.N], 'f4'), np.array(g.F, 'u4'), np.array(C, 'f4')


def put(name, g, mat='toy', reach=0.6, **kw):
    V, N, F, C = arrays(g, reach=reach)
    SC.add(name, V, N, F, C, mat=mat, **kw)


def merge(name, parts, mat='toy', **kw):
    k, V, N, F, C = 0, [], [], [], []
    for v, n, f, c in parts:
        V.append(v), N.append(n), F.append(f + k), C.append(c)
        k += len(v)
    SC.add(name, np.concatenate(V), np.concatenate(N), np.concatenate(F), np.concatenate(C), mat=mat, **kw)


def turned(a, rz, loc, s=1.0, tint=None):
    v, n, f, c = a
    M = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]], 'f4')
    return v @ M.T * s + np.array(tuple(loc), 'f4'), n @ M.T, f, c if tint is None else c * tint


# ------------------------------------------------------------------ the pipe
def profile(n=16):
    """half the pipe from the middle outwards: (x, h, nx, nh, arc length)"""
    P = [(0, 0, 0, 1, 0), (K.flat * .5, 0, 0, 1, K.flat * .5), (K.flat, 0, 0, 1, K.flat)]
    a1 = math.radians(K.deg)
    for i in range(1, n + 1):
        a = a1 * i / n
        P.append((K.flat + K.R * math.sin(a), K.R * (1 - math.cos(a)), -math.sin(a), math.cos(a), K.flat + K.R * a))
    x, h, nx, nh, s = P[-1]
    P.append((x + K.vert * math.cos(a1), h + K.vert * math.sin(a1), nx, nh, s + K.vert))
    return P


PR = profile()
LIPX, LIPH = PR[-1][0], PR[-1][1]
print('LIP', round(LIPX, 2), round(LIPH, 2))


def on_pipe(a, up=0.0):
    """the point a metres of snow away from the middle (right +): x, h, normal"""
    s, q = (1 if a >= 0 else -1), abs(a)
    if q <= K.flat:
        return s * q, up, 0, 1
    t = min((q - K.flat) / K.R, math.radians(K.deg))
    rest = max(0, q - K.flat - K.R * t)
    nx, nh = -math.sin(t), math.cos(t)
    return s * (K.flat + K.R * math.sin(t) + rest * math.cos(t) + nx * up), K.R * (1 - math.cos(t)) + rest * math.sin(t) + nh * up, s * nx, nh


def slopeN(nx, nh, ny=0.0):
    n = V3((nx, ny + S * nh, nh))                                  # the sheared surface's own normal
    return n.normalized()


def sheet(rows, name, mat='snow', col=None, **kw):
    """rows of (point, normal, u, v, colour)"""
    V = [p for r in rows for p, *_ in r]
    N = [n for r in rows for _, n, *_ in r]
    U = [(u, v) for r in rows for _, _, u, v, _ in r]
    C = [c for r in rows for *_, c in r]
    m = len(rows[0])
    F = []
    for j in range(len(rows) - 1):
        for i in range(m - 1):
            a, b, c, d = j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i
            for t in ((a, b, c), (a, c, d)):
                p, q, r = (V[k] for k in t)
                F.append(t if (q - p).cross(r - p).dot(N[t[0]] + N[t[1]] + N[t[2]]) > 0 else (t[0], t[2], t[1]))
    SC.add(name, [tuple(v) for v in V], [tuple(n) for n in N], F, C, U, mat=mat, **kw)


SNOW, SNOWLOW, SNOWTOP = L('#EEF2FF'), L('#D3DCFA'), L('#FAFBFF')
BLUE, BLUE2 = L('#2F9BFF'), L('#1C62E8')
ys = [K.y0 + i * 2.0 for i in range(int((K.y1 - K.y0) / 2) + 1)]
both = [(-x, h, -nx, nh, -s) for x, h, nx, nh, s in PR[:0:-1]] + PR
stripe = 0.20                                                     # the blue edge: 20 cm of wall, then over the round
rows = []
for y in ys:
    r = []
    for x, h, nx, nh, s in both:
        t = clamp(h / LIPH)
        c = SNOWLOW * (1 - t) + SNOWTOP * t if t < 1 else SNOWTOP
        c = c * (0.90 + 0.10 * T.sstep(0.0, 0.35, abs(t - 0.10)))
        if abs(s) >= PR[-1][4] - 1e-6:                           # stop where the blue begins
            k = (1 if s > 0 else -1) * (PR[-1][4] - stripe)
            x, h, nx, nh = on_pipe(k)
            s = k
        r.append((G(x, y, h), slopeN(nx, nh), s, y, c))
    rows.append(r)
sheet(rows, 'pipe', cut=1.0, cast=1)
r0 = 0.11
for side in (-1, 1):
    rows, edge = [], []
    for y in ys:
        r = []
        for k in range(3):
            q = PR[-1][4] - stripe + stripe * k / 2
            x, h, nx, nh = on_pipe(side * q)
            r.append((G(x, y, h), slopeN(nx, nh), q, y, BLUE2 * (1 - k / 2) + BLUE * k / 2))
        cx, ch = side * (LIPX + r0), LIPH
        for a in (30, 60, 90):
            a = math.radians(a)
            r.append((G(cx - side * r0 * math.cos(a), y, ch + r0 * math.sin(a)), slopeN(-side * math.cos(a), math.sin(a)), PR[-1][4] + r0 * a, y, BLUE))
        r.append((G(cx + side * .16, y, ch + r0), slopeN(0, 1), PR[-1][4] + .4, y, BLUE))
        rows.append(r)
        edge.append([(G(cx + side * d, y, ch + r0 + e), slopeN(0, 1), PR[-1][4] + d, y, SNOWTOP * (.96 if d < 3 else .86)) for d, e in ((.16, 0), (.5, .015), (1.5, .02), (4, 0), (12, 0), (30, .6), (70, 2.0))])
    sheet(rows, f'lip{side}', mat='toy', lum=0.55, rim=.4)
    sheet(edge, f'deck{side}', cut=0.25)

# tracks: thin cuts with a bright side; his own is the freshest
def track(name, pts, w, dark, lite, up=0.012):
    a, b = [], []
    for i, (q, y) in enumerate(pts):
        q0, y0 = pts[max(0, i - 1)]
        q1, y1 = pts[min(len(pts) - 1, i + 1)]
        d = math.hypot(q1 - q0, y1 - y0)
        e = (-(y1 - y0) / d, (q1 - q0) / d)
        for L_, o0, o1, c in ((a, -w / 2, w / 2, dark), (b, w / 2, w / 2 + w * .55, lite)):
            r = []
            for o in (o0, o1):
                x, h, nx, nh = on_pipe(max(-PR[-1][4], min(PR[-1][4], q + e[0] * o)), up)
                r.append((G(x, y + e[1] * o, h), slopeN(nx, nh), 0, 0, c))
            L_.append(r)
    sheet(a, name, mat='toy', nocast=1, rim=0), sheet(b, name + 'b', mat='toy', nocast=1, rim=0)


def swing(qa, ya, qb, yb, n=26, bend=1.0):
    """from one wall to the other: steep on the walls, long over the flat"""
    P = []
    for i in range(n + 1):
        t = i / n
        k = 0.5 - 0.5 * math.cos(math.pi * t)
        P.append((lerp(qa, qb, t * (1 - .15) + .15 * k), lerp(ya, yb, t + bend * .10 * math.sin(math.tau * t) * -1)))
    return P


A = PR[-1][4]
DK, LT = L('#A9B9F0'), L('#FFFFFF')
track('track0', swing(-A * .98, -4.0, A, 10.6), .17, L('#7C90DE'), LT, .016)
for i, (a, b, c, d) in enumerate(((A, -8, -A, 4), (-A, 9, A, 21), (A, 24, -A, 37), (-A, 17, A, 30), (A * .8, 2, -A, 13), (A, 11, -A, 24))):
    track(f'track{i + 1}', swing(a, b, c, d), .11, DK, SNOWTOP)


# ------------------------------------------------------------------ people: simple, round, dark; arms up. 74 triangles
def person(seed, coat, hat, arms, stick=None):
    k = random.Random(seed)
    g = Geo()
    b = lathe([(.17, 0), (.25, .10), (.27, .45), (.21, .74), (.09, .84)], 6, k.random(), (1.0, .72))
    g.add(b.look(coat, z0=-.2, z1=.95, ao=0))
    h = lathe([(.07, .80), (.135, .92), (.15, 1.03), (.10, 1.16), (0, 1.19)], 6, .3)
    g.add(h.look('face', z0=.7, z1=1.3, ao=0))
    c = lathe([(.165, 1.04), (.17, 1.12), (.12, 1.24), (0, 1.29)], 6, .3)
    g.add(c.look(hat, z0=.9, z1=1.35, ao=0))
    for s, (up, out_, fw) in zip((-1, 1), arms):
        a = V3((s * .22, 0, .70))
        e = a + V3((s * (.10 + out_ * .20), -fw * .2, .02 + up * .26))
        f = e + V3((s * out_ * .14, -fw * .16, .06 + up * .28))
        t = tube([a, e, f], [.075, .065, .055], 4, dome=False)
        g.add(t.look(coat, z0=.2, z1=1.5, ao=0))
        g.add(rbox(.11, .11, .12, .02, tilt=.3).move((f.x, f.y, f.z - .02)).look('ink2', h=.45, ao=0))
        if stick and s == stick[0]:
            q = f + V3((s * .06, -.02, .34))
            g.add(rod(f, q, .028, 4, stick[1], h=.9, ao=0))
    return arrays(g)


rnd = random.Random(4)
UP, HALF, LOW, CLAP = (1, .5, .2), (.7, 1.1, .3), (-.5, .2, .4), (.35, -.5, 1.2)
FOLK = []
for i, (c, h) in enumerate((('cloth1', 'cloth4'), ('cloth2', 'fan'), ('cloth3', 'cloth5'), ('cloth4', 'cloth2'), ('cloth5', 'cloth1'), ('cloth1', 'cloth5'), ('cloth2', 'cloth3'), ('cloth3', 'cloth1'), ('fan', 'cloth2'), ('cloth5', 'cloth4'))):
    FOLK.append(person(i, c, h, [(UP, UP), (HALF, UP), (UP, LOW), (CLAP, CLAP), (UP, HALF), (HALF, HALF), (LOW, UP), (UP, UP), (HALF, UP), (CLAP, CLAP)][i]))
print('PERSON tris', [len(p[2]) for p in FOLK])


def crowd(name, side, ya, yb, rows, step=.62, x0=K.seat, h0=2.1, dx=.86, dh=1.15, keep=1.0, phones=.10):
    parts, dots = [], []
    for r in range(rows):
        n = int((yb - ya) / step)
        for i in range(n):
            if rnd.random() > keep:
                continue
            y = ya + (i + .5 * (r % 2) + rnd.uniform(-.18, .18)) * step
            x = side * (x0 + r * dx + rnd.uniform(-.10, .10))
            q = rnd.randrange(len(FOLK))
            if q == 8 and rnd.random() < .5:
                q = 0
            s = rnd.uniform(1.18, 1.36)
            p = G(x, y, K.deck + h0 + r * dh)
            parts.append(turned(FOLK[q], side * math.pi / -2 + rnd.uniform(-.5, .5), p, s, rnd.uniform(.82, 1.12)))
            if rnd.random() < phones:                              # a phone's small light in the raised hand
                dots.append((p + V3((-side * .25, rnd.uniform(-.2, .2), 1.62 * s)), rnd.random()))
    merge(name, parts, rim=.9)
    return dots


def dots_to(name, dots, size, cols, k=1.6, bloom=.8, haze=.3):
    g = Geo()
    for p, r in dots:
        c = cols[int(r * len(cols)) % len(cols)]
        q = rbox(size, size, size, size * .2, tilt=.4).move((p.x, p.y, p.z - size / 2))
        g.add(q.look(c, h=.9, ao=0))
    if len(g):
        put(name, g, 'glow', k=k, bloom=bloom, haze=haze, nocast=1)


# ------------------------------------------------------------------ barrier, stand, steel
def stand(side, ya, yb, rows, name, far=0):
    fx = side * K.fence
    g = Geo()
    n = round((yb - ya) / 3.0)
    for i in range(n):                                            # boards 3 m long, sheared with the hill; every third one a shade lighter, a coral edge on top
        a, b = lerp(ya, yb, i / n) + .02, lerp(ya, yb, (i + 1) / n) - .02
        for h0, h1, off, ramp, tone in ((0.0, 1.95, 0, 'ink' if i % 3 else 'ink2', .5), (1.95, 2.12, -.05, 'hazard', .62)):
            q = Geo()
            x = fx + side * off
            for dx_, nx in ((0, -side),):
                q.quad(*(q.v(G(x, y, K.deck + h), (nx, S * 0, .12 if h > 1 else -.12)) for y, h in ((a, h0), (b, h0), (b, h1), (a, h1))))
            q.quad(*(q.v(G(x + side * d, y, K.deck + h1), (0, 0, 1)) for y, d in ((a, 0), (b, 0), (b, .2), (a, .2))))
            g.add(q.look(ramp, ao=.2, fn=lambda p, m, _, k, ramp=ramp, tone=tone: (ramp, tone + .25 * m.z, k)))
        q = Geo()                                                 # one slanting blade per board
        m = (a + b) / 2
        q.quad(*(q.v(G(fx - side * .02, m + y, K.deck + h), (-side, 0, 0)) for y, h in ((-.70, .55), (-.05, .55), (.70, 1.75), (.05, 1.75))))
        g.add(q.look('ink2' if i % 3 else 'iron2', h=.75 if i % 3 else .5, ao=0))
    put(name + '_boards', g, rim=.5)
    s = Geo()
    top = K.deck + 2.1 + rows * 1.15
    bx = side * (K.seat + rows * .86)
    for i in range(n + 1):                                        # the steel behind and under it, the back wall's posts
        y = lerp(ya, yb, i / n)
        if i % 2 == 0:
            s.add(rod(G(bx, y, K.deck), G(bx, y, top + 2.6), .07, 5, 'iron2'))
            if not far:
                s.add(rod(G(bx, y, top - 1.4), G(fx + side * .4, y, K.deck + .3), .05, 4, 'iron2'))
    s.add(rod(G(bx, ya, top + 2.6), G(bx, yb, top + 2.6), .08, 5, 'iron2'))
    s.add(rod(G(bx, ya, top + 1.1), G(bx, yb, top + 1.1), .05, 4, 'iron2'))
    put(name + '_steel', s, rim=1)
    f = []
    for r in range(rows + 1):                                     # the steps
        a, b = K.seat - .43 + r * .86, K.seat + .43 + r * .86
        h = K.deck + 2.1 + r * 1.15
        q = Geo()
        q.quad(*(q.v(G(side * x, y, h), (0, 0, 1)) for x, y in ((a, ya), (a, yb), (b, yb), (b, ya))))
        q.quad(*(q.v(G(side * a, y, hh), (-side, 0, 0)) for y, hh in ((ya, h - 1.15), (yb, h - 1.15), (yb, h), (ya, h))))
        q.look('ink', h=.2, ao=0)
        f.append(arrays(q))
    for y, m in ((ya, -1), (yb, 1)):                              # its ends are closed
        q = Geo()
        q.poly([q.v(G(side * x, y, h), (0, m, 0)) for x, h in ((K.fence, K.deck), (K.seat + rows * .86, K.deck), (K.seat + rows * .86, top), (K.fence, K.deck + 1.9))])
        q.look('ink', h=.3, ao=0)
        f.append(arrays(q))
    merge(name + '_steps', f, rim=0)


# ------------------------------------------------------------------ flood masts
def bank(at, to, w=4.6, h=2.6, nx=5, nz=3):
    """a frame full of lamps looking at a point"""
    at, to = V3(at), V3(to)
    d = (to - at).normalized()
    R = X.frame(d, (0, 0, 1))                                     # z = where the light goes
    g, l = Geo(), Geo()
    f = rbox(w + .3, h + .3, .22, .06).move((0, 0, -.30)).look('iron', h=.35, ao=.2)
    g.add(X.aim(f, at, R))
    for i in range(nx):
        for j in range(nz):
            c = V3(((i - (nx - 1) / 2) * w / nx, (j - (nz - 1) / 2) * h / nz, 0))
            r = min(w / nx, h / nz) * .43
            hd = lathe([(r * .55, -.22), (r, -.02), (r * 1.06, .10)], 10).move(c)
            g.add(X.aim(hd.look('iron', h=.55, ao=0), at, R))
            q = lathe([(r * .93, .02), (r * .55, .09), (0, .12)], 10).move(c)
            l.add(X.aim(q.look('lamp', h=1.0, ao=0), at, R))
    return g, l


masts = []


def mast(name, x, y, H, to, w=1.5, floor=None, k=1.5, **kw):
    z0 = floor if floor is not None else G(x, y, K.deck).z
    q = V3((to[0] - x, to[1] - y, 0)).normalized()
    g = truss((x, y, z0), (x, y, z0 + H - 1.4), w, w, max(5, round(H / 1.7)), .085, up=(0, 1, 0), ramp='iron2', w1=w * .62, h1=w * .62, zn=3)
    c = V3((x + q.x * 1.3, y + q.y * 1.3, z0 + H))
    b, l = bank(c, to, **kw)
    g.add(b)
    for d in (-.45, .45):
        g.add(rod((x + q.y * d, y - q.x * d, z0 + H - 1.5), (c.x - q.x * .5 + q.y * d * 2, c.y - q.y * .5 - q.x * d * 2, c.z + .1), .08, 5, 'iron2'))
    put(name, g, 'toy', shiny=.35, gloss=24, rim=1.2)
    put(name + '_lamps', l, 'glow', k=k, bloom=1.0, haze=.15, nocast=1)
    masts.append((name, tuple(round(q, 2) for q in c)))
    return c


# ------------------------------------------------------------------ snow ground after the pipe
BJ = next(j['id'] for j in CO.C['jumps'] if j.get('big'))
BIG = CO.flight(BJ)
LY = BIG['s0'] - Y0                                                 # the lip of the big ramp
KS = CO.jump(BJ)['foot'] - Y0                                    # where the ramp begins
Z0 = cz(K.edge)
ZF = CO.C['voids'][-1]['floor'] - HZ                                # the arena's floor
FLY = BIG['D']
RUN = [(y, cz(y)) for y in [K.y1, 46, 52, K.edge] + [58 + 2 * i for i in range(int((KS - 58) / 2) + 1)]]
IK = len(RUN) - 1
RUN += [(LY - 16 + 1.6 * i, cz(LY - 16 + 1.6 * i - (.002 if i == 10 else 0))) for i in range(1, 11)]
LIP = RUN[-1]
fly = lambda d: BIG['y'](d / FLY) - HZ
AN = math.atan2(RUN[-1][1] - RUN[-2][1], 1.6)
EDGE2 = CO.C['voids'][-1]['s1'] - Y0                                # the front of the landing hill
print('RUN', [(round(a, 1), round(b, 1)) for a, b in RUN[::4]], 'lip', LIP, 'floor', round(ZF, 1), 'flight', FLY, 'landing front', EDGE2, round(cz(EDGE2 + .1), 1))
land = lambda d: cz(LIP[0] + d) if LIP[0] + d > EDGE2 else ZF


def ground(x, y):
    """everything beyond the pipe"""
    w = T.sstep(8.6, 12, abs(x)) * T.sstep(K.y1 + 8, K.y1, y) * K.deck
    return cg(y, x) + w


gx = [-150, -110, -80, -62, -54, -46, -34, -26, -20, -16, -13, -11, -9, -6, -3, 0, 3, 6, 9, 11, 13, 16, 20, 26, 34, 46, 54, 62, 80, 110, 150]
gy = [K.y1 + q for q in (0, 2, 4, 6, 8, 10, 12, 13, 14, 15, 16, 17, 18)] + [K.y1 + 20 + i * 4 for i in range(50)]
rows = []
for y in gy:
    r = []
    for x in gx:
        e = .3
        n = V3((ground(x - e, y) - ground(x + e, y), ground(x, y - e) - ground(x, y + e), 2 * e)).normalized()
        r.append((V3((x, y, ground(x, y) - (.25 if abs(x) < 9 and y > K.edge else 0))), n, x, y, SNOWTOP * .9))
    rows.append(r)
sheet(rows, 'ground', nocast=1)

rows = []                                                           # the landing: snow on steel, 14 m wide, its front edge at EDGE2
for i in range(46):
    y = EDGE2 + .02 + (0 if i == 0 else i * 2.0)
    n = V3((0, cz(y) - cz(y + .5), .5)).normalized()
    r = []
    for x, dn, nn in ((-7.2, 1, V3((-1, 0, 0))), (-7.2, 0, V3((-.7, 0, .7))), (-7, 0, n), (-3.5, 0, n), (0, 0, n), (3.5, 0, n), (7, 0, n), (7.2, 0, V3((.7, 0, .7))), (7.2, 1, V3((1, 0, 0)))):
        r.append((V3((x, y, cz(y) - (max(.3, cz(y) - cg(y, 9) + .3) if dn else 0))), nn, x, y, SNOWTOP))
    rows.append(r)
sheet(rows, 'landing', cut=.5)
g = Geo()
hy, top_ = EDGE2, cz(EDGE2 + .1)
for i in range(7):                                                 # its front: dark boards in a steel frame, a coral edge on top
    a, b = -7 + 2 * i + .03, -5 + 2 * i - .03
    q = Geo()
    q.quad(*(q.v((x, hy, z), (0, -1, 0)) for x, z in ((a, ZF - .4), (b, ZF - .4), (b, top_ - .5), (a, top_ - .5))))
    g.add(q.look('ink' if i % 2 else 'ink2', h=.4, ao=.2))
g.add(X.stripes((-7.1, hy - .05, top_ - .22), (7.1, hy - .05, top_ - .22), .44, .10, 15, up=V3((0, 0, 1))))
put('landing_front', g, lum=.06)

# ------------------------------------------------------------------ the scaffold: gate, in-run, big ramp
CORAL = 'hazard'
WID = 4.0                                                         # half its ridden width


def gate():
    g = Geo()
    y, z0 = K.gate, -S * K.gate
    Hh = 16.5
    for s in (-1, 1):
        base = [V3((s * 6.0, y - 1.8, z0)), V3((s * 9.6, y - 1.8, z0)), V3((s * 6.0, y + 1.8, z0 - 1.0)), V3((s * 9.6, y + 1.8, z0 - 1.0))]
        tip = [V3((s * 5.4, y - 1.0, z0 + Hh)), V3((s * 7.0, y - 1.0, z0 + Hh)), V3((s * 5.4, y + 1.0, z0 + Hh)), V3((s * 7.0, y + 1.0, z0 + Hh))]
        at = lambda i, t: base[i].lerp(tip[i], t)
        for i in range(4):
            g.add(beam(base[i], at(i, 1.03), .52, None, 'timber', up=(0, 1, 0), q=1))
        for a, b, n in ((0, 1, (0, -1, 0)), (0, 2, (-s, 0, 0)), (1, 3, (s, 0, 0)), (2, 3, (0, 1, 0))):
            for j in range(4):
                t0, t1 = .04 + j * .235, .04 + (j + 1) * .235
                g.add(crossed(at(a, t0), at(b, t1), at(b, t0), at(a, t1), .20, n, ramp='old', steel=.42 if n[1] < 0 else 0))
                g.add(beam(at(a, t1), at(b, t1), .30, None, 'timber', q=0, up=(0, 1, 0)))
        for j in range(1, 4):                                     # iron bands
            for i in (0, 1):
                p = at(i, .04 + j * .235)
                g.add(plate(p - V3((0, .27, 0)), (0, -1, 0), BOX(.6, .5, .3), ramp='iron', th=.05))
        c = (tip[0] + tip[3]) / 2                                 # the fire bowl
        g.add(lathe([(0, 0), (.5, .02), (1.15, .75), (1.28, .80), (1.10, .72), (0, .45)], 12).move((c.x, c.y, c.z + .25)).look('iron', ao=.3))
        f = flame().move((c.x, c.y, c.z + .2), (0, 0, 70 * s), 2.4)
        fires.append((c.x, c.y, c.z + 2.2))
        put(f'gatefire{s}', f, 'glow', k=1.9, bloom=1.1, haze=.1, nocast=1)
    g.add(truss((-6.6, y - .2, z0 + 11.2), (6.6, y - .2, z0 + 11.2), 1.3, 1.3, 11, .10, ramp='iron2'))
    put('gate', g, shiny=.10, rim=1.0)
    l = Geo()
    for i in range(6):                                            # lamps under the girder
        x = (i - 2.5) * 1.75
        l.add(lathe([(.34, 0), (.30, .10), (0, .16)], 10).move((0, 0, 0), (100, 0, 0)).move((x, y - .95, z0 + 10.9)).look('lamp', h=1, ao=0))
    put('gate_lamps', l, 'glow', k=1.7, bloom=.8, haze=.2, nocast=1)
    b = Geo()                                                     # the danger edge of the platform
    for s in (-1, 1):
        b.add(X.stripes((s * 5.2, K.gate - 8, -S * (K.gate - 8) + .5), (s * 5.2, K.gate + 2.0, -S * (K.gate + 2) + .5), .22, .5, 9))
    put('gate_edge', b, lum=.10)


fires = []
gate()

g = Geo()                                                         # legs of the in-run
for i, (y, z) in enumerate(RUN):
    pass
yy = K.edge + 2.0
bents = []
while yy < LIP[0] - 1:
    z = np.interp(yy, [a for a, _ in RUN], [b for _, b in RUN])
    bents.append((yy, float(z)))
    yy += 3.4
for i, (y, z) in enumerate(bents):
    f0 = min(cg(y, -5), cg(y, 5))
    h = z - f0
    if h < 1.0:
        continue
    for s in (-1, 1):
        g.add(beam((s * (WID + .5 + h * .05), y, f0 - .4), (s * (WID + .3), y, z - .35), .40, None, 'timber', up=(0, 1, 0), q=0))
        g.add(beam((s * 1.5, y, f0 - .4), (s * 1.5, y, z - .35), .32, None, 'old', up=(0, 1, 0), q=0))
        g.add(beam((s * (WID + .55), y, z + .1), (s * (WID + .75), y, z + 1.5), .16, None, 'iron', up=(0, 1, 0), q=0))
        if i + 1 < len(bents) and bents[i + 1][1] - cg(bents[i + 1][0], 5) > .8:      # braces along the side one sees
            y1, z1 = bents[i + 1]
            f1 = min(cg(y1, -5), cg(y1, 5))
            n = max(1, round(h / 4.0))
            for j in range(n):
                a0, a1 = f0 + (z - .5 - f0) * j / n, f0 + (z - .5 - f0) * (j + 1) / n
                b0, b1 = f1 + (z1 - .5 - f1) * j / n, f1 + (z1 - .5 - f1) * (j + 1) / n
                x = s * (WID + .52)
                g.add(crossed((x, y, a0), (x, y1, b1), (x, y1, b0), (x, y, a1), .15, (s, 0, 0), ramp='old', steel=.36))
                if j:
                    g.add(beam((x, y, a0), (x, y1, b0), .24, None, 'timber', q=0))
    n = max(1, round(h / 4.0))
    for j in range(n):
        a0, a1 = f0 + h * j / n, f0 + (h - .5) * (j + 1) / n
        g.add(crossed((-WID - .3, y, a0), (WID + .3, y, a1), (WID + .3, y, a0), (-WID - .3, y, a1), .15, (0, -1, 0), ramp='old'))
    g.add(beam((-WID - 1.0, y, z - .32), (WID + 1.0, y, z - .32), .44, None, 'timber', q=0))
put('scaffold', g, rim=.7, reach=.5)

rows = []                                                         # the snow on it, 35 cm thick, and its sides
for i, (y, z) in enumerate(RUN):
    a, b = RUN[max(0, i - 1)], RUN[min(len(RUN) - 1, i + 1)]
    t = V3((0, b[0] - a[0], b[1] - a[1])).normalized()
    u = V3((0, -t.z, t.y))
    p = V3((0, y, z))
    r = []
    WD = 1.0
    for x, h, nx in ((-WID - .5, -.42, -1), (-WID - .5, -.05, -.8), (-WID - .3, .02, -.2), (-WID * .5, 0, 0), (0, 0, 0), (WID * .5, 0, 0), (WID + .3, .02, .2), (WID + .5, -.05, .8), (WID + .5, -.42, 1)):
        r.append((p + V3((x * WD, 0, 0)) + u * h, (u * (1 - abs(nx)) + V3((nx, 0, 0))).normalized(), x, y, SNOWTOP))
    rows.append(r)
sheet(rows, 'inrun', cut=0)
for s in (-1, 1):
    b = []
    for i, (y, z) in enumerate(RUN[IK:]):
        w = WID + .05
        b.append([(V3((s * w * m, y, z + .03)), V3((0, -.3, 1)).normalized(), 0, 0, BLUE) for m in (.93, .99)])
    sheet(b, f'guide{s}', mat='toy', lum=.45, nocast=1)
for q in (-1.5, -.4, .9, 1.9):
    b = [[(V3((q + o + .15 * math.sin(y * .2 + q), y, z + .025)), V3((0, -.3, 1)).normalized(), 0, 0, L('#A9B9EE')) for o in (-.09, .09)] for y, z in RUN[IK:]]
    sheet(b, f'runtrack{q}', mat='toy', nocast=1)
e = Geo()                                                         # the lip of the big ramp
t = V3((0, math.cos(AN), math.sin(AN)))
u = V3((0, -t.z, t.y))
p = V3((0, *LIP))
e.add(X.stripes(p - V3((WID + .5, 0, 0)) + u * .03, p + V3((WID + .5, 0, 0)) + u * .03, .34, .40, 13, up=u))
put('ramplip', e, lum=.25)
f = Geo()
for i, (y, z) in enumerate(bents[1::3]):                          # fires all the way down, on iron posts outside the rail
    for s in (-1, 1):
        c = V3((s * (WID + 1.5), y, z + 1.7))
        f.add(lathe([(0, 0), (.22, .02), (.46, .34), (.40, .32), (0, .2)], 9).move(c).look('iron', ao=0))
        f.add(rod((s * (WID + 1.0), y, z - .4), c, .07, 5, 'iron'))
        q = flame().move(c, (0, 0, 60 + 40 * i), 1.15)
        put(f'runfire{i}{s}', q, 'glow', k=1.8, bloom=1.0, haze=.1, nocast=1)
        fires.append((c.x, c.y, c.z + 1))
for s in (-1, 1):
    c = V3((s * (WID + 1.6), LIP[0] - .5, LIP[1] + 1.2))
    f.add(lathe([(0, 0), (.30, .02), (.62, .44), (.54, .40), (0, .2)], 10).move(c).look('iron', ao=0))
    f.add(beam((s * (WID + 1.4), LIP[0] - .5, ZF - .3), c, .3, None, 'timber', up=(0, 1, 0), q=0))
    put(f'lipfire{s}', flame().move(c, (0, 0, 80 * s), 1.7), 'glow', k=1.9, bloom=1.1, haze=.1, nocast=1)
    fires.append((c.x, c.y, c.z + 1.4))
put('firebowls', f)


# ------------------------------------------------------------------ rings of light, the crowd's bridge, far stands
def ringof(name, d, R=5.0):
    y, z = LIP[0] + d, fly(d) + .6
    g, l, n = Geo(), Geo(), 28
    P = lambda a, r, o=0: V3((r * math.cos(a), y + o, z + r * math.sin(a)))
    for i in range(n):
        a, b = math.tau * i / n, math.tau * (i + 1) / n
        l.add(rod(P(a, R), P(b, R), .16, 6, 'lamp', h=1.0, ao=0))
        for o in (-.42, .42):
            g.add(rod(P(a, R + .75, o), P(b, R + .75, o), .07, 4, 'iron2'))
        g.add(rod(P(a, R + .12, 0), P(a, R + .75, .42 if i % 2 else -.42), .05, 3, 'iron2'))
        g.add(rod(P(a, R + .75, -.42), P(b, R + .75, .42), .045, 3, 'iron2'))
    for s in (-1, 1):
        f_ = V3((s * (R + 4.2), y, ground(s * (R + 4.2), y) - .4))
        g.add(truss(f_, V3((s * (R + 1.2), y, z + 3.0)), 1.1, 1.1, 9, .08, up=(0, 1, 0), ramp='iron2', w1=.6, h1=.6))
        g.add(rod(V3((s * (R + 1.2), y, z + 3.0)), P(math.radians(38 if s > 0 else 142), R + .7), .08, 5, 'iron2'))
        g.add(cable((s * (R + 1.2), y, z + 3.0), (s * (R + 13), y + 3, ground(s * (R + 13), y + 3)), .05))
    put(name, g, shiny=.3, rim=1.1)
    put(name + '_light', l, 'glow', k=1.5, bloom=.9, haze=.10, nocast=1)
    return (0, y, z)


rings = [ringof('ring1', FLY * CO.jump(BJ)['rings'][0]), ringof('ring2', FLY * CO.jump(BJ)['rings'][1])]
by, bz = CO.C['moments']['big']['bridge']['s'] - Y0, CO.y(CO.C['moments']['big']['bridge']['s']) - HZ + .3
g = truss((-22, by, bz - .7), (22, by, bz - .7), 2.4, 1.2, 22, .09, ramp='iron2')
for s in (-1, 1):
    for x in (9.5, 21):
        g.add(truss((s * x, by, ground(s * x, by) - .4), (s * x, by, bz - 1.3), 1.0, 1.0, 5, .08, up=(0, 1, 0), ramp='iron2'))
    for q in (-1.2, 1.2):
        g.add(rod((-22, by + q, bz + .6), (22, by + q, bz + .6), .05, 4, 'iron2')), g.add(rod((-22, by + q, bz + 1.1), (22, by + q, bz + 1.1), .06, 4, 'iron2'))
put('bridge', g, shiny=.3)
parts = []
for i in range(56):
    q = rnd.randrange(len(FOLK))
    parts.append(turned(FOLK[q], rnd.choice((0, math.pi)) + rnd.uniform(-.6, .6), (rnd.uniform(-20, 20), by + rnd.choice((-.8, .8)), bz), rnd.uniform(1.2, 1.35)))
merge('bridge_folk', parts, rim=.9)

crowd_dots = crowd('crowdR', 1, -10, 39, 8, phones=.05)
stand(1, -11, 40, 8, 'standR')
crowd_dots += crowd('crowdL', -1, 10, 39, 8, step=.8, phones=.05)
stand(-1, 10, 40, 8, 'standL', far=1)
dots_to('phones', crowd_dots, .075, ('lamp', 'cream2', 'lamp'), k=1.5, bloom=.5)
D2 = []                                                           # the hills left and right of the flight, full of people with lights
for i in range(3000):
    s = rnd.choice((-1, 1))
    x, y = s * (13 + 50 * rnd.random() ** 1.6), rnd.uniform(66, 190)
    D2.append((V3((x, y, ground(x, y) + rnd.uniform(1.2, 1.8))), rnd.random()))
dots_to('sea', D2, .30, ('lamp', 'lamp', 'cream2', 'fan', 'sky'), k=1.25, bloom=.6)
parts = []
for i in range(1500):
    s = rnd.choice((-1, 1))
    x, y = s * (12.5 + 34 * rnd.random() ** 1.5), rnd.uniform(62, 150)
    parts.append(turned(FOLK[rnd.randrange(len(FOLK))], rnd.uniform(0, 6), (x, y, ground(x, y)), 1.3))
merge('sea_folk', parts, rim=.6)

# plain cloths on poles, in the riders' colours
g = Geo()
for i, (y, r, h, c) in enumerate(()):
    p = G(K.seat + r * .86, y, K.deck + 1.75 + r * .96)
    q = p + V3((-.5, .4, h + 1.0))
    g.add(rod(p + V3((0, 0, 1.1)), q, .03, 4, 'iron2'))
    m = Geo()
    ax, up = V3((-.35, .92, -.1)).normalized(), V3((0, 0, 1))
    side = ax.cross(up).normalized()
    ids = [[m.v(q + ax * (u_ / 8 * 1.9) - up * (v_ / 3 * 1.15 + .10 * math.sin(u_ * .8)) + side * (.20 * math.sin(u_ * .95 + v_ * .5) * u_ / 8), side + ax * -.45 * math.cos(u_ * .95 + v_ * .5)) for u_ in range(9)] for v_ in range(4)]
    for a, b in zip(ids, ids[1:]):
        for j in range(8):
            m.quad(a[j], a[j + 1], b[j + 1], b[j])
    m.look(c, ao=0, fn=lambda p_, n_, _, k, c=c: (c, .55, k))
    V, N, F, C = arrays(m)
    SC.add(f'cloth{i}', V, N, F, C, mat='toy', two=1, rim=.4)
# put('poles', g)

# ------------------------------------------------------------------ masts
aimR = (0.5, 9.0, 1.0)
M1 = mast('mastR1', 15.6, 21.5, 26.0, aimR, w=1.7, floor=G(15.6, 21.5, K.deck).z)
M2 = mast('mastR2', 23.4, 38.6, 29.0, (3, 16, 2), w=2.0, h=2.5)
M3 = mast('mastL1', -18.9, -6.0, 20.0, (8, 14, 4))
M4 = mast('mastL2', -18.9, 36.0, 18.0, (4, 26, -6))
for s in (-1, 1):                                                 # the arena's own giants
    mast(f'mastB{s}', s * 58, 100, 34, (0, 118, ZF), w=2.6, floor=ground(s * 58, 100), h=4.0, nx=6, nz=4, k=1.5)
    mast(f'mastC{s}', s * 40, 166, 34, (0, 168, ZF - 4), w=2.6, floor=ground(s * 40, 166), h=4.0, nx=6, nz=4, k=1.5)
print('MASTS', masts)


# ------------------------------------------------------------------ the Alps by moonlight
def alps(name, dist, base, amp, seed, col, n=170, m=26, wid=2.4, top=None):
    rows = []
    o = V3((seed * 7.3, seed * 3.1, seed))

    def h(a, t):
        """a = angle, t = 0 foot .. 1 ridge .. 1.3 behind"""
        q = V3((a * 9, t * 1.3, 0)) + o
        r = 1 - abs(noise.noise(V3((a * 5.0, 0, 0)) + o)) * 1.6
        pk = .45 + .55 * max(0, r) ** 1.6
        q = q + V3((noise.noise(q * 1.7) * .22, noise.noise(q * 1.7 + V3((9, 2, 5))) * .22, 0))
        d = 1 - abs(noise.noise(q * 1.3)) * 1.2 - abs(noise.noise(q * 2.8)) * .42 - abs(noise.noise(q * 6.0)) * .15 - abs(noise.noise(q * 13.0)) * .05
        return amp * pk * (T.sstep(0, 1, t) ** 1.25 if t <= 1 else 1 - (t - 1) * 1.2) * (.42 + .70 * d)
    P = []
    for j in range(m):
        t = 1.15 * j / (m - 1)
        r = []
        for i in range(n):
            a = lerp(-wid / 2, wid / 2, i / (n - 1))
            R = dist * (1 + .55 * t)
            r.append(V3((math.sin(a) * R, math.cos(a) * R, base + h(a, t))))
        P.append(r)
    ROCK, SNO = L('#3E4684'), L(col)
    for j in range(m):
        r = []
        for i in range(n):
            dx = P[j][min(i + 1, n - 1)] - P[j][max(i - 1, 0)]
            dy = P[min(j + 1, m - 1)][i] - P[max(j - 1, 0)][i]
            nn = dx.cross(dy).normalized()
            nn = nn if nn.z > 0 else -nn
            k = T.sstep(.36, .56, nn.z + .10 * noise.noise(P[j][i] * .012))
            r.append((P[j][i], nn, 0, 0, ROCK * (1 - k) + SNO * k))
        rows.append(r)
    sheet(rows, name, mat='toy', nocast=1, haze=0, rim=0)


alps('alps1', 900, -260, 430, 3, '#DCE6FF', n=420, m=60)
alps('alps2', 480, -190, 170, 8, '#A9B8F0', n=300, m=40)

# ------------------------------------------------------------------ powder: from the lip up to him
FX = V3((K.fox[0], K.fox[1], K.fox[2] - S * K.fox[1]))
P0 = G(LIPX - .1, 10.6, LIPH + .1)
clods = Geo()
k = random.Random(12)
def shard(r, k):
    P = [((k.uniform(-1, 1), k.uniform(-1, 1), k.uniform(-1, 1)), r * k.uniform(.55, 1.0)) for _ in range(5)]
    P += [((1, .1, 0), r * 1.5), ((-1, .1, 0), r * 1.5), ((0, 1, .1), r), ((0, -1, .1), r), ((0, .1, 1), r * .8), ((0, .1, -1), r * .8)]
    return X.rpoly(P, 0.0, 1, tilt=.05)


for i in range(190):
    t = k.random() ** .75
    c = P0.lerp(FX, t * .97) + V3((0.35 * math.sin(t * math.pi), 0, 0.55 * math.sin(t * math.pi)))
    sp = lerp(.80, .26, t)
    c += V3((k.gauss(0, sp * .55), k.gauss(0, sp * .60) - .25, k.gauss(0, sp * .55) - .5 * (1 - t)))
    b = shard(k.uniform(.010, .036) * (1.7 if k.random() < .10 else 1), k).move(c, (k.uniform(0, 360), k.uniform(0, 360), k.uniform(0, 360)))
    clods.add(b.look('snowt', h=.8, ao=0))
put('clods', clods, rim=1.4, lum=.5)
for i in range(64):
    t = (i + k.random()) / 64
    c = P0.lerp(FX, t * .93) + V3((0.35 * math.sin(t * math.pi), 0, 0.55 * math.sin(t * math.pi)))
    r = lerp(.62, .20, t ** .7) * k.uniform(.7, 1.15)
    c += V3((k.gauss(0, r * .45), k.gauss(0, r * .45) - .2, k.gauss(0, r * .40) - .75 * (1 - t) ** 1.4))
    SC.puffs.append([round(q, 3) for q in (*c, r, lerp(.62, .34, t) * k.uniform(.6, 1.1), k.random())] + [None, 1.25])
for i in range(26):                                               # it falls back over the lip and slides down the wall
    q = k.uniform(A - 2.6, A)
    x, h, nx, nh = on_pipe(q, .12)
    c = G(x, 10.5 + k.gauss(0, .55) + (A - q) * .1, h)
    r = k.uniform(.22, .52)
    SC.puffs.append([round(v, 3) for v in (*c, r, .5, k.random())] + [None, 1.2])

# ------------------------------------------------------------------ Foxino, today's body, on today's board with a bright base (the camera sees the base)
d = np.load(foxfile)
pose = rest[0] if rest else 'grab_tail:0.5'
t = SC.picture(d['tex'])
SC.save_fox = None
V, N, U, F = (d[pose + '|' + c] for c in 'VNUF')
np.savez(out.replace('.scn', '-fox.npz'), V=V, N=N, U=U, F=F)
meta = dict(fox=[round(q, 3) for q in FX], lip=[round(q, 3) for q in P0], masts=dict(masts), fires=[[round(q, 2) for q in f] for f in fires], rings=[[round(q, 2) for q in r] for r in rings], gate=[0, K.gate, -S * K.gate], biglip=[0, *LIP], floor=ZF,
            flight=[[round(LIP[0] + q, 2), round(fly(q), 2)] for q in np.linspace(0, FLY, 40)], front=[EDGE2, top_], run=[[round(a, 2), round(b, 2)] for a, b in RUN], land=[[y, round(cz(y), 2)] for y in range(int(EDGE2) + 1, 242, 4)], ground0=[[y, round(cg(y, 10.5), 2)] for y in range(40, 242, 2)], ramp=KS, ends=[K.y0, K.y1])
import json
json.dump(meta, open(out.replace('.scn', '.json'), 'w'), indent=1)
import pickle
pickle.dump((SC.items, SC.tex, SC.puffs, SC.blob, SC.size), open(out.replace('.scn', '.pkl'), 'wb'))
print('TRIS', {i['name']: i['nf'] for i in SC.items if i['nf'] > 1500}, 'ALL', sum(i['nf'] for i in SC.items))
