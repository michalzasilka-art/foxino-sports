"""Halfpipe ULTRA: the spruces near the way. Every bough is its own fan: green needles with points at its edge, dark underneath, a pad of snow on top; some hang low under their load, some have shaken it off.
The same names, heights and foot as hk_forest.py, all in M_ToyCloth. Levels: near (about 2,200 triangles), middle (about 770), light (about 290, the same look), then the shipped tree's own light levels (102, 12). The young one: 1,270, 210, then the shipped 102, 24, 12."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402
import hk_forest as HF  # noqa: E402

GR, GR2, GR3 = HF.GR, HF.GR2, HF.GR3


def bough(b, c, z, az, L, W, drop, snow, seed, q=0, bare=False, r0=.05, tone=1.0):
    """c = the trunk's place, z = height at the trunk, az = which way, L = how far out, W = half width at the widest place, drop = how deep the tip hangs under z"""
    d, s = V3((math.cos(az), math.sin(az), 0)), V3((-math.sin(az), math.cos(az), 0))
    o = V3((c[0], c[1], z))
    sp = lambda t: o + d * (r0 + (L - r0) * t) + Z * (.10 * L * math.sin(t * 2.2) - drop * t * t + .10 * drop * max(0, t - .75) * 4)      # out, a little up, then down, the tip lifts
    T = [(.10, .30), (.42, .86), (.74, .92)] if q == 0 else [(.12, .4), (.66, 1.0)]
    side = lambda t, w, x, h: sp(t) + s * (W * w * x) + Z * (h - .30 * W * w * x * x)
    j = lambda k: h2(k, seed) - .5
    # ---- the pad of snow (or the bare green back of the fan)
    top = lambda k: mix('snow', 'broke', .10 + .25 * h2(k, seed + 1)) if not bare else mix(GR, 'snow', .10 + .15 * h2(k, seed + 1))
    low = mix('snow', 'broke', .75) if not bare else col(GR2, 1.0)
    e = .84 if not bare else .92
    X4 = (-1, -.46, .46, 1) if q == 0 else (-1, 0, 1)
    nx = len(X4)
    rows = []
    for i, (t, w) in enumerate(T):
        hh = snow * (.62 + .60 * w) * (.25 if bare else 1)
        rows.append([side(t, w, x * e * (1 + .22 * j(i * 5 + y)) + .06 * j(i + 5), .012 if abs(x) == 1 else hh * (.86 + .4 * j(i * 3 + y) if nx == 4 else 1)) for y, x in enumerate(X4)])
    tip = side(1.0, .25, 0, .02)
    k = len(b.V)
    for i, r in enumerate(rows):
        for y, p in enumerate(r):
            x = X4[y]
            n = (Z * (1.0 if abs(x) < 1 else .30) + s * x * (.9 if abs(x) == 1 else .75) + d * (.12 + .22 * i)).normalized()
            b.V.append(p), b.N.append(n), b.C.append(col(col(low) if abs(x) == 1 else top(i + y), tone))
    b.V.append(tip), b.N.append((Z * .35 + d).normalized()), b.C.append(col(col(low), tone))

    def face(*ids):
        p, q_, r_ = (b.V[k + i] for i in ids)
        n = (q_ - p).cross(r_ - p)
        if n.length < 1e-7:
            return
        want = sum((b.N[k + i] for i in ids), V3())
        b.F.append(tuple(k + i for i in (ids if n.dot(want) > 0 else ids[::-1])))
        b.M.append('C')
    m = len(rows)
    for i in range(m - 1):
        for x in range(nx - 1):
            a0, a1, c1, c0 = i * nx + x, i * nx + x + 1, i * nx + x + nx + 1, i * nx + x + nx
            face(a0, a1, c1), face(a0, c1, c0)
    for x in range(nx - 1):
        face((m - 1) * nx + x, (m - 1) * nx + x + 1, m * nx)
    # ---- the needles: points along both sides and at the tip, light above, dark below
    g1, g2, g3 = col(mix(GR, GR2, h2(1, seed)), 1.05 * tone), col(GR2, .95 * tone), col(GR3, .85 * tone)
    N = [(.16, .46, .50, 1.10), (.42, .74, .80, 1.22), (.68, .93, .99, .98)] if q == 0 else [(.18, .62, .66, 1.12), (.58, .92, .99, 1.0)]
    under = []
    for x in (-1, 1):
        for i, (t0, t1, tt, w) in enumerate(N):
            w0, w1 = .30 + .60 * sst(.0, .5, t0), .92 if t1 < .9 else .45
            p0, p1 = side(t0, w0, x * .62, -.012), side(t1, w1, x * .62, -.012)
            pt = side(tt + .05 * j(i + x), w * (1 + .30 * j(i * 2 + x)), x, -.05 - .10 * W)
            b.tri([p0, p1, pt], [g2, g2, g1], Z + s * x * .3, 'C')
            under.append((p0, p1, pt))
    p0, p1, pt = side(.90, .5, -.8, -.012), side(.90, .5, .8, -.012), side(1.10, .1, 0, -.02 - .05 * L)
    b.tri([p0, p1, pt], [g2, g2, g1], Z + d, 'C')
    under.append((p0, p1, pt))
    for t in under:
        b.tri([p - Z * .004 for p in t], [g3, g3, col(GR2, .75 * tone)], -Z, 'C')
    root, tipu = side(.05, .3, 0, -.03), side(.98, .1, 0, -.02)                                       # the belly of the fan
    L_, R_ = [side(t, w, -.80, -.016) for t, w in T], [side(t, w, .80, -.016) for t, w in T]
    dk = col(GR3, .55 * tone)
    b.tri([root, L_[0], R_[0]], [col(GR3, .4)] * 3, -Z, 'C')
    for i in range(m - 1):
        b.quad([L_[i], R_[i], R_[i + 1], L_[i + 1]], [dk, dk, col(g3), col(g3)], -Z, 'C')
    b.tri([L_[-1], R_[-1], tipu], [g3, g3, g3], -Z, 'C')
    return b


