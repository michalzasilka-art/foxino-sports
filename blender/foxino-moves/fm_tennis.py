"""Foxino's tennis moves (allgames/tennis/SIZES.md). He looks to +z (the net), +x is his left, the racket is in his right hand. Metres of the game.
What makes a stroke heavy: the weight is on the back foot first and on the front foot after it; hips turn before the shoulders, shoulders before the arm, the racket comes last (tracks with their own times)."""
from fm_pose import *
from fm_ball import STAND, SIT, KNEEL, stride, p_run
R_BALL = .11; G_ = 9.81


_A = []
def tclip(T, keys, loop=False, tracks=None, **info):
    """clip(), and every key gets the turn of the racket about its own axis: where a pose does not say how the strings look, it is the turn that bends his wrist least (worked out once per key, so that nothing flips between two keys)"""
    if not _A: _A.append(Athlete())
    A = _A[0]; c = clip(T, keys, loop, tracks); out = []; tr = {k: v for k, v in (tracks or {}).items() if k != 'face'}
    for t, p in keys:
        q = c['pose'](t); q['face'] = np.array(p['face'], float)
        if q['face'][0] < 1:
            A.world(dict(q, face=(0, 0, 0, 1))); n = A.rack[2]; w = q['face'][0]; f = unit(unit(q['face'][1:]) * w + n * (1 - w)) if w > 0 else n
        else: f = unit(q['face'][1:])
        r = unit(q['rk'][1:]); f = unit(f - r * (f @ r))
        if out and f @ out[-1][1]['face'][1:] < -.5: print('  strings turn by', round(float(np.degrees(np.arccos(np.clip(f @ out[-1][1]['face'][1:], -1, 1))))), 'degrees before', t, 'in a clip of', T, 's')
        out.append((t, P_(p, face=(1, *f))))
    # between two keys the racket turns as one thing (its direction and its strings together), so it never flips
    K_ = []
    for t, p in out: r, f = unit(p['rk'][1:]), unit(p['face'][1:]); q = quat(np.stack([np.cross(r, f), r, f], 1)); K_.append((t, q if not K_ or q @ K_[-1][1] >= 0 else -q))
    c = clip(T, out, loop, tracks, **info); base = c['pose']; K2 = K_ + ([(T, K_[0][1] if K_[-1][1] @ K_[0][1] >= 0 else -K_[0][1])] if loop and K_[-1][0] < T else [])
    def pose(t): p = base(t); q = unit(round_(K2, t, T) if loop else curve(K2, t)); p['rk'] = (1., *qrot(q, AX[1])); p['face'] = (1., *qrot(q, AX[2])); return p
    return dict(c, pose=pose)


def hold_ball(p, c, d=(0, -1, 0), w=1.): d = unit(d) * .112; return P_(p, ball=(1, *c), atL=(w, *(np.array(c) + d)), toL=(w, *(np.array(c) - d * 9)))


def drop(a, b, t0, t1, t, g=G_):
    """a thrown ball: at a at t0, at b at t1"""
    a, b = np.array(a, float), np.array(b, float); d = t1 - t0; u = t - t0; v = (b - a) / d + np.array([0, g * d / 2, 0]); return a + v * u - np.array([0, g * u * u / 2, 0])


AIR_ = .97; GRIP = dict(curlR=(.80, .72)); OPEN = (.16, .10)
RDY = P_(hips=(0, .520, -.03), pelvis=(0, 14, 0), chest=(0, 26, 0), head=(0, -4, 0), footL=(1, .235, 0, .06, 16, 14), footR=(1, -.235, 0, .06, -16, 14), knee=(.40, 0, 1), handR=(.02, -.46, .66), handL=(.1, -.4, .8), elbow=(1, -.15, -.25), rk=(1, .66, .50, .56), join=(1, .185), curlL=(.45, .35), shrug=(2.16, 2.16), **GRIP)

# forehand ---------------------------------------------------------------------------------------------------------------------------------
F_TURN = P_(RDY, hips=(-.035, .500, -.04), pelvis=(-26, 10, 2), chest=(-48, 14, 3), head=(-8, -2, 0), footL=(1, .235, 0, .06, 0, 14), footR=(1, -.285, 0, -.11, -40, 8), handR=(.34, -.17, .74), rk=(1, -.20, .86, .38), join=(1, .185))
F_UP = P_(F_TURN, hips=(-.075, .485, -.05), pelvis=(-40, 8, 4), chest=(-74, 10, 6), head=(-10, -2, 2), footL=(1, .235, 0, .06, -14, 24), footR=(1, -.285, 0, -.11, -48, 0), handR=(.80, .06, .42), rk=(1, -.32, .93, .02), join=(0, .185), handL=(.30, -.10, .86), elbowL=(1, -.3, -.1), elbowR=(1, .1, -.4), curlL=OPEN)
COIL_F = P_(F_UP, hips=(-.115, .448, -.055), pelvis=(-54, 8, 6), chest=(-100, 9, 9), head=(-12, 0, 4), footL=(1, .235, 0, .06, -24, 36), footR=(1, -.285, 0, -.11, -54, 0), handR=(.82, .06, .50), rk=(1, -.46, .80, -.38), handL=(.46, .02, .86), elbowL=(1, -.2, 0), elbowR=(.9, .25, -.5), kneeL=(.30, 0, 1), kneeR=(.55, 0, 1))


def aim_fore():
    return tclip(1.2, [(0, RDY), (.30, F_TURN), (.62, F_UP), (.95, blend(F_UP, COIL_F, .72)), (1.2, COIL_F)], tracks=dict(join=[(0, (1, .185)), (.34, (1, .185)), (.54, (0, .185)), (1.2, (0, .185))], footR=[(0, RDY['footR']), (.06, RDY['footR']), (.12, (AIR_, -.25, .035, .01, -24, 24)), (.22, (AIR_, -.28, .04, -.08, -36, 20)), (.30, F_TURN['footR']), (.62, F_UP['footR']), (1.2, COIL_F['footR'])]), fps=60)


