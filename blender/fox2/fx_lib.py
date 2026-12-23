"""Subdivision modelling in numpy: cages of quads -> smooth surfaces (Catmull-Clark).
A Cage holds points, faces (3 or 4 corners), a part name per face corner region and one row of bone weights per point.
smooth(cage, level, shape) -> Mesh: the points of subdivision level `level`, moved to where a much finer surface has them, with that surface's normals:
few triangles, but the light sees the fine surface (folds too)."""
import numpy as np
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
A = lambda *a: np.array(a, float)


class Cage:
    def __init__(s): s.v, s.f, s.p, s.w = [], [], [], []
    def pts(s, P, w=None):
        n = len(s.v); s.v += [np.asarray(p, float) for p in P]; s.w += list(w if isinstance(w, list) else [w] * len(P)); return list(range(n, n + len(P)))
    def face(s, *i, part): s.f.append(tuple(i)); s.p.append(part)
    def strip(s, a, b, part, closed=True):
        """quads between two rows of points (outside: a below b, counter-clockwise seen from outside)"""
        n = len(a)
        for i in range(n if closed else n - 1): j = (i + 1) % n; s.face(a[i], a[j], b[j], b[i], part=part[i] if isinstance(part, list) else part)
    def flip(s): s.f = [f[::-1] for f in s.f]; return s
    def join(s, o):
        n = len(s.v); s.v += o.v; s.w += o.w; s.f += [tuple(i + n for i in f) for f in o.f]; s.p += o.p; return s


def cc(V, F, part, sharp=()):
    """one Catmull-Clark step. V may carry extra columns. Children of face k: one per corner (order kept); part follows the face. sharp: set of (a, b) edges that stay hard"""
    m = len(F); nf = np.array([len(f) for f in F]); fi = np.repeat(np.arange(m), nf); a = np.concatenate([np.array(f) for f in F]); b = np.concatenate([np.roll(np.array(f), -1) for f in F]); n = len(V)
    FP = np.zeros((m, V.shape[1])); np.add.at(FP, fi, V[a]); FP /= nf[:, None]
    lo, hi = np.minimum(a, b), np.maximum(a, b); key = lo.astype(np.int64) * n + hi; uk, inv = np.unique(key, return_inverse=True); inv = inv.ravel(); ne = len(uk); e0, e1 = uk // n, uk % n
    cnt = np.bincount(inv, minlength=ne); hard = cnt != 2
    if len(sharp): hard |= np.isin(uk, [min(x, y) * n + max(x, y) for x, y in sharp])
    EF = np.zeros((ne, V.shape[1])); np.add.at(EF, inv, FP[fi]); mid = (V[e0] + V[e1]) / 2; EP = np.where(hard[:, None], mid, (V[e0] + V[e1] + EF) / 4)
    val = np.bincount(np.concatenate([e0, e1]), minlength=n).astype(float); Fv = np.zeros_like(V); np.add.at(Fv, a, FP[fi]); fv = np.bincount(a, minlength=n).astype(float); Em = np.zeros_like(V); np.add.at(Em, e0, mid); np.add.at(Em, e1, mid)
    v1 = np.maximum(val, 1)[:, None]; NV = (Fv / np.maximum(fv, 1)[:, None] + 2 * Em / v1 + (v1 - 3) * V) / v1
    he = np.nonzero(hard)[0]; hc = np.bincount(np.concatenate([e0[he], e1[he]]), minlength=n); hs = np.zeros_like(V); np.add.at(hs, e0[he], V[e1[he]]); np.add.at(hs, e1[he], V[e0[he]])
    NV = np.where((hc == 2)[:, None], (6 * V + hs) / 8, NV); NV = np.where((hc > 2)[:, None], V, NV)
    st = np.concatenate([[0], np.cumsum(nf)[:-1]]); prev = np.arange(len(a)) - 1; prev[st] = st + nf - 1
    Q = np.stack([a, n + inv, n + ne + fi, n + inv[prev]], 1); sh = [(x, n + k) for k in he if cnt[k] == 2 for x in (e0[k], e1[k])] if len(sharp) else []
    return np.concatenate([NV, EP, FP]), [tuple(q) for q in Q], [part[k] for k in fi], sh, fi, a


def tris(F): return np.array([t for f in F for t in ([(f[0], f[1], f[2]), (f[0], f[2], f[3])] if len(f) == 4 else [tuple(f)] if len(f) == 3 else [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])], int)
def normals(P, T):
    e = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, T[:, k], e)
    return unit(N)


class Mesh:
    """points, normals, triangles, part per triangle, weights (n, bones)"""
    def __init__(s, v, n, t, p, w=None): s.v, s.n, s.t, s.p, s.w = v, n, np.asarray(t, int).reshape(-1, 3), np.asarray(p), w
    def __add__(s, o):
        if s.w is None: w = o.w if len(s.v) == 0 else None
        else: w = np.concatenate([s.w, o.w]) if o.w is not None else None
        return Mesh(np.concatenate([s.v, o.v]), np.concatenate([s.n, o.n]), np.concatenate([s.t, o.t + len(s.v)]), np.concatenate([s.p, o.p]), w)
    def mirror(s, sw=None): m = lambda q: q * [-1, 1, 1]; return Mesh(m(s.v), m(s.n), s.t[:, ::-1], s.p, None if s.w is None else sw(s.w))
    def pick(s, f):
        t = s.t[f]; q, i = np.unique(t, return_inverse=True); return Mesh(s.v[q], s.n[q], i.reshape(-1, 3), s.p[f], None if s.w is None else s.w[q])


