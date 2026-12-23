"""Foxino's moves for PENALTIES (lengths and contact times: allgames/penalties/SIZES.md). Metres of the game, he looks along +z, the ball is .20 thick (radius)."""
from fm_pose import *
R_ = .20; AIR = .97                                                                              # (a foot with weight .97 is led to its place but does not hold the hips)

# ---------------------------------------------------------------- the shooter
STAND = P_(hips=(0, .605, .005), foot=(1, .125, 0, .05, 4, 0), pelvis=(0, 2, 0), chest=(0, 5, 0), head=(0, -4, 0), hand=(.62, -.72, .22), elbow=(.8, -.2, -.7), curl=.45, knee=(.22, 0, 1))


def p_ready(t):
    """on his toes, small steps from foot to foot, arms loose, looks at the goal"""
    a = TAU * t; s, c = np.sin(a), np.cos(a); L, R = max(0, s) ** 1.3, max(0, -s) ** 1.3; b = abs(s)
    return P_(STAND, hips=(-.030 * s, .598 + .012 * b, .0), pelvis=(4 * s, 5, 3.5 * s), chest=(-7 * s, 9, -3 * s), head=(2 * s, -7, 0), footL=(AIR, .115, .085 * L, .035 + .03 * L, 4, 14 + 26 * L), footR=(AIR, -.115, .085 * R, .035 + .03 * R, -4, 14 + 26 * R),
              handL=(.62, -.42 - .06 * s, .55 - .10 * s), handR=(.62, -.42 + .06 * s, .55 + .10 * s), elbow=(.8, -.35, -.6), curl=.6, shrug=(4 + 3 * b, 4 + 3 * b), wrist=(6 * c, 0))


V_RUN = 2.7
def stride(u, front=.19, back=-.27, st=.34, lift=.30, T=.52, v=V_RUN, x=.105):
    """the foot in one round: on the ground it moves back exactly as fast as the ground (u 0 .. st), then swings through"""
    L_ = v * st * T; a = front; z1 = a - L_; k = [(0, (x, 0, a, -10)), (st * .30, (x, 0, a - .3 * L_, 0)), (st * .62, (x, 0, a - .62 * L_, 12)), (st, (x, .006, z1, 46)), (st + .12, (x, .15, z1 - .06, 82)), (.62, (x * 1.15, lift, -.12, 88)), (.80, (x * 1.12, .22, .20, 30)), (.93, (x, .085, .265, -10)), (1., (x, 0, a, -10))]
    if u % 1 < st: q = round_([(a_, np.array(b_, float)) for a_, b_ in k], u % 1, 1.); q[2] = a - v * T * (u % 1); return q
    return round_([(a_, np.array(b_, float)) for a_, b_ in k], u % 1, 1.)


def p_run(t, T=.52, lean=13, arm=1., v=V_RUN):
    u = t / T; a = TAU * u; s, c = np.sin(a + .55), np.cos(a + .55); L, R = stride(u, v=v, T=T), stride(u + .5, v=v, T=T); up = np.cos(2 * (a - TAU * .17) * 1.0)
    return P_(STAND, hips=(.012 * c, .588 - .026 * up, .0), pelvis=(-13 * c, lean * .5, 4 * np.cos(a - .9)), chest=(20 * c * arm, lean, -3 * np.cos(a - .9)), head=(-3 * c, -2, 0), footL=(AIR, L[0], L[1], L[2], 0, L[3]), footR=(AIR, -R[0], R[1], R[2], 0, R[3]), knee=(.10, 0, 1),
              handL=(.55 - .1 * c, -.42 + .30 * max(-c, 0), .28 - .62 * c * arm), handR=(.55 + .1 * c, -.42 + .30 * max(c, 0), .28 + .62 * c * arm), elbow=(.75, -.35, -.75), curl=.75, shrug=(5, 5))


