"""The fans, piece by piece: heads (centre of the head = 0), torsos (z = height above the ground), limbs (they hang down from 0), things for the hands."""
import math

import numpy as np
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

from shape import TAU, ell, join, lathe, melt, mesh, move, paint, plain, rgb, ring, rot, tube

INK, WHITE, CREAM = 0x2b1c3d, 0xffffff, 0xfff4e2
L_UA, L_FA, L_TH, L_SH = .26, .28, .28, .30            # shoulder-elbow, elbow-middle of the hand, hip-knee, knee-ankle
SHOULDER, HIP = (.205, 1.02), (.09, .66)
HR = np.array((.218, .205, .225))                      # the head's half sizes
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
mix = lambda a, b, k: a + (b - a) * k[:, None]


# ================================================================= heads
class Head:
    """parts = every mesh of the head; calm / cheer = the two mouths"""

    def __init__(self, name, skin, hair, kid=False, blush=0xff8a80, freckles=False, eye=INK, seed=1, lash=False, old=False, ears=True, brow=None):      # brow = the colour of the brows of a head whose hair nobody sees
        self.name, self.skin, self.hair, self.kid, self.seed, self.old = name, skin, hair, kid, seed, old
        self.parts, self.calm, self.cheer = [], [], []
        rnd = np.random.default_rng(seed)
        jaw = [ell((0, -.03, -.09), (.165, .155, .135)), ell((.095, -.095, -.075), .092), ell((-.095, -.095, -.075), .092)]
        if kid:
            jaw = [ell((0, -.035, -.075), (.175, .16, .125)), ell((.105, -.09, -.07), .1), ell((-.105, -.09, -.07), .1)]
        ears = [b for s in (1, -1) for b in (ell((s * .226, .012, -.02), (.034, .05, .062), rot(0, 0, s * 18)), ell((s * .215, .0, -.055), (.028, .03, .035)))] if ears else []
        nose = [ell((0, -.217, -.032), (.036, .036, .032) if not old else (.044, .042, .036))]
        neck = [tube([(0, .02, -.12), (0, .02, -.245)], .072, 20)]
        fr = [(rnd.uniform(.05, .13) * s, rnd.uniform(-.075, -.015)) for s in (1, -1) for _ in range(7)] if freckles else []

        def col(P, N):
            C = np.tile(rgb(skin), (len(P), 1))
            for s in (1, -1):                                          # rosy cheeks, the ear's inside, the tip of the nose
                C = mix(C, rgb(blush), .55 * np.exp(-(((P[:, 0] - s * .125) / .05) ** 2 + ((P[:, 2] + .06) / .038) ** 2)) * (P[:, 1] < -.05))
                C = mix(C, rgb(skin) * np.array((.86, .66, .66)), .8 * np.exp(-(((P[:, 0] - s * .247) / .016) ** 2 + ((P[:, 1] - .0) / .026) ** 2 + ((P[:, 2] + .015) / .034) ** 2)))
            C = mix(C, rgb(blush), .28 * np.exp(-((P[:, 0] / .03) ** 2 + ((P[:, 1] + .24) / .025) ** 2 + ((P[:, 2] + .03) / .03) ** 2)))
            for x, z in fr:
                C = mix(C, rgb(skin) * np.array((.80, .58, .46)), .75 * (np.hypot(P[:, 0] - x, P[:, 2] - z) < .0075) * (P[:, 1] < -.1))
            return C
        self.skin_me = melt(name + '_skin', [ell((0, 0, .02), HR)] + jaw + nose + ears + neck, col, voxel=.0075, smooth=7, shade=lambda P, N: 1 - .42 * smooth(-.165, -.215, P[:, 2]))
        self.parts.append(self.skin_me)
        me = self.skin_me
        self.bvh = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        big = 1.14 if kid else 1.0
        ex, ez = .08, .012 if not kid else .0
        for s in (1, -1):                                              # eyes: a dark oval, a big light, a small one, brown at the bottom
            p, n = self.on(s * ex, ez)
            R = self.turn(n)
            self.parts.append(paint(mesh('eye', move(ell((0, 0, 0), (.027 * big, .014, .041 * big)), p, R)), lambda P, N, p=p: mix(np.tile(rgb(eye), (len(P), 1)), rgb(0x7a4a3a), .75 * smooth(.0, -.036, P[:, 2] - p[2]))))
            self.parts.append(plain('light', [move(ell((-.0085 * big, -.0125, .0155 * big), (.0105 * big, .005, .0125 * big), n=14, m=8), p, R), move(ell((.009 * big, -.0125, -.0165 * big), (.005, .003, .006), n=12, m=6), p, R)], WHITE))
            if lash:
                q = [self.on(s * (ex + dx * big), ez + dz * big, .004)[0] for dx, dz in ((-.022, .034), (-.004, .046), (.018, .041), (.036, .03), (.048, .038))]
                self.parts.append(plain('lash', [tube(q, [.004, .007, .0075, .006, .003], 8)], INK))
            q = [self.on(s * x, ez + .072 * big + z, .004)[0] for x, z in ((.042, .0), (.066, .013), (.092, .012), (.116, -.004))]
            self.parts.append(plain('brow', [tube(q, [.0085, .0115, .0105, .006] if not old else [.013, .016, .014, .008], 10)], brow or 0xc4c4c4, 0 if brow else .5))
        q = [self.on(x, -.103 + .30 * x * x * 11, .0015)[0] for x in np.linspace(-.066, .066, 9)]
        self.calm.append(plain('smile', [tube(q, [.004, .0062, .007, .0072, .0074, .0072, .007, .0062, .004], 10)], 0x8e2f3f))
        self.calm.append(plain('dimple', [ell(self.on(s * .07, -.088, .001)[0], (.008, .005, .008), n=10, m=6) for s in (1, -1)], rgb_hex(rgb(skin) * np.array((.84, .62, .60)))))
        w, zt = .068 * (1.05 if kid else 1), -.078
        D = lambda a: (w * math.cos(a) * (1 if math.sin(a) >= 0 else .97), (.012 if math.sin(a) >= 0 else .066) * math.sin(a))     # a big laughing D
        self.cheer.append(self.patch('mouth', D, (0, zt), .0025, 0x6d1c33))
        self.cheer.append(self.patch('lip', lambda a: tuple(np.array(D(a)) * np.array((1.10, 1.14))), (0, zt), .0012, rgb_hex(rgb(skin) * np.array((.80, .55, .55)))))
        self.cheer.append(self.patch('tongue', lambda a: (.036 * math.cos(a), .021 * math.sin(a)), (0, zt - .042), .0045, 0xf0697a))
        self.cheer.append(self.patch('teeth', lambda a: (.055 * math.cos(a), (.0075 if math.sin(a) >= 0 else .015) * math.sin(a)), (0, zt + .0005), .0045, WHITE))

    def on(self, x, z, lift=0.0):
        """the point of the face at x, z, and the way it looks"""
        hit, n, _, _ = self.bvh.ray_cast(V3((x, -1, z)), V3((0, 1, 0)))
        return np.array(hit + n * lift), np.array(n)

    @staticmethod
    def turn(n):
        """-Y turned to n (no roll)"""
        f = -n / np.linalg.norm(n)
        x = np.cross(f, (0, 0, 1))
        x = x / np.linalg.norm(x)
        return np.c_[x, f, np.cross(x, f)]

    def patch(self, name, f, c, lift, col):
        """a flat shape laid on the face: f(angle) = its outline"""
        V, F, n, m = [self.on(c[0], c[1], lift)[0]], [], 40, 5
        for k in range(1, m + 1):
            for i in range(n):
                x, z = f(TAU * i / n)
                V.append(self.on(c[0] + x * k / m, c[1] + z * k / m, lift if k < m else lift * .2)[0])
        for i in range(n):
            j = (i + 1) % n
            F.append((0, 1 + j, 1 + i))
            for k in range(m - 1):
                a, b = 1 + k * n, 1 + (k + 1) * n
                F.append((a + i, a + j, b + j, b + i))
        me = mesh(name, (np.array(V), F))
        if me.polygons[0].normal.y > 0:
            me.flip_normals()
        return paint(me, col)

    def add(self, name, parts, col, msk=0.0, voxel=.008, smooth=5, shade=None, cut=None, raw=False):
        self.parts.append(plain(self.name + name, parts, col, msk, shade) if raw else melt(self.name + name, parts, col, msk, voxel, smooth, shade, cut))
        return self


