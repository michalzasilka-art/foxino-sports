"""The Bip: a drop with a small tail tip that rolls on a soft ball in half a shell.   build(lod) -> {node: (Mesh, origin)}   (the leaning egg and the soft square of the first proposal: commit dd859edc)
nodes: body, heart (a child of body: the lamp on the belly, it can blink), ball, armL, armR, eye, pupil, lidT, lidB      names and origins: tinyteam/future/c5/MODELS.md, read by shared/future/bips.js
+Y up, he looks to +Z, his left = +X, foot of the ball at y 0, middle of the ball (0, .085, 0). lidT = the upper part of a shell round the eye, its edge level; lidB = the lower part. Both turn about the axis X through the middle of the eye.
Materials: tint (takes the colour of the Bip), iris (half of it), shell (pearl), dark (smoked glass, rubber), metal, glow."""
from bip_lib import *
RB = .085; RC = .0990          # the ball; the half shell over it (outside)
D = dict(top=.460, a=.133, df=.120, db=.124, p=2.25, pl=2.5, low=.15, foot=.081, eye=dict(s=.27, r=.0835, tip=4, deep=.42), arm=(-.16, 97), belly=dict(s=-.525, hs=.228, th=31, q=2.05), heart=-.525, tail=-.42)
z_ = lambda s: .012 * s
OUT = .004
LOD = {0: dict(cols=16, rows=12, ball=(12, 8), eye=14, iris=17, fold=18, lid=(10, 6, 4), arm=(7, 6), cup=15, x=2), 1: dict(cols=12, rows=6, ball=(8, 4), eye=10, iris=10, fold=11, lid=(6, 4, 3), arm=(5, 3), cup=9, x=1), 2: dict(cols=6, rows=4, ball=(5, 3), eye=6, iris=6, fold=8, lid=(4, 3, 2), arm=(3, 2), cup=6, x=0)}


class Skin:
    """the smooth surface of the body: at(s, th, out) = place, normal.   s from the foot (-.8) to the crown (1), th 0 = front, + = his left"""
    def __init__(k):
        sf = np.linspace(-.97, -.3, 400); k.foot = float(sf[np.argmax(k.w(sf) * D['df'] > D['foot'])]); y0 = RB + np.sqrt((RC - .001) ** 2 - D['foot'] ** 2); k.H = (D['top'] - OUT - y0) / (1 - k.foot); k.yc = D['top'] - OUT - k.H
    def w(k, s): return np.sqrt(np.maximum(1 - np.abs(s) ** np.where(s > 0, D['p'], D['pl']), 0)) * (1 - D['low'] * s)
    def mid(k, s): s = np.asarray(s, float); return np.stack([0 * s, k.yc + k.H * s, z_(s) - z_(k.foot)], -1)
    def raw(k, s, th): w = k.w(s); e = 1e-3; t = unit(k.mid(s + e) - k.mid(s - e)); n = np.cross(X3, t); c, q = np.cos(th), np.sin(th); return k.mid(s) + X3 * (D['a'] * w * q)[..., None] + n * (np.where(c > 0, D['df'], D['db']) * w * c)[..., None]
    def at(k, s, th, out=0.):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float)); P = k.raw(s, th); e = 1e-4; q = np.clip(s, -.999, .999); n = unit(np.cross(k.raw(q, th + e) - k.raw(q, th - e), k.raw(q + e, th) - k.raw(q - e, th))); top = np.abs(s) > .9999
        if top.any(): n[top] = unit(k.mid(s[top]) - k.mid(s[top] * .998))
        return P + n * np.broadcast_to(np.asarray(out, float), s.shape)[..., None], n
    def one(k, s, deg, out=OUT): P, n = k.at(np.array([float(s)]), np.array([np.radians(deg)]), out); return P[0], n[0]
    def light(k, P):
        """the exact direction of the surface at points that lie on it"""
        s = np.clip((P[:, 1] - k.yc) / k.H, -.95, .995); th = np.arctan2(P[:, 0], P[:, 2])
        for _ in range(6): q, n = k.at(s, th, OUT); s = np.clip(s + (P[:, 1] - q[:, 1]) / k.H, -.95, .995); th = th + np.arctan2(P[:, 0], P[:, 2] + .02) - np.arctan2(q[:, 0], q[:, 2] + .02)
        return n
def fine(K, n=72): s = np.sin(np.linspace(np.arcsin(K.foot), np.pi / 2, n)); return loft([K.at(np.full(n, a), np.linspace(0, 2 * np.pi, n, endpoint=False), OUT)[0] if a < .9999 else K.at(np.array([1.]), np.array([0.]), OUT)[0] for a in s], 'tint')          # a dense copy to put things on


