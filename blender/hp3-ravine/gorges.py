"""The two river gorges (Q4, Q5) and the frozen waterfalls. After Blender F's chasm(): blocks of rock stand along both edges, their tops lie in the slope of the hill, broken ones in front of them.
The falls hang on the wall he flies AT (the far side of the second gorge): there the lens sees them on a phone too; at d -17, across his way, it never would."""
import math
import numpy as np
from rv_lib import C, M, Straight, Block, wedge, stone, noise, sst, lerp, hexl, unit, turn_to, sheet, icicles, tube, parts, bent, tris, points, save, moved, ICE_T, ICE_M, ICE_B

WHITE = hexl("#EAF7FF")


def cut(id):
    return next(c for c in C.C["ground"]["cuts"] if c["id"] == id)


class Gorge:
    """straight space with level heights: y over the line at the middle of the gorge"""

    def __init__(self, id, reach=48):
        self.id, self.S, self.c, self.reach = id, Straight(id), cut(id), reach
        s, c = self.S.s, self.c
        self.y0 = C.y(s)
        self.z0, self.z1, self.fl = c["s0"] - s, c["s1"] - s, c["y"] - self.y0
        self.water = next(v for v in C.C["voids"] if v["id"] == id)["floor"] - self.y0
        b = c["bank"]
        self.near, self.far = self._rim(c["s0"] - 9, c["s0"] - b - 0.05), self._rim(c["s1"] + b + 0.05, c["s1"] + 9)
        self.bank = b

    def _rim(self, s0, s1):
        ss, xs = np.linspace(s0, s1, 14), np.arange(-self.reach - 14, self.reach + 15, 1.0)
        H = np.array([[C.ground(float(s), -float(x) or 1e-3) - self.y0 for x in xs] for s in ss])

        def f(x, z):
            a = np.clip((np.asarray(z, float) + self.S.s - s0) / (ss[1] - ss[0]), 0, len(ss) - 1.001)
            b = np.clip(np.asarray(x, float) - xs[0], 0, len(xs) - 1.001)
            a, b = np.broadcast_arrays(a, b)
            i, j = a.astype(int), b.astype(int)
            u, v = a - i, b - j
            return (H[i, j] * (1 - v) + H[i, j + 1] * v) * (1 - u) + (H[i + 1, j] * (1 - v) + H[i + 1, j + 1] * v) * u
        return f

    def ground(self, x, z):
        z = np.asarray(z, float)
        return np.where(z < self.z0 - self.bank * 0.5, self.near(x, z), np.where(z > self.z1 + self.bank * 0.5, self.far(x, z), self.fl))

    def walls(self, seed, free=(), step=5.2, row2=0.75, low=()):
        """free: [x0, x1] on the far wall where a fall hangs (the blocks there stand back)"""
        rs, B = np.random.RandomState(seed), []
        for sd, zw, rim in ((-1, self.z0, self.near), (1, self.z1, self.far)):
            x = -self.reach
            while x < self.reach:
                ax = abs(x)
                w = (step + 0.15 * max(0, ax - 12)) * rs.uniform(0.72, 1.30)
                x += w / 2
                G = lambda a, b: float(rim(np.array([a]), np.array([b]))[0])
                zr = zw + sd * (self.bank + 0.1)
                top, H = G(x, zr), G(x, zr) - self.fl
                cap = ((G(x + 1.5, zr) - G(x - 1.5, zr)) / 3, (G(x, zr + sd * 2.0) - top) / 2.0 * sd)
                r, lift = w * 0.60, 0.0
                if ax > 11:
                    lift, cap = 0.25 * abs(cap[0]) * r, (0.28 * cap[0], cap[1])
                q = dict(sides=5, slope=(2, 9), turn=math.pi / 2 * -sd + rs.uniform(-0.45, 0.45), flat=(1.0, 2.25 / r + 0.05), edge=0.20, snow=0.85, light=0.95, small=ax > 27)
                back = 0.55 if sd > 0 and any(a < x < b for a, b in free) else 0.0
                B.append(wedge(rs, x, zw + sd * (rs.uniform(0.85, 1.30) + back), r, self.fl - 1.5, top + lift - (0.20 if ax < 11 else rs.uniform(-0.3, 1.4)), "step", cap=cap, **q))
                if rs.uniform() < row2 and ax < 32 and not back and not (sd < 0 and ax < 5):
                    for lo, hi, out in ((0.42, 0.80, (0.7, 1.3)), (0.14, 0.42, (1.5, 2.6))):       # what has broken off stands in front, in steps down to the ice
                        if rs.uniform() < 0.72:
                            B.append(wedge(rs, x + rs.uniform(-0.35, 0.35) * w, zw - sd * rs.uniform(*out), r * rs.uniform(0.42, 0.72), self.fl - 1.5, self.fl + H * rs.uniform(lo, hi), "step" if rs.uniform() < 0.7 else "point", **{**q, "slope": (3, 13), "flat": (1.0, 0.85), "snow": 1.1, "small": q["small"] or hi < 0.5}))
                x += w / 2
        return B

    def rims(self, fine=True):
        """a strip of snow behind the blocks of both edges: closes the slits between the blocks and the hill of the code"""
        out = []
        xs = np.linspace(-34, 34, 24 if fine else 12)
        for sd, zw, rim in ((-1, self.z0, self.near), (1, self.z1, self.far)):
            P = np.empty((len(xs), 3, 3))
            for i, x in enumerate(xs):
                for j, e in enumerate((0.55, 2.2, 4.6)):
                    P[i, j] = (x, float(rim(np.array([x]), np.array([zw + sd * max(e, self.bank + 0.15)]))[0]) - (0.14 if abs(x) < 4.5 else 0.0) + (-0.25 if j == 2 else 0.12), zw + sd * e)
            out.append(sheet(P, np.broadcast_to(M.SNOW, P.shape).copy(), (0, 1, 0)))
        return M.join(out)

    def floes(self, seed, n, reach=21, fine=True):
        """the river is broken ice: thick plates that have ridden up on each other, black water between them"""
        rs, out = np.random.RandomState(seed), []
        for k in range(n):
            x, z, r = rs.uniform(-1, 1) * reach, rs.uniform(self.z0 + 2.2, self.z1 - 2.2), rs.uniform(1.0, 2.5)
            up, tip = rs.uniform(0.04, 0.20), rs.uniform(-0.07, 0.07, 2)
            if k < n * 0.4:                                                          # the shelf along both banks
                z, r = (self.z0 + 1.5 if k % 2 else self.z1 - 1.5) + rs.uniform(-0.3, 0.3), rs.uniform(1.9, 3.4)
            elif k % 4 == 0:                                                         # one that stands on its edge
                r, up, tip = rs.uniform(1.5, 2.4), 0.40, rs.choice((-1, 1), 2) * rs.uniform(0.35, 0.75, 2)
            m = int(rs.choice((5, 6, 7)))
            a = np.arange(m) / m * 2 * math.pi + rs.uniform(-0.35, 0.35, m)
            q = np.stack([np.cos(a) * r * rs.uniform(0.75, 1.15, m), np.zeros(m), np.sin(a) * r * rs.uniform(0.6, 1.0, m)], 1)
            t = unit(np.array((-tip[0], 1, -tip[1])))
            tilt = lambda P: P + np.array((0, 1.0, 0)) * (P[:, :1] * tip[0] + P[:, 2:] * tip[1])
            side, th = unit(q), rs.uniform(0.35, 0.6)
            o = np.array((x, self.water + 0.05 + up, z))
            if not fine:
                V = np.concatenate([o + tilt(q * 0.96) - (0, th, 0), o + tilt(q)])
                N = unit(np.concatenate([side - (0, 0.2, 0), side * 0.35 + (0, 1.0, 0)]))
                K = np.concatenate([np.repeat(lerp(ICE_B[None], ICE_M, [0.45]), m, 0), np.repeat(M.SNOW[None], m, 0)])
                out.append(turn_to([V, N, K, np.array([f for b in range(m) for f in ((b, m + b, m + (b + 1) % m), (b, m + (b + 1) % m, (b + 1) % m))] + [(m, m + b, m + b + 1) for b in range(1, m - 1)])], None))
                continue
            V = np.concatenate([o + tilt(q * 0.96) - (0, th, 0), o + tilt(q), o + tilt(q * 0.84) + (0, 0.10, 0), [o + (0, 0.12, 0)]])
            N = unit(np.concatenate([side - (0, 0.2, 0), side * 0.7 + (0, 0.6, 0), np.repeat(t[None], m, 0), t[None]]))
            K = np.concatenate([np.repeat(lerp(ICE_B[None], ICE_M, [0.45]), m, 0), np.repeat(ICE_T[None], m, 0), np.repeat(M.SNOW[None], m, 0), M.SNOW[None]])
            I = [f for a0 in (0, m) for b in range(m) for f in ((a0 + b, a0 + m + b, a0 + m + (b + 1) % m), (a0 + b, a0 + m + (b + 1) % m, a0 + (b + 1) % m))] + [(2 * m + b, 3 * m, 2 * m + (b + 1) % m) for b in range(m)]
            out.append(turn_to([V, N, K, np.array(I)], None))
        return M.join(out)


