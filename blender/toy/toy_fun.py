"""One small funny thing every 100 m or so (lane C), and the log pile. No animals, no text, nothing that looks like a sport's gear he needs.
Each piece looks at the trail with its front (-y). They go into forest-sets.glb (toy_sets.py); toy_layout.py places them (layout-3-fun.json)."""
import math

import toy_forest as K
import toy_lib as L
from toy_lib import Geo, V3, balls, extrude, lathe, rbox, tube

TAU = math.tau


def post(h, r, n, lean=0.0):
    if n < 5:
        return lathe([(r * 1.25, 0.0), (r * 0.9, h)], n).look("bark", -0.1, h * 1.1, ao=0.6).lean(lean)
    return lathe([(r * 1.25, 0.0), (r, h * 0.45), (r * 0.86, h - 0.03), (0.0, h)], n).look("bark", -0.1, h * 1.1, ao=0.6).lean(lean)


def log_pile(l):
    """six logs, 2.4 m long, along the trail: he sees their light ends as he comes"""
    g = Geo()
    n, r, half = (9, 6, 5)[l], 0.29, 1.2
    P = ((-0.60, 0.27, 0.00, 5), (0.0, 0.28, 0.07, 40), (0.60, 0.26, -0.05, 75), (-0.30, 0.79, 0.09, 20), (0.31, 0.78, -0.08, 60), (0.0, 1.29, 0.02, 10)) if l < 2 else ((-0.45, 0.36, 0, 18), (0.45, 0.36, 0, 18), (0.0, 1.05, 0, 18))
    for y, z, dx, ph in P:
        q = r if l < 2 else 0.44
        b = lathe([(q * 0.985, -half), (q * 0.985, half)] if l == 0 else [(q, -half), (q, half)], n, phase=math.radians(ph))
        b.move((dx, y, z), (0, 90, 0)).look("bark", ao=0.8, fn=lambda p, nn, h, d: ("bark", 0.46 + 0.46 * max(-0.4, nn.z), d))
        g.add(b)
        for s in (-1, 1):
            c = Geo()
            ring = lambda k: [c.v((dx + s * (half + 0.012 * (1 - k)), y + q * k * math.sin(math.radians(ph) + TAU * i / n), z - q * k * math.cos(math.radians(ph) + TAU * i / n)), (s, 0, 0.12)) for i in range(n)]
            if l == 0:
                a, m = ring(0.985), ring(0.52)
                c.strip(a, m), c.poly(m)
            else:
                c.poly(ring(1.0))
            g.add(c.look("sand", ao=0.35, fn=lambda p, nn, h, d, y=y, z=z: ("sand", 0.93 if math.hypot(p.y - y, p.z - z) > q * 0.8 else 0.60, d)))
    if l < 2:                                                 # a moss cushion over the top log
        m = lathe([(1.0, 0.0), (0.80, 0.55), (0.0, 1.0)] if l == 0 else [(1.0, 0.0), (0.0, 1.0)], (12, 6)[l])
        R = lambda p: r + 0.012 + 0.07 * p.z
        m.deform(lambda p: (0.25 + p.x * 0.55 * (1 + 0.12 * math.cos(3 * p.y)), math.sin(p.y * 1.1) * R(p), 1.29 + math.cos(p.y * 1.1) * R(p)))
        g.add(m.look("moss", ao=0.0, fn=lambda p, nn, h, d: ("moss", 0.42 + 0.5 * max(0, nn.z), 0.0)))
    return g.cull(lambda c, nn: not (nn.z < -0.55 and c.z < 0.2))