def fore():
    drop_ = P_(COIL_F, handR=(.86, -.44, .24), rk=(1, -.42, -.10, -.90), elbowR=(.9, -.2, -.5), handL=(.60, -.15, .60))
    hit = P_(COIL_F, hips=(.045, .548, .035), pelvis=(6, 4, -2), chest=(-10, 6, 3), head=(-26, 8, 4), footL=(1, .235, 0, .06, -14, 4), footR=(1, -.285, 0, -.11, -34, 40), handR=(.80, -.16, .56), rk=(1, -.86, .22, .46), face=(1, .05, .06, 1), elbowR=(.9, .35, -.5), handL=(.62, -.42, .26), elbowL=(1, -.2, -.6), curlL=(.3, .3), kneeR=(.1, 0, 1))
    up = P_(hit, hips=(.075, .572, .045), pelvis=(26, 0, -3), chest=(34, -2, -2), head=(-12, 0, 2), footL=(1, .235, 0, .06, -10, 6), footR=(1, -.265, .0, -.08, -8, 60), handR=(.30, .20, .92), rk=(1, .10, .97, .20), face=(.7, .8, .1, .5), elbowR=(.8, -.4, .2))
    over = P_(up, hips=(.080, .566, .042), pelvis=(36, 0, -3), chest=(60, 0, -5), head=(2, -2, 2), footR=(1, -.250, .0, -.06, 6, 66), handR=(-.50, .14, .80), rk=(1, .62, .66, -.42), face=(0, .8, .1, .5), elbowR=(.7, .4, .8), handL=(.55, -.45, .30))
    end = P_(over, hips=(.078, .556, .038), chest=(66, 2, -6), handR=(-.62, .22, .68), rk=(1, .52, .10, -.85), handL=(.60, -.40, .10))
    back = P_(over, hips=(.03, .545, .01), pelvis=(16, 8, 0), chest=(26, 14, 0), head=(0, -4, 0), footL=(1, .225, 0, .10, 6, 12), footR=(.0, -.24, .06, .02, -8, 30), legR=(.22, -.90, .04), toeR=(18,), handR=(-.15, -.05, .85), rk=(1, .62, .66, .30), handL=(.30, -.35, .70), elbow=(1, -.1, -.2))
    return tclip(.9, [(0, COIL_F), (.07, drop_), (.16, hit), (.26, up), (.37, over), (.52, end), (.72, back), (.9, RDY)], hit=.16, tracks=dict(
        pelvis=[(0, COIL_F['pelvis']), (.03, (-46, 8, 6)), (.10, (-8, 5, 1)), (.16, (12, 4, -2)), (.26, (32, 0, -3)), (.40, (38, 0, -3)), (.52, (36, 2, -3)), (.72, (14, 9, 0)), (.9, RDY['pelvis'])],
        chest=[(0, COIL_F['chest']), (.05, (-90, 9, 8)), (.11, (-46, 8, 6)), (.16, (-10, 6, 3)), (.26, (36, -2, -2)), (.38, (62, 0, -5)), (.52, (66, 3, -6)), (.72, (24, 15, 0)), (.9, RDY['chest'])],
        hips=[(0, COIL_F['hips']), (.05, (-.085, .452, -.035)), (.16, (.045, .548, .035)), (.28, (.076, .574, .045)), (.40, (.082, .565, .042)), (.55, (.075, .552, .036)), (.74, (.02, .530, .0)), (.9, RDY['hips'])],
        footR=[(0, COIL_F['footR']), (.06, (1, -.285, 0, -.11, -52, 16)), (.16, (1, -.285, 0, -.11, -34, 42)), (.28, (1, -.280, 0, -.10, -6, 62)), (.50, (1, -.278, 0, -.095, 4, 64)), (.58, (AIR_, -.258, .035, -.05, 0, 48)), (.70, (AIR_, -.245, .045, .02, -8, 26)), (.80, (1, -.235, .0, .06, -16, 16)), (.9, RDY['footR'])],
        footL=[(0, COIL_F['footL']), (.10, (1, .235, 0, .06, -18, 10)), (.16, (1, .235, 0, .06, -14, 0)), (.60, (1, .235, 0, .06, -2, 6)), (.68, (1, .235, 0, .06, 8, 16)), (.78, (1, .235, 0, .06, 14, 16)), (.9, RDY['footL'])]))


# backhand with both hands -----------------------------------------------------------------------------------------------------------------
B_TURN = P_(RDY, hips=(.035, .500, -.04), pelvis=(26, 10, -2), chest=(46, 14, -3), head=(8, -2, 0), footL=(1, .285, 0, -.11, 40, 8), footR=(1, -.235, 0, .06, 0, 14), handR=(-.20, -.28, .74), rk=(1, .22, .86, .28), join=(1, .13), curlL=(.75, .65))
COIL_B = P_(B_TURN, hips=(.115, .448, -.055), pelvis=(54, 8, -6), chest=(98, 10, -9), head=(12, 0, -4), footL=(1, .285, 0, -.11, 54, 0), footR=(1, -.235, 0, .06, 24, 36), handR=(-.42, -.16, .72), rk=(1, .30, .66, -.68), join=(1, .115), elbowR=(1, .0, .3), elbowL=(1, .1, -.5), kneeL=(.55, 0, 1), kneeR=(.30, 0, 1))


def aim_back():
    return tclip(1.2, [(0, RDY), (.30, B_TURN), (.95, blend(B_TURN, COIL_B, .85)), (1.2, COIL_B)], tracks=dict(join=[(0, (1, .185)), (.30, (1, .115)), (1.2, (1, .115))], footL=[(0, RDY['footL']), (.06, RDY['footL']), (.12, (AIR_, .25, .035, .01, 24, 24)), (.22, (AIR_, .28, .04, -.08, 36, 20)), (.30, B_TURN['footL']), (1.2, COIL_B['footL'])], curlL=[(0, RDY['curlL']), (.28, (.78, .7)), (1.2, (.78, .7))]), fps=60)


def back():
    drop_ = P_(COIL_B, handR=(-.40, -.40, .74), rk=(1, .42, -.14, -.90), elbowR=(1, -.3, .2))
    hit = P_(COIL_B, hips=(-.045, .548, .035), pelvis=(-6, 4, 2), chest=(16, 7, -3), head=(24, 8, -4), footL=(1, .285, 0, -.11, 34, 40), footR=(1, -.235, 0, .06, 14, 4), handR=(-.36, -.34, .82), rk=(1, .88, .22, .42), face=(1, -.05, -.06, -1), elbowR=(1, .1, .1), elbowL=(1, .3, -.5))
    up = P_(hit, hips=(-.075, .572, .045), pelvis=(-26, 0, 3), chest=(-30, -2, 2), head=(10, 0, -2), handR=(.34, .16, .84), rk=(1, -.06, .97, .22), face=(.6, .8, 0, -.6), join=(1, .115), elbowR=(1, .2, -.2), elbowL=(1, -.2, -.1), handL=(.50, -.10, .75))
    over = P_(up, hips=(-.080, .566, .042), pelvis=(-36, 0, 3), chest=(-58, 0, 5), head=(-2, -2, -2), handR=(.60, .34, .64), rk=(1, -.40, .82, -.40), face=(0, .8, 0, -.6), elbowR=(1, .4, -.3), elbowL=(1, -.2, -.4), handL=(.80, -.30, .30), join=(0, .115), curlL=OPEN)
    end = P_(over, hips=(-.078, .556, .038), chest=(-64, 2, 6), handR=(.74, .46, .42), rk=(1, -.34, .28, -.90), handL=(.78, -.44, .05))
    ret = P_(over, hips=(-.03, .545, .01), pelvis=(-16, 8, 0), chest=(-24, 14, 0), head=(0, -4, 0), handR=(.22, -.20, .76), rk=(1, -.16, .86, .45), join=(1, .16), elbow=(1, -.1, -.2))
    return tclip(.9, [(0, COIL_B), (.07, drop_), (.16, hit), (.26, up), (.37, over), (.52, end), (.72, ret), (.9, RDY)], hit=.16, tracks=dict(join=[(0, (1, .115)), (.19, (1, .115)), (.28, (0, .115)), (.62, (0, .16)), (.74, (1, .17)), (.9, (1, .185))],
        pelvis=[(0, COIL_B['pelvis']), (.03, (46, 8, -6)), (.10, (8, 5, -1)), (.16, (-12, 4, 2)), (.26, (-32, 0, 3)), (.40, (-38, 0, 3)), (.52, (-36, 2, 3)), (.72, (-14, 9, 0)), (.9, RDY['pelvis'])],
        chest=[(0, COIL_B['chest']), (.05, (88, 9, -8)), (.11, (50, 8, -6)), (.16, (16, 7, -3)), (.26, (-32, -2, 2)), (.38, (-60, 0, 5)), (.52, (-64, 3, 6)), (.72, (-24, 15, 0)), (.9, RDY['chest'])],
        hips=[(0, COIL_B['hips']), (.05, (.085, .452, -.035)), (.16, (-.045, .548, .035)), (.28, (-.076, .574, .045)), (.40, (-.082, .565, .042)), (.55, (-.075, .552, .036)), (.74, (-.02, .530, .0)), (.9, RDY['hips'])],
        footL=[(0, COIL_B['footL']), (.06, (1, .285, 0, -.11, 52, 16)), (.16, (1, .285, 0, -.11, 34, 42)), (.28, (1, .280, 0, -.10, 6, 62)), (.50, (1, .278, 0, -.095, -4, 64)), (.58, (AIR_, .258, .035, -.05, 0, 48)), (.70, (AIR_, .245, .045, .02, 8, 26)), (.80, (1, .235, .0, .06, 16, 16)), (.9, RDY['footL'])],
        footR=[(0, COIL_B['footR']), (.10, (1, -.235, 0, .06, 18, 10)), (.16, (1, -.235, 0, .06, 14, 0)), (.60, (1, -.235, 0, .06, 2, 6)), (.68, (1, -.235, 0, .06, -8, 16)), (.78, (1, -.235, 0, .06, -14, 16)), (.9, RDY['footR'])]))


