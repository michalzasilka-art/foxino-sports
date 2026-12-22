"""The new freestyle board: a real twin tip with kick, sidecut, sidewall and steel edge, a hard graphic of cuts (three claw marks), no text. numpy only.
board(look) -> [Part]; frame of the file: +X nose, +Z toe side, y 0 = the base on the snow. Colours sit in the corners (linear), so the graphic is sharp at every distance."""
import numpy as np
import hr_look as K
C = lambda h: K.lin(K.h2(h))
LEN, TOP, FLAT, KICK = .490, .034, .325, .088                                            # half length, height of the deck, where the tips begin to rise, how high
LOOK = {'foxino': dict(deck='2F2A86', deck2='FF8A26', base='FF9A33', base2='3A33A8', claw='FFF6E2', side='1E1A4E', edge='D5DEF0'),
        'rob': dict(deck='B3202A', deck2='2E9BE0', base='2EA8F0', base2='C4232E', claw='FFFFFF', side='1A2A48', edge='D5DEF0'), 'bear': dict(deck='1F7A3A', deck2='FFC928', base='FFD23A', base2='1F8A40', claw='FFFFFF', side='163A22', edge='D5DEF0'), 'hare': dict(deck='F4F7FF', deck2='FF5FA2', base='FF6BAA', base2='3BB4F2', claw='FFFFFF', side='2A4C9A', edge='D5DEF0')}


class Part:
    def __init__(s, name, V, N, F, col, mat='M_Toy', node='Board', gloss=.35): s.name, s.V, s.N, s.F, s.col, s.mat, s.node, s.gloss = name, np.asarray(V, float), np.asarray(N, float), np.asarray(F, int), np.asarray(col, float), mat, node, gloss


def half(x):
    """half width at x: sidecut, then a full round tip"""
    a = np.abs(x); w = .108 + .017 * (np.clip(a, 0, FLAT + .03) / (FLAT + .03)) ** 2; t = np.clip((a - .355) / (LEN - .355), 0, 1); return w * (1 - t ** 2.5) ** (1 / 2.1)


def rise(x): a = np.clip((np.abs(x) - FLAT) / (LEN - FLAT), 0, 1); return KICK * a ** 1.75
def thick(x): a = np.clip((np.abs(x) - .24) / (LEN - .24), 0, 1); return TOP - .013 * a


def cut(polys, n, d):
    """cuts convex polygons in the plane (x, z) by the line n . p = d; returns the pieces, marked with the side"""
    out = []
    for p, tag in polys:
        s = p @ n - d
        for sg in (1, -1):
            q = []
            for i in range(len(p)):
                a, b, sa, sb = p[i], p[(i + 1) % len(p)], s[i] * sg, s[(i + 1) % len(p)] * sg
                if sa >= -1e-9: q.append(a)
                if (sa > 1e-9 and sb < -1e-9) or (sa < -1e-9 and sb > 1e-9): q.append(a + (b - a) * (sa / (sa - sb)))
            if len(q) > 2:
                q = np.array(q); ar = .5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], -1)) - np.dot(q[:, 1], np.roll(q[:, 0], -1)))
                if ar > 2e-7: out.append((q, tag + (sg > 0,)))
    return out


def inside(polys, quad):
    """marks which pieces lie in a convex shape (cuts along its sides)"""
    q = np.array(quad, float); c = q.mean(0); rest, todo = [], [(p, ()) for p in polys]
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]; n = np.array([b[1] - a[1], a[0] - b[0]]); n = n / np.linalg.norm(n); d = a @ n
        if c @ n < d: n, d = -n, -d
        nxt = []
        for p, t in cut(todo, n, d): (nxt if t[-1] else rest).append((p, ()))
        todo = nxt
    return [p for p, _ in rest], [p for p, _ in todo]


def claw(x, z, L, w, tilt, bend=0.):
    """one claw mark: a long wedge, pointed at both ends"""
    a = np.radians(tilt); d, n = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]); c = np.array([x, z]); return [c - d * L / 2, c - d * L * .08 + n * w / 2, c + d * L / 2, c + d * L * .02 - n * w / 2]