def heart(n):
    """outline of a soft heart, about 1 high, counter-clockwise, the lower tip first"""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi; x = 16 * np.sin(t) ** 3; y = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); P = np.c_[-x if False else x, y] / 30; P = P - [0, (P[:, 1].max() + P[:, 1].min()) / 2]; a = np.cross(P, np.roll(P, -1, 0)).sum(); return P if a > 0 else P[::-1]


def build(lod=0):
    L = LOD[lod]; X = L['x']; K = Skin(); fi = fine(K); P = {}; nc = L['cols']; th = np.linspace(0, 2 * np.pi, nc, endpoint=False) + np.pi / nc
    # ---- the body: rings, the crown is the last one
    S = np.sin(np.linspace(np.arcsin(K.foot), np.pi / 2, L['rows'] + 1)); R = [K.at(np.full(nc, s), th, OUT) if s < .9999 else K.at(np.array([1.]), np.array([0.]), OUT) for s in S]; B = loft([p for p, _ in R], 'tint', N=[n for _, n in R])
    # ---- the eye: a pearl ball in a soft fold of the shell. Everything about it turns round its middle E
    e = D['eye']; re = e['r']; p, n = K.one(e['s'], 0); d = unit(n * A(0, .45, .45) + Z3 * .55); d = rot(X3, -e['tip']) @ d; E = p - d * re * e['deep']; u, v, _ = frame(d); r_t, r_b = re + (.0066, .0078, .0066)[X], re + (.0036, .0044, .0054)[X]; rl = r_t + .0010; re *= (.80, .930, 1)[X]
    circ = lambda n: (lambda a: np.outer(np.cos(a), u) + np.outer(np.sin(a), v))((np.arange(n) + .5) * 2 * np.pi / n); cap = lambda deg, r, c: E + d * r * np.cos(np.radians(deg)) + c * r * np.sin(np.radians(deg)); tip = lambda r: (E + d * r)[None]; dn = lambda q: unit(q - E)
    dk = circ(L['fold']); k = len(dk); soft = lambda t, m: t if m == 0 else soft((np.roll(t, 1) + 2 * t + np.roll(t, -1)) / 4, m - 1); on = lambda r, M, m: (lambda t: E + dk * r + d * (.3 - soft(t, m))[:, None])(cast(M.V, M.F, E + dk * r + d * .3, np.tile(-d, (k, 1)))); f0, f1 = on(rl + .0105, B, 0), on(rl + .0030, fi, 3); n0 = K.light(f0); C = [f0 - n0 * .0006, f1 + d * .0034, cap(63, r_t + .0008, dk), cap(66.5, re * 1.002, dk)] if X > 1 else [f0 - n0 * .001, cap(62, r_t + .0012, dk), cap(66, re * 1.002, dk)] if X else [E + dk * rl * 1.13 - d * .020, cap(61, rl * 1.07, dk), cap(66, re * 1.01, dk)]; F = loft(C, 'tint'); F.N[:k] = n0 if X else unit(dk + d * .5)
    if X > 1: F.N[k:2 * k] = unit(K.light(f1) * .5 + d * .45 + dk * .30)          # one smooth roll all the way round
    if X: F.N[-2 * k:-k], F.N[-k:] = unit(d - dk * .5), unit(d * .35 - dk)
    q = ((B.V - E) @ d)[:, None]; hid = (np.linalg.norm(B.V - E - d * q, axis=1) < rl * 1.02) & (q[:, 0] > -re * .8); B = B.keep(~hid[B.F].all(1)) + F
    c = circ(L['eye']); G = [cap(74, re, c), cap(46, re, c), cap(22, re, c), tip(re)] if X > 1 else [cap(74, re, c), cap(40, re, c), tip(re)] if X else [cap(66, re, c), tip(re * .97)]; P['eye'] = (loft(G, 'shell', N=[dn(q) for q in G]), E)
    c = circ(L['iris']); r = re + (.0035, .0030, .0012)[X]; G = [(48, 'iris'), (43.5, 'iris'), (30, 'dark'), (15, 'dark')] if X > 1 else [(50, 'iris'), (31, 'dark')] if X else [(57, 'iris'), (36, 'dark')]; g = [cap(a, r, c) for a, _ in G] + [tip(r)]; pu = loft(g, [m for _, m in G], N=[dn(q) for q in g])
    for (az, el, w) in ((-13, 15, .0190), (15, -15, .0088))[:X]:
        q = unit(d + u * np.tan(np.radians(-az)) + v * np.tan(np.radians(el))); uu, vv, _ = frame(q); h = {(2, 0): 9, (2, 1): 7, (1, 0): 6}[(X, az > 0)]; rr = r + .0014; H = ring(E + q * np.sqrt(rr * rr - w * w), uu, vv, w, h); pu = pu + loft([H, (E + q * rr)[None]], 'shell', N=[dn(H), q[None]])
    P['pupil'] = (pu, E)
    # ---- the lids: thin slices of an orange with their points at both ends of the axis X: any angle fits. In the file the edge is level (their zero in bips.js)
    nl, r1, r2 = L['lid']; b = np.radians(np.linspace(-89, 89, nl + 1)); wd = (1 - .055 * abs(np.sin(b)) ** 20)[:, None]; at = lambda r, al: E + r * wd * (np.outer(np.sin(b), X3) + np.outer(np.cos(b) * np.sin(np.radians(al)), Y3) + np.outer(np.cos(b) * np.cos(np.radians(al)), Z3))
    def lid(o, a1, sg, rw): q = ([at(re + .0030, 0)] if X else []) + [at(o, sg * x) for x in np.linspace(0, a1, rw + 1)]; N = [dn(x) for x in q]; N[0] = unit(N[0] * .5 - Y3 * sg) if X else N[0]; return loft(q, 'tint', loop=False, flip=sg < 0, N=N)
    P['lidT'] = (lid(r_t, 156, 1, r1), E); P['lidB'] = (lid(r_b, 92, -1, r2), E)
    # ---- the belly: one soft pearl cushion that lies on the shell, a lamp like a heart on it
    y = D['belly']; m = (20, 12, 7)[lod]; a = np.arange(m) * 2 * np.pi / m + np.pi / 2; c, s = np.cos(a), np.sin(a); f = (np.abs(c) ** y['q'] + np.abs(s) ** y['q']) ** (-1 / y['q']); c, s = c * f, s * f; low = lambda k: np.radians(y['th']) * (1 + .04 * s * k)
    on = lambda P, n, h: P + n * (.03 + h - cast(B.V, B.F, P + n * .03, -n))[:, None]
    ro = [(1, -.0012), (.94, .0034), (.74, .0064)] if X > 1 else [(1, -.001), (.88, .0055)] if X else [(1, .0016)]; q = [K.at(y['s'] + y['hs'] * s * k, c * low(k) * k, OUT + h) for k, h in ro] + [K.at(np.array([y['s']]), np.array([0.]), OUT + .0070 * (X > 0) + .002)]; q[0] = (on(q[0][0] - q[0][1] * ro[0][1], q[0][1], ro[0][1] * (X != 1) + .0012 * (X == 1)), q[0][1]); q[-1] = q[-1] if X else (on(*q[-1], .0045), q[-1][1]); M = loft([g for g, _ in q], 'shell'); i = len(q[0][0]); M.N[2 * i if X > 1 else i:] = np.concatenate([g for _, g in q[2 if X > 1 else 1:]]); B = B + M
    if X: p, n = K.one(D['heart'], 0, OUT + .0072); uu, vv, _ = frame(n); O = heart(12 if X > 1 else 8) * .037; g = lambda k, h: p + n * h + np.outer(O[:, 0] * k, uu) + np.outer(O[:, 1] * k + (1 - k) * .003, vv); P['heart'] = (loft([g(1, -.002), g(.86, .0042), (p + n * .0062 + vv * .003)[None]] if X > 1 else [g(1, .001), (p + n * .005 + vv * .003)[None]], 'glow'), p)
    # ---- half a shell over the ball, a lip of metal
    w = L['cup']; a = np.arange(w) * 2 * np.pi / w; g = lambda r, h: np.c_[np.sin(a) * r, np.full(w, RB + h), np.cos(a) * r]; sp = lambda f: g(RC * np.sin(np.radians(f)), RC * np.cos(np.radians(f)))
    rows, m = ([sp(52), sp(74), g(RC + .0022, -.0005), g(RC + .0004, -.0105), g(RB + .0030, -.0100)], ['tint', 'tint', 'metal', 'dark']) if X > 1 else ([sp(50), sp(72), g(RC + .001, -.0050), g(RB + .0025, -.0060)], ['tint', 'tint', 'dark']) if X else ([sp(46), g(RC * 1.08, -.004), g(RB * 1.02, -.010)], ['tint', 'dark']); B = B + loft(rows, m, flip=True)
    # ---- shoulders and flippers: round, soft, no elbow, no hand
    s, tq = D['arm']; na, ra = L['arm']
    for side, sg in (('L', 1), ('R', -1)):
        p, n = K.one(s, tq * sg); n = unit(n * A(1, .5, .3)); J = p + n * (.0215 if X else .0010)
        if X: B = B + turn(p, n, [(.0235, -.004), (.0205, .0085), (.0110, .0150), (0, .0165)] if X > 1 else [(.0235, -.003), (0, .0150)], na if X > 1 else 5, 'metal')
        prof = {6: [(.0165, .0105, 0, .92), (.0235, -.0150, .002, .84), (.0335, -.0540, .006, .72), (.0368, -.0830, .008, .68), (.0310, -.1110, .006, .68), (.0170, -.1280, .003, .70)], 3: [(.0190, .0085, 0, .9), (.0355, -.0650, .007, .72), (.0285, -.1140, .005, .70)], 2: [(.0200, .0080, 0, .8), (.0370, -.0880, .007, .68)]}[ra]          # half width, height, bend to the outside, how thick
        G = [(J + A(0, .0185, 0))[None]] + [ring(J + A(sg * x, h, 0), Z3, X3, r, na, r2=r * t) for r, h, x, t in prof] + [(J + A(sg * .001, -.1335, 0))[None]]; P['arm' + side] = (loft(G, 'tint', flip=True), J)
    # ---- the ball: soft, round, with light dots that show how it rolls
    nb, rb = L['ball']; c = Y3 * RB; q = np.radians(np.linspace(-90, 90, rb + 1)); k = 1.13 if X == 0 else 1; G = [ring(c + X3 * RB * np.sin(f), -Y3, -Z3, RB * k * np.cos(f), nb) if abs(np.cos(f)) > 1e-6 else (c + X3 * RB * np.sin(f))[None] for f in q]; b = loft(G, 'dark', N=[unit(g - c) for g in G]); n0, f0 = len(b.V), len(b.F)
    if X > 1:
        for side, off in ((2, 1), (6, 2)):          # a dot sits round a corner of the ball, its points on the edges that run there: so no edge of the ball comes through it
            for i in range(4):
                p = c + X3 * RB * np.sin(q[side]) + (-Y3 * np.cos((off + 3 * i) * 2 * np.pi / nb) - Z3 * np.sin((off + 3 * i) * 2 * np.pi / nb)) * RB * np.cos(q[side]); near = np.unique(np.concatenate([f for f in b.V[b.F[:f0]] if np.linalg.norm(f - p, axis=1).min() < 1e-6]).round(7), axis=0); D_ = unit(near[np.linalg.norm(near - p, axis=1) > 1e-5] - p)
                m = unit(p - c); uu, vv, _ = frame(m); w = np.arctan2(D_ @ vv, D_ @ uu); D_ = D_[np.argsort(w)]; w = np.sort(w); g = [];
                for a in range(len(w)): g.append(D_[a]); gap = (w[(a + 1) % len(w)] - w[a]) % (2 * np.pi); g += [unit(D_[a] + D_[(a + 1) % len(w)])] if gap > 1.1 else []
                H = p + np.array(g) * .0205 + m * .0013; b = b + loft([H, (p + m * .0013)[None]], 'shell', N=[unit(H - c), m[None]])
    else: i = nb + 2 * nb * (rb // 2 - 1); f = b.m[i:i + 2 * nb].reshape(nb, 2); f[[0, nb // 2] if X else [0]] = 'shell'
    P['ball'] = (b, c)
    # ---- the tip of the drop: low at the back, it points up; vents
    q, t = K.one(D['tail'], 180); k = (8, 5, 3)[lod]; T = [(q + t * .012 + Y3 * .002, .043), (q + t * .034 + Y3 * .013, .0270), (q + t * .053 + Y3 * .034, .0125), (q + t * .0585 + Y3 * .052, 0)]; ax = [unit(t + Y3 * .2), unit(t + Y3 * .7), unit(t * .6 + Y3), Y3]; T, ax = (T, ax) if X > 1 else ([T[1], T[3]], [ax[1], ax[3]]) if X else (T[3:], ax[3:])
    o = ring(q + t * .05, *frame(t)[:2], .060, k); h = cast(B.V, B.F, o, np.tile(-t, (k, 1))); o = o - t * np.nan_to_num(h, nan=.07)[:, None]; n0 = K.light(o); M = loft([o - n0 * .0012] + [ring(c, *frame(a)[:2], w, k) if w else c[None] for (c, w), a in zip(T, ax)], 'tint'); M.N[:k] = n0; B = B + M
    if X > 1:
        for sv, w in ((.60, .0135), (.33, .0165), (.06, .0190)): q, nn = K.one(sv, 180); B = B + turn(q, nn, [(w, -.0008), (w * .72, .0042), (0, .0058)], 6, 'shell')          # three pearl buttons down the back (no single round thing there: with the tail it would look like a second face)
    P['body'] = (B, A(0, 0, 0)); return {k: (m.clean(), o) for k, (m, o) in P.items()}
