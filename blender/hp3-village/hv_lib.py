"""Halfpipe EXTREME (Blender G, branch hp3/g): the building blocks of the village, the train and the forest.
Blender axes: he rides along +y, x = his right, z up, 1 unit = 1 m. On top of Blender C's toy_lib (Geo, rpoly, paint) and Blender B's ex_lib (beam, rod, plate).
"""
import math
import random

import numpy as np
from mathutils import Matrix, Vector

import ex_lib as E
import toy_lib as T
from ex_lib import beam, clamp, fix, lerp, rod
from toy_lib import Geo, extrude, lathe, rbox, rpoly, tube

V3 = Vector
T.RAMPS.update({
    "snow":    ("#FFFFFF", "#EFF2FB", "#C6CFEE", "#97A2DA"),
    "pack":    ("#FFFFFF", "#F8F5F4", "#CDD0EA", "#97A2DA"),      # the riding line on a roof: pressed, a touch warmer
    "broken":  ("#F4F9FF", "#CFE0F6", "#9DB4E6", "#6E80C8"),      # the fresh face of broken snow
    "log":     ("#A9785A", "#664331", "#40292C", "#241825"),      # old timber, black-brown from the sun of 200 years
    "log2":    ("#94705E", "#57403A", "#392B34", "#221A2A"),
    "beamd":   ("#8A6048", "#4B3128", "#30212A", "#1A1322"),
    "shingle": ("#8F7F80", "#5B4E58", "#3C344A", "#231E33"),
    "balc":    ("#B98660", "#7A5038", "#4C3030", "#2A1B28"),
    "plaster": ("#F7EBDA", "#D6C6B4", "#9F90A0", "#625878"),
    "found":   ("#B4B6C4", "#7F8398", "#565A7C", "#34355A"),
    "shut":    ("#5E8A78", "#345A50", "#223E44", "#152634"),
    "red":     ("#FF6E50", "#DE2430", "#9A1440", "#520E38"),
    "redd":    ("#D8404A", "#A2142E", "#6A0E38", "#3A0A2C"),
    "creamt":  ("#FFF8E6", "#F3E2C2", "#C3A8AC", "#7E6A8C"),
    "darkm":   ("#7C82A0", "#3A3F5C", "#242642", "#14142A"),
    "roofm":   ("#A6AEC8", "#6A7292", "#444A70", "#282A4C"),
    "sprucea": ("#4F9E84", "#1F5E54", "#123F48", "#0B2636"),
    "sprubk":  ("#8A6A5C", "#573E3C", "#382A36", "#201828"),
    "icec":    ("#FFFFFF", "#D4EAFB", "#97BDEB", "#5E82D0"),
    "winf":    ("#D8B08A", "#94694C", "#5C4040", "#33232E"),
    "rockm":   ("#8E92AE", "#5A5F82", "#3C4068", "#24264A"),
    "street":  ("#EDEBF2", "#C6C6DA", "#9A9DC6", "#6A6FA8"),      # pressed, driven snow
    "dye":     ("#FFB868", "#FF7A2E", "#DB4A48", "#8C2F63"),      # the short sprayed lines before a lip
    "track":   ("#A2A6B8", "#6A6E86", "#454862", "#26283E"),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}


def noise(x, y, s=1.0, seed=0):
    """soft value noise -1 .. 1"""
    x, y = x / s + seed * 17.3, y / s - seed * 9.1
    i, j = math.floor(x), math.floor(y)
    fx, fy = x - i, y - j
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)

    def h(a, b):
        n = (a * 374761393 + b * 668265263 + seed * 1442695040888963407) & 0xffffffff
        n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
        return ((n ^ (n >> 16)) & 0xffff) / 32767.5 - 1
    return lerp(lerp(h(i, j), h(i + 1, j), fx), lerp(h(i, j + 1), h(i + 1, j + 1), fx), fy)


def smooth_normals(g):
    """every point's normal from its triangles (weighted by size), keeping the winding"""
    N = [V3() for _ in g.V]
    for a, b, c in g.F:
        n = (g.V[b] - g.V[a]).cross(g.V[c] - g.V[a])
        for i in (a, b, c):
            N[i] += n
    g.N = [n.normalized() if n.length > 1e-12 else V3((0, 0, 1)) for n in N]
    return g


def grid(P, up=1):
    """P[j][i] = points of a net; up = which side is the front (+1: (i x j) direction)"""
    g = Geo()
    ids = [[g.v(p, (0, 0, up)) for p in row] for row in P]
    for A, B in zip(ids, ids[1:]):
        for i in range(len(A) - 1):
            a, b, c, d = A[i], A[i + 1], B[i + 1], B[i]
            q = [(a, b, c), (a, c, d)] if (g.V[a] - g.V[c]).length <= (g.V[b] - g.V[d]).length else [(a, b, d), (b, c, d)]
            for t in q:
                if up < 0:
                    t = (t[0], t[2], t[1])
                if (g.V[t[1]] - g.V[t[0]]).cross(g.V[t[2]] - g.V[t[0]]).length > 1e-9:
                    g.F.append(t), g.mat.append("M_Toy")
    return smooth_normals(g)


