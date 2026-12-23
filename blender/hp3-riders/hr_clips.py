"""All clips: CLIPS[name] = (seconds, loop, pose at time t, height of the lowest point or None = as posed). Every pose comes from hr_moves.py; the small life in the loops lies on top.
Joints between clips: every trick and slam begins in POP (where 'pop' ends), every trick ends in REACH (long legs, where all landings begin), everything on the snow ends in RIDE."""
from hr_moves import *
TAU = 2 * np.pi


def add(p, **k):
    """a pose plus small numbers"""
    q = dict(p)
    for n, v in k.items(): q[n] = np.array(q[n], float) + np.array(v, float)
    return q


def live(p, T, t, hip=.004, rough=.0025, arm=.06, head=2.0, n=(1, 2, 7), seed=0.):
    """the life in a loop: knees swallow the ground, arms balance, the head stays calm. n = waves in one loop: breath, sway, rattle"""
    a, b, c = (TAU * k * t / T + seed for k in n); s, r = np.sin, np.sin(c) + .5 * np.sin(2 * c + 1.1)
    return add(p, hips=(.003 * s(b + .7), hip * s(b) + rough * r, .003 * s(a)), chest=(2.0 * s(a + .5), 1.6 * s(b + 2.4), 2.2 * s(b)), head=(head * s(a + 1.2), .6 * s(b), -.8 * s(b)), handL=(0, arm * s(b + .6), arm * .5 * s(a)), handR=(0, arm * s(b + 2.6), arm * .5 * s(a + 1)))


loop = lambda p, T, **k: (T, True, lambda t: live(p, T, t, **k), None)
once = lambda keys, y=None: (keys[-1][0], False, lambda t: at_time(keys, t), y)
MID_ = P_(RIDE, hips=(-.01, .235, -.080), pelvis=(18, 34, -4), chest=(28, 44, -8), head=(80, 4, -2), handL=(.85, .20, .10), handR=(.85, .20, .05))
RIDE0, CROUCH0 = live(RIDE, 2., 0.), live(CROUCH, 2., 0., hip=.003, rough=.002, arm=.04)      # exactly where the loops begin
REACH = P_(POP, hips=(.0, .305, -.030), pelvis=(18, 20, 0), chest=(34, 30, -4), head=(80, 24, 0), board=(0, 0, 3), lift=(0, .02, 0), handL=(1.0, .30, .20), handR=(1.0, .40, .0), shrug=(12, 14))
DEEP = P_(STOMP, hips=(-.02, .128, -.110), pelvis=(22, 64, -6), chest=(42, 92, -10), head=(82, -2, -4), handL=(.9, -.55, .35), handR=(1.0, .55, -.20), shrug=(0, 14))


def idle(t):
    """before the start: he cannot wait. Rocks from foot to foot, loosens the shoulders, looks down the face"""
    T = 3.; s = np.sin; a = TAU * t / T; nod = max(0, s(a - .6)) ** 3
    return add(IDLE, hips=(.022 * s(a), .012 * s(2 * a + .6), 0), pelvis=(4 * s(a), 4 * s(2 * a), 3 * s(a)), chest=(10 * s(a + .4), 6 * s(2 * a + .5), 6 * s(a)), head=(4 * s(2 * a + .4), 12 * nod, -4 * s(a)), handL=(.08 * s(2 * a), .16 * s(2 * a + .3), .15 * s(a)), handR=(.08 * s(2 * a + 1), .16 * s(2 * a + 1.4), -.15 * s(a)), shrug=(6 * max(0, s(2 * a)), 6 * max(0, s(2 * a + .8))))


def pump(t):
    """pushes through the hollow and gets long on the wall: deep at 0, long at 0.5"""
    k = .5 - .5 * np.cos(TAU * t); p, q = vec(DEEP), vec(P_(MID_, hips=(-.01, .262, -.060), chest=(30, 34, -8), handL=(1.0, .35, .10), handR=(1.0, .30, .0))); return undo(p * (1 - k) + q * k)


