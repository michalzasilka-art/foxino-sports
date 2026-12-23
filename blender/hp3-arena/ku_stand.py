"""ULTRA: the stand of the arena, 8 m long, seven steep rows (the same places as kit.py's stand). stand_u(0) = close, stand_u(1) = middle distance."""
from ku_lib import *

SL, ROWN, DX, DH, X0, H1 = 8.0, 7, .86, 1.15, .12, 2.10
BACK, TOP = X0 + ROWN * DX, H1 + (ROWN - 1) * DH
AISLE, PER = .82, 8                                                # the stairs at the uphill end; people in a row beside them
A0, A1 = -SL / 2, SL / 2


def places():
    """(row, metres outwards from the boards, metres ahead, height over the deck before the fall): where the people of an ULTRA stand are"""
    r = random.Random(31)
    w = (SL - AISLE) / PER
    return [(k, X0 + DX * .47 + DX * k + r.uniform(-.05, .05), A0 + AISLE + w * (i + .5) + r.uniform(-.09, .09), H1 + k * DH) for k in range(ROWN) for i in range(PER)]


FX = .04                                                           # the whole front stands this much further out: not nearer to the rider than High's


def sign(kind):
    if kind == 'star':
        return [(math.sin(pi * i / 5) * (1 if i % 2 == 0 else .46), math.cos(pi * i / 5) * (1 if i % 2 == 0 else .46)) for i in range(10)]
    if kind == 'flake':                                            # six arms, each with two twigs
        h, P = .085, []
        A = [(.40, -h), (.63, -.36), (.76, -.30), (.62, -h), (1.0, -h * .8), (1.0, h * .8), (.62, h), (.76, .30), (.63, .36), (.40, h)]
        for k in range(6):
            t = pi / 2 - pi / 3 * k
            at = lambda u, v, t=t: (u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t))
            P += [at(u, -v) for u, v in A] + [at(2 * h * math.cos(pi / 6), -2 * h * math.sin(pi / 6))]
        return P
    return {'peak': [(-1, -.62), (-.28, .52), (.02, .10), (.34, .66), (1, -.62)], 'dia': [(-.62, 0), (0, .86), (.62, 0), (0, -.86)]}[kind]


def mark(kind, a, z, x, s, rim=0.0):
    """a quiet relief on a cushion, no letters: a peak, a star, a snowflake. x = the cushion's front; rim = how far it stands out, with a sloped edge (0: a flat one that leans out a little)"""
    from mathutils.geometry import tessellate_polygon
    P = sign(kind)
    n = len(P)
    if sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) > 0:
        P = P[::-1]                                                # clockwise in (ahead, up): seen from the pipe side of the RIGHT stand
    g = Geo()
    lo = min(v for _, v in P)
    top = [g.v((x - (rim or .012 * (v - lo)), a + s * u, z + s * v), (-1, 0, 0)) for u, v in P]
    for t in tessellate_polygon([[V3((u, v, 0)) for u, v in P]]):
        p = [P[k] for k in t]
        c = (p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1])
        if abs(c) > 1e-9:
            g.tri(*(top[k] for k in (t if c < 0 else t[::-1])))
    if rim:
        for i in range(n):
            (u0, v0), (u1, v1) = P[i], P[(i + 1) % n]
            d = math.hypot(u1 - u0, v1 - v0)
            o = (-(v1 - v0) / d, (u1 - u0) / d)                    # outwards of a clockwise outline
            w = rim * .55 / s
            m = V3((-.55, o[0] * .8, o[1] * .8)).normalized()
            q = [(x - rim, u0, v0), (x - rim, u1, v1), (x + .006, u1 + o[0] * w, v1 + o[1] * w), (x + .006, u0 + o[0] * w, v0 + o[1] * w)]
            g.quad(*(g.v((k, a + s * u, z + s * v), m) for k, u, v in q))
    return g.look('mark', ao=0, fn=lambda p, m, _, d: ('mark', clamp(.30 + .30 * clamp((p.z - z + s) / (2 * s)) + (.30 * m.z if m.x > -.9 else 0)), 0))