TOSS = (.10, 1.34, .30); SERVE_AT = (-.19, 2.18, .35)
# serve ------------------------------------------------------------------------------------------------------------------------------------
S0 = P_(RDY, hips=(-.02, .605, -.01), pelvis=(-62, 2, 0), chest=(-54, 8, 0), head=(-14, 2, 0), footL=(1, .06, 0, .20, -48, 0), footR=(1, -.10, 0, -.17, -88, 0), knee=(.25, 0, 1), handR=(.10, -.62, .62), rk=(1, .10, .30, .95), join=(0, .185), elbowR=(1, -.3, -.4), elbowL=(1, -.4, -.4), curlL=(.30, .22), shrug=(0, 0)); S0 = hold_ball(S0, (.13, .76, .36), (.3, -.9, -.2))


def serve():
    down = hold_ball(P_(S0, hips=(-.035, .585, -.02), pelvis=(-66, 2, 1), chest=(-62, 10, 2), head=(-12, 6, 0), handR=(.55, -.74, .30), rk=(1, -.45, -.30, .80)), (.17, .62, .30), (.2, -.95, -.2))
    swing = hold_ball(P_(down, handR=(.86, -.55, .05), rk=(1, -.80, -.42, -.35)), (.16, .82, .50), (.1, -.98, -.1))
    toss = hold_ball(P_(down, hips=(.0, .560, .03), pelvis=(-72, -4, -3), chest=(-76, -8, -8), head=(-22, -34, 0), handR=(.90, -.28, -.05), rk=(1, -.34, -.25, -.90), elbowR=(.8, .3, -.5), curlL=(.06, .04), shrug=(14.4, 1.8), footR=(1, -.10, 0, -.17, -84, 14)), TOSS, (.02, -1, -.1))
    bow = P_(toss, hips=(.03, .475, .085), pelvis=(-74, -14, -5), chest=(-88, -22, -14), head=(-26, -46, 2), atL=(0, *TOSS), toL=(0, *TOSS), palmL=(1, 0, .3, 1), handL=(.10, .98, .15), handR=(1.02, .04, .02), rk=(1, -.32, .88, -.36), elbowR=(1, .25, -.4), footL=(1, .06, 0, .20, -46, 16), footR=(1, -.08, 0, -.03, -80, 26), kneeL=(.2, 0, 1), kneeR=(.2, 0, 1), shrug=(16.2, 5.4))
    scratch = P_(bow, hips=(.03, .600, .10), pelvis=(-40, -8, -4), chest=(-58, -16, -12), head=(-20, -34, -12), handL=(.45, .35, .60), handR=(1.02, .14, -.20), rk=(1, -.30, -.80, -.52), elbowR=(.85, .60, .30), footL=(1, .06, 0, .20, -36, 58), footR=(1, -.075, 0, -.02, -60, 62), shrug=(5.4, 14.4))
    hit = P_(scratch, at=(0, .42, .02), hips=(.03, .640, .12), pelvis=(6, -2, -6), chest=(4, 2, -13), head=(-10, -38, -6), handL=(.62, -.36, .35), elbowL=(1, -.3, -.5), handR=(.38, .92, .16), rk=(1, -.08, .97, .22), face=(1, 0, -.15, 1), elbowR=(.9, -.1, -.2), footL=(0, .06, 0, .2, 0, 60), footR=(0, -.02, 0, .02, 0, 60), legL=(.06, -.985, .02), legR=(.12, -.90, -.30), toe=(48,), shrug=(0, 18), curlL=(.3, .3))
    snap = P_(hit, at=(0, .37, .02), hips=(.04, .63, .15), pelvis=(18, 6, -5), chest=(24, 18, -10), head=(-4, -20, -3), handR=(.16, .36, .95), rk=(1, .18, .22, .95), face=(1, .1, -.92, .35), elbowR=(.9, .1, .1), shrug=(1.8, 12.6))
    through = P_(hit, at=(0, .24, .02), hips=(.05, .615, .17), pelvis=(26, 14, -4), chest=(44, 34, -6), head=(0, -6, 0), handL=(.72, -.45, .12), handR=(-.12, -.40, .88), rk=(1, .62, -.48, .62), face=(1, -.2, -.8, -.5), elbowR=(.9, .2, .5), legL=(.04, -.96, .22), legR=(.16, -.74, -.62), shrug=(1.8, 5.4))
    land = P_(through, at=(0, 0, 0), hips=(.07, .490, .20), pelvis=(34, 24, 0), chest=(58, 36, 0), head=(4, -12, 0), footL=(1, .10, 0, .26, 6, 0), legR=(.20, -.42, -.86), toeR=(40,), handL=(.72, -.45, -.10), handR=(-.40, -.34, .84), rk=(1, .88, -.26, -.40), face=(.5, -.3, -.9, 0), elbowR=(1, .1, .5), shrug=(0, 0))
    step = P_(land, hips=(.0, .500, .16), pelvis=(8, 16, 0), chest=(20, 30, 0), head=(0, -8, 0), footL=(1, .10, 0, .26, 8, 6), footR=(1, -.22, 0, .18, -14, 6), handL=(.50, -.50, .30), handR=(-.15, -.60, .62), rk=(1, .72, .05, .69), elbow=(1, -.1, -.2))
    c = tclip(1.8, [(0, S0), (.22, down), (.36, swing), (.50, toss), (.84, bow), (1.02, scratch), (1.15, hit), (1.20, snap), (1.275, through), (1.40, land), (1.50, P_(blend(land, step, .5), handR=(-.22, -.36, .84), rk=(1, .96, .02, .20), footR=(0, 0, 0, 0, 0, 0), legR=(.24, -.66, -.30))), (1.60, step), (1.8, RDY)], hit=1.15, r=R_BALL, free=1, tracks=dict(
        pelvis=[(0, S0['pelvis']), (.22, (-66, 2, 1)), (.50, (-72, -4, -3)), (.84, (-74, -14, -5)), (.92, (-62, -13, -5)), (1.06, (-14, -5, -6)), (1.15, (12, -2, -8)), (1.26, (30, 14, -4)), (1.40, (34, 24, 0)), (1.60, (8, 16, 0)), (1.8, RDY['pelvis'])],
        footL=[(0, S0['footL']), (.62, (1, .06, 0, .20, -47, 2)), (.84, (1, .06, 0, .20, -46, 18)), (.98, (1, .06, 0, .20, -38, 50)), (1.03, (AIR_, .06, .02, .20, -34, 62)), (1.08, (0, .06, .1, .2, -30, 62)), (1.20, (0, .10, .30, .24, -8, 34)), (1.30, (AIR_, .10, .125, .26, 2, 16)), (1.38, (1, .10, 0, .26, 6, 0)), (1.62, (1, .10, 0, .26, 10, 6)), (1.67, (AIR_, .15, .045, .19, 12, 18)), (1.74, (AIR_, .233, .018, .063, 16, 16)), (1.765, (1, .235, 0, .06, 16, 14)), (1.8, RDY['footL'])],
        footR=[(0, S0['footR']), (.44, (1, -.10, 0, -.17, -85, 12)), (.56, (AIR_, -.10, .03, -.09, -83, 22)), (.70, (1, -.075, 0, -.02, -80, 22)), (.98, (1, -.075, 0, -.02, -62, 58)), (1.03, (AIR_, -.075, .02, -.02, -58, 62)), (1.08, (0, -.06, .1, .0, -50, 62)), (1.42, (0, -.2, .15, .05, -14, 40)), (1.52, (AIR_, -.21, .05, .12, -14, 20)), (1.58, (1, -.22, 0, .18, -14, 8)), (1.66, (1, -.22, 0, .18, -14, 12)), (1.72, (AIR_, -.23, .02, .11, -15, 16)), (1.8, RDY['footR'])]))
    base = c['pose']
    def pose(t):
        q = base(t)
        if t > .5: q['ball'] = (1., *drop(TOSS, SERVE_AT, .5, 1.15, t)) if t < 1.152 else (0., *SERVE_AT)
        return q
    return dict(c, pose=pose)



