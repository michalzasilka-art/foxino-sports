"""The one-off places of Toy Trail, parts 1 and 2 (lane C): the hollow tree he rides through, the stumps and the fallen trunk he jumps
over, the roots under the drop, the old fat tree.
   blender -b --factory-startup -P toy_sets.py -- <folder with mtb_course.py and COURSE.json> <out folder>

A piece ON the trail (d = 0) stands with its origin on the middle of the trail at its s, the ride going towards the game's +Z (Blender -y);
turn it by the heading of the trail, nothing else: the slope of the trail is built in
(read from COURSE.json: build again when the course changes). The old tree looks at the trail like every plant."""
import json
import math
import os
import random
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toy_forest as K
import toy_fun as FUN
from toy_lib import Geo, V3, balls, export, lathe, sstep, to_object, tris, tube
from mathutils.geometry import tessellate_polygon

LIMIT = {"forest_hollow_log_01": (2500, 1100, 260), "forest_stumps_jump_01": (700, 300, 90), "forest_trunk_01": (700, 300, 90),
         "forest_root_drop_01": (700, 300, 90), "forest_old_tree_01": (1000, 450, 130), "forest_valley_fence_01": (300, 172, 32)}


def pad(n, two=True, wob=0.10, tu=0.0):
    """a flat cushion of moss, radius 1, height 1, with a soft wavy edge"""
    m = lathe([(1.0, 0.0), (0.84, 0.62), (0.40, 0.95), (0.0, 1.0)] if two else [(1.0, 0.0), (0.66, 0.85), (0.0, 1.0)], n)
    return m.deform(lambda q: (lambda w: (q.x * w, q.y * w, q.z))(1 + wob * math.cos(3 * math.atan2(q.y, q.x) + tu)))


MOSS = lambda q, nn, h, d: ("moss", 0.42 + 0.50 * max(0.0, nn.z), 0.0)


def shelf(r, n):
    """a mushroom that grows out of the bark like a little shelf (its back half is in the wood)"""
    m = lathe([(r * 0.55, -0.10 * r), (r, 0.10 * r), (r * 0.62, 0.42 * r), (0.0, 0.52 * r)], n)
    return m.look("cream", ao=0.3, fn=lambda p, nn, h, d: ("cap", 0.75, d) if nn.z > 0.1 else ("cream", 0.35, d))


# ------------------------------------------------------------------ the hollow tree
LOG_SLOPE = 0.0856                                            # the trail falls 1.2 m over its 14 m (read_course sets the real number)
RI, RO, AX, HALF = 3.12, 3.92, 1.75, 7.0
KNOTS = ((-43 + 266 * 8 / 24, 1.3, 0.50), (-43 + 266 * 16 / 24, -3.0, 0.44))   # angle (a column of the net), place along y, radius