def boards_u(g0, l):
    n, g = 4, Geo()
    w = SL / n
    if l == 0:
        g.add(tone(skin([[(x, a, z) for x, z in ((.06, -.72), (.06, .02), (.02, .10), (.075, .30), (.075, 1.87))] for a in (A0, -2, 0, 2, A1)], out=lambda p: (-1, 0, 0)), 'tar', .34, .5, (-.7, .1, .16)))
        for i in range(n):
            a = A0 + w * (i + .5)
            g.add(box(.17, w - .07, 1.66, (.055, a, .15), .065, 2, 'pad2' if i % 2 else 'pad', .22, .30, 'r', grad=(.15, 1.8, .34)))
            g.add(mark(('peak', 'flake', 'peak', 'star')[i], a, .98, -.030, .44, .016))
            for z in (.42, 1.52):                                  # its straps: a bolt at each corner
                for m in (-1, 1):
                    g.add(disc((-.026, a + m * (w / 2 - .20), z), (-1, 0, 0), .042, .020, 6, 'zinc', .5, .3, ao=0))
        for i in range(n):                                         # the coral edge: four padded pipes, joined by sleeves
            a = A0 + w * i
            g.add(bar([(.055, a + .03, 1.955), (.055, a + w / 2, 1.955), (.055, a + w - .03, 1.955)], .112, 10, 'rail', .44, .40, ao=.7))
            g.add(collar((.055, a, 1.955), (0, 1, 0), .124, .10, 10, 'iron2', .5))
        g0.add(g.move((FX, 0, 0)))
        g = g0
        for i in range(5):                                         # the balustrade
            a = -3.6 + 1.8 * i
            g.add(bar([(.30, a, H1), (.30, a, H1 + .98)], .026, 6, 'zinc', .5, .3))
            g.add(disc((.30, a, H1), U3, .075, .035, 8, 'zinc', .5, .3))
        g.add(bar([(.30, A0, H1 + .98), (.30, A1, H1 + .98)], .038, 8, 'zinc', .52, .40, dome=False, ao=0))
        for z in (.34, .66):
            g.add(bar([(.30, A0, H1 + z), (.30, A1, H1 + z)], .013, 4, 'zinc', .6, .3, dome=False, ao=0))
    else:
        g.add(flat([(.03, A0, -.72), (.03, A1, -.72), (.03, A1, 1.90), (.03, A0, 1.90)], (-1, 0, 0), 'tar', .38))
        for i in range(n):
            a = A0 + w * i
            r = 'pad2' if i % 2 else 'pad'
            q = skin([[(x, y, z) for x, z in ((.036, .15), (-.03, .24), (-.03, 1.70), (.036, 1.84))] for y in (a + .03, a + w - .03)], out=lambda p: (-1, 0, 0))
            g.add(tone(q, r, .22, .30, (.15, 1.8, .34), 0))
            g.add(mark('peak' if i % 2 == 0 else 'dia', a + w / 2, .98, -.0304, .44 if i % 2 == 0 else .36))
        rows = [[(.055 - .112 * math.cos(t), a, 1.955 + .112 * math.sin(t)) for t in (-.7, .25, 1.2, 2.2, 3.1)] for a in (A0, A1)]
        g.add(tone(skin(rows, out=lambda p: (-.4, 0, 1)), 'rail', .44, .40, ao=0))
        g0.add(g.move((FX, 0, 0)))
        g = g0
        g.add(bar([(.30, A0, H1 + .98), (.30, A1, H1 + .98)], .04, 4, 'zinc', .52, .4, dome=False, ao=0))
        for i in range(3):
            a = -3.6 + 3.6 * i
            g.add(bar([(.30, a, H1), (.30, a, H1 + .98)], .03, 3, 'zinc', .5, .3, dome=False, ao=0))
    return g


