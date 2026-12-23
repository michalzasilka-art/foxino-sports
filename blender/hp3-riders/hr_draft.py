"""Quick pictures of poses while working: figure(pose) -> items; views from the game's low camera, the side, the front."""
import os, sys
from hr_pose import *
import hr_look as K, hr_board as BD
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.join(HERE, '../../sports/snow/models')
SC = 1.3 / .975                                                                          # the game's size


class Fox:
    """Foxino as he is shipped: his own purple board, bindings, boots, goggles on the forehead (Michal, 22 Dec 2026). The version with helmet, guards and new board: git tag hp3-riders-helmet"""
    def __init__(s, path=None):
        r = s.r = Rider(path or os.path.join(MODELS, 'foxino-snowrider.glb')); s.fixed = buckles(r); s.body = next(i for i, n in enumerate(r.N) if 'mesh' in n and r.name[r.par[i]] == 'Body'); s.face(r, {'MouthClosed': 1}); s.p = Puppet(r, .150, (12, -12), .022); s.old = next(i for i, n in enumerate(r.N) if 'mesh' in n and i != s.body); s.pic = {i: K.picture(r, i) for i in (s.body, s.old)}; s.board = []; s.gear = []
        s.p.straight = True; s.p.under = .012; s.p.wider = .135 - .112                                        # (his board: 24 mm thick, 27 cm wide, its middle 12 mm over the snow; the poses were made for one with 22 cm)
        s.p.reach = lambda g: np.array([g[0] * .62, g[1] - .011, g[2] + np.sign(g[2]) * .025])      # (the hand on the edge of this board, between the narrower boots)

    def face(s, r, keys):
        """the face keys the game's own face code sets (mouth closed)"""
        r.skins(); i = s.body; me = r.j['meshes'][r.N[i]['mesh']]; pr = me['primitives'][0]; names = me['extras']['targetNames']
        for n, (q, k, X, N, J, W, F) in enumerate(r._s):
            if q == i:
                X = X.copy(); N = N.copy()
                for key, w in keys.items():
                    t = pr['targets'][names.index(key)]; X += w * sparse(r, t['POSITION'])
                    if 'NORMAL' in t: N += w * sparse(r, t['NORMAL'])
                r._s[n] = (q, k, X, N, J, W, F)

    def items(s, pose, y=None, at=(0, 0, 0), yaw=0, turn=None, k=SC, glass=False):
        """the figure in the game's size, turned so that +Z is forward (as the game does), then turned and moved as asked"""
        T, R = s.p.local(pose, y) if isinstance(pose, dict) else pose; r = s.r; g = qmul(axis(AX[1], yaw - 90), [0, 0, 0, 1.]); g = g if turn is None else qmul(turn, g); at = np.array(at, float); out = []
        for i, _, V, N, F in r.skin(T, R):
            if i in s.pic: out.append((qrot(g, V) * k + at, qrot(g, N), F, s.pic[i], .10))
        b = s.p.X['Board']; q = qmul(R[b], qinv(s.p.Q0[b])); out += [(qrot(g, qrot(q, p.V) + T[b]) * k + at, qrot(g, qrot(q, p.N)), p.F, p.col, p.gloss) for p in s.board]
        P, Q = r.fk(T, R)
        for bone, part in s.gear:
            if part.mat == 'M_ToyGlass' and not glass: continue
            b = r.ix[bone]; q = qmul(Q[b], qinv(s.p.Q0[b])); out.append((qrot(g, qrot(q, part.V - s.p.P0[b]) + P[b]) * k + at, qrot(g, qrot(q, part.N)), part.F, part.col, part.gloss))
        return out


