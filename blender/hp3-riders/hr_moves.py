"""The poses and moves of the riders (numbers for Foxino). See hr_pose.py for what the numbers mean."""
from hr_pose import *


def edge(th, z0=0.):
    """the board on its edge: th > 0 toe side, < 0 heel side; the edge itself stays on the snow at z0"""
    a = np.radians(th); w = .112 * np.tanh(th / 7); return dict(board=(0, th, 0), lift=(0, w * np.sin(a), z0 - w * np.cos(a)))


# ---- riding. From behind he is a wedge: knees deep, chest low over the front foot, arms wide.
RIDE = P_(hips=(-.03, .150, -.125), pelvis=(30, 58, -14), chest=(56, 80, -26), head=(86, 4, -6), handL=(1.0, -.05, .30), handR=(1.0, .30, -.25), elbowL=(.9, .1, -.3), elbowR=(.7, .4, -.9), kneeL=(1.0, .2, 1), kneeR=(.55, .2, 1), shrug=(4, 14))
TOE = P_(edge(56, .02), hips=(-.02, .145, .125), pelvis=(22, 48, -10), chest=(36, 84, 0), head=(88, 2, 18), handL=(.5, -.6, .6), snowL=(1, .20, .030, .44), handR=(1.0, .70, -.25), elbowL=(1, .3, 0), elbowR=(.7, .4, -.9), kneeL=(.8, .2, 1), kneeR=(.4, .2, 1), shrug=(-6, 18))
HEEL = P_(edge(-60, .0), hips=(0, .075, -.240), pelvis=(28, -20, 8), chest=(48, -6, 20), head=(86, 14, -28), handL=(1.0, .05, .40), handR=(.7, -.7, -.3), snowR=(1, -.22, .022, -.46), elbowL=(.9, .2, -.3), elbowR=(1, .3, -.2), kneeL=(.5, 1, .6), kneeR=(.3, 1, .6), shrug=(6, -14))
CROUCH = P_(RIDE, hips=(-.03, .140, -.120), pelvis=(26, 66, -10), chest=(46, 94, -16), head=(84, 0, -4), handL=(.75, -.55, .20), handR=(.80, -.35, -.50), shrug=(0, 0))
TUCK_ = P_(RIDE, hips=(-.02, .142, -.120), pelvis=(34, 68, -10), chest=(58, 94, -14), head=(86, 2, -4), handL=(.25, .80, .42), handR=(.35, -.72, -.28), elbowL=(1, -.3, .2), elbowR=(1, .1, -.6), shrug=(0, 4))
STEEP = P_(RIDE, hips=(-.085, .168, -.115), pelvis=(28, 44, 8), chest=(48, 58, 6), head=(84, 14, -2), handL=(1.0, .25, .35), handR=(1.0, .45, -.20), board=(0, 0, 5), lift=(0, .022, 0), kneeR=(.8, .3, 1), shrug=(8, 14))
IDLE = P_(hips=(-.02, .235, -.075), pelvis=(18, 30, -2), chest=(34, 38, -6), head=(80, 16, -4), handL=(.70, -.70, .35), handR=(.75, -.60, .10), elbow=(.9, -.1, -.6), kneeL=(.8, .2, 1), kneeR=(.4, .2, 1))

