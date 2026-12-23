"""Halfpipe ULTRA: the small things beside the village street (Blender D's hp3-small.glb) with real detail: hp3-small-u.glb, nodes st_1 .. st_8 (new), st_n_LOD1 (his near one), st_n_LOD2 (his far one).
The plan, the places and the check come from ../hp3-street/street.py as they are; here is only how each piece looks from near.
    blender -b --factory-startup -P hu_small.py -- <out folder>      COUNT=1 only counts
A piece is built in a Bag with z up: x = metres to his left of the middle line, -y = metres along the way from the chunk's origin, z = metres over the line. turned into his axes at the end."""
import inspect
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'hp3-street'))
sys.dont_write_bytecode = True
import numpy as np  # noqa: E402
from hu_lib import *  # noqa: E402
import st_parts as B0  # noqa: E402
import st_lib as SL  # noqa: E402

THING, SNOW, GLOW, Side, C = SL.THING, SL.SNOW, SL.GLOW, SL.Side, SL.C
PLAN = {}
_t = open(os.path.join(HERE, '..', 'hp3-street', 'street.py'), encoding='utf8').read()
exec(compile(_t[_t.index('STREET = ['):_t.index('def told(')], 'street.py', 'exec'), PLAN)


def pt(q, s, e, y):
    return V3((-q.d(s, e), -(s - q.mid), y))


def inn(q):
    return V3((float(q.sd), 0, 0))


def meshes(b):
    """a Bag -> [(material, [P, N, K, I]) ..] in the axes of the street (y up, z along the way)"""
    out = []
    for m, name in (('T', THING), ('S', SNOW), ('G', GLOW)):
        F = [f for f, k in zip(b.F, b.M) if k == m]
        if not F:
            continue
        ids = sorted({i for f in F for i in f})
        new = {o: i for i, o in enumerate(ids)}
        P = np.array([(b.V[i].x, b.V[i].z, -b.V[i].y) for i in ids], float)
        N = np.array([(b.N[i].x, b.N[i].z, -b.N[i].y) for i in ids], float)
        K = np.clip(np.array([tuple(b.C[i]) for i in ids], float), 0, 1)
        out.append((name, [P, N, K, np.array([[new[i] for i in f] for f in F])]))
    return out


def hat(b, p, r, h, n=8, seed=1):
    """a thick cap of snow on a post"""
    k = lambda i, j: 1 + .12 * (h2(j, seed + i) - .5)
    P = [[V3(p) + V3((math.cos(a) * rr * k(i, j), math.sin(a) * rr * k(i, j), z * h)) for j, a in enumerate([math.tau * q / n for q in range(n)])] for i, (rr, z) in enumerate(((r * .86, -.14), (r * 1.07, .10), (r * 1.06, .46), (r * .70, .86), (0, 1.0)))]
    b.sheet(P, lambda q, nn, i, j: mix('snow', 'rut', .85) if i < 1 else mix('snow', 'run', .5) if i > 3 else 'snow', up=Z, close=True)
    return b


def ulantern(b, p, k=1.0, seed=1, ph=0.0):
    """hangs at p: an iron roof under snow, six panes between bars, a warm heart that is brightest in the middle"""
    p = V3(p)
    n = 6
    f = lambda r, z: (r * k, z * k)
    pipe(b, p + Z * .02 * k, p - Z * .07 * k, .012 * k, .012 * k, 'iron', 4)
    b.lathe([f(.03, -.05), f(.075, -.09), f(.235, -.245), f(.245, -.275), f(.15, -.285)], n, [col('iron', 1.6), 'iron', col('iron', 1.3), col('iron', 1.7), col('iron', .6)], at=p, ph=ph)
    b.lathe([f(.228, -.236), f(.236, -.205), f(.17, -.125), f(.085, -.062), f(.03, -.045)], n, ['rut', 'snow', 'snow', 'run', 'run'], at=p, m='S', ph=ph)
    b.lathe([f(.108, -.62), f(.135, -.45), f(.158, -.285)], n, ['lit', 'FFF0C4', col('lit', .95)], at=p, m='G', ph=ph)
    b.lathe([f(.10, -.615), f(.135, -.622), f(.135, -.655), f(.06, -.695), f(0, -.70)], n, [col('iron', 1.5), col('iron', 1.6), 'iron', col('iron', .8), 'iron'], at=p, ph=ph)
    u = Z.orthogonal() if False else X
    for j in range(n):                                                   # the bars at the corners and a ring round the middle
        a = math.tau * (j + ph) / n
        d = V3((math.cos(a), math.sin(a), 0))
        pipe(b, p + d * .118 * k - Z * .62 * k, p + d * .166 * k - Z * .28 * k, .013 * k, .013 * k, 'iron', 3)
    b.lathe([f(.139, -.462), f(.150, -.452), f(.141, -.438)], n, 'iron', at=p, ph=ph)
    return b


