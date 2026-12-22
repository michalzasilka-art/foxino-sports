"""The pieces: every function returns [(material, mesh) ..] in straight space. far = the light step (from about 24 m on)."""
from st_lib import *  # noqa: F401,F403
from st_lib import THING, SNOW, GLOW, Side  # noqa: F401


def grid(s0, s1, step):
    return np.linspace(s0, s1, max(2, round((s1 - s0) / step) + 1))


def quad(P, n, col, m=None):
    """one flat face; col: one colour or one for each corner"""
    P = np.asarray(P, float)
    K = np.broadcast_to(np.asarray(col, float), (len(P), 3)).copy()
    return turn_to([P, np.repeat(np.asarray(n, float)[None], len(P), 0), K, np.array([(0, i, i + 1) for i in range(1, len(P) - 1)])], None)


def wall(q, s0, s1, e, h=0.85, seed=1, far=False, ends=(True, True), rise=0.0):
    """a dry stone wall with thick snow on it; rise = metres it grows from its start to its end"""
    rs, L, f = np.random.RandomState(seed), [], q.inn

    def H(s):
        return h + rise * (s - s0) / (s1 - s0) + 0.05 * math.sin(s * 1.3 + seed)

    def face(s, u):                                                                  # (u = 0 the foot .. 1 the top; it leans back a little)
        return q.at(s, e + 0.05 * u, H(s) * u, e + 0.2)
    if far:
        X = grid(s0, s1, 1.6)
        for j, (a, b) in enumerate(((-0.8, 0.52), (0.52, 1.0))):
            for i in range(len(X) - 1):
                c = [G1, G2, G3, G2][int(rs.randint(4))] * (0.45 if j == 0 else 0.62)
                L.append(quad([face(X[i], a), face(X[i + 1], a), face(X[i + 1], b), face(X[i], b)], unit(f + UP * 0.1), c))
    else:
        X = grid(s0, s1, 1.2)
        P = np.array([[face(s, u) for u in (-0.9, 0.18)] for s in X])                # the dark foot, most of it in the snow
        L.append(sheet(P, np.broadcast_to(GD * 0.9, P.shape).copy(), f))
        for a, b in ((0.18, 0.55), (0.55, 1.0)):
            s = s0
            while s < s1 - 0.02:
                w = rs.uniform(0.55, 1.05)
                t = s1 if s1 - (s + w) < 0.45 else s + w
                Q = np.array([face(s, a), face(t, a), face(t, b), face(s, b)])
                c, out = Q.mean(0), rs.uniform(0.05, 0.12)
                col = [G1, G2, G3, G1 * 0.7, G2 * 1.1][int(rs.randint(5))] * rs.uniform(0.6, 0.92)
                R = c + (Q - c) * np.array([1, 1 - 0.13 / ((b - a) * H(s)), 1 - 0.09 / (t - s)]) + f * out + rs.uniform(-0.025, 0.025, (4, 3)) * (0.4, 1, 1)
                sN = unit(Q - c)
                K = np.concatenate([np.repeat((GD * 0.5)[None], 4, 0), [col * 0.8, col * 0.8, col * 1.12, col * 1.12]])
                N = np.concatenate([unit(f * 0.8 + sN * 0.6), unit(f + sN * 0.22)])
                I = [x for i in range(4) for x in ((i, (i + 1) % 4, 4 + (i + 1) % 4), (i, 4 + (i + 1) % 4, 4 + i))] + [(4, 5, 6), (4, 6, 7)]
                L.append(turn_to([np.concatenate([Q, R]), N, K, np.array(I)], None))
                s = t
    # the snow on it, down to the drift behind it
    X = grid(s0 - 0.05, s1 + 0.05, 2.2 if far else 1.0)
    sec = [(0.05, 0.0, S3 * 0.8, 0), (-0.08, 0.10, S2, 0), (0.06, 0.24, S1, 0), (0.36, 0.28, S1, 0), (0.66, 0.12, S2, 0), (1.05, 0.0, S2, 1), (1.7, -0.12, S3, 2)]
    if far:
        sec = [sec[i] for i in (0, 1, 3, 4, 6)]
    G = []
    for i, s in enumerate(X):
        a = 0.5 + 0.5 * math.sin(s * 1.9 + seed) * math.sin(s * 0.73 + 2 * seed) + 0.5 * (h2(i, seed) - 0.5)
        end, row = 0.75 if i in (0, len(X) - 1) else 1.0, []
        for de, up, _, k in sec:
            p = q.at(s, e + de + (0.05 * (a - 0.5) if k == 0 else 0), 0.0, None if k == 2 else e + 0.2)
            p[1] += (up * end + H(s) + (0.16 * a if up else 0)) if k == 0 else H(s) * 0.5 if k == 1 else up
            row.append(p)
        G.append(row)
    G = np.array(G)
    out = [(SNOW, sheet(G, np.broadcast_to(np.array([c for _, _, c, _ in sec]), G.shape).copy(), UP + f * 0.3))]
    # the start and the end: the wall is cut there, he sees the start from behind
    for i, (s, t, on) in enumerate(((s0, -1.0, ends[0]), (s1, 1.0, ends[1]))):
        z = np.array((0, 0, t))
        if on:
            for y0, y1, k in ((-0.95, 0.28, 0.06), (0.28, 0.62, 0.02), (0.62, 1.02, 0.05)):   # a pillar of three big stones
                L += block(q, s, e - 0.06 - k, e + 0.62 + k, y0 * H(s), y1 * H(s), 0.62 + 2 * k, rs, far)
            out.append((SNOW, blob(q.at(s, e + 0.3, H(s) * 1.0, e + 0.2), 0.47, 0.42, sides=5 if far else 7)))
        else:
            L.append(quad([face(s, -0.4), face(s, 1.0), q.at(s, e + 0.62, H(s), e + 0.2), q.at(s, e + 0.75, -0.4, e + 0.2)], z, [GD, G2, G2, GD]))
        g = G[0 if i == 0 else -1]
        w = [float(np.cross(g[k] - g[0], g[k + 1] - g[0]) @ z) for k in range(1, len(g) - 1)]
        if w[-1] * w[0] <= 0:                                                       # (the last corner but one lies under the rest: the fan would fold)
            g = np.delete(g, -2, 0)
        out.append((SNOW, quad(g, unit(z + UP * 0.3), S2)))
    if not far:                                                                       # snow blown against its foot
        F = np.array([[q.at(s, e, 0.22 * H(s) + 0.10 * math.sin(s * 2.3 + seed), e + 0.2), q.at(s, e - 0.20, 0.10), q.at(s, e - 0.42, -0.05)] for s in X])
        out.append((SNOW, sheet(F, np.broadcast_to(np.array([S3, S2, S1]), F.shape).copy(), UP + f * 0.6)))
    return out + [(THING, m) for m in L]