# feet -------------------------------------------------------------------------------------------------------------------------------------
def ready():
    k = []
    for i in range(9):
        u = i / 8; s = np.sin(TAU * u); b = abs(np.cos(TAU * u)); dn = 1 - b
        k.append((.9 * u, P_(RDY, hips=(.030 * s, .535 - .040 * dn, -.03), pelvis=(-3 * s, 14, 3 * s), chest=(-6 * s, 26 + 2 * dn, 2 * s), head=(1.5 * s, -4, 0), footL=(1, .235, 0, .06, 16, 12 + 13 * max(0, -s) + 5 * b), footR=(1, -.235, 0, .06, -16, 12 + 13 * max(0, s) + 5 * b), handR=(.02, -.46 - .035 * dn, .66), rk=(1, .66 + .05 * s, .50 - .05 * dn, .56))))
    return tclip(.9, k, True, fps=60)


def side_L(v=2.6, T=.46):
    """a gallop to his left: the right foot pushes, both in the air, the left one lands wide and pulls, the right one comes under him"""
    def foot(on, off, x0, z, yaw):
        n = off - on; x1 = x0 - v * n * T; K_ = [(on + n * i / 3, (1., x0 + (x1 - x0) * i / 3, 0., z, yaw, 8 + (30 * (i / 3) ** 2 if x0 < 0 else 10 * i / 3))) for i in range(4)]
        for u, w, h, pit in ((.20, .06, .075, 34), (.52, .60, .085, 20), (.80, .97, .065, 8)): K_.append((off + (1 - n) * u, (AIR_, x1 + (x0 - x1) * w, h, z, yaw, pit)))
        K_ += [(off + .035, (AIR_, x1 - v * .035 * T, .035, z, yaw, 38 if x0 < 0 else 22)), (on - .035, (AIR_, x0 + v * .035 * T, .03, z, yaw, 6))]
        K_ = sorted([((a % 1) * T, b) for a, b in K_], key=lambda q: q[0]); a0, b0 = K_[-1]; a1, b1 = K_[0]; w = (T - a0) / (T - a0 + a1); s0 = tuple(np.array(b0) * (1 - w) + np.array(b1) * w); return ([(0, s0)] if a1 > 1e-6 else []) + K_ + [(T, s0 if a1 > 1e-6 else b1)]
    base = P_(RDY, hips=(.0, .53, -.02), pelvis=(10, 14, 0), chest=(6, 24, 0), head=(4, -4, 0)); body = []
    for i in range(9):
        u = i / 8; c = np.cos(TAU * 2 * (u - .10)); s = np.sin(TAU * (u - .10)); body.append((u * T, P_(base, hips=(.02 * s, .525 - .026 * c, -.02), pelvis=(8 + 5 * s, 14, -5 - 3 * s), chest=(4 - 3 * s, 25 + 2 * c, -3 + 3 * s), head=(4, -4, 1.5 * s), handR=(.02, -.46 - .04 * c, .66), rk=(1, .66 + .04 * s, .50 - .04 * c, .56))))
    return tclip(T, body, True, fps=60, speed=v, dir=[1, 0], tracks=dict(footL=foot(.50, .72, .40, .08, 20), footR=foot(.0, .20, -.135, .02, -8)))


def side_R(v=2.6, T=.46):
    """the same to his right; the racket stays in the right hand, so only hips, legs and head are mirrored"""
    a = side_L(v, T); fa = a['pose']
    def pose(t):
        q, m = fa(t), mirror({k: x for k, x in fa(t).items() if k not in ('rk', 'face', 'join')}); return {**q, **{k: m[k] for k in m if k[:3] in ('hip', 'pel', 'che', 'hea', 'foo', 'leg', 'kne', 'toe')}}
    return dict(a, pose=pose, dir=[-1, 0])


# running, waiting to serve ------------------------------------------------------------------------------------------------------------------
V_RUN = 3.6
def run(T=.5):
    """a sprint; the racket stays low and pumps with the right arm"""
    k = []
    for i in range(13):
        t = T * i / 12; p = p_run(t * .52 / T, lean=20, v=V_RUN); u = i / 12; c = np.cos(TAU * u + .55); L, R = (stride(q, front=.20, st=.27, v=V_RUN, T=T, lift=.33) for q in (u, u + .5))
        k.append((t, P_(p, footL=(AIR_, L[0], L[1], L[2], 0, L[3]), footR=(AIR_, -R[0], R[1], R[2], 0, R[3]), handR=(.62, -.45 + .16 * max(c, 0), .22 + .46 * c), rk=(1, -.10 + .22 * c, .02 + .34 * c, .95), curlR=GRIP['curlR'], curlL=(.7, .6))))
    return tclip(T, k, True, fps=60, speed=V_RUN)