def wall(q, s0, s1, e, h=.85, seed=1, ends=(True, True), rise=0.0):
    b, n = Bag(), inn(q)
    H = lambda s: h + rise * (s - s0) / (s1 - s0) + .05 * math.sin(s * 1.3 + seed)
    face = lambda s, u, o=0.0: pt(q, s, e + .05 * u + .035 - o, q.foot(s, e + .2) + H(s) * u)
    m = max(2, round((s1 - s0) / 1.2))
    XX = [s0 + (s1 - s0) * i / m for i in range(m + 1)]
    for a, c in zip(XX, XX[1:]):                                          # what is dark behind the joints
        b.quad([face(a, -.9), face(c, -.9), face(c, 1), face(a, 1)], [col('stone2', .20), col('stone2', .20), col('stone2', .36), col('stone2', .36)], n)
    U = [-.12, .26, .55, .80, 1.0] if h > .7 else [-.12, .34, .70, 1.0]
    for i in range(len(U) - 1):
        s, k = s0, 0
        while s < s1 - .05:
            t = s + .42 + .62 * h2(k * 1.7 + i * 5.1, seed)
            t = s1 if s1 - t < .34 else t
            j = lambda x: (h2(x + k * 2.3, seed + i) - .5) * .09
            g = .018
            c = col(mix(mix('stone', 'stone2', h2(k + 3 * i, seed + 5)), 'stone3', .55 * h2(k * 5 + i, seed + 15)), .72 + .42 * h2(k * 3 + i, seed + 6))
            stone(b, [face(s + g, U[i] + .02 + j(1)), face(t - g, U[i] + .02 + j(2)), face(t - g, min(1.0, U[i + 1] - .01 + j(3))), face(s + g, min(1.0, U[i + 1] - .01 + j(4)))], n, c, d=.055 + .05 * h2(k + i, seed + 8), r=.05)
            s, k = t, k + 1
    # the snow on it: a rolled lip over the stones, soft waves, down to the drift behind it
    m = max(4, round((s1 - s0) / .6))
    sec = [(.05, -.05, 0), (-.075, -.045, 0), (-.105, .05, 0), (-.05, .19, 0), (.12, .28, 0), (.38, .30, 0), (.66, .16, 0), (1.05, 0, 1), (1.7, -.12, 2)]
    G = []
    for i in range(m + 1):
        s = s0 - .05 + (s1 - s0 + .1) * i / m
        a = .25 + .6 * noise(s * .55, seed) + .16 * (noise(s * 1.9, seed + 3) - .5)      # long soft waves, no knuckles
        end = .42 if i in (0, m) else .86 if i in (1, m - 1) else 1
        r = []
        for de, up, k in sec:
            y = q.foot(s, e + .2)
            ee = e + de + (.05 * (a - .5) if k == 0 and de < .3 else 0)
            z = y + H(s) + (up * (.72 + .62 * a) * end if up > 0 else up) if k == 0 else y + H(s) * .5 if k == 1 else SL.snow(s, q.d(s, e + de)) + up
            r.append(pt(q, s, ee, z))
        G.append(r)
    b.sheet(G, lambda p, nn, i, j: mix('snow', 'broke', .55) if j < 2 else mix('snow', 'rut', .55) if j in (2, 7, 8) else mix('snow', 'run', .6 * h2(i, j)), up=Z + n * .3)
    for i in (0, -1):                                                     # the two ends of the loaf
        mid = sum(G[i][:7], V3()) / 7
        for p, r in zip(G[i][:7], G[i][1:8]):
            b.tri([p, r, mid - Z * .12], [mix('snow', 'rut', .5)] * 3, Y * (1 if i == 0 else -1) + Z * .2, 'S')
    for i in range(max(3, round((s1 - s0) / .75))):
        s = s0 + (s1 - s0) * (i + .2 + .6 * h2(i, seed + 40)) / max(3, round((s1 - s0) / .75))
        if h2(i, seed + 41) > .35:
            L = .07 + .30 * h2(i, seed + 42) ** 2
            icicle(b, pt(q, s, e - .055, q.foot(s, e + .2) + H(s) - .03), L, .016 + .04 * L, 4)
    for s, t, on in ((s0, 1, ends[0]), (s1, -1, ends[1])):                # a pillar of big stones at each end; he sees the first one from behind
        if not on:
            b.quad([face(s, -.4), face(s, 1), pt(q, s, e + .62, q.foot(s, e + .2) + H(s)), pt(q, s, e + .75, q.foot(s, e + .2) - .4)], 'stone2', Y * t)
            continue
        y = q.foot(s, e + .2)
        o = pt(q, s, e + .28, y)
        for i, (z0, z1, k) in enumerate(((-.95, .20, .07), (.20, .56, .03), (.56, .80, .055), (.80, 1.04, .035))):
            rbox(b, o, n, Y, Z, (-.34 - k, .34 + k), (-.31 - k, .31 + k), (z0 * H(s) + .012, z1 * H(s) - .012), col(mix('stone', 'stone3' if h2(i, seed) > .5 else 'stone2', .7), .78 + .3 * h2(i, seed + s)), r=.055, skip='D' if i else 'D', tone=(1.0, .92, .55), top=1.2)
        hat(b, o + Z * H(s) * 1.03, .43, .42, 10, seed + round(s))
    m = max(3, round((s1 - s0) / .8))                                     # snow blown against its foot, lumps that fell off
    G = []
    for i in range(m + 1):
        s = s0 + (s1 - s0) * i / m
        y, k = q.foot(s, e + .2), .5 + noise(s * 1.4, seed + 9)
        G.append([pt(q, s, e - .02, y + .30 * H(s) * k), pt(q, s, e - .12, y + .24 * H(s) * k)] + [pt(q, s, e - d, SL.snow(s, q.d(s, e - d)) + z * k) for d, z in ((.26, .11), (.44, -.05))])
    b.sheet(G, lambda p, nn, i, j: mix('snow', 'rut', (.9, .5, .2, .1)[j]), up=Z + n * .6)
    return b


def cross_fence(q, s0, s1, e, seed=1, h=1.25):
    b = Bag()
    n = max(2, round((s1 - s0) / 1.4))
    st = (s1 - s0) / n
    r_ = lambda i, k, a, c: a + (c - a) * h2(i * 1.3 + k * 7.1, seed + k)
    bark = lambda t: (lambda p, nn, i, j: col(mix('wood', 'wood2', h2(j, seed + round(t * 9))), t * (.80 + .36 * max(0, nn.z)) * (.86 + .3 * h2(j * 2.1, i + seed))))
    for i in range(n + 1):
        s = s0 + i * st
        y = q.foot(s, e)
        for u in (-1, 1):
            w, top = r_(i, u + 3, .9, 1.1), h * r_(i, u + 5, 1.02, 1.28)
            a, c = pt(q, s + .05 * u, e + .39 * u * w, y - .75), pt(q, s + .24 * (r_(i, u + 7, 0, 1) - .5) + .05 * u, e - .20 * u * w, y + top)
            pipe(b, a, c, .070, .048, bark(1.0 + .2 * h2(i, u)), 5)
            d = (c - a).normalized()
            b.lathe([(.048, 0), (0, .07)], 5, col('raw2', 1.1), at=c, axis=d)      # hewn to a point
            if h2(i, u + seed) > .4:
                hat(b, c + Z * .03, .075, .10, 6, i)
        c = pt(q, s, e, y + h * .77)
        b.lathe([(.105, -.05), (.128, -.005), (.10, .05)], 6, [col('raw2', .55), col('raw', .85), col('raw2', .55)], at=c, axis=(0, 1, .12))      # the withe that ties them
        if i % 2 == 0:
            hat(b, c + Z * .05, .17, .17, 7, i + 3)
    for i in range(-2, n):
        a, c = max(s0 - .35, s0 + i * st - .2), min(s1 + .45, s0 + (i + 2.7) * st)
        if c - a < 1.0:
            continue
        ya, yb = [.10 + (s - (s0 + i * st - .2)) / (2.9 * st) * (h * .86 - .10) + .06 * (h2(i, s) - .5) for s in (a, c)]
        ee = e + .05 * (i % 3 - 1)
        p0, p1 = pt(q, a, ee, q.foot(a, e) + ya), pt(q, c, ee, q.foot(c, e) + yb)
        sag = [p0.lerp(p1, t) - Z * .035 * math.sin(math.pi * t) for t in (0, .5, 1)]
        for x, y in zip(sag, sag[1:]):
            pipe(b, x, y, .078, .070, bark(.95 + .25 * h2(i, 4)), 5)
        d = (p1 - p0).normalized()
        for x, t in ((p0, -d), (p1, d)):
            b.lathe([(.074, 0), (0, .006)], 5, [col('raw2', .7), col('raw', 1.1)], at=x, axis=t)
        L = (p1 - p0).length
        for f0, f1 in ((.04, .04 + .40 * r_(i, 21, .8, 1.1)), (.56, .97)):
            m = max(2, round(L * (f1 - f0) / .72))
            roll(b, [p0.lerp(p1, f0 + (f1 - f0) * k / m) - Z * (.035 * math.sin(math.pi * (f0 + (f1 - f0) * k / m)) - .058) for k in range(m + 1)], .125, .115, seed=seed + i)
    return b


