"""ULTRA rock (Blender F, 23 Dec 2026): the same blocks as today's pieces (stone.py), but every block is broken the way rock breaks.
Three sizes of shape: the big mass (today's wedge, it is never left: nothing comes nearer to the run), layers and blocks in it (hard ones stand out, soft ones lie back and make ledges), splinters and chips at the corners.
Everything is a solid volume first (openvdb), so each edge is really round, and Blender's Decimate then puts the triangles where the shape needs them. Axes x left, y up, z the way he rides."""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "hp3-mountain")]
import copy  # noqa: E402
import numpy as np  # noqa: E402
from vol import Grid, noise, sst, smax, hexl, decimate  # noqa: E402
import mt_lib as M  # noqa: E402
import gc  # noqa: E402
import stone  # noqa: E402
from mt_lib import ROCK, ROCK_D, ROCK_W, ROCK_L, lerp, join, snow_paint  # noqa: E402

UP = np.array((0, 1.0, 0))


class Cell:
    """one block of the broken rock: planes, how round its edges are, its colour"""

    def __init__(self, planes, k, tint=1.0, warm=0.0, kind=0):
        self.N, self.D = np.array([n for n, _ in planes], float), np.array([d for _, d in planes], float)
        self.k, self.tint, self.warm, self.kind = k, tint, warm, kind
        self.box, self.plain = None, len(planes)

    def ok(self, least=0.12):
        F = stone.solid(list(zip(self.N, self.D)))
        if len(F) < 4 or any(t < 0 for t, _ in F):
            return False
        V = np.concatenate([P for _, P in F])
        self.V, self.box = V, (V.min(0), V.max(0))
        w = [np.ptp(V @ n) for n in self.N]
        return min(w) > least


def unit(n):
    n = np.asarray(n, float)
    return n / np.linalg.norm(n)


def outline(P0, ym):
    q = stone.solid(P0 + [(UP, ym + 0.3), (-UP, -(ym - 0.3))])
    return np.concatenate([P for _, P in q]) if q else None


def facets(rs, C, n, d, size, amount=1.0):
    """a face is seldom one plane: three to six that lean a little to all sides, none of them wider than about two metres"""
    f = C[C @ n > d - 0.03]
    if len(f) < 3:
        return []
    g = unit(np.cross(n, UP if abs(n[1]) < 0.9 else (1, 0, 0)))
    h = np.cross(g, n)
    a, b = f @ g, f @ h
    wa, wb = np.ptp(a), np.ptp(b)
    if min(wa, wb) < 0.35 * size:
        return []
    q = min(size, 1.45)                                                                   # (big rocks: more planes, not wider ones)
    m = int(np.clip(round(amount * wa * wb / (0.95 * q) ** 2 + rs.uniform(0.5, 2.0)), 2, 13))
    out = []
    for _ in range(m):
        p = f.mean(0) + g * (rs.uniform(0.04, 0.96) * wa + a.min() - f.mean(0) @ g) + h * (rs.uniform(0.04, 0.96) * wb + b.min() - f.mean(0) @ h)
        to = (p - f.mean(0)) / min(max(wa, wb), 3.2)                                            # planes at the rim lean outwards over the rim: the face is a little round
        q = unit(n + (g * (to @ g) + h * (to @ h)) * rs.uniform(0.15, 0.75) + g * rs.uniform(-0.13, 0.13) + h * rs.uniform(-0.10, 0.10))
        z = float(q @ p) - 0.015 * size
        z = max(z, float((C @ q).max()) - 0.42 * size)
        out.append((q, z))
    return out


def chip(rs, C, size, lo=0.06, hi=0.40):
    """a corner that broke away"""
    mid, p = C.mean(0), C[rs.randint(len(C))]
    n = p - mid
    if n @ n < 1e-6:
        return None
    n = unit(unit(n * (1, 0.8, 1)) + rs.uniform(-0.45, 0.45, 3))
    z = float((C @ n).max()) - size * (lo + (hi - lo) * rs.uniform() ** 2)
    return (n, z) if z > mid @ n + 0.05 else None


def whole(rs, b):
    """a slab in one piece: tilted planes and broken corners, nothing goes through it"""
    pl = [(unit(n), float(d) / np.linalg.norm(n)) for n, d in b.planes]
    V = np.concatenate([P for _, P in stone.solid(pl)])
    more = [q for n, d in pl for q in facets(rs, V, n, d, 1.1, 0.8)] + [q for q in (chip(rs, V, 1.1) for _ in range(5)) if q]
    for L in (pl + more, pl):
        c = Cell(L, 0.06, b.tone, rs.randint(4), 0)
        if c.ok(0.2):
            return [c]
    return []