def blanket(X, Y, base, thick, r=0.55, out=0.16, seed=1, wob=0.10, extra=None, step=(0.8, 0.95), bite=None, crisp=0):
    """a thick quilt of snow on a roof: X, Y = its borders (lo, hi); base(x, y) the roof under it; the edges are round and swell over the roof's edge.
    extra(x, y) = more height (a lip, a riding line). Returns Geo (its underside is left out)"""
    def knots(a, b, step, r):
        L = b - a
        e = [0, .03, .14, .34, .64, 1.0]
        k = [a + r * q for q in e] + [b - r * q for q in reversed(e)]
        n = max(1, round((L - 2 * r) / step))
        return k[:6] + [a + r + (L - 2 * r) * i / n for i in range(1, n)] + k[6:]
    xs, ys = knots(*X, step[0], r), knots(*Y, step[1], r)
    if crisp:                                                      # the far edge is a fresh break: nearly square
        ys = [Y[1] - (Y[1] - y) * (crisp / r if Y[1] - y <= r else 1) for y in ys]
        ys = sorted(set(ys + [Y[1] - .25, Y[1] - .4]))
    f = lambda d: math.sqrt(max(0.0, 1 - (1 - min(1, max(0, d) / r)) ** 2))
    P = []
    for y in ys:
        row = []
        for x in xs:
            dx, dy = min(x - X[0], X[1] - x), min(y - Y[0], Y[1] - y)
            h = f(dx) * f(dy if not crisp or Y[1] - y > y - Y[0] else dy * r / crisp)
            t = thick * (1 + wob * noise(x, y, 1.7, seed) + wob * .5 * noise(x, y, .7, seed + 5))
            b = 4 * h * (1 - h) * out * (1 + .5 * noise(x + y, x - y, 1.1, seed + 2))
            sx = (-1 if x - X[0] < X[1] - x else 1) * (1 - min(1, dx / r))
            sy = (-1 if y - Y[0] < Y[1] - y else 1) * (1 - min(1, dy / r))
            z = base(x, y) + t * h - (1 - h) * .10
            if extra:
                z += extra(x, y) * h
            yy = y + sy * b
            if bite:                                              # broken off at the far edge: that border moves back
                yy -= bite(x) * clamp((y - (Y[1] - 1.6)) / 1.6)
            row.append(V3((x + sx * b, yy, z)))
        P.append(row)
    return grid(P).look("snow", ao=0.5, fn=lambda p, n, _, k: ("snow", clamp(.38 + .5 * n.z), k))


def icicles(p0, p1, n, lo=.15, hi=.9, r=.045, seed=1, every=None):
    """a row of icicles hanging from the line p0 - p1"""
    k = random.Random(seed)
    g = Geo()
    p0, p1 = V3(p0), V3(p1)
    for i in range(n):
        t = (i + k.uniform(.1, .9)) / n
        L = lo + (hi - lo) * k.random() ** 2.4
        q = p0.lerp(p1, t)
        rr = r * (.6 + .7 * L / hi) * k.uniform(.8, 1.2)
        c = lathe([(0, -L), (rr * .38, -L * .62), (rr * .8, -L * .22), (rr * 1.25, .03)], 5, phase=k.random() * 6)
        g.add(c.move(q))
    return g.look("icec", ao=0, fn=lambda p, m, _, d: ("icec", clamp(.45 + .5 * m.z + .2 * m.x), 0))


def panel(o, u, v, n, W, H, nu, nv, ramp, ao=.6, fn=None, bump=0.0, seed=1, clip=None):
    """a wall plane as a net: corner o, along u (W), up v (H), facing n; clip(b) -> (a0, a1) borders at the height b"""
    o, u, v, n = V3(o), V3(u).normalized(), V3(v).normalized(), V3(n).normalized()
    g = Geo()
    ids = []
    for j in range(nv + 1):
        b = H * j / nv
        a0, a1 = clip(b) if clip else (0, W)
        ids.append([g.v(o + u * (a0 + (a1 - a0) * i / nu) + v * b + n * bump * noise(a0 + (a1 - a0) * i / nu, b, .9, seed), n + (u * noise(i, j, 1, seed) + v * noise(i, j, 1, seed + 3)) * bump * 1.6) for i in range(nu + 1)])
    for A, B in zip(ids, ids[1:]):
        for i in range(nu):
            g.quad(A[i], A[i + 1], B[i + 1], B[i])
    return g.look(ramp, ao=ao, fn=fn)


def logwall(o, u, n, W, H, h=.30, clip=None, ramp="log", seed=1, bulge=.055):
    """a wall of old squared logs, course on course, each a little round with a dark joint"""
    o, u, n, up = V3(o), V3(u).normalized(), V3(n).normalized(), V3((0, 0, 1))
    k = random.Random(seed)
    m = max(1, round(H / h))
    h = H / m
    g = Geo()
    for c in range(m):
        t = k.uniform(-.13, .13)
        rp = ramp if k.random() < .72 else "log2"
        R = []
        for f, d, tilt in ((.0, 0, -.75), (.16, 1, -.42), (.84, 1, .42), (1.0, 0, .75)):
            b = (c + f) * h
            a0, a1 = clip(b) if clip else (0, W)
            if a1 - a0 < .05:
                a0 = a1 = (a0 + a1) / 2
            nu = 3 if W > 4 else 2
            R.append([(o + u * lerp(a0, a1, i / nu) + up * b + n * bulge * d, n + up * tilt) for i in range(nu + 1)])
        q = Geo()
        ids = [[q.v(p, m_) for p, m_ in r] for r in R]
        for A, B in zip(ids, ids[1:]):
            for i in range(len(A) - 1):
                q.quad(A[i], A[i + 1], B[i + 1], B[i])
        z0 = (o.z + c * h, h)
        q.look(rp, ao=.55, fn=lambda p, m_, _, d, t=t, z0=z0, rp=rp: (rp, clamp(.50 + .28 * m_.z / .75 + t), max(d, .85 if abs((p.z - z0[0]) / z0[1] - .5) > .46 else 0)))
        g.add(q)
    return g