def plank_fence(q, s0, s1, e, seed=1, h=1.15, rails=3):
    b, f = Bag(), inn(q)
    n = max(1, round((s1 - s0) / 1.9))
    X_ = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for i, s in enumerate(X_):
        y = q.foot(s, e)
        a, c = pt(q, s, e, y - .4), pt(q, s + .1 * (h2(i, seed) - .5), e + .08 * (h2(i, seed + 1) - .5), y + h * 1.12)
        rbeam(b, a, c, .20, .20, col('wood2', 1.1), up=f, r=.03, skip='F', tone=(1, .95, .8), grad=.2)
        hat(b, c + Z * .02, .175, .25, 9, i + seed)
    for i in range(n):
        for j in range(rails):
            y = h * (.30 + .32 * j)
            z0, z1 = y + .08 * (h2(i, j + seed) - .5), y + .08 * (h2(i, j + seed + 9) - .5)
            hang = h2(i * 3 + j, seed + 4) < .12 and j
            if hang:
                z1 -= .30
            c = col(mix('wood', 'board', h2(i, j + 3)), .85 + .35 * h2(i * 2, j + seed))
            o = e - .125 - .02 * (i % 2) - (.055 if hang else 0)
            p0, p1 = pt(q, X_[i] - .12, o, q.foot(X_[i], e) + z0), pt(q, X_[i + 1] + .12, o, q.foot(X_[i + 1], e) + z1)
            rbeam(b, p0, p1, .045, .175, c, up=Z, r=.014, tone=(1.15, 1.0, .5))
            d = (p1 - p0).normalized()
            for p, t in ((p0, 1), (p1, -1)):                              # nails; a knot in the wood
                for z in (-.04, .04):
                    b.lathe([(.016, 0), (0, .01)], 4, col('steel', .7), at=p + d * t * .13 + f * .022 + Z * z, axis=f)
            k = p0.lerp(p1, .25 + .5 * h2(i, j + 17)) + f * .0235
            b.lathe([(.030, 0), (0, .003)], 6, [col(c, .55), col(c, .3)], at=k, axis=f)
            if j == rails - 1 or h2(i, j + 31) < .6:
                m = max(3, round((p1 - p0).length / .55))
                roll(b, [p0.lerp(p1, .03 + .94 * t / m) + Z * .083 for t in range(m + 1)], .11 if j == rails - 1 else .08, .14 if j == rails - 1 else .08, seed=seed + i * 3 + j)
    return b


def shed(b, o, u, sl, nn, x0, x1, W, c, d=.045):
    """one board of a roof under thick snow: only its lower side and its sawn end can be seen"""
    P = lambda x, w, z: o + u * x + sl * w + nn * z
    b.quad([P(x0, 0, 0), P(x1, 0, 0), P(x1, W, 0), P(x0, W, 0)], [col(c, .45), col(c, .45), col(c, .75), col(c, .75)], -nn)
    b.quad([P(x0, W, 0), P(x1, W, 0), P(x1, W, d), P(x0, W, d)], [col(c, .95), col(c, .95), col(c, 1.2), col(c, 1.2)], sl)


def woodpile(q, s0, s1, e, h=1.35, depth=.55, seed=1, roof=True):
    b, f = Bag(), inn(q)
    y0 = q.foot(s0 / 2 + s1 / 2, e + .2) - .05
    P = lambda s, de, y: pt(q, s, e + de, y0 + y)
    u = (P(s1, 0, 0) - P(s0, 0, 0)).normalized()
    L = (P(s1, 0, 0) - P(s0, 0, 0)).length
    upile(b, P(s0, depth, -.05), u, f, L, h + .05, deep=depth, seed=seed, d=.29 if L < 3 else .32, cap=not roof)
    b.quad([P(s0, .1, -.4), P(s1, .1, -.4), P(s1, .1, 0), P(s0, .1, 0)], col('bark', .3), f)
    for s, t in ((s0, -1), (s1, 1)):
        p = P(s + t * .10, .02, 0)
        rbox(b, p, u, f, Z, (-.075, .075), (-.075, .075), (-.4, h + (.40 if roof else .14)), 'beam', r=.025, skip='D' + ('T' if roof else ''), tone=(1.1, 1.0, .6))
        rbox(b, P(s + t * .10, depth, 0), u, f, Z, (-.07, .07), (-.07, .07), (-.4, h + (.70 if roof else .14)), 'beam', r=.02, skip='DTB', tone=(1.1, .9, .6))
        rbeam(b, P(s + t * .185, .0, .25), P(s + t * .185, depth, h * .8), .05, .09, 'board', up=Z, r=.015, skip='F')
        if not roof:
            hat(b, p + Z * (h + .15), .12, .15, 7, seed)
    if roof:
        a, c = s0 - .38, s1 + .38
        g = lambda s, v, o=0.0: P(s, -.28 + v * (depth + .58), h + .40 + .34 * v + o)
        sl = (g(a, 0) - g(a, 1)).normalized()
        nn = u.cross(sl)
        nn = nn if nn.z > 0 else -nn
        W = (g(a, 0) - g(a, 1)).length
        m = round((c - a) / .23)
        LL = (g(c, 0) - g(a, 0)).length
        for i in range(m):                                                # boards down the roof, not all of one length
            x0, x1 = LL * i / m, LL * (i + 1) / m
            shed(b, g(a, 1), u, sl, nn, x0 + .006, x1 - .006, W + .05 * h2(i, seed) - .02, col('board', .70 + .4 * h2(i, seed + 3)))
        for v in (.12, .86):
            p0, p1 = g(a + .08, v, -.05), g(c - .08, v, -.05)
            rbeam(b, p0, p1, .09, .10, 'beam', up=nn, r=.02, skip='T')
        pillow(b, g(a, 1) + nn * .043, u, sl, nn, (0, LL), (.02, W - .01), .33, R=.20, nc=3, ns=6, over=.055, seed=seed, hang=.05, lump=.2)
        uicicles(b, g(a, 0, .01) + sl * .03, g(c, 0, .01) + sl * .03, max(6, round(LL / .42)), seed=seed + 2, lo=.08, hi=.42, k=4)
    k = SL.snow(s0 + .6, q.d(s0 + .6, e - .22))
    for i in range(3):                                                    # chips and one log that has rolled away
        s = s0 + .4 + (s1 - s0 - .8) * h2(i, seed + 60)
        p = pt(q, s, e - .17 - .08 * h2(i, 3), k + .05)
        d = (u + f * (.5 * h2(i, 9) - .25)).normalized()
        pipe(b, p, p + d * .30, .055, .05, col('bark', 1.1), 5)
        b.lathe([(.055, 0), (.0, .005)], 5, ['raw2', 'raw'], at=p, axis=-d)
    return b