def split(rs, b, lo, dip, size=1.0, gap=0.03, chips=1.0, inset=1.0, steps=0.34, wide=1.25, deep=0.115, mids=0.45, tones=4, wear=0.10):
    """today's block b -> Cells: two to five big columns that end at different heights, each broken across once or twice; some of their blocks break again into middle ones. Splinters are not made here (they stand at the foot and in the clefts).
    lo(x, z) -> height under which nobody sees it; dip = the way it breaks across (unit vector); size = metres of a middle block; steps = how much lower the outer columns may end; deep = depth of the fine cracks"""
    P0 = [(unit(n), float(d) / np.linalg.norm(n)) for n, d in b.planes]
    V = np.concatenate([P for _, P in stone.solid(P0)])
    side = [i for i, (n, _) in enumerate(P0) if -0.75 < n[1] < 0.55]
    caps = [i for i, (n, _) in enumerate(P0) if n[1] >= 0.55]
    top, bot = V[:, 1].max(), V[:, 1].min()
    up_, dn_ = V[V[:, 1] > top - 0.35 * (top - bot)], V[V[:, 1] < bot + 0.35 * (top - bot)]
    ax = (up_.mean(0) - dn_.mean(0)) if len(up_) and len(dn_) else UP                    # the axis of the block: it may lean
    ax = ax / ax[1] if ax[1] > 0.5 else UP
    c1 = V.mean(0)
    at = lambda y: c1 + ax * (y - c1[1])
    y_lo = min(top - size, float(lo(c1[0], c1[2])) - 0.3)
    ym = 0.5 * (top + max(bot, y_lo))
    q = outline(P0, ym)
    q = V if q is None else q
    rx, rz = 0.5 * np.ptp(q[:, 0]), 0.5 * np.ptp(q[:, 2])
    n_col = int(np.clip(round(rx * rz * 2.4 / (2 * wide * size) ** 2), 1, 6))
    S = []
    for _ in range(300):
        if len(S) >= n_col:
            break
        p = np.array((rs.uniform(-0.85, 0.85) * rx, 0, rs.uniform(-0.85, 0.85) * rz))
        if all(np.linalg.norm(p - s) > 1.1 * wide * size * (1 if len(S) < 3 else 0.75) for s in S):
            S.append(p)
    S = S or [np.zeros(3)]
    cz = max(range(len(S)), key=lambda i: -np.linalg.norm(S[i]))                         # the middle column keeps the whole height
    tilt, out, H = {}, [], top - max(bot, y_lo)
    for i, s in enumerate(S):
        W = []
        for j, r in enumerate(S):                                                         # the walls between the columns, the same plane from both sides
            if i == j:
                continue
            k = (min(i, j), max(i, j))
            if k not in tilt:
                tilt[k] = rs.uniform(-0.13, 0.13)
            n = (r - s) / np.linalg.norm(r - s)
            n = unit((n[0], tilt[k] * (1 if i < j else -1) - n[0] * ax[0] - n[2] * ax[2], n[2]))
            W.append((n, float(n @ (at(ym) + (r + s) / 2))))
        e = np.linalg.norm(s / (max(rx, 0.1), 1, max(rz, 0.1)))
        y1 = top - (0 if i == cz or n_col < 2 else H * steps * rs.uniform(0.15, 1.0) * min(1, 0.4 + e))
        capn = unit(dip * 0.5 + np.array((rs.uniform(-0.26, 0.26), 0.9, rs.uniform(-0.26, 0.26)))) if i != cz else None
        back, y, k, y_end = inset * size * rs.uniform(0, 0.20), y1, 0, min(bot, y_lo) - 1.0
        cut = (capn, float(capn @ (at(y1) + s))) if capn is not None and y1 < top - 0.05 else None
        while y > y_lo and k < 10:
            t = size * rs.uniform(1.6, 4.2)
            yn, nxt = y - t, None
            if yn < y_lo + 0.7 * size:
                yn = y_end
            else:
                n = unit(dip + np.array((rs.uniform(-0.30, 0.30), 0, rs.uniform(-0.30, 0.30))))
                nxt = (n, float(n @ (at(yn) + s)))
            lie = back + inset * size * rs.uniform(0, 0.10)
            pl = [(n, d - (lie if u in side else 0.0)) for u, (n, d) in enumerate(P0)] + [(n, d - gap / 2) for n, d in W]
            if cut:
                pl.append((cut[0], cut[1] - (gap / 2 if k else 0)))
            if nxt:
                pl.append((-nxt[0], -(nxt[1] + gap / 2)))
            c = Cell(pl, 0.0)
            if c.ok(0.25 * size):
                # a big block, or two or three middle ones
                parts = [pl]
                hb = np.ptp(c.V, 0)
                if rs.uniform() < mids and hb.max() > 1.5 * size:
                    a = rs.uniform(0, math.pi)
                    n = unit((math.cos(a), rs.uniform(-0.5, 0.5), math.sin(a))) if hb[1] < 2.2 * size or rs.uniform() < 0.5 else unit(dip + rs.uniform(-0.35, 0.35, 3))
                    m = c.V.mean(0) + (c.V[rs.randint(len(c.V))] - c.V.mean(0)) * rs.uniform(0.0, 0.45)
                    z = float(n @ m)
                    parts = [pl + [(n, z - gap / 2)], pl + [(-n, -z - gap / 2)]]
                    if rs.uniform() < 0.4:
                        w = unit(np.cross(n, UP) + rs.uniform(-0.3, 0.3, 3))
                        z = float(w @ (m + rs.uniform(-0.3, 0.3, 3) * size))
                        j = rs.randint(2)
                        parts = [parts[1 - j], parts[j] + [(w, z - gap / 2)], parts[j] + [(-w, -z - gap / 2)]]
                for u, q in enumerate(parts):
                    if u:
                        z = inset * size * rs.uniform(0, 0.10)
                        q = [(n, d - (z if v in side else 0)) for v, (n, d) in enumerate(q)]
                    c = Cell(q, 0.0)
                    if not c.ok(0.10 * size):
                        continue
                    C, more, plain = c.V, [], len(q)
                    for v in side:
                        more += facets(rs, C, *q[v], size)
                    for v in caps + ([len(P0) + len(W)] if cut else []):
                        more += facets(rs, C, *q[v], size, 0.4)[:2]
                    for _ in range(int(rs.poisson(chips * 2.2))):
                        z = chip(rs, C, size)
                        more += [z] if z else []
                    c = Cell(q + more, wear * size, rs.uniform(0.93, 1.07) * b.tone, rs.randint(tones), 0)
                    c.plain, c.hue = plain, getattr(b, "tint", None)
                    if c.ok(0.05):
                        out.append(c)
            cut, y, k = nxt, yn, k + 1
            if nxt is None:
                break
        # the heart of the column: solid rock right behind the cracks
        w = deep * size
        pl = [(n, d - (back + w + 0.05 * size if u in side else w if u in caps else 0)) for u, (n, d) in enumerate(P0)] + [(n, d + 0.03) for n, d in W]
        if capn is not None and y1 < top - 0.05:
            pl.append((capn, float(capn @ (at(y1) + s)) - w))
        c = Cell(pl, 0.05 * size, 0.90, rs.randint(tones), 2)
        c.hue = getattr(b, "tint", None)
        if c.ok(0.05):
            out.append(c)
    return out