def birdhouse(l):
    """a little house with a round door on a crooked post"""
    g = Geo()
    h = 1.62
    g.add(lathe([(0.135, 0.0), (0.095, 0.7), (0.085, h + 0.05)] if l == 0 else [(0.13, 0.0), (0.085, h + 0.05)], (8, 6, 4)[l]).look("bark", -0.1, 1.9, ao=0.7))
    O = [(-0.30, 0.0), (0.30, 0.0), (0.37, 0.46), (0.0, 0.83), (-0.37, 0.46)]
    b = extrude(L.round_outline(O, 0.0), 0.56, 0.03, back=l == 0)
    g.add(b.move((0, -0.28, h)).look("wood", h - 0.2, h + 0.9, ao=0.8))
    for s in (-1, 1):                                         # the roof, a bit too big
        g.add(rbox(0.68, 0.82, 0.085, 0.024 if l == 0 else 0.0, 1).move((s * 0.225, 0, h + 0.625), (0, s * 45, 0)).look("coral", h + 0.3, h + 1.15, ao=0.5))
    n = (12, 8, 5)[l]
    disc = lambda r, y: [(r * math.cos(TAU * k / n), y, h + 0.40 + r * math.sin(TAU * k / n)) for k in range(n)]
    if l < 2:
        c = Geo()
        c.strip([c.v(p, (0, -1, 0.1)) for p in disc(0.185, -0.284)], [c.v(p, (0, -1, 0.1)) for p in disc(0.128, -0.292)])
        g.add(c.look("cream", h=0.8, ao=0.0))
    c = Geo()
    if l < 2:
        c.poly([c.v(p, (0, -1, 0)) for p in disc(0.128, -0.292)])
    else:                                                     # (its rim just inside the wall, its middle in front of it)
        c.fan(c.v((0, -0.31, h + 0.40), (0, -1, 0)), [c.v(p, (0, -1, 0)) for p in disc(0.18, -0.276)])
    g.add(c.look("bark", h=-0.15, ao=0.0))
    if l < 2:
        g.add(tube([(0, -0.24, h + 0.13), (0, -0.46, h + 0.14)], 0.032, (5, 3)[l]).look("cream", h=0.7, ao=0.3))
    return g.lean(4.5, 'x')


def hammock(l):
    """a striped hammock between two posts, with a pillow: somebody had a nap here"""
    g = Geo()
    X, H = 1.62, 1.95
    for s in (-1, 1):
        g.add(post(H, 0.12, (8, 6, 3)[l], s * 7).move((s * (X - 0.10), 0, 0)))
    N, m = (9, 7, 3)[l], (4, 2, 1)[l]
    E = 1.22 if l < 2 else 1.58
    z = lambda x: 0.66 + 0.66 * (x / E) ** 2
    w = lambda x: 0.50 * (1 - 0.55 * (x / E) ** 2)

    def pt(x, v, lay):
        return V3((x, v * w(x), z(x) + 0.26 * v * v * (1 - 0.4 * (x / E) ** 2) - lay))
    for i in range(N):
        a = Geo()
        rows = []
        for x in (-E + 2 * E * i / N, -E + 2 * E * (i + 1) / N):
            sl = 2 * 0.66 * x / E ** 2
            r = []
            for lay, vs in ((0.0, range(m + 1)), (0.05, range(m, -1, -1))):
                for k in vs:
                    v = -1 + 2 * k / m
                    up = V3((-sl, -0.52 * v / w(x) * 1.0, 1)).normalized() * (1 if lay == 0 else -1)
                    r.append(a.v(pt(x, v, lay), up + (V3((0, v * 0.9, 0)) if abs(v) == 1 else V3())))
            rows.append(r)
        a.strip(rows[0], rows[1])
        g.add(a.look("coral" if i % 2 == 0 else "cream", ao=0.4, fn=lambda p, nn, h, d, i=i: ("coral" if i % 2 == 0 else "cream", 0.60 + 0.34 * nn.z, d * 0.6)))
    if l < 2:
        for s in (-1, 1):
            for q in (-1, 1):
                g.add(tube([(s * 1.75, 0, 1.62), pt(s * (E - 0.01), q * 0.9, 0.03)], 0.026, 3, dome=False).look("cream", h=0.55, ao=0.0))
        g.add(lathe([(0.0, 0.0), (0.24, 0.07), (0.23, 0.13), (0.0, 0.20)] if l == 0 else [(0.0, 0.0), (0.24, 0.09), (0.0, 0.19)], (10, 6)[l], squash=(0.8, 1.15)).move((0.62, 0, z(0.62) + 0.03), (0, -28, 0)).look("sky", ao=0.4))
    return g


