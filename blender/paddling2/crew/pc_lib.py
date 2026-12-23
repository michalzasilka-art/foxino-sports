"""Shapes for the paddling crews, numpy only. Game metres: +z ahead, +x = his left, y up, origin = the middle of the seat.
A Part is a closed or open net of triangles with one colour per triangle and at most two bones per point; its normals come from the shape itself or from the net (sharp above `deg`)."""
import json, os, struct
import numpy as np
BONES = [('Hips', None, (0, 0, 0)), ('Spine', 'Hips', (0, .14, 0)), ('Chest', 'Spine', (0, .34, 0)), ('Neck', 'Chest', (0, .58, 0)), ('Head', 'Neck', (0, .65, 0)), ('ArmL', 'Chest', (.18, .51, 0)), ('ForeL', 'ArmL', (.47, .51, 0)), ('HandL', 'ForeL', (.75, .51, 0)), ('ArmR', 'Chest', (-.18, .51, 0)), ('ForeR', 'ArmR', (-.47, .51, 0)), ('HandR', 'ForeR', (-.75, .51, 0))]
BI = {b[0]: i for i, b in enumerate(BONES)}
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); lin = lambda c: np.where(np.asarray(c) <= .04045, np.asarray(c) / 12.92, ((np.asarray(c) + .055) / 1.055) ** 2.4)
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


class Part:
    def __init__(s, name, v, f, col, w='Head', deg=180., nrm=None, ao=1.):
        s.name, s.v, s.f = name, np.array(v, float), np.array(f, int).reshape(-1, 3); s.col = [col] * len(s.f) if isinstance(col, str) else list(col); s.w, s.deg, s.nrm, s.ao = w, deg, nrm, ao; assert len(s.col) == len(s.f), name

    def flip(s): s.f = s.f[:, ::-1]; return s

    def out(s, c=None):
        """all faces away from the point c (or its middle)"""
        c = s.v.mean(0) if c is None else np.array(c, float); n = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); return s if ((n * (s.v[s.f].mean(1) - c)).sum() > 0) else s.flip()

    def solid(s, c=None):
        """a body without dents: every face on its own away from the point c"""
        c = s.v.mean(0) if c is None else np.array(c, float); n = np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]]); b = (n * (s.v[s.f].mean(1) - c)).sum(1) < 0; s.f[b] = s.f[b][:, ::-1]; return s

    def mirror(s, name=None):
        w = s.w; q = Part(name or s.name + 'R', s.v * [-1, 1, 1], s.f[:, ::-1], s.col, swap(w), s.deg, None, s.ao); q.nrm = (lambda p, f=s.nrm: f(p * [-1, 1, 1]) * [-1, 1, 1]) if s.nrm else None; return q


def swap(w):
    lr = lambda n: n[:-1] + ('R' if n[-1] == 'L' else 'L') if n[:3] in ('Arm', 'For', 'Han') else n
    return lr(w) if isinstance(w, str) else (lambda p, f=w: [(lr(a), lr(b), k) for a, b, k in f(p * [-1, 1, 1])])


# ---- a soft body made of blobs, seen from one point inside it
def ell(c, r, rot=None):
    c, r = np.array(c, float), np.array(r, float); M = np.eye(3) if rot is None else rot
    def f(p): q = (p - c) @ M; k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / r ** 2, axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
    return f


def box(c, h, r, rot=None):
    c, h = np.array(c, float), np.array(h, float) - r; M = np.eye(3) if rot is None else rot
    def f(p): q = np.abs((p - c) @ M) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return f


def turn(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); i = 'xyz'.index(ax); M = np.eye(3); j, k = (i + 1) % 3, (i + 2) % 3; M[j, j] = M[k, k] = c; M[j, k] = -s; M[k, j] = s; return M


