"""The new bike clips: the held bend (left, right), the pump over the rollers, the deep landing, the crouch before a lip.
A pose is solved from what must be true: hands on the grips and feet on the pedals (in the clip AND in every mix with 'ready'), hips, chest, head,
elbows and knees where the moment wants them. Same method as ../jetski-carve/jr_solve.py; here the feet stand on turning pedals and the bike leans under the rider.
Frame for all goals: the 'trick' node: + x = his left, + y up, + z forward, metres before the game's 1.3; turns in degrees: + yaw looks left, + pitch leans forward, + roll leans RIGHT."""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'jetski-carve')]
import numpy as np
from jr_rig import *
from jr_solve import JOINTS, W_MIX, euler
from jr_clips import path
BASE, GROUND, STEER = 'ready', -.289, np.array([0, .941, .337]) / np.hypot(.941, .337); L_, R_ = 'Left', 'Right'


class Body:
    def __init__(s, r, base=BASE, still=False):
        """base: the clip all goals start from and that every mix is checked against; still: only its first pose"""
        s.base, s.still = base, still; s.r = r; X = s.X = {k.split('.')[0]: i for k, i in r.ix.items()}; s.bars, s.bike, s.trick, s.crank = X['fork_bars'], X['mtb_bike'], X['trick'], X.get('crank'); s.turns = s.crank is not None and any(n == s.crank for n, *_ in r.channels(BASE))
        s.deck = {L_: X['pedal_L'], R_: X['pedal_R']} if s.turns else {L_: s.bike, R_: s.bike}; s.j = [X[b] for b in JOINTS]; need = set()
        for i in s.j + [s.bars, X['LeftToeBase'], X['RightToeBase'], *s.deck.values()]:
            while i >= 0: need.add(i); i = r.par[i]
        s.order = [i for i in r.order if i in need]; T, R = s.ref(0.0); P, Q = r.fk(T, R, s.order); s.P0, s.Q0 = P, Q; q = Q[s.bike]; s.side = {}
        for side, sg in ((L_, 1), (R_, -1)):
            h, f, toe, d = X[side + 'Hand'], X[side + 'Foot'], X[side + 'ToeBase'], s.deck[side]; ax = qrot(q, np.array([-sg, 0, 0.])); g = P[h] + .012 * ax; pts = np.stack([g, g + .04 * ax, g - .04 * ax])      # (three points along the grip)
            soles = np.stack([P[f] * [1, 0, 1] + [0, P[toe][1], 0], P[toe], P[toe] + .03 * ax])
            s.side[side] = dict(sg=sg, h=h, f=f, d=d, bar=qrot(qinv(Q[s.bars]), pts - P[s.bars]), hand=qrot(qinv(Q[h]), pts - P[h]), deck=qrot(qinv(Q[d]), soles - P[d]), foot=qrot(qinv(Q[f]), soles - P[f]), up=qrot(qinv(Q[d]), np.array([0, 1., 0])), left=qrot(qinv(Q[d]), np.array([1., 0, 0])))
        L = lambda *a: sum(np.linalg.norm(P[X[p]] - P[X[q]]) for p, q in zip(a, a[1:])); s.len = (L('LeftUpLeg', 'LeftLeg', 'LeftFoot'), L('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck'), L('LeftArm', 'LeftForeArm', 'LeftHand'))
        s.up = {side: qrot(qinv(Q[X[side + 'Shoulder']]), np.array([0, 0, 1.])) for side in (L_, R_)}; s.hinge = {}
        for side in (L_, R_):
            for up, lo, en in (('Arm', 'ForeArm', 'Hand'), ('UpLeg', 'Leg', 'Foot')):
                a, b, c = (P[X[side + k]] for k in (up, lo, en)); n = np.cross(b - a, c - b); s.hinge[side + lo] = qrot(qinv(Q[X[side + lo]]), n / max(np.linalg.norm(n), 1e-9))

    def ref(s, u): a, d = s.r.start(s.base), s.r.dur(s.base); return s.r.sample(s.base, a + (0 if s.still else u % 1.) * (d - a))

    def bikepose(s, T, R, G):
        """the bike of these goals: bars (+ = left), roll about the line where the tyres stand, pitch about the middle, cranks (+ = the left foot goes down), heel (+ = heels down)"""
        T, R = T.copy(), R.copy(); R[s.bars] = qmul(R[s.bars], axis(STEER, G.get('bars', 0))); k = s.r.SW[s.bike] / s.r.SW[s.trick]; piv = T[s.bike] + [0, GROUND * k, 0]
        q = euler(G.get('yaw', 0), G.get('pitch', 0), G.get('roll', 0)); piv = T[s.bike] if G.get('free') else piv; T[s.bike] = piv + qrot(q, T[s.bike] - piv) + [0, G.get('rise', 0), 0]; R[s.bike] = qmul(q, R[s.bike])
        if s.turns:
            c = G.get('crank', 0); R[s.crank] = qmul(R[s.crank], axis([1, 0, 0], c)); h = G.get('heel', (0, 0))
            for side, a in zip((L_, R_), h): R[s.deck[side]] = qmul(R[s.deck[side]], axis([1, 0, 0], -c + a))
        return T, R

    def pose(s, x, T, R):
        x = np.asarray(x); T = np.broadcast_to(T, x.shape[:-1] + T.shape).copy(); R = np.broadcast_to(R, x.shape[:-1] + R.shape).copy(); T[..., s.X['Hips'], :] += qrot(qinv(s.Qa), x[..., :3])
        R[..., s.j, :] = qmul(R[..., s.j, :], qexp(x[..., 3:].reshape(x.shape[:-1] + (-1, 3)))); return T, R

    def touch(s, T, R, out=(0., 0., 0., 0.)):
        """how far (metres) 3 points of each hand are from the grip and 3 of each foot from the pedal: (..., 4, 3, 3). out: left and right foot turned on the pedal (degrees, + = to his left) and slid to his left (metres)"""
        P, Q = s.r.fk(T, R, s.order); D = []
        for k, d in s.side.items(): D.append(P[..., d['h'], None, :] + qrot(Q[..., d['h'], None, :], d['hand']) - P[..., s.bars, None, :] - qrot(Q[..., s.bars, None, :], d['bar']))
        for n, d in enumerate(s.side.values()):
            b = d['deck'][1] + qrot(axis(d['up'], out[n]), d['deck'] - d['deck'][1]) + out[2 + n] * d['left']; D.append(P[..., d['f'], None, :] + qrot(Q[..., d['f'], None, :], d['foot']) - P[..., d['d'], None, :] - qrot(Q[..., d['d'], None, :], b))
        return np.stack(D, -3), P, Q

    def solve(s, G, u=0., x0=None, it=30, near=0.):
        """G: the goals; near: stay close to x0 (keeps a loop calm). Returns the pose, x and 'ready' at the same moment"""
        T0, R0 = s.ref(u); Tb, Rb = s.bikepose(T0, R0, G); X = s.X; s.Qa = s.r.fk(T0, R0, s.order)[1][s.r.par[X['Hips']]]; n = 3 + 3 * len(JOINTS); jx = {b: slice(3 + 3 * i, 6 + 3 * i) for i, b in enumerate(JOINTS)}; prior = np.zeros(n); P0, Q0 = s.r.fk(T0, R0, s.order)
        for b in JOINTS: prior[jx[b]] = {'Shoulder': .10, 'Arm': .015, 'ForeArm': .012, 'Hand': .03, 'UpLeg': .012, 'Leg': .012, 'Foot': .02, 'Hips': .004, 'Neck': .04, 'Head': .03}.get(b.replace(L_, '').replace(R_, ''), .09 * G.get('stiff', 1.))
        l0 = lambda b: P0[X[b]] - P0[s.trick]; fy = G.get('feet', (0.,) * 4); hard = np.ones((4, 3, 3)); hard[2:, :, 1] = 2.5

        def res(x):
            T, R = s.pose(x, Tb, Rb); c, P, Q = s.touch(T, R, fy); r = [(c * hard).reshape(x.shape[:-1] + (-1,)) / .0008]
            for w in W_MIX: cm, _, _ = s.touch(*mix((T0, R0), (T, R), w), [k * w for k in fy]); r.append((cm * hard).reshape(x.shape[:-1] + (-1,)) / np.repeat(G.get('tol4', (G.get('tol_mix', .002),) * 4), 9))
            for (Ta, Ra), sg, fo in G.get('also', ()):                                             # (half and half with another clip that is often there at the same time: sg = its bend, fo = its feet)
                T2, R2 = mix((Ta, Ra), (T, R), .5); R2 = R2.copy(); R2[..., s.bars, :] = qmul(s.r.R0[s.bars], axis(STEER, 5. * sg)); r.append((s.touch(T2, R2, [.5 * k for k in fo])[0] * hard).reshape(x.shape[:-1] + (-1,)) / .004)
            for b, (dv, tol) in G['at'].items(): r.append((P[..., X[b], :] - P[..., s.trick, :] - l0(b) - dv) / tol)
            for b, (q, tol) in G['turn'].items(): r.append(qlog(qmul(Q[..., X[b], :], qinv(qmul(q, Q0[X[b]])))) / np.radians(tol))
            for b, ax in s.hinge.items(): d = x[..., jx[b]]; al = (d * ax).sum(-1, keepdims=True); tw = np.array([0, 1., 0]); t = (d * tw).sum(-1, keepdims=True); r += [(d - al * ax - t * tw) / np.radians(3), t / np.radians(25 if 'Arm' in b else 8)]
            r.append(x * prior / np.radians(1))
            if np.any(near): r.append((x - x0)[..., 3:] * near / np.radians(1))
            return np.concatenate(r, -1)
        x = np.zeros(n) if x0 is None else x0.copy(); lam = 1e-2; f = res(x); e = (f * f).sum(); h = 1e-5
        for _ in range(it):
            J = (res(x + h * np.eye(n)) - f).T / h; A = J.T @ J; g = J.T @ f
            for _ in range(8):
                dx = -np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g); f2 = res(x + dx); e2 = (f2 * f2).sum()
                if e2 < e: break
                lam *= 4
            else: break
            done = e - e2 < 1e-5 * e; x, f, e, lam = x + dx, f2, e2, max(lam / 6, 1e-7)
            if done: break
        return s.pose(x, Tb, Rb), x, (T0, R0)

    def slip(s, pose, ref, w, out=(0.,) * 4):
        """how far hands and feet are off at mix w, millimetres: left hand, right hand, left foot, right foot"""
        c, _, _ = s.touch(*mix(ref, pose, w), [k * w for k in out]); return np.linalg.norm(c, axis=-1).max(-1) * 1000