def bounce():
    """before the serve: the ball goes down from his left hand, is on the ground at .5 and comes back into the hand"""
    up, lo = np.array((.18, .70, .37)), np.array((.20, .11, .42)); g = 9.81; d = .31; v = ((up[1] - lo[1]) - g * d * d / 2) / d
    def ball(t):
        w = abs(t - .5)
        if w <= d: s = d - w; q = up + (lo - up) * (s / d); q[1] = up[1] - v * s - g * s * s / 2; return q
        s = (w - d) / (.5 - d); return up + np.array((0, .055 * np.sin(np.pi / 2 * s) ** 1.0, 0))
    def body(t):
        s = np.cos(TAU * t); return P_(S0, hips=(-.02, .592 + .008 * s, -.01), pelvis=(-60, 5, 0), chest=(-50, 20 - 2.5 * s, 0), head=(-14, 20 - 7 * s, 0), handR=(.14, -.62, .60), rk=(1, .14, .22, .95), ball=(0, *up), atL=(0, *up), toL=(0, *up), shrug=(4 * s, 0), knee=(.25, 0, 1), elbowL=(1, -.1, -.4))
    k = []
    for i in range(21): t = i / 20; b = ball(t); h = np.array(b) if abs(t - .5) > d else up + np.array((0, .03 * np.sin(np.pi * (d - abs(t - .5)) / d), 0)); k.append((t, P_(body(t), ball=(1, *b), atL=(1, *(h + np.array((-.02, .112, -.02)))), toL=(1, *(h - np.array((0, 1., 0)))), curlL=(.10 + .10 * (abs(t - .5) < d), .06))))
    c = tclip(1., k, True, fps=60, r=R_BALL, free=1, ground=.5); base = c['pose']
    def pose(t): q = base(t); q['ball'] = np.array((1., *ball(t % 1.))); return q
    return dict(c, pose=pose)


# the big ones -------------------------------------------------------------------------------------------------------------------------------
def smash():
    """two quick steps back, up like a spring, body like a bow, down on the ball at .62, 2.7 m high; lands .95"""
    a = P_(RDY, hips=(.0, .535, -.05), pelvis=(-40, 2, 0), chest=(-52, 2, 0), head=(-10, -26, 0), handR=(.80, -.10, .25), rk=(1, -.35, .90, -.10), join=(0, .185), handL=(.35, .45, .75), palmL=(1, 0, .3, 1), elbowL=(1, -.2, 0), elbowR=(1, .1, -.5), curlL=OPEN)
    load = P_(a, hips=(.0, .445, -.02), pelvis=(-66, 6, -3), chest=(-78, -6, -8), head=(-18, -40, 0), footL=(1, .09, 0, .12, -44, 6), footR=(1, -.11, 0, -.16, -78, 10), handL=(.10, .95, .25), handR=(1.02, .04, .02), rk=(1, -.32, .88, -.36), elbowR=(1, .25, -.4), kneeL=(.2, 0, 1), kneeR=(.2, 0, 1), shrug=(16.2, 3.6))
    off = P_(load, hips=(.0, .665, .02), pelvis=(-52, -8, -4), chest=(-70, -20, -12), head=(-20, -44, -4), footL=(1, .09, 0, .12, -40, 60), footR=(1, -.10, 0, -.12, -70, 58))
    bow = P_(off, at=(0, .70, 0), hips=(.0, .64, .04), pelvis=(-34, -14, -4), chest=(-52, -30, -12), head=(-16, -44, -8), footL=(0, .09, .3, .1, -30, 60), footR=(0, -.1, .3, -.1, -50, 60), legL=(.08, -.70, -.52), legR=(.14, -.60, -.66), toe=(50,), handL=(.30, .75, .55), handR=(1.02, .14, -.20), rk=(1, -.30, -.80, -.52), elbowR=(.85, .60, .30), shrug=(9, 14.4), knee=(.3, 0, 1))
    hit = P_(bow, at=(0, .97, .02), hips=(.0, .66, .08), pelvis=(8, 4, -5), chest=(8, 10, -12), head=(-6, -30, -6), legL=(.08, -.90, .10), legR=(.14, -.86, -.20), handL=(.62, -.30, .40), handR=(.38, .92, .16), rk=(1, -.06, .97, .22), face=(1, 0, -.15, 1), elbowR=(.9, -.1, -.2), elbowL=(1, -.3, -.5), shrug=(0, 18), curlL=(.4, .4))
    snap = P_(hit, at=(0, .94, .02), hips=(.0, .64, .07), pelvis=(16, 12, -4), chest=(24, 30, -9), head=(-2, -14, -3), legL=(.11, -.78, .36), legR=(.15, -.80, .14), handR=(.16, .36, .95), rk=(1, .18, .22, .95), face=(1, .1, -.92, .35), elbowR=(.9, .1, .1), shrug=(1.8, 12.6))
    fold = P_(hit, at=(0, .80, .02), hips=(.0, .62, .06), pelvis=(26, 26, -3), chest=(42, 52, -4), head=(4, 4, 0), legL=(.14, -.62, .66), legR=(.16, -.70, .50), toe=(20,), handL=(.74, -.35, .10), handR=(-.10, -.40, .88), rk=(1, .55, -.60, .55), face=(1, -.2, -.8, -.5), elbowR=(.9, .2, .5), shrug=(1.8, 5.4))
    land = P_(fold, at=(0, 0, 0), hips=(.0, .440, -.02), pelvis=(16, 26, 0), chest=(34, 44, 0), head=(4, -10, 0), footL=(1, .17, 0, .10, 14, 6), footR=(1, -.19, 0, .02, -14, 8), handL=(.86, -.30, .15), handR=(-.34, -.26, .88), rk=(1, .90, -.10, -.42), face=(.5, -.3, -.9, 0), elbowR=(1, .1, .5), knee=(.45, 0, 1), shrug=(0, 0))
    rise = P_(RDY, hips=(.0, .545, -.02), chest=(8, 20, 0), join=(0, .185), handR=(.05, -.50, .68), rk=(1, .66, .30, .60), handL=(.45, -.45, .55), footL=(1, .20, 0, .08, 14, 6), footR=(1, -.21, 0, .04, -14, 6))
    c = tclip(1.5, [(0, RDY), (.13, a), (.27, load), (.355, off), (.50, bow), (.62, hit), (.675, snap), (.755, fold), (.955, land), (1.20, rise), (1.5, RDY)], hit=.62, off=.355, land=.955, tracks=dict(
        at=[(t, (0, 0 if t <= .355 or t >= .955 else 3.92 * (t - .355) * (.955 - t) / .36, .02 * min(1, max(0, (t - .355) * 4)) * (t < .955))) for t in sorted({0, .355, .955, 1.5, *np.linspace(.355, .955, 11).round(4)})],
        footL=[(0, RDY['footL']), (.05, (1, .235, 0, .06, 12, 14)), (.12, (AIR_, .17, .05, .10, -16, 20)), (.19, (1, .09, 0, .12, -40, 8)), (.27, (1, .09, 0, .12, -44, 6)), (.355, (1, .09, 0, .12, -40, 60)), (.40, (0, .09, .2, .1, -36, 60)), (.88, (0, .16, .08, .10, 10, 24)), (.95, (1, .17, 0, .10, 14, 10)), (1.0, (1, .17, 0, .10, 14, 0)), (1.24, (1, .17, 0, .10, 14, 8)), (1.33, (AIR_, .21, .035, .08, 15, 16)), (1.42, (1, .235, 0, .06, 16, 14)), (1.5, RDY['footL'])],
        footR=[(0, RDY['footR']), (.03, (1, -.235, 0, .06, -20, 20)), (.10, (AIR_, -.19, .06, -.06, -50, 24)), (.16, (1, -.11, 0, -.16, -74, 8)), (.27, (1, -.11, 0, -.16, -78, 10)), (.355, (1, -.10, 0, -.16, -70, 60)), (.40, (0, -.1, .2, -.1, -60, 60)), (.90, (0, -.18, .08, .02, -10, 24)), (.965, (1, -.19, 0, .02, -14, 10)), (1.02, (1, -.19, 0, .02, -14, 0)), (1.08, (1, -.19, 0, .02, -14, 4)), (1.17, (AIR_, -.21, .035, .04, -15, 16)), (1.26, (1, -.235, 0, .06, -16, 12)), (1.5, RDY['footR'])],
        pelvis=[(0, RDY['pelvis']), (.13, (-40, 2, 0)), (.27, (-66, 6, -3)), (.355, (-52, -8, -4)), (.45, (-30, -14, -4)), (.55, (-4, -8, -5)), (.62, (10, 4, -5)), (.755, (26, 26, -3)), (.955, (16, 26, 0)), (1.2, (0, 14, 0)), (1.5, RDY['pelvis'])]))
    return c