def seat(x, a, z, ramp, w=.27):
    """a folded seat on the riser: swollen front, rounded top (16 triangles)"""
    P = [(.0, .0), (-.075, .05), (-.095, .24), (-.070, .43), (.0, .49)]
    q = skin([[(x + u, a + m * w * (1 - .10 * (h / .49) ** 2), z + h) for u, h in P] for m in (-1, 1)], out=lambda p: (-1, 0, 0))
    q.N = [V3((n.x, .30 * (-1 if i < 5 else 1), n.z)).normalized() for i, n in enumerate(q.N)]
    for m in (-1, 1):
        q.poly([q.v((x + u, a + m * w * (1 - .10 * (h / .49) ** 2), z + h), (-.2, m, 0)) for u, h in P])
    return q.look(ramp, ao=1, fn=lambda p, n, _, d: (ramp, clamp(.50 + .34 * n.z + .22 * (p.z - z) / .49), .2 * d))


def rows_u(g, l):
    for k in range(ROWN):
        x, z = X0 + k * DX, H1 + k * DH
        lo = z - (DH if k else .30)
        if l == 0:                                                 # riser, a rounded nose, the tread
            P = [(x, lo), (x, z - .16), (x - .022, z - .11), (x - .030, z - .045), (x - .012, z - .006), (x + .03, z), (x + DX, z)]
            q = skin([[(u, a, h) for u, h in P] for a in np.linspace(A0, A1, 6)], out=lambda p: (-.5, 0, .5))
            q.N = [V3((-1, 0, 0)) if i % 7 < 2 else U3 if i % 7 > 4 else m for i, m in enumerate(q.N)]
            g.add(q.look('step', ao=1, fn=lambda p, m, _, d, z=z, x=x: ('zinc' if abs(p.z - z + .045) < .07 and p.x < x + .01 else 'step', clamp((.62 if p.x > x + .02 else .16 + .30 * clamp((p.z - z + DH) / DH)) - .25 * clamp((p.x - x) / DX)), .8 * d)))
        else:
            P = [(x, lo), (x, z - .05), (x + .03, z), (x + DX, z)]
            q = skin([[(u, a, h) for u, h in P] for a in (A0, A1)], out=lambda p: (-.5, 0, .5))
            q.N = [V3((-1, 0, 0)) if i % 4 < 2 else U3 for i in range(len(q.V))]
            g.add(q.look('step', ao=0, fn=lambda p, m, _, d, z=z, x=x: ('step', .12 + .34 * clamp((p.z - z + DH) / DH) if m.z < .5 else .62 - .34 * clamp((p.x - x) / DX), 0)))
        # the seats: folded up, on the riser behind (the last row: on the back wall)
        xb, w = x + DX, (SL - AISLE) / PER
        if l == 0:
            for i in range(PER):
                a = A0 + AISLE + w * (i + .5)
                g.add(seat(xb - .03, a, z + .38, 'rail' if (i * 3 + k * 5) % 7 == 2 else 'seat'))
        else:
            a = A0 + AISLE
            g.add(flat([(xb - .08, a + .1, z + .42), (xb - .08, A1 - .1, z + .42), (xb, A1 - .1, z + .84), (xb, a + .1, z + .84)], (-1, 0, .3), 'seat', .60))
        if k < ROWN - 1:                                           # the stairs
            m = 3
            for j in range(m):
                q0, q1 = xb - .27 * (m - j), xb
                h1 = z + DH * (j + 1) / (m + 1)
                h0 = z + DH * j / (m + 1)
                hn = h1 - (.055 if l == 0 else 0)
                aa, ab = A0, A0 + AISLE - .10
                g.add(flat([(q0, aa, h0), (q0, ab, h0), (q0, ab, hn), (q0, aa, hn)], (-1, 0, 0), 'step', .30))
                g.add(flat([(q0, aa, h1), (q0, ab, h1), (q0 + .27, ab, h1), (q0 + .27, aa, h1)], U3, 'step', lambda p, q0=q0: .86 - .30 * clamp((p.x - q0) / .27)))
                if l == 0:
                    g.add(flat([(q0, aa, hn), (q0, ab, hn), (q0, ab, h1), (q0, aa, h1)], (-1, 0, .4), 'sun', .52))
                g.add(flat([(q0, ab, h0), (q1, ab, h0), (q1, ab, h1), (q0, ab, h1)], (0, 1, 0), 'step', .24))
                g.add(flat([(q0, aa, h0), (q0, aa, h1), (q1, aa, h1), (q1, aa, h0)], (0, -1, 0), 'step', .30))
    a = A0 + AISLE - .06                                           # the handrail along the stairs
    up = lambda x: H1 + (x - X0) / DX * DH + .95
    if l == 0:
        g.add(bar([(.62, a, up(.62) - .55), (.60, a, up(.60) - .06), (.70, a, up(.70)), (BACK - .5, a, up(BACK - .5)), (BACK - .36, a, up(BACK - .5) + .02)], .030, 7, 'sun', .46, .4))
        for k in range(1, ROWN, 2):
            x = X0 + k * DX + .2
            g.add(bar([(x, a, H1 + k * DH), (x, a, up(x))], .022, 5, 'zinc', .5, .3, dome=False))
    else:
        g.add(bar([(.60, a, H1), (.62, a, up(.62)), (BACK - .5, a, up(BACK - .5))], .034, 3, 'sun', .5, .3, dome=False, ao=0))
    return g


