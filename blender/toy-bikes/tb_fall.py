"""The funny fall, for all four riders: 'wipeout_air' (0.5 s: he loses the bike in the air) and 'wipeout_fall' (2.2 s from the first touch of the ground:
bump on the bottom, somersault with half a turn, sits facing the camera with a surprised face, shakes his head, jumps back onto the bike that has rolled along on its own).
Nobody is hurt: he bounces like a ball. The clip names start with 'wipeout', so the game's face code goes neutral by itself.
A small puppet instead of the solver of tb_move.py, because here hands and feet are free: hips, back, head and the four limb ends are key-framed, knees and elbows follow (two-bone IK),
and the height comes from the skinned body itself: its lowest point is ON the ground when he touches it, a ball's curve in between.
Frame: ride_root, + x = his left when he rides, + y up, + z forward; metres before the game's 1.3; angles in degrees: + yaw looks left, + pitch leans forward, + roll leans to his right."""
from tb_ride import *
from tb_move import *
from jr_rig import MX
AIR, FALL = .5, 2.2; TOUCH = dict(bump=0., sit=.58, back_on=1.80)              # (seconds in wipeout_fall: dust, sound, squash)


def quat(M):
    """rotation matrix -> x y z w"""
    U, _, Vt = np.linalg.svd(M); M = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt; K = np.array([[M[0, 0] - M[1, 1] - M[2, 2], 0, 0, 0], [M[0, 1] + M[1, 0], M[1, 1] - M[0, 0] - M[2, 2], 0, 0], [M[0, 2] + M[2, 0], M[1, 2] + M[2, 1], M[2, 2] - M[0, 0] - M[1, 1], 0], [M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1], np.trace(M)]]) / 3
    w, v = np.linalg.eigh(K); q = v[:, np.argmax(w)]; return q if q[3] >= 0 else -q


def E(a): return qmul(axis([0, 1, 0], a[0]), qmul(axis([1, 0, 0], a[1]), axis([0, 0, 1], a[2])))
unit = lambda v: v / max(np.linalg.norm(v), 1e-9)
def frame(d, n): d = unit(d); n = unit(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)


def curve(keys, t):
    """soft curve through all keys that never goes past one (monotone cubic); keys = [(time, vector)]"""
    X = np.array([k[0] for k in keys], float); Y = np.array([np.ravel(k[1]) for k in keys], float); t = float(np.clip(t, X[0], X[-1]))
    if len(X) == 1: return Y[0]
    h = np.diff(X)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y)
    for i in range(1, len(X) - 1): a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a * b > 0, a, 1) + w2 / np.where(a * b > 0, b, 1)), 0)
    i = int(np.clip(np.searchsorted(X, t, 'right') - 1, 0, len(X) - 2)); u = (t - X[i]) / h[i, 0]; return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)


# one pose = these numbers. feet: ankle from the hip joint in leg lengths, in the frame of the hips; hands: wrist from the shoulder in arm lengths, in the frame of the chest (x = outwards); knee, elbow = where they point
REST = dict(turn=(0, 0, 0), back=(0, 0, 0), head=(0, 0, 0), footL=(.10, -.95, .05), footR=(.10, -.95, .05), kneeL=(.25, .1, 1), kneeR=(.25, .1, 1), toesL=(0,), toesR=(0,), handL=(.45, -.75, .1), handR=(.45, -.75, .1), elbowL=(.6, -.3, -1), elbowR=(.6, -.3, -1), wristL=(0,), wristR=(0,), shrug=(0,), open=(0,), plant=(0,), at=(0, 0))
def P_(base=None, **k):
    """a pose from another one; foot=, hand=, knee=, elbow=, toes=, wrist= set both sides"""
    p = dict(base or REST)
    for n, v in k.items():
        v = (v,) if np.isscalar(v) else v
        if n in ('foot', 'hand', 'knee', 'elbow', 'toes', 'wrist'): p[n + 'L'] = p[n + 'R'] = v
        else: p[n] = v
    return p