def bank(q, s0, s1, e, h=.75, seed=1, rise=0.0):
    b, f = Bag(), inn(q)
    m = max(6, round((s1 - s0) / .42))
    G = []
    for i in range(m + 1):
        s = s0 + (s1 - s0) * i / m
        t = min(1.0, (s - s0) / 1.6 + .02, (s1 - s) / 1.6 + .02)
        a, c = noise(s * 1.3, seed) - .5, math.sin(s * 1.7 + seed)
        H = (h + rise * (s - s0) / (s1 - s0)) * (.35 + .65 * t) * (1 + .13 * c + .3 * a)
        de = .14 * a + .06 * c
        j = lambda k: .07 * (h2(i * 1.9, seed + k) - .5)
        R = [(.02, -.12), (.03 + de + j(1), .16 * H), (.07 + de + j(2), .34 * H), (.045 + de + j(3), .38 * H), (.11 + de + j(4), .64 * H), (.075 + de + j(5), .69 * H), (.12 + de + j(6), .92 * H), (.30 + de, 1.06 * H), (.80, .86 * H), (1.9, -.06)]
        if i in (0, m):
            R = [(x, -.14) for x, _ in R]
        G.append([pt(q, s, e + x, y + (SL.snow(s, q.d(s, e + x)) if x > 1.5 else q.foot(s, e + .3))) for x, y in R])
    lay = [('snow', 'broke', .8), ('snow', 'broke', .35), ('snow', 'rut', .3), ('snow', 'broke', .85), ('snow', 'rut', .4), ('snow', 'broke', .75), ('snow', 'rut', .3), ('snow', 'run', .6), ('snow', 'run', .4), ('snow', 'rut', .6)]
    b.sheet(G, lambda p, nn, i, j: col(mix(*lay[j]), .94 + .1 * h2(i, j)), up=Z + f * .6)
    for k in range(max(3, round((s1 - s0) / .8))):                        # broken blocks at its foot and on top
        s, r, a = s0 + .5 + (s1 - s0 - 1) * h2(k, seed + 1), .06 + .12 * h2(k, seed + 2) ** 1.5, 3 * h2(k, seed + 3)
        up = h2(k, seed + 5) > .68
        ee = e + (.45 + .3 * h2(k, 6) if up else -.02 - .17 * h2(k, seed + 4))
        t = min(1.0, (s - s0) / 1.6, (s1 - s) / 1.6)
        z = q.foot(s, e + .3) + (h + rise * (s - s0) / (s1 - s0)) * (.35 + .65 * t) * .92 if up else SL.snow(s, q.d(s, ee))
        u, v = V3((math.cos(a), math.sin(a), .25)).normalized(), V3((-math.sin(a), math.cos(a), .15))
        v = (v - u * v.dot(u)).normalized()
        rbox(b, pt(q, s, ee, z + r * .5), u, v, u.cross(v), (-r * 1.1, r * 1.1), (-r * .8, r * .8), (-r * .75, r * .75), mix('snow', 'rut', .5 * h2(k, 8)), r=r * .34, m='S', tone=(1, .95, .8), top=1.02, low=.9)
    return b


def trough(q, s, e, seed=1, l=2.1):
    b, f = Bag(), inn(q)
    y0 = q.foot(s, e + .3) - .02
    P = lambda a, de, y: pt(q, s + a, e + de, y0 + y)
    m = 8
    pr = [(.04, -.2), (-.055, .06), (-.075, .26), (-.03, .46), (.03, .575), (.10, .60), (.145, .57), (.16, .50)]
    G = [[P(-l / 2 + l * i / m, de + .022 * (h2(i, j + seed) - .5), y + .018 * (h2(i * 2, j) - .5)) for j, (de, y) in enumerate(pr)] for i in range(m + 1)]
    tone = [('bark2', .5), ('bark', .9), ('wood', 1.0), ('wood', 1.15), ('raw2', 1.05), ('raw', 1.0), ('raw2', .8), ('raw2', .45)]
    b.sheet(G, lambda p, nn, i, j: col(tone[j][0], tone[j][1] * (.86 + .28 * h2(i, j + 5))), up=f + Z * .4, m='T')
    bk = [(.52, .50), (.545, .58), (.60, .60), (.66, .56), (.68, .26), (.60, -.2)]
    b.sheet([[P(a, de, y) for de, y in bk] for a in (-l / 2, 0, l / 2)], lambda p, nn, i, j: col('raw2' if j < 3 else 'wood2', .9), up=Z, m='T')
    for a, t in ((-l / 2, 1), (l / 2, -1)):                               # the ends: rings of the tree, a crack
        E = [P(a, de, y) for de, y in pr[:6]] + [P(a, de, y) for de, y in bk[2:]]
        c = P(a, .30, .24)
        for r0, r1, k0, k1 in ((1, .72, .75, 1.0), (.72, .68, .55, .6), (.68, .40, 1.0, 1.1), (.40, .36, .6, .62), (.36, 0, 1.05, 1.2)):
            for i in range(len(E)):
                x, y = E[i], E[(i + 1) % len(E)]
                if r1:
                    b.quad([c.lerp(x, r0), c.lerp(y, r0), c.lerp(y, r1), c.lerp(x, r1)], [col('raw2', k0), col('raw2', k0), col('raw2', k1), col('raw2', k1)], Y * t)
                else:
                    b.tri([c.lerp(x, r0), c.lerp(y, r0), c], [col('raw2', k0), col('raw2', k0), col('raw2', k1)], Y * t)
    g = [-l / 2 + .05, -.55, -.1, .35, l / 2 - .05]
    for i in range(4):                                                    # the ice in it, in plates
        b.quad([P(g[i] + .008, .15, .53), P(g[i + 1] - .008, .15, .53), P(g[i + 1] - .008, .53, .545), P(g[i] + .008, .53, .545)], [mix('ice', 'broke2', .5 * h2(i, 1)), mix('ice', 'broke2', .3), 'ice', mix('ice', 'run', .6)], Z, 'S')
    b.quad([P(-l / 2 + .05, .15, .525), P(l / 2 - .05, .15, .525), P(l / 2 - .05, .53, .54), P(-l / 2 + .05, .53, .54)], 'broke2', Z, 'S')
    m = 6
    roll(b, [P(-l / 2 + .03 + (l - .06) * i / m, .60, .59) for i in range(m + 1)], .20, .22, seed=seed)
    roll(b, [P(-l / 2 + .05 + (l * .42) * i / 3, .085, .595) for i in range(4)], .13, .10, seed=seed + 4)
    rbox(b, P(.1, .72, 0), Y, f, Z, (-.11, .11), (-.11, .11), (-.3, 1.42), 'wood2', r=.035, skip='D', tone=(1, 1.05, .6))
    hat(b, P(.1, .72, 1.43), .19, .27, 9, seed)
    pipe(b, P(.1, .72, 1.03), P(.1, .24, .95), .055, .05, 'wood', 7, ends=True)
    roll(b, [P(.1, .60 - .32 * i / 3, 1.06 - .055 * i / 3) for i in range(4)], .10, .09, seed=seed + 2)
    for a, de, y, r, L in ((.1, .245, .93, .046, .40), (.055, .30, .93, .03, .26), (.14, .34, .94, .024, .16), (-.55, -.035, .43, .034, .34), (-.42, -.035, .42, .022, .18), (-.30, -.035, .43, .028, .24), (.45, -.035, .43, .024, .15), (.58, -.035, .43, .036, .31), (.80, -.035, .43, .024, .2)):
        icicle(b, P(a, de, y), L, r, 5)
    for i, a in enumerate((-.6, .62)):                                    # two stones it lies on, ice that ran over
        rbox(b, P(a, .1, 0), Y, f, Z, (-.2, .2), (0, .20), (-.3, .11), 'stone2', r=.05, skip='DF')
    return b


def barrel(q, s, e, r=.30, h=.78):
    b = Bag()
    c = pt(q, s, e, q.foot(s, e) - .06)
    n = 12
    W = lambda z: .84 + .17 * math.sin(math.pi * clamp(z)) ** .8
    st = lambda p, nn, i, j: col(mix('wood', 'board', h2(j, 3)), (.55, .85, 1.0, 1.05, 1.0)[i] * (.80 + .42 * h2(j, s)))
    b.lathe([(r * W(z), h * z) for z in (0, .25, .5, .75, 1.0)], n, st, at=c, flat=False)
    for z in (.12, .30, .72, .90):                                        # hoops with a round edge
        b.lathe([(r * W(z) + .017, h * (z - .030)), (r * W(z) + .017, h * (z + .022)), (r * W(z + .03), h * (z + .040))], n, [col('iron', .85), col('steel2', 1.1), col('iron', .8)], at=c)
    b.lathe([(r * W(1), h), (r * W(1) - .03, h + .004), (r * W(1) - .035, h - .05)], n, [col('raw2', 1.1), col('raw2', 1.0), col('wood2', .6)], at=c)
    hat(b, c + Z * h * 1.0, r * .92, .30, 12, round(s))
    b.lathe([(.05, 0), (.03, .03), (0, .035)], 6, 'raw2', at=c + inn(q) * r * 1.0 + Z * h * .5, axis=inn(q))
    return b


