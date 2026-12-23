"""Foxino's head for ULTRA: the head of his new body, ski goggles on the forehead (frame, foam, lens, strap with sliders)."""
from ru_lib import *
import os, heapq
HS, HP = 1.03, A(0, .654, -.062)          # the head's size and place (joint of the Head: 0, .646, -.07)
_Q = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'foxhead.npz'))


GC = A(0, .8560, .0560); TILT = np.radians(-17)          # middle of the goggles, leaning back
def gplace(x, y, h, R=.128):
    """a point of the goggles: x along the bent front, y up, h outwards"""
    x, y, h = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(h, float)); a = x / R; P = np.stack([np.sin(a) * (R + h), y, np.cos(a) * (R + h) - R], -1); c, s = np.cos(TILT), np.sin(TILT); return np.stack([P[..., 0], P[..., 1] * c - P[..., 2] * s, P[..., 1] * s + P[..., 2] * c], -1) + GC
def glocal(P, R=.128):
    """the other way round: point -> x, y, h of the goggles"""
    q = P - GC; c, s = np.cos(TILT), np.sin(TILT); y = q[:, 1] * c + q[:, 2] * s; z = -q[:, 1] * s + q[:, 2] * c + R; r = np.hypot(q[:, 0], z); return np.arctan2(q[:, 0], z) * R, y, r - R


def curl(V, F, sk, deg=58, piv=(.205, .040), pull=.82):
    """the curl of hair stands up behind the goggles instead of hanging over the forehead: turned back round its root"""
    H = np.unique(F[~sk]); B = np.intersect1d(H, np.unique(F[sk])); E = {}
    for t in F[~sk]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): L = np.linalg.norm(V[a] - V[b]); E.setdefault(a, []).append((b, L)); E.setdefault(b, []).append((a, L))
    D = {b: 0. for b in B}; q = [(0., b) for b in B]; heapq.heapify(q)
    while q:
        d, a = heapq.heappop(q)
        if d > D[a]: continue
        for b, L in E.get(a, ()):
            if d + L < D.get(b, 9): D[b] = d + L; heapq.heappush(q, (d + L, b))
    w = ss(.004, .046, np.array([D.get(h, 0.) for h in H])) * ss(-.030, .030, V[H, 2]); a = np.radians(deg) * w; P = V[H].copy(); y, z = P[:, 1] - piv[0], (P[:, 2] - piv[1]) * (1 - (1 - pull) * w)
    P[:, 1], P[:, 2] = piv[0] + y * np.cos(a) + z * np.sin(a), piv[1] + z * np.cos(a) - y * np.sin(a); Q = P * HS + HP; x, y, h = glocal(Q); k = ss(.150, .125, abs(x)) * ss(.066, .054, y) * (w > .02); h2 = np.minimum(h, -.034 + .004 * (y / .05)); Q = gplace(x, y, h * (1 - k) + h2 * k); V = V.copy(); V[H] = (Q - HP) / HS; return V          # nothing of the curl stands in the goggles


def head():
    """mesh, places in the picture (per corner), only the skin as a surface (without the curl)"""
    V, N, F, uv, skin = _Q['V'].astype(float), _Q['N'].astype(float), _Q['F'], _Q['uv'].astype(float), _Q['skin']; nh = int(_Q['nh']); y = V[:, 1]; rad = np.hypot(V[:, 0], V[:, 2] + .004); nk = (y < -.004) & (rad < .055)
    F0 = F[:nh][skin[:nh]]; H = np.unique(F[:nh][~skin[:nh]]); V = curl(V, F[:nh], skin[:nh]); N = N.copy(); N[H] = normals(V, F[:nh])[H]
    m = Mesh(V * HS + HP, N, F, ['head'] * len(F)); a = np.where(nk, ss(-.045, .004, y), 1.)[:, None]; w = one(len(V), Head=1.) * a + one(len(V), Neck=1.) * (1 - a); k = np.where(nk, 1 - ss(-.085, -.045, y), 0.)[:, None]; m.w = w * (1 - k) + one(len(V), Spine2=1.) * k; return m, uv, (m.v, F0)


def goutline(e, n=15, a=.1180):
    """upper and lower edge of the glass, moved outwards by e"""
    u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, n)); x = u * (a + e); q = np.maximum(1 - abs(u) ** 3.6, 0) ** (1 / 2.3); top = (.0385 + e) * q + .0045 * (1 - u ** 2); bot = -(.0400 + e) * q + (.0275 - e * .5) * np.exp(-np.maximum(abs(x) - .006, 0) ** 2 / .0250 ** 2) * (1 - u ** 2); return x, top, bot
