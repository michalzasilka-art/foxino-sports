# Tools of Blender D for the round, shiny things of TINY TEAM 2 (numpy only: Blender's own python runs it, no Blender needed).
# A piece is an M: triangles with their own corner normals (P, N, C: n x 3 x 3) and one material per triangle.
# Round bodies get their normals from the exact shape, everything else from smooth(): flat faces stay flat, bevels shine.
import json, struct
import numpy as np

MATS = ['shell', 'colour', 'dark', 'metal', 'glow', 'glass', 'matt', 'tint', 'tint1', 'use', 'way']
WHITE = (1.0, 1.0, 1.0)


def s2l(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def hexc(h):
    return s2l([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])


TINT = {'tint': ('F_Colour', hexc(0x4FB53A)), 'tint1': ('F_Colour-1', hexc(0xBDEB62)), 'use': ('F_Use', hexc(0x19F0DC)), 'way': ('F_Way', hexc(0xFFC21F))}      # a coloured material x what is painted (1 = as it is): another game gives other colours (fit(.., { colour, colours }))


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def sst(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class M:
    def __init__(s, P=None, N=None, C=None, m=None):
        s.P = np.zeros((0, 3, 3)) if P is None else P
        s.N = np.zeros((0, 3, 3)) if N is None else N
        s.C = np.zeros((0, 3, 3)) if C is None else C
        s.m = np.zeros(0, int) if m is None else m

    def __len__(s): return len(s.P)

    def __add__(s, o): return join([s, o])

    def copy(s): return M(s.P.copy(), s.N.copy(), s.C.copy(), s.m.copy())

    def move(s, x=0, y=0, z=0): return M(s.P + np.array([x, y, z], float), s.N, s.C, s.m)

    def scale(s, k):
        k = np.broadcast_to(np.asarray(k, float), 3); P, N = s.P * k, unit(s.N / k)
        if np.prod(k) < 0: return M(P[:, ::-1], N[:, ::-1], s.C[:, ::-1], s.m)
        return M(P, N, s.C, s.m)

    def turn(s, R): return M(s.P @ R.T, s.N @ R.T, s.C, s.m)

    def paint(s, col=None, mat=None):
        C = s.C if col is None else np.broadcast_to(np.asarray(col, float), s.P.shape).copy()
        return M(s.P, s.N, C, s.m if mat is None else np.full(len(s.P), MATS.index(mat)))

    def keep(s, mask): return M(s.P[mask], s.N[mask], s.C[mask], s.m[mask])

    def flip(s): return M(s.P[:, ::-1], -s.N[:, ::-1], s.C[:, ::-1], s.m)


def join(L):
    L = [x for x in L if x is not None and len(x)]
    if not L: return M()
    return M(np.concatenate([x.P for x in L]), np.concatenate([x.N for x in L]), np.concatenate([x.C for x in L]), np.concatenate([x.m for x in L]))


def mirror(m): return m.scale((-1, 1, 1))


def both(m): return join([m, mirror(m)])


def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], float)


def to(d, up=(0, 0, 1)):
    """turns +y to the direction d (what was +z goes as near to `up` as it can)"""
    y = unit(np.asarray(d, float)); z = np.asarray(up, float); z = z - y * (z @ y)
    if np.linalg.norm(z) < 1e-6: z = np.array([1.0, 0, 0]) - y * y[0]
    z = unit(z); return np.stack([np.cross(y, z), y, z], 1)


# ---------- from points to triangles
def tris(P, N=None, col=WHITE, mat='shell'):
    P = np.asarray(P, float); a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); ok = a > 1e-9
    P = P[ok]; N = None if N is None else np.asarray(N, float)[ok]
    if N is None: f = unit(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); N = np.repeat(f[:, None], 3, 1)
    return M(P, N, np.broadcast_to(np.asarray(col, float), P.shape).copy(), np.full(len(P), MATS.index(mat)))