def rgb_hex(c):
    c = np.clip(np.round(np.array(c) * 255), 0, 255).astype(int)
    return int(c[0]) << 16 | int(c[1]) << 8 | int(c[2])


HAIR = 0xe2e2e2                                                       # (hair, brows and beards: light grey here, mask .5 = the colour comes from the game)


def strands(hair, amp=.13, f=26, way=None):
    """hair colour with soft strands: lighter and darker lines along the way it is combed"""
    def col(P, N):
        a = np.arctan2(P[:, 0], -P[:, 1] + .02) if way is None else way(P)
        k = .5 + .5 * np.sin(a * f + 3 * np.sin(P[:, 2] * 14))
        return np.clip(rgb(hair) * (1 - amp + 2 * amp * k)[:, None] + .05 * smooth(.05, .25, P[:, 2])[:, None], 0, 1)
    return col


scalp = lambda k=1.07, back=.035, up=.03: ell((0, back, .02 + up), HR * k)


def balls(c, r, n, s, seed, lo=-1.0, keep=lambda d: True):
    """many small balls on a big one: curls"""
    rnd, out = np.random.default_rng(seed), []
    for i in range(n):
        z = 1 - 2 * (i + .5) / n
        a = i * 2.39996 + rnd.uniform(-.2, .2)
        d = np.array((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        if z < lo or not keep(d):
            continue
        out.append(ell(np.array(c) + d * np.array(r), s * rnd.uniform(.85, 1.15), n=12, m=8))
    return out


FACE2 = lambda d: not (d[1] < -.30 and d[2] < .50)
FACE = lambda d: not (d[1] < -.35 and d[2] < .42)                       # (no curls in the face)


def hair(h, style):
    c, A = HAIR, lambda n, p, col, msk=.5, **k: h.add(n, p, col, msk, **k)
    if style == 'short':                                               # a man's short hair, a soft wave to one side
        A('_hair', [scalp(1.06, .038, .03), tube([(-.15, -.10, .20), (-.03, -.165, .245), (.10, -.13, .225), (.17, -.04, .17)], [.045, .062, .058, .035]), ell((0, .0, .19), (.17, .17, .09)), ell((.2, -.035, .05), (.028, .05, .075)), ell((-.2, -.035, .05), (.028, .05, .075))], strands(c), smooth=6)
    elif style == 'tuft':                                              # a boy's wild tuft
        L = [tube([(x0, y0, .19), (x0 * 1.1 + dx * .5, y0 - .03 + dy, .265), (x0 + dx, y0 - .02 + dy * 2, .315 + dz)], [.052, .042, .017]) for x0, y0, dx, dy, dz in ((-.09, -.09, -.07, -.035, -.03), (-.02, -.12, -.02, -.055, .0), (.06, -.10, .06, -.05, -.01), (.0, -.02, .03, .0, .03), (.10, -.01, .09, .0, -.03), (-.10, .02, -.09, .01, -.02), (.02, .08, .0, .06, .0))]
        A('_hair', [scalp(1.065, .036, .03), ell((0, -.02, .18), (.165, .17, .085))] + L, strands(c), smooth=4, voxel=.007)
    elif style == 'afro':
        A('_hair', [ell((0, .045, .10), (.265, .235, .24))] + balls((0, .045, .10), (.258, .228, .232), 150, .036, h.seed, -.62, FACE), c, smooth=2, voxel=.008)
    elif style == 'curly':
        A('_hair', [scalp(1.08, .04, .04)] + balls((0, .035, .06), HR * 1.08, 80, .05, h.seed, -.45, FACE), c, smooth=3)
    elif style == 'long':                                              # long hair with a parting, down to the shoulders
        W = []
        for s in (1, -1):
            W += [tube([(s * .02, -.10, .262), (s * .13, -.135, .20), (s * .215, -.075, .06), (s * .232, -.02, -.09), (s * .222, .01, -.24)], [.035, .052, .056, .058, .04]), tube([(s * .03, .02, .27), (s * .17, .03, .19), (s * .235, .04, .0), (s * .21, .07, -.26)], [.04, .06, .062, .045])]
        A('_hair', [scalp(1.075, .045, .03), ell((0, .12, -.06), (.20, .10, .23))] + W, strands(c, .14, 30), smooth=5)
    elif style == 'bob':                                               # a round bob with a full fringe
        W = [tube([(s * .215, -.09, .10), (s * .235, -.055, -.03), (s * .215, -.055, -.135)], [.045, .055, .04]) for s in (1, -1)]
        A('_hair', [scalp(1.085, .035, .03), ell((0, .06, -.05), (.235, .165, .135)), tube([(-.17, -.125, .125), (-.09, -.185, .128), (0, -.20, .13), (.09, -.185, .128), (.17, -.125, .125)], .046)] + W, strands(c, .12, 34), smooth=5)
    elif style == 'pony':                                              # two bunches, a fringe to the side
        W = [move(ell((0, 0, 0), (.062, .06, .115)), (s * .295, .045, -.05), rot(0, -s * 22, 0)) for s in (1, -1)] + [ell((s * .245, .04, .055), (.05, .045, .045)) for s in (1, -1)]
        A('_hair', [scalp(1.07, .038, .03), tube([(-.03, -.12, .245), (.08, -.17, .185), (.165, -.12, .11)], [.03, .055, .03]), tube([(-.03, -.12, .245), (-.10, -.16, .175), (-.17, -.11, .10)], [.03, .045, .025])] + W, strands(c), smooth=5)
        A('_band', [ring((s * .262, .042, .035), .04, .016, rot(0, s * 62, 0), n=24, m=8) for s in (1, -1)], WHITE, 1, raw=True)
    elif style == 'bun':                                               # combed back into a bun
        A('_hair', [scalp(1.06, .042, .028), ell((0, .06, .285), (.095, .09, .08)), ell((0, -.09, .19), (.13, .09, .06))], strands(c, .12, 26, lambda P: P[:, 0] * 5), smooth=6)
        A('_band', [ring((0, .055, .245), .07, .016, rot(-8), n=28, m=8)], WHITE, 1, raw=True)
    elif style == 'bald':                                              # only a soft wreath of hair
        A('_hair', [b for s in (1, -1) for b in (ell((s * .205, .045, .015), (.045, .085, .07)), ell((s * .15, .145, .0), (.09, .075, .08)))] + [ell((0, .185, -.01), (.10, .05, .08))], c, smooth=6)
    elif style == 'puffs':                                             # two round puffs, tight hair with partings
        A('_hair', [scalp(1.045, .036, .028)] + balls((.165, .02, .245), .075, 34, .028, h.seed) + balls((-.165, .02, .245), .075, 34, .028, h.seed + 1) + [ell((s * .165, .02, .245), .08) for s in (1, -1)], c, smooth=2, voxel=.0075)
        A('_band', [ring((s * .138, .018, .195), .05, .014, rot(0, s * 32, 0), n=24, m=8) for s in (1, -1)], WHITE, 1, raw=True)
    elif style == 'quiff':                                             # a big swept lock
        A('_hair', [scalp(1.055, .042, .026), tube([(-.14, -.07, .19), (-.06, -.15, .25), (.05, -.165, .29), (.15, -.11, .285)], [.04, .062, .066, .03]), tube([(-.10, .02, .22), (.0, -.05, .28), (.12, -.03, .28)], [.05, .065, .035]), ell((0, .05, .19), (.17, .16, .08))], strands(c, .13, 22, lambda P: P[:, 0] * 3 + P[:, 2] * 5), smooth=5)
    elif style == 'tail':                                              # combed back into a high tail that swings behind
        A('_hair', [scalp(1.055, .042, .026), ell((0, -.10, .18), (.14, .085, .06)), tube([(0, .20, .20), (0, .30, .22), (0, .36, .10), (0, .345, -.05), (0, .31, -.15)], [.04, .062, .075, .062, .02])], strands(c, .13, 26, lambda P: P[:, 0] * 5), smooth=5)
        A('_band', [ring((0, .225, .205), .045, .016, rot(80), n=24, m=8)], WHITE, 1, raw=True)
    elif style == 'curls':                                             # a cloud of big curls down to the chin
        A('_hair', [scalp(1.08, .04, .04), ell((0, .08, -.05), (.23, .15, .17))] + balls((0, .05, .035), (.245, .215, .245), 96, .058, h.seed, -.86, FACE2), c, smooth=3)
    elif style == 'under':                                             # what a hat leaves to be seen
        A('_hair', [scalp(1.03, .034, .01)] + [ell((s * .2, -.05, .03), (.03, .055, .075)) for s in (1, -1)], strands(c), smooth=6)
    elif style == 'underlong':
        A('_hair', [scalp(1.03, .034, .01), ell((0, .11, -.08), (.2, .1, .21))] + [tube([(s * .205, -.075, .08), (s * .228, -.03, -.08), (s * .215, .0, -.24)], [.04, .056, .04]) for s in (1, -1)], strands(c, .14, 30), smooth=5)
    return h


def dome(k=1.10, z0=.07, up=.02, flat=1.0):
    """the crown of a cap: the head a little larger, from z0 up"""
    n = 26
    a0 = math.asin(np.clip((z0 - .02) / (HR[2] * k), -1, 1))
    P = [(math.cos(a0 + (math.pi / 2 - a0) * i / n), .02 + up + HR[2] * k * flat * math.sin(a0 + (math.pi / 2 - a0) * i / n) * 1.0) for i in range(n + 1)]
    P[-1] = (0, P[-1][1])
    inner = [(r * .93, z - .012) for r, z in P[:-1]][::-1]
    return lathe(inner + [(P[0][0] * .985, P[0][1] - .01)] + P, 80, (HR[0] * k, HR[1] * k))


def visor(R=None, long=.15, z=.082):
    """a cap's peak: it starts on the front of the band and reaches forward, bent down a little at both sides"""
    V, F, n, m = [], [], 30, 8
    for lay in (1, -1):
        for i in range(n + 1):
            a = math.pi * (1.06 + .88 * i / n)
            far = max(0.0, math.sin(math.pi * i / n)) ** .55
            for k in range(m + 1):
                t = k / m
                x, y = .236 * math.cos(a) * (1 + .03 * t * far), .222 * math.sin(a) - long * far * t
                th = .0065 * math.sqrt(max(0.0, 1 - t ** 6)) * min(1, far * 3)
                V.append((x, y, z - .9 * x * x - .12 * long * t * t * far / .15 * .35 + lay * th))
    s = (n + 1) * (m + 1)
    for i in range(n):
        for k in range(m):
            p, q = i * (m + 1) + k, (i + 1) * (m + 1) + k
            F += [(p, q, q + 1, p + 1), (s + p, s + p + 1, s + q + 1, s + q)]
    V = np.array(V)
    return (V if R is None else V @ R.T), F


def gear(h, kind):
    A = h.add
    seams = lambda P, N: 1 - .22 * np.exp(-((np.abs(np.sin(np.arctan2(P[:, 0], P[:, 1]) * 3)) / .05) ** 2)) * (P[:, 2] > .1)
    if kind in ('cap', 'capback'):
        R = rot(-7) if kind == 'cap' else rot(8, 0, 180)
        A('_cap', [move(dome(1.15, .07, .01), (0, .026, 0))], WHITE, 1, raw=True, shade=seams)
        A('_peak', [visor(R)], WHITE, 1, raw=True, shade=lambda P, N: .82 + .18 * (N[:, 2] > 0))
        A('_knob', [ell((0, .026, .291), (.018, .018, .011), n=14, m=8), ring((0, .026, .078), (HR[0] * 1.135, HR[1] * 1.135), .009, n=44, m=8)], CREAM, 0, raw=True)
    elif kind == 'sunhat':
        prof = [(.225, .115), (.27, .100), (.315, .070), (.342, .040), (.350, .036), (.353, .046), (.328, .078), (.28, .114), (.232, .138)]
        weave = lambda P, N: .90 + .10 * np.sin(np.hypot(P[:, 0], P[:, 1]) * 330 + (P[:, 2] > .12) * P[:, 2] * 330)
        A('_hat', [move(lathe(prof + [prof[0]], 48, (1, .98)), (0, .025, .03), rot(4)), move(dome(1.15, .10, .02, .98), (0, .025, .03), rot(4))], WHITE, 1, raw=True, shade=weave)
        A('_ribbon', [ring((0, .02, .177), (HR[0] * 1.10, HR[1] * 1.10), .02, rot(4), n=60, m=10, flat=1.4)], CREAM, 0, raw=True)
    elif kind == 'headband':
        A('_hband', [ring((0, .022, .125), (HR[0] * 1.135, HR[1] * 1.15), .02, rot(-13), n=44, m=10, flat=1.5)], WHITE, 1, raw=True)
    elif kind == 'scarfhead':                                          # a headscarf, soft folds round the face
        fold = lambda P, N: 1 - .13 * (.5 + .5 * np.sin(np.arctan2(P[:, 0], P[:, 2] + .3) * 26 + P[:, 1] * 22))
        A('_veil', [ell((0, .035, .03), HR * 1.13), ell((0, .06, -.13), (.205, .175, .16)), tube([(-.14, -.06, -.20), (0, -.13, -.235), (.14, -.06, -.20)], .06), ell((0, .05, -.24), (.21, .15, .08))], WHITE, 1, smooth=5, shade=fold, cut=[ell((0, -.20, -.012), (.168, .20, .178), n=36, m=20)])
        A('_edge', [ring((0, -.125, -.012), (.166, .176), .012, rot(90), n=48, m=8)], CREAM, 0, raw=True)
    elif kind == 'visor':
        A('_vband', [ring((0, 0, .10), (HR[0] * 1.06, HR[1] * 1.07), .026, n=44, m=10, flat=1.35)], WHITE, 1, raw=True)
        A('_peak', [visor(rot(-7), long=.17, z=.095)], WHITE, 1, raw=True)
    elif kind == 'glasses':
        G = []
        for s in (1, -1):
            p, n = h.on(s * .082, .012, .021)
            G += [ring(p, .050, .0075, h.turn(n) @ rot(90), n=30, m=8), tube([p + np.array((s * .048, .012, .008)), (s * .222, -.06, .02), (s * .235, .02, .0)], .006, 8)]
        G.append(tube([h.on(-.034, .022, .02)[0], h.on(0, .03, .012)[0], h.on(.034, .022, .02)[0]], .0065, 8))
        A('_glasses', G, 0x4a2f5e, raw=True)
    elif kind == 'shades':
        G = [move(ell((0, 0, 0), (.058, .013, .043)), h.on(s * .078, .015, .012)[0], h.turn(h.on(s * .078, .015)[1])) for s in (1, -1)]
        A('_lens', G, lambda P, N: mix(np.tile(rgb(0x2a1f55), (len(P), 1)), rgb(0x8f7bff), .85 * smooth(-.02, .05, P[:, 2])), raw=True)
        A('_frame', [tube([(s * .13, -.155, .03), (s * .222, -.05, .022), (s * .235, .02, .0)], .007, 8) for s in (1, -1)] + [tube([h.on(-.03, .032, .012)[0], h.on(0, .036, .008)[0], h.on(.03, .032, .012)[0]], .008, 8)], 0xffb23e, raw=True)
    elif kind == 'beard':
        A('_beard', [ell((0, -.055, -.135), (.165, .145, .10)), ell((.165, -.03, -.075), (.055, .09, .09)), ell((-.165, -.03, -.075), (.055, .09, .09))], strands(HAIR, .12, 40), .5, smooth=6, cut=[ell((0, -.21, -.075), (.088, .13, .052))])
        A('_must', [tube([(s * .008, -.225, -.062), (s * .05, -.212, -.066), (s * .09, -.178, -.085)], [.019, .02, .01], 12) for s in (1, -1)], strands(HAIR), .5, smooth=2, voxel=.006)
    elif kind == 'moustache':
        A('_must', [tube([(s * .006, -.228, -.064), (s * .052, -.216, -.068), (s * .098, -.18, -.058)], [.023, .025, .009], 12) for s in (1, -1)], strands(HAIR, .06), .5, smooth=2, voxel=.006)
    return h


HAIRS = dict(black=0x2f2435, dark=0x47291f, brown=0x7d4a28, chestnut=0x94522c, blond=0xf7cc62, sand=0xd9a862, red=0xc9562a, ginger=0xf08a38, grey=0xa9a4b8, white=0xffffff, lilac=0xdcd2f2, pink=0xff86b8, teal=0x3fc0bd)
SKINS = dict(pale=0xffdcc0, light=0xf9c9a2, tan=0xe6ab7c, olive=0xd0946a, brown=0xa5694a, dark=0x7d4a36)


def heads(only=None):
    S, out = SKINS, []
    J = [  # name, skin, the colours his hair can have, style, gear, more
        ('tim', S['light'], 'brown sand black ginger', 'tuft', [], dict(kid=True, freckles=True)),
        ('mia', S['pale'], 'ginger blond brown dark', 'pony', [], dict(kid=True, freckles=True, lash=True)),
        ('sam', S['dark'], 'black dark', 'afro', [], dict(blush=0xc05a50)),
        ('lena', S['light'], 'blond brown red dark', 'long', ['headband'], dict(lash=True, ears=False)),
        ('opa', S['light'], 'white grey', 'bald', ['glasses', 'moustache'], dict(old=True)),
        ('oma', S['pale'], 'white lilac grey', 'bun', ['glasses'], dict(old=True, lash=True)),
        ('ben', S['tan'], 'brown black sand red', 'under', ['cap', 'beard'], dict()),
        ('zoe', S['brown'], 'black dark', 'puffs', [], dict(kid=True, lash=True, blush=0xd86a5c)),
        ('yuki', S['light'], 'black dark pink teal', 'bob', [], dict(lash=True, ears=False)),
        ('max', S['light'], 'red blond brown black', 'quiff', ['shades'], dict()),
        ('ana', S['olive'], 'dark black chestnut', 'underlong', ['sunhat'], dict(lash=True, ears=False)),
        ('nour', S['tan'], '', None, ['scarfhead'], dict(lash=True, ears=False, brow=0x4a2c22)),
        ('leo', S['brown'], 'black', 'under', ['capback'], dict(kid=True, blush=0xd86a5c)),
        ('raj', S['olive'], 'black grey dark', 'short', ['moustache'], dict()),
        ('ida', S['light'], 'blond chestnut ginger black', 'tail', ['visor'], dict(lash=True)),
        ('kim', S['tan'], 'dark chestnut black red', 'curls', [], dict(lash=True, ears=False)),
    ]
    for i, (n, sk, ha, st, gs, kw) in enumerate(J):
        if only and n not in only:
            continue
        h = Head(n, sk, None, seed=i + 3, **kw)
        h.hairs = [HAIRS[q] for q in ha.split()]
        if st:
            hair(h, st)
        for g in gs:
            gear(h, g)
        out.append(h)
    return out


# ================================================================= torsos
def under_chin(P, N):
    """the shadow of the head on the shoulders"""
    d = np.maximum(np.hypot(P[:, 0], P[:, 1] * 1.05), 1e-3)
    return 1 - .40 * smooth(.92, 1.10, P[:, 2]) * smooth(.24, .08, d)


def body(w=1.0, hem=.575, belly=.0):
    return [tube([(-.104 * w, 0, 1.004), (.104 * w, 0, 1.004)], .095, 48), ell((0, .0, .93), (.180 * w, .129, .17)), lathe([(0, hem), (.170, hem), (.190, hem + .010), (.199, hem + .034), (.201, hem + .07), (.196 + belly, .74), (.183 + belly * .8, .84), (.166, .93), (.12, 1.0), (0, 1.02)], 80, (w, .80))]      # (soft as a pear: narrow shoulders, a wide hem)


def collar(z=1.085, R=.083, r=.016):
    return ring((0, .012, z), (R, R * .95), r, rot(6), n=36, m=10)


def dot3(P, pts, r):
    d = np.min([np.linalg.norm(P - np.array(q), axis=1) for q in pts], axis=0)
    return d < r


def torsos(only=None):
    out = {}

    def T(name, sleeve, legs, make):
        if only is None or name in only:
            out[name] = dict(parts=make(), sleeve=sleeve, legs=legs)
    CH = under_chin
    F = lambda P: P[:, 1] < 0

    def tee():                                                         # a T-shirt with one wide band across the chest
        band = lambda P: smooth(.858, .864, P[:, 2]) * smooth(.952, .946, P[:, 2])
        return [melt('tee', body(), WHITE, lambda P, N: 1 - band(P), voxel=.0065, shade=CH), plain('tee_c', [collar()], CREAM, 0, CH)]

    def sailor():                                                      # fine stripes all over
        return [melt('sailor', body(), WHITE, lambda P, N: smooth(-.25, .25, np.sin((P[:, 2] - .6) * TAU / .078)), voxel=.0065, shade=CH), plain('sailor_c', [collar()], WHITE, 1, CH)]

    def polo():
        fl = [melt('polo_f', [tube([(s * .014, -.095, 1.05), (s * .062, -.082, 1.066), (s * .092, -.02, 1.098), (s * .07, .065, 1.115)], [.013, .024, .024, .02], 12) for s in (1, -1)], CREAM, 0, .006, 3, CH)]
        return [melt('polo', body(), WHITE, 1, shade=lambda P, N: CH(P, N) * (1 - .3 * (np.abs(np.abs(P[:, 0]) - .021) < .004) * F(P) * (P[:, 2] > .93))), plain('polo_b', [ell((0, y, z), (.0085, .006, .0085), n=10, m=6) for z, y in ((1.02, -.108), (.975, -.127))], CREAM)] + fl

    def hoodie():
        pk = lambda P: np.exp(-((np.maximum(np.abs(P[:, 0]) / (.125 - .35 * np.clip(P[:, 2] - .70, 0, .1)), np.abs(P[:, 2] - .715) / .062) - 1) / .05) ** 2) * F(P)
        G = body(1.03, .585) + [ell((0, .10, 1.055), (.155, .085, .10)), tube([(-.095, -.055, 1.055), (-.125, .02, 1.095), (-.07, .10, 1.125), (.07, .10, 1.125), (.125, .02, 1.095), (.095, -.055, 1.055), (0, -.10, 1.03), (-.095, -.055, 1.055)], .034, 14)]
        cuff = ring((0, 0, .590), (.192, .155), .018, n=40, m=10, flat=1.5)
        st = [tube([(s * .035, -.128, 1.045), (s * .042, -.142, .99), (s * .036, -.146, .925)], .0065, 8) for s in (1, -1)] + [ell((s * .036, -.147, .918), (.009, .009, .014), n=10, m=6) for s in (1, -1)]
        return [melt('hoodie', G, WHITE, 1, shade=lambda P, N: CH(P, N) * (1 - .32 * pk(P))), plain('hoodie_h', [cuff], WHITE, 1, shade=lambda P, N: .84 + .12 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 60)), plain('hoodie_s', st, CREAM)]

    def dress():                                                       # a dress with a wide skirt and white dots
        n, V, Fc, prof = 64, [], [], [(.128, .80), (.142, .75), (.178, .68), (.222, .60), (.252, .54), (.256, .528), (.244, .53), (.17, .66)]
        for r, z in prof:
            for i in range(n):
                a = TAU * i / n
                k = 1 + .055 * smooth(.78, .55, np.array([z]))[0] * math.cos(a * 9)
                V.append((r * k * math.cos(a), r * k * math.sin(a) * .86, z))
        for j in range(len(prof) - 1):
            for i in range(n):
                q = (i + 1) % n
                Fc.append((j * n + i, (j + 1) * n + i, (j + 1) * n + q, j * n + q))
        pts = [(.128 * math.cos(a + (j % 2) * .26) * 1.0, .128 * math.sin(a + (j % 2) * .26), z) for j, z in enumerate((.86, .92, .98)) for a in np.arange(0, TAU, .52)]
        up = [tube([(-.105, 0, 1.005), (.105, 0, 1.005)], .09, 20), ell((0, 0, .93), (.18, .12, .14)), ell((0, 0, .82), (.142, .112, .09))]
        dots = lambda P: ((np.abs(((np.arctan2(P[:, 1], P[:, 0]) * 7 / TAU * 2 + np.floor((P[:, 2] - .5) / .062) * .5) % 1) - .5) * .09) ** 2 + (((P[:, 2] - .5) % .062) - .031) ** 2 < .0125 ** 2)
        return [melt('dress_t', up, WHITE, lambda P, N: 1 - dots(P).astype(float), voxel=.0055, smooth=5, shade=CH), paint(mesh('dress_s', dress_grid(prof)), WHITE, lambda P, N: 1 - dots(P).astype(float), shade=lambda P, N: 1 - .20 * smooth(.78, .72, P[:, 2]) * (P[:, 2] > .7)),
                plain('dress_b', [ring((0, 0, .795), (.133, .108), .017, n=40, m=10, flat=1.5), ring((0, .012, 1.082), (.085, .08), .014, rot(6), n=36, m=8)], CREAM, 0, CH)]

    def dress_grid(prof):                                              # (the skirt fine enough for its dots)
        n, Q = 220, []
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            m = max(1, int(abs(z1 - z0) / .006))
            Q += [(r0 + (r1 - r0) * i / m, z0 + (z1 - z0) * i / m) for i in range(m)]
        Q.append(prof[-1])
        V = [(r * (1 + .055 * smooth(.78, .55, np.array([z]))[0] * math.cos(TAU * i / n * 9)) * math.cos(TAU * i / n), r * (1 + .055 * smooth(.78, .55, np.array([z]))[0] * math.cos(TAU * i / n * 9)) * math.sin(TAU * i / n) * .86, z) for r, z in Q for i in range(n)]
        return np.array(V), [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(len(Q) - 1) for i in range(n)]

    def dungarees():
        bib = lambda P: np.clip(smooth(.782, .776, P[:, 2]) + smooth(.110, .104, np.abs(P[:, 0])) * smooth(.966, .960, P[:, 2]) * F(P) + smooth(.026, .020, np.abs(np.abs(P[:, 0]) - .086)) * (P[:, 2] > .9), 0, 1)
        seam = lambda P: ((np.abs(np.abs(P[:, 0]) - .098) < .0035) | (np.abs(P[:, 2] - .955) < .0035)) & (np.abs(P[:, 0]) < .102) & (P[:, 2] > .78) & (P[:, 2] < .96) & F(P)
        den = lambda P, N: mix(mix(np.tile(rgb(WHITE), (len(P), 1)), rgb(0x3f62b4), bib(P)), rgb(0xf0b860), .8 * seam(P).astype(float))
        return [melt('dung', body(1.02, .575, .008), den, lambda P, N: 1 - bib(P), voxel=.006, shade=CH), plain('dung_b', [ell((s * .086, -.128, .945), (.016, .009, .016), n=14, m=8) for s in (1, -1)], 0xffcf5a), plain('dung_p', [ell((0, -.139, .875), (.052, .008, .036), n=20, m=8)], 0x36559f), plain('dung_c', [collar()], WHITE, 1, CH)]

    def shirt():                                                       # an open shirt with leaves over a white top
        op = lambda P: smooth(.062, .056, np.abs(P[:, 0]) - .10 * np.clip(P[:, 2] - .98, 0, 1)) * F(P)
        spot = lambda P: ((np.sin(P[:, 0] * 62 + 2 * np.sin(P[:, 2] * 25)) * np.sin(P[:, 2] * 55 + P[:, 1] * 40 + 1.5 * np.sin(P[:, 0] * 30))) > .62).astype(float) * (1 - op(P))
        ed = [tube([(s * .07, -.10, 1.075), (s * .062, -.128, 1.0), (s * .06, -.146, .86), (s * .064, -.146, .72), (s * .07, -.138, .59)], .011, 10) for s in (1, -1)]
        fl = [tube([(s * .072, -.10, 1.04), (s * .105, -.055, 1.085), (s * .08, .055, 1.115)], [.014, .027, .02], 12) for s in (1, -1)]
        return [melt('shirt', body(1.03), WHITE, lambda P, N: (1 - op(P)) * (1 - spot(P)), voxel=.006, shade=CH), melt('shirt_e', ed + fl, WHITE, 1, .006, 2, CH)]

    def cardigan():                                                    # a knitted cardigan, shirt and bow tie
        v = lambda P: smooth(.012, .004, np.abs(P[:, 0]) - .62 * np.clip(P[:, 2] - .90, 0, 1)) * F(P) * (P[:, 2] > .9)
        rib = lambda P, N: CH(P, N) * (1 - .10 * (.5 + .5 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 44)) * (1 - v(P)))
        ed = [tube([(s * .085, -.075, 1.075), (s * .05, -.125, .985), (s * .008, -.142, .90), (s * .008, -.152, .80), (s * .008, -.142, .60)], .0125, 10) for s in (1, -1)]
        bow = [ell((s * .034, -.118, 1.045), (.032, .016, .022), rot(0, s * 12)) for s in (1, -1)] + [ell((0, -.124, 1.045), .013)]
        return [melt('card', body(1.04, .575, .012), WHITE, lambda P, N: 1 - v(P), voxel=.0065, shade=rib), melt('card_e', ed, WHITE, 1, .006, 2, lambda P, N: .84 * CH(P, N)), plain('card_b', [ell((.012, -.165, z), (.012, .007, .012), n=12, m=6) for z in (.87, .78, .69)], CREAM), melt('card_bow', bow, 0xe8484f, 0, .005, 2), plain('card_c', [collar(1.087, .08, .015)], WHITE, 0, CH)]

    T('tee', 'short', 'long', tee), T('sailor', 'long', 'long', sailor), T('polo', 'short', 'shorts', polo), T('hoodie', 'long', 'long', hoodie)
    T('dress', 'short', 'bare', dress), T('dungarees', 'short', 'denim', dungarees), T('shirt', 'short', 'shorts', shirt), T('cardigan', 'long', 'long', cardigan)
    return out


