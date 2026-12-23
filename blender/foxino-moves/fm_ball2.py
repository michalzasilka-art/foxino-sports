"""Foxino's football moves, round 2 (23 Dec 2026, Michal: "take every fox sport game and fix characters animations"): everything of fm_ball.py, no joint faster than 20 degrees in a picture, and in place of or beside it:
p_wait          he waits for the whistle: from foot to foot, arms loose
p_set           the word is chosen: he rocks back onto the right foot and falls forward into the first step (.24 s)
p_runup         three steps, short, longer, and the long one flows into the kick (.56 s, 1.30 m; the root goes D * (t / .56) ** 1.5)
p_kick chip curl   deep standing leg, hips turn first and the shoulders against them, the left arm swings through
k_ready         waits in goal: on the balls of his feet, a step to each side, claps his gloves
k_set           the hop when the other one kicks: comes down low and wide, ready to go (.30 s, ends as every dive begins)
c_slide c_point new; m_low the ball from foot to foot, low, for the menu; cup the cup high beside his head
The game puts them together in penalty/pk2act.js."""
import fm_ball as F0
from fm_ball import *
CLIPS = dict(F0.CLIPS); info = F0.info; CALM = True
[CLIPS.pop(n) for n in ('p_ready', 'p_run', 'm_juggle', 'whiff', 'wave')]
q01 = lambda x: float(np.clip(x, 0, 1)); smo = lambda x: (lambda u: u * u * (3 - 2 * u))(q01(x)); bell = lambda u: float(np.sin(np.pi * q01(u)))
mixv = lambda a, b, w: tuple(np.array(a, float) * (1 - w) + np.array(b, float) * w)

# ---------------------------------------------------------------- the shooter waits
W0 = P_(STAND, hips=(0, .590, .005), footL=(AIR, .125, 0, .105, 6, 0), footR=(AIR, -.125, 0, -.030, -10, 0), pelvis=(-3, 4, 0), chest=(-3, 9, 0), head=(0, -6, 0), hand=(.55, -.58, .42), elbow=(.85, -.3, -.6), curl=.55)
def p_wait(t, T=1.7):
    a = TAU * t / T; s, c, c2 = np.sin(a), np.cos(a), np.cos(2 * a); L, R = max(0, -s - .15) ** 1.4, max(0, s - .15) ** 1.4                  # (s > 0: he stands on the left foot)
    return P_(W0, hips=(.056 * s, .584 + .016 * c2, .005 + .014 * c), pelvis=(-3 + 5 * s, 4, 5 * s), chest=(-3 - 7 * s, 9 - 2.5 * c2, -4.5 * s), head=(3 * s, -6 + 2 * c2, 1.5 * s), footL=(AIR, .125, 0.085 * L, .105 + .02 * L, 6, 34 * L), footR=(AIR, -.125, 0.085 * R, -.030 + .035 * R, -10, 8 + 34 * R),
              handL=(.55 + .05 * c, -.56 - .07 * np.sin(a - .5), .40 - .15 * np.sin(a - .4)), handR=(.55 - .05 * c, -.56 + .07 * np.sin(a - .5), .40 + .15 * np.sin(a - .4)), wristL=(10 * np.cos(a - .9), 0), wristR=(-10 * np.cos(a - .9), 0), shrug=(5 - 5 * s, 5 + 5 * s))


# ---------------------------------------------------------------- set, run-up, kick. The ground under him in the run-up: where a foot stands in the world, seen from the root that runs
T_R, D_R, STILL, LAST = .56, 1.30, .12, .38
def way(t): return D_R * (max(t, 0) / T_R) ** 1.5 if t <= T_R else D_R + LAST * min(1, (t - T_R) / STILL)
RU0 = P_(STAND, hips=(-.010, .560, .050), pelvis=(-14, 10, 0), chest=(8, 18, 0), head=(0, -4, 0), footL=(AIR, .120, .045, .13, 4, 24), footR=(AIR, -.120, 0, -.030, -10, 26), handL=(.50, -.30, .62), handR=(.60, -.62, -.30), elbow=(.8, -.35, -.7), curl=.75, knee=(.12, 0, 1))
def p_set():
    return clip(.24, [(0, W0), (.10, P_(W0, hips=(-.045, .556, -.055), pelvis=(-8, 0, -4), chest=(-10, -1, -3), head=(0, -8, 0), footL=(AIR, .123, .012, .105, 5, 32), footR=(AIR, -.123, 0, -.030, -10, 0), hand=(.62, -.62, .10), shrug=(9, 9))), (.24, RU0)])