# ---------------------------------------------------------------- what each moment wants (made for Foxino; legs, back and arms of the others scale it)
CARVE = dict(bars=10, roll=8, crank=62, heel=8, hips=(-.012, -.012, .030), pelvis=(14, -4, 2), chest=(20, -8, -2), neck=(.022, .022, .018), head=(44, -6, 16), knee_in=(.060, .020, .010), elbow_out=(-.018, .030, -.010), foot_in=16, slow=1., stiff=1.)
PUMP = dict(crest=(0, -.036, -.030), dip=(0, .075, .055), chest=(7, -14), neck=(-.030, .060), head=(-4, 5), knee=.030, elbow=.030, late=(.05, .10), stiff=1.)
LAND = dict(reach=.050, deep=.064, over=.026, back=.034, chest=18, neck=.066, head=15, knee=.052, elbow=.038, late=(.045, .10), stiff=1.)
SPRING = dict(pull=1.)
DROP = dict(reach=.056, deep=.088, over=.018, back=.040, chest=24, neck=.094, head=20, knee=.070, elbow=.052, late=(.030, .075), stiff=1., fast=1.)      # the root drop: both wheels hard down, very deep, back up quickly
CROUCH = dict(hips=(0, -.034, -.022), neck=(0, -.040, .012), chest=8, head=-8, knee=.026, elbow=.030, stiff=1.)
# (bars: the same 10 degrees for everybody and still, because the game's code turns the fork: steer = 10 degrees x (weight of carve_left - weight of carve_right))
STYLE = {'hare': dict(carve=dict(roll=5, neck=(.020, .046, -.004), head=(38, -8, 14), hips=(-.012, -.006, .018))), 'bear': dict(carve=dict(slow=1.3), land=dict(late=(.060, .13), over=.018))}


