"""The Bips: one body in several shapes and three distances.   build(shape, lod) -> {node: (Mesh, origin)}   nodes: body, ball, armL, armR, eye, pupil, lidT, lidB (names and origins: tinyteam/future/c5/MODELS.md, read by tinyteam2/bips.js)
+Y up, he looks to +Z, his left = +X, foot of the ball at y 0, middle of the ball (0, .085, 0). lidT = the upper part of a shell round the eye, its edge level; lidB = the lower part. Both turn about the axis X through the middle of the eye.
Materials: tint (shell, takes the colour of the Bip), belly (pearl), dark (smoked glass, rubber), metal, glow."""
from bip_lib import *
RB = .085
# a body = rings on a middle line that bends ahead and back. top = height, a = half width, df/db = depth to the front/back, p/pl = how full the upper/lower end is, low = fatter below, z = the bend; win = window of the belly (upper end, gap above the foot, half width in degrees, roundness); eye (s = where, r, tip = degrees up); arm (s, degrees from the front)
SHAPES = dict(          # A: a drop with a small tail tip, B: an egg that leans back, C: a soft square      (never like a Minion: no yellow body, no goggle ring, no strap, no trousers, no mouth, no hands)
    A=dict(top=.460, a=.130, df=.118, db=.122, p=2.35, pl=3.6, pc=2., low=.14, z=lambda s: .016 * s, win=(.02, .10, 58, 2.3), eye=dict(s=.30, r=.076, tip=4), arm=(-.02, 98), tail=True),
    B=dict(top=.470, a=.126, df=.120, db=.112, p=2.5, pl=4.2, pc=2., low=.10, z=lambda s: -.066 * s - .020 * s * s, win=(.02, .10, 58, 2.3), eye=dict(s=.34, r=.074, tip=4), arm=(-.02, 95)),
    C=dict(top=.430, a=.142, df=.110, db=.112, p=5., pl=5., pc=3.1, low=.03, z=lambda s: 0 * s, win=(-.10, .12, 40, 3.4), eye=dict(s=.28, r=.080, tip=2, deep=.32), arm=(.02, 92)))
LOD = {0: dict(cols=14, rows=(2, 5, 3), eye=10, pup=16, ball=(10, 5), arm=(6, 3), lid=(7, 3, 2), x=2), 1: dict(cols=10, rows=(1, 3, 2), eye=8, pup=9, ball=(7, 3), arm=(4, 3), lid=(5, 2, 1), x=1), 2: dict(cols=7, rows=(1, 2, 1), eye=6, pup=6, ball=(5, 3), arm=(3, 2), lid=(3, 1, 1), x=0)}


class Skin:
    """the smooth surface of a body: at(s, th, out) = place, normal.   s -1 .. 1 from the foot to the crown, th 0 = front, + = its left"""
    def __init__(k, D):
        k.D = D; sf = np.linspace(-.97, -.4, 300); k.foot = float(sf[np.argmax(k.w(sf) * D['df'] > RB * 1.10)]); k.H = (D['top'] - .004 - .112) / (1 - k.foot); k.yc = D['top'] - .004 - k.H
    def w(k, s): D = k.D; return np.sqrt(np.maximum(1 - np.abs(s) ** np.where(s > 0, D['p'], D['pl']), 0)) * (1 - D['low'] * s)
    def mid(k, s): s = np.asarray(s, float); return np.stack([0 * s, k.yc + k.H * s, k.D['z'](s) - k.D['z'](np.float64(k.foot))], -1)
    def raw(k, s, th):
        D = k.D; w = k.w(s); e = 1e-3; t = unit(k.mid(s + e) - k.mid(s - e)); n = np.cross(X3, t); c, q = np.cos(th), np.sin(th); f = (np.abs(c) ** D['pc'] + np.abs(q) ** D['pc']) ** (-1 / D['pc']); c, q = c * f, q * f; return k.mid(s) + X3 * (D['a'] * w * q)[..., None] + n * (np.where(c > 0, D['df'], D['db']) * w * c)[..., None]
    def at(k, s, th, out=0.):
        s, th = np.broadcast_arrays(np.asarray(s, float), np.asarray(th, float)); P = k.raw(s, th); e = 1e-4; q = np.clip(s, -.999, .999); n = unit(np.cross(k.raw(q, th + e) - k.raw(q, th - e), k.raw(q + e, th) - k.raw(q - e, th))); top = np.abs(s) > .9999
        if top.any(): t = unit(k.mid(s[top]) - k.mid(s[top] * .998)); n[top] = t
        return P + n * np.broadcast_to(np.asarray(out, float), s.shape)[..., None], n


