"""The red rack railway: node train (top of the rails, middle of the train, drives to its own +X) with Car_0 (engine) .. Car_3, wheels and couplings as own nodes; train_LOD1 = one mesh for far away.
The way of the train (walls, tunnel mouth, viaduct, track) is in hk_rail.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from hk_lib import *  # noqa: E402

RED, RED2, ROOFR = 'C92F2B', '9E2027', 'B02A29'
# half a cross-section, from the sill over the wall and the shoulder to the middle of the roof: (y, z)
SEC = [(1.33, .62), (1.45, .92), (1.45, 1.62), (1.45, 2.58), (1.37, 2.80), (1.16, 3.14), (.74, 3.34), (0, 3.40)]


def shell(b, x0, x1, q=0, ribs=True, seed=1, snow=True):
    """the body between two places: sill, wall, shoulder, roof, both sides; grooves with snow; the roof red, snow only as a strip in the middle"""
    for sd in (-1, 1):
        P = lambda i, x: V3((x, sd * SEC[i][0], SEC[i][1]))
        for i in range(len(SEC) - 1):
            y0, z0 = SEC[i]
            y1, z1 = SEC[i + 1]
            c = {0: (col(RED2, .55), col(RED2, .9)), 1: (col(RED, .86), col(RED, 1.05)), 2: (col(RED, .94), col(RED, 1.1)), 3: (col(RED2, .9), col(RED2, .75)), 4: (col(ROOFR, .9), col(ROOFR, 1.1)), 5: (col(ROOFR, 1.05), col(ROOFR, .95)), 6: (col(ROOFR, .95), col(ROOFR, .9))}[i]
            b.quad([P(i, x0), P(i, x1), P(i + 1, x1), P(i + 1, x0)], [c[0], c[0], c[1], c[1]], (0, sd * (z1 - z0), y0 - y1))
        if q:
            continue
        for (y, z, w, h) in ((1.45, .90, .055, .05), (1.45, 2.62, .07, .06)):     # the ledge over the sill and the gutter over the windows: snow has packed into both
            b.quad([(x0, sd * (y + w), z), (x1, sd * (y + w), z), (x1, sd * (y + w), z + h), (x0, sd * (y + w), z + h)], RED2, (0, sd, 0))
            b.quad([(x0, sd * (y + w), z + h), (x1, sd * (y + w), z + h), (x1, sd * (y - .01), z + h + .07), (x0, sd * (y - .01), z + h + .07)], 'snow', (0, sd * .4, 1), 'S')
        b.quad([(x0, sd * 1.462, 1.42), (x1, sd * 1.462, 1.42), (x1, sd * 1.462, 1.52), (x0, sd * 1.462, 1.52)], 'cream', (0, sd, 0))
        if ribs:
            n = round((x1 - x0) / 1.45)
            for i in range(1, n):
                x = x0 + (x1 - x0) * i / n
                for k in (4, 5):
                    (ya, za), (yb, zb) = SEC[k], SEC[k + 1]
                    m = V3((0, sd * (zb - za), ya - yb)).normalized() * .035
                    A, B = V3((x, sd * ya, za)) + m, V3((x, sd * yb, zb)) + m
                    b.quad([A - X * .05, A + X * .05, B + X * .05, B - X * .05], RED2, m)
    if snow:
        roof_snow(b, x0 + .12, x1 - .12, q, seed)


def roof_snow(b, x0, x1, q=0, seed=1, w=.50, h=.17):
    """a wind-packed strip along the middle of the roof, ragged at its edges"""
    n = max(2, round((x1 - x0) / (1.3 if not q else 5)))
    rows = []
    zf = lambda y: 3.40 - .06 * abs(y) / .74
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        e = 0 if i in (0, n) else 1
        a, c = w * (.74 + .5 * h2(i, seed)), w * (.74 + .5 * h2(i, seed + 5))
        t = h * (.75 + .5 * h2(i, seed + 9)) * (.35 + .65 * e)
        if q:
            rows.append([V3((x, -a, 3.35)), V3((x, 0, 3.40 + t)), V3((x, c, 3.35))])
        else:
            rows.append([V3((x, -a, zf(a) - .01)), V3((x, -a * .62, zf(a * .6) + t * .8)), V3((x, 0, 3.40 + t)), V3((x, c * .62, zf(c * .6) + t * .8)), V3((x, c, zf(c) - .01))])
    b.sheet(rows, 'snow')


def flat(x, sd, y=1.475):
    """a rectangle on the side wall: from-to along the car, from-to up, how far proud"""
    return lambda a0, a1, c0, c1, o=0.0: [(x + a0, sd * (y + o), c0), (x + a1, sd * (y + o), c0), (x + a1, sd * (y + o), c1), (x + a0, sd * (y + o), c1)]


def panes(b, xs, w, z0=1.70, z1=2.50, dark=()):
    for sd in (-1, 1):
        for i, x in enumerate(xs):
            R = flat(x, sd)
            b.quad(R(-w / 2 - .06, w / 2 + .06, z0 - .06, z1 + .05, -.012), 'iron', (0, sd, 0))
            on = (i, sd) not in dark
            b.quad(R(-w / 2, w / 2, z0, z1, .012), ['lit2', 'lit2', 'lit', 'lit'] if on else ['pane', 'pane', 'pane2', 'pane'], (0, sd, 0), 'G' if on else 'T')


def door(b, x, sd, w=.8, z0=.70, z1=2.52):
    R = flat(x, sd)
    b.quad(R(-w / 2, w / 2, z0, z1), [col(RED2, .5), col(RED2, .5), col(RED2, .8), col(RED2, .8)], (0, sd, 0))
    b.quad(R(-w / 2 + .1, w / 2 - .1, 1.62, 2.38, .02), ['pane', 'pane', 'pane2', 'pane'], (0, sd, 0))
    b.box((x, sd * 1.42, .44), X, Y * sd, Z, (-w / 2, w / 2), (-.1, .16), (0, .07), 'iron', 'FDLR', snow=True)


def frame(b, x0, x1, boxes, bog=(-4.2, 4.2), q=0):
    """the heavy frame: side beams, tanks and boxes between the bogies, the bogies' own frames with axle boxes"""
    for sd in (-1, 1):
        b.box((0, sd * 1.20, 0), X, Y * sd, Z, (x0, x1), (-.12, .10), (.40, .66), 'iron', 'FTLR' if not q else 'FTLRD', tone=(1, 1, .6))
        if q:
            b.quad([(bog[0] - 1.4, sd * 1.25, .12), (bog[1] + 1.4, sd * 1.25, .12), (bog[1] + 1.4, sd * 1.25, .45), (bog[0] - 1.4, sd * 1.25, .45)], 'tyre', (0, sd, 0))
            continue
        for a, c, z0 in boxes:
            b.box((0, sd * .8, 0), X, Y * sd, Z, (a, c), (0, .42), (z0, .42), mix('iron', 'steel2', .3), 'FT', tone=(1, 1.1, .6))
        b.quad([(x0, sd * 1.36, .655), (x1, sd * 1.36, .655), (x1, sd * 1.29, .70), (x0, sd * 1.29, .70)], 'snow', (0, sd * .4, 1), 'S')
        for bx in bog:
            y = sd * 1.02
            up = [(-1.42, .52), (-.5, .50), (-.36, .24), (.36, .24), (.5, .50), (1.42, .52)]
            dn = [(-1.42, .34), (-.62, .30), (-.46, .10), (.46, .10), (.62, .30), (1.42, .34)]
            for i in range(5):
                b.quad([(bx + dn[i][0], y, dn[i][1]), (bx + dn[i + 1][0], y, dn[i + 1][1]), (bx + up[i + 1][0], y, up[i + 1][1]), (bx + up[i][0], y, up[i][1])], [col('steel2', .6), col('steel2', .6), col('steel2', .95), col('steel2', .95)], (0, sd, 0))
            for wx in (-.95, .95):
                b.box((bx + wx, y, .42), X, Y * sd, Z, (-.15, .15), (0, .10), (-.15, .15), 'steel2', 'FD', tone=(1.1, 1.0, .6))


