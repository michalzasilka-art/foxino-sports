"""The fans in winter: the same good faces as in people.py, in knitted hats, warm jackets, mittens and snow boots.
Colours in the game: hats = the hat's colour, jackets = the coat's, mittens = the accent (it takes the place of the skin on the arms), high boots = the shoes' colour."""
import math

import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

import people as P0
from people import CREAM, HAIR, HAIRS, HR, L_FA, L_TH, L_UA, SKINS, TAU, WHITE, Head, balls, body, collar, mix, scalp, smooth, strands, under_chin
from shape import ell, lathe, melt, mesh, move, paint, plain, rgb, ring, rot, tube

FUR, WOOD, DARK = 0xfff3e2, 0xd9995a, 0x5b4a86


# ================================================================= knitting, fur, quilting
def ribs(g, n, amp, c=(0, 0), q=1.0):
    """fine ribs round a body: every point goes in and out along the circle"""
    V = g[0].copy()
    x, y = V[:, 0] - c[0], (V[:, 1] - c[1]) / q
    r = np.hypot(x, y)
    k = 1 + amp * np.cos(np.arctan2(y, x) * n) / np.maximum(r, .03)
    V[:, 0], V[:, 1] = c[0] + x * k, c[1] + y * q * k
    return V, g[1]


def ribbed(n, k=.24, c=(0, 0), q=1.0):
    return lambda P, N: 1 - k * (.5 - .5 * np.cos(np.arctan2((P[:, 1] - c[1]) / q, P[:, 0] - c[0]) * n))


def crown(k=1.15, z0=.07, up=.01, tall=1.0, n=208):
    """the round part of a hat"""
    m = 26
    a0 = math.asin(np.clip((z0 - .02) / (HR[2] * k), -1, 1))
    A = [a0 + (math.pi / 2 - a0) * i / m for i in range(m + 1)]
    Q = [(math.cos(a), .02 + up + HR[2] * k * tall * math.sin(a)) for a in A]
    Q[-1] = (0, Q[-1][1])
    inner = [(r * .93, z - .012) for r, z in Q[:-1]][::-1]
    return lathe(inner + [(Q[0][0] * .985, Q[0][1] - .01)] + Q, n, (HR[0] * k, HR[1] * k))


def fur(path, r, step=.019, s=.021, seed=1):
    """fluffy fur along a line: many small balls round a soft roll"""
    rnd, L, out = np.random.default_rng(seed), [np.array(p, float) for p in path], [tube(path, r * .85, 14)]
    for a, b in zip(L, L[1:]):
        d = np.linalg.norm(b - a)
        t = (b - a) / max(d, 1e-6)
        u = np.cross(t, (.3, .5, .8))
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        for i in range(max(1, int(d / step))):
            for j in range(6):
                q = rnd.uniform(0, TAU)
                out.append(ell(a + t * d * (i + rnd.uniform(0, 1)) * step / max(d, step) + (u * math.cos(q) + w * math.sin(q)) * r * rnd.uniform(.8, 1.05), s * rnd.uniform(.75, 1.2), n=10, m=6))
    return out


fluff = lambda P, N: .93 + .07 * np.sin(P[:, 0] * 160 + 2 * np.sin(P[:, 2] * 130)) * np.sin(P[:, 2] * 150 + P[:, 1] * 140)


def on(me):
    """the point on the front of a body at x, z"""
    b = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])

    def f(x, z, lift=0.0):
        hit, n, _, _ = b.ray_cast(V3((x, -1, z)), V3((0, 1, 0)))
        return np.array(hit + n * lift)
    return f


# ================================================================= hats
HQ = HR[1] / HR[0]