def shot(kind='kick'):
    """the last long step, plant beside the ball, hip turn, contact at .26, high follow-through, a hop on the left foot, stands. Root stands still from .12 on"""
    c = dict(kick=0, chip=1, curl=2)[kind]; pick = lambda *v: v[c]
    base = P_(STAND, elbow=(.8, -.1, -.7), curl=.5)
    k = [(0, P_(base, hips=(0, .615, -.27), pelvis=(-18, 6, 0), chest=(16, 8, 0), head=(0, 6, 0), footL=(AIR, .115, .13, .02, 2, -20), footR=(AIR, -.09, .12, -.68, 0, 70), handL=(.72, -.05, -.45), handR=(.62, -.40, .52))),
         (.12, P_(base, hips=(.025, .580, -.19), pelvis=(-36, 8, -9), chest=pick((-34, -13, -12), (-22, -14, -8), (-46, -8, -17)), head=(2, 20, -6), footL=(1, .155, 0, 0, 4, -7), footR=(AIR, -.15, .40, -.60, -14, 98), handL=(.86, .42, -.52), handR=(.62, -.42, .50))),
         (.175, P_(base, hips=(.035, .572, -.115), pelvis=(-24, 0, -11), chest=pick((-30, -9, -16), (-18, -12, -10), (-40, -3, -22)), head=(3, 30, -6), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.17, .42, -.50, -14, 104), handL=(.90, .46, -.42), handR=(.70, -.42, .30))),
         (.22, P_(base, hips=(.045, .578, -.060), pelvis=(-6, -3, -13), chest=pick((-9, 9, -15), (-8, -6, -10), (-18, 8, -21)), head=(2, 33, -7), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.12, pick(.15, .10, .13), -.16, pick(-6, -4, -40), pick(66, 52, 48)), handL=(.95, .36, .06), handR=(.80, -.30, .0))),
         (.26, P_(base, hips=(.050, .590, -.015), pelvis=pick((14, -5, -13), (8, -12, -9), (22, -4, -18)), chest=pick((2, 15, -15), (-2, -7, -9), (2, 12, -22)), head=(1, 33, -7), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.075, pick(.075, .045, .06), pick(.165, .165, .15), pick(-4, -3, -52), pick(36, 14, 14)), handL=(.80, .12, .50), handR=(.86, -.12, -.28)))]
    if kind == 'kick': k += [
         (.32, P_(base, hips=(.055, .615, .035), pelvis=(30, -8, -11), chest=(10, 15, -12), head=(-2, 20, -5), footL=(1, .155, 0, 0, 4, 8), footR=(AIR, -.02, .34, .43, 4, -8), handL=(.45, .10, .80), handR=(.88, .02, -.44))),
         (.42, P_(base, hips=(.060, .665, .095), pelvis=(40, -12, -7), chest=(6, -2, -10), head=(-3, 2, -5), footL=(AIR, .150, .035, .035, 6, 50), footR=(AIR, .045, .82, .44, 12, -46), handL=(.25, .02, .88), handR=(.86, .16, -.50))),
         (.50, P_(base, hips=(.055, .690, .145), pelvis=(34, -6, -5), chest=(6, 4, -8), head=(-3, -2, -3), footL=(AIR, .135, .115, .115, 6, 42), footR=(AIR, .03, .70, .56, 10, -34), handL=(.40, -.05, .80), handR=(.86, .14, -.42))),
         (.60, P_(base, hips=(.045, .592, .190), pelvis=(18, 6, -5), chest=(6, 14, -4), head=(0, -6, 0), footL=(1, .125, 0, .200, 5, 0), footR=(AIR, -.06, .26, .52, 2, -6), handL=(.68, -.22, .52), handR=(.84, -.02, -.18))),
         (.74, P_(base, hips=(.010, .560, .225), pelvis=(4, 8, 0), chest=(2, 13, 0), head=(0, -7, 0), footL=(1, .125, 0, .200, 5, 0), footR=(1, -.125, 0, .34, -4, 0), hand=(.76, -.42, .34))),
         (.92, P_(STAND, hips=(0, .598, .245), footL=(1, .125, 0, .200, 5, 0), footR=(1, -.125, 0, .34, -4, 0), chest=(0, 7, 0), head=(0, -8, 0), hand=(.66, -.66, .30))),
         (1.1, P_(STAND, hips=(0, .606, .250), footL=(1, .125, 0, .200, 5, 0), footR=(1, -.125, 0, .34, -4, 0), head=(0, -8, 0)))]
    if kind == 'chip': k += [                                                                    # the foot digs under the ball and stops high in front, he leans back and looks after it
         (.32, P_(base, hips=(.055, .600, .010), pelvis=(16, -14, -8), chest=(2, -10, -8), head=(0, 18, -4), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.05, .22, .36, 0, -22), handL=(.70, .22, .62), handR=(.88, .10, -.20))),
         (.42, P_(base, hips=(.055, .612, .020), pelvis=(18, -16, -7), chest=(2, -14, -7), head=(0, -4, -3), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.04, .40, .43, 2, -40), handL=(.76, .34, .48), handR=(.88, .26, -.05))),
         (.58, P_(base, hips=(.050, .606, .020), pelvis=(12, -10, -6), chest=(2, -10, -5), head=(0, -14, -2), footL=(1, .155, 0, 0, 4, 0), footR=(AIR, -.06, .26, .36, 0, -20), handL=(.80, .22, .40), handR=(.86, .18, .10))),
         (.76, P_(base, hips=(.020, .585, .060), pelvis=(3, 3, -1), chest=(0, 4, -1), head=(0, -12, 0), footL=(1, .155, 0, 0, 4, 0), footR=(1, -.115, 0, .17, -4, 0), hand=(.80, -.25, .38))),
         (.94, P_(STAND, hips=(.012, .602, .080), footL=(1, .155, 0, 0, 4, 0), footR=(1, -.115, 0, .17, -4, 0), head=(0, -10, 0), hand=(.68, -.60, .32))),
         (1.1, P_(STAND, hips=(.012, .606, .082), footL=(1, .155, 0, 0, 4, 0), footR=(1, -.115, 0, .17, -4, 0), head=(0, -9, 0)))]
    if kind == 'curl': k += [                                                                    # the inside of the foot, then the leg swings across to his left and the body turns after it
         (.32, P_(base, hips=(.055, .606, .030), pelvis=(38, -6, -15), chest=(16, 12, -18), head=(-2, 20, -6), footL=(1, .155, 0, 0, 8, 6), footR=(AIR, .05, .28, .38, -30, 0), handL=(.62, .16, .72), handR=(.90, .05, -.40))),
         (.42, P_(base, hips=(.060, .640, .070), pelvis=(54, -8, -10), chest=(26, 8, -12), head=(-4, 2, -4), footL=(1, .155, 0, 0, 16, 26), footR=(AIR, .20, .52, .43, 10, -26), handL=(.55, .05, .74), handR=(.90, .20, -.42))),
         (.54, P_(base, hips=(.055, .640, .090), pelvis=(50, -3, -7), chest=(24, 9, -8), head=(-6, -4, -2), footL=(1, .155, 0, 0, 20, 22), footR=(AIR, .22, .36, .42, 16, -14), handL=(.62, -.05, .62), handR=(.90, .12, -.30))),
         (.72, P_(base, hips=(.050, .580, .110), pelvis=(26, 6, -1), chest=(10, 11, -2), head=(-3, -7, 0), footL=(1, .155, 0, 0, 12, 0), footR=(1, -.06, 0, .245, 6, 0), hand=(.80, -.32, .36))),
         (.92, P_(STAND, hips=(.045, .600, .115), pelvis=(12, 3, 0), chest=(4, 7, 0), footL=(1, .155, 0, 0, 12, 0), footR=(1, -.06, 0, .245, 6, 0), head=(-1, -9, 0), hand=(.68, -.62, .30))),
         (1.1, P_(STAND, hips=(.045, .606, .118), pelvis=(10, 2, 0), chest=(3, 5, 0), footL=(1, .155, 0, 0, 12, 0), footR=(1, -.06, 0, .245, 6, 0), head=(0, -9, 0)))]
    return clip(1.1, k, hit=.26, still=.12)


# ---------------------------------------------------------------- the keeper
KSET = P_(hips=(0, .455, -.03), foot=(1, .255, 0, .03, 14, 0), pelvis=(0, 20, 0), chest=(0, 26, 0), head=(0, -10, 0), hand=(.80, -.42, .52), elbow=(.9, -.3, -.5), palm=(1, .1, .15, 1), wrist=(-12, 0), curl=.10, knee=(.55, 0, 1), shrug=(4, 4))


def k_ready(t, T=.9):
    a = TAU * t / T; b = abs(np.sin(a)); s = np.sin(a)
    return add(KSET, hips=(.022 * s, .030 * b, 0), footL=(0, 0, 0, 0, 0, 13 * b), footR=(0, 0, 0, 0, 0, 13 * b), chest=(0, -2 * b, -1.5 * s), handL=(.02 * s, .10 * b, 0), handR=(-.02 * s, .10 * b, 0), wristL=(-5 * b, 0), wristR=(-5 * b, 0))


def ball_at(p, c, ax=(1, 0, 0), up=(0, 0, 0), w=1.):
    """he has the ball, its middle at c, both palms on it; ax = the line through both hands, up = shifts the hands on the ball (under it, behind it)"""
    ax = unit(ax); u = np.array(up, float); return P_(p, ball=(w, *c), grabL=(w, *unit(ax + u)), grabR=(w, *unit(u - ax)))


