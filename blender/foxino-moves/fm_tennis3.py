"""Foxino's tennis moves, round 2 (23 Dec 2026, Michal: "drastically increase quality of the ... foxino"): the 19 moves of fm_tennis.py, and in place of or beside them:
fore, back      the whole stroke: from the waiting pose further back, a step into the ball, down, hit (.46), through, two small steps home. Before, the clip began at the end of the wind-up and the game showed none
wait_fore/back  while he reads: on his toes, half turned, from foot to foot
load_fore/back  the time runs out: racket back, weight on the back leg, ready to go
smash           the racket goes up already while he runs in; hit .80
The game puts legs, arms and changes together (sports/tennis/tennis2move.js)."""
import fm_tennis as F0
from fm_tennis import *
from fm_tennis import tclip, F_TURN, F_UP, COIL_F, B_TURN, COIL_B, RDY, AIR_, OPEN, GRIP
CLIPS = dict(F0.CLIPS); info = F0.info; CALM = True                 # (fm_pack.py: no joint turns faster than 20 degrees in a picture, the hit stays exact)

W_F = P_(F_TURN, hips=(-.035, .500, -.04), pelvis=(-28, 10, 2), chest=(-50, 14, 3), head=(-6, -2, 0), handR=(.34, -.14, .74), rk=(1, -.20, .88, .30))
W_B = P_(B_TURN, hips=(.035, .500, -.04), pelvis=(28, 10, -2), chest=(48, 14, -3), head=(6, -2, 0), handR=(-.22, -.24, .74), rk=(1, .24, .88, .20), join=(1, .125), curlL=(.78, .7))
L_F = P_(blend(F_UP, COIL_F, .55), join=(0, .185)); L_B = P_(blend(B_TURN, COIL_B, .72), join=(1, .117), curlL=(.78, .7))


def toes(p, s, T=1.0, big=1.):
    """from foot to foot on his toes. s = +1: his right foot is the back one (forehand), -1: the left one"""
    k = []; hx, hy, hz = p['hips']; f = {n: p[n] for n in ('footL', 'footR')}
    for i in range(17):
        u = i / 16; c, c2, d = np.cos(TAU * u), np.cos(2 * TAU * u), np.sin(TAU * u); h = p['handR']; r = p['rk']
        k.append((T * u, P_(p, hips=(hx + s * .034 * big * c, hy + (.017 * c2 - .010) * big, hz + .008 * d), pelvis=(p['pelvis'][0] + 3 * d, p['pelvis'][1] + 1.5 * c2, p['pelvis'][2] - 3.5 * s * c * big), chest=(p['chest'][0] - 4 * s * np.cos(TAU * (u - .12)), p['chest'][1] - 2 * c2, p['chest'][2] + 3 * s * c * big),
            head=(p['head'][0] + 2 * s * c, p['head'][1] + 1.5 * c2, p['head'][2]), handR=(h[0], h[1] + .035 * np.cos(2 * TAU * (u - .10)), h[2]), rk=(1, r[1] + .05 * np.cos(TAU * (u - .15)), r[2], r[3] + .06 * np.cos(2 * TAU * (u - .16))))))
    # one foot leaves the ground for a moment when the weight is on the other one; it comes back to the same place
    def step(q, at): on, x, y, z, yaw, pit = q; return [(T * a, b) for a, b in sorted([((at + e) % 1, (w, x, h * big, z, yaw, pit + v)) for e, w, h, v in ((-.5, 1, 0, 0), (-.28, 1, 0, 2), (-.15, 1, 0, 16), (-.09, AIR_, .016, 20), (0, AIR_, .034, 15), (.08, AIR_, .014, 6), (.13, 1, 0, 2), (.30, 1, 0, 0))])]
    def loop(K_): a0, b0 = K_[-1]; a1, b1 = K_[0]; w = (T - a0) / (T - a0 + a1); m = tuple(np.array(b0) * (1 - w) + np.array(b1) * w); return K_ + [(T, b1)] if a1 < 1e-6 else [(0, m)] + K_ + [(T, m)]
    back, front = ('footR', 'footL') if s > 0 else ('footL', 'footR'); return tclip(T, k, True, fps=60, tracks={back: loop(step(f[back], 0.)), front: loop(step(f[front], .5))})


def wait_fore(): return toes(W_F, 1, big=1.5)
def wait_back(): return toes(W_B, -1, big=1.5)
def load_fore(): return toes(L_F, 1, big=.8)
def load_back(): return toes(L_B, -1, big=.8)