def axle():
    """two wheels, bright tyres and dark faces; its pivot is the axle"""
    b = Bag()
    r, n = .42, 8
    for sd in (-1, 1):
        A = [math.tau * i / n for i in range(n)]
        o, i_ = [V3((r * math.cos(a), sd * .80, r * math.sin(a))) for a in A], [V3((r * math.cos(a), sd * .66, r * math.sin(a))) for a in A]
        for k in range(n):
            j = (k + 1) % n
            b.quad([o[k], o[j], i_[j], i_[k]], 'steel', (o[k] + o[j]) / 2 - V3((0, sd * .8, 0)))
            b.tri([o[k], o[j], (0, sd * .82, 0)], ['tyre', 'tyre', 'steel2'], (0, sd, 0))
    return b


def endwall(b, x, e):
    P = [V3((x, sd * y, z)) for sd, L in ((1, SEC), (-1, SEC[::-1][1:])) for y, z in L]
    for k in range(len(P)):
        b.tri([P[k], P[(k + 1) % len(P)], (x, 0, 1.8)], [col(RED2, .6), col(RED2, .6), col(RED2, .45)], (e, 0, 0))


def wagon(i, q=0):
    b = Bag()
    shell(b, -6.5, 6.5, q, seed=i * 7)
    if q:
        for sd in (-1, 1):
            b.quad(flat(0, sd)(-4.5, 4.5, 1.70, 2.50), ['lit2', 'lit2', 'lit', 'lit'], (0, sd, 0), 'G')
        frame(b, -6.3, 6.3, (), q=1)
    else:
        panes(b, [-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9], 1.02, dark={((i * 3 + 1) % 7, 1), ((i * 5 + 2) % 7, -1)})
        for x in (-5.35, 5.35):
            for sd in (-1, 1):
                door(b, x, sd)
        x = -3.6 + 2 * (i % 2)
        b.box((x, 0, 3.38), X, Y, Z, (-.9, .9), (-.52, .52), (0, .26), 'steel2', 'DT', tone=(1, 1.1, .6))
        b.cap((x, 0, 3.64), X, Y, (-.92, .92), (-.54, .54), .06, inset=.16)
        frame(b, -6.3, 6.3, ((-1.9, -.3, .10), (.3, 1.7, .16)))
    for e in (-1, 1):
        endwall(b, e * 6.5, e)
    if i == 3 and not q:                                                          # the last one: tail lamps, a window, snow blown against it
        for sd in (-1, 1):
            b.quad([(-6.52, sd * 1.12, 1.05), (-6.52, sd * .84, 1.05), (-6.52, sd * .84, 1.33), (-6.52, sd * 1.12, 1.33)], 'FF4A3A', -X, 'G')
        b.quad([(-6.52, -.55, 1.70), (-6.52, .55, 1.70), (-6.52, .5, 2.55), (-6.52, -.5, 2.55)], ['pane', 'pane', 'pane2', 'pane2'], -X)
        b.box((-6.5, 0, 0), X, Y, Z, (-.30, .1), (-1.30, 1.30), (.56, .92), mix('iron', 'steel2', .3), 'R', tone=(1, 1.1, .6), snow=True)
    return b.shade(reach=.35, k=.35) if not q else b


