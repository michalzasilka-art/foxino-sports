"""One athlete rig for Foxino's football body (penalty/models/foxino-football.glb as shipped: nothing of the body, its look or its bones is changed). Football and tennis use it.
Everything is in METRES OF THE GAME (he is 1.55 m to the ear tips) and degrees. Frame: +X = his left, +Y up, +Z = the way he looks. The zero point is on the ground under his hips (as the game places him).
A turn is (yaw, pitch, roll): + yaw = to his left, + pitch = bows forward, + roll = leans to his RIGHT.
Pose:
  turn, at      the whole figure turned round its hips / moved (flights, rolls)
  hips          place of the hips (standing: 0, .64, 0)        pelvis, chest, head   their own absolute turns (before `turn`)
  footL, footR  (weight, x, y, z, yaw, pitch): the ball of the foot on this place of the WORLD, heel up by pitch; weight 0 = free
  legL, legR    the free leg: from the hip joint to the ankle in leg lengths, in the pelvis' frame (x = outwards, y up, z forward)   toeL, toeR   foot against the shin, + = pointed
  kneeL, kneeR  where the knee points (pelvis' frame, x = outwards)
  handL, handR  from the shoulder in arm lengths, chest frame (x = outwards)         atL, atR   (weight, x, y, z): the palm on a place of the world        onL, onR   (weight, x, y, z): the palm on a place at his head (metres from the head joint, x = outwards)
  elbowL/R      where the elbow points (chest frame, x = outwards)       wristL/R (bend, side)       palmL/R (weight, x, y, z): the palm looks there (chest frame, x = outwards)       toL/R (weight, x, y, z): the palm looks at this place of the world (a ball)       curlL/R   (fingers, pointing finger): 0 flat, 1 fist
  shrug         shoulders up       ball (weight, x, y, z): the middle of the ball while he has it        grabL/R (weight, x, y, z): the palm lies on the ball, on this side of it (world); where the arm is too short or would go through the ball, the hand slides round the ball towards him        wayL/R (weight, x, y, z): with grab: the fingers point there (world)
  rk (weight, x, y, z): the racket in his right hand points there (his own frame, before `turn`; x = his left); the hand turns round the handle so that the wrist bends least; face (weight, x, y, z): but the palm (one side of the strings) should look there        join (weight, d): the left hand holds the handle too, d metres above the right one
  low (weight, y): the lowest point of him is y metres over the ground (lying, rolling)"""
import sys, os
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from fm_rig import *
AX = np.eye(3); ID = np.array([0, 0, 0, 1.]); unit = lambda v: np.asarray(v, float) / max(np.linalg.norm(v), 1e-9); TAU = 2 * np.pi; GAME = 1.55
HANDLE = (46, .94, .030); SWEET = .4786                                                     # the racket's handle against the fingers (degrees), where it lies in the palm; from the grip to the middle of the strings (metres, as big as Coder 3 draws it)
HERE = os.path.dirname(os.path.abspath(__file__)); BODY = os.path.join(HERE, '../../penalty/models/foxino-football.glb')
def E(a): return qmul(axis(AX[1], a[0]), qmul(axis(AX[0], a[1]), axis(AX[2], a[2])))
def frame(d, n): d = unit(d); n = unit(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)


def quat(M):
    U, _, Vt = np.linalg.svd(M); M = U @ np.diag([1, 1, np.linalg.det(U @ Vt)]) @ Vt; K = np.array([[M[0, 0] - M[1, 1] - M[2, 2], 0, 0, 0], [M[0, 1] + M[1, 0], M[1, 1] - M[0, 0] - M[2, 2], 0, 0], [M[0, 2] + M[2, 0], M[1, 2] + M[2, 1], M[2, 2] - M[0, 0] - M[1, 1], 0], [M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1], np.trace(M)]]) / 3
    w, v = np.linalg.eigh(K); q = v[:, np.argmax(w)]; return q if q[3] >= 0 else -q


REST = dict(turn=(0, 0, 0), at=(0, 0, 0), hips=(0, .62, 0), pelvis=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), footL=(1, .11, 0, .06, 0, 0), footR=(1, -.11, 0, .06, 0, 0), legL=(.1, -.97, .1), legR=(.1, -.97, .1), toeL=(0,), toeR=(0,), kneeL=(.25, .1, 1), kneeR=(.25, .1, 1),
            handL=(.35, -.85, .25), handR=(.35, -.85, .25), atL=(0, 0, 0, 0), atR=(0, 0, 0, 0), onL=(0, 0, 0, 0), onR=(0, 0, 0, 0), elbowL=(.7, -.2, -.8), elbowR=(.7, -.2, -.8), wristL=(0, 0), wristR=(0, 0), palmL=(0, 0, 0, 1), palmR=(0, 0, 0, 1), toL=(0, 0, 0, 0), toR=(0, 0, 0, 0), curlL=(.25, .25), curlR=(.25, .25), shrug=(0, 0), low=(0, 0), ball=(0, 0, 0, 0), grabL=(0, 0, 0, 0), grabR=(0, 0, 0, 0), wayL=(0, 1, 0, 0), wayR=(0, -1, 0, 0), rk=(0, 0, 1, 0), face=(0, 0, 0, 1), join=(0, .1))