# ---- the biggest trick: double cork 1080. He goes twice round a slanted axis (CONE) and once round himself = three turns, twice upside down, never flat like a top.
CORK_AXIS = unit([-.30, np.tan(np.radians(27)), -.95])
POP = P_(hips=(.02, .360, -.015), pelvis=(14, 8, 0), chest=(4, 12, 6), head=(70, -4, 4), board=(0, 0, 14), lift=(0, .062, 0), handL=(.85, .75, .20), handR=(.80, .55, .35), elbow=(.9, .1, -.4), kneeL=(.7, .2, 1), kneeR=(.4, .2, 1), shrug=(16, 14))
HANG = P_(hips=(.0, .215, -.095), pelvis=(8, 44, 10), chest=(18, 64, 28), head=(60, 10, 0), board=(-22, -26, 24), lift=(.02, 0, .01), grabR=(1, -.030, .030, .125), handL=(.62, .95, -.50), elbowL=(.9, .2, -.5), elbowR=(1, .3, .1), kneeL=(.9, .4, 1), kneeR=(.6, .5, 1), shrug=(20, 0))
BALL = P_(HANG, hips=(0, .180, -.085), pelvis=(10, 56, 6), chest=(26, 88, 10), head=(66, 40, 0), board=(-4, -6, 6), handL=(.55, .35, .60), shrug=(4, 0))
SPOT = P_(hips=(0, .265, -.05), pelvis=(16, 26, 0), chest=(36, 34, -4), head=(80, 24, 0), board=(0, 0, -4), handL=(1.0, .35, .15), handR=(1.0, .40, -.05), elbow=(.9, .1, -.4), kneeL=(.8, .2, 1), kneeR=(.4, .2, 1), shrug=(12, 12))
STOMP = P_(hips=(-.01, .155, -.080), pelvis=(16, 52, 0), chest=(34, 70, -4), head=(80, -4, -4), handL=(1.0, .10, .15), handR=(1.0, .30, -.10), elbow=(.9, .3, -.4), kneeL=(.95, .3, 1), kneeR=(.75, .3, 1), shrug=(8, 10))
spin = lambda p, cone, own, **k: P_(p, precess=cone, turn=(own, 0, 0), **k)
CORK = [(0, spin(POP, 0, 0)), (.18, spin(P_(POP, hips=(.02, .27, -.04)), 8, 2)), (.42, spin(HANG, 20, 4)), (.70, spin(HANG, 34, 8)), (.86, spin(BALL, 120, 48)), (1.02, spin(BALL, 280, 130)), (1.14, spin(BALL, 410, 200)), (1.28, spin(BALL, 560, 276)), (1.46, spin(SPOT, 690, 346)), (1.56, spin(SPOT, 720, 360)), (1.64, spin(STOMP, 720, 360)), (1.90, spin(RIDE, 720, 360))]        # .42 to .70 = the hang: the question is open; the game stretches it to 9 s
CORK_HANG = (.42, .70); CORK_SHOTS = (.08, .56, .86, 1.14, 1.32, 1.65)
# ---- the slam: lands across, the toe edge catches, he is thrown over it, two rolls, a slide on the seat, the heel edge bites and stands him up. The board stays on his feet.
CATCH = P_(turn=(74, 14, -6), hips=(0, .225, .01), pelvis=(0, 26, 0), chest=(-8, 30, -10), head=(6, -6, 0), board=(0, 10, 0), handL=(.95, .70, .15), handR=(1.0, .30, .20), elbow=(.9, .1, -.4), knee=(.6, .2, 1), shrug=(18, 12))
WHIP = P_(turn=(86, 66, 0), hips=(0, .300, .02), pelvis=(0, -6, 0), chest=(0, -10, 0), head=(0, -34, 0), board=(0, -6, 0), hand=(.55, .95, .45), elbow=(.9, .1, -.4), knee=(.5, .1, 1), shrug=(20, 20))
HIT = P_(turn=(92, 104, 6), hips=(0, .285, .0), pelvis=(0, -14, 0), chest=(0, -20, 6), head=(0, -30, 10), board=(0, -10, 0), handL=(.70, .75, .55), handR=(.95, .40, .45), elbow=(1, .1, -.1), knee=(.5, .1, 1), shrug=(16, 16))
TUCK = P_(hips=(0, .175, -.075), pelvis=(0, 58, 0), chest=(0, 100, 0), head=(0, 124, 0), board=(0, 0, 0), hand=(.60, -.30, .70), elbow=(1, .1, 0), knee=(.7, .4, 1))
OPEN = P_(hips=(0, .240, -.05), pelvis=(6, 30, 6), chest=(-10, 40, 12), head=(-16, 40, 10), board=(8, -8, 10), handL=(1.0, .55, .25), handR=(.9, -.2, .55), elbow=(1, .1, -.2), knee=(.7, .3, 1), shrug=(12, 4))
SEAT = P_(hips=(0, .190, -.150), pelvis=(0, 16, -4), chest=(-10, 34, -12), head=(-6, 26, -4), board=(0, -16, 0), handL=(.95, .35, .30), handR=(.75, -.55, -.35), elbowL=(.9, .1, -.3), elbowR=(1, .3, -.3), knee=(.7, .5, 1), shrug=(12, 0))
BITE = P_(SEAT, hips=(0, .160, -.130), pelvis=(6, 34, 0), chest=(6, 56, 0), head=(20, 20, 0), board=(0, -10, 0), handL=(.7, -.1, .75), handR=(.7, -.4, .5))
turned = lambda p, y, pi, r=0, **k: P_(p, turn=(y, pi, r), **k)
SLAM = [(0, CATCH), (.09, WHIP), (.17, HIT), (.28, turned(TUCK, 96, 196, 14)), (.40, turned(TUCK, 100, 306, 16)), (.52, turned(OPEN, 98, 392, 10)), (.62, turned(TUCK, 92, 478, -8)), (.74, turned(TUCK, 86, 602, -10)), (.86, turned(SEAT, 80, 672, -8)), (1.02, turned(SEAT, 74, 684, -4)), (1.20, turned(SEAT, 66, 690, 2)), (1.36, turned(BITE, 50, 716, 0)), (1.52, turned(P_(RIDE, hips=(0, .215, -.07)), 22, 722, 0)), (1.68, turned(RIDE, 0, 720, 0)), (2.0, turned(RIDE, 0, 720, 0))]
SLAM_SHOTS = (0, .09, .17, .30, .49, .68, 1.05, 1.66)


HOPS = [(.0, .16, .07), (.36, .62, .24), (.70, .88, .05), (1.40, 1.66, .03)]              # in the air from .. to, how high (metres of the file)
def hop(t): return sum(4 * h * (t - a) / (b - a) * (b - t) / (b - a) for a, b, h in HOPS if a < t < b)