def fall(rs, x0, x1, y0, top, z, fine=True, col=1.25, throw=1.0):
    """a waterfall that has frozen: columns grown together, two steps where it bulges, a broad foot. It hangs on a wall that looks towards -z; top(x) = the edge it comes over"""
    L, xs, x = [], [], x0
    while x < x1 - 0.3:
        w = rs.choice((0.55, 0.8, 1.15, 1.7), p=(0.25, 0.3, 0.27, 0.18)) * rs.uniform(0.85, 1.15) * col
        xs.append((x, min(w, x1 - x)))
        x += w * 0.94
    U = []
    for i, (a, w) in enumerate(xs):                                                  # crease, two on the round side, crease
        U += [(a, 0.0, i, 0), (a + 0.28 * w, 0.88, i, 1), (a + 0.70 * w, 0.92, i, 1)] if fine else [(a, 0.0, i, 0), (a + 0.5 * w, 1.0, i, 1)]
    U.append((xs[-1][0] + xs[-1][1], 0.0, len(xs) - 1, 0))
    V = [0.0, 0.05, 0.20, 0.38, 0.46, 0.66, 0.80, 0.93, 1.0, 1.06] if fine else [0.0, 0.10, 0.45, 0.80, 1.0, 1.06]
    P, K = np.empty((len(V), len(U), 3)), np.empty((len(V), len(U), 3))
    ph, len_ = rs.uniform(0, 6, len(xs)), rs.uniform(-0.05, 0.05, len(xs))
    mid = (x0 + x1) / 2
    for i, v in enumerate(V):
        for j, (u, b, c, ridge) in enumerate(U):
            w, t = xs[c][1], top(u)
            vv = min(1.0, max(0.0, v + (len_[c] if 0.1 < v < 0.9 else 0)))
            y = y0 + (t - y0) * min(v, 1.0)
            out = 0.35 + 1.5 * throw * (1 - vv) ** 2.6 + 1.05 * throw * math.exp(-((vv - 0.42 - 0.05 * math.sin(c * 2.1)) / 0.09) ** 2) + 0.75 * throw * math.exp(-((vv - 0.78 - 0.04 * math.sin(c * 1.7)) / 0.08) ** 2)
            out += b * w * (0.62 + 0.20 * math.sin(ph[c] + v * 9)) + rs.uniform(-0.05, 0.05)
            edge = min(1.0, (u - x0) / 1.2 + 0.12, (x1 - u) / 1.2 + 0.12)                 # thin at both sides
            out *= 0.25 + 0.75 * edge
            if j in (0, len(U) - 1):
                out = -1.1                                                             # both sides grow into the rock
            xx = mid + (u - mid) * (1.12 - 0.22 * min(v, 1.0))
            if v >= 0.99:
                out = 0.30 if v < 1.03 else -1.9
                y = t + (0.16 if v < 1.03 else 0.0)
            P[i, j] = (xx, y, z - out)
            q = 0.5 + 0.5 * noise(np.array(u * 1.7), v * 9.0, seed=8)
            K[i, j] = lerp(ICE_B[None], ICE_M, [0.30 + 0.38 * v])[0] if not ridge else lerp(lerp(ICE_M[None], ICE_T, [0.05 + 0.55 * v + 0.30 * (q - 0.5)]), WHITE, [0.22 * v * v + 0.25 * (q - 0.5)])[0]
            if v > 0.97:
                K[i, j] = M.SNOW
    L.append(sheet(P, K, (0, 0.2, -1)))
    if fine:
        ic = []
        for k in range(int((x1 - x0) * 1.9)):                                         # curtains of icicles from the edge and from both steps
            u = rs.uniform(x0 + 0.4, x1 - 0.4)
            v, o = ((0.97, 0.85), (0.80, 1.35), (0.43, 1.75))[int(rs.choice(3, p=(0.4, 0.3, 0.3)))]
            h = (top(u) - y0) * v
            ic.append((mid + (u - mid) * 0.98, y0 + h, z - o * (0.55 + 0.45 * throw) - rs.uniform(0, 0.25), rs.uniform(0.10, 0.24), h * rs.uniform(0.18, 0.40)))
        L += icicles(ic, 5)
    return L


