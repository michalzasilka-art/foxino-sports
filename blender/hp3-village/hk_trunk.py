"""node trunk: the fallen giant over the river (jumps q4 rail). (d, s, z) from s 370.5; its top is worn smooth and is exactly the ridden line; roots torn out at the lower end."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402
import hk_house as H  # noqa: E402

CR = H.CR
S0 = 370.5


def horn(b, p, d, l, r, bend, co, n=5, seg=2, tip=.25, snow=0, m='T'):
    """a branch or a root: from p along d, l long, r thick, bent by the vector bend"""
    p, d, bend = V3(p), V3(d).normalized(), V3(bend)
    C = [p + d * l * t + bend * t * t for t in [i / seg for i in range(seg + 1)]]
    rows = []
    for i, c in enumerate(C):
        t = (C[min(i + 1, seg)] - C[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized() if abs(t.z) > .95 else t.cross(Z).normalized()
        w = u.cross(t)
        q = r * (1 + (tip - 1) * i / seg)
        rows.append([c + (u * math.cos(math.tau * k / n) + w * math.sin(math.tau * k / n)) * q for k in range(n)])
    f = (lambda p_, nn, i, j: col(mix(co[0], co[1], h2(i + p.x * 3, j + p.y)), .75 + .4 * max(0, nn.z)))
    b.sheet(rows, f, up=None, m=m, close=True)
    e = rows[-1]
    for k in range(1, n - 1):                                                                         # the broken end: light wood
        b.tri([e[0], e[k], e[k + 1]], [col('raw', .75)] * 3, C[-1] - C[-2])
    if snow:                                                                                          # snow lies along its upper side
        w, S = r * .85, []
        for i, c in enumerate(C):
            t = (C[min(i + 1, seg)] - C[max(i - 1, 0)]).normalized()
            u = t.cross(Z).normalized()
            q = r * (1 + (tip - 1) * i / seg)
            S.append([c + u * q * .9 + Z * q * .35, c + Z * (q + snow * (1 - .4 * i / seg)), c - u * q * .9 + Z * q * .35])
        b.sheet(S, 'snow')


def trunk(q=0):
    y0 = CR.y(S0)
    R = CR.jump('q4')['rail']
    a, e = R['s0'] - S0, R['s1'] - S0
    top = lambda s: R['y0'] + (R['y1'] - R['y0']) * (s - a) / (e - a) - y0
    G = lambda s, d: CR.ground(S0 + s, d) - y0
    b = Bag()
    s0, s1 = a - .45, e + .35
    n = 10 if not q else 4
    rad = lambda s: .98 + .22 * sst(a, e, s) + .20 * sst(e - 4, e, s)
    w = .30                                                                                           # half of the worn strip
    top_, L, B_, cut = [], ([], []), [], []
    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        r, t = rad(s), top(s)
        c = t - math.sqrt(r * r - w * w)
        P = lambda deg, k=1.0, o=0.0: V3(((r * k + o) * math.sin(math.radians(deg)), s, c + (r * k + o) * math.cos(math.radians(deg))))
        ww = w * (.85 + .4 * h2(i, 1))
        top_.append([V3((-w - .06, s, t - .02)), V3((-w * .5, s, t)), V3((w * .5, s, t)), V3((w + .06, s, t - .02))] if not q else [V3((-w - .06, s, t - .02)), V3((0, s, t)), V3((w + .06, s, t - .02))])
        ed_ = []
        for k, sd in enumerate((-1, 1)):
            z = (34 + 16 * h2(i * 1.3 + 2, sd + 4) + (14 if i % 3 == 1 else 0)) if not q else 52                                # how far down the snow reaches, ragged
            ed_.append(z)
            L[k].append([V3((sd * ww, s, t - .004)), V3((sd * (ww + .14), s, t - .002)), P(sd * z * .86, 1, .09), P(sd * z, 1, -.02)] if not q else [V3((sd * ww, s, t - .004)), P(sd * 44, 1, .10), P(sd * z, 1, .01)])
        A = (24, 58, 88, 122, 180, 238, 272, 302, 336) if not q else (40, 105, 180, 255, 320)
        cut.append(ed_)
        DEG = A
        cov = lambda d: (d < ed_[1] + 4) if d < 180 else (360 - d < ed_[0] + 4)                         # under the snow the bark steps back
        B_.append([P(d, .93 if cov(d) else 1 + .08 * (noise(d * .06, s * .5) - .5) + (.02 if j % 2 else -.03)) for j, d in enumerate(A)])
    wood = lambda p, nn, i, j: col(mix('raw2', 'wood', .25 + .5 * h2(i, j)), 1.05 if 0 < j < 3 and nn.z > .97 else .75)
    bark = lambda p, nn, i, j: col(mix('8A6650', '5E4336', h2(i * .7, j * 1.9)), (1.25 if j % 2 else .72) * (.85 + .4 * h2(i, j + 7)))
    b.sheet(top_, wood, m='T')
    for k, sd in enumerate((-1, 1)):
        b.sheet(L[k], 'snow', up=(sd * .5, 0, 1))
    b.sheet(B_, bark, up=(0, 0, -1), m='T')
    # the upper end: broken off, splinters of light wood; it lies on a rock in the snow
    for i, nn in ((0, -1), (n, 1)):
        ring = [L[1][i][0], L[1][i][-1]] + [v for v, d in zip(B_[i], A) if cut[i][1] + 5 < d < 355 - cut[i][0]] + [L[0][i][-1], L[0][i][0]]
        r = rad(s0 if nn < 0 else s1)
        c = V3((0, (s0 if nn < 0 else s1) + nn * .05, top(s0 if nn < 0 else s1) - r))
        for k in range(len(ring)):
            b.tri([ring[k], ring[(k + 1) % len(ring)], c], [col('bark', .7), col('bark', .7), col('raw', .8) if nn < 0 else col('bark2', .5)], (0, nn, 0))
    r = rad(a)
    c = V3((0, s0, top(s0) - r))
    if not q:
        for k in range(6):
            g = math.tau * (k + .3) / 6
            o = V3((math.sin(g), 0, math.cos(g)))
            if o.z > .6:
                continue
            p = c + o * r * .62
            t = o.cross(Y)
            l = .35 + .5 * h2(k, 3)
            for sg in (-1, 1):
                b.tri([p - t * .20, p + t * .20, p + V3((0, -l, .05))] if sg > 0 else [p - t * .20 + o * .12, p + t * .20 + o * .12, p + V3((0, -l, .05))], [col('raw2', .9), col('raw2', .9), 'raw'], o * -sg)
    m = 7 if not q else 5
    base, mid, hi = [], [], []
    x0 = V3((0, s0 + 1.35, 0))
    zu = top(s0 + 1.35) - 2 * r
    for k in range(m):
        g = math.tau * k / m
        o = V3((math.cos(g), math.sin(g), 0))
        j = .85 + .35 * h2(k, 12)
        p = x0 + o * V3((2.1, 1.75, 0)).length * .86 * j
        base.append(V3((p.x, p.y, min(G(p.y, p.x), top(s0) - 3.0) - .8)))
        u = x0 + o * 1.45 * j
        mid.append(V3((u.x, u.y, zu - 1.1 + .5 * h2(k, 13))))
        v = x0 + o * 1.0 * j
        hi.append(V3((v.x, v.y, zu + .30 + .25 * abs(o.x))))
    for A, B, mt, c0, c1 in ((base, mid, 'T', 'rock2', 'rock'), (mid, hi, 'S', 'snow', 'snow')):
        for k in range(m):
            j = (k + 1) % m
            o = (A[k] + A[j]) / 2 - x0
            o.z = .5 if mt == 'T' else 1.4
            t = .85 + .4 * h2(k, 14)
            b.quad([A[k], A[j], B[j], B[k]], [col(c0, t) if mt == 'T' else c0] * 2 + [col(c1, t * 1.15) if mt == 'T' else c1] * 2, o, mt)
    # roots, torn out of the ground: they spread to the sides and down, none higher than half a metre under the ridden top
    rc = V3((0, e + .1, top(e) - rad(e)))
    RO = [(-1.0, .10, .22, 2.6, .36), (-.9, .75, -.05, 2.0, .30), (1.0, .05, .16, 2.7, .38), (.85, .8, .0, 2.0, .30), (-.95, -.6, .05, 2.1, .30), (.95, -.65, .10, 2.0, .28)]
    for k, (x, y, z, l, rr) in enumerate(RO if not q else RO[::2]):
        d = V3((x, y, z)).normalized()
        p = rc + V3((d.x * rad(e) * .75, -.25, d.z * rad(e) * .6))
        horn(b, p, d, l * .72, rr, V3((x * .15, .10 - y * .5, -.75 - .3 * h2(k, 21))), ('7C5A48', 'bark'), n=4 if not q else 3, seg=2, tip=.25, snow=.10 if not q else 0)
    if not q:
        # broken branches, only on the sides and below the snow
        for s, sd, l, rr, uz, fw in ((-9.6, 1, 1.0, .15, .10, .4), (-7.2, -1, 1.5, .17, -.05, .35), (-4.6, 1, 1.9, .19, .05, .5), (-2.0, -1, .7, .18, .15, .2), (.6, -1, 2.0, .20, -.10, .5), (2.8, 1, .9, .21, .10, .3), (5.4, 1, 1.7, .20, -.15, .5)):
            r = rad(s)
            ang = math.radians(88)
            p = V3((sd * r * .86 * math.sin(ang), s, top(s) - r + r * .86 * math.cos(ang)))
            horn(b, p, V3((sd, -fw, uz)), l * 1.15, rr * 1.15, V3((0, 0, 0)), ('7C5A48', 'bark'), n=4, seg=1, tip=.5, snow=.12)
        for k in range(36):                                                                           # long cracks in the bark
            i = int(h2(k, 41) * (n - 1.01))
            j = (1, 6, 1, 6, 0, 7, 1, 6, 2, 5)[k % 10]
            u0, u1, v = .1 + .3 * h2(k, 42), .75 + .25 * h2(k, 43), .15 + .7 * h2(k, 44)
            sv = 1 if j < 4 else 0
            if min(DEG[j], 360 - DEG[j + 1]) < max(cut[i][sv], cut[i + 1][sv]) - 8:
                continue
            at = lambda u, w_: B_[i][j].lerp(B_[i][j + 1], w_).lerp(B_[i + 1][j].lerp(B_[i + 1][j + 1], w_), u)
            nn = (at(.5, v) - V3((0, at(.5, v).y, top(at(.5, v).y) - 1.05))).normalized()
            b.tri([at(u0, v - .06) + nn * (.02 + .0012 * k), at(u0 + .05, v + .06) + nn * .03, at(u1, v + .12 * (h2(k, 45) - .5)) + nn * .03], col('bark2', .55), nn)
        for k in range(5):                                                                            # ice hangs from it over the river
            s = -7.6 + 3.0 * k + .8 * h2(k, 31)
            x = .55 * (h2(k, 32) - .5)
            r = rad(s)
            z = top(s) - 2 * r + .05
            l = .45 + .75 * h2(k, 33)
            Q = [V3((x + .07 * math.cos(g), s + .07 * math.sin(g), z)) for g in (0, 2.1, 4.2)]
            for j in range(3):
                b.tri([Q[j], Q[(j + 1) % 3], (x, s, z - l)], ['broke2', 'broke2', 'ice'], (Q[j] + Q[(j + 1) % 3]) / 2 - V3((x, s, z)))
        b.shade(reach=.5, k=.35)
    return b.turned()


def pieces():
    S = [-60, -40, -30, -24, -20, -18] + [-16 + i for i in range(33)] + [18, 20, 24, 30, 40, 60]
    D = [-60, -40, -30] + [-24 + 2 * i for i in range(25)] + [30, 40, 60]
    y0 = CR.y(S0)
    return {'trunk': dict(levels=[trunk(0), trunk(1)], hill=dict(s=S, d=D, z=[[round(CR.ground(S0 + s, d) - y0, 2) for d in D] for s in S]))}