def foot_way(k, side):
    """k = [(second, world z, height, pitch, x)]: the foot seen from the root; between two keys with the same place it stands there"""
    return [(t, (AIR, x * side, y, z - way(t), 3 * side, p)) for t, z, y, p, x in k]
LW, RW = .36, .76                                                                                # where the left and the right foot come down before the kick
def track(k, side, ts):
    X = [q[0] for q in k]; out = []
    for t in ts: v = curve([(q[0], q[1:]) for q in k], t); out.append((t, (AIR, v[3] * side, v[1], v[0] - way(t), 3 * side, v[2])))
    return out
FOOT_L = [(0, .13, .045, 24, .120), (.05, .20, .075, 14, .118), (.11, .31, .055, -6, .116), (.165, LW, 0, -14, .115), (.20, LW, 0, 0, .115), (.28, LW, 0, 14, .115), (.345, LW + .01, .012, 52, .115), (.42, LW + .16, .17, 92, .12), (.50, LW + .58, .23, 70, .125), (.56, LW + .93, .165, 26, .135), (.62, 1.60, .085, -14, .15), (.68, 1.68, 0, -10, .155)]
FOOT_R = [(0, -.03, 0, 26, .120), (.06, -.03, 0, 40, .118), (.10, -.02, .012, 56, .116), (.17, .10, .13, 78, .116), (.245, .42, .14, 40, .114), (.31, .70, .055, -4, .112), (.345, RW, 0, -14, .110), (.38, RW, 0, 0, .110), (.47, RW, 0, 18, .108), (.56, RW, .004, 58, .105)]
def p_runup():
    ts = np.linspace(0, T_R, 34); RUN_ = P_(STAND, elbow=(.78, -.32, -.72), curl=.8, knee=(.10, 0, 1))
    k = [(0, RU0), (.09, P_(RUN_, hips=(-.012, .580, .075), pelvis=(-10, 12, 0), chest=(14, 24, 0), head=(0, -2, 0), handL=(.50, -.35, .48), handR=(.58, -.55, .02))),
         (.175, P_(RUN_, hips=(.010, .556, .050), pelvis=(-12, 10, -3), chest=(20, 20, -2), head=(0, 0, 0), handL=(.60, -.52, -.40), handR=(.45, -.18, .72))),
         (.27, P_(RUN_, hips=(.012, .590, .045), pelvis=(8, 12, 1), chest=(-6, 20, 0), head=(0, 4, 0), handL=(.56, -.50, .10), handR=(.56, -.45, .25))),
         (.35, P_(RUN_, hips=(-.008, .552, .015), pelvis=(14, 9, 3), chest=(-22, 16, 2), head=(0, 8, 0), handL=(.48, -.10, .74), handR=(.64, -.50, -.48))),
         (.45, P_(RUN_, hips=(-.006, .574, -.020), pelvis=(-4, 9, 1), chest=(-8, 13, 1), head=(0, 14, 0), handL=(.66, -.05, .40), handR=(.66, -.40, -.10))), (T_R, KICK0)]
    return clip(T_R, k, tracks=dict(footL=track(FOOT_L, 1, ts), footR=track(FOOT_R, -1, ts)), dist=D_R)