def board(who='foxino', nx=18, k=1.0, claws=True):
    L = {n: C(v) for n, v in LOOK[who].items()}; u = np.linspace(-1, 1, nx + 1); X = np.sign(u) * LEN * (1 - (1 - np.abs(u)) ** 1.8) * .9995; m = 3; parts = []; eps = 1e-4
    slope = lambda f, x: (f(x + eps) - f(x - eps)) / (2 * eps)
    def surf(P, top):                                                                    # a point of the plan (x, z) on the deck or the base, with its normal
        x = P[:, 0]; y = rise(x) + (thick(x) if top else 0); s = slope(lambda q: rise(q) + (thick(q) if top else 0), x); n = np.stack([-s, np.ones_like(s), np.zeros_like(s)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True); return np.stack([x, y, P[:, 1]], 1), n if top else -n
    up = [(X[i], half(X[i])) for i in range(nx + 1)]; O = np.array(up + [(x, -z) for x, z in up[-2:0:-1]]); nr = len(O); d = np.roll(O, -1, 0) - np.roll(O, 1, 0); No = np.stack([d[:, 1], -d[:, 0]], 1); No /= np.linalg.norm(No, axis=1, keepdims=True); No = np.where(((No * O).sum(1) < 0)[:, None], -No, No)
    for top in (True, False):
        I_ = O - No * (.011 if top else .008); w = np.maximum(I_[:nx + 1, 1], 0); xi = I_[:nx + 1, 0]; strips = []
        for i in range(nx):
            q = np.array([[xi[i], -w[i]], [xi[i + 1], -w[i + 1]], [xi[i + 1], w[i + 1]], [xi[i], w[i]]]); q = q[[j for j in range(4) if np.linalg.norm(q[j] - q[j - 1]) > 1e-6]]
            if len(q) > 2: strips.append(q)
        if top: shapes = [(L['deck2'], [[.262, -.2], [.60, -.2], [.60, .2], [.372, .2]]), (L['deck2'], [[-.262, .2], [-.60, .2], [-.60, -.2], [-.372, -.2]])] + [(L['claw'], claw(x, 0, .235, .017, 68)) for x in (-.038, .0, .038)]
        else: shapes = [(L['base2'], [[-.07, -.2], [.10, -.2], [.07, .2], [-.10, .2]]), (L['base2'], [[.335, -.2], [.60, -.2], [.60, .2], [.305, .2]]), (L['base2'], [[-.335, .2], [-.60, .2], [-.60, -.2], [-.305, -.2]])] + [(L['claw'], claw(sx * (x + .19), 0, .24, .022, 68)) for sx in (1, -1) for x in (-.042, 0, .042)]
        if not claws: shapes = [q for q in shapes if q[0] is not L['claw']]
        left, col = [(p, L['deck'] if top else L['base']) for p in strips], []
        for c, quad in shapes:
            nxt = []
            for p, c0 in left: o, i = inside([p], quad); nxt += [(a, c0) for a in o] + [(a, c) for a in i]
            left = nxt
        V, N, F, Q = [], [], [], []
        for p, c in left:
            v, n = surf(p, top); b = sum(map(len, V)); a2 = np.dot(p[:, 0], np.roll(p[:, 1], -1)) - np.dot(p[:, 1], np.roll(p[:, 0], -1)); o = list(range(len(p))); o = o if (a2 < 0) == top else o[::-1]                    # (x, z) turning the other way = seen from above
            V.append(v); N.append(n); Q.append(np.tile(c, (len(p), 1))); F += [(b + o[0], b + o[i], b + o[i + 1]) for i in range(1, len(p) - 1)]
        parts.append(Part('deck' if top else 'base', np.vstack(V), np.vstack(N), F, np.vstack(Q), gloss=.14))
    # sidewall and steel edge: rings round the outline
    def ring(ins, h, tilt): p = O - No * ins; x = p[:, 0]; y = rise(x) + h * thick(x); nn = np.stack([No[:, 0] * np.cos(tilt), np.full(nr, np.sin(tilt)), No[:, 1] * np.cos(tilt)], 1); return np.stack([p[:, 0], y, p[:, 1]], 1), nn
    for nm, a, b, c in (('edge', ring(.008, 0, -1.2), ring(0, .20, -.35), L['edge']), ('side', ring(0, .20, -.1), ring(.011, 1.0, .9), L['side'])):
        V = np.vstack([a[0], b[0]]); N = np.vstack([a[1], b[1]]); F = []
        for i in range(nr): j = (i + 1) % nr; F += [(i, j, nr + j), (i, nr + j, nr + i)]
        F = np.array(F); g = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F = np.where(((g * N[F].mean(1)).sum(1) < 0)[:, None], F[:, ::-1], F); parts.append(Part(nm, V, N, F, np.tile(c, (len(V), 1)), 'M_ToyMetal' if nm == 'edge' else 'M_Toy', gloss=.7 if nm == 'edge' else .2))
    if k != 1: 
        for p in parts: p.V = p.V * k
    return parts


def highback(who='foxino', stance=.185, duck=(20, -10), sole=.022):
    """the back of each binding: a strong shell behind the boot, in the accent colour"""
    return []


if __name__ == '__main__':
    import sys; P = board(); it = [(p.V, p.N, p.F, p.col, p.gloss) for p in P]; print({p.name: len(p.F) for p in P}, sum(len(p.F) for p in P)); c = [0, .02, 0]
    K.sheet(sys.argv[1], [[K.render(it, e, c, 24, 560, 380, back='show') for e in ((1.6, 1.3, 1.5), (0, 2.6, .01), (2.3, .35, 1.0))], [K.render([(V * [1, 1, 1] + [0, .5, 0], N, F, C_, g) for V, N, F, C_, g in it], e, (0, .5, 0), 24, 560, 380, back='show') for e in ((1.6, -.8, 1.5), (0, -2.1, .3), (.9, .75, .8))]])