def block(q, s, e0, e1, y0, y1, l, rs, far):
    """one hewn stone: the faces towards the run and along the way"""
    f, col = q.inn, [G1, G2, G3][int(rs.randint(3))] * rs.uniform(0.62, 0.88)
    a = q.at(s, 0, 0, e0 + 0.3)
    c = np.array((q.at(s, (e0 + e1) / 2)[0], a[1] + (y0 + y1) / 2, a[2]))
    ex, ey, ez = abs(e1 - e0) / 2, (y1 - y0) / 2, l / 2
    L = []
    for n in (f, np.array((0, 0, -1.0)), np.array((0, 0, 1.0))):
        way = abs(n[0]) > 0.5
        r, b, w = (np.array((0, 0, 1.0)), ez, ex) if way else (np.array((1.0, 0, 0)), ex, ez)
        P = np.array([c + n * w + r * b * u + UP * ey * v for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        k = col * (1.0 if way else 0.9)
        L.append(turn_to(plate(P, n, lambda Q, k=k: np.repeat(k[None], len(Q), 0), inset=0.09, dark=0.5, fine=not far, lift=0.0 if far else 0.03), None))
    return L


def cross_fence(q, s0, s1, e, seed=1, far=False, h=1.25):
    """the old fence of the Alps: crossed stakes, long poles lie slanting in them, snow on every pole"""
    rs, L, Sn = np.random.RandomState(seed), [], []
    n, k = max(2, round((s1 - s0) / 1.15)), 2 if far else 1
    st = (s1 - s0) / n
    for i in range(0, n + 1, k):
        s = s0 + i * st
        for u in (-1, 1):
            w, top = rs.uniform(0.9, 1.1), h * rs.uniform(1.02, 1.28)
            a, b = q.at(s + 0.05 * u, e + 0.30 * u * w * 1.3, -0.75, e), q.at(s + rs.uniform(-0.12, 0.12) + 0.05 * u, e - 0.20 * u * w, top, e)
            L.append(pole(a, b, 0.062, [W1, W2, W3][int(rs.randint(3))], sides=3 if far else 4, top=0 if far else 1, r2=0.045))
        if not far and i % 2 == 0:
            Sn.append(blob(q.at(s, e, h * 0.80, e), 0.15, 0.16, sides=5))
    for i in range(-2, n, k):                                                       # every pole starts low and ends two or three stakes further on, high
        a, b = max(s0 - 0.35, s0 + i * st - 0.2), min(s1 + 0.45, s0 + (i + 2.7) * st)
        if b - a < 1.0:
            continue
        ya, yb = [0.10 + (s - (s0 + i * st - 0.2)) / (2.9 * st) * (h * 0.86 - 0.10) + rs.uniform(-0.03, 0.03) for s in (a, b)]
        p0, p1 = q.at(a, e + 0.05 * (i % 3 - 1), ya, e), q.at(b, e + 0.05 * (i % 3 - 1), yb, e)
        L.append(pole(p0, p1, 0.075, [W1, W3, W2 * 1.15][int(rs.randint(3))], sides=3 if far else 5, top=0 if far else 2))
        t = unit(p1 - p0) * 0.12
        Sn.append(tent(p0 + UP * 0.052 + t, p1 + UP * 0.052 - t, 0.075, 0.12))
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn]


def plank_fence(q, s0, s1, e, seed=1, far=False, h=1.15, rails=3):
    """posts with thick snow hats and weathered planks, one of them hanging"""
    rs, L, Sn = np.random.RandomState(seed), [], []
    n = max(1, round((s1 - s0) / 1.9))
    X = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for s in X:
        a, b = q.at(s, e, -0.4, e), q.at(s + rs.uniform(-0.05, 0.05), e + rs.uniform(-0.04, 0.04), h * 1.12, e)
        L.append(pole(a, b, 0.105, W2, sides=4, top=0, r2=0.095))
        Sn.append(blob(b, 0.17, 0.24, sides=4 if far else 6))
    for i in range(n):
        for j in range(rails):
            y = h * (0.30 + 0.32 * j)
            y0, y1 = y + rs.uniform(-0.04, 0.04), y + rs.uniform(-0.04, 0.04)
            hang, c, more = rs.uniform() < 0.10 and j, [W1, W3, W2 * 1.2][int(rs.randint(3))] * rs.uniform(0.85, 1.1), rs.uniform() < 0.6
            if hang:
                y1 -= 0.30
            if far and j == 0:
                continue
            o = e - 0.13 - 0.02 * (i % 2) - (0.055 if hang else 0)
            a, b = q.at(X[i] - 0.12, o, y0, e), q.at(X[i + 1] + 0.12, o, y1, e)
            L.append(plank(a, b, 0.17, 0.05, q.inn, c, far))
            if j == rails - 1 or (more and not far):
                Sn.append(tent(a + UP * 0.085, b + UP * 0.085, 0.055, 0.10))
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn]