def skis(q, s, e, n=3, seed=1):
    b, f = Bag(), inn(q)
    for i in range(n):
        a = s + i * .24 + .08 * (h2(i, seed) - .5)
        c = ['coral', '2F5F6F', 'board', 'E8B84A', 'stone3'][int(5 * h2(i, seed + 2)) % 5]
        w, h, lean = .055, 1.35 + .25 * h2(i, seed + 3), .2 * (h2(i, seed + 4) - .5)
        y0 = q.foot(a, e)
        P = lambda y, x=0.0, o=0.0: pt(q, a + lean * y + x, e + .10 * y + .10 * max(0, y - h * .86) / (h * .14) - o, y0 + y)
        Y_ = (-.25, .35, h * .55, h * .86, h * .95, h)
        K = (1, .92, .86, 1.0, .82, .34)
        rows = [[P(y, -w * k, -.012), P(y, -w * k, 0), P(y, -w * k * .35, .012), P(y, w * k * .35, .012), P(y, w * k, 0), P(y, w * k, -.012)] for y, k in zip(Y_, K)]
        b.sheet(rows, lambda p, nn, r, j: col('cream', .9) if j in (2, 3) and r in (2, 3) else col(c, .7 if j in (0, 5) else 1.05), up=f, m='T')
        b.sheet([[P(y, -w * k, -.0125), P(y, w * k, -.0125)] for y, k in zip(Y_, K)], col('iron', .9), up=-f, m='T')
        rbox(b, P(h * .50), Y, f, Z, (-.05, .05), (0, .045), (-.09, .07), 'iron', r=.014, skip='F', tone=(1.4, 1.2, .7))
        b.quad([P(h * .50 - .03, -.058, .035), P(h * .50 - .03, .058, .035), P(h * .50 + .03, .058, .035), P(h * .50 + .03, -.058, .035)], 'gold', f)
        hat(b, P(h, 0, 0), .05, .06, 6, i)
        if i < n - 1:                                                    # a stick beside it: strap, basket
            p0, p1 = P(-.1, .12, .02), P(1.12, .13, .0)
            pipe(b, p0, p1, .012, .013, 'steel', 5)
            pipe(b, p1 - Z * .12, p1 + Z * .02, .022, .022, 'iron', 6, ends=True)
            b.lathe([(.06, -.004), (.065, .004), (.02, .012)], 7, 'iron', at=P(.10, .12, .018))
    return b


def ladder(q, s, e0, e1, h, w=.42):
    b = Bag()
    y0 = q.foot(s, e0)
    P = lambda a, u: pt(q, s + a, e0 + (e1 - e0) * u, y0 - .15 + (h + .15) * u)
    for a in (-w / 2, w / 2):
        pipe(b, P(a, 0), P(a, 1), .045, .036, lambda p, nn, i, j: col('board', 1.0 + .3 * nn.z), 7, ends=True)
    for i in range(1, 10):
        p0, p1 = P(-w / 2 - .04, i / 10), P(w / 2 + .04, i / 10)
        pipe(b, p0, p1, .024, .024, lambda p, nn, i_, j: col('raw2', .85 + .35 * nn.z), 6, ends=True)
        if h2(i, 7) > .35:
            roll(b, [p0.lerp(p1, t) + Z * .018 for t in (.18, .5, .82)], .055, .055, seed=i)
    return b


def string(mid, s, da, db, ya, yb, n=5, sag=.55, skew=0.0):
    b = Bag()
    P = lambda u: V3((-(da + (db - da) * u), -(s - mid + skew * (u - .5)), ya + (yb - ya) * u - sag * 4 * u * (1 - u)))
    L = (P(0) - P(1)).length
    m = 14
    for i in range(m):
        pipe(b, P(i / m), P((i + 1) / m), .019, .019, 'iron', 3)
    at = [(i + .7) / (n + .4) for i in range(n)]
    for i, u in enumerate(at):
        p = P(u)
        b.lathe([(.022, -.03), (.034, 0), (.022, .03)], 6, col('steel', .8), at=p, axis=P(u + .01) - P(u - .01))      # the clip on the wire
        ulantern(b, p - Z * .02, .85, seed=i, ph=.3 * h2(i, 5))
    for i, (u0, u1) in enumerate(zip([.02] + at, at + [.98])):            # snow has stayed on the wire here and there
        if h2(i, s) > .3:
            a, c = u0 + .25 * (u1 - u0), u0 + (.55 + .25 * h2(i, 3)) * (u1 - u0)
            roll(b, [P(a + (c - a) * k / 3) + Z * .012 for k in range(4)], .045, .055, seed=i)
    for u in (0, 1):
        b.lathe([(.03, -.02), (.05, .0), (.03, .02)], 6, 'iron', at=P(u), axis=P(.05) - P(0))
    del L
    return b


def masts(mid, s, e, h=6.3, n=4):
    b = Bag()
    for sd in (-1, 1):
        q = Side(mid, sd)
        d, y0 = q.d(s, e), q.foot(s, e)
        o = V3((-d, -(s - mid), 0))
        pipe(b, o + Z * (y0 - .5), o + Z * h, .125, .085, lambda p, nn, i, j: col(mix('wood', 'wood2', h2(j, sd)), .8 + .35 * h2(j * 1.7, 4)), 9)
        for z in (y0 + 1.3, h - .55):
            b.lathe([(.122, -.035), (.130, 0), (.118, .035)], 9, [col('iron', 1.1), col('steel2', 1.1), 'iron'], at=o + Z * z)
        hat(b, o + Z * (h + .0), .17, .28, 9, 3 + sd)
        p = o + Z * (h - .12)                                             # the arm the wire hangs from
        rbeam(b, p - X * sd * -.02 + Z * .02, p + X * sd * .34 + Z * .02, .07, .09, 'beam', r=.018, skip='F')
        rbeam(b, p - Z * .38, p + X * sd * .28 - Z * .02, .05, .06, 'beam', up=Y, r=.014, skip='FB')
        for i in range(3):                                                # snow blown against one side of it
            z = y0 + .7 + 1.5 * i + h2(i, sd)
            b.tri([o + Y * .11 + X * .05 + Z * z, o + Y * .11 - X * .05 + Z * (z + .1), o + Y * .10 + Z * (z + .7)], 'snow', Y, 'S')
        hat(b, o + Z * (y0 - .02), .36, .22, 9, 7)
    d = C.half_all(s) + e
    return b.add(string(mid, s, -d, d, h - .12, h - .12, n, .42))


