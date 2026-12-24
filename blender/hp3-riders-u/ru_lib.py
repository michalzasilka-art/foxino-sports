"""Tools for the ULTRA riders of the Halfpipe (numpy only): straps that lie on a surface, pads (pockets, patches, toe caps) that follow it, buckles, bolts, cords; weights as a table (points x bones).
Frame of the rider files: +X nose of the board (his left), +Y up, +Z where he looks (toe side); y 0 = joint Board, 12 mm over the base."""
from fx_lib import *
from fx_lib import tubemesh as tube_
def shin(y):
    """how much a point at this height goes with the shin (the rest: with the foot); boots, straps and the ends of the trousers use the same, for in his deep crouch the ankle bends by 100 degrees"""
    t = np.clip((np.asarray(y, float) - .080) / .112, 0, 1); return .6 * t + .4 * t * t * (3 - 2 * t)
BONES = 'Board Hips LeftUpLeg LeftLeg LeftFoot LeftToeBase RightUpLeg RightLeg RightFoot RightToeBase Spine Spine1 Spine2 LeftShoulder LeftArm LeftForeArm LeftHand Neck Head RightShoulder RightArm RightForeArm RightHand'.split()
IX = {b: i for i, b in enumerate(BONES)}
SWAP = np.array([IX[b.replace('Left', 'Right') if b.startswith('Left') else b.replace('Right', 'Left')] for b in BONES])
X3, Y3, Z3 = A(1, 0, 0), A(0, 1, 0), A(0, 0, 1)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
def one(n, **k):
    w = np.zeros((n, len(BONES))); s = sum(k.values())
    for b, v in k.items(): w[:, IX[b]] = v / s
    return w
def wrow(d): return one(1, **d)[0]
def W(c): return np.array([wrow(d) for d in c.w])
def swap(w): return w[:, SWAP]
def mir(m): return m.mirror(swap)
def rigid(m, **k): m.w = one(len(m.v), **k); return m
def stick(m, on, k=1):
    """small parts take the weights of the place they sit on (the k nearest points)"""
    out = []
    for p in m.v:
        d = ((on.v - p) ** 2).sum(1)
        if k == 1: out.append(on.w[d.argmin()]); continue
        i = np.argsort(d)[:k]; q = 1 / (d[i] + 1e-7); out.append((on.w[i] * q[:, None]).sum(0) / q.sum())
    m.w = np.array(out); return m
def stick1(m, on, at=None):
    """a stiff part: one weight for all its points, that of the place under its middle"""
    c = m.v.mean(0) if at is None else at; m.w = np.repeat([on.w[((on.v - c) ** 2).sum(1).argmin()]], len(m.v), 0); return m
def join(L):
    M = L[0]
    for m in L[1:]: M = M + m
    return M
def closed(P, T, p): T = np.asarray(T, int); return Mesh(P, normals(P, T), T, [p] * len(T) if isinstance(p, str) else p)


def cast(fine, o, d, far=False):
    """rays against a surface (P, T): distance (nan: nothing hit) and the smooth direction of the surface there; far: the last hit"""
    P, T = fine; N = normals(P, T) if len(fine) == 2 else None; a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; e1, e2 = b - a, c - a; o, d = np.broadcast_arrays(np.atleast_2d(o), np.atleast_2d(d)); D = np.full(len(o), np.nan); M = np.zeros((len(o), 3))
    for i in range(len(o)):
        h = np.cross(d[i], e2); k = (e1 * h).sum(1); ok = abs(k) > 1e-14; k = np.where(ok, k, 1); s = o[i] - a; u = (s * h).sum(1) / k; q = np.cross(s, e1); v = (q @ d[i]) / k; t = (e2 * q).sum(1) / k; m = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
        if m.any(): j = np.nonzero(m)[0]; j = j[t[j].argmax() if far else t[j].argmin()]; D[i] = t[j]; M[i] = unit(N[T[j, 0]] * (1 - u[j] - v[j]) + N[T[j, 1]] * u[j] + N[T[j, 2]] * v[j])
    return D, M