def boot(l):
    """a forgotten yellow rubber boot, big, with flowers growing out of it"""
    g = Geo()
    n = (12, 8, 5)[l]
    shaft = lathe([(0.215, 0.05), (0.218, 0.26), (0.200, 0.52), (0.226, 0.96)] if l == 0 else [(0.215, 0.05), (0.205, 0.5), (0.22, 0.97)] if l == 1 else [(0.215, 0.05), (0.22, 0.97)], n)
    g.add(shaft.look("yellow", 0.0, 1.0, ao=0.6))
    m = (10, 7, 4)[l]
    f = tube([(0.02, 0, 0.17), (0.26, 0, 0.185), (0.44, 0, 0.165), (0.545, 0, 0.13)] if l == 0 else [(0.02, 0, 0.17), (0.34, 0, 0.17), (0.53, 0, 0.13)] if l == 1 else [(0.02, 0, 0.17), (0.52, 0, 0.15)], [0.212, 0.215, 0.190, 0.095] if l == 0 else [0.212, 0.21, 0.10] if l == 1 else [0.21, 0.14], m, dome=False)
    k = len(f.V)
    f.fan(f.v((0.585, 0, 0.12), (1, 0, 0.1)), list(range(k - m, k)))
    for i, p in enumerate(f.V):                               # it stands flat
        if p.z < 0.05:
            f.V[i] = V3((p.x, p.y, 0.05))
    g.add(f.look("yellow", 0.0, 0.62, ao=0.6))
    if l < 2:
        k = (15, 9)[l]
        s = lathe([(1.0, 0.0), (1.02, 0.075), (0.9, 0.095), (0.0, 0.095)] if l == 0 else [(1.0, 0.0), (0.98, 0.09), (0.0, 0.092)], k)
        s.deform(lambda p: (0.185 + p.x * 0.44, p.y * (0.225 - 0.03 * p.x), p.z))
        g.add(s.look("coral", 0.0, 0.16, ao=0.3))
        rim = lathe([(0.225, 0.90), (0.262, 0.93), (0.262, 1.00), (0.200, 1.02), (0.180, 0.93)], n) if l == 0 else lathe([(0.205, 0.90), (0.262, 0.965), (0.17, 0.99)], n)
        g.add(rim.look("coral", 0.8, 1.05, ao=0.3))
    soil = Geo()
    soil.poly([soil.v((0.20 * math.cos(TAU * i / n), 0.20 * math.sin(TAU * i / n), 0.945 if l < 2 else 0.99), (0, 0, 1)) for i in range(n)])
    g.add(soil.look("bark", h=0.15, ao=0.0))
    F = ((-0.06, 0.03, 0.62, "cream", -6, 15, 1.25), (0.08, -0.04, 0.44, "coral", 10, -25, 1.15))
    for x, y, h, r, le, tu, s in F:
        g.add(K.flower(l, r, h, le, tu, s).move((x, y, 0.93)))
    return g.move((-0.15, 0, 0), (0, 0, -24))


def ring(R, r, n, m):
    """a tyre: a ring in the x-z plane"""
    g = Geo()
    ids = []
    for i in range(n):
        a = TAU * i / n
        u = V3((math.cos(a), 0, math.sin(a)))
        ids.append([g.v(u * (R + r * math.cos(TAU * k / m)) + V3((0, r * math.sin(TAU * k / m), 0)), u * math.cos(TAU * k / m) + V3((0, math.sin(TAU * k / m), 0))) for k in range(m)])
    for a, b in zip(ids, ids[1:] + ids[:1]):
        g.strip(a, b)
    return g


def swing(l):
    """an old bicycle tyre on a rope: the forest's own swing"""
    g = Geo()
    n = (9, 6, 4)[l]
    x0 = 1.25
    t = lathe([(0.52, 0.0), (0.32, 0.35), (0.26, 1.6), (0.21, 3.9)] if l < 2 else [(0.46, 0.0), (0.22, 3.9)], n)
    g.add(t.look("bark", -0.3, 4.2, ao=0.8).deform(lambda p: (p.x + x0 + 0.10 * math.sin(p.z * 0.9), p.y, p.z)))
    g.add(tube([(x0 + 0.05, 0, 2.55), (0.55, -0.06, 2.98), (-0.55, -0.10, 3.10)] if l < 2 else [(x0, 0, 2.6), (-0.5, -0.1, 3.1)], [0.22, 0.17, 0.11] if l < 2 else [0.19, 0.11], (6, 5, 3)[l], dome=l == 0).look("bark", 0.0, 3.9, ao=0.6))
    S = [(x0 - 0.95, -0.10, 4.35, 1.05), (x0 + 0.80, 0.10, 4.50, 1.05), (x0 - 0.05, 0.05, 5.35, 1.12)]
    c = balls(S, (3, 2, 2)[l], k=0.2, centre=(x0 + 0.1, 0, 4.7), one=0.42)
    g.add(c.look("leaf", 3.3, 6.2, ao=0.9, fn=K.puffs("leaf", S)))
    lean = 9                                                  # it still swings a little
    s = Geo()
    s.add(ring(0.50, 0.135, (14, 9, 6)[l], (6, 4, 3)[l]).move((0, 0, -2.10)).look("slate", 0.2, 1.7, ao=0.4, gain=1.0))
    s.add(tube([(0, 0, 0.02), (0, 0, -1.56)], 0.040 if l < 2 else 0.055, 3, dome=False).look("cream", h=0.8, ao=0.0))
    if l == 0:
        s.add(lathe([(0.055, -1.62), (0.09, -1.52), (0.05, -1.40)], 5).look("cream", h=0.7, ao=0.0))
    g.add(s.move((-0.35, -0.09, 3.05), (0, lean, 24)))
    return g


