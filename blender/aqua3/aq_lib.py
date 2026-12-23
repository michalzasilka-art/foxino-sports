"""AQUA ISLANDS 3 (Blender B, branch aq3/b): colours and helpers. Every piece is built as the rider sees it: x = his RIGHT, y = along the river, z up, metres; `turned()` turns it into
the game's axes (rotation.y = the river's yaw, local +z = along). Needs toy_lib.py (Geo, paint) and ex_lib.py (rock, rods), both copies of the Penalties kit's."""
import json
import math
import os
import random

from mathutils import Matrix, Vector

import ex_lib as X
import toy_lib as T
from course import GAPS, HGT, LIPS, RUN, Course
from ex_lib import Q, V3, aim, beam, clamp, crag, fix, frame, lerp, rod
from toy_lib import Geo, extrude, lathe, rbox, round_outline, rpoly, sstep, tube

HERE = os.path.dirname(os.path.abspath(__file__))
K = Course()
LIFT = [K.new(K.lift(i)) for i in range(4)]
LAND = [K.new(K.land(i)) for i in range(4)]
STRIPE = K.L2 - 16
GROUND = json.load(open(os.path.join(HERE, 'ground.json')))['rows'] if os.path.exists(os.path.join(HERE, 'ground.json')) else None

T.RAMPS.update({
    'foam':   ('#FFFFFF', '#F2FBFF', '#B4DDF4', '#6FA6DA'),
    'wet':    ('#AFC0F0', '#7285CC', '#46539E', '#2C3372'),      # rock in the spray: blue-violet, the white water stands out
    'wet2':   ('#BDB9F0', '#8480CE', '#544DA2', '#332E76'),
    'mossy':  ('#B6EA62', '#6CC650', '#2F8F62', '#165E60'),
    'coral2': ('#FFB3A2', '#FF8373', '#D85480', '#8A3478'),
    'gold2':  ('#FFE884', '#FFC43A', '#DA8240', '#8A4A5E'),
    'turq':   ('#A2F4EA', '#46D2C6', '#2596A0', '#1B5E78'),
    'creamr': ('#FFFFFF', '#FBF3EA', '#CFC6E2', '#8F86BE'),
    'violet': ('#B592FF', '#8455EE', '#5636B8', '#33227A'),
    'navy':   ('#4B5AA8', '#2C3676', '#1F2454', '#15183C'),
    'pole':   ('#FFE0B0', '#D99A62', '#A2625C', '#5E3A58'),
})
T.LAB = {k: [T.oklab(T.s2l(T.hexrgb(h))) for h in v] for k, v in T.RAMPS.items()}
_HL = {}


def hexlab(h):
    if h not in _HL:
        _HL[h] = T.oklab(T.s2l(T.hexrgb(h)))
    return _HL[h]


def grad(stops, t):
    """stops [(t, '#hex'), ...] -> linear RGB at t, mixed in OKLab (never grey)"""
    if t <= stops[0][0]:
        return T.unlab(hexlab(stops[0][1]))
    for (a, p), (b, q) in zip(stops, stops[1:]):
        if t <= b:
            return T.unlab(T.mix(hexlab(p), hexlab(q), (t - a) / max(1e-9, b - a)))
    return T.unlab(hexlab(stops[-1][1]))


def own(rgb):
    """paint info of a vertex with a colour of its own"""
    return ('#', tuple(rgb))


def turned(g):
    """rider's axes -> the game's piece axes (half a turn round the upright)"""
    return g.move(rot=(0, 0, 180))


def sheet(f, us, vs, colour, mat='M_AqWave', flip=False, shut=False):
    """a smooth surface f(u, v) -> point; normals from its slope; colour(u, v, p, n) -> linear RGB. flip = look to the other side"""
    g = Geo()
    e = 1e-3
    rows = []
    for u in us:
        r = []
        for v in vs:
            p = V3(f(u, v))
            du, dv = V3(f(u + e, v)) - V3(f(u - e, v)), V3(f(u, v + e)) - V3(f(u, v - e))
            n = du.cross(dv)
            n = -n if flip else n
            i = g.v(p, n)
            g.M[i] = own(colour(u, v, p, g.N[i]))
            r.append(i)
        rows.append(r)
    for A, B in zip(rows, rows[1:]):
        g.strip(A, B, closed=shut)
    g.mat = [mat] * len(g.mat)
    return g


def even(P, step):
    """points along a path at even distances"""
    P = [V3(p) for p in P]
    L = [0.0]
    for p, q in zip(P, P[1:]):
        L.append(L[-1] + (q - p).length)
    n = max(1, round(L[-1] / step))
    out, j = [], 0
    for i in range(n + 1):
        d = L[-1] * i / n
        while j < len(P) - 2 and L[j + 1] < d:
            j += 1
        out.append(P[j].lerp(P[j + 1], clamp((d - L[j]) / max(1e-9, L[j + 1] - L[j]))))
    return out


