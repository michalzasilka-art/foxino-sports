"""Mountain Bike EXTREME (Blender B, branch toy/b): the building blocks. Heavy square timber with rounded edges, crossed beams, steel plates with bolts,
cables, lattice girders, sharp rock. No knobs, no text. Needs Blender C's toy_lib.py on the path (Geo, rpoly, paint).
Blender axes: he rides along +y, x = his right, z up.
"""
import math
import random

from mathutils import Matrix, Vector

import toy_lib as T
from toy_lib import Geo, lathe, rpoly, tube

V3 = Vector
T.RAMPS.update({
    "timber": ("#D0A680", "#8C6546", "#5C4252", "#33263E"),      # heavy beams (raw, crag, rough, floor ... are Blender C's wild colours)
    "old":    ("#A4806A", "#6C4C40", "#47344C", "#281E3A"),      # the beams underneath, darker
    "deck":   ("#D6BA96", "#9C7A5A", "#6B525C", "#40304C"),      # what he rides on: clearly lighter than the beams
    "steel":  ("#F2F1EE", "#B3B6C0", "#6E7290", "#3C3E66"),
    "iron":   ("#9094A4", "#5A5E74", "#3C4060", "#232648"),
    "hazard": ("#FF9E88", "#FF5A4F", "#C9345E", "#7D2466"),      # coral = danger
    "cream2": ("#FFFDF2", "#FFF3DA", "#D9C4C8", "#94809C"),
    "lamp":   ("#FFFFF4", "#FFF1B8", "#FFD877", "#F2A84A"),
    "fire":   ("#FFD95E", "#FF8A2E", "#F03A24", "#B02238"),
    "hood":   ("#4A5380", "#2C3158", "#20224A", "#15163A"),      # dark steel, the ground of a sign
    "lip_top": ("#FF6356",) * 4,                                   # the edge of every ramp (Blender D's numbers, 22 Dec): one flat tone each
    "lip_front": ("#FF5A4F",) * 4,
    "lip_dark": ("#2D2949",) * 4,
    "foxo":   ("#FFC45C", "#FF9130", "#D9554A", "#8C2F63"),      # the riders' colours
    "foxv":   ("#B592FF", "#8B5CF6", "#5B3BC4", "#36247E"),
    "rob":    ("#FF9A86", "#FF5A4F", "#C9345E", "#7D2466"),
    "bear":   ("#A9E35C", "#3DB66B", "#1F857A", "#1A5668"),
    "hare":   ("#FF8AD0", "#E84FB5", "#9C2F9A", "#5E2278"),
    "skin":   ("#FFE3BE", "#F4BE90", "#CF8A78", "#8A5068"),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}


class Q:
    """how finely the blocks are built: 0 close, 1 from 24 m, 2 from 58 m. The same call gives the same place and the same tone in every version"""
    l = 0


def own(*p):
    """a tone of its own for every beam, taken from where it lies"""
    return random.Random(repr([round(c, 1) + 0.0 for q in p for c in q])).uniform(-0.13, 0.13)


clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
lerp = lambda a, b, t: a + (b - a) * t


def aim(g, p, R):
    g.V = [R @ v + p for v in g.V]
    g.N = [R @ n for n in g.N]
    return g


def frame(d, up=(0, 0, 1)):
    """columns: x to the right for somebody who looks against d, y up, z along d"""
    d = V3(d).normalized()
    u = V3(up).normalized()
    if abs(d.dot(u)) > 0.985:
        u = V3((0, 1, 0)) if abs(d.y) < 0.9 else V3((1, 0, 0))
    s = u.cross(d).normalized()
    return Matrix((s, d.cross(s), d)).transposed()


def beam(p0, p1, w, h=None, ramp="timber", up=(0, 0, 1), ends=(1, 1), q=1, end="raw", c=0.24, tone=None, taper=1.0, ao=0.75):
    """a square timber from p0 to p1. q 1: rounded edges (16 + 6 per end), q 0: plain (8 + 2 per end)"""
    p0, p1, h = V3(p0), V3(p1), h or w
    L = (p1 - p0).length
    a, b = w / 2, h / 2
    d = c * min(w, h)
    q = q and not Q.l
    if q:
        S = [(a, -b + d, 1, 0), (a, b - d, 1, 0), (a - d, b, 0, 1), (-a + d, b, 0, 1), (-a, b - d, -1, 0), (-a, -b + d, -1, 0), (-a + d, -b, 0, -1), (a - d, -b, 0, -1)]
    else:
        S = [(a, -b, 1, 0), (a, b, 1, 0), (a, b, 0, 1), (-a, b, 0, 1), (-a, b, -1, 0), (-a, -b, -1, 0), (-a, -b, 0, -1), (a, -b, 0, -1)]
    g = Geo()
    A = [g.v((x, y, 0), (m, n, 0)) for x, y, m, n in S]
    B = [g.v((x * taper, y * taper, L), (m, n, 0)) for x, y, m, n in S]
    for i in range(8):
        if q or i % 2 == 0:
            g.quad(A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i])
    t = own(p0, p1) if tone is None else tone
    g.look(ramp, ao=ao, fn=lambda p, n, _, k: (ramp, clamp(0.46 + 0.34 * n.z + t), k))
    for on, z, s in ((ends[0], 0, -1), (ends[1], L, 1)):
        if on:
            k = Geo()
            m = taper if s > 0 else 1.0
            k.poly([k.v((x * m, y * m, z), (0, 0, s)) for x, y, *_ in (S if q else S[::2])])
            g.add(k.look(end, h=0.72 + t * 0.6, ao=ao * 0.6))
    return aim(g, p0, frame(p1 - p0, up))