def buckles(r):
    """loose pieces that hang on the wrong bone. The four little buckles on top of the boots hang on the thigh in the shipped file (96 %), so in a deep bend they float at the knee; the tabs at the heel and two rivets hang on the foot alone, so the shaft leans away from them. They get the weights of the boot right beside them: only skin weights, no point moves in the rest pose.
    Returns (mesh node, primitive, points, joints, weights as bytes)"""
    n = next(n for n, q in enumerate(r.skins()) if len(q[2]) > 5000); i, k, X, N, J, W, F = r._s[n]; V = [v for a, _, v, _, _ in r.skin(r.T0, r.R0) if a == i][0]; _, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); lab = np.arange(inv.max() + 1); E = inv[F]
    while True:                                                                          # (pieces that hang together)
        low = lab[E].min(1); new = lab.copy(); [np.minimum.at(new, E[:, c], low) for c in range(3)]; new = new[new]
        if (new == lab).all(): break
        lab = new
    g = lab[inv]; nm = [r.name[q].split(':')[-1] for q in r.J]; J, W = J.copy(), W.copy(); big = np.nonzero(g == np.bincount(g).argmax())[0]; pts = []
    for q in np.unique(g):
        m = np.nonzero(g == q)[0]
        if len(m) > 200 or V[m, 1].min() < .10 or V[m, 1].max() > .19: continue
        side = 'Left' if V[m, 0].mean() > 0 else 'Right'; up, lo, ft = (nm.index(side + a) for a in ('UpLeg', 'Leg', 'Foot')); of = lambda i, b: float(np.where(J[i] == b, W[i], 0).sum(1).mean()); near = big[np.argsort(np.linalg.norm(V[big] - V[m].mean(0), axis=1))[:12]]
        if not any(of(m, b) > .9 and of(near, b) < .5 for b in (up, ft)): continue
        a = int(round(255 * of(near, lo) / (of(near, lo) + of(near, ft)))); J[m] = [lo, ft, 0, 0]; W[m] = np.array([a, 255 - a, 0, 0]) / 255.; pts += m.tolist()
    ha, up = nm.index('LeftHand'), nm.index('LeftUpLeg')                                  # the button on his left trouser leg hangs on his hand by 19 % and flies off with it (its twin on the right is fine)
    for q in np.unique(g):
        m = np.nonzero(g == q)[0]
        if len(m) < 60 and .25 < V[m, 1].min() and V[m, 1].max() < .32 and np.where(J[m] == ha, W[m], 0).sum(1).mean() > .1: J[m] = [up, 0, 0, 0]; W[m] = [1, 0, 0, 0]; pts += m.tolist()
    r._s[n] = (i, k, X, N, J, W, F); pts = np.array(sorted(pts)); return i, k, pts, J[pts].astype(np.uint8), np.round(W[pts] * 255).astype(np.uint8)


def sparse(r, i):
    a = r.j['accessors'][i]; c = NC[a['type']]; out = r.acc(i).astype(float) if 'bufferView' in a else np.zeros((a['count'], c))
    if 'sparse' in a:
        q = a['sparse']; v = r.j['bufferViews']; g = lambda d, ct, w: np.frombuffer(r.bin, CT[ct], q['count'] * w, v[d['bufferView']].get('byteOffset', 0) + d.get('byteOffset', 0)).reshape(-1, w); x = g(q['values'], a['componentType'], c).astype(float); out[g(q['indices'], q['indices']['componentType'], 1)[:, 0]] = x / np.iinfo(CT[a['componentType']]).max if a.get('normalized') else x
    return out


BACK = ((0, 1.6, -4.5), (0, .72, 0), 17); SIDE = ((-4.2, .95, .3), (0, .58, 0), 21); SIDE2 = ((4.2, .95, .3), (0, .58, 0), 21); Q34 = ((-2.6, 1.1, 3.4), (0, .58, 0), 21); B34 = ((-2.4, 1.3, -3.4), (0, .58, 0), 21); TOPV = ((0, 5, -.4), (0, .5, 0), 18)          # (from behind his toes point to the right: the camera on his left = -X sees his face)



def picture(fox, pose, view, W, H, y=0., a=.38, more=(), **kw):
    """one picture with the see-through lens (with and without it, mixed)"""
    q = {k: kw.pop(k) for k in ('at', 'yaw', 'turn') if k in kw}; A, B = (K.render(fox.items(pose, y, glass=g, **q) + list(more), *view, W, H, **kw) for g in (False, True)); return A * (1 - a) + B * a


def draft(fox, poses, path, views=(BACK, SIDE, Q34, SIDE2), W=300, H=320, y=0., ss=1, **kw):
    K.sheet(path, [[K.render(fox.items(p, y), *v, W, H, ss=ss, **kw) for v in views] for p in poses])