def dive(high=True):
    """to his LEFT: one step of load, push with the left leg, both hands to the ball, flat in the air, lands on his side, pulls the ball in, comes up on his knees. Contact .40 / .36"""
    h = high; tc = .40 if h else .36
    air = P_(KSET, footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), curl=.05, wrist=(0, 0))
    B1 = np.array((.95, 1.19, .31)) if h else np.array((1.00, .23, .34))                          # the ball when he gets it
    k = [(0, KSET), (.10, P_(KSET, hips=(.10, .405, -.02), pelvis=(6, 22, -10), chest=(10, 26, -20), head=(14, -8, -2), footL=(1, .275, 0, .03, 24, 0), footR=(1, -.255, 0, .03, -8, 16), handL=(.80, -.55, .45), handR=(.45, -.45, .75)))]
    if h: k += [(.18, P_(KSET, turn=(0, 0, -20), hips=(.24, .50, 0), pelvis=(4, 10, -8), chest=(6, 8, -22), head=(20, -6, 0), footL=(1, .285, 0, .03, 30, 22), footR=(AIR, -.20, .06, -.02, 0, 50), elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.65, .30, .60), handR=(-.02, .15, .96), curl=.05, wrist=(0, 0))),
                (.27, P_(air, turn=(0, 0, -46), hips=(.40, .70, 0), pelvis=(4, 0, -6), chest=(6, -4, -14), head=(22, -10, 6), legL=(.05, -.95, -.10), legR=(.06, -.76, .24), toe=45, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.55, .55, .66), handR=(-.02, .36, 1.0))),
                (.40, ball_at(P_(air, turn=(0, 0, -72), hips=(.46, .80, 0), pelvis=(2, -6, -4), chest=(4, -8, -8), head=(16, -10, -12), legL=(.04, -.99, -.12), legR=(.10, -.56, .50), toe=55, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.30, .92, .18), handR=(-.10, .94, .22)), B1, (.45, -.80, .2), (-.60, -.1, -.10))),
                (.56, ball_at(P_(air, turn=(0, 0, -84), hips=(.46, .66, 0), pelvis=(2, -2, -2), chest=(4, -2, -6), head=(14, -6, -8), legL=(.06, -.96, -.18), legR=(.14, -.66, .36), toe=50, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.30, .92, .18), handR=(-.10, .94, .22)), (.94, .96, .36), (.35, -.90, .1), (-.55, 0, -.2)))]
    else: k += [(.17, P_(KSET, turn=(0, 0, -34), hips=(.27, .41, 0), pelvis=(4, 14, -8), chest=(6, 14, -20), head=(20, -8, 0), footL=(1, .285, 0, .03, 34, 24), footR=(AIR, -.24, .03, -.02, 0, 44), elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.70, .30, .60), handR=(-.02, .10, .96), curl=.05, wrist=(0, 0))),
                (.25, P_(air, turn=(0, 0, -64), low=(1, .03), hips=(.40, .31, 0), pelvis=(4, 4, -4), chest=(6, 2, -10), head=(20, -10, 14), legL=(.10, -.90, .10), legR=(.30, -.68, .22), kneeR=(.9, -.1, .8), toe=45, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.50, .55, .68), handR=(-.02, .30, 1.0))),
                (.36, ball_at(P_(air, turn=(0, 0, -84), hips=(.46, .25, 0), pelvis=(2, -2, -2), chest=(4, -4, -4), head=(16, -12, 26), low=(1, .015), legL=(.10, -.96, .10), legR=(.34, -.50, .26), kneeR=(.9, -.1, .8), toe=55, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.30, .92, .18), handR=(-.10, .94, .22)), B1, (.10, -.98, 0), (-.5, 0, -.40))),
                (.50, ball_at(P_(air, turn=(0, 0, -89), hips=(.47, .20, 0), pelvis=(2, 0, 0), chest=(4, 0, 0), head=(14, -8, 24), low=(1, .0), legL=(.10, -.94, .16), legR=(.32, -.52, .30), kneeR=(.9, -.1, .8), toe=50, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.30, .92, .18), handR=(-.10, .94, .22)), (.96, .22, .36), (.10, -.98, 0), (-.5, 0, -.40)))]
    l = .20 if h else 0.                                                                         # (the high one comes down later)
    k += [(.60 + l, ball_at(P_(air, turn=(4, 0, -94), hips=(.46, .20, 0), pelvis=(2, 6, 2), chest=(4, 10, 4), head=(10, -2, 20), legL=(.10, -.82, .34), legR=(.24, -.74, .36) if h else (.32, -.54, .36), kneeR=(.25, .1, 1) if h else (.8, -.1, .9), toe=40, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.5, .6, .5), handR=(.2, .6, .6), low=(1, 0)), (.86, .23, .36), (.10, -.98, 0), (-.45, 0, -.45))),
          (.80 + l, ball_at(P_(air, turn=(8, 4, -93), hips=(.44, .20, 0), pelvis=(2, 14, 2), chest=(4, 26, 2), head=(6, 12, 10), legL=(.10, -.62, .52), legR=(.24, -.56, .56), toe=30, elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), handL=(.5, .3, .7), handR=(.3, .3, .7), low=(1, 0)), (.80, .22, .37), (.05, -.98, .05), (-.4, 0, -.4))),
          (1.10 + l * .6, ball_at(P_(air, turn=(4, 34, -52), hips=(.34, .28, -.02), pelvis=(0, 20, 0), chest=(0, 36, 0), head=(0, 6, 4), legL=(.22, -.50, .05), legR=(.24, -.50, .05), knee=(.4, -.2, 1), toe=50, elbowL=(.8, -.4, .1), elbowR=(.9, -.4, .1), low=(1, 0)), (.47, .27, .36), (.75, -.66, 0), (-.2, .1, -.4))),
          (1.42 + l * .3, ball_at(P_(KNEEL, hips=(.30, .30, -.04), chest=(0, 26, -4), head=(0, 4, 0)), (.30, .48, .31), (1, .1, 0), (0, -.15, -.35))),
          (1.80, HUG)]
    return clip(1.8, k, hit=tc, off=.27 if h else .22, land=.60 + l, lies=1)


KNEEL = P_(hips=(.28, .30, -.05), pelvis=(0, 6, 0), chest=(0, 12, 0), head=(0, -4, 0), legL=(.16, -.36, -.36), legR=(.16, -.36, -.36), footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), toe=62, knee=(.32, -.5, 1), hand=(.5, -.3, .8), elbow=(.9, -.4, -.3), curl=.12, low=(1, 0))
HUG = ball_at(P_(KNEEL), (.28, .50, .29), (1, 0, 0), (0, -.15, -.35))


# ---------------------------------------------------------------- the keeper with the ball, and beaten
UNDER = unit((.16, -.98, -.06))
def one_hand(p, c, w=1.):
    """the ball lies on his right palm, held up beside his head"""
    return P_(p, ball=(w, *c), grabR=(w, *UNDER), wayR=(w, -1, -.10, .20), grabL=(0, 0, 0, 0))


HIGH = (-.445, 1.20, .19)
HOLD = one_hand(P_(hips=(-.015, .605, .0), foot=(1, .155, 0, .04, 8, 0), pelvis=(0, 0, -3), chest=(-10, -7, -7), head=(4, -10, -7), handL=(.66, -.42, .40), elbowL=(.8, -.6, -.4), elbowR=(.9, -.5, -.1), palmR=(1, .15, 0, 1), curlL=1., curlR=.06, knee=(.3, 0, 1), shrug=(0, 14)), HIGH)