OUT = .004
def body(K, L):
    D = K.D; tp, gap, wide, q = D['win']; fo = K.foot; nc = L['cols']; r0, r1, r2 = L['rows']; M = []; b = fo + gap; X = L['x']; hw = (tp - b) / 2; sm = tp - hw; am = {2: .30, 1: .36, 0: .5}[X]; u = -np.cos(np.linspace(am, np.pi - am, r1 + 1)); op = lambda u: np.radians(wide) * np.sqrt(np.maximum(1 - np.abs(u) ** q, 0)); W = op(u)
    mid = list(sm + hw * u); low = list(-np.sin(np.linspace(np.arcsin(-fo), np.arcsin(-mid[0]), r0 + 1))[:-1]); up = list(np.sin(np.linspace(np.arcsin(mid[-1]), np.pi / 2, r2 + 2))[1:]); R, Nn = [], []
    for i, s in enumerate(low + mid + up):          # the columns next to the window move aside, those at the sides and the back stay
        w = W[i - len(low)] if len(low) <= i < len(low) + len(mid) else 0.; g = np.linspace(-1, 1, nc + 1); th = np.pi + g * np.pi - np.sign(g) * w * np.abs(g) ** 2.5; P, n = K.at(np.full(nc + 1, s), th, OUT) if s < .9999 else K.at(np.array([1.]), np.array([0.]), OUT); R.append(P); Nn.append(n)
    B = loft(R, 'tint', loop=False, N=Nn); a, z = len(low) - 1, len(low) + len(mid) - 1; o = lambda i: i * (nc + 1); B = B + Mesh(B.V, B.N, [(o(a), o(a + 1), o(a + 1) + nc), (o(z) + nc, o(z), o(z + 1))], 'tint'); M.append(B)
    # the rim of the window: a soft bevel down to the belly, a pearl cushion
    su, tu = np.r_[u, u[::-1]], np.r_[W, -W[::-1]]; pt = lambda k, h: K.at(sm + hw * su * k, tu * k, h); e = [(1, OUT), (.95, -.0016)] if X > 1 else [(1, OUT)]
    if X > 1: M.append(loft([pt(*a)[0] for a in e], 'tint'))
    e = [pt(k, h) for k, h in ([(.96, -.0020), (.70, .0020)] if X > 1 else [(1, OUT)])] + [K.at(np.array([sm]), np.array([0.]), .0034 if X > 1 else .0045)]; M.append(loft([a for a, _ in e], 'belly', N=[b for _, b in e]))
    # the foot: a dark soft ring lies over the ball
    th = np.linspace(0, 2 * np.pi, nc, endpoint=False); P = K.at(np.full(nc, fo), th, OUT)[0]; y0 = P[:, 1].mean(); M.append(loft([P, np.c_[np.sin(th) * RB * .93, np.full(nc, y0 - .0075), np.cos(th) * RB * .93]], 'dark', flip=True)); return join(M)


def fine(K, n=72): s = np.sin(np.linspace(np.arcsin(K.foot), np.pi / 2, n)); return loft([K.at(np.full(n, a), np.linspace(0, 2 * np.pi, n, endpoint=False), OUT)[0] if a < .9999 else K.at(np.array([1.]), np.array([0.]), OUT)[0] for a in s], 'tint')          # a dense copy to put things on