def window(c, u, n, w=.95, h=1.25, shutters=True, frame="winf", sill=True, bars=(1, 2), arch=False, seed=0, shut="shut", glow=1.0):
    """-> (Geo of the frame, Geo of the lit panes, light). c = the middle of the pane, u to the right, n outward"""
    c, u, n, up = V3(c), V3(u).normalized(), V3(n).normalized(), V3((0, 0, 1))
    g, gl = Geo(), Geo()
    P = lambda a, b, d: c + u * a + up * b + n * d
    f = .10
    dark = glow < .2
    for a0, b0, a1, b1 in ((-w / 2 - f / 2, -h / 2 - f, -w / 2 - f / 2, h / 2 + f), (w / 2 + f / 2, -h / 2 - f, w / 2 + f / 2, h / 2 + f), (-w / 2 - f, h / 2 + f / 2, w / 2 + f, h / 2 + f / 2), (-w / 2 - f, -h / 2 - f / 2, w / 2 + f, -h / 2 - f / 2)):
        g.add(beam(P(a0, b0, .07), P(a1, b1, .07), f, .12, frame, up=n, q=0, tone=.05, ao=.3))
    for i in range(bars[0]):
        a = w * ((i + 1) / (bars[0] + 1) - .5)
        g.add(beam(P(a, -h / 2, .05), P(a, h / 2, .05), .05, .05, frame, up=n, q=0, ends=(0, 0), ao=.2))
    for i in range(bars[1]):
        b = h * ((i + 1) / (bars[1] + 1) - .5)
        g.add(beam(P(-w / 2, b, .05), P(w / 2, b, .05), .04, .05, frame, up=n, q=0, ends=(0, 0), ao=.2))
    k = random.Random(seed)
    q = [[gl.v(P(w * (i / 4 - .5), h * (j / 4 - .5), .03), n) for i in range(5)] for j in range(5)]
    for A, B in zip(q, q[1:]):
        for i in range(4):
            gl.quad(A[i], A[i + 1], B[i + 1], B[i])
    s = k.uniform(-.12, .12)
    gl.glowfn = None
    gl.C = [T.unlab(T.mix(T.oklab(T.s2l(T.hexrgb("#FF9A3E"))), T.oklab(T.s2l(T.hexrgb("#FFE9B4"))), clamp(1.05 - .55 * (4 * ((i / 4 - .5 - s) ** 2) + 2.2 * (j / 4 - .38) ** 2)))) for j in range(5) for i in range(5)]
    if dark:                                                       # nobody at home: the glass mirrors the evening sky
        gl.C = [tuple(x * (.10 + .10 * j / 4) for x in T.s2l(T.hexrgb("#7F9BE8"))) for j in range(5) for i in range(5)]
    else:
        gl.C = [tuple(x * glow for x in cc) for cc in gl.C]
    if sill:
        g.add(beam(P(-w / 2 - .18, -h / 2 - .16, .14), P(w / 2 + .18, -h / 2 - .16, .14), .30, .07, frame, up=up, q=0, ao=.3))
        g.add(_lump(P(0, -h / 2 - .06, .15), u, n, w + .34, .24, .12))
    if shutters:
        sw = w * .52
        for sd in (-1, 1):
            a = sd * (w / 2 + f + sw / 2 + .02)
            g.add(_board(P(a, 0, .05), u, n, sw, h + .12, .05, shut))
            for b in (-h * .32, h * .32):
                g.add(beam(P(a - sw / 2 + .03, b, .09), P(a + sw / 2 - .03, b, .09), .09, .04, shut, up=n, q=0, tone=.1, ao=.2))
    return g, gl, (c + n * .35, n)


def masonry(o, u, n, W, H, seed=1, bw=.95, bh=.44, ramp="found", gaps=()):
    """a wall of rough hewn stone: rounded blocks in uneven courses. gaps = [(a0, a1, b0, b1)] left out for doors"""
    o, u, n, up = V3(o), V3(u).normalized(), V3(n).normalized(), V3((0, 0, 1))
    k = random.Random(seed)
    g = Geo()
    g.add(panel(o - n * .02, u, up, n, W, H, 4, 4, ramp, fn=lambda p, m, _, d: (ramp, .12, .55)))
    b = 0.0
    while b < H - .08:
        h = min(bh * k.uniform(.75, 1.25), H - b)
        a = -k.uniform(0, .5)
        while a < W:
            w = bw * k.uniform(.55, 1.35)
            a0, a1 = max(0, a) + .02, min(W, a + w) - .02
            a += w
            if a1 - a0 < .12 or any(a1 > x0 and a0 < x1 and b + h > y0 and b < y1 for x0, x1, y0, y1 in gaps):
                continue
            d, t, c = k.uniform(.05, .13), k.uniform(-.2, .2), min(.09, h * .25, (a1 - a0) * .25)
            q = Geo()
            P = lambda x, y, z: o + u * x + up * (b + y) + n * z
            In = [q.v(P(x, y, d), n + (u * sx + up * sy) * .18) for x, y, sx, sy in ((a0 + c, .02 + c, -1, -1), (a1 - c, .02 + c, 1, -1), (a1 - c, h - .02 - c, 1, 1), (a0 + c, h - .02 - c, -1, 1))]
            Ou = [q.v(P(x, y, 0), n * .35 + u * sx + up * sy) for x, y, sx, sy in ((a0, .02, -1, -1), (a1, .02, 1, -1), (a1, h - .02, 1, 1), (a0, h - .02, -1, 1))]
            q.quad(*In)
            q.strip(In, Ou)
            g.add(q.look(ramp, ao=.35, fn=lambda p, m, _, e, t=t: (ramp, clamp(.5 + .32 * m.z + t), e)))
        b += h
    return g


def _lump(c, u, n, w, d, h):
    """a small cushion of snow on a sill or a rail"""
    up = V3((0, 0, 1))
    g = Geo()
    m = max(2, int(w / .35))
    rows = []
    for i in range(m + 1):
        t = i / m
        e = math.sin(math.pi * clamp(.06 + .88 * t)) ** .45
        rows.append([g.v(c + u * w * (t - .5) + n * d * a * (.85 + .15 * e) + up * (h * b * e), n * a * 2 + up * (.3 + b)) for a, b in ((-.5, 0), (-.4, .75), (0, 1), (.4, .75), (.55, 0))])
    for A, B in zip(rows, rows[1:]):
        for i in range(4):
            g.quad(A[i], A[i + 1], B[i + 1], B[i])
    return g.look("snow", ao=.15, fn=lambda p, k, _, q: ("snow", clamp(.45 + .5 * k.z), q))