def clefts(rs, blocks, size, n, lo, face=None, least=0.1, wide=(0.22, 0.46), deep=(0.55, 1.1)):
    """two or three real clefts: wedges of air from the top down, narrow and dark at the back. face: only on sides that look this way"""
    out, tall = [], sorted(blocks, key=lambda b: -(b.D[-1] * 0 + max(P[:, 1].max() for _, P in stone.solid(list(zip(b.N, b.D))))))
    for b in (tall * 3)[:n * 3]:
        if len(out) >= n:
            break
        F = [(t, P) for t, P in stone.solid(list(zip(b.N, b.D))) if t >= 0 and abs(b.N[t][1]) < 0.5 and (face is None or b.N[t] @ face > least)]
        if not F:
            continue
        t, P = F[rs.randint(len(F))]
        nn, top = b.N[t], P[:, 1].max()
        g = unit(np.cross(nn, UP))
        a = P @ g
        if np.ptp(a) < 1.2 * size:
            continue
        up = P[P[:, 1] > top - 0.4 * np.ptp(P[:, 1])]
        m = up.mean(0) + g * rs.uniform(-0.28, 0.28) * np.ptp(up @ g)
        y0 = max(P[:, 1].min(), float(lo(m[0], m[2])))
        if any(np.linalg.norm((m - q)[[0, 2]]) < 1.6 * size for q, _ in out):
            continue
        w, dp, lean = rs.uniform(*wide) * size, rs.uniform(*deep) * size, rs.uniform(-0.18, 0.18)
        back = m - nn * dp
        hang = unit(UP + g * lean)                                                         # the way it runs down
        e1 = unit(np.cross(hang, (m + g * w / 2 + nn * 0.2) - back))
        e2 = unit(np.cross((m - g * w / 2 + nn * 0.2) - back, hang))
        end = y0 + (top - y0) * rs.uniform(0.10, 0.50)
        c = Cell([(e1 if e1 @ g > 0 else -e1, float((e1 if e1 @ g > 0 else -e1) @ back)), (e2 if e2 @ g < 0 else -e2, float((e2 if e2 @ g < 0 else -e2) @ back)), (nn, float(nn @ m) + 1.5), (UP, top + 3), (unit((-nn[0] * 0.8, -0.6, -nn[2] * 0.8)), float(unit((-nn[0] * 0.8, -0.6, -nn[2] * 0.8)) @ (m * (1, 0, 1) + UP * end)))], 0.10 * size)
        if c.ok(0.05):
            out.append((m, c))
    return [c for _, c in out]


def splinters(rs, R0, ground, n, size, ctr, reach, ok=None):
    """small sharp blocks: only at the foot, leaning against the rock"""
    out = []
    for _ in range(n * 6):
        if len(out) >= n:
            break
        a = rs.uniform(0, 2 * math.pi)
        d = np.array((math.cos(a), 0, math.sin(a)))
        r = np.arange(reach, 0, -0.15)
        P = ctr + d * r[:, None]
        P[:, 1] = ground(P[:, 0], P[:, 2]) + 0.3
        hit = np.flatnonzero(R0(P) < 0)
        if not len(hit):
            continue
        p, w = P[hit[0]] + d * rs.uniform(-0.1, 0.5) * size, size * rs.uniform(0.16, 0.40)
        if ok is not None and not ok(p):
            continue
        h = size * rs.uniform(0.35, 1.2)
        b = stone.wedge(rs, p[0], p[2], w, p[1] - 3.5, p[1] + h, "point" if rs.uniform() < 0.6 else "step", 4, slope=(5, 16), lean=tuple(-d[[0, 2]] * rs.uniform(0.05, 0.28)), flat=(rs.uniform(0.7, 1.0), rs.uniform(1.0, 1.5)))
        c = Cell(list(zip(b.N, b.D)), 0.05 * size, rs.uniform(0.9, 1.1), rs.randint(4), 1)
        if c.ok(0.05):
            out.append(c)
    return out