def grid(P, N=None, col=WHITE, mat='shell', closed=False, out=None, sign=0):
    """rows of points (i, j): quads between them; out = a function that gives for points the direction that is outside (turns the whole grid)"""
    P = np.asarray(P, float)
    if closed: P = np.concatenate([P, P[:, :1]], 1); N = None if N is None else np.concatenate([N, N[:, :1]], 1)
    a, b, c, d = P[:-1, :-1], P[:-1, 1:], P[1:, 1:], P[1:, :-1]
    d1 = np.linalg.norm(a - c, axis=-1) <= np.linalg.norm(b - d, axis=-1) + 1e-9
    ix = np.where(d1[..., None], [0, 1, 2, 0, 2, 3], [0, 1, 3, 1, 2, 3]); Q = np.stack([a, b, c, d], 2); T = np.take_along_axis(Q, ix[..., None], 2).reshape(-1, 3, 3)
    n = None
    if N is not None: q = np.stack([N[:-1, :-1], N[:-1, 1:], N[1:, 1:], N[1:, :-1]], 2); n = np.take_along_axis(q, ix[..., None], 2).reshape(-1, 3, 3)
    m = tris(T, n, col, mat)
    f = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0])
    if sign: s = sign
    elif n is not None: s = np.sum(f * m.N.mean(1), 1).sum()
    elif out is not None: s = np.sum(f * out(m.P.mean(1)), 1).sum()
    else: s = 1
    if s < 0: m.P, m.C = m.P[:, ::-1], m.C[:, ::-1]; m.N = m.N[:, ::-1] if n is not None else -m.N
    return m


def smooth(m, deg=42, power=1.0):
    """corner normals: the faces round a point, weighted by their size, as long as they do not turn by more than deg"""
    if not len(m): return m
    f = np.cross(m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 0]); ar = np.linalg.norm(f, axis=1); u = f / np.maximum(ar, 1e-12)[:, None]; cs = np.cos(np.radians(deg))
    key = np.round(m.P.reshape(-1, 3) * 20000).astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); order = np.argsort(inv, kind='stable'); cut = np.flatnonzero(np.diff(inv[order])) + 1
    N = np.zeros((len(m.P) * 3, 3)); e = np.stack([m.P[:, 1] - m.P[:, 0], m.P[:, 2] - m.P[:, 1], m.P[:, 0] - m.P[:, 2]], 1); e = unit(e); ang = np.arccos(np.clip(-np.sum(e * np.roll(e, 1, 1), -1), -1, 1)).ravel()
    for g in np.split(order, cut):
        t = g // 3; U = u[t]; w = (ar[t] ** power * ang[g])[:, None]; N[g] = ((U @ U.T >= cs) @ (U * w))
    return M(m.P, unit(N.reshape(-1, 3, 3)), m.C, m.m)


# ---------- shapes
def rbox(w, h, d, r, seg=1, col=WHITE, mat='shell', drop=''):
    """a box with round edges, its middle at the origin (seg 1 = 44 triangles, 2 = 108, 3 = 204); drop: sides to leave out, e.g. '-y'"""
    H = np.array([w, h, d], float) / 2; r = min(r, *(H * 0.999)); out = []
    if seg == 1:
        k = r * 0.62
        def pt(s, ax): p = s * H; q = p.copy(); [q.__setitem__(i, p[i] - s[i] * k) for i in range(3) if i != ax]; return q
        S = lambda *a: np.array(a, float)
        for ax in range(3):
            i, j = [x for x in range(3) if x != ax]
            for sg in (-1, 1):
                def c(a, b): s = np.zeros(3); s[ax], s[i], s[j] = sg, a, b; return pt(s, ax)
                q = [c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)]; out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            for a in (-1, 1):                                     # the four edges along ax
                for b in (-1, 1):
                    def e(t, which): s = np.zeros(3); s[ax], s[i], s[j] = t, a, b; return pt(s, which)
                    q = [e(-1, i), e(1, i), e(1, j), e(-1, j)]; out += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
        for a in (-1, 1):
            for b in (-1, 1):
                for c3 in (-1, 1): s = S(a, b, c3); out.append([pt(s, 0), pt(s, 1), pt(s, 2)])
        T = np.array(out); f = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); bad = np.sum(f * T.mean(1), 1) < 0; T[bad] = T[bad][:, ::-1]
    else:
        o = np.tan(np.linspace(0, np.pi / 4, seg + 1)) if seg > 1 else np.array([0, 1.0]); L = [np.concatenate([-(h_ - r) - r * o[::-1], (h_ - r) + r * o]) for h_ in H]; T = []
        for ax in range(3):
            i, j = [x for x in range(3) if x != ax]
            for sg in (-1, 1):
                A, B = np.meshgrid(L[i], L[j], indexing='ij'); P = np.zeros(A.shape + (3,)); P[..., ax] = sg * H[ax]; P[..., i] = A; P[..., j] = B
                inner = np.clip(P, -(H - r), H - r); v = P - inner; P = inner + unit(v) * r; g = grid(P, out=lambda c: c); T.append(g.P)
        T = np.concatenate(T)
    m = smooth(tris(T, None, col, mat), 50)
    if drop:
        ax = 'xyz'.index(drop[1]); sg = -1 if drop[0] == '-' else 1; m = m.keep(~(np.abs(m.P[:, :, ax] - sg * H[ax]) < 1e-6).all(1))
    return m