def flex(kl, ka, knee, elbow):
    """knees and elbows out (metres, both sides)"""
    m = np.array([-1, 1, 1.]); k, e = np.array([knee, 0, 0]) * kl, np.array([elbow, .2 * elbow, 0]) * ka; return {'LeftLeg': (k, .02), 'RightLeg': (k * m, .02), 'LeftForeArm': (e, .015), 'RightForeArm': (e * m, .015)}


def carve(sg, u, C, k, wob=1.):
    """one moment of the held bend; sg + 1 = left, u = place in the loop"""
    w = lambda n, ph=0.: wob * C['slow'] * np.sin(2 * np.pi * (n * u - ph)); kl, kb, ka = k; m = np.array([sg, 1, 1.]); V = lambda n, f: np.array(C[n]) * m * f; inn, out = (L_, R_) if sg > 0 else (R_, L_); y, p, r = C['chest']; hy, hp, hr = C['head']; py, pp, pr = C['pelvis']; f = sg * C['foot_in']
    return dict(bars=sg * C['bars'], roll=-sg * (C['roll'] + .8 * w(1, .2)), crank=-sg * C['crank'], heel=(C['heel'],) * 2, feet=(f, 0., 0., 0.) if sg > 0 else (0., f, 0., 0.), stiff=C['stiff'],
                at={'Hips': (V('hips', kl) + [0, .0035 * w(2), 0], .005), 'Neck': (V('neck', kb) + [0, .004 * w(2, .10), 0], .008), inn + 'Leg': (V('knee_in', kl), .008), out + 'ForeArm': (V('elbow_out', ka), .012)},
                turn={'Hips': (euler(sg * py, pp, sg * pr), 5), 'Spine2': (euler(sg * (y + 1.0 * w(1, .15)), p + 1.4 * w(2, .20), sg * (r + 1.0 * w(1, .1))), 4), 'Head': (euler(sg * (hy + 1.5 * w(1, .05)), hp - 1.4 * w(2, .30), sg * (hr + .8 * w(1, .25))), 3)})