D = .30                                                              # the wind-up in front of the old stroke
def fore():
    drop_ = P_(COIL_F, handR=(.86, -.44, .24), rk=(1, -.42, -.10, -.90), elbowR=(.9, -.2, -.5), handL=(.60, -.15, .60))
    hit = P_(COIL_F, hips=(.045, .540, .085), pelvis=(6, 5, -2), chest=(-10, 8, 3), head=(-26, 8, 4), handR=(.80, -.16, .56), rk=(1, -.86, .22, .46), face=(1, .05, .06, 1), elbowR=(.9, .35, -.5), handL=(.62, -.42, .26), elbowL=(1, -.2, -.6), curlL=(.3, .3), kneeR=(.1, 0, 1))
    up = P_(hit, pelvis=(26, 0, -3), chest=(34, -2, -2), head=(-12, 0, 2), handR=(.30, .20, .92), rk=(1, .10, .97, .20), face=(.7, .8, .1, .5), elbowR=(.8, -.4, .2))
    over = P_(up, pelvis=(36, 0, -3), chest=(60, 0, -5), head=(2, -2, 2), handR=(-.50, .14, .80), rk=(1, .62, .66, -.42), face=(0, .8, .1, .5), elbowR=(.7, .4, .8), handL=(.55, -.45, .30))
    end = P_(over, chest=(66, 2, -6), handR=(-.62, .22, .68), rk=(1, .52, .10, -.85), handL=(.60, -.40, .10))
    home = P_(over, pelvis=(16, 8, 0), chest=(26, 14, 0), head=(0, -4, 0), handR=(-.15, -.05, .85), rk=(1, .62, .66, .30), handL=(.30, -.35, .70), elbow=(1, -.1, -.2))
    return tclip(1.2, [(0, W_F), (.14, F_UP), (.30, COIL_F), (D + .07, drop_), (D + .16, hit), (D + .26, up), (D + .37, over), (D + .52, end), (1.02, home), (1.2, RDY)], hit=.46, tracks=dict(
        join=[(0, (1, .185)), (.04, (1, .185)), (.16, (0, .185)), (.98, (0, .185)), (1.12, (1, .185)), (1.2, (1, .185))],
        hips=[(0, W_F['hips']), (.14, (-.085, .480, -.052)), (.28, (-.120, .446, -.055)), (.37, (-.06, .452, .000)), (.46, (.045, .540, .085)), (.58, (.074, .566, .110)), (.70, (.080, .557, .108)), (.86, (.070, .545, .095)), (1.04, (.02, .525, .02)), (1.2, RDY['hips'])],
        pelvis=[(0, W_F['pelvis']), (.14, (-42, 8, 4)), (.29, (-56, 8, 6)), (.34, (-46, 8, 6)), (.40, (-8, 5, 1)), (.46, (12, 4, -2)), (.56, (32, 0, -3)), (.70, (38, 0, -3)), (.82, (36, 2, -3)), (1.02, (14, 9, 0)), (1.2, RDY['pelvis'])],
        chest=[(0, W_F['chest']), (.14, (-78, 10, 6)), (.31, (-102, 9, 9)), (.36, (-90, 9, 8)), (.41, (-46, 8, 6)), (.46, (-10, 8, 3)), (.56, (36, -2, -2)), (.68, (62, 0, -5)), (.82, (66, 3, -6)), (1.02, (24, 15, 0)), (1.2, RDY['chest'])],
        footR=[(0, W_F['footR']), (.12, (1, -.285, 0, -.11, -48, 2)), (.30, (1, -.285, 0, -.11, -54, 0)), (.37, (1, -.285, 0, -.11, -50, 20)), (.46, (1, -.285, 0, -.11, -30, 48)), (.58, (1, -.282, 0, -.10, -6, 64)), (.80, (1, -.280, 0, -.10, 4, 64)), (.85, (AIR_, -.268, .030, -.07, 0, 50)), (.93, (AIR_, -.246, .045, .02, -8, 24)), (1.00, (1, -.235, 0, .06, -16, 12)), (1.2, RDY['footR'])],
        footL=[(0, W_F['footL']), (.13, (1, .235, 0, .06, -12, 26)), (.18, (AIR_, .230, .035, .08, -16, 26)), (.27, (AIR_, .208, .052, .16, -20, 8)), (.345, (1, .20, 0, .19, -20, -8)), (.39, (1, .20, 0, .19, -18, 0)), (.86, (1, .20, 0, .19, -2, 4)), (1.00, (1, .20, 0, .19, 4, 18)), (1.05, (AIR_, .21, .032, .15, 8, 22)), (1.11, (AIR_, .23, .024, .08, 14, 14)), (1.15, (1, .235, 0, .06, 16, 13)), (1.2, RDY['footL'])]))


