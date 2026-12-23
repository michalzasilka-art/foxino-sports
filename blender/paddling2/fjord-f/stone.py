"""(From the Halfpipe's mountain, Blender F and D, with the fjord's colours.) Rock as broad wedges: every block is a convex solid cut from planes. Its edges are cut a second time (the worn, lighter edge) and shade round, the big planes stay calm.
So a tower of 900 triangles has clean planes, a few sharp light edges and thick snow on its steps, and no facets. Axes: x left, y up, z the way he rides."""
import math
import numpy as np
from vol import noise, sst
from vol import hexl
ROCK, ROCK_D, ROCK_W, ROCK_L = (hexl(h) for h in ("#7485C0", "#30376A", "#8A90C6", "#C9D3F4"))          # (the fjord: Coder 1's rock, a little deeper, so that it stands in front of his slopes)
SNOW, SNOW_A, WET = hexl("#F4F8FE"), hexl("#BFD2EE"), hexl("#232A58")


def lerp(a, b, t):
    return a + (b - a) * np.clip(np.asarray(t, np.float32), 0, 1)[:, None]


def snow_paint(P, N, A):
    return lerp(np.broadcast_to(SNOW_A, P.shape), SNOW, np.clip(A, 0, 1) ** 0.8)


def join(parts):
    k, out = 0, [[], [], [], []]
    for P, N, C, I in parts:
        for L, a in zip(out, (P, N, C, np.asarray(I).reshape(-1, 3) + k)):
            L.append(a)
        k += len(P)
    return [np.concatenate(L) for L in out]


def clip(faces, n, d, tag):
    """faces: [(tag, points)], keep the side n.p <= d and close it"""
    out, rim = [], []
    for t, P in faces:
        s = P @ n - d
        Q = []
        for i in range(len(P)):
            a, b, u, v = P[i], P[(i + 1) % len(P)], s[i], s[(i + 1) % len(P)]
            if u <= 1e-9:
                Q.append(a)
            if (u < -1e-9 and v > 1e-9) or (u > 1e-9 and v < -1e-9):
                c = a + (b - a) * (u / (u - v))
                Q.append(c), rim.append(c)
            elif abs(u) <= 1e-9:
                rim.append(a)
        if len(Q) >= 3:
            out.append((t, np.array(Q)))
    if len(rim) >= 3:
        R = np.array(rim)
        R = R[np.sort(np.unique(np.round(R, 5), axis=0, return_index=True)[1])]
        if len(R) >= 3:
            c, a = R.mean(0), np.cross(n, (0.3, 0.9, 0.31))
            a /= np.linalg.norm(a)
            b = np.cross(n, a)
            out.append((tag, R[np.argsort(np.arctan2((R - c) @ b, (R - c) @ a))]))
    return out


def solid(planes):
    B, f = 3000.0, []                                                                      # (the fjord is 720 m long)
    for ax in range(3):
        for sg in (-1, 1):
            n = np.zeros(3)
            n[ax] = sg
            a, b = np.eye(3)[(ax + 1) % 3] * B, np.eye(3)[(ax + 2) % 3] * B
            q = [n * B + a + b, n * B - a + b, n * B - a - b, n * B + a - b]
            f.append((-1, np.array(q if sg > 0 else q[::-1])))
    for i, (n, d) in enumerate(planes):
        f = clip(f, n, d, i)
    return [(t, P) for t, P in f if len(P) >= 3]


def area(P):
    return np.linalg.norm(sum(np.cross(P[i] - P[0], P[i + 1] - P[0]) for i in range(1, len(P) - 1))) / 2


