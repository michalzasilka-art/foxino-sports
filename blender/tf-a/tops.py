"""The things on top of a Bip: they say what he is.   build(shape, name, lod) -> (Mesh, origin)      lamp propeller spoon leaf phones cap      (origin = the crown of the body, the foot of the thing sinks 5 mm into it)"""
import bip as B; from bip_lib import *
NAMES = ('lamp', 'propeller', 'spoon', 'leaf', 'phones', 'cap')


def plate(P, th, mat, up, mid=None):
    """a thin rounded plate from an outline P, seen from both sides; mid: its middle lies so much higher; th 0: no edge (far away)"""
    P = np.asarray(P, float); n = len(P); g = sum(np.cross(P[j] - P[0], P[(j + 1) % n] - P[0]) for j in range(n)); P = P if g @ up > 0 else P[::-1]
    if mid is None: V, F = P, [(0, j, j + 1) for j in range(1, n - 1)] if n != 6 else [(0, 1, 5), (1, 2, 4), (1, 4, 5), (2, 3, 4)]
    else: V, F = np.r_[P, [P.mean(0) + up * mid]], [(j, (j + 1) % n, n) for j in range(n)]
    F = np.array(F); a = Mesh(V + up * th / 2, shade(V, F), F, mat); b = Mesh(V - up * th / 2, -shade(V, F), F[:, ::-1], mat); M = a + b
    if th: s = np.r_[P - up * th / 2, P + up * th / 2]; f = np.array([f for j in range(n) for f in ((j, (j + 1) % n, (j + 1) % n + n), (j, (j + 1) % n + n, j + n))]); M = M + Mesh(s, shade(s, f), f, mat)
    return M


def lamp(lod, K):
    n = (9, 6, 4)[lod]; up = Y3; p = [(.030, -.006), (.026, .012), (.0185, .017), (.0215, .026), (.0385, .056), (.0345, .084), (.0170, .1015), (0, .106)]; m = ['metal', 'metal', 'dark', 'glow', 'glow', 'glow', 'glow']
    if lod: p, m = [p[0], p[2], p[4], p[5], p[7]] if lod == 1 else [p[0], p[4], p[7]], ['metal', 'glow', 'glow', 'glow'] if lod == 1 else ['metal', 'glow']
    return turn((0, 0, 0), up, p, n, m, up=Z3)
def propeller(lod, K):
    n = (7, 5, 3)[lod]; p = [(.024, -.006), (.0085, .010), (.0075, .056), (.0190, .058), (.0185, .072), (0, .082)]; m = ['metal', 'metal', 'dark', 'dark', 'dark']
    if lod: p, m = ([p[0], p[1], p[4], p[5]], ['metal', 'metal', 'dark']) if lod == 1 else ([p[0], p[5]], ['metal'])
    M = turn((0, 0, 0), Y3, p, n, m, up=Z3); L = {0: [(.012, .008), (.062, .023), (.097, .013), (.097, -.009), (.062, -.018), (.012, -.008)], 1: [(.012, .009), (.074, .023), (.097, .002), (.074, -.018), (.012, -.009)], 2: [(.012, .012), (.092, .020), (.092, -.018)]}[lod]
    for k in range(3):
        R = rot(Y3, 120 * k) @ rot(X3, 16); q = [R @ A(x, 0, -z) + Y3 * .064 for x, z in L]
        M = M + plate(q, .0055 if lod < 2 else 0, 'belly', R @ Y3)
    return M
def spoon(lod, K):
    n = (8, 6, 4)[lod]; T = rot(Z3, -9) @ rot(X3, -4); M = turn((0, 0, 0), Y3, [(.024, -.006), (.0150, .012), (.0080, .017)][: 3 if lod == 0 else 2], (7, 5, 3)[lod], 'metal', up=Z3)
    k = {0: [(.0062, .008), (.0052, .045), (.0070, .082)], 1: [(.0068, .006), (.0062, .080)], 2: [(.008, .0), (.007, .08)]}[lod]; h = loft([ring(A(0, y, 0), Z3, X3, r * .80, (5, 4, 3)[lod], np.pi / 4, r2=r * 1.25) for r, y in k], 'metal'); c = A(0, .122, 0); a, b = .0300, .0440
    a0 = lambda s, z, q=1.: c + np.c_[np.cos(t) * a * s, np.sin(t) * b * s - (np.sin(t) < -.7) * .002, np.full(n, z)]; t = np.pi / 2 + np.arange(n) * 2 * np.pi / n
    back = loft([a0(1, .0035), a0(.72, -.0095), (c - Z3 * .0150)[None]] if lod == 0 else [a0(1, .002), (c - Z3 * .014)[None]], 'metal', flip=True); bowl = loft([a0(1, .0035), a0(.62, -.0060), (c - Z3 * .0095)[None]] if lod == 0 else [a0(1, .002), (c - Z3 * .008)[None]], 'metal'); return M + (h + back + bowl).move(T)
