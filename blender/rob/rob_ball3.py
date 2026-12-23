"""Rob's football moves, second version (Blender E, 23 Dec 2026). What is not here still comes from rob.glb.
ready    in goal: on the balls of his feet, a step to each side, claps his gloves            set     the hop when the other one kicks; it ends as every dive begins (.30 s)
wait     he waits for the whistle, from foot to foot                                          go      rocks back and falls into the first step (.24 s)
runup    three steps, the last one long; the root goes D * (t / .56) ** 1.5                   kick_R  deep standing leg, the hips turn first; contact at .24, the ball where it was"""
import numpy as np
from rob_pose import Clip
from rob_clips import OPEN, HALF, FIST, SOFT, flip, sym, READY, STAND, kick as old_kick
T_R, D_R, STILL, LAST = .56, 1.09, .11, .38
q01 = lambda x: min(1., max(0., float(x))); smo = lambda x: (lambda u: u * u * (3 - 2 * u))(q01(x)); bell = lambda u: float(np.sin(np.pi * q01(u)))
mix = lambda a, b, w: tuple(p + (q - p) * w for p, q in zip(a, b))
def hand(a, b, w): return ("b", *(mix(p, q, w) for p, q in zip(a[1:], b[1:])))


# ---------------------------------------------------------------- in goal
BEAT, K_T = .45, 3.6
def feet(t):
    fl, fr = [0., 0.], [0., 0.]; x = at = 0.
    for t0, to in ((1.02, -.20), (2.40, .18), (3.12, 0.)):                                        # (the other way round than Foxino)
        d = to - at; first, second = (fl, fr) if d > 0 else (fr, fl)
        for f, a in ((first, t0), (second, t0 + .17)): u = q01((t - a) / .19); f[0] += d * smo(u); f[1] += .055 * bell(u) if 0 < u < 1 else 0.
        x += d * smo((t - t0 + .05) / .44); at = to
    return x, fl, fr


RH0 = ("b", (.62, 1.02, .33), (.34, .86, .30), (-.10, -.22, 1)); CLAP = lambda x: ("b", (x, 1.05, .45), (-.05, .85, .5), (-1, 0, .05))
def ready_at(t):
    x, L, R = feet(t); b = .5 - .5 * np.cos(2 * np.pi * t / BEAT); b2 = .5 - .5 * np.cos(2 * np.pi * (t / BEAT - .12)); s = np.sin(np.pi * t / BEAT); v = (feet(min(K_T, t + .03))[0] - feet(max(0., t - .03))[0]) / .06
    cw = smo((t - 1.42) / .26) * (1 - smo((t - 2.08) / .28)); d = .086 + .17 * (1 - max(bell((t - 1.62) / .22), bell((t - 1.92) / .22)) ** 1.4); up = .05 * b2
    h = hand(("b", (.62 + .03 * b2, .98 + 1.4 * up, .34), (.34, .86, .30), (-.10, -.22, 1)), CLAP(d), cw); e = mix((.1, -.7, .1), (0, 0, 0), cw)
    return dict(hips=(x + .012 * s, .545 + .045 * b, -.03), turn=(0, 15 - 3 * b, -1.5 * s), back=(0, 9 - 6 * b2, 1.5 * s + 8 * v), head=(0, 2 + 3 * b2, 2 * v), LF=("w", (.255 + L[0], L[1], .02), (20, 8 + 15 * b + 160 * L[1], 0)), RF=("w", (-.255 + R[0], R[1], .02), (-20, 8 + 15 * b + 160 * R[1], 0)),
                LH=h, RH=flip("LH", h), LE=e, RE=(-e[0], e[1], e[2]), LG=mix(OPEN, SOFT, cw), RG=mix(OPEN, SOFT, cw))


def ready():
    n = 72; return Clip("ready", K_T, [(K_T * i / n, ready_at(K_T * i / n)) for i in range(n)], True, start=READY)


def hop():
    H = lambda x, y, z: sym(H=("b", (x, y, z), (.34, .86, .30), (-.10, -.22, 1)))
    return Clip("set", .30, [(0, {**READY, **ready_at(0)}), (.085, dict(hips=(0, .515, -.04), turn=(0, 18, 0), back=(0, 12, 0), **sym(F=("w", (.255, 0, .02), (20, 2, 0))), **H(.60, .90, .36))), (.165, dict(hips=(0, .625, -.03), turn=(0, 11, 0), back=(0, 4, 0), **sym(F=("w", (.27, .045, .02), (21, 28, 0))), **H(.68, 1.10, .30))),
                             (.235, dict(hips=(0, .570, -.03), turn=(0, 14, 0), back=(0, 7, 0), **sym(F=("w", (.26, 0, .02), (20, 14, 0))), **H(.65, 1.05, .32))), (.30, READY)], start=READY)


