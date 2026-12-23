"""Halfpipe ULTRA: the red rack train (nodes train / Car_0..3 / Axle_i_j / Coupling_i as in hk_train.py) and the railway (walls, tunnel mouth, viaduct, track as in hk_rail.py).
He flies over it, the lens looks down on roof, side and the wall behind: roof, windows and that wall are fine; the wall under him and the viaduct far away stay simple."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402
import hk_train as T0  # noqa: E402
import hk_rail as R0  # noqa: E402

RED, RED2, ROOFR = T0.RED, T0.RED2, T0.ROOFR
SEC = T0.SEC


def soft(P, r=.06, n=2):
    """a line through P with small round corners: every corner becomes n + 1 points"""
    P = [V3(p) for p in P]
    out = [P[0]]
    for a, p, c in zip(P, P[1:], P[2:]):
        q = min(r, .4 * (a - p).length, .4 * (c - p).length)
        s, e = p + (a - p).normalized() * q, p + (c - p).normalized() * q
        for i in range(n + 1):
            t = i / n
            out.append(s * (1 - t) ** 2 + p * 2 * t * (1 - t) + e * t * t)
    return out + [P[-1]]


HALF = soft([(0, y, z) for y, z in SEC], .07)                          # from the sill to the middle of the roof
FULL = [V3((0, -p.y, p.z)) for p in HALF] + [V3((0, p.y, p.z)) for p in reversed(HALF[:-1])]


def paint(p):
    """the car's livery by height"""
    z = p.z
    if z < .92:
        return col(RED2, .55 + .35 * (z - .62) / .30)
    if z < 2.58:
        return col(RED, .84 + .28 * (z - .92) / 1.66)
    if z < 2.80:
        return col(RED2, .82)
    return col(ROOFR, .92 + .20 * clamp((z - 2.8) / .5))


FINE = (-1,)                                                           # the side he sees as he comes; the other one is made like the shipped train


def ushell(b, x0, x1, ribs=True, seed=1, snow=True):
    b.sheet([[V3((x, p.y, p.z)) for p in FULL] for x in (x0, x1)], lambda p, nn, i, j: paint(p), m='T')
    for sd in (-1, 1):
        y = sd * 1.45
        for z, w, h in ((.90, .055, .05), (2.62, .08, .07)):              # ledge and gutter with packed snow
            rbox(b, (x0, y, z), X, Y * sd, Z, (0, x1 - x0), (-.02, w), (0, h), RED2, r=.014, skip='FLRT', tone=(1.1, 1.0, .5))
        n = max(4, round((x1 - x0) / (.9 if sd in FINE else 3)))
        b.quad([(x0, sd * 1.505, .95), (x1, sd * 1.505, .95), (x1, sd * 1.44, 1.02), (x0, sd * 1.44, 1.02)], 'snow', (0, sd * .4, 1), 'S')
        rows = []
        for i in range(n + 1):
            x, k = x0 + (x1 - x0) * i / n, .7 + .7 * h2(i, seed + sd)
            rows.append([V3((x, sd * 1.545, 2.685)), V3((x, sd * (1.555 + .01 * k), 2.685 + .05 * k)), V3((x, sd * 1.48, 2.70 + .10 * k)), V3((x, sd * 1.405, 2.72 + .06 * k))])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j == 0 else 'snow', up=(0, sd * .4, 1))
        rbox(b, (x0, sd * 1.455, 1.42), X, Y * sd, Z, (0, x1 - x0), (-.01, .014), (0, .10), 'cream', r=.006, skip='FLR')
        rbox(b, (x0, sd * 1.455, 1.10), X, Y * sd, Z, (0, x1 - x0), (-.01, .010), (0, .03), 'cream', r=.004, skip='FLR')
    if ribs:                                                             # raised bands over the roof
        n = round((x1 - x0) / 1.45)
        top = [p for p in FULL if p.z > 2.78][::2]
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            up = lambda p, o: V3((0, p.y + p.y / 1.45 * o, p.z + o))
            b.sheet([[V3((x + dx, up(p, o).y, up(p, o).z)) for p in top] for dx, o in ((-.055, -.01), (-.04, .032), (.04, .032), (.055, -.01))], lambda p, nn, i, j: col(RED2, .8 if i in (0, 3) else 1.05), m='T')
    if snow:
        uroofsnow(b, x0 + .10, x1 - .10, seed)


def uroofsnow(b, x0, x1, seed=1, w=.62, h=.21):
    """a thick wind-packed strip along the roof with a rolled, ragged edge"""
    n = max(4, round((x1 - x0) / .62))
    zf = lambda y: 3.40 - .06 * min(1, abs(y) / .74) - .47 * max(0, abs(y) - .74)
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        e = sst(0, 1.2, min(i, n - i)) * .94 + .06
        a, c = [w * (.66 + .55 * noise(x * .8, seed + k) + .22 * h2(i, seed + k)) * (.55 + .45 * e) for k in (0, 5)]
        t = h * (.75 + .5 * noise(x * .7, seed + 9)) * e
        ed = lambda y, s: [V3((x, s * y, zf(y) - .02)), V3((x, s * (y + .03), zf(y) + t * .42)), V3((x, s * y * .86, zf(y) + t * .86))]
        L, R = ed(a, -1), ed(c, 1)
        rows.append(L + [V3((x, -a * .4, 3.38 + t)), V3((x, c * .4, 3.38 + t * 1.05))] + R[::-1])
    b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j in (0, 7) else mix('snow', 'run', .7 * noise(p.x, p.y * 2)))


def rr(w, h, r, k=3):
    """a rounded rectangle, w x h, round its middle"""
    P = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k):
            a = math.radians(a0 + 90 * i / (k - 1))
            P.append((sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)))
    return P


