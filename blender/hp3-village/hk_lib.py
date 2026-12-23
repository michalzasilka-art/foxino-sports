"""Halfpipe EXTREME (Blender G, hp3/g): the light building blocks of the pieces that go into the game.
Everything is numbers first: a Bag of triangles with one normal and one daylight colour per corner and three materials:
  T = M_Toy (wood, stone, steel, plaster), S = M_Snow (Coder 3's snow material), G = M_ToyGlow (lit windows and lamps).
Ride-on pieces are authored as (d, s, z): d = metres to his right, s = the way he rides, z = up, all from the piece's origin; Bag.turned() turns them into
the file's axes (he rides towards Blender -Y, his right is -X). Pieces beside the course are authored directly with their front at -y.
"""
import json
import math
import os
import random
import sys

import numpy as np
from mathutils import Matrix
from mathutils import Vector as V3
from mathutils.bvhtree import BVHTree

HEX = dict(
    snow='E9F1FC', run='F8FBFF', rut='DDE8F8', broke='C6DAF4', broke2='AFCAEE', ice='D3EAFB',
    log='5C3D2C', log2='4C3226', beam='402921', board='7C5439', board2='66432F', frame='B08762', gate='6B4731',
    plaster='E4D8C5', plaster2='C9BEB4', stone='8B8896', stone2='6C6D84', stone3='A6A3AE', dark='2E3148',
    shutg='2F5F4F', shutb='70342A', door='70412A', pane='26335F', pane2='5A72B4', lit='FFC566', lit2='FFE2A0',
    red='C92F2B', red2='A3222A', cream='F0E3CC', steel='8F9AB4', steel2='5C6480', iron='34384F', tyre='1F2236', rock='5B6078', rock2='40435C',
    wood='6D4630', wood2='4C3024', bark='563C31', bark2='3D2B29', raw='D9A66C', raw2='B47C4C', green='1F5A4C', green2='14403F', green3='2B6E58', coral='FF5A4A', gold='E8B84A', copper='4F8276')