def rod(p0, p1, r, n=5, ramp="steel", h=None, ends=False, ao=0.4, r1=None):
    """a steel pipe"""
    p0, p1 = V3(p0), V3(p1)
    L = (p1 - p0).length
    n, ends = min(n, (9, 4, 3)[Q.l]), ends and Q.l < 2
    g = Geo()
    q = lambda k: V3((math.cos(math.tau * k / n), math.sin(math.tau * k / n), 0))
    A, B = [g.v(q(k) * r, q(k)) for k in range(n)], [g.v(q(k) * (r1 or r) + V3((0, 0, L)), q(k)) for k in range(n)]
    g.strip(A, B)
    if ends:
        g.poly([g.v(q(k) * r, (0, 0, -1)) for k in range(n)]), g.poly([g.v(q(k) * (r1 or r) + V3((0, 0, L)), (0, 0, 1)) for k in range(n)])
    aim(g, p0, frame(p1 - p0))
    return g.look(ramp, ao=ao, fn=lambda p, m, _, k: (ramp, h if h is not None else clamp(0.48 + 0.42 * m.z), k))


def cable(p0, p1, r=0.06, sag=0.0, n=4, k=4, ramp="iron"):
    k, n = max(1, k >> Q.l), min(n, 3) if Q.l else n
    P = [V3(p0).lerp(V3(p1), i / k) - V3((0, 0, sag * 4 * (i / k) * (1 - i / k))) for i in range(k + 1)]
    g = tube(P, r, n, dome=False)
    return g.look(ramp, ao=0, fn=lambda p, m, _, q: (ramp, clamp(0.45 + 0.5 * m.z), 0))