class Puppet:
    def __init__(s, r, B):
        r.skins(); s.r, s.B = r, B; X = s.X = B.X; s.trick = r.T0[B.trick]; A = np.linalg.inv(r.IBM); s.Pb, s.Qb = {}, {}
        for j, a in zip(r.J, A): s.Pb[j], s.Qb[j] = a[:3, 3], quat(a[:3, :3])
        s.up = X['Hips']; s.arm = r.par[s.up]; s.need = [i for i in r.order if i in s.Qb]; s.fing = [X[k] for k in X if 'Hand' in k and k not in ('LeftHand', 'RightHand') and k[-1] != '4']; s.L = {}
        s.off = {i: qrot(qinv(s.Qb[r.par[i]]), s.Pb[i] - s.Pb[r.par[i]]) for i in s.need if r.par[i] in s.Qb}                      # (bones keep their length in every clip: the same offsets as in the rest pose of the file)
        for i in s.off: s.off[i] = r.T0[i] * r.SW[r.par[i]]
        for side in (L_, R_):
            for a, b, c in (('UpLeg', 'Leg', 'Foot'), ('Arm', 'ForeArm', 'Hand')): i, j, k = X[side + a], X[side + b], X[side + c]; s.L[side + a] = (np.linalg.norm(s.off[j]), np.linalg.norm(s.off[k]))
        W = r.skins(); hand = {n for n, j in enumerate(r.J) if any(k in r.name[j] for k in ('Hand', 'ForeArm'))}; s.free = {}
        for i, k, V, N, J, w, F in W:
            if J is not None: s.free[(i, k)] = ~np.isin(J[np.arange(len(J)), w.argmax(1)], list(hand))
        s.reach = 0.                                                                            # (hands on the ground when he sits: how much lower or higher this rider's hands go)
        for _ in range(6):
            T, R = s.local(P_(SIT), .4); g = .4 - s.low(T, R) - .012; h = min(V[~s.free[(i, k)], 1].min() for i, k, V, N, F in r.skin(T, R) if (i, k) in s.free); s.reach -= (h - .4 + g + .006) / sum(s.L['LeftArm'])
        s.reach = float(np.clip(s.reach, -.40, .30))                                             # (short arms: rather a little above the ground than pressed to the body)

    def limb(s, Q, P, side, up, lo, en, tgt, pole):
        """two bones reach for tgt, the middle joint points to pole; sets the world turns of both"""
        X = s.X; a, b, c = X[side + up], X[side + lo], X[side + en]; la, lb = s.L[side + up]; d = tgt - P[a]; D = np.clip(np.linalg.norm(d), abs(la - lb) + .15 * min(la, lb), (la + lb) * .995); d = unit(d); pl = unit(pole - d * (pole @ d)); x = (la * la - lb * lb + D * D) / (2 * D); h = np.sqrt(max(la * la - x * x, 0)); mid = P[a] + d * x + pl * h; end = P[a] + d * D; du, dl = unit(mid - P[a]), unit(end - mid)
        n = np.cross(du, dl); n = unit(np.cross(pl, d)) if np.linalg.norm(n) < 1e-4 else unit(n); n = n if n @ np.cross(pl, d) > 0 else -n; n = -n if np.cross(du, dl) @ n < -1e-6 else n
        nb = qrot(s.Qb[b], s.B.hinge[side + lo]); ub, lb_ = s.Pb[b] - s.Pb[a], s.Pb[c] - s.Pb[b]
        Q[a] = qmul(quat(frame(du, n) @ frame(ub, nb).T), s.Qb[a]); Q[b] = qmul(quat(frame(dl, n) @ frame(lb_, nb).T), s.Qb[b]); P[b], P[c] = mid, end

    def world(s, p, y=.4):
        """the pose as world places and turns of the bones: p = one pose (dict), y = height of the hips"""
        X = s.X; P, Q = {}, {}; Qh = E(p['turn']); Qc = qmul(Qh, E(p['back'])); hip = X['Hips']; P[hip] = np.array([p['at'][0], y, p['at'][1]]); Q[hip] = qmul(Qh, s.Qb[hip])
        def go(n, q): i = X[n]; P[i] = P[s.r.par[i]] + qrot(Q[s.r.par[i]], s.off[i]); Q[i] = qmul(q, s.Qb[i])
        for n, f in (('Spine', 1 / 3), ('Spine1', 2 / 3), ('Spine2', 1.)): go(n, qmul(Qh, E(np.array(p['back']) * f)))
        go('Neck', qmul(Qc, E(np.array(p['head']) * .4))); go('Head', qmul(Qc, E(p['head'])))
        for side, sg, k in ((L_, 1, 'L'), (R_, -1, 'R')):
            m = np.array([sg, 1, 1.]); go(side + 'Shoulder', qmul(Qc, axis([0, 0, 1], sg * p['shrug'][0]))); i = X[side + 'Arm']; P[i] = P[s.r.par[i]] + qrot(Q[s.r.par[i]], s.off[i]); s.limb(Q, P, side, 'Arm', 'ForeArm', 'Hand', P[i] + qrot(Qc, (np.array(p['hand' + k]) + [0, p['plant'][0] * s.reach, 0]) * m * sum(s.L[side + 'Arm'])), qrot(Qc, np.array(p['elbow' + k]) * m))
            f, h = X[side + 'ForeArm'], X[side + 'Hand']; Q[h] = qmul(Q[f], qmul(qmul(qinv(s.Qb[f]), s.Qb[h]), axis(s.B.hinge[side + 'ForeArm'], p['wrist' + k][0])))
            i = X[side + 'UpLeg']; P[i] = P[hip] + qrot(Q[hip], s.off[i]); s.limb(Q, P, side, 'UpLeg', 'Leg', 'Foot', P[i] + qrot(Qh, np.array(p['foot' + k]) * m * sum(s.L[side + 'UpLeg'])), qrot(Qh, np.array(p['knee' + k]) * m)); l, f = X[side + 'Leg'], X[side + 'Foot']; Q[f] = qmul(Q[l], qmul(qmul(qinv(s.Qb[l]), s.Qb[f]), axis(s.B.hinge[side + 'Leg'], p['toes' + k][0])))
        return P, Q

    def local(s, p, y=.4):
        """the pose as the file wants it: (translations, rotations) of all nodes"""
        r = s.r; P, Q = s.world(p, y); T, R = r.T0.copy(), r.R0.copy(); qa = R[s.arm] if r.par[s.arm] < 0 else qmul(R[r.par[s.arm]], R[s.arm]); pa = r.fk(T, R)[0][s.arm]; T[s.up] = qrot(qinv(qa), P[s.up] - pa) / r.SW[s.arm]; R[s.up] = qmul(qinv(qa), Q[s.up])
        for i in s.need:
            if i in Q and i != s.up: R[i] = qmul(qinv(Q[r.par[i]]), Q[i])
            elif i in s.fing: R[i] = slerp(r.R0[i], qmul(qinv(s.Qb[r.par[i]]), s.Qb[i]), p['open'][0])                                   # (0 = the fist of the grip, 1 = the open hand of the file)
            # (toes, eyes and the end of the head stay as in all other clips)
        return T, R

    def low(s, T, R, hands=False):
        """height of the body's lowest point (without the hands: they are put down separately, see reach)"""
        return min(V[s.free[(i, k)] if not hands else ~s.free[(i, k)], 1].min() for i, k, V, N, F in s.r.skin(T, R) if (i, k) in s.free)