def lathe(pts, n=16, col=WHITE, mat='shell', deg=38, a0=0.0, a1=360.0):
    """turned round the y axis: pts = (radius, height) from below to above along the outside"""
    A = np.radians(a0 + (a1 - a0) * np.arange(n + (0 if a1 - a0 >= 360 else 1)) / n); pts = np.asarray(pts, float)
    P = np.stack([np.outer(pts[:, 0], np.sin(A)), np.outer(pts[:, 1], np.ones(len(A))), np.outer(pts[:, 0], np.cos(A))], -1)
    return smooth(grid(P, closed=a1 - a0 >= 360, col=col, mat=mat), deg)      # outside = to the right of the way through pts


def ball(r=1.0, n=12, k=8, sx=1.0, sy=1.0, sz=1.0, lo=-90, hi=90, col=WHITE, mat='shell'):
    a = np.radians(np.linspace(lo, hi, k + 1)); A = 2 * np.pi * np.arange(n) / n
    U = np.stack([np.outer(np.cos(a), np.sin(A)), np.outer(np.sin(a), np.ones(n)), np.outer(np.cos(a), np.cos(A))], -1); S = np.array([sx, sy, sz]) * r
    return grid(U * S, unit(U / S), col, mat, True)


def smoothpath(Q, n, closed=False):
    """a soft line through the points Q (Catmull-Rom), n even steps"""
    Q = np.asarray(Q, float); K = len(Q); E = np.concatenate([Q[-1:], Q, Q[:2]]) if closed else np.concatenate([2 * Q[:1] - Q[1:2], Q, 2 * Q[-1:] - Q[-2:-1]]); out = []
    for i in range(K if closed else K - 1):
        a, b, c, d = E[i:i + 4]
        for t in np.linspace(0, 1, 24, endpoint=False): out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(Q[0] if closed else Q[-1]); return even(np.array(out), n, closed)


def even(X, n, closed=False):
    X = np.asarray(X, float)
    if closed and np.linalg.norm(X[0] - X[-1]) > 1e-9: X = np.concatenate([X, X[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]); t = np.linspace(0, s[-1], n + 1)[:-1] if closed else np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, X[:, i]) for i in range(X.shape[1])], 1)