def plank(a, b, w, t, n, col, far=False):
    """a board from a to b, its broad side looks along n"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    u = unit(np.cross(n, d))
    u = u if u[1] > 0 else -u
    L = []
    for m, v, k in ((n, u, 1.0), (u, n, 1.15), (-u, n, 0.55))[:1 if far else 3]:
        hw, off = (w / 2, t / 2) if abs(m @ n) > 0.5 else (t / 2, w / 2)
        L.append(quad([a + m * off - v * hw, b + m * off - v * hw, b + m * off + v * hw, a + m * off + v * hw], m, [col * k * 0.85, col * k * 0.8, col * k * 1.05, col * k * 1.1]))
    if not far:
        L.append(quad([a + n * x * t / 2 + u * y * w / 2 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], -d, RAW2))
    return M.join(L)


def woodpile(q, s0, s1, e, h=1.35, depth=0.55, seed=1, far=False, roof=True):
    """split wood in a stack, the cut ends to the run; two posts and a small roof with thick snow"""
    rs, L, Sn, f = np.random.RandomState(seed), [], [], q.inn
    y0 = q.foot(s0 / 2 + s1 / 2, e + 0.2) - 0.05

    def P(s, de, y):
        return np.array((-q.d(s, e + de), y0 + y, s - q.mid))
    n, m = max(3, round((s1 - s0) / 0.27)), max(3, round(h / 0.24))
    ds, dh = (s1 - s0) / n, h / m
    L.append(quad([P(s, 0.07, y) for s, y in ((s0, -0.4), (s1, -0.4), (s1, h), (s0, h))], f, BARK * 0.45))        # what is dark between the logs
    L.append(quad([P(s, v, h) for s, v in ((s0, 0.0), (s1, 0.0), (s1, depth), (s0, depth))], UP, W2 * 0.45))      # its top, one looks in under the roof
    if far:
        for j in range(0, m, 2):
            for i in range(0, n, 2):
                if (i // 2 + j // 2) % 2 and rs.uniform() < 0.5:
                    continue
                a, b, c, d = s0 + i * ds + 0.03, s0 + min(n, i + 2) * ds - 0.03, j * dh + 0.03, min(m, j + 2) * dh - 0.02
                L.append(quad([P(a, 0, c), P(b, 0, c), P(b, 0, d), P(a, 0, d)], f, lerp(RAW2[None], RAW, [rs.uniform(0, 0.8)])[0] * 0.8))
    else:
        for j in range(m):
            for i in range(n):
                cs, cy = s0 + (i + 0.5 + (0.25 if j % 2 else -0.25) * (0 < i < n - 1)) * ds, (j + 0.5) * dh
                k, r = 3 if rs.uniform() < 0.35 else 5 if rs.uniform() < 0.75 else 4, min(ds, dh) * rs.uniform(0.48, 0.57)
                a, out = np.arange(k) / k * 2 * math.pi + rs.uniform(0, 6), rs.uniform(-0.07, 0.04)
                Q, R = [np.array([P(cs + r * 1.08 * math.cos(x), de, cy + r * math.sin(x)) for x in a]) for de in (out, 0.09)]
                c = lerp(RAW2[None], RAW, [rs.uniform(0, 1)])[0] * rs.uniform(0.75, 1.05)
                L.append(quad(Q, f, [c * (0.8 + 0.2 * math.sin(x)) for x in a]))
                nn = unit(Q - Q.mean(0))
                L.append(turn_to([np.concatenate([Q, R]), np.concatenate([nn, nn]), np.concatenate([np.repeat(BARK[None], k, 0), np.repeat((BARK * 0.5)[None], k, 0)]), np.array([z for x in range(k) for z in ((x, (x + 1) % k, k + (x + 1) % k), (x, k + (x + 1) % k, k + x))])], None))
    for s, t in ((s0, -1.0), (s1, 1.0)):                                           # the ends of the stack
        L.append(quad([P(s, 0.05, -0.4), P(s, depth, -0.4), P(s, depth, h), P(s, 0.05, h)], (0, 0, t), [W2 * 0.6, W2 * 0.6, W2, W2]))
        L.append(pole(P(s + t * 0.09, -0.02, -0.4), P(s + t * 0.09, -0.02, h + (0.42 if roof else 0.12)), 0.075, W1, sides=4, top=0))
    if roof:
        a, b = s0 - 0.38, s1 + 0.38

        def g(u, v, dy=0.0):
            return P(a + (b - a) * u, -0.38 + v * (depth + 0.68), h + 0.40 + 0.34 * v + dy)
        L.append(quad([g(0, 0), g(1, 0), g(1, 1), g(0, 1)], -UP, [W4, W4, W4 * 0.7, W4 * 0.7]))
        L.append(quad([g(0, 0), g(1, 0), g(1, 0, 0.07), g(0, 0, 0.07)], f, W1))
        for u, t in ((0, -1.0), (1, 1.0)):
            L.append(quad([g(u, 0), g(u, 1), g(u, 1, 0.07), g(u, 0, 0.07)], (0, 0, t), W1))
        Sn.append(slab(lambda u, v: g(u, v, 0.06), 0.30, S1))
        if not far:
            Sn += icicles([(*g(u, 0.02), 0.026, l) for u, l in ((0.12, 0.22), (0.2, 0.34), (0.46, 0.18), (0.7, 0.30), (0.78, 0.2), (0.93, 0.26))], 3)
    else:
        Sn.append(slab(lambda u, v: P(s0 + (s1 - s0) * u, -0.03 + v * (depth + 0.03), h - 0.03), 0.26, S1))
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn]


def bank(q, s0, s1, e, h=0.75, seed=1, far=False, rise=0.0):
    """snow the plough has pushed aside: a cut face with its layers, lumps on top, broken blocks at its foot"""
    rs, f = np.random.RandomState(seed), q.inn
    X, G, K = grid(s0, s1, 1.8 if far else 0.75), [], []
    for s in X:
        t = min(1.0, (s - s0) / 1.6 + 0.02, (s1 - s) / 1.6 + 0.02)
        a, b = noise(s * 1.3, seed) - 0.5, math.sin(s * 1.7 + seed)
        H = (h + rise * (s - s0) / (s1 - s0)) * (0.35 + 0.65 * t) * (1 + 0.13 * b + 0.3 * a)
        de = 0.14 * a + 0.06 * b
        R = [(0.02, -0.12, S3), (0.05 + de, 0.30 * H, S2), (0.12 + de, 0.62 * H, S3), (0.10 + de, 0.90 * H, S2), (0.30 + de, 1.06 * H, S1), (0.80, 0.86 * H, S1), (1.9, -0.06, S2)]
        if s in (X[0], X[-1]):                                                      # its ends run down into the snow
            R = [(x, -0.14, c) for x, _, c in R]
        R = [R[j] for j in (0, 3, 4, 6)] if far else R
        G.append([q.at(s, e + x, y, e + 0.3 if x < 1.5 else None) for x, y, _ in R])
        K.append([c * (1 + 0.10 * a) for _, _, c in R])
    out = [(SNOW, sheet(np.array(G), np.array(K), UP + f * 0.6))]
    if not far:
        for k in range(int((s1 - s0) / 1.7)):
            s, r, a = rs.uniform(s0 + 0.5, s1 - 0.5), rs.uniform(0.07, 0.17), rs.uniform(0, 3)
            c, s_ = math.cos(a), math.sin(a)
            R = np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]]) @ np.array([[1, 0, 0], [0, 0.95, -0.3], [0, 0.3, 0.95]])
            out.append((SNOW, box(q.at(s, e - rs.uniform(-0.02, 0.2), r * 0.35), (r * 2.2, r * 1.5, r * 1.8), S2 * rs.uniform(0.86, 1.0), R)))
    return out


def trough(q, s, e, seed=1, far=False, l=2.1):
    """the village well: a hollowed trunk full of ice, a wooden spout with an icicle beard"""
    f, L, Sn = q.inn, [], []
    y0 = q.foot(s, e + 0.3) - 0.02

    def P(a, de, y):
        return np.array((-q.d(s + a, e + de), y0 + y, s + a - q.mid))
    G = np.array([[P(a, de, y) for de, y in ((0.02, -0.2), (-0.05, 0.28), (0.02, 0.58), (0.10, 0.60))] for a in ((-l / 2, l / 2) if far else (-l / 2, -l / 6, l / 6, l / 2))])
    L.append(sheet(G, np.broadcast_to(np.array([W4, W1, W3, RAW2]), G.shape).copy(), f + UP * 0.2))
    for a, t in ((-l / 2, -1.0), (l / 2, 1.0)):
        L.append(quad([P(a, de, y) for de, y in ((0.02, -0.2), (-0.05, 0.28), (0.02, 0.58), (0.56, 0.58), (0.62, 0.28), (0.56, -0.2))], (0, 0, t), [W2, W3, RAW2, RAW2, W3, W2]))
    Sn.append(quad([P(-l / 2 + 0.05, 0.08, 0.53), P(l / 2 - 0.05, 0.08, 0.53), P(l / 2 - 0.05, 0.54, 0.55), P(-l / 2 + 0.05, 0.54, 0.55)], UP, [ICE_M, ICE_T, ICE_M, ICE_T]))
    Sn.append(slab(lambda u, v: P(-l / 2 + l * u, 0.46 + 0.22 * v, 0.56), 0.24, S1))
    L.append(pole(P(0.1, 0.72, -0.3), P(0.1, 0.70, 1.42), 0.11, W2, sides=4, top=0))
    Sn.append(blob(P(0.1, 0.70, 1.42), 0.19, 0.26, sides=4 if far else 6))
    L.append(pole(P(0.1, 0.72, 1.02), P(0.1, 0.24, 0.95), 0.05, W3, sides=4, top=1))
    if not far:
        Sn += icicles([(*P(0.1, 0.25, 0.93), 0.05, 0.38), (*P(0.05, 0.33, 0.93), 0.03, 0.24), (*P(-0.5, -0.03, 0.42), 0.035, 0.32), (*P(-0.34, -0.03, 0.42), 0.025, 0.2), (*P(0.55, -0.03, 0.42), 0.035, 0.28)], 4)
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn]


def barrel(q, s, e, r=0.30, h=0.78, far=False):
    k, y0 = 6 if far else 9, q.foot(s, e) - 0.06
    c, a = np.array((-q.d(s, e), y0, s - q.mid)), np.arange(k) / k * 2 * math.pi
    D = np.stack([np.cos(a), np.zeros(k), np.sin(a)], 1)
    rings = ((0.0, 0.86, W4), (0.5, 1.06, W3), (1.0, 0.86, W1)) if far else ((0.0, 0.84, W4), (0.20, 0.97, IRON), (0.28, 1.0, W3), (0.72, 1.0, W3), (0.80, 0.97, IRON), (1.0, 0.84, W1))
    G = np.array([[c + D[i % k] * r * w + UP * h * u for u, w, _ in rings] for i in range(k + 1)])
    K = np.array([[x * (0.85 + 0.3 * h2(i % k, 3)) for _, _, x in rings] for i in range(k + 1)])
    return [(THING, sheet(G, K, lambda Q: Q - c - UP * h / 2, close=True)), (SNOW, blob(c + UP * h, r * 0.98, 0.26, sides=5 if far else 7))]


def skis(q, s, e, n=3, seed=1, far=False):
    """skis and a board somebody has put into the snow"""
    rs, L, z, f = np.random.RandomState(seed), [], np.array((0, 0, 1.0)), q.inn
    for i in range(n):
        a, col = s + i * 0.24 + rs.uniform(-0.04, 0.04), [CORAL, PET, W3, CORAL * 0.8, G3][int(rs.randint(5))]
        w, h, lean = 0.055, rs.uniform(1.35, 1.6), rs.uniform(-0.10, 0.10)
        P = [q.at(a + lean * y, e + 0.10 * y + 0.10 * max(0, y - h * 0.86) / (h * 0.14), y, e) for y in (-0.25, h * 0.86, h)]
        G = np.array([[p - z * w * k, p + f * 0.02, p + z * w * k] for p, k in zip(P, (1, 1, 0.55))])
        L.append(sheet(G, np.repeat(np.array([col * 0.8, col, col * 0.8])[None], 3, 0), f))
        L.append(sheet(G - f * 0.012, np.repeat(np.array([col * 0.5, col * 0.5, col * 0.5])[None], 3, 0), -f))
    return [(THING, m) for m in L]


def ladder(q, s, e0, e1, h, far=False, w=0.42):
    """leans on the wall of a house: foot at e0, head at e1"""
    y0, L = q.foot(s, e0), []

    def P(a, u):
        return np.array((-q.d(s + a, e0 + (e1 - e0) * u), y0 - 0.15 + (h + 0.15) * u, s + a - q.mid))
    for a in (-w / 2, w / 2):
        L.append(pole(P(a, 0), P(a, 1), 0.04, W3, sides=3 if far else 4, top=0 if far else 1))
    if not far:
        for i in range(1, 9):
            L.append(pole(P(-w / 2, i / 9), P(w / 2, i / 9), 0.026, W1, sides=3, top=0))
    return [(THING, m) for m in L]


def lantern(p, far=False, k=1.0):
    """hangs at the point p: a small iron roof with snow and a warm body"""
    p, a = np.asarray(p, float), np.arange(4) / 4 * 2 * math.pi + math.pi / 4
    D = np.stack([np.cos(a), np.zeros(4), np.sin(a)], 1)

    def ring(r, y):
        return p + D * r * k + UP * y * k
    I = np.array([f for i in range(4) for f in ((i, (i + 1) % 4, 4 + (i + 1) % 4), (i, 4 + (i + 1) % 4, 4 + i))])
    Gl = [turn_to([np.concatenate([ring(0.10, -0.62), ring(0.15, -0.26)]), np.concatenate([D, D]), np.concatenate([np.repeat((LIT * 0.85)[None], 4, 0), np.repeat(LIT[None], 4, 0)]), I], None)]
    L = [turn_to([np.concatenate([ring(0.22, -0.26), ring(0.05, -0.08)]), unit(np.concatenate([D + UP * 0.7] * 2)), np.repeat(IRON[None], 8, 0), I], None), quad(ring(0.12, -0.63), -UP, IRON)]
    if not far:
        L.append(quad(ring(0.22, -0.26), -UP, IRON * 0.6))
    return [(THING, m) for m in L] + [(GLOW, m) for m in Gl]


def string(mid, s, da, db, ya, yb, n=5, sag=0.55, far=False, skew=0.0):
    """a wire from house to house across the street with warm lanterns on it (up over the line)"""
    def P(u):
        return np.array((-(da + (db - da) * u), ya + (yb - ya) * u - sag * 4 * u * (1 - u), s - mid + skew * (u - 0.5)))
    out = [(THING, tube([P(u) for u in np.linspace(0, 1, 7)], 0.018, IRON, sides=3, caps=False))]
    for i in range(n):
        out += lantern(P((i + 0.7) / (n + 0.4)), far, 0.85)
    return out


def hewn(a, b, r, col, far=False, ends=False):
    """a squared beam with worn edges (light)"""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = unit(b - a)
    u = unit(np.cross(t, np.array((0, 0, 1.0)) if abs(t[2]) < 0.9 else UP))
    v = np.cross(u, t)
    L = []
    for n, w in ((u, v), (-u, v), (v, u), (-v, u)):
        k = col * (0.92 + 0.16 * n[1])
        L.append(quad([a + n * r - w * r, b + n * r - w * r, b + n * r + w * r, a + n * r + w * r], n, [k * 0.86, k * 1.05, k * 1.05, k * 0.86]))
    if ends:
        for c, n in ((a, -t), (b, t)):
            L.append(quad([c + (u * x + v * y) * r for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], n, RAW2))
    return M.join(L)


def gate(q0, s, el, er, h=5.72, seed=1, far=False):
    """the gate of the village: two pairs of heavy posts on stone feet, a beam, braces, a shingle roof with thick snow, icicles, two lanterns. Its opening is higher than what the lens and the flights need (5 m)"""
    rs, L, Sn, Gl, mid = np.random.RandomState(seed), [], [], [], q0.mid
    dl, dr = -(C.half_all(s) + el), C.half_all(s) + er

    def P(d, y, a=0.0):
        return np.array((-d, y, s - mid + a))
    for d, sd in ((dl, -1), (dr, 1)):
        y0, e = snow(s, d), abs(d) - C.half_all(s)
        L += block(Side(mid, sd), s, e - 0.36, e + 0.36, -0.9, 0.55, 0.76, rs, far)
        Sn.append(blob(P(d, y0 + 0.50), 0.50, 0.24, sides=5 if far else 7))
        for a in (-0.2, 0.2):                                                       # a pair of posts, tied together
            L.append(hewn(P(d, y0 + 0.4, a), P(d, h + 0.36, a), 0.15, W1 if a < 0 else W2))
        L.append(hewn(P(d - sd * 0.02, h - 1.55), P(d - sd * 1.62, h + 0.02), 0.095, W3))            # the brace
        L.append(hewn(P(d, h - 1.5, -0.42), P(d, h - 1.5, 0.42), 0.10, W3, ends=not far))
    L.append(hewn(P(dl - 0.75, h + 0.16), P(dr + 0.75, h + 0.16), 0.17, W3 * 0.95, ends=True))
    for u in np.linspace(0.12, 0.88, 3 if far else 5):                               # rafters
        d = dl + (dr - dl) * u
        L.append(hewn(P(d, h + 0.43, -0.95), P(d, h + 0.43, 0.95), 0.075, W2, ends=not far))
    a, b, w, y1, y2 = dl - 1.25, dr + 1.25, 1.2, h + 0.52, h + 1.45                   # the roof: its ridge runs across the way
    for t in (-1.0, 1.0):
        Q = [P(a, y1, t * w), P(b, y1, t * w), P(b, y2, 0), P(a, y2, 0)]
        L.append(quad(Q, -unit(np.array((0, 1.0, t * (y2 - y1) / w))), W4))
        L.append(quad([Q[0], Q[1], Q[1] + UP * 0.10, Q[0] + UP * 0.10], (0, 0, t), W1))
    X = np.linspace(a - 0.08, b + 0.08, 5 if far else 10)
    sec = [(-w - 0.02, y1 + 0.09, S3), (-w - 0.10, y1 + 0.30, S2), (-w * 0.80, y1 + 0.56, S1), (0, y2 + 0.42, S1), (w * 0.80, y1 + 0.56, S1), (w + 0.10, y1 + 0.30, S2), (w + 0.02, y1 + 0.09, S3)]
    G = np.array([[P(d, y + (0.07 * math.sin(d * 1.7 + i) if 0 < i < 6 else 0), z) for i, (z, y, _) in enumerate(sec)] for d in X])
    Sn.append(sheet(G, np.broadcast_to(np.array([c for *_, c in sec]), G.shape).copy(), lambda Q: Q - P(0, y1, 0)))
    for g, t, d in ((G[0], 1.0, a), (G[-1], -1.0, b)):
        n = np.array((t, 0, 0))
        Sn.append(quad(g, unit(n + UP * 0.2), S2))
        L.append(quad([P(d, y1, -w), P(d, y1, w), P(d, y2, 0)], n, W2))
        L.append(quad([P(d, y1, -w) - n * 0.03, P(d, y1, w) - n * 0.03, P(d, y2, 0) - n * 0.03], -n, W4))        # (one looks up into the roof)
    if not far:
        Sn += icicles([(*P(a + (b - a) * u, y1 + 0.06, -w), 0.045, l) for u, l in zip(np.sort(rs.uniform(0.02, 0.98, 15)), rs.uniform(0.22, 0.75, 15))], 3)
    for d in (dl * 0.52, dr * 0.52):
        L.append(tube([P(d, h + 0.02), P(d, h - 0.12)], 0.02, IRON, sides=3, caps=False))
        Gl += lantern(P(d, h - 0.02), far, 1.0)
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn] + Gl


def ridge_roof(P, a, b, w, y1, y2, snow=0.42, far=False, rs=None):
    """a gable roof along the way with thick snow. P(s, across, up); a..b along the way, w = half its width"""
    L, Sn = [], []
    for t in (-1.0, 1.0):
        n = unit(np.cross(P(b, t * w, y1) - P(a, t * w, y1), P(a, 0, y2) - P(a, t * w, y1)))
        n = n if n[1] > 0 else -n
        Q = [P(a, t * w, y1), P(b, t * w, y1), P(b, 0, y2), P(a, 0, y2)]
        L.append(quad(Q, -n, W4))
        o = unit(P(a, t * w, y1) - P(a, 0, y1))
        L.append(quad([Q[0], Q[1], Q[1] + UP * 0.09, Q[0] + UP * 0.09], o, W1))
    X = np.linspace(a - 0.06, b + 0.06, 3 if far else 6)
    sec = [(-w - 0.02, y1 + 0.08, S3), (-w - 0.09, y1 + 0.08 + snow * 0.5, S2), (-w * 0.72, y1 + (y2 - y1) * 0.28 + snow * 1.06, S1), (0, y2 + snow * 0.95, S1), (w * 0.72, y1 + (y2 - y1) * 0.28 + snow * 1.06, S1), (w + 0.09, y1 + 0.08 + snow * 0.5, S2), (w + 0.02, y1 + 0.08, S3)]
    G = np.array([[P(s, v, y + (0.05 * math.sin(s * 2.1 + i) if 0 < i < 6 else 0)) for i, (v, y, _) in enumerate(sec)] for s in X])
    c = P((a + b) / 2, 0, y1)
    Sn.append(sheet(G, np.broadcast_to(np.array([k for *_, k in sec]), G.shape).copy(), lambda Q: Q - c))
    for g, t in ((G[0], -1.0), (G[-1], 1.0)):
        Sn.append(quad(g, unit(np.array((0, 0.2, t))), S2))
    return L, Sn


def stadel(q, s0, s1, e, h=2.0, depth=2.3, seed=1, far=False, rise=0.75):
    """a small hay barn of dark logs on a stone foot; the ends of the logs cross at the corners"""
    rs, L, f = np.random.RandomState(seed), [], q.inn
    y0 = min(q.foot(s0 + 0.5, e + 0.4), q.foot(s1 - 0.5, e + 0.4)) - 0.02

    def P(s, v, y):                                                                   # v: 0 = the wall towards the run .. depth
        return np.array((-q.d(s, e + v), y0 + y, s - q.mid))
    n = 7
    dh = (h - 0.34) / n
    for (a, b, m) in ((lambda y: P(s0, 0, y), lambda y: P(s1, 0, y), f), (lambda y: P(s0, depth, y), lambda y: P(s0, 0, y), np.array((0, 0, -1.0))), (lambda y: P(s1, 0, y), lambda y: P(s1, depth, y), np.array((0, 0, 1.0)))):
        o = unit(b(0) - a(0)) * 0.06
        L.append(quad([a(-1.0) + m * 0.06 - o, b(-1.0) + m * 0.06 + o, b(0.34) + m * 0.06 + o, a(0.34) + m * 0.06 - o], m, [G2 * 0.45, G2 * 0.45, G2 * 0.8, G2 * 0.8]))
        L.append(quad([a(0.34) + m * 0.06 - o, b(0.34) + m * 0.06 + o, b(0.34), a(0.34)], UP, S2))
        k = m * (0.0 if far else 0.015)                                            # (near: what is dark between the logs)
        L.append(quad([a(0.34) - k, b(0.34) - k, b(h) - k, a(h) - k], m, [W2 * 0.7, W2 * 0.7, W2, W2] if far else W2 * 0.3))
        for i in range(0 if not far else n, n):
            y, c = 0.34 + i * dh, [W2, W1, W2 * 1.15, W4][int(rs.randint(4))] * rs.uniform(0.8, 1.05)
            G = np.array([[p(y + 0.01) , p(y + dh * 0.5) + m * 0.07, p(y + dh * 0.99)] for p in (a, b)])
            N = np.array([[unit(m - UP * 0.9), m, unit(m + UP * 0.9)]] * 2)
            L.append(sheet(G, np.repeat(np.array([c * 0.35, c, c * 0.8])[None], 2, 0), m, N=N))
    for i in range(0 if not far else n, n, 1):                                       # the log ends at the two front corners
        y = 0.34 + (i + 0.5) * dh
        for s, t in ((s0, -1.0), (s1, 1.0)):
            o = np.array((0, 0, t))
            if i % 2:
                c = P(s, 0.0, y) + o * 0.02 + f * 0.16
                L.append(box(c, (0.32, dh * 0.8, 0.15), RAW2 * rs.uniform(0.7, 0.95), drop=((0, -1 if f[0] > 0 else 1), (1, -1))))
            else:
                c = P(s, 0.0, y) + o * 0.16 + f * 0.02
                L.append(box(c, (0.15, dh * 0.8, 0.32), RAW2 * rs.uniform(0.7, 0.95), drop=((2, -int(t)), (1, -1))))
    for s, t in ((s0, -1.0), (s1, 1.0)):                                              # the gables, boards upright
        L.append(quad([P(s, 0, h), P(s, depth, h), P(s, depth / 2, h + rise)], (0, 0, t), [W4, W4, W2]))
    c = (s0 + s1) / 2                                                                 # the door towards the run, with a crossbar
    L.append(quad([P(c - 0.45, -0.09, 0.40), P(c + 0.45, -0.09, 0.40), P(c + 0.45, -0.09, h - 0.28), P(c - 0.45, -0.09, h - 0.28)], f, [W3 * 0.7, W3 * 0.7, W3, W3]))
    if not far:
        L.append(plank(P(c - 0.5, -0.12, 0.75), P(c + 0.5, -0.12, h - 0.6), 0.12, 0.05, f, W1))
        L.append(plank(P(c - 0.62, -0.13, h - 0.24), P(c + 0.62, -0.13, h - 0.24), 0.14, 0.08, f, W2))
    # a step of snow on the stone foot, the roof
    R, Sn = ridge_roof(lambda s, v, y: P(s, depth / 2 + v, y), s0 - 0.45, s1 + 0.45, depth / 2 + 0.42, h - 0.17, h + rise + 0.06, 0.42, far)
    L += R
    if not far:
        Sn += icicles([(*P(s0 - 0.4 + (s1 - s0 + 0.8) * u, -0.42, h - 0.12), 0.032, l) for u, l in ((0.05, 0.3), (0.13, 0.2), (0.3, 0.42), (0.37, 0.24), (0.55, 0.3), (0.72, 0.22), (0.86, 0.45), (0.95, 0.26))], 3)
    return [(THING, m) for m in L] + [(SNOW, m) for m in Sn]


def rack(q, s0, s1, e, h=2.7, seed=1, far=False):
    """a drying rack for hay: tall posts, poles between them, a narrow roof under snow"""
    rs, L, Sn, f = np.random.RandomState(seed), [], [], q.inn
    n = max(1, round((s1 - s0) / 2.0))
    X = [s0 + (s1 - s0) * i / n for i in range(n + 1)]
    for s in X:
        L.append(hewn(q.at(s, e, -0.4, e), q.at(s, e, h, e), 0.09, W2))
        if not far:
            L.append(pole(q.at(s, e + 1.0, -0.3, e), q.at(s, e + 0.08, h * 0.72, e), 0.055, W1, sides=4, top=0))       # a prop behind it
    k = 3 if far else 5
    for j in range(k):
        y = 0.45 + (h - 0.75) * j / (k - 1)
        for i in range(n):
            o = e - 0.13 - 0.06 * (i % 2)
            a, b = q.at(X[i] - 0.18, o, y + rs.uniform(-0.04, 0.04), e), q.at(X[i + 1] + 0.18, o, y + rs.uniform(-0.04, 0.04), e)
            L.append(pole(a, b, 0.05, [W1, W3][int(rs.randint(2))], sides=3 if far else 4, top=0 if far else 1))
            if not far or j % 2 == 0:
                Sn.append(tent(a + UP * 0.035, b + UP * 0.035, 0.055, 0.085))

    def P(s, v, y):
        return q.at(s, e + v, y, e)
    R, S_ = ridge_roof(P, s0 - 0.35, s1 + 0.35, 0.46, h - 0.05, h + 0.20, 0.30, far)
    return [(THING, m) for m in L + R] + [(SNOW, m) for m in Sn + S_]


def masts(mid, s, e, h=6.3, n=4, far=False):
    """where no house stands to carry the wire: two tall wooden masts and lamps between them"""
    out = []
    for sd in (-1, 1):
        q = Side(mid, sd)
        d, y0 = q.d(s, e), q.foot(s, e)
        out.append((THING, pole(np.array((-d, y0 - 0.5, s - mid)), np.array((-d, h, s - mid)), 0.12, W1, sides=4 if far else 6, top=0, r2=0.08)))
        out.append((SNOW, blob(np.array((-d, h, s - mid)), 0.17, 0.26, sides=4 if far else 6)))
    d = C.half_all(s) + e
    return out + string(mid, s, -d, d, h - 0.12, h - 0.12, n, 0.42, far)