# ---------------------------------------------------------------- the poses
TOP = P_(turn=(0, -4, 0), back=(0, 6, 0), foot=(.16, -.72, .30), hand=(.7, .5, .35), elbow=(.8, -.4, -.4), open=.7, shrug=8)
BUMP = P_(turn=(0, -24, 0), back=(0, 14, 0), head=(0, -6, 0), foot=(.30, -.34, .86), toes=-8, hand=(.62, .72, .25), elbow=(.9, .2, -.5), open=.9, shrug=14)
SPLAT = P_(BUMP, turn=(0, -12, 0), back=(0, 34, 0), head=(0, 12, 0), foot=(.34, .02, .92), hand=(.92, .18, .20), shrug=16)
TUCK = P_(foot=(.16, -.30, .42), knee=(.35, .4, 1), back=(0, 46, 0), head=(0, 24, 0), hand=(.12, -.52, .62), elbow=(1, -.2, -.1), toes=10, open=.2)
SIT = P_(turn=(180, 350, 0), back=(0, 8, 0), head=(0, -4, 0), foot=(.42, -.24, .86), knee=(.5, 1, .3), toes=-6, hand=(.58, -.78, -.16), elbow=(.5, .1, -1), wrist=0, open=.9, shrug=4, plant=1, at=(.46, -.05))
CROUCH_ = P_(SIT, turn=(180, 372, 0), back=(0, 22, 0), head=(0, -26, 0), foot=(.34, -.50, .38), knee=(.7, .5, 1), hand=(.50, -.62, .45), open=.5, toes=0, plant=0)
LEAP = P_(turn=(292, 366, 0), back=(0, 8, 0), head=(20, -6, 0), footL=(.62, -.62, .10), footR=(.62, -.62, .10), knee=(.9, .2, .8), hand=(.72, .55, .30), elbow=(.8, -.3, -.4), open=.7, shrug=12, at=(.26, -.02))
SEAT = P_(turn=(360, 370, 0), back=(0, 14, 0), head=(0, -10, 0), foot=(.34, -.72, .16), knee=(.8, .2, 1), hand=(.30, -.05, .80), elbow=(1, -.2, -.3), open=.1, shrug=4, at=(0, -.06))