def coupling():
    """rubber folds between two cars and the draw gear under them (its pivot: the middle of the gap, on the rails)"""
    b = Bag()
    for k, (x0, x1) in enumerate(((-.56, -.30), (-.30, 0), (0, .30), (.30, .56))):
        a, c = (.92, .80) if k % 2 else (.80, .92)
        for sd in (-1, 1):
            b.quad([(x0, sd * a, .75), (x1, sd * c, .75), (x1, sd * c, 2.75), (x0, sd * a, 2.75)], [col('iron', .6), col('iron', .9), col('iron', 1.1), col('iron', .7)], (0, sd, 0))
        b.quad([(x0, -a, 2.75), (x1, -c, 2.75), (x1, c, 2.75), (x0, a, 2.75)], [col('iron', .8), col('iron', 1.2), col('iron', 1.2), col('iron', .8)], Z)
    b.box((0, 0, 0), X, Y, Z, (-.62, .62), (-.13, .13), (.42, .66), 'steel2', 'LRD')
    b.cap((0, 0, 2.76), X, Y, (-.40, .40), (-.62, .62), .13, inset=.16)
    return b


def engine(q=0):
    """angular front: three planes and two bevelled corners, a heavy plough, louvres, boxes on the roof"""
    b = Bag()
    xf = 4.55                                                                     # here the straight body ends
    shell(b, -6.5, xf, q, seed=3, snow=False)
    # rows: x of the middle, x of the corner, half width of the middle, half width at the corner, height
    rows = [(6.42, 6.05, .92, 1.33, .62), (6.50, 6.10, .95, 1.45, .92), (6.50, 6.10, .95, 1.45, 1.52), (6.36, 5.98, .95, 1.45, 1.66), (5.62, 5.32, .92, 1.42, 2.72), (5.30, 5.02, .86, 1.30, 2.94), (4.95, 4.80, .70, .98, 3.24), (4.75, 4.70, .3, .5, 3.38)]
    cs = [(col(RED2, .6), col(RED2, .9)), (col(RED, .85), col(RED, 1.05)), (col(RED, 1.1), col(RED, 1.2)), None, (col(RED2, .8), col(RED, 1.0)), (col(ROOFR, 1.05), col(ROOFR, .95)), (ROOFR, ROOFR)]
    zy = lambda z: next((ya + (yb - ya) * (z - za) / (zb - za) for (ya, za), (yb, zb) in zip(SEC, SEC[1:]) if za <= z <= zb), 0)
    for i in range(len(rows) - 1):
        (xa, ca, wa, ka, za), (xb, cb, wb, kb, zb) = rows[i], rows[i + 1]
        if cs[i] is None:                                                         # the windscreen: dark glass in two panes between red posts
            m = lambda t: V3((xa + (xb - xa) * t, 0, za + (zb - za) * t))
            nn = V3((zb - za, 0, xa - xb)).normalized()
            b.quad([(xa, -wa, za), (xa, wa, za), (xb, wb, zb), (xb, -wb, zb)], RED, nn)
            for sd in (-1, 1):
                p = [m(.08) + Y * sd * .06, m(.08) + Y * sd * (wa - .06), m(.90) + Y * sd * (wb - .05), m(.90) + Y * sd * .06]
                b.quad([v + nn * .02 for v in p], ['pane', 'pane', 'pane2', 'pane2'], nn)
                if not q:
                    b.quad([v + nn * .035 for v in (m(.02) + Y * sd * .08, m(.02) + Y * sd * (wa - .1), m(.13) + Y * sd * (wa - .22), m(.10) + Y * sd * .1)], 'snow', nn, 'S')
                    b.beam(m(.10) + Y * sd * .5 + nn * .05, m(.66) + Y * sd * .30 + nn * .05, .035, .03, 'iron', up=nn, skip='FBD')
        else:
            b.quad([(xa, -wa, za), (xa, wa, za), (xb, wb, zb), (xb, -wb, zb)], [cs[i][0]] * 2 + [cs[i][1]] * 2, (1, 0, .3))
        t = cs[i] or (col(RED2, .9), col(RED2, .75))
        for sd in (-1, 1):
            b.quad([(xa, sd * wa, za), (ca, sd * ka, za), (cb, sd * kb, zb), (xb, sd * wb, zb)], [col(t[0], .9), col(t[0], .85), col(t[1], .85), col(t[1], .9)], (1, sd, .2))
            b.quad([(ca, sd * ka, za), (xf, sd * zy(za), za), (xf, sd * zy(zb), zb), (cb, sd * kb, zb)], [col(t[0], .95)] * 2 + [col(t[1], .95)] * 2, (0, sd, .1 if zb < 2.75 else 1))
    for sd in (-1, 1):                                                            # the joint between body and nose is closed
        for (za, zb), (ys, zs) in (((2.72, 2.94), SEC[4]), ((2.94, 3.24), SEC[5]), ((3.24, 3.38), SEC[6])):
            b.tri([(xf, sd * zy(za), za), (xf, sd * ys, zs), (xf, sd * zy(zb), zb)], RED2, X)
        b.quad([(4.75, sd * .3, 3.38), (4.70, sd * .5, 3.38), (xf, sd * zy(3.38), 3.38), (xf, 0, 3.40)], ROOFR, Z)
    b.tri([(4.75, -.3, 3.38), (4.75, .3, 3.38), (xf, 0, 3.40)], ROOFR, Z)
    for y, x, z, r in ((-.70, 6.51, 1.22, .19), (.70, 6.51, 1.22, .19), (0, 5.33, 3.02, .17)):      # lamps: two low, one high
        n = 8 if not q else 5
        if not q:
            b.lathe([(r + .07, -.12 if z < 2 else -.42), (r + .07, .05), (r, .06)], n, ['iron', 'steel2', 'steel'], at=(x, y, z), axis=X)
        ring = [V3((x + .055, y + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n))) for i in range(n)]
        for i in range(n):
            b.tri([ring[i], ring[(i + 1) % n], (x + .075, y, z)], ['lit2', 'lit2', 'FFF6DC'], X, 'G')
    # the plough: a heavy wedge of dark steel, worn bright at its edge, snow thrown up on it
    A, B = V3((7.25, 0, .10)), V3((6.55, 0, .98))
    for sd in (-1, 1):
        C_, D = V3((6.10, sd * 1.50, .12)), V3((5.95, sd * 1.42, .86))
        l0, l1 = A + Z * .10, C_ + Z * .10
        b.quad([l0, l1, D, B], [col('steel2', 1.0), col('steel2', .8), col('iron', 1.0), col('iron', 1.25)], (1, sd * .8, .5))
        b.quad([A, C_, l1, l0], [col('steel', 1.2), col('steel', 1.0), 'steel', col('steel', 1.2)], (1, sd * .8, 0))
        if not q:
            b.quad([D, B, B - X * .35, D - X * .35], 'snow', Z, 'S')
            b.quad([D, D - X * .55, V3((5.55, sd * 1.42, .3)), V3((6.05, sd * 1.47, .3))], 'iron', (0, sd, 0))
            nn = V3((.5, sd * .4, .35)) * .06
            m0, m1, u0, u1 = l0.lerp(B, .18), l1.lerp(D, .10), l0.lerp(B, .50), l1.lerp(D, .62)
            v0, v1 = m0.lerp(m1, .5) - Z * .05, u0.lerp(u1, .45) + Z * .10
            b.quad([m0 + nn, v0 + nn * 1.6, v1 + nn * 1.4, u0 + nn], 'snow', (1, sd * .8, .5), 'S')
            b.quad([v0 + nn * 1.6, m1 + nn, u1 + nn, v1 + nn * 1.4], 'snow', (1, sd * .8, .5), 'S')
    if q:
        for sd in (-1, 1):
            R = flat(0, sd)
            b.quad(R(-5.6, 2.2, 1.66, 2.5), col(RED2, .5), (0, sd, 0))
            b.quad(R(4.48, 5.16, 1.78, 2.40, .01), 'lit', (0, sd, 0), 'G')
        b.box((0, 0, 3.32), X, Y, Z, (-5.9, 1.9), (-.86, .86), (0, .30), 'steel2', 'D', snow=True)
        frame(b, -6.3, 5.75, (), bog=(-4.2, 3.6), q=1)
        endwall(b, -6.5, -1)
        return b
    b.quad([(6.50, -.95, 1.525), (6.50, .95, 1.525), (6.36, .95, 1.70), (6.36, -.95, 1.70)], 'snow', (1, 0, .6), 'S')
    b.quad([(6.515, -.95, 1.40), (6.515, .95, 1.40), (6.515, .95, 1.50), (6.515, -.95, 1.50)], 'cream', X)
    b.box((0, 0, 0), X, Y, Z, (6.30, 6.62), (-1.30, 1.30), (.56, .92), mix('iron', 'steel2', .3), 'L', tone=(1, 1.1, .6), snow=True)      # the beam behind the plough
    b.box((0, 0, 0), X, Y, Z, (5.28, 5.86), (-.98, .98), (2.76, 2.88), RED2, 'L', tone=(1, 1, .5), snow=True)                              # the brow over the windscreen
    for sd in (-1, 1):
        b.quad([(6.515, sd * .95, 1.40), (6.115, sd * 1.462, 1.40), (6.115, sd * 1.462, 1.50), (6.515, sd * .95, 1.50)], 'cream', (1, sd, 0))
        b.quad([(6.115, sd * 1.462, 1.42), (xf, sd * 1.462, 1.42), (xf, sd * 1.462, 1.52), (6.115, sd * 1.462, 1.52)], 'cream', (0, sd, 0))
        b.beam((6.40, sd * 1.12, 1.02), (6.40, sd * 1.12, 1.62), .045, .045, 'steel', up=Y, skip='FB')
        b.box((6.05, sd * 1.45, .30), X, Y * sd, Z, (-.75, -.15), (-.2, .12), (0, .07), 'iron', 'DLR', snow=True)                          # the driver's step
    for sd in (-1, 1):                                                            # the sides: the cab's window and door, louvres of the machine room, hatches
        R = flat(0, sd)
        b.quad(R(4.42, 5.22, 1.72, 2.46), 'iron', (0, sd, 0))
        b.quad(R(4.48, 5.16, 1.78, 2.40, .02), ['lit2', 'lit2', 'lit', 'lit'], (0, sd, 0), 'G')
        door(b, 3.65, sd)
        for a in (-5.6, -3.55, -1.5, .55):
            b.quad(R(a, a + 1.62, 1.66, 2.52), 'iron', (0, sd, 0))
            for k in range(5):
                z0 = 1.72 + k * .15
                b.quad([(a + .06, sd * 1.535, z0), (a + 1.56, sd * 1.535, z0), (a + 1.56, sd * 1.49, z0 + .12), (a + .06, sd * 1.49, z0 + .12)], [col(RED, 1.0)] * 2 + [col(RED2, .55)] * 2, (0, sd, .3))
        for a in (-4.9, -.8):
            b.quad(R(a, a + 1.3, 1.00, 1.38), [col(RED2, .8), col(RED2, .8), col(RED2, 1.1), col(RED2, 1.1)], (0, sd, 0))
        b.beam((4.10, sd * 1.54, .8), (4.10, sd * 1.54, 2.3), .04, .04, 'steel', up=Y, skip='FB')
    for x0, x1, w, h in ((-5.9, -3.7, .86, .30), (-3.2, -.6, .92, .30), (.1, 1.9, .80, .28)):       # on the roof: resistor boxes behind grids, snow between and on them
        b.box((0, 0, 3.32), X, Y, Z, (x0, x1), (-w, w), (0, h), 'steel2', 'D', tone=(1.0, .9, .6))
        for k in range(5):
            a, c = x0 + .12 + (x1 - x0 - .24) * k / 5, (x1 - x0) / 5 * .62
            for sd in (-1, 1):
                b.quad([(a, sd * (w + .015), 3.40), (a + c, sd * (w + .015), 3.40), (a + c, sd * (w + .015), 3.27 + h), (a, sd * (w + .015), 3.27 + h)], 'iron', (0, sd, 0))
        b.cap((0, 0, 3.32 + h), X, Y, (x0 + .1, x1 - .1), (-w * .66, w * .60), .08, inset=.2)
    roof_snow(b, 2.15, 4.3, 0, 21, w=.50, h=.14)
    for y in (-.42, -.22):
        b.beam((4.05, y, 3.52), (4.72, y, 3.52), .10, .10, 'gold', skip='B')
    frame(b, -6.3, 5.75, ((-2.2, -.4, .08), (.2, 2.0, .12)), bog=(-4.2, 3.6))
    endwall(b, -6.5, -1)
    return b.shade(reach=.35, k=.35)