def leaf(lod, K):
    P = np.array([(0, 0, 0), (.003, .034, -.004), (.010, .066, -.004), (.024, .092, .002)]) if lod == 0 else np.array([(0, 0, 0), (.006, .052, -.004), (.024, .092, .002)]) if lod == 1 else np.array([(0, 0, 0), (.024, .092, .002)]); r = {0: [.0072, .0062, .0054, .0046], 1: [.0075, .0062, .005], 2: [.009, .005]}[lod]
    M = turn((0, 0, 0), Y3, [(.023, -.006), (.0140, .010), (.0050, .013)][: 3 if lod == 0 else 2], (7, 5, 3)[lod], 'metal', up=Z3) + tube(P, r, (5, 4, 3)[lod], 'metal', up=Z3, caps=(False, False)); o = P[-1]; ax = unit(A(.86, .50, .10)); w = unit(np.cross(ax, A(-.35, .85, .30))); up = np.cross(w, ax); up = -up if up[1] < 0 else up; w = np.cross(up, ax)
    q = {0: [(-.004, 0, 0), (.022, .017, .004), (.050, .024, .005), (.078, .016, .001), (.100, 0, -.008), (.078, -.016, .001), (.050, -.024, .005), (.022, -.017, .004)], 1: [(-.004, 0, 0), (.034, .023, .005), (.074, .018, .001), (.100, 0, -.007), (.074, -.018, .001), (.034, -.023, .005)], 2: [(-.004, 0, 0), (.048, .025, .003), (.100, 0, -.006), (.048, -.025, .003)]}[lod]
    L = [o + ax * x + w * y + up * z for x, y, z in q]
    return M + plate(L, .0045 if lod < 2 else 0, 'leaf', up, mid=-.0035 if lod < 2 else None)
def phones(lod, K):
    """a band over the head, two soft cups at the sides (as high as the eye, behind the lid)"""
    top = K.at(np.array([1.]), np.array([0.]), B.OUT)[0][0]; s0 = .36; n = (4, 3, 2)[lod]; S = np.sin(np.linspace(np.arcsin(s0), np.pi / 2, n + 1)); th = np.radians(97); P = np.concatenate([K.at(S[:-1], np.full(n, th), .0105)[0], K.at(np.array([1.]), np.array([0.]), .0105)[0], K.at(S[:-1][::-1], np.full(n, -th), .0105)[0]]) - top
    T = unit(np.gradient(P, axis=0)); out = unit(np.cross(T, Z3)); out = out * np.sign((out * (P - A(0, -.12, 0))).sum(1))[:, None]; w, t = .0135, .0062; R = [np.array([p - Z3 * w - o * t, p - Z3 * w * .8 + o * t, p + Z3 * w * .8 + o * t, p + Z3 * w - o * t]) for p, o in zip(P, out)] if lod < 2 else [np.array([p - Z3 * w, p + o * t, p + Z3 * w]) for p, o in zip(P, out)]; M = loft(R, 'metal', loop=False)
    if (M.N * np.concatenate([np.repeat(o[None], len(R[0]), 0) for o in out]))[::1].sum() < 0: M = Mesh(M.V, -M.N, M.F[:, ::-1], M.m)
    k = (8, 6, 4)[lod]
    for sg in (1, -1):
        p, d = K.at(np.array([s0 - .02]), np.array([th * sg]), B.OUT); p, d = p[0] - top, unit(d[0] * A(1, .35, .6)); q, m = {0: ([(.0405, -.012), (.0405, .0110), (.0350, .0165), (.0300, .0270), (0, .0290)], ['dark', 'metal', 'tint', 'tint']), 1: ([(.040, -.010), (.040, .012), (.030, .027), (0, .029)], ['dark', 'tint', 'tint']), 2: ([(.040, -.008), (.034, .024), (0, .026)], ['dark', 'tint'])}[lod]; M = M + turn(p, d, q, k, m)
    return M
def cap(lod, K):
    """a little cook's hat of metal: a smooth band and a puffy crown"""
    n = (12, 8, 5)[lod]; a = np.arange(n) * 2 * np.pi / n; lob = 1 + (.055 if lod == 0 else 0) * np.where(np.arange(n) % 2, 1, -1); r = lambda r, y, l=1.: np.c_[np.sin(a) * r * (lob if l else 1), np.full(n, y), np.cos(a) * r * (lob if l else 1)]
    p = {0: [r(.0455, -.012, 0), r(.0440, .024, 0), r(.0410, .0275, 0), r(.0600, .046), r(.0640, .066), r(.0430, .087), A(0, .090, 0)[None]], 1: [r(.0455, -.012), r(.0425, .026), r(.0620, .056), r(.0420, .086), A(0, .090, 0)[None]], 2: [r(.0455, -.012), r(.0620, .058), A(0, .090, 0)[None]]}[lod]
    M = loft(p, {0: ['metal', 'dark', 'pearl', 'pearl', 'pearl', 'pearl'], 1: ['metal', 'pearl', 'pearl', 'pearl'], 2: ['metal', 'pearl']}[lod]); M.m[M.m == 'pearl'] = 'metal'; return M.move(rot(Z3, -7) @ rot(X3, -5))


def build(which, name, lod=0): K = B.Skin(B.SHAPES[which]); M = globals()[name](lod, K).clean(); return M, K.at(np.array([1.]), np.array([0.]), B.OUT)[0][0]


if __name__ == '__main__':
    import sys, bip_check as C
    for w in sys.argv[1:] or 'A':
        for l in range(3):
            for n in NAMES: M, o = build(w, n, l); Q = {k: v for k, v in B.build(w, l).items() if k[0] != '_'}; print(f'{w}{l} {n}: {len(M.F)} triangles, high {M.V[:, 1].max():.3f}'); C.one({**Q, n: (M.move(t=o), o)}, '   with the body')