class Rock:
    """the volume of many cells, with the number of the cell that is nearest"""

    def __init__(self, cells, lo, hi, vox, holes=(), reach=0.6, seed=1, size=1.8):
        self.cells = cells
        g = self.g = Grid(lo, hi, vox)
        g.D, self.id = np.full(g.n, 9.0, np.float32), np.full(g.n, -1, np.int16)
        ax = [(g.lo[i] + np.arange(g.n[i]) * g.v).astype(np.float32) for i in range(3)]

        def field(c):
            a = [np.searchsorted(ax[i], (c.box[0][i] - reach, c.box[1][i] + reach)) for i in range(3)]
            if any(u >= w for u, w in a):
                return None, None
            s = tuple(slice(u, w) for u, w in a)
            X, Y, Z = ax[0][s[0]][:, None, None], ax[1][s[1]][None, :, None], ax[2][s[2]][None, None, :]
            D, k = None, 0.0
            if c.k > 0:                                                                    # worn: here nearly sharp, there round
                f = np.sin                                                                 # (a cheap noise: waves of three directions)
                w = 1.8 / size
                q = 0.5 + 0.5 * f(X * 2.3 * w + seed) * f(Y * 1.45 * w + 2 * f(Y * 0.6 * w)) * f(Z * 2.1 * w + 1.7) + 0.22 * f(X * 4.9 * w + 1) * f(Z * 4.3 * w + seed) * f(Y * 2.9 * w)
                q = np.clip(q, 0, 1).astype(np.float32)
                k = np.broadcast_to(c.k * (0.45 + 3.4 * q ** 3), g.D[s].shape)
            for n, d in zip(c.N.astype(np.float32), c.D.astype(np.float32)):
                q = n[0] * X + n[1] * Y + n[2] * Z - d
                D = q if D is None else smax(D, q, k) if c.k > 0 else np.maximum(D, q)
            return s, np.broadcast_to(D, g.D[s].shape)
        for ci, c in enumerate(cells):
            s, D = field(c)
            if s is None:
                continue
            m = D < g.D[s]
            g.D[s][m] = D[m]
            self.id[s][m] = ci
        for c in holes:
            s, D = field(c)
            if s is not None:
                X, Y, Z = ax[0][s[0]][:, None, None], ax[1][s[1]][None, :, None], ax[2][s[2]][None, None, :]
                f = np.sin                                                                 # (its walls are broken too: narrow here, wide there)
                g.D[s] = smax(g.D[s], -(D + 0.045 * f(Y * 1.7 + 2 * f(X * 0.7 + Z * 0.9)) + 0.03 * f(Y * 4.1 + X * 2.0)), 0.10)

    def relief(self, size, depth, seed, where=None):
        """a big wall is never one plane: patches of about size x 1.5 size, each tilted its own way and set back a little (only inwards; what looks up keeps its height). where(P) = only there"""
        g = self.g
        D, v = g.D, g.v
        i, j, k = np.nonzero((D > -(depth + 3 * v)) & (D < 3 * v))
        P = (g.lo + np.stack([i, j, k], 1) * v).astype(np.float32)
        if where is not None:
            m = where(P)
            i, j, k, P = i[m], j[m], k[m], P[m]
        a, b = 0.55 + 0.37 * seed, 0.21
        T = np.array(((math.cos(a), 0, math.sin(a)), (0, 1, 0), (-math.sin(a), 0, math.cos(a)))) @ np.array(((math.cos(b), math.sin(b), 0), (-math.sin(b), math.cos(b), 0), (0, 0, 1.0)))
        h = np.array((size, 1.5 * size, size), np.float32)
        q = (P @ T.T.astype(np.float32)) / h
        tab = np.random.RandomState(seed + 77).uniform(-1, 1, (4096, 7)).astype(np.float32)
        base, best, who = np.floor(q).astype(np.int32), np.full(len(q), 99.0, np.float32), np.zeros(len(q), np.int32)
        at = np.zeros_like(q)
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    n = base + np.array((a, b, c), np.int32)
                    t = ((n[:, 0] * 73856093) ^ (n[:, 1] * 19349663) ^ (n[:, 2] * 83492791)) & 4095
                    p = n + 0.5 + 0.46 * tab[t, :3]
                    d = ((p - q) ** 2).sum(1)
                    m = d < best
                    best[m], who[m], at[m] = d[m], t[m], p[m]
        o = depth * (0.42 + 0.30 * tab[who, 6]) + (((q - at) * h) * tab[who, 3:6] * np.array((0.30, 0.20, 0.30), np.float32)).sum(1)
        jj = np.clip(j, 1, g.n[1] - 2)
        up = (D[i, jj + 1, k] - D[i, jj - 1, k]) / (2 * v)
        D[i, j, k] += np.clip(o, 0, depth) * (1 - sst(0.55, 0.80, up))

    def cell(self, P):
        i = np.clip(np.round((np.asarray(P) - self.g.lo) / self.g.v).astype(int), 0, self.g.n - 1)
        return self.id[i[:, 0], i[:, 1], i[:, 2]]


def faces_of(c, r, steps, long, fine=True):
    """one cell -> [(points, normals, worn 0..1)]: flat faces, and round edges of radius r in `steps` steps (0 = sharp) on every edge longer than `long`"""
    N, D = (c.N, c.D) if fine else (c.N[:c.plain], c.D[:c.plain])
    F, n0 = stone.solid(list(zip(N, D))), len(N)
    if any(t < 0 for t, _ in F):
        return []
    if not steps or c.kind == 2:
        return [(P, np.repeat(N[t][None], len(P), 0), 0.0) for t, P in F]
    E = {}
    for t, P in F:
        for i in range(len(P)):
            p, q = P[i], P[(i + 1) % len(P)]
            E.setdefault(tuple(sorted((tuple(np.round(p, 4)), tuple(np.round(q, 4))))), []).append((t, p, q))
    pl, src = list(zip(N, D)), []
    for L in E.values():
        if len(L) != 2:
            continue
        i, j = L[0][0], L[1][0]
        cs = float(np.clip(N[i] @ N[j], -1, 1))
        if cs > 0.93 or np.linalg.norm(L[0][1] - L[0][2]) < long or min(N[i][1], N[j][1]) < -0.75:
            continue
        ax = L[0][1] - (N[i] + N[j]) * r / (1 + cs)
        for s in range(steps):
            m = unit(N[i] * (1 - (s + 0.5) / steps) + N[j] * (s + 0.5) / steps)
            pl.append((m, float(m @ ax) + r)), src.append((i, j))
    G = [(t, P) for t, P in stone.solid(pl) if t >= 0 and stone.area(P) > 2e-4]
    out, A = [], np.array([n for n, _ in pl])
    B = np.array([d for _, d in pl])
    for t, P in G:
        if t < n0:
            out.append((P, np.repeat(N[t][None], len(P), 0), 0.0))
            continue
        i, j = src[t - n0]
        on = np.abs(P @ A.T - B) < 1e-3
        Q = []
        for v, o in zip(P, on):
            Q.append(N[i] if o[i] else N[j] if o[j] else unit(A[o].sum(0)) if o.any() else A[t])
        out.append((P, np.array(Q), 1.0))
    return out


