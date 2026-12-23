"""The wave tunnel: a glassy wave that rises on his right, curls over him and lands on his left; open at both ends (the crest winds down like a screw).
Built along a straight y 0 .. WL, then bent along the river (bend). Origin: the river's middle at u ANCHOR. He needs x -4.6 .. 4.6 (the bank limit is 3.7), the lens x +-3.4 at 3.3 m.
The far mouth opens early on the left (FAR): the three hoops and their answers stand to the left of the straight and must show while he reads (view/drive.js V.reads)."""
from aq_lib import *

ANCHOR, Y0, WL = 112.0, -20.0, 37.0                                # the piece stands at u ANCHOR; full height from Y0 on, so long (u 92 .. 129)
A, B, H0 = 5.85, 5.5, 1.2                                          # the inner wall: half as wide, half as high, height of its middle
NEAR, FAR = 14.0, 17.5                                              # so long the crest needs to come all the way round, at the entrance (it lands behind the violet buoy at u 97, 5.7 m to his left, 2.3 m wide) and at the exit
TH0 = -math.asin((H0 + 0.12) / B)
FULL = math.pi - TH0
OUT = 5.5                                                          # so far the swell runs out before and after


def rise(s):
    """how high the wave stands at s: 0 .. 1"""
    a = sstep(-OUT, 1.0, s)
    b = sstep(WL + OUT, WL - 1.0, s) if s > WL / 2 else 1.0
    return 0.07 + 0.93 * min(a, b)


def lip(s):
    """how far round the crest has come at s. At both ends it first stands up on his right (up to 38 degrees) and only curls over the river once it is as high as it gets: in the
    right lane the lens passes 4 m to his right, 3.1 to 3.3 m high (it cuts the river's bend). room() measures it at every build"""
    if s > WL * 0.45:                                              # the exit: it unrolls far back to his right, so the right hoop shows as well
        q = WL - s
        a = math.radians(24) + math.radians(14) * sstep(-OUT, 0.0, q)
        return a + (FULL - a) * sstep(-0.5, FAR, q) ** 0.85
    a = math.radians(24) + math.radians(14) * sstep(-OUT, 0.0, s)
    return a + (FULL - a) * sstep(-0.5, NEAR, s) ** 0.85


def flare(s):
    """the mouths open to his right: so much wider is the wall there"""
    return 0.8 * (1 - sstep(-1.0, 7.0, s)) + 0.4 * (1 - sstep(-1.0, 7.0, WL - s))


def thick(th, th1):
    """water behind the inner wall, thin at the crest"""
    f = clamp((th - TH0) / (FULL - TH0))
    d = lerp(1.75, 0.62, sstep(0.0, 0.42, f))
    return lerp(d, 0.12, sstep(0.55, 0.0, th1 - th))


def inner(s, t):
    th = TH0 + (lip(s) - TH0) * t
    k = rise(s)
    lean = 0.6 * math.sin(max(0.0, th)) * (1 - 2 * s / WL)         # (the crest leans out over both mouths)
    r = 1 + 0.012 * math.sin(s * 0.9 + th * 3) * sstep(0.2, 1.0, th)
    return V3(((A * r + flare(s) * (th < math.pi / 2)) * math.cos(th), s - lean, max(-0.2, k * (H0 + B * r * math.sin(th)))))


def outer(s, t):
    th1 = lip(s)
    th = TH0 + (th1 - TH0) * t
    p = inner(s, t)
    d = thick(th, th1) * (0.35 + 0.65 * rise(s))
    q = V3((p.x + math.cos(th) * d, p.y, p.z + max(-0.05, math.sin(th)) * d * (0.4 + 0.6 * rise(s))))
    if t < 0.25:                                                   # the foot runs out into the river
        q.x += 0.5 * (1 - t / 0.25) ** 2
        q.z = lerp(-0.2, q.z, sstep(0, 0.12, t))
    return q


# deep blue-green at the foot, sunlight through the thin water overhead, blue again where it falls on his left
IN = [(0.0, '#075C9E'), (0.10, '#0B7DBB'), (0.24, '#12A6D2'), (0.40, '#1FC9D6'), (0.54, '#43E6D6'), (0.66, '#52EBDA'), (0.80, '#38D2E0'), (1.0, '#1F9FD8')]
EX = [(0.0, '#1284C0'), (0.2, '#1AA6D6'), (0.42, '#48D8E2'), (0.60, '#92F3EA'), (0.8, '#6BE2E6'), (1.0, '#46C6E2')]


def crest(step, z=0.05, off=0.0):
    """points along the crest, evenly spaced"""
    P, s, last = [], -OUT + 0.5, None
    while s < WL + OUT - 0.5:
        p = (inner(s, 1) + outer(s, 1)) / 2
        if p.z > z and (last is None or (p - last).length >= step):
            P.append(p)
            last = p
        s += 0.02
    return P


_o = K.route2(ANCHOR, 0)
_h = [K.route2(ANCHOR + 0.01, 0)[i] - K.route2(ANCHOR - 0.01, 0)[i] for i in (0, 1)]
_l = math.hypot(*_h)
_h = (_h[0] / _l, _h[1] / _l)                                      # along the river there; to his right = (-h.z, h.x)


def bend(p):
    q = K.route2(ANCHOR + Y0 + p[1], -p[0])
    d = (q[0] - _o[0], q[1] - _o[1])
    return V3((-d[0] * _h[1] + d[1] * _h[0], d[0] * _h[0] + d[1] * _h[1], p[2]))


