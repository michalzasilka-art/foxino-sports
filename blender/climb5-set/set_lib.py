"""What every piece of the Summit Club set shares (Blender H). Blender axes while building: x = right on the screen, z = up, -y = toward the lens.
file 'own' (gear, board): three.js x right, y up, z toward the lens. file 'world' (camp, summit): turned round like Blender F's walls (x = -X, z = -d), so it goes straight into the game.
Every point carries its colour and in the alpha how open the place is (Blender F's shader makes the violet corners from it)."""
import math
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'climb5-wall')]
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree
import toy_lib as T
from toy_lib import Geo, extrude, hexrgb, lathe, oklab, rbox, round_outline, s2l, tube
from vol import Grid, noise, smax, smin, sst
from mt_lib import write_glb

# light, base, shade, deep (the last two only for the height's gradient: the corners come from the alpha)
NEW = {
    'hold':   ('#FFFFFF', '#D2D2D2', '#9A9A9A', '#6A6A6A'),      # tinted by the game with the climber's colour
    'metal':  ('#E4F0FF', '#A9BEDD', '#6F83AE', '#475686'),
    'cream':  ('#FFFDF4', '#F6ECD6', '#D9C6B4', '#A08BA6'),
    'ink':    ('#5A50A8', '#37306F', '#262052', '#19153A'),
    'board':  ('#B98257', '#8C5A3E', '#633B3A', '#3C2540'),
    'plank':  ('#E2B27C', '#C48A58', '#95603F', '#5E3A44'),
    'rope':   ('#FFC46A', '#F08A28', '#C25A22', '#7A3142'),
    'ropeb':  ('#8FD0FF', '#2F8BE6', '#2560B8', '#223A80'),
    'white':  ('#FFFFFF', '#EFF3FB', '#C3CEE8', '#8F9BC8'),
    'orange': ('#FFB072', '#F4702C', '#C2482C', '#7C2C42'),
    'teal':   ('#7FE6DC', '#1FA8A6', '#157A8C', '#184A6E'),
    'red':    ('#FF8E78', '#E0463C', '#A62E42', '#661F48'),
    'blue':   ('#8FC4FF', '#2F72D8', '#2650A8', '#222F72'),
    'yellow': ('#FFE48A', '#F2B82C', '#C98432', '#84503F'),
    'purple': ('#C9A8FF', '#8A5AE0', '#6240AE', '#3E2A78'),
    'dark':   ('#6E7496', '#444A6C', '#2F3352', '#20233C'),
    'snow':   ('#FFFFFF', '#F2F7FF', '#CFDDF6', '#9FB2E0'),
    'ice':    ('#F4FDFF', '#BFE6F8', '#7FBBE4', '#4A7FBE'),
    'stone':  ('#D9CFC0', '#A79F96', '#7A7490', '#565078'),
    'char':   ('#6B5A5E', '#43363F', '#2C2433', '#1D1828'),
    'green':  ('#B4D878', '#6FA94C', '#3F7A56', '#2A4F5C'),
    'pine':   ('#7FC48A', '#2F7F5A', '#1D5550', '#163A4A'),
    'magenta': ('#FF9AD8', '#E84FB5', '#B23394', '#6E2272'),
    'gold':   ('#FFE680', '#FFC928', '#E89428', '#96552F'),
    'royal':  ('#86AEFF', '#2F6BFF', '#2A4CD0', '#23278A'),
    'flameo': ('#FFE27A', '#FF9A2E', '#F4562A', '#C22A3A'),
    'flamey': ('#FFFBD8', '#FFE05A', '#FFB02E', '#FF7A2A'),
}
T.RAMPS.update(NEW)
T.LAB.update({k: [oklab(s2l(hexrgb(h))) for h in v] for k, v in NEW.items()})
GAIN = 0.62                                                       # the game's sun is 1.95 bright: colours in the file are how much of it comes back
_r = random.Random(7)
_DIRS = []
for _i in range(72):
    _z = 1 - 2 * (_i + .5) / 72
    _a = _i * 2.399963
    _DIRS.append(V3((math.sqrt(1 - _z * _z) * math.cos(_a), math.sqrt(1 - _z * _z) * math.sin(_a), _z)))


