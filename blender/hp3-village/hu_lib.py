"""Halfpipe ULTRA (Blender G, ultra/g): building blocks with real detail for the models <name>-u.glb. The same numbers-first Bag as hk_lib.py, the same three materials, no textures.
Every hard edge is a real slanted edge whose two rims keep the normals of their faces: the flat sides stay flat, the edge shades round, and it is painted a little lighter (upper) or darker (lower)."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402

FACE = {'L': (0, 0), 'R': (0, 1), 'F': (1, 0), 'B': (1, 1), 'D': (2, 0), 'T': (2, 1)}
NAME = {v: k for k, v in FACE.items()}


def rbox(b, o, u, v, w, a, c, e, co, r=.03, skip='', m='T', tone=(1.0, .86, .62), top=1.28, low=.78, grad=0.0):
    """a box with round edges in the frame o + u v w; a, c, e = its from-to along them; skip = the faces that nobody sees (their edges go too). 44 triangles when nothing is skipped"""
    o, ax, ext = V3(o), (V3(u), V3(v), V3(w)), (a, c, e)
    on = [f for f in 'LRFBDT' if f not in skip]
    r = min([r] + [.42 * abs(x[1] - x[0]) for x in ext])
    c0 = col(co)
    tn = lambda f: tone[0] if f == 'T' else tone[2] if f == 'D' else tone[1]

    def P(f, k):
        p = o.copy()
        for t in range(3):
            x = ext[t][k[t]]
            if t != FACE[f][0] and NAME[t, k[t]] in on:
                x += r if k[t] == 0 else -r
            p += ax[t] * x
        return p
    N = {f: ax[FACE[f][0]] * (1 if FACE[f][1] else -1) for f in on}

    def shade(f, k):
        t = tn(f)
        if grad and f not in 'TD':
            t *= 1 + (grad if k[2] else -grad)
        return col(c0, t)
    for f in on:
        t, s = FACE[f]
        i, j = [q for q in range(3) if q != t]
        K = []
        for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
            k = [0, 0, 0]
            k[t], k[i], k[j] = s, x, y
            K.append(tuple(k))
        b.quad([P(f, k) for k in K], [shade(f, k) for k in K], N[f], m)
    for i, f in enumerate(on):
        for g in on[i + 1:]:
            (t, s), (p, q) = FACE[f], FACE[g]
            if t == p:
                continue
            z = 3 - t - p
            K = []
            for x in (0, 1):
                k = [0, 0, 0]
                k[t], k[p], k[z] = s, q, x
                K.append(tuple(k))
            h = top if 'T' in (f, g) else low if 'D' in (f, g) else 1.10
            cc = col(c0, h * (tn(f) + tn(g)) / 2)
            b.quad([P(f, K[0]), P(g, K[0]), P(g, K[1]), P(f, K[1])], cc, N[f] + N[g], m, [N[f], N[g], N[g], N[f]])
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                F = [NAME[0, x], NAME[1, y], NAME[2, z]]
                if all(f in on for f in F):
                    b.tri([P(f, (x, y, z)) for f in F], col(c0, top if z else low), N[F[0]] + N[F[1]] + N[F[2]], m, [N[f] for f in F])
    return b


def rbeam(b, p0, p1, w, h, co, up=Z, r=.03, skip='', m='T', tone=(1.0, .86, .62), **k):
    """a beam with round edges from p0 to p1 (its middle line). skip: L R sides, D T, F B ends"""
    p0, p1 = V3(p0), V3(p1)
    d = (p1 - p0).normalized()
    s = d.cross(V3(up)).normalized()
    return rbox(b, p0, s, d, s.cross(d), (-w / 2, w / 2), (0, (p1 - p0).length), (-h / 2, h / 2), co, r, skip, m, tone, **k)


def pipe(b, p0, p1, r0, r1, co, n=8, m='T', ends=False):
    """a round bar"""
    p0, p1 = V3(p0), V3(p1)
    d = p1 - p0
    b.lathe([(r0, 0), (r1, d.length)], n, co, at=p0, axis=d, m=m)
    if ends:
        b.lathe([(r1, d.length), (0, d.length)], n, col(co, 1.15) if not callable(co) else co, at=p0, axis=d, m=m, flat=True)
    return b


def stone(b, P, n, co, d=.05, r=.05, m='T'):
    """one stone of a wall: four corners in a ring, its face d in front of them; ten triangles that shade like a pillow"""
    P, n = [V3(p) for p in P], V3(n).normalized()
    mid = sum(P, V3()) / 4
    out = [(p - mid).normalized() for p in P]
    hi = [p + n * d - (p - mid).normalized() * r * 1.4 for p in P]
    c0 = col(co)
    top = [clamp(.92 + .30 * (q.z), .66, 1.25) for q in out]
    b.quad(hi, [col(c0, 1.02 * (.6 + .4 * t)) for t in top], n, m, [n + q * .28 for q in out])
    for i in range(4):
        j = (i + 1) % 4
        b.quad([P[i], P[j], hi[j], hi[i]], [col(c0, .52 * top[i]), col(c0, .52 * top[j]), col(c0, top[j]), col(c0, top[i])], (out[i] + out[j]), m, [n * .3 + out[i], n * .3 + out[j], n + out[j] * .35, n + out[i] * .35])
    return b


def stones(b, o, u, n, a, z, cos, seed=1, w=(.42, .95), h=.36, gap=.035, d=.055, back=True, hole=None):
    """a wall of field stones with real joints. a = from-to along u, z = from-to in height, cos = two colours, hole(x, z) = leave this place free"""
    o, u, n = V3(o), V3(u).normalized(), V3(n).normalized()
    if back:
        b.quad([o + u * a[0] + Z * z[0], o + u * a[1] + Z * z[0], o + u * a[1] + Z * z[1], o + u * a[0] + Z * z[1]], col(cos[1], .42), n)
    m = max(1, round((z[1] - z[0]) / h))
    H = [0.0]
    for i in range(m):
        H.append(H[-1] + .62 + .76 * h2(i * 2.9, seed + 21))
    H = [z[0] + (z[1] - z[0]) * q / H[-1] for q in H]
    for i in range(m):
        z0, z1 = H[i], H[i + 1]
        x, k = a[0], 0
        while x < a[1] - .08:
            x1 = x + w[0] + (w[1] - w[0]) * h2(k * 1.7 + i * 5.3, seed)
            if x1 > a[1] - w[0] * .6:
                x1 = a[1]
            if not (hole and hole((x + x1) / 2, (z0 + z1) / 2)):
                g = gap / 2
                j = lambda q: (h2(q + k * 2.1, seed + i) - .5) * .105 * min(1, h / .36)
                Q_ = [(x + g + j(1), z0 + g + j(2)), (x1 - g + j(3), z0 + g + j(4)), (x1 - g + j(5), z1 - g + j(6)), (x + g + j(7), z1 - g + j(8))]
                c = col(mix(mix(cos[0], cos[1], h2(k + 3 * i, seed + 5)), 'stone3' if h2(k, i + seed) > .5 else 'plaster2', .45 * h2(k * 5 + i, seed + 15)), .78 + .46 * h2(k * 3 + i, seed + 6))
                stone(b, [o + u * p + Z * q for p, q in Q_], n, c, d * (.75 + .5 * h2(k + i, seed + 8)))
            x, k = x1, k + 1
    return b


def ulogs(b, o, u, n, z0, z1, span, ch=.32, co='log', seed=1, top=1.0, d=.075, cut=3.6, fine=True, hole=None):
    """a wall of hewn timber: every course is a round-faced log in two or three lengths, a dark wall behind the joints. span(z) = from-to along u"""
    o, u, n = V3(o), V3(u), V3(n)
    m = max(1, round((z1 - z0) / ch))
    A, B = span(z0), span(z1)
    b.quad([o + u * A[0] + Z * z0, o + u * A[1] + Z * z0, o + u * B[1] + Z * z1, o + u * B[0] + Z * z1], col('log2', .34), n)
    prof = [(0, .0, -.9), (.16, .75, -.45), (.5, 1, 0), (.84, .75, .45), (1, .0, .9)] if fine else [(0, .2, -.6), (.5, 1, 0), (1, .2, .6)]
    tone = [.40, .74, .98, 1.22, .86] if fine else [.5, .95, 1.1]
    for i in range(m):
        a, c = z0 + (z1 - z0) * i / m, z0 + (z1 - z0) * (i + 1) / m
        A, B = span(a), span(c)
        L = A[1] - A[0]
        if L < .12:
            continue
        k = max(1, round(L / cut + .8 * (h2(i, seed + 4) - .5)))
        X_ = [0.0] + sorted((j + 1 + .55 * (h2(i * 2.3 + j, seed + 1) - .5)) / k for j in range(k - 1)) + [1.0]
        for j in range(k):
            t = (.88 + .30 * h2(i * 1.9 + j * 5.1, seed)) * top
            e = mix(co, 'log2', .75 * h2(i * 3.1 + j, seed + 2))
            f0, f1 = X_[j], X_[j + 1]
            g = .012 / max(L, .2)
            R = []
            for f, out, nz in prof:
                z = a + (c - a) * f + .008 * (.5 - f)
                s0, s1 = A[0] + (B[0] - A[0]) * f, A[1] + (B[1] - A[1]) * f
                x0, x1 = s0 + (s1 - s0) * (f0 + (g if j else 0)), s0 + (s1 - s0) * (f1 - (g if j < k - 1 else 0))
                R.append(([o + u * x0 + Z * z + n * d * out, o + u * x1 + Z * z + n * d * out], n + Z * nz))
            for q in range(len(prof) - 1):
                (P, na), (Q_, nb) = R[q], R[q + 1]
                w0, w1 = .90 + .2 * h2(i + j * 7, seed + 11), .90 + .2 * h2(i + j * 7, seed + 12)
                b.quad([P[0], P[1], Q_[1], Q_[0]], [col(e, tone[q] * t * w0), col(e, tone[q] * t * w1), col(e, tone[q + 1] * t * w1), col(e, tone[q + 1] * t * w0)], n, 'T', [na, na, nb, nb])
    return b


def heads(b, p, u, n, z0, z1, ch, co, seed=1, out=.24, w=.15):
    """the log ends that cross at a corner: p = the corner, u = outwards along one wall, n = outwards along the other one"""
    p, u, n = V3(p), V3(u), V3(n)
    m = max(1, round((z1 - z0) / ch))
    for i in range(m):
        a, c = z0 + (z1 - z0) * i / m, z0 + (z1 - z0) * (i + 1) / m
        d, s = (u, n) if i % 2 == 0 else (n, u)
        L = out * (.86 + .3 * h2(i, seed))
        rbox(b, p + Z * a, s, d, Z, (-w, .055), (-.02, L), (.012, c - a - .012), col(mix(co, 'log2', .5 * h2(i, seed + 2)), .95), r=.035, skip='F' if i == 0 else 'FD', tone=(1.0, .92, .55))
    return b


def ring(A, B, R, d, nc, ns):
    """a rounded rectangle, half sizes A, B, corner radius R, moved inwards by d: nc points per corner, ns more along each long side"""
    A, B, R = max(A - d, 1e-4), max(B - d, 1e-4), max(R - d, 0)
    R = min(R, A, B)
    P = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(nc):
            a = math.radians(a0 + 90 * i / (nc - 1))
            P.append((sx * (A - R) + R * math.cos(a), sy * (B - R) + R * math.sin(a)))
        nx = {0: 1, 90: 0, 180: 1, 270: 0}[a0]
        if nx and ns:                                                   # the long sides run along x
            x0, y0 = P[-1]
            for i in range(ns):
                f = (i + 1) / (ns + 1)
                P.append((x0 + (-2 * sx * (A - R)) * f, y0))
    return P


def pillow(b, o, u, v, w, a, c, h, R=.2, nc=3, ns=1, over=.05, seed=1, lump=.10, prof=None, m='S', hang=.03, tint=0.0):
    """a cushion of soft snow with a rolled edge on a flat place: rings that shrink to a line. a, c = its from-to along u and v"""
    o, u, v, w = V3(o), V3(u), V3(v), V3(w)
    if (c[1] - c[0]) > (a[1] - a[0]):
        u, v, a, c = v, u, c, a
    A, B = (a[1] - a[0]) / 2, (c[1] - c[0]) / 2
    o = o + u * (a[0] + a[1]) / 2 + v * (c[0] + c[1]) / 2
    if prof == 0:
        prof = [(-over, -hang / max(h, .01)), (min(B * .35, .09), .88)]
    prof = prof or [(.03, -.02 / max(h, .01)), (-over, -hang / max(h, .01)), (-over * 1.5, .34), (-over * .3, .74), (min(B * .45, .16), .97)]
    rows = []
    for d, f in prof:
        rows.append([o + u * x + v * y + w * (h * f * (1 + lump * (noise(x * 1.7 + seed, y * 1.7) - .5) * (2 if f > .5 else 0))) for x, y in ring(A, B, R + over * 1.5, d, nc, ns)])
    last = [o + u * clamp(x, -(A - B * .8), A - B * .8) * (1 if A > B else 0) + w * h * (1.03 + lump * (noise(x * 1.7 + seed, 0) - .5)) for x, y in ring(A, B, R + over * 1.5, B * .8, nc, ns)]
    rows.append(last)

    def co(p, n, i, j):
        if tint:                                                        # warm light from the window behind it
            return mix(mix('snow', 'rut', .3 if i else .9), 'FFB45E', tint * (.55 + .45 * clamp(1 - abs((p - o).dot(u)) / max(A, .1))))
        return mix('snow', 'rut', .85) if i <= (1 if len(prof) > 3 else 0) else mix('snow', 'rut', .35) if i == 2 and len(prof) > 3 else mix('snow', 'run', .25 + .6 * noise(p.x * 1.3, p.y * 1.3 + p.z))
    b.sheet(rows, co, up=w, m=m, close=True)
    return b


def roll(b, P, w, h, seed=1, n=Z, m='S', gaps=()):
    """a long roll of snow on a rail or a ledge: P = the points of its middle line, w wide, h high"""
    P = [V3(p) for p in P]
    n = V3(n)
    pr = [(-.46, -.04), (-.56, .34), (0, 1.0), (.56, .34), (.46, -.04)]
    rows = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        s = d.cross(n).normalized()
        e = 0.12 if i in (0, len(P) - 1) else (.78 + .5 * h2(i, seed))
        k = .55 if i in (0, len(P) - 1) else 1
        rows.append([p + s * x * w * (k * (.9 + .25 * h2(i, seed + 3))) + n * y * h * e for x, y in pr])
    b.sheet(rows, lambda p, nn, i, j: mix('snow', 'rut', .8) if j in (0, 4) else mix('snow', 'run', .5) if j == 2 else 'snow', up=n, m=m)
    return b


def trim(b):
    """no triangles without a size (the ring at a tip is one point), and no corner whose light comes from behind its face"""
    F, M = [], []
    for k, m in zip(b.F, b.M):
        p, q, r = (b.V[i] for i in k)
        if min((p - q).length, (q - r).length, (r - p).length) < 6e-4:
            continue
        n = (q - p).cross(r - p)
        if n.length < 1e-8:
            continue
        n.normalize()
        k = list(k)
        for x, i in enumerate(k):
            if n.dot(b.N[i]) < .02:
                b.V.append(b.V[i]), b.N.append((b.N[i] - n * (n.dot(b.N[i]) - .25)).normalized()), b.C.append(b.C[i])
                k[x] = len(b.V) - 1
        F.append(tuple(k)), M.append(m)
    b.F[:], b.M[:] = F, M
    return b


def icicle(b, p, L, r, n=5, m='S'):
    """one icicle with a neck and a belly, thin at the end"""
    p = V3(p)
    prof = [(r, .05), (r * .72, -L * .30), (r * .40, -L * .68), (0, -L)]
    co = [mix('ice', 'snow', .5), 'ice', mix('ice', 'run', .5), 'run']
    if n < 5:                                                            # the many small ones
        prof, co = [prof[0], (r * .62, -L * .42), prof[3]], [co[0], co[1], co[3]]
    b.lathe(prof, n, co, at=p, m=m)
    return b


def uicicles(b, p0, p1, n, seed=1, lo=.14, hi=.7, k=5):
    p0, p1 = V3(p0), V3(p1)
    for i in range(n):
        f = (i + .1 + .8 * h2(i, seed)) / n
        L = lo + (hi - lo) * h2(i * 1.7, seed + 4) ** 2.2
        icicle(b, p0.lerp(p1, f), L, .016 + .036 * L ** .8 * (.7 + .5 * h2(i, seed + 9)), k)
        if h2(i, seed + 13) > .55:                                      # a small one leans on the big one
            icicle(b, p0.lerp(p1, f + .35 / n), L * .42, .022 + .02 * h2(i, seed), 4)
    return b


def uwindow(b, c, u, n, w=.95, h=1.15, lit=False, shut=None, sill=True, off=.075, frame='frame', reach=5.0, seed=1, slats=7, cross=True, cap=True):
    """a window with a real frame, a cross, a sill, curtains when it shines, shutters with slats and hinges. c = the middle of the pane on the wall; off = how far the wall's timber stands out there"""
    c, u, n = V3(c), V3(u).normalized(), V3(n).normalized()
    P = lambda a, z, o: c + u * a + Z * z + n * o
    f, t = .11, off + .055
    b.win = getattr(b, 'win', [0, 0])
    b.win = [b.win[0] + 1, b.win[1] + int(lit)]
    zo, w2, h2_ = off + .008, w / 2, h / 2
    b.quad([P(-w2 - .01, -h2_ - .01, zo), P(w2 + .01, -h2_ - .01, zo), P(w2 + .01, h2_ + .01, zo), P(-w2 - .01, h2_ + .01, zo)], col('log2', .4), n)
    g = zo + .006
    if lit:                                                             # the warm room: lightest in the lower middle, two curtains, a lamp's glow
        X_, Z_ = (-w2, -w2 * .35, w2 * .35, w2), (-h2_, -h2_ * .15, h2_)
        cc = lambda x, z: mix(mix('lit', 'FF9A3C', .30), 'lit2', clamp(1.15 - ((x / w2) ** 2 * .8 + (z / h2_ + .25) ** 2 * .7)))
        for i in range(3):
            for j in range(2):
                K = [(X_[i], Z_[j]), (X_[i + 1], Z_[j]), (X_[i + 1], Z_[j + 1]), (X_[i], Z_[j + 1])]
                b.quad([P(x, z, g) for x, z in K], [cc(x, z) for x, z in K], n, 'G')
        for sd in (-1, 1):
            E = [(1.0, 1.0), (.42, 1.0), (.58, .1), (.80, -.35), (.74, -.98), (1.0, -.98)]
            q = [P(sd * w2 * x, h2_ * z, g + .008) for x, z in E]
            cu = [col('E8743A', 1.0), col('F08A48', 1.0), col('D9632F', 1.0), col('C9552A', .9), col('B84A26', .9), col('A8431F', .9)]
            b.quad([q[0], q[1], q[2], q[3]], [cu[0], cu[1], cu[2], cu[3]], n, 'G')
            b.quad([q[0], q[3], q[4], q[5]], [cu[0], cu[3], cu[4], cu[5]], n, 'G')
        b.lamps.append((c + n * 1.7, reach, .5))
    else:
        b.quad([P(-w2, -h2_, g), P(w2, -h2_, g), P(w2, h2_, g), P(-w2, h2_, g)], ['pane', col('pane', .9), 'pane2', mix('pane', 'pane2', .5)], n)
        for x, k in ((-.5, .20), (-.12, .08)):                          # the sky in the glass
            b.quad([P(w2 * x, -h2_ * .92, g + .006), P(w2 * (x + k), -h2_ * .92, g + .006), P(w2 * (x + k + .55), h2_ * .92, g + .006), P(w2 * (x + .55), h2_ * .92, g + .006)], [mix('pane2', 'broke', .15), mix('pane2', 'broke', .15), mix('pane2', 'broke', .6), mix('pane2', 'broke', .6)], n)
    fr = lambda a, z, sk, k=1.0, to=None, r=.022: rbox(b, c, u, n, Z, a, (zo - .004, to or t), z, col(frame, k), r=r, skip='F' + sk, tone=(1.0, .95, .6))
    fr((-w2 - f, w2 + f), (h2_, h2_ + f), 'T' if cap else '')
    fr((-w2 - f, w2 + f), (-h2_ - f, -h2_), 'D')
    fr((-w2 - f, -w2), (-h2_, h2_), 'DT', .97)
    fr((w2, w2 + f), (-h2_, h2_), 'DT', .97)
    if cross:
        fr((-.032, .032), (-h2_, h2_), 'DT', 1.05, t - .012, .014)
        for sx in (-1, 1):
            fr((min(sx * .032, sx * w2), max(sx * .032, sx * w2)), (h2_ * .22, h2_ * .22 + .055), 'LR', 1.05, t - .018, .012)
    if sill:
        z = -h2_ - f
        rbox(b, c, u, n, Z, (-w2 - f - .07, w2 + f + .07), (off - .02, off + .20), (z - .075, z + .005), 'board', r=.022, skip='F', tone=(1.0, .95, .55))
        pillow(b, c + Z * (z + .002), u, n, Z, (-w2 - f - .05, w2 + f + .05), (off - .02, off + .185), .12 + .05 * h2(seed, 3), R=.06, nc=2, ns=1, over=.03, seed=seed, hang=.03, prof=0, tint=.62 if lit else 0)
    if cap:
        pillow(b, c + Z * (h2_ + f - .004), u, n, Z, (-w2 - f + .02, w2 + f - .02), (off - .03, t - .004), .055, R=.03, nc=2, ns=0, over=.012, seed=seed + 5, hang=.004, prof=0)
    if shut:
        sw = w * .52
        for sd in (-1, 1):
            a = sd * (w2 + f + sw / 2 + .03)
            k = .95 + .12 * h2(seed, sd)
            sh = lambda x, z, sk, q=1.0, to=off + .055: rbox(b, c + u * a, u, n, Z, x, (off + .004, to), z, col(shut, k * q), r=.016, skip='F' + sk, tone=(1.05, 1.0, .6))
            lo, hi, e = -h2_ - .07, h2_ + .07, .065
            b.quad([P(a - sw / 2 + .02, lo + .02, off + .006), P(a + sw / 2 - .02, lo + .02, off + .006), P(a + sw / 2 - .02, hi - .02, off + .006), P(a - sw / 2 + .02, hi - .02, off + .006)], col(shut, .28), n)
            sh((-sw / 2, -sw / 2 + e), (lo, hi), 'DT')
            sh((sw / 2 - e, sw / 2), (lo, hi), 'DT')
            b.quad([P(a - sw / 2, hi, off), P(a + sw / 2, hi, off), P(a + sw / 2, hi, off + .055), P(a - sw / 2, hi, off + .055)], col(shut, 1.1 * k), Z)
            for z0, z1 in ((lo, lo + .09), (-.035, .035), (hi - .09, hi)):
                sh((-sw / 2 + e, sw / 2 - e), (z0, z1), 'LR', 1.02, off + .048)
            for z0, z1 in ((lo + .09, -.035), (.035, hi - .09)):
                m = max(2, slats // 3)
                for i in range(m):
                    s0, s1 = z0 + (z1 - z0) * (i + .06) / m, z0 + (z1 - z0) * (i + .98) / m
                    x0, x1 = a - sw / 2 + e, a + sw / 2 - e
                    b.quad([P(x0, s0, off + .046), P(x1, s0, off + .046), P(x1, s1, off + .014), P(x0, s1, off + .014)], [col(shut, .86 * k), col(shut, .86 * k), col(shut, 1.22 * k), col(shut, 1.22 * k)], n + Z * .4)
            for z in (lo + .16, hi - .16):                              # iron straps
                x0 = a - sd * sw / 2
                x1, x2 = x0 - sd * .05, x0 + sd * sw * .55
                b.quad([P(x1, z - .02, off + .062), P(x2, z - .012, off + .062), P(x2, z + .012, off + .062), P(x1, z + .02, off + .062)], [col('iron', 1.0), col('iron', 1.3), col('iron', 1.7), col('iron', 1.4)], n)
    return b


def carved(b, o, u, n, x0, x1, z0, z1, co, t=.03, kind=0, back=True):
    """one sawn board of a balcony: a waist, two round notches; its neighbour makes the other half of the pattern"""
    o, u, n = V3(o), V3(u), V3(n)
    L, m, g = z1 - z0, (x0 + x1) / 2, (x1 - x0) / 2
    E = [(0, .96), (.26, .96), (.46, .46), (.62, .96), (1, .96)] if kind == 0 else [(0, .96), (.20, .96), (.33, .58), (.45, .90), (.62, .52), (.80, .96), (1, .96)]
    P = lambda x, f, d: o + u * (m + x * g) + Z * (z0 + L * f) + n * d
    c = lambda f: col(co, (.72 + .36 * f))
    for i in range(len(E) - 1):
        (f0, w0), (f1, w1) = E[i], E[i + 1]
        b.quad([P(-w0, f0, t), P(w0, f0, t), P(w1, f1, t), P(-w1, f1, t)], [c(f0), c(f0), c(f1), c(f1)], n)
        if w0 == w1:
            continue
        for sd in (-1, 1):
            b.quad([P(sd * w0, f0, 0), P(sd * w0, f0, t), P(sd * w1, f1, t), P(sd * w1, f1, 0)], [col(co, .58), col(co, .74), col(co, .80), col(co, .62)], u * sd + Z * .001)
    if back:                                                            # (the house side: nobody stands there)
        b.quad([P(-.96, 0, 0), P(.96, 0, 0), P(.96, 1, 0), P(-.96, 1, 0)], col(co, .5), -n)
    return b


def ubalcony(b, o, u, n, L, z, depth=1.0, high=.95, co='board', posts=4, seed=1, roof=None, wb=.21, kind=0, off=.075, thing=True, rail='beam'):
    """a carved balcony: beams that carry it, a floor of planks, sawn boards, a round rail under a roll of snow. o = its left end on the wall"""
    o, u, n = V3(o), V3(u), V3(n)
    P = lambda a, d, h: o + u * a + n * d + Z * (z + h)
    m = max(2, round(L / 1.25))
    for i in range(m + 1):                                              # carriers with a sloping end
        a = .10 + (L - .20) * i / m
        rbeam(b, P(a, off - .02, -.20), P(a, depth + .13, -.20), .14, .20, col('beam', .95), r=.03, skip='FT')
    k = max(3, round(depth / .24))
    for i in range(k):                                                  # floor, seen from below: planks along the house
        d0, d1 = off + (depth - off) * i / k, off + (depth - off) * (i + 1) / k
        b.quad([P(0, d0 + .008, -.095), P(L, d0 + .008, -.095), P(L, d1 - .008, -.095), P(0, d1 - .008, -.095)], col('board2', .55 + .2 * h2(i, seed)), -Z)
    b.quad([P(0, off, -.085), P(L, off, -.085), P(L, depth, -.085), P(0, depth, -.085)], col('log2', .3), -Z)
    b.quad([P(.02, off, -.03), P(L - .02, off, -.03), P(L - .02, depth, -.03), P(.02, depth, -.03)], col('board', .8), Z)
    rbox(b, P(0, depth, 0), u, n, Z, (-.03, L + .03), (-.02, .05), (-.17, .04), 'beam', r=.03, skip='', tone=(1.0, .92, .55))
    for a, sd in ((0, -1), (L, 1)):
        rbox(b, P(a, 0, 0), u, n, Z, (min(0, sd * .05), max(0, sd * .05)), (off, depth - .02), (-.17, .04), 'beam', r=.025, skip='FB', tone=(1.0, .9, .55))
    bm = max(3, round(L / wb))
    for i in range(bm):
        t = .82 + .34 * h2(i, seed + 7)
        carved(b, P(0, depth - .035, 0), u, n, L * i / bm, L * (i + 1) / bm, .045, high - .05, col(co, t), kind=kind)
    sm = max(2, round((depth - off) / wb))
    for a, sd in ((0, -1), (L, 1)):
        for i in range(sm):
            d0, d1 = off + (depth - off) * i / sm, off + (depth - off) * (i + 1) / sm
            carved(b, P(a - sd * .005, 0, 0), n, u * sd, d0, d1, .045, high - .05, col(co, .82 + .3 * h2(i, seed + sd)), kind=kind, t=.028)
        rbox(b, P(a, 0, high), u, n, Z, (-.055, .055), (off - .02, depth), (-.05, .045), rail, r=.03, skip='FB', tone=(1.05, .95, .55))
        roll(b, [P(a, off + .05 + (depth - .08 - off) * i / 3, high + .04) for i in range(4)], .19, .13, seed=seed + 20 + sd)
    rbox(b, P(0, depth, high), u, n, Z, (-.08, L + .08), (-.075, .06), (-.05, .05), rail, r=.035, skip='', tone=(1.05, .98, .55))
    s = max(5, round(L / .62))
    roll(b, [P(-.05 + (L + .10) * i / s, depth - .005, high + .045) for i in range(s + 1)], .23, .19, seed=seed)
    b.quad([P(.03, off, .16), P(L - .03, off, .16), P(L - .03, depth - .07, .06), P(.03, depth - .07, .06)], 'snow', Z, 'S')
    if posts:
        for i in range(posts):
            a = .06 + (L - .12) * i / (posts - 1)
            h = roof(a) if roof else 2.2
            q = P(a, depth - .085, 0)
            rbox(b, q, u, n, Z, (-.07, .07), (-.07, .07), (-.02, h), 'beam', r=.028, skip='DT', tone=(1, .95, .6))
            if h > high + .7:                                           # a collar and two curved braces to the roof
                for sd in (-1, 1):
                    if (i == 0 and sd < 0) or (i == posts - 1 and sd > 0):
                        continue
                    B0, B2 = q + Z * (h - .52) + u * sd * .04, q + Z * (h - .02) + u * sd * .46
                    rbeam(b, B0, B2, .07, .10, 'beam', up=n, r=.022, skip='FB')
    return b


def ulamp(b, p, n, s=1.0):
    """a small lantern on a wall arm; p = the place on the wall, n = outwards"""
    p, n = V3(p), V3(n).normalized()
    pipe(b, p + n * .02, p + n * .30 * s + Z * .05, .016, .014, 'iron', 6)
    rbox(b, p, n.cross(Z), n, Z, (-.05, .05), (.0, .025), (-.10, .10), 'iron', r=.012, skip='F')
    c = p + n * .30 * s - Z * .06
    b.lathe([(.02, .10), (.10, .045), (.115, .03)], 6, ['iron', 'iron', col('iron', .8)], at=c)
    b.lathe([(.075, .03), (.082, -.05), (.062, -.16)], 6, ['lit', 'lit2', 'lit'], at=c, m='G')
    b.lathe([(.075, -.155), (.045, -.19), (.0, -.20)], 6, 'iron', at=c)
    b.lathe([(.125, .035), (.12, .075), (.07, .125), (0, .14)], 6, ['rut', 'snow', 'run', 'run'], at=c, m='S')
    b.lamps.append((p + n * 1.3 - Z * .3, 5.0, .6))
    return b


def upile(b, o, u, n, L, H, deep=.72, seed=6, d=.30, cap=True):
    """split wood: every piece its own log with a face of rings, a cushion of snow on top"""
    o, u, n = V3(o), V3(u), V3(n)
    b.box(o, u, n, Z, (0, L), (0, deep - .06), (0, H), 'raw2', 'FDT', tone=(.4, .34, .3))
    m, r = max(2, round(L / d)), max(2, round(H / (d * .87)))
    for j in range(r):
        for i in range(m + (0 if j % 2 else 1)):
            x = clamp(L * (i + (.5 if j % 2 else 0)) / m, d * .45, L - d * .45)
            z = H * (j + .5) / r
            k = h2(i + 3.3 * j, seed)
            R, out = d * (.46 + .07 * h2(i, seed + j)), deep + .07 * (h2(i * 1.3 + j, seed + 2) - .4)
            kind, ph = (7 if k < .4 else 5 if k < .75 else 4), math.tau * h2(i + j * 7, seed + 3)
            c = o + u * x + Z * z
            pts = []
            for q in range(kind):
                a = ph + math.tau * q / kind
                rr = R * (1 if kind == 7 else .92 + .24 * h2(q + i, seed + j))
                pts.append((rr * math.cos(a), rr * math.sin(a)))
            face, bark = mix('raw', 'raw2', .2 + .7 * h2(i * 2 + j, seed + 5)), mix('bark', 'log', h2(i + j, seed + 6))
            A = [c + u * px + Z * pz + n * out for px, pz in pts]
            B = [c + u * px * 1.0 + Z * pz + n * (deep - .16) for px, pz in pts]
            for q in range(kind):
                t = (q + 1) % kind
                mo = u * (pts[q][0] + pts[t][0]) + Z * (pts[q][1] + pts[t][1])
                b.quad([B[q], B[t], A[t], A[q]], [col(bark, .35), col(bark, .35), col(bark, .95 + .4 * (pts[t][1] > 0)), col(bark, .95 + .4 * (pts[q][1] > 0))], mo, 'T', [u * pts[q][0] + Z * pts[q][1], u * pts[t][0] + Z * pts[t][1]] * 1 + [u * pts[t][0] + Z * pts[t][1], u * pts[q][0] + Z * pts[q][1]])
                b.tri([A[q], A[t], c + n * (out + .02)], [col(mix(face, bark, .45), .9), col(mix(face, bark, .45), .9), col(face, 1.25)], n)
    if cap:
        pillow(b, o + Z * (H - .02), u, n, Z, (-.06, L + .06), (-.02, deep + .06), .36, R=.2, nc=3, ns=3, over=.06, seed=seed)
    return b