def back():
    drop_ = P_(COIL_B, handR=(-.40, -.40, .74), rk=(1, .42, -.14, -.90), elbowR=(1, -.3, .2))
    hit = P_(COIL_B, hips=(-.045, .540, .085), pelvis=(-6, 5, 2), chest=(16, 8, -3), head=(24, 8, -4), handR=(-.36, -.34, .82), rk=(1, .88, .22, .42), face=(1, -.05, -.06, -1), elbowR=(1, .1, .1), elbowL=(1, .3, -.5), kneeL=(.1, 0, 1))
    up = P_(hit, pelvis=(-26, 0, 3), chest=(-30, -2, 2), head=(10, 0, -2), handR=(.34, .16, .84), rk=(1, -.06, .97, .22), face=(.6, .8, 0, -.6), join=(1, .115), elbowR=(1, .2, -.2), elbowL=(1, -.2, -.1), handL=(.50, -.10, .75))
    over = P_(up, pelvis=(-36, 0, 3), chest=(-58, 0, 5), head=(-2, -2, -2), handR=(.60, .34, .64), rk=(1, -.40, .82, -.40), face=(0, .8, 0, -.6), elbowR=(1, .4, -.3), elbowL=(1, -.2, -.4), handL=(.80, -.30, .30), join=(0, .115), curlL=OPEN)
    end = P_(over, chest=(-64, 2, 6), handR=(.74, .46, .42), rk=(1, -.34, .28, -.90), handL=(.78, -.44, .05))
    home = P_(over, pelvis=(-16, 8, 0), chest=(-24, 14, 0), head=(0, -4, 0), handR=(.22, -.20, .76), rk=(1, -.16, .86, .45), join=(1, .16), elbow=(1, -.1, -.2))
    return tclip(1.2, [(0, W_B), (.14, blend(W_B, COIL_B, .55)), (.30, COIL_B), (D + .07, drop_), (D + .16, hit), (D + .26, up), (D + .37, over), (D + .52, end), (1.02, home), (1.2, RDY)], hit=.46, tracks=dict(
        join=[(0, (1, .125)), (.12, (1, .117)), (.30, (1, .115)), (.49, (1, .115)), (.58, (0, .115)), (.92, (0, .16)), (1.04, (1, .17)), (1.2, (1, .185))], curlL=[(0, (.78, .7)), (.50, (.78, .7)), (.60, OPEN), (.96, OPEN), (1.08, RDY['curlL']), (1.2, RDY['curlL'])],
        hips=[(0, W_B['hips']), (.14, (.085, .480, -.052)), (.28, (.120, .446, -.055)), (.37, (.06, .452, .000)), (.46, (-.045, .540, .085)), (.58, (-.074, .566, .110)), (.70, (-.080, .557, .108)), (.86, (-.070, .545, .095)), (1.04, (-.02, .525, .02)), (1.2, RDY['hips'])],
        pelvis=[(0, W_B['pelvis']), (.14, (42, 8, -4)), (.29, (56, 8, -6)), (.34, (46, 8, -6)), (.40, (8, 5, -1)), (.46, (-12, 4, 2)), (.56, (-32, 0, 3)), (.70, (-38, 0, 3)), (.82, (-36, 2, 3)), (1.02, (-14, 9, 0)), (1.2, RDY['pelvis'])],
        chest=[(0, W_B['chest']), (.14, (76, 11, -6)), (.31, (100, 10, -9)), (.36, (88, 9, -8)), (.41, (50, 8, -6)), (.46, (16, 8, -3)), (.56, (-32, -2, 2)), (.68, (-60, 0, 5)), (.82, (-64, 3, 6)), (1.02, (-24, 15, 0)), (1.2, RDY['chest'])],
        footL=[(0, W_B['footL']), (.12, (1, .285, 0, -.11, 48, 2)), (.30, (1, .285, 0, -.11, 54, 0)), (.37, (1, .285, 0, -.11, 50, 20)), (.46, (1, .285, 0, -.11, 30, 48)), (.58, (1, .282, 0, -.10, 6, 64)), (.80, (1, .280, 0, -.10, -4, 64)), (.85, (AIR_, .268, .030, -.07, 0, 50)), (.93, (AIR_, .246, .045, .02, 8, 24)), (1.00, (1, .235, 0, .06, 16, 12)), (1.2, RDY['footL'])],
        footR=[(0, W_B['footR']), (.13, (1, -.235, 0, .06, 12, 26)), (.18, (AIR_, -.230, .035, .08, 16, 26)), (.27, (AIR_, -.208, .052, .16, 20, 8)), (.345, (1, -.20, 0, .19, 20, -8)), (.39, (1, -.20, 0, .19, 18, 0)), (.86, (1, -.20, 0, .19, 2, 4)), (1.00, (1, -.20, 0, .19, -4, 18)), (1.05, (AIR_, -.21, .032, .15, -8, 22)), (1.11, (AIR_, -.23, .024, .08, -14, 14)), (1.15, (1, -.235, 0, .06, -16, 13)), (1.2, RDY['footR'])]))


