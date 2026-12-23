"""The board, the three targets, the word plate, the dart: the pieces that fill the picture."""


from dh_lib import *

BR, FACE, RIM, BACK = .63, .09, .168, .755                     # today's numbers (darts.js): the face's radius and depth, how far the rim stands out
TRIM, TR, TI, TB, TZ = .208, .1755, .1365, .091, .039          # a target: its rim, the scoring rings, how high its middle stands on the board
R_BULL, R_25, R_T0, R_T1, R_D0, R_D1 = .046, .098, .300, .362, .500, .566
SEG, SUB = 20, 2


def board():
    g = Geo()
    z = dict(z0=-.78, z1=.78)
    # the playing face: twenty fields, dark and lighter indigo, so every word and the white line stand out; the two scoring rings turquoise and coral
    for i in range(SEG):
        a, b = math.tau * (i - .5) / SEG, math.tau * (i + .5) / SEG
        odd = i % 2
        for r0, r1, k, up in ((R_25, R_T0, 'field', 0), (R_T0, R_T1, 'ring', 0), (R_T1, R_D0, 'field', 0), (R_D0, R_D1, 'ring', 0)):
            nm = ('violet' if odd else 'night') if k == 'field' else ('red' if odd else 'turq')
            h = (.10 if odd else .66) if k == 'field' else .62
            q = annulus(r0, r1, FACE, a, b, SUB)
            g.add(q.look(nm, fn=lambda p, n, hh, d, nm=nm, h=h: (nm, h + .22 * p.z / BR, d * .22)))
    g.add(annulus(R_BULL, R_25, FACE, 0, math.tau, 20).look('turq', fn=lambda p, n, h, d: ('turq', .62, d * .2)))
    g.add(face(lathe([(R_BULL, FACE), (R_BULL * .8, FACE + .006), (0, FACE + .009)], 20)).look('red', fn=lambda p, n, h, d: ('red', .55 + .5 * p.z / R_BULL * .3, 0)))
    g.add(annulus(R_D1, BR + .004, FACE, 0, math.tau, 40).look('night', fn=lambda p, n, h, d: ('night', .34 + .2 * p.z / BR, d)))
    # the raised lines
    wires = Geo()
    for r, n in ((R_BULL, 20), (R_25, 20), (R_T0, 40), (R_T1, 40), (R_D0, 40), (R_D1, 40)):
        wires.add(ringrib(r, FACE, .0050, .0065, n))
    for i in range(SEG):
        wires.add(rayrib(math.tau * (i + .5) / SEG, R_25, R_D1 + .012, FACE, .0036, .0052, .0055))
    g.add(wires.look('steel', fn=lambda p, n, h, d: ('steel', .5 + .3 * p.z / BR, .12), mat='M_ToyMetal'))
    # twenty studs in the outer ring, one for each field
    for i in range(SEG):
        t = math.tau * i / SEG
        q = lathe([(.013, FACE - .001), (.012, FACE + .005), (.007, FACE + .009), (0, FACE + .010)], 8).move(loc=(.598 * math.cos(t), .598 * math.sin(t), 0))
        g.add(face(q).look('violet' if i % 2 else 'turq', h=.75, ao=0))
    # the surround: a thick soft ring, violet on the outside, with a dark bed for the lamps
    P = [(BACK, -.02), (BACK, .085), (.748, .118), (.732, .140), (.728, .142), (.722, .134), (.684, .134), (.678, .146), (.672, .160), (.660, RIM), (.646, RIM - .004), (.634, RIM - .020), (.630, FACE - .002)]
    g.add(face(lathe(P, 56)).look('violet', fn=lambda p, n, h, d: (
        'night' if .680 < math.hypot(p.x, p.z) < .7285 and -p.y < .1415 else 'gold' if math.hypot(p.x, p.z) < .6785 and -p.y > .1445 else 'violet' if math.hypot(p.x, p.z) > .7 else 'night',
        .5 + .42 * p.z / BACK + .10 * n.z, d * .8), mat='M_ToyShiny'))
    # the drum behind it, so it stays solid from the side
    g.add(face(lathe([(.62, -.34), (.66, -.30), (.70, -.05), (BACK - .012, -.02), (BACK, -.02)], 56)).look('indigo', fn=lambda p, n, h, d: ('indigo', .45 + .35 * p.z / BACK, d)))
    # four clamps hold the ring
    for t in (45, 135, 225, 315):
        c = rbox(.15, .26, .13, .024, 2, taper=.86, swell=.004)
        c.move(loc=(0, -.03, .672))
        b = face(lathe([(.030, 0), (.030, .010), (.022, .018), (0, .020)], 10)).move(loc=(0, -.1545, .737))
        c.look('red', fn=lambda p, n, h, d: ('red', .5 + .3 * n.z, d), mat='M_ToyShiny')
        b.look('steel', h=.7, mat='M_ToyMetal')
        c.add(b)
        g.add(c.move(rot=(0, t, 0)))
    return g, dict(ground=False, reach=.09, bias=.002)