def rrect(w, h, r, n=3):
    """outline of a rectangle with round corners (half sizes w, h), counter-clockwise"""
    out = []
    for cx, cy, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        for k in range(n + 1): a = np.radians(a0 + 90 * k / n); out.append((cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(out)
def pad(fine, c, n, up, outline, prof, part, reach=.12, top=None, drop=None):
    """a soft panel that lies on the surface. outline: (x, y) round the middle, x = right of `up` seen from outside. prof: [(how far the outline shrinks 0..1, height over the surface)], last row closes in the middle.
    top(x, y): extra height. drop: a point with no surface under it takes this distance from the plane instead."""
    c, n = np.asarray(c, float), unit(np.asarray(n, float)); up = unit(np.asarray(up, float) - n * (np.asarray(up, float) @ n)); r = np.cross(up, n); O = np.asarray(outline, float); m0 = O.mean(0); k = len(O); P = []
    for sh, h in prof:
        Q = m0 + (O - m0) * (1 - sh) if sh < 1 else m0[None]; o = c + r * Q[:, :1] + up * Q[:, 1:] + n * reach; t, N = cast(fine, o, -n); bad = np.isnan(t)
        if bad.any(): t[bad] = reach + (drop if drop is not None else (np.nanmean(t - reach) if (~bad).any() else 0)); N[bad] = n
        P.append(o - n * t[:, None] + N * (h + (top(Q[:, 0], Q[:, 1])[:, None] if top else 0)))
    V = np.concatenate(P); T = []; rows = len(prof) - (1 if prof[-1][0] >= 1 else 0)
    for i in range(rows - 1):
        for j in range(k): a, b = i * k + j, i * k + (j + 1) % k; T += [(a, b, b + k), (a, b + k, a + k)]
    a0 = (rows - 1) * k
    if prof[-1][0] >= 1: T += [(a0 + j, a0 + (j + 1) % k, len(V) - 1) for j in range(k)]
    else: T += [(a0, a0 + j, a0 + j + 1) for j in range(1, k - 1)]
    return closed(V, T, part)
SOFT = lambda h, s=.18: [(0, -.0010), (s * .10, h * .62), (s, h), (1, h * 1.04)]


def ribbon(P, N, wd, half, prof, part, loop=False, caps=True):
    """a strap: middle line P with outward directions N; wd: width directions; prof: [(across -1..1, height)] from one edge to the other, over the top"""
    P, N = np.asarray(P, float), unit(np.asarray(N, float)); wd = np.broadcast_to(np.asarray(wd, float), P.shape); wd = unit(wd - N * (wd * N).sum(1)[:, None]); half = np.broadcast_to(half, len(P)); n, k = len(P), len(prof)
    V = np.concatenate([P + wd * (half * a)[:, None] + N * h for a, h in prof]); T = []
    for i in range(k - 1):
        for j in range(n if loop else n - 1): a, b = i * n + j, i * n + (j + 1) % n; T += [(a, b, b + n), (a, b + n, a + n)]
    if not loop and caps:
        for j, s in ((0, 1), (n - 1, -1)):
            q = [i * n + j for i in range(k)]; T += [(q[0], q[i], q[i + 1])[::s] for i in range(1, k - 1)]
    T = np.array(T); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); mid = V[T].mean(1); ref = np.array([P[((P - q) ** 2).sum(1).argmin()] for q in mid]); s = (g * (mid - ref)).sum(1)
    if s.sum() < 0: T = T[:, ::-1]
    return closed(V, T, part)
STRAP = lambda h, sink=.002: [(-1, -sink), (-1, h * .55), (-.84, h), (.84, h), (1, h * .55), (1, -sink)]
def around(fine, c, ax, x0, ang, R=.3, smoothn=2, hull=.0):
    """points on a surface where the plane through c (across ax) meets it, seen from outside at the angles `ang` (degrees from x0, turning about ax); hull > 0: the strap bridges hollows"""
    ax = unit(np.asarray(ax, float)); x0 = unit(np.asarray(x0, float) - ax * (np.asarray(x0, float) @ ax)); y0 = np.cross(ax, x0); a = np.radians(np.asarray(ang, float)); d = np.cos(a)[:, None] * x0 + np.sin(a)[:, None] * y0; t, N = cast(fine, c + d * R, -d); r = R - t
    bad = np.isnan(r)
    if bad.any(): r[bad] = np.interp(np.nonzero(bad)[0], np.nonzero(~bad)[0], r[~bad])
    if hull:
        q = r.copy()
        for _ in range(12): m = q.copy(); m[1:-1] = np.maximum(m[1:-1], (q[:-2] + q[2:]) / 2 * .999); q = m
        r = r * (1 - hull) + q * hull
    s = r
    per = abs(2 * a[-1] - a[-2] - a[0] - 2 * np.pi) < 1e-6          # all the way round
    for _ in range(smoothn): z = s * .5 + (np.roll(s, 1) + np.roll(s, -1)) * .25; z[[0, -1]] = z[[0, -1]] if per else s[[0, -1]]; s = z
    r = np.maximum(s, r); P = np.asarray(c, float) + d * r[:, None]; tg = np.roll(P, -1, 0) - np.roll(P, 1, 0) if per else np.gradient(P, axis=0); N = unit(np.cross(tg, ax)); N = N * np.sign((N * d).sum(1))[:, None]; return P, N


def box(c, ax, half, bev, part):
    """a box with round edges: ax = three directions (columns x, y, z), half sizes"""
    ax = [unit(np.asarray(a, float)) for a in ax]; h = np.asarray(half, float); V, NN, T = [], [], []; key = {}
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = (sx, sy, sz)
                for k in range(3): p = [s[i] * (h[i] - (0 if i == k else bev)) for i in range(3)]; key[(s, k)] = len(V); V.append(np.asarray(c, float) + sum(ax[i] * p[i] for i in range(3))); NN.append(ax[k] * s[k])
    def f(*q): T.append((q[0], q[1], q[2])); T.append((q[0], q[2], q[3])) if len(q) == 4 else None
    for k in range(3):
        i, j = [q for q in range(3) if q != k]
        for sk in (-1, 1):
            q = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s = [0] * 3; s[k], s[i], s[j] = sk, a, b; q.append(key[(tuple(s), k)])
            f(*q)
        for a in (-1, 1):                                                                     # the round edges along direction k
            for b in (-1, 1):
                s0, s1 = [0] * 3, [0] * 3; s0[i] = s1[i] = a; s0[j] = s1[j] = b; s0[k], s1[k] = -1, 1; f(key[(tuple(s0), i)], key[(tuple(s0), j)], key[(tuple(s1), j)], key[(tuple(s1), i)])
    for s in {k[0] for k in key}: f(key[(s, 0)], key[(s, 1)], key[(s, 2)])
    V, NN = np.array(V), np.array(NN); T = np.array(T); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); bad = (g * (V[T].mean(1) - np.asarray(c, float))).sum(1) < 0; T[bad] = T[bad][:, ::-1]
    n2 = normals(V, T); return Mesh(V, unit(NN * .55 + n2 * .45), T, [part] * len(T))