# ---------------------------------------------------------------- the shooter
LOOSE = ("b", (.50, .84, .28), (.05, -.05, 1), (-.85, -.2, .1))
W0 = dict(STAND, hips=(0, .635, .005), turn=(-3, 5, 0), back=(0, 5, 0), head=(0, -2, 0), LF=("w", (.165, 0, .10), (12, 0, 0)), RF=("w", (-.165, 0, -.04), (-14, 0, 0)), LH=LOOSE, RH=flip("LH", LOOSE), LG=HALF, RG=HALF)
def wait_at(t, T=1.7):
    a = 2 * np.pi * t / T; s, c, c2 = np.sin(a), np.cos(a), np.cos(2 * a); L, R = max(0, -s - .15) ** 1.4, max(0, s - .15) ** 1.4; a2 = np.sin(a - .45)
    lh, rh = ("b", (.50 + .03 * c, .84 - .05 * a2, .27 - .11 * a2), (.05, -.05 - .2 * a2, 1), (-.85, -.2, .1)), ("b", (.50 - .03 * c, .84 + .05 * a2, .27 + .11 * a2), (.05, -.05 + .2 * a2, 1), (-.85, -.2, .1))
    return dict(hips=(.060 * s, .628 + .018 * c2, .005 + .014 * c), turn=(-3 + 5 * s, 5, -4 * s), back=(-10 * s, 5 - 2.5 * c2, 6 * s), head=(3 * s, -2 + 2 * c2, 2 * s), LF=("w", (.165, .080 * L, .10 + .02 * L), (12, 34 * L, 0)), RF=("w", (-.165, .080 * R, -.04 + .035 * R), (-14, 6 + 34 * R, 0)), LH=lh, RH=flip("LH", rh))


def wait(): n = 34; return Clip("wait", 1.7, [(1.7 * i / n, wait_at(1.7 * i / n)) for i in range(n)], True, start=W0)


def way(t): return D_R * (max(t, 0) / T_R) ** 1.5 if t <= T_R else D_R + LAST * min(1, (t - T_R) / STILL)
LEFT = [(0, .13, .045, 24), (.05, .18, .07, 14), (.11, .26, .05, -6), (.165, .29, 0, -12), (.20, .29, 0, 0), (.28, .29, 0, 14), (.345, .30, .012, 46), (.42, .44, .17, 80), (.50, .80, .23, 60), (.56, 1.13, .165, 22), (.61, 1.47, .085, -10), (.67, 1.61, 0, -8)]
RIGHT = [(0, -.04, 0, 26), (.06, -.04, 0, 38), (.10, -.03, .012, 50), (.17, .06, .13, 66), (.245, .32, .14, 34), (.31, .54, .055, -4), (.345, .58, 0, -12), (.38, .58, 0, 0), (.47, .58, 0, 16), (.56, .58, .004, 52)]
def foot(k, t, side):
    """monotone curve through the keys (second, place in the world, height, pitch), seen from the root that runs"""
    X = np.array([q[0] for q in k]); Y = np.array([q[1:] for q in k], float); h = np.diff(X)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y); t = min(max(t, X[0]), X[-1])
    for i in range(1, len(X) - 1): p = d[i - 1] * d[i]; m[i] = np.where(p > 0, 2 * p / np.where(p > 0, d[i - 1] + d[i], 1), 0)
    i = int(np.clip(np.searchsorted(X, t, 'right') - 1, 0, len(X) - 2)); u = (t - X[i]) / h[i, 0]; v = Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)
    return ("w", (.15 * side, float(v[1]), float(v[0] - way(t))), (6 * side, float(v[2]), 0))


FWD, BCK = ("b", (.34, 1.10, .42), (-.2, .75, .6), (-1, 0, .1)), ("b", (.54, .86, -.04), (.1, -.25, 1), (-1, 0, 0))
def pose0(): return dict(STAND, hips=(-.010, .605, .055), turn=(-12, 11, 0), back=(18, 9, 0), head=(0, 0, 0), LF=foot(LEFT, 0, 1), RF=foot(RIGHT, 0, -1), LH=hand(LOOSE, FWD, .7), RH=flip("LH", hand(LOOSE, BCK, .9)), LG=HALF, RG=HALF, LK=(.1, 0, 1), RK=(-.12, 0, 1))
def go():
    return Clip("go", .24, [(0, W0), (.10, dict(hips=(-.050, .600, -.060), turn=(-8, 0, 3), back=(-2, -2, -3), head=(0, -3, 0), LF=("w", (.155, .012, .11), (8, 32, 0)), RF=("w", (-.155, 0, -.04), (-10, 0, 0)), **sym(H=("b", (.58, .82, .10), (.1, -.35, .9), (-.85, -.2, .1))))), (.2333, pose0()), (.24, pose0())], start=W0)