def light_ring():
    """the ring of light round the face: the code gives it its colour"""
    return face(lathe([(.6325, .1035), (.6320, .118), (.6262, .1275), (.6200, .118), (.6195, .0915)], 56)).look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


def bulb():
    """one lamp, for the board, the tower, the ramp, the gate (the code draws them all at once, each in its own colour); it looks up (+z)"""
    return lathe([(1.0, 0), (.92, .42), (.55, .82), (0, 1.0)], 10).look('lampw', h=.5, ao=0, mat='M_ToyGlow'), {}


def target(k):
    name = ('pink', 'gold', 'royal', 'turq')[k]
    g = Geo()
    z = lambda p: p.z / TRIM
    n = 44
    g.add(face(lathe([(TRIM, 0), (TRIM, .040), (.2035, .0525), (.193, .057), (.1825, .0525), (.178, .042), (.178, .024)], n)).look(name, fn=lambda p, q, h, d: (name, .52 + .40 * z(p) + .1 * q.z, d * .7), mat='M_ToyShiny'))
    s1, s2 = .027, .033
    g.add(face(lathe([(.179, s1), (TI + .003, s1)], n)).look('cream', fn=lambda p, q, h, d: ('white', .62 + .3 * z(p), d)))
    g.add(face(lathe([(TI + .003, s1 - .001), (TI, s2), (TB + .003, s2)], n)).look(name, fn=lambda p, q, h, d: (name, .60 + .30 * z(p), d)))
    g.add(face(lathe([(TB + .003, s2 - .001), (TB, TZ), (.034, TZ)], n)).look('white', fn=lambda p, q, h, d: ('white', .66 + .3 * z(p), d)))
    g.add(face(lathe([(.040, TZ - .002), (.0395, TZ + .0035), (.036, TZ + .006), (0, TZ + .008)], 28)).look('red', fn=lambda p, q, h, d: ('red', .62 + .3 * z(p), 0), mat='M_ToyShiny'))
    # its shape on the top of the rim: the answer has a colour AND a shape
    b = face(lathe([(.052, 0), (.052, .056), (.046, .066), (.0456, .066)], 18)).add(annulus(0, .0456, .066, 0, math.tau, 18))
    b.look(name, fn=lambda p, q, h, d: (name, .5 + 2.2 * p.z, d))
    s = extrude(shape(k, .029), .014, .005 if k < 3 else .002).move(loc=(0, -.078, 0)).look('white', h=.92, ao=0)
    g.add(b.add(s).move(loc=(0, 0, .205)))
    return g, dict(ground=False, reach=.05, bias=.0015)


def target_low(k):
    return None


def plate():
    """the word lies on this: a cream plate with a dark edge, 0.50 x 0.125; its front is flat at 0.020"""
    o = round_outline([(-.262, -.074), (.262, -.074), (.262, .074), (-.262, .074)], .070, 8)
    i = round_outline([(-.250, -.0625), (.250, -.0625), (.250, .0625), (-.250, .0625)], .060, 8)
    g = extrude(o, .018, .005).move(loc=(0, -.018, 0)).look('night', fn=lambda p, n, h, d: ('night', .5 + 3 * p.z, 0))
    g.add(extrude(i, .006, .002, tilt=.01).move(loc=(0, -.0215, 0)).look('white', fn=lambda p, n, h, d: ('white', .75 + 3 * p.z, 0)))
    return g, dict(ground=False)


# ------------------------------------------------------------------ the dart: its tip at 0, it flies away from the player (+y here, -z in the game)
DARTS = {'foxino': ('orange', 'violet', 'gold'), 'rob': ('turq', 'red', 'ice'), 'bruno': ('green', 'wood', 'gold'), 'holly': ('ice', 'pink', 'white'), 'friend': ('pink', 'royal', 'ice')}
LEN = .345


def back(g):
    """turned round z -> along -y: z = how far from the tip"""
    return g.move(rot=(90, 0, 0))