def uframe(b, c, u, v, n, w, h, r=.12, t=.055, o=.03, co='iron', glass=None, m='G', k=3):
    """a window with round corners: a raised frame, the glass a little behind it. glass = colours bottom and top"""
    c, u, v, n = V3(c), V3(u), V3(v), V3(n).normalized()
    K = []
    for d, e in ((t, -.004), (t * .7, o), (0, .008)):
        K.append([c + u * x + v * y + n * e for x, y in rr(w + 2 * d, h + 2 * d, r + d, k)])
    c0 = [col(co, .8), col(co, 1.5), col(co, .7)]
    b.sheet(K, lambda p, nn, i, j: c0[i], up=n, m='T', close=True)
    P = rr(w, h, r, k)
    if glass:
        g = lambda y: mix(glass[0], glass[1], clamp(.5 + y / h))
        mid = c + n * .01
        for i in range(len(P)):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % len(P)]
            b.tri([c + u * x0 + v * y0 + n * .008, c + u * x1 + v * y1 + n * .008, mid], [g(y0), g(y1), g(0)], n, m)
    return b


def upanes(b, xs, w, z0=1.70, z1=2.50, dark=()):
    for sd in (-1, 1):
        for i, x in enumerate(xs):
            on = (i, sd) not in dark
            if sd not in FINE:
                plain(b, x, sd, w, z0, z1, on)
                continue
            c = V3((x, sd * 1.455, (z0 + z1) / 2))
            uframe(b, c, X, Z, Y * sd, w, z1 - z0, glass=('lit2', 'lit') if on else ('pane', 'pane2'), m='G' if on else 'T')
            if on:                                                       # the backs of two seats, a lamp's light above them
                for k in (-.24, .24):
                    q = c + X * k - Z * (z1 - z0) * .5 + Y * sd * .016
                    P = [q + X * x + Z * z for x, z in ((-.17, .02), (.17, .02), (.17, .24), (.10, .31), (-.10, .31), (-.17, .24))]      # (they stand on the lower edge: two loose spots would look like eyes)
                    for j in range(1, 5):
                        b.tri([P[0], P[j], P[j + 1]], mix('lit2', 'D9632F', .42), Y * sd, 'G')
                for k in (-1, 1):                                        # a curtain on each side, drawn back
                    q = c + X * k * (w / 2 - .015) + Y * sd * .017
                    A, B_ = (q + Z * ((z1 - z0) / 2 - .05), q - X * k * .19 + Z * ((z1 - z0) / 2 - .02)), (q - Z * .12, q - X * k * .07 - Z * .10)
                    b.quad([A[0], A[1], B_[1], B_[0]], ['C24A34', 'D9632F', 'D9632F', 'C24A34'], Y * sd, 'G')
            else:
                b.quad([c + X * a + Z * z + Y * sd * .018 for a, z in ((-.38, -.34), (-.20, -.34), (.12, .34), (-.06, .34))], [mix('pane2', 'broke', .15)] * 2 + [mix('pane2', 'broke', .55)] * 2, Y * sd)


def plain(b, x, sd, w, z0, z1, on):
    R = T0.flat(x, sd)
    b.quad(R(-w / 2 - .06, w / 2 + .06, z0 - .06, z1 + .05, -.012), 'iron', (0, sd, 0))
    b.quad(R(-w / 2, w / 2, z0, z1, .012), ['lit2', 'lit2', 'lit', 'lit'] if on else ['pane', 'pane', 'pane2', 'pane'], (0, sd, 0), 'G' if on else 'T')


def udoor(b, x, sd, w=.8, z0=.72, z1=2.52):
    if sd not in FINE:
        return T0.door(b, x, sd, w)
    n = Y * sd
    c = V3((x, sd * 1.455, (z0 + z1) / 2))
    uframe(b, c, X, Z, n, w, z1 - z0, r=.10, t=.05, o=.028, co=RED2, glass=(col(RED2, .75), col(RED2, 1.0)), m='T', k=2)
    uframe(b, c + Z * .40 + n * .012, X, Z, n, w - .30, .70, r=.09, t=.04, o=.022, glass=('pane', 'pane2'), m='T')
    b.quad([c + n * .014 + X * a + Z * z for a, z in ((-.008, -.88), (.008, -.88), (.008, .02), (-.008, .02))], col(RED2, .35), n)
    for s in (-1, 1):                                                    # hand rails beside it
        q = c + X * s * (w / 2 + .10)
        pipe(b, q + n * .07 - Z * .55, q + n * .07 + Z * .35, .018, .018, 'steel', 5)
        for z in (-.55, .35):
            pipe(b, q + Z * z - n * .02, q + Z * z + n * .075, .014, .014, 'steel2', 4)
    for z, d in ((.44, .16), (.20, .10)):                                # two steps
        rbox(b, (x, sd * 1.42, z), X, n, Z, (-w / 2, w / 2), (-.1, d), (0, .055), 'iron', r=.014, skip='FD', tone=(1.3, 1.1, .6))
    pillow(b, (x, sd * 1.42, .494), X, n, Z, (-w / 2 + .02, w / 2 - .02), (-.06, .15), .06, R=.05, nc=2, ns=1, over=.012, seed=int(x * 3), prof=0, hang=.01)