def smash():
    """the old jump, .18 s later: before it the racket and the left hand go up and stay up while his legs still run (they come from the game)"""
    a = F0.smash(); w = [(0, 0), (.10, .07), (.20, .125), (.33, .152), (.40, .22), (.45, .27), (1.68, 1.5)]; g = lambda t: float(curve([(x, (y,)) for x, y in w], t)[0]) if t < .45 else t - .18
    return dict(a, T=1.68, pose=lambda t: a['pose'](g(t)), hit=.80, off=.535, land=1.135)


def run(T=.54, v=3.4):
    """short quick steps, low, the heel stays below the knee; the racket pumps with the right arm. The game leans him and turns him"""
    def foot(u):
        u %= 1; a, st = .20, .27; z1 = a - v * st * T; k = [(0, (.10, 0, a, -8)), (st * .5, (.10, 0, (a + z1) / 2, 6)), (st, (.10, .006, z1, 42)), (st + .15, (.105, .105, z1 - .01, 60)), (.62, (.115, .175, -.10, 48)), (.78, (.115, .140, .13, 14)), (.91, (.105, .055, .235, -8)), (1., (.10, 0, a, -8))]
        q = round_([(b, np.array(c, float)) for b, c in k], u, 1.); q[2] = a - v * T * u if u < st else q[2]; return q
    k = []
    for i in range(17):
        u = i / 16; a = TAU * u; c = np.cos(a + .55); up = np.cos(2 * (a - TAU * .16)); L, R = foot(u), foot(u + .5)
        k.append((T * u, P_(RDY, hips=(.014 * c, .556 - .024 * up, .0), pelvis=(-14 * c, 9, 4 * np.cos(a - .9)), chest=(20 * c, 17 + 2 * up, -4 * np.cos(a - .9)), head=(-3 * c, -8, 0), footL=(AIR_, L[0], L[1], L[2], 3, L[3]), footR=(AIR_, -R[0], R[1], R[2], -3, R[3]), knee=(.12, 0, 1), join=(0, .185),
            handL=(.52 - .1 * c, -.46 + .26 * max(-c, 0), .30 - .52 * c), handR=(.60, -.42 + .14 * max(c, 0), .30 + .40 * c), rk=(1, -.08 + .20 * c, .16 + .30 * c, .95), elbow=(.8, -.35, -.7), curlL=(.6, .5), shrug=(4, 4))))
    return tclip(T, k, True, fps=60, speed=v)


def warped(name, W, **k):
    """an old move with another clock: W = [(new second, old second), ...]"""
    a = F0.CLIPS[name]; g = lambda t: float(np.interp(t, *zip(*W))); return dict(a, T=W[-1][0], pose=lambda t: a['pose'](g(t)), fps=60, **k)
def fist(): return warped('fist', [(0, 0), (.21, .14), (.38, .28), (.52, .40), (.65, .52), (.85, .72), (1.16, 1.)])
def miss(): return warped('miss', [(0, 0), (.20, .13), (.36, .27), (.46, .36), (1.90, 1.8)])


for n in ('run', 'wait_fore', 'wait_back', 'load_fore', 'load_back', 'fore', 'back', 'smash', 'fist', 'miss'): CLIPS[n] = globals()[n]()