def hold(t, T=1.2):
    """stands with the ball up high, the other fist pumps twice"""
    a = TAU * t / T; b = .5 - .5 * np.cos(2 * a); s = np.sin(a); d = .035 * b; p = add(HOLD, hips=(.012 * s, -.035 * b, 0), chest=(0, 3 * b, 1.5 * s), head=(0, 3 * b, 2 * s), handL=(.14 * (1 - b), .44 * (1 - b), .06 * (1 - b)))
    return one_hand(p, np.array(HIGH) + [.012 * s, -d, 0])


def k_up():
    up = P_(KNEEL, footL=(1, .30, 0, .30, 8, 0), legR=(.16, -.40, -.42), hips=(.20, .37, -.02), chest=(-4, 20, 0), head=(0, -10, 0), knee=(.35, -.1, 1), low=(0, 0))
    one = ball_at(P_(up, footR=(AIR, -.02, .05, -.20, 0, 62)), (.21, .56, .30), (1, 0, 0), (0, -.15, -.35))
    return clip(1., [(0, HUG), (.05, P_(blend(HUG, one, .25), toeL=14, footL=(.25, .28, .14, .10, 8, -20))), (.11, P_(blend(HUG, one, .55), toeL=-10, footL=(.6, .30, .13, .24, 8, -26))), (.20, ball_at(P_(up, footR=(AIR, -.02, .05, -.20, 0, 62)), (.21, .56, .30), (1, 0, 0), (0, -.15, -.35))),
                     (.40, ball_at(P_(HOLD, hips=(.10, .52, .10), pelvis=(0, 10, 0), chest=(0, 16, 0), head=(0, -10, 0), footL=(1, .30, 0, .30, 8, 0), footR=(AIR, -.10, .09, .06, -4, 34), curl=.12), (.06, .72, .42), (1, .1, 0), (0, -.25, -.35))),
                     (.54, ball_at(P_(HOLD, hips=(.02, .60, .12), pelvis=(0, 0, 0), chest=(-4, 2, -2), head=(0, -8, 0), footL=(1, .30, 0, .30, 8, 0), footR=(1, -.12, 0, .14, -6, 0), curl=.12), (-.16, .97, .43), (.9, .3, -.1), (-.05, -.6, -.3))),
                     (.62, P_(one_hand(P_(HOLD, hips=(.02, .635, .16), footL=(1, .30, 0, .30, 8, 6), footR=(1, -.12, 0, .14, -6, 6), handL=(.74, -.12, .46)), (-.35, 1.125, .34)), grabR=(1, .20, -.80, -.45))),
                     (.70, P_(add(HOLD, at=(0, 0, .15)), at=(0, 0, 0), hips=(.03, .655, .17), footL=(1, .30, 0, .30, 8, 16), footR=(1, -.12, 0, .14, -6, 16), handL=(.82, .16, .40), grabR=(1, *UNDER), wayR=(1, -1, -.10, .20), ball=(1, *(np.array(HIGH) + [.04, .02, .17])))),
                     (1., one_hand(P_(HOLD, hips=(.05, .600, .17), footL=(1, .30, 0, .30, 8, 0), footR=(1, -.12, 0, .14, -6, 0), handL=(.80, .02, .46)), np.array(HIGH) + [.04, .0, .17]))], end=[.06, 0, .17])


def k_catch():
    """the ball comes straight at him: into the belly, he folds round it, one step back, then holds it up"""
    B1 = (0, .64, .36); set_ = P_(KSET)
    return clip(1.3, [(0, KSET), (.20, P_(KSET, hips=(0, .50, .02), chest=(0, 20, 0), handL=(.30, -.15, .95), handR=(.30, -.15, .95), curl=.05, wrist=(0, 0))),
                      (.34, ball_at(P_(KSET, hips=(0, .53, -.02), pelvis=(0, 14, 0), chest=(0, 20, 0), head=(0, 8, 0), curl=.10, wrist=(0, 0)), B1, (1, 0, 0), (0, -.15, -.35))),
                      (.46, ball_at(P_(KSET, hips=(0, .46, -.12), pelvis=(0, 26, 0), chest=(0, 42, 0), head=(0, 22, 0), footL=(1, .255, 0, .03, 14, 0), footR=(AIR, -.25, .05, -.12, -14, 20), curl=.12, wrist=(0, 0)), (0, .52, .20), (1, 0, 0), (0, -.15, -.35))),
                      (.62, ball_at(P_(KSET, hips=(0, .45, -.13), pelvis=(0, 26, 0), chest=(0, 44, 0), head=(0, 18, 0), footR=(1, -.25, 0, -.17, -14, 0), curl=.12, wrist=(0, 0)), (0, .49, .19), (1, 0, 0), (0, -.15, -.35))),
                      (.84, ball_at(P_(HOLD, hips=(0, .58, -.07), pelvis=(0, 2, 0), chest=(-4, 6, -2), head=(0, -6, 0), footL=(1, .255, 0, .03, 14, 0), footR=(1, -.25, 0, -.17, -14, 0), curl=.12), (-.16, .97, .28), (.9, .3, -.1), (-.05, -.6, -.3))),
                      (.93, P_(one_hand(P_(HOLD, hips=(0, .61, -.07), footL=(1, .255, 0, .03, 14, 5), footR=(1, -.25, 0, -.17, -14, 5), handL=(.74, -.12, .46)), (-.35, 1.125, .15)), grabR=(1, .20, -.80, -.45))),
                      (1.03, one_hand(P_(HOLD, hips=(0, .625, -.07), footL=(1, .255, 0, .03, 14, 12), footR=(1, -.25, 0, -.17, -14, 12), handL=(.82, .16, .40)), np.array(HIGH) + [.02, .03, -.07])),
                      (1.3, one_hand(P_(HOLD, hips=(0, .585, -.07), footL=(1, .255, 0, .03, 14, 0), footR=(1, -.25, 0, -.17, -14, 0), handL=(.80, .02, .46)), np.array(HIGH) + [.01, -.015, -.07]))], hit=.34, end=[0, 0, -.07])


