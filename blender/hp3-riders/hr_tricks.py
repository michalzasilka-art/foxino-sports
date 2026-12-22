"""The tricks in the air and on the rail. Every air trick: 0 = the lip (pose POP), .30 to .80 = the hang (the question is open, the game stretches it), .80 to 2.00 = the explosion, 2.00 = REACH, where the landings begin.
Regular stance: left hand and left foot in front. turn[0] + = to the left = frontside; turn[2] + = back over the tail = backflip."""
from hr_clips import *
AIR = P_(hips=(0, .235, -.085), pelvis=(12, 36, 0), chest=(20, 56, 0), head=(64, 14, 0), elbow=(.9, .1, -.4), kneeL=(.8, .4, 1), kneeR=(.6, .4, 1), shrug=(8, 8))
# the holds: a hand on the board, the board pulled to one side, the free arm high. x along the board, z = +.125 toe edge, -.125 heel edge
INDY = P_(AIR, tilt=(-14, 8), hips=(.0, .190, -.100), pelvis=(8, 50, 10), chest=(16, 74, 28), head=(58, 14, 6), board=(-22, -26, 24), lift=(.02, 0, .01), grabR=(1, -.030, .030, .125), handL=(.55, .90, -.55), elbowL=(.9, .2, -.5), elbowR=(1, .3, .1), shrug=(16, 0))
STALE = P_(AIR, tilt=(10, 14), hips=(.03, .172, -.015), pelvis=(-10, 24, 22), chest=(-30, 28, 50), head=(54, 4, 18), board=(26, 14, 16), lift=(.02, 0, .02), grabR=(1, -.045, .032, -.125), handL=(.70, .85, .15), elbowL=(.9, .2, -.4), elbowR=(1, .3, -.7), kneeL=(.7, .6, 1), kneeR=(1, .5, .9), shrug=(16, -8))
METHOD = P_(AIR, tilt=(38, 4), turn=(-20, 0, 0), hips=(.03, .125, .150), pelvis=(10, -16, -10), chest=(26, -50, -30), head=(84, -48, -4), board=(14, 72, 10), lift=(0, .02, -.04), grabL=(1, .100, .030, -.125), handR=(1.0, .55, -.15), elbowL=(1, .1, -.6), elbowR=(.9, .3, -.4), kneeL=(.6, .2, 1), kneeR=(.45, .2, 1), shrug=(-6, 24))
JAPAN = P_(AIR, tilt=(14, 16), hips=(.03, .115, .135), pelvis=(-10, 10, -14), chest=(4, 8, -40), head=(70, -12, -10), board=(-20, 56, 26), lift=(-.01, .02, -.03), grabL=(1, .080, .034, .122), handR=(1.0, .60, -.20), elbowL=(1, .0, .3), elbowR=(.9, .3, -.4), kneeL=(.3, .3, 1), kneeR=(.7, .3, 1), shrug=(-8, 22))
MELON = P_(AIR, tilt=(8, -10), hips=(.03, .172, -.060), pelvis=(14, 40, -16), chest=(28, 48, -40), head=(72, 14, -10), board=(10, 16, -14), lift=(0, 0, 0), grabL=(1, .075, .036, -.122), handR=(.70, .90, -.10), elbowL=(1, .2, -.6), elbowR=(.9, .3, -.4), kneeL=(1.2, .5, .9), kneeR=(.6, .4, 1), shrug=(-6, 20))
MUTE = P_(AIR, tilt=(-10, -6), hips=(.0, .186, -.095), pelvis=(-8, 52, -10), chest=(-24, 78, -28), head=(56, 18, -8), board=(-26, -24, -14), lift=(0, 0, .01), grabL=(1, .040, .030, .125), handR=(.70, .90, -.35), elbowL=(1, .2, .1), elbowR=(.9, .3, -.5), kneeL=(.8, .5, 1), kneeR=(.7, .4, 1), shrug=(0, 20))
HOLDS = dict(indy=INDY, stalefish=STALE, method=METHOD, japan=JAPAN, melon=MELON, mute=MUTE)
SMALL = P_(AIR, hips=(0, .176, -.085), pelvis=(8, 52, 0), chest=(20, 88, 0), head=(62, 36, 0), board=(0, -4, 4), hand=(.45, -.25, .70), elbow=(1, .1, 0), kneeL=(.8, .5, 1), kneeR=(.7, .5, 1), shrug=(0, 0))
LOOK = P_(AIR, hips=(0, .262, -.060), pelvis=(14, 30, 0), chest=(30, 42, -4), head=(80, 26, 0), board=(0, 0, 2), handL=(1.0, .35, .20), handR=(1.0, .45, .0), shrug=(12, 14))
FREE = dict(grabL=(0, 0, .1, 0), grabR=(0, 0, .1, 0))


