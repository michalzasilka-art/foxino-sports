"""The things on top of a Bip: they say what he is.   build(name, lod) -> (Mesh, origin)      lamp propeller spoon star phones cap      (origin = the crown of the body, the foot of the thing sinks 5 mm into it)"""
import bip as B; from bip_lib import *
DEEP = (-.006, -.010, -.018)          # how far the foot sinks into the crown (the far bodies have few corners)
NAMES = ('lamp', 'propeller', 'spoon', 'star', 'phones', 'cap')


def plate(P, th, mat, up, mid=None):
    """a thin rounded plate from an outline P, seen from both sides; mid: its middle lies so much higher; th 0: no edge (far away)"""
    P = np.asarray(P, float); n = len(P); g = sum(np.cross(P[j] - P[0], P[(j + 1) % n] - P[0]) for j in range(n)); P = P if g @ up > 0 else P[::-1]
    if mid is None: V, F = P, [(0, j, j + 1) for j in range(1, n - 1)] if n != 6 else [(0, 1, 5), (1, 2, 4), (1, 4, 5), (2, 3, 4)]
    else: V, F = np.r_[P, [P.mean(0) + up * mid]], [(j, (j + 1) % n, n) for j in range(n)]
    F = np.array(F); a = Mesh(V + up * th / 2, shade(V, F), F, mat); b = Mesh(V - up * th / 2, -shade(V, F), F[:, ::-1], mat); M = a + b
    if th: s = np.r_[P - up * th / 2, P + up * th / 2]; f = np.array([f for j in range(n) for f in ((j, (j + 1) % n, (j + 1) % n + n), (j, (j + 1) % n + n, j + n))]); M = M + Mesh(s, shade(s, f), f, mat)
    return M


def lamp(lod, K):
    n = (12, 7, 4)[lod]; p = [(.031, DEEP[lod]), (.0265, .011), (.0190, .0165), (.0185, .0225), (.0290, .036), (.0395, .057), (.0385, .076), (.0270, .095), (.0120, .1035), (0, .1055)]; m = ['metal', 'metal', 'dark', 'glow', 'glow', 'glow', 'glow', 'glow', 'glow']
    if lod: p, m = ([p[0], p[2], p[5], (.0350, .086), p[9]], ['metal', 'glow', 'glow', 'glow']) if lod == 1 else ([p[0], (.039, .066), p[9]], ['glow', 'glow'])
    return turn((0, 0, 0), Y3, p, n, m, up=Z3)
def propeller(lod, K):
    """it stands on a round stem, so the game may turn the whole thing about its own height"""
    n = (10, 5, 3)[lod]; p = [(.026, DEEP[lod]), (.0100, .009), (.0075, .020), (.0070, .058), (.0185, .061), (.0200, .072), (.0130, .0835), (0, .087)]; m = ['metal', 'metal', 'metal', 'dark', 'dark', 'dark', 'dark']
    if lod: p, m = ([p[0], (.0085, .012), (.0190, .068), p[7]], ['metal', 'metal', 'dark']) if lod == 1 else ([p[0], p[7]], ['metal'])
    M = turn((0, 0, 0), Y3, p, n, m, up=Z3); L = {0: [(.012, .007), (.046, .021), (.078, .026), (.099, .018), (.106, .001), (.099, -.015), (.078, -.021), (.046, -.015), (.012, -.007)], 1: [(.012, .009), (.076, .026), (.104, .002), (.076, -.021), (.012, -.009)], 2: [(.012, .012), (.100, .024), (.100, -.020)]}[lod]
    for k in range(3):
        R = rot(Y3, 120 * k) @ rot(X3, 15); q = [R @ A(x, 0, -z) + Y3 * .067 for x, z in L]; M = M + plate(q, .0060 if lod < 2 else 0, 'shell', R @ Y3, mid=.0015 if lod == 0 else None)
    return M
def spoon(lod, K):
    n = (14, 7, 4)[lod]; T = rot(Z3, -9) @ rot(X3, -4); M = turn((0, 0, 0), Y3, [(.026, -.006), (.0165, .010), (.0085, .0165)] if lod == 0 else [(.026, DEEP[lod]), (.0085, .0150)], (10, 5, 3)[lod], 'metal', up=Z3)
    k = {0: [(.0066, .008), (.0052, .036), (.0056, .064), (.0085, .084)], 1: [(.0068, .006), (.0070, .080)], 2: [(.008, .0), (.007, .08)]}[lod]; h = loft([ring(A(0, y, 0), Z3, X3, r * .80, (6, 4, 3)[lod], np.pi / 4, r2=r * 1.25) for r, y in k], 'metal'); c = A(0, .124, 0); a, b = .0325, .0455; t = np.pi / 2 + np.arange(n) * 2 * np.pi / n
    a0 = lambda s, z: c + np.c_[np.cos(t) * a * s * (1 + .10 * np.sin(t)), np.sin(t) * b * s, np.full(n, z)]
    back = loft([a0(1, .0030), a0(.80, -.0085), a0(.42, -.0150), (c - Z3 * .0165)[None]] if lod == 0 else [a0(1, .002), (c - Z3 * .015)[None]], 'metal', flip=True); bowl = loft([a0(1, .0030), a0(.93, .0036), a0(.74, -.0052), a0(.36, -.0106), (c - Z3 * .0116)[None]] if lod == 0 else [a0(1, .002), (c - Z3 * .009)[None]], 'metal'); return M + (h + back + bowl).move(T)