def vol(f, lo, hi, vox, tris, blur=0, drop=None):
    """a distance function f(x, y, z) -> a smooth Geo with few triangles, its normals from the volume itself"""
    g = Grid(lo, hi, vox).fill(f)
    if blur:
        g.blur(blur)
    P, N, I = g.mesh(tris, drop)
    G = Geo()
    G.V, G.N, G.M = [V3(map(float, p)) for p in P], [V3(map(float, n)) for n in N], [None] * len(P)
    G.F = [tuple(map(int, t)) for t in I.reshape(-1, 3)]
    G.mat = ['M_Toy'] * len(G.F)
    G.grid = g
    return G


def cut_z(g, z, snap=.006):
    """a clean line round the piece at the height z, so that two colours meet there without a blur. -> the points of the lower side (paint them first)"""
    V, N, F, mat, key, on = [], [], [], [], {}, []

    def flat(v):                                                      # on the line; points closer than 4 mm become one
        v = V3((v.x, v.y, z))
        for w in on:
            if (w - v).length < .004:
                return w.copy()
        on.append(v)
        return v.copy()
    for i, v in enumerate(g.V):
        if abs(v.z - z) < snap:
            g.V[i] = flat(v)
    side = [0 if v.z == z else 1 if v.z > z else -1 for v in g.V]

    def pt(k, s, v, n):
        if (k, s) not in key:
            key[(k, s)] = len(V)
            V.append(v.copy())
            N.append(n.copy())
        return key[(k, s)]

    def mid(a, b):
        t = (z - g.V[a].z) / (g.V[b].z - g.V[a].z)
        v = flat(g.V[a].lerp(g.V[b], t))
        return (min(a, b), max(a, b)), v, g.N[a].lerp(g.N[b], t).normalized()
    for f, m in zip(g.F, g.mat):
        for s in (1, -1):
            if all(side[i] * s <= 0 for i in f):
                continue
            P = []
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]
                if side[a] * s >= 0:
                    P.append(pt(a, s, g.V[a], g.N[a]))
                if side[a] * side[b] < 0:
                    k, v, n = mid(a, b)
                    P.append(pt(k, s, v, n))
            for i in range(1, len(P) - 1):
                a, b, c = V[P[0]], V[P[i]], V[P[i + 1]]
                if (b - a).cross(c - a).length > 1e-9:
                    F.append((P[0], P[i], P[i + 1]))
                    mat.append(m)
    g.V, g.N, g.F, g.mat, g.M = V, N, F, mat, [None] * len(V)
    return [i for (k, s), i in key.items() if s < 0]


def fix(g):
    """the paint is decided where the thing was built, not where it is put later"""
    zs = [p.z for p in g.V]
    lo, hi = min(zs), max(zs)
    for i, (r, z0, z1, ao, gn, h, fn) in enumerate(g.M):
        if fn:
            g.M[i] = (r, z0, z1, ao, gn, h, (lambda p, n, hh, d, a=g.V[i].copy(), b=g.N[i].copy(), fn=fn: fn(a, b, hh, d)))
        elif h is None and z0 is None:
            g.M[i] = (r, z0, z1, ao, gn, .86 * (g.V[i].z - lo) / max(1e-6, hi - lo) + .07 + .14 * g.N[i].z, None)
    return g


# --- distance functions (numpy)
def box3(x, y, z, a, b, c, r):
    qx, qy, qz = np.abs(x) - a + r, np.abs(y) - b + r, np.abs(z) - c + r
    return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r


def ell(x, y, z, a, b, c):
    k = np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2)
    return (k - 1) * min(a, b, c)