def hollow(l):
    g = Geo()
    rnd = random.Random(4)
    at = lambda R, a, y: V3((R * math.cos(math.radians(a)), y, AX + R * math.sin(math.radians(a))))
    wob = lambda a, y: 0.05 * math.cos(math.radians(3 * a + 40)) + 0.04 * math.sin(math.radians(2 * a) + y * 0.45)

    def shell(R, a0, a1, nu, rows, sign, look):
        """the bent wall, with a round hole wherever a knot is (only close by)"""
        s = Geo()
        U = [a0 + (a1 - a0) * i / nu for i in range(nu + 1)]
        w = lambda a, y: at(R + sign * 0 + (wob(a, y) if sign > 0 else 0.5 * abs(wob(a, y))), a, y)
        nor = lambda a: V3((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * sign
        ids = [[s.v(w(a, y), nor(a)) for a in U] for y in rows]
        skip = set()
        if l == 0:
            for ka, ky, kr in KNOTS:
                i = min(range(nu + 1), key=lambda q: abs(U[q] - ka))
                j = max(q for q in range(len(rows)) if rows[q] > ky)
                skip |= {(i - 1, j), (i, j)}
                outer = [ids[j][i - 1], ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i], ids[j + 1][i - 1]]
                ring = []
                for q in range(10):
                    t = math.tau * q / 10
                    a, y = ka + math.degrees(kr * math.cos(t) / R), ky + kr * 1.15 * math.sin(t)
                    ring.append(s.v(w(a, y), nor(a)))
                flat = lambda q: V3((math.radians(ang[q]) * R, s.V[q].y, 0))
                ang = {q: math.degrees(math.atan2(s.V[q].z - AX, s.V[q].x)) for q in outer + ring}
                loop = outer + ring
                for t in tessellate_polygon([[flat(q) for q in outer], [flat(q) for q in ring]]):
                    s.tri(*(loop[q] for q in t))
        for j in range(len(rows) - 1):
            for i in range(nu):
                if (i, j) not in skip:
                    s.quad(ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])
        return s.look("bark", ao=0.0, fn=look)

    lit = lambda p: max([math.exp(-((p - at(RI, ka, ky)).length / 1.15) ** 2) for ka, ky, kr in KNOTS] + [0.55 * math.exp(-((p - at(RI, 180 - ka, ky - 2.0)).length / 1.5) ** 2) for ka, ky, kr in KNOTS])

    def inside(p, n, h, d):                                   # warm light wood; a little deeper in the middle, bright round the knot holes
        a = math.degrees(math.atan2(p.z - AX, p.x))
        deep = math.sin(math.pi * min(1, max(0, (HALF - p.y) / (2 * HALF))))
        grain = 0.05 * math.sin(a * 0.9) + 0.04 * math.sin(p.y * 1.7)
        return "wood", 1.02 - 0.30 * deep + grain + 0.5 * lit(p), 0.0

    def bark(p, n, h, d):
        a = math.degrees(math.atan2(p.z - AX, p.x))
        return "bark", 0.50 + 0.40 * max(0.0, n.z) + 0.10 * math.sin(a * 0.62), 0.20 * sstep(0.9, -0.2, p.z)
    nu, rows = (24, 14, 8)[l], ([HALF - 0.16, 4.2, 2.6, 0.0, -1.8, -4.2, -HALF], [HALF - 0.16, 2.3, -2.3, -HALF], [HALF, -HALF])[l]
    g.add(shell(RI, -43, 223, nu, rows, -1, inside))
    g.add(shell(RO, -43, 223, nu, ([HALF - 0.16, 4.2, 2.6, 0.0, -1.8, -4.2, -HALF], [HALF - 0.16, 0, -HALF], [HALF, -HALF])[l], 1, bark))
    # the cut end he sees: a light ring with a soft edge
    e = Geo()
    A = [-43 + 266 * i / nu for i in range(nu + 1)]
    prof = [(RI, HALF - 0.16, -1, 0.25), (RI + 0.12, HALF, -0.35, 1), (RI + 0.30, HALF + 0.03, 0, 1), (RO - 0.23, HALF + 0.03, 0, 1), (RO - 0.20, HALF + 0.03, 0.1, 1), (RO - 0.06, HALF - 0.02, 0.5, 0.8), (RO, HALF - 0.16, 1, 0.25)] if l == 0 else \
        [(RI, HALF - 0.16, -0.6, 1), (RO - 0.24, HALF + 0.02, 0, 1), (RO - 0.20, HALF + 0.02, 0.2, 1), (RO, HALF - 0.16, 0.6, 1)] if l == 1 else [(RI, HALF, -0.2, 1), (RO, HALF, 0.2, 1)]
    P_ = []
    for k, (R, y, nr, ny) in enumerate(prof):
        P_.append([e.v(at(R + (0.5 * abs(wob(a, y)) if R == RI else wob(a, y) if R == RO else 0), a, y), V3((nr * math.cos(math.radians(a)), ny, nr * math.sin(math.radians(a))))) for a in A])
    for a, b in zip(P_, P_[1:]):
        e.strip(a, b, closed=False)
    def cut(p, n, h, d):                                      # light wood with one darker year ring, then the bark
        r = (V3((p.x, 0, p.z - AX)).length - RI) / (RO - RI)
        if r > 0.74:
            return "bark", 0.72 + 0.2 * n.z, 0.0
        return "sand", 0.92 - (0.30 if 0.3 < r < 0.45 else 0.0), 0.0
    g.add(e.look("sand", ao=0.0, fn=cut))
    b = Geo()                                                 # the far end: one flat ring
    if l < 2:
        P_ = [[b.v(at(R, a, -HALF), (0, -1, 0)) for a in A[::2]] for R in (RI, RO)]
        b.strip(P_[0], P_[1], closed=False)
        g.add(b.look("sand", h=0.6, ao=0.0))
    for ka, ky, kr in KNOTS:                                  # the walls of the knot holes and their thick round lips
        if l == 0:
            t = Geo()
            c = V3((math.cos(math.radians(ka)), 0, math.sin(math.radians(ka))))
            u, w = V3((-c.z, 0, c.x)), V3((0, 1, 0))
            ring = []
            for R, k, no in ((RI + 0.05, 1.42, (0.7, -0.7)), (RI - 0.06, 1.18, (0.1, -1)), (RI - 0.01, 0.96, (-0.8, -0.5)), (RO + 0.06, 1.0, (-1, 0))):
                ring.append([t.v(V3((0, ky, AX)) + c * R + (u * math.cos(q * math.tau / 10) + w * 1.15 * math.sin(q * math.tau / 10)) * kr * k,
                                 (u * math.cos(q * math.tau / 10) + w * math.sin(q * math.tau / 10)) * no[0] + c * no[1]) for q in range(10)])
            for a, bb in zip(ring, ring[1:]):
                t.strip(a, bb)
            g.add(t.look("log", ao=0.0, fn=lambda p, n, h, d: ("sand", 0.95, 0.0)))
        elif l == 1:                                          # (farther away the holes are light spots)
            t = Geo()
            c = V3((math.cos(math.radians(ka)), 0, math.sin(math.radians(ka))))
            u, w = V3((-c.z, 0, c.x)), V3((0, 1, 0))
            t.fan(t.v(V3((0, ky, AX)) + c * (RI - 0.07), -c), [t.v(V3((0, ky, AX)) + c * (RI + 0.03) + (u * math.cos(q * math.tau / 8) + w * 1.15 * math.sin(q * math.tau / 8)) * kr, -c) for q in range(8)])
            g.add(t.look("cream", h=1.0, ao=0.0))
    # thick round roots round the end he rides into: they grow out of the rim, away from the opening, and all curl the same way
    for i, a in enumerate((-20, 12, 40, 66, 92, 118, 146, 174, 202)):
        a += rnd.uniform(-4, 4)
        k = (0.95, 1.05, 0.90, 1.12, 0.85, 1.08, 0.92, 1.05, 0.95)[i]
        pts = [(3.62, 6.35, 0), (4.05, 6.78, 1), (4.52, 6.98, 4.5), (4.60 + 0.33 * k, 7.04, 10.5), (4.62 + 0.60 * k, 7.00, 17.5), (4.62 + 0.70 * k, 6.90, 25.5)]
        rad = [0.40, 0.50, 0.46, 0.39, 0.32, 0.24]
        if l:
            q = (0, 1, 3, 4, 5) if l == 1 else (0, 3, 5)
            pts, rad = [pts[j] for j in q], [rad[j] for j in q]
        r = tube([at(R, a + tw, y) for R, y, tw in pts], [x * (0.8 + 0.2 * k) for x in rad], (8, 5, 4)[l], dome=False)
        n_ = (8, 5, 4)[l]
        tip, prev = at(pts[-1][0], a + pts[-1][2], pts[-1][1]), at(pts[-2][0], a + pts[-2][2], pts[-2][1])
        t = (tip - prev).normalized()
        r.fan(r.v(tip + t * rad[-1] * 0.7, t), list(range(len(r.V) - n_ - 1, len(r.V) - 1)))
        g.add(r.look("bark", ao=0.30 if l == 0 else 0.0, fn=lambda p, n, h, d: ("bark", 0.62 + 0.30 * n.z + 0.16 * max(0.0, n.y), d * 0.6)))
    # moss over the top edge, hanging down a little in front; two more cushions behind it
    for a0, da, y0, dy, th, hang in ((101, 34, 6.05, 1.15, 0.17, True), (38, 17, 6.25, 0.95, 0.14, True), (70, 26, 2.0, 1.9, 0.15, False), (118, 24, -1.6, 2.2, 0.15, False))[:(4, 3, 1)[l]]:
        m = pad((16, 9, 6)[l], l == 0, 0.13, a0)

        def lay(q, a0=a0, da=da, y0=y0, dy=dy, th=th, hang=hang):
            a, y = a0 + da * q.x, y0 + dy * q.y
            R = RO + 0.05 + th * q.z + wob(a, y) - ((0.04, 0.06, 0.22)[l] if q.z < 0.01 else 0)
            over = max(0.0, y - (HALF - 0.05)) if hang else 0.0
            if over:                                          # (past the edge it turns down in front of the ring)
                R, y = R - over * 1.9, HALF + 0.03 + 0.07 + th * q.z * 0.7
            return at(R, a, y)
        m.V = [lay(q) for q in m.V]
        N = [V3((0, 0, 0)) for _ in m.V]                      # (new normals from the new shape: outwards, or forwards where it hangs)
        for f in m.F:
            x = (m.V[f[1]] - m.V[f[0]]).cross(m.V[f[2]] - m.V[f[0]])
            c = (m.V[f[0]] + m.V[f[1]] + m.V[f[2]]) / 3
            if x.dot(V3((c.x, 0.0, c.z - AX)).normalized() + V3((0, 1.4 if c.y > HALF + 0.02 else 0.0, 0))) < 0:
                x = -x
            for q in f:
                N[q] += x
        m.N = [x.normalized() for x in N]
        F, m.F, m.mat = m.F, [], []
        for f in F:
            m.tri(*f)
        g.add(m.look("moss", ao=0.0, fn=lambda q, nn, h, d: ("moss", 0.50 + 0.38 * max(0.0, nn.z) + 0.10 * max(0.0, nn.y), 0.0)))
    if l < 2:                                                 # shelf mushrooms on the ring, right of him
        for a, y, r in ((163, 0.05, 0.34), (170, 0.05, 0.26), (156, 0.05, 0.22))[:3 if l == 0 else 2]:
            g.add(shelf(r, (9, 6)[l]).move(at(RI + 0.44, a, HALF + y * 0)))
    g.cull(lambda c, n: c.z > -0.42)
    return g.deform(lambda p: (p.x, p.y, p.z + LOG_SLOPE * p.y))