class Blob:
    """soft union of shapes: Blob(centre, [(distance function, softness), ...]); at(dirs) = the points on its skin in these directions"""
    def __init__(s, c, L): s.c, s.L = np.array(c, float), L

    def d(s, p):
        r = s.L[0][0](p)
        for f, k in s.L[1:]: b = f(p); h = np.clip(.5 + .5 * (r - b) / k, 0, 1); r = r + (b - r) * h - k * h * (1 - h)
        return r

    def at(s, D, o=None, far=.5, up=0.):
        o = s.c if o is None else np.asarray(o, float); D = unit(np.asarray(D, float)); t = np.linspace(0, far, 160); P = o[..., None, :] + D[..., None, :] * t[:, None] if np.ndim(o) > 1 else o + D[..., None, :] * t[:, None]
        v = s.d(P) - up; ins = v < 0; k = np.where(ins.any(-1), ins.shape[-1] - 1 - np.argmax(ins[..., ::-1], -1), 0); a, b = t[k], t[np.minimum(k + 1, len(t) - 1)]
        for _ in range(30): m = (a + b) / 2; q = s.d(o + D * m[..., None]) - up < 0; a, b = np.where(q, m, a), np.where(q, b, m)
        return o + D * ((a + b) / 2)[..., None]

    def on(s, P, d, up=0.):
        """points P seen along d (from outside): where they meet the skin"""
        d = unit(np.array(d, float)); P = np.asarray(P, float); return s.at(np.tile(-d * -1, (len(P), 1)), P - d * .25, .5, up) if 0 else s._hit(P, d, up)

    def _hit(s, P, d, up):
        t = np.linspace(.45, -.45, 400); Q = P[:, None] + d * t[:, None]; v = s.d(Q) - up < 0; k = np.argmax(v, 1); a, b = t[np.maximum(k - 1, 0)], t[k]                    # (first point inside, coming from outside = +d)
        for _ in range(30): m = (a + b) / 2; q = s.d(P + d * m[:, None]) - up < 0; a, b = np.where(q, a, m), np.where(q, m, b)
        return P + d * b[:, None]

    def n(s, p, e=.004): return unit(np.stack([s.d(p + e * np.eye(3)[i]) - s.d(p - e * np.eye(3)[i]) for i in range(3)], -1))


def ball(B, az, el, base, cuts, name='head', w='Head', skip=(), top=True, bot=True):
    """the skin of a Blob as a net of columns (az, degrees from ahead to his left) and rows (el, from below to above), then cut along the borders of the colours:
    cuts = [(function of points > 0 inside, colour)], later ones win. skip = rows (index of the lower edge) that are left out (hidden under a band)"""
    az, el = np.radians(np.asarray(az, float)), np.radians(np.asarray(el, float)); D = [np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]) for e in el for a in az]; n = len(az); F = []
    for r in range(len(el) - 1):
        if r in skip: continue
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n; q = (a, b, b + n, a + n); F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if i < n // 2 else [(q[0], q[1], q[3]), (q[1], q[2], q[3])]
    if bot: D.append(np.array([0, -1., 0])); F += [(len(D) - 1, (i + 1) % n, i) for i in range(n)]
    if top: D.append(np.array([0, 1., 0])); k = (len(el) - 1) * n; F += [(len(D) - 1, k + i, k + (i + 1) % n) for i in range(n)]
    used = sorted({i for f in F for i in f}); D = [D[i] for i in used]; F = [tuple(used.index(i) for i in f) for f in F]; fixed = [False] * len(D)
    V = lambda: B.at(np.array(D)); col = [base] * len(F)
    for g, c in cuts:
        P = V(); s = g(P); E = sorted({tuple(sorted((f[i], f[(i + 1) % 3]))) for f in F for i in range(3)})
        def root(a, b):
            lo, hi = 0., 1.; sa = s[a] > 0
            for _ in range(24):
                m = (lo + hi) / 2; q = unit(D[a] * (1 - m) + D[b] * m)
                if (g(B.at(q[None]))[0] > 0) == sa: lo = m
                else: hi = m
            return lo, unit(D[a] * (1 - lo) + D[b] * lo)
        near = {}
        for a, b in E:
            if s[a] * s[b] < 0:
                t, d = root(a, b)
                for v, x in ((a, t), (b, 1 - t)):
                    if x < .30 and not fixed[v] and x < near.get(v, (1,))[0]: near[v] = (x, d)
        for v, (x, d) in near.items(): D[v] = d; s[v] = 0.; fixed[v] = True
        mid = {}; F2, C2 = [], []
        for f, k in zip(F, col):
            q = [s[i] for i in f]; pos, neg = [x > 0 for x in q], [x < 0 for x in q]
            if not any(neg): F2.append(f); C2.append(c if any(pos) else (c if g(B.at(unit(sum(D[i] for i in f))[None]))[0] > 0 else k)); continue
            if not any(pos): F2.append(f); C2.append(k); continue
            poly, side = [], []
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]; poly.append((a, q[i]))
                if q[i] * q[(i + 1) % 3] < 0:
                    key = tuple(sorted((a, b)))
                    if key not in mid: t, d = root(*key); D.append(d); fixed.append(True); s = np.append(s, 0.); mid[key] = len(D) - 1
                    poly.append((mid[key], 0.))
            for want, cc in ((1, c), (-1, k)):
                p = [i for i, x in poly if x * want >= 0]
                if len(p) == 4 and np.linalg.norm(D[p[0]] - D[p[2]]) > np.linalg.norm(D[p[1]] - D[p[3]]): p = p[1:] + p[:1]
                for i in range(1, len(p) - 1): F2.append((p[0], p[i], p[i + 1])); C2.append(cc)
        F, col = F2, C2
    P = Part(name, V(), F, col, w, nrm=B.n); return P.out(B.c)