def hat(h, kind):
    A, C = h.add, (0, .026)
    T = rot(-9)
    tilt = lambda g, d=(0, .026, .012): move(g, d, T)
    if kind in ('bobble', 'beanie', 'nordic'):
        tall = {'bobble': 1.04, 'beanie': 1.13, 'nordic': 1.08}[kind]
        g = ribs(crown(1.155, .07, .0, tall), 26, .0042, q=HQ)
        if kind == 'nordic':                                           # a pattern: a zigzag and dots in cream
            def pat(P, N):
                a, z = np.arctan2(P[:, 0], -(P[:, 1] - .026)), P[:, 2] + (P[:, 1] - .026) * .158
                zz = np.abs(z - (.165 + .016 * (2 * np.abs((a * 14 / TAU) % 1 - .5) * 2 - 1))) < .0085
                dt = ((((a * 14 / TAU) % 1) - .5) * .085) ** 2 + (z - .218) ** 2 < .0105 ** 2
                return 1 - (zz | dt).astype(float)
            A('_hat', [tilt(crown(1.155, .07, .0, tall))], WHITE, pat, raw=True)
            A('_flap', [ell((s * .222, .012, -.015), (.034, .092, .105), rot(0, s * 6)) for s in (1, -1)] + [move(ring((0, 0, .082), (HR[0] * 1.13, HR[1] * 1.13), .022, n=80, m=12), (0, .026, .012), T)], WHITE, 1, smooth=5)
            A('_cord', [tube([(s * .232, .0, -.10), (s * .238, -.04, -.17), (s * .222, -.075, -.245)], [.011, .010, .010], 10) for s in (1, -1)], CREAM, 0, raw=True)
            A('_tass', [b for s in (1, -1) for b in balls((s * .220, -.08, -.268), .026, 20, .013, 5)] + [ell((s * .220, -.08, -.268), .026) for s in (1, -1)], WHITE, 1, smooth=1, voxel=.006, shade=fluff)
            A('_pom', balls((0, .062, .305), .040, 46, .019, 3) + [ell((0, .062, .305), .042)], CREAM, 0, smooth=1, voxel=.006, shade=fluff)
            return h
        A('_hat', [tilt(g)], WHITE, 1, raw=True, shade=ribbed(26, .22, C, HQ))
        fold = ribs(ring((0, 0, .098), (HR[0] * 1.135, HR[1] * 1.135), .030, n=208, m=14, flat=1.45), 34, .0042, q=HQ)
        A('_fold', [tilt(fold)], WHITE, 1, raw=True, shade=lambda P, N: ribbed(34, .26, C, HQ)(P, N) * .93)
        if kind == 'bobble':
            A('_pom', balls((0, .072, .318), .052, 70, .022, 3) + [ell((0, .072, .318), .054)], CREAM, 0, smooth=1, voxel=.0065, shade=fluff)
    elif kind == 'trapper':                                            # fur in front and over the ears
        A('_hat', [tilt(crown(1.17, .06, .0, .98, 80))], WHITE, 1, raw=True, shade=lambda P, N: 1 - .22 * np.exp(-((np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1]) * 2)) / .05) ** 2)) * (P[:, 2] > .1))
        A('_fur', fur([(-.155, -.165, .125), (-.09, -.222, .155), (0, -.238, .165), (.09, -.222, .155), (.155, -.165, .125)], .046, s=.022, seed=4) + [b for s in (1, -1) for b in fur([(s * .195, -.115, .10), (s * .236, -.02, .035), (s * .240, .01, -.05), (s * .222, -.01, -.125)], .050, s=.022, seed=5 + s)], FUR, 0, smooth=1, voxel=.007, shade=fluff)
    elif kind == 'muffs':                                              # warm balls over the ears
        A('_bow', [ring((0, .02, .0), (.258, .292), .0165, rot(90), n=80, m=10, part=(4, 176))], CREAM, 0, raw=True)
        A('_ball', [b for s in (1, -1) for b in [ell((s * .262, .012, -.015), (.052, .070, .074))] + balls((s * .262, .012, -.015), (.050, .068, .072), 70, .019, 7)], WHITE, 1, smooth=1, voxel=.0065, shade=fluff)
    elif kind == 'warmband':                                           # a wide knitted band
        big = h.name == 'kim'                                          # (over a cloud of curls the band is wider and sits further back)
        rx, ry, y = (.280, .262, .046) if big else (HR[0] * 1.165, HR[1] * 1.165, .024)
        g = ribs(ring((0, 0, .118), (rx, ry), .022, n=208, m=14, flat=2.1), 34, .0038, q=ry / rx)
        A('_wband', [move(g, (0, y, 0), rot(-10))], WHITE, 1, raw=True, shade=ribbed(34, .22, (0, y), ry / rx))
    elif kind == 'beret':
        A('_beret', [ell((.030, .040, .205), (.268, .252, .082), rot(-8, 9)), tube([(.045, .03, .27), (.052, .03, .308)], .012, 10)], WHITE, 1, smooth=6, shade=lambda P, N: .80 + .20 * smooth(.13, .21, P[:, 2]))
        A('_bband', [move(ring((0, 0, .115), (HR[0] * 1.075, HR[1] * 1.075), .019, n=80, m=10, flat=1.5), (0, .026, .012), T)], WHITE, 1, raw=True, shade=lambda P, N: np.full(len(P), .74))
    elif kind == 'hood':                                               # the hood is up, with fur round the face
        fold = lambda P, N: 1 - .10 * (.5 + .5 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .3) * 18 + P[:, 1] * 16))
        A('_hood', [ell((0, .045, .035), HR * 1.19), ell((0, .06, -.13), (.215, .185, .17)), ell((0, .13, .19), (.12, .13, .10)), ell((0, .04, -.235), (.21, .16, .085))], WHITE, 1, smooth=5, shade=fold, cut=[ell((0, -.20, -.005), (.176, .20, .188), n=36, m=20)])
        A('_hfur', fur([(.190 * math.cos(a), -.128 - .020 * math.cos(2 * a), -.005 + .205 * math.sin(a)) for a in np.linspace(0, TAU, 25)], .036, s=.021, seed=9), FUR, 0, smooth=1, voxel=.007, shade=fluff)
    elif kind == 'goggles':                                            # ski goggles pushed up on the hat
        f = lambda x, z: np.array((x, -.243 + 1.7 * x * x + .62 * (z - .152), z - .020))
        n = 40
        E = [(.112 * math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), .175 + .050 * math.copysign(abs(math.sin(a)) ** .75, math.sin(a)) - .012 * math.exp(-(math.cos(a) / .22) ** 2) * (math.sin(a) < 0)) for a in np.linspace(0, TAU, n + 1)]
        A('_gframe', [tube([f(x, z) for x, z in E], .0135, 10)], CREAM, 0, raw=True)
        A('_gfoam', [tube([f(x * .96, .175 + (z - .175) * .96) + np.array((0, .018, 0)) for x, z in E], .019, 10)], DARK, 0, raw=True)
        V, F = [f(0, .175) + np.array((0, -.022, 0))], []
        for k in (.5, .85, 1):
            V += [f(x * k, .175 + (z - .175) * k) + np.array((0, -.022 * (1 - k * k), 0)) for x, z in E[:-1]]
        for i in range(n):
            j = (i + 1) % n
            F += [(0, 1 + i, 1 + j)] + [(1 + q * n + i, 1 + (q + 1) * n + i, 1 + (q + 1) * n + j, 1 + q * n + j) for q in range(2)]
        A('_glens', [(np.array(V), F)], lambda P, N: mix(mix(np.tile(rgb(0xff7a3c), (len(P), 1)), rgb(0xffd25a), smooth(.16, .22, P[:, 2])), rgb(WHITE), .75 * smooth(.012, .004, np.abs(P[:, 0] + .05 + (P[:, 2] - .175) * .5))), 0, raw=True)
        A('_gstrap', [move(ring((0, 0, .128), (HR[0] * 1.235, HR[1] * 1.235), .008, n=80, m=8, flat=2.6), (0, .026, .012), T)], DARK, 0, raw=True)
    return h