def k_miss():
    """beaten: the same jump to his left, but the ball is past; he lies there, looks back at the net and hits the grass once"""
    k = []; d = dive(True)
    for t in (0, .10, .18, .27): k.append((t, d['pose'](t)))
    fly = P_(KSET, footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), curl=.05, wrist=(0, 0), elbowL=(.7, -.4, .3), elbowR=(.9, -.4, .1), palm=(1, 0, 0, 1))
    k += [(.40, P_(fly, turn=(0, 0, -72), hips=(.46, .80, 0), pelvis=(2, -6, -4), chest=(4, -8, -8), head=(10, -10, -8), legL=(.04, -.99, -.12), legR=(.10, -.56, .50), toe=55, handL=(.50, .55, .70), handR=(.30, .55, .78), elbowR=(1, -.25, .1))),
          (.56, P_(fly, turn=(0, 0, -86), hips=(.46, .64, 0), pelvis=(2, -2, -2), chest=(4, -2, -6), head=(-6, -4, 0), legL=(.06, -.96, -.18), legR=(.14, -.66, .36), toe=50, handL=(.55, .50, .72), handR=(.38, .48, .80), elbowR=(1, -.25, .1))),
          (.80, P_(fly, turn=(0, 14, -94), hips=(.46, .20, 0), pelvis=(2, 0, 2), chest=(0, 0, 4), head=(-10, -6, 12), legL=(.10, -.88, .10), legR=(.24, -.80, .20), toe=45, handL=(.62, .40, .72), handR=(.45, .28, .85), elbowR=(1, -.25, .1), low=(1, 0))),
          (1.02, P_(fly, turn=(0, 62, -90), hips=(.50, .18, 0), pelvis=(0, 0, 0), chest=(0, -14, 0), head=(-20, -20, 10), legL=(.14, -.95, -.06), legR=(.26, -.90, .02), toe=60, handL=(.70, .30, .72), handR=(.75, .10, .72), elbowL=(1, -.2, -.2), elbowR=(1, -.2, -.2), palm=(0, 0, 0, 1), curl=.2, low=(1, 0))),
          (1.24, P_(fly, turn=(0, 76, -90), hips=(.50, .17, 0), chest=(-4, -20, 0), head=(-52, -22, 10), legL=(.14, -.96, -.04), legR=(.26, -.80, -.36), toe=62, handL=(.80, .25, .62), handR=(.72, .55, .42), elbowL=(1, -.2, -.2), elbowR=(1, .2, .2), palm=(0, 0, 0, 1), curlL=.2, curlR=1., low=(1, 0))),
          (1.46, P_(fly, turn=(0, 76, -90), hips=(.50, .17, 0), chest=(-4, -20, 0), head=(-56, -20, 8), legL=(.14, -.80, -.40), legR=(.26, -.96, -.04), toe=62, handL=(.80, .25, .62), handR=(.72, .78, .05), elbowL=(1, -.2, -.2), elbowR=(1, .2, -.2), palm=(0, 0, 0, 1), curlL=.2, curlR=1., low=(1, 0))),
          (1.60, P_(fly, turn=(0, 78, -90), hips=(.50, .16, 0), chest=(0, -12, 0), head=(-20, 8, 0), legL=(.14, -.96, -.04), legR=(.26, -.94, -.06), toe=62, handL=(.80, .25, .62), handR=(.80, .28, .68), elbowL=(1, -.2, -.2), elbowR=(1, -.2, -.2), palm=(0, 0, 0, 1), curlL=.2, curlR=1., low=(1, 0))),
          (2.0, P_(fly, turn=(0, 80, -90), hips=(.50, .16, 0), chest=(0, -8, 0), head=(-6, 16, 0), legL=(.14, -.96, -.02), legR=(.26, -.95, -.02), toe=62, handL=(.80, .25, .62), handR=(.80, .26, .66), elbowL=(1, -.2, -.2), elbowR=(1, -.2, -.2), palm=(0, 0, 0, 1), curlL=.2, curlR=.8, low=(1, 0)))]
    return clip(2., k, hit=.40, off=.27, land=.80, lies=1, ball=[1.22, 1.42, .30])


# ---------------------------------------------------------------- joy
def c_slide():
    """two running steps, down on his knees, slides with his arms wide and his head back. The root moves: 2.7 m/s until `down`, then slower until it stands at `stop`"""
    k = [(t, p_run((t + .26) % .52)) for t in (0, .065, .13, .195, .26)]; up = P_(hips=(0, .30, -.05), footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), legL=(.24, -.44, -.52), legR=(.24, -.44, -.52), toe=66, knee=(.42, -.5, 1), curl=.05, elbow=(.6, -.5, -.6), palm=(1, .2, .6, .8), low=(1, 0))
    k += [(.40, P_(up, hips=(0, .46, -.10), pelvis=(0, -4, 0), chest=(0, 6, 0), head=(0, -2, 0), legL=(.16, -.70, .02), legR=(.16, -.66, -.30), hand=(.75, -.05, .55), low=(0, 0))),
          (.54, P_(up, hips=(0, .29, -.12), pelvis=(0, -14, 0), chest=(0, -4, 0), head=(0, 4, 0), hand=(.86, .10, .40))),
          (.76, P_(up, hips=(0, .27, -.13), pelvis=(0, -26, 0), chest=(0, -34, 0), head=(0, -32, 0), hand=(.90, .42, -.18))),
          (1.05, P_(up, hips=(0, .275, -.12), pelvis=(0, -25, 0), chest=(5, -36, 4), head=(8, -36, 6), handL=(.88, .56, -.10), handR=(.92, .34, -.20))),
          (1.34, P_(up, hips=(0, .27, -.12), pelvis=(0, -25, 0), chest=(-5, -35, -4), head=(-8, -35, -6), handL=(.92, .34, -.20), handR=(.88, .56, -.10))),
          (1.6, P_(up, hips=(0, .28, -.10), pelvis=(0, -20, 0), chest=(0, -26, 0), head=(0, -28, 0), hand=(.80, .62, .05), curl=.6))]
    return clip(1.6, k, down=.45, stop=1.35, speed0=V_RUN, lies=1)