def mirror(p):
    """the same pose the other way round on the board (he rides switch): left and right change places"""
    q = dict(p); m = np.array([-1, 1, 1.])
    for k in ('hips', 'lift', 'at'): q[k] = np.array(p[k], float) * m
    for k in ('turn', 'pelvis', 'chest', 'head', 'board'): q[k] = np.array(p[k], float) * [-1, 1, -1]
    for k in ('hand', 'elbow', 'wrist', 'knee', 'grab', 'snow'):
        for a, b in (('L', 'R'), ('R', 'L')): v = np.array(p[k + b], float); q[k + a] = v * [1, -1, 1, 1] if k in ('grab', 'snow') else v
    q['shrug'] = np.array(p['shrug'], float)[::-1]; q['tilt'] = np.array(p['tilt'], float) * [1, -1]; return q


def trick(hold, spin=0., wind=22., lean=(0, 0), flip=0., style=None, peak=1.0, keep=1.18):
    """hold = the grab; spin, flip in turns; wind = degrees he winds up against the spin while he hangs; lean = how far the axis lies over in the middle of the spin; style = turn (yaw, pitch, roll) of a grab without a spin at its strongest; keep = until when the hand stays on the board"""
    A, S = spin * 360., np.sign(spin) or 0; h, t0 = np.array(hold['tilt'], float), np.array(hold['turn'], float); lean = np.array(lean, float); F = flip * 360.; end = mirror(REACH) if abs(spin * 2) % 2 == 1 else REACH; look = mirror(LOOK) if abs(spin * 2) % 2 == 1 else LOOK
    at = lambda p, yaw, tl, **k: P_(p, turn=(yaw, 0, 0) if spin else k.pop('turn', (0, 0, 0)), tilt=tuple(tl), **k)
    # the hang: the tweak grows, he winds up, his free arm balances
    a = P_(hold, turn=tuple(t0 * .4 + [-.35 * wind * S, 0, 0]), tilt=tuple(h * .45 + [0, 10 * flip]), hips=tuple(np.array(hold['hips']) + [0, .014, 0])); b = P_(hold, turn=tuple(t0 * .8 + [-wind * S, 0, 0]), tilt=tuple(h * .8 + [-6 * S, 26 * flip]))
    K_ = [(0, POP), (.30, a), (.80, b)]
    if spin or flip:
        f = lambda u: (A * u if spin else 0, lean + [0, F * u]) if flip else (A * u, lean)
        for t, p, u, w in ((.94, P_(hold), .15, .7), (keep, P_(hold), .46, 1.), (keep + .16, P_(SMALL, **FREE), .67, .9), (1.62, P_(SMALL, **FREE), .89, .5), (1.80, P_(look, **FREE), .985, .1)): y, l = A * u, lean * w + h * max(0, 1 - 1.4 * u) * (0 if flip else 1) + [0, F * u]; K_.append((t, P_(p, turn=(y, 0, 0), tilt=tuple(l))))
        K_ += [(1.90, P_(look, turn=(A, 0, 0), tilt=(0, F))), (2.0, P_(end, turn=(A, 0, 0), tilt=(0, F)))]
    else:
        st = np.array(style or (0, 0, 0), float); full = P_(hold, turn=tuple(t0 + st), tilt=tuple(h * 1.15 * peak)); K_ += [(.95, full), (1.46, P_(full, turn=tuple(t0 + st * 1.25), tilt=tuple(h * 1.35 * peak), hips=tuple(np.array(hold['hips']) * [1, .94, 1]))), (1.72, P_(LOOK, **FREE, turn=tuple(st * .3), tilt=tuple(h * .2))), (1.88, LOOK), (2.0, REACH)]
    return 2.0, False, lambda t: at_time(K_, t), None