def polygons(cells, ground, bury, r, steps, long, fine=True, eyes=None, keep=None, near2=0.0):
    """the faces of all cells that somebody can see: not deep in the snow, not pressed against a neighbour, not turned away from every place where a lens can be"""
    P_, N_, W_, I_, C_, Q_, k = [], [], [], [], [], [], 0
    for ci, c in enumerate(cells):
        st = steps + 1 if steps == 1 and near2 and eyes is not None and np.linalg.norm(eyes - c.V.mean(0), axis=1).min() < near2 else steps      # (near the lens the round edge gets one step more)
        for P, N, w in faces_of(c, r * (0.6 if c.kind == 1 else 1.0), st, long, fine):
            f = unit(np.cross(P[1] - P[0], P[2] - P[0])) if len(P) == 3 else unit(sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1)))
            Q = np.concatenate([P, P.mean(0)[None]])
            if (Q[:, 1] < ground(Q[:, 0], Q[:, 2]) - bury).all() or (keep is not None and not keep(P)):
                continue
            q = Q * 0.98 + P.mean(0) * 0.02 + f * 0.10
            cov = np.zeros(len(q), bool)
            for cj, o in enumerate(cells):
                if cj != ci and not cov.all():
                    if (o.box[0] > q.max(0)).any() or (o.box[1] < q.min(0)).any():
                        continue
                    cov |= (q @ o.N.T - o.D).max(1) < 0.0
            if cov.all():
                continue
            if eyes is not None and ((eyes - P.mean(0)) @ f).max() < 0:
                continue
            Q_.append(P * 0.72 + P.mean(0) * 0.28 if w == 0 else P)                      # (where its shade is measured: not right in the crack, or the whole face goes dark)
            P_.append(P), N_.append(N), W_.append(np.full(len(P), w)), C_.append(np.full(len(P), ci))
            I_ += [(k, k + i, k + i + 1) for i in range(1, len(P) - 1)]
            k += len(P)
    return np.concatenate(P_), np.concatenate(N_), np.concatenate(W_), np.concatenate(C_), np.array(I_), np.concatenate(Q_)