def loft(name, R, col, w, closed=True, deg=180., caps=(None, None)):
    """rings of the same number of points; col = one colour per strip (or function(strip, side)); caps = end points"""
    R = [np.array(r, float) for r in R]; k = len(R[0]); F, C = [], []; n = k if closed else k - 1; cf = col if callable(col) else (lambda i, j: col if isinstance(col, str) else col[i])
    for i in range(len(R) - 1):
        for j in range(n): a, b = i * k + j, i * k + (j + 1) % k; F += [(a, b, b + k), (a, b + k, a + k)]; C += [cf(i, j)] * 2
    V = np.vstack(R)
    for e, i in ((0, 0), (1, len(R) - 1)):
        if caps[e] is not None: V = np.vstack([V, caps[e]]); F += [(len(V) - 1, i * k + (j + 1) % k, i * k + j) if e == 0 else (len(V) - 1, i * k + j, i * k + (j + 1) % k) for j in range(n)]; C += [cf(0 if e == 0 else len(R) - 2, j) for j in range(n)]
    return Part(name, V, F, C, w, deg)


def ring(c, r, n, ax=(0, 1, 0), up=(0, 0, 1), start=0., p=2.):
    """n points round c, across the axis ax; r = (along up x ax, along up); p > 2 = squarer"""
    ax = unit(np.array(ax, float)); u = np.array(up, float); u = unit(u - ax * (u @ ax)); v = np.cross(u, ax); a = np.radians(start) + np.arange(n) * 2 * np.pi / n; r = (r, r) if np.isscalar(r) else r; ca, sa = np.cos(a), np.sin(a); k = (np.abs(ca) ** p + np.abs(sa) ** p) ** (-1 / p)
    return np.array(c, float) + (sa * k * r[0])[:, None] * v + (ca * k * r[1])[:, None] * u


def tube(name, P, r, n, col, w, up=(0, 1, 0), start=0., tip=None, root=None, deg=180., p=2.):
    """a bent rod or lock through the points P"""
    P = np.array(P, float); T = unit(np.gradient(P, axis=0)); return loft(name, [ring(P[i], r[i], n, T[i], up, start, p) for i in range(len(P))], col, w, deg=deg, caps=(root, tip)).out()