def bake(fox, clip, fps=60, limit=9.):
    """one clip as numbers: times, translations, rotations of all nodes, every frame. Elbows and knees that would flip from one side to the other are led round softly
    (their direction is smoothed over time, only as much as needed: at most `limit` degrees in a frame). Returns also the fastest swing of an elbow or knee, degrees in a frame."""
    T, lp, fn, y = clip; n = max(2, int(round(T * fps))) + 1; ts = np.linspace(0, T, n); Q = [fn(t) for t in ts]; p = fox.p; p.poles = {}; seen = []
    for q in Q: p.world(q); seen.append(dict(p.seen))
    use, worst = {}, 0
    for k in seen[0]:
        if p.fold and k.startswith('UpLeg'): continue                                         # (the rivals' knees have their own rule, below)
        raw = np.array([s[k][0] for s in seen]); d = np.array([s[k][1] for s in seen]); best = None
        for sg in (0, 1.5, 2.5, 4, 6, 9, 13, 18):
            v = raw
            if sg:
                m = int(3 * sg); w = np.exp(-.5 * (np.arange(-m, m + 1) / sg) ** 2); w /= w.sum(); i = np.arange(-m, n + m); i = i % (n - 1) if lp else np.clip(i, 0, n - 1); v = np.stack([np.convolve(raw[i][:, c], w, 'valid') for c in range(3)], 1)
                if not lp: e = np.clip(1 - np.minimum(np.arange(n), np.arange(n)[::-1]) / 5., 0, 1)[:, None] ** 2; v = v * (1 - e) + raw * e       # (the ends stay as posed: the clips fit together)
            v = v - d * (v * d).sum(1, keepdims=True); L = np.linalg.norm(v, axis=1, keepdims=True); v = v / np.maximum(L, 1e-9); a = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))).max()
            if best is None or a < best[0]: best = (a, v, sg)
            if a < limit: break
        worst = max(worst, best[0])
        if best[2]: use[k] = best[1]
    path = alt = None; ends = np.zeros(n) if lp else np.clip(1 - np.minimum(np.arange(n), np.arange(n)[::-1]) / 8., 0, 1); ends = ends * ends * (3 - 2 * ends)
    def solve():
        TT, RR = [], []
        for i in range(n):
            if alt: p.kneeto, p.follow = tuple(np.array(alt[0]) * (1 - ends[i]) + np.array(own[0]) * ends[i]), alt[1] * (1 - ends[i]) + own[1] * ends[i]      # (the ends as in every clip)
            p.force = None if path is None else path[i]; p.poles = {k: v[i] for k, v in use.items()}; a, b = p.local(Q[i], y(ts[i]) if callable(y) else y); TT.append(a); RR.append(b)
        return np.array(TT), np.array(RR)
    TT, RR = solve(); X = p.X; again = False
    if p.fold:                                                                                # short legs: the hips glide over the board (at most 20 mm a frame against it)
        W, G = fox.r.fk(TT, RR); b = X['Board']; path = glide(qrot(qmul(p.Q0[b], qinv(G[:, b])), W[:, X['Hips']] - W[:, b]), .020)
        if path is not None: TT, RR = solve()
        snap = lambda R: max(2 * np.degrees(np.arccos(np.abs((R[1:, X[a + k]] * R[:-1, X[a + k]]).sum(1)).clip(0, 1))).max() for a in ('Left', 'Right') for k in ('UpLeg', 'Leg')); deep = getattr(fox, 'deep', lambda *a: 0.); own = p.kneeto, p.follow; shy = False; d = deep(TT, RR); best = (snap(RR) + (3 * d if d > 20 else 0), TT, RR, None)
        for fo in (own[1], .6, .8, 1.):
          for kn in (own[0], (.40, .90, .0), (-.35, .80, .50), (-.10, .60, .80), (-.35, .80, -.50), (.70, .65, -.30)):            # (a knee that still snaps, or a thigh that goes through the board: another direction for this clip, or hips that follow the board more)
            if best[0] < 40: break
            alt = (kn, fo); path = None; a, b = solve(); W, G = fox.r.fk(a, b); path = glide(qrot(qmul(p.Q0[X['Board']], qinv(G[:, X['Board']])), W[:, X['Hips']] - W[:, X['Board']]), .020)
            if path is not None: a, b = solve()
            d = deep(a, b); shy = shy or d > 20; best = min(best, (snap(b) + (3 * d if d > 20 else 0), a, b, (alt, path)), key=lambda q: q[0])
        co, TT, RR, how = best
        if co >= 40 and how and shy:                                                          # the way round the board is chosen, but the knee still snaps into it: the thigh is calmed and its knee leads once more
            alt, path = how; g = np.array([p.group(q_)[0] for q_ in Q])
            for side in ('Left', 'Right'):
                i = X[side + 'UpLeg']; q = calm(RR[:, i], 26, lp)
                if q is not None: R2 = RR.copy(); R2[:, i] = q; W, _ = fox.r.fk(TT, R2); use['UpLeg' + str(i)] = unit_(qrot(qinv(g), W[:, X[side + 'Leg']] - W[:, i]))
            TT, RR = solve()
        p.kneeto, p.follow = own; p.force = None
    for side in () if p.fold else ('Left', 'Right'):                                         # knees: the thigh is calmed, its knee leads a second solution (the boots stay exact)
        i = X[side + 'UpLeg']; q = calm(RR[:, i], 24, lp)
        if q is not None: R2 = RR.copy(); R2[:, i] = q; W, _ = fox.r.fk(TT, R2); g = np.array([p.group(q_)[0] for q_ in Q]); use['UpLeg' + str(i)] = unit_(qrot(qinv(g), W[:, X[side + 'Leg']] - W[:, i])); again = True      # (back into the frame before the turn of the trick)
    if again: TT, RR = solve()
    if lp and hasattr(p, 'still'):                                                            # a loop is calm riding: a hand that must keep off the board does so evenly all the time, never in and out
        p.gone = []; solve(); far = {}
        for side, v in p.gone: far[side] = v if np.linalg.norm(v) > np.linalg.norm(far.get(side, np.zeros(3))) else far.get(side, np.zeros(3))
        if max(np.linalg.norm(v) for v in far.values()) > 1e-5: p.still = far; TT, RR = solve(); p.still = None
    for side in ('Left', 'Right'):                                                           # arms: a snap is spread over a few frames
        for k in ('Arm', 'ForeArm', 'Hand'):
            q = calm(RR[:, X[side + k]], 26, lp)
            if q is not None: RR[:, X[side + k]] = q
    p.poles = {}; p.force = None; return ts, TT, RR, worst