def tube(Q, r, sides=6, closed=False, col=WHITE, mat='metal', up=None, flat=1.0, caps=True, phase=0.5):
    """a round bar along Q; r = one number or one per point; flat = how high it is along `up` (up = one direction or one per point: the outside of a shell)"""
    Q = np.asarray(Q, float); n = len(Q); r = np.broadcast_to(np.asarray(r, float), n)
    T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0)) if closed else unit(np.gradient(Q, axis=0))
    if up is None:
        u = np.array([0, 1.0, 0]) if abs(T[0, 1]) < 0.9 else np.array([1.0, 0, 0]); U = np.zeros((n, 3)); u = unit(u - T[0] * (u @ T[0])); U[0] = u
        for i in range(1, n): u = unit(u - T[i] * (u @ T[i])); U[i] = u
    else: U = np.broadcast_to(np.asarray(up, float), (n, 3)); U = unit(U - T * np.sum(U * T, 1, keepdims=True))
    S = np.cross(T, U); a = 2 * np.pi * (np.arange(sides) + phase) / sides
    D = np.cos(a)[None, :, None] * U[:, None] * flat + np.sin(a)[None, :, None] * S[:, None]; Nn = unit(np.cos(a)[None, :, None] * U[:, None] / flat + np.sin(a)[None, :, None] * S[:, None])
    P = Q[:, None] + D * r[:, None, None]
    if closed: P = np.concatenate([P, P[:1]]); Nn = np.concatenate([Nn, Nn[:1]])
    m = grid(P, Nn, col, mat, True)
    if not closed and caps:
        for i, sg in ((0, -1), (n - 1, 1)):
            if r[i] < 1e-6: continue
            c = Q[i] + T[i] * sg * r[i] * 0.45; R = P[i]; t = np.stack([np.broadcast_to(c, R.shape), R, np.roll(R, -1, 0)], 1); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ (T[i] * sg)
            if f.sum() < 0: t = t[:, ::-1]
            m = join([m, smooth(tris(t, None, col, mat), 80)])
    return m


def ringof(R, r, n=20, sides=6, col=WHITE, mat='metal', flat=1.0):
    """a ring round the y axis"""
    a = 2 * np.pi * np.arange(n) / n; Q = np.stack([R * np.sin(a), np.zeros(n), R * np.cos(a)], 1)
    return tube(Q, r, sides, True, col, mat, up=(0, 1, 0), flat=flat)


def rounded(w, h, r, k=3):
    """a rectangle with round corners as points (s, t), anticlockwise"""
    r = min(r, w / 2, h / 2); out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for a in np.radians(a0 + np.linspace(0, 90, k + 1)): out.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    X = np.array(out); keep = np.linalg.norm(X - np.roll(X, 1, 0), axis=1) > 1e-6; return X[keep]