def ubogie(b, x0, x1, boxes, bog):
    keep = Bag()
    T0.frame(keep, x0, x1, boxes, bog)
    half(b, keep, 1)
    for sd in FINE:
        rbox(b, (0, sd * 1.20, 0), X, Y * sd, Z, (x0, x1), (-.12, .10), (.40, .66), 'iron', r=.03, skip='FTLR', tone=(1, 1.1, .6))
        for a, c, z0 in boxes:                                           # tanks and boxes with lids
            rbox(b, (0, sd * .8, 0), X, Y * sd, Z, (a, c), (0, .42), (z0, .42), mix('iron', 'steel2', .35), r=.04, skip='FT', tone=(1, 1.1, .6))
            for k in range(2):
                m = a + (c - a) * (.27 + .46 * k)
                rbox(b, (m, sd * .8, z0 + (.42 - z0) * .5), X, Y * sd, Z, (-(c - a) * .18, (c - a) * .18), (.41, .435), (-.09, .09), 'steel2', r=.01, skip='F')
        rows = [[V3((x, sd * (1.36 + .02 * h2(i, 3)), .66)), V3((x, sd * 1.35, .70 + .03 * h2(i, 5))), V3((x, sd * 1.28, .73))] for i, x in enumerate([x0 + (x1 - x0) * k / 10 for k in range(11)])]
        b.sheet(rows, 'snow', up=(0, sd * .4, 1))
        for bx in bog:
            y = sd * 1.02
            up = [(-1.42, .52), (-.5, .50), (-.36, .24), (.36, .24), (.5, .50), (1.42, .52)]
            dn = [(-1.42, .34), (-.62, .30), (-.46, .10), (.46, .10), (.62, .30), (1.42, .34)]
            o = lambda p, t: V3((bx + p[0], y + sd * t, p[1]))
            b.sheet([[o(p, -.03) for p in up], [o(p, .02) for p in up], [o((p[0], p[1] - .025), .04) for p in up], [o((p[0], p[1] + .025), .04) for p in dn], [o(p, .02) for p in dn]], lambda p, nn, i, j: col('steel2', (1.2, 1.25, 1.0, .7, .5)[i]), up=(0, sd, .2), m='T')
            for wx in (-.95, .95):                                       # axle boxes, springs
                rbox(b, (bx + wx, y + sd * .03, .42), X, Y * sd, Z, (-.15, .15), (0, .10), (-.15, .15), 'steel2', r=.03, skip='F', tone=(1.2, 1.0, .6))
                b.lathe([(.08, 0), (.07, .03), (0, .035)], 8, col('steel', .9), at=(bx + wx, y + sd * .13, .42), axis=Y * sd)
            for k in range(4):
                z = .30 + k * .05
                b.lathe([(.055, -.018), (.085, 0), (.055, .018)], 7, col('steel', .8), at=(bx, y + sd * .06, z), axis=Z)


def half(b, a, sd):
    """only the triangles of a on the side sd"""
    ids = {}
    for f, m in zip(a.F, a.M):
        if sum(a.V[i].y for i in f) * sd > 0:
            for i in f:
                if i not in ids:
                    ids[i] = len(b.V)
                    b.V.append(a.V[i]), b.N.append(a.N[i]), b.C.append(a.C[i])
            b.F.append(tuple(ids[i] for i in f))
            b.M.append(m)


def uaxle():
    """two wheels with a bright tyre, five spokes painted on a dark face, a hub"""
    b = Bag()
    r = .42
    half(b, T0.axle(), 1)
    for sd in FINE:
        n = 15
        c = [col('steel', .8), col('steel', 1.25), col('steel', 1.1), col('tyre', 1.2), col('tyre', .9)]
        prof = [(r, .66), (r, .795), (r - .045, .81), (r - .06, .785), (.13, .785)]
        b.lathe(prof, n, lambda p, nn, i, j: c[i] if i < 3 or j % 3 else col('steel2', .8), at=(0, 0, 0), axis=Y * sd)
        b.lathe([(.13, .785), (.12, .83), (.07, .845), (0, .85)], 8, col('steel2', 1.1), axis=Y * sd)
    return b


def wagon(i):
    b = Bag()
    ushell(b, -6.5, 6.5, seed=i * 7, snow=False)
    upanes(b, [-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9], 1.0, dark={((i * 3 + 1) % 7, 1), ((i * 5 + 2) % 7, -1)})
    for x in (-5.35, 5.35):
        for sd in (-1, 1):
            udoor(b, x, sd)
    x = -3.6 + 2 * (i % 2)                                               # the air box on the roof: round fans behind grids, snow round them
    rbox(b, (x, 0, 3.36), X, Y, Z, (-.95, .95), (-.55, .55), (0, .28), 'steel2', r=.05, skip='D', tone=(1, 1.1, .6))
    for k in (-.46, .46):
        b.lathe([(.36, .275), (.36, .32), (.31, .33), (.30, .29), (.08, .285), (.07, .31), (0, .315)], 14, lambda p, nn, i_, j: [col('steel', .9), 'steel', 'steel', col('iron', .7), col('iron', 1.6 if j % 2 else .6), 'steel', 'steel'][i_], at=(x + k, 0, 3.36))
    for k in range(6):
        for sd in FINE:
            b.quad([(x - .8 + k * .27, sd * .557, 3.44), (x - .62 + k * .27, sd * .557, 3.44), (x - .62 + k * .27, sd * .557, 3.56), (x - .8 + k * .27, sd * .557, 3.56)], 'iron', (0, sd, 0))
    uroofsnow(b, -6.40, x - .90, i * 7)                                  # (two strips, so that no snow comes through the lid of the box)
    uroofsnow(b, x + .90, 6.40, i * 7 + 2)
    pillow(b, (x, 0, 3.355), X, Y, Z, (-1.5, -.93), (-.60, .60), .22, R=.2, nc=3, ns=1, over=.03, seed=i, hang=0, prof=[(0, 0), (.06, .6), (.18, .95)])
    pillow(b, (x, 0, 3.635), X, Y, Z, (-.95, -.80), (-.52, .52), .07, R=.05, nc=2, ns=2, over=.01, seed=i + 4, prof=0, hang=.01)
    ubogie(b, -6.3, 6.3, ((-1.9, -.3, .10), (.3, 1.7, .16)), (-4.2, 4.2))
    for e in (-1, 1):
        T0.endwall(b, e * 6.5, e)
        rows = [[V3((e * 6.5, p.y, p.z)), V3((e * 6.53, p.y * .985, p.z - .012)), V3((e * 6.5, p.y * .93, p.z - .05 if p.z > 1 else p.z))] for p in FULL]      # a round edge between side and end
        b.sheet(rows, lambda p, nn, i_, j: col(RED2, (1.0, 1.15, .6)[j]), up=(e, 0, .1), m='T')
        for sd in (-1, 1):
            pipe(b, (e * 6.5, sd * 1.30, 1.0), (e * 6.62, sd * 1.30, 1.0), .015, .015, 'steel2', 4)
    if i == 3:
        for sd in (-1, 1):
            b.lathe([(.18, 0), (.17, .05), (.13, .05)], 10, ['iron', 'steel2', 'steel2'], at=(-6.5, sd * .98, 1.19), axis=-X)
            b.lathe([(.13, .045), (.08, .06), (0, .065)], 10, 'FF4A3A', at=(-6.5, sd * .98, 1.19), axis=-X, m='G')
            b.lathe([(.05, 0), (.05, .16), (.13, .17), (.13, .22), (0, .23)], 9, ['steel2', 'steel2', 'steel', 'steel', 'steel'], at=(-6.8, sd * .8, .74), axis=-X)
        uframe(b, (-6.51, 0, 2.12), Y, Z, -X, 1.0, .80, glass=('pane', 'pane2'), m='T')
        rbox(b, (-6.5, 0, 0), X, Y, Z, (-.30, .1), (-1.30, 1.30), (.56, .92), mix('iron', 'steel2', .3), r=.04, skip='R', tone=(1, 1.1, .6))
        pillow(b, (-6.5, 0, .915), X, Y, Z, (-.28, 0), (-1.27, 1.27), .14, R=.08, nc=2, ns=4, over=.03, seed=4, hang=.03)
    return b.shade(reach=.35, k=.35)