class Block:
    """planes = [(outward normal, distance)]"""

    def __init__(self, planes, edge=0.14, snow=0.0, tone=1.0, light=1.0, small=False):
        self.planes = [(np.asarray(n, float) / np.linalg.norm(n), float(d) / np.linalg.norm(n)) for n, d in planes]
        self.edge, self.snow, self.tone, self.light, self.small = edge, snow, tone, light, small
        self.N, self.D = np.array([n for n, _ in self.planes]), np.array([d for _, d in self.planes])

    def at(self, P):
        return (np.asarray(P) @ self.N.T - self.D).max(1)

    def cut(self):
        """-> main faces and worn edges: [(plane or None, points, normals)]"""
        F = solid(self.planes)
        if self.edge <= 0:
            return [(t, P, np.repeat(self.N[t][None], len(P), 0)) for t, P in F if t >= 0]
        E = {}
        for t, P in F:
            for i in range(len(P)):
                k = tuple(sorted((tuple(np.round(P[i], 4)), tuple(np.round(P[(i + 1) % len(P)], 4)))))
                E.setdefault(k, []).append((t, P[i], P[(i + 1) % len(P)]))
        pl, src = list(self.planes), []
        for k, L in E.items():
            if len(L) != 2 or L[0][0] < 0 or L[1][0] < 0:
                continue
            i, j = L[0][0], L[1][0]
            c = float(self.N[i] @ self.N[j])
            th = math.acos(max(-1, min(1, c)))
            if th < 0.40 or np.linalg.norm(L[0][1] - L[0][2]) < 0.35 or min(self.N[i][1], self.N[j][1]) < -0.7:
                continue
            m = self.N[i] + self.N[j]
            m /= np.linalg.norm(m)
            pl.append((m, float(max(m @ L[0][1], m @ L[0][2])) - self.edge / (2 * math.tan(th / 2))))
            src.append((i, j))
        out, n0 = [], len(self.planes)
        for t, P in solid(pl):
            if t < 0 or area(P) < 1e-4:
                continue
            if t < n0:
                out.append((t, P, np.repeat(self.N[t][None], len(P), 0)))
            else:
                i, j = src[t - n0]
                a, b = np.abs(P @ self.N[i] - self.D[i]), np.abs(P @ self.N[j] - self.D[j])
                out.append((None, P, np.where((a < b)[:, None], self.N[i], self.N[j])))
        return out


def wedge(rs, x, z, r, y0, y1, top="step", sides=5, slope=(3, 10), lean=(0.0, 0.0), turn=None, flat=(1.0, 1.0), tilt=None, cap=None, **k):
    """a block that stands at x, z from y0 to y1, about r wide at the foot of its top. lean = metres sideways per metre up, flat = stretched along x, z"""
    a0, pl = rs.uniform(0, 6.28) if turn is None else turn, []
    ax = np.array((lean[0], 1.0, lean[1]))
    ct = np.array((x, 0, z)) + ax * y1 - np.array((0, 0, 0))
    ct = np.array((x + lean[0] * (y1 - y0), y1, z + lean[1] * (y1 - y0)))
    for i in range(sides):
        a = a0 + 2 * math.pi * i / sides + rs.uniform(-0.30, 0.30) * 5 / sides
        h = np.array((math.cos(a) / flat[0], 0, math.sin(a) / flat[1]))
        l = np.linalg.norm(h)
        b = math.tan(math.radians(rs.uniform(*slope)))
        n = np.array((h[0] / l, b, h[2] / l))
        n[1] -= (n[0] * lean[0] + n[2] * lean[1])                                  # (the axis leans: the sides follow it)
        pl.append((n, n @ ct + r * rs.uniform(0.78, 1.12) / l))
    if top == "step":
        a, t = rs.uniform(0, 6.28), rs.uniform(0.04, 0.22) if tilt is None else tilt
        n = np.array((t * math.cos(a), 1, t * math.sin(a))) if cap is None else np.array((-cap[0], 1, -cap[1]))
        pl.append((n, n @ ct))
    else:                                                                          # a point: two or three steep planes
        a = rs.uniform(0, 6.28) if tilt is None else tilt
        for i in range(2):
            t = rs.uniform(1.0, 2.2) if i else rs.uniform(0.5, 1.1)
            n = np.array((t * math.cos(a), 1, t * math.sin(a)))
            pl.append((n, n @ (ct + np.array((0, rs.uniform(0, 0.6), 0)))))
            a += rs.uniform(1.7, 3.0)
    pl.append((np.array((0, -1.0, 0)), -y0))
    return Block(pl, **k)


