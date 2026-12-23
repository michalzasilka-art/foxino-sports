"""Soft vinyl shapes for the fans. A piece = simple bodies (balls, tubes, rings) melted together (voxel remesh + smoothing), so there is no edge anywhere.
Axes as in Blender: the person looks towards -Y, x = their left, z up, metres. Every piece carries two colour layers: `Col` (its own colour, 0..1 sRGB) and `Msk` (1 = takes the colour the game gives)."""
import math

import bpy
import numpy as np

TAU = math.tau


def rgb(h):
    return np.array([(h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255])


def rot(ax=0, ay=0, az=0):
    ax, ay, az = (math.radians(a) for a in (ax, ay, az))
    X = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Y = np.array([[math.cos(ay), 0, math.sin(ay)], [0, 1, 0], [-math.sin(ay), 0, math.cos(ay)]])
    Z = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    return Z @ Y @ X


# ---------- simple bodies: (points, faces)
def lathe(prof, n=28, squash=(1, 1)):
    """prof = [(r, z), ...] from bottom to top; r 0 at an end = closed"""
    V, F, R = [], [], []
    for r, z in prof:
        if r < 1e-6:
            R.append([len(V)])
            V.append((0, 0, z))
        else:
            R.append(list(range(len(V), len(V) + n)))
            V += [(r * math.cos(TAU * i / n) * squash[0], r * math.sin(TAU * i / n) * squash[1], z) for i in range(n)]
    for a, b in zip(R, R[1:]):
        for i in range(n):
            j = (i + 1) % n
            if len(a) == 1:
                F.append((a[0], b[j], b[i]))
            elif len(b) == 1:
                F.append((a[i], a[j], b[0]))
            else:
                F.append((a[i], a[j], b[j], b[i]))
    return np.array(V, float), F


def ell(c, r, R=None, n=None, m=None):
    r = (r, r, r) if np.isscalar(r) else r
    q = 72 if max(r) > .1 else 40 if max(r) > .05 else 24                # (a big round thing needs many sides: the light shows every one of them)
    n, m = n or q, m or q * 7 // 12
    V, F = lathe([(math.sin(math.pi * k / m), -math.cos(math.pi * k / m)) if 0 < k < m else (0, -1 if k == 0 else 1) for k in range(m + 1)], n)
    V = V * np.array(r)
    if R is not None:
        V = V @ R.T
    return V + np.array(c), F


def bend(P, rad, k=5):
    """a soft curve through the points (Catmull-Rom), the thickness goes along"""
    Q = np.c_[np.array(P, float), np.array(rad, float)]
    E = np.r_[[2 * Q[0] - Q[1]], Q, [2 * Q[-1] - Q[-2]]]
    out = []
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]
        for j in range(k):
            t = j / k
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(E[-2])
    out = np.array(out)
    return [q[:3] for q in out], [max(.002, q[3]) for q in out]


def tube(P, rad, n=16):
    """a round tube through the points, closed with round ends; rad = one number or one per point"""
    P = [np.array(p, float) for p in P]
    rad = [rad] * len(P) if np.isscalar(rad) else list(rad)
    if len(P) > 2:
        P, rad = bend(P, rad)
    Q, S = [], []                                                       # the round ends: three rings each
    d0, d1 = (P[0] - P[1]), (P[-1] - P[-2])
    d0, d1 = d0 / np.linalg.norm(d0), d1 / np.linalg.norm(d1)
    for a in (80, 55, 28):
        Q.append(P[0] + d0 * rad[0] * math.sin(math.radians(a))), S.append(rad[0] * math.cos(math.radians(a)))
    Q += P
    S += rad
    for a in (28, 55, 80):
        Q.append(P[-1] + d1 * rad[-1] * math.sin(math.radians(a))), S.append(rad[-1] * math.cos(math.radians(a)))
    V, F, u = [], [], None
    for i, (p, r) in enumerate(zip(Q, S)):
        t = Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]
        t = t / np.linalg.norm(t)
        if u is None:
            u = np.cross(t, (0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0))
        u = u - t * np.dot(u, t)
        u = u / np.linalg.norm(u)
        w = np.cross(t, u)
        V += [p + (u * math.cos(TAU * k / n) + w * math.sin(TAU * k / n)) * r for k in range(n)]
    for i in range(len(Q) - 1):
        for k in range(n):
            j = (k + 1) % n
            F.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    F.append(tuple(reversed(range(n))))
    F.append(tuple(range((len(Q) - 1) * n, len(Q) * n)))
    return np.array(V), F