def ucoupling():
    """round rubber folds between two cars, the draw gear, cables"""
    b = Bag()
    rows = []
    for k in range(11):
        x = -.56 + 1.12 * k / 10
        a = .93 if k % 2 else .80
        rows.append([V3((x, sd_ * y, z)) for sd_, y, z in ((-1, a, .75), (-1, a, 2.5), (-1, a - .12, 2.75 - .05 * (k % 2 == 0)), (1, a - .12, 2.75 - .05 * (k % 2 == 0)), (1, a, 2.5), (1, a, .75))])
    b.sheet(rows, lambda p, nn, i, j: col('iron', 1.35 if i % 2 else .55), m='T')
    rbox(b, (0, 0, 0), X, Y, Z, (-.62, .62), (-.13, .13), (.42, .66), 'steel2', r=.03, skip='LR')
    pillow(b, (0, 0, 2.72), X, Y, Z, (-.42, .42), (-.68, .68), .16, R=.2, nc=3, ns=1, over=.03, seed=3, hang=.03)
    for sd in FINE:
        P = [V3((-.56 + 1.12 * i / 5, sd * .55, .72 - .22 * math.sin(math.pi * i / 5))) for i in range(6)]
        for p, r in zip(P, P[1:]):
            pipe(b, p, r, .022, .022, 'tyre', 5)
    return b