def pillow(P, n, h, rs, fine=True):
    """thick soft snow on a level face: it hangs a little over the edge"""
    c = P.mean(0)
    w = np.linalg.norm(P - c, axis=1)
    if w.min() < 0.25:
        return None
    m, up = len(P), np.asarray(n, float)
    h = min(h, 0.45 * w.min())
    side = (P - c) / w[:, None]
    rings = [(P + side * 0.10 - up * 0.16, 0.15), (P + side * 0.07 + up * 0.45 * h, 0.75), (P - side * np.minimum(0.45 * h + 0.10, 0.4 * w)[:, None] + up * h, 1.0)] if fine else [(P + side * 0.08 - up * 0.10, 0.4), (P - side * 0.10 + up * h, 1.0)]
    V, N, I = [], [], []
    for q, (R, u) in enumerate(rings):
        V.append(R), N.append(side * (1.15 - u) + n * u + up * 0.1)
    V.append((c + up * h * (1.10 + 0.25 * rs.uniform()))[None]), N.append(n[None])
    for q in range(len(rings) - 1):
        for i in range(m):
            a, b = q * m + i, q * m + (i + 1) % m
            I += [(a, b, b + m), (a, b + m, a + m)]
    k = (len(rings) - 1) * m
    I += [(k + i, k + (i + 1) % m, k + m) for i in range(m)]
    V, N, I = np.concatenate(V), np.concatenate(N), np.array(I)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    f = np.cross(V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]])
    if (np.einsum("ij,ij->i", f, N[I[:, 0]])).sum() < 0:
        I = I[:, ::-1]
    return V, N, I


SKY = np.array((0.16, 0.90, -0.40)) / np.linalg.norm((0.16, 0.90, -0.40))             # open sky and the snow round it: a soft difference between planes that is right in every light


def build(blocks, ground=None, bury=0.8, seed=1, warm=0.5, light=1.0, fine=True, ao_k=1.0, solids=(), bed=2.2, keep=None, snow_h=0.5, paint=None, mat="M_ToyStone", wet=None):
    """blocks -> one mesh (P, N, C, I). ground(x, z): what is deeper under it than `bury` is left out, also what is hidden in other blocks"""
    rs = np.random.RandomState(seed)
    stone_, bags = mat, {mat: [], "M_ToySnow": [], "M_ToyShiny": []}

    def hidden(P, me):
        Q = np.concatenate([P, P.mean(0)[None]])
        if ground is not None and (Q[:, 1] < ground(Q[:, 0], Q[:, 2]) - bury).all():
            return True
        return any(b is not me and (b.at(Q) < -0.015).all() for b in blocks)

    def peeps(P, me):
        """does enough of this flat top show? (no tip of a cap that comes out of another rock)"""
        c = P.mean(0)
        Q = np.concatenate([c + (P + (np.roll(P, -1, 0) - P) * t - c) * k for k in (0.3, 0.65, 0.97) for t in (0, 0.5)])
        d = np.min([o.at(Q) for o in blocks if o is not me] or [np.ones(len(Q))], 0)
        if ground is not None:
            d = np.minimum(d, Q[:, 1] - ground(Q[:, 0], Q[:, 2]))
        return (d > 0).mean() > 0.3

    def dark(P, N, me):
        o = np.zeros(len(P))
        for r, w in ((0.7, 0.45), (2.2, 0.55)):
            q = P + N * r
            d = np.full(len(P), 1e9)
            for b in blocks:
                if b is not me:
                    d = np.minimum(d, b.at(q))
            if ground is not None:
                d = np.minimum(d, (q[:, 1] - ground(q[:, 0], q[:, 2])) * 0.8)
            for f in solids:
                d = np.minimum(d, f(q))
            o += w * np.clip(1 - d / r, 0, 1)
        return np.clip(1 - ao_k * o, 0, 1)

    def add(P, N, Cc, I, mat=None):
        bags[mat or stone_].append((P, N, Cc, np.asarray(I)))
    for b in blocks:
        tone = b.tone * rs.uniform(0.90, 1.12)
        line = None if wet is None else (rs.uniform(-0.09, 0.09), rs.uniform(-0.09, 0.09), wet * rs.uniform(0.75, 1.3), b)
        if line:
            q = np.concatenate([p for _, p in solid(b.planes)]).mean(0)
            line = (line[0], line[1], line[2] - line[0] * q[0] - line[1] * q[2])
        edge, b.edge = b.edge, b.edge if fine and not b.small else 0
        faces = b.cut()
        b.edge = edge
        for t, P, N in faces:
            if (t is not None and b.N[t][1] < -0.75) or hidden(P, b) or (keep is not None and not keep(P)):
                continue
            A = dark(P, N, b)
            sky = 0.80 + 0.42 * np.clip(N @ SKY * 0.5 + 0.5, 0, 1)
            y = 0.5 + 0.5 * noise(P[:, 0] / 5, P[:, 1] / bed, P[:, 2] / 5, seed + 3)
            c = lerp(np.broadcast_to(ROCK, P.shape), ROCK_W, warm * y)
            if t is None:                                                             # the worn edge: light on top, nothing special underneath
                c = lerp(c, ROCK_L, light * b.light * np.clip(0.42 + 0.75 * N[:, 1], 0.12, 1) * (0.7 + 0.5 * y))
            c = lerp(np.broadcast_to(ROCK_D, P.shape), c, 0.10 + 0.90 * A) * (sky * tone * (0.92 + 0.16 * noise(P[:, 0] / 1.9, P[:, 1] / 1.1, P[:, 2] / 1.9, seed)))[:, None]
            if paint is not None:
                c = paint(P, N, c, A, t is None) * getattr(b, "tint", 1.0)
            for low, Q in ((False, [P, N, c]),) if wet is None else under(P, N, c, line):          # (wet: up to its own water line every rock is dark and shiny)
                if len(Q[0]) >= 3:
                    add(Q[0], Q[1], lerp(np.broadcast_to(WET, Q[0].shape), Q[2], 0.16 + 0.18 * np.clip(Q[0][:, 1] / 1.2, 0, 1)) if low else Q[2], [(0, i, i + 1) for i in range(1, len(Q[0]) - 1)], "M_ToyShiny" if low else None)
            if t is not None and b.snow > 0 and b.N[t][1] > 0.66 and area(P) > 0.5:
                s = pillow(P, b.N[t], b.snow * snow_h * rs.uniform(0.8, 1.25), rs, fine and not b.small and not getattr(b, "plain", False))
                if s is not None and peeps(P, b):
                    V, Nn, I = s
                    if ground is None or (V[:, 1] < ground(V[:, 0], V[:, 2])).mean() < 0.4:
                        I = np.array([f for f in I if not any((o is not b and (o.at(V[f]) < -0.02).all()) for o in blocks)])
                        if len(I):
                            add(V, Nn, snow_paint(V, Nn, 0.35 + 0.65 * dark(V, Nn, b)), I, "M_ToySnow")
    return [(m, tidy(join(L))) for m, L in bags.items() if L]