def rel(side, k, t): v = curve([(q[0], q[1:]) for q in k], t); return (AIR, v[3] * side, v[1], v[0] - way(t), 3 * side, v[2])
KB = P_(STAND, elbow=(.8, -.1, -.7), curl=.5, knee=(.22, 0, 1))
KICK0 = P_(KB, hips=(.004, .612, -.110), pelvis=(-26, 8, 0), chest=(4, 8, 0), head=(0, 18, -2), footL=rel(1, FOOT_L, T_R), footR=rel(-1, FOOT_R, T_R), handL=(.82, .10, .14), handR=(.64, -.36, .42))
def shot(kind='kick'):
    """the long last step (in the air at 0), the heel comes down beside the ball at .12, the standing knee gives, the hips turn first, the leg whips after them, contact at .26. Root stands still from .12 on"""
    c = dict(kick=0, chip=1, curl=2)[kind]; pick = lambda *v: v[c]
    base = KB
    k = [(0, KICK0),
         (.06, P_(base, hips=(.018, .590, -.190), pelvis=(-40, 6, -5), chest=(10, 2, -6), head=(1, 22, -4), footR=(AIR, -.12, .24, -.66, -6, 92), handL=(.88, .30, -.18), handR=(.60, -.30, .60))),
         (.12, P_(base, hips=(.036, .550, -.205), pelvis=(-50, 6, -11), chest=pick((14, -6, -13), (4, -8, -9), (10, -4, -18)), head=(2, 25, -6), footL=(1, .155, 0, 0, 4, -10), footR=(AIR, -.16, .44, -.62, -16, 108), handL=(.88, .46, -.50), handR=(.56, -.26, .70), kneeL=(.30, 0, 1))),
         (.17, P_(base, hips=(.050, .528, -.140), pelvis=(-32, 2, -14), chest=pick((14, -4, -18), (4, -10, -12), (6, 2, -24)), head=(3, 31, -7), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.18, .46, -.52, -16, 112), handL=(.90, .46, -.52), handR=(.62, -.30, .60), kneeL=(.34, 0, 1))),
         (.22, P_(base, hips=(.056, .536, -.070), pelvis=(-4, -4, -16), chest=pick((10, 8, -19), (2, -6, -12), (4, 10, -25)), head=(2, 34, -8), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.13, pick(.17, .11, .14), -.19, pick(-8, -6, -40), pick(72, 56, 50)), handL=(.95, .34, -.14), handR=(.76, -.34, .24), kneeL=(.34, 0, 1))),
         (.26, P_(base, hips=(.058, .560, -.020), pelvis=pick((20, -7, -15), (12, -13, -11), (30, -5, -20)), chest=pick((0, 16, -17), (-3, -6, -11), (-2, 14, -24)), head=(1, 34, -8), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.075, pick(.075, .045, .06), pick(.165, .165, .15), pick(-4, -3, -52), pick(36, 14, 14)), handL=(.86, .10, .44), handR=(.88, -.14, -.24), kneeL=(.30, 0, 1)))]
    old = F0.shot(kind)['pose']; ts, turn = pick(((.32, .42, .50, .60, .74, .92, 1.1), {.32: (-14, 13, -14), .42: (-12, -4, -11), .50: (-6, 3, -8), .60: (2, 14, -4)}), ((.32, .42, .58, .76, .94, 1.1), {.32: (-2, -10, -9)}), ((.32, .42, .54, .72, .92, 1.1), {.32: (2, 11, -19), .42: (14, 8, -13)}))
    after = [(t, P_(old(t), chest=turn[t]) if t in turn else old(t)) for t in ts]                # (the leg flies on, the shoulders turn against it and come home after it)
    return clip(1.1, k + after, hit=.26, still=STILL)