def _l(v):
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def col(h, k=1.0):
    """a name or hex -> linear colour, k = lighter / darker"""
    if not isinstance(h, str):
        return tuple(min(1, x * k) for x in h)
    h = HEX.get(h, h)
    return tuple(min(1, _l(int(h[i:i + 2], 16) / 255) * k) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = col(a), col(b)
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def sst(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def h2(x, y):
    v = math.sin(x * 127.1 + y * 311.7) * 43758.5453
    return v - math.floor(v)


def noise(x, y):
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    a, b = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (h2(i, j) * (1 - a) + h2(i + 1, j) * a) * (1 - b) + (h2(i, j + 1) * (1 - a) + h2(i + 1, j + 1) * a) * b


X, Y, Z = V3((1, 0, 0)), V3((0, 1, 0)), V3((0, 0, 1))


class Bag:
    def __init__(s):
        s.V, s.N, s.C, s.F, s.M, s.lamps = [], [], [], [], [], []      # lamps = pools of light the code lays on the snow: (point, reach, k)

    def __len__(s):
        return len(s.F)

    def tri(s, pts, c, out, m='T', ns=None):
        p = [V3(q) for q in pts]
        n = (p[1] - p[0]).cross(p[2] - p[0])
        if n.length < 1e-7:
            return s
        n.normalize()
        cs = [col(q) for q in c] if isinstance(c, list) else [col(c)] * 3
        if n.dot(V3(out)) < 0:
            p, n, cs = [p[0], p[2], p[1]], -n, [cs[0], cs[2], cs[1]]
            ns = [ns[0], ns[2], ns[1]] if ns else None
        k = len(s.V)
        s.V += p
        s.N += [V3(q).normalized() for q in ns] if ns else [n] * 3
        s.C += cs
        s.F.append((k, k + 1, k + 2))
        s.M.append(m)
        return s

    def quad(s, pts, c, out, m='T', ns=None):
        """four corners in a ring; c = one colour or a list of four; out = roughly where its front looks"""
        p = [V3(q) for q in pts]
        n = (p[2] - p[0]).cross(p[3] - p[1])
        if n.length < 1e-7:
            return s
        n.normalize()
        cs = [col(q) for q in c] if isinstance(c, list) else [col(c)] * 4
        ns = [V3(q).normalized() for q in ns] if ns else [n] * 4
        if n.dot(V3(out)) < 0:
            p, cs = p[::-1], cs[::-1]
            ns = [-q if q is n else q for q in ns][::-1] if ns[0] is n else ns[::-1]
        k = len(s.V)
        s.V += p
        s.N += ns
        s.C += cs
        for t in ((0, 1, 2), (0, 2, 3)):
            if (p[t[1]] - p[t[0]]).cross(p[t[2]] - p[t[0]]).length > 1e-6:
                s.F.append(tuple(k + i for i in t))
                s.M.append(m)
        return s

    def box(s, o, u, v, w, a, b, c, co, skip='', m='T', tone=(1.0, .86, .62), snow=False):
        """a box in the frame o + u v w; a, b, c = its from-to along them. Faces: L R (u - +), F B (v - +), D T (w - +). tone = top, sides, underside; snow = its top is snow"""
        o, u, v, w = V3(o), V3(u), V3(v), V3(w)
        P = lambda i, j, k: o + u * a[i] + v * b[j] + w * c[k]
        c0 = col(co)
        for f, n, q, t in (('L', -u, ((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)), 1), ('R', u, ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), 1), ('F', -v, ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), 1), ('B', v, ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), 1),
                           ('D', -w, ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)), 2), ('T', w, ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), 0)):
            if f not in skip:
                sn = snow and f == 'T'
                s.quad([P(*i) for i in q], 'snow' if sn else col(c0, tone[t]), n, 'S' if sn else m)
        return s

    def beam(s, p0, p1, w, h, co, up=Z, skip='', m='T', tone=(1.0, .86, .62)):
        """a square beam from p0 to p1 (its middle line), w wide, h high; skip: L R sides, D T, F B ends"""
        p0, p1 = V3(p0), V3(p1)
        d = (p1 - p0).normalized()
        r = d.cross(V3(up)).normalized()
        return s.box(p0, r, d, r.cross(d), (-w / 2, w / 2), (0, (p1 - p0).length), (-h / 2, h / 2), co, skip, m, tone)

    def cap(s, o, u, v, a, b, h, w=Z, inset=.3, m='S', c='snow', soft=True):
        """a cushion of snow (10 triangles) on a flat place"""
        o, u, v, w = V3(o), V3(u), V3(v), V3(w)
        i0, i1 = min(inset, (a[1] - a[0]) * .33), min(inset, (b[1] - b[0]) * .33)
        lo = [o + u * x + v * y for x, y in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1]))]
        hi = [o + u * x + v * y + w * h for x, y in ((a[0] + i0, b[0] + i1), (a[1] - i0, b[0] + i1), (a[1] - i0, b[1] - i1), (a[0] + i0, b[1] - i1))]
        mid = sum(lo, V3()) / 4
        nl = [((p - mid) - w * (p - mid).dot(w)).normalized() + w * .35 for p in lo]
        nh = [((p - mid) - w * (p - mid).dot(w)).normalized() * .45 + w for p in hi]
        s.quad(hi, c, w, m, nh)
        for i in range(4):
            j = (i + 1) % 4
            s.quad([lo[i], lo[j], hi[j], hi[i]], c, (lo[i] + lo[j]) / 2 - mid, m, [nl[i], nl[j], nh[j], nh[i]])
        return s

    def sheet(s, P, co, up=Z, m='S', close=False):
        """rows of points -> one smooth skin; co = a colour or f(point, normal, i, j); m = a material or f(i, j)"""
        n, k = len(P), len(P[0])
        A = np.array([[tuple(q) for q in r] for r in P], float)
        fn = np.zeros((n, k, 3))
        F = []
        for i in range(n - 1):
            for j in range(k if close else k - 1):
                q = (j + 1) % k
                a, b, c, d = A[i, j], A[i, q], A[i + 1, q], A[i + 1, j]
                v = np.cross(c - a, d - b)
                for ii, jj in ((i, j), (i, q), (i + 1, q), (i + 1, j)):
                    fn[ii, jj] += v
                F.append((i, j, q))
        u = np.array(tuple(up)) if up is not None else None
        if u is not None and (fn @ u).sum() < 0:
            fn, flip = -fn, True
        elif u is None:                                                 # a tube: outwards from its middle line
            mid = A.mean(1, keepdims=True)
            flip = ((A - mid) * fn).sum() < 0
            fn = -fn if flip else fn
        else:
            flip = False
        L = np.linalg.norm(fn, axis=-1, keepdims=True)
        fn = fn / np.maximum(L, 1e-12)
        ms = m if callable(m) else (lambda i, j: m)
        ids = {}

        def vid(i, j, mm):
            if (i, j, mm) not in ids:
                ids[i, j, mm] = len(s.V)
                p, nn = V3(A[i, j]), V3(fn[i, j])
                s.V.append(p), s.N.append(nn), s.C.append(col(co(p, nn, i, j) if callable(co) else co))
            return ids[i, j, mm]
        for i, j, q in F:
            mm = ms(i, j)
            a, b, c, d = vid(i, j, mm), vid(i, q, mm), vid(i + 1, q, mm), vid(i + 1, j, mm)
            T = [(a, b, c), (a, c, d)] if np.linalg.norm(A[i, j] - A[i + 1, q]) <= np.linalg.norm(A[i, q] - A[i + 1, j]) else [(a, b, d), (b, c, d)]
            for t in T:
                if (s.V[t[1]] - s.V[t[0]]).cross(s.V[t[2]] - s.V[t[0]]).length > 1e-7:
                    s.F.append(t if not flip else (t[0], t[2], t[1]))
                    s.M.append(mm)
        return s

    def lathe(s, prof, n, co, at=(0, 0, 0), axis=Z, m='T', ph=0.0, flat=False, arc=(0, 1)):
        """rings (radius, height) round an axis; co = one colour, a list per ring, or f(point, normal, i, j)"""
        axis = V3(axis).normalized()
        u = axis.orthogonal().normalized() if abs(axis.z) < .99 else X.copy()
        v = axis.cross(u)
        at = V3(at)
        full = arc == (0, 1)
        A = [math.tau * (arc[0] + (arc[1] - arc[0]) * (j + ph) / n) for j in range(n if full else n + 1)]
        P = [[at + axis * z + (u * math.cos(a) + v * math.sin(a)) * max(r, 1e-4) for a in A] for r, z in prof]
        f = (lambda p, nn, i, j: co[i]) if isinstance(co, list) else co
        if flat:
            for i in range(len(P) - 1):
                for j in range(n):
                    q = (j + 1) % len(A)
                    mid = at + axis * (prof[i][1] + prof[i + 1][1]) / 2
                    cc = (P[i][j] + P[i][q] + P[i + 1][q] + P[i + 1][j]) / 4
                    out = cc - mid if (cc - mid).length > 1e-3 else axis
                    if prof[i][1] == prof[i + 1][1]:
                        out = axis if prof[i][0] > prof[i + 1][0] else -axis
                    a, b = (f(P[i][j], out, i, j), f(P[i + 1][j], out, i + 1, j)) if callable(f) else (f, f)
                    s.quad([P[i][j], P[i][q], P[i + 1][q], P[i + 1][j]], [a, a, b, b], out, m)
            return s
        k = len(s.F)
        s.sheet(P, f, None if full else (sum((r[len(r) // 2] for r in P), V3()) / len(P) - at), m, close=full)
        del k
        return s

    def add(s, b, M=None):
        k = len(s.V)
        if M is None:
            s.V += b.V
            s.N += b.N
        else:
            R = M.to_3x3()
            s.V += [M @ v for v in b.V]
            s.N += [(R @ n).normalized() for n in b.N]
        s.C += b.C
        s.F += [(a + k, c + k, d + k) for a, c, d in b.F]
        s.M += b.M
        s.lamps += [((M @ V3(p)) if M is not None else V3(p), r, q) for p, r, q in b.lamps]
        return s

    def turned(s):
        """(d, s, z) -> the axes of the file: he rides towards -Y, his right is -X"""
        return Bag().add(s, Matrix.Rotation(math.pi, 4, 'Z'))

    def shade(s, reach=.5, k=.42, floor=None, mats='T'):
        """fine dark in the cracks only: short rays from every painted corner"""
        T = BVHTree.FromPolygons([tuple(v) for v in s.V], s.F)
        for i, (v, n) in enumerate(zip(s.V, s.N)):
            o = v + n * .012
            u = n.orthogonal().normalized()
            w = n.cross(u)
            a = t = 0.0
            for d in _DIRS:
                q = u * d[0] + w * d[1] + n * d[2]
                t += d[2]
                h = T.ray_cast(o, q, reach)
                if h[0] is not None and h[1].dot(q) < 0:
                    a += d[2] * (1 - h[3] / reach)
            s._ao = getattr(s, '_ao', {})
            s._ao[i] = a / t
        ms = {}
        for f, m in zip(s.F, s.M):
            for q in f:
                ms[q] = m
        s.C = [tuple(x * (1 - k * s._ao[i]) for x in c) if ms.get(i, '-') in mats else c for i, c in enumerate(s.C)]
        return s


_DIRS = [(math.cos(t) * math.sin(e), math.sin(t) * math.sin(e), math.cos(e)) for e, m in ((.25, 4), (.7, 8), (1.15, 10)) for t in [math.tau * (i + .3) / m for i in range(m)]]


# ------------------------------------------------------------------ parts of houses
def window(b, c, u, n, w=.95, h=1.2, lit=False, q=0, shut=None, sill=True, bars=True, frame='frame', reach=5.0):
    """2 + 2 + 4 + 4 + 4 triangles near, 4 far. c = the middle of the pane on the wall"""
    c, u, n = V3(c), V3(u).normalized(), V3(n).normalized()
    P = lambda a, z, o: c + u * a + Z * z + n * o
    R = lambda a0, a1, z0, z1, o: [P(a0, z0, o), P(a1, z0, o), P(a1, z1, o), P(a0, z1, o)]
    f = .10
    b.win = getattr(b, 'win', [0, 0])
    b.win = [b.win[0] + 1, b.win[1] + int(lit)]
    b.quad(R(-w / 2 - f, w / 2 + f, -h / 2 - f, h / 2 + f, .05), frame, n)
    if lit:
        b.quad(R(-w / 2, w / 2, -h / 2, h / 2, .075), ['lit2', 'lit2', 'lit', 'lit'], n, 'G')
        b.lamps.append((c + n * 1.7, reach, .5))
    else:
        b.quad(R(-w / 2, w / 2, -h / 2, h / 2, .075), ['pane', 'pane', 'pane2', 'pane'], n)
    if q:
        return b
    if bars:
        b.quad(R(-.03, .03, -h / 2, h / 2, .10), frame, n)
        b.quad(R(-w / 2, w / 2, h * .12, h * .12 + .055, .092), frame, n)
    if shut:
        sw = w * .5
        for sd in (-1, 1):
            a = sd * (w / 2 + f + sw / 2 + .02)
            b.quad(R(a - sw / 2, a + sw / 2, -h / 2 - .06, h / 2 + .06, .07), [col(shut, 1.12), col(shut, .9), col(shut, .8), col(shut, 1.0)], n)
    if sill:
        z = -h / 2 - f
        b.quad([P(-w / 2 - .2, z + .02, .24), P(w / 2 + .2, z + .02, .24), P(w / 2 + .14, z + .13, .15), P(-w / 2 - .14, z + .13, .15)], 'snow', n + Z, 'S')
        b.quad([P(-w / 2 - .14, z + .13, .15), P(w / 2 + .14, z + .13, .15), P(w / 2 + .14, z + .15, .05), P(-w / 2 - .14, z + .15, .05)], 'snow', Z, 'S')
    return b


def logs(b, o, u, n, z0, z1, span, ch=.36, co='log', seed=1, top=1.0):
    """a wall of squared timber: one quad per course, light along its upper edge and dark in the joint. span(z) = from-to along u"""
    o, u, n = V3(o), V3(u), V3(n)
    m = max(1, round((z1 - z0) / ch))
    for i in range(m):
        a, c = z0 + (z1 - z0) * i / m, z0 + (z1 - z0) * (i + 1) / m
        A, B = span(a), span(c)
        if A[1] - A[0] < .05:
            continue
        t = (.92 + .22 * h2(i, seed)) * (top if i < m - 1 else top * .8)
        e = mix(co, 'log2', .7 * h2(i * 3.1, seed + 2))
        lo, hi, hi2 = col(e, .50 * t), col(e, 1.16 * t), col(e, .98 * t)
        b.quad([o + u * A[0] + Z * a, o + u * A[1] + Z * a, o + u * B[1] + Z * c, o + u * B[0] + Z * c], [lo, lo, hi, hi2], n)
    return b


def balcony(b, o, u, n, L, z, q=0, depth=1.05, high=.95, co='board', posts=4, step=.42, seed=1, roof=None):
    """a balcony of old boards with snow on its rail. o = its left end on the wall"""
    o, u, n = V3(o), V3(u), V3(n)
    P = lambda a, d, h: o + u * a + n * d + Z * (z + h)
    b.quad([P(0, 0, -.16), P(L, 0, -.16), P(L, depth, -.16), P(0, depth, -.16)], col('beam', .7), -Z)
    b.quad([P(0, depth, -.18), P(L, depth, -.18), P(L, depth, .06), P(0, depth, .06)], 'beam', n)
    m = 1 if q else max(2, round(L / step))
    for i in range(m):
        a0, a1 = L * i / m, L * (i + 1) / m
        t = .82 + .36 * h2(i, seed + 7)
        z0 = .06 if (i % 2 == 0 or q) else .14
        b.quad([P(a0, depth, z0), P(a1, depth, z0), P(a1, depth, high), P(a0, depth, high)], [col(co, .70 * t), col(co, .95 * t), col(co, 1.05 * t), col(co, .82 * t)], n)
    b.quad([P(0, depth - .05, .0), P(L, depth - .05, .0), P(L, depth - .05, high), P(0, depth - .05, high)], col(co, .62), -n)
    for a, sd in ((0, -1), (L, 1)):
        b.quad([P(a, 0, -.16), P(a, depth, -.16), P(a, depth, high), P(a, 0, high)], [col(co, .6), col(co, .75), col(co), col(co, .8)], u * sd)
    b.quad([P(-.06, depth + .10, high - .01), P(L + .06, depth + .10, high - .01), P(L + .06, depth + .04, high + .16), P(-.06, depth + .04, high + .16)], 'snow', n + Z * .5, 'S')
    b.quad([P(-.06, depth + .04, high + .16), P(L + .06, depth + .04, high + .16), P(L + .06, depth - .14, high + .02), P(-.06, depth - .14, high + .02)], 'snow', Z - n * .3, 'S')
    b.quad([P(.02, .02, .10), P(L - .02, .02, .10), P(L - .02, depth - .06, .16), P(.02, depth - .06, .16)], 'snow', Z, 'S')
    if not q:
        for i in range(posts):
            a = .08 + (L - .16) * i / (posts - 1)
            h = roof(a) if roof else 2.2
            b.beam(P(a, depth - .10, .05), P(a, depth - .10, h), .13, .13, 'beam', up=n, skip='FBD')
    return b


def icicles(b, p0, p1, n, seed=1, lo=.18, hi=.75):
    p0, p1 = V3(p0), V3(p1)
    for i in range(n):
        f = (i + .15 + .7 * h2(i, seed)) / n
        p = p0.lerp(p1, f)
        L, r = lo + (hi - lo) * h2(i * 1.7, seed + 4) ** 2, .05 + .035 * h2(i, seed + 9)
        ring = [p + V3((math.cos(a) * r, math.sin(a) * r, .04)) for a in (.4, 2.5, 4.6)]
        for j in range(3):
            q = (j + 1) % 3
            m = (ring[j] + ring[q]) / 2 - p
            b.tri([ring[j], ring[q], p - Z * L], ['ice', 'ice', 'snow'], m, 'S', [ring[j] - p, ring[q] - p, m])
    return b


def chimney(b, p, z0, z1, w=.85, q=0):
    p = V3(p)
    o = V3((p.x, p.y, 0))
    b.box(o, X, Y, Z, (-w / 2, w / 2), (-w / 2, w / 2), (z0, z1), 'stone', 'DT', tone=(1, .95, .6))
    b.box(o, X, Y, Z, (-w / 2 - .12, w / 2 + .12), (-w / 2 - .12, w / 2 + .12), (z1, z1 + .14), 'stone2', 'T' if q else 'T')
    b.cap(o + Z * (z1 + .14), X, Y, (-w / 2 - .12, w / 2 + .12), (-w / 2 - .12, w / 2 + .12), .34, inset=.22)
    return b


# ------------------------------------------------------------------ out of here
MATN = dict(T='M_Toy', S='M_Snow', G='M_ToyGlow', C='M_ToyCloth')


def to_object(b, name, parent=None, at=(0, 0, 0)):
    import bpy
    used = sorted({i for f in b.F for i in f})
    new = {o: i for i, o in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([b.V[i] for i in used], [], [tuple(new[i] for i in f) for f in b.F])
    ms = [m for m in 'TSGC' if m in b.M]
    for m in ms:
        mt = bpy.data.materials.get(MATN[m])
        if not mt:
            mt = bpy.data.materials.new(MATN[m])
            mt.use_nodes = True
            mt.use_backface_culling = True
            nt = mt.node_tree
            bs = nt.nodes.get('Principled BSDF')
            ca = nt.nodes.new('ShaderNodeVertexColor')
            ca.layer_name = 'Color'
            nt.links.new(ca.outputs['Color'], bs.inputs['Base Color'])
            bs.inputs['Roughness'].default_value = .85 if m == 'S' else .6
        me.materials.append(mt)
    me.polygons.foreach_set('material_index', [ms.index(m) for m in b.M])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    at_ = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    at_.data.foreach_set('color', [x for i in used for x in (*b.C[i], 1.0)])
    me.color_attributes.active_color = at_
    me.update()
    me.normals_split_custom_set_from_vertices([b.N[i] for i in used])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = at
    if parent:
        ob.parent = parent
    return ob


def empty(name, parent=None, at=(0, 0, 0)):
    import bpy
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = at
    if parent:
        o.parent = parent
    return o


def clear():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(path):
    import bpy
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_extras=False, export_vertex_color='MATERIAL', export_normals=True, export_apply=True, export_animations=False)


def lamps_json(b):
    """game axes, from the piece's origin: x, z, height, reach, strength"""
    return [[round(p.x, 2), round(-p.y, 2), round(p.z, 2), r, k] for p, r, k in b.lamps]


def tris(b):
    return dict(all=len(b.F), **{m: b.M.count(m) for m in 'TSGC' if m in b.M})