def river(id, seed, falls=(), n=22, extra=None):
    g = Gorge(id)
    B = g.walls(seed, [(a - 0.5, b + 0.5) for a, b in falls])
    if extra:
        B += extra(np.random.RandomState(seed + 70), g)
    nodes = []
    for e, fine in (("", True), ("_LOD1", False)):
        L = stone.build([b for b in B if fine or not b.small], g.ground, 0.5, seed, fine=fine, snow_h=0.5, warm=0.40)
        L = parts(*L, ("M_ToySnow", g.rims(fine)), ("M_ToyPearl", g.floes(seed + 5, n, fine=fine)))
        nodes.append(dict(name=id + e, mesh=bent(g.S, [(a, up(m, g)) for a, m in L], False)))
        print(id + e, [(a, len(m[3])) for a, m in nodes[-1]["mesh"]], tris(nodes[-1]["mesh"]), flush=True)
    P = points(nodes[0]["mesh"])
    from rv_lib import asked
    asked(g.S, P[np.abs(P[:, 0]) < 14], g.S.s - 14, g.S.s + 14)
    nearp = P[(np.abs(P[:, 0]) < 9)]
    print(id, "blocks", len(B), "floor", round(g.fl, 2), "water", round(g.water, 2), "highest over the line within 9 m", round(float(nearp[:, 1].max()), 2), flush=True)
    return g, nodes