def train():
    ax, kids, far = axle(), {}, Bag()
    for i in range(4):
        k = {'Axle_%d_%d' % (i, j): dict(at=(x, 0, .42), bag=ax) for j, x in enumerate(c + w for c in ((-4.2, 3.6) if i == 0 else (-4.2, 4.2)) for w in (-.95, .95))}
        if i < 3:
            k['Coupling_%d' % i] = dict(at=(-7.0, 0, 0), bag=coupling())
        kids['Car_%d' % i] = dict(at=(21 - 14 * i, 0, 0), bag=engine() if i == 0 else wagon(i), kids=k)
        far.add(engine(1) if i == 0 else wagon(i, 1), Matrix.Translation((21 - 14 * i, 0, 0)))
    return dict(at=(0, 0, 0), bag=None, kids=kids), far


def flatten(t, M=Matrix()):
    M = M @ Matrix.Translation(t.get('at', (0, 0, 0)))
    out = [(t['bag'], M)] if t.get('bag') else []
    for c in t.get('kids', {}).values():
        out += flatten(c, M)
    return out


def pieces():
    import hk_rail
    t, far = train()
    return {'train': dict(levels=[t, far]), 'railway': dict(levels=[hk_rail.railway(0), hk_rail.railway(1)], hill=hk_rail.hill())}