# ================================================================= limbs: they hang down from 0 (x = outward for the left arm, -y = forward)
def hand(z=-L_FA, fist=False):
    if fist:
        return [ell((0, 0, z + .004), (.049, .042, .046))] + [ell((x, -.03, z - .006 + dz), (.0145, .022, .026), n=12, m=8) for x, dz in ((-.032, .004), (-.011, 0), (.011, 0), (.032, .004))] + [tube([(.04, -.012, z + .018), (.026, -.046, z + .008)], .0155, 10)]
    f = [tube([(x * .85, 0, z - .022), (x * 1.15, -.004, z - .058 - d)], .0148, 10) for x, d in ((-.034, .0), (-.0115, .013), (.0115, .015), (.034, .003))]
    return [ell((0, 0, z + .005), (.046, .027, .045))] + f + [tube([(.030, -.006, z + .018), (.060, -.012, z - .004), (.070, -.014, z - .028)], [.016, .0165, .014], 10)]


def limbs():
    """name -> list of meshes. mask 1 = cloth (its own colour), 0 = skin (or white: see toycrowd2)"""
    O = {}
    top = lambda P, N: 1 - .18 * smooth(-.05, .03, P[:, 2]) * (P[:, 0] < 0)
    O['ua_short'] = [melt('ua_s', [tube([(0, 0, 0), (0, 0, -L_UA)], [.052, .047], 18)], WHITE, 0, shade=lambda P, N: 1 - .35 * smooth(-.215, -.15, P[:, 2])), melt('ua_c', [tube([(0, 0, -.004), (0, 0, -.12)], [.071, .078], 22), lathe([(0, -.158), (.068, -.158), (.078, -.148), (.079, -.12), (0, -.10)], 26)], WHITE, 1, smooth=4, shade=top)]
    O['ua_long'] = [melt('ua_l', [tube([(0, 0, -.002), (0, 0, -.10), (0, 0, -L_UA)], [.071, .069, .062], 22)], WHITE, 1, smooth=4, shade=top)]
    for k, fi in (('', False), ('_fist', True)):
        O['fa_bare' + k] = [melt('fa_b', [tube([(0, 0, 0), (0, 0, -.09), (0, 0, -.225)], [.047, .046, .034], 18)] + hand(fist=fi), WHITE, 0, .0055, 4)]
        O['fa_long' + k] = [melt('fa_h', hand(fist=fi) + [tube([(0, 0, -.19), (0, 0, -.24)], .032, 14)], WHITE, 0, .0055, 4, shade=lambda P, N: 1 - .35 * smooth(-.24, -.215, P[:, 2])), melt('fa_l', [tube([(0, 0, 0), (0, 0, -.12), (0, 0, -.18)], [.061, .058, .052], 20), ring((0, 0, -.196), .043, .0165, n=26, m=10, flat=1.4)], WHITE, 1, .007, 3)]
    sole = lambda P: P[:, 2] < -.362
    shoe = [ell((0, -.02, -.33), (.056, .078, .046)), ell((0, -.085, -.343), (.058, .062, .036)), lathe([(0, -.38), (.046, -.38), (.053, -.374), (.054, -.358), (0, -.35)], 26, (1.1, 1.0))]
    shoe = [ell((0, .005, -.322), (.054, .062, .056)), ell((0, -.075, -.340), (.060, .075, .040))]
    sol = [move(lathe([(0, -.38), (.95, -.38), (1.0, -.373), (1.0, -.358), (0, -.352)], 30, (.063, .118)), (0, -.035, 0))]
    lace = [tube([(-.026, -.078 - .018 * i, -.300 - .008 * i), (0, -.082 - .018 * i, -.293 - .008 * i), (.026, -.078 - .018 * i, -.300 - .008 * i)], .0055, 8) for i in range(3)]
    O['th_long'] = [melt('th_l', [tube([(0, 0, 0), (0, 0, -L_TH)], [.088, .072], 22)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .4 * smooth(-.09, .02, P[:, 2]))]
    O['th_shorts'] = [melt('th_b', [tube([(0, 0, 0), (0, 0, -L_TH)], [.06, .054], 18)], WHITE, 0, shade=lambda P, N: 1 - .4 * smooth(-.24, -.17, P[:, 2])), melt('th_s', [tube([(0, 0, 0), (0, 0, -.13)], [.090, .094], 24), lathe([(0, -.19), (.082, -.19), (.093, -.18), (.095, -.13), (0, -.11)], 28)], WHITE, 1, smooth=3, shade=lambda P, N: 1 - .4 * smooth(-.08, .02, P[:, 2]))]
    O['th_bare'] = [melt('th_n', [tube([(0, 0, 0), (0, 0, -L_TH)], [.062, .054], 18)], WHITE, 0, shade=lambda P, N: 1 - .45 * smooth(-.16, -.05, P[:, 2]))]
    O['sh_long'] = [melt('sh_l', [tube([(0, 0, 0), (0, 0, -.16)], [.071, .068], 22), lathe([(0, -.292), (.066, -.292), (.073, -.283), (.073, -.22), (.068, -.15), (0, -.14)], 28)], WHITE, 1, smooth=3), melt('sh_sh', shoe, 0xf7f2ff, 0, .006, 4, lambda P, N: 1 - .35 * smooth(-.325, -.29, P[:, 2])), plain('sh_so', sol, 0xff8a4a), plain('sh_la', lace, 0xb9a6ff)]
    O['sh_bare'] = [melt('sh_b', [tube([(0, 0, 0), (0, .006, -.12), (0, 0, -.30)], [.054, .056, .038], 18)], WHITE, 0), melt('sh_k', [tube([(0, 0, -.215), (0, 0, -.30)], [.046, .044], 18), ring((0, 0, -.208), .042, .010, n=24, m=8)], WHITE, 1, .006, 2), melt('sh_s2', shoe, WHITE, 1, .006, 4, lambda P, N: .92 - .3 * smooth(-.325, -.29, P[:, 2])), plain('sh_o2', sol, WHITE, 1, lambda P, N: np.full(len(P), .62))]
    return O


# ================================================================= things for the hands. They stand on 0 (the hand) and point up
def things():
    O = {}
    rib = lambda P, N: 1 - .16 * (.5 + .5 * np.sin(P[:, 0] * 190))
    O['foam'] = [melt('foam', [ell((0, 0, .06), (.105, .045, .10)), tube([(-.05, 0, .10), (-.052, 0, .33)], [.042, .038], 18), tube([(.03, 0, .13), (.034, -.004, .165)], .04, 16), tube([(.085, 0, .10), (.092, -.004, .135)], .034, 16), tube([(.07, -.01, .02), (.135, -.01, .075)], .032, 14), lathe([(0, -.075), (.066, -.075), (.075, -.065), (.078, 0), (0, .02)], 26, (1, .6))], WHITE, 1, .007, 4, lambda P, N: 1 - .30 * np.exp(-((P[:, 0] + .008) / .006) ** 2) * (P[:, 2] > .09) * (P[:, 2] < .2) - .30 * np.exp(-((P[:, 0] - .06) / .006) ** 2) * (P[:, 2] > .09)),
                 plain('foam_c', [ring((0, 0, -.052), (.073, .044), .009, n=30, m=8)], CREAM)]
    n, m, V, F = 40, 24, [], []
    for i in range(n + 1):
        for k in range(m + 1):
            x = .012 + .43 * i / n
            V.append((x, .030 * math.sin(i / n * 7.2) * (i / n) ** .6, .42 + .28 * k / m + .018 * math.sin(i / n * 5) * i / n - .02 * i / n))
    F = [(i * (m + 1) + k, (i + 1) * (m + 1) + k, (i + 1) * (m + 1) + k + 1, i * (m + 1) + k + 1) for i in range(n) for k in range(m)]
    fl = mesh('flag', (np.array(V), F))
    O['flag'] = [plain('pole', [tube([(0, 0, -.10), (0, 0, .72)], .0105, 12), ell((0, 0, .735), .02)], 0xe9c48a), paint(fl, CREAM, lambda P, N: smooth(-.12, .12, np.sin((P[:, 0] + P[:, 2] * .9) * TAU / .15)), lambda P, N: .90 + .20 * N[:, 0])]
    pk = [ell((x, y, z), r, n=12, m=8) for x, y, z, r in [(math.cos(a) * q, math.sin(a) * q * .8, .135 + .045 * (1 - q / .07) + .012 * math.sin(a * 5), .026) for q, k in ((.068, 9), (.036, 6), (0, 1)) for a in np.arange(k) * TAU / k + q * 30]]
    O['popcorn'] = [plain('pop_b', [lathe([(0, -.09), (.058, -.09), (.063, -.084), (.084, .12), (.084, .13), (.07, .13), (0, .12)], 48, (1, .82))], lambda P, N: np.where((np.sin(np.arctan2(P[:, 0], P[:, 1]) * 8) > 0)[:, None], rgb(0xff5a4e), rgb(WHITE))), melt('pop_k', pk, lambda P, N: mix(np.tile(rgb(0xfff1c4), (len(P), 1)), rgb(0xffc64a), .6 * smooth(.16, .13, P[:, 2])), 0, .006, 1)]
    sc, w = [], .40
    X = np.linspace(-w, w, 60)
    V = [(x, .012 * math.sin(x * 9) + s * .013, z + .06 - .045 * (1 - (x / w) ** 2) - .02) for s in (-1, 1) for x in X for z in np.linspace(-.055, .055, 8)]
    nx, nz = 60, 8
    F = [(i * nz + k, (i + 1) * nz + k, (i + 1) * nz + k + 1, i * nz + k + 1) for i in range(nx - 1) for k in range(nz - 1)] + [(nx * nz + i * nz + k, nx * nz + i * nz + k + 1, nx * nz + (i + 1) * nz + k + 1, nx * nz + (i + 1) * nz + k) for i in range(nx - 1) for k in range(nz - 1)]
    F += [(i * nz + e, nx * nz + i * nz + e, nx * nz + (i + 1) * nz + e, (i + 1) * nz + e) for i in range(nx - 1) for e in (0, nz - 1)]
    fr = [tube([(s * w, 0, .035 + z), (s * (w + .05), 0, .03 + z * 1.15)], .009, 8) for s in (1, -1) for z in np.linspace(-.045, .045, 6)]
    O['scarf'] = [paint(mesh('scarf', (np.array(V), F)), CREAM, lambda P, N: np.where(np.abs(np.abs(P[:, 0]) % .2 - .1) < .05, 1.0, 0.0), rib), plain('fringe', fr, WHITE, 1)]
    O['binoculars'] = [plain('bino', [tube([(s * .042, .03, .0), (s * .042, -.06, .0)], [.030, .038], 20) for s in (1, -1)] + [tube([(-.03, -.01, .012), (.03, -.01, .012)], .016, 12)], 0x3b2f5c), plain('bino_g', [ell((s * .042, -.096, 0), (.030, .006, .030)) for s in (1, -1)], 0x8fd6ff)]
    return O