def engine():
    b = Bag()
    xf = 4.55
    ushell(b, -6.5, xf, seed=3, snow=False)
    # the nose: rows from the sill to the roof, every edge a small round
    rows = [(6.42, 6.05, .92, 1.33, .62), (6.50, 6.10, .95, 1.45, .92), (6.50, 6.10, .95, 1.45, 1.52), (6.36, 5.98, .95, 1.45, 1.66), (5.62, 5.32, .92, 1.42, 2.72), (5.30, 5.02, .86, 1.30, 2.94), (4.95, 4.80, .70, .98, 3.24), (4.75, 4.70, .3, .5, 3.38)]
    prof = lambda k: soft([(r[k], 0, r[4]) for r in rows], .07)
    XM, XC, WM, WC = [[(p.x, p.z) for p in prof(k)] for k in range(4)]
    zy = lambda z: next((ya + (yb - ya) * (z - za) / (zb - za) for (ya, za), (yb, zb) in zip(SEC, SEC[1:]) if za <= z <= zb), 0)

    def tone(z):
        return col(RED2, .6 + (z - .62)) if z < .92 else col(RED, .86 + .25 * (z - .92) / .6) if z < 1.6 else col(RED2, .85) if z < 2.7 else mix(col(RED, .95), col(ROOFR, 1.05), clamp((z - 2.72) / .3))
    G = []
    for (xm, z), (xc, _), (wm, _), (wc, _) in zip(XM, XC, WM, WC):
        side = zy(clamp(z, .62, 3.399))
        L = soft([(xf, -side, z), (xc, -wc, z), (xm, -wm, z), (xm, wm, z), (xc, wc, z), (xf, side, z)], .07)
        G.append(L)
    b.sheet(G, lambda p, nn, i, j: col(tone(p.z), .88 + .16 * abs(nn.x)), up=(1, 0, .3), m='T')
    b.sheet([[V3((4.75, y, 3.38)) for y in (-.5, 0, .5)], [V3((xf - .01, y, 3.395)) for y in (-.5, 0, .5)]], col(ROOFR, 1.0), m='T')
    # the windscreen: two round panes, wipers, snow in the corner
    (xa, _, wa, _, za), (xb, _, wb, _, zb) = rows[3], rows[4]
    up_ = V3((xb - xa, 0, zb - za))
    nn, H = V3((zb - za, 0, xa - xb)).normalized(), up_.length
    up_.normalize()
    m = lambda t: V3((xa + (xb - xa) * t, 0, za + (zb - za) * t))
    for sd in (-1, 1):
        c = m(.49) + Y * sd * .475
        uframe(b, c + nn * .012, Y, up_, nn, .76, H * .74, r=.12, t=.05, o=.03, glass=('pane', 'pane2'), m='T')
        b.quad([c + nn * .03 + Y * y + up_ * z for y, z in ((-.30, -.36), (-.18, -.36), (.10, .36), (-.02, .36))], [mix('pane2', 'broke', .2)] * 2 + [mix('pane2', 'broke', .6)] * 2, nn)
        rows_ = [[c + nn * .022 - up_ * (H * .37) + Y * (-.36 + .72 * i / 6), c + nn * .075 - up_ * (H * .37 - .04) + Y * (-.36 + .72 * i / 6), c + nn * .026 - up_ * (H * .37 - .10 - .10 * abs(i / 3 - 1) ** 2 * (1 + h2(i, 2))) + Y * (-.36 + .72 * i / 6)] for i in range(7)]
        b.sheet(rows_, 'snow', up=nn)
        q = c - up_ * (H * .40) + nn * .05
        pipe(b, q, q + up_ * .62 + Y * -sd * .18, .014, .012, 'iron', 4)
        pipe(b, q + up_ * .34 + Y * -sd * .22 + nn * .005, q + up_ * .84 + Y * -sd * .12 + nn * .005, .016, .016, 'tyre', 4)
    for y, x, z, r in ((-.70, 6.51, 1.22, .19), (.70, 6.51, 1.22, .19), (0, 5.33, 3.02, .17)):      # round lamps with a hood of snow
        b.lathe([(r + .05, -.12 if z < 2 else -.42), (r + .085, .0), (r + .075, .06), (r + .02, .075), (r, .045)], 14, ['iron', 'steel2', col('steel', 1.2), 'steel', col('iron', .8)], at=(x, y, z), axis=X)
        b.lathe([(r, .045), (r * .72, .075), (r * .3, .09), (0, .093)], 14, ['lit', 'lit2', 'FFF6DC', 'FFF6DC'], at=(x, y, z), axis=X, m='G')
        roll(b, [V3((x + .01, y + (r + .075) * math.cos(a), z + (r + .075) * math.sin(a))) for a in [math.radians(30 + 120 * i / 6) for i in range(7)]], .13, .07, seed=int(y * 9) + 3)
    # the plough: a curved blade in two halves, a bright edge, ribs, snow thrown up on it
    A, B = V3((7.25, 0, .10)), V3((6.55, 0, .98))
    for sd in (-1, 1):
        C_, D = V3((6.10, sd * 1.50, .12)), V3((5.95, sd * 1.42, .86))
        n_ = V3((1, sd * .8, .5)).normalized()
        g = []
        for t in (0, .10, .13, .35, .6, .85, 1):
            g.append([A.lerp(C_, f).lerp(B.lerp(D, f), t) - n_ * (.17 * math.sin(math.pi * t) * (.5 + .5 * f)) for f in (0, .02, .25, .5, .75, .98, 1)])
        b.sheet(g, lambda p, nn_, i, j: [col('steel', 1.3), col('steel', 1.15), col('steel2', 1.05), col('steel2', .85), col('iron', 1.1), col('iron', 1.3), col('iron', 1.8)][i], up=n_, m='T')
        rows_ = []
        for i in range(8):                                               # the snow it pushes: a torn sheet up the blade
            f = .04 + .92 * i / 7
            t1 = .42 + .34 * h2(i, 5 + sd) * (1 - .4 * f)
            base = lambda t: A.lerp(C_, f).lerp(B.lerp(D, f), t) - n_ * (.17 * math.sin(math.pi * t) * (.5 + .5 * f))
            rows_.append([base(.08) + n_ * .02, base(.18) + n_ * .13, base(t1 * .72) + n_ * .10, base(t1) + n_ * .015])
        b.sheet(rows_, lambda p, nn_, i, j: 'snow' if j < 3 else mix('snow', 'rut', .6), up=n_)
        b.quad([D, B, B - X * .35, D - X * .35], 'snow', Z, 'S')
        b.quad([D, D - X * .55, V3((5.55, sd * 1.42, .3)), V3((6.05, sd * 1.47, .3))], 'iron', (0, sd, 0))
    pillow(b, (6.35, 0, 1.545), X, Y, Z, (-.02, .17), (-.92, .92), .13, R=.08, nc=2, ns=3, over=.03, seed=5, hang=.03, prof=0)
    rbox(b, (6.505, 0, 1.40), X, Y, Z, (-.02, .014), (-.93, .93), (0, .10), 'cream', r=.006, skip='LFB')
    rbox(b, (0, 0, 0), X, Y, Z, (6.30, 6.62), (-1.30, 1.30), (.56, .92), mix('iron', 'steel2', .3), r=.04, skip='L', tone=(1, 1.1, .6))
    pillow(b, (6.46, 0, .915), X, Y, Z, (-.13, .15), (-1.27, 1.27), .11, R=.08, nc=2, ns=4, over=.02, seed=9, hang=.02, prof=0)
    rbox(b, (0, 0, 0), X, Y, Z, (5.28, 5.88), (-.98, .98), (2.76, 2.87), RED2, r=.03, skip='L', tone=(1, 1, .5))
    pillow(b, (5.58, 0, 2.865), X, Y, Z, (-.26, .28), (-.96, .96), .15, R=.12, nc=3, ns=3, over=.04, seed=2, hang=.04)
    for sd in (-1, 1):
        rbox(b, (6.505, sd * .945, 1.40), V3((-.40, sd * .512, 0)).normalized(), V3((.512, sd * .40, 0)).normalized(), Z, (0, .64), (-.01, .014), (0, .10), 'cream', r=.006, skip='FLR')
        rbox(b, (xf, sd * 1.455, 1.42), X, Y * sd, Z, (0, 1.55), (-.01, .014), (0, .10), 'cream', r=.006, skip='FLR')
        P = [V3((6.42, sd * 1.12, .98)), V3((6.47, sd * 1.12, 1.05)), V3((6.47, sd * 1.12, 1.60)), V3((6.36, sd * 1.12, 1.66))]
        for p, q in zip(P, P[1:]):
            pipe(b, p, q, .02, .02, 'steel', 5)
        for z, d in ((.30, .12), (.52, .04)):
            rbox(b, (6.05, sd * 1.45, z), X, Y * sd, Z, (-.75, -.15), (-.2, d), (0, .055), 'iron', r=.014, skip='DF', tone=(1.3, 1.1, .6))
        n = Y * sd                                                       # the sides: the cab's window, louvres of the machine room, hatches
        udoor(b, 3.65, sd)
        if sd not in FINE:
            plain(b, 4.82, sd, .70, 1.77, 2.43, True)
            for a in (-5.6, -3.55, -1.5, .55):
                b.quad(T0.flat(a + .81, sd)(-.80, .80, 1.68, 2.50), col(RED2, .6), (0, sd, 0))
            continue
        uframe(b, (4.82, sd * 1.455, 2.10), X, Z, n, .70, .66, r=.10, glass=('lit2', 'lit'))
        for a in (-5.6, -3.55, -1.5, .55):
            uframe(b, (a + .81, sd * 1.455, 2.09), X, Z, n, 1.52, .80, r=.07, t=.05, o=.035, co=RED2, glass=(col('iron', .5), col('iron', .5)), m='T')
            for k in range(6):
                z0 = 1.72 + k * .125
                b.sheet([[V3((x, sd * y, z)) for x in (a + .08, a + 1.54)] for y, z in ((1.46, z0 - .005), (1.51, z0), (1.505, z0 + .03), (1.462, z0 + .12))], lambda p, nn_, i, j: [col(RED2, .5), col(RED, 1.05), col(RED, 1.1), col(RED2, .55)][i], up=(0, sd, .3), m='T')
        for a in (-4.9, -.8):
            rbox(b, (a, sd * 1.455, 1.19), X, n, Z, (0, 1.3), (-.01, .022), (-.17, .17), col(RED2, 1.0), r=.014, skip='F')
            for x in (.12, 1.18):
                b.lathe([(.03, 0), (.02, .012), (0, .014)], 6, 'steel', at=(a + x, sd * 1.477, 1.19), axis=n)
    for x0, x1, w, h in ((-5.9, -3.7, .86, .30), (-3.2, -.6, .92, .30), (.1, 1.9, .80, .28)):       # on the roof: resistor boxes, cooling ribs, fans, snow between and on them
        rbox(b, (0, 0, 3.32), X, Y, Z, (x0, x1), (-w, w), (0, h), 'steel2', r=.045, skip='D', tone=(1.0, .9, .6))
        k = round((x1 - x0) / .16)
        for i in range(k):
            a = x0 + .08 + (x1 - x0 - .16) * i / k
            for sd in FINE:
                b.quad([(a, sd * (w + .012), 3.38), (a + .09, sd * (w + .012), 3.38), (a + .09, sd * (w + .012), 3.27 + h), (a, sd * (w + .012), 3.27 + h)], 'iron', (0, sd, 0))
        m_ = max(1, round((x1 - x0) / 1.1))
        for i in range(m_):
            x = x0 + (x1 - x0) * (i + .5) / m_
            b.lathe([(.36, h - .005), (.36, h + .045), (.31, h + .055), (.30, h + .012), (.08, h + .01), (.07, h + .035), (0, h + .04)], 14, lambda p, nn_, i_, j: [col('steel', .9), 'steel', 'steel', col('iron', .7), col('iron', 1.6 if j % 2 else .6), 'steel', 'steel'][i_], at=(x, w * .30, 3.32))
        pillow(b, (0, 0, 3.32 + h - .005), X, Y, Z, (x0 + .05, x1 - .05), (-w + .05, -w * .22), .13, R=.12, nc=3, ns=3, over=.03, seed=int(x0 * 3), hang=.03)
    for x0, x1 in ((-6.4, -5.95), (-3.66, -3.24), (-.55, .05)):
        pillow(b, (0, 0, 3.33), X, Y, Z, (x0, x1), (-.78, .78), .17, R=.15, nc=3, ns=2, over=.02, seed=int(x0 * 5), hang=0, prof=[(0, 0), (.04, .6), (.14, .95)])
    uroofsnow(b, 2.05, 4.35, 21, w=.60, h=.19)
    for y in (-.44, -.20):                                               # two horns
        b.lathe([(.03, 0), (.035, .35), (.06, .55), (.10, .66), (.095, .67), (.03, .60)], 9, ['gold', 'gold', 'gold', col('gold', 1.2), col('gold', .7), col('gold', .3)], at=(4.08, y, 3.60), axis=X)
        pipe(b, (4.25, y, 3.40), (4.25, y, 3.60), .02, .02, 'iron', 5)
    ubogie(b, -6.3, 5.75, ((-2.2, -.4, .08), (.2, 2.0, .12)), (-4.2, 3.6))
    T0.endwall(b, -6.5, -1)
    return b.shade(reach=.35, k=.35)