def plate(p, n, pts, th=0.07, ramp="steel", bolts=True, roll=0.0, br=0.055, back=False):
    """a flat steel plate with bolts: outline pts (across, up) round p, looking along n; back = closed behind (where nothing covers it)"""
    n = V3(n).normalized()
    if Q.l == 2:
        return Geo()
    if Q.l:
        bolts = False
        if len(pts) > 5:
            a, b = max(x for x, _ in pts) * 0.95, max(y for _, y in pts) * 0.95
            pts = [(a, -b), (a, b), (-a, b), (-a, -b)]
    g, m = Geo(), len(pts)
    cx, cy = sum(x for x, _ in pts) / m, sum(y for _, y in pts) / m
    R = max(math.hypot(x - cx, y - cy) for x, y in pts)
    f = [g.v((x * 0.94 + cx * 0.06, y * 0.94 + cy * 0.06, th), ((x - cx) / R * 0.25, (y - cy) / R * 0.25, 1)) for x, y in pts]
    o = [g.v((x, y, -th * 0.4), (x - cx, y - cy, 0.02)) for x, y in pts]
    g.poly(f), g.strip(f, o)
    if back:
        g.poly([g.v((x, y, -th * 0.4), (0, 0, -1)) for x, y in pts[::-1]])
    g.look(ramp, ao=0.35, fn=lambda q, k, _, d: (ramp, clamp(0.58 + 0.35 * k.z), d))
    if bolts:
        x0, x1, y0, y1 = min(x for x, _ in pts), max(x for x, _ in pts), min(y for _, y in pts), max(y for _, y in pts)
        for i in (-1, 1):
            for j in (-1, 1):                                     # four bolts, 5 triangles each
                x, y = (x0 + x1) / 2 + i * (x1 - x0) * 0.27, (y0 + y1) / 2 + j * (y1 - y0) * 0.27
                q = Geo()
                e = [(math.cos(math.tau * k / 5), math.sin(math.tau * k / 5)) for k in range(5)]
                q.fan(q.v((x, y, th + br * 0.9), (0, 0, 1)), [q.v((x + br * 1.25 * c, y + br * 1.25 * s, th), (c, s, 0.35)) for c, s in e])
                g.add(q.look("iron" if ramp != "iron" else "steel", h=0.45, ao=0.2))
    return aim(g, V3(p), frame(n, (0, 0, 1)) @ Matrix.Rotation(math.radians(roll), 3, 'Z'))


BOX = lambda w, h, c=0.25: [(w / 2, -h / 2 + c * h), (w / 2, h / 2 - c * h), (w / 2 - c * h, h / 2), (-w / 2 + c * h, h / 2), (-w / 2, h / 2 - c * h), (-w / 2, -h / 2 + c * h), (-w / 2 + c * h, -h / 2), (w / 2 - c * h, -h / 2)]
WEDGE = lambda w, h: [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h * 0.1), (w * 0.15, h / 2), (-w * 0.15, h / 2), (-w / 2, -h * 0.1)]


def crossed(a0, a1, b0, b1, w, n, q=0, ramp="old", steel=0.0):
    """two beams crossing: b lies behind a (n = the outer side); steel = size of the plate on the crossing"""
    n = V3(n).normalized()
    g = beam(V3(a0) + n * w * 0.42, V3(a1) + n * w * 0.42, w, w * 0.8, ramp, up=n, q=q, ends=(0, 0))
    g.add(beam(V3(b0) - n * w * 0.42, V3(b1) - n * w * 0.42, w, w * 0.8, ramp, up=n, q=q, ends=(0, 0)))
    if steel and not Q.l:
        g.add(plate((V3(a0) + V3(a1)) / 2 + n * (w * 0.84 + 0.02), n, BOX(steel * 1.3, steel * 0.66, 0.34), ramp="iron"))
    return g