def kite(l):
    """a bright kite caught in a young pine, its tail full of bows"""
    g = K.pine_small(l)
    k = Geo()
    D = [(0.0, -0.78), (0.50, 0.14), (0.0, 0.62), (-0.50, 0.14)]
    for i in range(4):                                        # four fields, each a colour of its own; the middle stands out like a sail
        a, b = D[i], D[(i + 1) % 4]
        for s in (-1, 1) if l < 2 else (-1,):
            f = Geo()
            nn = V3((-(a[0] + b[0]) * 0.35 * -1, s, (a[1] + b[1]) * 0.25))
            f.tri(f.v((0, -0.10 + 0.006 * s, 0.14), (0, s, 0)), f.v((a[0], 0.006 * s, a[1]), nn), f.v((b[0], 0.006 * s, b[1]), nn))
            k.add(f.look(("coral", "yellow", "sky", "coral")[i] if i < 3 else "yellow", h=0.80 if s < 0 else 0.4, ao=0.0))
    if l < 2:
        T = [(0.0, 0.0, -0.76), (0.14, -0.05, -1.02), (-0.06, -0.08, -1.28), (0.12, -0.06, -1.54), (0.0, -0.05, -1.80)]
        k.add(tube(T if l == 0 else T[::2], 0.018 if l == 0 else 0.024, 3, dome=False).look("cream", h=0.7, ao=0.0))
        for q, r in ((1, "sky"), (2, "coral"), (3, "yellow")):
            for s in (-1, 1):                                 # a bow: two little cones that meet
                k.add(lathe([(0.0, 0.0), (0.075, 0.15), (0.0, 0.17)], (4, 3)[l]).move(T[q], (0, s * 90 + 12, 0)).look(r, h=0.75, ao=0.0))
    return g.add(k.move((0.12, -0.80, 2.32), (-16, 24, 0), 1.12))


