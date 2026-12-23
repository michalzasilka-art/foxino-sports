"""node railway: (d, s, z) from s 816, d 0, the slope's height there. Stone walls from the tunnel mouth on his left (d -26) to where the hill falls under the track (d 31); from there a viaduct over the valley on his right.
The code's hill has a slit there as deep as the mountain is high (33 m at d -90): the snow over the tunnel closes it."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402
import hk_house as H  # noqa: E402

DM, DV, DA, DE = -26.0, 31.0, 45.0, 112.0                                        # the tunnel mouth, the viaduct begins, its first arch, its end
CR = H.CR


def st(i, j, k=1.0):
    return col(mix('stone', 'stone2' if h2(i, j) < .5 else 'stone3', .25 + .5 * h2(i * 3, j + 5)), k)


def railway(q=0):
    y0 = H.C_Y(816)
    G = lambda s, d: CR.ground(816 + s, d) - y0
    fl, rt = 167.6 - y0, H.C['moments']['train']['rail'] - y0
    b = Bag()
    track(b, q, fl, rt)
    for side in (-1, 1):
        wall(b, q, G, fl, side)
    mouth(b, q, G, fl)
    viaduct(b, q, G, fl)
    return b.turned()


def hill():
    S = [-60, -40, -25, -15, -10, -8, -6.5, -5.6, -5.1, -4.9, -4.4, -4.0, -3.8, -3.7, 0, 3.7, 3.8, 4.0, 4.4, 4.9, 5.1, 5.6, 6.5, 8, 10, 15, 25, 40, 60]
    D = [-140, -120, -105, -100, -97, -94] + [-92 + 4 * i for i in range(60)]
    y0 = H.C_Y(816)
    return dict(s=S, d=D, z=[[round(CR.ground(816 + s, d) - y0, 2) for d in D] for s in S])


def track(b, q, fl, rt):
    a = DM - 16
    for e in (-.72, .72):
        for dx, n in ((-.05, -Y), (.05, Y)):
            b.quad([(a, e + dx, rt - .20), (DE, e + dx, rt - .20), (DE, e + dx, rt), (a, e + dx, rt)], 'iron', n)
        b.quad([(a, e - .05, rt), (DE, e - .05, rt), (DE, e + .05, rt), (a, e + .05, rt)], col('steel', 1.25), Z)
    for sd in (-1, 1):
        b.quad([(a, sd * .09, rt - .24), (DE, sd * .09, rt - .24), (DE, sd * .06, rt + .02), (a, sd * .06, rt + .02)], 'iron', Y * sd)
    R = lambda p, r, c: b.quad([(p, -.06, rt + .02), (r, -.06, rt + .02), (r, .06, rt + .02), (p, .06, rt + .02)], c, Z)
    if q:
        R(a, DE, 'steel2')
        return
    R(a, -14, 'steel2')
    R(18, DE, 'steel2')
    for i in range(64):                                                           # the teeth of the rack, where he looks down on it
        R(-14 + i * .5, -13.5 + i * .5, 'steel' if i % 2 else 'iron')
    for i in range(round(DV + 10 - DM)):
        d = DM + .5 + i
        if h2(i, 8) < .12:                                                        # (one or the other lies under the snow)
            continue
        l, r = 1.25 - .25 * h2(i, 2), 1.25 - .25 * h2(i, 3)
        b.quad([(d - .14, -l, fl + .13), (d + .14, -l, fl + .13), (d + .14, r, fl + .13), (d - .14, r, fl + .13)], col('wood', .8 + .5 * h2(i, 4)), Z)
        b.quad([(d - .14, -l, fl + .13), (d + .14, -l, fl + .13), (d + .14, -l, fl - .05), (d - .14, -l, fl - .05)], 'wood2', -Y)


def wall(b, q, G, fl, side):
    """a wall of blocks in courses, leaning into the hill; snow on its coping; buttresses. side +1 = the one he looks at as he flies"""
    lo, hi = side * 3.45, side * 4.45
    top = lambda d: max(fl + .3, G(side * 5.1, d) + .22)
    fine = side > 0 and not q
    dc, ch = (3.0, 1.0) if fine else (9.5, 3.0) if not q else (19, 30)
    n = round((DV - DM) / dc)
    f = lambda z: lo + (hi - lo) * clamp((z - fl) / 6.0, 0, 1.0)
    for i in range(n):
        a, c = DM + (DV - DM) * i / n, DM + (DV - DM) * (i + 1) / n
        for k in range(math.ceil((max(top(a), top(c)) - fl) / ch)):
            z0 = fl - .2 if k == 0 else fl + k * ch
            za, zc = max(z0, min(fl + (k + 1) * ch, top(a) - .12)), max(z0, min(fl + (k + 1) * ch, top(c) - .12))
            cells = [(a, c, za, zc)]
            if fine and (i + k) % 2 == 0:                                         # shorter blocks, so that the joints do not stand over each other
                m = a + (c - a) * (.35 + .3 * h2(i, k))
                zm = za + (zc - za) * (m - a) / (c - a)
                cells = [(a, m, za, zm), (m, c, zm, zc)]
            for u, (p, r, zp, zr) in enumerate(cells):
                t = 1 if q else .82 + .3 * h2(i + u * .5, k)
                b.quad([(p, f(z0), z0), (r, f(z0), z0), (r, f(zr), zr), (p, f(zp), zp)], [st(i + u, k, .62 * t), st(i + u, k, .62 * t), st(i + u, k, 1.06 * t), st(i + u, k, 1.0 * t)], (0, -side, .1))
    z = top(DV)
    b.quad([(DV, side * 6.2, fl - 2.5), (DV, lo, fl - 2.5), (DV, f(z), z - .1), (DV, side * 6.2, z - .1)], [st(1, 51, .6), st(1, 51, .6), st(1, 52), st(1, 52)], X)      # its end
    m = 14 if not q else 5
    rows = []
    for i in range(m + 1):
        d = DM + (DV + 1.5 - DM) * i / m
        z = top(d)
        w = .25 * (h2(i, side + 3) - .5)
        rows.append([V3((d, side * 4.30, z - .10)), V3((d, side * (4.22 + w * .3), z + .16)), V3((d, side * 4.75, z + .40 + w)), V3((d, side * 5.7, G(side * 5.7, d) + .12)), V3((d, side * 6.4, G(side * 6.4, d) - .15))])
    b.sheet(rows, 'snow')
    if q:
        return
    for d in ((-19, -8, 8, 19) if side > 0 else (-19, 19)):
        z = top(d) - .5
        b.quad([(d - .55, side * 3.10, fl - .2), (d + .55, side * 3.10, fl - .2), (d + .45, side * 4.05, z), (d - .45, side * 4.05, z)], [st(d, 1, .7), st(d, 1, .7), st(d, 2, 1.1), st(d, 2, 1.1)], (0, -side, .1))
        for e in (-1, 1):
            b.quad([(d + e * .55, side * 3.10, fl - .2), (d + e * .45, side * 4.05, z), (d + e * .45, side * 4.6, z), (d + e * .55, side * 3.9, fl - .2)], st(d, 3, .8), (e, 0, 0))
        b.cap((d, side * 4.12, z - .04), X, Y, (-.52, .52), (-.30, .34), .30, inset=.18)


def mouth(b, q, G, fl):
    """the tunnel: a face of dressed stone, an arch of lighter blocks, two lamps; the snow of the hill over it"""
    d0, na, r0, r1, sp = DM + .02, 10 if not q else 6, 2.35, 2.95, fl + 2.75
    zt = lambda s: G(-5.1, DM) + (G(5.1, DM) - G(-5.1, DM)) * (s + 5.1) / 10.2 + .5
    A = [math.pi * (1 - i / na) for i in range(na + 1)]
    ring = lambda r: [(-r, fl - .2)] + [(r * math.cos(a), sp + r * math.sin(a)) for a in A] + [(r, fl - .2)]
    arc, out = ring(r0), ring(r1)
    N = len(arc)
    edge = []                                                                     # from the ring outwards to the border of the face
    for i, (s, z) in enumerate(out):
        if i in (0, N - 1):
            edge.append((math.copysign(3.7, s), fl - .2))
        elif abs(s) > 2.6:
            edge.append((math.copysign(4.6, s), z + 1.0))
        else:
            edge.append((s / 2.6 * 4.9, zt(s / 2.6 * 4.9)))
    for i in range(N - 1):
        t = .95 + .25 * h2(i, 7)
        b.quad([(d0 + .12, *arc[i]), (d0 + .12, *arc[i + 1]), (d0 + .12, *out[i + 1]), (d0 + .12, *out[i])], [col('stone3', .8 * t), col('stone3', .8 * t), col('stone3', 1.1 * t), col('stone3', 1.1 * t)], X)
        c = ((arc[i][0] + arc[i + 1][0]) / 2, (arc[i][1] + arc[i + 1][1]) / 2)
        b.quad([(d0 + .12, *arc[i]), (d0 + .12, *arc[i + 1]), (d0 - 14, *arc[i + 1]), (d0 - 14, *arc[i])], [col('stone2', .55), col('stone2', .55), col('stone2', .05), col('stone2', .05)], (0, -c[0], fl + 2.0 - c[1]))
        if not q:
            m = ((out[i][0] + out[i + 1][0]) / 2, (out[i][1] + out[i + 1][1]) / 2)
            b.quad([(d0, *out[i]), (d0, *out[i + 1]), (d0 + .12, *out[i + 1]), (d0 + .12, *out[i])], 'stone', (0, m[0], m[1] - fl - 1))
        b.quad([(d0, *out[i]), (d0, *out[i + 1]), (d0, *edge[i + 1]), (d0, *edge[i])], [st(i, 11, .75), st(i + 1, 11, .75), st(i + 1, 12, 1.0), st(i, 12, 1.0)], X)
    b.quad([(d0 - 14, -2.4, fl - .2), (d0 - 14, 2.4, fl - .2), (d0 - 14, 2.4, fl + 5.2), (d0 - 14, -2.4, fl + 5.2)], '05060C', X)
    b.box((DM, 0, 0), X, Y, Z, (-.3, .35), (-5.3, 5.3), (zt(0) - .25, zt(0) + .25), 'stone3', 'DL' if not q else 'DLT', tone=(1, 1, .6))
    b.cap((DM, 0, zt(0) + .25), X, Y, (-.9, .42), (-5.4, 5.4), .5, inset=.3)
    if not q:
        for sd in (-1, 1):
            b.box((DM + .10, sd * 3.35, fl + 3.2), X, Y, Z, (0, .22), (-.13, .13), (0, .34), 'lit', 'LDT', 'G', tone=(1, 1, 1))
            b.box((DM + .02, sd * 3.35, fl + 3.54), X, Y, Z, (0, .42), (-.22, .22), (0, .09), 'iron', 'LD', snow=True)
        b.lamps.append((V3((DM + 2.2, 0, fl)), 7.0, .9))
    n = 7 if not q else 3
    rows = []
    for i in range(n + 1):
        d = DM - .5 - (96 + DM - .5) * i / n
        rows.append([V3((d, s, G(-5.6, d) + (G(5.6, d) - G(-5.6, d)) * (s + 5.6) / 11.2 + h)) for s, h in ((-6.6, -.45), (-4.2, .28), (0, .45), (4.2, .28), (6.6, -.45))])
    b.sheet(rows, 'snow')


def viaduct(b, q, G, fl):
    w, ns, seg = 2.55, 7, 7 if not q else 4
    L = (DE - DA) / ns
    foot = lambda d: G(0, d) - 2.2
    r = L / 2 - .85
    sp = fl - 1.0 - r                                                             # where the arches spring
    b.quad([(DV - 1.5, -w, fl + .02), (DE, -w, fl + .02), (DE, w, fl + .02), (DV - 1.5, w, fl + .02)], 'snow', Z, 'S')
    b.quad([(DE, -w, sp - .1), (DE, w, sp - .1), (DE, w, fl + .75), (DE, -w, fl + .75)], 'stone2', X)
    for side in (-1, 1):
        o, y = Y * side, side * w
        b.quad([(DV - 1.5, y, G(0, DV) - 1.5), (DA, y, foot(DA)), (DA, y, fl + .75), (DV - 1.5, y, fl + .75)], [st(1, 21, .75), st(2, 21, .6), st(3, 21), st(4, 21, 1.1)], o)
        b.quad([(DA, y, fl - .1), (DE, y, fl - .1), (DE, y, fl + .75), (DA, y, fl + .75)], [st(1, 22, .9), st(4, 22, .9), st(5, 22, 1.1), st(6, 22, 1.1)], o)
        ya, yb = side * (w + .12), side * (w + .02)
        b.quad([(DV - 1.5, ya, fl + .62), (DE, ya, fl + .62), (DE, yb, fl + .98), (DV - 1.5, yb, fl + .98)], 'snow', o + Z * .6, 'S')
        b.quad([(DV - 1.5, yb, fl + .98), (DE, yb, fl + .98), (DE, side * (w - .5), fl + .55), (DV - 1.5, side * (w - .5), fl + .55)], 'snow', Z - o * .5, 'S')
        b.quad([(DV - 1.5, side * (w - .48), fl + .56), (DE, side * (w - .48), fl + .56), (DE, side * (w - .48), fl), (DV - 1.5, side * (w - .48), fl)], 'stone2', -o)
        for i in range(ns):
            a, c = DA + L * i, DA + L * (i + 1)
            m = (a + c) / 2
            P = [(m - r * math.cos(math.pi * k / seg), sp + r * math.sin(math.pi * k / seg)) for k in range(seg + 1)]
            for k in range(seg):
                (p, z0), (u, z1) = P[k], P[k + 1]
                b.quad([(p, y, z0), (u, y, z1), (u, y, fl - .1), (p, y, fl - .1)], [st(k, i, .8), st(k + 1, i, .8), st(k + 1, i, 1.0), st(k, i, 1.0)], o)
                if side > 0:
                    b.quad([(p, -w, z0), (p, w, z0), (u, w, z1), (u, -w, z1)], st(k, i, .5), (m - (p + u) / 2, 0, sp - (z0 + z1) / 2))
            for e0, e1 in ((a, a + .85), (c - .85, c)):
                b.quad([(e0, y, sp), (e1, y, sp), (e1, y, fl - .1), (e0, y, fl - .1)], [st(i, 31, .8), st(i, 32, .8), st(i, 33), st(i, 34)], o)
    for i in range(1, ns + 1):                                                    # the piers
        d = DA + L * i
        zf = foot(d) - .5
        if zf > sp - .3:
            continue
        x0, x1 = (d - .85, d + .85) if i < ns else (d - .85, d)
        e = .10 + (sp - zf) * .025
        for side in (-1, 1):
            b.quad([(x0 - e, side * (w + e), zf), (x1 + e, side * (w + e), zf), (x1, side * w, sp), (x0, side * w, sp)], [st(i, 41, .6), st(i, 41, .6), st(i, 42, .95), st(i, 42, .95)], (0, side, 0))
        for xa, xb, n in ((x0, x0 - e, -X), (x1, x1 + e, X)):
            b.quad([(xb, -w - e, zf), (xb, w + e, zf), (xa, w, sp), (xa, -w, sp)], [st(i, 43, .5), st(i, 43, .5), st(i, 44, .75), st(i, 44, .75)], n)
