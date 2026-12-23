"""Halfpipe ULTRA: the village church and the steps with the long handrail (nodes church, steps): places, sizes and the ridden rail as hk_church.py.
The lens comes down the hill and passes at 5 to 12 m: it sees the side towards the course (-Y) and the side up the hill (-X). Only those two are fine."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402
import hk_church as C0  # noqa: E402
import hu_home as UH  # noqa: E402

CR, st, WHITE, WHITE2, SHING = C0.CR, C0.st, C0.WHITE, C0.WHITE2, C0.SHING


# ------------------------------------------------------------------ the steps
def usteps():
    S0 = 739
    y0 = CR.y(S0)
    Zs = lambda s: CR.y(S0 + s) - y0
    R = CR.jump('q8')['rail']
    rs0, rs1 = R['s0'] - S0, R['s1'] - S0
    top = lambda s: R['y0'] + (R['y1'] - R['y0']) * (s - rs0) / (rs1 - rs0) - y0
    b = Bag()
    run, n, W, a0 = 1.0, 26, 3.15, -13.6
    for i in range(n):
        s0, s1 = a0 + i * run, a0 + (i + 1) * run
        L = Zs((s0 + s1) / 2) + .06
        low = Zs(s1 + run / 2) + .06 if i < n - 1 else Zs(s1) - .3
        D = [-W, -1.7 + .6 * (h2(i, 1) - .5), -.2 + .8 * (h2(i, 4) - .5), 1.5 + .6 * (h2(i, 2) - .5), W]
        for k in range(len(D) - 1):                                                                 # slabs with a worn round nose and a joint between them
            t = .9 + .25 * h2(i, k + 3)
            c0, c1, c2 = st(i, k, .72 * t), st(i, k, 1.14 * t), st(i, k, .60 * t)
            x0, x1, dz, r = D[k] + .012, D[k + 1] - .012, .012 * (h2(i, k + 8) - .5), .05
            b.quad([(x0, s0 + .42, L + dz), (x1, s0 + .42, L + dz), (x1, s1 - r, L + dz), (x0, s1 - r, L + dz)], [c0, c0, c1, c1], Z)
            b.quad([(x0, s1 - r, L + dz), (x1, s1 - r, L + dz), (x1, s1, L - r), (x0, s1, L - r)], col(c1, 1.22), Z + Y, 'T', [Z, Z, Y, Y])
            b.quad([(x0, s1, L - r), (x1, s1, L - r), (x1, s1 - .02, max(low, L - .42)), (x0, s1 - .02, max(low, L - .42))], [col(c1, .82)] * 2 + [c2] * 2, Y)
        b.quad([(-W, s1 - .06, L - .02), (W, s1 - .06, L - .02), (W, s1 - .06, max(low, L - .42)), (-W, s1 - .06, max(low, L - .42))], col('stone2', .35), Y)
        m, rows = 10, []                                                                            # snow in the back of every step, higher at the walls, trodden in the middle
        for k in range(m + 1):
            d = -W + 2 * W * k / m
            e = abs(d) / W
            w = min(.46, .20 + .22 * noise(i * 1.7, d * 1.3 + 4) + .20 * e ** 3)
            h = .055 + .05 * noise(d * 1.1, i * 2.3) + .10 * e ** 4
            rows.append([V3((d, s0 + .02, Zs(s0 + .10) + .03)), V3((d, s0 + .30, max(L + h, Zs(s0 + .30)))), V3((d, s0 + .42 + w * .7, L + h * .75)), V3((d, s0 + .42 + w, L - .012))])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .75) if j == 3 else mix('snow', 'run', .6 * noise(p.x, p.y)))
    # the cheek walls: squared stones under a thick quilt, a steel rail on posts
    N = 9
    for sd in (-1, 1):
        A = [a0 - .3 + (n * run + .6) * i / N for i in range(N + 1)]
        h = .52
        for i in range(N):
            s, t = A[i], A[i + 1]
            for d, nn, lo in ((sd * W, -sd, .3), (sd * (W + .48), sd, 1.3)):
                Zl = lambda q, f: Zs(q) - lo + (h + lo) * f
                b.quad([(d, s, Zl(s, 0)), (d, t, Zl(t, 0)), (d, t, Zl(t, 1)), (d, s, Zl(s, 1))], col('stone2', .45), (nn, 0, 0))
                F = [.02, .52, .98] if lo < 1 else [.36, .68, .98]
                for r_, (f0, f1) in enumerate(zip(F, F[1:])):
                    m = 3
                    for k in range(m):
                        o = .5 * (r_ % 2) / m
                        u0, u1 = max(0, (k - o * m) / m), min(1, (k + 1 - o * m) / m)
                        q0, q1 = s + (t - s) * u0 + .02, s + (t - s) * u1 - .02
                        stone(b, [V3((d, q0, Zl(q0, f0) + .02)), V3((d, q1, Zl(q1, f0) + .02)), V3((d, q1, Zl(q1, f1) - .015)), V3((d, q0, Zl(q0, f1) - .015))], (nn, 0, 0), st(i * 3 + k, 7 + r_, .85 + .35 * h2(i * 3 + k, r_)), d=.035, r=.03)
        for e, nn in ((0, -1), (N, 1)):
            s = A[e]
            b.quad([(sd * W, s, Zs(s) - .5), (sd * (W + .48), s, Zs(s) - .5), (sd * (W + .48), s, Zs(s) + h), (sd * W, s, Zs(s) + h)], [st(e, 7, .65), st(e, 7, .65), st(e, 8), st(e, 8)], (0, nn, 0))
        m, rows = 36, []
        for i in range(m + 1):
            s = a0 - .42 + (n * run + .84) * i / m
            z, w, k = Zs(s) + h, .07 * (noise(s * .8, sd * 3) - .5), sst(0, 2.2, min(i, m - i)) * .9 + .1
            u = .27 * (.8 + .45 * noise(s * .55, 5 * sd)) * k
            rows.append([V3((sd * (W + x), s, z + y)) for x, y in ((-.02, -.03), (-.09 + w, .02), (-.10 + w, u * .42), (-.01 + w, u * .84), (.22, u), (.47 - w, u * .84), (.58 - w, u * .42), (.57 - w, .02), (.50, -.03))])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j in (0, 1, 7, 8) else mix('snow', 'run', .6 * noise(p.y * .7, 3)))
        P = [V3((sd * (W + .24), a0 + .3 + (n * run - .6) * i / N, 0)) for i in range(N + 1)]
        for i, p in enumerate(P):
            p.z = Zs(p.y) + .92
            if 0 < i < N:
                pipe(b, p - Z * .66, p, .026, .026, 'steel2', 6)
        pipes(b, [P[0] + V3((0, -.02, -.62)), P[0] + V3((0, -.03, -.06))] + P[1:-1] + [P[-1] + V3((0, .03, -.06)), P[-1] + V3((0, .02, -.62))], .036, 'steel', 6)
    # the rail he slides on: the same line, a rounder tube with bent ends, stone posts with cushions
    r = R['r']
    pts = [V3((0, rs0 - .24, top(rs0) - r - .42)), V3((0, rs0 - .20, top(rs0) - r - .20)), V3((0, rs0 - .10, top(rs0) - r - .07))]
    pts += [V3((0, s, top(s) - r)) for s in [rs0 + (rs1 - rs0) * i / 8 for i in range(9)]]
    pts += [V3((0, rs1 + .10, top(rs1) - r - .10)), V3((0, rs1 + .18, top(rs1) - r - .24)), V3((0, rs1 + .20, top(rs1) - r - .46))]
    pipes(b, pts, r, lambda p, nn: col('steel', .92 + .95 * max(0, nn.z) ** 3), 12)
    for i in range(7):
        s = rs0 + .7 + (rs1 - rs0 - 1.4) * i / 6
        zt, zg, w = top(s) - 2 * r - .20, Zs(s) - .3, .21
        rbox(b, (0, s, 0), X, Y, Z, (-w, w), (-w, w), (zg, zt - .16), st(i, 60, 1.05), r=.035, skip='DT', tone=(1.1, 1.0, .6), grad=.12)
        rbox(b, (0, s, 0), X, Y, Z, (-w - .05, w + .05), (-w - .05, w + .05), (zt - .17, zt - .03), st(i, 61, 1.2), r=.03, tone=(1.1, 1.0, .6))
        for sx in (-1, 1):                                                                          # snow on it beside the steel foot
            pillow(b, (0, s, zt - .035), X, Y, Z, tuple(sorted((sx * .06, sx * (w + .04)))), (-w - .03, w + .03), .11, R=.05, nc=2, ns=1, over=.02, seed=i + sx, prof=0, hang=.01)
        pillow(b, (0, s, Zs(s) - .07), X, Y, Z, (-.55, .55), (-.62, .62), .26, R=.4, nc=3, ns=1, over=.04, seed=i + 5, hang=0, prof=[(0, 0), (.10, .55), (.26, .92)])
        pipe(b, (0, s, zt - .06), (0, s, zt + .22), .035, .035, 'steel2', 7)
        rbox(b, (0, s, zt - .03), X, Y, Z, (-.09, .09), (-.09, .09), (0, .02), 'steel2', r=.008, skip='D')
    b.shade(reach=.35, k=.35)
    return b.turned()


def pipes(b, P, r, co, n=8, m='T'):
    """a bent tube through the points P, closed at both ends"""
    P = [V3(p) for p in P]
    rows = []
    for i, p in enumerate(P):
        d0, d1 = (p - P[i - 1]).normalized() if i else None, (P[i + 1] - p).normalized() if i < len(P) - 1 else None
        d = ((d0 or d1) + (d1 or d0)).normalized()
        k = 1 / max(.5, d.dot(d1 or d0))
        up = X.cross(d).normalized()
        rows.append([p + X * r * math.sin(math.tau * q / n) + up * (r * k * math.cos(math.tau * q / n)) for q in range(n)])
    b.sheet(rows, (lambda p, nn, i, j: co(p, nn)) if callable(co) else co, up=None, m=m, close=True)
    for q in (0, -1):
        o = P[0] - P[1] if q == 0 else P[-1] - P[-2]
        for j in range(1, n - 1):
            b.tri([rows[q][0], rows[q][j], rows[q][j + 1]], col('steel', .8), o, m)
    return b


# ------------------------------------------------------------------ the church
def uarch(b, c, u, n, w, h, lit=False, ring=.17, pane=None, sub=4, out=.13, bars=True, sill=True, seed=1):
    """a pointed window in a deep moulded frame of stone, stone bars with a small rose, warm glass, snow on the sill. c = the middle of its lower edge on the wall"""
    c, u, n = V3(c), V3(u), V3(n)

    def P2(e):
        R = w + 2 * e
        L = [(-w / 2 - e, 0), (w / 2 + e, 0)]
        for k in range(sub + 1):
            a = math.radians(60 * k / sub)
            L.append((w / 2 + e - R * (1 - math.cos(a)), h - w * .87 + R * math.sin(a)))
        for k in range(sub - 1, -1, -1):
            a = math.radians(60 * k / sub)
            L.append((-w / 2 - e + R * (1 - math.cos(a)), h - w * .87 + R * math.sin(a)))
        return L
    at = lambda p, o: c + u * p[0] + Z * p[1] + n * o
    I = P2(0)
    N = len(I)
    mid = (0, h * .42)
    glass = lambda p: mix('lit2', 'lit', clamp((p[1] / h - .35) * 2)) if lit else (pane or mix('pane', 'pane2', clamp(p[1] / h * 1.2)))
    for i in range(N):
        j = (i + 1) % N
        b.tri([at(I[i], .015), at(I[j], .015), at(mid, .015)], [glass(I[i]), glass(I[j]), glass(mid)], n, 'G' if lit else 'T')
    prof = [(0, .012, .50), (0, out * .62, .80), (ring * .34, out * .62, 1.0), (ring * .46, out, 1.18), (ring * .92, out, 1.10), (ring, 0, .62)]
    for (e0, o0, t0), (e1, o1, t1) in zip(prof, prof[1:]):
        A, B = P2(e0), P2(e1)
        for i in range(1, N):
            j = (i + 1) % N
            m = ((at(A[i], 0) + at(A[j], 0)) / 2 - at(mid, 0)).normalized() * (-1 if o1 > o0 and e0 == e1 else 1 if o1 < o0 else 0)
            t = .92 + .18 * h2(i, seed)
            b.quad([at(A[i], o0), at(A[j], o0), at(B[j], o1), at(B[i], o1)], [col('stone3', t0 * t)] * 2 + [col('stone3', t1 * t)] * 2, n * .6 + m)
    if bars:
        hs = h - w * .87
        rbox(b, c, u, n, Z, (-.035, .035), (.0, out * .5), (0, hs + w * .16), 'stone3', r=.012, skip='FDT')
        for z in (.30, .60, .90):
            for sx in (-1, 1):
                b.quad([at((sx * .035, hs * z - .014), .045), at((sx * w / 2, hs * z - .014), .045), at((sx * w / 2, hs * z + .014), .045), at((sx * .035, hs * z + .014), .045)], 'iron', n)
        cc, r0, r1 = (0, hs + w * .38), w * .17, w * .235                                          # the little rose over the two lights
        k = 10
        for i in range(k):
            a0, a1 = math.tau * i / k, math.tau * (i + 1) / k
            p = lambda r, a, o: at((cc[0] + r * math.cos(a), cc[1] + r * math.sin(a)), o)
            b.quad([p(r0, a0, out * .48), p(r0, a1, out * .48), p(r1, a1, out * .48), p(r1, a0, out * .48)], [col('stone3', .92)] * 2 + [col('stone3', 1.1)] * 2, n)
    if sill:
        e = w / 2 + ring + .06
        rbox(b, c, u, n, Z, (-e, e), (0, out + .10), (-.14, 0), 'stone3', r=.03, skip='F', tone=(1.1, 1, .6))
        pillow(b, c - Z * .004, u, n, Z, (-e + .02, e - .02), (.0, out + .08), .17, R=.06, nc=2, ns=1, over=.035, seed=seed, prof=0, hang=.03)
    return b


def terrace(b, G, F, tx0, tx1, ty0, ty1):
    nx = 9
    for i in range(nx):
        a, c = tx0 + (tx1 - tx0) * i / nx, tx0 + (tx1 - tx0) * (i + 1) / nx
        z0 = min(F - .6, min(G(a, ty0), G(c, ty0)) - .1)
        b.quad([(a, ty0, z0 - .5), (c, ty0, z0 - .5), (c, ty0, F), (a, ty0, F)], col('stone2', .4), -Y)
        stones(b, (0, ty0, 0), X, -Y, (a, c), (z0, F - .02), ('stone', 'stone2'), seed=30 + i, w=(.7, 1.35), h=.60, gap=.05, d=.09, back=False)
    for i in range(4):                                                                              # the end down the hill: nobody looks back at it
        a, c = ty0 + (ty1 - ty0) * i / 4, ty0 + (ty1 - ty0) * (i + 1) / 4
        ga, gc = G(tx1, a) - .6, G(tx1, c) - .6
        b.quad([(tx1, a, ga), (tx1, c, gc), (tx1, c, F), (tx1, a, F)], [st(i, 3, .7)] * 2 + [st(i, 4, 1.1)] * 2, X)
    b.quad([(tx0, ty0, F), (tx1, ty0, F), (tx1, ty1, F), (tx0, ty1, F)], 'snow', Z, 'S')
    b.quad([(tx1, ty1, F), (tx0, ty1, F), (tx0, ty1, G(tx0, ty1) - .5), (tx1, ty1, G(tx1, ty1) - .5)], 'stone2', Y)
    P = [V3((tx0 + (tx1 - tx0) * i / 18, ty0, F)) for i in range(19)] + [V3((tx1, ty0 + (ty1 - ty0) * i / 5, F)) for i in range(1, 6)]
    rows = []
    for i, p in enumerate(P):
        o = V3((0, -1, 0)) if p.x < tx1 - .1 else X if p.y > ty0 + .1 else V3((1, -1, 0))
        w, k = .16 * (noise(i * .7, 4) - .5), .85 + .4 * noise(i * .45, 7)
        rows.append([p + o * .04 - Z * .10, p + o * (.20 + w) - Z * .06, p + o * (.25 + w) + Z * .10 * k, p + o * (.14 + w) + Z * .30 * k, p - o * .22 + Z * .46 * k, p - o * .8 + Z * .24 * k, p - o * 1.3 - Z * .05])
    b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j < 2 else mix('snow', 'run', .6 * noise(p.x, p.y)))
    for i in range(16):                                                                             # ice under the quilt
        x = tx0 + .6 + (tx1 - tx0 - 1) * (i + .7 * h2(i, 71)) / 16
        H = .14 + .5 * h2(i, 72) ** 2
        icicle(b, V3((x, ty0 - .16, F - .06)), H, .022 + .05 * H, 4)
    for x in (1.4, 4.6, 7.8):                                                                       # sloping piers of squared stones
        z0, z1, w = G(x, ty0 - .6) - .5, F - .75, .42
        m = max(2, round((z1 - z0) / .62))
        yf = lambda z: ty0 - .75 + .30 * (z - z0) / (z1 - z0)
        for k in range(m):
            a, c = z0 + (z1 - z0) * k / m, z0 + (z1 - z0) * (k + 1) / m
            t = .9 + .3 * h2(x, k)
            b.quad([(x - w, yf(a), a), (x + w, yf(a), a), (x + w, yf(c), c), (x - w, yf(c), c)], col('stone2', .4), -Y)
            stone(b, [V3((x - w, yf(a), a + .02)), V3((x + w, yf(a), a + .02)), V3((x + w, yf(c), c - .02)), V3((x - w, yf(c), c - .02))], -Y, st(x, 81 + k, t), d=.05, r=.04)
            for sx in (-1, 1):
                b.quad([(x + sx * w, yf(a), a), (x + sx * w, ty0, a), (x + sx * w, ty0, c), (x + sx * w, yf(c), c)], st(x, 81 + k, .85 * t), (sx, 0, 0))
        pillow(b, (x, ty0, z1 - .05), X, Y, Z, (-w - .02, w + .02), (-.47, .10), .36, R=.16, nc=3, ns=1, over=.05, seed=int(x), hang=.04)
    P = [V3((x, ty0, 0)) for x in (-3, -1.7, -.5, .8, 2, 3.2, 4.5, 5.8, 7, 8.2, 9.4, tx1)] + [V3((tx1, y, 0)) for y in (-3.4, -1, 2, ty1)]
    rows = []
    for i, p in enumerate(P):                                                                       # a bank of snow at its foot
        o = V3((0, -1, 0)) if p.x < tx1 - .1 else X if p.y > ty0 + .1 else V3((.7, -.7, 0))
        u = (.35 + 1.5 * sst(-3, 5, p.x)) * (.72 + .55 * noise(i * .8, 31))
        g = lambda e: (p + o * e).xy
        rows.append([V3((*g(e), G(*g(e)) + h)) for e, h in ((-.05, u), (.4, u * .93), (.9, u * .66), (1.7, u * .22), (2.7, -.12))])
    b.sheet(rows, lambda p, nn, i, j: mix('snow', 'run', .7 * noise(p.x * .8, p.z)))


def uchurch():
    y0 = CR.ground(742, -13)
    G = lambda x, y: CR.ground(742 + x, -13 - y) - y0
    F = 2.2
    b = Bag()

    def wall(pts, out, k=1.0, nu=1, nv=1, seed=1):                                                 # lime plaster: a little uneven in tone, darker at the foot
        p = [V3(q) for q in pts]
        at = lambda x, y: p[0].lerp(p[1], x).lerp(p[3].lerp(p[2], x), y)
        cc = lambda x, y: col(mix(WHITE2, WHITE, clamp(y * 1.4 + .35 * (noise(x * nu * .9 + seed, y * nv * .9) - .5))), k * (.80 + .22 * y + .10 * (noise(x * nu * 1.3, y * nv * 1.7 + seed) - .5)))
        for i in range(nu):
            for j in range(nv):
                K = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
                b.quad([at(*q) for q in K], [cc(*q) for q in K], out)
    terrace(b, G, F, -7.4, 10.8, -5.0, 6.0)
    # ---- the nave
    nx0, nx1, y1, y2, ez = -3.75, 6.4, -3.1, 4.9, F + 5.6
    yr, rz = (y1 + y2) / 2, ez + 5.2
    wall([(nx0, y1, F - .1), (nx1, y1, F - .1), (nx1, y1, ez), (nx0, y1, ez)], -Y, nu=9, nv=5, seed=4)
    wall([(nx0, y2, F - .1), (nx1, y2, F - .1), (nx1, y2, ez), (nx0, y2, ez)], Y)
    for x, o in ((nx0, -X), (nx1, X)):
        wall([(x, y1, F - .1), (x, y2, F - .1), (x, y2, ez), (x, y1, ez)], o)
        b.tri([(x, y1, ez), (x, y2, ez), (x, yr, rz)], [WHITE, WHITE, col(WHITE, .92)], o)
    stones(b, (0, y1 - .02, 0), X, -Y, (nx0, nx1), (F - .1, F + .85), ('stone3', 'stone'), seed=9, w=(.5, 1.0), h=.45, gap=.03, d=.08)
    roll(b, [(nx0 + (nx1 - nx0) * i / 14, y1 - .06, F + .83) for i in range(15)], .22, .16, seed=3)
    b.quad([(nx0, y2 + .09, F - .1), (nx1, y2 + .09, F - .1), (nx1, y2 + .09, F + .85), (nx0, y2 + .09, F + .85)], 'stone', Y)
    for i, x in enumerate((-2.35, .05, 2.45, 4.85)):
        uarch(b, (x, y1, F + 1.7), X, -Y, .95, 3.2, lit=i >= 2, seed=i)
        C0.arch(b, (x, y2, F + 1.7), X, Y, .95, 3.2, q=1)
    for i, x in enumerate((-1.15, 1.25, 3.65, 5.95)):                                               # buttresses in two steps with cushions
        w, z, d0, d1 = .27, F + 4.3, .85, .30
        rbox(b, (x, y1, 0), X, -Y, Z, (-w, w), (0, d0), (F - .1, F + 2.4), WHITE, r=.03, skip='FDT', tone=(1, .98, .6), grad=.08)
        rbox(b, (x, y1, 0), X, -Y, Z, (-w, w), (0, d1), (F + 2.3, z), WHITE, r=.03, skip='FDT', tone=(1, 1.0, .6))
        for zz, da, db in ((F + 2.4, d1 - .02, d0), (z, 0, d1)):
            rbox(b, (x, y1, zz), X, -Y, Z, (-w - .05, w + .05), (0, db + .05), (-.09, .02), 'stone3', r=.025, skip='F', tone=(1.1, 1, .6))
            pillow(b, (x, y1, zz + .015), X, -Y, Z, (-w - .04, w + .04), (da, db + .04), .26, R=.12, nc=2, ns=1, over=.045, seed=i * 3 + int(zz), hang=.04, prof=[(-.045, -.10), (-.06, .4), (.06, .92)])
        for kx in (-1, 1):
            for j in range(3):                                                                      # corner stones shine through the plaster
                rbox(b, (x, y1, F + .1 + j * .78), X, -Y, Z, tuple(sorted((kx * (w - .20 - .10 * (j % 2)), kx * (w + .012)))), (d0 - .22 - .1 * ((j + 1) % 2), d0 + .012), (0, .40), st(j, 70 + i, 1.12), r=.02, skip='FDT' + ('L' if kx > 0 else 'R'))
    # the roof: a steep quilt
    W, L = (y2 - y1) / 2 + .55, (nx1 - nx0) / 2 + .475
    cx, z1, z2 = (nx0 + nx1) / 2 + .025, rz + .25, ez - .22
    pit = (z1 - z2) / W
    put = lambda x, v, z: V3((cx + v, yr + x, z))
    UH.roofsnow(b, W, L, z1 - .14, None, -1, 6, 0, .52, pit, (99, 1, 0), put, 10)
    for sg in (-1, 1):
        b.quad([put(0, -L, z1 - .34), put(0, L, z1 - .34), put(sg * (W - .02), L, z2 - .28), put(sg * (W - .02), -L, z2 - .28)], col('beam', .5), -Z + Y * sg * .2)
        for v, o in ((-L + .01, -X), (L - .01, X)):
            b.quad([put(0, v, z1 - .02), put(sg * W, v, z2 - .02), put(sg * W, v, z2 - .30), put(0, v, z1 - .34)], [col('beam', .9)] * 2 + [col('beam', .6)] * 2, o)
    rbox(b, put(-W + .02, 0, z2), Y, X, Z, (-.06, .03), (-L, L), (-.28, .02), 'beam', r=.025, skip='FBT', tone=(1, .95, .5))
    b.quad([put(W, -L, z2), put(W, L, z2), put(W, L, z2 - .28), put(W, -L, z2 - .28)], col('beam', .8), Y)
    for i in range(18):                                                                             # rafter heads, ice between them
        v = -L + .3 + (2 * L - .6) * i / 17
        rbox(b, put(-W + .06, v, z2 - .16), Y, X, Z, (0, .52), (-.06, .06), (-.12, .06), 'log', r=.02, skip='RT', tone=(1, .9, .5))
        if h2(i, 5) > .3:
            H = .16 + .6 * h2(i, 6) ** 2
            icicle(b, put(-W - .10, v + .25, z2 - .02), H, .02 + .05 * H, 4)
    # ---- the round choir
    ax, r, az, na = nx1, 2.55, F + 4.7, 5
    A = [math.pi * (-.5 + i / na) for i in range(na + 1)]
    c = lambda a, rr, z: V3((ax + rr * math.cos(a), yr + rr * math.sin(a), z))
    for i in range(na):
        o = V3((math.cos((A[i] + A[i + 1]) / 2), math.sin((A[i] + A[i + 1]) / 2), 0))
        wall([c(A[i], r, F - .1), c(A[i + 1], r, F - .1), c(A[i + 1], r, az), c(A[i], r, az)], o, nu=2, nv=3, seed=i)
        m = (c(A[i], r, F + 1.6) + c(A[i + 1], r, F + 1.6)) / 2
        if i in (1, 2, 3):
            (uarch if i == 1 else C0.arch)(b, m, Z.cross(o), o, .72, 2.5, lit=i == 2, ring=.13)
    A2 = [math.pi * (-.5 + i / 10) for i in range(11)]
    cs = lambda a: math.cos(math.pi / na / 2) / math.cos(((a + math.pi / 2 + 1e-9) % (math.pi / na)) - math.pi / na / 2)        # the corners of the five-sided roof
    ro = [[c(a, (r + .36) * cs(a), az - .12), c(a, (r + .50) * cs(a), az - .06), c(a, (r + .54) * cs(a), az + .14), c(a, (r + .36) * cs(a), az + .36), c(a, r * .80 * cs(a), az + 1.45), c(a, r * .42, az + 2.55), V3((ax - .02, yr, az + 3.35))] for a in A2]
    b.sheet(ro, lambda p, nn, i, j: mix('snow', 'rut', .8) if j < 2 else mix('snow', 'run', .5 * noise(p.x, p.z)))
    for i in range(na):
        b.quad([c(A[i], r + .38, az - .12), c(A[i + 1], r + .38, az - .12), c(A[i + 1], r, az - .25), c(A[i], r, az - .25)], col('beam', .6), -Z)
    tower(b, G, F, wall)
    return b.shade(reach=.55, k=.38)


def tower(b, G, F, wall):
    x0, x1, u0, u1, zt = -8.3, -3.7, -4.35, .25, F + 14.3
    tc, tu = V3(((x0 + x1) / 2, (u0 + u1) / 2, 0)), (x1 - x0) / 2
    zc = F + 10.4
    sides = ((-Y, X, 0), (-X, -Y, 1), (X, Y, 2), (Y, -X, 3))
    for n, u, k in sides:
        near = k < 2
        for z0, z1, e, dk in ((F - .4 if k != 1 else F - .6, zc, 0, .90), (zc, zt, -.10, 1.0)):
            o = tc + n * (tu + e)
            wall([o - u * (tu + e) + Z * z0, o + u * (tu + e) + Z * z0, o + u * (tu + e) + Z * z1, o - u * (tu + e) + Z * z1], n, dk, nu=4 if near else 1, nv=(8 if e == 0 else 3) if near else 1, seed=k * 5)
        o = tc + n * (tu - .10)
        if near:
            uarch(b, o + Z * (zc + .85), u, n, 1.15, 2.5, ring=.18, bars=False, pane='191C2E', seed=k)
            for j in range(6):                                                                      # louvres of the bell room
                rbox(b, o + Z * (zc + 1.02 + j * .29), u, (n + Z * -.55).normalized(), (Z + n * .55).normalized(), (-.56, .56), (.02, .13), (0, .035), 'board', r=.01, skip='FLR', tone=(1.1, .9, .5))
            for q in range(13):                                                                     # field stones where the plaster has gone
                z, x = F + .9 + 8.8 * h2(q, 40 + k), (h2(q, 43 + k) - .5) * (2 * tu - 1.6)
                if any(abs(z - zz) < d_ and abs(x) < e_ for zz, d_, e_ in ((zc - 1.75, 1.35, 1.3), (F + 6.9, 1.4, .8), (F + 2.0, 3.2, 1.9) if k == 0 else (0, 0, 0))):
                    continue
                w_, h_ = .20 + .16 * h2(q, 47), .11 + .08 * h2(q, 48)
                p = tc + n * (tu - .012) + u * x + Z * z
                stone(b, [p - u * w_ - Z * h_, p + u * w_ * .9 - Z * h_ * .9, p + u * w_ + Z * h_, p - u * w_ * .9 + Z * h_ * 1.1], n, st(q, 50, 1.05), d=.035, r=.03)
        elif k == 2:
            C0.arch(b, o + Z * (zc + .85), u, n, 1.15, 2.5, q=0, ring=.16, bars=False, pane='191C2E')
    for z, e, h in ((zc - .12, .16, .26), (zt - .15, .22, .30)):                                    # two bands with a roll of snow
        rbox(b, (tc.x, tc.y, z), X, Y, Z, (-tu - e, tu + e), (-tu - e, tu + e), (0, h), 'stone3', r=.045, tone=(1, 1.05, .6))
        rbox(b, (tc.x, tc.y, z), X, Y, Z, (-tu - e * .45, tu + e * .45), (-tu - e * .45, tu + e * .45), (-.14, .01), 'stone3', r=.03, skip='T', tone=(1, .85, .5))
        for n, u, k in sides[:3]:
            roll(b, [tc + n * (tu + e - .13) + u * (tu + e - .06) * (-1 + 2 * i / 9) + Z * (z + h - .03) for i in range(10)], .30, .26, seed=int(z) + k)
            for q in range(6 if k < 2 else 0):
                H = .12 + .42 * h2(q, z + k) ** 2
                icicle(b, tc + n * (tu + e + .01) + u * (tu + e) * (-.86 + 1.7 * (q + .5 * h2(q, k)) / 6) + Z * (z + .02), H, .02 + .05 * H, 4)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1)):                                                     # corner stones that go round the corner
        for j in range(10):
            z = F + .05 + j * 1.0
            l0, l1 = (.66, .40) if j % 2 else (.40, .66)
            rbox(b, tc + V3((sx * tu, sy * tu, z)), X * sx, Y * sy, Z, (-l0 * (.92 + .16 * h2(j, sx)), .05), (-l1 * (.92 + .16 * h2(j, sy + 4)), .05), (0, .62), st(j, 70 + sx, 1.10), r=.045, skip='LF', tone=(1.1, 1.0, .6), top=1.15)
    for n, u, k in sides[:2]:                                                                       # the clock: marks for the hours, no figures
        m = tc + n * (tu + .02) + Z * (zc - 1.75)
        N = 28
        R_ = [u * math.cos(math.tau * j / N) + Z * math.sin(math.tau * j / N) for j in range(N)]
        G_ = [(1.06, -.02, .6), (1.02, .08, 1.1), (.90, .09, 1.25), (.84, .03, .7)]
        for j in range(N):
            a, c_ = R_[j], R_[(j + 1) % N]
            b.tri([m + a * .84 + n * .03, m + c_ * .84 + n * .03, m + n * .03], ['cream', 'cream', col('cream', 1.08)], n)
            for (r0, o0, t0), (r1, o1, t1) in zip(G_, G_[1:]):
                b.quad([m + a * r0 + n * o0, m + c_ * r0 + n * o0, m + c_ * r1 + n * o1, m + a * r1 + n * o1], [col('gold', t0)] * 2 + [col('gold', t1)] * 2, n * .5 + (a if o1 > o0 + .02 else -a if o1 < o0 - .02 else n) * .8)
        for j in range(12):
            d = u * math.cos(math.tau * j / 12) + Z * math.sin(math.tau * j / 12)
            s_ = d.cross(n)
            l, w = (.17, .035) if j % 3 == 0 else (.11, .02)
            b.quad([m + n * .04 + d * (.78 - l) - s_ * w, m + n * .04 + d * (.78 - l) + s_ * w, m + n * .04 + d * .78 + s_ * w, m + n * .04 + d * .78 - s_ * w], 'dark', n)
        for a, l, w, o_ in ((math.radians(62), .68, .05, .055), (math.radians(150), .46, .07, .07)):
            d = u * math.cos(a) + Z * math.sin(a)
            s_ = d.cross(n)
            K = [m + n * o_ - d * .14 - s_ * w * .5, m + n * o_ - d * .14 + s_ * w * .5, m + n * o_ + d * l * .72 + s_ * w, m + n * o_ + d * l, m + n * o_ + d * l * .72 - s_ * w]
            b.quad([K[0], K[1], K[2], K[4]], 'dark', n)
            b.tri([K[2], K[3], K[4]], 'dark', n)
        b.lathe([(.06, 0), (.05, .03), (0, .04)], 8, 'gold', at=m + n * .07, axis=n)
        roll(b, [m + n * .05 + (u * math.cos(a) + Z * math.sin(a)) * 1.04 for a in [math.radians(40 + 100 * i / 8) for i in range(9)]], .16, .12, seed=k + 3)
    uarch(b, tc - Y * tu + Z * (F + 6.1), X, -Y, .6, 1.7, ring=.13, seed=8)
    # ---- the helmet: a skirt under snow, then rows of shingles up to the point
    zs, n = zt + .15, 8
    prof = [(tu * 1.16, zs), (tu * .86, zs + 1.25), (tu * .60, zs + 3.1), (.05, zs + 8.4)]
    dv = lambda j: X * math.cos(math.tau * (j + .5) / n) + Y * math.sin(math.tau * (j + .5) / n)

    def rad(z):
        for (r0, z0), (r1, z1) in zip(prof[1:], prof[2:]):
            if z <= z1:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return prof[-1][0]
    b.lathe([(tu * 1.12, zs - .05), (tu * 1.20, zs - .04), (tu * 1.23, zs + .14), (tu * 1.15, zs + .34), (tu * 1.02, zs + .82), (tu * .92, zs + 1.32), (tu * .80, zs + 1.52)], 20, lambda p, nn, i, j: mix('snow', 'rut', .8) if i < 2 else mix('snow', 'run', .6 * noise(p.x * 1.2, p.y * 1.2 + p.z)), at=tc, m='S')
    b.lathe([(tu * .9, zs - .04), (tu * 1.14, zs - .04)], 20, col('beam', .5), at=tc)
    z, k = zs + 1.30, 0
    while z < prof[3][1] - .05:
        h = .46 - .012 * k
        z1 = min(prof[3][1], z + h)
        r0, r1 = rad(z) + .045, rad(z1 + .06)
        for j in range(n):
            a, c_ = dv(j), dv(j + 1)
            o = (a + c_).normalized()
            m = max(1, round(r0 * .77 / .36))
            for q in range(m):
                p = lambda f, r, zz: tc + a.lerp(c_, f) * r + Z * zz
                f0, f1, t = q / m, (q + 1) / m, .84 + .42 * h2(q + j * 5, k * 3 + 1)
                g = .012 / max(r0, .1)
                fr = h2(q + j * 7, k + 60) > .80 and z < zs + 6
                cc = mix(SHING, 'broke', .45 if fr else .06 * h2(j, k))
                b.quad([p(f0 + g, r0, z), p(f1 - g, r0, z), p(f1 - g * .3, r1, z1 + .06), p(f0 + g * .3, r1, z1 + .06)], [col(cc, 1.18 * t)] * 2 + [col(cc, .78 * t)] * 2, o + Z * .2)
            b.quad([tc + a * r0 + Z * z, tc + c_ * r0 + Z * z, tc + c_ * (r0 - .05) + Z * z, tc + a * (r0 - .05) + Z * z], col(SHING, .4), -Z)
        z, k = z1, k + 1
    for j in range(n):                                                                              # snow that stayed on the ribs
        l, z0_, m = 1.0 + 2.6 * h2(j, 81), zs + 1.45, 5
        roll(b, [tc + dv(j) * (rad(z0_ + l * i / m) + .03) + Z * (z0_ + l * i / m) for i in range(m + 1)], .30 * (1 - .06 * l), .10, seed=j + 90, n=(dv(j) + Z * .3).normalized())
    zk = prof[3][1]
    b.lathe([(.05, -.25), (.07, -.05), (.17, .06), (.21, .17), (.17, .28), (.05, .38), (.03, .46)], 10, lambda p, nn, i, j: col('gold', .85 + .5 * max(0, nn.z)), at=tc + Z * zk)
    rbeam(b, tc + Z * (zk + .35), tc + Z * (zk + 1.5), .09, .09, 'gold', up=Y, r=.02, skip='F')
    rbeam(b, tc + X * -.36 + Z * (zk + 1.08), tc + X * .36 + Z * (zk + 1.08), .06, .09, 'gold', r=.02)
    # ---- the door: oak boards on long hinges in a deep arch, a hood with snow on curved brackets, a lamp
    dc = V3((tc.x, u0, F))
    uarch(b, dc + Z * .15, X, -Y, 1.5, 2.75, ring=.26, bars=False, pane='door', out=.20, sill=False, sub=6)
    for i in range(7):
        x = -.70 + 1.4 * i / 7
        t = min(2.62, .15 + 2.75 - 1.5 * .87 + 1.5 * math.sqrt(max(0, 1 - ((abs(x + .1) + .85) / 1.5) ** 2)))
        rbox(b, dc, X, -Y, Z, (x + .005, x + .195), (.0, .055 + .008 * (i % 2)), (.15, t), col('door', .85 + .3 * h2(i, 5)), r=.014, skip='FD', tone=(1, 1, .6), grad=.15)
    for z in (.62, 1.72):
        for sx in (-1, 1):
            rbox(b, dc, X, -Y, Z, tuple(sorted((sx * .70, sx * .14))), (.06, .085), (z - .035, z + .035), 'iron', r=.012, skip='F', tone=(1.3, 1.25, .8))
            b.lathe([(.06, 0), (.045, .02), (0, .026)], 6, col('iron', 1.35), at=dc + V3((sx * .14, -.063, z)), axis=-Y)
    for sx in (-1, 1):
        b.lathe([(.05, 0), (.05, .02), (.03, .035), (0, .04)], 8, 'gold', at=dc + V3((sx * .07, -.06, 1.22)), axis=-Y)
    for w, d, z in ((1.55, .95, -.05), (1.25, .55, .15)):
        rbox(b, dc, X, -Y, Z, (-w, w), (-.05, d), (z - .3, z), 'stone3', r=.04, skip='FD', tone=(1, .95, .6))
        for sx in (-1, 1):                                                                          # swept in the middle, snow left and right
            pillow(b, dc + Z * (z - .005), X, -Y, Z, tuple(sorted((sx * .62, sx * (w - .03)))), (.12 if d < .6 else .52, d - .03), .13, R=.10, nc=3, ns=1, over=.03, seed=int(w * 9) + sx, hang=.02, prof=0)
    hz = 3.45
    for sx in (-1, 1):
        e, t = dc + V3((sx * 1.45, 0, hz)), dc + V3((0, 0, hz + 1.1))
        out, al = V3((sx * 1.1, 0, 1.45)).normalized(), (t - e).normalized()
        l = (t - e).length
        for i in range(5):
            y = -.66 + .70 * i / 5
            rbox(b, e, al, Y, out, (-.04, l), (y + .004, y + .136), (-.035, .03), col('board', .85 + .3 * h2(i, 9)), r=.012, skip='BRT' if i else 'RT', tone=(1, 1, .55))
        rows = []
        for i in range(8):
            f = i / 7
            y, k = .03 - .76 * f, sst(1.0, .80, f)
            rows.append([e - al * .06 + out * .02 + Y * y, e - al * (.14 + .05 * h2(i, 3)) + out * .10 * k + Y * y, e - al * .06 + out * .27 * k + Y * y, e + al * l * .4 + out * (.33 + .05 * h2(i, 4)) * k + Y * y, t + Z * (.42 * k + .02) + Y * y])
        b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j == 0 or i == 7 else 'snow', up=out)
        B_ = [dc + V3((sx * 1.2, -.03, hz - .95)), dc + V3((sx * 1.2, -.20, hz - .55)), dc + V3((sx * 1.2, -.45, hz - .22)), dc + V3((sx * 1.2, -.62, hz + .12))]
        rbeam(b, dc + V3((sx * 1.2, -.05, hz - 1.15)), dc + V3((sx * 1.2, -.05, hz + .14)), .11, .10, 'beam', up=Y, r=.02, skip='B')
        for p0, p1 in zip(B_, B_[1:]):
            rbeam(b, p0 - (p1 - p0) * .05, p1 + (p1 - p0) * .05, .09, .10, 'beam', up=X, r=.02, skip='FB')
    uicicles(b, dc + V3((-1.3, -.70, hz + .08)), dc + V3((-.2, -.72, hz + .95)), 5, seed=4, lo=.08, hi=.34, k=4)
    uicicles(b, dc + V3((.2, -.72, hz + .95)), dc + V3((1.3, -.70, hz + .08)), 5, seed=7, lo=.08, hi=.30, k=4)
    q = dc + V3((0, -.36, hz + .50))
    pipe(b, q, q + Z * .45, .014, .014, 'iron', 5)
    b.lathe([(.02, .06), (.17, -.02), (.19, -.05)], 6, ['iron', 'iron', col('iron', .8)], at=q)
    b.lathe([(.125, -.05), (.135, -.18), (.095, -.34)], 6, ['lit', 'lit2', 'lit'], at=q, m='G')
    b.lathe([(.12, -.33), (.07, -.38), (0, -.40)], 6, 'iron', at=q)
    b.lamps.append((dc + V3((0, -.9, 0)), 5.0, .9))
    return b


def pieces():
    return {'steps': dict(levels=[usteps(), C0.steps(0), C0.steps(1)]), 'church': dict(levels=[uchurch(), C0.church(0), C0.church(1)])}


if __name__ == '__main__':
    box = lambda b: [[round(f(getattr(v, k) for v in b.V), 2) for k in 'xyz'] for f in (min, max)]
    for n, d in pieces().items():
        print(n, [tris(b)['all'] for b in d['levels']], box(d['levels'][0]), 'old', box(d['levels'][1]))