def cork(keys, T): return T, False, lambda t: at_time(keys, t), None
two = lambda p, cone, own, **k: P_(p, cone=tuple(CORK_AXIS), precess=cone, turn=(own, 0, 0), **k)
HANGM = P_(MELON, tilt=(0, 0), hips=(.0, .200, -.055))
DOUBLE = [(0, two(POP, 0, 0)), (.30, two(HANG, 18, 4)), (.80, two(HANG, 36, 8)), (.95, two(BALL, 118, 46)), (1.12, two(BALL, 280, 130)), (1.27, two(BALL, 420, 206)), (1.46, two(BALL, 575, 284)), (1.64, two(SPOT, 676, 337)), (1.84, two(SPOT, 718, 359)), (2.0, two(REACH, 720, 360))]
BIG = [(0, two(POP, 0, 0)), (.30, two(HANG, 18, 4)), (.80, two(HANG, 36, 8)), (.96, two(BALL, 120, 56)), (1.16, two(BALL, 250, 126)), (1.36, two(SMALL, 338, 168)), (1.52, two(mirror(LOOK), 366, 182)), (1.70, two(mirror(HANG), 378, 186)), (2.20, two(mirror(HANG), 398, 194)), (2.36, two(BALL, 490, 240)), (2.56, two(BALL, 625, 306)), (2.76, two(SPOT, 696, 346)), (2.94, two(SPOT, 720, 360)), (3.14, two(SPOT, 720, 360)), (3.4, two(REACH, 720, 360))]
# landing backwards after 540 and 900: he slides round in the powder, the leading edge up, and rides on
def round_(sg): e = 13 * sg; return once([(0, P_(mirror(REACH), turn=(180 * sg, 0, 0))), (.09, P_(mirror(STOMP), turn=(188 * sg, 0, 0))), (.18, P_(mirror(STOMP), turn=(204 * sg, 0, 0), **edge(.4 * e))), (.36, P_(STOMP, turn=(276 * sg, 0, 0), **edge(e), hips=(-.01, .165, -.085 + .05 * sg), chest=(20, 60, 0), head=(60 - 30 * sg, 0, 0))), (.54, P_(CROUCH, turn=(340 * sg, 0, 0), **edge(.4 * e))), (.70, P_(RIDE0, turn=(360 * sg, 0, 0)))], 0.)
CLIPS.update({
    'trick_method': trick(METHOD, style=(-34, 0, 0)), 'trick_indy': trick(INDY, style=(26, 0, -10)), 'trick_stalefish': trick(STALE, style=(34, 0, 8)), 'trick_japan': trick(JAPAN, style=(-30, 0, 0)),
    'trick_fs360': trick(MELON, 1, lean=(-10, 6)), 'trick_fs540': trick(MUTE, 1.5, lean=(-22, 8)), 'trick_fs720': trick(STALE, 2, lean=(-30, 14)), 'trick_fs900': trick(INDY, 2.5, lean=(-38, 16), keep=1.10),
    'trick_bs360': trick(INDY, -1, lean=(12, 6)), 'trick_bs540': trick(STALE, -1.5, lean=(24, 8)), 'trick_bs720': trick(MELON, -2, lean=(32, 12)), 'trick_bs900': trick(MUTE, -2.5, lean=(40, 14), keep=1.10),
    'trick_backflip': trick(INDY, flip=1, lean=(0, 0)), 'trick_doublecork': cork(DOUBLE, 2.0), 'trick_big': cork(BIG, 3.4), 'land_fs': round_(1), 'land_bs': round_(-1)})