def _board(c, u, n, w, h, t, ramp, tone=0.0):
    up = V3((0, 0, 1))
    g = Geo()
    F = [g.v(c + u * a * w / 2 + up * b * h / 2 + n * t, n + u * a * .12 + up * b * .08) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    g.quad(*F)
    for (a, b), (a2, b2), m in (((-1, -1), (1, -1), -up), ((1, -1), (1, 1), u), ((1, 1), (-1, 1), up), ((-1, 1), (-1, -1), -u)):
        g.quad(*(g.v(c + u * x * w / 2 + up * y * h / 2 + n * d, m) for x, y, d in ((a, b, t), (a2, b2, t), (a2, b2, 0), (a, b, 0))))
    return g.look(ramp, ao=.35, fn=lambda p, m, _, k: (ramp, clamp(.52 + .3 * m.z + tone), k))


class Kit:
    """collects what a scene is made of: painted pieces, own light, lamps for the picture, soft puffs"""

    def __init__(s):
        s.items, s.lights, s.sprites = [], [], []

    def geo(s, g, name="", spec=0.0, M=None, two=0, cast=1, ao=True, reach=.5):
        if len(g.F):
            s.items.append(dict(kind="toy", g=g, name=name, spec=spec, M=M, two=two, cast=cast, reach=reach))
        return s

    def glow(s, g, name="glow", M=None, gain=1.0):
        s.items.append(dict(kind="glow", g=g, name=name, M=M, gain=gain, spec=0, two=0, cast=0))
        return s

    def light(s, p, col=(1, .62, .26), power=3.0, n=None, R=9.0, M=None):
        p = V3(p)
        n = V3(n) if n is not None else None
        if M is not None:
            p = M @ p
            n = (M.to_3x3() @ n).normalized() if n is not None else None
        s.lights.append((tuple(p), tuple(col), power, tuple(n) if n is not None else (0, 0, 0), R))
        return s


def farmhouse(kit, M, W=4.8, L=13.0, Hg=2.7, He=5.3, k=.445, of=1.75, os=1.45, snow=.80, seed=1, foot=3.0, ride=0.0, lip=0.0, balcony=2, near=1, lamps=True, chimney=(-2.4, 8.5), shut="shut", name="house", back=False, front=True, land=None, step=(.8, .95), bite=None, dye=0, crisp=0, dark=.22, stone=0):
    """an old Tirol farmhouse. Its frame: x across, y along the ridge (0 = the gable wall he sees), z up from the ground at the gable.
    W half the width of the walls, He the height where wall and roof meet, k the roof's rise per metre, of / os the overhang in front / at the sides, ride = half the riding line on the ridge"""
    rnd = random.Random(seed)
    ridge = He + W * k
    g, w = Geo(), Kit()
    X, Y, Z = V3((1, 0, 0)), V3((0, 1, 0)), V3((0, 0, 1))
    roofz = lambda x: ridge + .30 - k * abs(x)                      # the upper side of the roof boards
    gab = lambda z0: (lambda b: (W - min(W, (ridge - (z0 + b)) / k), W + min(W, (ridge - (z0 + b)) / k)))
    # ground floor: plaster, a foot of stone; above it logs, the top of the gable in upright boards
    pl = lambda p, n, _, d: ("plaster", clamp(.62 + .10 * noise(p.x + p.y, p.z, 1.3, seed)), max(d, .30 * clamp((.5 - p.z) / .5)))
    fo = lambda p, n, _, d: ("found", clamp(.5 + .2 * noise(p.x + p.y, p.z, .5, seed)), d)
    walls = []
    if front:
        walls.append(((-W, 0, 0), X, -Y, 2 * W, True))
    walls += [((-W, L, 0), -Y, -X, L, False), ((W, 0, 0), Y, X, L, False)]
    if back:
        walls.append(((W, L, 0), -X, Y, 2 * W, True))
    for o, u, n, wd, gable in walls:
        o = V3(o)
        if stone and (gable or n.x < 0):
            g.add(masonry(o - Z * foot + n * .06, u, n, wd, foot + .45, seed=seed + 9, gaps=((wd / 2 - 1.0, wd / 2 + 1.0, foot - stone, foot - stone + 2.45),) if gable else ()))
        else:
            g.add(panel(o - Z * foot, u, Z, n, wd, foot + .45, 5, 3, "found", fn=fo, bump=.05, seed=seed))
        g.add(panel(o + Z * .45 - n * .04, u, Z, n, wd, Hg - .45, 7, 3, "plaster", fn=pl, bump=.035, seed=seed + 1))
        if gable:
            top = He + .55
            g.add(logwall(o + Z * Hg + n * .06, u, n, wd, top - Hg, clip=lambda b: gab(Hg)(b), seed=seed + 2))
            m = 14
            for i in range(m):                                     # the gable's boards
                a0, a1 = -W + 2 * W * i / m, -W + 2 * W * (i + 1) / m
                z0, z1 = top, [min(ridge - k * abs(a), 99) for a in (a0 + .015, a1 - .015)]
                if min(z1) <= z0 + .02:
                    continue
                s = 1 if u.x > 0 else -1
                q = Geo()
                c = [(a0 + .015, z0 - .04), (a1 - .015, z0 - .04), (a1 - .015, z1[1]), (a0 + .015, z1[0])]
                q.quad(*(q.v(V3((s * a, o.y, z)) + n * (.10 + .02 * (i % 2)), n + X * s * (e * .16)) for (a, z), e in zip(c, (-1, 1, 1, -1))))
                t = rnd.uniform(-.14, .14)
                g.add(q.look("log2", ao=.5, fn=lambda p, m_, _, d, t=t: ("log2", clamp(.44 + t), d)))
            g.add(beam(o + Z * top + n * .10, o + u * wd + Z * top + n * .10, .20, .22, "beamd", up=Z, q=0).cull(lambda c, n_: True))
        else:
            g.add(logwall(o + Z * Hg + n * .06, u, n, wd, He - Hg + .1, seed=seed + 3))
    for sx in (-1, 1):                                             # the crossed log ends at the corners
        for sy, on in ((0, front), (L, back)):
            if not on or not near:
                continue
            d = -1 if sy == 0 else 1
            for i in range(int((He - Hg) / .3)):
                z = Hg + .15 + .3 * i
                if i % 2:
                    g.add(beam((sx * (W - .12), sy + d * .02, z), (sx * (W - .12), sy + d * .34, z), .24, .27, "log2", q=0, ends=(0, 1), end="log", tone=rnd.uniform(-.1, .1)))
                else:
                    g.add(beam((sx * (W + .02), sy - d * .14, z), (sx * (W + .34), sy - d * .14, z), .24, .27, "log", q=0, ends=(0, 1), end="log2", tone=rnd.uniform(-.1, .1)))
    # the roof: boards, heavy purlins, double barge boards, rafters
    y0, y1 = -of, L + (of if back else .6)
    ex = W + os
    for s in (-1, 1):
        q = Geo()
        A, B = [(0, roofz(0)), (s * ex, roofz(ex))], .20
        nn = V3((s * k, 0, 1)).normalized()
        q.quad(*(q.v(p, -nn) for p in ((0, y0, roofz(0) - B), (s * ex, y0, roofz(ex) - B), (s * ex, y1, roofz(ex) - B), (0, y1, roofz(0) - B))))
        q.quad(*(q.v(p, (s, 0, -k)) for p in ((s * ex, y0, roofz(ex) - B), (s * ex, y1, roofz(ex) - B), (s * ex, y1, roofz(ex)), (s * ex, y0, roofz(ex)))))
        q.quad(*(q.v(p, nn) for p in ((0, y0, roofz(0)), (s * ex, y0, roofz(ex)), (s * ex, y1, roofz(ex)), (0, y1, roofz(0)))))
        g.add(q.look("shingle", ao=.5, fn=lambda p, m_, _, d: ("shingle", clamp(.42 + .2 * m_.z), d)))
        for yy, d in ((y0, -1),) + (((y1, 1),) if back else ()):
            for j, (dn, hh, th, rp) in enumerate(((.24, .34, .09, "beamd"), (.06, .20, .16, "balc"))):
                g.add(beam((0, yy + d * th * .5, roofz(0) - dn), (s * (ex + .08), yy + d * th * .5, roofz(ex + .08) - dn), th, hh, rp, up=(s * k, 0, 1), q=0, tone=.02 + .1 * j))
        if near:
            m = int((y1 - y0 - .8) / .95)
            for i in range(m + 1):
                y = y0 + .5 + (y1 - y0 - 1.0) * i / m
                a, b = W - .1, ex - .08
                g.add(beam((s * a, y, roofz(a) - .33), (s * b, y, roofz(b) - .33), .14, .20, "beamd", q=0, ends=(0, 1), end="log"))
    for x, hh in ((0, .40), (W * .5, .36), (-W * .5, .36), (W, .36), (-W, .36)):
        z = roofz(x) - .20 - hh / 2 - .02
        for ya, yb, on in ((-of + .12, .1, front), (L - .1, L + of - .12, back)):
            if on:
                g.add(beam((x, ya, z), (x, yb, z), .30, hh, "beamd", q=near, ends=(1, 1), end="log", tone=.06))
                d = 1 if ya < 0 else -1
                if abs(x) < W + .01 and near:                     # the strut under it
                    e = ya if d > 0 else yb
                    g.add(beam((x, (0 if d > 0 else L) - d * .05, z - 1.0), (x, e + d * .55, z - hh / 2 + .02), .17, .19, "beamd", q=0))
    kit.geo(g, name, M=M)
    # the snow
    base = lambda x, y: ridge + .30 - k * (math.sqrt(x * x + .35) - .25)
    rx = ride

    def extra(x, y):
        h = 0.0
        if rx:
            t = clamp((rx + 1.0 - abs(x)) / 1.0)
            t = t * t * (3 - 2 * t)
            h += t * (base(0, y) - base(x, y) + .02) * .92
            if lip:
                e = clamp((y - (y1 - 4.2)) / 4.2)
                h += t * lip * e * e
            h += .10 * math.exp(-((abs(x) - rx - .22) / .17) ** 2)        # its pressed edges
        if land:
            h += land(x, y)
        return h
    b = blanket((-ex - .05, ex + .05), (y0 - .06, y1 + .06), base, snow, seed=seed, extra=extra, out=.20, wob=.10 if near else .06, step=step, bite=bite, crisp=crisp)
    if rx:
        for i, p in enumerate(b.V):
            if abs(p.x) < rx + .15 and y0 + .5 < p.y < y1 - .3:
                b.M[i] = ("pack", None, None, .4, 1.0, None, lambda p, n, _, d: ("dye" if y1 - p.y < dye and (abs(abs(p.x) - rx + .12) < .11 or .30 < y1 - p.y < .58) else "pack", clamp(.55 + .5 * n.z), d))
    kit.geo(b, name + "_snow", M=M, spec=.05)
    # icicles along the barge boards and the eaves
    ic = Geo()
    for s in (-1, 1):
        if front:
            ic.add(icicles((s * .5, y0 - .10, roofz(.5) - .36), (s * ex, y0 - .10, roofz(ex) - .36), 13 if near else 6, .12, .75, seed=seed * 3 + s))
        ic.add(icicles((s * (ex + .06), y0 + .2, roofz(ex) - .12), (s * (ex + .06), y1 - .3, roofz(ex) - .12), int(L * (2.4 if near else 1)), .15, 1.15, seed=seed * 5 + s))
    kit.geo(ic, name + "_ice", M=M, spec=.8)
    # windows and balconies
    fr, wn = Geo(), []

    def win(c, u, n, **a):
        q = rnd.random()
        off = q < (dark if u.y == 0 else dark * 1.6)
        f, gl, (lp, ln) = window(c, u, n, seed=rnd.randrange(999), shut=shut, glow=.1 if off else .72 + .36 * q, **a)
        fr.add(f)
        kit.glow(gl, name + "_win", M=M)
        if not off:
            wn.append((lp, ln))
    faces = ((front, 1, 0.0),) + (((back, -1, L),) if back else ())
    for on, s, y in faces:
        if not on:
            continue
        n, u = V3((0, -s, 0)), V3((s, 0, 0))
        Pw = lambda x, z, d=.12: V3((s * x, y - s * d, z))
        for x in (-W * .70, -W * .30, W * .30, W * .70):
            win(Pw(x, 1.62, .0), u, n, w=.86, h=1.05)
        if balcony:
            f1 = Hg + .12
            for x in (-W * .74, -W * .37, W * .37, W * .74):
                win(Pw(x, f1 + 1.38), u, n, w=.80, h=1.22)
            win(Pw(0, f1 + 1.10), u, n, w=1.05, h=2.0, shutters=False, sill=False, bars=(1, 3))
            fr.add(balc(W * 2 + .9, 1.25, f1, s, y, posts=(-W * .98, -W * .5, W * .5, W * .98), top=roofz, seed=seed))
            f2 = He + .62
            if balcony > 1:
                win(Pw(0, f2 + 1.0), u, n, w=.95, h=1.7, shutters=False, sill=False, bars=(1, 3))
                for x in (-W * .33, W * .33):
                    win(Pw(x, f2 + .62), u, n, w=.55, h=.72, shutters=False, sill=False, bars=(1, 1))
                fr.add(balc(W * 1.05, 1.0, f2, s, y, posts=(), top=roofz, seed=seed + 4))
    for s in (-1, 1):
        n, u = V3((s, 0, 0)), V3((0, s, 0))
        m = max(2, int(L / 3.2))
        for i in range(m):
            y = L * (i + .6) / (m + .2)
            win(V3((s * (W + .12), y, Hg + 1.35)), u, n, w=.80, h=1.1, shutters=bool(near))
            win(V3((s * W, y, 1.6)), u, n, w=.80, h=.95, shutters=False)
    if stone and front:                                            # the cellar gate in the stone foot, a small lamp over it
        c = V3((0, -.10, -stone + 1.1))
        for i in range(8):
            fr.add(_board(c + X * (-.84 + .24 * i), X, -Y, .22, 2.2, .05, "balc", tone=rnd.uniform(-.15, .1)))
        for z in (-.7, .7):
            fr.add(beam(c + V3((-.95, -.07, z)), c + V3((.95, -.07, z)), .16, .05, "darkm", up=(0, 0, 1), q=0))
        for a_, b_ in (((-1.05, -1.1), (-1.05, 1.25)), ((1.05, -1.1), (1.05, 1.25)), ((-1.2, 1.32), (1.2, 1.32))):
            fr.add(beam(c + V3((a_[0], -.06, a_[1])), c + V3((b_[0], -.06, b_[1])), .24, .30, "beamd", up=(0, 1, 0), q=1))
        kit.light(c + V3((0, -.8, 1.7)), power=3.2, R=9, M=M)
    kit.geo(fr, name + "_wood", M=M)
    if lamps:
        for p, n in wn:
            kit.light(p, power=1.7, n=n, R=9, M=M)
    if chimney:
        cx, cy = chimney
        z = base(cx, cy) + snow
        c = rbox(.95, .95, 2.3, .07, 1).look("found", ao=.4).move((cx, cy, z - 1.0))
        c.add(rbox(1.2, 1.2, .16, .04, 1).look("darkm", ao=.3).move((cx, cy, z + 1.3)))
        for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            c.add(beam((cx + a * .42, cy + b_ * .42, z + 1.4), (cx + a * .42, cy + b_ * .42, z + 1.75), .16, .16, "found", q=0))
        c.add(rbox(1.35, 1.35, .10, .03, 1).look("darkm", ao=.3).move((cx, cy, z + 1.74)))
        kit.geo(c, name + "_chimney", M=M)
        kit.geo(rbox(1.42, 1.42, .55, .22, 2, taper=.8, skip="b").look("snow", ao=.2, fn=lambda p, n, _, d: ("snow", clamp(.45 + .5 * n.z), d)).move((cx, cy, z + 1.80)), name + "_chimsnow", M=M)
    return dict(ridge=ridge, roofz=roofz, base=base, snow=snow, y0=y0, y1=y1, ex=ex)


def balc(w, d, z, s, y, posts, top, seed=1):
    """a balcony of heavy old timber: floor on protruding beams, upright boards, a thick rail with a cushion of snow"""
    g, k = Geo(), random.Random(seed)
    n, u = V3((0, -s, 0)), V3((1, 0, 0))
    o = V3((0, y, 0)) + n * .1
    P = lambda a, b, c: o + u * a + V3((0, 0, b)) + n * c
    m = max(2, round(w / 1.9))
    for i in range(m + 1):
        a = -w / 2 + .25 + (w - .5) * i / m
        g.add(beam(P(a, z - .14, 0), P(a, z - .14, d + .22), .22, .26, "beamd", q=0, ends=(0, 1), end="log", tone=.05))
    g.add(beam(P(-w / 2, z + .03, d / 2), P(w / 2, z + .03, d / 2), d, .09, "balc", up=(0, 0, 1), q=0))
    g.add(beam(P(-w / 2 - .04, z + .10, d + .02), P(w / 2 + .04, z + .10, d + .02), .14, .24, "beamd", up=(0, 0, 1), q=0, tone=.1))
    m = round(w / .235)
    for i in range(m):
        a = -w / 2 + w * (i + .5) / m
        g.add(_board(P(a, z + .60, d + .01 + .015 * (i % 2)), u, n, w / m - .035, .86, .05, "balc", tone=k.uniform(-.16, .12)))
    for sd in (-1, 1):
        for i in range(max(2, round(d / .26))):
            c = .1 + (d - .15) * (i + .5) / max(2, round(d / .26))
            g.add(_board(P(sd * (w / 2 - .02), z + .60, c), n, u * sd, .21, .86, .05, "balc", tone=k.uniform(-.16, .12)))
        g.add(beam(P(sd * w / 2, z + 1.08, 0), P(sd * w / 2, z + 1.08, d), .15, .12, "beamd", q=0, tone=.12))
    g.add(beam(P(-w / 2 - .08, z + 1.08, d + .03), P(w / 2 + .08, z + 1.08, d + .03), .19, .13, "beamd", up=(0, 0, 1), q=1, tone=.14))
    g.add(_lump(P(0, z + 1.14, d + .03), u, n, w + .1, .27, .20))
    for a in posts:
        g.add(beam(P(a, z + .1, d - .05), P(a, top(a) - .5, d - .05), .17, .17, "beamd", q=0, ends=(0, 0), tone=.06))
    return g


def simple_house(kit, M, W=4.2, L=9.0, Hg=2.5, He=4.6, k=.45, seed=1, foot=5.0, name="far", see=(1, 1, 1, 0), lamp=True, snow=.75):
    """a farmhouse further away: same shape and light, few triangles"""
    rnd = random.Random(seed)
    X, Y, Z = V3((1, 0, 0)), V3((0, 1, 0)), V3((0, 0, 1))
    ridge = He + W * k
    g = Geo()
    for o, u, n, wd, gable in (((-W, 0, 0), X, -Y, 2 * W, 1), ((-W, L, 0), -Y, -X, L, 0), ((W, 0, 0), Y, X, L, 0), ((W, L, 0), -X, Y, 2 * W, 1)):
        o = V3(o)
        g.add(panel(o - Z * foot, u, Z, n, wd, foot + Hg, 2, 2, "plaster", fn=lambda p, m, _, d: ("plaster", .55, max(d, clamp((.2 - p.z) * .5)))))
        q = Geo()
        c = [o + Z * Hg + n * .05, o + u * wd + Z * Hg + n * .05, o + u * wd + Z * He + n * .05, o + Z * He + n * .05]
        q.quad(*(q.v(p, n) for p in c))
        if gable:
            q.tri(q.v(c[3], n), q.v(c[2], n), q.v(o + u * wd / 2 + Z * ridge + n * .05, n))
        g.add(q.look("log", ao=.4, fn=lambda p, m, _, d: ("log", .42 + .1 * noise(p.x + p.y, p.z, 1, seed), d)))
        if gable:
            g.add(beam(o - u * .3 + Z * (Hg + .55) + n * .9, o + u * (wd + .3) + Z * (Hg + .55) + n * .9, .12, 1.0, "balc", up=Z, q=0))
            g.add(beam(o - u * .3 + Z * (Hg + .02) + n * .45, o + u * (wd + .3) + Z * (Hg + .02) + n * .45, .9, .12, "beamd", up=Z, q=0))
    kit.geo(g, name, M=M)
    ex = W + 1.1
    base = lambda x, y: ridge + .28 - k * (math.sqrt(x * x + .3) - .2)
    r = Geo()
    for s in (-1, 1):
        r.add(beam((0, -1.15, ridge + .05), (s * ex, -1.15, ridge + .05 - k * ex), .12, .34, "beamd", up=(s * k, 0, 1), q=0))
        q = Geo()
        q.quad(*(q.v(p, (-s * k, 0, -1)) for p in ((0, -1.1, ridge + .1), (s * ex, -1.1, ridge + .1 - k * ex), (s * ex, L + 1, ridge + .1 - k * ex), (0, L + 1, ridge + .1))))
        r.add(q.look("beamd", ao=.4, h=.3))
    kit.geo(r, name, M=M)
    xs = [-ex - .08, -ex, -ex + .22, -ex * .55, -.9, 0, .9, ex * .55, ex - .22, ex, ex + .08]
    ys = [-1.28, -1.2, -.95, L * .3, L * .7, L + .8, L + 1.1, L + 1.18]
    fy = lambda i, n: (0, .72, 1)[min(i, n - i, 2)]
    P = [[V3((x, y, base(x, y) - .1 + (snow + .1) * fy(i, len(xs) - 1) * fy(j, len(ys) - 1) * (1 + .1 * noise(x, y, 2, seed)))) for i, x in enumerate(xs)] for j, y in enumerate(ys)]
    kit.geo(grid(P).look("snow", ao=.4, fn=lambda p, n, _, d: ("snow", clamp(.4 + .5 * n.z), d)), name + "_snow", M=M)
    gl = Geo()
    gl.C = []

    def pane(c, u, n, w, h):
        ids = [gl.v(c + u * a * w / 2 + Z * b * h / 2, n) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        gl.quad(*ids)
        k_ = rnd.uniform(.75, 1.05)
        gl.C.extend([tuple(q * k_ for q in T.s2l(T.hexrgb("#FFC468")))] * 4)
        if lamp and rnd.random() < .5:
            kit.light(c + n * .4, power=1.8, n=n, R=8, M=M)
    for o, u, n, wd, gable, on in (((-W, 0, 0), X, -Y, 2 * W, 1, see[0]), ((-W, L, 0), -Y, -X, L, 0, see[1]), ((W, 0, 0), Y, X, L, 0, see[2]), ((W, L, 0), -X, Y, 2 * W, 1, see[3])):
        if not on:
            continue
        o = V3(o)
        for z in (1.35, Hg + 1.45):
            m = 4 if gable else 3
            for i in range(m):
                if rnd.random() < .82:
                    pane(o + u * wd * (i + .5) / m + Z * z + n * .09, u, n, .78, .95)
        if gable:
            pane(o + u * wd / 2 + Z * (He + .75) + n * .09, u, n, .7, .8)
    kit.glow(gl, name + "_win", M=M)


def lantern(kit, p, H=3.6, arm=.75, dirx=1, power=7.0, R=11.0, name="lantern", post=True, col=(1, .60, .24)):
    """a street lantern of black iron: post, arm, a lit glass body under a roof with snow"""
    p = V3(p)
    g = Geo()
    if post:
        g.add(lathe([(.17, -.4), (.17, .18), (.10, .30), (.065, .55), (.055, H - .3), (.075, H - .22), (.05, H)], 8).look("darkm", ao=.2).move(p))
        g.add(tube([p + V3((0, 0, H - .55)), p + V3((dirx * arm * .4, 0, H - .12)), p + V3((dirx * arm * .75, 0, H + .08)), p + V3((dirx * arm, 0, H + .02))], .035, 6).look("darkm", ao=0, h=.55))
    q = p + V3((dirx * arm, 0, H - .75)) if post else p
    r = [(.10, 0), (.17, .10), (.24, .58)]
    gl = lathe([(.0, .03), (.145, .06), (.215, .56), (0, .57)], 6)
    gl.C = [tuple(x for x in T.s2l(T.hexrgb("#FFE7A8" if v.z > .1 else "#FFC060"))) for v in gl.V]
    kit.glow(gl.move(q), name + "_glass", gain=1.0)
    f = Geo()
    f.add(lathe([(0, -.05), (.12, -.02), (.16, .06), (.12, .07)], 6).look("darkm", ao=0))
    f.add(lathe([(.28, .55), (.31, .60), (.16, .78), (.05, .84), (.03, .95), (0, .97)], 6).look("darkm", ao=0))
    for i in range(6):
        a = math.tau * i / 6
        f.add(rod((.15 * math.cos(a), .15 * math.sin(a), .05), (.235 * math.cos(a), .235 * math.sin(a), .58), .017, 4, "darkm"))
    g.add(f.move(q))
    kit.geo(g, name)
    kit.geo(lathe([(.30, .60), (.31, .64), (.22, .75), (.10, .87), (0, .90)], 8).look("snow", ao=0, h=.8).move(q), name + "_snow")
    kit.light(q + V3((0, 0, .3)), col=col, power=power, R=R)
    kit.sprites.append(dict(k="glow", p=tuple(q + V3((0, 0, .3))), r=1.5, c=(1, .62, .26), a=.55))


def spruce(H=9.0, R=2.3, tiers=7, m=8, seed=1, snow=1.0, q=1):
    """a spruce bowed down by snow: skirts of drooping boughs with blunt ends, a thick rounded quilt of snow on each, dark green ends hanging out under it"""
    k = random.Random(seed)
    g = Geo()
    g.add(lathe([(.030 * H, -.6), (.022 * H, .6), (.012 * H, H * .5)], 7).look("sprubk", ao=.3))
    for t in range(tiers):
        f = t / (tiers - .35)
        z0 = H * (.20 + .77 * f ** .95)
        r = R * (1 - f) ** .78 * k.uniform(.93, 1.05) + .10
        n = max(5, round(m * (1 - .38 * f)))
        ph = k.random() * 6
        rise = H * .10 * (1 - .45 * f)
        drop = r * (.46 + .14 * (1 - f))
        tx, ty = k.uniform(-.05, .05), k.uniform(-.05, .05)
        rows = [[] for _ in range(6)]
        for i in range(n):
            L, D = k.uniform(.84, 1.10), k.uniform(.85, 1.20)
            th = snow * (.07 + .115 * r) * k.uniform(.75, 1.25)
            for j, (da, e, dd, s_) in enumerate(((0, .66, .52, .35), (.34, .97, 1.0, 1.0), (.64, 1.0, 1.05, 1.0))):
                a = ph + math.tau * (i + da + k.uniform(-.04, .04)) / n
                c, s = math.cos(a), math.sin(a)
                rr = r * (L if j else .5 * L + .5) * e
                pt = lambda u, z: V3((c * rr * u, s * rr * u, z0 + z + (c * tx + s * ty) * rr * u))
                d = drop * D * dd
                rows[0].append(pt(.10, rise))
                rows[1].append(pt(.46, rise * .52 - d * .16 + th * s_ * .95))
                rows[2].append(pt(.72, -d * .38 + th * s_))
                rows[3].append(pt(.79, -d * .56 + th * s_ * .05))
                rows[4].append(pt(1.05 if j else .92, -d * 1.10))
                rows[5].append(pt(.42, -d * .42 - .05 * r))
        b = Geo()
        ids = [[b.v(p, (0, 0, 1)) for p in row] for row in rows]
        N_ = n * 3
        for A, B in zip(ids, ids[1:]):
            for i in range(N_):
                j = (i + 1) % N_
                b.F += [(A[i], B[i], B[j]), (A[i], B[j], A[j])]
        top = b.v((0, 0, z0 + rise * 1.25), (0, 0, 1))
        b.F += [(top, ids[0][i], ids[0][(i + 1) % N_]) for i in range(N_)]
        b.mat = ["M_Toy"] * len(b.F)
        smooth_normals(b)
        for j, row in enumerate(ids):
            for i, v in enumerate(row):
                notch = i % 3 == 0
                if j <= 2 and not (notch and j == 2):
                    b.M[v] = ("snow", None, None, .55, 1.0, clamp(.52 + .35 * b.N[v].z), None)
                elif j == 3 and not notch:
                    b.M[v] = ("sprucea", None, None, .4, 1.0, .75, None)
                else:
                    b.M[v] = ("sprucea", None, None, .7, 1.0, (.35, .35, .35, .4, .95, .0)[j], None)
        b.M[top] = ("snow", None, None, .2, 1.0, .8, None)
        g.add(b)
    g.add(lathe([(.02, H * .93), (.11, H * .965), (.07, H * 1.01), (0, H * 1.07)], 7).look("snow", ao=0, h=.7))
    return g


def far_spruce(H=8.0, R=1.9, seed=1):
    """22 triangles: a skirt and a cap, each white above and dark green below"""
    k = random.Random(seed)
    g = Geo()
    for z0, zm, z1, r, rm, n in ((.04 * H, .44 * H, 0, R, R * .46, 5), (.35 * H, .64 * H, 1.0 * H, R * .72, R * .38, 4)):
        ph = k.random() * 6
        ring = lambda z, r_, up: [g.v((math.cos(ph + math.tau * i / n) * r_, math.sin(ph + math.tau * i / n) * r_, z), (math.cos(ph + math.tau * i / n), math.sin(ph + math.tau * i / n), up)) for i in range(n)]
        A, B = ring(z0, r, .25), ring(zm, rm, .6)
        g.strip(A, B)
        if z1:
            t = g.v((0, 0, z1), (0, 0, 1))
            g.fan(t, B)
            g.M[t] = ("snow", None, None, 0, 1.0, .60, None)
        for i in A:
            g.M[i] = ("sprucea", None, None, 0, 1.0, .45, None)
        for i in B:
            g.M[i] = ("snow", None, None, 0, 1.0, .50, None)
    return g


def place(loc, yaw=0.0, scale=1.0):
    return Matrix.Translation(V3(loc)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Scale(scale, 4)