def back_u(g, lp, l):
    x, z0, z1 = BACK, TOP, TOP + 1.30
    if l == 0:                                                     # a wall of folded sheet between posts, a rail, a string of lamps, small flags without a sign
        n = 32
        P = [(x - (.0 if (i // 2) % 2 else .055), A0 + SL * (i + (.25 if i % 2 else -.25) * .5) / n) for i in range(1, n)]
        P = [(x, A0)] + P + [(x, A1)]
        q = Geo()
        for (xa, aa), (xb, ab) in zip(P, P[1:]):
            m = V3((-(ab - aa), xb - xa, 0)).normalized()
            q.quad(q.v((xa, aa, z0), m), q.v((xb, ab, z0), m), q.v((xb, ab, z1), m), q.v((xa, aa, z1), m))
        g.add(q.look('ink', ao=1, fn=lambda p, m, _, d: ('ink', clamp(.18 + .30 * (p.z - z0) + .10 * m.y), .7 * d)))
        for i in range(5):
            a = A0 + .10 + (SL - .2) * i / 4
            g.add(bar([(x + .07, a, z0 - .5), (x + .07, a, z0 + 1.80)], .060, 8, 'iron2', .42, .3))
            g.add(disc((x + .07, a, z0 + 1.785), U3, .085, .06, 8, 'zinc', .5, .3, .3, ao=0))
        g.add(bar([(x + .07, A0, z0 + 1.62), (x + .07, A1, z0 + 1.62)], .052, 8, 'zinc', .48, .4, dome=False, ao=0))
        g.add(bar([(x + .01, A0, z1), (x + .01, A1, z1)], .045, 6, 'rail', .44, .4, dome=False, ao=0))
    else:
        g.add(flat([(x, A0, z0), (x, A1, z0), (x, A1, z1), (x, A0, z1)], (-1, 0, .1), 'ink', lambda p: .20 + .30 * (p.z - z0)))
        for i in range(3):
            a = A0 + .10 + (SL - .2) * i / 2
            g.add(bar([(x + .07, a, z0), (x + .07, a, z0 + 1.80)], .062, 3, 'iron2', .42, .3, dome=False, ao=0))
        g.add(bar([(x + .07, A0, z0 + 1.62), (x + .07, A1, z0 + 1.62)], .06, 4, 'zinc', .48, .4, dome=False, ao=0))
    m = 4                                                          # the string of lamps hangs in bows from post to post
    for i in range(m):
        a0, a1 = A0 + .10 + (SL - .2) * i / m, A0 + .10 + (SL - .2) * (i + 1) / m
        at = lambda u: V3((x - .06, lerp(a0, a1, u), z0 + 1.74 - .30 * 4 * u * (1 - u)))
        if l == 0:
            g.add(bar([at(j / 6) for j in range(7)], .012, 3, 'iron2', .4, .3, dome=False, ao=0))
        for j in (.17, .5, .83):
            p = at(j) - V3((0, 0, .075))
            if l == 0:
                lights(lp, bulb(p, .062, 6), '#FFD489')
            else:
                q = Geo()
                q.poly([q.v(p + V3((0, u, v)), (-1, 0, 0)) for u, v in ((0, -.075), (.07, 0), (0, .075), (-.07, 0))])
                lights(lp, q, '#FFD489')
    return g


def winter_u(g, l):
    """snow that stayed: on the coral edge, on the back wall, in the corners of the stairs"""
    S_ = [(-3.75, -2.35, 1), (-1.35, .55, 2), (1.75, 3.55, 3)]
    for a, b, s in S_:
        g.add(snow((.055 + FX, a, 2.045), (.055 + FX, b, 2.045), .235, .085, s, .20 if l == 0 else .6, 7 if l == 0 else 3, .05, .9, .4, under=True))
    for a, b, s in ((-3.9, -1.1, 11), (.2, 3.7, 12)):
        g.add(snow((BACK + .07, a, TOP + 1.665), (BACK + .07, b, TOP + 1.665), .15, .075, s, .25 if l == 0 else .9, 5 if l == 0 else 3, .02, .3, .5, under=True))
    if l == 0:
        r = random.Random(4)
        for a, b, s in S_:
            for i in range(4):
                q = lerp(a + .22, b - .22, (i + r.uniform(.1, .9)) / 4)
                g.add(icicle((-.0565 + FX, q, 1.985), r.uniform(.12, .30), r.uniform(.016, .026)))
        for k in (1, 3, 4, 6):                                     # small heaps at the foot of the risers
            a = r.uniform(-2.6, 3.0)
            x, z = X0 + (k + 1) * DX, H1 + k * DH
            g.add(snow((x - .10, a - .5, z), (x - .10, a + .5, z), .24, .13, 40 + k, .25, 5, .0, 0, .5))
    return g


def sheet2(g, rows, cols, t, h):
    """one cloth, t thick on both sides of its rows, a colour for every strip"""
    q, m = skin(rows), len(rows[0])
    for s in (1, -1):
        for i in range(len(rows) - 1):
            k = Geo()
            A, B = ([k.v(q.V[j] + q.N[j] * (s * t), q.N[j] * s) for j in range(i_ * m, i_ * m + m)] for i_ in (i, i + 1))
            k.strip(A, B, False)
            c = cols[i % len(cols)]
            g.add(k.look(c, ao=0, fn=lambda p, n, _, d, c=c: (c, clamp(h + .25 * n.z), 0)))


def cloth(g, a, w, front, back, cols, n=5, fringe=True, sway=0.0):
    """a scarf or a blanket that hangs over the front rail: striped, seen from both sides"""
    x0, z0, r = .30, H1 + .98, .0405
    P = [(x0 - r - .012 * math.sin(3 * u), z0 - front * (1 - u)) for u in [k / n for k in range(n)]]
    P += [(x0 - r * math.cos(t), z0 + r * math.sin(t)) for t in (0, pi / 4, pi / 2, 3 * pi / 4, pi)]
    P += [(x0 + r + .010 * math.sin(3 * u), z0 - back * u) for u in [(k + 1) / 3 for k in range(3)]]
    m = 4 if w > .4 else 2
    rows = [[(x + (.014 * math.sin(j * 2.6 + i * .7) if not n <= i < n + 5 else 0), a + sway * max(0, 1 - i / n) + w * (j / m - .5) * (1 - .10 * max(0, 1 - i / n)), z) for j in range(m + 1)] for i, (x, z) in enumerate(P)]
    sheet2(g, rows, cols, .004, .46)
    if fringe:
        for row, c in ((rows[0], cols[0]),):
            for j in range(6):
                y = lerp(row[0][1], row[-1][1], (j + .5) / 6)
                g.add(flat([(row[0][0] - .004, y - .016, row[0][2] + .004), (row[0][0] - .006, y, row[0][2] - .075), (row[0][0] - .004, y + .016, row[0][2] + .004)], (-1, 0, 0), c, .5))
    return g


def cup(g, a, ramp):
    """a cup of cocoa on the coral edge"""
    c = V3((.055 + FX, a, 2.062))
    g.add(tone(lathe([(.034, 0), (.044, .012), (.050, .105), (.053, .112), (.045, .112), (.043, .092)], 12).move(c), ramp, .44, .36, ao=0))
    g.add(disc(c + U3 * .088, U3, .044, .008, 10, 'woodk', .22, .2, ao=0))
    g.add(bar([c + V3((0, .048, .090)), c + V3((0, .082, .082)), c + V3((0, .086, .048)), c + V3((0, .046, .028))], .009, 5, ramp, .44, .36, ao=0))


def bell(g, a, s=1.0):
    """a cowbell on a strap round the rail"""
    z = H1 + .98
    g.add(bar([(.258, a, z - .20 * s), (.252, a, z - .02), (.262, a, z + .040), (.300, a, z + .052), (.338, a, z + .040), (.345, a, z - .02), (.268, a, z - .20 * s)], .013, 4, 'rail', .40, .3, dome=False, ao=0))
    b = lathe([(.0, .0), (.034 * s, -.004), (.050 * s, -.030 * s), (.066 * s, -.120 * s), (.080 * s, -.150 * s), (.072 * s, -.150 * s), (.0, -.09 * s)][::-1], 12)
    g.add(tone(b.move((.250, a, z - .185 * s)), 'sun', .40, .42, ao=0))
    g.add(tone(lathe([(0, -.035), (.020, -.018), (.014, .010), (0, .06)], 6).move((.250, a, z - .185 * s - .09 * s - .045)), 'iron2', .5, .3, ao=0))


def things_u(g):
    """what the first row brought along: scarves and a blanket over the rail, cowbells, a drum, cups on the edge, a pennant by the stairs"""
    z = H1 + .98
    cloth(g, -2.42, .20, .62, .36, ('rail', 'white', 'rail', 'sun'), sway=.05)
    cloth(g, .28, .19, .50, .44, ('teal', 'white'), sway=-.04)
    cloth(g, 3.10, .20, .66, .30, ('plum', 'sun', 'plum', 'white'), sway=.03)
    cloth(g, 1.42, .86, .54, .30, ('plum', 'teal', 'plum', 'white'), n=8, fringe=False)
    bell(g, -1.36), bell(g, 2.36, 1.15)
    cup(g, -1.86, 'rail'), cup(g, .92, 'teal'), cup(g, 1.22, 'white')
    X_ = X.frame(V3((-1, 0, 0)), (0, 0, 1))                       # the drum hangs on the rail and looks at the pipe
    c = V3((.235, -.52, H1 + .56))
    g.add(tone(X.aim(lathe([(0, -.150), (.205, -.150), (.225, -.140), (.225, -.112), (.206, -.108), (.206, -.022), (.225, -.018), (.225, .010), (.205, .020)], 20), c, X_), 'rail', .42, .36, ao=0))
    g.add(tone(X.aim(lathe([(.205, .020), (0, .027)], 20), c, X_), 'white', .62, .2, ao=0))
    for k in range(10):                                            # its cords
        t, u = tau * k / 10, tau * (k + .5) / 10
        f = lambda t, d: c + V3((-d, .216 * math.cos(t), .216 * math.sin(t)))
        g.add(bar([f(t, -.010), f(u, -.120)], .007, 3, 'white', .6, .2, dome=False, ao=0))
    for m in (-1, 1):
        g.add(bar([c + V3((.06, m * .15, .15)), (.30, -.52 + m * .19, z)], .012, 4, 'woodk', .4, .3, dome=False, ao=0))
    a = -3.28                                                      # the pennant: a long triangle in stripes
    g.add(bar([(.262, a, H1 + .28), (.225, a, H1 + 2.12)], .015, 6, 'woodk', .5, .3))
    for k in (.36, .95):
        g.add(collar((.262 - .020 * (k - .28), a, H1 + k), U3, .030, .05, 6, 'sun', .5, 0, .015))
    n = 10
    rows = []
    for i in range(n + 1):
        u = i / n
        h = .46 * (1 - u) + .015
        zc = H1 + 1.86 - .10 * u * u
        rows.append([(.228 + .050 * u ** .7 * math.sin(6.2 * u - .4), a + .92 * u, zc + h * (v - .5)) for v in (0, .5, 1)])
    sheet2(g, rows, ('plum', 'plum', 'sun'), .003, .48)
    return g


def stand_u(l):
    g, lp = Geo(), Geo()
    boards_u(g, l), rows_u(g, l), back_u(g, lp, l), winter_u(g, l)
    if l == 0:
        things_u(g)
    return g, lp