# ---------- a round body: at every height an oval (more or less square) round the y axis, half width a(y), front bf(y), back bb(y)
class Body:
    def __init__(s, y0, y1, ym, w, front, back, n=3.0, lo=2.4, hi=2.4, z0=0.0, lean=None):
        """y0, y1 = foot and top, ym = the widest height; w, front, back = numbers or functions of the height; n = how square it is seen from above; lo, hi = how square the profile is below and above; lean(y) = how far the middle goes ahead"""
        s.y0, s.y1, s.ym, s.n, s.lo, s.hi, s.z0 = y0, y1, ym, n, lo, hi, z0; f = lambda v: v if callable(v) else (lambda y, v=v: np.full(np.shape(y), float(v)))
        s.w, s.fr, s.bk = f(w), f(front), f(back); s.lean = lean or (lambda y: np.zeros(np.shape(y)))

    def prof(s, y):
        y = np.asarray(y, float); up = y >= s.ym; t = np.where(up, (y - s.ym) / (s.y1 - s.ym), (s.ym - y) / (s.ym - s.y0)); m = np.where(up, s.hi, s.lo)
        return np.maximum(1 - np.clip(t, 0, 1) ** m, 0) ** (1 / m)

    def f(s, p):
        """below 0 inside, above 0 outside"""
        p = np.asarray(p, float); y = p[..., 1]; k = np.maximum(s.prof(y), 1e-4); z = p[..., 2] - s.z0 - s.lean(y); b = np.where(z >= 0, s.fr(y), s.bk(y)) * k; a = s.w(y) * k
        q = (np.abs(p[..., 0] / a) ** s.n + np.abs(z / b) ** s.n) ** (1 / s.n); return (q - 1) * k

    def normal(s, p, e=2e-3):
        p = np.asarray(p, float); y = np.clip(p[..., 1], s.y0 + 4 * e, s.y1 - 4 * e); p = p.copy(); far = np.abs(p[..., 1] - y) > 0; top = p[..., 1] > s.ym; p[..., 1] = y
        g = np.stack([s.f(p + d) - s.f(p - d) for d in np.eye(3) * e], -1); g = unit(g); pole = np.hypot(p[..., 0], p[..., 2] - s.z0 - s.lean(y)) < 0.02
        g[pole & far] = np.where(top[pole & far][:, None], [0, 1.0, 0], [0, -1.0, 0]); return g

    def at(s, th, y):
        """the point at the angle th (0 = ahead, 90 = his left, +x) and the height y"""
        th, y = np.broadcast_arrays(np.radians(np.asarray(th, float)), np.asarray(y, float)); c, d = np.sin(th), np.cos(th); k = (np.abs(c) ** s.n + np.abs(d) ** s.n) ** (-1 / s.n); pr = s.prof(y)
        return np.stack([c * k * s.w(y) * pr, y, s.z0 + s.lean(y) + d * k * np.where(d >= 0, s.fr(y), s.bk(y)) * pr], -1)

    def heights(s, n, lo=-90, hi=90):
        """n heights, close together where the body bends"""
        a = np.radians(np.linspace(lo, hi, n)); c, d = np.cos(a), np.sin(a); m = np.where(d >= 0, s.hi, s.lo); k = (np.abs(c) ** m + np.abs(d) ** m) ** (-1 / m); t = d * k; t = np.clip(t, -1, 1)
        return np.where(t >= 0, s.ym + t * (s.y1 - s.ym), s.ym + t * (s.ym - s.y0))

    def skin(s, Y, TH, col=WHITE, mat='shell'):
        """Y = heights (rows; or a table rows x columns), TH = angles; both run from below to above and all the way round"""
        TH = np.asarray(TH, float); Y = np.asarray(Y, float); Y = np.repeat(Y[:, None], len(TH), 1) if Y.ndim == 1 else Y; P = s.at(np.broadcast_to(TH, Y.shape), Y); closed = abs(TH[-1] - TH[0]) < 359.9 and abs(TH[-1] - TH[0]) + (TH[1] - TH[0]) > 359.9
        return grid(P, s.normal(P), col, mat, closed)

    # where a straight line along an axis meets the body (numbers may be lists)
    def hit(s, p, d, far=6.0):
        p = np.asarray(p, float); d = np.broadcast_to(np.asarray(d, float), p.shape); a = np.zeros(p.shape[:-1]); b = np.full(p.shape[:-1], far); T = np.linspace(0, far, 160); F = np.stack([s.f(p + d * t) for t in T], -1) < 0; k = np.argmax(F, -1)
        a = T[np.maximum(k - 1, 0)]; b = T[k]
        for _ in range(26): m = (a + b) / 2; i = s.f(p + d * m[..., None]) < 0; b = np.where(i, m, b); a = np.where(i, a, m)
        return p + d * b[..., None]

    def onto(s, ST, c, side='front', lift=0.0):
        """points (s, t) of a flat drawing at c, thrown onto the body: side 'front' (s = x, t = y), 'back', 'left' (+x; s = z, t = y), 'right', 'top' (s = x, t = z)"""
        ST = np.asarray(ST, float); S, T = ST[..., 0], ST[..., 1]; o = np.zeros(S.shape + (3,))
        if side in ('front', 'back'): o[..., 0] = c[0] + S; o[..., 1] = c[1] + T; o[..., 2] = 5 if side == 'front' else -5; d = (0, 0, -1 if side == 'front' else 1)
        elif side in ('left', 'right'): o[..., 2] = c[0] + S; o[..., 1] = c[1] + T; o[..., 0] = 5 if side == 'left' else -5; d = (-1 if side == 'left' else 1, 0, 0)
        else: o[..., 0] = c[0] + S; o[..., 2] = c[1] + T; o[..., 1] = 7; d = (0, -1, 0)
        P = s.hit(o, d, 9.0); return P + s.normal(P) * lift

    def panel(s, out, c, side='front', lift=0.02, sink=0.02, bev=0.03, rings=2, col=WHITE, mat='dark', rim=None):
        """a plate that lies on the body: out = its outline (s, t); stands `lift` over it with a soft edge"""
        X = np.asarray(out, float); mid = X.mean(0); size = np.linalg.norm(X - mid, axis=1).min(); L = [s.onto(X, c, side, -sink), s.onto(X, c, side, lift * 0.45)]; ks = [1 - bev / size] + [(1 - bev / size) * (1 - i / rings) for i in range(1, rings)]
        for k in ks: L.append(s.onto(mid + (X - mid) * k, c, side, lift))
        m0 = s.onto(mid[None], c, side, lift); L.append(np.repeat(m0, len(X), 0)); P = np.stack(L); return smooth(grid(P, closed=True, col=col, mat=mat, out=lambda q: s.normal(q)), 40)

    def line(s, out, c, side='front', r=0.03, n=None, sides=5, closed=True, col=WHITE, mat='metal', flat=0.7, lift=0.0):
        """a bar that lies on the body along a drawing"""
        X = np.asarray(out, float); X = even(X, n, closed) if n else X; P = s.onto(X, c, side, lift); return tube(P, r, sides, closed, col, mat, up=s.normal(P), flat=flat)