# ------------------------------------------------------------------ over the stumps
STUMP_SLOPE = 0.087


def big_stump(r, h, n, l, seed=0, at=(0, 0, 0)):
    g = Geo()
    at = V3(at)
    side = lathe([(r * 1.24, -0.25), (r * 1.09, 0.16)] + ([(r * 1.0, 0.45)] if n > 8 else []) + [(r * 0.97, h - 0.07), (r * 0.90, h)] if l == 0 else [(r * 1.28, -0.2), (r * 1.0, 0.35), (r * 0.94, h)] if l == 1 else [(r * 1.15, -0.2), (r * 0.94, h)], n, phase=seed)
    side.deform(lambda p: (lambda w: (p.x * w, p.y * w, p.z))(1 + 0.12 * sstep(0.55, 0.0, p.z) * math.cos(4 * math.atan2(p.y, p.x) + seed)))
    side.look("bark", ao=0.8, fn=lambda p, nn, hh, d: (lambda q: ("bark", 0.34 + 0.42 * q.z / h + 0.10 * math.cos(n / 2 * (math.atan2(q.y, q.x) - seed)), d) if q.z < h - 0.03 else ("sand", 0.85, 0.0))(p - at))
    g.add(side)
    top = Geo()
    R = ([r * 0.90, r * 0.60, r * 0.30] if n > 8 else [r * 0.90, r * 0.50], [r * 0.94, r * 0.45], [r * 0.94])[l]
    rings = [[top.v((q * math.cos(seed + math.tau * k / n), q * math.sin(seed + math.tau * k / n), h + 0.012 * i), (0, 0, 1)) for k in range(n)] for i, q in enumerate(R)]
    for a, b in zip(rings, rings[1:]):
        top.strip(a, b)
    top.fan(top.v((0, 0, h + 0.03), (0, 0, 1)), rings[-1])
    g.add(top.look("sand", ao=0.0, fn=lambda p, nn, hh, d: (lambda q: ("sand", 0.92 if q > r * 0.75 or 0.1 * r < q < r * 0.4 else 0.52, 0.0))(math.hypot(p.x - at.x, p.y - at.y))))
    return g.move(at)