def bunches(h, low=True):
    """two bunches (or plaits) that come out under the hat"""
    if low:
        W = [move(ell((0, 0, 0), (.058, .056, .105)), (s * .272, .035, -.125), rot(0, -s * 14, 0)) for s in (1, -1)]
        h.add('_bun', W, strands(HAIR), .5, smooth=4)
        h.add('_bband', [ring((s * .243, .034, -.040), .034, .015, rot(0, s * 40, 0), n=24, m=8) for s in (1, -1)], WHITE, 1, raw=True)
    else:                                                              # plaits: a chain of soft knots
        W = [ell((s * (.232 + .006 * math.sin(i * 2.6)), -.035 - .012 * i, -.075 - .040 * i), (.036 - .003 * i, .034 - .003 * i, .030)) for s in (1, -1) for i in range(6)]
        h.add('_plait', W, strands(HAIR, .10, 40), .5, smooth=2, voxel=.0065)
    return h


def heads(only=None):
    S, out = SKINS, []
    J = [  # name, skin, the colours his hair can have, style, what he wears, more
        ('tim', S['light'], 'brown sand black ginger', 'under', ['bobble'], dict(kid=True, freckles=True)),
        ('mia', S['pale'], 'ginger blond brown dark', 'under', ['bunches', 'bobble'], dict(kid=True, freckles=True, lash=True)),
        ('sam', S['dark'], 'black dark', 'under', ['beanie', 'goggles'], dict(blush=0xc05a50)),
        ('lena', S['light'], 'blond brown red dark', 'underlong', ['volume', 'warmband'], dict(lash=True, ears=False)),
        ('opa', S['light'], 'white grey', 'under', ['trapper', 'glasses', 'moustache'], dict(old=True, ears=False)),
        ('oma', S['pale'], 'white lilac grey', 'curls', ['glasses', 'muffs'], dict(old=True, lash=True, ears=False)),
        ('ben', S['tan'], 'brown black sand red', 'under', ['beanie', 'beard'], dict()),
        ('zoe', S['brown'], 'black dark', 'puffs', ['muffs'], dict(kid=True, lash=True, blush=0xd86a5c, ears=False)),
        ('yuki', S['light'], 'black dark pink teal', 'bob', ['beret'], dict(lash=True, ears=False)),
        ('max', S['light'], 'red blond brown black', 'under', ['bobble', 'shades'], dict()),
        ('ana', S['olive'], 'dark black chestnut', 'underlong', ['bobble'], dict(lash=True, ears=False)),
        ('nour', S['tan'], '', None, ['scarfhead'], dict(lash=True, ears=False, brow=0x4a2c22)),
        ('leo', S['brown'], '', None, ['hood'], dict(kid=True, blush=0xd86a5c, ears=False, brow=0x33222a)),
        ('raj', S['olive'], 'black grey dark', 'short', ['muffs', 'moustache'], dict(ears=False)),
        ('ida', S['light'], 'blond chestnut ginger black', 'under', ['plaits', 'nordic'], dict(lash=True, ears=False)),
        ('kim', S['tan'], 'dark chestnut black red', 'curls', ['warmband'], dict(lash=True, ears=False)),
    ]
    for i, (n, sk, ha, st, gs, kw) in enumerate(J):
        if only and n not in only:
            continue
        kw.setdefault('blush', 0xff7f78)
        h = Head(n, sk, None, seed=i + 3, **kw)
        h.hairs = [HAIRS[q] for q in ha.split()]
        if st:
            P0.hair(h, st)
        for g in gs:
            if g == 'volume':                                          # (soft waves above the band)
                h.add('_top', [ell((0, .03, .150), (.216, .204, .165)), tube([(-.02, -.09, .285), (.09, -.125, .245), (.175, -.08, .17)], [.03, .050, .034]), tube([(-.02, -.09, .285), (-.10, -.12, .24), (-.17, -.07, .17)], [.03, .046, .032])], strands(HAIR, .14, 30), .5, smooth=5)
            elif g in ('bunches', 'plaits'):
                bunches(h, g == 'bunches')
            elif g in ('glasses', 'moustache', 'beard', 'shades', 'scarfhead'):
                P0.gear(h, g)
            else:
                hat(h, g)
        out.append(h)
    return out


