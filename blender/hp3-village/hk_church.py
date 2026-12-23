"""node steps: the church steps with the long handrail he slides on (q8) and one on each cheek wall; node church: the village church on its terrace beside them (its front looks to -Y = towards the course, +X = down the hill)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402
import hk_house as H  # noqa: E402

CR = H.CR
WHITE, WHITE2, SHING = 'ECE6DC', 'CFC8C4', '3B4152'


def st(i, j, k=1.0):
    return col(mix('stone', 'stone2' if h2(i, j) < .5 else 'stone3', .25 + .5 * h2(i * 3, j + 5)), k)


# ------------------------------------------------------------------ the steps
def steps(q=0):
    S0 = 739
    y0 = CR.y(S0)
    Zs = lambda s: CR.y(S0 + s) - y0
    R = CR.jump('q8')['rail']
    rs0, rs1 = R['s0'] - S0, R['s1'] - S0
    top = lambda s: R['y0'] + (R['y1'] - R['y0']) * (s - rs0) / (rs1 - rs0) - y0                    # what the board rides on
    b = Bag()
    run, n, W = 1.0, 26, 3.15
    a0 = -13.6
    for i in range(n):
        s0, s1 = a0 + i * run, a0 + (i + 1) * run
        L = Zs((s0 + s1) / 2) + .06                                                                 # a step: level; its front lies 27 cm over the snow, its back under it
        low = Zs(s1 + run / 2) + .06 if i < n - 1 else Zs(s1) - .3
        D = [-W, -1.1 + .9 * (h2(i, 1) - .5), 1.1 + .9 * (h2(i, 2) - .5), W] if not q else [-W, W]
        for k in range(len(D) - 1):
            t = .9 + .25 * h2(i, k + 3)
            c0, c1, c2 = st(i, k, .72 * t), st(i, k, 1.18 * t), st(i, k, .62 * t)
            b.quad([(D[k], s0 + .42, L), (D[k + 1], s0 + .42, L), (D[k + 1], s1, L), (D[k], s1, L)], [c0, c0, c1, c1], Z)
            b.quad([(D[k], s1, L), (D[k + 1], s1, L), (D[k + 1], s1 - .03, max(low, L - .42)), (D[k], s1 - .03, max(low, L - .42))], [col(c1, .85)] * 2 + [c2] * 2, Y)
        if q:
            continue
        for a, c in ((-W, W),):                                                          # snow drifted against the back of the step, deeper at the walls
            m = 6
            rows = []
            for k in range(m + 1):
                d = a + (c - a) * k / m
                e = abs(d) / W
                w = min(.50, .26 + .22 * h2(i * 1.7, d * 3) + .16 * e ** 3)
                rows.append([V3((d, s0 + .10, Zs(s0 + .10) + .02)), V3((d, s0 + .42 + w, L - .015 + .02 * (k % 2)))])
            b.sheet(rows, 'snow')
    # the cheek walls with their cushions of snow, a rail of steel on each
    N = 6 if not q else 2
    for sd in (-1, 1):
        A = [a0 - .3 + (n * run + .6) * i / N for i in range(N + 1)]
        h = .52
        for i in range(N):
            s, t = A[i], A[i + 1]
            i_, o_ = sd * W, sd * (W + .48)
            for d, nn, lo in ((i_, -sd, .3), (o_, sd, 1.3)):
                b.quad([(d, s, Zs(s) - lo), (d, t, Zs(t) - lo), (d, t, Zs(t) + h), (d, s, Zs(s) + h)], [st(i, 7, .65), st(i, 7, .65), st(i, 8), st(i, 8)], (nn, 0, 0))
        for e, nn in ((0, -1), (N, 1)):
            s = A[e]
            b.quad([(sd * W, s, Zs(s) - .5), (sd * (W + .48), s, Zs(s) - .5), (sd * (W + .48), s, Zs(s) + h), (sd * W, s, Zs(s) + h)], [st(e, 7, .65), st(e, 7, .65), st(e, 8), st(e, 8)], (0, nn, 0))
        m = N * 2 if not q else N
        rows = []
        for i in range(m + 1):
            s = a0 - .36 + (n * run + .72) * i / m
            z, w = Zs(s) + h, .05 * (h2(i, sd) - .5)
            u = .22 if 0 < i < m else .06
            rows.append([V3((sd * (W + x), s, z + y)) for x, y in ((-.05 + w, -.05), (.04 + w, u * .7), (.24, u), (.44 - w, u * .7), (.53 - w, -.05))])
        b.sheet(rows, 'snow')
        for r_, nn in ((rows[0], -1), (rows[-1], 1)):
            for k in range(1, 4):
                b.tri([r_[0], r_[k], r_[k + 1]], 'snow', (0, nn, 0), 'S')
        P = [V3((sd * (W + .24), a0 + .3 + (n * run - .6) * i / N, 0)) for i in range(N + 1)]
        for i, p in enumerate(P):
            p.z = Zs(p.y) + .92
            if not q and 0 < i < N:
                b.beam((p.x, p.y, p.z - .60), (p.x, p.y, p.z), .055, .055, 'steel2', up=Y, skip='FB')
        for i in range(N):
            b.beam(P[i], P[i + 1], .07, .07, 'steel', skip='FB')
        for e in (0, N):
            b.beam(P[e], P[e] + V3((0, -.02 if e == 0 else .02, -.62)), .07, .07, 'steel2', up=Y, skip='F')
    # the rail he slides on: a tube, bright where boards have rubbed it, on stone posts
    r = R['r']
    ns, m = 7 if not q else 5, 5 if not q else 1
    pts = [V3((0, rs0 - .22, top(rs0) - r - .34)), V3((0, rs0 - .10, top(rs0) - r - .09))] if not q else []
    pts += [V3((0, s, top(s) - r)) for s in ([rs0 + (rs1 - rs0) * i / m for i in range(m + 1)] if not q else (rs0 - .06, rs1 + .06))]
    pts += [V3((0, rs1 + .12, top(rs1) - r - .14)), V3((0, rs1 + .20, top(rs1) - r - .40))] if not q else []
    rows = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = X.cross(d).normalized()
        up = up if up.z >= 0 else -up
        c = r / max(.3, up.z) if 1 < i < len(pts) - 2 or q else r                                      # (measured straight down, the tube is a little thicker than square to its line)
        rows.append([p + X * r * math.sin(math.tau * k / ns) + up * (r * math.cos(math.tau * k / ns)) + Z * (r - c * 1.0) * 0 for k in range(ns)])
    b.sheet(rows, lambda p, nn, i, j: col('steel', 1.0 + .75 * max(0, nn.z) ** 3), up=None, m='T', close=True)
    np_ = 7
    for i in range(np_ if not q else 4):
        s = rs0 + .7 + (rs1 - rs0 - 1.4) * i / ((np_ if not q else 4) - 1)
        zt, zg, w = top(s) - 2 * r - .20, Zs(s) - .3, .21
        b.box((0, s, 0), X, Y, Z, (-w, w), (-w, w), (zg, zt - .10 if not q else zt), st(i, 60, 1.05), 'DT' if not q else 'D', tone=(1.1, 1.0, .6))
        if not q:
            b.box((0, s, 0), X, Y, Z, (-w - .05, w + .05), (-w - .05, w + .05), (zt - .16, zt), st(i, 61, 1.2), '', tone=(1.1, 1.0, .6), snow=True)
            b.cap((0, s, Zs(s) - .06), X, Y, (-.5, .5), (-.55, .55), .24, inset=.26)
        b.beam((0, s, zt - .02), (0, s, zt + .22), .07, .07, 'steel2', up=Y, skip='FB')
    if not q:
        b.shade(reach=.35, k=.35)
    return b.turned()


# ------------------------------------------------------------------ the church
def arch(b, c, u, n, w, h, lit=False, q=0, ring=.16, bars=True, pane=None, sub=2, out=.05):
    """a pointed window or opening: glass, a frame of stone round it, bars, snow on its sill. c = the middle of its lower edge on the wall"""
    c, u, n = V3(c), V3(u), V3(n)
    P2 = lambda e: [(-w / 2 - e, -e * .3), (w / 2 + e, -e * .3)] + [(w / 2 + e - (w + 2 * e) * (1 - math.cos(math.radians(60 * k / sub))), h - w * .87 + (w + 2 * e) * math.sin(math.radians(60 * k / sub))) for k in range(sub + 1)] + [(-w / 2 - e + (w + 2 * e) * (1 - math.cos(math.radians(60 * k / sub))), h - w * .87 + (w + 2 * e) * math.sin(math.radians(60 * k / sub))) for k in range(sub - 1, -1, -1)]
    I, O = P2(0), P2(ring)
    at = lambda p, o: c + u * p[0] + Z * p[1] + n * o
    mid = (0, h * .45)
    N = len(I)
    for i in range(N):
        j = (i + 1) % N
        gc = [('lit2' if p[1] < h * .5 else 'lit') if lit else (pane or ('pane' if p[1] < h * .6 else 'pane2')) for p in (I[i], I[j], mid)]
        b.tri([at(I[i], .015), at(I[j], .015), at(mid, .015)], gc, n, 'G' if lit else 'T')
        if i and not (q and ring < .1):
            b.quad([at(I[i], out), at(I[j], out), at(O[j], out), at(O[i], out)], [col('stone3', .95), col('stone3', .95), col('stone3', 1.15), col('stone3', 1.15)], n)
    if q:
        return
    if bars:
        b.quad([at((-.03, 0), .038), at((.03, 0), .038), at((.03, h * .97), .038), at((-.03, h * .97), .038)], 'iron', n)
        for z in (.33, .62):
            b.quad([at((-w / 2, h * z - .02), .03), at((w / 2, h * z - .02), .03), at((w / 2, h * z + .02), .03), at((-w / 2, h * z + .02), .03)], 'iron', n)
        e = w / 2 + ring + .05
        b.box(c - Z * .06, u, n, Z, (-e, e), (0, .16), (-.10, 0), 'stone3', 'FTD')
        b.quad([c + u * -e + n * .17 - Z * .06, c + u * e + n * .17 - Z * .06, c + u * e * .96 + n * .02 + Z * .12, c - u * e * .96 + n * .02 + Z * .12], 'snow', n + Z, 'S')


def slope(b, x0, x1, ridge, eave, n, h=.42, seed=1, q=0):
    """a roof with thick snow over both sides: ridge and eave = (y, z) for the two sides; boards under it"""
    ry, rz = ridge
    rows = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        r = []
        for (ey, ez), sg in ((eave[0], -1), (eave[1], 1)):
            e, d = V3((x, ey, ez)), V3((0, ry - ey, rz - ez))
            nn = V3((0, sg * abs(d.z), abs(d.y))).normalized()
            t = h * (.85 + .3 * h2(i, seed + sg))
            o = V3((0, sg, 0))
            half = [e - o * .02 - Z * .05, e + o * .10 + nn * t * .45, e + d * .07 + nn * t * 1.12, e + d * .52 + nn * t * (.85 + .3 * h2(i + 5, seed + sg))] if not q else [e + o * .05, e + d * .07 + nn * t]
            r = half + [V3((x, ry, rz + h * 1.25))] if sg < 0 else r + half[::-1]
        rows.append(r)
    b.sheet(rows, 'snow')
    for e, (x, r) in enumerate(((x0, rows[0]), (x1, rows[-1]))):                                       # the cut face of the snow over the gable, and the boards under it
        o = -X if e == 0 else X
        k = len(r)
        base = [V3((x, eave[0][0], eave[0][1]))] + [V3((x, ry + (eave[0][0] - ry) * (1 - j / (k // 2)), rz + (eave[0][1] - rz) * (1 - j / (k // 2)))) for j in range(1, k // 2 + 1)] + [V3((x, ry + (eave[1][0] - ry) * (j / (k // 2)), rz + (eave[1][1] - rz) * (j / (k // 2)))) for j in range(1, k // 2 + 1)]
        for j in range(k - 1):
            b.quad([base[j], base[j + 1], r[j + 1], r[j]], 'snow', o, 'S')
        for ey, ez in eave:
            b.quad([(x, ey, ez - .02), (x, ry, rz - .02), (x, ry, rz - .34), (x, ey, ez - .30)], [col('beam', .9), col('beam', .9), col('beam', .6), col('beam', .6)], o)
    for (ey, ez), sg in ((eave[0], -1), (eave[1], 1)):
        b.quad([(x0, ey, ez), (x1, ey, ez), (x1, ey, ez - .28), (x0, ey, ez - .28)], [col('beam', .9), col('beam', .9), col('beam', .6), col('beam', .6)], (0, sg, 0))
        b.quad([(x0, ey, ez - .28), (x1, ey, ez - .28), (x1, ry, rz - .34), (x0, ry, rz - .34)], col('beam', .55), (0, sg * .4, -1))


def church(q=0):
    y0 = CR.ground(742, -13)
    G = lambda x, y: CR.ground(742 + x, -13 - y) - y0                                                # the hill under it
    F = 2.2
    b = Bag()
    wall = lambda pts, out, k=1.0: b.quad(pts, [col(WHITE2, .80 * k), col(WHITE2, .80 * k), col(WHITE, k), col(WHITE, k)], out)
    # ---- terrace: walls of stone with a cushion of snow, growing out of the hill
    tx0, tx1, ty0, ty1 = -7.4, 10.8, -5.0, 6.0
    face = lambda p, r, zp, zr, z0, out, i, j: b.quad([(*p, z0[0]), (*r, z0[1]), (*r, zr), (*p, zp)], [st(i, j, .80), st(i, j, .80), st(i, j, 1.2), st(i, j, 1.25)], out)
    nx = 8 if not q else 1
    for i in range(nx):
        a, c = tx0 + (tx1 - tx0) * i / nx, tx0 + (tx1 - tx0) * (i + 1) / nx
        ga, gc = G(a, ty0) - .5, G(c, ty0) - .5
        m = max(1, round((F - min(ga, gc)) / 1.5)) if not q else 1
        for k in range(m):
            z0, z1 = (ga + (F - ga) * k / m, gc + (F - gc) * k / m), (ga + (F - ga) * (k + 1) / m, gc + (F - gc) * (k + 1) / m)
            e = .4 * (h2(i, k) - .5) if 0 < i else 0
            face((a, ty0), (c, ty0), z1[0], z1[1], z0, (0, -1, 0), i, k)
    ny = 4 if not q else 1
    for i in range(ny):
        a, c = ty0 + (ty1 - ty0) * i / ny, ty0 + (ty1 - ty0) * (i + 1) / ny
        ga, gc = G(tx1, a) - .6, G(tx1, c) - .6
        m = 5 if not q else 1
        for k in range(m):
            face((tx1, a), (tx1, c), F - (F - ga) * (1 - (k + 1) / m), F - (F - gc) * (1 - (k + 1) / m), (F - (F - ga) * (1 - k / m), F - (F - gc) * (1 - k / m)), X, i + 20, k)
    b.quad([(tx0, ty0, F), (tx1, ty0, F), (tx1, ty1, F), (tx0, ty1, F)], 'snow', Z, 'S')
    b.quad([(tx1, ty1, F), (tx0, ty1, F), (tx0, ty1, G(tx0, ty1) - .5), (tx1, ty1, G(tx1, ty1) - .5)], 'stone2', Y)
    P = [V3((tx0 + (tx1 - tx0) * i / (7 if not q else 2), ty0, F)) for i in range((7 if not q else 2) + 1)] + [V3((tx1, ty0 + (ty1 - ty0) * i / (4 if not q else 1), F)) for i in range(1, (4 if not q else 1) + 1)]
    rows = []
    for i, p in enumerate(P):
        o = V3((0, -1, 0)) if p.x < tx1 - .1 else X if p.y > ty0 + .1 else V3((1, -1, 0))
        w = .12 * (h2(i, 4) - .5)
        rows.append([p + o * (.02) - Z * .10, p + o * (.12 + w) + Z * .16, p - o * .25 + Z * (.40 + w), p - o * .85 + Z * .16, p - o * 1.2 - Z * .05])
    b.sheet(rows, 'snow')
    # piers against the wall, a bank of snow at its foot
    if not q:
        for x in (1.4, 4.6, 7.8):
            z0, z1, w = G(x, ty0 - .6) - .5, F - .75, .42
            for u, v, o in (((x - w, ty0 - .75), (x + w, ty0 - .75), -Y), ((x - w, ty0 - .75), (x - w, ty0), -X), ((x + w, ty0 - .75), (x + w, ty0), X)):
                e0, e1 = (.75, .75) if o == -Y else (.75, 0)
                k = lambda p, e: (p[0], ty0 - e * .45 / .75 if e else ty0, z1)
                b.quad([(*u, z0), (*v, z0), k(v, e1), k(u, e0)], [st(x, 81, .75), st(x, 81, .75), st(x, 82, 1.25), st(x, 82, 1.25)], o)
            b.cap((x, ty0 - .20, z1 - .04), X, Y, (-w - .06, w + .06), (-.32, .22), .34, inset=.16)
    P = [V3((x, ty0, 0)) for x in ((-3, -.5, 2, 4.5, 7, 9.4, tx1) if not q else (-3, 4, tx1))] + [V3((tx1, y, 0)) for y in ((-3.4, -1, 2, ty1) if not q else (ty1,))]
    rows = []
    for i, p in enumerate(P):
        o = V3((0, -1, 0)) if p.x < tx1 - .1 else X if p.y > ty0 + .1 else V3((.7, -.7, 0))
        u = (.35 + 1.5 * sst(-3, 5, p.x)) * (.75 + .5 * h2(i, 31))
        g = lambda e: (p + o * e).xy
        rows.append([V3((*g(e), G(*g(e)) + h)) for e, h in ((-.05, u), (.8, u * .72), (1.7, u * .22), (2.7, -.12))])
    b.sheet(rows, 'snow')
    # ---- the nave
    nx0, nx1, y1, y2, ez = -3.75, 6.4, -3.1, 4.9, F + 5.6
    yr, rz = (y1 + y2) / 2, ez + 5.2
    wall([(nx0, y1, F - .1), (nx1, y1, F - .1), (nx1, y1, ez), (nx0, y1, ez)], -Y)
    wall([(nx0, y2, F - .1), (nx1, y2, F - .1), (nx1, y2, ez), (nx0, y2, ez)], Y)
    for x, o in ((nx0, -X), (nx1, X)):
        wall([(x, y1, F - .1), (x, y2, F - .1), (x, y2, ez), (x, y1, ez)], o)
        b.tri([(x, y1, ez), (x, y2, ez), (x, yr, rz)], [WHITE, WHITE, col(WHITE, .92)], o)
    if not q:                                                                                         # the plinth
        for yy, o in ((y1, -1), (y2, 1)):
            b.quad([(nx0, yy + o * .09, F - .1), (nx1, yy + o * .09, F - .1), (nx1, yy + o * .09, F + .85), (nx0, yy + o * .09, F + .85)], [col('stone', .7), col('stone', .7), 'stone', 'stone'], (0, o, 0))
            b.quad([(nx0, yy + o * .09, F + .85), (nx1, yy + o * .09, F + .85), (nx1, yy, F + .98), (nx0, yy, F + .98)], 'snow', (0, o, 1), 'S')
    wx = (-2.35, .05, 2.45, 4.85)
    for i, x in enumerate(wx):                                                                       # light at the altar: the two windows down the hill
        arch(b, (x, y1, F + 1.7), X, -Y, .95, 3.2, lit=i >= 2, q=q)
        if not q:
            arch(b, (x, y2, F + 1.7), X, Y, .95, 3.2, q=1)
    for x in (-1.15, 1.25, 3.65, 5.95):
        w, z, d0, d1 = .27, F + 4.3, .85, .30
        p = lambda sx, d, z: V3((x + sx * w, y1 - d, z))
        b.quad([p(-1, d0, F - .1), p(1, d0, F - .1), p(1, d0, F + 2.4), p(-1, d0, F + 2.4)], [col(WHITE2, .75), col(WHITE2, .75), WHITE, WHITE], -Y)
        b.quad([p(-1, d0 + .06, F + 2.36), p(1, d0 + .06, F + 2.36), p(1, d1, F + 3.4), p(-1, d1, F + 3.4)], 'snow', (0, -1, 1), 'S')
        b.quad([p(-1, d1, F + 3.3), p(1, d1, F + 3.3), p(1, d1, z), p(-1, d1, z)], WHITE, -Y)
        b.quad([p(-1, d1 + .05, z - .04), p(1, d1 + .05, z - .04), p(1, 0, z + .5), p(-1, 0, z + .5)], 'snow', (0, -1, 1), 'S')
        for sx in (-1, 1):
            b.quad([p(sx, d0, F - .1), p(sx, d0, F + 2.4), p(sx, d1, F + 3.4), p(sx, 0, F - .1)], [col(WHITE2, .7), col(WHITE2, .95), col(WHITE2, .95), col(WHITE2, .7)], (sx, 0, 0))
            b.tri([p(sx, d1, F + 3.4), p(sx, 0, z + .5), p(sx, 0, F - .1)], [WHITE2, WHITE2, col(WHITE2, .7)], (sx, 0, 0))
            b.tri([p(sx, d1, F + 3.4), p(sx, d1, z), p(sx, 0, z + .5)], WHITE2, (sx, 0, 0))
    slope(b, nx0 - .45, nx1 + .5, (yr, rz + .25), ((y1 - .55, ez - .22), (y2 + .55, ez - .22)), 7 if not q else 1, seed=3, q=q)
    # ---- the round choir at its lower end, light in the middle window
    ax, r, az, na = nx1, 2.55, F + 4.7, 5 if not q else 4
    A = [math.pi * (-.5 + i / na) for i in range(na + 1)]
    c = lambda a, rr, z: V3((ax + rr * math.cos(a), yr + rr * math.sin(a), z))
    for i in range(na):
        o = V3((math.cos((A[i] + A[i + 1]) / 2), math.sin((A[i] + A[i + 1]) / 2), 0))
        wall([c(A[i], r, F - .1), c(A[i + 1], r, F - .1), c(A[i + 1], r, az), c(A[i], r, az)], o)
        m = (c(A[i], r, F + 1.6) + c(A[i + 1], r, F + 1.6)) / 2
        if i in (1, 2, 3) and not (q and i != 2):
            arch(b, m, Z.cross(o), o, .72, 2.5, lit=i == 2, q=q, ring=.13)
    ro = [[c(a, r + .38, az - .10), c(a, r + .44, az + .16), c(a, r * .80, az + 1.45), V3((ax - .02, yr, az + 3.35))] if not q else [c(a, r + .4, az), V3((ax, yr, az + 3.3))] for a in A]
    b.sheet(ro, 'snow')
    for i in range(na):
        b.quad([c(A[i], r + .38, az - .10), c(A[i + 1], r + .38, az - .10), c(A[i + 1], r, az - .25), c(A[i], r, az - .25)], col('beam', .6), -Z)
    # ---- the tower
    x0, x1, u0, u1, zt = -8.3, -3.7, -4.35, .25, F + 14.3
    tc, tu = V3(((x0 + x1) / 2, (u0 + u1) / 2, 0)), (x1 - x0) / 2
    zc = F + 10.4
    sides = ((-Y, X, 0), (-X, -Y, 1), (X, Y, 2), (Y, -X, 3))
    gb = min(G(x0, u0), G(x0, u1), F) - .6
    for n, u, k in sides:
        for z0, z1, e, dk in ((F - .4 if k != 1 else F - .6, zc, 0, .80), (zc, zt, -.10, 1.0)):
            b.quad([tc + n * (tu + e) - u * (tu + e) + Z * z0, tc + n * (tu + e) + u * (tu + e) + Z * z0, tc + n * (tu + e) + u * (tu + e) + Z * z1, tc + n * (tu + e) - u * (tu + e) + Z * z1], [col(WHITE2, dk)] * 2 + [WHITE] * 2, n)
        o = tc + n * (tu - .10)
        if not q or k < 3:
            arch(b, o + Z * (zc + .85), u, n, 1.15, 2.5, q=q if q else 0, ring=.16, bars=False, pane='191C2E')
        if not q:
            for j in range(4):                                                                       # louvres of the bell room
                z = zc + 1.0 + j * .42
                b.quad([o + n * .10 - u * .54 + Z * z, o + n * .10 + u * .54 + Z * z, o + n * .025 + u * .54 + Z * (z + .2), o + n * .025 - u * .54 + Z * (z + .2)], [col('board', .9)] * 2 + [col('board', .5)] * 2, n + Z)
    for z, e, h in ((zc - .12, .16, .26), (zt - .15, .22, .30)):
        b.box((tc.x, tc.y, z), X, Y, Z, (-tu - e, tu + e), (-tu - e, tu + e), (0, h), 'stone3', '', tone=(1, 1.05, .6), snow=True)
        if not q:
            for n, u, k in sides[:3]:
                b.quad([tc + n * (tu + e + .02) - u * (tu + e) + Z * (z + h - .06), tc + n * (tu + e + .02) + u * (tu + e) + Z * (z + h - .06), tc + n * (tu - .08) + u * (tu - .08) + Z * (z + h + .26), tc + n * (tu - .08) - u * (tu - .08) + Z * (z + h + .26)], 'snow', n + Z, 'S')
    if not q:
        for sx, sy in ((-1, -1), (1, -1), (-1, 1)):                                                   # corner stones, long and short
            for j in range(9):
                z = F + .1 + j * 1.12
                l0, l1 = (.62, .36) if j % 2 else (.36, .62)
                p = tc + V3((sx * (tu + .035), sy * (tu + .035), 0))
                cc = st(j, 70 + sx, 1.12)
                b.quad([p + Z * z, p - X * sx * l0 + Z * z, p - X * sx * l0 + Z * (z + .58), p + Z * (z + .58)], cc, (0, sy, 0))
                b.quad([p + Z * z, p - Y * sy * l1 + Z * z, p - Y * sy * l1 + Z * (z + .58), p + Z * (z + .58)], cc, (sx, 0, 0))
        for n, u, k in sides[:2]:                                                                    # the clock: no figures, only hands
            m = tc + n * (tu + .03) + Z * (zc - 1.75)
            ring = [u * math.cos(math.tau * j / 14) + Z * math.sin(math.tau * j / 14) for j in range(14)]
            for j in range(14):
                a, c_ = ring[j], ring[(j + 1) % 14]
                b.tri([m + a * .86, m + c_ * .86, m], ['cream', 'cream', col('cream', 1.05)], n)
                b.quad([m + n * .03 + a * .84, m + n * .03 + c_ * .84, m + n * .03 + c_ * 1.0, m + n * .03 + a * 1.0], 'gold', n)
            for a, l, w, o_ in ((math.radians(62), .70, .06, .05), (math.radians(150), .48, .08, .06)):
                d = u * math.cos(a) + Z * math.sin(a)
                s_ = d.cross(n)
                b.tri([m + n * o_ - s_ * w - d * .12, m + n * o_ + s_ * w - d * .12, m + n * o_ + d * l], 'dark', n)
        arch(b, tc - Y * tu + Z * (F + 6.1), X, -Y, .6, 1.7, q=0, ring=.12)
    # its helmet: a skirt, then a tall point of dark shingles; the snow holds on the skirt and in patches
    zs = zt + .15
    prof = [(tu * 1.16, zs), (tu * .86, zs + 1.25), (tu * .60, zs + 3.1), (.05, zs + 8.4)]
    n = 8
    ring = lambda i, j, o=0.0: tc + Z * prof[i][1] + (X * math.cos(math.tau * (j + .5) / n) + Y * math.sin(math.tau * (j + .5) / n)) * (prof[i][0] + o)
    for j in range(n):
        o = X * math.cos(math.tau * (j + 1) / n) + Y * math.sin(math.tau * (j + 1) / n) + Z * .4
        b.quad([ring(0, j), ring(0, j + 1), ring(1, j + 1), ring(1, j)], 'snow', o + Z, 'S')
        for i in (1, 2):
            k = (.85 + .3 * h2(j, i))
            b.quad([ring(i, j), ring(i, j + 1), ring(i + 1, j + 1), ring(i + 1, j)], [col(SHING, .9 * k)] * 2 + [col(SHING, 1.3 * k)] * 2, o)
        if not q and j % 8 not in (1, 6):
            f, g = .25 + .5 * h2(j, 9), .15 + .4 * h2(j, 10)
            up = o.normalized() * .05
            l0, l1 = ring(1, j) + up, ring(1, j + 1) + up
            m0, m1 = ring(1, j).lerp(ring(2, j), f + .2) + up, ring(1, j + 1).lerp(ring(2, j + 1), g + .1) + up
            b.quad([l0, l1, m1, m0], 'snow', o, 'S')
            if h2(j, 11) > .4:
                p0, p1 = ring(2, j).lerp(ring(3, j), .12) + up, ring(2, j + 1).lerp(ring(3, j + 1), .06) + up
                b.tri([p0, p1, ring(2, j).lerp(ring(3, j), .45) + up], 'snow', o, 'S')
    zk = prof[3][1]
    b.lathe([(.03, -.15), (.20, .10), (.20, .22), (.03, .42)], 6, 'gold', at=tc + Z * zk)
    b.beam(tc + Z * (zk + .35), tc + Z * (zk + 1.5), .09, .09, 'gold', up=Y, skip='F')
    b.beam(tc + X * -.36 + Z * (zk + 1.08), tc + X * .36 + Z * (zk + 1.08), .06, .09, 'gold')
    # ---- the door in the tower, two steps, a hood with snow, a lamp under it
    dc = V3((tc.x, u0, F))
    if q:
        b.quad([dc + V3((-.75, -.03, 0)), dc + V3((.75, -.03, 0)), dc + V3((.75, -.03, 2.5)), dc + V3((-.75, -.03, 2.5))], 'door', -Y)
        return b
    arch(b, dc + Z * .15, X, -Y, 1.5, 2.75, ring=.22, bars=False, pane='door', out=.06)
    for x in (-.5, -.17, .17, .5):
        b.quad([dc + V3((x - .015, -.025, .16)), dc + V3((x + .015, -.025, .16)), dc + V3((x + .015, -.025, 2.0)), dc + V3((x - .015, -.025, 2.0))], 'log2', -Y)
    b.box(dc, X, Y, Z, (-1.25, 1.25), (-.55, .05), (-.05, .15), 'stone3', 'DB', snow=True)
    hz = 3.45
    for sx in (-1, 1):
        e, t = dc + V3((sx * 1.45, 0, hz)), dc + V3((0, 0, hz + 1.1))
        out = V3((sx * 1.1, 0, 1.45)).normalized()
        P = lambda p, y, h: p + V3((0, y, 0)) + out * h
        b.quad([P(e, .05, .26), P(e, -.62, .26), P(t, -.62, .30), P(t, .05, .30)], 'snow', out, 'S')
        b.quad([P(e, -.62, 0), P(t, -.62, 0), P(t, -.62, .30), P(e, -.62, .26)], 'snow', -Y, 'S')
        b.quad([P(e, .05, 0), P(e, -.62, 0), P(e, -.62, .26), P(e, .05, .26)], 'snow', (sx, 0, -.2), 'S')
        b.quad([P(e, .05, 0), P(e, -.58, 0), P(t, -.58, 0), P(t, .05, 0)], col('board', .6), -out)
        b.quad([P(e, -.58, 0), P(t, -.58, 0), P(t, -.58, -.14), P(e, -.58, -.14)], 'beam', -Y)
        b.beam(dc + V3((sx * 1.2, .02, hz - .75)), dc + V3((sx * 1.2, -.5, hz + .05)), .10, .10, 'beam', up=X, skip='FB')
    b.beam(dc + V3((0, -.3, hz + .85)), dc + V3((0, -.3, hz + .45)), .03, .03, 'iron', up=Y, skip='FB')
    b.box(dc + V3((0, -.3, hz + .13)), X, Y, Z, (-.13, .13), (-.13, .13), (0, .32), 'lit2', '', 'G', tone=(1, 1, 1))
    b.box(dc + V3((0, -.3, hz + .45)), X, Y, Z, (-.18, .18), (-.18, .18), (0, .06), 'iron', '', snow=True)
    b.lamps.append((dc + V3((0, -.9, 0)), 5.0, .9))
    return b.shade(reach=.6, k=.38)


def pieces():
    S = [-60, -45, -34, -28] + [-24 + 2 * i for i in range(25)] + [28, 34, 45, 60]
    D = [-60, -45, -34, -28] + [-24 + 2 * i for i in range(25)] + [28, 34, 45, 60]
    y1, y2 = CR.y(739), CR.ground(742, -13)
    hs = dict(s=S, d=D, z=[[round(CR.ground(739 + s, d) - y1, 2) for d in D] for s in S])
    # (the church's own axes: file +X down the hill = s, file -Y towards the course = d)
    hc = dict(s=S, d=D, z=[[round(CR.ground(742 - d, -13 + s) - y2, 2) for d in D] for s in S])
    return {'steps': dict(levels=[steps(0), steps(1)], hill=hs), 'church': dict(levels=[church(0), church(1)], hill=hc)}