def c_jump():
    fist = dict(handR=(.58, .80, .24), elbowR=(.9, -.2, .3), curlR=1., curlL=1.); lo = P_(STAND, foot=(1, .16, 0, .05, 8, 0), knee=(.35, 0, 1), curl=1.)
    return clip(1.8, [(0, P_(STAND, foot=(1, .16, 0, .05, 8, 0), knee=(.35, 0, 1), curl=.6)),
        (.17, P_(lo, hips=(0, .44, -.05), pelvis=(0, 22, 0), chest=(8, 32, 0), head=(0, -6, 0), handL=(.6, -.55, -.35), handR=(.6, -.60, -.45))),
        (.29, P_(lo, hips=(0, .67, .01), pelvis=(0, 0, 0), chest=(4, 0, 0), head=(0, -10, 0), foot=(1, .16, 0, .05, 8, 48), handL=(.7, -.1, .5), handR=(.35, .5, .75))),
        (.46, P_(lo, hips=(0, 1.02, .02), pelvis=(-8, -2, 4), chest=(18, -10, 8), head=(8, -16, 0), footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), legL=(.12, -.52, .42), legR=(.10, -.86, -.30), toeL=30, toeR=55, handL=(.70, -.30, .30), **fist)),
        (.62, P_(lo, hips=(0, .74, .02), pelvis=(-4, 2, 2), chest=(14, -6, 6), head=(6, -10, 0), footL=(AIR, .16, .10, .06, 8, 20), footR=(AIR, -.16, .09, .02, -8, 34), handL=(.70, -.25, .35), **fist)),
        (.70, P_(lo, hips=(0, .60, .02), pelvis=(0, 6, 0), chest=(8, 6, 3), head=(2, -8, 0), handL=(.72, -.30, .35), **{**fist, 'handR': (.60, .64, .48)})),
        (.82, P_(lo, hips=(0, .44, -.04), pelvis=(0, 24, 0), chest=(-6, 34, 0), head=(0, -8, 0), handL=(.75, -.30, .50), handR=(.62, -.35, .62))),
        (.95, P_(lo, hips=(0, .68, .01), chest=(0, -2, 0), head=(0, -12, 0), foot=(1, .16, 0, .05, 8, 48), hand=(.70, .45, .55))),
        (1.10, P_(lo, hips=(0, .98, .02), pelvis=(0, -8, 0), chest=(0, -14, 0), head=(0, -16, 0), foot=(0, 0, 0, 0, 0, 0), leg=(.30, -.66, -.34), toe=50, knee=(.55, -.1, 1), hand=(.72, .74, .10), elbow=(.8, -.5, -.2))),
        (1.26, P_(lo, hips=(0, .62, .02), chest=(0, 2, 0), head=(0, -10, 0), foot=(1, .20, 0, .05, 10, 12), hand=(.80, .50, .30), elbow=(.8, -.5, -.2))),
        (1.38, P_(lo, hips=(0, .45, -.03), pelvis=(0, 20, 0), chest=(0, 28, 0), head=(0, -10, 0), foot=(1, .20, 0, .05, 10, 0), hand=(.80, -.05, .55))),
        (1.56, P_(lo, hips=(0, .54, -.01), pelvis=(0, 8, 0), chest=(0, 10, 0), head=(0, -14, 0), foot=(1, .20, 0, .05, 10, 0), hand=(.72, -.28, .60), shrug=(12, 12))),
        (1.8, P_(lo, hips=(0, .55, -.01), pelvis=(0, 7, 0), chest=(0, 8, 0), head=(0, -14, 0), foot=(1, .20, 0, .05, 10, 0), hand=(.74, -.30, .58), shrug=(10, 10)))])


def c_dance(t, T=2.4):
    """four swings with both arms past the hips, then twice the arm up to the sky and down"""
    b = .30; u = t / b; base = P_(hips=(0, .54, 0), foot=(1, .185, 0, .04, 12, 0), knee=(.40, 0, 1), chest=(0, 6, 0), head=(0, -6, 0), curl=1.)
    s = -np.cos(np.pi * u); bob = .5 - .5 * np.cos(TAU * u); e = lambda a, c: float(np.clip((u - a) / (c - a), 0, 1)); q = lambda x: x * x * (3 - 2 * x); w = q(e(3.6, 4.4)) * (1 - q(e(7.6, 8.4))) if u > 1 else (1 - q(float(np.clip((u + 8 - 7.6) / .8, 0, 1))))
    fl = P_(base, hips=(-.055 * s, .52 + .025 * bob, 0), pelvis=(6 * s, 6, 9 * s), chest=(-8 * s, 6, -7 * s), head=(3 * s, -6, 3 * s), handL=(.66 + .32 * s if s > 0 else .66 + .84 * s, -.72 + .22 * abs(s), .50 + .30 * max(-s, 0) - .50 * max(s, 0)), handR=(.66 - .32 * s if s < 0 else .66 - .84 * s, -.72 + .22 * abs(s), .50 + .30 * max(s, 0) - .50 * max(-s, 0)), elbow=(.7, -.2, -.6))
    v = .5 + .5 * np.cos(np.pi * (u - 5)); v = q(v)                                             # 1 = arm up
    di = P_(base, hips=(.05 * (v * 2 - 1), .545 - .05 * (1 - v), 0), pelvis=(-10 + 16 * (1 - v), 2, -7 * (v * 2 - 1)), chest=(-16 + 44 * (1 - v), 2 + 8 * (1 - v), 8 * (v * 2 - 1)), head=(-10 + 22 * (1 - v), -14 + 12 * v * 0 + 10 * (1 - v), 4 * (v * 2 - 1)), footR=(1, -.185, 0, .04, -12, 20 * (1 - v)), handR=(.74 * v - .22 * (1 - v), .72 * v - .50 * (1 - v), .30 + .45 * (1 - v) + .5 * v * (1 - v)), elbowR=(.8, -.5, .1), curlR=(1., 0.), onL=(0, 0, 0, 0), handL=(.72, -.58, .12), elbowL=(1., .1, -.4), curlL=.5)
    return blend(fl, di, w)


def c_point():
    pt = dict(curlR=(1., 0.), elbowR=(.7, -.5, .1)); st = P_(STAND, foot=(1, .15, 0, .05, 8, 0), knee=(.3, 0, 1)); hip = dict(handL=(.62, -.60, .06), elbowL=(1., .1, -.5), curlL=.6)
    return clip(2.2, [(0, STAND), (.16, P_(st, hips=(.03, .55, 0), chest=(16, 14, 4), head=(6, 4, 0), handR=(.15, -.45, .70), handL=(.65, -.50, .30), **pt)),
        (.36, P_(st, hips=(-.05, .620, .02), pelvis=(-14, 0, 4), chest=(-34, -8, 8), head=(-28, -12, 4), footL=(1, .15, 0, .05, 8, 20), handR=(.70, .66, .42), **hip, **pt)),
        (.56, P_(st, hips=(-.05, .600, .02), pelvis=(-14, 0, 4), chest=(-32, -5, 7), head=(-27, -10, 4), footL=(1, .15, 0, .05, 8, 12), handR=(.70, .56, .52), **hip, **pt)),
        (.74, P_(st, hips=(-.05, .615, .02), pelvis=(-14, 0, 4), chest=(-34, -8, 8), head=(-28, -12, 4), footL=(1, .15, 0, .05, 8, 18), handR=(.72, .68, .40), **hip, **pt)),
        (.96, P_(st, hips=(-.04, .600, .02), pelvis=(-12, 0, 3), chest=(-30, -5, 6), head=(-22, -10, 3), footL=(1, .15, 0, .05, 8, 8), handR=(.70, .58, .50), **hip, **pt)),
        (1.18, P_(st, hips=(.02, .555, .01), pelvis=(4, 4, -2), chest=(8, 10, -2), head=(10, 0, -2), hand=(.45, -.30, .75), curl=(1., 0.), elbow=(.8, -.4, -.1))),
        (1.40, P_(st, hips=(.05, .620, .02), pelvis=(14, 0, -4), chest=(20, -10, -5), head=(22, -13, -3), footR=(1, -.15, 0, .05, -8, 18), handL=(.76, .62, .38), handR=(.82, .55, .30), curl=(1., 0.), elbow=(.7, -.5, .1))),
        (1.62, P_(st, hips=(.05, .600, .02), pelvis=(12, 0, -4), chest=(18, -7, -4), head=(20, -11, -3), footR=(1, -.15, 0, .05, -8, 10), handL=(.76, .52, .48), handR=(.82, .45, .40), curl=(1., 0.), elbow=(.7, -.5, .1))),
        (1.84, P_(st, hips=(.03, .618, .02), pelvis=(8, 0, -3), chest=(12, -10, -3), head=(12, -13, -2), footR=(1, -.15, 0, .05, -8, 14), handL=(.76, .66, .34), handR=(.80, .62, .32), curl=(1., 0.), elbow=(.7, -.5, .1))),
        (2.2, P_(st, hips=(.02, .606, .02), pelvis=(5, 0, -2), chest=(8, -8, -2), head=(8, -12, -1), hand=(.78, .58, .38), curl=(1., 0.), elbow=(.7, -.5, .1)))])