# ================================================================= jackets and jumpers
PROF = np.array([(.198, .575), (.212, .60), (.213, .66), (.206, .74), (.196, .84), (.180, .93), (.150, .99)])


def torsos(only=None):
    out = {}

    def T(name, sleeve, legs, make):                                   # sleeve 'short' = the quilted sleeve; legs 'shorts' = warm trousers in high boots, 'bare' = leggings in high boots
        if only is None or name in only:
            out[name] = dict(parts=make(), sleeve=sleeve, legs=legs)
    CH = under_chin
    F = lambda P: P[:, 1] < 0
    angle = lambda P: np.arctan2(P[:, 0], -P[:, 1] / .8)

    def zipper(me, z0, z1, col=CREAM, r=.0072):
        f = on(me)
        L = [plain('zip', [tube([f(0, z, .002) for z in np.linspace(z1, z0, 9)], r, 10)], col, 0, CH)]
        return L + [plain('zip_t', [ell(f(0, z1 - .035, .010), (.011, .007, .018), n=12, m=8)], 0xffcf5a)]

    def knitneck(z=1.088, R=.088, r=.030):
        g = ribs(ring((0, .012, z), (R, R * .95), r, rot(6), n=160, m=12, flat=1.35), 22, .0035, (0, .012))
        return plain('neck', [g], WHITE, 1, lambda P, N: ribbed(22, .22, (0, .012))(P, N) * CH(P, N))

    def hem(z=.592, R=(.194, .157), r=.019, msk=1):
        g = ribs(ring((0, 0, z), R, r, n=200, m=10, flat=1.6), 40, .003, q=.81)
        return plain('hem', [g], WHITE, msk, lambda P, N: ribbed(40, .20, q=.81)(P, N) * .93)

    def puff(w=1.0):                                                   # soft quilted rolls, one over the other
        G, step = [], .070
        zz = np.linspace(.578, .985, 110)
        rr = np.interp(zz, PROF[:, 1], PROF[:, 0]) * w + .016 * np.abs(np.sin(np.pi * (zz - .578) / step)) ** .55 - .006
        return [lathe([(0, .578)] + [(r, z) for r, z in zip(rr, zz)] + [(0, 1.0)], 80, (1, .80)), tube([(-.108, 0, 1.0), (.108, 0, 1.0)], .102, 48), ell((0, 0, .945), (.186, .138, .15))]
    groove = lambda P, N: CH(P, N) * (1 - .42 * np.exp(-(((P[:, 2] - .578 + .035) % .070 - .035) / .0075) ** 2) * (P[:, 2] < .965))

    def puffer():
        me = melt('puffer', puff(), WHITE, 1, .0065, 3, groove)
        return [me, melt('puffer_c', [ring((0, .012, 1.092), (.090, .086), .031, rot(6), n=60, m=12, flat=1.25)], WHITE, 1, .0065, 3, lambda P, N: .92 * CH(P, N))] + zipper(me, .60, 1.075)

    def ski():                                                         # a ski jacket: a white band, a hood behind, pockets with zips
        band = lambda P: smooth(.842, .848, P[:, 2] + .10 * np.abs(P[:, 0])) * smooth(.952, .946, P[:, 2] + .10 * np.abs(P[:, 0]))
        me = melt('ski', body(1.07, .560, .006) + [ell((0, .105, 1.05), (.15, .08, .095))], WHITE, lambda P, N: 1 - band(P), voxel=.0065, shade=CH)
        f = on(me)
        pk = [tube([f(s * .075, .765, .001), f(s * .105, .735, .001), f(s * .128, .695, .001)], .0062, 8) for s in (1, -1)]
        return [me, melt('ski_c', [ring((0, .010, 1.090), (.090, .086), .026, rot(6), n=60, m=12, flat=1.4)], WHITE, 1, .0065, 3, lambda P, N: .92 * CH(P, N)), plain('ski_p', pk, CREAM), hem(.576, (.198, .160))] + zipper(me, .60, 1.07)

    def jumper():                                                      # a thick jumper with a snow pattern
        def pat(P, N):
            a, z = angle(P) * 18 / TAU, P[:, 2]
            t = 2 * np.abs(a % 1 - .5) * 2 - 1
            zz = (np.abs(z - (.955 + .012 * t)) < .0075) | (np.abs(z - (.835 - .012 * t)) < .0075)
            u, v = (a % 1 - .5) * .066, z - .895
            st = (np.minimum(np.abs(u), np.abs(v)) < .0042) & (np.hypot(u, v) < .021) | (np.minimum(np.abs(u + v), np.abs(u - v)) < .0055) & (np.hypot(u, v) < .017)
            dt = ((a + .5) % 1 - .5) ** 2 * .0044 + (z - .765) ** 2 < .0068 ** 2
            return 1 - (zz | st | dt).astype(float)
        return [melt('jumper', body(1.04), WHITE, pat, voxel=.0055, smooth=5, shade=lambda P, N: CH(P, N) * (1 - .07 * (.5 + .5 * np.sin(angle(P) * 60)))), knitneck(), hem()]

    def toggle():                                                      # a duffel coat with wooden toggles
        line = lambda P, N: CH(P, N) * (1 - .32 * np.exp(-((P[:, 0] - .034) / .0045) ** 2) * F(P)) * (1 - .30 * np.exp(-((np.maximum(np.abs(np.abs(P[:, 0]) - .098) / .040, np.abs(P[:, 2] - .665) / .034) - 1) / .07) ** 2) * F(P))
        me = melt('toggle', body(1.05, .525, .006) + [ell((0, .105, 1.05), (.155, .085, .10)), tube([(-.095, -.055, 1.055), (-.125, .02, 1.095), (-.07, .10, 1.125), (.07, .10, 1.125), (.125, .02, 1.095), (.095, -.055, 1.055), (0, -.10, 1.03), (-.095, -.055, 1.055)], .034, 14)], WHITE, 1, shade=line)
        f, G, H = on(me), [], []
        for z in (.955, .870, .785, .700):
            G += [tube([f(s * .012, z, .004), f(s * .040, z + .011, .003), f(s * .068, z, .003), f(s * .040, z - .011, .003), f(s * .012, z, .004)], .0055, 8) for s in (1, -1)]
            H.append(tube([f(-.026, z + .003, .013), f(.026, z - .003, .013)], [.0085, .0085], 12))
        return [me, plain('toggle_l', G, CREAM), plain('toggle_w', H, WOOD)]

    def parka():                                                       # a long quilted parka, thick fur round the neck
        me = melt('parka', puff(1.02) + [lathe([(0, .535), (.185, .535), (.206, .548), (.212, .60), (0, .62)], 80, (1, .80))], WHITE, 1, .0065, 3, groove)
        a = np.linspace(0, TAU, 25)
        fr = fur([(.118 * math.sin(q), .012 - .098 * math.cos(q), 1.080 + .022 * -math.cos(q) * -1) for q in a], .036, s=.021, seed=6)
        f = on(me)
        pk = [ell(f(s * .100, .672, .002), (.046, .016, .040)) for s in (1, -1)]
        return [me, melt('parka_f', fr, FUR, 0, .007, 1, lambda P, N: fluff(P, N) * (1 - .5 * (1 - CH(P, N)))), melt('parka_p', pk, WHITE, 1, .006, 2, lambda P, N: np.where(P[:, 2] > .690, .74, .95))] + zipper(me, .56, 1.02)

    def wrap():                                                        # a wool coat and a big soft scarf
        me = melt('wrap', body(1.05, .525, .006), WHITE, 1, shade=lambda P, N: CH(P, N) * (1 - .30 * np.exp(-((P[:, 0] - .050) / .0045) ** 2) * F(P)))
        f = on(me)
        st = lambda P, N: np.where(np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 9 + P[:, 2] * 20) > .35, 0.0, .5)
        L = [ring((0, .012, 1.075), (.102, .098), .037, rot(7), n=80, m=14), ring((.004, .010, 1.108), (.092, .088), .031, rot(3, 4), n=80, m=14)]
        end = [tube([f(.055, 1.045, .026), f(.066, .96, .018), f(.070, .87, .016), f(.072, .80, .014)], [.030, .034, .036, .036], 16)]
        fr = [tube([f(.044 + .0095 * i, .790, .016), f(.042 + .0105 * i, .745, .015)], .0052, 8) for i in range(6)]
        return [me, melt('wrap_s', L, CREAM, st, .0065, 2, lambda P, N: CH(P, N) ** .6), melt('wrap_e', end, CREAM, lambda P, N: np.where(np.sin((P[:, 2] - .8) * TAU / .075) > .2, 0.0, .5), .0065, 2), plain('wrap_f', fr, CREAM, .5), plain('wrap_b', [ell(f(x, z, .003), (.013, .007, .013), n=14, m=8) for z in (.86, .77, .68) for x in (-.055, .015)], WOOD)]

    def anorak():                                                      # light above, coloured below, one big pocket
        top = lambda P: smooth(.868, .874, P[:, 2] + .22 * np.abs(P[:, 0]))
        pk = lambda P: np.exp(-((np.maximum(np.abs(P[:, 0]) / .118, np.abs(P[:, 2] - .715) / .056) - 1) / .05) ** 2) * F(P)
        me = melt('anorak', body(1.06, .565, .004) + [ell((0, .10, 1.055), (.155, .085, .10)), tube([(-.095, -.055, 1.055), (-.125, .02, 1.095), (-.07, .10, 1.125), (.07, .10, 1.125), (.125, .02, 1.095), (.095, -.055, 1.055), (0, -.10, 1.03), (-.095, -.055, 1.055)], .032, 14)], CREAM, lambda P, N: 1 - top(P), voxel=.0065, shade=lambda P, N: CH(P, N) * (1 - .32 * pk(P)))
        return [me, hem(.580, (.197, .159))] + zipper(me, .86, 1.03, 0xff8a4a)

    def roll():                                                        # wide stripes and a rolled neck
        return [melt('roll', body(1.04), WHITE, lambda P, N: smooth(-.12, .12, np.sin((P[:, 2] - .585) * TAU / .135)), voxel=.0065, shade=lambda P, N: CH(P, N) * (1 - .07 * (.5 + .5 * np.sin(angle(P) * 60)))), knitneck(1.092, .087, .034), hem()]

    T('puffer', 'short', 'long', puffer), T('ski', 'long', 'shorts', ski), T('jumper', 'long', 'denim', jumper), T('toggle', 'long', 'bare', toggle)
    T('parka', 'short', 'shorts', parka), T('wrap', 'long', 'bare', wrap), T('anorak', 'long', 'long', anorak), T('roll', 'long', 'denim', roll)
    return out


