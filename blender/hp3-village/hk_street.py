"""the village beside the way: other houses and barns (home_*), the lantern of the field, a sledge, a bench and a pile of wood.
Origin of a house = the snow under its middle; local -Y = down the hill (the way he rides), +X = his left. home_r* stand on his right and look to the way with +X, home_l* on his left with -X.
What he sees: the gable towards the hill, the long side at the way, a little of the lower gable; the back is a plain wall."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402
import hk_house as HH  # noqa: E402

CR = HH.CR
U = V3((0, -1, 0))                                                                                     # down the hill
Q = lambda x, v, z: V3((x, -v, z))

# l along the way, w across, h = height of the wall at the eaves; base, wood, shutters; zf = where the timber begins; up / way / down: windows (place, height, width, height), lit = which of them shine
SPEC = {
    'home_l1': dict(l=12, w=8, h=5.6, base='plaster', log='log', shut='shutg', zf=2.5, balc='way', way=[(-4.1, 3.85), (-1.4, 3.85), (1.4, 3.85), (4.1, 3.85), (.2, .95), (3.9, .95)], up=[(-2.3, 3.9), (2.3, 3.9), (0, 5.9)], down=[(-2, 3.85), (2, 3.85), (0, 1.0)], lit=dict(way=(1, 5), up=(0,), down=(1,)), door=(-1.9, -1.0), chim=(1.0, 1.6), wood=None, seed=3),
    'home_l2': dict(l=11, w=7.6, h=5.4, base='stone', log='log2', shut='shutb', zf=2.2, balc='up', way=[(-3.4, 3.7), (-.6, 3.7), (2.4, 3.7), (3.6, .9)], up=[(-2.1, 4.1), (.2, 4.1), (0, 6.0)], down=[(-1.8, 3.6), (1.8, 3.6)], lit=dict(way=(2,), up=(1,), down=()), door=(.8, -1.0), chim=(-1.2, -1.4), wood=(-4.6, 2.6), seed=8),
    'home_l3': dict(l=10, w=8, h=5.2, base='stone', log='board', shut=None, zf=1.3, barn=True, way=[(3.4, 3.4)], up=[(0, 5.3)], down=[(0, 3.6)], lit=dict(way=(0,), up=(), down=()), gate=(-.6, -.7), chim=None, wood=None, seed=13),
    'home_r1': dict(l=12, w=8, h=5.6, base='plaster', log='log2', shut='shutb', zf=2.7, balc='up', way=[(-4, 3.9), (-1.2, 3.9), (1.6, 3.9), (4.2, 3.9), (3.9, 1.2)], up=[(-2.3, 4.25), (0, 4.25), (0, 6.1)], down=[(-2, 3.9), (2, 3.9), (0, 1.0)], lit=dict(way=(2, 4), up=(1,), down=(0,)), door=(.4, -.1), chim=(-1.1, 1.8), wood=None, seed=17),
    'home_r2': dict(l=10, w=7.6, h=5.0, base='stone', log='log', shut='shutg', zf=2.5, balc='way', way=[(-3.1, 3.6), (-.5, 3.6), (2.3, 3.6), (3.3, 1.2)], up=[(-1.9, 3.7), (1.9, 3.7), (0, 5.5)], down=[(-1.8, 3.5), (1.8, 3.5)], lit=dict(way=(0, 3), up=(1,), down=()), door=(1.1, -.1), chim=(1.2, -1.0), wood=None, seed=23),
    'home_r3': dict(l=11, w=7.6, h=5.2, base='stone', log='board', shut=None, zf=1.6, barn=True, way=[(-3.6, 3.6)], up=[(0, 5.4)], down=[(0, 3.6)], lit=dict(way=(), up=(0,), down=()), gate=(.7, .1), chim=None, wood=(3.0, 2.2), seed=29),
    'home_bl': dict(l=12, w=9, h=6.0, base='plaster', log='log2', shut=None, zf=2.8, balc='way', way=[(-4, 4.2), (-1.2, 4.2), (1.6, 4.2), (4.2, 4.2), (3.4, 1.1)], up=[(-2.6, 4.2), (0, 4.2), (2.6, 4.2), (0, 6.6)], down=[(-2, 4), (2, 4)], lit=dict(way=(0, 4), up=(2,), down=()), door=None, chim=(1.2, 1.4), wood=None, seed=31, far=True, low=-8.0),
    'home_br': dict(l=12, w=9, h=6.0, base='plaster2', log='log', shut=None, zf=3.0, balc='up', way=[(-4, 4.3), (-1.2, 4.3), (1.6, 4.3), (4.2, 4.3), (.4, 1.4)], up=[(-2.6, 4.7), (0, 4.7), (2.6, 4.7), (0, 6.8)], down=[(-2, 4), (2, 4)], lit=dict(way=(1, 2), up=(0,), down=(1,)), door=None, chim=(-1.2, -1.4), wood=None, seed=37, far=True, low=-8.0),
}
PITCH, OV, OE, TH = .50, 1.1, .9, .50

# Coder 4's 23 places (four of them moved a few metres along the way, out of the flights): s, side, gap, l, w, turn -> which of my houses
PLACES = [(600, -1, 2.4, 11, 8, 0, 'home_l2'), (607, 1, 3, 10, 7.6, .12, 'home_r2'), (623, -1, 7, 11, 8, 1.45, 'home_r1'), (684, -1, 1.6, 12, 8, -.1, 'home_l1'), (690, 1, 1.2, 10, 7.6, .1, 'home_r2'), (703, -1, 1.2, 11, 7.6, .05, 'home_l2'), (702.6, 1, 1.4, 12, 8, 0, 'home_r1'),
          (772.3, 1, 1.4, 12, 8, -.15, 'home_r1'), (774, -1, 3.4, 10, 8, .2, 'home_l3'), (787, 1, 1.1, 11, 7.6, 0, 'home_r3'), (786.9, -1, 1.5, 12, 8, 0, 'home_l1'), (855.4, 1, 2, 10, 7.6, .1, 'home_r2'), (860, -1, 1.6, 11, 8, 0, 'home_l2'), (874, 1, 6, 12, 8, 1.5, 'home_r3'),
          (636, 1, 9, 12, 9, 0, 'home_br'), (660, -1, 10, 12, 9, .1, 'home_bl'), (662, 1, 10, 12, 9, -.1, 'home_br'), (728, 1, 9, 13, 9, 0, 'home_br'), (746, 1, 9, 12, 9, .1, 'home_r1'), (824, -1, 9, 12, 9, 0, 'home_bl'), (830, 1, 9, 12, 9, .1, 'home_br'), (892, -1, 10, 13, 9, 0, 'home_bl'), (900, 1, 10, 12, 9, 0, 'home_br')]


def free(P, V):
    """does every corner stay out of what the course must keep free?"""
    y0, c, s_ = CR.ground(P['s'], P['d']), math.cos(P['turn']), math.sin(P['turn'])
    for p in V:
        s, d = P['s'] - p.x * s_ - p.y * c, P['d'] - (p.x * c - p.y * s_)
        up = p.z + y0 - CR.y(s)
        if up > .25 and CR.blocked(s, d, .06, up + .01, up):
            return False
    return True


def lie(s, d):
    """on the slope, nose down the fall line: turn and tilt"""
    gs, gd = (CR.ground(s + .8, d) - CR.ground(s - .8, d)) / 1.6, (CR.ground(s, d + .8) - CR.ground(s, d - .8)) / 1.6
    return dict(turn=round(math.atan2(gd, -gs), 3), tilt=round(math.atan(math.hypot(gs, gd)), 3))


def where():
    out, V = {}, {n: home(n, 0).V for n in SPEC}
    for s, sd, gap, l, w, yaw, name in PLACES:
        r = abs(math.sin(yaw)) * l / 2 + abs(math.cos(yaw)) * w / 2 + 1.1
        P = dict(s=s, d=round(sd * (CR.half_all(s) + gap + r), 2), turn=yaw, base='ground')
        while not free(P, V[name]):                                                                    # a step back from the way where a flight or the inside of a bend needs the place
            P['d'] = round(P['d'] + sd * .1, 2)
        out.setdefault(name, []).append(P)
    return out


def home(name, q=0):
    S = SPEC[name]
    l, w, h, zf, seed = S['l'], S['w'], S['h'], S['zf'], S['seed']
    sg = 1 if '_r' in name or name == 'home_br' else -1                                                # which way the long side looks
    b = Bag()
    b.win = [0, 0]
    far = S.get('far', False)
    a, c, lo = w / 2, l / 2, S.get('low', -5.2)
    yr = h + a * PITCH
    W, L = a + OV, c + OE
    board = lambda x: yr + .14 - abs(x) * PITCH
    # ---- snow on the roof: a thick quilt with a round lip, the ridge soft under it
    e = [(.02, 0), (-.17, .36), (-.06, .74), (.36, 1.0)] if q == 0 else [(.02, 0), (-.12, .6), (.36, 1.0)] if q == 1 else [(-.06, 0), (.2, 1.0)]
    xs = [(-W + d, f) for d, f in e] + [(-.95, 1), (0, 1), (.95, 1)] + [(W - d, f) for d, f in reversed(e)]
    vs = [(-L + d, f) for d, f in e] + ([(-.8, 1)] if q == 0 else []) + [(L - d, f) for d, f in reversed(e)]
    if q == 2:
        xs = [xs[0], xs[1], (0, 1), xs[-2], xs[-1]]

    def top(x, v, f, fx):
        if fx < 1 and f < 1 and abs(abs(v) - L) < .35:                                                # the corner: one clean edge
            o_ = next(d for d, g in e if g == f)
            x, v = math.copysign(W - o_, x), math.copysign(L - o_, v)
        n_ = noise(x * .6 + seed, v * .5 + 3)
        z = board(min(abs(x), W)) - .03 + TH * f * (.86 + .3 * n_) + ((.06 if abs(x) == .95 else -.12 if x == 0 else 0) * f)
        xx = x + (math.copysign(.10, x) * (noise(v * .9, seed) - .5) if fx < 1 and q == 0 else 0)
        return Q(xx, v, z)
    b.sheet([[top(x, v, min(fx, fv), fx) for x, fx in xs] for v, fv in vs], lambda p, n, i, j: mix('snow', 'run', .6 * noise(p.x, p.y)) if n.z > .5 else mix('snow', 'rut', .6))
    # ---- the roof's timber
    for sd in (-1, 1):
        b.quad([Q(0, -L + .05, board(0) - .24), Q(0, L - .05, board(0) - .24), Q(sd * (W - .06), L - .05, board(W - .06) - .24), Q(sd * (W - .06), -L + .05, board(W - .06) - .24)], col('log2', .75), -Z)
        if q < 2:
            b.quad([Q(sd * (W - .02), -L, board(W) - .30), Q(sd * (W - .02), L, board(W) - .30), Q(sd * (W - .02), L, board(W) + .02), Q(sd * (W - .02), -L, board(W) + .02)], [col('beam', .8), col('beam', .8), 'beam', 'beam'], X * sd)
        for vv in (-1, 1):
            z0, z1 = board(W - .02), board(0)
            P = [Q(sd * (W - .02), vv * L, z0 - .32), Q(0, vv * L, z1 - .32), Q(0, vv * L, z1 + .02), Q(sd * (W - .02), vv * L, z0 + .02)]
            b.quad(P, [col('board', .85), col('board', .85), 'board', 'board'], U * vv)
            if q == 0 and vv < 0:                                                                      # purlins that carry the overhang
                x = sd * (a - .35)
                b.beam(Q(x, -c + .05, board(x) - .42), Q(x, -L + .12, board(x) - .42), .2, .24, 'log', skip='TF', tone=(1, .9, .6))
    if q == 0:
        b.beam(Q(0, -c + .05, board(0) - .42), Q(0, -L + .12, board(0) - .42), .22, .28, 'log', skip='TF', tone=(1, .9, .6))
        for x, n, k in ((sg * (W - .06), 6 if not far else 0, 0), (-sg * (W - .06), 0, 1)):
            if n:
                icicles(b, Q(x - sg * .06, -L + .6, board(W) - .20), Q(x - sg * .06, L - .6, board(W) - .20), n, seed=seed, hi=.7)
    # ---- walls
    under = lambda x: board(x) - .22
    zt = under(a)
    half = lambda z: max(.02, min(a, (board(0) - .22 - z) / PITCH))
    wc = lambda i: mix(S['base'], 'plaster2' if 'plaster' in S['base'] else 'stone2', .1 + .5 * h2(i, seed))
    way, back = X * sg, -X * sg
    for i, (o, u, n, r, z1, main) in enumerate(((X * sg * a, U, way, c, zt, True), (-X * sg * a, U, back, c, zt, False), (Q(0, -c, 0), X, -U, a, board(0) - .24, True), (Q(0, c, 0), X, U, a, board(0) - .24, True))):
        gable = i > 1
        m = 2 if q == 0 and main and not far else 1
        for j in range(m):
            v0, v1 = -r + 2 * r * j / m, -r + 2 * r * (j + 1) / m
            b.quad([o + u * v0 + Z * lo, o + u * v1 + Z * lo, o + u * v1 + Z * zf, o + u * v0 + Z * zf], [col(wc(i * 5 + j), .8), col(wc(i * 5 + j + 1), .8), wc(i * 7 + j + 3), wc(i * 7 + j + 2)], n)
        span = (lambda z: (-half(z), half(z))) if gable else (lambda z: (-r, r))
        ch = (.42 if main and i != 3 else .84) if q == 0 and not far else (1.0 if q == 0 else 9.0)
        if S.get('barn') and q == 0:                                                                   # upright planks
            m = max(3, round(2 * r / (.62 if main and i != 3 else 2.0)))
            for j in range(m):
                v0, v1 = -r + 2 * r * j / m, -r + 2 * r * (j + 1) / m
                t = .66 + .5 * h2(j * 1.3 + i, seed)
                f0, f1 = (under(v0), under(v1)) if gable else (zt, zt)
                K = [col(S['log'], .55 * t), col(S['log'], .8 * t), col(S['log'], .95 * t), col(S['log'], .75 * t)]
                if gable and v0 < -.01 and v1 > .01:
                    b.quad([o + u * v0 + Z * zf, o + Z * zf, o + Z * under(0), o + u * v0 + Z * f0], K, n)
                    b.quad([o + Z * zf, o + u * v1 + Z * zf, o + u * v1 + Z * f1, o + Z * under(0)], K, n)
                else:
                    b.quad([o + u * v0 + Z * zf, o + u * v1 + Z * zf, o + u * v1 + Z * f1, o + u * v0 + Z * f0], K, n)
        elif gable:
            if q == 0:
                logs(b, o, u, n, zf, zt, lambda z: (-a, a), ch, S['log'], seed=seed + i, top=.74)
                logs(b, o, u, n, zt, z1, span, ch, S['log'], seed=seed + i + 9, top=.70)
            else:
                k = [col(S['log'], .55), col(S['log'], .55), col(S['log'], .75), col(S['log'], .75)]
                b.quad([o - u * a + Z * zf, o + u * a + Z * zf, o + u * a + Z * zt, o - u * a + Z * zt], k, n)
                b.tri([o - u * a + Z * zt, o + u * a + Z * zt, o + Z * (z1 + .02)], col(S['log'], .7), n)
        else:
            logs(b, o, u, n, zf, zt, span, ch, S['log'], seed=seed + i, top=.74)
        if q == 0 and main:
            b.box(o + Z * zf, u, n, Z, (-r - .05, r + .05), (0, .09), (-.13, .12), 'beam', 'FLRD')
    if q == 0 and not far:                                                                             # squared stones up the corners of the base, on the sides he sees
        n = 6
        for o, u, out in ((Q(sg * a, -c, 0), U, way), (Q(sg * a, c, 0), -U, way), (Q(sg * a, -c, 0), -X * sg, -U)):
            for i in range(n):
                z0 = zf - .16 - (i + 1) * .62
                e_ = .78 if (i % 2 == 0) == (out == way) else .46
                k = mix('stone3' if 'plaster' in S['base'] else 'stone2', 'stone', .6 * h2(i, seed + 3))
                b.quad([o + u * -.03 + Z * z0 + out * .03, o + u * e_ + Z * z0 + out * .03, o + u * e_ + Z * (z0 + .56) + out * .03, o + u * -.03 + Z * (z0 + .56) + out * .03], [col(k, .8), col(k, .86), col(k, 1.05), k], out)
    if q == 0:                                                                                         # corner posts at the way
        for vv in (-1, 1):
            b.box(Q(sg * a, vv * c, 0), X, U, Z, (-.13, .13), (-.13, .13), (zf - .1, zt + .02), 'log2', 'TD' + ('L' if sg > 0 else 'R') + ('B' if vv < 0 else 'F'), tone=(1, .95, .6))
    # ---- windows
    B0 = {'way': (X * sg * a, U, way), 'up': (Q(0, -c, 0), X, -U), 'down': (Q(0, c, 0), X, U)}
    for k, (o, u, n) in B0.items():
        for i, (v, z) in enumerate(S[k]):
            lit = i in S['lit'][k]
            if q == 2:
                if lit:
                    f, g = u * .5, Z * .62
                    b.quad([o + u * v + Z * z + n * .06 - f - g, o + u * v + Z * z + n * .06 + f - g, o + u * v + Z * z + n * .06 + f + g, o + u * v + Z * z + n * .06 - f + g], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
                continue
            small = z > h and k != 'way'
            window(b, o + u * v + Z * z, u, n, .74 if small else .95, .85 if small else 1.15, lit=lit, q=q or (far and not lit), shut=S['shut'] if k != 'down' and not small and not (k == S.get('balc')) else None, sill=k != S.get('balc'), bars=k != 'down')
    if q == 2:
        return b
    # ---- balcony, door or gate
    if S.get('balc') and (q == 0 or not far):
        k = S['balc']
        o, u, n = B0[k]
        r = (c - .5) if k == 'way' else (a - .35)
        z = (3.0 if not far else 3.2) if k == 'way' else 3.25
        rf = (lambda v: board(W - .3) - .3 - z) if k == 'way' else (lambda v: under(v - r) - z - .05)
        balcony(b, o - u * r + Z * z, u, n, 2 * r, z * 0, q or far, depth=.9, high=.92, posts=4 if k == 'way' else 3, seed=seed, roof=rf, step=.95)
    if S.get('door'):
        v, z = S['door']
        o, u, n = B0['way']
        P = lambda e, y, t: o + u * (v + e) + n * t + Z * (z + y)
        b.quad([P(-.72, -.6, .04), P(.72, -.6, .04), P(.72, 2.38, .04), P(-.72, 2.38, .04)], 'stone3' if 'plaster' in S['base'] else 'frame', n)
        b.quad([P(-.54, -.6, .07), P(.54, -.6, .07), P(.54, 1.9, .07), P(-.54, 1.9, .07)], [col('door', .6), col('door', .7), col('door', 1.15), col('door', 1.0)], n)
        b.quad([P(-.48, 1.96, .07), P(.48, 1.96, .07), P(.48, 2.26, .07), P(-.48, 2.26, .07)], ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
        b.lamps.append((P(0, 1.6, 1.4), 5.0, .7))
        if q == 0:
            b.quad([P(-.42, .2, .09), P(.42, .2, .09), P(.42, 1.6, .09), P(-.42, 1.6, .09)], [col('door', .5), col('door', .55), col('door', .85), col('door', .75)], n)
            b.box(P(0, 0, 0), u, n, Z, (-.95, .95), (.0, .95), (-1.5, .06), 'stone', 'FD', snow=True)
            b.box(P(0, 2.62, 0), u, n + Z * -.28, (Z + n * .28).normalized(), (-1.05, 1.05), (.0, .95), (0, .09), 'board', 'FT')
            b.cap(P(0, 2.71, 0), u, (n + Z * -.28).normalized(), (-1.1, 1.1), (.02, 1.02), .24, w=(Z + n * .28).normalized(), inset=.2)
    if S.get('gate'):
        v, z = S['gate']
        o, u, n = B0['way']
        P = lambda e, y, t: o + u * (v + e) + n * t + Z * (z + y)
        b.quad([P(-1.7, -1.2, .05), P(1.7, -1.2, .05), P(1.7, 2.75, .05), P(-1.7, 2.75, .05)], 'beam', n)
        m = 6 if q == 0 else 1
        for i in range(m):
            e0, e1, t = -1.5 + 3 * i / m, -1.5 + 3 * (i + 1) / m, .8 + .4 * h2(i, seed)
            b.quad([P(e0, -1.2, .08), P(e1, -1.2, .08), P(e1, 2.55, .08), P(e0, 2.55, .08)], [col('gate', .7 * t), col('gate', .9 * t), col('gate', 1.1 * t), col('gate', .9 * t)], n)
        if q == 0:
            for e0, e1 in ((-1.42, -.08), (.08, 1.42)):
                for y in (.35, 2.1):
                    b.quad([P(e0, y, .115), P(e1, y, .115), P(e1, y + .2, .115), P(e0, y + .2, .115)], 'frame', n)
                b.quad([P(e0, .55, .11), P(e0 + .22, .55, .11), P(e1, 2.1, .11), P(e1 - .22, 2.1, .11)], 'frame', n)
    # ---- chimney, wood
    if S.get('chim'):
        x, v = S['chim']
        chimney(b, Q(x * sg, v, 0), board(x) - .3, yr + 1.25, w=.78, q=q)
    if S.get('wood') and q == 0:
        v, m = S['wood']
        o, u, n = B0['way']
        pile(b, o + u * v + Z * (-1.4 if sg < 0 else -.9), u, n, m, 1.9 if sg < 0 else 1.7)
    b.shade(reach=.55, k=.40)
    if q == 0:
        b.lamps = sorted(b.lamps, key=lambda t: -t[2])
        keep = []
        for t in b.lamps:                                                                              # few pools of light, only at the way and low
            if t[0].z < 4.6 and all((t[0] - k[0]).length > 3 for k in keep) and len(keep) < 3:
                keep.append(t)
        b.lamps = keep
    return b


def pile(b, o, u, n, L, H, deep=.72):
    """split wood under a cushion of snow"""
    b.box(o, u, n, Z, (0, L), (0, deep), (0, H), 'raw2', 'FDTB', tone=(1, .8, .6))
    m, r = round(L / .42), max(2, round(H / .38))
    for i in range(m):
        for j in range(r):
            c = mix('raw2', 'log', .2 + .65 * h2(i + 3 * j, 6))
            a0, a1, z0, z1 = L * i / m, L * (i + 1) / m, H * j / r, H * (j + 1) / r
            b.quad([o + u * a0 + n * deep + Z * z0, o + u * a1 + n * deep + Z * z0, o + u * a1 + n * deep + Z * z1, o + u * a0 + n * deep + Z * z1], [col(c, .55), col(c, .9), col(c, 1.15), col(c, .8)], n)
    b.cap(o + Z * H, u, n, (-.08, L + .08), (-.02, deep + .12), .34, inset=.24)
    return b


def lantern(q=0):
    """the arm reaches to +X; the light is a glowing box round x .72, z 2.58, as in Coder 4's stand-in"""
    b = Bag()
    b.lathe([(.085, -.5), (.026, 2.93)] if q else [(.10, -.5), (.075, .40), (.026, 2.93)], 4 if q == 0 else 3, 'iron', m='C')
    b.beam((-.12 if q == 0 else 0, 0, 2.93), (.80, 0, 2.93), .055, .07, 'iron', m='C', skip='' if q == 0 else 'FBD')
    if q == 0:
        b.lathe([(.36, -.10), (.22, .13), (.0, .20)], 4, 'snow', m='C')
        for sd in (-1, 1):
            b.quad([(.03, .0006 * sd, 2.50), (.03, .0006 * sd, 2.42), (.54, .0006 * sd, 2.91), (.46, .0006 * sd, 2.91)], 'iron', Y * sd, 'C')
    r = .20
    R_ = lambda e, z: [V3((.72 + e * x, e * y, z)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    lo, hi, tip = R_(r, 2.75), R_(r + .02, 2.79), V3((.72, 0, 2.93))
    P, P1 = R_(.125, 2.40), R_(.125, 2.76)
    for i in range(4):
        j = (i + 1) % 4
        out = (hi[i] + hi[j]) / 2 - V3((.72, 0, 2.79))
        b.tri([hi[i], hi[j], tip], ['snow', 'snow', 'run'], out + Z, 'C')
        b.quad([P[i], P[j], P1[j], P1[i]], ['lit2', 'lit2', 'lit', 'lit'], out, 'G')
        if q == 0:
            b.quad([lo[i], lo[j], hi[j], hi[i]], 'iron', out, 'C')
            n, s_ = out.normalized(), (P[j] - P[i]).normalized()                                       # two bars of the cage on every side
            for p in (P[i] + n * .008 - s_ * .008, P[j] + n * .008 - s_ * .024):
                b.quad([p, p + s_ * .032, p + s_ * .032 + Z * .36, p + Z * .36], 'iron', n, 'C')
    b.quad(lo if q == 0 else hi, col('iron', .7), -Z, 'C')
    b.quad(R_(.134 if q == 0 else .125, 2.40 - .001), col('iron', .7), -Z, 'C')
    return b


def sledge(q=0):
    """an old hay sledge with horns, snow and two bundles; front to -Y"""
    b = Bag()
    for sd in (-1, 1):
        x = sd * .42
        P = [(1.05, .06), (-.75, .06), (-1.15, .22), (-1.30, .62)]
        for (y0, z0), (y1, z1) in zip(P, P[1:]):
            b.beam((x, y0, z0), (x, y1, z1), .08, .10, 'wood', up=Z if abs(y1 - y0) > .3 else Y, skip=('FB' if z1 < .6 else 'F') if q == 0 else '')
        for y in ((-.6, .1, .8) if q == 0 else ()):
            b.beam((x, y, .10), (x, y, .46), .07, .07, 'wood2', up=Y, skip='FB')
    for i in range(4 if q == 0 else 1):
        x0 = -.5 + (1.0 * i / 4 if q == 0 else 0)
        b.box((x0, 0, .46), X, Y, Z, (.01, .24 if q == 0 else 1.0), (-.85, 1.0), (0, .05), mix('board', 'raw2', .5 * h2(i, 3)), '', tone=(1, .85, .5))
    b.cap((0, 0, .51), X, Y, (-.46, .46), (-.2, .96), .20, inset=.16)
    if q == 0:
        b.lathe([(.0, -.42), (.17, -.40), (.19, 0), (.17, .40), (.0, .42)], 6, ['raw2', 'raw2', 'raw', 'raw2', 'raw2'], at=(0, -.5, .69), axis=X, flat=True)
    return b


def bench(q=0):
    """a bench at a wall, front to -Y, snow on it"""
    b = Bag()
    b.box((0, 0, 0), X, Y, Z, (-.95, .95), (-.42, 0), (.40, .47), 'board', '', tone=(1, .85, .5))
    for x in (-.7, .7):
        b.box((x, 0, 0), X, Y, Z, (-.06, .06), (-.36, -.06), (-.4, .40), 'wood2', 'TD')
    b.cap((0, 0, .47), X, Y, (-.93, .93), (-.44, .02), .22, inset=.15)
    return b


def pieces():
    W, out = where(), {}
    for n in SPEC:
        out[n] = dict(levels=[home(n, 0), home(n, 1), home(n, 2)], place=W.get(n, []))
    out['lantern'] = dict(levels=[lantern(0), lantern(1)])
    sp = []
    for s, sd, e in ((702, -1, 1.7), (797, -1, 1.9), (858, -1, 1.8), (610, 1, 2.0)):
        d = round(sd * (CR.half_all(s) + e), 2)
        sp.append(dict(s=s, d=d, base='ground', up=-.03, **lie(s, d)))
    out['sledge'] = dict(levels=[sledge(0), sledge(1)], place=sp)
    return out
