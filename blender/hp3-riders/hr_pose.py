"""The puppet for the snowboarders: boots are locked to the board, hips, chest and head get their own absolute turn, hands reach for a place (on the board, in the snow, beside the chest).
Frame of the file: +X = nose of the board (the way he rides), +Z = his toes, +Y = up; the game turns +X to its forward. Degrees everywhere.
A turn is (yaw, pitch, roll): + yaw = he turns from his toes towards the nose, + pitch = bows forward over his toes, + roll = leans over to the TAIL side (his right).
The board's turn is (yaw, edge, nose): + yaw = the nose swings to the heel side, + edge = the TOE edge goes down, + nose = the nose goes up."""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from hr_rig import *
AX = np.eye(3); unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9)
def E(a): return qmul(axis(AX[1], a[0]), qmul(axis(AX[0], a[1]), axis(AX[2], a[2])))                      # body
def EB(a): return qmul(axis(AX[1], a[0]), qmul(axis(AX[2], a[2]), axis(AX[0], a[1])))                     # board: yaw, then nose, then edge
def frame(d, n): d = unit(d); n = unit(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)


def quat(M):
    """rotation matrix -> x y z w"""
    U, _, Vt = np.linalg.svd(M); M = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt; K = np.array([[M[0, 0] - M[1, 1] - M[2, 2], 0, 0, 0], [M[0, 1] + M[1, 0], M[1, 1] - M[0, 0] - M[2, 2], 0, 0], [M[0, 2] + M[2, 0], M[1, 2] + M[2, 1], M[2, 2] - M[0, 0] - M[1, 1], 0], [M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1], np.trace(M)]]) / 3
    w, v = np.linalg.eigh(K); q = v[:, np.argmax(w)]; return q if q[3] >= 0 else -q


def curve(keys, t):
    """soft curve through all keys that never goes past one (monotone cubic); keys = [(time, vector)]"""
    X = np.array([k[0] for k in keys], float); Y = np.array([np.ravel(k[1]) for k in keys], float); t = float(np.clip(t, X[0], X[-1]))
    if len(X) == 1: return Y[0]
    h = np.diff(X)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y)
    for i in range(1, len(X) - 1): a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a * b > 0, a, 1) + w2 / np.where(a * b > 0, b, 1)), 0)
    i = int(np.clip(np.searchsorted(X, t, 'right') - 1, 0, len(X) - 2)); u = (t - X[i]) / h[i, 0]; return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)


# one pose. hips: place from the middle of the board (metres of the file; the game shows them 1.33 times larger). hand: from the shoulder in arm lengths, in the chest's frame (x = outwards, y = up, z = forward).
# grab: (weight, x, y, z) = the hand's middle ON the board, in the board's own frame, metres. snow: like grab but in the frame of the whole figure. elbow, knee: where they point (chest frame / figure's frame, x = outwards).
REST = dict(turn=(0, 0, 0), at=(0, 0, 0), precess=(0,), cone=(0, 0, 0), tilt=(0, 0), board=(0, 0, 0), lift=(0, 0, 0), hips=(0, .25, -.02), pelvis=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), handL=(.6, -.6, .3), handR=(.6, -.6, .3), elbowL=(.7, -.4, -.8), elbowR=(.7, -.4, -.8), wristL=(0, 0), wristR=(0, 0),
            grabL=(0, 0, 0, 0), grabR=(0, 0, 0, 0), snowL=(0, 0, 0, 0), snowR=(0, 0, 0, 0), kneeL=(.55, .25, 1), kneeR=(.55, .25, 1), shrug=(0, 0), low=(0,))


def P_(base=None, **k):
    """a pose from another one; hand=, elbow=, knee=, wrist= set both sides"""
    p = {**REST, **(base or {})}
    for n, v in k.items():
        v = (v,) if np.isscalar(v) else v
        if n in ('hand', 'knee', 'elbow', 'wrist'): p[n + 'L'] = p[n + 'R'] = v
        else: assert n in p, n; p[n] = v
    return p