def KICK0(): return dict(hips=(.004, .640, -.125), turn=(-22, 9, -1), back=(26, 2, 0), head=(0, 12, 0), LF=foot(LEFT, T_R, 1), RF=foot(RIGHT, T_R, -1), LH=("b", (.70, 1.12, .20), (.7, .3, .5), (-.4, -.7, .5)), RH=("b", (-.50, .96, .30), (-.1, .3, .9), (.8, -.3, .1)), LG=HALF, RG=HALF)
def runup():
    k = [(0, pose0()), (.09, dict(hips=(-.012, .625, .075), turn=(-10, 13, 0), back=(22, 10, 0), LH=hand(LOOSE, FWD, .5), RH=flip("LH", hand(LOOSE, BCK, .6)))), (.175, dict(hips=(.010, .600, .050), turn=(-10, 11, -2), back=(28, 9, 2), head=(0, 3, 0), LH=BCK, RH=flip("LH", FWD))),
         (.27, dict(hips=(.012, .640, .045), turn=(8, 12, 1), back=(-10, 9, 0), LH=hand(BCK, FWD, .5), RH=flip("LH", hand(BCK, FWD, .5)))), (.35, dict(hips=(-.008, .598, .015), turn=(14, 9, 2), back=(-30, 8, -2), head=(0, 6, 0), LH=FWD, RH=flip("LH", BCK))),
         (.45, dict(hips=(-.006, .622, -.020), turn=(-4, 9, 1), back=(-2, 5, 0), head=(0, 10, 0), LH=("b", (.56, 1.12, .34), (.4, .5, .6), (-.7, -.4, .4)), RH=("b", (-.56, .92, .10), (-.1, -.1, 1), (.8, -.2, .1)))), (T_R, KICK0())]
    k += [(float(t), dict(LF=foot(LEFT, t, 1), RF=foot(RIGHT, t, -1))) for t in np.linspace(0, T_R, 35)[1:-1]]
    return Clip("runup", T_R, sorted(k, key=lambda x: x[0]), start=pose0(), marks=dict(dist=D_R, still=STILL, last=LAST))


def kick():
    old = old_kick(); k = [(0, KICK0()),
        (.05, dict(hips=(.015, .618, -.205), turn=(-36, 7, -4), back=(40, -3, 3), RF=("w", (-.16, .22, -.68), (-10, 78, 0), "a"), LH=("b", (.82, 1.18, .02), (.85, .3, .2), (-.2, -.7, .6)), RH=("b", (-.50, 1.02, .38), (-.1, .5, .8), (.8, -.3, .1)))),
        (.11, dict(hips=(.032, .562, -.165), turn=(-46, 5, -9), back=(48, -8, 6), head=(0, 14, 0), LF=("w", (.17, 0, .14), (6, -8, 0)), RF=("w", (-.19, .44, -.60), (-16, 92, 0), "a"), LH=("b", (.82, 1.24, -.14), (.85, .4, .0), (-.1, -.7, .7)), RH=("b", (-.46, 1.06, .42), (-.1, .6, .75), (.8, -.3, .1)))),
        (.14, dict(LF=("w", (.17, 0, .14), (6, 0, 0)))), (.155, dict(hips=(.046, .543, -.100), turn=(-31, 0, -12), back=(40, -5, 7), RF=("w", (-.19, .43, -.50), (-16, 96, 0), "a"))),
        (.20, dict(hips=(.050, .556, -.045), turn=(-6, -7, -13), back=(16, 5, 8), RF=("w", (-.145, .215, -.17), (-12, 62, 0), "a"), LH=("b", (.80, 1.20, .10), (.8, .4, .4), (-.3, -.6, .6)), RH=("b", (-.62, .98, .16), (-.5, .0, .8), (.5, -.5, .4)))),
        (.24, dict(hips=(.042, .585, .0), turn=(12, -12, -12), back=(-8, 11, 8), head=(0, 18, 0), RF=("w", (-.11, .185, .09), (-10, 44, 0), "a"), LH=("b", (.60, 1.14, .34), (.4, .5, .7), (-.6, -.3, .6)), RH=("b", (-.70, .98, -.06), (-.8, -.1, .3), (.3, -.4, .8))))]
    late = {}
    for c, K in old.ch.items():
        for t, v in K:
            if t > .28: late.setdefault(t, {})[c] = v
    return Clip("kick_R", 1.1, k + sorted(late.items()), start={**STAND, "LK": (.1, 0, 1), "RK": (-.12, 0, 1)}, marks=dict(t=.24, ball=[-.09, .20, .42]))


def clips(): return [ready(), hop(), wait(), go(), runup(), kick()]