# time, pose: seconds of 'wipeout_fall'
def shake(y, r=0., c=0.): return P_(SIT, head=(y, -4, r), back=(c, 9, 0))
STORY = [(0, BUMP), (.08, SPLAT), (.20, P_(TUCK, turn=(14, 34, 0), at=(.10, -.03))), (.34, P_(TUCK, turn=(88, 172, 0), at=(.26, -.08))), (.46, P_(TUCK, turn=(156, 294, 0), at=(.38, -.10), foot=(.26, -.34, .60), hand=(.45, .1, .7))),
         (.58, P_(SIT, turn=(180, 338, 0), back=(0, 10, 0), foot=(.40, -.30, .84), hand=(.70, .62, .30), elbow=(.9, .1, -.4), at=(.44, -.10), shrug=14, plant=0)), (.66, P_(SIT, turn=(180, 352, 0), back=(0, 26, 0), head=(0, 14, 0), foot=(.44, -.04, .92), hand=(.92, .05, .15), at=(.455, -.02), shrug=10, plant=0)),
         (.80, P_(SIT, head=(0, -12, 5), at=(.46, .07))), (.98, P_(SIT, head=(5, -10, 10), at=(.46, .10))), (1.06, P_(SIT, head=(0, -6, 6), at=(.46, .10)))] + [(t, P_(shake(y, r, c), at=(.46, .10))) for t, y, r, c in ((1.13, 36, -5, 6), (1.21, -36, 5, -7), (1.29, 30, -4, 6), (1.36, -20, 3, -4), (1.43, 4, 0, 0))] + [
         (1.54, P_(CROUCH_, at=(.46, .10))), (1.60, P_(CROUCH_, turn=(192, 368, 0), foot=(.36, -.80, .20), back=(0, 10, 0), hand=(.6, .1, .5), at=(.44, .09))), (1.70, LEAP), (1.80, SEAT), (FALL, SEAT)]
CONTACT = [(0, .10), (.58, .70), (.78, 1.60)]; HOPS = [(.10, .58, .56), (.70, .78, .06), (1.60, 1.80, None)]      # (on the ground from .. to; in the air from .. to, how high above the line between)
# the bike: time, (x, height of its lowest point | None = ball curve, z), (yaw, pitch, roll)
BIKE_AIR = [(0, (0, 0, 0), (0, 0, 0)), (.14, (-.02, .03, .10), (-4, -6, -5)), (.32, (-.14, .07, .28), (-14, 10, -16)), (AIR, (-.28, .0, .42), (-20, 30, -14))]
BIKE_FALL = [(0, (-.28, .42), (-20, 30, -14)), (.06, (-.31, .43), (-20, 44, -12)), (.20, (-.38, .40), (-14, 140, -4)), (.36, (-.46, .34), (-6, 268, 4)), (.50, (-.50, .30), (0, 352, 8)), (.58, (-.505, .30), (2, 362, -11)), (.70, (-.51, .31), (3, 360, 10)), (.84, (-.51, .33), (2, 360, -8)), (1.00, (-.51, .37), (0, 360, 6)), (1.18, (-.50, .40), (4, 360, -4)), (1.36, (-.42, .36), (14, 358, 5)), (1.54, (-.20, .20), (18, 342, 3)), (1.68, (-.05, .05), (6, 348, 0)), (1.78, (0, 0), (0, 360, 0)), (FALL, (0, 0), (0, 360, 0))]
BIKE_HOPS = [(.06, .52, .38), (.52, .68, .07)]