def pump(u, C, k):
    """over the rollers: u 0 = on top of one (deep in knees and elbows), .5 = in the dip (long arms and legs, he pushes)"""
    c = lambda ph=0.: .5 + .5 * np.cos(2 * np.pi * (u - ph)); a, b, d = c(), c(C['late'][0]), c(C['late'][1]); kl, kb, ka = k; mixv = lambda n, t: (np.array(C[n][0]) * t + np.array(C[n][1]) * (1 - t)); at = flex(kl, ka, C['knee'] * a, C['elbow'] * b)
    at.update(Hips=((np.array(C['crest']) * a + np.array(C['dip']) * (1 - a)) * kl, .005), Neck=(np.array([0, mixv('neck', b), .25 * mixv('neck', b)]) * kb, .009)); return dict(stiff=C['stiff'], pitch=1.5 * np.sin(2 * np.pi * u), at=at, turn={'Spine2': (euler(0, mixv('chest', b)), 5), 'Head': (euler(0, mixv('head', d)), 3)})


def land(t, C, k):
    """t 0..1: long legs reach for the ground, he goes deep, comes up a little too far, sits right; chest and head come after the hips"""
    kl, kb, ka = k; h = lambda d: path(t - d * np.sin(np.pi * t), [(0, C['reach']), (.13, -C['deep']), (.21, -.94 * C['deep']), (.50, C['over']), (.74, -.2 * C['over']), (1, 0)] if C.get('fast') else [(0, C['reach']), (.17, -C['deep']), (.50, C['over']), (.76, -.25 * C['over']), (1, 0)]); a, b, d = h(0), h(C['late'][0]), h(C['late'][1]); q = lambda v: max(-v, 0) / C['deep']; at = flex(kl, ka, C['knee'] * q(a), C['elbow'] * q(b))
    on = min(1, (1 - t) / .12); at = {n: (v, tol / max(on, .05)) for n, (v, tol) in at.items()}; at.update(Hips=(np.array([0, a, -C['back'] * q(a)]) * kl, .005), Neck=(np.array([0, b * C['neck'] / C['deep'], 0]) * kb, .009))
    return dict(stiff=C['stiff'], pitch=0, at=at, turn={'Spine2': (euler(0, -C['chest'] * b / C['deep']), 5), 'Head': (euler(0, -C['head'] * d / C['deep']), 3)})