def light(b, z, az, L, W, drop, snow, seed, r0=.05, tone=1.0):
    """the same bough for 48 m and further: a pad of snow with a ridge, three green points, a dark belly (9 triangles)"""
    d, s = V3((math.cos(az), math.sin(az), 0)), V3((-math.sin(az), math.cos(az), 0))
    sp = lambda t: Z * z + d * (r0 + (L - r0) * t) + Z * (.10 * L * math.sin(t * 2.2) - drop * t * t + .10 * drop * max(0, t - .75) * 4)
    side = lambda t, w, x, h: sp(t) + s * (W * w * x) + Z * (h - .30 * W * w * x * x)
    A, l, r, m, tip = side(.08, 0, 0, snow * .7), side(.66, .84, -1, .012), side(.66, .84, 1, .012), side(.60, 0, 0, snow * 1.05), side(1, 0, 0, .02)
    sn, ed = [col(mix('snow', 'broke', x + .2 * h2(seed, 3)), tone) for x in (.12, .55)]
    for q, c in (((A, l, m), (sn, ed, sn)), ((A, m, r), (sn, sn, ed)), ((l, tip, m), (ed, ed, sn)), ((m, tip, r), (sn, ed, ed))):
        b.tri(list(q), list(c), Z + (q[0] + q[1] + q[2] - A - m - m) * .3, 'C')
    g1, g2, g3 = col(mix(GR, GR2, h2(1, seed)), 1.05 * tone), col(GR2, .95 * tone), col(GR3, .55 * tone)
    for x in (-1, 1):
        b.tri([side(.22, .50, .8 * x, -.01), side(.86, .56, .8 * x, -.01), side(.84, 1.16, x, -.05 - .16 * W)], [g2, g2, g1], Z + s * x, 'C')
    b.tri([side(.74, .62, -.8, -.012), side(.74, .62, .8, -.012), side(1.14, 0, 0, -.03 - .07 * L)], [g2, g2, g1], Z + d, 'C')
    b.tri([side(.05, 0, 0, -.03), l - Z * .03, r - Z * .03], [g3] * 3, -Z, 'C'), b.tri([l - Z * .03, r - Z * .03, tip - Z * .03], [g3] * 3, -Z, 'C')
    return b


