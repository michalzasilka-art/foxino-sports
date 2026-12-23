"""The three farmhouses he rides over (house-a, house-b, house-c): shapes from course.json, (d, s, z) from the piece's origin (s of the ridge, the slope's height there).
The ridden snow in the middle is drawn by the code (roofs 3.2 / 3.4 m to each side): this snow stays 5 cm under it there and lies 10-20 cm higher beside it: that is the clean riding line."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402

C = json.load(open(os.environ.get('COURSE', os.path.join(HERE, '..', '..', '..', 'hp3', 'sports', 'snow', 'models', 'hp3', 'course.json'))))
import sys
sys.path.insert(0, os.environ.get('NOTES', 'C:/Users/micha/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_c583c902-f537-4298-a78b-1b7a9ac13ba8/halfpipe3'))
import hp3_course
CR = hp3_course.Course(os.path.join(sys.path[0], 'COURSE.json'))
ROOF = {r['id']: r for r in C['roofs']}
FEAT = {f['id']: f for f in C['features']}


def lerpt(T, x):
    if x <= T[0][0]:
        (a, p), (b, q) = T[0], T[1]
    elif x >= T[-1][0]:
        (a, p), (b, q) = T[-2], T[-1]
    else:
        i = next(i for i in range(len(T) - 1) if T[i][0] <= x <= T[i + 1][0])
        (a, p), (b, q) = T[i], T[i + 1]
    return p + (q - p) * (x - a) / (b - a)


SPEC = {
    # zf = where the timber begins; walls: rows of windows (z, places along the wall, w, h), lit = which of them, counted in order
    'house-a': dict(zf=.78, wall='plaster', shut='shutg', seed=3, chim=((5.0, 2.0, 1.7),),
                    gable=[(2.15, (-3.9, -1.3, 1.3, 3.9, 6.4), .92, 1.15), (4.55, (-1.9, 0, 1.9), .8, 1.0), (-.55, (4.3, 6.9), .9, 1.05)],
                    up=[(2.55, (-4.7, 4.7), .8, .7)], down=[(2.1, (-4.5, -2.25, 0, 2.25, 4.5), .92, 1.15), (-.62, (-4.4, -2.2, 2.5, 4.6), .9, 1.05)],
                    lit_l=(1, 6), lit_r=(2, 5), lit_u=(1,), lit_d=(1, 3, 7), door=('down', 0.15), balc=[('L', 1.2, 7.6, 1.02), ('R', 1.2, 7.6, 1.02), ('down', -5.6, 11.2, .78), ('L', -2.5, 5, 3.5), ('R', -2.5, 5, 3.5)]),
    'house-b': dict(zf=3.62, wall='plaster', shut='shutb', seed=8, chim=((-5.0, 2.2, 1.8), (5.0, 5.2, 1.5)),
                    gable=[(5.0, (-4.2, -1.7, .8, 3.3, 5.8), .95, 1.2), (7.15, (-1.1, .9), .85, 1.05), (2.2, (-4.6, -2.0, .6, 3.2, 5.8, 8.6), .95, 1.2), (.05, (7.6,), .9, .8)],
                    up=[(4.98, (-4.6, -2.3, 0, 2.3, 4.6), .98, 1.2), (2.42, (-4.72, -2.45, 2.45, 4.72), .98, 1.2)], down=[(2.0, (-4.8, 4.8), .95, 1.2)],
                    lit_l=(1, 6, 8, 10), lit_r=(2, 5, 9, 11), lit_u=(1, 4, 7), lit_d=(1,), door=('up', 0.0), balc=[('up', -5.6, 11.2, 3.62), ('L', -5.6, 10.4, 3.62), ('R', -5.6, 10.4, 3.62)]),
    'house-c': dict(zf=.35, wall='stone', shut=None, seed=15, chim=((-5.05, 1.6, 1.3),), logc='board2',
                    gable=[(1.45, (1.0, 3.3), .8, .85)], up=[], down=[(1.55, (-4.4, -2.7, 2.7, 4.4), .8, .85)],
                    lit_l=(), lit_r=(0,), lit_u=(), lit_d=(0,), door=('down', 0.0), gate=True, balc=[]),
}


def house(name, q=0):
    R, S = ROOF[name], SPEC[name]
    s1 = R['ridge']
    z0 = C_Y(s1)
    e0, e2 = R['eave'] - s1, R['eave2'] - s1
    sn = .60
    A, B_, D = R['yEave'] - z0, R['yRidge'] - z0, {'house-a': R['yEave'] - z0, 'house-b': (R.get('yEave2') or 0) - z0}.get(name, 0)
    if name == 'house-c':
        D = B_ - R['rise'] * e2 / -e0
    surf = lambda s: lerpt([(e0, A), (0, B_), (e2, D)], s)                       # untouched snow on the roof
    board = lambda s: surf(s) - sn
    ru = lambda s: board(s) - .24
    gr = lambda s, d: CR.ground(s1 + s, d) - z0
    code = (e0, 0 if name == 'house-a' else e2)                                  # here the code draws what he rides on
    ride = lambda s: CR.ride(s1 + min(max(s, e0 + .001), code[1] - .002)) - z0
    W = R['half']
    hw = FEAT[name + '-roof']['halfWidth']
    b = Bag()
    X_, S_ = X, Y                                                                # d to the right, s ahead
    # ---- the snow
    o_ = lambda d: sst(hw + .05, hw + .95, abs(d))
    big = lambda s: name == 'house-c' and s > 0
    edge = [(W - .02, 0), (W + .16, .34), (W + .06, .72), (W - .34, 1.0)] if not q else [(W - .02, 0), (W + .08, .7), (W - .4, 1.0)]
    ds = [e for e in edge] + ([(5.45, 1), (hw + .95, 1), (hw + .42, 1), (hw + .02, 1)] if not q else [(hw + .7, 1), (hw + .02, 1)])
    ds = [(-d, k) for d, k in ds] + [(d, k) for d, k in reversed(ds)]

    def rows(a, c, ea, ec, inner):
        lo = [(a - .02, 0), (a - .22, .34), (a - .12, .72), (a + .40, 1)] if ea else [(a, 1)]
        hi = [(c - .40, 1), (c + .12, .72), (c + .22, .34), (c + .02, 0)] if ec else [(c, 1)]
        if q:
            lo, hi = ([(a - .02, 0), (a - .12, .7), (a + .4, 1)] if ea else lo), ([(c - .4, 1), (c + .12, .7), (c + .02, 0)] if ec else hi)
        return lo + [(s, 1) for s in inner] + hi

    def top(s, d, k, kd, drop=0.0):
        f = min(1, k) * min(1, kd)
        o = o_(d)
        m = (ride(s) - .055) if code[0] - .3 <= s <= code[1] + .13 else surf(s) - .05
        z = m * (1 - o) + (surf(s) + .13 + .09 * (noise(d * .7 + 3, s * .55 + S['seed']) - .5)) * o
        if abs(s) < .9 and not big(.5):
            z -= o * .10 * (1 - abs(s) / .9)
        z -= drop * (1 - o) * (1 - sst(.5, 6, s))
        lo = board(max(e0, min(e2, s))) - .02
        w = 1 + .5 * (noise(s * .8 + d, S['seed']) - .5)
        dd = d + (math.copysign(1, d) * .14 * (noise(s * .9, 4.4) - .5) if kd < 1 else 0)
        return V3((dd, s + (.12 * (w - 1) if k < 1 else 0), lo + (z - lo) * f))
    sc = lambda p, n, i, j: 'run' if abs(p.x) < hw + .1 else (mix('snow', 'run', .5 * noise(p.x, p.y)) if n.z > .5 else mix('snow', 'rut', .6))
    if name == 'house-a':
        L1 = rows(e0, .12, True, False, (-7.2, -4.8, -2.4, -.8) if not q else (-5, -.8))
        L2 = rows(.03, e2, False, True, (.8, 3.0, 5.4, 7.8) if not q else (.8, 5.4))
        b.sheet([[top(s, d, k, kd) for d, kd in ds] for s, k in L1], sc)
        b.sheet([[top(s, d, k, kd, .62) for d, kd in ds] for s, k in L2], sc)
        dl = [d for d, kd in ds if abs(d) < hw + 1]
        P = [[top(.12, d, 1, 1) for d in dl], [top(.05, d, 1, 1, .30) + V3((0, .05 * (h2(i, 3) - .5), 0)) for i, d in enumerate(dl)], [top(.03, d, 1, 1, .62) - Z * .03 for d in dl]]
        b.sheet(P if not q else P[::2], lambda p, n, i, j: ('broke', 'broke2', 'broke')[i], up=V3((0, 1, -.2)))
    else:
        inner = ((-4.6, -2.2, 0, 1.6, 4.0, 6.4, 8.7, 10.5) if name == 'house-b' else (-4.6, -2.2, -.6, .8, 2.4, 4.2)) if not q else ((-3.5, 0, 2.6, 5.6, 8.6) if name == 'house-b' else (-3, -.6, .8, 2.4, 4.2))
        L1 = rows(e0, e2, True, name == 'house-b', inner)
        if name == 'house-c':
            L1 = L1[:-1] + [(e2 + .02, 1)]
        b.sheet([[top(s, d, k, kd) for d, kd in ds] for s, k in L1], sc)
        if name == 'house-c':                                                    # the kicker's broken face: layers of the winter, 1.7 m
            rim = [top(e2 + .02, d, 1, kd) for d, kd in ds]
            foot = [V3((p.x, e2 - .02, board(e2) - .02)) for p in rim]
            n = 5 if not q else 2
            P = [[a.lerp(c, i / (n - 1)) + V3((0, (.10 * (h2(i, j) - .5) if 0 < i < n - 1 else 0), 0)) for j, (a, c) in enumerate(zip(rim, foot))] for i in range(n)]
            for i in range(n - 1):
                b.sheet(P[i:i + 2], (lambda i: lambda p, nn, a, j: ('snow', 'broke', 'snow', 'broke2')[i] if a == 0 else ('broke', 'rut', 'broke2', 'broke')[i])(i), up=V3((0, 1, 0)))
    # ---- the roof's timber
    for a, c in ((e0, 0), (0, e2)):
        for sd in (-1, 1):
            b.beam((sd * (W - .06), a, board(a) - .16), (sd * (W - .06), c, board(c) - .16), .12, .36, 'beam', skip='T' if not q else 'TDFB' + ('L' if sd > 0 else 'R'))
        b.quad([(-W + .1, a, board(a) - .24), (W - .1, a, board(a) - .24), (W - .1, c, board(c) - .24), (-W + .1, c, board(c) - .24)], [col('log2', .75)] * 4, -Z)
    for s, o in ((e0, -1), (e2, 1)):
        b.beam((-W, s - o * .02, board(s) - .13), (W, s - o * .02, board(s) - .13), .14, .30, 'beam', skip='TFB' + ('' if not q else 'D'))
    x, sa, sb = W - 1.15, e0 + 1.2, e2 - 1.2
    if not q:
        for s in (sa + .1, sa * .5, 0, sb * .5, sb - .1):
            for sd in (-1, 1):
                b.beam((sd * (x - .05), s, ru(s) - .10 - (.1 if s == 0 else 0)), (sd * (W - .16), s, ru(s) - .10 - (.1 if s == 0 else 0)), .22, .26, 'log', skip='TF', tone=(1, .9, .6))
        for s, o in ((e2 - .02, 1),) if name != 'house-c' else ():
            for r_ in ((-W + .3, -hw - .5), (hw + .5, W - .3)):
                icicles(b, (r_[0], s + o * .10, board(s) - .02), (r_[1], s + o * .10, board(s) - .02), 9 if name == 'house-a' else 6, seed=S['seed'], hi=.95)
        for r_ in ((-W + .3, -hw - .7), (hw + .7, W - .3)):
            icicles(b, (r_[0], e0 - .10, board(e0) - .02), (r_[1], e0 - .10, board(e0) - .02), 7 if name == 'house-a' else 5, seed=S['seed'] + 1, hi=.55)
    # ---- the walls
    zf, lc = S['zf'], S.get('logc', 'log')
    inv = lambda z: (max(sa, (z - ru(0)) / (ru(sa) - ru(0)) * sa if z > ru(sa) else sa), min(sb, (z - ru(0)) / (ru(sb) - ru(0)) * sb if z > ru(sb) else sb))
    ch = .36 if not q else 1.1
    wc = lambda i: mix(S['wall'], 'plaster2' if S['wall'] == 'plaster' else 'stone2', .15 + .5 * h2(i, S['seed']))
    walls = {'L': (V3((-x, 0, 0)), Y, -X, (sa, sb), lambda z: inv(z), ru(0)), 'R': (V3((x, 0, 0)), Y, X, (sa, sb), lambda z: inv(z), ru(0)),
             'up': (V3((0, sa, 0)), X, -Y, (-x, x), lambda z: (-x, x), ru(sa)), 'down': (V3((0, sb, 0)), X, Y, (-x, x), lambda z: (-x, x), ru(sb))}
    for i, (w, (o, u, n, (a, c), span, zt)) in enumerate(walls.items()):
        low = min(gr((o + u * v).y, (o + u * v).x) for v in (a, 0, c)) - 1.6
        zw = min(zf, zt)
        m = 3 if not q else 1
        for j in range(m):
            v0, v1 = a + (c - a) * j / m, a + (c - a) * (j + 1) / m
            b.quad([o + u * v0 + Z * low, o + u * v1 + Z * low, o + u * v1 + Z * zw, o + u * v0 + Z * zw], [col(wc(i * 5 + j), .8), col(wc(i * 5 + j + 1), .8), wc(i * 7 + j + 3), wc(i * 7 + j + 2)], n)
        z1 = zf if w not in ('up', 'down') else max(zf, gr(o.y, 0) - .5)
        if zt > z1 + .1:
            logs(b, o, u, n, z1, zt, span, ch, lc, seed=S['seed'] + i, top=.72)
        if zt > zf + .3 and not (w == 'up' and name != 'house-b'):
            b.box(o + Z * zf, u, n, Z, (a - .06, c + .06), (0, .10), (-.14, .12), 'beam', 'FLRD' if not q else 'FLRDT')
    if not q:
        for sx in (-1, 1):
            for s, o in ((sa, -1), (sb, 1)):
                b.box((sx * x, s, 0), X, Y, Z, (-.13, .13), (-.13, .13), (zf - .1, ru(s) + .02), 'log2', 'TD' + ('L' if sx > 0 else 'R') + ('B' if o < 0 else 'F'), tone=(1, .95, .6))
    # ---- balconies
    B0 = {'L': (-X, V3((-x, 0, 0)), Y), 'R': (X, V3((x, 0, 0)), Y), 'up': (-Y, V3((0, sa, 0)), X), 'down': (Y, V3((0, sb, 0)), X)}
    for i, (w, a, L, z) in enumerate(S['balc']):
        n, o, u = B0[w]
        if q and L < 6:
            continue
        rf = (lambda a0, n: lambda v: ru(a0 + v) - z)(a, n) if w in 'LR' else (lambda v: (ru(e0 + .35) if w == 'up' else ru(e2 - .35)) - z)
        balcony(b, o + u * a, u, n, L, z, q, depth=1.0 if w in ('up', 'down') else .92, posts=4 if L > 10.5 else 3, seed=S['seed'] + i, roof=rf, step=.46 if name == 'house-a' else .62)
    # ---- windows and doors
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
                window(b, p + Z * z + (n * .10 if z > zf else V3()) * 0, u, n, ww, hh, lit=k in lit, q=q, shut=S['shut'] if not (w == 'down' and name == 'house-c') else None)
    w, v = S['door']
    n, o, u = B0[w]
    p = o + u * v
    gz = gr(p.y + n.y * .4, p.x)
    if S.get('gate'):                                                            # the hay barn's gate: boards and a cross
        gz = max(gz, zf - 1.3)
        P = lambda a, z, t=.06: p + u * a + n * t + Z * z
        b.quad([P(-1.75, gz - .4), P(1.75, gz - .4), P(1.75, gz + 2.65), P(-1.75, gz + 2.65)], 'beam', n)
        for i in range(8 if not q else 1):
            m = 8 if not q else 1
            a0, a1 = -1.55 + 3.1 * i / m, -1.55 + 3.1 * (i + 1) / m
            t = .8 + .4 * h2(i, 5)
            b.quad([P(a0, gz - .4, .09), P(a1, gz - .4, .09), P(a1, gz + 2.45, .09), P(a0, gz + 2.45, .09)], [col('gate', .7 * t), col('gate', .9 * t), col('gate', 1.1 * t), col('gate', .9 * t)], n)
        if not q:
            for a0, a1 in ((-1.5, -.08), (.08, 1.5)):
                b.beam(P(a0, gz + .1, .12), P(a1, gz + 2.3, .12), .05, .2, 'frame', up=u, skip='LFBTD')
                b.quad([P(a0, gz + .02, .13), P(a1, gz + .02, .13), P(a1, gz + .22, .13), P(a0, gz + .22, .13)], 'frame', n)
                b.quad([P(a0, gz + 2.2, .13), P(a1, gz + 2.2, .13), P(a1, gz + 2.4, .13), P(a0, gz + 2.4, .13)], 'frame', n)
                b.quad([P(a0, gz + .22, .125), P(a0 + .22, gz + .22, .125), P(a1, gz + 2.2, .125), P(a1 - .22, gz + 2.2, .125)], 'frame', n)
    else:
        P = lambda a, z, t: p + u * a + n * t + Z * z
        b.quad([P(-.74, gz - .3, .05), P(.74, gz - .3, .05), P(.74, gz + 2.42, .05), P(-.74, gz + 2.42, .05)], 'stone3', n)
        b.quad([P(-.56, gz - .3, .08), P(.56, gz - .3, .08), P(.56, gz + 1.92, .08), P(-.56, gz + 1.92, .08)], [col('door', .7), col('door', .8), col('door', 1.2), col('door', 1.05)], n)
        b.quad([P(-.50, gz + 1.98, .08), P(.50, gz + 1.98, .08), P(.50, gz + 2.28, .08), P(-.50, gz + 2.28, .08)], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
        b.lamps.append((P(0, gz + 1.9, 1.6), 6.0, .8))
        if not q:
            for a0, a1 in ((-.46, -.04), (.04, .46)):
                b.quad([P(a0, gz + .25, .10), P(a1, gz + .25, .10), P(a1, gz + 1.72, .10), P(a0, gz + 1.72, .10)], [col('door', .55), col('door', .6), col('door', .9), col('door', .8)], n)
            b.box(P(0, gz, 0), u, n, Z, (-1.0, 1.0), (.08, 1.0), (-1.3, .14), 'stone', 'FD', snow=True)
    # ---- chimneys, the wood pile, a bench
    for d, s, h in S['chim']:
        chimney(b, (d, s, 0), board(s) - .5, surf(s) + h, q=q)
    if not q:
        extras(b, name, x, sa, sb, gr, zf)
    b.shade(reach=.55, k=.40)
    global WIN
    WIN = b.win
    if not q:
        b.lamps = thin(b.lamps)
    return b.turned()


def extras(b, name, x, sa, sb, gr, zf):
    """a pile of split wood under a cushion of snow, against the wall"""
    sd, s0, L = {'house-a': (-1, 4.9, 2.6), 'house-b': (1, 1.0, 3.2), 'house-c': (1, -2.0, 2.2)}[name]
    d = sd * (x + .10)
    z = min(gr(s0, d + sd), gr(s0 + L, d + sd)) - .15
    n, o = X * sd, V3((d, s0, z))
    b.box(o, Y, n, Z, (0, L), (0, .75), (0, 1.25), 'raw2', 'FDTB', tone=(1, .8, .6))
    m, r = round(L / .32), 4
    for i in range(m):
        for j in range(r):
            c = mix('raw2', 'log', .2 + .65 * h2(i + 3 * j, 6))
            a0, a1, z0, z1 = L * i / m, L * (i + 1) / m, 1.25 * j / r, 1.25 * (j + 1) / r
            b.quad([o + Y * a0 + n * .75 + Z * z0, o + Y * a1 + n * .75 + Z * z0, o + Y * a1 + n * .75 + Z * z1, o + Y * a0 + n * .75 + Z * z1], [col(c, .55), col(c, .9), col(c, 1.15), col(c, .8)], n)
    b.cap(o + Z * 1.25, Y, n, (-.08, L + .08), (-.02, .86), .38, inset=.26)


def thin(L, near=2.6, most=9):
    """few pools: neighbours become one"""
    out = []
    for p, r, k in sorted(L, key=lambda q: -q[2]):
        if all((p.xy - o[0].xy).length > near for o in out):
            out.append((p, r, k))
    return out[:most]


def C_Y(s):
    """the slope's own height on the middle line (what the code calls T.y)"""
    F = next((f for f in C['features'] if f['s0'] <= s <= f['s1']), None)
    return CR.ride(s) - (lerpt([tuple(p) for p in F['profile']], s - F['s0']) if F else 0)


if __name__ == '__main__':
    for n in SPEC:
        for q in (0, 1):
            b = house(n, q)
            print('HOUSE', n, 'LOD%d' % q, tris(b), 'z', round(min(v.z for v in b.V), 2), round(max(v.z for v in b.V), 2), 'lamps', len(b.lamps), 'windows', WIN[0], 'lit', WIN[1])