def up(m, g):
    return m


def make(out):
    g, nodes = river("river-1", 9, n=24)
    save(out, "river-1", nodes)
    F = ((7.2, 14.6), (-12.6, -3.6), (-21.5, -16.0))                                  # x: + = his left. The big one is where the lens looks when he flies (d 3.6 .. 12.6)
    g, nodes = river("river-2", 14, F, 26)
    save(out, "river-2", nodes)
    # the falls hang on the far wall, in the frame of the set `ice-fall` (448, -17, looks at the course)
    I, fr = Straight("ice-fall"), []
    for e, fine in (("", True), ("_LOD1", False)):
        rs, L = np.random.RandomState(21), []
        for x0, x1 in F:
            top = lambda x: float(g.far(np.array([x]), np.array([g.z1 + g.bank + 0.4]))[0]) + 0.05
            L += fall(rs, x0, x1, g.water - 0.2, top, g.z1 - 0.95, fine, 1.25, 1.0 if x0 > -15 else 0.7)
        m = [q[0] + (0, g.y0 - I.p.y, 0) for q in L]
        L = [[a, *q[1:]] for a, q in zip(m, L)]
        fr.append(dict(name="ice-fall" + e, mesh=bent(I, parts(*[("M_ToyShiny", q) for q in L]), False)))
        print("ice-fall" + e, tris(fr[-1]["mesh"]), flush=True)
    save(out, "ice-fall", fr)
    last(out)


def last(out):
    """the deep gorge on his right after the tunnel (s 562 .. 618): broken rim, a wall of crags on the other side. The avalanche runs down between them (d 5 .. 21 stays free).
    The run bends here, so everything is placed point by point in the plain frame of the piece (d 38 lies beyond the middle of the bend)"""
    S, nodes = Straight("gorge"), []
    rs, B, y0 = np.random.RandomState(33), [], S.p.y
    A = np.array([(*S.p.loc(float(a), float(d), C.ground(float(a), float(d))), d) for d in np.arange(4, 82, 2.0) for a in np.arange(540, 640, 2.0)])

    def gr(x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        k = ((A[:, 0] - x.reshape(-1, 1)) ** 2 + (A[:, 2] - z.reshape(-1, 1)) ** 2).argmin(1)
        return A[k, 1].reshape(x.shape)
    q = dict(sides=5, slope=(2, 10), snow=1.3)
    for a, d, r, top in ((563, 58, 6.0, 1), (572, 52, 6.6, 7), (580.5, 57, 7.0, 13), (589, 53, 6.2, 6), (597, 58, 6.8, 9.5), (606, 54, 6.2, 3), (614, 60, 6.0, 0)):
        x, _, z = S.p.loc(float(a), float(d), y0)
        t, g = C.y(float(a)) - y0 + top, float(gr(x, z))
        B.append(wedge(rs, x, z, r, g - 6, t, "step", edge=0.5, **q))
        for k in (-1, 1):                                                            # its shoulders, in steps
            x, _, z = S.p.loc(float(a + k * r * rs.uniform(0.6, 0.9)), float(d - r * rs.uniform(0.35, 0.8)), y0)
            B.append(wedge(rs, x, z, r * rs.uniform(0.45, 0.62), g - 8, t - rs.uniform(5, 14), "step", edge=0.4, small=k > 0, **q))
    for a, d, r, h in ((565, 24.5, 2.0, 1.6), (572.5, 26.5, 2.6, 2.4), (579, 24.6, 1.7, 1.2), (586, 27.5, 2.8, 2.6), (594, 25.5, 2.0, 1.8), (602, 27, 2.4, 1.6)):
        x, _, z = S.p.loc(float(a), float(d), y0)
        g = float(gr(x, z))
        B.append(wedge(rs, x, z, r, g - 5, g + h, "step", 5, slope=(2, 9), snow=1.0, edge=0.25))
    for e, fine in (("", True), ("_LOD1", False)):
        L = stone.build([b for b in B if fine or not b.small], gr, 0.8, 33, fine=fine, snow_h=0.8, warm=0.35)
        nodes.append(dict(name="gorge" + e, mesh=L))
        print("gorge" + e, tris(L), flush=True)
    save(out, "gorge", nodes)