def cut(m, f, snap=0.02, nf=None):
    """keeps what lies where f < 0; new corners sit exactly on f = 0 (corners nearer than snap are pulled onto it). nf(points) = normals of new points"""
    P = m.P.copy(); V = P.reshape(-1, 3); d = f(V); near = np.abs(d) < snap
    if near.any():
        e = 1e-3; g = np.stack([(f(V[near] + x) - f(V[near] - x)) / (2 * e) for x in np.eye(3) * e], -1); V[near] -= g * (d[near] / np.maximum(np.sum(g * g, -1), 1e-9))[:, None]; d = d.copy(); d[near] = 0
    d = d.reshape(-1, 3); out = []; ins = (d <= 0).all(1) & (d < 0).any(1); full = m.keep(ins); full.P = P[ins]; mix = np.flatnonzero((d > 0).any(1) & (d < 0).any(1)); T, Nn, C, mm = [], [], [], []
    for i in mix:
        q, n, c, dd = P[i], m.N[i], m.C[i], d[i]; pol = []
        for a in range(3):
            b = (a + 1) % 3
            if dd[a] <= 0: pol.append((q[a], n[a], c[a]))
            if dd[a] * dd[b] < 0:
                t0, t1 = 0.0, 1.0
                for _ in range(24):
                    t = (t0 + t1) / 2; v = f((q[a] + (q[b] - q[a]) * t)[None])[0]
                    if (v <= 0) == (dd[a] <= 0): t0 = t
                    else: t1 = t
                pol.append((q[a] + (q[b] - q[a]) * t, unit(n[a] + (n[b] - n[a]) * t), c[a] + (c[b] - c[a]) * t))
        for k in range(1, len(pol) - 1): t = (pol[0], pol[k], pol[k + 1]); T.append([x[0] for x in t]); Nn.append([x[1] for x in t]); C.append([x[2] for x in t]); mm.append(m.m[i])
    r = full if not T else join([full, M(np.array(T), np.array(Nn), np.array(C), np.array(mm))])
    a = np.linalg.norm(np.cross(r.P[:, 1] - r.P[:, 0], r.P[:, 2] - r.P[:, 0]), axis=1); r = r.keep(a > 1e-7)
    if nf is not None: r.N = nf(r.P)
    return r


def inside_out(m, by=0.04):
    """the inner side of a shell: the same skin, pushed inwards and turned round"""
    return M((m.P - m.N * by)[:, ::-1], -m.N[:, ::-1], m.C[:, ::-1], m.m)


def shade(m, fn):
    """colour times fn(points, normals)"""
    k = np.asarray(fn(m.P, m.N), float); k = k[..., None] if k.ndim == 2 else k; return M(m.P, m.N, np.clip(m.C * k, 0, 1), m.m)