def picnic(l):
    """a picnic blanket with a basket, apples and a bottle of milk"""
    g = Geo()
    U, V = (6, 5) if l == 0 else (4, 3) if l == 1 else (1, 1)
    wx, wy = 1.0, 0.78
    zz = lambda x, y: 0.075 + 0.022 * math.sin(4.1 * x + 1) * math.cos(3.3 * y)
    for i in range(U):
        for j in range(V):
            a = Geo()
            q = [(-wx + 2 * wx * (i + di) / U, -wy + 2 * wy * (j + dj) / V) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            a.poly([a.v((x, y, zz(x, y)), (0.09 * math.cos(4.1 * x + 1), 0, 1)) for x, y in q])
            g.add(a.look("coral" if (i + j) % 2 == 0 else "cream", h=0.74, ao=0.7))
    e = Geo()                                                 # its edge hangs down to the grass
    N = [(-wx, -wy), (wx, -wy), (wx, wy), (-wx, wy)]
    P = [((a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4)) for a, b in zip(N, N[1:] + N[:1]) for k in range(4 if l == 0 else 1)]
    e.strip([e.v((x, y, zz(x, y)), (x, y, 0.8)) for x, y in P], [e.v((x * 1.03, y * 1.03, -0.06), (x, y, 0.2)) for x, y in P])
    g.add(e.look("coral", h=0.42, ao=0.0))
    b = Geo()
    b.add(rbox(0.62, 0.42, 0.34, 0.05 if l == 0 else 0.0, 1, taper=1.18, skip="b").look("wood", 0.0, 0.62, ao=0.5))
    if l < 2:
        b.add(rbox(0.80, 0.56, 0.075, 0.03 if l == 0 else 0.0, 1, skip="b").move((0, 0, 0.33)).look("cream", 0.2, 0.42, ao=0.2))
        A = [(0.33 * math.cos(math.pi * k / 6), 0, 0.38 + 0.36 * math.sin(math.pi * k / 6)) for k in range(0, 7, (1, 2)[l])]
        b.add(tube(A, 0.034, (5, 3)[l], dome=False).look("wood", 0.1, 0.8, ao=0.3))
    g.add(b.move((-0.36, 0.20, 0.07), (0, 0, 18)))
    if l < 2:
        for x, y, r in ((0.30, -0.22, "coral"), (0.52, -0.05, "young")):
            g.add(lathe([(0.0, 0.0), (0.095, 0.04), (0.105, 0.11), (0.05, 0.17), (0.0, 0.15)] if l == 0 else [(0.0, 0.0), (0.105, 0.08), (0.0, 0.17)], (8, 5)[l]).move((x, y, 0.075)).look(r, 0.0, 0.26, ao=0.4))
        g.add(lathe([(0.095, 0.0), (0.095, 0.24), (0.045, 0.34), (0.05, 0.42), (0.0, 0.43)] if l == 0 else [(0.095, 0.0), (0.09, 0.25), (0.0, 0.43)], (8, 5)[l]).move((0.42, 0.38, 0.07)).look("white", 0.0, 0.5, ao=0.4))
    return g


SOCK = [(-0.115, 0.0), (-0.115, -0.44), (-0.03, -0.56), (0.20, -0.56), (0.29, -0.47), (0.25, -0.38), (0.115, -0.33), (0.115, 0.0)]


def socks(l):
    """a washing line with four big socks, none of them a pair"""
    g = Geo()
    X, H = 1.50, 2.05
    for s in (-1, 1):
        g.add(post(H, 0.085, (7, 5, 3)[l], s * 5).move((s * X, 0, 0)))
    z = lambda x: H - 0.16 - (0.20 * (1 - (x / X) ** 2) if l == 0 else 0.20 * (1 - abs(x) / X))
    g.add(tube([(x, 0, z(x)) for x in ((-1.655, -0.8, 0.0, 0.8, 1.655) if l == 0 else (-1.655, 0.0, 1.655))], 0.020 if l < 2 else 0.034, 3, dome=False).look("cream", h=0.8, ao=0.0))
    O = SOCK if l == 0 else [SOCK[i] for i in (0, 1, 3, 4, 6, 7)] if l == 1 else [SOCK[i] for i in (0, 1, 4, 7)]
    o = L.round_outline(O, 0.0)
    for x, r, s, a, f in ((-0.98, "coral", 1.45, 6, 1), (-0.36, "sky", 1.2, -9, 1), (0.36, "yellow", 1.55, 4, -1), (0.93, "young", 1.25, -6, 1)):
        k = Geo()
        if l == 2:
            for q in (-1, 1):
                k.poly([k.v((u, 0.010 * q, v), (0, q, 0)) for u, v, nu, nv in o])
            g.add(k.move((x, 0, z(x) + 0.02), (0, 0, 180 if f < 0 else 0), s).look(r, z(x) - 0.85, z(x) + 0.15, ao=0.0))
            continue
        rows = [[k.v((u - nu * i, y, v - nv * i), (nu * a_, ny, nv * a_)) for u, v, nu, nv in o] for y, i, a_, ny in ((-0.055, 0.035, 0.45, -1), (0.0, 0.0, 1, 0), (0.055, 0.035, 0.45, 1))]
        k.poly(rows[0]), k.strip(rows[0], rows[1]), k.strip(rows[1], rows[2]), k.poly(rows[2])
        g.add(k.move((x, 0, z(x) + 0.02), (a, a * 0.8, 180 if f < 0 else 0), s).look(r, z(x) - 0.85, z(x) + 0.15, ao=0.3))
    return g


PIECES = {"forest_log_pile_01": log_pile, "forest_birdhouse_01": birdhouse, "forest_hammock_01": hammock, "forest_boot_01": boot, "forest_swing_01": swing,
          "forest_kite_01": kite, "forest_picnic_01": picnic, "forest_socks_01": socks}
LIMIT = {k: (440, 200, 60) for k in PIECES}
LIMIT.update({"forest_log_pile_01": (500, 180, 60), "forest_swing_01": (520, 260, 150)})
SHADOW = {"forest_log_pile_01": dict(r=0.8, h=1.5, rx=1.2, rz=0.9), "forest_birdhouse_01": dict(r=0.35, h=2.4), "forest_hammock_01": dict(r=0.5, h=1.0, rx=1.4, rz=0.45), "forest_boot_01": dict(r=0.35, h=1.1),
          "forest_swing_01": dict(r=1.3, h=5.6), "forest_kite_01": dict(r=0.9, h=2.9), "forest_picnic_01": dict(r=0.4, h=0.4, rx=1.0, rz=0.8), "forest_socks_01": dict(r=0.3, h=1.8, rx=1.4, rz=0.15)}
SHINY = ("forest_boot_01",)