def dive(s):
    """head first through the air: s = +1 to his left (back of the hand), -1 to his right (palm). The right arm with the racket is always the long one"""
    m = lambda **k: {n: ((v[0] * s, *v[1:]) if n in ('hips', 'at') else (v[0] * s, v[1], v[2] * s)) for n, v in k.items()}; A_, B_ = ('L', 'R') if s > 0 else ('R', 'L'); fs = lambda on, x, y, z, yaw, p: (on, s * x, y, z, s * yaw, p)
    leg = lambda near, far: {'leg' + A_: near, 'leg' + B_: far}; arm = dict(handR=(.58, .82, .16), rk=(1, -.10 * 1, .98, .14), face=(1, 1, 0, .1), elbowR=(1, .1, .2), curlR=GRIP['curlR'], join=(0, .185), shrug=(7.2, 18)); fly = dict(footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), knee=(.35, 0, 1), curlL=OPEN)
    load = P_(RDY, **m(hips=(.10, .43, -.02), pelvis=(26, 16, -8), chest=(36, 30, -12), head=(40, 0, -4)), **{'foot' + A_: fs(1, .285, 0, .06, 44, 4), 'foot' + B_: fs(1, -.235, 0, .06, 10, 30)}, handR=(.20, -.30, .70) if s < 0 else (-.20, -.30, .74), rk=(1, -.5, .6, .4) if s < 0 else (1, .5, .6, .4), join=(0, .185), handL=(.6, -.2, .5), curlL=OPEN)
    push = P_(load, **m(turn=(44, 34, 0), hips=(.24, .52, .0), pelvis=(16, 6, -4), chest=(20, 4, -6), head=(18, -18, 0)), **{'foot' + A_: fs(1, .285, 0, .06, 56, 52), 'foot' + B_: fs(0, -.2, .1, .0, 10, 40), 'leg' + B_: (.10, -.86, -.30)}, handR=(.52, .48, .70), rk=(1, -.2 * -s, .85, .5), elbowR=(1, .1, .2), handL=(.75, .1, .4), shrug=(0, 10.8), toe=(40,))
    air = P_(push, **fly, **m(turn=(80, 66, 0), hips=(.35, .66, .0), pelvis=(4, -6, 0), chest=(4, -14, 0), head=(4, -40, 0)), **leg((.08, -.90, -.22), (.12, -.74, -.46)), **{k: v for k, v in arm.items() if k != 'curlR'}, handL=(.95, .15, .05), toe=(50,))
    hit = P_(air, **m(turn=(90, 84, 0), hips=(.40, .43, .0), pelvis=(0, -6, 0), chest=(0, -16, 0), head=(0, -52, 0)), **leg((.10, -.95, -.18), (.12, -.88, -.34)), handL=(.90, -.25, -.10), toe=(55,))
    down = P_(hit, **m(turn=(90, 92, 0), hips=(.40, .16, .0), pelvis=(0, -4, 0), chest=(0, -14, 0), head=(0, -58, 0)), low=(1, 0), **leg((.14, -.88, -.30), (.16, -.80, -.44)), handR=(.50, .86, .14), handL=(.80, .45, .40), rk=(1, -.04, .985, -.03), face=(1, .25, 0, 1))
    lie = P_(down, **m(turn=(90, 90, 0), hips=(.38, .15, .0), pelvis=(0, -2, 0), chest=(0, -8, 0), head=(0, -46, 0)), **leg((.16, -.96, -.06), (.18, -.94, -.10)), toe=(60,))
    look = P_(lie, **m(turn=(88, 84, 0), hips=(.35, .17, .0), chest=(-4, -20, 0), head=(-14, -62, 4)), handL=(.60, .25, .75), handR=(.52, .70, .40), rk=(1, .05, .985, -.05), face=(1, .3, 0, 1))
    knees = P_(KNEEL, **{'toe' + A_: (24,)}, **m(turn=(36, 14, 0), hips=(.17, .31, .0), pelvis=(0, 6, 0), chest=(-8, 10, 0), head=(-20, -10, 0)), handL=(.55, -.45, .60), handR=(.55, -.50, .55), rk=(1, -.25, .34, .90), face=(0, 0, 0, 1), elbow=(1, -.3, -.3), low=(1, 0), curlL=(.25, .2), **GRIP, join=(0, .185))
    half = P_(knees, **m(turn=(18, 6, 0), hips=(.07, .40, .0), chest=(0, 22, 0), head=(-6, -10, 0)), low=(0, 0), **{'foot' + A_: fs(1, .235, 0, .07, 16, 0), 'foot' + B_: fs(0, -.2, .02, -.05, -10, 60), 'leg' + B_: (.14, -.66, -.44), 'toe' + B_: (30,)}, knee=(.40, 0, 1), handR=(.32, -.36, .74), rk=(1, .30, .44, .80), handL=(.45, -.60, .55))
    out_ = P_(blend(knees, half, .40), low=(1, 0), **{'leg' + A_: (.62, -.34, .04), 'knee' + A_: (1., .1, .35), 'toe' + A_: (10,), 'leg' + B_: (.16, -.40, -.42)}); front = P_(blend(knees, half, .72), low=(.4, 0), **{'leg' + A_: (.42, -.52, .42), 'knee' + A_: (.7, .1, 1), 'toe' + A_: (4,)})      # (the front leg comes round the outside)
    end = P_(RDY, hips=(.0, .50, -.03), **{'foot' + A_: fs(1, .235, 0, .08, 16, 6), 'foot' + B_: fs(1, -.235, 0, .06, -16, 14)}, join=(0, .185), handL=(.2, -.42, .75))
    return tclip(1.7, [(0, RDY), (.08, load), (.15, push), (.28, air), (.45, hit), (.58, down), (.76, lie), (.94, look), (1.14, knees), (1.25, out_), (1.35, front), (1.46, half), (1.58, end), (1.7, RDY)], hit=.45, off=.17, land=.57, lies=1, tracks={'foot' + A_: [(0, RDY['foot' + A_]), (.08, fs(1, .285, 0, .06, 44, 4)), (.15, fs(1, .285, 0, .06, 56, 52)), (.19, fs(.9, .29, .03, .06, 58, 62)), (.25, fs(0, .3, .1, .05, 60, 62)), (1.22, fs(0, .27, .09, .06, 20, 26)), (1.35, fs(.55, .25, .05, .07, 18, 18)), (1.45, fs(1, .235, 0, .07, 16, 2)), (1.7, fs(1, .235, 0, .06, 16, 14))]})


