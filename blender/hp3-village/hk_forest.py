"""spruces heavy with snow, one material (M_ToyCloth), foot at 0: spruce and spruce_b (9.4 m, the same room: r 1.85), spruce_c (a young one, 2.1 m), each with _LOD1.._LOD3;
forest_wall: a piece of a closed wood, 14 m along the slope, for the far flanks."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402

GR, GR2, GR3 = '41765F', '2C5645', '1A3833'


def ring(z, r, n, ph, w=0.0, seed=0, at=(0, 0), dz=0.0):
    """one ring of points; w = how much longer every other bough is, dz = how much lower the long ones hang"""
    out = []
    for k in range(n):
        a = ph + math.tau * k / n + .35 / n * (h2(k, seed) - .5)
        q = 1 + w * ((1 if k % 2 else -1) * .5 + .7 * (h2(k, seed + 1) - .5))
        out.append(V3((at[0] + r * q * math.cos(a), at[1] + r * q * math.sin(a), z - dz * (q - 1 + .5 * w) * r)))
    return out


def spruce(b, H=9.4, R=1.85, q=0, seed=1, snow=1.0, at=(0, 0, 0), lean=0.0, stem=.75):
    o = V3(at)
    T = {0: 5, 1: 4, 2: 2, 3: 1}[q]
    N = {0: (12, 12, 10, 8, 6), 1: (8, 6, 6, 4), 2: (4, 4), 3: (4,)}[q]
    y0 = H * stem / 9.4
    if q < 2:
        n = 5 if q == 0 else 3
        b.sheet([[o + V3((r * math.cos(math.tau * k / n), r * math.sin(math.tau * k / n), z)) for k in range(n)] for r, z in ((.26 * H / 9.4, -.5), (.17 * H / 9.4, H * .22) if q == 0 else (R * .072, H * .47))], [col('bark', .7), col('bark2', .55)][0], up=None, m='C', close=True)
    for t in range(T):
        f = t / T
        n = N[t]
        z = y0 + (H - y0) * (f * .90 + .015)
        r = R * (1 - f) ** .82 * (.95 + .12 * h2(t, seed)) + .10 * R
        h = (H - y0) / T * (1.62 - .42 * f)
        ph = h2(t, seed + 3) * 6
        c = (o.x + lean * f * f * H * .1, o.y)
        g = lambda z_, r_, w=0.0, dz=0.0: [p + V3((0, 0, o.z)) for p in ring(z_, r_, n, ph, w, seed * 7 + t, c, dz)]
        droop = r * .16
        if q == 3:                                                                                     # far away: a white cap, dark green under it
            A, B = g(z, r), g(z + h * .24, r * .74)
            b.sheet([A, B], lambda p, nn, i, j: col(mix(GR2, 'broke', .05)) if i == 0 else col(mix('snow', GR, .38)), up=None, m='C', close=True)
            for k in range(n):
                b.tri([B[k], B[(k + 1) % n], (c[0], c[1], o.z + H)], [col(mix('snow', GR, .38))] * 2 + ['snow'], (B[k] + B[(k + 1) % n]) / 2 - V3((c[0], c[1], B[0].z)), 'C')
            continue
        if q == 2:
            A, tip = g(z, r, .25, .5), V3((c[0], c[1], min(o.z + z + h * 1.02, o.z + H)))
            for k in range(n):
                j = (k + 1) % n
                m = A[k].lerp(tip, .20), A[j].lerp(tip, .20)
                out = (A[k] + A[j]) / 2 - V3((c[0], c[1], A[0].z)) + Z * .5
                if True:
                    b.quad([A[k], A[j], m[1], m[0]], [col(GR2)] * 2 + [col(GR)] * 2, out, 'C')
                    b.tri([m[0], m[1], tip], [col('snow', .95)] * 2 + ['snow'], out, 'C')
                else:
                    b.tri([A[k], A[j], tip], [mix(GR, 'snow', .45)] * 2 + ['snow'], out, 'C')
            continue
        w = .52 if q == 0 else .36
        th = snow * r * .14
        inner, crest, lip = g(z + h, r * .06), g(z + h * .42 + th * .4, r * .54, w * .55, -.10), g(z + h * .13 + th * .2, r * .86, w, .22)
        white = lambda p, nn, i, j: col(mix('snow', 'broke', .45 if i == 0 else 0), 1.0) if h2(j * 3 + t, seed + 9) < .86 or i == 0 else mix('snow', GR, .30)
        b.sheet([inner, crest, lip] if q == 0 else [inner, lip], white, m='C', close=True)
        hang = g(z - droop, r * .97, w * .85, .50)
        lip2 = [p.lerp(V3((c[0], c[1], p.z)), .03) - Z * .0016 * H for p in lip]
        b.sheet([lip2, hang], lambda p, nn, i, j: col(GR3, .9) if i == 0 else col(GR if j % 2 else GR2, .85 + .4 * h2(j, seed + t)), up=None, m='C', close=True)
        if q == 0 and t < 3:                                                                           # under the boughs it is dark
            for k in range(n):
                j = (k + 1) % n
                b.tri([hang[k], hang[j], (c[0], c[1], o.z + z + h * .22)], [col(GR3, .9)] * 2 + [col(GR3, .35)], -Z + ((hang[k] + hang[j]) / 2 - V3((c[0], c[1], hang[k].z))) * -.3, 'C')
    return b


def wall(q=0):
    """trees of a closed wood seen from the side: he rides towards -Y and the slope falls 0.38 per metre that way; the near row stands in front of the gaps of the far one"""
    b = Bag()
    if q == 2:                                                                                         # from far away: a wood of points, three triangles each
        for x, n, H0, sd in ((-1.7, 7, 9.6, 3), (1.7, 7, 12.4, 5)):
            for k in range(n):
                y, H, r = -7 + 14 * (k + .5) / n, H0 * (.86 + .3 * h2(k, sd)), 1.75 + .4 * h2(k, sd + 1)
                x_, ph = x + (.4 if k % 2 else -.4), h2(k, sd + 2) * 6
                P = [V3((x_ + r * math.cos(ph + a), y + r * math.sin(ph + a), y * .38 - .8)) for a in (0, 2.094, 4.189)]
                for i in range(3):
                    A, B = P[i], P[(i + 1) % 3]
                    b.tri([A, B, V3((x_, y, y * .38 - .8 + H))], [col(mix(GR, 'snow', .15))] * 2 + ['snow'], (A + B) / 2 - V3((x_, y, A.z)), 'C')
        return b
    L = [(-6.0, -1.6, 10.5, 2.1), (-3.0, -1.9, 9.0, 1.9), (.2, -1.5, 11.4, 2.2), (3.2, -1.9, 9.6, 2.0), (6.0, -1.4, 10.8, 2.1), (-4.6, 1.6, 12.5, 2.3), (-1.4, 1.8, 13.4, 2.4), (1.8, 1.5, 12.2, 2.3), (4.8, 1.8, 13.2, 2.4)]
    for i, (y, x, H, R) in enumerate(L):
        spruce(b, H, R, q=2 if q == 0 else 3, seed=20 + i, at=(x, y, y * .38 - .7), stem=.1)
    return b


def pieces():
    out = {}
    for name, kw in (('spruce', dict(seed=1, R=1.38)), ('spruce_b', dict(seed=5, R=1.32, snow=1.25)), ('spruce_c', dict(seed=9, H=2.1, R=.36, snow=1.5, stem=.4))):
        out[name] = dict(levels=[spruce(Bag(), q=q, **kw) for q in ((0, 1, 2, 3) if name != 'spruce_c' else (1, 2, 3))])
    out['forest_wall'] = dict(levels=[wall(0), wall(1), wall(2)])
    return out