def stumps(l):
    g = Geo()
    for i, (x, ds, r, h) in enumerate(((0.95, -2.35, 0.82, 1.35), (-0.98, -1.55, 0.92, 1.70), (0.80, 0.35, 0.98, 1.55), (-0.95, 1.30, 0.66, 1.05), (0.55, 2.55, 0.60, 0.80))):
        n = ((11, 11, 11, 8, 8), (8, 8, 8, 6, 6), (5, 5, 5, 4, 4))[l][i]
        g.add(big_stump(r, h, n, l, seed=i * 1.3, at=(x, -ds, -STUMP_SLOPE * ds)))
    if l == 0:
        g.add(K.mushrooms(1).move((-0.05, 3.15, 0.0), (0, 0, 180), 1.25))
        g.add(pad(11, False, 0.10, 1).look("moss", ao=0.0, fn=MOSS).move((-0.98 - 0.34, 1.55 + 0.22, 1.70 + STUMP_SLOPE * 1.55 + 0.012), scale=(0.46, 0.38, 0.075)))
    return g.cull(lambda c, n: n.z > -0.7)


# ------------------------------------------------------------------ the fallen trunk
def trunk(l):
    g = Geo()
    n = (14, 9, 6)[l]
    X = ((-6.0, 0.80), (-5.94, 0.86), (-3.6, 0.88), (-0.6, 0.925), (2.4, 0.93), (4.6, 0.96), (5.7, 1.12), (6.0, 1.08)) if l == 0 else ((-6.0, 0.86), (0.0, 0.92), (4.7, 0.96), (5.9, 1.12)) if l == 1 else ((-6.0, 0.86), (6.0, 1.0))
    R = lambda x: next((a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(X, X[1:]) if x <= b[0]), X[-1][1])
    cz = lambda x: 0.86 + 0.035 * abs(x) - 0.03 * (R(x) - 0.93) - 0.03   # (the ground rises to both sides)
    rings = []
    b = Geo()
    for i, (x, r) in enumerate(X):
        tilt = -1.2 if i == 0 else 0.0
        rings.append([b.v((x, r * math.sin(math.tau * k / n), cz(x) + r * math.cos(math.tau * k / n)), (tilt, math.sin(math.tau * k / n), math.cos(math.tau * k / n))) for k in range(n)])
    for a, c in zip(rings, rings[1:]):
        b.strip(a, c)
    g.add(b.look("bark", ao=0.75, fn=lambda p, nn, h, d: ("bark", 0.42 + 0.42 * nn.z + 0.10 * math.cos(n / 2 * math.atan2(p.y, p.z - cz(p.x))), d)))
    for s, i in ((-1, 0), (1, -1)):                           # the cut end with its rings; the root end is dark wood
        x, r = X[i]
        e = Geo()
        q = [[e.v((x + s * 0.01 * j, r * f * math.sin(math.tau * k / n), cz(x) + r * f * math.cos(math.tau * k / n)), (s, 0, 0)) for k in range(n)] for j, f in enumerate((1.0, 0.55) if l == 0 and s < 0 else (1.0,))]
        for a, c in zip(q, q[1:]):
            e.strip(a, c)
        e.fan(e.v((x + s * 0.02, 0, cz(x)), (s, 0, 0)), q[-1])
        g.add(e.look("sand", ao=0.0, fn=(lambda p, nn, h, d, r=r, x=x: ("sand", 0.9 if abs(V3((0, p.y, p.z - cz(x))).length - r * 0.55) > 0.1 else 0.5, 0.0)) if s < 0 else (lambda p, nn, h, d: ("bark", 0.75, 0.0))))
    if l < 2:
        for i, a in enumerate((8, 78, 142, 218, 285)[:5 if l == 0 else 3]):        # short thick roots
            c, q = math.sin(math.radians(a)), math.cos(math.radians(a))
            r = tube([(5.6, c * 0.62, cz(5.9) + q * 0.62), (6.35, c * 1.05, cz(5.9) + q * 1.0), (6.75, c * 1.55, cz(5.9) + q * 1.42)], [0.34, 0.27, 0.13], (6, 4)[l], dome=False)
            t = V3((0.4, c * 0.5, q * 0.42)).normalized()
            r.fan(r.v(V3((6.75, c * 1.55, cz(5.9) + q * 1.42)) + t * 0.08, t), list(range(len(r.V) - (6, 4)[l] - 1, len(r.V) - 1)))
            g.add(r.look("bark", ao=0.4, fn=lambda p, nn, h, d: ("bark", 0.5 + 0.35 * nn.z, d)))
    # one branch stump points up beside the trail (|d| 4.7, on his right), a small one towards him
    for p0, p1, r0, r1 in (((-4.72, 0.0, 1.5), (-4.86, 0.10, 2.70), 0.25, 0.20), ((2.95, 0.62, 1.06), (3.10, 1.28, 1.31), 0.17, 0.13))[:(2, 1, 0)[l]]:
        k = (7, 5, 3)[l]
        t = tube([p0, V3(p0).lerp(V3(p1), 0.5) + V3((0.03, 0, 0)), p1] if l == 0 else [p0, p1], [r0, (r0 + r1) / 2, r1] if l == 0 else [r0, r1], k, dome=False).look("bark", h=0.62, ao=0.4)
        ring = [t.V[i] for i in range(len(t.V) - k, len(t.V))]
        d_ = (V3(p1) - V3(p0)).normalized()
        c = Geo()
        c.poly([c.v(q, d_) for q in ring])
        g.add(t).add(c.look("sand", h=0.9, ao=0.0))
    # moss over the back
    for x0, lx, a0, da, th in ((-2.5, 1.35, 14, 58, 0.11), (1.3, 0.75, 4, 46, 0.09), (4.35, 0.95, 20, 62, 0.11))[:(3, 2, 1)[l]]:
        m = pad((14, 8, 6)[l], l == 0, 0.09, x0)

        def lay(q, x0=x0, lx=lx, a0=a0, da=da, th=th):
            x, a = x0 + lx * q.x, math.radians(a0 + da * q.y)
            r = R(x) + 0.03 + th * q.z - (0.05 if q.z < 0.01 else 0)
            return x, r * math.sin(a), cz(x) + r * math.cos(a)
        g.add(m.deform(lay).look("moss", ao=0.0, fn=MOSS))
    if l == 0:
        for x, a, r in ((-0.95, 62, 0.25), (-0.55, 74, 0.19), (3.75, 70, 0.22)):
            g.add(shelf(r, 8).move((x, R(x) * math.sin(math.radians(a)), cz(x) + R(x) * math.cos(math.radians(a)))))
    return g.cull(lambda c, nn: nn.z > -0.72 and c.z > -0.05)


