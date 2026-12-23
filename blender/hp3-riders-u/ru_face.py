"""Foxino's face that moves (ULTRA): the mouth stands open in the file (tongue and lower teeth to be seen); shape keys MouthClosed, MouthSmile, EyesClosed (0.15 = how he looks, 1 = a blink).
face(m, uv) -> mesh with tongue and eyelids, places in the picture, {key: (steps of the points, steps of the normals)}; picture(tex) -> the face's picture with warmer cream and patches for tongue, lids and lashes"""
from ru_lib import *
from ru_head import _Q
KEYS = ['MouthClosed', 'MouthSmile', 'EyesClosed']; OPEN = .34; REST = .15          # how much further than on Tennis the mouth stands open; the game's lids at rest
PAT = dict(tongue=(975, 300), lid=(975, 350), lash=(975, 400)); R_ = 16          # patches in free places of the picture (middle, half size)
UP = ([0, .010, .020, .030, .038, .045, .052, .057, .2], [.6460, .6470, .6488, .6490, .6500, .6535, .6560, .6570, .6570]); LO = ([0, .010, .020, .030, .038, .045, .052, .057, .2], [.6250, .6262, .6300, .6370, .6440, .6505, .6555, .6570, .6570])          # edge of the upper and of the lower lip over |x|
up_, lo_ = (lambda x: np.interp(abs(x), *UP)), (lambda x: np.interp(abs(x), *LO))
def picture(tex):
    t = tex.astype(float) / 255; r, g, b = t[..., 0:1], t[..., 1:2], t[..., 2:3]; k = ss(.60, .80, r) * ss(.50, .68, g) * ss(.40, .55, b) * ss(.02, .10, r - b) * (1 - ss(.45, .62, r - b)); t = t * (1 - k) + t * [1.0, .985, .90] * k          # cream a little warmer (the white of the eyes is not touched)
    Y, X = np.mgrid[0:t.shape[0], 0:t.shape[1]]; c = lambda h: A(*[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    q = (X > 596) & (X < 730) & (Y > 830) & (Y < 912) & (t[..., 2] > t[..., 0] * 1.2); t[q] = c('4A1026')          # the roof of the mouth was purple
    for n, (x, y) in PAT.items():
        m = (abs(X - x) <= R_) & (abs(Y - y) <= R_); v = ((Y - y + R_) / (2 * R_))[..., None]; t[m] = (c('7E2230') * (1 - ss(0, .45, v)) + c('F07F84') * ss(0, .45, v))[m] if n == 'tongue' else (c('74239A') * (1 - v) + c('9134BE') * v)[m] if n == 'lid' else c('240C30')
    return (np.clip(t, 0, 1) * 255 + .5).astype(np.uint8)
def lower(P):
    """which points belong to the lower jaw (0 .. 1)"""
    x, y, z = P.T; mid = np.where(z > .058, (up_(x) + lo_(x)) / 2, lerp(.6525, (up_(x) + lo_(x)) / 2, np.clip((z + .003) / .061, 0, 1))); return (y < mid).astype(float)
def jaw(P, low=None):
    """the step that shuts the mouth"""
    x, y, z = P.T; L = lower(P) if low is None else low; g = np.maximum(up_(x) - lo_(x) + .0012 + .0056 * np.exp(-((abs(x) - .043) / .0095) ** 2), 0) * (1 - ss(.050, .062, abs(x))); f = ss(-.012, .046, z) * (1 - .30 * ss(0, .032, lo_(x) - y)); d = np.zeros_like(P); d[:, 1] = L * g * f; d[:, 2] = L * g * .12 * f
    t = (1 - L) * ss(.0665, .0640, z) * ss(.004, -.001, y - up_(x)) * ss(.0405, .0370, abs(x)) * ss(.030, .045, z); d[:, 1] += t * .0055; d[:, 2] -= t * .0045; return d          # (the upper teeth go in)
def smile(P):
    x, y, z = P.T; g = np.exp(-((abs(x) - .056) / .017) ** 2 - ((y - .655) / .015) ** 2) * ss(.0, .025, z); c = np.exp(-((abs(x) - .070) / .024) ** 2 - ((y - .676) / .016) ** 2) * ss(.0, .025, z); d = np.zeros_like(P); d[:, 1] = .0090 * g + .0030 * c; d[:, 0] = np.sign(x) * .0034 * g; d[:, 2] = .0022 * c; return d
def tongue(P, T):
    n, m = 7, 6; V = []; x0 = np.linspace(-1, 1, n); f = (P, T)
    for j in range(m):
        v = j / (m - 1); z = .004 + .0490 * v; w = .0205 * (np.sqrt(max(1 - max((v - .55) / .47, 0) ** 2, .02))) * (.80 + .20 * min(v / .4, 1)); D, _ = cast(f, np.stack([x0 * w, np.full(n, .6470 - .006 * v), np.full(n, z)], 1), A(0, -1, 0)); y = .6470 - .006 * v - np.where(np.isfinite(D), np.minimum(D, .022), .010); y = np.minimum(np.convolve(np.r_[y[0], y, y[-1]], [.25, .5, .25], 'valid'), .642)
        h = .0098 * (1 - abs(x0) ** 2.6) * (.55 + .45 * np.sin(np.pi * min(v * .75 + .25, 1))) - .0022 * np.exp(-(x0 / .22) ** 2) * (v < .97) - .0035 * ss(.86, 1, v); V += [A(a * w, b + c - .0010, z) for a, b, c in zip(x0, y, h)]
    V = np.array(V); t = [];
    for j in range(m - 1):
        for i in range(n - 1): a, b, c, d = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i; t += [(a, c, b), (a, d, c)]
    k = len(V); fr = V[(m - 1) * n:] + [0, -.0060, -.0015]; V = np.concatenate([V, fr]); t += [q for i in range(n - 1) for a, b in (((m - 1) * n + i, (m - 1) * n + i + 1),) for q in ((a, k + i, k + i + 1), (a, k + i + 1, b))]          # the tip turns down
    q = np.array(t); return V, q, np.stack([np.full(len(V), PAT['tongue'][0] + 0.) , PAT['tongue'][1] - R_ + 3 + (2 * R_ - 6) * np.clip((V[:, 2] - .004) / .046, 0, 1)], 1) / 1024
def lid(P, T, uv, tex, s, n=11, m=4):
    """a lid of the eye on side s: points at rest (15 % shut) and shut, triangles, places in the picture"""
    a, b, c = P[T[:, 0]] * [s, 1, 1], P[T[:, 1]] * [s, 1, 1], P[T[:, 2]] * [s, 1, 1]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); d = np.where(abs(d) < 1e-12, 1e-12, d)
    def hit(x, y):
        u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; k = np.nonzero((u >= 0) & (v >= 0) & (u + v <= 1))[0]
        if not len(k): return None
        z = a[k, 2] * (1 - u[k] - v[k]) + b[k, 2] * u[k] + c[k, 2] * v[k]; i = z.argmax(); j = k[i]; q = uv[j, 0] * (1 - u[j] - v[j]) + uv[j, 1] * u[j] + uv[j, 2] * v[j]; r, g, l = tex[int(np.clip(q[1] * 1024, 0, 1023)), int(np.clip(q[0] * 1024, 0, 1023))] / 255.; return z[i], (min(r, g, l) > .60 and l > r - .12) or (g > r * 1.2 and g > l * 1.02) or max(r, g, l) < .13
    X = np.arange(.030, .108, .002); Yq = np.arange(.690, .776, .002); E = np.zeros((len(X), len(Yq)), bool); Z = np.full(E.shape, np.nan)
    for i, x in enumerate(X):
        for j, y in enumerate(Yq):
            h = hit(x, y)
            if h and h[1]: E[i, j] = True; Z[i, j] = h[0]
    ok = E.sum(1) > 3; x0, x1 = X[ok].min() - .003, X[ok].max() + .003; top = np.array([Yq[e].max() + .001 if e.sum() > 3 else np.nan for e in E]); bot = np.array([Yq[e].min() - .001 if e.sum() > 3 else np.nan for e in E]); pt, pb = np.polyfit(X[ok], top[ok], 4), np.polyfit(X[ok], bot[ok], 4)
    x, y = np.meshgrid(X, Yq, indexing='ij'); g = np.isfinite(Z); B = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, x ** 3, x * x * y, x * y * y, y ** 3], -1); mx, my = .067, .735; co = np.linalg.lstsq(B((x[g] - mx) * 20, (y[g] - my) * 20), Z[g], rcond=None)[0]; zf = lambda a_, b_: B((np.asarray(a_) - mx) * 20, (np.asarray(b_) - my) * 20) @ co
    def over(a_, b_):          # the eye's true height round a place, a little higher
        r = np.hypot(x[g] - a_, y[g] - b_); q = r < .0085; e = (Z[g][q] - zf(x[g][q], y[g][q]) - (r[q] / .0085) ** 2 * .0012) if q.any() else np.zeros(1); return float(zf(a_, b_)) + max(float(e.max()), 0.) + .0019
    cs = .5 - .5 * np.cos(np.linspace(0, np.pi, n)); cs = lerp(cs, np.linspace(0, 1, n), .5); xx = x0 + (x1 - x0) * cs; tp, bt = np.polyval(pt, np.clip(xx, X[ok].min(), X[ok].max())), np.polyval(pb, np.clip(xx, X[ok].min(), X[ok].max())); pin = np.r_[.4, np.ones(n - 2), .4]
    def shell(w):
        V = []; e = lerp(tp - .0012, bt - .0012, w); r0 = tp + .0055
        for j in range(m + 1): V.append([A(a_, y_, over(a_, min(max(y_, l_), t_))) for a_, y_, l_, t_ in zip(xx, lerp(r0, e + .0030 * pin, j / m), bt, tp)])
        V.append([A(a_, y_, over(a_, min(max(y_, l_), t_)) + .0006) for a_, y_, l_, t_ in zip(xx, e, bt, tp)]); V.append([q + [0, .0008, -.0034] for q in V[-1]]); return np.array(V)
    F1, F0 = shell(1.), shell(.095); k = len(F0); t, tu = [], []
    for j in range(k - 1):
        for i in range(n - 1): q0, q1, q2, q3 = j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i; t += [(q0, q2, q1), (q0, q3, q2)]; tu += ['lash' if j >= m else 'lid'] * 2
    t = np.array(t); F0, F1 = F0.reshape(-1, 3), F1.reshape(-1, 3); e = np.cross(F0[t[:, 1]] - F0[t[:, 0]], F0[t[:, 2]] - F0[t[:, 0]])[:, 2].sum()
    if e < 0: t = t[:, ::-1]
    if s < 0: F0, F1, t = F0 * [-1, 1, 1], F1 * [-1, 1, 1], t[:, ::-1]
    row = np.repeat(np.arange(k) / (m + 0.), n); U = np.array([[(PAT[p][0], PAT[p][1] + (0 if p == 'lash' else -R_ + 4 + (2 * R_ - 8) * (1 - min(row[i], 1)))) for i in q] for q, p in zip(t, tu)]) / 1024; return F0, F1, t, U
