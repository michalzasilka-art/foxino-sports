"""Halfpipe ULTRA: the fallen giant over the river (node trunk). The same line on top (that is what he rides on), the same place, length and roots as hk_trunk.py;
new: bark in long plates, a thick roll of snow with a ragged edge that hangs over, growth rings at the broken end, splinters, roots that branch, stubs with snow, icicles."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402
import hk_trunk as T0  # noqa: E402

CR, S0 = T0.CR, T0.S0
BARK, BARK2 = '8A6650', '5E4336'


def limb(b, p, d, l, r, bend, n=6, seg=4, tip=.2, snow=0.0, seed=1, kink=.0, raw=True):
    """a root or a branch: bent, knobbly, bark light above and dark below, broken end with a light core; snow lies along its back"""
    p, d, bend = V3(p), V3(d).normalized(), V3(bend)
    C = [p + d * l * t + bend * t * t + V3((h2(i, seed) - .5, h2(i, seed + 1) - .5, h2(i, seed + 2) - .5)) * kink * (0 < i) for i, t in enumerate([i / seg for i in range(seg + 1)])]
    rows, S = [], []
    for i, c in enumerate(C):
        t = (C[min(i + 1, seg)] - C[max(i - 1, 0)]).normalized()
        u = t.orthogonal().normalized() if abs(t.z) > .95 else t.cross(Z).normalized()
        w = u.cross(t)
        w = w if w.z > 0 else -w
        q = r * (1 + (tip - 1) * (i / seg) ** .8) * (1 + .22 * (h2(i, seed + 5) - .5) * (i > 0))
        rows.append([c + (u * math.cos(math.tau * k / n) + w * math.sin(math.tau * k / n)) * q * (1 + .10 * (k % 2)) for k in range(n)])
        e = .25 if i == seg else 1
        S.append([c + u * q * .98 * e - w * q * .02, c + u * q * 1.02 * e + w * q * .55, c + w * (q * .9 + snow * e * (.8 + .5 * h2(i, seed + 6))), c - u * q * 1.02 * e + w * q * .55, c - u * q * .98 * e - w * q * .02])
    b.sheet(rows, lambda p_, nn, i, j: col(mix(BARK, BARK2, h2(i * 1.3 + seed, j * 2.1)), (.62 + .55 * max(0, nn.z) + .16 * (j % 2))), up=None, m='T', close=True)
    e, c = rows[-1], C[-1]
    o = (C[-1] - C[-2]).normalized()
    for k in range(n):
        b.tri([e[k], e[(k + 1) % n], c + o * (r * tip * (.5 if raw else .1))], [col('raw', .70), col('raw', .70), col('raw', 1.12)], o)
    if snow:
        b.sheet(S, lambda p_, nn, i, j: mix('snow', 'rut', .75) if j in (0, 4) else 'snow', up=Z)
    return C


def utrunk():
    y0 = CR.y(S0)
    R = CR.jump('q4')['rail']
    a, e = R['s0'] - S0, R['s1'] - S0
    top = lambda s: R['y0'] + (R['y1'] - R['y0']) * (s - a) / (e - a) - y0
    G = lambda s, d: CR.ground(S0 + s, d) - y0
    b = Bag()
    s0, s1 = a - .45, e + .35
    n = 30
    rad = lambda s: .98 + .22 * sst(a, e, s) + .20 * sst(e - 4, e, s)
    w = .30
    at = lambda i: s0 + (s1 - s0) * i / n
    cen = lambda s: top(s) - math.sqrt(rad(s) ** 2 - w * w)

    def P(s, deg, k=1.0, o=0.0):
        r = rad(s) * k + o
        return V3((r * math.sin(math.radians(deg)), s, cen(s) + r * math.cos(math.radians(deg))))
    # ---- the worn strip he slides on: exactly the ridden line, three boards wide, fine cracks along it
    X_ = (-w - .06, -w * .80, -w * .64, -w * .60, -w * .34, -w * .12, -w * .08, w * .16, w * .40, w * .44, w * .70, w * .86, w + .06)
    grain = (.72, 1.12, .98, .46, 1.10, .92, .44, 1.14, 1.0, .48, 1.08, .94, .72)      # three cracks run along it, the wood between them is worn light
    b.sheet([[V3((x, at(i), top(at(i)) - (.02 if abs(x) > w else 0))) for x in X_] for i in range(n + 1)],
            lambda p, nn, i, j: col(mix('raw2', 'wood', .10 + .55 * h2(math.floor(i / 3 + j * .4), j)), grain[j] * (.86 + .28 * h2(i, j * 3.7))), m='T')
    # ---- the snow on both sides: soft on top, a rolled edge that reaches down raggedly
    reach = [[], []]
    for k, sd in enumerate((-1, 1)):
        rows = []
        for i in range(n + 1):
            s = at(i)
            z = 33 + 17 * noise(s * .55, 3.3 + 5 * k) + 13 * max(0, noise(s * 1.35, 9 + k) - .45) * 2                       # how far down it reaches (degrees)
            tail = sst(s0 - .02, s0 + .9, s) * sst(s1 + .02, s1 - .9, s)
            z = 20 + (z - 20) * (.35 + .65 * tail)
            reach[k].append(z)
            h = (.10 + .10 * noise(s * .7 + 4, k * 7)) * (.35 + .65 * tail)
            ww = w * (.85 + .4 * noise(s * 1.1, 1 + k))
            rows.append([V3((sd * ww, s, top(s) - .004)), V3((sd * (ww + .10), s, top(s) - .002)), P(s, sd * z * .62, 1, h * .72), P(s, sd * z * .84, 1, h), P(s, sd * z * .97, 1, h * .82), P(s, sd * (z + 1.5), 1, h * .34), P(s, sd * z * .97, 1, -.02)])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', (0, .1, .1, .2, .5, .9, 1)[j]) if j != 2 else mix('snow', 'run', .7 * noise(i * .6, 2)), up=(sd * .6, 0, 1))
        for q in range(9):                                                                           # ice at the edge
            s = s0 + 1 + (s1 - s0 - 2) * (q + .8 * h2(q, 3 + k)) / 9
            i = min(n, max(0, round((s - s0) / (s1 - s0) * n)))
            H = .10 + .34 * h2(q, 17 + k) ** 1.6
            icicle(b, P(at(i), sd * (reach[k][i] + 1), 1, .05) + Y * (s - at(i)) * .6, H, .016 + .05 * H, 4)
    # ---- the bark: long plates with dark furrows between them, they wander along the trunk
    m = 20
    A = [16 + (344 - 16) * j / (m - 1) for j in range(m)]
    rows = []
    for i in range(n + 1):
        s = at(i)
        r = []
        for j, d in enumerate(A):
            dd = d + 5.5 * (noise(s * .6 + j * 3.1, j * 1.7) - .5) * (0 < j < m - 1)
            cov = dd < reach[1][i] + 1 if dd < 180 else 360 - dd < reach[0][i] + 1
            r.append(P(s, dd, .93 if cov else 1 + .05 * (noise(d * .07, s * .5) - .5) + (.035 if j % 2 else -.045) * (.6 + .8 * noise(s * .9, j * 4.4))))
        rows.append(r)
    b.sheet(rows, lambda p, nn, i, j: col(mix(BARK, BARK2, .15 + .8 * h2(math.floor(i / 2 + j * .37), j * 1.9)), (1.28 if j % 2 else .50) * (.86 + .34 * h2(math.floor(i / 2 + j * .37), j + 7))), up=(0, 0, -1), m='T')
    # ---- the two ends: growth rings, a dark heart, splinters where it broke
    for i, nn in ((0, -1), (n, 1)):
        s = at(i)
        c = V3((0, s, cen(s)))
        N = 26
        deg = [360 * j / N for j in range(N)]
        ring_ = lambda k, o: [c + (P(s, d) - c) * (k * (1 + .03 * (h2(j, 5) - .5))) + Y * nn * o * (1 + .5 * (h2(j, 8) - .5)) for j, d in enumerate(deg)]
        prof = [(.985, .0, 'bark2', .6), (.90, .03, 'raw2', .85), (.86, .05, 'raw', 1.0), (.66, .06, 'raw2', .92), (.62, .07, 'raw', 1.02), (.38, .08, 'raw2', .9), (.33, .06, 'raw', .95), (.16, -.04, 'bark2', .5)]
        for (k0, o0, c0, t0), (k1, o1, c1, t1) in zip(prof, prof[1:]):
            A0, A1 = ring_(k0, o0), ring_(k1, o1)
            for j in range(N):
                q = (j + 1) % N
                b.quad([A0[j], A0[q], A1[q], A1[j]], [col(c0, t0), col(c0, t0), col(c1, t1), col(c1, t1)], Y * nn)
        A1 = ring_(.16, -.04)
        for j in range(N):
            b.tri([A1[j], A1[(j + 1) % N], c - Y * nn * .10], [col('bark2', .5)] * 2 + [col('bark2', .3)], Y * nn)
        for q in range(17 if nn < 0 else 7):                                                         # splinters
            g = math.tau * (q + .6 * h2(q, 3)) / (17 if nn < 0 else 7)
            o = V3((math.sin(g), 0, math.cos(g)))
            if o.z > (.0 if nn < 0 else .55):                             # it broke from below: there the long splinters stand
                continue
            p, t, l = c + o * rad(s) * (.62 + .26 * h2(q, 4)), o.cross(Y), (.22 + .42 * h2(q, 6)) * (1 if nn < 0 else .5)
            tip = p + V3((o.x * .05, nn * l, .03))
            f = [p - t * .09, p + t * .09, p + o * .10]
            for x, y in ((0, 1), (1, 2), (2, 0)):
                b.tri([f[x], f[y], tip], [col('raw2', .7), col('raw2', .7), col('raw', .98)], (f[x] + f[y]) / 2 - p - o * .033)
    # ---- the mound under its upper end: rocks with a rounded quilt
    m = 14
    x0 = V3((0, s0 + 1.35, 0))
    zu = top(s0 + 1.35) - 2 * rad(s0 + 1.35)
    R_ = []
    for f, zf in ((1.55, None), (1.30, -1.75), (1.12, -1.1), (.98, -.55), (.80, -.05), (.62, .30), (.40, .42)):
        r = []
        for k in range(m):
            g = math.tau * k / m
            o = V3((math.cos(g), math.sin(g), 0))
            j = (.85 + .35 * noise(k * .9, 12)) * (1 if zf is None or zf < -.8 else .9 + .2 * h2(k, 13))
            p = x0 + o * 1.45 * f * j
            z = zu + zf + .30 * (h2(k, 14) - .5) * (zf < -.3) if zf is not None else min(G(p.y + o.y * f_, p.x + o.x * f_) for f_ in (0, .5, .9)) - .8
            r.append(V3((p.x, p.y, z)))
        R_.append(r)
    b.sheet(R_[:3], lambda p, nn, i, j: col(mix('rock2', 'rock', .3 + .6 * h2(i, j)), .8 + .25 * i), m='T', close=True)
    b.sheet(R_[2:], lambda p, nn, i, j: mix('snow', 'rut', .8) if i == 0 else 'snow', close=True)
    # ---- the roots
    rc = V3((0, e + .1, top(e) - rad(e)))
    RO = [(-1.0, .10, .22, 2.6, .36), (-.9, .75, -.05, 2.0, .30), (1.0, .05, .16, 2.7, .38), (.85, .8, .0, 2.0, .30), (-.95, -.6, .05, 2.1, .30), (.95, -.65, .10, 2.0, .28)]
    for k, (x, y, z, l, rr) in enumerate(RO):
        d = V3((x, y, z)).normalized()
        p = rc + V3((d.x * rad(e) * .75, -.25, d.z * rad(e) * .6))
        bend = V3((x * .15, .10 - y * .5, -.75 - .3 * h2(k, 21)))
        C = limb(b, p, d, l * .72, rr, bend, n=6, seg=5, tip=.2, snow=.07, seed=60 + k, kink=.10)
        for q in range(2):                                                                           # thinner ones leave it
            c = C[2 + q]
            limb(b, c, V3((d.x * .5, d.y + (.9 if q else -.9), -.25)), .55 + .5 * h2(k, 30 + q), rr * .36, V3((0, 0, -.35)), n=4, seg=2, tip=.25, seed=80 + k * 3 + q, kink=.06, raw=False)
    # ---- broken branches with snow on them
    for k, (s, sd, l, rr, uz, fw) in enumerate(((-9.6, 1, 1.0, .15, .10, .4), (-7.2, -1, 1.5, .17, -.05, .35), (-4.6, 1, 1.9, .19, .05, .5), (-2.0, -1, .7, .18, .15, .2), (.6, -1, 2.0, .20, -.10, .5), (2.8, 1, .9, .21, .10, .3), (5.4, 1, 1.7, .20, -.15, .5))):
        r = rad(s)
        p = V3((sd * r * .86, s, top(s) - r + .03))
        C = limb(b, p, V3((sd, -fw, uz)), l * 1.15, rr * 1.15, V3((0, -.1, .05)), n=6, seg=3, tip=.42, snow=.06, seed=100 + k, kink=.05)
        if l > 1.4:
            limb(b, C[1], V3((sd * .5, .8, .15)), l * .38, rr * .5, V3((0, 0, .05)), n=4, seg=2, tip=.4, snow=.04, seed=120 + k)
    for k in range(6):                                                                               # ice hangs from its belly over the river
        s = -7.6 + 2.6 * k + .8 * h2(k, 31)
        icicle(b, V3((.55 * (h2(k, 32) - .5), s, top(s) - 2 * rad(s) + .10)), .45 + .75 * h2(k, 33), .075, 6)
    b.shade(reach=.4, k=.35)
    return b.turned()


def pieces():
    return {'trunk': dict(levels=[utrunk(), T0.trunk(0), T0.trunk(1)])}


if __name__ == '__main__':
    b = utrunk()
    o = T0.trunk(0)
    box = lambda b: [[round(f(getattr(v, k) for v in b.V), 2) for k in 'xyz'] for f in (min, max)]
    print('TRUNK', tris(b), box(b), 'old', tris(o), box(o))