# not this time, and joy -----------------------------------------------------------------------------------------------------------------------
def miss():
    """a big swing that meets nothing: it pulls him once round, he sits down, stars round his head, up again"""
    back_ = P_(RDY, hips=(-.05, .49, -.03), pelvis=(-34, 8, 3), chest=(-70, 12, 5), head=(-14, 0, 0), handR=(.82, .0, .40), rk=(1, -.45, .80, -.30), join=(0, .185), handL=(.4, -.1, .8), elbowR=(.9, .2, -.5), curlL=OPEN)
    sw = P_(back_, hips=(.03, .57, .03), pelvis=(20, 2, -3), chest=(24, 4, -2), head=(4, 6, 2), handR=(.80, -.10, .56), rk=(1, -.50, .10, .86), face=(1, .8, .1, .4), footR=(1, -.235, 0, .0, -10, 50), handL=(.8, -.2, .1))
    sp = lambda yaw, ps, **k: P_(RDY, turn=(yaw, 0, ps), hips=(.05, .62, .02), low=(1, 0), footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), legL=(.02, -.99, .02), legR=(.26, -.72, .10), toeL=(34,), toeR=(30,), pelvis=(10, 0, 0), chest=(24, 2, 0), head=(34, 4, 0), handR=(.98, .10, .22), rk=(1, -.96, .12, -.25), face=(.5, 0, .1, 1), handL=(.95, .12, .15), elbow=(.6, -.5, -.6), join=(0, .185), curlL=OPEN, **k)
    st = P_(SIT, turn=(360, 0, 0), hips=(.0, .13, -.10), chest=(0, 12, 0), head=(0, 12, 0), handL=(.72, -.62, -.18), handR=(.84, -.40, .16), rk=(1, -.55, .10, .82), curlL=OPEN, **GRIP); dz = [(1.02 + .10 * i, P_(st, chest=(a * .3, 11, b * .3), head=(a, 8 - 3 * i, b))) for i, (a, b) in enumerate(((16, 12), (0, -14), (-17, 8), (6, 14), (12, -8)))]
    plop = P_(SIT, turn=(352, 6, 0), hips=(.02, .34, -.08), low=(0, 0), chest=(0, 30, 0), head=(10, 8, 0), leg=(.26, -.50, .62), handL=(.85, .10, .20), handR=(.90, .10, .20), rk=(1, -.75, .40, .50), curlL=OPEN, **GRIP)
    up = P_(RDY, turn=(360, 0, 0), hips=(.0, .30, -.06), pelvis=(0, 26, 0), chest=(0, 46, 0), head=(0, 0, 0), footL=(1, .20, 0, .10, 14, 2), footR=(1, -.20, 0, .10, -14, 2), handL=(.45, -.55, .62), handR=(.30, -.60, .62), rk=(1, .35, .30, .88), join=(0, .185))
    return tclip(1.8, [(0, RDY), (.13, back_), (.27, sw), (.36, sp(62, -6)), (.52, sp(180, -8)), (.68, sp(292, -5)), (.80, plop), (.90, P_(st, low=(1, 0), hips=(0, .13, -.10), leg=(.34, .30, .84))), *dz, (1.56, P_(st, chest=(0, 24, 0), head=(0, 6, 0), leg=(.26, -.30, .66), hand=(.60, -.60, .40), rk=(1, -.10, .26, .96))), (1.66, up), (1.8, P_(RDY, turn=(360, 0, 0)))], lies=1, still=.27)


def late():
    """the ball is through: up, looks after it over his right shoulder, then a shrug with the open hand"""
    st = P_(STAND, hips=(0, .575, 0), foot=(1, .235, 0, .06, 16, 2), join=(0, .185), handR=(.56, -.76, .24), rk=(1, -.24, -.54, .80), curlL=(.3, .25), **GRIP)
    see = P_(st, hips=(-.02, .582, .0), pelvis=(-26, 0, 0), chest=(-58, 2, 2), head=(-112, -6, 4), footL=(1, .235, 0, .06, 4, 14), handL=(.60, -.55, .45))
    ask = P_(st, hips=(.012, .578, .0), pelvis=(-6, 2, -2), chest=(-10, -2, -3), head=(-14, 8, -10), handL=(.78, -.34, .52), elbowL=(.6, -.8, -.2), palmL=(1, .15, 1, .25), curlL=(.12, .10), handR=(.66, -.62, .30), shrug=(24, 20))
    low = P_(ask, hips=(.012, .568, .0), handL=(.72, -.48, .50), shrug=(8, 6), head=(-10, 5, -6))
    return tclip(1.4, [(0, RDY), (.13, P_(blend(RDY, see, .55), handR=(.62, -.52, .46), rk=(1, -.42, .10, .90), join=(0, .185))), (.27, see), (.50, P_(see, head=(-116, 0, 2), hips=(-.02, .578, 0))), (.70, low), (.84, ask), (1.02, P_(ask, head=(-10, 6, -12), handL=(.80, -.32, .50))), (1.18, low), (1.4, RDY)], fps=60)


def stand():
    """menu: at ease, the racket over his right shoulder, the left hand on his hip; he looks round a little"""
    k = []
    for i in range(13):
        a = TAU * i / 12; s, b = np.sin(a), np.sin(2 * a)
        k.append((2.8 * i / 12, P_(STAND, hips=(.030 + .012 * s, .598 + .005 * b, 0), pelvis=(4, 1, 4 + 1.5 * s), foot=(1, .185, 0, .03, 14, 2), chest=(4 - 2 * s, 2 + 1.6 * b, -5 - 1.5 * s), head=(9 * np.sin(a - .6), -5 - 1.5 * b, 4 + 2 * s), join=(0, .185),
                                      handR=(.74, -.40 + .012 * b, .46), rk=(1, -.50, .74 + .02 * s, -.45), face=(1, .5, 0, 1), elbowR=(.7, -.7, .1), handL=(.60, -.60, .07), elbowL=(1., .1, -.5), curlL=(.6, .5), shrug=(3 + 2 * b, 3 + 2 * b), **GRIP)))
    return tclip(2.8, k, True)


def fist():
    """a short "yes!" with the left fist"""
    w = P_(RDY, join=(0, .185), curlL=(1., 1.), hips=(.02, .475, .0), pelvis=(-10, 16, 0), chest=(-16, 30, -4), head=(0, 6, 0), handL=(.55, -.35, .62), handR=(.80, -.50, .24), rk=(1, -.60, .10, .78), elbowL=(.9, -.5, -.1), palmL=(1, 0, .2, -1))
    y = P_(w, hips=(.0, .600, .0), pelvis=(12, 0, 0), chest=(22, -4, 5), head=(6, -14, 5), handL=(.80, .62, .28), handR=(.86, -.48, .10), rk=(1, -.76, .30, .56), elbowL=(1, -.6, -.1), footL=(1, .235, 0, .06, 16, 0), footR=(1, -.235, 0, .06, -16, 8), shrug=(14.4, 0))
    return tclip(1., [(0, RDY), (.14, w), (.28, y), (.40, P_(y, hips=(0, .565, 0), handL=(.80, .14, .44), chest=(14, 10, 3), head=(2, 0, 3))), (.52, P_(y, hips=(0, .598, 0), handL=(.80, .66, .26))), (.72, P_(y, hips=(0, .588, 0))), (1., RDY)], tracks=dict(join=[(0, (1, .185)), (.05, (0, .185)), (.86, (0, .185)), (1., (1, .185))], curlL=[(0, RDY['curlL']), (.10, (1, 1)), (.80, (1, 1)), (1., RDY['curlL'])]))