def slab(c, ax, half, part):
    """a small bar on a surface (no underside): ax = along, across, outwards; half length, half width, height"""
    x, y, z = [unit(np.asarray(a, float)) for a in ax]; a, b, h = half; V = np.array([np.asarray(c, float) + x * a * i * (1 if k == 0 else .78) + y * b * j * (1 if k == 0 else .90) + z * h * k for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    T = [(4, 5, 6), (4, 6, 7)] + [t for i in range(4) for t in ((i, (i + 1) % 4, 4 + (i + 1) % 4), (i, 4 + (i + 1) % 4, 4 + i))]; T = np.array(T); T = T if np.cross(x, y) @ z > 0 else T[:, ::-1]; return closed(V, T, part)
def dome(c, n, r, h, part, k=9, sink=.002, flat=.62, lo=False):
    """a bolt or a rivet"""
    n = unit(np.asarray(n, float)); u = unit(np.cross(n, Y3 if abs(n[1]) < .9 else X3)); v = np.cross(n, u); c = np.asarray(c, float); a = 2 * np.pi * np.arange(k) / k; d = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v
    
    if lo: V = np.concatenate([c + d * r - n * sink, c + d * r * .74 + n * h * .85, [c + n * h]]); return closed(V, [t for j in range(k) for t in ((j, (j + 1) % k, k + (j + 1) % k), (j, k + (j + 1) % k, k + j), (k + j, k + (j + 1) % k, 2 * k))], part)
    V = np.concatenate([c + d * r - n * sink, c + d * r * .97 + n * h * .55, c + d * r * flat + n * h, [c + n * h]]); T = []
    for i in range(2):
        for j in range(k): x, y = i * k + j, i * k + (j + 1) % k; T += [(x, y, y + k), (x, y + k, x + k)]
    T += [(2 * k + j, 2 * k + (j + 1) % k, 3 * k) for j in range(k)]; return closed(V, T, part)
def frame(c, ax, w, h, bar, th, part, r=.35, n=2, back=False):
    """a buckle's frame: a round rectangle bent from a flat bar; ax = (right, up, out)"""
    x, y, z = [unit(np.asarray(a, float)) for a in ax]; O = rrect(w, h, min(w, h) * r, n); k = len(O); I = O * [(w - bar) / w, (h - bar) / h]; c = np.asarray(c, float); M = (O + I) / 2; at = lambda Q, d: c + x * Q[:, :1] + y * Q[:, 1:] + z * d
    V = np.concatenate([at(O, -th * .5), at(O * .985 + M * .015, th * .45), at(M, th), at(I * .985 + M * .015, th * .45), at(I, -th * .5)]); T = []
    for i in range(5 if back else 4):
        for j in range(k): a, b = i * k + j, i * k + (j + 1) % k; a2, b2 = (a + k) % (5 * k), (b + k) % (5 * k); T += [(a, b, b2), (a, b2, a2)]
    m = closed(V, T, part); return m if (m.n[2 * k:3 * k] @ z).mean() > 0 else Mesh(m.v, -m.n, m.t[:, ::-1], m.p)
def loft(rows, part, loop=True, caps=(False, False), out=None):
    """rows of points, one after the other; part per strip or one for all"""
    k = len(rows[0]); V = np.concatenate(rows); T, p = [], []
    for i in range(len(rows) - 1):
        for j in range(k if loop else k - 1): a, b = i * k + j, i * k + (j + 1) % k; T += [(a, b, b + k), (a, b + k, a + k)]; p += [part if isinstance(part, str) else part[i]] * 2
    for e, s in ((0, -1), (len(rows) - 1, 1)):
        if caps[0 if s < 0 else 1]: c = len(V); V = np.concatenate([V, [rows[e].mean(0)]]); T += [(c, e * k + j, e * k + (j + 1) % k)[::-s] for j in range(k)]; p += [part if isinstance(part, str) else part[min(e, len(rows) - 2)]] * k
    T = np.array(T)
    if out is not None:                                                                       # out: a point inside
        g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        nb = 2 * (k if loop else k - 1) * (len(rows) - 1); T = np.where(((np.arange(len(T)) < nb) & ((g[:nb] * (V[T[:nb]].mean(1) - out)).sum() < 0))[:, None], T[:, ::-1], T)
        for i in range(nb, len(T), k): s = T[i:i + k]; T[i:i + k] = s[:, ::-1] if (g[i:i + k] * (V[s].mean(1) - out)).sum() < 0 else s
    return Mesh(V, normals(V, T), T, p)
def cord(L, r, n=6, part='lace', w=None, caps=True): return tube_(np.asarray(L, float), r, n, part, w, caps=caps)
def spline(K, n):
    """a smooth line through the points K"""
    K = np.asarray(K, float); Q = np.concatenate([[2 * K[0] - K[1]], K, [2 * K[-1] - K[-2]]]); out = []
    for t in np.linspace(0, len(K) - 1, n): i = min(int(t), len(K) - 2); f = t - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)