PAIRS = ('foot', 'leg', 'toe', 'knee', 'hand', 'at', 'on', 'elbow', 'wrist', 'palm', 'to', 'curl', 'grab', 'way')
NAMES = list(REST); SIZE = [len(REST[n]) for n in NAMES]; CUT = np.cumsum(SIZE)[:-1]


def P_(base=None, **k):
    """a pose from another one; hand=, knee=, curl= ... set both sides (left and right mirrored)"""
    p = {**REST, **(base or {})}
    for n, v in k.items():
        v = (v,) if np.isscalar(v) else tuple(v); v = v * 2 if n[:4] == 'curl' and len(v) == 1 else v
        if n in PAIRS and n not in p: p[n + 'L'] = v; p[n + 'R'] = (v[0], -v[1], *v[2:4], -v[4], *v[5:]) if n == 'foot' else (v[0], -v[1], *v[2:]) if n in ('at', 'to', 'way') else v
        else: assert n in p and len(v) == len(REST[n]), (n, v); p[n] = v
    return p


vec = lambda p: np.concatenate([np.ravel(np.array(p[n], float)) for n in NAMES]); undo = lambda v: dict(zip(NAMES, np.split(np.asarray(v, float), CUT)))
def add(p, **k):
    q = dict(p)
    for n, v in k.items(): q[n] = np.array(q[n], float) + np.array(v, float)
    return q
def blend(a, b, w): return undo(vec(a) * (1 - w) + vec(b) * w)


def mirror(p):
    """the same pose on the other side"""
    q = {}
    for n, v in p.items():
        v = np.array(v, float); m = n[:-1] + ('R' if n[-1] == 'L' else 'L') if n[:-1] in PAIRS else n; n0 = n[:-1] if n[:-1] in PAIRS else n
        if n0 in ('turn', 'pelvis', 'chest', 'head'): v = v * [-1, 1, -1]
        elif n0 in ('at', 'hips') and len(v) == 3: v = v * [-1, 1, 1]
        elif n0 in ('at', 'to', 'ball', 'grab', 'way') and len(v) == 4: v = v * [1, -1, 1, 1]
        elif n0 == 'foot': v = v * [1, -1, 1, 1, -1, 1]
        elif n0 == 'shrug': v = v[::-1]
        assert n0 != 'rk' or v[0] == 0, 'the racket stays in his right hand'
        q[m] = v
    return q


def curve(keys, t):
    """soft curve through all keys that never goes past one (monotone cubic)"""
    X = np.array([k[0] for k in keys], float); Y = np.array([k[1] for k in keys], float); t = float(np.clip(t, X[0], X[-1]))
    if len(X) == 1: return Y[0]
    h = np.diff(X)[:, None]; d = np.diff(Y, axis=0) / h; m = np.zeros_like(Y)
    for i in range(1, len(X) - 1): a, b = d[i - 1], d[i]; w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = np.where(a * b > 0, (w1 + w2) / (w1 / np.where(a * b > 0, a, 1) + w2 / np.where(a * b > 0, b, 1)), 0)
    i = int(np.clip(np.searchsorted(X, t, 'right') - 1, 0, len(X) - 2)); u = (t - X[i]) / h[i, 0]; return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h[i] * u * u * (u - 1)


def clip(T, keys, loop=False, tracks=None, **info):
    """a movement from key poses [(seconds, pose)]; tracks = {name: [(seconds, value)]}: one part with its own times (hands that come later than the body ...)"""
    keys = [(t, dict(p)) for t, p in keys]
    for n in ('footL', 'footR', 'atL', 'atR', 'onL', 'onR', 'toL', 'toR', 'low', 'ball', 'grabL', 'grabR', 'wayL', 'wayR'):              # a place with weight 0 means nothing: it takes over the place of the nearest key that uses it (else it would come flying from 0, 0, 0)
        on = [(t, p[n]) for t, p in keys if p[n][0] > 0]
        for t, p in keys if on else []:
            if p[n][0] <= 0: p[n] = (0., *min(on, key=lambda q: min(abs(q[0] - t), T - abs(q[0] - t)) if loop else abs(q[0] - t))[1][1:])
    K_ = [(t, vec(p)) for t, p in keys]; cv = (lambda k, t: round_(k, t, T)) if loop else curve; tr = {n: [(t, np.atleast_1d(np.array(v, float))) for t, v in k] for n, k in (tracks or {}).items()}
    if loop and K_[-1][0] < T: K_.append((T, K_[0][1])); [k.append((T, k[0][1])) for k in tr.values() if k[-1][0] < T]
    def pose(t):
        p = undo(cv(K_, t))
        for n, k in tr.items(): p[n] = cv(k, t)
        return p
    return dict(T=T, loop=loop, pose=pose, **info)