def uspruce(b, H=9.4, R=1.85, q=0, seed=1, snow=1.0, stem=.75, N=None, droop=1.0, gone=0.0, w=1.0):
    k0 = H / 9.4
    y0 = H * stem / 9.4
    # ---- the trunk: scales of bark, roots at the foot
    n = 9 if q == 0 else 5
    if q == 2:
        b.lathe([(.28 * k0, -.5), (.17 * k0, 1.2 * k0)], 5, [col('bark', .75), col('bark2', .6)], m='C')
    elif q == 0:
        prof = [(.40, -.55), (.30, -.05), (.215, .22), (.235, .24), (.20, .62), (.215, .64), (.17, 1.25)]
        b.lathe([(r * k0 * (1 if i > 1 else 1.0), z * k0) for i, (r, z) in enumerate(prof)], n, lambda p, nn, i, j: col(mix('bark', 'bark2', h2(j, i // 2 + seed)), (.62, .80, 1.05, .70, 1.05, .70, .45)[i]), m='C')
    else:
        b.lathe([(.30 * k0, -.5), (.19 * k0, .3 * k0), (.16 * k0, 1.2 * k0)], n, [col('bark', .7), col('bark', .9), col('bark2', .5)], m='C')
    # ---- the dark heart: nothing shines through between the boughs
    c = [(R * .20, y0 + .10 * H * 0 + .25 * k0), (R * .54, y0 + .62 * k0), (R * .44, y0 + (H - y0) * .38), (R * .30, y0 + (H - y0) * .64), (R * .17, y0 + (H - y0) * .84)]      # (wide enough near the top: no square trunk between two layers)
    cc = [col(GR3, .30), col(GR3, .50), col(GR3, .72), col(GR2, .80), col(GR2, .90)]
    b.lathe(c if q < 2 else [c[1], c[3], c[4]], [8, 6, 5][q], cc if q < 2 else [cc[1], cc[3], cc[4]], m='C')
    # ---- the tiers
    N = N or ([9, 9, 8, 7, 7, 6, 5, 5] if q == 0 else [7, 7, 6, 5, 4, 3] if q == 1 else [7, 6, 5, 4, 3])
    T = len(N)
    for t in range(T):
        f = t / T
        r = R * (1 - f) ** .84 * (.96 + .13 * h2(t, seed)) + .06 * R
        z = y0 + (H - y0) * (f * .905 + .04)
        gap = (H - y0) / T
        ph = h2(t, seed + 3) * 6
        for i in range(N[t]):
            k = seed * 97 + t * 13 + i
            az = ph + math.tau * (i + .34 * (h2(i, seed + t) - .5)) / N[t]
            L = r * (.90 + .24 * h2(k, 2))
            heavy = h2(k, 5)
            bare = heavy < .13 and q == 0 and t < T - 2
            if gone and 0 < t < T - 2 and h2(k, 15) < gone:
                continue
            L *= 1 + 1.6 * gone * (h2(k, 16) - .5)
            drop = (gap * (.50 + .42 * heavy) + .08 * L) * droop
            W = math.pi * r / N[t] * (1.20 if q == 0 else 1.32) * w
            if q == 2:
                light(b, z + gap * .30 * (h2(k, 7) - .5), az, L, W * 1.05, drop, snow * .20 * (r ** .75) * (.8 + .55 * heavy), k, r0=.03 * R, tone=.92 + .14 * h2(k, 9))
                continue
            bough(b, (0, 0), z + gap * .30 * (h2(k, 7) - .5), az, L, W, drop, snow * (.25 if q == 0 else .22) * (r ** .75) * (.8 + .55 * heavy), k, q, bare, r0=.03 * R, tone=.92 + .14 * h2(k, 9))
    # ---- the point: small boughs in two rows and a bare tip
    zb = (T - 1) / T * .905 + .04
    for k_, (f, m, lk) in enumerate(((.40, 4, .215), (.68, 3, .135)) if q < 2 else ((.42, 4, .22),)):
        z = y0 + (H - y0) * (zb + (1 - zb) * f)
        for i in range(m):
            k = seed * 53 + k_ * 7 + i
            L, az = R * lk * (.85 + .4 * h2(k, 2)) * (T / 8) ** .2, 1.3 * k_ + math.tau * (i + .3 * h2(i, seed + k_)) / m
            if q == 2:
                light(b, z, az, L, L * .52, L * .55, snow * .16 * R * lk * 3, k, r0=.02 * R, tone=1.0)
            else:
                bough(b, (0, 0), z, az, L, L * .50, L * (.45 + .3 * h2(k, 3)), snow * .16 * R * lk * 3, k, 1, False, r0=.02 * R, tone=1.0)
    n = 5 if q == 0 else 4 if q == 1 else 3
    z = lambda f: y0 + (H - y0) * (zb + (1 - zb) * f)
    b.lathe([(R * .085, z(.10)), (R * .045, z(.55)), (R * .030, z(.82)), (.002, H)] if q == 0 else [(R * .085, z(.10)), (R * .035, z(.70)), (.002, H)], n, lambda p, nn, i, j: col(mix(GR2, GR, .5), .75 + .12 * i), m='C')
    if q < 2:                                                            # a last crumb of snow on one side of it
        s = V3((math.cos(seed), math.sin(seed), 0))
        b.tri([V3((0, 0, z(.93))) + s * R * .012, V3((0, 0, z(.80))) + s * R * .055 + s.cross(Z) * R * .03, V3((0, 0, z(.80))) + s * R * .055 - s.cross(Z) * R * .03], 'snow', s + Z, 'C')
    return b


def bent(b, H, by, side=.8):
    """the crown hangs over under its snow: every point moves aside, more and more towards the top"""
    if by:
        d = V3((math.cos(side), math.sin(side), 0))
        for i, p in enumerate(b.V):
            t = clamp((p.z / H - .30) / .70)
            b.V[i] = p + d * by * t ** 2 - Z * (.10 * by * t ** 3)
            n = b.N[i]
            b.N[i] = (n - Z * n.dot(d) * 2 * t * by / (.7 * H)).normalized()
    return b


TREES = {                                                                # seed, half width, snow, tiers, drop, gone (boughs missing), bend: four tall ones that do not look alike
    'spruce': dict(seed=1, R=1.38),
    'spruce_b': dict(seed=5, R=1.10, snow=1.15, N=([7, 7, 7, 6, 6, 5, 5, 4, 4], [6, 6, 5, 5, 4, 4, 3], [6, 5, 5, 4, 4, 3]), droop=1.45, stem=.55, w=.92),
    'spruce_d': dict(seed=8, R=1.34, snow=1.75, N=([8, 8, 7, 7, 6, 5, 5], [7, 6, 6, 5, 4, 3], [6, 6, 5, 4, 3]), droop=1.25, by=1.15, w=1.05),
    'spruce_e': dict(seed=12, R=1.52, snow=.85, N=([7, 8, 7, 7, 6, 5, 5, 4], [6, 6, 5, 5, 4, 3], [6, 5, 5, 4, 3]), droop=.85, stem=1.35, gone=.13, w=1.12),
}


def pieces():
    out = {}
    for name, kw in TREES.items():
        kn = dict(kw)
        N, by = kn.pop('N', (None, None, None)), kn.pop('by', 0)
        old = [bent(HF.spruce(Bag(), q=q, seed=kw['seed'], R=kw['R'], snow=min(1.25, kw.get('snow', 1))), 9.4, by) for q in (1, 3)]
        out[name] = dict(levels=[bent(uspruce(Bag(), q=q, N=N[q], **kn), 9.4, by) for q in (0, 1, 2)] + old)
    kw = dict(seed=9, H=2.1, R=.36, snow=1.5, stem=.4)
    old = [HF.spruce(Bag(), q=q, **kw) for q in (1, 2, 3)]
    kw.update(R=.42, snow=.75)                                           # the young one: fewer, broader boughs
    out['spruce_c'] = dict(levels=[uspruce(Bag(), q=0, N=[7, 7, 6, 5, 4], **kw), uspruce(Bag(), q=2, N=[6, 5, 4, 3], **kw)] + old)
    out['forest_wall'] = dict(levels=[HF.wall(0), HF.wall(1), HF.wall(2)])
    return out


if __name__ == '__main__':
    for n, d in pieces().items():
        print('TREE', n, [len(b.F) for b in d['levels']], [round(max(v.z for v in b.V), 2) for b in d['levels']], [round(max(math.hypot(v.x, v.y) for v in b.V), 2) for b in d['levels']])