LOW = [False]          # the light version: smooth() keeps the cage's own faces (their points on the fine surface); only faces with two colours are split
def smooth(c, level=1, shape=None, paint=None, sharp=(), fine=2, W=None):
    """shape(P, N) -> moved points, on the fine surface. paint(face, corner point) -> part of the first step's child (for stripes half a column wide)."""
    V = np.array(c.v, float); k = V.shape[1]
    if W is not None: V = np.concatenate([V, W(c)], 1)
    F, p, sh = [tuple(f) for f in c.f], list(c.p), list(sharp); nv = len(V); FL, pl, src = F, p, None
    for L in range(level + fine):
        V, F2, p2, sh, fi, a = cc(V, F, p, sh)
        if L == 0 and paint: p2 = [paint(int(f), int(v)) or q for f, v, q in zip(fi, a, p2)]
        if L == 0 and LOW[0]:
            kids = {}; [kids.setdefault(int(f), []).append(k) for k, f in enumerate(fi)]; two = {f for f, K in kids.items() if len({p2[k] for k in K}) > 1}; mids = {x for f in two for k in kids[f] for x in (F2[k][1], F2[k][3])}; lowF, lowp, n1 = [], [], len(V)
            for f, K in kids.items():
                if f in two: lowF += [F2[k] for k in K]; lowp += [p2[k] for k in K]; continue
                q = [x for k in K for x in ([F2[k][0]] + ([F2[k][1]] if F2[k][1] in mids else []))]; s = next((i for i, x in enumerate(q) if x in mids), 0); lowF.append(tuple(q[s:] + q[:s])); lowp.append(p2[K[0]])
        F, p = F2, p2
        if L == level - 1: nv, FL, pl = len(V), F, p
    P = V[:, :3]; T = tris(F); N = normals(P, T)
    if shape is not None: P = shape(P, N); N = normals(P, T)
    if LOW[0] and level >= 1: nv, FL, pl = n1, lowF, lowp
    TL = tris(FL); pp = [q for f, q in zip(FL, pl) for _ in range(len(f) - 2)]; m = Mesh(P[:nv], N[:nv], TL, pp, V[:nv, 3:] if W is not None else None).pick(slice(None)); m.fine = (P, T); return m


def ringpts(c, u, v, ru, rv, n, start=0., p=2.):
    """n points round c in the plane of u and v (radii ru, rv; each may be a pair (plus side, minus side)); p: 2 = ellipse, more = boxier"""
    out = []
    for i in range(n):
        t = np.radians(start) + 2 * np.pi * i / n; a, b = np.cos(t), np.sin(t); ra = ru if np.isscalar(ru) else ru[0 if a >= 0 else 1]; rb = rv if np.isscalar(rv) else rv[0 if b >= 0 else 1]
        out.append(c + u * ra * np.sign(a) * abs(a) ** (2 / p) + v * rb * np.sign(b) * abs(b) ** (2 / p))
    return out


def hitz(fine, x, y, back=False):
    """z of a surface seen from the front (or the back) at x, y"""
    P, T = fine; a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(abs(d) < 1e-14, 1e-14, d)
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; w = 1 - u - v; m = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6); z = (u * a[:, 2] + v * b[:, 2] + w * c[:, 2])[m]; return (z.min() if back else z.max()) if len(z) else np.nan


def ridge(P, line, amp, wid):
    """a soft fold along a polyline: a ridge with a shallow valley on both sides; fades at its ends"""
    L = np.asarray(line, float); best = np.full(len(P), 1e9); tt = np.zeros(len(P)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    for i in range(len(L) - 1):
        d = L[i + 1] - L[i]; t = np.clip((P - L[i]) @ d / (d @ d), 0, 1); q = np.linalg.norm(P - L[i] - t[:, None] * d, axis=1); m = q < best; best[m] = q[m]; tt[m] = (s[i] + t[m] * np.linalg.norm(d)) / s[-1]
    x = best / wid; return amp * (np.exp(-x ** 2) - .45 * np.exp(-((x - 1.9) / .8) ** 2)) * np.sin(np.pi * np.clip(tt * .92 + .04, 0, 1)) ** .7


def tubemesh(L, r, n=6, part='lace', w=None, up=(0, 1, 0), caps=True):
    """a round cord along points L"""
    L = np.asarray(L, float); r = np.broadcast_to(r, len(L)); d = unit(np.gradient(L, axis=0)); V, N, T = [], [], []; u = unit(np.cross(np.cross(d[0], up), d[0])[None])[0]
    for i in range(len(L)):
        u = unit((u - d[i] * (u @ d[i]))[None])[0]; v = np.cross(d[i], u)
        for k in range(n): t = 2 * np.pi * k / n; q = u * np.cos(t) + v * np.sin(t); V.append(L[i] + q * r[i]); N.append(q)
    for i in range(len(L) - 1):
        for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    if caps:
        for i, s in ((0, -1), (len(L) - 1, 1)):
            c = len(V); V.append(L[i] + d[i] * s * r[i] * .8); N.append(d[i] * s)
            for k in range(n): a, b = i * n + k, i * n + (k + 1) % n; T.append((c, b, a) if s < 0 else (c, a, b))
    return Mesh(np.array(V), np.array(N), T, [part] * len(T), None if w is None else np.repeat([w], len(V), 0))