def corners(P, T, C, limit):
    """one point for each (place, normal, cell): colours of two blocks do not run into each other"""
    V, N, I, src = M.normals(P, T, limit)
    key = I.astype(np.int64) * 100000 + C[:, None]
    u, inv = np.unique(key, return_inverse=True)
    v = (u // 100000).astype(int)
    return V[v], N[v], (u % 100000).astype(int), inv.reshape(-1, 3)


def near_dark(P, N, at, reach):
    o = np.zeros(len(P))
    for r, w in reach:
        o += w * np.clip(1 - at(P + N * r) / r, 0, 1)
    return np.clip(1 - o, 0, 1)


TONES = [hexl(h) for h in ("#6F6A82", "#7D7484", "#646683", "#786B78")]                 # the same rock, four near tones
COOL = hexl("#3A4070")


def paint(R, P, N, cid, A, seed, warm, light, y0, y1, wall=None):
    """dark stone; each block has its own near tone, lighter towards the top; worn places are light (not every edge), clefts cool"""
    c = R.cells
    g = lambda f, d: np.array([getattr(q, f) for q in c] + [d])[cid]
    e = 0.20
    conv = np.clip((R.g.at(P - N * e) + e) / e * 2.4, 0, 1)                             # near an edge the inside is thin
    y = 0.5 + 0.5 * noise(P[:, 0] / 5, P[:, 1] / 1.7, P[:, 2] / 5, seed + 3)
    worn = conv * sst(0.42, 0.80, 0.5 + 0.5 * noise(P[:, 0] / 1.1, P[:, 1] / 1.5, P[:, 2] / 1.1, seed + 41))
    h = np.clip((P[:, 1] - y0) / max(y1 - y0, 1), 0, 1)
    col = np.array(TONES)[g("warm", 0).astype(int)]
    col = lerp(col, ROCK_W, warm * 0.45 * y)
    col = lerp(col, ROCK_L, light * worn * np.clip(0.30 + 0.60 * N[:, 1], 0.06, 0.8))
    col = lerp(col, M.SNOW, 0.26 * sst(0.72, 0.97, N[:, 1]))                            # frost on what looks up
    col = lerp(np.broadcast_to(COOL * 0.62, P.shape), col, 0.16 + 0.84 * A)
    sky = 0.80 + 0.42 * np.clip(N @ stone.SKY * 0.5 + 0.5, 0, 1)
    if wall is not None:                                                                # the planes of a wall part from each other in the shade too: what turns up or to one side is lighter, the rest darker
        along = np.cross(UP, wall)
        along /= np.linalg.norm(along, axis=1, keepdims=True) + 1e-6
        r = np.einsum("ij,ij->i", N - wall, 0.80 * along + 0.60 * UP)
        sky = sky * (1 + 1.05 * np.clip(r, -0.36, 0.40) * sst(0.25, 0.6, np.hypot(wall[:, 0], wall[:, 2])))
    return col * (sky * g("tint", 1.0) * (0.86 + 0.30 * h) * (0.95 + 0.10 * noise(P[:, 0] / 1.9, P[:, 1] / 1.1, P[:, 2] / 1.9, seed)))[:, None]


def pillow(S, P, h, over, sag=0.45, rimh=(0.30, 0.30, 0.95)):
    """snow lies on the places P (n, 3), h metres thick (n): a cushion, thin and round at its rim, hanging 'over' metres over the edge; rimh = (how thick at the rim, from .. to where it grows to its full height). Fills S.D with 0 .. 1"""
    v, n = S.v, S.n
    q = (P - S.lo) / v
    U = Grid(S.lo, S.lo + (S.n - 1) * v, v)
    U.n, U.D = n.copy(), np.zeros(n, np.float32)
    c = np.clip(np.round(q).astype(int), 0, n - 1)
    U.D[c[:, 0], c[:, 1], c[:, 2]] = 1
    U.blur(9)                                                                            # how much snow lies around: thin at the rim, thick in the middle
    a = U.at(P)
    a = np.clip(a / (np.percentile(a, 92) + 1e-6), 0, 1)
    del U
    h = h * (rimh[0] + (1 - rimh[0]) * sst(rimh[1], rimh[2], a)) / v
    F, R = np.zeros(n, np.float32), over / v
    m = int(math.ceil(R))
    x, z = np.floor(q[:, 0]).astype(int), np.floor(q[:, 2]).astype(int)
    for i in range(-m, m + 2):
        for k in range(-m, m + 2):
            X, Z = x + i, z + k
            e = 1 - ((X - q[:, 0]) ** 2 + (Z - q[:, 2]) ** 2) / R ** 2
            o = (e > 0) & (X >= 0) & (X < n[0]) & (Z >= 0) & (Z < n[2])
            if not o.any():
                continue
            e, X, Z = np.sqrt(e[o]), X[o], Z[o]
            top, bot = q[o, 1] + h[o] * e ** 0.8, q[o, 1] - sag * R * e
            for d in range(int(math.floor(-sag * R)) - 1, int(math.ceil(h.max())) + 1):
                Y = np.floor(q[o, 1]).astype(int) + d
                w = np.clip(np.minimum(top, Y + 0.5) - np.maximum(bot, Y - 0.5), 0, 1)
                g = (w > 0) & (Y >= 0) & (Y < n[1])
                np.maximum.at(F, (X[g], Y[g], Z[g]), w[g].astype(np.float32))
    S.D = F
    return S


def snow_on(R, thick, flat=(0.66, 0.90), rim=2, seed=1, over=0.42, less=None, rimh=(0.30, 0.30, 0.95)):
    """thick soft snow on every place that looks up; gaps between two blocks are bridged; it hangs a little over the edge"""
    g = R.g
    v, D, n = g.v, g.D, g.n
    S = Grid(g.lo, g.lo + (g.n - 1) * v, v)
    S.n = g.n.copy()
    i, j, k = np.nonzero((D[:, :-1] <= 0) & (D[:, 1:] > 0))
    a, b = D[i, j, k], D[i, j + 1, k]
    P = g.lo + np.stack([i, j + a / (a - b), k], 1) * v
    N = sum(g.grad(P, e) for e in (1.5, 3.5, 5.5))                                       # (over some width: a crack does not part the snow)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    h = thick * sst(flat[0], flat[1], N[:, 1]) * (0.80 + 0.40 * noise(P[:, 0] / 2.1, P[:, 1] / 3, P[:, 2] / 2.1, seed + 20))
    m = h > 0.25 * thick
    if less is not None:                                                                # (places where it must stay thin)
        h = h * less(P)
    pillow(S, P[m], h[m], over * thick, rimh=rimh)
    S.blur(rim)
    S.D = (0.45 - S.D) * v * 3.0
    return S


def drift(solid, ground, box, high, wide, seed, tris, vox=0.16, deep=0.55, ok=None):
    """the snow the wind has heaped up at the foot of a rock: a soft slope from the ground up to the stone. solid(P) = distance to the rock"""
    x, z = np.arange(box[0], box[1], vox), np.arange(box[2], box[3], vox)
    X, Z = np.meshgrid(x, z, indexing="ij")
    G = ground(X, Z)
    d = solid(np.stack([X, G + 0.5, Z], -1).reshape(-1, 3)).reshape(X.shape)
    q = 0.5 + 0.5 * noise(X / 2.6, 0, Z / 2.6, seed)
    H = high * (0.45 + 0.75 * q) * np.clip(1 - np.clip(d, 0, None) / (wide * (0.65 + 0.6 * q)), 0, 1) ** 1.7
    if ok is not None:
        H = H * ok(X, Z)
    T = G + H - 0.10
    use = (H > 0.012) & (d > -0.55)
    use = use & (G < 1e8)
    if use.sum() < 12:
        return None
    m = np.zeros((len(x) - 1, len(z) - 1), bool)
    m |= use[:-1, :-1] & use[1:, :-1] & use[:-1, 1:] & use[1:, 1:]
    I = np.arange(X.size).reshape(X.shape)
    a, b, c, e = I[:-1, :-1][m], I[1:, :-1][m], I[1:, 1:][m], I[:-1, 1:][m]
    P, F = decimate(np.stack([X, T, Z], -1).reshape(-1, 3).astype(np.float32), np.stack([a, e, c, b], 1), tris)
    F = np.asarray(F)
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    F = np.where((fn[:, 1] < 0)[:, None], F[:, ::-1], F)
    V, N, J, _ = M.normals(P, F, 80)
    return [V, N, snow_paint(V, N, np.clip(0.55 + 0.35 * solid(V + N * 0.5), 0.45, 1)), J]


def icicles(rs, L, col=(M.ICE_L, M.ICE), sides=6):
    """(x, y, z, radius, length): round, a little bent, thick at the root"""
    out = []
    for x, y, z, r, h in L:
        a = np.arange(sides + 1) / sides * 2 * math.pi + rs.uniform(0, 6)
        d = np.stack([np.cos(a), np.zeros(sides + 1), np.sin(a)], 1)
        b = rs.uniform(-0.05, 0.05, 2) * h
        rows = [(0.0, 1.0), (0.10, 0.80), (0.45, 0.46), (0.80, 0.20)]
        P = np.stack([np.array((x + b[0] * t * t, y - h * t, z + b[1] * t * t)) + d * r * q for t, q in rows])
        N = np.stack([d + (0, -0.12, 0)] * len(rows))
        C = np.stack([np.repeat(lerp(col[0][None], col[1][None], np.array([t * 0.9])), sides + 1, 0) for t, _ in rows])
        n, m = len(rows), sides + 1
        I = [f for i in range(n - 1) for j in range(sides) for f in ((i * m + j, i * m + j + 1, (i + 1) * m + j + 1), (i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j))]
        V = np.concatenate([P.reshape(-1, 3), [[x + b[0], y - h, z + b[1]]]])
        N = np.concatenate([N.reshape(-1, 3), [[0, -1.0, 0]]])
        C = np.concatenate([C.reshape(-1, 3), col[1][None]])
        I = np.array(I + [((n - 1) * m + j, (n - 1) * m + j + 1, n * m) for j in range(sides)])
        f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
        I = I[:, ::-1] if np.einsum("ij,ij->i", f, N[I[:, 0]]).sum() < 0 else I
        out.append([V, N / np.linalg.norm(N, axis=1, keepdims=True), C, I])
    return out


def under_ledges(rs, R, P, N, T, n, long=(0.25, 1.3), wide=(0.045, 0.10), ok=None):
    """places for icicles: the lower rim of the snow, where there is air under it and rock close behind"""
    c = P[T].mean(1)
    f = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-9
    m = (f[:, 1] < -0.05) & (R.g.at(c - UP * 0.5) > 0.03) & (R.g.at(c) > 0.02)
    if ok is not None:
        m &= ok(c)
    k = np.flatnonzero(m)
    out, had = [], []
    for i in rs.permutation(k):
        p = c[i]
        if len(out) >= n or any(np.linalg.norm(p - q) < 0.22 for q in had):
            continue
        h = rs.uniform(*long) * (1 if rs.uniform() < 0.7 else 0.5)
        while h > 0.15 and R.g.at((p - UP * h)[None])[0] < 0.04:
            h *= 0.7
        had.append(p)
        out.append((p[0], p[1] + 0.05, p[2], rs.uniform(*wide) * (0.6 + 0.5 * h), h))
    return out


def seen(P, N, eyes, slack=0.0, past=0.0):
    """can some lens look at this place at all (its front side)? past = so far round the edge the stone goes on (the sine of the angle): cut right at the edge one sees the cut close by, like teeth of a saw. Only for what stands near: from far away it keeps far too much"""
    ok = np.zeros(len(P), bool)
    for a in range(0, len(P), 40000):
        p, n = P[a:a + 40000], N[a:a + 40000]
        far = np.sqrt(np.maximum((p * p).sum(1)[:, None] + (eyes * eyes).sum(1)[None] - 2 * p @ eyes.T, 0))
        ok[a:a + 40000] = ((n @ eyes.T) - np.einsum("ij,ij->i", p, n)[:, None] > slack - past * far).any(1)
    return ok


def light_step(g, tris, off, eyes, k=2.0, crumbs=0.6, soft=0):
    """the whole skin made light first, then every face taken out that shows its back to each lens of the run: nobody can look into what is left (cut patch by patch before, it was full of slits)"""
    if soft:                                                                             # (cracks thinner than the grid leave hundreds of little shells in the rock, which no decimation takes away)
        g = copy.copy(g)
        g.D = g.D.copy()
        g.blur(soft)
    for turn in range(3):
        P, T = M.surface(g, int(tris * k), off, crumbs)
        n = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        m = seen(P[T].mean(1), n, eyes, -0.3)
        if m.sum() < 1.2 * tris or turn == 2:
            break
        k *= max(0.4, tris / m.sum())
    u, i = np.unique(T[m], return_inverse=True)
    return P[u], i.reshape(-1, 3)


def rock(blocks, ground, seed, tris, snow_tris, vox=0.12, size=1.0, bury=0.7, dip=(0.22, -0.10), thick=0.6, warm=0.5, light=1.0, ice=0, paint_fn=None, mat="M_ToyStone", fine=True, limit=20, n_clefts=0, face=None, n_splinters=0,
         gap=0.03, chips=1.0, inset=1.0, steps=0.34, wide=1.25, deep=0.115, mids=0.45, snow_ok=None, reach=((0.7, 0.35), (2.2, 0.45)), log=print, solids=(), eyes=None, keep=None, crumbs=2.0, under=None, keep_R=None, flat=(0.66, 0.90), less=None, ice_ok=None, wear=0.10, splinter_ok=None, free=None, relief=0.0, least=0.1, past=0.0, rimh=(0.30, 0.30, 0.95), faces=False, soft=0):
    """today's blocks -> [(material, mesh)]. eyes = all places of the lens (n, 3); fine=False: the lighter one for the middle distance; faces: the near one too is cut face by face (light_step), for pieces whose edges one passes close by; soft = how often the volume is smoothed before (coarse grids)"""
    rs = np.random.RandomState(seed)
    dip = unit((dip[0], 1.0, dip[1]))
    cells, low = [], under or ground                                                   # under(x, z) = the lowest snow there: so deep it is broken into blocks, below it stays plain
    lo1 = lambda x, z: float(np.min(low(np.array([x]), np.array([z])))) - min(bury, 1.0)
    for b in blocks:
        if type(b).__name__ == "Roof":                                                  # a slab that lies across stays whole
            cells += whole(rs, b)
            continue
        cells += split(rs, b, lo1, dip, size * getattr(b, "size", 1.0), gap, chips, inset, steps=steps, wide=wide, deep=deep, mids=mids, wear=wear)
    holes = clefts(np.random.RandomState(seed + 5), blocks, size, n_clefts, lo1, face, least) if n_clefts else []
    if n_splinters and fine:
        at0 = lambda P: np.min([b.at(P) for b in blocks], 0)
        V = np.concatenate([c.V for c in cells])
        cells += splinters(np.random.RandomState(seed + 6), at0, ground, n_splinters, size, np.array((np.median(V[:, 0]), 0, np.median(V[:, 2]))), 0.6 * max(np.ptp(V[:, 0]), np.ptp(V[:, 2])), splinter_ok)
    lo, hi = np.min([c.box[0] for c in cells], 0), np.max([c.box[1] for c in cells], 0)
    X, Z = np.meshgrid(np.linspace(lo[0], hi[0], 24), np.linspace(lo[2], hi[2], 24))
    deep_, lo[1] = lo[1], max(lo[1], float(low(X.ravel(), Z.ravel()).min()) - 1.2)      # (the volume ends just under the snow; below it plain roots, see further down)
    R = Rock(cells, lo - 5 * vox, hi + (5 * vox, thick + 6 * vox, 5 * vox), vox, holes, seed=seed, size=size)
    if relief:
        tiny, big = [b for b in blocks if getattr(b, "small", False)], [b for b in blocks if not getattr(b, "small", False)]
        if tiny and big:                                                                # (the low stones at the foot have planes of their own size)
            at_ = lambda L, P: np.min([b.at(P) for b in L], 0)
            R.relief(0.55 * min(size, 1.6), 0.62 * relief, seed + 3, lambda P: at_(tiny, P) < at_(big, P))
            R.relief(1.12 * min(size, 1.6), relief, seed, lambda P: at_(tiny, P) >= at_(big, P))
        else:
            R.relief(1.12 * min(size, 1.6), relief, seed)
    near = [b.at for b in blocks]

    def wall(P):
        """the way today's plain face looks at this place"""
        f = lambda Q: np.min([a(Q) for a in near], 0)
        n = np.stack([f(P + e) - f(P - e) for e in np.eye(3) * 0.04], 1)
        return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    E = eyes[np.random.RandomState(1).permutation(len(eyes))[:140]] if eyes is not None else None

    def shade(P, N):
        """dark between the big blocks and near the ground, and dark in the cracks"""
        o = np.zeros(len(P))
        for r, w in reach:
            q = P + N * r
            d = (q[:, 1] - ground(q[:, 0], q[:, 2])) * 0.8
            for f in near + list(solids):
                d = np.minimum(d, f(q))
            o += w * np.clip(1 - d / r, 0, 1)
        return np.clip(1 - o, 0, 1) * near_dark(P, N, R.g.at, [(q * min(1.0, max(0.35, size / 1.6)), w) for q, w in ((0.16, 0.40), (0.5, 0.30), (1.3, 0.25))])

    def off0(P):
        o = P[:, 1] < ground(P[:, 0], P[:, 2]) - bury
        return o if keep is None else o | ~np.asarray(keep(P))

    def off(P):
        o = off0(P)
        if E is not None:
            o |= ~seen(P, R.g.grad(P, 1.5), E, -0.25, past)
        return o
    G = R.g
    if soft and fine:                                                                    # (a coarse grid: see light_step)
        G = copy.copy(R.g)
        G.D = R.g.D.copy()
        G.blur(soft)
    P, T = M.surface(G, tris, off, 0.10 if fine else 0.6) if E is None or not (faces or relief and not fine) else light_step(R.g, tris, off0, eyes, 1.5 if fine else 2.0, 0.10 if fine else 0.6, soft if fine else 3)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9
    m = P[T].mean(1)[:, 1] > lo[1] - 4.0 * vox                                            # (not the floor of the volume)
    m &= ~((fn[:, 1] < -0.9) & (P[T].mean(1)[:, 1] < lo[1] + vox))
    T, fn = T[m], fn[m]
    V, N, cid, I = corners(P, T, R.cell(P[T].mean(1) - fn * vox * 0.7), limit)
    A = shade(V, N)
    y0 = float(np.median(ground(V[:, 0], V[:, 2])))
    col = paint(R, V, N, cid, A, seed, warm, light, y0, float(V[:, 1].max()), wall(V) if relief else None) if paint_fn is None else paint_fn(R, V, N, cid, A)
    parts = [[V, N, col, I]]
    if bury > 5 and deep_ < lo[1] - 1:
        for b in blocks:                                                                # the roots of the big blocks: they keep today's depth
            F = stone.solid([(n, d - (0.25 if abs(n[1]) < 0.75 else 0)) for n, d in zip(b.N, b.D)] + [(UP, lo[1] + 1.0)])
            for q, P in F:
                if 0 <= q < len(b.N) and b.N[q][1] > -0.75:
                    parts.append([P, np.repeat(b.N[q][None], len(P), 0), np.repeat((ROCK_D * 0.9)[None], len(P), 0), np.array([(0, i, i + 1) for i in range(1, len(P) - 1)])])
    out = [(mat, stone.tidy(join(parts)))]
    if snow_tris:
        S = snow_on(R, thick, flat, seed=seed, less=less, rimh=rimh)
        P, T = M.surface(S, snow_tris, lambda P: (R.g.at(P) < -0.10) | (P[:, 1] < low(P[:, 0], P[:, 2]) - 0.8) | (~snow_ok(P) if snow_ok else False) | (~seen(P, S.grad(P, 1.5), E, -0.5) if E is not None else False), crumbs if fine else 2 * crumbs)
        if len(T):
            P = P if free is None else free(P)                                           # (free(P): pushes snow out of a space that must stay open)
            V, N, J, _ = M.normals(P, T, 80)
            parts = [[V, N, snow_paint(V, N, 0.30 + 0.70 * near_dark(V, N, R.g.at, ((0.3, 0.4), (0.9, 0.5)))), J]]
            if ice and fine:
                r2 = np.random.RandomState(seed + 9)
                parts += icicles(r2, under_ledges(r2, R, P, None, T, ice, ok=ice_ok))
            out.append(("M_ToySnow", stone.tidy(join(parts))))
    log("  blocks", len(cells), "clefts", len(holes), "grid", R.g.n, "triangles", [len(m[3]) for _, m in out])
    if keep_R is not None:
        keep_R.append(R)
    del R
    gc.collect()
    return out


def curve(A, n, pull=0.42):
    """A (k, ..., 3): points along the first axis -> n points on a soft line through them, spread evenly over the pieces"""
    k = len(A)
    B = np.concatenate([A[:1] * 2 - A[1:2], A, A[-1:] * 2 - A[-2:-1]])
    out = []
    for u in np.linspace(0, k - 1, n):
        i = min(int(u), k - 2)
        t = u - i
        a, b, m0, m1 = B[i + 1], B[i + 2], (B[i + 2] - B[i]) * pull, (B[i + 3] - B[i + 1]) * pull
        out.append((2 * t ** 3 - 3 * t * t + 1) * a + (t ** 3 - 2 * t * t + t) * m0 + (3 * t * t - 2 * t ** 3) * b + (t ** 3 - t * t) * m1)
    return np.array(out)


def thin(m, tris, limit=40):
    """sheet -> fewer triangles where it is flat, its colours kept"""
    P, N, Cc, I = m
    Q, T = decimate(np.asarray(P, np.float32), np.asarray(I), tris)
    T = np.asarray(T)
    near = np.empty(len(Q), int)
    for a in range(0, len(Q), 500):
        near[a:a + 500] = ((Q[a:a + 500, None] - P[None]) ** 2).sum(2).argmin(1)
    f = np.cross(Q[T[:, 1]] - Q[T[:, 0]], Q[T[:, 2]] - Q[T[:, 0]])
    if (np.einsum("ij,ij->i", f, N[near][T].mean(1)) < 0).mean() > 0.5:
        T = T[:, ::-1]
    V, Nn, J, src = M.normals(Q, T, limit)
    return stone.tidy([V, Nn, Cc[near][src], J])