def utrain():
    ax, kids, far = uaxle(), {}, Bag()
    for i in range(4):
        k = {'Axle_%d_%d' % (i, j): dict(at=(x, 0, .42), bag=ax) for j, x in enumerate(c + w for c in ((-4.2, 3.6) if i == 0 else (-4.2, 4.2)) for w in (-.95, .95))}
        if i < 3:
            k['Coupling_%d' % i] = dict(at=(-7.0, 0, 0), bag=ucoupling())
        kids['Car_%d' % i] = dict(at=(21 - 14 * i, 0, 0), bag=engine() if i == 0 else wagon(i), kids=k)
    for bag, M in T0.flatten(T0.train()[0]):                             # from 70 m on: the shipped train in one piece
        far.add(bag, M)
    return dict(at=(0, 0, 0), bag=None, kids=kids), far


# ------------------------------------------------------------------ the railway
def levels_(y0):
    """the bed and the top of the rails over the origin (hk_rail.py still has the height of an older course)"""
    return R0.CR.ground(816, 0) - y0, R0.H.C['moments']['train']['rail'] - y0


def orailway(q):
    """the shipped railway"""
    y0 = R0.H.C_Y(816)
    G = lambda s, d: R0.CR.ground(816 + s, d) - y0
    fl, rt = levels_(y0)
    b = Bag()
    R0.track(b, q, fl, rt)
    for side in (-1, 1):
        R0.wall(b, q, G, fl, side)
    R0.mouth(b, q, G, fl)
    R0.viaduct(b, q, G, fl)
    return b.turned()