def under(P, N, c, line):
    """cuts one flat face along the water line y = a x + b z + h -> (True, the part below), (False, the part above)"""
    f = P[:, 1] - line[0] * P[:, 0] - line[1] * P[:, 2] - line[2]
    out = ([], [])
    for i in range(len(P)):
        j = (i + 1) % len(P)
        for k in (0, 1):
            if (f[i] <= 0) if k == 0 else (f[i] >= 0):
                out[k].append((P[i], N[i], c[i]))
            if f[i] * f[j] < 0:
                t = f[i] / (f[i] - f[j])
                n = N[i] + (N[j] - N[i]) * t
                out[k].append((P[i] + (P[j] - P[i]) * t, n / max(np.linalg.norm(n), 1e-9), c[i] + (c[j] - c[i]) * t))
    return [(k == 0, [np.array(v) for v in zip(*o)] if len(o) >= 3 else [[], [], []]) for k, o in enumerate(out)]


def tidy(m):
    """no unused points, no empty faces"""
    P, N, Cc, I = m
    u, i = np.unique(I, return_inverse=True)
    I = i.reshape(-1, 3)
    P, N, Cc = P[u], N[u], Cc[u]
    ok = np.linalg.norm(np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]), axis=1) > 2e-5
    return [P.astype(np.float32), N.astype(np.float32), np.clip(Cc, 0, 1).astype(np.float32), I[ok]]


def spire(rs, x, z, r, y0, H, levels=3, lean=(0, 0), top="point", shrink=0.80, sides=5, snow=1.0, first=0.42, **k):
    """blocks on blocks, each a little smaller and turned: ledges between them carry snow"""
    out, y, cx, cz = [], y0, x, z
    hs = np.array([first] + [(1 - first) / max(1, levels - 1)] * (levels - 1)) if levels > 1 else np.array([1.0])
    for i, h in enumerate(hs):
        y1 = y0 + (H - y0) * float(hs[:i + 1].sum())
        last = i == levels - 1
        out.append(wedge(rs, cx, cz, r, y - (max(1.2, 0.5 * r) if i else 0),      # (deep enough in the one below: its top leans)
                          y1 + (rs.uniform(-0.5, 0.5) if not last else 0), top if last else "step", sides, lean=lean, snow=snow, **k))
        g = r * (1 - shrink) * 0.75
        a = rs.uniform(0, 6.28)
        cx, cz = cx + lean[0] * (y1 - y) + g * math.cos(a), cz + lean[1] * (y1 - y) + g * math.sin(a)
        r, y = r * shrink, y1
    return out