def win():
    """jumps twice, the racket high; the second time he pulls his knees up"""
    st = P_(STAND, foot=(1, .17, 0, .04, 12, 0), join=(0, .185), handR=(.62, .62, .30), rk=(1, -.22, .95, .10), handL=(.70, .25, .50), curlL=(1., 1.), palmL=(1, 0, .2, -1), elbowR=(1, -.1, .2), elbowL=(1, -.3, 0), head=(0, -10, 0), **GRIP)
    lo = P_(st, hips=(0, .465, -.03), pelvis=(0, 16, 0), chest=(0, 26, 0), head=(0, -4, 0), handR=(.80, .10, .45), rk=(1, -.45, .80, .35), handL=(.80, -.40, .30), footL=(1, .17, 0, .04, 12, 6), footR=(1, -.17, 0, .04, -12, 6))
    to = P_(st, hips=(0, .655, .01), chest=(0, -6, 0), head=(0, -18, 0), handR=(.64, .80, .20), rk=(1, -.16, .97, .06), handL=(.55, .70, .40), footL=(1, .17, 0, .04, 12, 62), footR=(1, -.17, 0, .04, -12, 62), shrug=(14.4, 18))
    fl = lambda y, l, r, yaw, **k: P_(to, at=(0, y, 0), hips=(0, .64, 0), pelvis=(yaw, 0, 0), chest=(yaw * 1.4, -8, 0), footL=(0, .17, .2, 0, 12, 40), footR=(0, -.17, .2, 0, -12, 40), legL=l, legR=r, toe=(40,), handR=(.76, .72, .18), **k)
    tw = lambda x, h: P_(st, hips=(x, .590, 0), pelvis=(0, 0, 220 * x), chest=(-300 * x, 2, -260 * x), head=(0, -10, 200 * x), handR=(.78, .60 + h, .25), rk=(1, -.15 + 6 * x, .96, .10), handL=(.72, .10 + h, .45))
    K_ = [(0, st), (.14, lo), (.27, to), (.345, fl(.36, (.10, -.70, -.46), (.16, -.72, .40), 7)), (.42, fl(.36, (.10, -.56, -.60), (.16, -.62, .56), 10)), (.505, fl(.36, (.10, -.74, -.40), (.16, -.78, .30), 8)), (.57, P_(to, handR=(.55, .75, .25))), (.70, lo), (.84, to), (.925, fl(.46, (.28, -.54, .38), (.28, -.54, .38), -5, knee=(.7, 0, 1))), (1.02, fl(.46, (.34, -.34, .48), (.34, -.34, .48), -8, knee=(.7, 0, 1))), (1.12, fl(.46, (.28, -.58, .36), (.28, -.58, .36), -6, knee=(.7, 0, 1))), (1.20, P_(to, handR=(.55, .75, .25))), (1.33, P_(lo, hips=(0, .49, -.02))), (1.52, tw(.035, .0)), (1.70, tw(-.035, .08)), (1.88, tw(.035, .0)), (2.06, tw(-.02, .05))]
    ft = lambda s_: [(0, (1, s_ * .17, 0, .04, s_ * 12, 0)), (.14, (1, s_ * .17, 0, .04, s_ * 12, 6)), (.27, (1, s_ * .17, 0, .04, s_ * 12, 62)), (.31, (0, s_ * .17, .1, .02, s_ * 12, 60)), (.53, (0, s_ * .17, .08, .02, s_ * 12, 50)), (.575, (1, s_ * .17, 0, .04, s_ * 12, 40)), (.65, (1, s_ * .17, 0, .04, s_ * 12, 4)), (.72, (1, s_ * .17, 0, .04, s_ * 12, 6)), (.84, (1, s_ * .17, 0, .04, s_ * 12, 62)), (.88, (0, s_ * .17, .1, .02, s_ * 12, 60)), (1.16, (0, s_ * .17, .08, .02, s_ * 12, 50)), (1.205, (1, s_ * .17, 0, .04, s_ * 12, 40)), (1.28, (1, s_ * .17, 0, .04, s_ * 12, 4)), (1.52, (1, s_ * .17, 0, .04, s_ * 12, 14 if s_ < 0 else 0)), (1.70, (1, s_ * .17, 0, .04, s_ * 12, 14 if s_ > 0 else 0)), (1.88, (1, s_ * .17, 0, .04, s_ * 12, 14 if s_ < 0 else 0)), (2.06, (1, s_ * .17, 0, .04, s_ * 12, 8 if s_ > 0 else 0))]
    hop = lambda t, a, b, h: 4 * h * (t - a) * (b - t) / (b - a) ** 2 if a < t < b else 0.
    return tclip(2.2, K_, True, fps=60, tracks=dict(footL=ft(1), footR=ft(-1), at=[(t, (0, hop(t, .275, .575, .36) + hop(t, .845, 1.205, .46), 0)) for t in sorted({0, *np.linspace(.275, .575, 9).round(4), *np.linspace(.845, 1.205, 9).round(4), 2.19})]))


def sad():
    """head down, the racket hangs; a deep sigh in the middle, he shakes his head a little"""
    st = P_(STAND, hips=(.012, .578, -.01), pelvis=(0, 2, 2), chest=(0, 22, -1), head=(0, 36, 0), footL=(1, .13, 0, .06, 14, 0), footR=(1, -.13, 0, .03, -10, 0), join=(0, .185), handR=(.38, -.92, .14), handL=(.44, -.89, .15), rk=(1, -.30, -.50, .81), elbow=(.9, -.2, -.6), curlL=(.25, .2), kneeL=(.2, 0, 1), kneeR=(-.1, 0, 1), **GRIP); st = P_(st, curlR=GRIP['curlR'])
    return tclip(2.2, [(0, st), (.30, P_(st, hips=(.016, .586, -.01), chest=(-2, 14, -1), head=(-10, 30, 0), shrug=(12, 12))), (.55, P_(st, hips=(.018, .588, -.01), chest=(-2, 12, -1), head=(-4, 28, 0), shrug=(14, 14))), (.95, P_(st, hips=(.012, .570, -.01), chest=(0, 25, -1), head=(0, 41, 2), shrug=(-4, -4))),
        (1.22, P_(st, hips=(.008, .572, -.01), chest=(1, 25, -1), head=(12, 40, 2), shrug=(-3, -3))), (1.48, P_(st, hips=(.008, .573, -.01), chest=(0, 25, -1), head=(-12, 40, 1), shrug=(-3, -3))), (1.74, P_(st, hips=(.010, .575, -.01), head=(8, 38, 0), shrug=(-2, -2)))], True)


CLIPS = {}
def make(*names):
    for n in names: CLIPS[n] = globals()[n]()


dive_L, dive_R = (lambda: dive(1)), (lambda: dive(-1))
make('ready', 'side_L', 'side_R', 'run', 'aim_fore', 'aim_back', 'fore', 'back', 'bounce', 'serve', 'smash', 'dive_L', 'dive_R', 'miss', 'late', 'fist', 'win', 'sad', 'stand')


def info(A, C): return dict(grip=A.rack_local(), sweet=SWEET)