def goggles(sk, n=15):
    L = []
    def ring(e): x, t, b = goutline(e, n); return np.concatenate([x, x[-2:0:-1]]), np.concatenate([t, b[-2:0:-1]])
    loop = lambda e, h: gplace(*ring(e), h); xx, yy = ring(.0040); o = gplace(xx, yy, .060); d = unit(gplace(xx, yy, -.060) - o); D, M = cast(sk, o, d); hh = np.clip(np.where(np.isfinite(D), .060 - D - .004, -.060), -.052, -.0165)          # the foam reaches the forehead
    for _ in range(2): hh = np.maximum(hh * .5 + (np.roll(hh, 1) + np.roll(hh, -1)) * .25, -.052)
    #                 out     forward   part
    R = [(.0065, -.0150, 'gfoam'), (.0098, -.0135, 'goggle'), (.0120, -.0060, 'goggle'), (.0105, .0030, 'goggle'), (.0060, .0068, 'goggle'), (.0005, .0055, 'goggle'), (-.0030, .0008, 'goggle')]
    rows = [gplace(xx * .30, yy * .30, hh - .004), gplace(xx * .97, yy * .95, hh), gplace(xx, yy, hh)] + [loop(e, h) for e, h, _ in R]; m = loft(rows, ['gfoam', 'gfoam'] + [p for _, _, p in R]); k = 4 * (n - 1); g = np.cross(m.v[m.t[:, 1]] - m.v[m.t[:, 0]], m.v[m.t[:, 2]] - m.v[m.t[:, 0]]); q = slice(4 * k, 5 * k)          # which way round: the strip at the widest place looks outwards
    if (g[q] * (m.v[m.t[q]].mean(1) - GC)).sum() < 0: m = Mesh(m.v, -m.n, m.t[:, ::-1], m.p)
    L.append(m); x, t, b = goutline(-.0028, n); f = np.linspace(0, 1, 5); V = np.concatenate([gplace(x, t * (1 - q) + b * q, .0012 + .0060 * np.sin(np.pi * np.clip(q, 0, 1)) ** .8 * (1 - (abs(x) / x.max()) ** 4)) for q in f]); T = []
    for r in range(4):
        for i in range(n - 1): a_, b_, c_, d_ = r * n + i, (r + 1) * n + i, (r + 1) * n + i + 1, r * n + i + 1; T += [(a_, b_, c_), (a_, c_, d_)]
    T = np.array(T); ar = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); L.append(closed(V, T[ar > 1e-9], 'lens')); return L


SY = lambda z: .8450 + (z - .030) * .440          # the strap lies in a plane that falls to the back
def hull2(P):
    """the tight line round points (x, z)"""
    P = P[np.lexsort((P[:, 1], P[:, 0]))]; cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def half(Q):
        h = []
        for p in Q:
            while len(h) > 1 and cr(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return np.array(half(P) + half(P[::-1]))
def gstrap(sk, n=27):
    """the strap: a tight band from the goggles over the roots of the ears round the back"""
    a = np.radians(np.arange(0, 360, 5)); d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); c = A(0, 0, -.045); side = gplace(.1210, 0., -.0060); pts = []
    for q in (-.0130, 0., .0130):
        r = np.full(len(a), .15)
        for _ in range(4): z = c[2] + d[:, 2] * r; o = c + d * .36; o[:, 1] = SY(z) + q; D, M = cast(sk, o, -d); r = np.where(np.isfinite(D), .36 - D, r)
        pts.append(np.stack([d[:, 0] * r, c[2] + d[:, 2] * r], 1))
    P = np.concatenate(pts); P = P[P[:, 1] < side[2] - .004]; P = np.concatenate([P, [[side[0], side[2]], [-side[0], side[2]]]]); H = hull2(P); near = lambda q: np.argmin(np.hypot(*(H - q).T)); H = np.roll(H, -near([side[0], side[2]]), 0); j = near([-side[0], side[2]])
    if j < len(H) / 2: H = np.roll(H[::-1], 1, 0); j = near([-side[0], side[2]])
    H = H[:j + 1]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(H, axis=0).T))]; u = np.linspace(0, l[-1], n); Q = np.stack([np.interp(u, l, H[:, 0]), np.interp(u, l, H[:, 1])], 1)
    for _ in range(2): Q[1:-1] = Q[1:-1] * .5 + (Q[2:] + Q[:-2]) * .25
    P = np.stack([Q[:, 0], SY(Q[:, 1]), Q[:, 1]], 1); tg = unit(np.gradient(P, axis=0)); up = unit(A(0, 1, -.44)); N = unit(np.cross(up, tg)); N *= np.sign((N * (P - (c + Y3 * .8)) * [1, 0, 1]).sum(1))[:, None]; P = P + N * .0016; wd = np.cross(N, tg); L = []
    pr = [(-1, -.004), (-.94, .0030), (-.40, .0040), (-.34, .0034), (.34, .0034), (.40, .0040), (.94, .0030), (1, -.004), (-1, -.004)]; m = ribbon(P, N, wd, .0180, pr, 'gstrap'); k = 2 * (n - 1); m.p = np.array(['gband' if 3 * k <= i < 4 * k else 'gstrap' for i in range(len(m.t))]); L.append(m)
    for i in (5, n - 6): c_ = P[i] + N[i] * .0036; t_ = unit(P[i + 1] - P[i - 1]); u_ = np.cross(N[i], t_); L.append(frame(c_, (t_, u_, N[i]), .0125, .0222, .0040, .0026, 'goggle', n=1, back=True)); L.append(box(c_ + N[i] * .0006, (t_, u_, N[i]), (.0022, .0200, .0020), .0010, 'goggle'))
    for s, i, j in ((1, 0, 1), (-1, n - 1, n - 2)):                                            # the arm between frame and strap
        a_ = gplace(s * .1190, 0., -.0120); b = P[i] * .4 + P[j] * .6 + N[i] * .001; t_ = unit(b - a_); u_ = unit(up - t_ * (up @ t_)); L.append(box((a_ + b) / 2, (t_, u_, np.cross(t_, u_)), (np.linalg.norm(b - a_) / 2 + .004, .0212, .0054), .0024, 'goggle'))
    return L