def uridge(b, P, a, c, w, y1, y2, snow=.42, seed=1, ice=True):
    """a gable roof along the way: boards, a rafter at each end, thick snow with a rolled edge that sags between. P(s, across, up)"""
    for t in (-1.0, 1.0):
        e0, r0 = P(a, t * w, y1), P(a, 0, y2)
        sl = (e0 - r0).normalized()
        u = (P(c, t * w, y1) - e0).normalized()
        nn = u.cross(sl)
        nn = nn if nn.z > 0 else -nn
        W, L = (e0 - r0).length, (P(c, 0, y2) - r0).length
        m = max(3, round(L / .26))
        for i in range(m):
            x0, x1 = L * i / m, L * (i + 1) / m
            shed(b, r0, u, sl, nn, x0 + .006, x1 - .006, W + .06 * h2(i, seed + t) - .03, col('board', .62 + .42 * h2(i, seed + 3 + t)), .05)
    out = (P(a, 0, 0) - P(c, 0, 0)).normalized()
    for s, o in ((a, out), (c, -out)):                                    # wind boards along the edge of the gable
        for t in (-1.0, 1.0):
            A = [P(s, 0, y2 + .09) + o * .03, P(s, t * (w + .06), y1 + .07) + o * .03, P(s, t * (w + .06), y1 - .11) + o * .03, P(s, 0, y2 - .10) + o * .03]
            cc = col('board', .95 + .2 * h2(s, t))
            b.quad(A, [col(cc, 1.15), col(cc, 1.1), col(cc, .8), col(cc, .85)], o)
            b.quad([A[3], A[2], A[2] - o * .06, A[3] - o * .06], col(cc, .5), -Z)
            b.quad([A[0], A[1], A[1] - o * .06, A[0] - o * .06], col(cc, 1.2), Z)
    m = max(5, round((P(a, 0, 0) - P(c, 0, 0)).length / .55))
    k = (y2 - y1)
    sec = [(-w + .10, .045), (-w - .045, .02), (-w - .10, snow * .30), (-w * .93, snow * .74), (-w * .62, None), (0, None), (w * .62, None), (w * .93, snow * .74), (w + .10, snow * .30), (w + .045, .02), (w - .10, .045)]
    rf = lambda v: y1 + k * (1 - min(1, abs(v) / w)) - (0 if abs(v) <= w else 0)
    G = []
    for i in range(m + 1):
        s = a - .05 + (c - a + .10) * i / m
        end = .55 if i in (0, m) else 1
        r = []
        for j, (v, z) in enumerate(sec):
            g = .8 + .42 * noise(s * .9 + seed, j * .7)
            z = snow * (1.0 if j == 5 else 1.04) if z is None else z
            r.append(P(s, v * (1 + .035 * (noise(s * 1.6, seed + (j > 5)) - .5) * (abs(v) > w * .9)), rf(v) + (.05 if abs(v) < w else 0) + z * (g if z > .05 else 1) * (end if z > .05 else 1)))
        G.append(r)
    mid = P((a + c) / 2, 0, y1)
    b.sheet(G, lambda p, nn, i, j: mix('snow', 'broke', .5) if j in (0, 1, 9, 10) else mix('snow', 'rut', .5) if j in (2, 8) else mix('snow', 'run', .7 * h2(i, j)), up=Z)
    for i, o in ((0, G[0][5] - G[1][5]), (-1, G[-1][5] - G[-2][5])):
        q_ = [p for p in G[i]]
        c_ = (P(a if i == 0 else c, 0, y2 + .10))
        for p, r in zip(q_, q_[1:]):
            b.tri([p, r, c_], [mix('snow', 'rut', .55)] * 3, o + Z * .1, 'S')
    if ice:
        for t in (-1.0, 1.0):
            uicicles(b, P(a, t * (w + .05), y1 + .04), P(c, t * (w + .05), y1 + .04), max(4, round((P(a, 0, 0) - P(c, 0, 0)).length / .40)), seed=seed + round(t) + 3, lo=.08, hi=.55, k=4)
    del mid
    return b