def chin(m):
    """the sharp corner under the chin of the first model goes"""
    v = m.v.copy(); q = (abs(v[:, 0]) < .010) & (v[:, 2] > .015) & (v[:, 2] < .040) & (v[:, 1] < .6000); t = m.t[q[m.t].any(1)]; o = np.setdiff1d(np.unique(t), np.nonzero(q)[0]); assert 0 < q.sum() < 4; v[q] = v[o].mean(0); n = m.n.copy(); u = np.unique(t); n[u] = normals(v, m.t)[u]; return Mesh(v, n, m.t, m.p, m.w)
def face(m, uv, tex):
    nh = int(_Q['nh']); m = chin(m); P, T = m.v, m.t; sk = np.arange(len(P)) < T[:nh].max() + 1; J = np.where(sk[:, None], jaw(P), 0); S = np.where(sk[:, None], smile(P + J), 0)
    tv, tt, tu = tongue(P, T[:nh]); tj = jaw(tv, np.ones(len(tv))); L = [lid(P, T[:nh], uv[:nh], tex, s) for s in (1, -1)]; n0 = len(P); v = [P - OPEN * J, tv - OPEN * tj]; t = [T, tt + n0]; u = [uv, tu[tt]]; k = n0 + len(tv); d = {'MouthClosed': [J * (1 + OPEN), tj * (1 + OPEN)], 'MouthSmile': [S, np.zeros_like(tv)], 'EyesClosed': [np.zeros_like(P), np.zeros_like(tv)]}; ex = [len(T), len(T) + len(tt)]
    for F0, F1, q, U in L:          # the file's own shape is a little wider open than 0.15, so that the game's 0.15 gives F0 exactly
        s = (F1 - F0) / (1 - REST); v.append(F1 - s); t.append(q + k); u.append(U); k += len(F0); d['EyesClosed'].append(s); d['MouthClosed'].append(np.zeros_like(F0)); d['MouthSmile'].append(np.zeros_like(F0))
    v, t, u = np.concatenate(v), np.concatenate(t), np.concatenate(u); d = {a: np.concatenate(b) for a, b in d.items()}; w = np.concatenate([m.w, one(len(v) - n0, Head=1.)])
    base = v + REST * d['EyesClosed']; weld = np.unique(np.round(P, 5), axis=0, return_inverse=True)[1].reshape(-1)          # (points at the same place turn alike)
    def nor(q): return normals(q, t)
    nb = nor(base); n1 = {a: nor(base + b * (.85 if a == 'EyesClosed' else 1)) for a, b in d.items()}; N = nb.copy(); N[:n0] = m.n; g = {a: np.where(np.linalg.norm(d[a], axis=1)[:, None] + np.linalg.norm(q - nb, axis=1)[:, None] > 2e-3, unit(N + q - nb) - N, 0) for a, q in n1.items()}
    N[:n0] = unit(m.n + nor(v)[:n0] - normals(P, T)); out = Mesh(v, N, t, np.array(['head'] * len(T) + ['tongue'] * len(tt) + ['lid'] * (len(t) - len(T) - len(tt))), w); return out, u, {a: (d[a], g[a]) for a in KEYS}