# ------------------------------------------------------------------ the roots under the drop
GROUND = ((-5.0, 1.45), (6.5, -2.3))                         # (metres after the middle of the drop, ground height there; from read_course)


def ground(ds):
    for (a, za), (b, zb) in zip(GROUND, GROUND[1:]):
        if ds <= b:
            return za + (zb - za) * (ds - a) / (b - a)
    return GROUND[-1][1]


def roots(l):
    """thick round roots down the bank: low in the middle (he flies over them), higher at both sides. d = right of the trail's middle"""
    g = Geo()
    #    from (d, ds) to (d, ds), swing, phase, radius, how high its middle lies (share of the radius), points
    for (d0, s0), (d1, s1), sw, ph, r, up, m in (((-3.5, -2.55), (3.3, -1.35), 0.34, 0.4, 0.25, 0.28, 9), ((3.6, 0.15), (-3.3, 0.75), 0.36, 2.4, 0.27, 0.24, 9), ((-3.4, 2.35), (3.4, 2.95), 0.32, 4.2, 0.24, 0.30, 9),
                                                 ((-2.75, -3.8), (-3.15, 3.9), 0.35, 1.6, 0.42, 0.55, 6), ((2.75, -3.8), (3.05, 4.4), 0.38, 5.0, 0.45, 0.55, 6), ((-3.7, -3.3), (-4.3, 1.9), 0.22, 0.0, 0.32, 0.45, 5), ((3.8, -3.4), (4.3, 2.3), 0.22, 3.0, 0.30, 0.45, 5)):
        across = abs(d1 - d0) > 3
        m = (m, m // 2 + (1 if across else 0), 2)[l]
        P, Rr = [], []
        for q in range(m + 1):
            f = q / m
            w = sw * math.sin(ph + f * 7.5)
            d, ds = d0 + (d1 - d0) * f + (0 if across else w), s0 + (s1 - s0) * f + (w if across else 0)
            k = r * ((0.80 + 0.28 * math.sin(math.pi * f)) if across else (1.08 - 0.62 * f ** 1.6))
            sink = 0.0 if 0.06 < f < 0.94 else -0.75 * k       # (both ends dive into the earth)
            P.append((-d, -ds, ground(ds) + k * up + sink))
            Rr.append(k)
        t = tube(P, Rr, (9 if r > 0.4 else 7, 6 if r > 0.4 else 5, 4)[l], dome=False)
        g.add(t.look("bark", ao=0.55, fn=lambda p, n, h, d: ("bark", 0.56 + 0.40 * max(0.0, n.z), d * 0.7)))
    if l == 0:                                                # moss on the two thick ones
        for x, ds, a, b in ((2.62, -1.5, 0.30, 0.62), (-2.75, 0.7, 0.30, 0.60)):
            z = ground(ds) + 0.62
            g.add(pad(8, False, 0.1, x).look("moss", ao=0.0, fn=MOSS).move((0, 0, 0), (0, 0, 0), (a, b, 0.10)).move((x, -ds, z), (24, 0, 0)))
    return g.cull(lambda c, n: c.z > ground(-c.y) - 0.10 and n.z > -0.75)


# ------------------------------------------------------------------ the old fat tree
def old_tree(l):
    g = Geo()
    n = (16, 10, 6)[l]
    prof = [(2.05, -0.15), (1.52, 0.32), (1.26, 1.1), (1.14, 2.4), (1.02, 3.7), (1.12, 4.7), (0.9, 5.6)] if l == 0 else [(1.95, -0.1), (1.35, 0.6), (1.10, 2.6), (1.0, 5.4)] if l == 1 else [(1.7, 0.0), (1.05, 5.2)]
    t = lathe(prof, n, phase=-math.pi / 2)
    lob = lambda a, z: 1 + 0.15 * sstep(1.5, 0.0, z) * math.cos(4 * (a + math.pi / 2) + math.pi) if l < 2 else 1.0
    t.deform(lambda p: (lambda w: (p.x * w, p.y * w, p.z))(lob(math.atan2(p.y, p.x), p.z)))
    g.add(t.look("bark", ao=0.9, fn=lambda p, nn, h, d: ("bark", 0.24 + 0.09 * p.z + 0.07 * math.cos(n / 2 * (math.atan2(p.y, p.x) + math.pi / 2)), d)))
    # the hole: a thick light lip and a deep oval, looking at the trail
    k = (12, 8, 6)[l]
    y0 = -1.13
    c = Geo()
    o = lambda a, r, y: (0.62 * r * math.cos(a), y, 2.75 + 0.80 * r * math.sin(a))
    A = [math.tau * i / k for i in range(k)]
    rg = [[c.v(o(a, 1.42, y0 + 0.22 * math.cos(a) ** 2 + 0.10), (math.cos(a) * 0.8, -0.6, math.sin(a) * 0.8)) for a in A], [c.v(o(a, 1.20, y0 - 0.16 + 0.12 * math.cos(a) ** 2), (0, -1, 0)) for a in A],
          [c.v(o(a, 0.95, y0 - 0.06 + 0.05 * math.cos(a) ** 2), (-math.cos(a) * 0.8, -0.6, -math.sin(a) * 0.8)) for a in A]]
    if l < 2:
        c.strip(rg[0], rg[1]), c.strip(rg[1], rg[2])
        g.add(c.look("log", ao=0.0, fn=lambda p, nn, h, d: ("log", 0.55 + 0.3 * nn.z, 0.0)))
    c = Geo()
    c.fan(c.v((0, y0 - 0.05, 2.75), (0, -1, 0)), [c.v(o(a, 0.97 if l < 2 else 1.1, y0 - 0.05), (0, -1, 0)) for a in A])
    g.add(c.look("bark", ao=0.0, fn=lambda p, nn, h, d: ("bark", 0.0, 0.95 if p.z > 2.5 else 0.70)))
    if l < 2:
        for s, z, x1, z1 in ((1, 4.3, 2.2, 5.7), (-1, 4.7, -2.0, 6.0)):
            g.add(tube([(s * 0.6, 0, z), (s * 1.35, -0.1, z + 0.45), (x1, -0.15, z1)], [0.44, 0.36, 0.26], (7, 5)[l], dome=False).look("bark", h=0.55, ao=0.6))
    S = [(-1.55, -0.20, 6.55, 1.45), (1.60, -0.15, 6.35, 1.40), (0.05, -0.35, 7.45, 1.65), (0.2, 0.75, 6.4, 1.45), (0.0, -0.55, 6.05, 1.15)]
    crown = balls(S, (5, 3.5 if False else 3, 2)[l], k=0.26, centre=(0.0, 0.0, 6.7), one=0.42)
    g.add(crown.look("leaf2", 4.6, 9.1, ao=0.9, fn=K.puffs("leaf2", S)))
    if l < 2:
        for x, a, z, r in ((0, 32, 1.35, 0.36), (0, 44, 1.72, 0.28), (0, 24, 1.86, 0.22))[:3 if l == 0 else 1]:
            q = math.radians(-90 + a)
            g.add(shelf(r, (8, 6)[l]).move((1.20 * math.cos(q), 1.20 * math.sin(q), z)))
        for a, z, wa, h in ((-48, 0.75, 0.62, 0.62), (150, 0.8, 0.7, 0.6))[:2 if l == 0 else 1]:   # moss at its feet
            m = pad((11, 7)[l], False, 0.08, a)
            rz = lambda z_: next((p[0] + (q[0] - p[0]) * (z_ - p[1]) / (q[1] - p[1]) for p, q in zip(prof, prof[1:]) if z_ <= q[1]), prof[-1][0])

            def lay(q, a=a, z=z, wa=wa, h=h):
                an, zz = math.radians(-90 + a) + wa * 0.62 * q.x, max(0.02, z + h * q.y)
                r = (rz(zz) + 0.0) * lob(an, zz) + 0.03 + 0.10 * q.z - (0.06 if q.z < 0.01 else 0)
                return r * math.cos(an), r * math.sin(an), zz
            g.add(m.deform(lay).look("moss", ao=0.0, fn=MOSS))
    return g.cull(lambda c, nn: c.z > -0.02 and not (nn.z < -0.9 and c.z < 0.3))


PIECES = {"forest_hollow_log_01": hollow, "forest_stumps_jump_01": stumps, "forest_trunk_01": trunk, "forest_root_drop_01": roots, "forest_old_tree_01": old_tree,
          "forest_valley_fence_01": K.fence}                              # (the fence of the kit under a name of its own: the game stretches the kit's one for its own rows)
SHADOW = {"forest_hollow_log_01": dict(r=3.9, h=5.7, rx=3.9, rz=7.0), "forest_stumps_jump_01": dict(r=1.6, h=1.7, rx=2.0, rz=3.4), "forest_trunk_01": dict(r=1.2, h=1.9, rx=6.2, rz=1.0),
          "forest_root_drop_01": None, "forest_old_tree_01": dict(r=2.8, h=9.0), "forest_valley_fence_01": dict(r=0.2, h=1.0, rx=1.0, rz=0.15)}
SET = {"forest_hollow_log_01": "log", "forest_stumps_jump_01": "stumps", "forest_root_drop_01": "root-drop", "forest_trunk_01": "trunk", "forest_old_tree_01": "old-tree", "forest_valley_fence_01": "fence"}   # the names in COURSE.json
PLACE = {}


def read_course(folder):
    """where the pieces stand and how the ground falls there"""
    global LOG_SLOPE, STUMP_SLOPE, GROUND
    sys.dont_write_bytecode = True
    sys.path.insert(0, folder)
    from mtb_course import Course
    C = Course(os.path.join(folder, "COURSE.json"), check=False)
    at = {q["id"]: q for q in C.C["sets"]}
    for name, i in SET.items():
        PLACE[name] = dict(s=at[i]["s"], d=at[i]["d"])
    z = lambda s: C.place(s, 0)[2]
    slope = lambda s, r: (z(s - r) - z(s + r)) / (2 * r)
    LOG_SLOPE, STUMP_SLOPE = slope(PLACE["forest_hollow_log_01"]["s"], HALF), slope(PLACE["forest_stumps_jump_01"]["s"], 3.0)
    s = PLACE["forest_root_drop_01"]["s"]
    GROUND = tuple((i * 0.5, z(s + i * 0.5) - z(s)) for i in range(-10, 14))
    return C


def main(course, out):
    C = read_course(course)
    os.makedirs(out, exist_ok=True)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    col = bpy.context.scene.collection
    objs, info = [], {}
    for name, fn in PIECES.items():
        t = []
        for l in range(3):
            g = fn(l)
            g.mat = ["M_ToyWood"] * len(g.mat)
            objs.append(to_object(g, name + ("", "_LOD1", "_LOD2")[l], col, {"reach": 0.8, "ground": name != "forest_root_drop_01"}))
            t.append(tris(objs[-1]))
        d = [round(x, 2) for x in objs[-3].dimensions]
        info[name] = dict(tris=t, limit=LIMIT[name], size_xyz_m=[d[0], d[2], d[1]], place=PLACE[name], shadow=SHADOW[name], lod_from=(30, 65))
        print("TOY", name, "s", PLACE[name]["s"], t, "limit", LIMIT[name], "OVER" if any(a > b for a, b in zip(t, LIMIT[name])) else "ok", d)
    for name, fn in FUN.PIECES.items():                       # the log pile and the small funny things: they stand anywhere
        t = []
        for l in range(3):
            g = fn(l)
            g.mat = ["M_ToyShiny" if name in FUN.SHINY else "M_ToyWood"] * len(g.mat)
            objs.append(to_object(g, name + ("", "_LOD1", "_LOD2")[l], col, {"reach": 0.5, "ground": True}, stands=True))
            t.append(tris(objs[-1]))
        d = [round(x, 2) for x in objs[-3].dimensions]
        info[name] = dict(tris=t, limit=FUN.LIMIT[name], size_xyz_m=[d[0], d[2], d[1]], shadow=FUN.SHADOW[name], lod_from=(18, 40))
        print("TOY", name, t, "limit", FUN.LIMIT[name], "OVER" if any(a > b for a, b in zip(t, FUN.LIMIT[name])) else "ok", d)
    export(objs, os.path.join(out, "forest-sets-full.glb"))
    with open(os.path.join(out, "sets.json"), "w") as f:
        json.dump(dict(info, course=C.C["version"]), f, indent=1)


if __name__ == "__main__":
    main(*sys.argv[sys.argv.index("--") + 1:][:2])