def build(which='A', lod=0):
    D = SHAPES[which]; L = LOD[lod]; X = L['x']; K = Skin(D); B = body(K, L); fi = fine(K); P = {}
    # ---- the eye: a dark glass lens in a round socket. Everything about it turns round its middle E
    e = D['eye']; re = e['r']; p, n = K.at(np.array([e['s']]), np.array([0.]), OUT); d = unit(n[0] * A(0, .45, .45) + Z3 * .55); d = rot(X3, -e['tip']) @ d; E = p[0] - d * re * e.get('deep', .42); u, v, _ = frame(d); ne = L['eye']; nk = L['pup']; r_t, r_b = re * 1.20, re * 1.13; rl = r_t + .0022
    circ = lambda n: (lambda a: np.outer(np.cos(a), u) + np.outer(np.sin(a), v))((np.arange(n) + .5) * 2 * np.pi / n); cap = lambda deg, r, dirs: E + d * r * np.cos(np.radians(deg)) + dirs * r * np.sin(np.radians(deg)); dn = lambda q: unit(q - E)
    dk = circ(nk); on = lambda r: (lambda t: E + dk * r + d * (.3 - t)[:, None])(cast(fi.V, fi.F, E + dk * r + d * .3, np.tile(-d, (nk, 1)))); hh = lambda q: ((q - E) @ d)[:, None]
    f0, f1 = on(rl + .0105), on(rl + .0070); C = [f0 - d * .0010, f1 + d * .0048, cap(61, re * 1.004, dk)] if X else [f0 - d * .001, cap(61, re * 1.004, dk)]; q = ((B.V - E) @ d)[:, None]; hid = (np.linalg.norm(B.V - E - d * q, axis=1) < rl * .97) & (q[:, 0] > -re * .8); B = B.keep(~hid[B.F].all(1)) + loft(C, 'tint')
    de = circ(ne); G = [cap(74, re, de), cap(46, re, de), (E + d * re)[None]] if X else [cap(66, re, de), (E + d * re * .96)[None]]; P['eye'] = (loft(G, 'dark', N=[dn(q) for q in G]), E)
    G = [cap(50, re + .0022, dk), cap(28, re + .0028, dk), (E + d * (re + .0028))[None]]; pu = loft(G, ['glow', 'dark'], N=[dn(q) for q in G])
    for (az, el, r) in ((-13, 15, .0150), (13, -12, .0066))[:X]: q = unit(d + u * np.tan(np.radians(-az)) + v * np.tan(np.radians(el))); uu, vv, _ = frame(q); r = r * re / .06; H = ring(E + q * (np.sqrt(re * re - r * r) + .0042), uu, vv, r, 7 if az < 0 else 5); pu = pu + Mesh(H, np.tile(q, (len(H), 1)), [(0, i, i + 1) for i in range(1, len(H) - 1)], 'belly')
    P['pupil'] = (pu, E)
    # ---- the lids: slices of an orange with their points at both ends of the axis X: any angle fits. In the file the edge is level (their own zero of bips.js)
    nl, r1, r2 = L['lid']; b = np.radians(np.linspace(-88, 88, nl + 1)); at = lambda r, al: E + r * (np.outer(np.sin(b), X3) + np.outer(np.cos(b) * np.sin(np.radians(al)), Y3) + np.outer(np.cos(b) * np.cos(np.radians(al)), Z3))
    def lid(o, a1, sg, rw):
        q = [at(re + .0042, 0)] * (X > 0) + [at(o, 0)] + [at(o, sg * x) for x in np.linspace(0, a1, rw + 1)[1:]]; N = [np.tile(Y3 * -sg, (nl + 1, 1)) * .8 + dn(q[0]) * .4, unit(dn(q[1]) + Y3 * -sg * .3)][0 if X else 1:] if X else [dn(q[0])]; N = [unit(x) for x in N] + [dn(x) for x in q[len(N):]]; return loft(q, 'tint', loop=False, flip=sg < 0, N=N)
    P['lidT'] = (lid(r_t, 158, 1, r1), E); P['lidB'] = (lid(r_b, 100, -1, r2), E)
    # ---- arms: short, no elbow, a mitten; they hang straight down from the shoulder, a metal cap on the shell
    s, th = D['arm']; na, ra = L['arm']
    for side, sg in (('L', 1), ('R', -1)):
        p, n = K.at(np.array([s]), np.array([np.radians(th) * sg]), OUT); p = p[0]; n = unit(n[0] * A(1, .3, .3)); J = p + n * .0135
        if X: B = B + turn(p, n, [(.0215, -.004), (.0195, .0042), (0, .0058)], na, 'metal')
        prof = {3: [(.0170, .004, 0), (.0300, -.058, .005), (.0225, -.110, .017)], 2: [(.0180, .006, 0), (.0300, -.080, .010)]}[ra]          # half width, height, bend to the outside
        G = [(J + A(0, .019, 0))[None]] + [ring(J + A(sg * q, y, 0), Z3, X3, r, na, r2=r * t) for (r, y, q), t in zip(prof, (.62, .40, .34))] + [(J + A(sg * .025, -.133, 0))[None]]; P['arm' + side] = (loft(G, 'tint', flip=True), J)
    # ---- the ball: soft dark rubber on a sideways axle, metal hubs, light marks on the tread that show how it rolls
    nb, rb = L['ball']; c = Y3 * RB; la = {5: (-90, -60, -22, 22, 60, 90), 3: (-90, -42, 42, 90)}[rb]; row = lambda q: ring(c + X3 * RB * np.sin(np.radians(q)) * (.94 if abs(q) == 60 else 1), Y3, Z3, RB * np.cos(np.radians(q)), nb, start=np.pi / nb) if abs(q) < 89 else (c + X3 * np.sign(q) * RB * .90)[None]; m = ['dark'] * (len(la) - 1)
    if X: m[0] = m[-1] = 'metal'
    b = loft([row(q) for q in la], m); i = nb + 2 * nb * ((len(la) - 1) // 2 - 1); f = b.m[i:i + 2 * nb].reshape(nb, 2); f[[0, nb // 2] if X > 1 else [0]] = 'belly'; P['ball'] = (b, c)
    cr, cn = K.at(np.array([1.]), np.array([0.]), OUT); P['_top'] = (cr[0], cn[0])
    if D.get('tail'):          # the tip of the drop: low at the back, it points up
        q, nn = K.at(np.array([-.34]), np.array([np.pi]), 0); q, t = q[0], nn[0]; k = {0: 5, 1: 5, 2: 4}[lod]; T = [(q - t * .030 - Y3 * .012, .062), (q + t * .010 - Y3 * .002, .043), (q + t * .036 + Y3 * .012, .025), (q + t * .056 + Y3 * .034, .011), (q + t * .063 + Y3 * .055, 0)]; T = T if X > 1 else [T[0], T[2], T[4]]
        ax = [t, unit(t + Y3 * .15), unit(t + Y3 * .7), unit(t * .6 + Y3), Y3] if X > 1 else [t, unit(t + Y3 * .7), Y3]; B = B + loft([ring(c, *frame(a)[:2], w, k) if w else c[None] for (c, w), a in zip(T, ax)], 'tint')
    if lod == 0:          # vents at the back and a light on the belly
        for j, sv in enumerate((.34, .20, .06)): wd = (.040 - .005 * j) / D['a']; q, nn = K.at(np.full(3, sv), np.pi + np.array([-1, 0, 1]) * wd, OUT); h = Y3 * .0055; B = B + loft([q - h, q + nn * .0026, q + h], 'dark', loop=False)
        sv = {'A': -.40, 'B': -.40, 'C': -.46}[which]; q, nn = K.at(np.array([sv]), np.array([0.]), .0050); B = B + turn(q[0], nn[0], [(.0125, -.002), (.0090, .0036), (0, .0044)], 7, 'glow', oval=.62)
    P['body'] = (B, A(0, 0, 0)); return {k: ((m[0].clean(), m[1]) if k[0] != '_' else m) for k, m in P.items()}