# ---------------------------------------------------------------- in goal
KW = P_(KSET, hips=(0, .505, -.01), chest=(0, 22, 0), pelvis=(0, 14, 0), head=(0, -8, 0), foot=(AIR, .215, 0, .03, 12, 8), hand=(.72, -.48, .55))
K_T = 3.6; BEAT = .45
def k_steps(t):
    """where his middle and his feet are: (x, left foot (x, height), right foot)"""
    A, B, C = (1.02, .19), (2.40, -.17), (3.12, 0.)                                              # (a side step begins at this second and brings him there)
    fl, fr = [0., 0.], [0., 0.]; x = 0.; at = 0.
    for t0, to in (A, B, C):
        d = to - at; first, second = (fl, fr) if d > 0 else (fr, fl)
        for f, a in ((first, t0), (second, t0 + .17)): u = q01((t - a) / .19); f[0] += d * smo(u); f[1] += .060 * bell(u) if 0 < u < 1 else 0.
        x += d * smo((t - t0 + .05) / .44); at = to
    return x, fl, fr
def k_ready(t, T=K_T):
    t = t % T; x, L, R = k_steps(t); u = t / BEAT; b = .5 - .5 * np.cos(TAU * u); b2 = .5 - .5 * np.cos(TAU * (u - .12)); s = np.sin(TAU * u / 2); v = (k_steps((t + .03) % T)[0] - k_steps((t - .03) % T)[0]) / .06
    cw = smo((t - 1.42) / .26) * (1 - smo((t - 2.08) / .28)); d = .062 + .11 * (1 - max(bell((t - 1.62) / .20), bell((t - 1.90) / .20)) ** 1.5)                        # two claps with the gloves
    p = P_(KW, hips=(x + .012 * s, .490 + .040 * b, -.01), pelvis=(0, 14 - 2 * b, -.0 * v), chest=(0, 22 - 4 * b2, 9 * v), head=(0, -8 + 2 * b2, 3 * v), footL=(AIR, .215 + L[0], L[1], .03, 12, 6 + 17 * b + 220 * L[1]), footR=(AIR, -.215 + R[0], R[1], .03, -12, 6 + 17 * b + 220 * R[1]),
           handL=(.72, -.50 + .13 * b2, .55), handR=(.72, -.50 + .13 * b2, .55), wrist=(-10 - 8 * b2, 0), shrug=(4 + 4 * b, 4 + 4 * b))
    return P_(p, atL=(cw, x + d, .77 + .02 * b, .40), atR=(cw, x - d, .77 + .02 * b, .40), palm=(1, .1 - 1.3 * cw, .15 * (1 - cw), 1 - .8 * cw), elbow=(.9, -.3 - .3 * cw, -.5 + .3 * cw))


def k_set():
    return clip(.30, [(0, k_ready(0)), (.085, P_(KW, hips=(0, .462, -.02), chest=(0, 27, 0), pelvis=(0, 18, 0), foot=(AIR, .215, 0, .03, 12, 2), hand=(.66, -.62, .46))), (.165, P_(KW, hips=(0, .572, -.01), chest=(0, 17, 0), foot=(AIR, .235, .050, .03, 13, 34), hand=(.82, -.30, .46))),
                      (.235, P_(KSET, hips=(0, .492, -.02), foot=(AIR, .258, 0, .03, 14, 10), chest=(0, 23, 0), hand=(.84, -.36, .46))), (.30, KSET)])


