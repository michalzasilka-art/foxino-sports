"""The falls: a sheet of water over every edge of the four gaps (Fall), and the gorge under jump 3 (Gorge): pool, rocks, foam. Origins: Fall = the edge of the river, +y = the way it
falls; Gorge = the middle of the gap (u MID), y = along, z 0 = the river."""
from aq_lib import *

WIDE, DEEP = 10.35, 16.8                                           # half the width of the river at the edges, the drop (Michal's falls)
POOL = -6.3                                                        # the pool's water under jump 3
HALF = GAPS[2]                                                     # half the gap


def fall(deep=DEEP, end='#D9F6FF'):
    nx, nz = ((26, 9), (12, 6), (5, 4))[Q.l]
    wob = lambda q: 0.13 * math.sin(q * 1.7 + 0.6) + 0.10 * math.sin(q * 3.9 + 2) + 0.05 * math.sin(q * 7.3)

    def f(u, v):                                                   # u across -1 .. 1, v 0 (river) .. 1 (bottom)
        q = u * WIDE
        k = deep * (0.05 * v + 0.95 * max(0.0, v) ** 1.7)
        o = 1.05 * (1 - math.exp(-k * 1.9)) + 0.34 * (1 - math.exp(-k * 0.22))
        amp = sstep(0.05, 1.8, k) * (1 - 0.6 * abs(u) ** 6)
        return V3((q, -0.05 + o + wob(q) * amp * (0.0 if Q.l > 1 else 1.0), 0.015 - k + 0.20 * math.exp(-k * 3) * 0))

    def col(u, v, p, n):
        z = -p.z
        c = grad([(0, '#35B9E2'), (0.25, '#8FEDEC'), (0.7, '#4FC8E8'), (3.0, '#58CBEA'), (6.0, '#9BE4F5'), (deep, end)], z)
        s = 0.5 + 0.5 * math.sin(p.x * 1.7 + 2.2)
        return T.mix(c, grad([(0, '#1C94CC')], 0), 0.35 * (1 - s) * sstep(0.3, 1.5, z) * (1 - sstep(4, 9, z)))
    U = [-1 + 2 * i / nx for i in range(nx + 1)]
    Vv = [i / nz for i in range(nz + 1)]
    g = sheet(f, U, Vv, col, 'M_AqFall')
    if g.N[len(g.N) // 2].y < 0:
        g = sheet(f, U, Vv, col, 'M_AqFall', flip=True)
    return g


class Boulder:
    """a rounded wet rock: s = its size (x, y, z), it stands with its middle in the water; moss = how far down the green cap comes (degrees from the top, 0 = none)"""
    def __init__(self, s, seed, turn=0.0, lean=(0, 0)):
        r = random.Random(seed * 13 + 5)
        self.h, self.turn, self.lean = V3(s) / 2, math.radians(turn), lean
        self.p = r.uniform(2.3, 3.0)                               # (between an egg and a box)
        self.cut = []
        for i in range(7):                                         # broad flat sides, softly rounded where they meet
            a, z = math.tau * (i + r.uniform(0, 0.6)) / 6, r.uniform(-0.1, 0.55)
            d = V3((math.cos(a), math.sin(a), z)).normalized() if i < 6 else V3((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), 1)).normalized()
            self.cut.append((d, r.uniform(0.74, 0.90)))
        self.w = [(V3((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized() * r.uniform(1.6, 2.6), r.uniform(0, 6), 0.035) for _ in range(3)]

    def at(self, d):
        d = V3(d).normalized()
        q = d * (abs(d.x) ** self.p + abs(d.y) ** self.p + abs(d.z) ** self.p) ** (-1 / self.p)
        for n, h in self.cut:
            o = q.dot(n) - h
            if o > -0.12:                                          # (a soft corner of 12 %)
                k = (o + 0.12) ** 2 / 0.48 if o < 0.12 else o
                q -= n * k * 0.92
        q *= 1 + sum(a * math.sin(w.dot(q) + f) for w, f, a in self.w)
        z = q.z * self.h.z
        q = V3((q.x * self.h.x * (1 - 0.12 * q.z), q.y * self.h.y * (1 - 0.12 * q.z), z))
        q.x += self.lean[0] * z
        q.y += self.lean[1] * z
        c, s = math.cos(self.turn), math.sin(self.turn)
        return V3((q.x * c - q.y * s, q.x * s + q.y * c, q.z))

    def normal(self, d):
        d = V3(d).normalized()
        a = d.cross(V3((0, 0, 1)) if abs(d.z) < 0.9 else V3((1, 0, 0))).normalized() * 0.03
        b = d.cross(a).normalized() * 0.03
        n = (self.at(d + a) - self.at(d - a)).cross(self.at(d + b) - self.at(d - b)).normalized()
        return n if n.dot(self.at(d)) > 0 else -n


def boulder(s, seed, at, turn=0.0, moss=0, lean=(0, 0), ramp='wet', f=None, foam=0.0, low=-0.45, side=0):
    """at = where the water meets it; foam = thickness of the foam ring at its foot; what is deeper than `low` is left away"""
    B, at = Boulder(s, seed, turn, lean), V3(at)
    f = f or (4, 2, 2)[Q.l]
    P, F = T.geodesic(f)
    pts = [B.at(p) for p in P]
    top = max(p.z for p in pts)
    dirs = lambda a, b: V3((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)))
    drape = lambda b: top * (1 - moss / 100 * (1 + 0.30 * math.sin(2 * b + seed) + 0.24 * math.sin(5 * b + seed * 1.7)))       # how low the moss hangs there
    if moss and Q.l < 2:                                           # (under the moss the rock is a little smaller, so it never comes through)
        for i, d in enumerate(P):
            if pts[i].z > drape(math.atan2(d.y, d.x)) + 0.04 * top:
                pts[i] = pts[i] - B.normal(d) * ((0.07 + 0.045 * min(s)) if Q.l == 0 else (0.10 + 0.085 * min(s)))
    keep = [t for t in F if max(pts[i].z for i in t) > low]
    used = {i: None for t in keep for i in t}
    g = Geo()
    for i in used:
        used[i] = g.v(pts[i] + at, B.normal(P[i]))
    for t in keep:
        g.tri(*(used[i] for i in t))
    k = random.Random(seed)
    tone = k.uniform(-0.06, 0.06)

    def fn(p, n, h, d):
        z = (p.z - at.z) / top
        wet = 1 - sstep(0.05, 0.42, z)                             # (dark where the spray keeps it wet)
        return ramp, clamp(0.36 + 0.34 * n.z + 0.30 * z - 0.20 * wet + tone), max(d * 0.8, 0.25 * wet)
    g.look(ramp, ao=0.8, mat='M_AqWet', fn=fn)
    if moss and Q.l < 2:
        m, seg, rings = Geo(), (18, 9)[Q.l], (3, 2)[Q.l]
        rim = []
        for j in range(seg):                                       # the angle at which the rock's side is as low as the moss hangs
            b, lo, hi = math.tau * j / seg, 0.1, 1.45
            for _ in range(12):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if B.at(dirs(mid, b)).z > drape(b) else (lo, mid)
            rim.append(lo)
        th = 0.05 + 0.028 * min(s)
        c = m.v(B.at((0, 0, 1)) + at + V3((0, 0, th)), B.normal((0.001, 0, 1)))
        last = None
        for q in range(1, rings + 2):
            row = []
            for j in range(seg):
                b, e = math.tau * j / seg, min(1.0, q / rings)
                d = dirs(rim[j] * e, b)
                n = B.normal(d)
                out = th * (1 - 0.42 * e ** 4) if q <= rings else -0.05
                nn = n if q < rings else (n + (dirs(rim[j] + 0.4, b) - dirs(rim[j], b)).normalized() * (0.8 if q == rings else 1.6)).normalized()
                row.append(m.v(B.at(d) + at + n * out, nn))
            if last is None:
                m.fan(c, row)
            else:
                m.strip(last, row)
            last = row
        g.add(same_way(m).look('mossy', ao=0.5, fn=lambda p, n, h, d: ('mossy', clamp(0.40 + 0.46 * n.z), d * 0.5)))
    if foam:
        n = 36
        ring = []
        for i in range(n + 1):
            a = math.tau * i / n
            lo, hi = -1.2, 0.8                                     # the outline where the rock leaves the water
            for _ in range(14):
                mid = (lo + hi) / 2
                if B.at((math.cos(a) * math.cos(mid), math.sin(a) * math.cos(mid), math.sin(mid))).z < 0.05:
                    lo = mid
                else:
                    hi = mid
            p = B.at((math.cos(a) * math.cos(hi), math.sin(a) * math.cos(hi), math.sin(hi)))
            ring.append(V3((p.x * 1.03, p.y * 1.03, 0.02)) + at)
        if side:                                                   # (a rock of the wall: foam only where the pool is, side = +1 / -1 where it stands)
            q = [(p.x - at.x) * side < 1.0 for p in ring[:-1]]
            i = next(i for i in range(n) if q[i] and not q[i - 1])
            ring = [ring[(i + j) % n] for j in range(next(j for j in range(n) if not q[(i + j) % n]))]
        g.add(foam_rope(ring, foam * (1, 1.4, 1.4)[Q.l], 1.35 if side else 0.95 if foam > 0.25 else 0.7, seed=seed, sides=(5, 4, 3)[Q.l], step=(2, 1, 1)[Q.l], water=at.z))
    return g


def gorge():
    g = Geo()
    # the pool: a sheet of water between the two islands, white where the falls hit it
    nx, ny = ((14, 12), (8, 6), (4, 4))[Q.l]

    def f(u, v):
        return V3((u * 11.2, v * (HALF - 0.2), POOL))

    def col(u, v, p, n):
        d = HALF - 1.5 - abs(p.y)
        c = grad([(-1, '#FFFFFF'), (0.2, '#E9FBFF'), (1.4, '#8FE6F0'), (3.0, '#2FB6DC'), (6.0, '#1487C6')], d)
        return T.mix(c, grad([(0, '#7FE3EC')], 0), 0.6 * sstep(8.2, 10.5, abs(p.x)))
    g.add(sheet(f, [-1 + 2 * i / nx for i in range(nx + 1)], [-1 + 2 * i / ny for i in range(ny + 1)], col, 'M_AqPool'))
    if g.N[0].z < 0:
        g.N = [-n for n in g.N]
        g.F = [(a, c, b) for a, b, c in g.F]
    # the falls end in heaps of foam
    for s, r in ((1, 0.78), (-1, 0.62)):                           # (two strings of lumps, the lower one further out)
        wob = lambda x, a, f: a * math.sin(x * f + s * 2) + a * 0.6 * math.sin(x * f * 2.3)
        for dy, rr, size, sd in ((1.45, r, 1.5, 5), (2.15, r * 0.55, 1.2, 8)):
            g.add(foam_rope([(-10.3 + 20.6 * j / 60, s * (HALF - dy - wob(j / 3, 0.16, 1.1)), POOL + (0.10 if rr > 0.5 else 0.0)) for j in range(61)], rr, size, seed=sd + s, sides=(8, 5, 4)[Q.l], step=(3, 2, 1)[Q.l], water=POOL))
    # big round rocks in the pool, under him: two in front of the far fall, small ones between
    for i, (x, y, sx, sy, sz, tn, ms) in enumerate((
            (-4.5, 4.9, 4.4, 3.6, 8.8, 20, 34), (4.7, 4.6, 4.0, 3.5, 7.4, -35, 38), (1.5, 5.6, 2.3, 2.0, 4.4, 60, 40), (-1.7, 6.6, 1.5, 1.4, 1.7, 10, 0),
            (-6.9, 1.2, 3.2, 2.8, 3.9, 80, 42), (0.6, 0.9, 2.5, 2.1, 2.3, 45, 0), (6.9, -0.6, 3.4, 2.9, 4.2, 15, 38), (-2.9, -2.6, 2.7, 2.3, 2.7, 130, 0))):
        g.add(boulder((sx, sy, sz), 31 + i, (x, y, POOL), tn, moss=ms, foam=0.27 if sx > 2 else 0.2, ramp='wet2' if i in (1, 4) else 'wet', f=(4 if sx > 3 else 3, 2, 1)[Q.l]))
    # the sides of the gorge: a wall of the same rocks, green on top; it holds the pool between the two islands
    for i, (x, y, sx, sy, sz, tn, ms) in enumerate((
            (13.6, -7.4, 6.4, 6.6, 17.0, 25, 26), (13.2, -2.4, 6.0, 7.2, 12.4, -20, 32), (13.9, 2.8, 6.8, 7.2, 15.0, 50, 27), (13.6, 7.5, 6.4, 6.6, 19.4, 10, 24),
            (-13.5, -7.2, 6.2, 6.6, 15.4, 10, 27), (-14.0, -2.2, 7.0, 7.2, 18.6, 65, 24), (-13.2, 2.8, 6.2, 7.2, 12.0, -30, 32), (-13.7, 7.4, 6.6, 6.6, 16.6, 40, 26))):
        g.add(boulder((sx, sy, sz), 51 + i, (x, y, POOL), tn, moss=ms, foam=0.32 if Q.l < 1 else 0, ramp='wet2' if i % 3 == 1 else 'wet', f=(3, 2, 1)[Q.l], low=-1.6, side=1 if x > 0 else -1))
    return turned(g)


# soft spray where the falls hit the pool: [x = his left, y, z = along, how big]
MIST = [[round(x, 1), round(POOL + 0.7 + 0.5 * math.sin(x * 2.1), 2), round(HALF - 2.5 - 0.5 * math.sin(x * 1.3), 1), round(2.4 + 0.7 * math.sin(x * 3.7), 2)] for x in (-9, -6.4, -3.9, -1.3, 1.3, 3.9, 6.4, 9)]
MIST += [[x, POOL + 0.5, -HALF + 2.6, 2.2] for x in (-7.5, -2.5, 2.5, 7.5)]
EDGE = [(55.15, 0), (75.65, 1), (175.45, 0), (194.05, 1), (336.75, 0), (356.05, 1), (454.38, 0), (477.98, 1)]
PIECES = {
    'Fall': (lambda: turned(fall()), 3, dict(reach=0.3, ground=False), [dict(u=u, turn=math.pi * k) for u, k in EDGE], dict(detail=[30, 60], hide=120)),
    'Gorge': (gorge, 3, dict(reach=1.2, ground=False), [dict(u=K.new(K.mid[2]))], dict(detail=[14, 60], detailLow=[0, 42], mist=MIST)),
}