def c_plane(t):
    """runs with his arms out like a plane and leans from side to side (one round = two double steps)"""
    s = np.sin(TAU * t / 1.04); p = p_run(t % .52, arm=.25); return P_(p, chest=(p['chest'][0], 15, 11 * s), pelvis=(p['pelvis'][0], 8, p['pelvis'][2] + 5 * s), head=(0, -6, -6 * s), handL=(1., .16, -.02), handR=(1., .16, -.02), elbow=(.2, -.8, -.6), curl=.0, palm=(1, 0, -1, .2))


# ---------------------------------------------------------------- not today
def s_head():
    on = dict(onL=(1, .32, .19, .03), onR=(1, .32, .19, .03), elbow=(1., .0, .25), curl=.35, shrug=(16, 16)); st = P_(STAND, foot=(1, .13, 0, .05, 6, 0)); q = np.radians(150)
    def foot(x, z, yaw): return (1, x, 0, z, yaw, 0)
    return clip(2.2, [(0, STAND), (.22, P_(st, hips=(0, .625, .0), chest=(0, -6, 0), head=(0, -14, 0), hand=(.75, .25, .60), curl=.1, elbow=(1., .0, .2))),
        (.44, P_(st, hips=(0, .585, -.03), pelvis=(0, 0, 0), chest=(0, -8, 0), head=(0, -16, 3), **on)), (.80, P_(st, hips=(0, .555, -.02), pelvis=(0, 10, 0), chest=(0, 22, 0), head=(6, 20, 0), **on)),
        (1.02, P_(st, hips=(.02, .560, -.02), pelvis=(26, 10, 0), chest=(34, 22, 0), head=(26, 24, 0), footL=foot(.13, .05, 18), footR=(AIR, -.06, .10, .13, 30, 20), **on)),
        (1.22, P_(st, hips=(.03, .570, .02), pelvis=(66, 9, 0), chest=(76, 20, 0), head=(70, 24, 0), footL=(1, .13, 0, .05, 40, 10), footR=foot(.04, .22, 72), **on)),
        (1.42, P_(st, hips=(.05, .565, .06), pelvis=(108, 9, 0), chest=(116, 21, 0), head=(112, 26, 0), footL=(AIR, .20, .10, .02, 96, 24), footR=(1, .04, 0, .22, 92, 8), **on)),
        (1.64, P_(st, hips=(.09, .570, .06), pelvis=(142, 9, 0), chest=(148, 22, 0), head=(146, 28, 0), footL=foot(.215, -.03, 150), footR=(AIR, -.03, .06, .13, 134, 26), hand=(.55, .1, .6), onL=(.35, .32, .19, .03), onR=(.35, .32, .19, .03), elbow=(1., -.1, .1), curl=.35, shrug=(8, 8))),
        (1.86, P_(st, hips=(.09, .572, .05), pelvis=(154, 9, 0), chest=(156, 24, 0), head=(154, 34, 0), footL=foot(.215, -.03, 158), footR=(1, -.01, 0, .06, 146, 6), hand=(.52, -.80, .22), curl=.3)),
        (2.2, P_(st, hips=(.10, .578, .04), pelvis=(156, 8, 0), chest=(157, 23, 0), head=(156, 36, 0), footL=foot(.215, -.03, 158), footR=foot(-.01, .06, 150), hand=(.50, -.84, .12), curl=.3))])


SIT = P_(hips=(0, .14, -.06), pelvis=(0, -14, 0), chest=(0, 8, 0), head=(0, 22, 0), footL=(0, 0, 0, 0, 0, 0), footR=(0, 0, 0, 0, 0, 0), leg=(.32, .10, .90), toe=-4, knee=(.25, 1, .2), hand=(.55, -.72, .42), elbow=(1., 0, -.4), curl=.3, low=(1, 0))
def s_sit():
    prop = dict(atL=(1, .39, .062, -.35), atR=(1, -.39, .062, -.35), hand=(.75, -.65, -.25), palm=(1, -.49, -.58, .16), wrist=(-60, 0), curl=.05, low=(1, .045)); sit = lambda **k: P_(SIT, **{**dict(hips=(0, .13, -.24), foot=(AIR, .20, .085, .20, 10, -52)), **prop, **k})
    return clip(2.4, [(0, STAND), (.22, P_(STAND, hips=(0, .56, -.03), chest=(0, 22, 0), head=(0, 26, 0), hand=(.60, -.78, .2))), (.46, P_(SIT, hips=(0, .34, -.16), pelvis=(0, 10, 0), chest=(0, 34, 0), head=(0, 16, 0), foot=(1, .13, 0, .10, 8, 0), hand=(.7, -.6, -.2), knee=(.3, 0, 1), low=(0, 0))),
        (.66, P_(SIT, hips=(0, .13, -.24), pelvis=(0, -20, 0), chest=(0, 10, 0), head=(0, 10, 0), foot=(AIR, .16, .06, .16, 10, -26), **prop)), (.86, sit(chest=(0, 16, 0), head=(0, 28, 0))),
        (1.04, sit(chest=(4, 15, 0), head=(24, 26, 3))), (1.25, sit(chest=(-4, 15, 0), head=(-24, 26, -3))), (1.44, sit(chest=(2, 14, 0), head=(12, 24, 0))),
        (1.78, sit(hips=(0, .14, -.24), chest=(0, 2, 0), head=(0, 8, 0), shrug=(16, 16))), (2.12, sit(chest=(0, 24, 0), head=(0, 38, 0), shrug=(-4, -4), foot=(AIR, .20, .085, .20, 16, -44))),
        (2.4, sit(chest=(0, 20, 0), head=(0, 34, 0)))], lies=1)