# ---------------------------------------------------------------- joy
def c_slide():
    """two running steps, sinks onto his knees, slides with his arms wide, his head goes back, and when the grass stops him his body still goes on a little"""
    k = [(t, p_run((t + .26) % .52)) for t in (0, .065, .13, .195, .26)]; up = P_(hips=(0, .30, -.05), foot=(0, 0, 0, 0, 0, 0), leg=(.24, -.44, -.52), toe=66, knee=(.42, -.5, 1), curl=.05, elbow=(.6, -.5, -.6), palm=(1, .2, .6, .8), low=(1, 0))
    k += [(.37, P_(up, hips=(0, .53, -.08), pelvis=(0, 2, 0), chest=(0, 12, 0), head=(0, -2, 0), legL=(.13, -.82, .10), legR=(.13, -.74, -.32), toe=30, hand=(.72, -.25, .50), low=(0, 0))),
          (.49, P_(up, hips=(0, .405, -.11), pelvis=(0, -2, 0), chest=(0, 12, 0), head=(0, 4, 0), legL=(.19, -.60, -.26), legR=(.19, -.58, -.38), toe=52, hand=(.80, -.02, .52), low=(0, 0))),
          (.62, P_(up, hips=(0, .29, -.10), pelvis=(0, -4, 0), chest=(0, 14, 0), head=(0, 8, 0), hand=(.84, .02, .48))),
          (.78, P_(up, hips=(0, .275, -.12), pelvis=(0, -16, 0), chest=(0, -10, 0), head=(0, -6, 0), hand=(.88, .20, .20))),
          (.98, P_(up, hips=(0, .27, -.13), pelvis=(0, -26, 0), chest=(5, -34, 4), head=(6, -34, 5), handL=(.88, .54, -.12), handR=(.92, .36, -.20))),
          (1.22, P_(up, hips=(0, .272, -.12), pelvis=(0, -26, 0), chest=(-7, -36, -5), head=(-10, -36, -7), handL=(.92, .32, -.20), handR=(.86, .62, -.08))),
          (1.46, P_(up, hips=(0, .272, -.11), pelvis=(0, -22, 0), chest=(5, -28, 4), head=(6, -28, 5), handL=(.84, .66, -.02), handR=(.88, .44, -.10), curl=.3)),
          (1.66, P_(up, hips=(0, .285, -.07), pelvis=(0, -8, 0), chest=(0, -2, 0), head=(0, -10, 0), hand=(.88, -.08, .36), curl=1., elbow=(.8, -.5, -.3))),
          (1.86, P_(up, hips=(0, .28, -.09), pelvis=(0, -14, 0), chest=(0, -16, 0), head=(0, -24, 0), hand=(.80, .56, -.04), curl=1., elbow=(.8, -.4, -.3))),
          (2.05, P_(up, hips=(0, .28, -.09), pelvis=(0, -13, 0), chest=(0, -13, 0), head=(0, -20, 0), hand=(.84, .46, .02), curl=1., elbow=(.8, -.4, -.3)))]
    def kneel(p):                                                # both shins lie on the grass, whatever his pelvis does: hip to ankle in the world, turned into the pelvis' frame
        a = np.radians(-p['pelvis'][1]); y, z = -.50, -.43; v = (.22, y * np.cos(a) - z * np.sin(a), y * np.sin(a) + z * np.cos(a)); return P_(p, leg=v, toe=74, knee=(.34, -.6, 1))
    k = [(t, kneel(p) if t > .6 else p) for t, p in k]
    return clip(2.05, k, down=.56, stop=1.56, speed0=V_RUN, lies=1)


