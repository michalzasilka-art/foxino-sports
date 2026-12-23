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
    """Blender F's finished piece (unpacked, from his build folder) as something to measure on: BVH tree in my building axes"""
    import json
    import struct
    p = os.path.join('C:/Users/micha/Pictures/Claude Folder/Blender Lanes/work/f-tmp/wall', name + '.glb')
    b = open(p, 'rb').read()
    n = struct.unpack('<I', b[12:16])[0]
    J, B = json.loads(b[20:20 + n]), b[28 + n:]

    def acc(i):
        a = J['accessors'][i]
        v = J['bufferViews'][a['bufferView']]
        t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]
        k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    V, F = [], []
    for m in J['meshes']:
        for q in m['primitives']:
            if J['materials'][q['material']]['name'] in ('M_ToyFar', 'M_ToyLeaf'):
                continue
            P, I = acc(q['attributes']['POSITION']), acc(q['indices']).reshape(-1, 3) + len(V)
            V += [(-x, z, y) for x, y, z in P.tolist()]
            F += I.tolist()
    return BVHTree.FromPolygons(V, F)


_gt = {}


def ground(x, d, name='foot-1', z=3.0):
    """height of the ground at x, d metres in front of the plane of the holds"""
    if name not in _gt:
        _gt[name] = wall_tree(name)
    h = _gt[name].ray_cast(V3((x, -d, z)), V3((0, 0, -1)))
    return h[0].z if h[0] is not None else None