def round_(keys, t, T):
    """the same for a loop: the last key is the first one again"""
    K_ = [(a - T, v) for a, v in keys[:-1]] + list(keys) + [(a + T, v) for a, v in keys[1:]]; return curve(K_, t % T)


def stray(g):
    """one point of the shorts (behind, under the shirt) hangs with .139 on the little finger of his right hand: with the arm up it came through the shirt as an orange spike. mend() in foxmoves.js does the same"""
    i = np.linalg.norm(g[2] - (.0667, .3994, .1287), axis=1) < .002; w = g[5]; w[i] *= g[4][i] != 55; w[i] /= w[i].sum(1, keepdims=True)


def tail(V, F):
    """the triangles of the parts that reach far behind him (z < 0): the tail and its two crumbs. The rule the game had (z < .095 and y < .44) left 19 torn triangles of it"""
    _, w = np.unique(V.round(4), axis=0, return_inverse=True); G = w.ravel()[F]; par = np.arange(G.max() + 1)
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in G: par[find(b)] = find(a); par[find(c)] = find(a)
    part = np.array([find(t[0]) for t in G]); return np.isin(part, np.unique(part[V[F][:, :, 2].min(1) < 0]))


class Athlete:
    def __init__(s, path=BODY):
        r = s.r = Rider(path); X = s.X = r.ix; P, Q = s.P0, s.Q0 = r.fk(r.T0, r.R0); s.O = np.array([P[X['Hips'], 0], 0, P[X['Hips'], 2]]); s.k = GAME; s.off = {i: r.T0[i] for i in r.order if r.par[i] >= 0}
        s.L = {a + u: (np.linalg.norm(P[X[a + m]] - P[X[a + u]]), np.linalg.norm(P[X[a + e]] - P[X[a + m]])) for a in ('Left', 'Right') for u, m, e in (('UpLeg', 'Leg', 'Foot'), ('Arm', 'ForeArm', 'Hand'))}; s.hinge = {'UpLeg': np.array([1., 0, 0]), 'Arm': np.array([-1., 0, 0])}
        s.body = next(i for i, n in enumerate(r.N) if 'mesh' in n); s.fing = {}; s.fdir, s.fpalm, s.fmid = {}, {}, {}
        for a in ('Left', 'Right'):
            h = P[X[a + 'Hand']]; f = unit(P[X[a + 'HandMiddle1']] - h); z = unit(AX[2] - f * f[2]); p = np.cross(z, f) * (-1 if a == 'Left' else 1); s.fdir[a], s.fpalm[a] = f, p; s.fmid[a] = (P[X[a + 'HandMiddle1']] - h) * .92 + p * .012       # (p = where the palm looks in the rest pose: inwards, the side to which fingers and thumb bend)
            s.fing[a] = [(X[f'{a}Hand{n}{j}'], np.cross(unit(P[X[f'{a}Hand{n}4']] - P[X[f'{a}Hand{n}1']]), p) if n != 'Thumb' else np.cross(unit(P[X[f'{a}HandThumb4']] - P[X[f'{a}HandThumb1']]), p), (62, 88, 60)[j - 1] if n != 'Thumb' else (26, 30, 34)[j - 1]) for n in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb') for j in (1, 2, 3)]
        s.nodes = [X[n] for n in ('Hips', 'Spine', 'Spine1', 'Spine2', 'Neck', 'Head')] + [X[a + b] for a in ('Left', 'Right') for b in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')] + [i for a in ('Left', 'Right') for i, _, _ in s.fing[a]]; s.grip = .195; s.hand, s.hands = {}, {}; s.poles, s.seen, s.miss, s.rolls, s.rolled = {}, {}, {}, {}, {}
        s.hf, s.hq = {}, {}; ca, sa = np.cos(np.radians(HANDLE[0])), np.sin(np.radians(HANDLE[0]))
        for a in ('Left', 'Right'): f, p = s.fdir[a], s.fpalm[a]; th = unit(AX[2] - f * f[2]); s.hf[a] = f * ca + th * sa; s.hq[a] = s.fmid[a] * HANDLE[1] + p * HANDLE[2] / s.k      # the handle in his fist: its direction and its place, seen from the wrist (rest pose)
        g = r.skins()[0]; stray(g); F = g[6]; s.keep = ~tail(g[2], F)                                      # (Foxino has no tail: the whole tail is a part of its own, fm_moves.js leaves it out)
        s.used = np.zeros(len(g[2]), bool); s.used[F[s.keep].ravel()] = True

    def limb(s, Q, P, side, up, tgt, pole):
        X = s.X; a, b, c = (X[side + n] for n in ((up, 'Leg', 'Foot') if up == 'UpLeg' else (up, 'ForeArm', 'Hand'))); la, lb = s.L[side + up]; d = tgt - P[a]; D = np.clip(np.linalg.norm(d), np.hypot(la, lb) * (.34 if up == 'UpLeg' else .40), (la + lb) * .9985); d = unit(d); pl = unit(pole - d * (pole @ d)); s.seen[side + up] = (pl, d)
        if side + up in s.poles: pl = unit(s.poles[side + up] - d * (s.poles[side + up] @ d))
        x = (la * la - lb * lb + D * D) / (2 * D); h = np.sqrt(max(la * la - x * x, 0)); mid = P[a] + d * x + pl * h; end = P[a] + d * D; n = unit(np.cross(pl, d)); n = n if np.cross(mid - P[a], end - mid) @ n >= -1e-9 else -n; h0 = s.hinge[up]; u1, u2 = s.P0[b] - s.P0[a], s.P0[c] - s.P0[b]
        Q[a] = qmul(quat(frame(mid - P[a], n) @ frame(u1, h0).T), s.Q0[a]); Q[b] = qmul(quat(frame(end - mid, n) @ frame(u2, h0).T), s.Q0[b]); P[b], P[c] = mid, end; return np.linalg.norm(tgt - end)

    def world(s, p):
        """places and turns of all joints (file units), before nothing, after `turn` and `at`"""
        X, P, Q, k = s.X, {}, {}, s.k; G = E(p['turn']); hp = np.array(p['hips'], float); pivot = hp.copy(); o = np.array(p['at'], float) + pivot - qrot(G, pivot); into = lambda v: qrot(qinv(G), np.asarray(v, float) - o); Dh, Dc, Dd = E(p['pelvis']), E(p['chest']), E(p['head']); hip = X['Hips']; feet = {}
        for side, sg, a in (('Left', 1, 'L'), ('Right', -1, 'R')):                            # planted feet: places of the world, brought into his own frame
            w, x, y, z, yaw, pit = p['foot' + a]; y = max(y, .16 * np.sin(np.radians(max(-pit, 0)))); qf = qmul(qinv(G), qmul(axis(AX[1], yaw), axis(AX[0], pit))); tb, ft = s.P0[X[side + 'ToeBase']], s.P0[X[side + 'Foot']]; feet[side] = (w, into([x, y + tb[1] * k, z]) / k + s.O + qrot(qf, ft - tb), qf, qmul(qinv(G), qmul(axis(AX[1], yaw), axis(AX[0], min(pit, 0) if pit < 0 else pit * .22))))
        h = hp / k + s.O
        for _ in range(40):                                                                   # the hips stay where both planted legs reach
            for side in ('Left', 'Right'):
                w, an, *_r = feet[side]; d = h + qrot(qmul(Dh, s.Q0[hip]), s.off[X[side + 'UpLeg']]) - an; n = np.linalg.norm(d); hi = sum(s.L[side + 'UpLeg']) * .996
                if w > .98 and n > hi: h = h - d / n * (n - hi)
        s.miss['hips'] = np.linalg.norm(h - hp / k - s.O) * k; P[hip] = h; Q[hip] = qmul(Dh, s.Q0[hip])
        def go(n, d): i = X[n] if isinstance(n, str) else n; q = s.r.par[i]; P[i] = P[q] + qrot(Q[q], s.off[i]); Q[i] = qmul(d, s.Q0[i])
        for n, f in (('Spine', .30), ('Spine1', .65), ('Spine2', 1.)): go(n, slerp(Dh, Dc, f))
        go('Neck', slerp(Dc, Dd, .45)); go('Head', Dd)
        for side, sg, a in (('Right', -1, 'R'), ('Left', 1, 'L')):
            m = np.array([sg, 1, 1.]); go(side + 'UpLeg', Dh); i, f = X[side + 'UpLeg'], X[side + 'Foot']; LL = sum(s.L[side + 'UpLeg']); w, an, qf, qt = feet[side]; w = float(np.clip(w, 0, 1)); w = w * w * (3 - 2 * w); tgt = P[i] + qrot(Dh, np.array(p['leg' + a]) * m * LL); tgt = tgt * (1 - w) + an * w; pole = qrot(slerp(Dh, qt, .5 * w), np.array(p['knee' + a]) * m); s.miss[side + 'Foot'] = s.limb(Q, P, side, 'UpLeg', tgt, pole) * k * (w > .98)
            sh = qmul(Q[X[side + 'Leg']], qinv(s.Q0[X[side + 'Leg']])); free = qmul(sh, axis(AX[0], p['toe' + a][0])); D = slerp(free, qf, w); Q[f] = qmul(D, s.Q0[f]); go(side + 'ToeBase', slerp(qmul(free, axis(AX[0], .25 * p['toe' + a][0])), qt, w))
            # arm: the shoulder helps when the place is far
            u, e, hd, so = X[side + 'Arm'], X[side + 'ForeArm'], X[side + 'Hand'], X[side + 'Shoulder']; pole = qrot(Dc, np.array(p['elbow' + a]) * m); LA = sum(s.L[side + 'Arm']); q0 = qmul(Dc, axis(AX[2], sg * p['shrug'][0 if sg > 0 else 1])); pw = p['palm' + a]; bend, twist = p['wrist' + a]; Hq = hold = None; rw = float(np.clip(p['rk' if side == 'Right' else 'join'][0], 0, 1)); jw = rw if side == 'Left' else 0.; mid = s.hq[side] if jw > .5 else s.fmid[side]
            for it in range(16):
                go(side + 'Shoulder', q0); go(side + 'Arm', q0); tgt = P[u] + qrot(Dc, np.array(p['hand' + a]) * m * LA); h1 = qrot(Hq, mid) if Hq is not None else unit(tgt - P[u]) * np.linalg.norm(mid); move = 9. if hold is None else np.linalg.norm(h1 - hold); hold = h1 if hold is None else unit(hold + h1) * np.linalg.norm(h1)      # (half of the way each time, or it swings to and fro)
                for key, g in (('at', into(p['at' + a][1:]) / k + s.O), ('on', P[X['Head']] + qrot(Dd, np.array(p['on' + a][1:]) * m) / k)):
                    w = float(np.clip(p[key + a][0], 0, 1)); tgt = tgt * (1 - w) + (g - hold) * w
                w = float(np.clip(p['grab' + a][0], 0, 1))
                if w > 1e-3:
                    C = into(p['ball'][1:]) / k + s.O; r = s.grip / k; d = unit(qrot(qinv(G), np.array(p['grab' + a][1:]))); sh_ = P[u] - C; b = unit(sh_); far_ = np.linalg.norm(sh_); lim = LA * .98 + np.linalg.norm(s.fmid[side]) * .93; need = max(.12, (far_ ** 2 + r * r - lim ** 2) / (2 * far_ * r)); c_ = d @ b
                    if c_ < need: o_ = unit(d - b * c_); need = min(need, .995); d = b * need + o_ * np.sqrt(1 - need * need)
                    tgt = tgt * (1 - w) + (C + d * r - hold) * w
                if jw > 1e-3: tgt = tgt * (1 - jw) + (s.rack[0] + s.rack[1] * p['join'][1] / k - hold) * jw
                far = np.linalg.norm(tgt - P[u]) - LA * .985
                if far > 0 and it < 3: u0, u1 = unit(P[u] - P[so]), unit(tgt - P[so]); q0 = qmul(axis(unit(np.cross(u0, u1)), min(np.degrees(np.arccos(np.clip(u0 @ u1, -1, 1))), 30 - 8 * it) * min(1., far / .05)), q0)
                s.miss[side + 'Hand'] = s.limb(Q, P, side, 'Arm', tgt, pole) * k * (max(p['at' + a][0], p['on' + a][0], p['grab' + a][0], jw) > .98); fo = qmul(Q[e], qinv(s.Q0[e])); fd = qrot(fo, unit(s.P0[hd] - s.P0[e])); roll = 0.
                tw = float(np.clip(p['to' + a][0], 0, 1)); gw = float(np.clip(p['grab' + a][0], 0, 1)); see = p['ball'][1:] if gw > tw else p['to' + a][1:]; tw = max(tw, gw)
                if tw > 1e-3: tv = unit(into(see) / k + s.O - tgt - (qrot(Hq, s.fmid[side]) if Hq is not None else 0)); tv = tv - fd * (tv @ fd); tw *= float(np.clip((np.linalg.norm(tv) - .30) / .35, 0, 1))      # (a ball straight in front of the arm says nothing about the turn of the hand: then `palm` does)
                wt = max(min(1., pw[0]), tw)
                if wt > 1e-3:                                                                 # the palm looks where it is asked: half by the forearm, half by the hand
                    want = qrot(Dc, unit(pw[1:]) * m) * min(1., pw[0]) * (1 - tw) + (tw * unit(tv) if tw > 1e-3 else 0); have = qrot(fo, s.fpalm[side]); want = want - fd * (want @ fd); have = have - fd * (have @ fd)
                    roll = float(np.degrees(np.arctan2(np.cross(have, want) @ fd, have @ want))) * wt * float(np.clip((np.linalg.norm(want) - .10) / .25, 0, 1))
                if rw > 1e-3:                                                                 # the racket: the whole hand is given, the forearm turns half of the way
                    r_ = unit(p['rk'][1:]) if side == 'Right' else s.rack[1]; pn = np.array(p['face'][1:], float) if side == 'Right' else AX[2]; fw = float(np.clip(p['face'][0] if side == 'Right' else 0., 0, 1)); side_ = fd - r_ * (fd @ r_); side_ = unit(side_ if np.linalg.norm(side_) > .02 else pole); ca, sa = np.cos(np.radians(HANDLE[0])), np.sin(np.radians(HANDLE[0])); Hd = quat(frame(r_, r_ * ca + side_ * sa) @ frame(s.hf[side], s.fdir[side]).T)
                    if fw > 1e-3: n0 = qrot(Hd, s.fpalm[side]); n0 = unit(n0 - r_ * (n0 @ r_)); n1 = unit(pn - r_ * (pn @ r_)); Hd = qmul(axis(r_, np.degrees(np.arctan2(np.cross(n0, n1) @ r_, n0 @ n1)) * fw), Hd)
                    fh = qrot(Hd, s.fdir[side]); an = np.degrees(np.arccos(np.clip(fh @ fd, -1, 1))); s.miss['wrist' + a] = max(0., an - 70) * rw
                    if an > 70: Hd = qmul(axis(unit(np.cross(fh, fd)), an - 70), Hd)              # (no wrist bends more than that: the racket gives way)
                Hq = qmul(axis(fd, roll), fo)
                if gw > 1e-3:                                                                 # the wrist bends until the palm looks straight at the ball
                    n_, f_ = qrot(Hq, s.fpalm[side]), qrot(Hq, s.fdir[side]); v_ = unit(into(p['ball'][1:]) / k + s.O - tgt - qrot(Hq, s.fmid[side])); an_ = float(np.clip(np.degrees(np.arctan2(v_ @ f_, v_ @ n_)), -80, 80)) * gw; bent = an_ if it == 0 else bent + .5 * (an_ - bent); Hq = qmul(axis(unit(np.cross(n_, f_)), bent), Hq); yw = float(np.clip(p['way' + a][0], 0, 1)) * gw
                    if yw > 1e-3: Hq = slerp(Hq, quat(frame(-d, qrot(qinv(G), unit(p['way' + a][1:]))) @ frame(s.fpalm[side], s.fdir[side]).T), yw)      # (a ball lying on the flat hand: the fingers point there)
                n = qrot(Hq, np.cross(s.fdir[side], s.fpalm[side])); Hq = qmul(axis(n, bend), qmul(axis(qrot(Hq, s.fpalm[side]), sg * twist), Hq)); Hq = slerp(Hq, Hd, rw) if rw > 1e-3 else Hq; s.hand[side] = Hq; Hq = s.hands.get(side, Hq); Q[hd] = qmul(Hq, s.Q0[hd])
                rel = qmul(Hq, qinv(fo)); tau = 2 * np.degrees(np.arctan2(rel[:3] @ fd, rel[3])); tau = (tau + 180) % 360 - 180; s.rolled[side] = tau; Q[e] = qmul(qmul(axis(fd, s.rolls.get(side, tau) * .5), fo), s.Q0[e])      # (the forearm takes half of the hand's turn)
                if it >= 3 and max(p['at' + a][0], p['on' + a][0], p['grab' + a][0], jw) < .01 and not (rw > 0 and move > .0006) or it >= 5 and move < .0006: break
            if side == 'Right': s.rack = (P[hd] + qrot(Hq, s.hq[side]), qrot(Hq, s.hf[side]), qrot(Hq, s.fpalm[side]))
            c = p['curl' + a]; acc = {}
            for i, ax, most in s.fing[side]:
                q = s.r.par[i]; ang = acc.get(q, 0) + most * c[int('Index' in s.r.name[i])]; acc[i] = ang; go(i, qmul(Hq, axis(ax, ang)))
        return P, Q, G, o

    def local(s, p):
        """(translations, rotations) of all nodes for the file"""
        for it in range(4):                                                                   # (the height is found first, then arms and feet once more: hands on a ball or feet on the ground stay where they belong)
            T, R, up = s.once(p)
            if abs(up) < .0015 / s.k or it == 3: break
            p = dict(p, at=np.array(p['at'], float) + [0, up * s.k, 0])
        T[s.X['Hips'], 1] += up; return T, R

    def once(s, p):
        r = s.r; P, Q, G, o = s.world(p); T, R = r.T0.copy(), r.R0.copy(); hip = s.X['Hips']
        for i in s.nodes:
            if i == hip: T[i] = (qrot(G, (P[i] - s.O) * s.k) + o) / s.k + s.O; R[i] = qmul(G, Q[i])
            else: R[i] = qmul(qinv(Q[r.par[i]]), Q[i])
        w, y = p['low']
        lo = s.lowest(T, R); return T, R, max(min(1., w) * (y / s.k - lo), -.001 - lo) if w > 1e-3 else max(0, -.001 - lo)      # (and nothing of him ever goes under the grass)

    def racket(s, T, R):
        """(place of the grip, direction of the head, the way the strings look = his palm) in the game's metres"""
        P, Q = s.r.fk(T, R); h = s.X['RightHand']; q = qmul(Q[h], qinv(s.Q0[h])); return (P[h] + qrot(q, s.hq['Right']) - s.O) * s.k, qrot(q, s.hf['Right']), qrot(q, s.fpalm['Right'])
    def rack_local(s):
        """the racket as a child of the bone RightHand (origin in the grip, head along +Y, strings facing +-Z): place and quaternion"""
        h = s.X['RightHand']; y, z = s.hf['Right'], s.fpalm['Right']; q = qmul(qinv(s.Q0[h]), quat(np.stack([np.cross(y, z), y, z], 1))); return [round(float(x), 5) for x in (*qrot(qinv(s.Q0[h]), s.hq['Right']), *q)]
    def skin(s, T, R): return next(V for i, k, V, N, F in s.r.skin(T, R))
    def lowest(s, T, R): return s.skin(T, R)[s.used, 1].min()
    def place(s, T, R, n):
        """a joint in the game's metres; 'palmL' / 'palmR' = the middle of the palm, 'toeL' / 'toeR' = the front of the boot"""
        P, Q = s.r.fk(T, R); f = lambda v: (v - s.O) * s.k
        if n[:4] == 'palm': side = 'Left' if n[4] == 'L' else 'Right'; h = s.X[side + 'Hand']; return f(P[h] + qrot(qmul(Q[h], qinv(s.Q0[h])), s.fmid[side]))
        if n[:3] == 'toe': return f(P[s.X[('Left' if n[3] == 'L' else 'Right') + 'ToeBase']])
        return f(P[s.X[n]])


def free_ball(A, Q, r, lp):
    """the ball he holds is never inside his head, belly or legs: where it would be, it moves out (softly over time) and the hands go with it"""
    if 'dom' not in A.__dict__: J = np.array([A.r.name[q].split(':')[-1] for q in A.r.J]); g = A.r.skins()[0]; A.dom = J[g[4][np.arange(len(g[2])), g[5].argmax(1)]]
    m = A.used & np.array([not ('Arm' in d or 'Hand' in d) for d in A.dom]); D = np.zeros((len(Q), 3)); w = np.array([min(1., max(0., q['ball'][0])) for q in Q])
    for f, q in enumerate(Q):
        if w[f] < .3: continue
        V = (A.skin(*A.local(q))[m] - A.O) * A.k; c0 = np.array(q['ball'][1:], float); c = c0.copy(); V = V[np.linalg.norm(V - c, axis=1) < r + .35]
        for _ in range(60):
            if c[1] < r: c[1] = r
            d = np.linalg.norm(V - c, axis=1) if len(V) else np.array([9.]); i = d.argmin()
            if d[i] >= r - .008: break
            near = V[d < r]; c = c + unit(c - near.mean(0)) * min(r - d[i] + .001, .03)
        D[f] = c - c0
    if not D.any(): return Q
    n = len(Q); g = np.exp(-.5 * (np.arange(-6, 7) / 2.2) ** 2); g /= g.sum(); i = np.arange(-6, n + 6); i = i % (n - 1) if lp else np.clip(i, 0, n - 1); top = np.array([max((D[j % (n - 1) if lp else min(max(j, 0), n - 1)] for j in range(f - 2, f + 3)), key=np.linalg.norm) for f in range(n)]); S = np.stack([np.convolve(top[i][:, k], g, 'valid') for k in range(3)], 1); out = []
    for q, d in zip(Q, S):
        q = dict(q)
        v = np.array(q['ball'], float); v[1:] += d; q['ball'] = v
        out.append(q)
    return out


def bake(A, clip, fps=60, limit=11.):
    """clip = dict(T, loop, pose(t)). Every frame; elbows and knees that would flip are led round softly; snaps are spread over a few frames"""
    T, lp, fn = clip['T'], clip.get('loop', False), clip['pose']; n = int(round(T * fps)) + 1; ts = np.linspace(0, T, n); A.grip = clip.get('r', .20) - .005; Q = [fn(t) for t in ts]; A.poles, A.rolls, A.hands = {}, {}, {}; Q = free_ball(A, Q, clip.get('r', .20), lp) if any(q['ball'][0] > 0 for q in Q) and not clip.get('free') else Q; seen = []; miss = {}
    for q in Q: A.world(q); seen.append(dict(A.seen)); [miss.__setitem__(k, max(miss.get(k, 0), v)) for k, v in A.miss.items()]
    for k in seen[0]:
        raw = np.array([q[k][0] for q in seen]); d = np.array([q[k][1] for q in seen]); best = None
        for sg in (0, 1.5, 2.5, 4, 6, 9):
            v = raw
            if sg:
                m = int(3 * sg); w = np.exp(-.5 * (np.arange(-m, m + 1) / sg) ** 2); w /= w.sum(); i = np.arange(-m, n + m); i = i % (n - 1) if lp else np.clip(i, 0, n - 1); v = np.stack([np.convolve(raw[i][:, c], w, 'valid') for c in range(3)], 1)
                if not lp: e = np.clip(1 - np.minimum(np.arange(n), np.arange(n)[::-1]) / 5., 0, 1)[:, None] ** 2; v = v * (1 - e) + raw * e
            v = v - d * (v * d).sum(1, keepdims=True); v = v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9); a = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))).max()
            if best is None or a < best[0]: best = (a, v, sg)
            if a < limit: break
        if best[2]: A.poles[k] = best[1]
    use, TT, RR = A.poles, [], []; at_ = lambda s_: np.arange(-9, n + 9) % (n - 1) if lp else np.clip(np.arange(-9, n + 9), 0, n - 1); g = lambda sg: (lambda w: w / w.sum())(np.exp(-.5 * (np.arange(-9, 10) / sg) ** 2)); sides = ('Left', 'Right'); H_ = {k: [] for k in sides}; R_ = {k: [] for k in sides}
    for i, q in enumerate(Q): A.poles = {k: v[i] for k, v in use.items()}; A.world(q); [H_[k].append(A.hand[k]) for k in sides]
    for k in sides:                                                                           # the hands turn softly (seen from his body): never a flip from one frame to the next
        v = np.array(H_[k]); [v.__setitem__(f, -v[f]) for f in range(1, n) if v[f] @ v[f - 1] < 0]; e = v.copy()
        if lp and v[-1] @ v[0] < 0: H_[k] = v; continue                                       # (a hand that turns once round in a loop: leave it)
        w = np.array([min(1., q['rk'][0]) if k == 'Right' else 0. for q in Q])[:, None]; v = np.stack([np.convolve(v[at_(0)][:, c], g(2.4 * (fps / 60) ** .7), 'valid') for c in range(4)], 1); v /= np.linalg.norm(v, axis=1, keepdims=True); v = v * (1 - w) + e * w; H_[k] = v / np.linalg.norm(v, axis=1, keepdims=True)      # (the racket is smooth already)
    for i, q in enumerate(Q): A.poles = {k: v[i] for k, v in use.items()}; A.hands = {k: H_[k][i] for k in sides}; A.world(q); [R_[k].append(A.rolled[k]) for k in sides]
    for k in sides: a = np.degrees(np.unwrap(np.radians(np.array(R_[k])))); a = min((a - 360 * (m + np.round(a.mean() / 360)) for m in (0, -1, 1)), key=lambda x: (np.maximum(np.abs(x) - 120, 0) ** 2).sum() + .01 * abs(x.mean())); R_[k] = np.convolve(np.clip(a, -150, 150)[at_(0)], g(2.6), 'valid')
    for i, q in enumerate(Q): A.poles = {k: v[i] for k, v in use.items()}; A.hands = {k: H_[k][i] for k in sides}; A.rolls = {k: R_[k][i] for k in sides}; a, b = A.local(q); TT.append(a); RR.append(b)
    A.poles, A.rolls, A.hands = {}, {}, {}; TT, RR = np.array(TT), np.array(RR); worst = {}
    if lp: TT[-1], RR[-1] = TT[0], RR[0]
    for i in A.nodes:
        for f in range(1, n):
            if RR[f, i] @ RR[f - 1, i] < 0: RR[f, i] = -RR[f, i]
        worst[A.r.name[i].split(':')[-1]] = float((2 * np.degrees(np.arccos(np.abs((RR[1:, i] * RR[:-1, i]).sum(1)).clip(0, 1)))).max())
    return ts, TT, RR, dict(poses=[{k: np.array(q[k], float) for k in ('curlL', 'curlR', 'ball')} for q in Q], miss=miss, turn=sorted(worst.items(), key=lambda q: -q[1])[:3])