def c_point():
    """points to one stand, pulls the arm in, a step round, points to the other one, gathers himself and both arms fly to the sky"""
    pt = dict(curlR=(1., 0.), elbowR=(.7, -.5, .1)); st = P_(STAND, foot=(1, .15, 0, .05, 8, 0), knee=(.3, 0, 1)); hip = dict(handL=(.62, -.60, .06), elbowL=(1., .1, -.5), curlL=.6); sky = dict(curl=(1., 0.), elbow=(.7, -.5, .1))
    return clip(2.2, [(0, STAND), (.15, P_(st, hips=(.035, .540, -.01), pelvis=(6, 5, -2), chest=(20, 15, 4), head=(4, 4, 0), handR=(.15, -.42, .66), handL=(.65, -.50, .30), **pt)),
        (.33, P_(st, hips=(-.055, .624, .03), pelvis=(-16, 0, 5), chest=(-40, -9, 9), head=(-32, -13, 4), footL=(1, .15, 0, .05, 8, 24), handR=(.68, .70, .46), **hip, **pt)),
        (.47, P_(st, hips=(-.045, .592, .02), pelvis=(-13, 1, 4), chest=(-31, -3, 6), head=(-28, -9, 3), footL=(1, .15, 0, .05, 8, 10), handR=(.62, .48, .56), **hip, **pt)),
        (.60, P_(st, hips=(-.055, .614, .03), pelvis=(-15, 0, 5), chest=(-37, -8, 8), head=(-30, -12, 4), footL=(1, .15, 0, .05, 8, 18), handR=(.68, .66, .46), **hip, **pt)),
        (.78, P_(st, hips=(-.010, .548, .0), pelvis=(0, 6, 1), chest=(-8, 14, 0), head=(-4, 2, 0), footL=(AIR, .16, .045, .08, 12, 16), handR=(.34, -.30, .62), handL=(.60, -.35, .45), curlR=(1., 0.), curlL=(1., 0.), elbow=(.8, -.5, -.2))),
        (.96, P_(st, hips=(.055, .620, .04), pelvis=(22, 0, -5), chest=(40, -9, -8), head=(32, -13, -4), footL=(1, .18, 0, .11, 22, 0), footR=(1, -.15, 0, .05, 4, 26), handL=(.68, .70, .46), elbowL=(.7, -.5, .1), curlL=(1., 0.), handR=(.62, -.60, .06), elbowR=(1., .1, -.5), curlR=.6)),
        (1.12, P_(st, hips=(.045, .590, .03), pelvis=(19, 1, -4), chest=(33, -3, -6), head=(28, -9, -3), footL=(1, .18, 0, .11, 22, 0), footR=(1, -.15, 0, .05, 4, 14), handL=(.62, .50, .56), elbowL=(.7, -.5, .1), curlL=(1., 0.), handR=(.62, -.60, .06), elbowR=(1., .1, -.5), curlR=.6)),
        (1.32, P_(st, hips=(.01, .500, .02), pelvis=(6, 16, 0), chest=(6, 26, 0), head=(6, 4, 0), footL=(1, .18, 0, .11, 14, 0), handL=(.50, -.45, .62), handR=(.50, -.45, .62), **{**sky, 'elbow': (.8, -.5, -.2)})),
        (1.50, P_(st, hips=(.01, .652, .06), pelvis=(2, -4, 0), chest=(2, -14, 0), head=(2, -18, 0), footL=(1, .18, 0, .11, 14, 40), footR=(1, -.15, 0, .05, -6, 44), hand=(.74, .72, .30), **sky)),
        (1.68, P_(st, hips=(.02, .592, .06), pelvis=(4, 1, -1), chest=(6, -6, -1), head=(4, -11, 0), footL=(1, .18, 0, .11, 14, 4), footR=(1, -.15, 0, .05, -6, 6), hand=(.78, .50, .44), **sky)),
        (1.88, P_(st, hips=(.03, .618, .06), pelvis=(6, -1, -2), chest=(10, -11, -2), head=(8, -14, -1), footL=(1, .18, 0, .11, 14, 14), footR=(1, -.15, 0, .05, -6, 16), hand=(.76, .68, .32), **sky)),
        (2.2, P_(st, hips=(.02, .604, .06), pelvis=(5, 0, -1), chest=(6, -7, -1), head=(6, -12, -1), footL=(1, .18, 0, .11, 14, 2), footR=(1, -.15, 0, .05, -6, 2), hand=(.78, .58, .38), **sky))])


# ---------------------------------------------------------------- the menu and the podium
LOW_J = lambda t: (lambda u, sg: np.array([sg * (.13 - .26 * u), .34 + 1.6 * u * (1 - u), .32]))((t % .66) / .66, 1 if t % 1.32 < .66 else -1)
def m_low(t):
    """the ball from foot to foot and never higher than his hips (left foot at 0, right foot at .66), so his face stays free"""
    def kick(d): d = (d + .66) % 1.32 - .66; return float(np.exp(-(d / .105) ** 2)), float(np.exp(-((d - .02) / .17) ** 2))
    l, l2 = kick(t); r, r2 = kick(t - .66); b = LOW_J(t); m = r2 - l2; h = (b[1] - .34) / .4
    return P_(STAND, hips=(.058 * m, .590 - .016 * (1 - max(r2, l2)), -.02), pelvis=(-5 * m, -2, -3 * m), chest=(6 * m, 8 - 4 * h, -3 * m), head=(-6 * m, 12 - 10 * h, 0), footR=(AIR if r > .02 else 1, -.115 - .015 * r, .100 * r, .045 + .205 * r, -4, -4 * r), footL=(AIR if l > .02 else 1, .115 + .015 * l, .100 * l, .045 + .205 * l, 4, -4 * l),
              handL=(.80, -.30 + .24 * r2, .30), handR=(.80, -.30 + .24 * l2, .30), elbow=(.6, -.6, -.6), curl=.12, knee=(.18, .1, 1))