def gate(q0, s, el, er, h=5.72, seed=1):
    b, mid = Bag(), q0.mid
    dl, dr = -(C.half_all(s) + el), C.half_all(s) + er
    P = lambda d, y, a=0.0: V3((-d, -(s - mid + a), y))
    for d, sd in ((dl, -1), (dr, 1)):
        y0 = SL.snow(s, d)
        o = P(d, y0)
        for i, (z0, z1, k) in enumerate(((-.9, -.02, .40), (-.02, .28, .36), (.28, .55, .33))):      # a foot of dressed stones, two in a course
            for j in (-1, 1):
                sp = .04 * (h2(i, seed) - .5) * 2
                a, c = (-.42, sp - .008) if j < 0 else (sp + .008, .42)
                rbox(b, o, X, Y, Z, (-k, k), (a, c), (z0 + .008, z1 - .008), col(mix('stone', 'stone3' if h2(i, j) > .4 else 'stone2', .7), .8 + .3 * h2(i * 3, j + sd)), r=.05, skip='D' + ('R' if j < 0 else 'L') * 0, tone=(1, .95, .55), top=1.2)
        pillow(b, o + Z * .54, X, Y, Z, (-.33, .33), (-.42, .42), .22, R=.14, nc=3, ns=1, over=.05, seed=seed + sd, hang=.04)
        for a in (-.2, .2):
            rbeam(b, P(d, y0 + .5, a), P(d, h + .36, a), .29, .29, col('wood' if a < 0 else 'wood2', 1.05), up=Y, r=.045, skip='FB', tone=(1, 1, .9), grad=.12)
        for z in (y0 + 1.5, h - 2.3):                                     # iron bands round the pair, bolts
            rbox(b, P(d, z), X, Y, Z, (-.165, .165), (-.365, .365), (-.05, .05), 'iron', r=.014, skip='TD', tone=(1.2, 1.2, .8))
            for a in (-.2, .2):
                b.lathe([(.035, 0), (.025, .02), (0, .024)], 6, 'steel', at=P(d, z, a) - X * -sd * .165, axis=X * sd)
        B = [P(d - sd * .10, h - 1.42), P(d - sd * .29, h - .94), P(d - sd * .66, h - .44), P(d - sd * 1.40, h + .02)]      # a curved brace
        for p, r in zip(B, B[1:]):
            t = (r - p).normalized() * .05
            rbeam(b, p - t, r + t, .19, .20, 'board', up=Y, r=.035, skip='FB')
        rbeam(b, P(d, h - 1.5, -.48), P(d, h - 1.5, .48), .20, .20, 'board', r=.035)
        for a in (-.52, .52):
            hat(b, P(d, h - 1.41, a * .85), .13, .12, 7, 2)
    rbeam(b, P(dl - .78, h + .16), P(dr + .78, h + .16), .34, .34, col('board', .95), r=.05, tone=(1, 1, .7))
    roll(b, [P(dl - .7 + (dr - dl + 1.4) * i / 16, h + .325, -.12) for i in range(17)], .16, .08, seed=seed)
    for i in range(7):                                                    # rafters with sawn ends
        d = dl + (dr - dl) * (.06 + .88 * i / 6)
        rbeam(b, P(d, h + .43, -1.02), P(d, h + .43, 1.02), .14, .16, 'wood2', r=.025, tone=(1, 1, .6))
    a, c, w, y1, y2 = dl - 1.25, dr + 1.25, 1.2, h + .52, h + 1.45
    PR = lambda d, v, y: P(d, y, v)
    # under the roof: long boards he sees as he rides through; at the eaves the ends of the shingles
    for t in (-1.0, 1.0):
        e0, r0 = PR(a, t * w, y1), PR(a, 0, y2)
        sl, L = e0 - r0, c - a
        nd = -(X * -1).cross(sl.normalized())
        nd = nd if nd.z < 0 else -nd
        b.quad([e0, PR(c, t * w, y1), PR(c, 0, y2), r0], col('log2', .35), nd)
        for i in range(5):
            f0, f1 = i / 5 + .012, (i + 1) / 5 - .012
            for j in range(3):
                x0, x1 = a + L * j / 3 + .01, a + L * (j + 1) / 3 - .01
                q = [PR(x, 0, 0) for x in (x0, x1)]
                A = [PR(x0, t * w * f0, y2 + (y1 - y2) * f0), PR(x1, t * w * f0, y2 + (y1 - y2) * f0), PR(x1, t * w * f1, y2 + (y1 - y2) * f1), PR(x0, t * w * f1, y2 + (y1 - y2) * f1)]
                b.quad([p + nd * .012 for p in A], col('board2', .62 + .4 * h2(i * 3 + j, seed + t)), nd)
        m = round(L / .24)
        for i in range(m):
            x0, x1, k = a + L * i / m + .008, a + L * (i + 1) / m - .008, .06 * h2(i, seed + t)
            z = y1 - .05 - .5 * k
            cc = col(mix('board', 'steel2', .3 * h2(i, 3)), .75 + .45 * h2(i, seed + 7 + t))
            b.quad([PR(x0, t * (w + .05 + k), z), PR(x1, t * (w + .05 + k), z), PR(x1, t * (w + .02 + k), z + .17), PR(x0, t * (w + .02 + k), z + .17)], [col(cc, .85), col(cc, .85), col(cc, 1.15), col(cc, 1.15)], Y * -t + Z * .1)
            b.quad([PR(x0, t * (w + .05 + k), z), PR(x1, t * (w + .05 + k), z), PR(x1, t * (w - .22), z + .16), PR(x0, t * (w - .22), z + .16)], col(cc, .45), -Z)
    snow = .44
    m = 24
    sec = [(-w + .06, y1 + .10), (-w - .06, y1 + .07), (-w - .13, y1 + .20), (-w - .02, y1 + .44), (-w * .74, y1 + .66), (-w * .35, y2 + .17), (0, y2 + snow), (w * .35, y2 + .17), (w * .74, y1 + .66), (w + .02, y1 + .44), (w + .13, y1 + .20), (w + .06, y1 + .07), (w - .06, y1 + .10)]
    G = []
    for i in range(m + 1):
        d = a - .08 + (c - a + .16) * i / m
        end = 1 if 0 < i < m else 0
        G.append([PR(d, v * (1 + .05 * (noise(d * .9, seed + (j > 6)) - .5) * (abs(v) > w * .9)), y + (.20 * (noise(d * .55 + seed, j * .5) - .5) if 2 < j < 10 else 0) - (0 if end or not 2 < j < 10 else .12)) for j, (v, y) in enumerate(sec)])
    b.sheet(G, lambda p, nn, i, j: mix('snow', 'broke', .5) if j in (0, 1, 11, 12) else mix('snow', 'rut', .5) if j in (2, 10) else mix('snow', 'run', .7 * h2(i, j)), up=Z)
    for i, dd, sg in ((0, a, 1), (-1, c, -1)):
        cc = PR(dd, 0, y2 - .1)
        for p, r in zip(G[i], G[i][1:]):
            b.tri([p, r, cc], [mix('snow', 'rut', .55)] * 3, X * sg + Z * .1, 'S')
        n = X * sg
        m_ = 8                                                            # boards in the gable, a wind board along its edge
        for j in range(m_):
            v0, v1 = -w + 2 * w * j / m_, -w + 2 * w * (j + 1) / m_
            f = lambda v: y1 + (y2 - y1) * (1 - abs(v) / w)
            b.quad([PR(dd, v0 + .008, y1), PR(dd, v1 - .008, y1), PR(dd, v1 - .008, f(v1)), PR(dd, v0 + .008, f(v0))], col('wood2', .75 + .5 * h2(j, seed)), n)
            b.quad([PR(dd, v0, y1) - n * .03, PR(dd, v1, y1) - n * .03, PR(dd, v1, f(v1)) - n * .03, PR(dd, v0, f(v0)) - n * .03], col('log2', .5), -n)
        for t in (-1, 1):
            rbeam(b, PR(dd, 0, y2 + .02) + n * .03, PR(dd, t * (w + .08), y1 - .06) + n * .03, .07, .20, 'board', up=Z, r=.022, skip='F')
    for t in (-1.0, 1.0):
        uicicles(b, PR(a, t * (w + .06), y1 + .08), PR(c, t * (w + .06), y1 + .08), 24 if t < 0 else 12, seed=seed + 5 + round(t), lo=.10, hi=.85, k=4)
    for d in (dl * .52, dr * .52):
        pipe(b, P(d, h + .02), P(d, h - .06), .018, .018, 'iron', 5)
        rbox(b, P(d, h), X, Y, Z, (-.07, .07), (-.07, .07), (-.02, .012), 'iron', r=.01, skip='T')
        ulantern(b, P(d, h - .02), 1.0, seed=3)
    return b