NAMES = list(REST); SIZE = [len(np.ravel(REST[n])) for n in NAMES]; CUT = np.cumsum(SIZE)[:-1]
vec = lambda p: np.concatenate([np.ravel(np.array(p[n], float)) for n in NAMES]); undo = lambda v: dict(zip(NAMES, np.split(v, CUT)))
def at_time(keys, t): return undo(curve([(k[0], vec(k[1])) for k in keys], t))


class Puppet:
    MID = np.array([0, .30, 0])                                                         # the middle of the figure (about it he flips), from the middle of the board
    CONE = (0., 0., 0.)                                                                 # the axis a cork goes round (in the figure's frame)

    def __init__(s, r, stance=.185, duck=(20, -10), sole=.022):
        s.r = r; X = s.X = {k: i for k, i in r.ix.items()}; P, Q = s.P0, s.Q0 = r.fk(r.T0, r.R0); s.stance, s.duck, s.sole = stance, duck, sole; s.L, s.hinge = {}, {}
        s.off = {i: r.T0[i] * r.SW[r.par[i]] for i in r.order if r.par[i] >= 0}; s.root = r.par[X['Hips']]
        for side in ('Left', 'Right'):
            for a, b, c, n in (('UpLeg', 'Leg', 'Foot', (1, 0, 0)), ('Arm', 'ForeArm', 'Hand', (-1, 0, 0))): i, j, k = X[side + a], X[side + b], X[side + c]; s.L[side + a] = (np.linalg.norm(P[j] - P[i]), np.linalg.norm(P[k] - P[j])); s.hinge[side + a] = np.array(n, float)
        s.hand = np.array([.028, -.062, .012])                                          # from the wrist to the middle of the palm (left hand, rest pose); mirrored for the right
        s.poles, s.seen, s.hide, s.clasp = {}, {}, set(), {}; s.straight = False; s.wider = 0.; s.under = 0.; s.reach = None; s.fold = None; s.deck = None; s.force = None; s.follow = 0; s.kneeto = (.62, .70, .30)
        s.nodes = [X[n] for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head', 'Board')] + [X[a + b] for a in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot')]

    def limb(s, Q, P, side, up, lo, en, tgt, pole):
        X = s.X; a, b, c = X[side + up], X[side + lo], X[side + en]; la, lb = s.L[side + up]; d = tgt - P[a]; D = np.clip(np.linalg.norm(d), np.hypot(la, lb) * .42, (la + lb) * .998); d = unit(d); pl = unit(pole - d * (pole @ d)); key_ = up + str(a); s.seen[key_] = (pl, d)
        if key_ in s.poles: pl = unit(s.poles[key_] - d * (s.poles[key_] @ d))
        x = (la * la - lb * lb + D * D) / (2 * D); h = np.sqrt(max(la * la - x * x, 0))
        if up == 'UpLeg' and s.deck is not None and h > 1e-4:                               # the knee stays above the deck: as little turned up as that needs
            u = s.deck; top = unit(u - d * (u @ d)); have, need = pl @ u, (lb * .10 - (d * (x - D)) @ u) / h
            if have < need and top @ u > 1e-3:
                t = min(1., need / (top @ u)); sd = pl - top * (pl @ top); sd = unit(sd) if np.linalg.norm(sd) > 1e-6 else unit(np.cross(top, d)); pl = top * t + sd * np.sqrt(1 - t * t)
        mid = P[a] + d * x + pl * h; end = P[a] + d * D
        n = unit(np.cross(pl, d)) if up == 'UpLeg' else unit(np.cross(pl, d)); n = n if np.cross(mid - P[a], end - mid) @ n >= -1e-9 else -n; h0 = s.hinge[side + up]; ub, lb_ = s.P0[b] - s.P0[a], s.P0[c] - s.P0[b]
        Q[a] = qmul(quat(frame(mid - P[a], n) @ frame(ub, h0).T), s.Q0[a]); Q[b] = qmul(quat(frame(end - mid, n) @ frame(lb_, h0).T), s.Q0[b]); P[b], P[c] = mid, end; return np.linalg.norm(tgt - end)

    def ankle(s, side, B, pb):
        sg = 1 if side == 'Left' else -1; f = s.P0[s.X[side + 'Foot']]; q = axis(AX[1], s.duck[0] if sg > 0 else s.duck[1]); v = f * [0, 1, 1] + [0, s.sole, 0]; v = (v if s.straight else qrot(q, v)) + [sg * s.stance, 0, 0]; return pb + qrot(B, v), qmul(B, q)

    def seat(s, h, Dh, B, pb):
        """the hips where both legs can reach their boots (not longer than stretched, not folded through each other)"""
        if s.force is not None: s.moved = 0; return qrot(B, s.force) + pb
        X = s.X; J = [(s.ankle(side, B, pb)[0], qrot(qmul(Dh, s.Q0[X['Hips']]), s.off[X[side + 'UpLeg']]), *s.L[side + 'UpLeg']) for side in ('Left', 'Right')]; h0 = h.copy()
        if s.fold:                                                                       # (short legs, big belly: he is lifted off the board once, never pushed over his boots to the other side)
            u = qrot(B, AX[1]); up = []
            for an, o, la, lb in J: d = h + o - an; a = d @ u; up.append(np.sqrt(max((s.fold * (la + lb)) ** 2 - (d @ d - a * a), 0)) - a)
            h = h + u * max(0., *up)
        for _ in range(60):
            for an, o, la, lb in J:
                d = h + o - an; n = np.linalg.norm(d); hi, lo = (la + lb) * (.95 if s.fold else .992), np.hypot(la, lb) * .46
                if n > hi: h = h - d / n * (n - hi)
                elif n < lo and not s.fold: h = h + unit(d + [0, 1e-4, 0]) * (lo - n)
        s.moved = np.linalg.norm(h - h0); return h

    def world(s, p):
        """places and turns of all joints. Foxino on his wide board: when a hand stops short of the edge he grabs, the legs pull the board up to it"""
        P, Q = s.world_(p)
        if s.reach is None or max(p['grabL'][0], p['grabR'][0]) < 1e-3: return P, Q
        q = dict(p)
        for _ in range(3):
            gap = sum(s.gap[k] * p['grab' + k][0] for k in 'LR'); n = np.linalg.norm(gap)
            if n < 5e-4: break
            q['lift'] = np.array(q['lift'], float) - gap * min(1., .05 / n); P, Q = s.world_(q)
        return P, Q

    def world_(s, p):
        X, P, Q, r = s.X, {}, {}, s.r; s.miss = {}; s.gap = {}; B = EB(p['board']); pb = np.array(p['lift'], float); th = p['board'][1]; push = s.wider * np.tanh(th / 7) * np.array([0, np.sin(np.radians(th)), -np.cos(np.radians(th))]); pb = pb + push; s.deck = qrot(B, AX[1]) if s.fold else None; Dh, Dc, Dd = E(p['pelvis']), E(p['chest']), E(p['head']); Dh = slerp(Dh, B, s.follow) if s.follow else Dh; hip = X['Hips']; P[hip] = s.seat(np.array(p['hips'], float) + push, Dh, B, pb); Q[hip] = qmul(Dh, s.Q0[hip]); P[X['Board']] = pb + qrot(B, AX[1]) * s.under; Q[X['Board']] = qmul(B, s.Q0[X['Board']])
        def go(n, d): i = X[n]; P[i] = P[r.par[i]] + qrot(Q[r.par[i]], s.off[i]); Q[i] = qmul(d, s.Q0[i])
        for n, f in (('Spine', .30), ('Spine1', .65), ('Spine2', 1.)): go(n, slerp(Dh, Dc, f))
        go('Neck', slerp(Dc, Dd, .45)); go('Head', Dd)
        for side, sg, k in (('Left', 1, 'L'), ('Right', -1, 'R')):
            m = np.array([sg, 1, 1.]); a, b, h, sh = X[side + 'Arm'], X[side + 'ForeArm'], X[side + 'Hand'], X[side + 'Shoulder']; pole = qrot(Dc, np.array(p['elbow' + k]) * m); L = sum(s.L[side + 'Arm']); q0 = qmul(Dc, axis(AX[2], sg * p['shrug'][0 if sg > 0 else 1])); free = None
            for it in range(4):                                                         # (the shoulder helps when the place is too far for the arm)
                go(side + 'Shoulder', q0); P[a] = P[sh] + qrot(Q[sh], s.off[a]); tgt = P[a] + qrot(Dc, np.array(p['hand' + k]) * m * L)
                for key, q, o in (('grab', B, pb), ('snow', np.array([0, 0, 0, 1.]), 0)):
                    w = p[key + k][0]
                    if w > 1e-4:
                        g = qrot(q, s.reach(np.array(p[key + k][1:], float)) if s.reach and key == 'grab' else np.array(p[key + k][1:])) + o; dh = unit(g - P[a]); g = s.clasp[k] if key == 'grab' and k in s.clasp else g - dh * np.linalg.norm(s.hand) * .92; tgt = tgt * (1 - w) + g * w
                d = tgt - P[a]; far = np.linalg.norm(d) - L * .985
                if far <= 0 or it == 3: break
                u0 = unit(P[a] - P[sh]); u1 = unit(tgt - P[sh]); ang = np.degrees(np.arccos(np.clip(u0 @ u1, -1, 1))); turn = min(ang, 34 - 9 * it) * min(1., far / .07); q0 = qmul(axis(unit(np.cross(u0, u1)), turn), q0)
            s.miss[side + 'Hand'] = s.limb(Q, P, side, 'Arm', 'ForeArm', 'Hand', tgt, pole); s.gap[k] = tgt - P[h]; f = qmul(Q[b], qinv(s.Q0[b])); bend, twist = p['wrist' + k]; Q[h] = qmul(qmul(f, qmul(axis(unit(s.P0[h] - s.P0[b]), sg * twist), axis(s.hinge[side + 'Arm'], bend))), s.Q0[h])
            # (a knee always bends upwards too: when he sits deep the leg lies flat, and a knee that only points outwards would turn down through the board)
            go(side + 'UpLeg', Dh); i = X[side + 'UpLeg']; an, qf = s.ankle(side, B, pb); s.miss[side + 'Foot'] = s.limb(Q, P, side, 'UpLeg', 'Leg', 'Foot', an, qrot(B, np.array(s.kneeto) * m) if s.fold else qrot(slerp(Dh, B, .6), np.maximum(p['knee' + k], (-9, 1., -9)) * m)); f = X[side + 'Foot']; P[f] = an; Q[f] = qmul(qf, s.Q0[f])
        return P, Q

    def group(s, p):
        """the whole figure: turn (yaw, pitch, roll) and, for corks, precess degrees round the axis CONE; then its place"""
        q = E(p['turn'])
        c = np.array(p['cone'], float); c = c if np.linalg.norm(c) > .1 else s.CONE
        if abs(p['precess'][0]) > 1e-6: q = qmul(axis(unit(c), p['precess'][0]), q)
        a, b = p['tilt']; q = qmul(qmul(axis(AX[0], a), axis(AX[2], b)), q) if abs(a) + abs(b) > 1e-6 else q      # the axis itself leans: a = to his toe side, b = nose up; it does not turn with him
        return q, np.array(p['at'], float) + s.MID - qrot(q, s.MID)

    def local(s, p, y=None):
        """(translations, rotations) of all nodes for the file; the ankles stay exactly on the board. y = height of the lowest point of body and board (None = as posed)"""
        r = s.r; P, Q = s.world(p); g, o = s.group(p); T, R = r.T0.copy(), r.R0.copy()
        for i in s.nodes:
            q = r.par[i]
            if i in (s.X['Hips'], s.X['Board']): T[i] = qrot(g, P[i]) + o; R[i] = qmul(g, Q[i])
            else: R[i] = qmul(qinv(Q[q]), Q[i])
        if y is not None: lo = s.low(T, R); T[s.X['Hips'], 1] += y - lo; T[s.X['Board'], 1] += y - lo
        return T, R

    def low(s, T, R, extra=True):
        v = min(V[:, 1].min() for i, k, V, N, F in s.r.skin(T, R) if i not in s.hide); return min(v, s.boardlow(T, R)) if hasattr(s, 'boardpts') else v

    def boardlow(s, T, R):
        b = s.X['Board']; return (qrot(qmul(R[b], qinv(s.Q0[b])), s.boardpts) + T[b])[:, 1].min()