def crouch(u, C, k):
    """deep and still before a lip, like a spring; the eyes stay up"""
    w = lambda n, ph=0.: np.sin(2 * np.pi * (n * u - ph)); kl, kb, ka = k; at = flex(kl, ka, C['knee'], C['elbow']); at.update(Hips=(np.array(C['hips']) * kl + [0, .003 * w(2), 0], .005), Neck=(np.array(C['neck']) * kb + [0, .003 * w(2, .1), 0], .009))
    return dict(stiff=C['stiff'], at=at, turn={'Spine2': (euler(0, C['chest'] + 1.0 * w(2, .2)), 5), 'Head': (euler(0, C['head'] - 1.0 * w(2, .3)), 3)})


def spring(B, first, C, k, n=14):
    """from the crouch (first = its pose and x) up to exactly the pose in which the old tricks begin: legs first, then the back, then the head; a little too long on the way. Hands and feet stay where they are"""
    r = B.r; T0, R0 = B.ref(0.); T1, R1 = r.sample('trick_tabletop', 0.); B.Qa = r.fk(T0, R0, B.order)[1][r.par[B.X['Hips']]]; x1 = np.concatenate([qrot(B.Qa, T1[B.X['Hips']] - T0[B.X['Hips']])] + [qlog(qmul(qinv(R0[i]), R1[i])) for i in B.j]); x0 = first[1]; P, REF, F, x = [], [], [], x0
    P0 = r.fk(*first[0], B.order)[0]; P1 = r.fk(T1, R1, B.order)[0]; h, H0 = B.X['Hips'], B.P0[B.X['Hips']]; nk = B.X['Neck']; N0 = B.P0[nk]
    for i in range(n + 1):
        t = i / n; e = lambda a, b, o: path(t, [(0, 0), (a, 0), (b, 1 + o), (1, 1)]); a, b, c = e(.04, .60, .16), e(.14, .74, .16), e(.24, .84, .10); w = np.zeros(len(x0)); w[:] = b
        for q, j in enumerate(JOINTS): w[3 + 3 * q:6 + 3 * q] = a if 'Leg' in j or 'Foot' in j or j == 'Hips' else c if j in ('Neck', 'Head') else b
        g = x0 + (x1 - x0) * w; at = {'Hips': (P0[h] + (P1[h] - P0[h]) * a - H0, .006), 'Neck': (P0[nk] + (P1[nk] - P0[nk]) * b - N0, .010)}
        p, x, q = B.solve(dict(at=at, turn={}, tol_mix=.02, pitch=-6 * C['pull'] * np.sin(np.pi * t) ** 2), 0., x0=g, it=16, near=.35); P.append(p); REF.append(q); F.append((0.,) * 4)
    P[0] = first[0]; P[-1] = (T1, R1); return P, REF, F