def stadel(q, s0, s1, e, h=2.0, depth=2.3, seed=1, rise=.75):
    b, f = Bag(), inn(q)
    y0 = min(q.foot(s0 + .5, e + .4), q.foot(s1 - .5, e + .4)) - .02
    P = lambda s, v, y: pt(q, s, e + v, y0 + y)
    u = (P(s1, 0, 0) - P(s0, 0, 0)).normalized()
    L = (P(s1, 0, 0) - P(s0, 0, 0)).length
    n = u.cross(Z)
    n = n if n.dot(f) > 0 else -n
    A, D = P(s0, 0, 0), P(s1, 0, 0)
    F = .34
    for k, (o, d, m, l) in enumerate(((A, u, n, L), (A - n * depth, n, -u, depth), (D, -n, u, depth))):
        stones(b, o + m * .02, d, m, (-.02, l + .02), (-.25, F), ('stone', 'stone2'), seed=seed + k, w=(.34, .7), h=.28, d=.05, gap=.03)
        b.quad([o + m * .02 - Z * 1.0, o + m * .02 + d * l - Z * 1.0, o + m * .02 + d * l - Z * .25, o + m * .02 - Z * .25], col('stone2', .5), m)
        ulogs(b, o, d, m, F + .02, h, lambda z: (0, l), .26, 'log', seed=seed + k * 3, top=.95, d=.075, cut=4)
        roll(b, [o + d * (.05 + (l - .1) * i / 4) + m * .07 + Z * (F - .005) for i in range(5)], .13, .09, seed=seed + k)
    for p, d in ((A, -u), (D, u)):
        heads(b, p, d, n, F + .02, h, .26, 'log', seed=seed, out=.20, w=.13)
    for s, m in ((s0, -u), (s1, u)):                                       # the gables: upright boards with gaps, a small hatch
        k = 9
        for i in range(k):
            v0, v1 = depth * i / k, depth * (i + 1) / k
            top = lambda v: h + rise * (1 - abs(v - depth / 2) / (depth / 2))
            b.quad([P(s, v0 + .01, h - .06) + m * .05, P(s, v1 - .01, h - .06) + m * .05, P(s, v1 - .01, top(v1)) + m * .05, P(s, v0 + .01, top(v0)) + m * .05], [col('board', .55 + .4 * h2(i, seed))] * 2 + [col('board', .8 + .45 * h2(i, seed))] * 2, m)
        b.tri([P(s, 0, h - .02) + m * .02, P(s, depth, h - .02) + m * .02, P(s, depth / 2, h + rise) + m * .02], col('log2', .3), m)
        b.quad([P(s, 0, h - .06) + m * .02, P(s, depth, h - .06) + m * .02, P(s, depth, h - .02) + m * .02, P(s, 0, h - .02) + m * .02], col('log2', .3), m)
        rbox(b, P(s, depth / 2, h + rise * .30) + m * .05, n, m, Z, (-.17, .17), (0, .035), (-.16, .16), col('log2', .5), r=.015, skip='F')
    c = A + u * L / 2
    t = h - .28
    b.quad([c + u * x + n * .085 + Z * z for x, z in ((-.45, .40), (.45, .40), (.45, t), (-.45, t))], col('log2', .35), n)
    for i in range(5):                                                    # the door of boards, a cross bar, hinges, a wooden latch
        rbox(b, c, u, n, Z, (-.45 + .18 * i + .005, -.45 + .18 * (i + 1) - .005), (.07, .112 + .008 * (i % 2)), (.40, t), col('board', .82 + .4 * h2(i, seed)), r=.013, skip='FTD', grad=.18)
    for x in (-.50, .50):
        rbox(b, c, u, n, Z, (x - .06, x + .06), (.05, .15), (.36, t + .04), 'beam', r=.022, skip='FD')
    rbox(b, c, u, n, Z, (-.66, .66), (.05, .17), (t + .02, t + .17), 'beam', r=.03, skip='F')
    roll(b, [c + u * x + n * .12 + Z * (t + .165) for x in (-.6, -.2, .2, .6)], .13, .10, seed=seed)
    rbeam(b, c - u * .40 + n * .14 + Z * .62, c + u * .40 + n * .14 + Z * (t - .22), .04, .10, 'wood', up=n, r=.014)
    for z in (.62, t - .20):
        rbox(b, c, u, n, Z, (-.44, -.02), (.12, .135), (z - .03, z + .03), 'iron', r=.01, skip='F', tone=(1.3, 1.3, .8))
    uridge(b, lambda s, v, y: P(s, depth / 2 + v, y), s0 - .45, s1 + .45, depth / 2 + .42, h - .17, h + rise + .06, .44, seed)
    for v in (0.0, depth):                                                # the beams under the eaves
        rbeam(b, P(s0 - .42, v, h - .02), P(s1 + .42, v, h - .02), .15, .16, 'log', r=.03, skip='T')
    rbeam(b, P(s0 - .44, depth / 2, h + rise - .10), P(s1 + .44, depth / 2, h + rise - .10), .15, .16, 'log', r=.03, skip='T')
    return b


def rack(q, s0, s1, e, h=2.7, seed=1):
    b = Bag()
    n = max(1, round((s1 - s0) / 2.0))
    X_ = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    at = lambda s, v, y: pt(q, s, e + v, q.foot(s, e) + y)
    for i, s in enumerate(X_):
        rbeam(b, at(s, 0, -.4), at(s, 0, h), .18, .18, 'wood2', up=Y, r=.03, skip='FB', tone=(1, 1.05, .8))
        pipe(b, at(s, 1.0, -.3), at(s, .08, h * .72), .06, .05, 'wood', 6)
        hat(b, at(s, .02, .02), .22, .16, 8, i)
        for z in (.8, 1.9):
            b.lathe([(.03, 0), (.02, .03), (0, .035)], 5, 'raw2', at=at(s, -.09, z), axis=inn(q))
    k = 6
    for j in range(k):
        y = .42 + (h - .72) * j / (k - 1)
        for i in range(n):
            o = -.13 - .05 * (i % 2)
            p0, p1 = at(X_[i] - .18, o, y + .08 * (h2(i, j + seed) - .5)), at(X_[i + 1] + .18, o, y + .08 * (h2(i, j + seed + 5) - .5))
            pipe(b, p0, p1, .052, .044, lambda p, nn, a, c: col(mix('wood', 'board', h2(i, j)), .85 + .3 * nn.z), 5)
            b.lathe([(.044, 0), (0, .003)], 5, ['raw2', 'raw'], at=p1, axis=p1 - p0)
            b.lathe([(.052, 0), (0, .003)], 5, ['raw2', 'raw'], at=p0, axis=p0 - p1)
            a, c = (.03, .97) if h2(i, j + 9) > .4 else (.08, .60)
            roll(b, [p0.lerp(p1, a + (c - a) * t / 3) + Z * .036 for t in range(4)], .095, .10, seed=seed + i + j * 3)
    uridge(b, lambda s, v, y: at(s, v, y), s0 - .35, s1 + .35, .46, h - .05, h + .20, .30, seed, ice=True)
    return b


NEW = dict(wall=wall, cross_fence=cross_fence, plank_fence=plank_fence, woodpile=woodpile, bank=bank, trough=trough, barrel=barrel, skis=skis, ladder=ladder, string=string, masts=masts, gate=gate, stadel=stadel, rack=rack)


def make(out, count=False):
    nodes, tot = [], [0, 0, 0]
    for ci, (s0, s1, L) in enumerate(PLAN['STREET']):
        mid = (s0 + s1) / 2
        S, said, num = SL.Straight(s=mid), [], []
        for lv in (0, 1, 2):
            bag = {}
            for i, (kind, sd, s, *a) in enumerate(L):
                o, f = dict(PLAN['MORE'].get((kind, s), {})), (NEW if lv == 0 else vars(B0))[kind]
                if 'seed' in inspect.signature(f).parameters:
                    o['seed'] = 11 * ci + i + 3
                if lv:
                    o['far'] = lv == 2
                m = f(mid, s, *a, **o) if kind in ('string', 'masts') else f(Side(mid, sd or 1), s, *a, **o)
                m = meshes(trim(m)) if lv == 0 else m
                for k, q in m:
                    bag.setdefault(k, []).append(q)
                if lv < 2 and not count:
                    ck = SL.check(S, np.concatenate([S.bend(q)[0] for _, q in m]), s0 - 5, s1 + 8)
                    if lv == 0:
                        said.append([kind, sd, s, sum(len(q[3]) for _, q in m), ck])
                    else:
                        said[i] += [sum(len(q[3]) for _, q in m), ck]
                elif lv == 0:
                    said.append([kind, sum(len(q[3]) for _, q in m)])
            mesh = [(k, SL.M.join(bag[k]) if lv == 0 else SL.stone.tidy(SL.M.join(bag[k]))) for k in (THING, SNOW, GLOW) if k in bag]
            mesh = [(k, S.bend(q)) for k, q in mesh]
            if lv == 0:
                import hu_seen
                mesh = hu_seen.drop_mesh(mesh, 'st_%d' % (ci + 1))                # (without the faces that no lens ever sees)
            num.append(SL.tris(mesh))
            tot[lv] += num[-1]
            nodes.append(dict(name='st_%d%s' % (ci + 1, '' if lv == 0 else '_LOD%d' % lv), mesh=mesh))
        print('CHUNK', ci + 1, s0, s1, num)
        for x in said:
            print('   ', *x)
    print('ALL', tot)
    if not count:
        SL.write(out, nodes)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['']
    make(a[0], bool(os.environ.get('COUNT')) or not a[0])