def crag(s, seed, cuts=8, r=0.035, ramp="crag", lean=(0.0, 0.0), peak=0.5):
    """a sharp rock: a leaning slab split by steep planes, its top cut to a wedge. Stands on z 0; peak = how much the top falls to one side"""
    k = random.Random(seed)
    sx, sy, sz = s
    P = [((0, 0, -1), 0.3 * sz)]
    for i in range(cuts):
        a = math.tau * (i + k.uniform(-0.34, 0.34)) / cuts
        n = V3((math.cos(a), math.sin(a), k.uniform(0.02, 0.30))).normalized()
        P.append((n, math.hypot(n.x * sx, n.y * sy) / 2 * k.uniform(0.74, 1.0) + n.z * sz * 0.30))
    t = k.uniform(0, math.tau)
    for q, up in ((peak, 0.92), (-peak * 0.8, 0.98), (0.0, 1.0)):
        a = t + (0.0 if q else 1.5)
        n = V3((q * math.cos(a), q * math.sin(a), 1) if q else (0.35 * math.cos(a), 0.35 * math.sin(a), 1)).normalized()
        P.append((n, sz * n.z * up + abs(q) * 0.10 * math.hypot(sx, sy)))
    g = rpoly(P, 0.0 if Q.l else r * min(s), 1, tilt=0.03)
    g.cull(lambda c, n: c.z > -0.12 * sz and n.z > -0.95)
    if any(lean):
        g.deform(lambda p: (p.x + lean[0] * p.z, p.y + lean[1] * p.z, p.z))
    tone = {}

    def fn(p, n, h, d):
        t = tone.setdefault((round(n.x, 1), round(n.y, 1)), k.uniform(-0.12, 0.12))
        return ramp, clamp(0.36 + 0.46 * n.z + 0.12 * p.z / sz + t), d
    return g.look(ramp, ao=0.8, fn=fn)


def deck(P, W, step=0.44, jag=0.16, th=0.13, ramp="deck", under=True, gap=0.035, seed=3, ends=True, box=False):
    """planks across the curve P = [(y, z)]; W(y) = ridden width; every plank ends a little differently.
    gap = metres between them, a number or a function of y; box = with front and back faces (where one can look through)"""
    gap = gap if callable(gap) else (lambda y, k=gap: k)
    k = random.Random(seed)
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + math.dist(a, b))

    def at(s):
        i = max(0, min(len(P) - 2, next((j - 1 for j, l in enumerate(L) if l > s), len(P) - 2)))
        t = (s - L[i]) / (L[i + 1] - L[i])
        return V3((0, lerp(P[i][0], P[i + 1][0], t), lerp(P[i][1], P[i + 1][1], t)))
    n = round(L[-1] / step)
    cut = [k.uniform(0.68, 1.32) for _ in range(n)]                # rough boards: no two are equally wide
    cut = [sum(cut[:i]) / sum(cut) for i in range(n)] + [1.0]
    g = Geo()
    for i in range(n):
        a, b = at(L[-1] * cut[i]), at(L[-1] * cut[i + 1])
        d = (b - a).normalized()
        o = d * gap(a.y) / 2
        a, b = a + o, b - o
        u = V3((0, -d.z, d.y))
        w = W((a.y + b.y) / 2) / 2
        x0, x1 = -w - k.uniform(0, jag), w + k.uniform(0, jag)
        t = k.choice((-0.34, -0.20, -0.10, -0.04, 0.02, 0.08, 0.16, 0.28))
        q = Geo()
        c = [V3((x, 0, 0)) + p for p in (a, b) for x in (x0, x1)]
        q.quad(*(q.v(c[j], u) for j in (0, 1, 3, 2)))
        if ends:
            for j, m, s in ((0, 2, -1), (1, 3, 1)):
                q.quad(*(q.v(p, (s, 0, 0)) for p in (c[j], c[m], c[m] - u * th, c[j] - u * th)))
        q.look(ramp, ao=0.35, fn=lambda p, m, _, e, t=t: (ramp if abs(m.x) < 0.5 else "raw", clamp(0.60 + t + (0.0 if abs(m.x) < 0.5 else 0.1)), e))
        if box:
            r = Geo()
            for j, m, s in ((0, 1, -1), (2, 3, 1)):
                r.quad(*(r.v(p, d * s) for p in (c[j], c[m], c[m] - u * th, c[j] - u * th)))
            q.add(r.look("old", h=0.42, ao=0.2))
        if under:
            r = Geo()
            r.quad(*(r.v(c[j] - u * th, -u) for j in (0, 1, 3, 2)))
            q.add(r.look("old", h=0.2, ao=0.3))
        g.add(q)
    return g


