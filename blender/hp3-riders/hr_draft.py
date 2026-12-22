"""Quick pictures of poses while working: figure(pose) -> items; views from the game's low camera, the side, the front."""
import os, sys
from hr_pose import *
import hr_look as K, hr_board as BD
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.join(HERE, '../../sports/snow/models')
SC = 1.3 / .975                                                                          # the game's size


class Fox:
    def __init__(s, path=None, who='foxino', gear=True):
        r = s.r = Rider(path or os.path.join(MODELS, 'foxino-snowrider.glb')); s.body = next(i for i, n in enumerate(r.N) if 'mesh' in n and r.name[r.par[i]] == 'Body'); s.face(r, {'MouthClosed': 1}); s.p = Puppet(r); s.pic = {s.body: K.picture(r, s.body)}; s.board = BD.board(who); s.p.boardpts = np.vstack([p.V for p in s.board]); s.gear = []
        s.p.hide = {i for i, n in enumerate(r.N) if 'mesh' in n and i != s.body}
        if gear: import hr_gear; s.gear = hr_gear.gear(s)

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
            if i == s.body: out.append((qrot(g, V) * k + at, qrot(g, N), F, s.pic[i], .10))
        b = s.p.X['Board']; q = qmul(R[b], qinv(s.p.Q0[b])); out += [(qrot(g, qrot(q, p.V) + T[b]) * k + at, qrot(g, qrot(q, p.N)), p.F, p.col, p.gloss) for p in s.board]
        P, Q = r.fk(T, R)
        for bone, part in s.gear:
            if part.mat == 'M_ToyGlass' and not glass: continue
            b = r.ix[bone]; q = qmul(Q[b], qinv(s.p.Q0[b])); out.append((qrot(g, qrot(q, part.V - s.p.P0[b]) + P[b]) * k + at, qrot(g, qrot(q, part.N)), part.F, part.col, part.gloss))
        return out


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
        raw = np.array([s[k][0] for s in seen]); d = np.array([s[k][1] for s in seen]); best = None
        for sg in (0, 1.5, 2.5, 4, 6, 9, 13, 18):
            v = raw
            if sg:
                m = int(3 * sg); w = np.exp(-.5 * (np.arange(-m, m + 1) / sg) ** 2); w /= w.sum(); i = np.arange(-m, n + m); i = i % (n - 1) if lp else np.clip(i, 0, n - 1); v = np.stack([np.convolve(raw[i][:, c], w, 'valid') for c in range(3)], 1)
            v = v - d * (v * d).sum(1, keepdims=True); L = np.linalg.norm(v, axis=1, keepdims=True); v = v / np.maximum(L, 1e-9); a = np.degrees(np.arccos(np.clip((v[1:] * v[:-1]).sum(1), -1, 1))).max()
            if best is None or a < best[0]: best = (a, v, sg)
            if a < limit: break
        worst = max(worst, best[0])
        if best[2]: use[k] = best[1]
    TT, RR = [], []
    for i in range(n): p.poles = {k: v[i] for k, v in use.items()}; a, b = p.local(Q[i], y(ts[i]) if callable(y) else y); TT.append(a); RR.append(b)
    p.poles = {}; return ts, np.array(TT), np.array(RR), worst