def whiff():
    """a big swing that meets nothing: the leg pulls him off the grass and he sits down"""
    d = shot('kick'); k = [(t, d['pose'](t)) for t in (0, .12, .175, .22, .26)]; fl = P_(SIT, low=(0, 0), elbow=(.9, -.4, .1), curl=.05)
    k += [(.34, P_(fl, turn=(0, -14, 0), hips=(.05, .66, .06), pelvis=(16, -10, -6), chest=(6, 2, -6), head=(0, 10, 0), footL=(AIR, .15, .03, .05, 4, 30), legR=(.05, -.02, .99), toeR=30, hand=(.85, .25, .35))),
          (.46, P_(fl, turn=(0, -40, 0), hips=(.03, .74, .10), pelvis=(8, -8, 0), chest=(2, 4, 0), head=(0, 16, 0), legL=(.14, -.55, .78), legR=(.10, .25, .95), toe=30, hand=(.90, .40, .05))),
          (.60, P_(fl, turn=(0, -34, 0), hips=(0, .50, .06), pelvis=(2, -4, 0), chest=(0, 14, 0), head=(0, 18, 0), leg=(.22, -.05, .95), toe=20, hand=(.88, .30, -.10))),
          (.74, P_(SIT, turn=(0, -8, 0), hips=(0, .13, .04), chest=(0, 26, 0), head=(0, 20, 0), leg=(.30, .30, .86), hand=(.80, -.45, .10))), (.84, P_(SIT, turn=(0, -4, 0), hips=(0, .17, .04), chest=(0, 14, 0), head=(0, 4, 0), leg=(.32, .20, .88), hand=(.78, -.50, -.10), low=(1, .03))),
          (.96, P_(SIT, hips=(0, .13, .04), chest=(0, 12, 0), head=(0, 12, 0), hand=(.72, -.62, -.18)))] + [(1.1 + .11 * i, P_(SIT, hips=(0, .13, .04), chest=(0, 11, 0), head=(a, 6, 0), hand=(.72, -.62, -.18))) for i, a in enumerate((22, -20, 14, -8))] + [(1.7, P_(SIT, hips=(0, .13, .04), chest=(0, 6, 0), head=(0, -4, 6), hand=(.72, -.62, -.18)))]
    return clip(1.7, k, still=.12, lies=1)


# ---------------------------------------------------------------- the menu
def idle(t, T=3.2):
    a = TAU * t / T; s, c = np.sin(a), np.cos(a); b = np.sin(2 * a); return P_(STAND, hips=(.028 * s, .604 + .006 * b, 0), pelvis=(3 * s, 1, 3 * s), chest=(-2 * s, 3 + 1.8 * b, -3.5 * s), head=(12 * np.sin(a - .6), -4 - 1.5 * b, 2 * c), handL=(.60, -.74 + .02 * b, .20 + .05 * c), handR=(.60, -.74 + .02 * b, .20 - .05 * c), shrug=(3 + 3 * b, 3 + 3 * b))


def wave(t, T=1.6):
    a = TAU * t / T; w = np.sin(2 * a); s = np.sin(a); return P_(STAND, hips=(.02 + .01 * s, .604 + .006 * abs(w), 0), pelvis=(0, 0, -3), chest=(-8, -3, -6 + 1.5 * s), head=(-4, -6, 5 + 3 * s), handR=(.90 + .12 * w, .56 - .05 * w, .30), elbowR=(.7, -.7, .1), palmR=(1, .05, .1, 1), wristR=(0, 14 * w), curlR=.02, shrug=(0, 10), handL=(.62, -.60, .08), elbowL=(1., .1, -.5), curlL=.6)


BALL_J = lambda t: (lambda u, sg: np.array([sg * (-.135 + .27 * u), .385 + 4 * .52 * u * (1 - u), .335]))((t % .66) / .66, 1 if t % 1.32 < .66 else -1)
def m_juggle(t):
    """the ball from foot to foot: right foot at 0, left foot at .66"""
    def kick(d):                                                                              # d = seconds from the touch: how high the foot is
        d = (d + .66) % 1.32 - .66; return float(np.exp(-(d / .105) ** 2)), float(np.exp(-((d - .02) / .16) ** 2))
    r, r2 = kick(t); l, l2 = kick(t - .66); b = BALL_J(t); m = r2 - l2; h = (b[1] - .385) / .52
    return P_(STAND, hips=(.055 * m, .592 - .012 * (1 - max(r2, l2)), -.02), pelvis=(-5 * m, -3, -3 * m), chest=(6 * m, 8 - 4 * h, -3 * m), head=(-10 * m * .5, 25 - 27 * h, 0), footR=(AIR if r > .02 else 1, -.115 - .015 * r, .132 * r, .045 + .215 * r, -4, -4 * r), footL=(AIR if l > .02 else 1, .115 + .015 * l, .132 * l, .045 + .215 * l, 4, -4 * l),
              handL=(.86, -.18 + .22 * r2, .30), handR=(.86, -.18 + .22 * l2, .30), elbow=(.6, -.6, -.6), curl=.12, knee=(.18, .1, 1), ball=(1, *b))


CLIPS = dict(p_ready=dict(T=1., loop=True, pose=p_ready), p_run=dict(T=.52, loop=True, pose=p_run, speed=V_RUN), p_kick=shot('kick'), p_chip=shot('chip'), p_curl=shot('curl'), k_ready=dict(T=.9, loop=True, pose=k_ready), k_dive_high_L=dive(True), k_dive_low_L=dive(False))


def mirrored(c): r = dict(c, pose=lambda t: mirror(c['pose'](t))); r.update({'ball': [-c['ball'][0], *c['ball'][1:]]} if 'ball' in c else {}); return r
CLIPS.update(k_dive_high_R=mirrored(CLIPS['k_dive_high_L']), k_dive_low_R=mirrored(CLIPS['k_dive_low_L']), k_up=k_up(), hold=dict(T=1.2, loop=True, pose=hold), k_catch=k_catch(), k_miss_L=k_miss(), k_miss_R=mirrored(k_miss()), c_slide=c_slide(), c_jump=c_jump(), c_dance=dict(T=2.4, loop=True, pose=c_dance), c_point=c_point(), c_plane=dict(T=1.04, loop=True, pose=c_plane, speed=V_RUN), s_head=s_head(), s_sit=s_sit(), whiff=whiff(), idle=dict(T=3.2, loop=True, pose=idle), wave=dict(T=1.6, loop=True, pose=wave), m_juggle=dict(T=1.32, loop=True, pose=m_juggle, fps=60, free=1))


def info(A, C):
    """where the ball is at the contact (its middle, from the root): between the palms, or in front of the boot so that it just touches"""
    boot = lambda V, s: V[np.isin(A.dom, [s + 'Foot', s + 'ToeBase']) & A.used]; J = np.array([A.r.name[q].split(':')[-1] for q in A.r.J]); g = A.r.skins()[0]; A.dom = J[g[4][np.arange(len(g[2])), g[5].argmax(1)]]
    for n, c in C.items():
        if 'hit' not in c or 'ball' in c: continue
        if n[:2] != 'k_':
            q = A.local(c['pose'](c['hit']))
            V = (boot(A.skin(*q), 'Right') - A.O) * A.k; x = float(np.median(V[:, 0])) - (.015 if n != 'p_curl' else .05); z = .2
            while np.linalg.norm(V - [x, R_, z], axis=1).min() < R_ - .004: z += .002
            c['ball'] = [round(x, 3), R_, round(z, 3)]
    return {}