def fin(main, edge, low):
    """one fin in the x-z plane (x = out from the shaft, z = along it), 7 mm thick, soft all round, with a piped edge"""
    P = [(.0010, .206), (.0140, .211), (.0500, .260), (.0560, .285), (.0560, .333), (.0440, .345), (.0010, .322)]
    o = round_outline(P, [0, .010, .012, .014, .010, .010, 0], 1 if low else 3)
    if low:
        g = Geo()
        for s in (-1, 1):
            g.poly([g.v((u, s * .0022, v), (nu * .3, s, nv * .3)) for u, v, nu, nv in o])
        return g.look(main, fn=lambda p, n, h, d: (edge if p.x > .053 or p.z > .340 else main, .62, 0))
    g = Geo()
    rows = []
    for y, inset, ny in ((-.0036, .0090, -1), (-.0040, .0050, -.9), (-.0026, .0008, -.45), (.0026, .0008, .45), (.0040, .0050, .9), (.0036, .0090, 1)):
        rows.append([g.v((u - max(0, nu) * inset if u > .0011 else u, y, v - max(-1, min(1, nv * (1.4 if u < .0011 else 1))) * inset), (nu * (1 - abs(ny)), ny, nv * (1 - abs(ny)))) for u, v, nu, nv in o])
    g.poly(rows[0]), g.poly(rows[-1])
    for a, b in zip(rows, rows[1:]):
        g.strip(a, b, False)                                   # (open at its root, inside the shaft)
    I = {i: k for k, r in enumerate(rows) for i in r}
    for i in range(len(g.V)):
        nm = edge if I[i] in (1, 2, 3, 4) else main
        g.M[i] = (nm, None, None, 0, 1.0, None, (lambda p, n, h, d, nm=nm: (nm, .56 + 2.2 * (p.z - .27), 0)))
    return g


def dart(who, low=False):
    main, second, third = DARTS[who]
    s = 7 if low else 18
    g = Geo()
    # the soft tip: a round nose, so everybody sees that it can't hurt
    tip = [(0, 0), (.0062, .0015), (.0088, .0065), (.0086, .0115), (.0066, .0160), (.0066, .0420), (.0100, .0480)]
    g.add(lathe([tip[k] for k in ((0, 2, 4, 6) if low else range(7))], s).look('white', fn=lambda p, n, h, d: ('white' if p.z > .001 else 'cream', .60, .18 if .014 < p.z < .020 else 0)))
    # the barrel: a fat body with three grip rings
    if low:
        B = [(.0100, .0480), (.0205, .0600), (.0215, .1250), (.0120, .1560)]
        g.add(lathe(B, s).look(second, fn=lambda p, n, h, d: (second, .5 + .3 * n.y, 0), mat='M_ToyShiny'))
    else:
        B = [(.0100, .0480), (.0165, .0500), (.0205, .0560), (.0212, .0640)]
        g.add(lathe(B, s).look('steel', fn=lambda p, n, h, d: ('steel', .5, 0), mat='M_ToyMetal'))
        B, z = [(.0212, .0640)], .0640
        for k in range(3):
            B += [(.0212, z + .0010), (.0184, z + .0034), (.0184, z + .0066), (.0222, z + .0092), (.0226, z + .0125), (.0214, z + .0150)]
            z += .0150
        g.add(lathe(B, s).look(second, fn=lambda p, n, h, d: (second, .58, .55 if math.hypot(p.x, p.y) < .0190 else 0), mat='M_ToyShiny'))
        g.add(lathe([(.0214, z), (.0218, z + .012), (.0205, z + .026), (.0160, z + .036), (.0125, z + .040)], s).look(second, fn=lambda p, n, h, d: (second, .55 + .25 * n.z, 0), mat='M_ToyShiny'))
        g.add(lathe([(.0070, z + .0375), (.0138, z + .0378), (.0152, z + .0400), (.0152, z + .0455), (.0138, z + .0478), (.0070, z + .0481)], s).look(third, fn=lambda p, n, h, d: (third, .62, 0), mat='M_ToyShiny'))
    # the shaft and the four fins
    g.add(lathe([(.0110, .1550), (.0088, .1700), (.0088, .3180), (.0070, .3270), (0, .3290)] if not low else [(.0100, .1550), (.0085, .3200), (0, .3270)], s if low else 12).look(third, fn=lambda p, n, h, d: (third, .55, .3 * max(0, 1 - abs(p.z - .162) / .010))))
    for k in range(4):
        g.add(fin(main, second, low).move(rot=(0, 0, 45 + 90 * k)))
    return back(g), dict(ground=False, reach=.03, bias=.0008)


PIECES = {'board': board, 'board_light': light_ring, 'bulb': bulb, 'plate': plate, **{'target_%d' % k: (lambda k=k: target(k)) for k in range(4)},
          **{'dart_' + w: (lambda w=w: dart(w)) for w in DARTS}, **{'dart_' + w + '_LOD1': (lambda w=w: dart(w, True)) for w in DARTS}}