def ring(c, R0, r, R=None, n=36, m=12, flat=1.0, part=None):
    """a torus lying flat (axis z); flat = its height against its thickness; part = (from, to) degrees"""
    V, F = [], []
    a0, a1 = (0, 360) if part is None else part
    N = n if part is None else n + 1
    R0 = (R0, R0) if np.isscalar(R0) else R0
    for i in range(N):
        a = math.radians(a0 + (a1 - a0) * i / n)
        for k in range(m):
            b = TAU * k / m
            V.append(((R0[0] + r * math.cos(b)) * math.cos(a), (R0[1] + r * math.cos(b)) * math.sin(a), r * flat * math.sin(b)))
    for i in range(n):
        for k in range(m):
            j, l = (i + 1) % N, (k + 1) % m
            F.append((i * m + k, j * m + k, j * m + l, i * m + l))
    if part is not None:
        F.append(tuple(range(m)))
        F.append(tuple(reversed(range(n * m, n * m + m))))
    V = np.array(V)
    if R is not None:
        V = V @ R.T
    return V + np.array(c), F


def move(g, d=(0, 0, 0), R=None, s=1):
    V = g[0] * np.array(s)
    if R is not None:
        V = V @ R.T
    return V + np.array(d), g[1]


def join(parts):
    V, F, k = [], [], 0
    for v, f in parts:
        V.append(v)
        F += [tuple(i + k for i in q) for q in f]
        k += len(v)
    return np.concatenate(V), F


# ---------- a finished piece
def mesh(name, g):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in g[0]], [], g[1])
    me.update()
    return me


def paint(me, col, msk=0.0, shade=None):
    """col = 0xhex or f(P, N) -> n x 3; msk = number or f(P, N) -> n; shade = f(P, N) -> n (light 0..1 multiplied into the colour)"""
    n = len(me.vertices)
    P, N = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    me.vertices.foreach_get('co', P)
    me.vertices.foreach_get('normal', N)
    P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    C = np.tile(rgb(col), (n, 1)) if isinstance(col, int) else np.asarray(col(P, N), float)
    M = np.full(n, float(msk)) if np.isscalar(msk) else np.asarray(msk(P, N), float)
    S = np.ones(n) if shade is None else np.asarray(shade(P, N), float)
    for nm, A in (('Col', np.c_[C, np.ones(n)]), ('Msk', np.c_[M, S, np.zeros(n), np.ones(n)])):
        a = me.color_attributes.get(nm) or me.color_attributes.new(nm, 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.clip(A, 0, 1).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.update()
    return me


_made = {}


def melt(name, parts, col, msk=0.0, voxel=.008, smooth=6, shade=None, cut=None):
    """the bodies grown together into one soft one. cut = bodies taken away first (boolean)"""
    me = mesh(name + '_raw', join(parts))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    kill = [ob]
    m = ob.modifiers.new('r', 'REMESH')
    m.mode, m.voxel_size, m.use_smooth_shade = 'VOXEL', voxel, True
    if cut:
        co = bpy.data.objects.new(name + '_cut', mesh(name + '_cut', join(cut)))
        bpy.context.scene.collection.objects.link(co)
        kill.append(co)
        b = ob.modifiers.new('b', 'BOOLEAN')
        b.object, b.operation, b.solver = co, 'DIFFERENCE', 'EXACT'
        r2 = ob.modifiers.new('r2', 'REMESH')
        r2.mode, r2.voxel_size = 'VOXEL', voxel
    if smooth:
        s = ob.modifiers.new('s', 'SMOOTH')
        s.factor, s.iterations = .5, smooth
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    out.name = name
    for o in kill:
        d = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(d)
    return paint(out, col, msk, shade)


def plain(name, parts, col, msk=0.0, shade=None):
    """fine enough as it is (eyes, buttons, glasses)"""
    return paint(mesh(name, join(parts)), col, msk, shade)
