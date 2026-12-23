"""Halfpipe ULTRA: the lantern at the way (many of them: kept light) and the old hay sledge."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hu_lib import *  # noqa: E402


def ulantern():
    """the arm reaches to +X; the light is a glowing box round x .72, z 2.58 (the game puts its own box of light there: the panes stand just outside it)"""
    b = Bag()
    b.lathe([(.13, -.5), (.12, .10), (.075, .20), (.06, .42), (.075, .46), (.045, .52), (.034, 1.7), (.050, 1.74), (.032, 1.80), (.028, 2.96), (.045, 2.99), (0, 3.06)], 6, lambda p, n, i, j: col('iron', (.7, .9, 1.5, 1.0, 1.7, 1.2, 1.0, 1.7, 1.1, 1.0, 1.6, 1.6)[i]), m='C')
    rbeam(b, (0, 0, 2.90), (.86, 0, 2.90), .05, .05, 'iron', r=.012, skip='F', m='C', tone=(1.5, 1.0, .6))
    A = [V3((.03 + .47 * math.sin(t), 0, 2.40 + .47 * (1 - math.cos(t)))) for t in [math.pi / 2 * i / 4 for i in range(5)]]      # a curved brace
    for p, q in zip(A, A[1:]):
        pipe(b, p, q, .018, .018, 'iron', 4, m='C')
    b.lathe([(.16, .06), (.24, .12), (.19, .26), (.0, .33)], 7, ['rut', 'snow', 'snow', 'run'], m='C')
    roll(b, [V3((.06 + .24 * i, 0, 2.92)) for i in range(4)], .09, .09, seed=3, m='C')
    c = V3((.72, 0, 0))
    sq = lambda r, z: (r * math.sqrt(2), z)
    b.lathe([sq(.235, 2.745), sq(.245, 2.77), sq(.10, 2.86), sq(.03, 2.90)], 4, [col('iron', .8), col('iron', 1.6), col('iron', 1.2), 'iron'], at=c, ph=.5, m='C', flat=True)
    b.lathe([sq(.232, 2.775), sq(.225, 2.82), sq(.13, 2.895), sq(.03, 2.915)], 4, ['rut', 'snow', 'run', 'run'], at=c, ph=.5, m='C')
    P = [c + V3((x * .13, y * .13, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4):
        p, q = P[i], P[(i + 1) % 4]
        o = (p + q) / 2 - c
        b.quad([p + Z * 2.405, q + Z * 2.405, q + Z * 2.60, p + Z * 2.60], ['lit', 'lit', 'FFF0C4', 'FFF0C4'], o, 'G')
        b.quad([p + Z * 2.60, q + Z * 2.60, q + Z * 2.75, p + Z * 2.75], ['FFF0C4', 'FFF0C4', 'lit', 'lit'], o, 'G')
        n, s = o.normalized(), (q - p).normalized()
        for a, w, z0, z1 in ((-.004, .030, 2.40, 2.76), (.234, .030, 2.40, 2.76), (.12, .018, 2.42, 2.75)):
            b.quad([p + s * a + n * .012 + Z * z0, p + s * (a + w) + n * .012 + Z * z0, p + s * (a + w) + n * .012 + Z * z1, p + s * a + n * .012 + Z * z1], col('iron', 1.1), n, 'C')
        b.quad([p + n * .014 + Z * 2.565, q + n * .014 + Z * 2.565, q + n * .014 + Z * 2.585, p + n * .014 + Z * 2.585], col('iron', 1.1), n, 'C')
    b.lathe([sq(.12, 2.40), sq(.155, 2.395), sq(.155, 2.365), sq(.05, 2.32), sq(.0, 2.31)], 4, [col('iron', 1.2), col('iron', 1.6), 'iron', col('iron', .7), 'iron'], at=c, ph=.5, m='C', flat=True)
    return b


def usledge():
    """an old hay sledge with curved horns, iron under its runners, a bundle tied with rope, thick snow; front to -Y"""
    b = Bag()
    for sd in (-1, 1):
        x = sd * .42
        A = [V3((x, y, z)) for y, z in ((1.08, .065), (.2, .06), (-.72, .065), (-1.0, .12), (-1.20, .26), (-1.30, .45), (-1.31, .64))]
        for p, q in zip(A, A[1:]):
            t = (q - p).normalized() * .02
            v = X.cross(t.normalized())
            rbeam(b, p - t, q + t, .075, .10, 'wood', up=v, r=.022, skip='F' if q is not A[-1] else 'F')
            if p.z < .3:
                o = v * (-.052 if v.z > 0 else .052)
                b.quad([p + X * a * .03 + o for a in (-1, 1)] + [q + X * a * .03 + o for a in (1, -1)], col('steel', .8), o)
        for y in (-.6, .1, .8):
            rbeam(b, (x, y, .09), (x * .97, y, .47), .065, .065, 'wood2', up=Y, r=.016, skip='FB')
    for y in (-.6, .1, .8):
        rbeam(b, (-.50, y, .43), (.50, y, .43), .07, .07, 'wood2', r=.018)
    pipe(b, (-.46, -1.30, .58), (.46, -1.30, .58), .025, .025, 'wood', 6, ends=True)
    for i in range(5):
        x0 = -.5 + .2 * i
        rbox(b, (x0, 0, .465), X, Y, Z, (.008, .192), (-.88 - .05 * h2(i, 1), .98 + .07 * h2(i, 2)), (0, .045), mix('board', 'raw2', .55 * h2(i, 3)), r=.012, tone=(1, .95, .5))
    b.lathe([(.05, -.44), (.17, -.41), (.205, -.18), (.19, 0), (.21, .18), (.175, .41), (.05, .44)], 9, lambda p, n, i, j: col(mix('raw', 'C9A45A', .7 * h2(i, j)), .72 + .4 * h2(j, i + 3)), at=(0, -.52, .70), axis=X)
    for x in (-.18, .18):
        b.lathe([(.205, -.022), (.222, 0), (.205, .022)], 9, col('raw2', .7), at=(x, -.52, .70), axis=X)
    pillow(b, (0, -.52, .86), X, Y, Z, (-.38, .38), (-.13, .13), .13, R=.10, nc=3, ns=2, over=.03, seed=5, hang=.04)
    pillow(b, (0, 0, .508), X, Y, Z, (-.46, .46), (-.22, .97), .24, R=.18, nc=3, ns=2, over=.05, seed=2, hang=.05, lump=.2)
    P = [V3((-.36 + .72 * t, -1.32 - .55 * math.sin(math.pi * t), .56 - .47 * math.sin(math.pi * t) ** .6)) for t in [i / 8 for i in range(9)]]      # the rope to pull it
    for p, q in zip(P, P[1:]):
        pipe(b, p, q, .012, .012, 'raw2', 4)
    return b


if __name__ == '__main__':
    for f in (ulantern, usledge):
        b = f()
        print('THING', f.__name__, tris(b), [[round(g(getattr(v, k) for v in b.V), 2) for k in 'xyz'] for g in (min, max)])