def stop(t):
    """behind the finish: throws the board across on the heel edge, digs in, comes up"""
    return at_time(STOPS, t)


ACROSS = P_({**HEEL, **edge(-34, .0)}, turn=(82, 0, 0), hips=(0, .150, -.190), pelvis=(4, 14, 0), chest=(-4, 26, 2), head=(4, 6, -2), handL=(1.0, .30, .35), handR=(1.0, .30, .35), snowR=(0, -.2, .03, -.4), elbow=(.9, .2, -.3), knee=(.7, .5, 1), shrug=(8, 8))
STAND = P_(turn=(82, 0, 0), hips=(0, .285, -.055), pelvis=(0, 14, 0), chest=(0, 12, 0), head=(0, 0, 0), handL=(.55, .95, .15), handR=(.55, .95, .15), elbow=(1, -.2, -.1), knee=(.6, .2, 1), shrug=(16, 16))
STOPS = [(0, RIDE0), (.16, P_(RIDE, turn=(18, 0, 0), hips=(-.02, .200, -.10))), (.38, ACROSS), (.62, P_(ACROSS, hips=(0, .165, -.185))), (.92, None)]
def cheer(t):
    k = abs(np.sin(TAU * t / 1.6)); w = np.sin(TAU * t / 1.6); return add(STAND, hips=(0, -.050 * (1 - k), 0), chest=(6 * w, 6 * (1 - k), 5 * w), head=(8 * w, -6 * k, 3 * w), handL=(0, -.35 * (1 - k), .1), handR=(0, -.35 * (1 - k), .1))


STOPS[-1] = (.92, cheer(0.))


def wobble(t):
    """a rough landing that he saves: rows with the arms, the board hunts for its edge"""
    a = np.exp(-2.2 * t) * (1 - t) ** .5; s = np.sin; e = 15 * a * s(TAU * 2.6 * t + .4); p = at_time([(0, P_(MID_, handL=(1.0, .75, .20), handR=(1.0, .85, .10))), (.30, P_(MID_, hips=(-.02, .215, -.09), handL=(1.0, .55, .20), handR=(1.0, .65, .0))), (1.0, RIDE0)], t)
    return add(P_(p, **edge(e)), chest=(10 * a * s(TAU * 2.6 * t), 0, 26 * a * s(TAU * 2.1 * t)), pelvis=(0, 0, 10 * a * s(TAU * 2.1 * t + 1)), hips=(0, 0, .05 * a * s(TAU * 2.6 * t)), handL=(0, .8 * a * s(TAU * 2.6 * t + .8), .3 * a), handR=(0, .8 * a * s(TAU * 2.6 * t + 3.6), .3 * a), head=(0, 0, -8 * a * s(TAU * 2.1 * t)))


BACKL = P_(RIDE, hips=(-.02, .165, -.120), pelvis=(8, 50, -6), chest=(-6, 60, 0), head=(-64, 8, 6), handL=(1.0, .10, .45), handR=(1.0, .10, .10), shrug=(4, 8))
CLIPS = {
    'stance_idle': (3., True, idle, None), 'ride': loop(RIDE, 2.), 'steep': loop(STEEP, 2., hip=.010, rough=.004, arm=.12, n=(1, 3, 8)), 'tuck': loop(TUCK_, 1., hip=.002, rough=.003, arm=.02, head=.6, n=(1, 1, 5)),
    'carve_right': loop(TOE, 2., hip=.004, rough=.0035, arm=.05, head=1., n=(1, 2, 9)), 'carve_left': loop(HEEL, 2., hip=.004, rough=.0035, arm=.05, head=1., n=(1, 2, 9)), 'crouch': loop(CROUCH, 2., hip=.003, rough=.002, arm=.04),
    'pump': (1., True, pump, None), 'pop': once([(0, CROUCH0), (.07, P_(CROUCH, hips=(-.02, .200, -.09), handL=(.8, .1, .2), handR=(.8, .1, .1))), (.24, POP)]), 'air': loop(P_(REACH, hips=(0, .225, -.080), pelvis=(16, 34, 0), chest=(30, 46, -4), head=(80, 20, 0), handL=(1.0, .45, .20), handR=(1.0, .55, .0)), 1., hip=.012, rough=0, arm=.16, n=(1, 1, 2)),
    'land': once([(0, REACH), (.09, STOMP), (.15, STOMP), (.34, P_(RIDE, hips=(-.03, .185, -.105), chest=(54, 66, -22))), (.60, RIDE0)]), 'land_deep': once([(0, REACH), (.10, DEEP), (.24, P_(DEEP, hips=(-.03, .122, -.115))), (.48, P_(RIDE, hips=(-.03, .180, -.105), chest=(54, 68, -22))), (.75, RIDE0)]),
    'wobble': (1., False, wobble, None), 'look_back': once([(0, RIDE0), (.24, BACKL), (.70, add(BACKL, hips=(0, .008, 0), head=(-4, 0, 0))), (1.10, RIDE0)]), 'brake': (.92, False, stop, None), 'cheer': (1.6, True, cheer, None),
}
RIDING = list(CLIPS)