def drop_under(g, z):
    """without the faces that lie wholly under z"""
    k = [i for i, f in enumerate(g.F) if max(g.V[j].z for j in f) > z]
    used = sorted({j for i in k for j in g.F[i]})
    new = {j: i for i, j in enumerate(used)}
    o = Geo()
    o.V, o.N, o.M = [g.V[j] for j in used], [g.N[j] for j in used], [g.M[j] for j in used]
    o.F, o.mat = [tuple(new[j] for j in g.F[i]) for i in k], [g.mat[i] for i in k]
    return o


def rope(P, rad, sides):
    """a tube whose rings never cut each other, however sharp it bends: where two would, both are turned towards each other"""
    P, n = [V3(p) for p in P], len(P)
    D = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    for _ in range(40):
        u, rings, fold = D[0].orthogonal().normalized(), [], []
        for p, t, r in zip(P, D, rad):
            u = (u - t * t.dot(u)).normalized()
            w = t.cross(u)
            rings.append([(p + (u * math.cos(k * math.tau / sides) + w * math.sin(k * math.tau / sides)) * r, u * math.cos(k * math.tau / sides) + w * math.sin(k * math.tau / sides)) for k in range(sides)])
        for i in range(n - 1):
            d = (P[i + 1] - P[i]).normalized()
            if min((b[0] - a[0]).dot(d) for a, b in zip(rings[i], rings[i + 1])) < 0.15 * (P[i + 1] - P[i]).length:
                fold.append(i)
        if not fold:
            break
        for i in fold:
            m = (D[i] + D[i + 1]).normalized()
            D[i], D[i + 1] = (D[i] + m).normalized(), (D[i + 1] + m).normalized()
    g = Geo()
    I = [[g.v(*q) for q in R] for R in rings]
    for A, B in zip(I, I[1:]):
        g.strip(A, B)
    g.fan(g.v(P[0] - D[0] * rad[0] * 0.55, -D[0]), I[0])
    g.fan(g.v(P[-1] + D[-1] * rad[-1] * 0.55, D[-1]), I[-1])
    return same_way(g)


def same_way(g):
    """a triangle that looks the other way than its neighbours (its corners' normals fooled the winding) is turned round"""
    at = [tuple(round(c, 4) for c in p) for p in g.V]
    for _ in range(4):
        E = {}
        for i, f in enumerate(g.F):
            for a, b in ((0, 1), (1, 2), (2, 0)):
                E.setdefault((at[f[a]], at[f[b]]), []).append(i)
        bad = {i for i, f in enumerate(g.F) if sum(len(E[(at[f[a]], at[f[b]])]) > 1 for a, b in ((0, 1), (1, 2), (2, 0))) > sum(len(E.get((at[f[b]], at[f[a]]), ())) > 0 for a, b in ((0, 1), (1, 2), (2, 0)))}
        if not bad:
            break
        for i in bad:
            a, b, c = g.F[i]
            g.F[i] = (a, c, b)
    return g


def foam_rope(path, r, size=0.7, seed=1, sides=None, step=None, water=None):
    """a string of round foam lumps along a path. r = radius or function(k 0 .. 1), size = how long one lump is, water = height of the water: what is under it is left away"""
    rnd = random.Random(seed)
    step = step or (3, 2, 1)[Q.l]
    P = even(path, size * (1, 1.5, 2.6)[Q.l] / step)
    n = len(P)
    m = [(rnd.uniform(0.78, 1.16), rnd.uniform(-0.18, 0.18), rnd.uniform(-0.12, 0.16)) for _ in range(n // step + 2)]
    C, rad = [], []
    for i, p in enumerate(P):
        j, w = i // step, i % step
        base = r(i / max(1, n - 1)) if callable(r) else r
        a, b = m[j], m[max(0, j - 1)]
        if w == 0 and step > 1:                                    # (between two lumps: a soft waist)
            rad.append(base * 0.66 * (a[0] + b[0]) / 2)
            C.append(p + V3((0, 0, base * (a[2] + b[2]) / 2)))
        else:
            rad.append(base * a[0] * (0.96 if step > 3 and w != step // 2 else 1.03))
            C.append(p + V3((a[1] * base, 0, a[2] * base)))
    g = rope(C, rad, sides or (7, 5, 4)[Q.l])
    if water is not None:
        g = drop_under(g, water - 0.01)
    return g.look('foam', ao=0.45, mat='M_AqFoam', fn=lambda p, n, h, d: ('foam', clamp(0.55 + 0.42 * n.z), d * 0.7))


def blob(p, r, f=None, ramp='foam', squash=(1, 1, 1)):
    """one round lump: 80 / 20 triangles"""
    f = f if f is not None else (2, 1, 1)[Q.l]
    g = Geo()
    P, F = T.geodesic(f)
    I = [g.v(V3(p) + V3((d[0] * squash[0], d[1] * squash[1], d[2] * squash[2])) * r, (d[0] / squash[0], d[1] / squash[1], d[2] / squash[2])) for d in P]
    for t in F:
        g.tri(*(I[k] for k in t))
    return g.look(ramp, ao=0.5, mat='M_AqFoam' if ramp == 'foam' else None, fn=lambda q, n, h, d: (ramp, clamp(0.5 + 0.45 * n.z), d * 0.7))