# ---------- the file
def write_glb(path, nodes):
    """nodes = [{name, parent (name or None), at (x, y, z), rot (quaternion), mesh: M or None, extras}]; one mesh per node, one part per material; names of materials as in MATS"""
    bufs, views, acc, meshes, NN, used = [], [], [], [], [], []; size = 0

    def add(a, target, kind, mm=False):
        nonlocal size; raw = a.tobytes(); raw += b'\0' * (-len(raw) % 4); views.append(dict(buffer=0, byteOffset=size, byteLength=len(raw), target=target)); size += len(raw); bufs.append(raw)
        d = dict(bufferView=len(views) - 1, componentType={np.dtype('f4'): 5126, np.dtype('u2'): 5123, np.dtype('u4'): 5125}[a.dtype], count=len(a), type=kind)
        if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
        acc.append(d); return len(acc) - 1

    mat = lambda k: used.index(k) if k in used else (used.append(k), len(used) - 1)[1]
    for o in nodes:
        d = dict(name=o['name']); m = o.get('mesh')
        if o.get('at') is not None: d['translation'] = [float(v) for v in o['at']]
        if o.get('rot') is not None: d['rotation'] = [float(v) for v in o['rot']]
        if o.get('extras'): d['extras'] = o['extras']
        if m is not None and len(m):
            prims = []
            for k in range(len(MATS)):
                q = m.keep(m.m == k)
                if not len(q): continue
                A = np.concatenate([q.P, q.N, q.C], -1).reshape(-1, 9); key = np.round(A * [1e5] * 1 if False else A * np.array([1e5] * 3 + [500] * 3 + [500] * 3)).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); V = A[first]
                pr = dict(attributes=dict(POSITION=add(V[:, :3].astype('f4'), 34962, 'VEC3', True), NORMAL=add(unit(V[:, 3:6]).astype('f4'), 34962, 'VEC3'), COLOR_0=add(np.concatenate([V[:, 6:9], np.ones((len(V), 1))], 1).astype('f4'), 34962, 'VEC4')), indices=add(inv.ravel().astype('u2' if len(V) < 65535 else 'u4'), 34963, 'SCALAR'), material=mat(k)); prims.append(pr)
            meshes.append(dict(primitives=prims)); d['mesh'] = len(meshes) - 1
        NN.append(d)
    ix = {o['name']: i for i, o in enumerate(nodes)}; roots = []
    for i, o in enumerate(nodes):
        if o.get('parent'): NN[ix[o['parent']]].setdefault('children', []).append(i)
        else: roots.append(i)
    LOOK = {'matt': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=0.9), 'shell': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=0.3), 'colour': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=0.3), 'dark': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=0.45), 'metal': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0.9, roughnessFactor=0.35), 'glow': dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=0.6), 'glass': dict(baseColorFactor=[1, 1, 1, 0.22], metallicFactor=0, roughnessFactor=0.05)}
    for t, (_n, c) in TINT.items(): LOOK[t] = dict(baseColorFactor=[float(v) for v in c] + [1], metallicFactor=0, roughnessFactor=0.3)
    MM = [dict(name=TINT[MATS[k]][0] if MATS[k] in TINT else 'F_' + MATS[k].capitalize(), pbrMetallicRoughness=LOOK[MATS[k]], **(dict(alphaMode='BLEND') if MATS[k] == 'glass' else {})) for k in used]
    J = dict(asset=dict(version='2.0', generator='tf-d'), scene=0, scenes=[dict(nodes=roots)], nodes=NN, meshes=meshes, materials=MM, accessors=acc, bufferViews=views, buffers=[dict(byteLength=size)])
    if not used: J.pop('materials')
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); body = b''.join(bufs)
    with open(path, 'wb') as h: h.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(body)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(body), 0x004E4942) + body)
    return {o['name']: len(o['mesh']) for o in nodes if o.get('mesh') is not None and len(o['mesh'])}