def rail(P, x, w, h, up=0.0, ramp="timber", n=8, flat=False):
    """a beam that follows the curve P at x (a number or a function of y)"""
    X = x if callable(x) else (lambda y: x)
    g = Geo()
    n = (n if isinstance(n, tuple) else (n, max(3, n // 2), max(2, n // 3)))[Q.l]
    idx = [round(i * (len(P) - 1) / n) for i in range(n + 1)]
    C = [V3((X(P[i][0]), P[i][0], P[i][1])) for i in idx]
    D = [(C[min(i + 1, n)] - C[max(i - 1, 0)]).normalized() for i in range(n + 1)]
    c = 0.2 * min(w, h)
    a, b = w / 2, h
    e = 0 if Q.l or flat else c
    S = [(a, 0, 1, 0), (a, b - e, 1, 0), (a - e, b, 0, 1), (-a + e, b, 0, 1), (-a, b - e, -1, 0), (-a, 0, -1, 0), (-a, 0, 0, -1), (a, 0, 0, -1)]
    rows = []
    for p, d in zip(C, D):
        s = d.cross(V3((0, 0, 1))).normalized()
        u = s.cross(d)
        rows.append([g.v(p + s * x_ + u * (y_ + up), s * m + u * k) for x_, y_, m, k in S])
    for A, B in zip(rows, rows[1:]):
        for i in ((0, 1, 2, 3, 4, 6) if e else (0, 2, 4, 6)):
            g.quad(A[i], A[i + 1], B[i + 1], B[i])
    for r_, d in ((rows[0], -D[0]), (rows[-1], D[-1])):
        g.poly([g.v(g.V[i], d) for i in r_[:6]])
    return g.look(ramp, ao=0.5, fn=lambda p, m, _, k: (ramp, clamp(0.5 + 0.35 * m.z), k))


def stripes(p0, p1, w, h, n, up=(0, 0, 1), slant=0.5, cols=("hazard", "cream2")):
    """the danger edge: a beam of slanting blocks in coral and cream (slanting on the two h sides)"""
    p0, p1 = V3(p0), V3(p1)
    L = (p1 - p0).length
    n = (n, max(3, n // 2 | 1), 3)[Q.l]
    g = Geo()
    a, b = w / 2, h / 2

    def z_(i, y):
        return 0.0 if i == 0 else L if i == n else L * i / n + slant * L / n * y / b
    for i in range(n):
        q = Geo()
        for xa, ya, xb, yb, nx, ny in ((a, -b, a, b, 1, 0), (a, b, -a, b, 0, 1), (-a, b, -a, -b, -1, 0), (-a, -b, a, -b, 0, -1)):
            q.quad(*(q.v((x, y, z_(j, y)), (nx + 0.12 * x / a, ny + 0.12 * y / b, 0)) for x, y, j in ((xa, ya, i), (xb, yb, i), (xb, yb, i + 1), (xa, ya, i + 1))))
        for on, z, s in ((i == 0, 0, -1), (i == n - 1, L, 1)):
            if on:
                q.quad(*(q.v((x, y, z), (0, 0, s)) for x, y in ((a, -b), (a, b), (-a, b), (-a, -b))))
        c = cols[i % 2]
        g.add(q.look(c, ao=0.25, fn=lambda p, m, _, k, c=c: (c, 0.66, k)))
    return aim(g, p0, frame(p1 - p0, up))


LIP_W, LIP_H, LIP_PAIR = 0.35, 0.30, 0.44                       # the edge of every ramp: how deep, how high in front, one coral and one dark stripe together


def lip_edge(a, b, back, up, l=None, x0=-0.10):
    """the edge of a ramp, the same on all ramps: a = its upper front edge on his left, b on his right; back = towards him along the ramp. 60 % coral, 40 % dark, slanted;
    the stripes are the face itself (nothing lies on top of it) and run on from the top over the front. Light versions: pairs 1.6 and 3 times as wide"""
    a, b, y, n = V3(a), V3(b), V3(back).normalized(), V3(up).normalized()
    x, L = (b - a).normalized(), (b - a).length
    p = LIP_PAIR * (1, 1.6, 3.0)[Q.l if l is None else l]

    def cut(P):                                                   # only what lies on the board, 0 .. L
        for lim, s in ((0.0, 1), (L, -1)):
            R = []
            for (u, v), (c, d) in zip(P, P[1:] + P[:1]):
                if (u - lim) * s >= 0:
                    R.append((u, v))
                if ((u - lim) * s > 1e-9) != ((c - lim) * s > 1e-9) and abs(c - u) > 1e-9:
                    R.append((lim, v + (d - v) * (lim - u) / (c - u)))
            P = [q for i, q in enumerate(R) if math.dist(q, R[i - 1]) > 1e-4]
        return P
    g = Geo()
    for d, w, sl, nn, tone in ((y, LIP_W, 0.28, n, "lip_top"), (-n, LIP_H, -0.24, -y, "lip_front")):
        for i in range(-2, 2 * int(L / p + 3)):
            u0, u1 = (x0 + p * (i // 2) + p * q for q in ((0.60, 1.0) if i % 2 else (0.0, 0.60)))
            P = cut([(u0, 0.0), (u1, 0.0), (u1 + sl, w), (u0 + sl, w)])
            if len(P) > 2:
                k = Geo()
                k.poly([k.v(a + x * u + d * v, nn) for u, v in P])
                g.add(k.look("lip_dark" if i % 2 else tone, h=0.5, ao=0))
    return g


def truss(p0, p1, w, h, bays, r=0.075, up=(0, 0, 1), ramp="steel", n=5, faces=(0, 1, 2, 3), w1=None, h1=None, rz=0.6, zn=3):
    """a square lattice girder: four pipes, zigzag on the faces"""
    p0, p1 = V3(p0), V3(p1)
    L = (p1 - p0).length
    w1, h1 = w1 or w, h1 or h
    if Q.l == 2:                                                  # far away: one solid bar
        return beam(p0, p1, w * 0.8, h * 0.8, "iron", up=up, q=0, taper=w1 / w, end="iron", tone=0.05)
    if Q.l:
        faces, bays, r, n = faces[:1], bays // 2 | 1, r * 1.15, 3
    C = lambda i, t: V3(((1, 1, -1, -1)[i] * lerp(w, w1, t) / 2, (-1, 1, 1, -1)[i] * lerp(h, h1, t) / 2, L * t))
    g = Geo()
    for i in range(4):
        g.add(rod(C(i, 0), C(i, 1), r, n, ramp, ends=True))
    for f in faces:
        a, b = f, (f + 1) % 4
        for k in range(bays):
            s, e = (a, b) if (k + f) % 2 else (b, a)
            g.add(rod(C(s, k / bays), C(e, (k + 1) / bays), r * rz, zn, ramp))
    g.M = [None] * len(g.V)
    aim(g, p0, frame(p1 - p0, up))
    return g.look(ramp, ao=0.35, fn=lambda p, m, _, k: (ramp, clamp(0.50 + 0.40 * m.z), k))


def cup():
    """the steel cup of a flare: its own node (Flare_1 ...), origin at its foot, the flame stands at z 0.42"""
    return lathe([(0, 0), (0.10, 0), (0.17, 0.10), (0.20, 0.42), (0.15, 0.42), (0.10, 0.25), (0, 0.24)], (7, 5, 4)[Q.l]).look("iron", ao=0.4)


def flame():
    """only for my pictures: Coder 3 draws the real fire"""
    g = Geo()
    for r, z, h, lean, y in ((0.20, 0.26, 1.75, 0.34, 0.0), (0.15, 0.30, 1.15, 0.10, 0.10), (0.13, 0.30, 0.95, 0.62, -0.08), (0.08, 0.9, 1.5, 0.46, 0.05)):
        f = lathe([(r * 0.5, z), (r * 1.3, z + 0.22 * h), (r * 0.75, z + h * 0.60), (0, z + h)], 5)
        f.deform(lambda p: (p.x + lean * max(0, p.z - 0.3) ** 1.25, p.y + y, p.z))
        g.add(fix(f, lambda p, n: ("fire", 1.1 - (p.z - 0.3) / 1.7 * 1.3), mat="M_ToyGlow"))
    return g


def stake(p0, p1, w, cut=1.5, ramp="timber", up=(0, 1, 0), side=1, clamps=(0.35, 0.95)):
    """a heavy square post, hewn to a blade by one long slanting cut (the cut looks to the side side * x), iron clamps under it. p1 = the point of the blade"""
    p0, p1 = V3(p0), V3(p1)
    L = (p1 - p0).length
    g = Geo()
    a = w / 2
    e = 0.24 * w
    if Q.l:
        S = [(a, -a, 1, 0), (a, a, 1, 0), (a, a, 0, 1), (-a, a, 0, 1), (-a, a, -1, 0), (-a, -a, -1, 0), (-a, -a, 0, -1), (a, -a, 0, -1)]
    else:
        S = [(a, -a + e, 1, 0), (a, a - e, 1, 0), (a - e, a, 0, 1), (-a + e, a, 0, 1), (-a, a - e, -1, 0), (-a, -a + e, -1, 0), (-a + e, -a, 0, -1), (a - e, -a, 0, -1)]
    zt = lambda x: L - cut * (0.5 + side * x / w) ** 0.85 if 0.5 + side * x / w > 1e-6 else L
    A, B = [g.v((x, y, 0), (m, n, 0)) for x, y, m, n in S], [g.v((x, y, zt(x)), (m, n, 0)) for x, y, m, n in S]
    for i in range(0, 8, 2 if Q.l else 1):
        g.quad(A[i], A[(i + 1) % 8], B[(i + 1) % 8], B[i])
    t = own(p0, p1)
    g.look(ramp, ao=0.75, fn=lambda p, n, _, k: (ramp, clamp(0.44 + 0.34 * n.z + t), k))
    c = Geo()
    c.poly([c.v((x, y, zt(x)), (side * cut, 0, w)) for x, y, *_ in (S[::2] if Q.l else S)])
    g.add(c.look("raw", h=0.62, ao=0.1))
    aim(g, p0, frame(p1 - p0, up))
    d = (p1 - p0).normalized()
    for q in clamps if Q.l < 2 else ():
        c = p1 - d * (cut + q)
        g.add(beam(c - d * 0.11, c + d * 0.11, w * 1.10, w * 1.10, "iron", up=up, q=0, end="iron", tone=0.08))
    return g


def cliff(s, seed, lean=(0, 0)):
    """a raw edge of rock: leaning slabs of different height, split from each other"""
    k = random.Random(seed)
    g = crag(s, seed, 7, lean=lean, peak=0.95 if s[2] < 4 else 0.6)
    for i, (h, w) in enumerate(((0.74, 0.72), (0.50, 0.62), (0.32, 0.50))[:(3, 2, 1)[Q.l]]):
        a = k.uniform(0, 1.2) + i * 2.2
        g.add(crag((s[0] * w, s[1] * w, s[2] * h), seed * 7 + i, 6, 0.0, lean=(lean[0] * 1.3, lean[1]), peak=1.0).move((math.cos(a) * s[0] * 0.42, math.sin(a) * s[1] * 0.42, -0.1)))
    return g


def fix(g, f, ao=0.0, mat=None):
    """paint now, by the piece's own points: f(p, n) -> (ramp, height); it may be moved afterwards"""
    for i, (p, n) in enumerate(zip(g.V, g.N)):
        r, h = f(p, n)
        g.M[i] = (r, 0, 1, ao, 1.0, clamp(h), None)
    if mat:
        g.mat = [mat] * len(g.mat)
    return g


def curve(f, y0, y1, n=40):
    return [(lerp(y0, y1, i / n), f(lerp(y0, y1, i / n))) for i in range(n + 1)]