def cap3(x, y, z, p, q, r):
    p, q = np.array(p, np.float32), np.array(q, np.float32)
    d = q - p
    t = np.clip(((x - p[0]) * d[0] + (y - p[1]) * d[1] + (z - p[2]) * d[2]) / max(1e-9, float(d @ d)), 0, 1)
    return np.sqrt((x - p[0] - t * d[0]) ** 2 + (y - p[1] - t * d[1]) ** 2 + (z - p[2] - t * d[2]) ** 2) - r


def paint(g, ground=False, reach=.35, bias=.006, floor=0.0, gain=GAIN, dirs=_DIRS):
    """-> [(r, g, b, open)] linear"""
    zs = [p.z for p in g.V]
    lo, hi = min(zs), max(zs)
    V, F = [tuple(p) for p in g.V], list(g.F)
    if ground:
        k = len(V)
        V += [(-60, -60, floor), (60, -60, floor), (60, 60, floor), (-60, 60, floor)]
        F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    tree = BVHTree.FromPolygons(V, F)
    out = []
    for p, n, m in zip(g.V, g.N, g.M):
        ramp, z0, z1, ao, gn, h, fn = m
        if h is None:
            a, b = lo if z0 is None else z0, hi if z1 is None else z1
            h = .86 * (p.z - a) / max(1e-6, b - a) + .07 + .14 * n.z
        dark = 0.0
        if ao > 0:
            s = w = 0.0
            o = p + n * bias
            for d in dirs:
                c = d.dot(n)
                if c < .1:
                    continue
                w += c
                hit = tree.ray_cast(o, d, reach)
                if hit[0] is not None:
                    s += c * (1 - hit[3] / reach) ** .7
            dark = min(1.0, ao * max(0.0, s / w - .05) * 1.25)
        if fn:
            ramp, h, dark = fn(p, n, h, dark)
        q = T.shade_of(ramp, h, 0, gn)
        out.append((*(min(1.0, c * (gain or 1)) for c in q), 1 - .92 * dark))
    return out


def parts(g, world=False, **kw):
    """Geo -> [(material, (P, N, C, I))] in the file's axes"""
    C = np.array(paint(g, **kw), np.float32)
    P, N = np.array([tuple(v) for v in g.V], np.float64), np.array([tuple(v) for v in g.N], np.float64)
    s = -1 if world else 1
    P, N = (np.stack([s * a[:, 0], a[:, 2], -s * a[:, 1]], 1) for a in (P, N))
    F, M, out = np.array(g.F), np.array(g.mat), []
    for m in sorted(set(g.mat)):
        u, i = np.unique(F[M == m], return_inverse=True)
        out.append((m, (P[u], N[u], C[u] * [[1 / GAIN] * 3 + [1] * (C.shape[1] - 3)] if m == 'M_ToyFar' else C[u], i.reshape(-1, 3))))          # (M_ToyFar: no light falls on it, the colour is seen as it is)
    return out


def node(name, g, at=None, world=False, info=None, **kw):
    n = dict(name=name, mesh=parts(g, world, **kw))
    if at is not None:
        s = -1 if world else 1
        n['at'] = (s * at[0], at[2], -s * at[1])
    if info is not None:
        a = np.concatenate([m[1][0] for m in n['mesh']])
        info[name] = dict(tris=len(g.F), min=[round(float(v), 3) for v in a.min(0)], max=[round(float(v), 3) for v in a.max(0)])
    return n


def grad(ramp, a, b, lo=.2, hi=.95, axis=2):
    return lambda p, n, h, d: (ramp, lo + (hi - lo) * max(0, min(1, (p[axis] - a) / (b - a))) + .10 * n.z, d)


def ring_of(a, b, r, n, sides, squash=1.0):
    """a closed ring (torus) in the x-z plane"""
    g, R = Geo(), []
    for i in range(n):
        t = math.tau * i / n
        e = V3((math.cos(t), 0, math.sin(t)))
        c = V3((a * e.x, 0, b * e.z))
        q = V3((e.x / a, 0, e.z / b)).normalized()
        R.append([g.v(c + q * r * math.cos(k * math.tau / sides) + V3((0, r * squash * math.sin(k * math.tau / sides), 0)), q * math.cos(k * math.tau / sides) + V3((0, math.sin(k * math.tau / sides) / squash, 0))) for k in range(sides)])
    for i in range(n):
        g.strip(R[i], R[(i + 1) % n])
    return g