class Fall:
    def __init__(s, r, who, land):
        """land = the finished 'land_deep' of this rider: its end is the end of the fall"""
        s.r, s.B = r, Body(r); s.p = Puppet(r, s.B); s.land = land; P, W = bike(who, 1); s.pts = []; R0 = r.R0; T, R = r.sample('trick_tabletop', 0.); s.first = (T, R); s.who = who
        for p in P: s.pts.append((p.node if p.node in PIV and p.node != 'pegs' else 'frame', (p.v - PIV[p.node if p.node in PIV else 'frame']) * FLIP))
        for p in W: s.pts += [('wheel_front', p.v * FLIP), ('wheel_rear', p.v * FLIP)]
        s.mid = np.array([0, .02, 0])

    def bike(s, T, R, x, y, z, a):
        """sets the bike: x, z from its place when he rides, y = height of its lowest point (or its own height if y is a tuple)"""
        r = s.r; b = s.B.bike; T, R = T.copy(), R.copy(); q = E(a); T[b] = r.T0[b] + [x, 0, z]; T[b] = T[b] + s.mid - qrot(q, s.mid); R[b] = qmul(q, r.R0[b])
        if isinstance(y, tuple): T[b][1] += y[0]; return T, R
        T[b][1] += y - s.bikelow(T, R); return T, R

    def bikelow(s, T, R):
        r = s.r; P, Q = r.fk(T, R); S = r.SW[s.B.bike]; return min((qrot(Q[r.ix[n]], v * S) + P[r.ix[n]])[:, 1].min() for n, v in s.pts)

    def poses(s, keys, times):
        names = list(REST); size = [len(np.ravel(REST[n])) for n in names]; cut = np.cumsum(size)[:-1]; K = [(t, np.concatenate([np.ravel(np.array(p[n], float)) for n in names])) for t, p in keys]
        return [dict(zip(names, np.split(curve(K, t), cut))) for t in times]

    def heights(s, times, poses, contact, hops, last=None):
        """the hips' height for every moment: lowest point on the ground in contact, a ball's curve in between, never through the ground"""
        fit = lambda p, h=0.: .4 - s.p.low(*s.p.local(p, .4)) + h; at = lambda t: s.poses(STORY, [t])[0]; Y = []
        ends = [(a, b, fit(at(a)) - .012, last if h is None else fit(at(b)) - .012, h) for a, b, h in hops]
        for t, p in zip(times, poses):
            y = fit(p) - .012                                                                     # (12 mm soft)
            for a, b, y0, y1, h in ends:
                if a < t < b: u = (t - a) / (b - a); y = max(y0 + (y1 - y0) * u + 4 * (.30 if h is None else h) * u * (1 - u), y)
            Y.append(y)
        return Y

    def fall(s, fps=30):
        n = round(FALL * fps); times = np.arange(n + 1) / fps; poses = s.poses(STORY, times); r = s.r; B = s.B; ln = len(s.land); seat = lambda u: s.land[int(np.clip(round(u * (ln - 1)), 0, ln - 1))]; lp = lambda u: mix(seat(np.floor(u * (ln - 1)) / (ln - 1)), seat(np.ceil(u * (ln - 1)) / (ln - 1)), u * (ln - 1) % 1)
        on = TOUCH['back_on']; hs = r.fk(*lp(.06))[0][B.X['Hips']][1]; Y = s.heights(times, poses, CONTACT, HOPS, hs); out = []
        bl = lambda t: s.bikelow(*s.bike(*s.first, 0, (0.,), 0, curve([(k[0], k[2]) for k in BIKE_FALL], t))); H = [(a, b, h, -bl(a), -bl(b)) for a, b, h in BIKE_HOPS]
        for t, p, y in zip(times, poses, Y):
            T, R = s.p.local(p, y); w = np.clip((t - (on - .10)) / .10, 0, 1); w = w * w * (3 - 2 * w); u = np.clip((t - (on - .10)) / (FALL - on + .10), 0, 1) ** .9
            if w > 0:
                a = lp(u); T2, R2 = mix((T, R), a, w); T, R = T2, R2
            x, z = curve([(k[0], k[1]) for k in BIKE_FALL], t); a = curve([(k[0], k[2]) for k in BIKE_FALL], t); yb = 0.
            for t0, t1, h, l0, l1 in H:
                if t0 < t < t1: v = (t - t0) / (t1 - t0); c = l0 + (l1 - l0) * v + 4 * h * v * (1 - v); yb = max(0., c + s.bikelow(*s.bike(*s.first, x, (0.,), z, a)))
            if t < on - .02 or u < 1e-6: T, R = s.bike(T, R, x, yb, z, a)
            else: q = s.bike(T, R, x, 0., z, a); k = np.clip((t - on + .02) / .06, 0, 1); l = lp(u); b = B.bike; T, R = q; T[b] = T[b] * (1 - k) + l[0][b] * k; R[b] = slerp(R[b], l[1][b], k)
            out.append((T, R))
        out[-1] = tuple(np.array(v) for v in lp(1.)); return out, times

    def air(s, end, fps=30):
        """he loses the bike: starts exactly like the tricks, legs run in the air, arms turn like a mill, ends exactly where 'wipeout_fall' begins"""
        n = round(AIR * fps); out = []; T0, R0 = s.first; h0 = s.r.fk(T0, R0)[0][s.B.X['Hips']]; h1 = s.r.fk(*end)[0][s.B.X['Hips']]
        for i in range(n + 1):
            t = i / fps; f = t / AIR; ph = 2 * np.pi * 2.1 * f; run = np.sin(np.pi * np.clip((f - .10) / .80, 0, 1)); p = {k: np.array(v, float) for k, v in TOP.items()}; e = {k: np.array(v, float) for k, v in BUMP.items()}; g = np.clip((f - .62) / .38, 0, 1); g = g * g * (3 - 2 * g)
            for sd, o in (('L', 0), ('R', np.pi)): p['foot' + sd] = np.array([.18, -.66 + .20 * np.sin(ph + o), .16 + .46 * np.cos(ph + o)]); p['hand' + sd] = np.array([.62, .10 + .74 * np.sin(1.25 * ph + o + 1), .15 + .60 * np.cos(1.25 * ph + o + 1)])
            p['turn'] = np.array([0, -14 * f, 8 * np.sin(ph * .5) * run]); p['head'] = np.array([-10 * run, 8 * run, 0]); p = {k: p[k] * (1 - g) + e[k] * g for k in p}
            y = h0[1] + (h1[1] - h0[1]) * f + .20 * 4 * f * (1 - f) * .8; p['at'] = np.array([h0[0], h0[2] * (1 - f)]) + np.array([h1[0], h1[2]]) * f; T, R = s.p.local(p, y); w = np.clip((f - .04) / .26, 0, 1); w = w * w * (3 - 2 * w); T, R = mix((T0, R0), (T, R), w)
            v = curve([(k[0], np.r_[k[1], k[2]]) for k in BIKE_AIR], t); b = s.bikelow(*s.bike(T, R, 0, (0.,), 0, (0, 0, 0))); lo = s.bikelow(*s.bike(T, R, v[0], (0.,), v[2], v[3:])); T, R = s.bike(T, R, v[0], ((v[1] + (b * (1 - f) if f < 1 else 0)) - lo,), v[2], v[3:])
            if f < .2: k = (f / .2); T[s.B.bike] = T0[s.B.bike] * (1 - k) + T[s.B.bike] * k; R[s.B.bike] = slerp(R0[s.B.bike], R[s.B.bike], k)
            out.append((T, R))
        out[0] = (T0.copy(), R0.copy()); out[-1] = (end[0].copy(), end[1].copy()); return out, np.arange(n + 1) / fps