# ---- the upright family again, but with hands and feet as in 'ready', so that it mixes with everything new (the old upright clips hold bars and pedals a little differently: 3 cm of slip in a cross-fade)
UP_ = dict(cruise=('stand', 40, 0), pedal_sit=('pedal', 24, 1), tuck_low=('tuck', 20, 0)); BACK = {'cruise': (-.040, .036, -13), 'pedal_sit': (-.034, .030, -11), 'tuck_low': (.012, -.012, 5)}      # (neck back, neck up, chest: + = forward)
def like(B, clip, u, name, also=()):
    """goals that copy the posture of an old clip at place u of its loop"""
    r = B.r; a, d = r.start(clip), r.dur(clip); T, R = r.sample(clip, a + (u % 1.) * (d - a)); P, Q = r.fk(T, R, B.order); T0, R0 = B.ref(0. if UP_[name][2] else u); P0, Q0 = r.fk(T0, R0, B.order); X = B.X; o = P[B.trick] - P0[B.trick]; dv = lambda b: P[X[b]] - P0[X[b]] - o; dq = lambda b: qmul(Q[X[b]], qinv(Q0[X[b]])); bk = BACK[name]
    if name == 'cruise': w = lambda n, ph=0.: np.sin(2 * np.pi * (n * u - ph))
    else: w = lambda n, ph=0.: 0.
    at = {'Hips': (dv('Hips') + [0, .003 * w(2), 0], .005), 'Neck': (dv('Neck') + [0, bk[1] + .003 * w(2, .1), bk[0]], .007)}
    for b in ('LeftForeArm', 'RightForeArm'): at[b] = (dv(b), .03)
    if not (UP_[name][2] and B.turns):
        for b in ('LeftLeg', 'RightLeg'): at[b] = (dv(b), .02)
    G = dict(at=at, turn={'Hips': (dq('Hips'), 6), 'Spine2': (qmul(euler(1.2 * w(1), bk[2] + .8 * w(2, .15)), dq('Spine2')), 5), 'Head': (qmul(euler(2.5 * w(1, .1), -1.0 * w(2, .3)), dq('Head')), 3)})
    if UP_[name][2] and B.turns:                                                          # (his own old pedal strokes: the crank's turn against 'ready')
        c = np.degrees(qlog(qmul(qinv(R0[B.crank]), R[B.crank])))[0]; f = .03 + .6 * abs(np.sin(np.radians(c) / 2)); G.update(crank=c, tol4=(.004, .004, f, f))                     # (the feet can only fit where the cranks are level; the hands always)
    if also: G['also'] = also
    return G


# ---- the slow-motion hang: a big whip. The whole bike comes round so that one sees its side from behind, he twists back and looks at the landing. Mixes with the first pose of every trick
HANG = dict(trick=(24, -7, -16), bike=(17, -5, -19), hips=(.030, .046, -.012), neck=(.020, .034, -.004), chest=(-13, 2, 7), head=(-27, 4, 12), knee=(-.050, .015, .0), sway=1.)
def hang(u, C, k):
    w = lambda n, ph=0.: C['sway'] * np.sin(2 * np.pi * (n * u - ph)); kl, kb, ka = k; V = lambda n, f: np.array(C[n]) * f; y, p, q = C['bike']
    return dict(free=True, yaw=y + 2.5 * w(1, .1), pitch=p + 1.5 * w(1, .3), roll=q + 3 * w(1, .1), at={'Hips': (V('hips', kl) + [0, .006 * w(1, .55), 0], .008), 'Neck': (V('neck', kb) + [0, .006 * w(1, .6), 0], .010), 'RightLeg': (V('knee', kl), .02)},
                turn={'Spine2': (euler(C['chest'][0], C['chest'][1] + 1.5 * w(1, .35), C['chest'][2]), 5), 'Head': (euler(C['head'][0] - 2 * w(1, .15), C['head'][1] - 1.5 * w(1, .4), C['head'][2]), 3)})