def star(lod, K):
    """a puffy star on a steel spring; the game may lean the whole thing about its foot, so it wobbles"""
    M = turn((0, 0, 0), Y3, [(.025, -.006), (.0195, .0060), (.0110, .0110), (0, .0120)] if lod == 0 else [(.025, DEEP[lod]), (.0060, .0120)], (10, 5, 3)[lod], 'metal', up=Z3); c = A(0, .099, 0); R = rot(Z3, -8) @ rot(X3, -6)
    if lod == 0: t = np.linspace(0, 1, 24); q = t * 2 * np.pi * 2.75; M = M + tube(np.c_[np.sin(q) * .0135, .0085 + .070 * t, np.cos(q) * .0135], .0034, 3, 'metal', up=Y3)
    else: M = M + tube([(0, .010, 0), (0, .092, 0)] if lod > 1 else [(0, .010, 0), (.010, .024, 0), (-.010, .040, 0), (.010, .056, 0), (-.004, .072, 0), (0, .092, 0)], .0050, 3, 'metal', up=Z3, caps=(False, False))
    a = np.arange(10) * np.pi / 5 + np.pi / 2; r = np.where(np.arange(10) % 2, .0225, .0375); g = lambda k, z, e=0.: c + np.c_[np.cos(a) * (r * k - e), np.sin(a) * (r * k - e), np.full(10, z)] @ R.T; p = lambda z: (c + R @ A(0, 0, z))[None]
    return M + (loft([p(-.0150), g(.62, -.0118), g(1, 0), g(.62, .0118), p(.0150)], 'star', flip=False) if lod == 0 else loft([p(-.014), g(1, 0), p(.014)], 'star'))
def phones(lod, K):
    """a band over the head, two soft cups at the sides, behind the eye"""
    top = K.one(1., 0)[0]; s0 = .30; n = (6, 3, 2)[lod]; S = np.sin(np.linspace(np.arcsin(s0), np.pi / 2, n + 1)); th = np.radians(104); P = np.concatenate([K.at(S[:-1], np.full(n, th), .0115)[0], K.at(np.array([1.]), np.array([0.]), .0115)[0], K.at(S[:-1][::-1], np.full(n, -th), .0115)[0]]) - top
    T = unit(np.gradient(P, axis=0)); out = unit(np.cross(T, Z3)); out = out * np.sign((out * (P - A(0, -.12, 0))).sum(1))[:, None]; w, t = .0140, .0060; ex = {0: [(-1, -1), (-1, .1), (-.62, 1), (.62, 1), (1, .1), (1, -1)], 1: [(-1, -1), (-.7, 1), (.7, 1), (1, -1)], 2: [(-1, 0), (0, 1), (1, 0)]}[lod]; R = [np.array([p + Z3 * w * a + o * t * b for a, b in ex]) for p, o in zip(P, out)]; M = loft(R, 'metal', loop=False)
    if (M.N * np.repeat(out, len(ex), 0)).sum() < 0: M = Mesh(M.V, -M.N, M.F[:, ::-1], M.m)
    k = (12, 7, 4)[lod]
    for sg in (1, -1):
        p, d = K.one(s0 - .02, np.degrees(th) * sg); p, d = p - top, unit(d * A(1, .35, .6)); q, m = {0: ([(.0380, -.014), (.0435, .0030), (.0400, .0125), (.0370, .0150), (.0350, .0245), (.0200, .0305), (0, .0320)], ['dark', 'dark', 'metal', 'tint', 'tint', 'tint']), 1: ([(.042, -.010), (.041, .012), (.032, .027), (0, .031)], ['dark', 'tint', 'tint']), 2: ([(.042, -.008), (.036, .024), (0, .028)], ['dark', 'tint'])}[lod]; M = M + turn(p, d, q, k, m)
    return M
def cap(lod, K):
    """a little cook's hat of metal: a smooth band and a puffy crown"""
    n = (16, 8, 5)[lod]; a = np.arange(n) * 2 * np.pi / n; lob = 1 + (.045 if lod == 0 else 0) * np.where(np.arange(n) % 2, 1, -1); r = lambda r, y, l=1.: np.c_[np.sin(a) * r * (lob if l else 1), np.full(n, y), np.cos(a) * r * (lob if l else 1)]
    p = {0: [r(.0475, -.014, 0), r(.0465, .022, 0), r(.0430, .0260, 0), r(.0585, .040), r(.0665, .058), r(.0610, .077), r(.0350, .0905), A(0, .094, 0)[None]], 1: [r(.0475, -.016), r(.0435, .025), r(.0650, .056), r(.0440, .087), A(0, .094, 0)[None]], 2: [r(.0475, -.024), r(.0650, .060), A(0, .094, 0)[None]]}[lod]
    return loft(p, {0: ['metal', 'dark', 'metal', 'metal', 'metal', 'metal', 'metal'], 1: ['metal'] * 4, 2: ['metal'] * 2}[lod]).move(rot(Z3, -7) @ rot(X3, -5))


def build(name, lod=0): K = B.Skin(); return globals()[name](lod, K).clean(), K.one(1., 0)[0]


if __name__ == '__main__':
    import bip_check as C
    for l in range(3):
        Q = B.build(l)
        for n in NAMES: M, o = build(n, l); print(f'{l} {n}: {len(M.F)} triangles, high {M.V[:, 1].max():.3f}'); C.one({**Q, n: (M.move(t=o), o)}, '   with the body')