# ---- on the rail (it runs along +X under the middle of the board). rail_wait: the question is open. The others: out of it in .25 s, the trick, and in the last .2 s straight again and loaded for the hop off. The board always lies on the rail (lowest point 0), except in the little hop
WAIT = P_(hips=(0, .185, -.070), pelvis=(6, 42, 0), chest=(14, 58, 0), head=(76, 8, 0), handL=(1.05, .10, .10), handR=(1.05, .15, .0), elbow=(.9, .2, -.4), kneeL=(.9, .3, 1), kneeR=(.8, .3, 1), shrug=(10, 10))
def rail_wait(t):
    a = TAU * t / 2.; s = np.sin; return add(WAIT, chest=(5 * s(a), 3 * s(2 * a), 12 * s(a + .3) + 4 * s(2 * a)), pelvis=(0, 0, 6 * s(a + 1.)), hips=(0, .008 * s(2 * a), -.012 * s(a)), board=(1.5 * s(a), 3 * s(a + .5), 0), head=(2 * s(a), 0, -6 * s(a + .3)), handL=(0, .45 * s(a + .4), .15 * s(2 * a)), handR=(0, -.45 * s(a + .4), .15 * s(2 * a + 1)))
W0 = rail_wait(0.)
LOW = P_(WAIT, hips=(-.02, .124, -.105), pelvis=(14, 54, -4), chest=(26, 70, -10), head=(80, 8, 0), handL=(1.05, .12, .25), handR=(1.05, .42, -.20), shrug=(8, 14))                       # 50-50: down to the knees, arms wide
ACR = P_(turn=(88, 0, 0), hips=(0, .165, -.055), pelvis=(0, 40, 0), chest=(-10, 52, 0), head=(-4, 14, 0), handL=(1.1, .35, .15), handR=(1.1, .30, .05), elbow=(.9, .2, -.4), knee=(.8, .3, 1), board=(0, -5, 0), shrug=(12, 12))                             # boardslide: across, chest to the front
LIP = P_(turn=(-88, 0, 0), hips=(0, .170, -.045), pelvis=(24, 34, 0), chest=(62, 40, -6), head=(112, 14, -6), handL=(1.1, .40, .05), handR=(1.1, .15, .30), elbow=(.9, .2, -.4), knee=(.8, .3, 1), board=(0, 5, 0), shrug=(14, 10))                     # lipslide: across the other way, his back to the front, looks over the shoulder
NOSE = P_(hips=(.150, .235, -.050), pelvis=(26, 34, -22), chest=(44, 44, -34), head=(82, 4, -8), board=(0, 0, -21), handL=(.95, .10, .45), handR=(1.05, .85, -.25), elbow=(.9, .2, -.4), kneeL=(1.0, .4, 1), kneeR=(.4, .3, 1), shrug=(4, 22))                # nose press: all weight over the front foot, the tail high
def rail(hold, wob, hop=.05, more={}):
    b = P_(hold, **more); K_ = [(0, W0), (.10, P_(WAIT, hips=(0, .215, -.060), turn=tuple(np.array(hold['turn'], float) * .25))), (.26, hold), (.80, b), (1.32, hold), (1.46, P_(WAIT, turn=tuple(np.array(hold['turn'], float) * .12))), (1.60, W0)]
    def at(t): k = np.clip((t - .2) / .15, 0, 1) * np.clip((1.36 - t) / .15, 0, 1); s = np.sin; return add(at_time(K_, t), chest=(0, 0, 9 * k * s(TAU * 1.9 * t)), board=(2.5 * k * s(TAU * 2.3 * t), wob * k * s(TAU * 2.9 * t), 0), handL=(0, .28 * k * s(TAU * 1.9 * t + .5), 0), handR=(0, -.28 * k * s(TAU * 1.9 * t + .5), 0))
    return 1.6, False, at, hops([(.06, .24, hop), (1.34, 1.48, hop * .6)])


CLIPS.update({'rail_wait': (2., True, rail_wait, 0.), 'rail_5050': rail(LOW, 2, .03, dict(hips=(-.03, .114, -.112), chest=(30, 76, -14), handL=(1.05, .02, .30), handR=(1.05, .60, -.20))), 'rail_boardslide': rail(ACR, 3, more=dict(turn=(96, 0, 0), chest=(-16, 58, 0))), 'rail_lipslide': rail(LIP, 3, more=dict(turn=(-97, 0, 0), hips=(0, .158, -.050))), 'rail_nosepress': rail(NOSE, 2, .03, dict(board=(0, 0, -25), hips=(.165, .228, -.050)))})
