"""Halfpipe ULTRA: the houses beside the way again, same places, sizes and colours as hk_street.py, every part made for real.
uhome(name, 0) near (about 9,000 triangles), uhome(name, 1) middle (about 2,000); far away the houses of hk_street.py stay as they are.
He sees the gable towards the hill ('up'), the long side at the way and the roof; the other two sides stay simple."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402
import hk_street as ST  # noqa: E402

SPEC, U, Q, PITCH, OV, OE, TH = ST.SPEC, ST.U, ST.Q, ST.PITCH, ST.OV - .16, ST.OE - .11, ST.TH          # (the boards end a little earlier: the thick roll of snow hangs over them as far as the whole roof of High, not further)

# where the snow slid off the roof at the way: middle along the house, half length, how far up
SLID = {'home_l1': (2.7, 1.9, 1.25), 'home_l2': (-2.6, 1.6, 1.1), 'home_l3': (-1.5, 2.2, 1.5), 'home_r1': (-2.9, 1.9, 1.3), 'home_r2': (2.0, 1.7, 1.15), 'home_r3': (1.0, 2.2, 1.45), 'home_bl': (2.4, 2.0, 1.3), 'home_br': (-2.2, 2.0, 1.3)}
EDGE = [(.05, -.03, 0), (-.12, -.10, 0), (-.27, .0, .16), (-.25, .04, .52), (-.07, 0, .86), (.36, 0, 1.0)]                # inwards from the roof's edge, metres, part of the snow's height
EDGE1 = [(.05, -.03, 0), (-.18, -.06, .06), (-.26, .04, .40), (-.05, 0, .86), (.36, 0, 1.0)]


def roofsnow(b, W, L, yr, name, sg, seed, q=0, th=TH + .06, PITCH=PITCH, spot=None, Q=Q, nv=None):
    """a thick quilt: a rolled lip that hangs over, soft folds where it creeps down, a round ridge, one place where it slid off"""
    board = lambda x: yr + .14 - abs(x) * PITCH
    sv, sl, sd_ = spot or SLID[name]
    E = EDGE if q == 0 else EDGE1
    slide = lambda sx, v: sd_ * sst(1, .35, abs(v - sv) / sl) if sx == sg else 0.0
    inn = (.12, .26, .42, .60, .80, 1.0) if q == 0 else (.3, .62, 1.0)
    xs = [(sx, i, None) for sx in (-1,) for i in range(len(E))] + [(-1, None, t) for t in inn] + [(1, None, t) for t in reversed(inn[:-1])] + [(1, i, None) for i in reversed(range(len(E)))]
    nv = nv or (12 if q == 0 else 6)
    vs = [(-1, i, None) for i in range(len(E))] + [(0, None, -1 + 2 * (k + 1) / (nv + 1)) for k in range(nv)] + [(1, i, None) for i in reversed(range(len(E)))]
    R = 1.2
    info = {}

    def pt(X_, V_):
        sx, i, t = X_
        sv_, j, tv = V_
        ring_ = min(i if i is not None else 99, j if j is not None else 99)
        # along the house
        if j is not None:
            d = E[j][0] if i is None or j <= i else max(E[i][0], E[j][0])
            v = sv_ * (L - d)
        else:
            v = tv * (L - .36)
        W_ = W - slide(sx, clamp(v, -L, L))
        if i is not None:
            d = E[i][0] if j is None or i <= j else max(E[i][0], E[j][0])
            k = 1 + .5 * (noise(v * .55, seed + 2) - .5) + .35 * (noise(v * 1.7, seed) - .5)
            x = W_ - d * (k if d < 0 else 1)
        else:
            x = (W_ - .36) * (1 - t)
        # round corners
        ca, cb = x - (W_ - R), abs(v) - (L - R)
        if ca > 0 and cb > 0:
            m = max(ca, cb) / math.hypot(ca, cb)
            x, v = W_ - R + ca * m, math.copysign(L - R + cb * m, v)
        if ring_ != 99:
            _, zz, f = E[ring_]
        else:
            zz, f = 0, 1.0
        xr = min(x, W_)
        y = yr + .14 - PITCH * (math.sqrt(xr * xr + .30) - (0 if xr > 2 else .0))
        h = th * f * (.80 + .42 * noise(x * .55 * sx + seed, v * .42 + 3))
        if f > .9:
            h += .055 * math.sin((W_ - x) * 5.2 + 1.7 * noise(v * .7, seed + 5)) * sst(3.0, .5, W_ - x) * f                                                  # folds near the eaves
            h += .10 * (noise(x * 1.3 * sx, v * 1.1 + seed) - .5)
            h -= .16 * sst(1.0, .0, abs(v - sv) / (sl * 1.5)) * sst(2.6, .4, W_ - x) * (1 if sx == sg else 0)
        z = max(y, board(xr) - .01 if ring_ == 0 else -99) + zz + h
        info[len(info)] = 0
        return Q(sx * x, v, z)

    def co(p, n, i, j):
        r = min(xs[j][1] if xs[j][1] is not None else 99, vs[i][1] if vs[i][1] is not None else 99)
        if r <= (1 if q == 0 else 0):
            return mix('snow', 'broke', .75)
        if r <= (2 if q == 0 else 1):
            return mix('snow', 'rut', .75)
        return mix(mix('snow', 'rut', .45 * clamp(1.4 - n.z * 1.45)), 'run', .75 * noise(p.x * .8, p.y * .8))
    b.sheet([[pt(x, v) for x in xs] for v in vs], co)
    return slide


def shingles(b, W, L, yr, name, sg, seed, slide, q=0):
    """the bare place at the eaves: rows of split shingles, frost on them, a round log that holds the snow"""
    board = lambda x: yr + .14 - abs(x) * PITCH
    sv, sl, dp = SLID[name]
    v0, v1 = sv - sl - .2, sv + sl + .2
    up = (Z + X * sg * PITCH).normalized()
    b.quad([Q(sg * (W - .01), v0, board(W) - .012), Q(sg * (W - .01), v1, board(W) - .012), Q(sg * (W - dp - .35), v1, board(W - dp - .35) - .012), Q(sg * (W - dp - .35), v0, board(W - dp - .35) - .012)], col('board2', .5), up)
    if q:
        b.quad([Q(sg * (W + .02), v0, board(W + .02) + .02), Q(sg * (W + .02), v1, board(W + .02) + .02), Q(sg * (W - dp - .3), v1, board(W - dp - .3) + .02), Q(sg * (W - dp - .3), v0, board(W - dp - .3) + .02)], [col('board2', .9), col('board', .8), 'log', 'log2'], up)
        return b
    rows = math.ceil((dp + .3) / .29)
    for r in reversed(range(rows)):
        x0, x1 = W + .05 - r * .29, W + .05 - r * .29 - .40
        v = v0 - .14 * (r % 2)
        k = 0
        while v < v1:
            w = .27 + .17 * h2(k, seed + r)
            if W - slide(sg, v + w / 2) - .5 < x0:
                t, e = .72 + .55 * h2(k * 1.3, seed + r * 3), .02 * (h2(k, r) - .5)
                c = mix('board', mix('board2', 'broke', .30), h2(k * 2.1, r + seed))
                a, d = .034 + e, .008
                P = lambda x, v_, h: Q(sg * x, v_, board(x) + h)
                jx = x0 + .05 * (h2(k, r + 9) - .5)
                b.quad([P(jx, v + .008, a), P(jx, v + w - .008, a), P(x1, v + w - .008, d), P(x1, v + .008, d)], [col(c, 1.12 * t), col(c, 1.05 * t), col(c, .72 * t), col(c, .72 * t)], up)
                b.quad([P(jx, v + .008, a), P(jx, v + w - .008, a), P(jx, v + w - .008, -.006), P(jx, v + .008, -.006)], [col(c, .55 * t)] * 4, X * sg)
            v, k = v + w, k + 1
    x = W - .12
    pipe(b, Q(sg * x, sv - sl * .92, board(x) + .15), Q(sg * x, sv + sl * .92, board(x) + .15), .075, .068, lambda p, n, i, j: col('log', 1.35 if n.z > .3 else .8), 7, ends=True)
    for e in (-.7, 0, .7):
        y = sv + sl * e
        rbeam(b, Q(sg * (x + .05), y, board(x + .05) - .04), Q(sg * (x + .11), y, board(x + .11) + .27), .05, .035, 'iron', up=U, r=.01, skip='')
        roll(b, [Q(sg * x, y + d, board(x) + .215) for d in (-.36, -.12, .12, .36)], .12, .07, seed=seed + int(e * 10))
    return b


def barge(b, p0, p1, n, w=.30, t=.05, co='board', step=.58):
    """a gable board with a sawn lower edge, from the eaves p0 to the ridge p1; n = outwards"""
    p0, p1, n = V3(p0), V3(p1), V3(n)
    d = p1 - p0
    L = d.length
    d.normalize()
    up = n.cross(d)
    up = up if up.z > 0 else -up
    k = max(3, round(L / step))
    for i in range(k):
        E = [(0, 0), (.14, .0), (.34, .075), (.66, .075), (.86, 0), (1, 0)]
        c = [col(co, .92 + .2 * h2(i, 3)), col(co, 1.12 + .2 * h2(i, 3))]
        for (f0, a), (f1, e) in zip(E, E[1:]):
            q0, q1 = p0 + d * L * (i + f0) / k, p0 + d * L * (i + f1) / k
            b.quad([q0 - up * (w - a) + n * t, q1 - up * (w - e) + n * t, q1 + n * t, q0 + n * t], [c[0], c[0], c[1], c[1]], n)
            b.quad([q0 - up * (w - a) + n * t, q1 - up * (w - e) + n * t, q1 - up * (w - e), q0 - up * (w - a)], col(co, .50), -up)
    rbox(b, p0, d, n, up, (-.04, L), (0, t + .035), (-.10, .035), col(co, 1.05), r=.02, skip='FR', tone=(1.1, 1.0, .6))
    return b


def uhome(name, q=0):
    S = SPEC[name]
    l, w, h, zf, seed = S['l'], S['w'], S['h'], S['zf'], S['seed']
    sg = 1 if '_r' in name or name == 'home_br' else -1
    b = Bag()
    b.win = [0, 0]
    a, c, lo = w / 2, l / 2, S.get('low', -5.2)
    yr = h + a * PITCH
    W, L = a + OV, c + OE
    fine = q == 0
    board = lambda x: yr + .14 - abs(x) * PITCH
    way, back, up_ = X * sg, -X * sg, -U
    under = lambda x: board(x) - .22
    zt = under(a)
    half = lambda z: max(.02, min(a, (board(0) - .22 - z) / PITCH))
    barn = S.get('barn')
    # ------------------------------------------------ the roof
    slide = roofsnow(b, W, L, yr, name, sg, seed, q)
    shingles(b, W, L, yr, name, sg, seed, slide, q)
    for sd in (-1, 1):
        X_ = [0, a * .55, a - .02, a + .34, a + .68, W - .05] if fine and sd == sg else [0, W - .05]
        for i, (x0, x1) in enumerate(zip(X_, X_[1:])):
            t = .62 + .26 * h2(i, seed + 2)
            b.quad([Q(sd * x0, -L + .04, board(x0) - .12), Q(sd * x0, L - .04, board(x0) - .12), Q(sd * x1, L - .04, board(x1) - .12), Q(sd * x1, -L + .04, board(x1) - .12)], [col('board2', t), col('board2', t), col('board2', t * 1.1), col('board2', t * 1.1)], -Z)
        rbox(b, Q(sd * (W - .04), 0, board(W) - .06), X * sd, U, Z, (0, .055), (-L, L), (-.17, .10), 'beam', r=.02, skip='FB' if q else '', tone=(1.1, 1.0, .5))
        if fine and sd == sg:                                           # rafters over the way side
            m = round((2 * L - .5) / .92)
            for i in range(m + 1):
                v = -L + .25 + (2 * L - .5) * i / m
                b.beam(Q(sd * (a - .1), v, board(a - .1) - .20), Q(sd * (W - .06), v, board(W - .06) - .20), .11, .17, col('log', .9 + .2 * h2(i, seed)), up=(Z + X * sd * PITCH).normalized(), skip='TFB', tone=(1, .92, .5))
        for vv in ((-1, 1) if q == 0 else (-1, 1)):
            z0, z1 = board(W - .02), board(0)
            if vv < 0 and fine:
                barge(b, Q(sd * (W + .0), -L, z0 + .03), Q(0, -L, z1 + .03), -U)
                b.quad([Q(sd * (W - .02), -L + .02, z0 - .28), Q(0, -L + .02, z1 - .28), Q(0, -L + .02, z1), Q(sd * (W - .02), -L + .02, z0)], col('board', .5), U)
            else:
                b.quad([Q(sd * (W - .02), vv * L, z0 - .30), Q(0, vv * L, z1 - .30), Q(0, vv * L, z1 + .02), Q(sd * (W - .02), vv * L, z0 + .02)], [col('board', .85), col('board', .85), 'board', 'board'], U * vv)
                b.quad([Q(sd * (W - .02), vv * (L - .02), z0 - .30), Q(0, vv * (L - .02), z1 - .30), Q(0, vv * (L - .02), z1 + .02), Q(sd * (W - .02), vv * (L - .02), z0 + .02)], col('board', .5), -U * vv)
    if fine:                                                            # purlins with a corbel under them, a wind board on their heads
        for x in (-a + .16, -a * .5, 0, a * .5, a - .16):
            big = x in (0, -a + .16, a - .16)
            z = board(x) - .40 - (.06 if x == 0 else 0)
            rbeam(b, Q(x, -c + .05, z), Q(x, -L - .02 + (0 if big else .10), z), .20, .26, col('log', 1.05), r=.035, skip='F', tone=(1, .95, .55))
            if big:
                rbeam(b, Q(x, -c + .05, z - .22), Q(x, -L + .34, z - .22), .16, .18, 'log', r=.035, skip='FT', tone=(1, .9, .5))
                rbeam(b, Q(x, -c + .05, z - .38), Q(x, -L + .60, z - .38), .13, .15, 'log', r=.03, skip='FT', tone=(1, .85, .5))
        for r_, k in (((-L + .95, L - .95), 23),):                        # icicles under the eaves at the way and under the gable
            for i in range(k):
                v = r_[0] + (r_[1] - r_[0]) * (i + .8 * h2(i, seed)) / k
                if abs(v - SLID[name][0]) < SLID[name][1] * .8 or h2(i, seed + 40) < .22:
                    continue
                H = .10 + .55 * h2(i * 1.7, seed + 4) ** 2.2
                icicle(b, Q(sg * (W + .04 + .06 * h2(i, 7)), v, board(W) - .10), H, .020 + .038 * H, 3)
        for sd in (-1, 1):
            for i in range(9):
                x = .5 + (W - 1.3) * (i + .7 * h2(i, seed + sd)) / 9
                if h2(i, seed + sd * 3) < .35:
                    continue
                H = .10 + .36 * h2(i * 2.7, seed + 8 + sd) ** 2
                icicle(b, Q(sd * x, -L - .06, board(x) - .10), H, .020 + .032 * H, 3)
    else:
        for x in (-a + .16, 0, a - .16):
            b.beam(Q(x, -c + .05, board(x) - .42), Q(x, -L + .02, board(x) - .42), .2, .26, 'log', skip='TF', tone=(1, .9, .6))
        uicicles(b, Q(sg * (W + .1), -L + .6, board(W) - .10), Q(sg * (W + .1), L - .6, board(W) - .10), 9, seed=seed, hi=.7, k=3)
    # ------------------------------------------------ the walls
    ch = .32 if fine else .48
    base = S['base']
    c1, c2 = (mix(base, 'plaster2', .12), mix(base, 'plaster2', .62)) if 'plaster' in base else ('stone', 'stone2')
    sides = (('way', X * sg * a, U * 1, way, c, zt), ('back', X * -sg * a, U * 1, back, c, zt), ('up', Q(0, -c, 0), X, -U, a, None), ('down', Q(0, c, 0), X, U, a, None))
    log = S['log']
    door = S.get('door') or S.get('gate')
    for i, (k, o, u, n, r, z1) in enumerate(sides):
        main = k in ('way', 'up')
        # the lower part
        low = [(v, z, m in S['lit'][k]) for m, (v, z) in enumerate(S[k]) if z < zf] if main else []
        if 'plaster' in base and main:
            plaster(b, o, u, n, r, lo, zf, c1, c2, seed + i * 3, low, S.get('door') if k == 'way' else None, fine)
        elif 'plaster' in base or not main:
            nu, nz = (8, 5) if main and fine else (2, 1)
            ZZ = [lo] + [zf - 3.4 + 3.4 * j / (nz - 1) for j in range(nz)] if nz > 1 else [lo, zf]

            def wall(x, z):
                e = min(1, (r - abs(x)) * 3) * (1 if nz > 1 else 0)
                return o + u * x + Z * z + n * (.05 * e * (noise(x * .8 + seed, z * .9 + i) - .5))
            G = [[wall(-r + 2 * r * p / nu, z) for p in range(nu + 1)] for z in ZZ]
            f = lambda p, nn, zi, xi: col(mix(c1, c2, .75 * noise(xi * .9 + i * 3, zi * .8 + seed)) if 'plaster' in base else mix('stone', 'stone2', h2(xi, zi)), (.70 if zi == 0 else .80 + .26 * zi / max(1, len(ZZ) - 1)))
            b.sheet(G, f, up=n, m='T')
        else:
            stones(b, o, u, n, (-r, r), (zf - 3.0, zf), ('stone', 'stone2'), seed=seed + i, w=(.55, 1.15) if fine else (1.0, 1.9), h=.42 if fine else .75, d=.07)
            zs = zf - 3.0
            if fine and lo < zs - .8:                                    # (where the hill falls away: bigger stones further down)
                zs = max(lo, zf - 5.2)
                stones(b, o, u, n, (-r, r), (zs, zf - 3.0), ('stone', 'stone2'), seed=seed + i + 60, w=(.9, 1.7), h=.72, d=.08)
            b.quad([o - u * r + Z * lo, o + u * r + Z * lo, o + u * r + Z * zs, o - u * r + Z * zs], col('stone2', .7), n)
        # the timber
        span = (lambda z: (-half(z), half(z))) if k in ('up', 'down') else (lambda z: (-r, r))
        if barn:
            wd = (.34 if fine else .8) if main else 2.0
            m = max(4, 2 * round(r / wd))
            for j in range(m):
                v0, v1 = -r + 2 * r * j / m, -r + 2 * r * (j + 1) / m
                f0, f1 = (under(v0), under(v1)) if k in ('up', 'down') else (z1, z1)
                t = .66 + .5 * h2(j * 1.3 + i, seed)
                co = mix(S['log'], 'board2', .5 * h2(j, seed + 9))
                z0 = zf - (.10 + .05 * h2(j, 4) if main and fine else 0)
                if main and fine:
                    P = [(v0 + .008, 0, -.8), (v0 + .035, .055, -.2), (v1 - .035, .055, .2), (v1 - .008, 0, .8)]
                    fz = lambda x: (f0 + (f1 - f0) * (x - v0) / (v1 - v0))
                    for (x0, d0, n0), (x1, d1, n1), kk in ((P[0], P[1], 1.25), (P[1], P[2], 1), (P[2], P[3], .6)):
                        b.quad([o + u * x0 + n * d0 + Z * z0, o + u * x1 + n * d1 + Z * z0, o + u * x1 + n * d1 + Z * fz(x1), o + u * x0 + n * d0 + Z * fz(x0)], [col(co, .62 * t * kk), col(co, .66 * t * kk), col(co, 1.0 * t * kk), col(co, .92 * t * kk)], n, 'T', [n + u * n0, n + u * n1, n + u * n1, n + u * n0])
                    b.quad([o + u * v0 + Z * z0, o + u * v1 + Z * z0, o + u * v1 + n * .055 + Z * z0, o + u * v0 + n * .055 + Z * z0], col(co, .35), -Z)
                else:
                    b.quad([o + u * v0 + Z * z0, o + u * v1 + Z * z0, o + u * v1 + Z * f1, o + u * v0 + Z * f0], [col(co, .55 * t), col(co, .8 * t), col(co, .95 * t), col(co, .75 * t)], n)
            if main and fine:
                b.quad([o - u * r + Z * zf - n * .0, o + u * r + Z * zf, o + u * r + Z * zt, o - u * r + Z * zt], col('log2', .3), n)
                if k == 'up':
                    b.tri([o - u * r + Z * zt, o + u * r + Z * zt, o + Z * (board(0) - .24)], col('log2', .3), n)
        elif k == 'way':
            ulogs(b, o, u, n, zf, zt, span, ch, log, seed=seed + i, top=.82, fine=fine)
        elif k == 'up':
            zg = zt + .05                                               # above the eaves: upright boards with pointed ends over the logs
            ulogs(b, o, u, n, zf, zg, lambda z: (-min(a, half(z)), min(a, half(z))), ch, log, seed=seed + i, top=.82, fine=fine)
            if fine:
                m = 2 * round(a / .27)
                for j in range(m):
                    v0, v1 = -a + 2 * a * j / m, -a + 2 * a * (j + 1) / m
                    f0, f1 = under(v0) + .02, under(v1) + .02
                    zl = zg - .20
                    if max(f0, f1) < zl + .1:
                        continue
                    t, co, d = .80 + .42 * h2(j * 1.7, seed), mix('board', log, .25 + .4 * h2(j, seed + 2)), .125
                    g, mm = .010, (v0 + v1) / 2
                    P = lambda x, z, e: o + u * x + Z * z + n * e
                    b.quad([P(v0 + g, zl, d), P(v1 - g, zl, d), P(v1 - g, max(f1, zl), d), P(v0 + g, max(f0, zl), d)], [col(co, .80 * t), col(co, .84 * t), col(co, .98 * t), col(co, .92 * t)], n)
                    b.tri([P(v0 + g, zl, d), P(v1 - g, zl, d), P(mm, zl - .11, d)], [col(co, .80 * t), col(co, .84 * t), col(co, .72 * t)], n)
                    for x0, x1 in ((v0 + g, mm), (mm, v1 - g)):
                        z0_, z1_ = (zl, zl - .11) if x0 != mm else (zl - .11, zl)
                        b.quad([P(x0, z0_, d), P(x1, z1_, d), P(x1, z1_, .05), P(x0, z0_, .05)], col(co, .35), -Z)
                    b.quad([P(v0 + g, zl, d), P(v0 + g, max(f0, zl), d), P(v0 + g, max(f0, zl), d - .04), P(v0 + g, zl, d - .04)], col(co, .5), -u)
                    b.quad([P(v1 - g, zl, d), P(v1 - g, max(f1, zl), d), P(v1 - g, max(f1, zl), d - .04), P(v1 - g, zl, d - .04)], col(co, .4), u)
                b.quad([P(-a, zl, .085), P(a, zl, .085), P(a, zt, .085), P(-a, zt, .085)], col('log2', .3), n)
                b.tri([P(-a, zt, .085), P(a, zt, .085), P(0, board(0) - .22, .085)], col('log2', .3), n)
                b.quad([P(-a, zl, 0), P(a, zl, 0), P(a, zl, .125), P(-a, zl, .125)], col('log2', .3), -Z)
            else:
                K = [col('board', .7), col('board', .7), col('board', .9)]
                b.tri([o - u * a + Z * zt + n * .05, o + u * a + Z * zt + n * .05, o + Z * (board(0) - .22) + n * .05], K, n)
        elif k == 'back':
            logs(b, o, u, n, zf, zt, span, .9, log, seed=seed + i, top=.7)
        else:
            logs(b, o, u, n, zf, zt, lambda z: (-a, a), .9, log, seed=seed + i, top=.7)
            logs(b, o, u, n, zt, board(0) - .24, span, .9, log, seed=seed + i + 9, top=.7)
        if main:                                                        # the beam between stone and timber, snow on it
            r_ = r + .10
            rbox(b, o + Z * zf, u, n, Z, (-r_, r_), (-.02, .15), (-.15, .13), 'beam', r=.035, skip='F', tone=(1.0, .95, .55))
            if fine:
                D = S.get('door') or S.get('gate')
                for v0, v1 in ((-r, -r * .35), (-r * .2, r * .42), (r * .55, r)):
                    if k == S.get('balc') and False:
                        continue
                    if h2(v0, seed + i) < .30:
                        continue
                    m = max(2, round((v1 - v0) / .55))
                    roll(b, [o + u * (v0 + (v1 - v0) * j / m) + n * .125 + Z * (zf + .11) for j in range(m + 1)], .10, .09, seed=seed + i + round(v0 * 3))
    # ------------------------------------------------ the corners he sees
    if fine:
        for sx, vv in ((sg, -1), (sg, 1), (-sg, -1)):
            p, ux, uv = Q(sx * a, vv * c, 0), X * sx, U * vv
            if barn:
                rbox(b, p, ux, uv, Z, (-.17, .08), (-.17, .08), (zf - .10, zt + .02), 'log2', r=.04, skip='DTLF', tone=(1, .98, .6))
            else:
                heads(b, p, uv, ux, zf + .13, zt - .02, ch, log, seed=seed + vv, out=.27)
            if 'plaster' in base:                                       # squared stones up the corner: each one block that goes round it
                m = 7
                for i in range(m):
                    z0 = zf - .17 - (i + 1) * .50
                    e1, e2 = (.74, .42) if i % 2 else (.42, .74)
                    k = mix('stone3', 'stone', .8 * h2(i, seed + 3))
                    rbox(b, p + Z * z0, ux, uv, Z, (-e1 * (.9 + .2 * h2(i, 2)), .055), (-e2 * (.9 + .2 * h2(i, 5)), .055), (.02, .48), col(k, .92 + .2 * h2(i, 8)), r=.045, skip='LF', tone=(1.05, 1.0, .6), top=1.15)
    else:
        for vv in (-1, 1):
            b.box(Q(sg * a, vv * c, 0), X, U, Z, (-.16, .16), (-.16, .16), (zf - .1, zt + .02), 'log2', 'TD' + ('L' if sg > 0 else 'R') + ('B' if vv < 0 else 'F'), tone=(1, .95, .6))
    # ------------------------------------------------ windows
    B0 = {'way': (X * sg * a, U, way), 'up': (Q(0, -c, 0), X, -U), 'down': (Q(0, c, 0), X, U)}
    bz = {'way': 3.0 if not S.get('far') else 3.2, 'up': 3.25}
    for k, (o, u, n) in B0.items():
        for i, (v, z) in enumerate(S[k]):
            lit = i in S['lit'][k]
            small = z > h and k != 'way'
            ww, hh = (.74, .85) if small else (.95, 1.15)
            low = z < zf
            sh = S['shut'] if not small and not (k == S.get('balc') and z > zf and k == 'up') else None
            if k == 'down' or not fine:
                window(b, o + u * v + Z * z, u, n, ww, hh, lit=lit, q=0 if k != 'down' else 1, shut=sh if k != 'down' else None, sill=k != 'down')
                continue
            off = (.088 if 'stone' in base else .02) if low else .13 if small else .078
            near = [abs(v - x) for j, (x, zz) in enumerate(S[k]) if j != i and abs(zz - z) < 1]
            if sh and min(near + [9]) < 2.35:
                sh = sh if min(near) > 2.2 else None
            uwindow(b, o + u * v + Z * z, u, n, ww, hh, lit=lit, shut=sh, sill=True, off=off, seed=seed + i * 3 + (0 if k == 'way' else 50), slats=9)
    # ------------------------------------------------ balcony, door or gate
    if S.get('balc'):
        k = S['balc']
        o, u, n = B0[k]
        r = (c - (.82 if fine else .5)) if k == 'way' else (a - .35)      # (no beam nearer to the way than today's)
        z = bz[k]
        rf = (lambda v: under(a + .9) - z) if k == 'way' else (lambda v: under(v - r) - z - .05)
        if fine:
            ubalcony(b, o - u * r + Z * z, u, n, 2 * r, 0, depth=.87 if k == 'way' else .93, high=.94, posts=5 if k == 'way' else 4, seed=seed, roof=rf, kind=0 if seed % 2 else 1, wb=.235)
        else:
            balcony(b, o - u * r + Z * z, u, n, 2 * r, 0, 0, depth=1.0, high=.94, posts=4 if k == 'way' else 3, seed=seed, roof=rf, step=.55)
    if S.get('door'):
        udoor(b, B0['way'], S['door'], base, seed, q, zf)
    if S.get('gate'):
        ugate(b, B0['way'], S['gate'], seed, q)
    if S.get('chim'):
        x, v = S['chim']
        uchimney(b, Q(x * sg, v, 0), board(x) - .3, yr + 1.25, w=.80, q=q, seed=seed, vis=board(x) + .12)
    if S.get('wood') and fine:
        v, m = S['wood']
        o, u, n = B0['way']
        upile(b, o + u * v + Z * (-1.4 if sg < 0 else -.9) + n * .05, u, n, m, 1.9 if sg < 0 else 1.7)
    b.shade(reach=.55, k=.42)
    if fine:
        b.lamps = sorted(b.lamps, key=lambda t: -t[2])
        keep = []
        for t in b.lamps:
            if t[0].z < 4.6 and all((t[0] - k[0]).length > 3 for k in keep) and len(keep) < 3:
                keep.append(t)
        b.lamps = keep
    return b


def plaster(b, o, u, n, r, lo, zf, c1, c2, seed, wins, door, fine):
    """a wall somebody smoothed by hand: soft bumps, stains, warm light round the lit windows, places where the old stones look out, a painted frame round every window"""
    ZZ = [lo] + [zf + z for z in ((-3.4, -2.75, -2.2, -1.7, -1.25, -.8, -.4, 0) if fine else (-2.6, -1.2, 0))]
    nu = round(2 * r / (.55 if fine else 1.4))

    def wall(x, z):
        e = min(1, (r - abs(x)) * 3) * (z > lo) * (z < zf)
        return o + u * x + Z * z + n * (.045 * e * (noise(x * .8 + seed, z * .9 + seed) - .5))

    def f(p, nn, zi, xi):
        x, z = -r + 2 * r * xi / nu, ZZ[zi]
        c = mix(c1, c2, clamp(.10 + .55 * noise(x * .7 + seed, z * .6) + .30 * noise(x * 2.6, z * 2.2 + seed)))
        c = col(c, (.62 if zi == 0 else .84 + .20 * zi / max(1, len(ZZ) - 1)) * (.80 if z == zf else 1))
        g = sum(math.exp(-((x - v) / 1.05) ** 2 - ((z - w + .20) / .95) ** 2) for v, w, lit in wins if lit)
        return mix(c, 'FFB45E', min(.55, .62 * g))
    b.sheet([[wall(-r + 2 * r * p / nu, z) for p in range(nu + 1)] for z in ZZ], f, up=n, m='T')
    P = lambda x, z, d: o + u * x + Z * z + n * d
    for v, w, lit in wins:
        W, z0 = .475 + .11 + .20, w + .575 + .11 + .02
        E = [(-1, 0), (-.64, .09), (-.34, .27), (0, .38), (.34, .27), (.64, .09), (1, 0)]
        for k, c0, d in ((1, col('C08A4A', .95), .036), (.70, col('F1DFBB', .95), .043)):
            q = [P(v + W * x * k, z0 + (.05 if k < 1 else 0) + z * k, d) for x, z in E]
            for i in range(1, 6):
                b.tri([q[0], q[i], q[i + 1]], c0, n)
        z1 = w - .575 - .11 - .07
        b.quad([P(v - W * .8, z1 - .12, .036), P(v + W * .8, z1 - .12, .036), P(v + W * .8, z1, .036), P(v - W * .8, z1, .036)], col('C08A4A', .9), n)
        for i in range(4):
            x = v + W * .8 * (-.75 + .5 * i)
            q = [P(x + W * .19 * a, z1 - .119 - .12 * h, .036) for a, h in ((-1, 0), (-.7, .7), (0, 1), (.7, .7), (1, 0))]
            for j in (1, 2, 3):
                b.tri([q[0], q[j], q[j + 1]], col('C08A4A', .85), n)
        if fine:
            for x, z, s in ((v, z0 + .17, .055),) + tuple((v + W * .8 * (-.75 + .5 * i), z1 - .10, .035) for i in range(4)):
                q = [P(x + s * math.cos(t), z + s * math.sin(t), .050) for t in [math.tau * i / 6 for i in range(6)]]
                for j in range(1, 5):
                    b.tri([q[0], q[j], q[j + 1]], col('A8442F', .95), n)
    if not fine:
        return
    keep = [(v, w) for v, w, _ in wins] + ([(door[0], door[1] + 1)] if door else [])
    got = []
    for k in range(40):                                                  # where the plaster has come off: old stones in a ragged hole with a thick edge
        x, z = (r - .95) * (2 * h2(k, seed) - 1), zf - .75 - 1.6 * h2(k, seed + 1)
        R = .34 + .22 * h2(k, seed + 2)
        if len(got) > 1 or any(abs(x - v) < 1.15 + R and abs(z - w) < 1.25 + R for v, w in keep) or any(abs(x - v) < 1.6 for v, _ in got):
            continue
        got.append((x, z))
        N = 13
        e = [(1 + .60 * (h2(i, seed + k) - .5)) for i in range(N)]
        at = lambda i, s, d: P(x + R * 1.75 * e[i % N] * s * math.cos(math.tau * i / N), z + R * e[i % N] * s * math.sin(math.tau * i / N), d)
        for i in range(N):
            b.tri([at(i, 1, .031), at(i + 1, 1, .031), P(x, z, .031)], col(mix('stone', c2, .45), .55), n)
            b.quad([at(i, .97, .033), at(i + 1, .97, .033), at(i + 1, 1.05, .056), at(i, 1.05, .056)], [col(c2, .80)] * 2 + [col(c1, 1.0)] * 2, n)
            b.quad([at(i, 1.05, .056), at(i + 1, 1.05, .056), at(i + 1, 1.22, .022), at(i, 1.22, .022)], [col(c1, 1.0)] * 2 + [col(c2, 1.0)] * 2, n)
        rows = 3
        for j in range(rows):
            zz0, zz1 = z - R * .84 + 1.68 * R * j / rows, z - R * .84 + 1.68 * R * (j + 1) / rows
            half_ = R * 1.42 * math.sqrt(max(.05, 1 - (abs((zz0 + zz1) / 2 - z) / R + .22) ** 2))
            m = 3 if j != 1 else 4
            for i in range(m):
                a0, a1 = x - half_ + 2 * half_ * i / m, x - half_ + 2 * half_ * (i + 1) / m
                stone(b, [P(a0 + .012, zz0 + .012, .033), P(a1 - .012, zz0 + .012, .033), P(a1 - .012, zz1 - .012, .033), P(a0 + .012, zz1 - .012, .033)], n, col(mix(mix('stone', 'stone3', h2(i, j + seed)), c2, .18), .84 + .30 * h2(i + j * 3, seed)), d=.028, r=.03)


def udoor(b, B, at, base, seed, q, zf):
    v, z = at
    o, u, n = B
    c = o + u * v + Z * z
    P = lambda e, y, t: c + u * e + n * t + Z * y
    fr = 'stone3' if 'plaster' in base else 'frame'
    if q:
        b.quad([P(-.72, -.6, .04), P(.72, -.6, .04), P(.72, 2.38, .04), P(-.72, 2.38, .04)], fr, n)
        b.quad([P(-.54, -.6, .07), P(.54, -.6, .07), P(.54, 1.9, .07), P(-.54, 1.9, .07)], [col('door', .6), col('door', .7), col('door', 1.15), col('door', 1.0)], n)
        b.quad([P(-.48, 1.96, .07), P(.48, 1.96, .07), P(.48, 2.26, .07), P(-.48, 2.26, .07)], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
        b.lamps.append((P(0, 1.6, 1.4), 5.0, .7))
        b.box(P(0, 0, 0), u, n, Z, (-.95, .95), (.0, .95), (-1.5, .06), 'stone', 'FD', snow=True)
        b.box(P(0, 2.62, 0), u, n + Z * -.28, (Z + n * .28).normalized(), (-1.05, 1.05), (.0, .95), (0, .09), 'board', 'F')
        b.cap(P(0, 2.71, 0), u, (n + Z * -.28).normalized(), (-1.1, 1.1), (.02, 1.02), .24, w=(Z + n * .28).normalized(), inset=.2)
        return
    e = .085 if 'stone' in base else .03
    for x0, x1, y0, y1, sk in ((-.76, -.56, -.6, 2.30, 'FD'), (.56, .76, -.6, 2.30, 'FD'), (-.86, .86, 2.30, 2.50, 'F')):
        rbox(b, c, u, n, Z, (x0, x1), (0, e + .09), (y0, y1), fr, r=.035, skip=sk, tone=(1.05, 1.0, .6))
    b.quad([P(-.57, -.6, e), P(.57, -.6, e), P(.57, 2.31, e), P(-.57, 2.31, e)], col('door', .3), n)
    rbox(b, c, u, n, Z, (-.57, .57), (0, e + .05), (1.90, 1.98), 'beam', r=.015, skip='FLR')
    b.quad([P(-.54, 1.99, e + .012), P(.54, 1.99, e + .012), P(.54, 2.29, e + .012), P(-.54, 2.29, e + .012)], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
    for x in (-.18, .18):
        rbox(b, c, u, n, Z, (x - .018, x + .018), (0, e + .035), (1.98, 2.30), 'frame', r=.008, skip='FDT')
    for i in range(5):                                                  # upright boards
        x0 = -.55 + 1.10 * i / 5
        rbox(b, c, u, n, Z, (x0 + .004, x0 + .216), (0, e + .04 + .008 * (i % 2)), (-.6, 1.90), col('door', .84 + .3 * h2(i, seed)), r=.016, skip='FDT', tone=(1, 1, .6), grad=.2)
    for y in (.25, 1.55):                                               # iron straps with a round end, nails
        rbox(b, c, u, n, Z, (-.55, .34), (e + .045, e + .062), (y - .035, y + .035), 'iron', r=.012, skip='FL', tone=(1.3, 1.2, .8))
        b.lathe([(.062, 0), (.05, .018), (0, .022)], 6, col('iron', 1.25), at=P(.36, y, e + .045), axis=n)
        for x in (-.38, .06):
            b.lathe([(.022, 0), (0, .018)], 4, col('steel', .9), at=P(x, y, e + .062), axis=n)
    b.lathe([(.055, 0), (.048, .014), (.0, .02)], 6, 'gold', at=P(.42, .92, e + .05), axis=n)
    pipe(b, P(.42, .92, e + .06), P(.42, .92, e + .11), .012, .012, 'gold', 5)
    rbox(b, P(.36, .92, 0), u, n, Z, (-.10, .08), (e + .10, e + .125), (-.014, .014), 'gold', r=.01)
    for y0, d in ((-1.5, .88), (-1.5, 1.17)):                           # two steps under snow
        hh = .06 if d < 1 else -.13
        rbox(b, c, u, n, Z, (-1.0 - (d - .95), 1.0 + (d - .95)), (0, d), (y0, hh), 'stone', r=.05, skip='FD', tone=(1.0, .9, .6))
        pillow(b, P(0, hh - .005, 0), u, n, Z, (-.97 - (d - .95), .97 + (d - .95)), (.0 if d < 1 else .83, d - .02), .10, R=.10, nc=2, ns=2, over=.035, seed=seed, hang=.02, prof=0)
    # the little roof on two curved brackets
    s = (n + Z * -.34).normalized()
    t = (Z + n * .34).normalized()
    for sd in (-1, 1):
        x = sd * .96
        rbox(b, P(x, 0, 0), u, n, Z, (-.05, .05), (0, .10), (1.86, 2.74), 'beam', r=.02, skip='F')
        A = [P(x, 1.96, .06), P(x, 2.14, .22), P(x, 2.30, .48), P(x, 2.42, .84)]
        for p0, p1 in zip(A, A[1:]):
            rbeam(b, p0 - (p1 - p0) * .06, p1 + (p1 - p0) * .06, .075, .085, 'beam', up=Z if abs((p1 - p0).normalized().z) < .8 else n, r=.02, skip='FB')
        rbeam(b, P(x, 2.72, .03), P(x, 2.72, 0) + s * .96, .08, .10, 'beam', up=t, r=.022, skip='F')
    oo = P(0, 2.80, 0)
    for i in range(6):                                                  # boards of the roof, seen from below and in front
        x0 = -1.16 + 2.32 * i / 6
        rbox(b, oo, u, s, t, (x0 + .004, x0 + .383), (0, 1.02 + .03 * h2(i, seed)), (-.03, .022), col('board', .85 + .3 * h2(i, seed + 1)), r=.012, skip='FLRT', tone=(1, .95, .55))
    rbox(b, oo, u, s, t, (-1.19, 1.19), (1.0, 1.05), (-.10, .035), 'beam', r=.018, tone=(1.1, 1, .55))
    pillow(b, oo + t * .018, u, s, t, (-1.17, 1.17), (.0, 1.04), .30, R=.16, nc=2, ns=4, over=.10, seed=seed + 4, hang=.07, lump=.22)
    uicicles(b, oo + s * 1.10 - u * 1.05 - Z * .02, oo + s * 1.10 + u * 1.05 - Z * .02, 7, seed=seed + 6, lo=.08, hi=.36, k=3)
    ulamp(b, P(1.28, 1.72, e), n, 1.0)
    b.lamps.append((P(0, 1.6, 1.4), 5.0, .7))


def ugate(b, B, at, seed, q):
    v, z = at
    o, u, n = B
    c = o + u * v + Z * z
    P = lambda e, y, t: c + u * e + n * t + Z * y
    if q:
        b.quad([P(-1.7, -1.2, .06), P(1.7, -1.2, .06), P(1.7, 2.75, .06), P(-1.7, 2.75, .06)], 'beam', n)
        for i in range(3):
            e0, e1, t = -1.5 + i, -.5 + i, .8 + .4 * h2(i, seed)
            b.quad([P(e0, -1.2, .09), P(e1, -1.2, .09), P(e1, 2.55, .09), P(e0, 2.55, .09)], [col('gate', .7 * t), col('gate', .9 * t), col('gate', 1.1 * t), col('gate', .9 * t)], n)
        return
    e = .08
    for x0, x1, y0, y1, sk in ((-1.74, -1.50, -1.2, 2.55, 'FD'), (1.50, 1.74, -1.2, 2.55, 'FD'), (-1.95, 1.95, 2.55, 2.82, 'F')):
        rbox(b, c, u, n, Z, (x0, x1), (0, e + .12), (y0, y1), 'beam', r=.04, skip=sk, tone=(1.05, 1, .6))
    b.quad([P(-1.5, -1.2, e + .014), P(1.5, -1.2, e + .014), P(1.5, 2.56, e + .014), P(-1.5, 2.56, e + .014)], col('gate', .28), n)      # (in front of the thickest stone)
    for i in range(12):
        x0 = -1.5 + 3 * i / 12
        rbox(b, c, u, n, Z, (x0 + .005, x0 + .245), (0, e + .035 + .008 * (i % 2)), (-1.2, 2.55), col('gate', .8 + .4 * h2(i, seed)), r=.018, skip='FDT', grad=.2)
    for sx in (-1, 1):
        x0, x1 = sorted((sx * .05, sx * 1.46))
        for y in (.30, 2.10):
            rbox(b, c, u, n, Z, (x0, x1), (e + .03, e + .085), (y, y + .20), 'frame', r=.02, skip='F')
            rbox(b, c, u, n, Z, tuple(sorted((sx * .75, sx * 1.52))), (e + .086, e + .10), (y + .06, y + .13), 'iron', r=.01, skip='F' + ('R' if sx > 0 else 'L'), tone=(1.3, 1.2, .8))
        rbeam(b, P(sx * 1.36, .50, e + .056), P(sx * .16, 2.10, e + .056), .17, .05, 'frame', up=n, r=.018, skip='FBD')
    rbox(b, c, u, n, Z, (-.42, .42), (e + .09, e + .15), (1.18, 1.30), 'beam', r=.025, tone=(1.2, 1.05, .6))
    roll(b, [P(-1.9 + 3.8 * i / 7, 2.80, e + .05) for i in range(8)], .20, .15, seed=seed)


def uchimney(b, p, z0, z1, w=.8, q=0, seed=1, vis=None):
    if q:
        return chimney(b, p, z0, z1, w=w)
    p = V3(p)
    o = V3((p.x, p.y, 0))
    r = w / 2
    b.box(o, X, Y, Z, (-r + .02, r - .02), (-r + .02, r - .02), (z0, z1), 'stone2', 'DT', tone=(1, .5, .6))
    z0 = vis if vis is not None else z0
    m = max(3, round((z1 - z0) / .34))
    for i in range(m):                                                  # courses of squared stones, two to a side, broken joints
        a0, a1 = z0 + (z1 - z0) * i / m + .012, z0 + (z1 - z0) * (i + 1) / m - .012
        f = .16 if i % 2 else -.16
        for u, n in ((X, -Y), (Y, X), (-X, Y), (-Y, -X)):
            c = o + n * (r - .02)
            for x0, x1 in ((-r, r * f - .01), (r * f + .01, r)):
                k = col(mix('stone3', 'stone2', h2(i + x0 * 3 + n.x, seed)), .9 + .25 * h2(i * 2 + x1, seed + 1))
                stone(b, [c + u * x0 + Z * a0, c + u * x1 + Z * a0, c + u * x1 + Z * a1, c + u * x0 + Z * a1], n, k, d=.045, r=.03)
    rbox(b, o, X, Y, Z, (-r - .13, r + .13), (-r - .13, r + .13), (z1, z1 + .12), 'stone', r=.035, tone=(1.0, .95, .55))
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(b, o, X, Y, Z, tuple(sorted((sx * (r - .16), sx * (r + .02)))), tuple(sorted((sy * (r - .16), sy * (r + .02)))), (z1 + .11, z1 + .40), 'stone3', r=.03, skip='DT')
    b.box(o, X, Y, Z, (-r + .12, r - .12), (-r + .12, r - .12), (z1 + .12, z1 + .38), 'dark', 'DT', tone=(1, .5, 1))
    rbox(b, o, X, Y, Z, (-r - .15, r + .15), (-r - .15, r + .15), (z1 + .39, z1 + .49), 'stone', r=.035, tone=(1.0, .95, .5))
    pillow(b, o + Z * (z1 + .485), X, Y, Z, (-r - .13, r + .13), (-r - .13, r + .13), .42, R=.22, nc=3, ns=1, over=.07, seed=seed, hang=.05, lump=.2)
    return b


if __name__ == '__main__':
    import time
    for n in (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else SPEC):
        for q in (0, 1):
            t = time.time()
            b = uhome(n, q)
            print('UHOME', n, 'LOD%d' % q, tris(b), 'windows', b.win, 'box', [round(min(getattr(v, k) for v in b.V), 2) for k in 'xyz'], [round(max(getattr(v, k) for v in b.V), 2) for k in 'xyz'], round(time.time() - t, 1), 's')