class Skin:
    """the head as it is drawn (its triangles, not the smooth shape): flat things are laid on it, each one on everything before it"""
    def __init__(s, B, *parts): s.B, s.t = B, np.concatenate([p.v[p.f] for p in parts])

    def add(s, p): s.t = np.concatenate([s.t, p.v[p.f]]); return p

    def hit(s, P, d, miss=None):
        """how far along d (from P, out to in) the outermost surface lies: the largest t with P + t d on it"""
        a, e1, e2 = s.t[:, 0], s.t[:, 1] - s.t[:, 0], s.t[:, 2] - s.t[:, 0]; p = np.cross(d, e2); de = (e1 * p).sum(1); ok = np.abs(de) > 1e-12; iv = np.where(ok, 1 / np.where(ok, de, 1), 0); out = np.full(len(P), -9.)
        for i, o in enumerate(P):
            g = o - a; u = (g * p).sum(1) * iv; q = np.cross(g, e1); v = (q @ d) * iv; t = (e2 * q).sum(1) * iv; h = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (np.abs(t) < .5)
            if h.any(): out[i] = t[h].max()
        return out


SAMP = np.array([[a, b, c] for a in range(6) for b in range(6) for c in range(6) if a + b + c == 5], float) / 5


def disc(S, c, d, shape, col, lift, w='Head', name='disc', roll=0., mid=(0, 0), dome=0.):
    """a flat shape laid on the skin: shape = [(right, up)] seen from outside, c = its middle, d = the way it looks; nowhere nearer than `lift` to what lies below it"""
    d = unit(np.array(d, float)); r = unit(np.cross([0, 1, 0], d)); u = np.cross(d, r); a = np.radians(roll); r, u = r * np.cos(a) + u * np.sin(a), u * np.cos(a) - r * np.sin(a); q = np.array(list(shape) + [mid], float); P = np.array(c, float) + q[:, :1] * r + q[:, 1:] * u; n = len(P) - 1; F = [(n, i, (i + 1) % n) for i in range(n)]
    h = S.hit(P, d); bad = h < -8
    if bad.any(): h[bad] = [h[~bad][np.linalg.norm(q[~bad] - x, axis=1).argmin()] - .004 for x in q[bad]]
    h = h + lift; h[n] += dome
    for _ in range(40):                                                                         # (between its corners too)
        worst = 0.
        for f in F:
            f = list(f); X = SAMP @ P[f]; low = S.hit(X, d); need = np.where(low > -8, low + lift * .8, -9.) - SAMP @ h[f]; k = need.argmax()
            if need[k] > 1e-5: m = SAMP[k]; h[f] += m * need[k] / (m @ m); worst = max(worst, need[k])
        if worst < 2e-4: break
    P = P + h[:, None] * d; p = Part(name, P, F, col, w, nrm=lambda x: S.B.n(x)); m = sum(np.cross(P[i] - P[n], P[(i + 1) % n] - P[n]) for i in range(n)) @ d; return S.add(p if m > 0 else p.flip())


oval = lambda rx, ry, n, start=0.: [(rx * np.cos(a), ry * np.sin(a)) for a in np.radians(start) + np.arange(n) * 2 * np.pi / n]


# ---- from parts to a file
def weights(w, V):
    if isinstance(w, str): return np.tile([BI[w], 0], (len(V), 1)), np.tile([1., 0.], (len(V), 1))
    q = w(V); return np.array([[BI[a], BI[b]] for a, b, _ in q]), np.array([[1 - k, k] for _, _, k in q])


def between(ax, stops):
    """weights along an axis: stops = [(place, bone)]: whole on its bone at that place, blended in between"""
    def f(P):
        o = []
        for x in np.asarray(P)[:, ax]:
            if x <= stops[0][0]: o.append((stops[0][1],) * 2 + (0.,)); continue
            if x >= stops[-1][0]: o.append((stops[-1][1],) * 2 + (0.,)); continue
            i = next(i for i in range(len(stops) - 1) if stops[i][0] <= x <= stops[i + 1][0]); a, b = stops[i], stops[i + 1]; o.append((a[1], b[1], (x - a[0]) / (b[0] - a[0])) if a[1] != b[1] else (a[1], a[1], 0.))
        return o
    return f