def loop(path, r, sides):
    """a tube along a closed line"""
    P = [V3(p) for p in path]
    n, g, R = len(P), Geo(), []
    T0 = [(P[(i + 1) % n] - P[i - 1]).normalized() for i in range(n)]
    c = sum(P, V3((0, 0, 0))) / n
    w = V3((0, 0, 0))
    for i in range(n):
        w += (P[i] - c).cross(P[(i + 1) % n] - c)
    w.normalize()
    for p, t in zip(P, T0):
        u = t.cross(w).normalized()
        v = t.cross(u)
        R.append([g.v(p + (u * math.cos(k * math.tau / sides) + v * math.sin(k * math.tau / sides)) * r, u * math.cos(k * math.tau / sides) + v * math.sin(k * math.tau / sides)) for k in range(sides)])
    for i in range(n):
        g.strip(R[i], R[(i + 1) % n])
    return g


def smooth_path(P, n, closed=False):
    """a soft line through the points (Catmull-Rom), n steps from point to point"""
    P = [V3(p) for p in P]
    k, out = len(P), []
    for i in range(k if closed else k - 1):
        a, b, c, d = (P[(i + j) % k] if closed else P[max(0, min(k - 1, i + j))] for j in (-1, 0, 1, 2))
        for s in range(n):
            t = s / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def rope(path, r=.012, ramp='rope', sides=6, pitch=.055, per=None, ends=True):
    """a kernmantle rope: a round tube whose colour winds round it in two soft strands (in the points: `per` rings for each turn)"""
    P = [V3(p) for p in path]
    g = tube(P, r, sides, dome=ends)
    s = [0.0]
    for a, b in zip(P, P[1:]):
        s.append(s[-1] + (b - a).length)
    rows = [s[min(i // sides, len(s) - 1)] for i in range(len(g.V))]
    for i in range(len(g.V)):
        t = rows[i] / pitch + (i % sides) / sides
        k = .5 + .5 * math.cos(math.tau * t)
        g.M[i] = (ramp, None, None, .8, 1.0, .25 + .65 * k, None)
    return g


def wall_tree(name):
    """Blender F's finished piece (unpack.cjs has read it out of sports/snow/models/climb5) as something to measure on: BVH tree in my building axes"""
    import json
    J = json.load(open(os.path.join('C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/h-tmp/climb', 'plain-' + name + '.json')))
    return BVHTree.FromPolygons([(-x, z, y) for x, y, z in J['V']], J['F'])


_gt = {}


def ground(x, d, name='foot-1', z=3.0):
    """height of the ground at x, d metres in front of the plane of the holds"""
    if name not in _gt:
        _gt[name] = wall_tree(name)
    h = _gt[name].ray_cast(V3((x, -d, z)), V3((0, 0, -1)))
    return h[0].z if h[0] is not None else None


def seen(N, eyes, skip=(), alone=False, seed=3, proof=()):
    """takes away the faces no lens ever sees: turned away from every eye, or behind something else from all of them. A face stays when one of its four points is seen from one eye, and so do its neighbours over an edge.
    N = the pieces of the file, eyes in the file's axes. skip = pieces that move or are see-through: they neither hide anything nor lose faces; alone = every piece hides only itself.
    proof = other eyes: from each 1,500 looks go out, and what they meet first stays; the last third only counts what is missing then (printed)"""
    names = [n for n in N if n.get('mesh') and not any(n['name'].startswith(k) for k in skip)]
    out = {}
    eyes = np.array(eyes, np.float64)[np.random.RandomState(seed).permutation(len(eyes))]
    EY = [V3(e) for e in eyes]
    for group in ([[n] for n in names] if alone else [names]):
        T0, L, o = [], [], 0
        for n in group:
            at = np.array(n.get('at') or (0, 0, 0), np.float64)
            for i, (m, (P, _, _, I)) in enumerate(n['mesh']):
                L.append((n, i, m, o, len(I)))
                T0.append((np.asarray(P, np.float64) + at)[np.asarray(I)])
                o += len(I)
        T_ = np.concatenate(T0)
        tree = BVHTree.FromPolygons([tuple(p) for p in T_.reshape(-1, 3)], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(o)])
        nor = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])
        nor /= np.maximum(np.linalg.norm(nor, axis=1, keepdims=True), 1e-12)
        c = T_.mean(1)
        pts = np.stack([c] + [.75 * T_[:, k] + .25 * c for k in range(3)], 1) + nor[:, None] * .002
        front = ((eyes[None] - c[:, None]) * nor[:, None]).sum(2) > 0                                       # faces x eyes
        ok = np.zeros(o, bool)
        for i in range(o):
            Q = [V3(p) for p in pts[i]]
            for e in np.nonzero(front[i])[0]:
                for q in Q:
                    v = EY[e] - q
                    d = v.length
                    if tree.ray_cast(q, v / d, d)[0] is None:
                        ok[i] = True
                        break
                if ok[i]:
                    break
        _, w = np.unique(np.round(T_.reshape(-1, 3) / .0005).astype(np.int64), axis=0, return_inverse=True)
        ed = {}
        for i, t in enumerate(w.reshape(-1, 3).tolist()):
            for a, b in ((0, 1), (1, 2), (2, 0)):
                ed.setdefault((min(t[a], t[b]), max(t[a], t[b])), []).append(i)
        keep, any_ = ok.copy(), front.any(1)
        for v in ed.values():
            if any(ok[i] for i in v):
                for i in v:
                    keep[i] |= any_[i]
        rs, miss, hits, where = np.random.RandomState(9), 0, 0, []
        for ie, e in enumerate(proof):
            aim = T_[rs.randint(0, o, 1500)].mean(1) + rs.uniform(-.02, .02, (1500, 3))
            for t in aim:
                d = V3(t) - V3(e)
                h = tree.ray_cast(V3(e), d.normalized())
                if h[0] is not None and front_of(T_[h[2]], e):
                    hits += 1
                    if not keep[h[2]] and ie < len(proof) * 2 // 3:
                        keep[h[2]] = True
                    elif not keep[h[2]]:
                        miss += 1
                        where.append((next(n['name'] for n, _, _, a, k in L if a <= h[2] < a + k), round(float(np.degrees(np.arcsin(min(1, np.sqrt(area(T_[h[2]])) / h[3])))), 2)))
        if len(proof):
            print('KIT holes', miss, 'of', hits, 'looks', sorted(where, key=lambda w: -w[1])[:8], '(piece, size in degrees)')
        for n, i, m, a, k in L:
            P, Nn, C, I = n['mesh'][i][1]
            q = keep[a:a + k] if m not in ('M_ToyLeaf', 'M_ToyFlag') else np.ones(k, bool)
            u, j = np.unique(np.asarray(I)[q], return_inverse=True)
            n['mesh'][i] = (m, (np.asarray(P)[u], np.asarray(Nn)[u], np.asarray(C)[u], j.reshape(-1, 3))) if len(u) else None
            x, y = out.get(n['name'], (0, 0))
            out[n['name']] = (x + k, y + int(q.sum()))
        for n in group:
            n['mesh'] = [m for m in n['mesh'] if m]
    print('KIT faces', out)
    return N


def area(t):
    return float(np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0]))) / 2


def front_of(t, e):
    return float(np.cross(t[1] - t[0], t[2] - t[0]) @ (np.array(e) - t[0])) > 0


def around(lo, hi, n, seed=1):
    """n places in a box, spread evenly"""
    k = np.arange(1, n + 1)[:, None]
    return (np.array(lo) + np.array(hi) * 0 + ((k * np.array([.8191725134, .6710436067, .5497004779]) + seed * .137) % 1) * (np.array(hi) - np.array(lo))).tolist()