# ================================================================= limbs: mask 1 = cloth, 0 = the mitten's colour (arms) or its own colour (legs)
def mitten(z=-L_FA, fist=False):
    if fist:
        return [ell((0, -.004, z + .002), (.055, .051, .054)), tube([(.042, -.014, z + .022), (.024, -.050, z + .010)], .019, 12)]
    return [ell((0, -.002, z - .010), (.052, .033, .066)), tube([(.030, -.006, z + .020), (.064, -.012, z + .002), (.074, -.014, z - .018)], [.019, .020, .017], 12)]


def limbs():
    O = {}
    top = lambda P, N: 1 - .18 * smooth(-.05, .03, P[:, 2]) * (P[:, 0] < 0)

    def quilt(z0, z1, r0, r1, name, step=.062, close=0.0):             # a quilted sleeve
        zz = np.linspace(z1, z0, 60)
        t = (z0 - zz) / (z0 - z1)
        rr = r0 + (r1 - r0) * t + .010 * np.abs(np.sin(np.pi * (z0 - zz) / step)) ** .6
        return melt(name, [lathe([(0, z1)] + list(zip(rr, zz)) + [(0, z0 + .002)], 48), ell((0, 0, z0), (r0 * .98, r0 * .98, r0 * .9))], WHITE, 1, .0065, 2, lambda P, N: top(P, N) * (1 - .40 * np.exp(-(((z0 - P[:, 2] + step / 2) % step - step / 2) / .0065) ** 2) * (P[:, 2] < z0 - .02)))
    O['ua_short'] = [quilt(-.004, -L_UA + .012, .076, .070, 'ua_q')]
    O['ua_long'] = [melt('ua_l', [tube([(0, 0, -.002), (0, 0, -.10), (0, 0, -L_UA)], [.074, .073, .067], 22)], WHITE, 1, smooth=4, shade=top)]
    cuff = lambda z=-.214, r=.043: ribs(ring((0, 0, z), r, .0175, n=120, m=10, flat=1.5), 16, .003)
    for k, fi in (('', False), ('_fist', True)):
        mit = [melt('mit', mitten(fist=fi) + [tube([(0, 0, -.20), (0, 0, -.25)], .036, 14)], WHITE, 0, .0055, 5, lambda P, N: 1 - .28 * smooth(-.245, -.225, P[:, 2])), plain('mit_c', [cuff()], WHITE, 0, lambda P, N: ribbed(16, .24)(P, N) * .92)]
        O['fa_bare' + k] = mit + [quilt(.0, -.186, .066, .058, 'fa_q')]
        O['fa_long' + k] = mit + [melt('fa_l', [tube([(0, 0, 0), (0, 0, -.12), (0, 0, -.185)], [.065, .062, .056], 20)], WHITE, 1, .007, 3)]
    O['th_long'] = [melt('th_l', [tube([(0, 0, 0), (0, 0, -L_TH)], [.094, .080], 22)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .4 * smooth(-.09, .02, P[:, 2]))]
    O['th_shorts'] = [melt('th_w', [tube([(0, 0, 0), (0, 0, -L_TH)], [.094, .076], 22)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .4 * smooth(-.09, .02, P[:, 2]))]
    O['th_bare'] = [melt('th_g', [tube([(0, 0, 0), (0, 0, -L_TH)], [.076, .064], 20)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .5 * smooth(-.17, -.05, P[:, 2]))]
    boot = [ell((0, .004, -.315), (.063, .070, .062)), ell((0, -.068, -.334), (.067, .080, .046))]
    sol = lambda: [move(lathe([(0, -.383), (.94, -.383), (1.0, -.375), (1.0, -.352), (0, -.346)], 40, (.070, .122)), (0, -.034, 0))]
    lace = lambda z=0: [tube([(-.030, -.076 - .020 * i, -.288 - .010 * i + z), (0, -.083 - .020 * i, -.279 - .010 * i + z), (.030, -.076 - .020 * i, -.288 - .010 * i + z)], .0062, 8) for i in range(3)]
    O['sh_long'] = [melt('sh_l', [tube([(0, 0, 0), (0, 0, -.16)], [.079, .076], 22), lathe([(0, -.286), (.074, -.286), (.082, -.276), (.083, -.21), (.077, -.15), (0, -.14)], 28)], WHITE, 1, smooth=3), melt('sh_bt', boot, 0xb8794a, 0, .006, 4, lambda P, N: 1 - .35 * smooth(-.315, -.28, P[:, 2])), plain('sh_so', sol(), 0x5a4a6e), plain('sh_la', lace(), CREAM)]
    a = np.linspace(0, TAU, 17)
    # high boots: the trousers go in (mask 1 = their colour), the boot has the shoes' colour (0), the fur its own (.5)
    O['sh_bare'] = [melt('sh_tr', [tube([(0, 0, 0), (0, .002, -.125)], [.076, .070], 22)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .30 * smooth(-.085, -.115, P[:, 2])), melt('sh_hb', [tube([(0, .002, -.150), (0, .004, -.21), (0, .004, -.30)], [.068, .065, .060], 22)] + boot, WHITE, 0, .0065, 4, lambda P, N: 1 - .20 * np.exp(-((P[:, 2] + .262) / .007) ** 2)),
                    melt('sh_fur', fur([(.058 * math.cos(q), .002 + .058 * math.sin(q), -.135) for q in a], .019, s=.013, seed=8), FUR, .5, .0055, 1, fluff), plain('sh_so2', sol(), CREAM, .5, lambda P, N: np.full(len(P), .94)), plain('sh_la2', lace(.004), CREAM, .5)]
    return O


# ================================================================= things: foam hand, flag, scarf and binoculars as in summer; instead of popcorn a mug of cocoa
def things():
    O = P0.things()
    sn = lambda P, N: np.where(np.abs(P[:, 2] - .020) < .026, 1.0, 0.0)
    mug = [lathe([(0, -.075), (.052, -.075), (.060, -.068), (.066, .02), (.070, .092), (.066, .099), (.058, .096), (.055, .080), (0, .078)], 60)]
    O['popcorn'] = [plain('mug', mug, WHITE, sn), plain('mug_c', [ell((0, 0, .080), (.057, .057, .006))], 0x7a4326),
                    melt('mug_m', [ell((x, y, .096 + d), (.021, .021, .016)) for x, y, d in ((-.026, -.012, 0), (.022, -.022, .002), (.004, .020, .003), (.0, -.004, .016))], 0xfff8ee, 0, .005, 2)]
    return O
