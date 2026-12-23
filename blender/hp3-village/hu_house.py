"""Halfpipe ULTRA: the three farmhouses he rides over (house-a, house-b, house-c). Sizes, places and the snow under him are those of hk_house.py (the code draws the ridden strip 5 cm above it).
New: a rolled lip of snow all round, folds and old chimney drifts beside the strip, round timber, carved balconies, real windows, stone chimneys, icicles.
He comes from above: he sees the whole roof and the wall up the hill ('up'); the gables only from the side lens, the wall down the hill never. So: 'up' fine, gables middle, 'down' as shipped."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402
import hk_house as H  # noqa: E402
import hu_home as UH  # noqa: E402

CR, ROOF, SPEC, FEAT, lerpt, C_Y = H.CR, H.ROOF, H.SPEC, H.FEAT, H.lerpt, H.C_Y
# the lip: inwards from the edge, part of the snow's height (below 0 = under the boards)
LIP = [(.03, -.10), (-.13, -.15), (-.24, .05), (-.25, .40), (-.10, .78), (.34, 1.0)]


def uhouse(name):
    R, S = ROOF[name], SPEC[name]
    s1 = R['ridge']
    z0 = C_Y(s1)
    e0, e2 = R['eave'] - s1, R['eave2'] - s1
    sn = .60
    A, B_, D = R['yEave'] - z0, R['yRidge'] - z0, {'house-a': R['yEave'] - z0, 'house-b': (R.get('yEave2') or 0) - z0}.get(name, 0)
    if name == 'house-c':
        D = B_ - R['rise'] * e2 / -e0
    surf = lambda s: lerpt([(e0, A), (0, B_), (e2, D)], s)
    board = lambda s: surf(s) - sn
    ru = lambda s: board(s) - .24
    gr = lambda s, d: CR.ground(s1 + s, d) - z0
    code = (e0, 0 if name == 'house-a' else e2)
    ride = lambda s: CR.ride(s1 + min(max(s, e0 + .001), code[1] - .002)) - z0
    W = R['half']
    hw = FEAT[name + '-roof']['halfWidth']
    seed = S['seed']
    b = Bag()
    b.win = [0, 0]
    big = lambda s: name == 'house-c' and s > 0
    chim = S['chim']
    # ------------------------------------------------ the snow
    o_ = lambda d: sst(hw + .05, hw + .95, abs(d))
    m = max(2, round((W - .34 - hw - .95) / .75))
    half = [(W - i, k) for i, k in LIP] + [(W - .34 - (W - .34 - hw - .95) * i / m, 1) for i in range(1, m)] + [(hw + .95, 1), (hw + .62, 1), (hw + .34, 1), (hw + .02, 1)]
    ds = [(-d, k) for d, k in half] + [(0, 1)] + [(d, k) for d, k in reversed(half)]

    def rows(a, c, ea, ec, step=1.0):
        lo = [(a + i, k) for i, k in LIP] if ea else [(a, 1)]
        hi = [(c - i, k) for i, k in reversed(LIP)] if ec else [(c, 1)]
        p, r = lo[-1][0], hi[0][0]
        n = max(2, round((r - p) / step))
        return lo + [(p + (r - p) * i / n, 1) for i in range(1, n)] + hi

    def top(s, d, k, kd, drop=0.0):
        f = min(k, kd) if min(k, kd) <= .05 else k * kd
        o = o_(d)
        m_ = (ride(s) - .055) if code[0] - .3 <= s <= code[1] + .13 else surf(s) - .05
        z = m_ * (1 - o) + (surf(s) + .13 + .09 * (noise(d * .7 + 3, s * .55 + seed) - .5)) * o
        if abs(s) < .9 and not big(.5):
            z -= o * .10 * (1 - abs(s) / .9)
        if o > 0 and f > .9:
            up = min(abs(s - e0), abs(e2 - s))
            z += o * (.055 * math.sin(up * 4.6 + 2 * noise(d * .6, seed)) * sst(3.4, .5, up) + .12 * (noise(d * 1.2, s * .95 + seed * 2) - .5))
            for cd, cs, _ in chim:                                       # the wind has piled snow behind the chimney, a trough in front
                r = math.hypot((d - cd) * 1.1, s - cs)
                z += o * (.20 * sst(1.5, .55, r) * sst(-.2, .5, (s - cs) * (1 if cs < 0 else -1)) - .12 * sst(1.0, .5, r) * sst(.2, -.5, (s - cs) * (1 if cs < 0 else -1)))
        z -= drop * (1 - o) * (1 - sst(.5, 6, s))
        lo = board(max(e0, min(e2, s))) - .02
        w = noise(s * .8 + d, seed) - .5
        dd = d + (math.copysign(1, d) * .17 * (noise(s * .9, 4.4) - .5) if kd < 1 else 0)
        return V3((dd, s + (.10 * w if k < 1 else 0), lo + (z - lo) * f))

    def sc(L):
        def f(p, n, i, j):
            k = min(L[i][1], ds[j][1])
            if k < 0:
                return mix('snow', 'broke', .75)
            if k < .3:
                return mix('snow', 'rut', .75)
            return 'run' if abs(p.x) < hw + .1 else mix(mix('snow', 'rut', .45 * clamp(1.4 - n.z * 1.45)), 'run', .7 * noise(p.x * .8, p.y * .8))
        return f
    if name == 'house-a':
        L1 = rows(e0, .12, True, False)
        L2 = rows(.03, e2, False, True, 1.5)
        b.sheet([[top(s, d, k, kd) for d, kd in ds] for s, k in L1], sc(L1))
        b.sheet([[top(s, d, k, kd, .62) for d, kd in ds] for s, k in L2], sc(L2))
        dl = [d for d, kd in ds if abs(d) < hw + 1]
        P = [[top(.12, d, 1, 1) for d in dl], [top(.05, d, 1, 1, .30) + V3((0, .05 * (h2(i, 3) - .5), 0)) for i, d in enumerate(dl)], [top(.03, d, 1, 1, .62) - Z * .03 for d in dl]]
        b.sheet(P, lambda p, n, i, j: ('broke', 'broke2', 'broke')[i], up=V3((0, 1, -.2)))
    else:
        L1 = rows(e0, e2, True, name == 'house-b')
        q0 = min(range(len(L1)), key=lambda i: abs(L1[i][0]))                 # one row right on the ridge: the ridden snow has its edge there
        L1[q0] = (0.0, L1[q0][1])
        if name == 'house-c':
            L1 = L1[:-1] + [(e2 + .02, 1)]
        b.sheet([[top(s, d, k, kd) for d, kd in ds] for s, k in L1], sc(L1))
        if name == 'house-c':
            rim = [top(e2 + .02, d, 1, kd) for d, kd in ds]
            foot = [V3((p.x, e2 - .02, board(e2) - .02)) for p in rim]
            P = [[a.lerp(c, i / 4) + V3((0, (.10 * (h2(i, j) - .5) if 0 < i < 4 else 0), 0)) for j, (a, c) in enumerate(zip(rim, foot))] for i in range(5)]
            for i in range(4):
                b.sheet(P[i:i + 2], (lambda i: lambda p, nn, a, j: ('snow', 'broke', 'snow', 'broke2')[i] if a == 0 else ('broke', 'rut', 'broke2', 'broke')[i])(i), up=V3((0, 1, 0)))
    # ------------------------------------------------ the roof's timber
    for a, c in ((e0, 0), (0, e2)):
        for sd in (-1, 1):
            p0, p1 = V3((sd * (W - .06), a, board(a) - .16)), V3((sd * (W - .06), c, board(c) - .16))
            rbeam(b, p0, p1, .12, .36, 'beam', r=.03, skip='TFB', tone=(1.1, 1.0, .5))
            rbeam(b, p0 + V3((sd * .08, 0, .10)), p1 + V3((sd * .08, 0, .10)), .06, .14, 'board', r=.018, skip='TFB' + ('L' if sd > 0 else 'R') * 0, tone=(1.1, 1.1, .5))
        n = 5
        for i in range(n):                                               # boards under the overhang
            d0, d1 = -W + .1 + (2 * W - .2) * i / n, -W + .1 + (2 * W - .2) * (i + 1) / n
            b.quad([(d0, a, board(a) - .24), (d1, a, board(a) - .24), (d1, c, board(c) - .24), (d0, c, board(c) - .24)], col('log2', .62 + .25 * h2(i, seed)), -Z)
    rbeam(b, (-W, e0 + .02, board(e0) - .13), (W, e0 + .02, board(e0) - .13), .14, .30, 'beam', r=.03, skip='TFB', tone=(1.1, 1.05, .5))
    b.beam((-W, e2 - .02, board(e2) - .13), (W, e2 - .02, board(e2) - .13), .14, .30, 'beam', skip='TFB')
    x, sa, sb = W - 1.15, e0 + 1.2, e2 - 1.2
    slope = (board(0) - board(e0)) / -e0
    m = round((2 * W - .8) / .95)
    for i in range(m + 1):                                               # rafter heads over the wall up the hill
        d = -W + .4 + (2 * W - .8) * i / m
        rbeam(b, (d, sa + .05, board(sa) - .36), (d, e0 + .06, board(e0) - .33 - .0 * slope), .13, .17, col('log', .92 + .2 * h2(i, seed)), r=.02, skip='TF', tone=(1, .95, .5))
    for s in (sa + .1, sa * .5, 0, sb * .5, sb - .1):
        for sd in (-1, 1):
            z = ru(s) - .10 - (.1 if s == 0 else 0)
            rbeam(b, (sd * (x - .05), s, z), (sd * (W - .14), s, z), .22, .26, 'log', r=.035, skip='TF', tone=(1, .92, .55))
            rbeam(b, (sd * (x - .05), s, z - .21), (sd * (W - .52), s, z - .21), .17, .17, 'log', r=.03, skip='TF', tone=(1, .88, .5))
    if name != 'house-c':
        for r_ in ((-W + .3, -hw - .5), (hw + .5, W - .3)):
            icicles(b, (r_[0], e2 + .10, board(e2) - .02), (r_[1], e2 + .10, board(e2) - .02), 9 if name == 'house-a' else 6, seed=seed, hi=.95)
    for r_ in ((-W + .2, -hw - .6), (hw + .6, W - .2)):                  # ice where the lens sees it: at the edge up the hill
        uicicles(b, (r_[0], e0 - .13, board(e0) - .06), (r_[1], e0 - .13, board(e0) - .06), 11, seed=seed + 1, lo=.10, hi=.70, k=4)
    for sd in (-1, 1):
        for i in range(12):
            s = e0 + .5 + (e2 - e0 - 1) * (i + .7 * h2(i, seed + sd)) / 12
            if h2(i, seed + 5 * sd) > .35:
                Hh = .10 + .5 * h2(i, seed + 9 + sd) ** 2
                icicle(b, (sd * (W + .14), s, board(s) - .06), Hh, .02 + .04 * Hh, 3)
    # ------------------------------------------------ the walls
    zf, lc = S['zf'], S.get('logc', 'log')
    inv = lambda z: (max(sa, (z - ru(0)) / (ru(sa) - ru(0)) * sa if z > ru(sa) else sa), min(sb, (z - ru(0)) / (ru(sb) - ru(0)) * sb if z > ru(sb) else sb))
    walls = {'L': (V3((-x, 0, 0)), Y, -X, (sa, sb), inv, ru(0)), 'R': (V3((x, 0, 0)), Y, X, (sa, sb), inv, ru(0)),
             'up': (V3((0, sa, 0)), X, -Y, (-x, x), lambda z: (-x, x), ru(sa)), 'down': (V3((0, sb, 0)), X, Y, (-x, x), lambda z: (-x, x), ru(sb))}
    c1, c2 = mix(S['wall'], 'plaster2', .12), mix(S['wall'], 'plaster2', .62)
    for i, (w, (o, u, n, (a, c), span, zt)) in enumerate(walls.items()):
        low = min(gr((o + u * v).y, (o + u * v).x) for v in (a, 0, c)) - 1.6
        zw = min(zf, zt)
        fine = w == 'up'
        vis = max(low, min(gr((o + u * v + n * .1).y, (o + u * v + n * .1).x) for v in (a, 0, c)) - .4)
        if S['wall'] == 'plaster':
            nu, nz = (9, 5) if fine else (3, 2)
            ZZ = [low] + [vis + (zw - vis) * j / (nz - 1) for j in range(nz)] if zw > vis + .2 else [low, zw]
            G = [[o + u * (a + (c - a) * p / nu) + Z * z + n * (.05 * (0 < p < nu) * (0 < zi) * (noise(p * .9 + seed, z * .9 + i) - .5)) for p in range(nu + 1)] for zi, z in enumerate(ZZ)]
            b.sheet(G, lambda p, nn, zi, xi: col(mix(c1, c2, .75 * noise(xi * .9 + i * 3, zi * .8 + seed)), .72 if zi == 0 else .80 + .26 * zi / max(1, len(ZZ) - 1)), up=n, m='T')
        elif zw > vis + .3 and fine:
            stones(b, o, u, n, (a, c), (vis, zw), ('stone', 'stone2'), seed=seed + i, w=(.6, 1.2), h=.45, d=.07)
            b.quad([o + u * a + Z * low, o + u * c + Z * low, o + u * c + Z * vis, o + u * a + Z * vis], col('stone2', .7), n)
        else:
            b.quad([o + u * a + Z * low, o + u * c + Z * low, o + u * c + Z * zw, o + u * a + Z * zw], [col('stone2', .8)] * 2 + ['stone', 'stone'], n)
        z1 = zf if w not in ('up', 'down') else max(zf, gr(o.y, 0) - .5)
        if zt > z1 + .1:
            if not fine:
                logs(b, o, u, n, z1, zt, span, .36, lc, seed=seed + i, top=.72)
            else:
                ulogs(b, o, u, n, z1, zt, span, .34, lc, seed=seed + i, top=.80, fine=fine)
        if zt > zf + .3 and not (w == 'up' and name != 'house-b'):
            if not fine:
                b.box(o + Z * zf, u, n, Z, (a - .06, c + .06), (0, .10), (-.14, .12), 'beam', 'FLRD')
            else:
                rbox(b, o + Z * zf, u, n, Z, (a - .08, c + .08), (-.02, .15), (-.15, .13), 'beam', r=.035, skip='F', tone=(1, .95, .55))
    for sx in (-1, 1):
        heads(b, (sx * x, sa, 0), (0, -1, 0), (sx, 0, 0), max(zf + .13, gr(sa, sx * x) - .4), ru(sa), .34, lc, seed=seed + sx, out=.27)
        if S['wall'] == 'plaster':
            k = max(0, min(8, int((zf - .17 - gr(sa - .1, sx * x) + .4) / .5)))
            for i in range(k):                                           # squared stones up the corner
                e1, e3 = (.74, .42) if i % 2 else (.42, .74)
                rbox(b, V3((sx * x, sa, zf - .17 - (i + 1) * .50)), X * sx, -Y, Z, (-e1, .055), (-e3, .055), (.02, .48), col(mix('stone3', 'stone', .8 * h2(i, seed + 3)), .92 + .2 * h2(i, 8)), r=.045, skip='LF', tone=(1.05, 1.0, .6), top=1.15)
        b.box((sx * x, sb, 0), X, Y, Z, (-.13, .13), (-.13, .13), (zf - .1, ru(sb) + .02), 'log2', 'TD' + ('L' if sx > 0 else 'R') + 'F', tone=(1, .95, .6))
    # ------------------------------------------------ balconies
    B0 = {'L': (-X, V3((-x, 0, 0)), Y), 'R': (X, V3((x, 0, 0)), Y), 'up': (-Y, V3((0, sa, 0)), X), 'down': (Y, V3((0, sb, 0)), X)}
    for i, (w, a, L, z) in enumerate(S['balc']):
        n, o, u = B0[w]
        rf = (lambda a0: lambda v: ru(a0 + v) - z)(a) if w in 'LR' else (lambda v: (ru(e0 + .35) if w == 'up' else ru(e2 - .35)) - z)
        if w == 'up':
            ubalcony(b, o + u * a, u, n, L, z, depth=1.0, posts=5, seed=seed + i, roof=rf, kind=0, wb=.30)
        else:
            balcony(b, o + u * a, u, n, L, z, 0, depth=1.0 if w == 'down' else .92, posts=4 if L > 10.5 else 3, seed=seed + i, roof=rf, step=.46 if name == 'house-a' else .62)
            if w != 'down':                                              # a round rail and thicker snow on the gable balconies
                rbox(b, o + u * a + Z * (z + .95), u, n, Z, (-.06, L + .06), (.86, .99), (-.06, .05), 'beam', r=.03, skip='D', tone=(1.05, .98, .55))
                k = max(4, round(L / 1.3))
                roll(b, [o + u * (a + L * j / k) + n * .925 + Z * (z + .99) for j in range(k + 1)], .24, .20, seed=seed + i)
    # ------------------------------------------------ windows and doors
    for w, rowsw, lit in (('L', S['gable'], S['lit_l']), ('R', S['gable'], S['lit_r']), ('up', S['up'], S['lit_u']), ('down', S['down'], S['lit_d'])):
        n, o, u = B0[w]
        k = -1
        for z, places, ww, hh in rowsw:
            for v in places:
                k += 1
                p = o + u * v
                if z - hh / 2 < gr(p.y + n.y * .3, p.x + n.x * .3) + .12 or z + hh / 2 > ru(p.y) - .1 and w in 'LR':
                    continue
                if S['door'][0] == w and abs(v - S['door'][1]) < 1.35 and z < zf:
                    continue
                shut = S['shut'] if not (w == 'down' and name == 'house-c') else None
                if w != 'up':
                    window(b, p + Z * z, u, n, ww, hh, lit=k in lit, shut=shut)
                else:
                    uwindow(b, p + Z * z, u, n, ww, hh, lit=k in lit, shut=shut, off=.085 if z > zf else .02 if S['wall'] == 'plaster' else .075, seed=seed + k * 3, slats=9 if w == 'up' else 6, cap=w == 'up')
    w, v = S['door']
    n, o, u = B0[w]
    p = o + u * v
    gz = gr(p.y + n.y * .4, p.x)
    if S.get('gate'):
        gz = max(gz, zf - 1.3)
        P = lambda a, z, t=.06: p + u * a + n * t + Z * z
        b.quad([P(-1.75, gz - .4), P(1.75, gz - .4), P(1.75, gz + 2.65), P(-1.75, gz + 2.65)], 'beam', n)
        for i in range(8):
            a0, a1, t = -1.55 + 3.1 * i / 8, -1.55 + 3.1 * (i + 1) / 8, .8 + .4 * h2(i, 5)
            b.quad([P(a0, gz - .4, .09), P(a1, gz - .4, .09), P(a1, gz + 2.45, .09), P(a0, gz + 2.45, .09)], [col('gate', .7 * t), col('gate', .9 * t), col('gate', 1.1 * t), col('gate', .9 * t)], n)
        for a0, a1 in ((-1.5, -.08), (.08, 1.5)):
            b.beam(P(a0, gz + .1, .12), P(a1, gz + 2.3, .12), .05, .2, 'frame', up=u, skip='LFBTD')
            b.quad([P(a0, gz + .02, .13), P(a1, gz + .02, .13), P(a1, gz + .22, .13), P(a0, gz + .22, .13)], 'frame', n)
            b.quad([P(a0, gz + 2.2, .13), P(a1, gz + 2.2, .13), P(a1, gz + 2.4, .13), P(a0, gz + 2.4, .13)], 'frame', n)
            b.quad([P(a0, gz + .22, .125), P(a0 + .22, gz + .22, .125), P(a1, gz + 2.2, .125), P(a1 - .22, gz + 2.2, .125)], 'frame', n)
    elif w == 'up':
        UH.udoor(b, (o, u, n), (v, gz), 'plaster', seed, 0, zf)
    else:
        P = lambda a, z, t: p + u * a + n * t + Z * z
        b.quad([P(-.74, gz - .3, .05), P(.74, gz - .3, .05), P(.74, gz + 2.42, .05), P(-.74, gz + 2.42, .05)], 'stone3', n)
        b.quad([P(-.56, gz - .3, .08), P(.56, gz - .3, .08), P(.56, gz + 1.92, .08), P(-.56, gz + 1.92, .08)], [col('door', .7), col('door', .8), col('door', 1.2), col('door', 1.05)], n)
        b.quad([P(-.50, gz + 1.98, .08), P(.50, gz + 1.98, .08), P(.50, gz + 2.28, .08), P(-.50, gz + 2.28, .08)], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
        b.lamps.append((P(0, gz + 1.9, 1.6), 6.0, .8))
        for a0, a1 in ((-.46, -.04), (.04, .46)):
            b.quad([P(a0, gz + .25, .10), P(a1, gz + .25, .10), P(a1, gz + 1.72, .10), P(a0, gz + 1.72, .10)], [col('door', .55), col('door', .6), col('door', .9), col('door', .8)], n)
        b.box(P(0, gz, 0), u, n, Z, (-1.0, 1.0), (.08, 1.0), (-1.3, .14), 'stone', 'FD', snow=True)
    # ------------------------------------------------ chimneys, the wood pile
    for i, (d, s, h) in enumerate(chim):
        UH.uchimney(b, (d, s, 0), board(s) - .5, surf(s) + h - .30, w=.80, seed=seed + i, vis=surf(s) - .15)
    H.extras(b, name, x, sa, sb, gr, zf)                                  # (the wood pile stands behind the gable: as shipped)
    b.shade(reach=.55, k=.40)
    b.lamps = H.thin(b.lamps)
    return b.turned()


def pieces():
    out = {}
    for n in SPEC:
        s1 = ROOF[n]['ridge']
        out[n] = dict(levels=[uhouse(n), H.house(n, 0), H.house(n, 1)])
    return out


if __name__ == '__main__':
    box = lambda b: [[round(f(getattr(v, k) for v in b.V), 2) for k in 'xyz'] for f in (min, max)]
    for n, d in pieces().items():
        print(n, [tris(b)['all'] for b in d['levels']], box(d['levels'][0]), 'old', box(d['levels'][1]), 'lamps', len(d['levels'][0].lamps), len(d['levels'][1].lamps))
