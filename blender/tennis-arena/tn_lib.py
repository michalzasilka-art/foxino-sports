"""Tennis arena (Blender G, tn2/g): building blocks. Everything is numbers first: a Bag of triangles with one normal and one daylight colour per corner.
Axes here (Blender): x = to Foxino's right, y = away from Foxino (Rob's end is +y), z = up, 0 0 0 = the middle of the court. In the file (glTF): x, up = y, z = towards Foxino.
Materials: T M_Toy, S M_ToyShiny, L M_ToyMetal, C M_ToyCloth, G M_ToyGlow, A / B M_ToyShiny_A / _B (the racket's frame, its colour can be changed)."""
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
    court='3C93EF', courtn='2F7FE2', courtr='66B2F8', court2='2A60D6', court3='2352C2', clay='1B3FA0', line='F7F6FF', grass='4FB06A',      # the field: normal, at the net, where they run; the ground round it, towards its edge, the edge; the green strip
    wall='6A43CC', wall_d='3C2790', wall_l='8A63E6', vio='8B5CF6', lilac='B9A3F5', cap='F1EBFF', cap_d='B7A9E0', orange='FF8A2A', orange_l='FFB45C', orange_d='D9554A',
    step='7D6BB8', step_l='A596D8', step_d='4A3B8C', seat='6D43CF', seat_d='45288F', seat2='5735AE', stair='B9AEDD', stair_d='7F72B4',
    net='2A2670', ink='221C46', ink2='322A63', steel='A3B0CC', steel_d='6B7394', steel_dd='4C4F80', white='FFFFFF', cream='FFF3DA', roof='EEE8FF', roof_u='B7A8EA', roof_ud='7F6CCB',
    coral='FF6B5E', coral_d='CC3F6E', teal='2BC3C9', teal_d='12776F', sky='4CC3FF', lime='D6F23A', lime_d='8FBF2E', gold='FFC928', gold_l='FFE88C', gold_d='E08A2C', gold_dd='8C4A2F',
    wood='C98A4E', wood_d='8A5436', wood_l='E8B478', green='2C8C62', green_d='175A55', green_l='58B77C', snow='F1F5FF', snow_d='BFCBF2', tree1='3E9A5A', tree2='9BD66A', tree3='2F8A66', tree4='6CC27A', treeb='24507A', hill1='5DA59B', hill2='9CCB9A', hill3='7FA9D6', hill4='A9CBE6', lamp='FFF6D8', lampg='FFE9A8', red='E8413F')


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
                s.quad([P(*i) for i in q], 'snow' if sn else col(c0, tone[t]), n, 'T' if sn else m)
        return s

    def beam(s, p0, p1, w, h, co, up=Z, skip='', m='T', tone=(1.0, .86, .62)):
        """a square beam from p0 to p1 (its middle line), w wide, h high; skip: L R sides, D T, F B ends"""
        p0, p1 = V3(p0), V3(p1)
        d = (p1 - p0).normalized()
        r = d.cross(V3(up)).normalized()
        return s.box(p0, r, d, r.cross(d), (-w / 2, w / 2), (0, (p1 - p0).length), (-h / 2, h / 2), co, skip, m, tone)

    def cap(s, o, u, v, a, b, h, w=Z, inset=.3, m='T', c='snow', soft=True):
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

    def sheet(s, P, co, up=Z, m='T', close=False):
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

    def lathe(s, prof, n, co, at=(0, 0, 0), axis=Z, m='T', ph=0.0, flat=False, arc=(0, 1), turn=False):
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
        k, kv = len(s.F), len(s.V)
        s.sheet(P, f, None if full else (sum((r[len(r) // 2] for r in P), V3()) / len(P) - at), m, close=full)
        if turn:                                                    # a ring whose inner side is the longer one: the guess 'outwards' was wrong
            s.F[k:] = [(a, d, c) for a, c, d in s.F[k:]]
            s.N[kv:] = [-q for q in s.N[kv:]]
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

    def one(s, keep='G'):
        """everything in one material (M_Toy) but the ones in keep: one draw"""
        ms = {}
        for f, m in zip(s.F, s.M):
            for q in f:
                ms[q] = m
        s.C = [tuple(x * y for x, y in zip(c, col(BASE[ms[i]]))) if ms.get(i) in BASE and ms[i] not in keep else c for i, c in enumerate(s.C)]
        s.M = [m if m in keep else 'T' for m in s.M]
        return s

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


# ------------------------------------------------------------------ round things
def grad(top, mid, low, z0, z1):
    """the guide's soft gradient: a colour by height"""
    a, b, c = col(top), col(mid), col(low)

    def f(p, n=None, i=0, j=0):
        t = clamp((p.z - z0) / max(1e-6, z1 - z0))
        return tuple(c[k] + (b[k] - c[k]) * t * 2 if t < .5 else b[k] + (a[k] - b[k]) * (t * 2 - 1) for k in range(3))
    return f


def ofc(co):
    return co if callable(co) else (lambda p, n=None, i=0, j=0: col(co))


def rbox(b, o, u, v, w, a, bb, c, r, co, m='T', skip=''):
    """a box with round edges (44 triangles, shades round): o + u v w, from-to along each, r = edge. skip: faces L R F B D T that nobody sees (their edges stay)"""
    o, u, v, w = V3(o), V3(u), V3(v), V3(w)
    lo, hi = (a[0], bb[0], c[0]), (a[1], bb[1], c[1])
    r = min(r, *(.49 * (h - l) for l, h in zip(lo, hi)))
    f = ofc(co)
    ax = (u, v, w)

    def P(s, k):                                                # the corner of the sign triple s that belongs to the face along axis k
        q = [(hi[i] if s[i] > 0 else lo[i]) if i == k else (hi[i] - r if s[i] > 0 else lo[i] + r) for i in range(3)]
        return o + u * q[0] + v * q[1] + w * q[2]
    N = lambda s, k: ax[k] * s[k]
    names = {(0, -1): 'L', (0, 1): 'R', (1, -1): 'F', (1, 1): 'B', (2, -1): 'D', (2, 1): 'T'}
    for k in range(3):
        i, j = [q for q in range(3) if q != k]
        for sg in (-1, 1):
            if names[k, sg] in skip:
                continue
            S = []
            for si, sj in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                s = [0, 0, 0]
                s[k], s[i], s[j] = sg, si, sj
                S.append(s)
            p = [P(s, k) for s in S]
            b.quad(p, [f(q, ax[k] * sg) for q in p], ax[k] * sg, m)
    for k in range(3):                                          # edges along axis k
        i, j = [q for q in range(3) if q != k]
        for si in (-1, 1):
            for sj in (-1, 1):
                A, B = [0, 0, 0], [0, 0, 0]
                A[k], B[k] = -1, 1
                A[i] = B[i] = si
                A[j] = B[j] = sj
                p = [P(A, i), P(B, i), P(B, j), P(A, j)]
                n = [N(A, i), N(B, i), N(B, j), N(A, j)]
                b.quad(p, [f(q, x) for q, x in zip(p, n)], n[0] + n[2], m, n)
    for s in [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]:
        p, n = [P(s, k) for k in range(3)], [N(s, k) for k in range(3)]
        b.tri(p, [f(q, x) for q, x in zip(p, n)], n[0] + n[1] + n[2], m, n)
    return b


def tube(b, pts, r, n, co, m='T', ends='rr', up=Z, close=False):
    """a round pipe along points; r = one radius or one per point; ends: r = round, f = flat, o = open"""
    P = [V3(p) for p in pts]
    k = len(P)
    R = list(r) if isinstance(r, (list, tuple)) else [r] * k
    f = ofc(co)
    T = []
    for i in range(k):
        a, c = P[(i - 1) % k] if close or i else P[0], P[(i + 1) % k] if close or i < k - 1 else P[-1]
        T.append((c - a).normalized())
    e = V3(up)
    if abs(e.dot(T[0])) > .95:
        e = T[0].orthogonal()
    e = (e - T[0] * e.dot(T[0])).normalized()
    rows, tt = [], []
    for i in range(k):
        e = (e - T[i] * e.dot(T[i])).normalized()
        g = T[i].cross(e)
        ring = lambda q, rr, e=e, g=g: [q + (e * math.cos(math.tau * j / n) + g * math.sin(math.tau * j / n)) * rr for j in range(n)]
        if i == 0 and not close and ends[0] == 'r':
            rows += [ring(P[0] - T[0] * R[0] * .62, R[0] * .38), ring(P[0] - T[0] * R[0] * .38, R[0] * .80)]
        rows.append(ring(P[i], R[i]))
        if i == k - 1 and not close and ends[1] == 'r':
            rows += [ring(P[i] + T[i] * R[i] * .38, R[i] * .80), ring(P[i] + T[i] * R[i] * .62, R[i] * .38)]
    if close:
        rows.append(rows[0])
    s0 = len(b.V)
    b.sheet(rows, f, None, m, close=True)
    if close:                                                   # the seam: the same normals on both sides
        idx = {}
        for i in range(s0, len(b.V)):
            idx.setdefault(tuple(round(x, 5) for x in b.V[i]), []).append(i)
        for L in idx.values():
            q = sum((b.N[i] for i in L), V3()).normalized()
            for i in L:
                b.N[i] = q
        return b
    for i, (t, w) in enumerate(((-T[0], 0), (T[-1], -1))):
        if ends[i] != 'o':
            rr = rows[w]
            cen = sum(rr, V3()) / n
            ns = [(t * .8 + (p - cen).normalized() * .6) if ends[i] == 'r' else t for p in rr]
            fan(b, rr, f, t, m, ns if ends[i] == 'r' else None)
    return b


def fan(b, ring, co, out, m='T', ns=None):
    """a flat lid over a ring of points"""
    f, out = ofc(co), V3(out)
    c = sum((V3(p) for p in ring), V3()) / len(ring)
    k = len(b.V)
    b.V += [V3(p) for p in ring]
    b.N += [V3(q).normalized() for q in ns] if ns else [out.normalized()] * len(ring)
    b.C += [col(f(V3(p), out)) for p in ring]
    n = len(ring)
    s = sum(((V3(ring[i]) - c).cross(V3(ring[(i + 1) % n]) - c) for i in range(n)), V3()).dot(out)
    o = list(range(n)) if s > 0 else list(range(n))[::-1]
    # a strip, no thin fan
    i, j = 0, n - 1
    turn = 0
    while j - i > 1:
        t = (o[i], o[i + 1], o[j]) if turn % 2 == 0 else (o[i], o[j - 1], o[j])
        b.F.append(tuple(k + q for q in t))
        b.M.append(m)
        if turn % 2 == 0:
            i += 1
        else:
            j -= 1
        turn += 1
    return b


def ball(b, c, r, n, rings, co, m='T', squash=1.0):
    c = V3(c)
    pr = [(max(1e-4, r * math.sin(math.pi * i / rings)), -r * squash * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
    b.lathe(pr, n, ofc(co), c, m=m)
    return b


def smooth(b, start=0, deg=40):
    """corners that lie on each other share a normal when their faces turn less than deg"""
    idx = {}
    for i in range(start, len(b.V)):
        idx.setdefault(tuple(round(x, 4) for x in b.V[i]), []).append(i)
    c = math.cos(math.radians(deg))
    old = [n.copy() for n in b.N]
    for L in idx.values():
        for i in L:
            s = V3()
            for j in L:
                if old[i].dot(old[j]) > c:
                    s += old[j]
            b.N[i] = s.normalized()
    return b


# ------------------------------------------------------------------ out of here
MATN = dict(T='M_Toy', S='M_ToyShiny', L='M_ToyMetal', C='M_ToyCloth', G='M_ToyGlow', A='M_ToyShiny_A', B='M_ToyShiny_B', F='M_ToyLeaf', W='M_ToySnow')
MS = 'TSLCGABFW'
BASE = dict(A='7A3FD6', B='FF8A2A')                               # colours of the racket's two frame materials: their corners hold only light and shade, the game may change the colour


def to_object(b, name, parent=None, at=(0, 0, 0), uv=None):
    import bpy
    used = sorted({i for f in b.F for i in f})
    new = {o: i for i, o in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([b.V[i] for i in used], [], [tuple(new[i] for i in f) for f in b.F])
    ms = [m for m in MS if m in b.M]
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
            bs.inputs['Roughness'].default_value = dict(S=.3, L=.35, C=.85, A=.3, B=.3).get(m, .55)
        me.materials.append(mt)
    me.polygons.foreach_set('material_index', [ms.index(m) for m in b.M])
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    at_ = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT')
    at_.data.foreach_set('color', [x for i in used for x in (*b.C[i], 1.0)])
    me.color_attributes.active_color = at_
    if uv:                                                          # one picture corner per corner point
        L = me.uv_layers.new(name='UVMap')
        for lp in me.loops:
            L.data[lp.index].uv = uv[used[lp.vertex_index]]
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
    return dict(all=len(b.F), **{m: b.M.count(m) for m in MS if m in b.M})