# ---- the two slams (2 s, from the landing). The clip holds the whole tumble: the game must not turn him as well. The lowest point is always on the snow, or in the air where hops() says so.
def hops(L): return lambda t: sum(4 * h * (t - a) / (b - a) * (b - t) / (b - a) for a, b, h in L if a < t < b)
shake = lambda p, y: add(p, head=(y, 0, 0))
# A: he comes down across, the toe edge catches, over the front, two rolls, and out of the second one straight onto the heel edge
DIG = P_(edge(-44, 0.), turn=(76, -14, 0), hips=(0, .088, -.225), pelvis=(8, 40, 0), chest=(16, 62, 6), head=(10, 24, 0), handL=(.95, .30, .55), handR=(.8, -.5, -.2), snowR=(1, -.26, .02, -.38), elbow=(.9, .2, -.3), knee=(.6, .8, .8), shrug=(6, -6))
OUT = P_(HEEL, turn=(40, -4, 0), hips=(-.01, .088, -.225), pelvis=(26, 26, 6), chest=(44, 62, 16), head=(56, 20, -8), handL=(1.0, .15, .45))
SLAM_A = [(0, CATCH), (.09, WHIP), (.17, HIT), (.28, turned(TUCK, 96, 200, 14)), (.40, turned(TUCK, 100, 312, 16)), (.52, turned(OPEN, 98, 404, 10)), (.64, turned(TUCK, 92, 512, -8)), (.76, turned(P_(TUCK, handL=(1.0, .20, .45)), 86, 624, -8)), (.90, P_(DIG, turn=(80, 690, -4))), (1.04, P_(DIG, turn=(70, 704, 0))), (1.24, P_(OUT, turn=(38, 716, 0))), (1.46, turned(CROUCH, 10, 720)), (1.62, shake(turned(RIDE, 0, 720), -13)), (1.72, shake(turned(RIDE, 0, 720), 12)), (1.82, shake(turned(RIDE, 0, 720), -5)), (2.0, turned(RIDE0, 0, 720))]
# B: he comes down the other way round, the heel edge catches, onto his back, backwards over the shoulder, and out of the second roll onto the toe edge, hand in the snow
CATCHB = P_(turn=(-72, -12, 4), hips=(0, .235, -.06), pelvis=(0, 26, 0), chest=(10, 26, 8), head=(-10, 10, 0), board=(0, -10, 0), handL=(1.0, .45, .45), handR=(.9, .75, .35), elbow=(.9, .1, -.4), knee=(.6, .2, 1), shrug=(14, 18))
WHIPB = P_(turn=(-84, -52, 0), hips=(0, .270, -.10), pelvis=(0, 20, 0), chest=(4, 30, 0), head=(0, 44, 0), board=(0, 4, 0), handL=(.75, .35, .85), handR=(.75, .45, .80), elbow=(1, .1, -.1), knee=(.6, .2, 1), shrug=(6, 6))
HITB = P_(turn=(-92, -98, -8), hips=(0, .285, -.05), pelvis=(0, 14, 0), chest=(-4, 26, -6), head=(0, 50, -6), board=(0, 8, 0), handL=(1.0, .35, .20), handR=(1.0, .15, .15), elbow=(1, .1, -.1), knee=(.6, .2, 1), shrug=(10, 10))
OPENB = P_(OPEN, pelvis=(-8, 24, -8), chest=(12, 30, -16), head=(16, 30, -10), board=(-10, 10, -10), handL=(.9, -.2, .55), handR=(1.0, .60, .20), shrug=(4, 12))
DIGB = P_(edge(48, .01), turn=(-70, 14, 0), hips=(0, .150, .100), pelvis=(-6, 36, 0), chest=(-14, 58, 0), head=(-20, 6, 0), handL=(.7, -.5, .6), handR=(.7, -.5, .6), snowL=(1, .24, .02, .42), snowR=(1, -.26, .02, .40), elbow=(1, .3, -.2), knee=(.6, .3, 1), shrug=(-4, -4))
OUTB = P_(TOE, turn=(-34, 0, 0), pelvis=(12, 46, -4), chest=(22, 74, 4), head=(54, 6, 10))
SLAM_B = [(0, CATCHB), (.09, WHIPB), (.17, HITB), (.29, turned(TUCK, -96, -196, -16)), (.41, turned(TUCK, -100, -300, -22)), (.53, turned(OPENB, -98, -392, -18)), (.65, turned(TUCK, -92, -500, 8)), (.78, turned(TUCK, -84, -614, 8)), (.92, P_(DIGB, turn=(-76, -694, 4))), (1.06, P_(DIGB, turn=(-68, -710, 0))), (1.26, P_(OUTB, turn=(-34, -720, 0), snowL=(0, .20, .03, .44), handL=(1.0, .60, .50))), (1.48, turned(P_(CROUCH, handL=(1.0, .50, .20)), -8, -720)), (1.64, shake(turned(RIDE, 0, -720), 12)), (1.74, shake(turned(RIDE, 0, -720), -12)), (1.84, shake(turned(RIDE, 0, -720), 5)), (2.0, turned(RIDE0, 0, -720))]
row = lambda p, t, a=1.: add(p, handL=(0, .55 * a * np.sin(TAU * 2.4 * t), .45 * a * np.cos(TAU * 2.4 * t)), handR=(0, .55 * a * np.sin(TAU * 2.4 * t + 2.6), .45 * a * np.cos(TAU * 2.4 * t + 2.6)))
def slam_air(end, sg, up):
    """after a wrong answer in the air (.8 s, the game stretches it): the board swings across under him, the arms row, he sees it coming"""
    K_ = [(0, POP), (.22, P_(POP, turn=(12 * sg, -6, 8 * sg), hips=(.01, .29, -.03), pelvis=(6, 26, 8 * sg), chest=(-4 * sg, 34, 14 * sg), head=(40, 20, 0), handL=(1.0, .60, .10), handR=(1.0, .60, .10))), (.52, P_(end, turn=(46 * sg, 6 * sg, -10 * sg), hips=(0, .26, -.03), chest=(-6 * sg, 24, -14 * sg), handL=(1.0, .65, .10), handR=(1.0, .60, .10))), (.80, P_(end, at=(0, up, 0)))]
    return .8, False, lambda t: row(at_time(K_, t), t, np.clip(t / .15, 0, 1) * np.clip((.8 - t) / .2, 0, 1)), None


CLIPS.update({'slam_air_a': slam_air(CATCH, 1, .0764), 'slam_a': (2., False, lambda t: at_time(SLAM_A, t), hops([(.0, .16, .05), (.40, .64, .20), (.76, .90, .03)])), 'slam_air_b': slam_air(CATCHB, -1, .0576), 'slam_b': (2., False, lambda t: at_time(SLAM_B, t), hops([(.0, .16, .05), (.41, .66, .20), (.78, .92, .03)]))})