def unit_(v): return v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)


def glide(v, most):
    """the same for a place: no step longer than `most`, first and last frame stay"""
    v = v.copy(); w = np.zeros(len(v)); go = False
    for _ in range(400):
        hot = np.nonzero(np.linalg.norm(np.diff(v, axis=0), axis=1) > most)[0]
        if not len(hot): break
        go = True
        for h in hot: w[max(0, h - 2):h + 4] = .5
        w[0] = w[-1] = 0; m = v.copy(); m[1:-1] = (v[:-2] + 2 * v[1:-1] + v[2:]) / 4; v = v + (m - v) * w[:, None]
    return v if go else None


def calm(q, most, lp):
    """no joint turns more than `most` degrees in a frame: only the frames round a snap are changed, first and last frame never. None = nothing to do"""
    q = q.copy(); n = len(q)
    for i in range(1, n):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    step = lambda: 2 * np.degrees(np.arccos(np.abs((q[1:] * q[:-1]).sum(1)).clip(0, 1))); st = step()
    if st.max() <= most: return None
    w = np.zeros(n)
    for _ in range(400):
        st = step(); hot = np.nonzero(st > most * .97)[0]
        if not len(hot): break
        for h in hot: w[max(0, h - 2):h + 4] = np.maximum(w[max(0, h - 2):h + 4], .5)
        w[0] = w[-1] = 0; m = q.copy(); m[1:-1] = q[:-2] + 2 * q[1:-1] + q[2:]; m /= np.linalg.norm(m, axis=1, keepdims=True); q = q * (1 - w[:, None]) + m * w[:, None]; q /= np.linalg.norm(q, axis=1, keepdims=True)
    return q