def urailway():
    H, CR_ = R0.H, R0.CR
    y0 = H.C_Y(816)
    G = lambda s, d: CR_.ground(816 + s, d) - y0
    fl, rt = levels_(y0)
    b = Bag()
    utrack(b, fl, rt)
    uwall(b, G, fl)
    R0.wall(b, 0, G, fl, -1)
    umouth(b, G, fl)
    R0.viaduct(b, 0, G, fl)
    return b.turned()


def utrack(b, fl, rt):
    DM, DV, DE = R0.DM, R0.DV, R0.DE
    a = DM - 16
    pr = [(-.075, -.20), (-.075, -.185), (-.016, -.15), (-.016, -.05), (-.04, -.035), (-.04, -.008), (-.025, 0), (.025, 0), (.04, -.008), (.04, -.035), (.016, -.05), (.016, -.15), (.075, -.185), (.075, -.20)]
    cc = [.5, .6, .5, .5, .7, 1.0, 1.7, 1.7, 1.0, .7, .5, .5, .6, .5]
    for e in (-.72, .72):                                                # real rails: foot, web, a head worn bright
        b.sheet([[V3((x, e + p, rt + z)) for p, z in pr] for x in (a, DE)], lambda p, nn, i, j: mix(col('iron', cc[j]), col('steel', cc[j]), clamp((cc[j] - .8) * 1.5)), m='T')
    for sd in (-1, 1):
        b.quad([(a, sd * .09, rt - .24), (DE, sd * .09, rt - .24), (DE, sd * .06, rt + .02), (a, sd * .06, rt + .02)], 'iron', Y * sd)
    R = lambda p, r, c: b.quad([(p, -.06, rt + .02), (r, -.06, rt + .02), (r, .06, rt + .02), (p, .06, rt + .02)], c, Z)
    R(a, DE, 'iron')
    for i in range(70):                                                  # the teeth of the rack stand up where he looks down on them
        x = -14 + i * .46
        b.box((x, 0, rt + .02), X, Y, Z, (0, .20), (-.058, .058), (0, .05), 'steel', 'D', tone=(1.25, .8, .5))
    for i in range(round(DV + 10 - DM)):
        d = DM + .5 + i
        if h2(i, 8) < .12:
            continue
        l, r = 1.25 - .25 * h2(i, 2), 1.25 - .25 * h2(i, 3)
        rbox(b, (d, 0, fl), X, Y, Z, (-.14, .14), (-l, r), (-.05, .13), col('wood', .8 + .5 * h2(i, 4)), r=.025, skip='DB')
        for e in (-.72, .72):
            b.quad([(d - .07, e - .13, fl + .142), (d + .07, e - .13, fl + .142), (d + .07, e + .13, fl + .142), (d - .07, e + .13, fl + .142)], 'steel2', Z)
        if h2(i, 9) > .45:                                               # snow lies on it between the rails
            s = -1 if h2(i, 11) > .5 else 1
            pillow(b, (d, s * .38, fl + .12), X, Y, Z, (-.17, .17), (-.24, .22), .07 + .05 * h2(i, 12), R=.1, nc=2, ns=1, over=.03, seed=i, prof=0, hang=.03)
    for sd in (-1, 1):                                                   # banks of snow left and right of the track, cut by the train
        n = 26
        rows = []
        for i in range(n + 1):
            d = DM - 1 + (DV + 2 - DM) * i / n
            k = .8 + .5 * noise(d * .45, 3 + sd)
            rows.append([V3((d, sd * (1.62 + .10 * noise(d * .8, sd)), fl - .06)), V3((d, sd * 1.74, fl + .20 * k)), V3((d, sd * 2.1, fl + .36 * k)), V3((d, sd * 2.8, fl + .30 * k)), V3((d, sd * 3.60, fl + .50 * k))])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .7) if j < 2 else mix('snow', 'run', .6 * noise(p.x * .8, p.y)))