CUP = (-.455, 1.25, .09)                                                                      # the middle of the "ball" on his palm: the cup's foot stands .14 under it
def cup(t, T=2.6):
    """the cup on his right hand, high beside his head (his arms are too short to hold it over his ears, and so his face stays free): he sways from foot to foot, lifts it and looks up at it, then three jumps, the left fist pumps"""
    w = smo((t - 1.12) / .16) * (1 - smo((t - 2.56) / .2)) if t > .3 else 1 - smo((t + .04) / .2); a = TAU * t / 1.3; s = np.sin(a); u = ((t - 1.3) % (1.3 / 3)) / (1.3 / 3); fly = 4 * u * (1 - u) if t > 1.3 else 0.; g = bell((t - .15) / .95)
    up = P_(STAND, knee=(.35, 0, 1), foot=(AIR, .16, 0, .05, 8, 0), shrug=(6, 14), elbowL=(.8, -.6, -.4), elbowR=(.95, -.35, .05), palmR=(1, .15, 0, 1), curlL=1., curlR=.08)
    sway = one_hand(P_(up, hips=(.050 * s, .588 + .012 * np.cos(2 * a), .01), pelvis=(6 * s, 0, 5 * s), chest=(-8 - 5 * s, -6 - 3 * g, -5 - 5 * s), head=(4 - 24 * g + 5 * s, -8 - 9 * g, -4 + 2 * s), footL=(AIR, .16, 0, .05, 8, 26 * max(0, -s)), footR=(AIR, -.16, 0, .05, -8, 26 * max(0, s)), handL=(.74, -.10 + .10 * s, .46)), np.array(CUP) + [.030 * s, .035 * g - .012 * abs(s), 0])
    dip = max(0., 1 - 4.5 * min(u, 1 - u)); jump = one_hand(P_(up, hips=(0, .600 + .20 * fly - .100 * dip, .01), pelvis=(0, 4 * dip, 0), chest=(-7, -10 + 12 * dip, -4), head=(4, -14 + 8 * dip, -4), foot=(AIR, .16, .17 * fly, .05, 8, 44 * min(1., 3 * fly) * (1 - dip)), handL=(.74, .56 - .66 * dip, .34)), np.array(CUP) + [0, .20 * fly - .100 * dip, 0])
    return blend(sway, jump, w)


CLIPS.update(p_wait=dict(T=1.7, loop=True, pose=p_wait, fps=60), p_set=p_set(), p_runup=p_runup(), p_kick=shot('kick'), p_chip=shot('chip'), p_curl=shot('curl'), k_ready=dict(T=K_T, loop=True, pose=k_ready, fps=60), k_set=k_set(), c_slide=c_slide(), c_point=c_point(), m_low=dict(T=1.32, loop=True, pose=m_low, fps=60, free=1), cup=dict(T=2.6, loop=True, pose=cup, fps=60))
for n, s in dict(c_slide=.025, k_up=.03, c_jump=.035, cup=.02, p_runup=.012, c_dance=.02).items(): CLIPS[n]['soft'] = s
for n in ('c_jump', 'c_dance', 'c_plane', 'c_slide', 'c_point', 'k_up'): CLIPS[n]['fps'] = 60       # (quick moves: every picture of the game has its own key)