def corners(p):
    """points split where colour or normal change: v, n, colour name, source point, faces"""
    fn = np.cross(p.v[p.f[:, 1]] - p.v[p.f[:, 0]], p.v[p.f[:, 2]] - p.v[p.f[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar[:, None], 1e-15); by = {}; key = np.round(p.v, 6)
    ids = {}; g = np.array([ids.setdefault(tuple(k), len(ids)) for k in key])
    for i, f in enumerate(p.f):
        for q in range(3): by.setdefault(g[f[q]], []).append((i, q))
    N = p.nrm(p.v) if p.nrm else None; cs = np.cos(np.radians(p.deg)); seen, V, NN, C, S, F = {}, [], [], [], [], []
    for i, f in enumerate(p.f):
        t = []
        for q in range(3):
            if N is not None: n = N[f[q]]
            else:
                n = np.zeros(3)
                for j, r in by[g[f[q]]]:
                    if fu[i] @ fu[j] >= cs - 1e-9: a, b = p.v[p.f[j][(r + 1) % 3]] - p.v[p.f[j][r]], p.v[p.f[j][(r + 2) % 3]] - p.v[p.f[j][r]]; n = n + fu[j] * np.arccos(np.clip(unit(a) @ unit(b), -1, 1))
                n = unit(n)
            k = (g[f[q]], tuple(np.round(n, 2)), p.col[i])
            if k not in seen: seen[k] = len(V); V.append(p.v[f[q]]); NN.append(n); C.append(p.col[i]); S.append(f[q])
            t.append(seen[k])
        if len(set(t)) == 3: F.append(t)
    return np.array(V), np.array(NN), C, np.array(S), np.array(F)


def rays(O, D, T, far=.35):
    """for every ray: is there a triangle within `far` (fading out with the distance)"""
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; out = np.zeros(len(O))
    for i in range(len(O)):
        p = np.cross(D[i], e2); de = (e1 * p).sum(1); ok = np.abs(de) > 1e-12; iv = np.where(ok, 1 / np.where(ok, de, 1), 0); g = O[i] - a; u = (g * p).sum(1) * iv; q = np.cross(g, e1); v = (q @ D[i]) * iv; t = (e2 * q).sum(1) * iv; h = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < far)
        if h.any(): out[i] = 1 - t[h].min() / far
    return out


class Figure:
    def __init__(s, name, parts, pal, seed=3):
        """all parts as one net: v, n, c (linear), j, w, f. Shade in the creases = rays against its own still parts (the arms move: they only shade themselves)"""
        s.name = name; rng = np.random.default_rng(seed); H = unit(rng.normal(size=(40, 3))); arm = lambda p: 'Arm' in str(weights(p.w, p.v[:1])[0]) or (weights(p.w, p.v)[0] >= 5).any(); still = np.concatenate([p.v[p.f] for p in parts if not arm(p)]); V, N, C, J, W, F, s.count, n = [], [], [], [], [], [], {}, 0
        VIO = lin(hx('6A4FC0'))
        for p in parts:
            v, m, c, src, f = corners(p); j, w = weights(p.w, p.v); T = np.concatenate([p.v[p.f], still]) if not arm(p) else p.v[p.f]; key = {}; ao = np.zeros(len(v))
            for i in range(len(v)):
                k = tuple(np.round(np.r_[v[i], m[i]], 3))
                if k not in key: d = H[(H @ m[i]) > .12]; key[k] = (rays(np.tile(v[i] + m[i] * .006, (len(d), 1)), d, T) * (d @ m[i])).sum() / (d @ m[i]).sum()
                ao[i] = key[k]
            base = np.array([lin(hx(pal[k])) for k in c]); a = np.clip(ao * 1.05 * p.ao, 0, .8)[:, None]; up = (.90 + .10 * np.clip(.5 + .7 * m[:, 1], 0, 1))[:, None]; col = base * up * (1 - a + a * (.30 + .70 * VIO / VIO.max()))
            V.append(v); N.append(m); C.append(col); J.append(j[src]); W.append(w[src]); F.append(f + n); n += len(v); s.count[p.name.split('.')[0]] = s.count.get(p.name.split('.')[0], 0) + len(f)
        s.v, s.n, s.c, s.j, s.w, s.f = (np.concatenate(x) for x in (V, N, C, J, W, F)); s.parts = parts


def write(figs, path, bones=True):
    """figs = [Figure]; one skeleton for all (same names, same places)"""
    j = dict(asset=dict(version='2.0', generator='FoxSports paddling crews'), scene=0, scenes=[dict(nodes=[0])], nodes=[], meshes=[], materials=[dict(name='M_Toy', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.7))], extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], buffers=[dict(byteLength=0)], bufferViews=[], accessors=[]); B = bytearray()
    def acc(a, ct, typ, norm=False, target=34962, mm=False):
        v = dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes)
        if target: v['target'] = target
        if a.ndim == 2 and ct in (5120, 5121): v['byteStride'] = 4
        j['bufferViews'].append(v); B.extend(a.tobytes()); B.extend(b'\0' * (-len(B) % 4)); d = dict(bufferView=len(j['bufferViews']) - 1, componentType=ct, count=a.size if typ == 'SCALAR' else len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = [float(x) for x in a.min(0)], [float(x) for x in a.max(0)]
        j['accessors'].append(d); return len(j['accessors']) - 1
    j['nodes'].append(dict(name='Crews', children=[]))
    if bones:
        for nm, par, p in BONES: q = np.array(p, float) - (np.array(next(b[2] for b in BONES if b[0] == par), float) if par else 0); j['nodes'].append(dict(name=nm, translation=[round(float(x), 5) for x in q]))
        for i, (nm, par, p) in enumerate(BONES): (j['nodes'][0] if par is None else j['nodes'][1 + BI[par]]).setdefault('children', []).append(1 + i)
        M = np.tile(np.eye(4), (len(BONES), 1, 1)); M[:, :3, 3] = -np.array([b[2] for b in BONES]); j['skins'] = [dict(name='Crew', joints=[1 + i for i in range(len(BONES))], skeleton=1, inverseBindMatrices=acc(np.transpose(M, (0, 2, 1)).reshape(len(M), 16).astype('<f4'), 5126, 'MAT4', target=None))]
    z = lambda a, k=0: np.concatenate([a, np.full((len(a), 1), k)], 1)
    for f in figs:
        at = dict(POSITION=acc(f.v.astype('<f4'), 5126, 'VEC3', mm=True), NORMAL=acc(z(np.round(f.n * 127)).astype('i1'), 5120, 'VEC3', True), COLOR_0=acc(z(np.clip(np.round(f.c * 65535), 300, 65000), 65535).astype('<u2'), 5123, 'VEC4', True))
        if bones: k = np.round(f.w * 255); k[:, 0] = 255 - k[:, 1]; at['JOINTS_0'] = acc(np.concatenate([np.where(k > 0, f.j, 0), np.zeros((len(f.j), 2))], 1).astype('u1'), 5121, 'VEC4'); at['WEIGHTS_0'] = acc(np.concatenate([k, np.zeros((len(k), 2))], 1).astype('u1'), 5121, 'VEC4', True)
        j['meshes'].append(dict(name=f.name, primitives=[dict(attributes=at, indices=acc(f.f.reshape(-1).astype('<u2'), 5123, 'SCALAR', target=34963), material=0)])); j['nodes'].append(dict(name=f.name, mesh=len(j['meshes']) - 1, **(dict(skin=0) if bones else {}))); j['nodes'][0]['children'].append(len(j['nodes']) - 1)
    j['buffers'][0]['byteLength'] = len(B); js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); b = bytes(B); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(b)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(b), 0x4E4942) + b); return os.path.getsize(path)