def uwall(b, G, fl):
    """the wall he looks at as he flies: blocks in broken courses, a deep coping of snow with ice under it, sloping buttresses"""
    side, DM, DV = 1, R0.DM, R0.DV
    lo, hi = 3.45, 4.45
    top = lambda d: max(fl + .3, G(5.1, d) + .22)
    f = lambda z: lo + (hi - lo) * clamp((z - fl) / 6.0, 0, 1.0)
    n = 19
    for i in range(n):                                                   # the dark behind the joints
        a, c = DM + (DV - DM) * i / n, DM + (DV - DM) * (i + 1) / n
        za, zc = top(a) - .12, top(c) - .12
        b.quad([(a, f(fl), fl - .2), (c, f(fl), fl - .2), (c, f(zc), zc), (a, f(za), za)], col('stone2', .36), (0, -1, .1))
    zmax = max(top(DM + (DV - DM) * i / 40) for i in range(41))
    z, k = fl - .15, 0
    while z < zmax - .15:
        h = .62 + .32 * h2(k, 77)
        x, i = DM, 0
        while x < DV - .1:
            w = .95 + 1.15 * h2(i * 1.7, k * 3 + 5)
            x1 = min(DV, x + w) if DV - x - w > .5 else DV
            tp = min(top(x), top(x1)) - .13
            z1 = min(z + h, tp)
            if z1 > z + .16:
                g = .035
                P = [(x + g, z + g), (x1 - g, z + g), (x1 - g, z1 - g), (x + g, z1 - g)]
                stone(b, [V3((p, f(q) - .01, q)) for p, q in P], (0, -1, .16), st_(i, k, .80 + .42 * h2(i + 3, k)), d=.09 * (.7 + .6 * h2(i, k + 9)), r=.05)
            x, i = x1, i + 1
        z, k = z + h, k + 1
    z = top(DV)
    b.quad([(DV, 6.2, fl - 2.5), (DV, lo, fl - 2.5), (DV, f(z), z - .1), (DV, 6.2, z - .1)], [st_(1, 51, .6), st_(1, 51, .6), st_(1, 52), st_(1, 52)], X)
    m, rows = 46, []
    for i in range(m + 1):
        d = DM + (DV + 1.5 - DM) * i / m
        z = top(d)
        w, k = .30 * (noise(d * .6, 4) - .5), .8 + .5 * noise(d * .45, 8)
        rows.append([V3((d, 4.36, z - .12)), V3((d, 4.18 + w * .4, z - .12)), V3((d, 4.08 + w * .4, z + .06)), V3((d, 4.14 + w * .4, z + .28 * k)), V3((d, 4.42, z + .44 * k)), V3((d, 4.95, z + .42 * k)), V3((d, 5.7, G(5.7, d) + .14)), V3((d, 6.4, G(6.4, d) - .15))])
    b.sheet(rows, lambda p, nn, i, j: mix('snow', 'broke', .6) if j < 2 else mix('snow', 'rut', .7) if j == 2 else mix('snow', 'run', .6 * noise(p.x * .7, p.y)))
    for i in range(44):
        d = DM + .6 + (DV - DM - 1) * (i + .8 * h2(i, 61)) / 44
        if h2(i, 62) < .25:
            continue
        H = .16 + .8 * h2(i, 63) ** 2.2
        icicle(b, (d, 4.20 + .06 * h2(i, 64), top(d) - .10), H, .024 + .05 * H, 4)
    for d in (-19, -8, 8, 19):                                           # buttresses of big stones
        zt = top(d) - .5
        k = max(3, round((zt - fl) / .8))
        for i in range(k):
            a, c = fl - .2 + (zt - fl + .2) * i / k, fl - .2 + (zt - fl + .2) * (i + 1) / k
            F = lambda z: (z - fl + .2) / (zt - fl + .2)
            y, w = (lambda z: 3.10 + .95 * F(z)), (lambda z: .55 - .10 * F(z))
            t = .85 + .35 * h2(d, i)
            b.quad([(d - w(a), y(a), a), (d + w(a), y(a), a), (d + w(c), y(c), c), (d - w(c), y(c), c)], col('stone2', .4), (0, -1, .1))
            stone(b, [V3((d - w(a), y(a), a + .02)), V3((d + w(a), y(a), a + .02)), V3((d + w(c), y(c), c - .02)), V3((d - w(c), y(c), c - .02))], (0, -1, .16), st_(d, i, t), d=.08, r=.05)
            for e in (-1, 1):
                b.quad([(d + e * w(a), y(a), a), (d + e * w(a), y(a) + .9, a), (d + e * w(c), y(c) + .7, c), (d + e * w(c), y(c), c)], st_(d, i, .8 * t), (e, 0, 0))
        pillow(b, (d, 4.12, zt - .04), X, Y, Z, (-.52, .52), (-.32, .34), .36, R=.16, nc=3, ns=1, over=.07, seed=int(d), hang=.05)


st_ = R0.st


def umouth(b, G, fl):
    """the tunnel: the same face, arch and hill of snow; the arch in real wedge stones, two round lamps, long ice under the coping"""
    R0.mouth(b, 0, G, fl)
    d0, na, r0, r1, sp = R0.DM + .02, 13, 2.35, 3.02, fl + 2.75
    for i in range(na):
        a0, a1 = math.pi * (1 - i / na) - .012, math.pi * (1 - (i + 1) / na) + .012
        k = 1.10 if i == na // 2 else 1.0
        P = [V3((d0 + .13, r * math.cos(a), sp + r * math.sin(a))) for r, a in ((r0, a0), (r0, a1), (r1 * k, a1), (r1 * k, a0))]
        stone(b, P, X, st_(i, 7, 1.05 + .25 * h2(i, 7)), d=.12, r=.05)
    for sd in (-1, 1):
        for i in range(4):
            z0, z1 = fl - .2 + .74 * i, fl - .2 + .74 * (i + 1)
            w = .66 if i % 2 else .82
            stone(b, [V3((d0 + .13, sd * r0, z0 + .015)), V3((d0 + .13, sd * (r0 + w), z0 + .015)), V3((d0 + .13, sd * (r0 + w), z1 - .015)), V3((d0 + .13, sd * r0, z1 - .015))], X, st_(i, 9 + sd, 1.1), d=.10, r=.05)
    zt = lambda s: G(-5.1, R0.DM) + (G(5.1, R0.DM) - G(-5.1, R0.DM)) * (s + 5.1) / 10.2 + .5
    for i in range(15):
        s = -4.9 + 9.8 * (i + .7 * h2(i, 81)) / 15
        H = .2 + 1.0 * h2(i, 82) ** 2
        icicle(b, (R0.DM + .30, s, zt(0) - .22), H, .03 + .05 * H, 5)


def pieces():
    t, far = utrain()
    return {'train': dict(levels=[t, far]), 'railway': dict(levels=[urailway(), orailway(0), orailway(1)])}


if __name__ == '__main__':
    t, far = utrain()
    F = T0.flatten(t)
    box = lambda P: [[round(f(getattr(v, k) for v in P), 2) for k in 'xyz'] for f in (min, max)]
    print('TRAIN', sum(len(b.F) for b, _ in F), 'engine', len(t['kids']['Car_0']['bag'].F), 'wagon', len(t['kids']['Car_1']['bag'].F), 'axle', len(uaxle().F), 'coupling', len(ucoupling().F), box([M @ v for b, M in F for v in b.V]), 'old', len(far.F), box(far.V))
    r, o = urailway(), orailway(0)
    print('RAILWAY', len(r.F), box(r.V), 'old', len(o.F), box(o.V))