def room():
    """metres between the middle of the crest and the lens (x -4 .. 4, 2.9 to 3.7 m high) and between it and the riders (x -4.4 .. 4.4, up to 2.1 m)"""
    P = [(inner(s, 1) + outer(s, 1)) / 2 for s in (-OUT + 0.1 * i for i in range(int((WL + 2 * OUT) * 10) + 1))]
    P = [p for p in P if p.z > 0.3]
    f = lambda X, Z: min((math.hypot(p.x - x * 0.1, p.z - z), round(p.y, 1), x * 0.1) for p in P for x in range(-X, X + 1, 2) for z in Z)
    return 'lens %.2f (at %.1f, x %.1f)' % f(40, (2.9, 3.3, 3.7)), 'rider %.2f (at %.1f, x %.1f)' % f(44, (0.3, 1.0, 1.6, 2.1))


print('ROOM', *room())


def wave():
    ns, nt, no = ((46, 17, 12), (32, 12, 8), (14, 7, 7))[Q.l]       # along; up the inner wall; up the outer one. Version 1 is also the one Low rides through
    S = [-OUT + (WL + 2 * OUT) * i / ns for i in range(ns + 1)]
    ts, to = [i / nt for i in range(nt + 1)], [i / no for i in range(no + 1)]

    def col(stops):
        def f(s, t, p, n):
            c = grad(stops, (lip(s) - TH0) * t / (FULL - TH0))     # (colour by place on the full ring, so the crest keeps the colour of its height)
            return T.mix(c, grad([(0, '#D8FCF6')], 0), 0.65 * sstep(0.88, 1.0, t))
        return f
    fi, fo = lambda s, t: bend(inner(s, t)), lambda s, t: bend(outer(s, t))
    g = sheet(fi, S, ts, col(IN), 'M_AqWave')
    i = (ns // 2) * (nt + 1) + nt // 2
    want = g.N[i].dot(bend((0, S[ns // 2], 1.6)) - g.V[i]) > 0     # the inner side must look to the middle
    if not want:
        g = sheet(fi, S, ts, col(IN), 'M_AqWave', flip=True)
    g.add(sheet(fo, S, to, col(EX), 'M_AqWave', flip=want))
    # the crest's edge: from the inner to the outer wall
    e = Geo()
    a, b = [], []
    for s in S:
        p, q, o = fi(s, 1), fo(s, 1), V3((-math.sin(lip(s)), 0, math.cos(lip(s))))
        a.append(e.v(p, (p - q) * 0.2 + o))
        b.append(e.v(q, (q - p) * 0.2 + o))
    if want:
        e.strip(b, a, closed=False)
    else:
        e.strip(a, b, closed=False)
    e.mat = ['M_AqWave'] * len(e.mat)
    e.M = [own(grad([(0, '#E9FDFC')], 0))] * len(e.V)
    g.add(e)
    ends = lambda k, a, b, w=0.10: lerp(a, b, sstep(0, w, min(k, 1 - k)))
    # foam on the crest; where it lands on his left; at the feet on his right, inside and outside
    g.add(foam_rope([bend(p) for p in crest(0.1)], lambda k: ends(k, 0.12, 0.38), 1.10, seed=(4, 4, 6)[Q.l], sides=(7, 6, 4)[Q.l]))
    y0, y1 = NEAR - 0.4, WL - FAR + 1.6
    g.add(foam_rope([bend((-A * math.cos(TH0) - 0.10 + 0.12 * math.sin(i * 0.31), lerp(y0, y1, i / 90), 0.10)) for i in range(91)], lambda k: ends(k, 0.25, 0.68), 1.15, seed=9, sides=(11, 6, 4)[Q.l], step=(4, 2, 1)[Q.l], water=0))
    for x, r0, z, sd in ((A * math.cos(TH0) + 0.02, 0.17, 0.02, 3), (A * math.cos(TH0) + 2.35, 0.40, 0.10, 6)):
        g.add(foam_rope([bend((x + flare(lerp(-OUT + 1.2, WL + OUT - 1.2, i / 200)) * math.cos(TH0) + 0.08 * math.sin(i * 0.37 + sd), lerp(-OUT + 1.2, WL + OUT - 1.2, i / 200), z)) for i in range(201)], lambda k, r0=r0: r0 * ends(k, 0.3, 1.0), 1.1 if r0 < 0.3 else 1.7, seed=sd, sides=(6, 5, 4)[Q.l], step=(2, 2, 1)[Q.l], water=0))
    return turned(g)


def game(p):
    """a point of the straight wave as the game has it: x = his left, y up, z = along"""
    p = bend(p)
    return [round(-p[0], 2), round(p[2], 2), round(p[1], 2)]


# where drops fall from the crest (only where it hangs in the air), and where spray stands on the water
DROPS = [game(p) for p in crest(0.55, 2.2)]
SPRAY = [game((-A + 1.7, y, 0.5)) + [1.1] for y in (14, 16, 18, 20)] + [game((-4.2, 12.2, 0.4)) + [1.0], game((6.6, -1, 0.5)) + [1.3], game((7.2, 6, 0.5)) + [1.2]]
PIECES = {'Wave': (wave, 3, dict(reach=0.5, ground=False), [dict(u=ANCHOR)], dict(detail=[16, 60], detailLow=[-1, 38], drops=DROPS, mist=SPRAY))}