def loop(B, goals, n, ref=lambda u: u):
    """n + 1 poses (the last = the first) and 'ready' at the same moments"""
    x = B.solve(goals(0.), ref(0.), it=60)[1]; P, REF, F = [], [], []; x0 = x
    for i in range(n + 1): G = goals((i % n) / n); p, x, q = B.solve(G, ref((i % n) / n), x0=x0, it=14, near=.06); P.append(p); REF.append(q); F.append(G.get('feet', (0.,) * 4))
    return P, REF, F


def settings(who): st = STYLE.get(who, {}); return [{**D, **st.get(n, {})} for n, D in (('carve', CARVE), ('drop', DROP), ('hang', HANG), ('pump', PUMP), ('land', LAND), ('crouch', CROUCH), ('spring', SPRING))]


def all_clips(B, who, k, only=None, saved=None):
    """saved(clip) = the first pose of a clip made before; result: {name: (poses, 'ready' at the same moments, feet, seconds)}"""
    C, DR, H, U, A, D, S = settings(who); out = {}; d = B.r.dur(BASE); fr = lambda n: only is None or n in only
    if fr('carve_left'): out['carve_left'] = loop(B, lambda u: carve(1, u, C, k), 32) + (d,)
    if fr('carve_right'): out['carve_right'] = loop(B, lambda u: carve(-1, u, C, k), 32) + (d,)
    if fr('pump_roll'): out['pump_roll'] = loop(B, lambda u: pump(u, U, k), 24, lambda u: 0.) + (.5,)
    for name, Z, sec in (('land_deep', A, .7), ('land_drop', DR, .6)):
        if not fr(name): continue
        P, REF, F, x = [], [], [], None
        for i in range(29): p, x, q = B.solve(land(i / 28, Z, k), 0., x0=x, it=40 if x is None else 14, near=0. if i in (0, 28) else .03); P.append(p); REF.append(q); F.append((0.,) * 4)
        out[name] = (P, REF, F, sec)
    if fr('crouch'): out['crouch'] = loop(B, lambda u: crouch(u, D, k), 30) + (d,)
    for name, (clip, n, one) in UP_.items():                                                  # (the bends come in while he sits, pedals or tucks: fit those halves too)
        if not fr(name): continue
        first = lambda c: out[c][0][0] if c in out else saved(c); ft = C['foot_in']; also = [(first('carve_left'), 1, (ft, 0, 0, 0)), (first('carve_right'), -1, (0, -ft, 0, 0))]
        also = [] if name == 'pedal_sit' else also + [(first({'cruise': 'crouch', 'tuck_low': 'cruise'}[name]), 0, (0,) * 4)]
        out[name] = loop(B, lambda u: like(B, clip, u, name, also), n, (lambda u: 0.) if one else (lambda u: u)) + (d if name == 'cruise' else B.r.dur(clip),)
    if fr('hang'):
        Z = Body(B.r, 'trick_tabletop', True); P, REF, F = loop(Z, lambda u: hang(u, H, k), 36, lambda u: 0.)
        for i, (T, R) in enumerate(P): w = np.sin(2 * np.pi * i / 36); y, p, q = H['trick']; R[B.trick] = euler(y + 3 * w, p, q + 2.5 * np.sin(2 * np.pi * (i / 36 - .12))); T[B.trick] = T[B.trick] + [0, .010 * np.sin(2 * np.pi * (i / 36 - .3)), 0]
        out['hang'] = (P, REF, F, 3.)
    if fr('spring'): out['spring'] = spring(B, B.solve(crouch(0., D, k), 0., it=60), S, k) + (.24,)
    return out


def slips(B, P, REF, F): return {w: np.max([B.slip(p, q, w, f) for p, q, f in zip(P, REF, F)], 0).round(1).tolist() for w in (0, .25, .5, .75, 1)}
