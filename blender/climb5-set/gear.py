"""Gear near the lens: three holds (near and far), three answer plates with their glowing rims and break pieces, the same in ice, karabiner, quickdraw, anchor, knot, chalk bag, ice axe, falling stones.
A hold: the rock is at y = 0, it stands out toward -y and goes 11 cm into the rock (open behind). Its colour is grey: the game puts the climber's colour on it; blue-grey = the steel bolt, very light = chalk."""
from set_lib import *
from things import cub

INFO = {}
STEEL = dict(ao=.8)


def steel(p, n, h, d):
    return ('metal', .35 + .45 * max(0, n.z) + .25 * max(0, -n.y), d)


def bolt(at, r=.0135, low=False):
    """a round steel head with a hexagon in it, looking at the lens"""
    g = lathe([(r * 1.35, -.004), (r * 1.35, .002), (r * 1.12, .0055), (r * .62, .006), (0, .006)], 10).look('metal', fn=steel)
    g.add(lathe([(r * .60, .0055), (r * .57, .0074), (0, .0074)], 6).look('dark', h=.35))
    return g.move(rot=(90, 0, 0)).move(loc=at)


def hold(f, box, tris, at, chalk, far=False, two=False):
    """f(x, y, z) for y <= 0; behind the plane it goes straight back. two = a bolt on the left as well as on the right"""
    (x0, x1), (z0, z1), y0 = box
    ax = (lambda x: np.abs(x)) if two else (lambda x: x)
    hole = lambda x, y, z: np.maximum(np.sqrt((ax(x) - at[0]) ** 2 + (z - at[2]) ** 2) - .0225, y - at[1] - .011)

    def F(x, y, z):
        d = np.maximum(f(x, np.minimum(y, 0), z), y - .108)
        return d if far else smax(d, -hole(x, y, z), .004)
    g = vol(F, (x0 - .015, y0 - .015, z0 - .015), (x1 + .015, .116, z1 + .015), .0052 if not far else .007, tris, blur=1 if not far else 2, drop=lambda P: P[:, 1] > .099)
    cx, cy, cz, cr = chalk

    def look(p, n, h, d):
        t = math.sqrt((p.x - cx) ** 2 / 2.2 + (p.y - cy) ** 2 + (p.z - cz) ** 2) / cr
        w = max(0, 1 - t) ** .7 * max(0, n.z * 1.4)
        return ('hold', min(1.0, .34 + .30 * (p.z - z0) / (z1 - z0) + .16 * n.z + .55 * w), d)
    g.look('hold', fn=look)
    if not far:
        for sx in (1, -1)[:2 if two else 1]:
            g.add(bolt((at[0] * sx, at[1] + .0095, at[2])))
    return g


def planes(d, x, y, z, P, k=.010):
    for nx, ny, nz, o in P:
        l = math.sqrt(nx * nx + ny * ny + nz * nz)
        d = smax(d, (nx * x + ny * y + nz * z) / l - o, k)
    return d


def f_jug(x, y, z):
    d = ell(x, y, z - .006, .128, .118, .108)
    d = planes(d, x, y, z, [(0, -1, .15, .092), (.75, -.55, -.35, .088), (-.75, -.55, -.35, .088), (0, -.75, -.7, .086), (.8, -.35, .5, .098), (-.8, -.35, .5, .098), (0, 0, 1, .084), (0, 0, -1, .094)])
    pocket = np.minimum(cap3(x, y, z, (-.052, -.030, .088), (.052, -.030, .088), .036), 9)
    return smax(d, -pocket, .014)


def f_edge(x, y, z):
    b = .012 * (1 - (x / .14) ** 2)
    d = box3(x, y + 0 * x, z, .138, .083, .046, .020)
    d = planes(d, x, y, z, [(0, -.72, -.69, .058), (.9, -.42, -.1, .112), (-.9, -.42, -.1, .112), (.35, -.9, .1, .080), (-.35, -.9, .1, .080)])
    groove = cap3(x, y, z, (-.092, -.026, .056), (.092, -.026, .056), .025)
    return smax(d, -groove, .012) - 0 * b


def f_pinch(x, y, z):
    w = .058 - .017 * np.exp(-((z - .004) / .036) ** 2)
    d = (np.sqrt((x / w) ** 2 + (y / .105) ** 2 + (z / .102) ** 2) - 1) * .05
    return planes(d, x, y, z, [(0, -1, .10, .088), (.62, -.78, 0, .066), (-.62, -.78, 0, .066), (0, -.5, .86, .086), (0, -.5, -.86, .086)], .008)


def f_wide(x, y, z):
    """where he lands with both hands: as wide as an answer, the lip at the answer's grip"""
    z = z - .064 + .006 * (1 - (x / .34) ** 2)
    d = box3(x, y, z, .340, .088, .052, .022)
    d = planes(d, x, y, z, [(0, -.72, -.69, .066), (.9, -.42, -.1, .300), (-.9, -.42, -.1, .300), (.16, -.97, .1, .088), (-.24, -.97, .1, .092), (.5, -.1, -.8, .198), (-.5, -.1, -.8, .206)])
    return smax(d, -cap3(x, y, z, (-.265, -.028, .064), (.265, -.028, .064), .028), .012)


HOLDS = {
    'Jug':   (f_jug, ((-.12, .12), (-.098, .088), -.108), (0, -.091, -.028), (0, -.045, .060, .085), 330, 132),
    'Edge':  (f_edge, ((-.140, .140), (-.048, .048), -.086), (0, -.079, .006), (0, -.030, .036, .085), 300, 104),
    'Pinch': (f_pinch, ((-.060, .060), (-.104, .104), -.092), (0, -.087, .008), (0, -.045, .092, .055), 290, 112),
}
GRIP = {'Jug': (0, -.042, .066), 'Edge': (0, -.036, .034), 'Pinch': (0, -.042, .092)}


# ------------------------------------------------------------------ the answers: outline = the kit's shapes made wide (0 left triangle, 1 middle circle, 2 right square)
def outline(k, s=0.0, seg=4):
    """counter-clockwise seen from the lens (x right, z up); s = how much bigger"""
    if k == 0:
        P = round_outline([(-.219, -.096), (.219, -.096), (.196, .034), (0, .124), (-.196, .034)], [.030, .030, .040, .050, .040], seg)
    elif k == 1:
        n = 34
        P = []
        for i in range(n):
            t = math.tau * i / n
            c, q = math.cos(t), math.sin(t)
            e = 2 / 2.35
            x, z = .222 * math.copysign(abs(c) ** e, c), .108 * math.copysign(abs(q) ** e, q)
            nx, nz = math.copysign(abs(c) ** (2 - e), c) / .222, math.copysign(abs(q) ** (2 - e), q) / .108
            l = math.hypot(nx, nz)
            P.append((x, z, nx / l, nz / l))
    else:
        P = round_outline([(-.220, -.100), (.220, -.100), (.220, .100), (-.220, .100)], .020, seg)
    return [(u + nu * s, v + nv * s, nu, nv) for u, v, nu, nv in P]


def band(O, prof, look=None):
    """a strip round an outline. prof = [(how far out, y, normal out, normal y)]"""
    g = Geo()
    R = [[g.v((u + nu * s, y, v + nv * s), (nu * a, b, nv * a)) for u, v, nu, nv in O] for s, y, a, b in prof]
    for a, b in zip(R, R[1:]):
        g.strip(a, b)
    g.R = R
    return g


BADGE = {0: [(-.0165, -.0125), (.0165, -.0125), (0, .0175)], 2: [(-.0135, -.0135), (.0135, -.0135), (.0135, .0135), (-.0135, .0135)]}
COL = ('magenta', 'gold', 'royal')


def shape(k, s=1.0):
    if k == 1:
        return [(.0165 * s * math.cos(t), .0165 * s * math.sin(t), math.cos(t), math.sin(t)) for t in (math.tau * i / 14 for i in range(14))]
    return round_outline([(x * s, z * s) for x, z in BADGE[k]], .004 * s, 2)


def badge(k, y):
    """the small medal under the word: dark ring, the answer's colour, its shape in white"""
    g = lathe([(.0335, -.030), (.0335, .000), (.0300, .0045), (.0255, .005)], 18).look('ink', fn=lambda p, n, h, d: ('ink', .55 + .3 * n.z, d))
    g.add(lathe([(.0262, .0046), (.0225, .0066), (0, .0070)], 18).look(COL[k], fn=lambda p, n, h, d: (COL[k], .55 + .2 * n.z, d)))
    g.move(rot=(90, 0, 0))
    o = shape(k)
    g.add(extrude(o, .006, .0018).move(loc=(0, -.0105, 0)).look('white', h=.95, ao=.3))
    return g.move(loc=(0, y, -.112))


def answer(k, ice=False):
    """cream face for the word, sunk 1 cm into its rim's bed; the rim (its own piece) glows"""
    O = outline(k)
    face, back = ('ice', 'ice') if ice else ('cream', 'ink')
    g = Geo()
    c = [g.v((u - nu * .012, -.055, v - nv * .012), (nu * .10, -1, nv * .10)) for u, v, nu, nv in O]
    g.poly(c)
    g.look(face, fn=lambda p, n, h, d: (face, (.80 if ice else .72) + 1.0 * p.z, 0 if not ice else d * .5), mat='M_ToyFace')
    e = band(O, [(-.0118, -.0548, -.3, -1), (-.004, -.0500, -.8, -.5), (-.003, -.030, -1, 0)])
    g.add(e.look(back, fn=lambda p, n, h, d: (back, .45, d * .6)))
    b = band(O, [(.012, -.030, 1, -.3), (.020, .004, 1, 0), (.022, .060, 1, 0)])                # the foot: goes into the rock
    g.add(b.look(back, fn=lambda p, n, h, d: (back, .30 + 2.0 * max(0, p.z) + .2 * n.z, d)))
    return g.add(badge(k, -.062))


def rim(k):
    """the rim that glows (drawn without light): 24 mm wide, round"""
    O = outline(k)
    g = band(O, [(-.006, -.0490, -1, -.1), (-.006, -.0600, -.85, -.5), (.001, -.0665, -.3, -1), (.012, -.0670, .25, -1), (.021, -.0600, .85, -.5), (.024, -.0480, 1, 0), (.018, -.0280, .8, .6)])
    c = COL[k]
    return g.look(c, fn=lambda p, n, h, d: (c, .50 + .42 * max(0, -n.y) + .15 * n.z - .25 * max(0, n.y), 0), mat='M_ToyGlow')


def clip2(P, a, b, c):
    """the part of a convex outline with a x + b z <= c"""
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        s, t = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if s <= 0:
            out.append(p)
        if s * t < 0:
            w = s / (s - t)
            out.append((p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w))
    return out


SEEDS = [(-.155, .035), (-.045, .060), (.075, .050), (.170, .020), (-.120, -.060), (.010, -.050), (.125, -.065)]


def pieces(k, ice=False):
    """the plate in seven lumps, each where it sits in the whole one"""
    O, out = [(u, v) for u, v, _, _ in outline(k, seg=2)], []
    face, side = ('ice', 'ice') if ice else ('cream', 'stone')
    for i, s in enumerate(SEEDS):
        P = O
        for j, t in enumerate(SEEDS):
            if i != j:
                a, b = t[0] - s[0], (t[1] - s[1])
                P = clip2(P, a, b, (t[0] ** 2 + t[1] ** 2 - s[0] ** 2 - s[1] ** 2) / 2 - .0008)
        Q = [P[0]]
        for p in P[1:]:
            if math.dist(p, Q[-1]) > .012 and math.dist(p, P[0]) > .012 or len(Q) < 1:
                Q.append(p)
        o = round_outline(Q, .003, 1)
        cx, cz = sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q)
        g = extrude(o, .060, .006, back=False).move(loc=(0, -.056, 0))
        ids = [g.v((cx + (u - cx) * .74, .012, cz + (v - cz) * .74), (nu * .5, 1, nv * .5)) for u, v, nu, nv in o]        # behind: a broken, smaller back
        n = len(o)
        last = list(range(2 * n, 3 * n))
        g.strip(last, ids)
        g.poly(ids)
        g.look(face, fn=lambda p, n, h, d: (face if p.y < -.049 else side, .74 + p.z if p.y < -.049 else .45 + .3 * n.z, d))
        out.append((g, (cx, -.028, cz)))
    return out


def icehole(k):
    """a wrong ice answer after the hit: a jagged rim of ice, a dark hollow behind it where the water comes out"""
    O = outline(k)
    R = random.Random(k + 3)
    J = [(-.030 - .034 * R.random() * (1 if i % 2 else .25)) for i in range(len(O))]
    g = Geo()
    A = [g.v((u - nu * .003, -.050, v - nv * .003), (nu * .4, -1, nv * .4)) for u, v, nu, nv in O]
    B = [g.v((u + nu * j, -.044, v + nv * j), (-nu * .5, -1, -nv * .5)) for (u, v, nu, nv), j in zip(O, J)]
    C = [g.v((u + nu * (j - .004), -.006, v + nv * (j - .004)), (-nu, -.2, -nv)) for (u, v, nu, nv), j in zip(O, J)]
    g.strip(A, B), g.strip(B, C)
    g.look('ice', fn=lambda p, n, h, d: ('ice', .85 if p.y < -.047 else .55 if p.y < -.03 else .2, d))
    h = Geo()
    h.poly([h.v((u + nu * (j - .002), -.007, v + nv * (j - .002)), (0, -1, 0)) for (u, v, nu, nv), j in zip(O, J)])
    g.add(h.look('ink', h=.12, ao=0))
    b = band(O, [(.012, -.030, 1, -.3), (.020, .004, 1, 0), (.022, .060, 1, 0)])
    return g.add(b.look('ice', fn=lambda p, n, h, d: ('ice', .30 + 2.0 * max(0, p.z), d)))


def crack():
    """a star of cracks round the axe's point: thin bright splits, laid 2 mm in front of the ice. Its middle = where the pick goes in"""
    g, R = Geo(), random.Random(5)
    for i in range(9):
        a = math.tau * i / 9 + R.uniform(-.2, .2)
        L = R.uniform(.045, .115) * (1.25 if abs(math.cos(a)) > .6 else .62)
        p, P = V3((0, 0, 0)), [(V3((0, 0, 0)), .0050)]
        for s in range(3):
            a += R.uniform(-.45, .45)
            p = p + V3((math.cos(a), 0, math.sin(a))) * L / 3
            P.append((p, .0042 * (1 - (s + 1) / 3) + .0004))
        rows = []
        for (q, w), (q2, _) in zip(P, P[1:] + [P[-1]]):
            d = (q2 - q) if (q2 - q).length > 1e-6 else (P[-1][0] - P[-2][0])
            d.normalize()
            u = V3((-d.z, 0, d.x)) * w
            rows.append([g.v(q + u, (0, -1, 0)), g.v(q - u, (0, -1, 0))])
        for x, y in zip(rows, rows[1:]):
            g.strip(x, y, False)
    c = [g.v((.0085 * math.cos(math.tau * i / 9), -.0006, .0085 * math.sin(math.tau * i / 9)), (0, -1, 0)) for i in range(9)]
    g.poly(c)
    return g.look('white', fn=lambda p, n, h, d: ('ice', .22, 0) if p.y < -.0003 else ('white', .95, 0), mat='M_ToyGlow')


# ------------------------------------------------------------------ steel and rope
def karabiner(col='orange', s=1.0, seg=2, sides=6):
    """a D: spine left, gate right with its sleeve; hangs at (0, 0, 0) = the inner top; 13 cm long"""
    P = [(-.026, 0, -.008), (0, 0, .006), (.024, 0, -.004), (.030, 0, -.022), (.026, 0, -.060), (.018, 0, -.105), (0, 0, -.120), (-.020, 0, -.112), (-.029, 0, -.092), (-.031, 0, -.050)]
    g = loop(smooth_path(P, seg, True), .0068, sides).look(col, fn=lambda p, n, h, d: (col, .45 + .4 * n.z + .25 * max(0, -n.y), d), mat='M_ToyShiny')
    a, b = V3((.0305, 0, -.030)), V3((.0215, 0, -.092))
    if sides < 5:                                              # (light: the gate is one thicker bar)
        g.add(tube([a.lerp(b, .1), a.lerp(b, .9)], .0118, sides, False).look('metal', fn=steel, mat='M_ToyShiny'))
        return g.move(scale=s) if s != 1 else g
    g.add(tube([a, a.lerp(b, .24), a.lerp(b, .27), a.lerp(b, .70), a.lerp(b, .73), b], [.0094, .0094, .0124, .0124, .0094, .0094], sides, False).look('metal', fn=steel, mat='M_ToyShiny'))
    return g.move(scale=s) if s != 1 else g


def hanger(lite=False):
    """a bent steel plate on its bolt; its eye is at (0, -.030, -.040)"""
    if lite:
        g = extrude(round_outline([(-.020, -.016), (.020, -.016), (.022, .020), (-.022, .020)], .012, 1), .010, .002).move(loc=(0, -.010, 0)).look('metal', fn=steel)
        g.add(cub(.030, .009, .030, -.030, 'k').move(rot=(-38, 0, 0)).move(loc=(0, -.007, -.004)).look('metal', fn=steel))
        g.add(ring_of(.0145, .0165, .0056, 8, 4, 1.0).move(rot=(-20, 0, 0)).move(loc=(0, -.0265, -.034)).look('metal', fn=steel))
        g.add(lathe([(.0170, -.004), (.0150, .0055), (0, .0065)], 8).move(rot=(90, 0, 0)).move(loc=(0, -.010, .004)).look('metal', fn=steel))
        g.mat = ['M_ToyShiny'] * len(g.mat)
        return g
    o = round_outline([(-.020, -.016), (.020, -.016), (.022, .020), (-.022, .020)], .012, 3)
    g = extrude(o, .010, .002).move(loc=(0, -.010, 0)).look('metal', fn=steel)
    g.add(rbox(.030, .009, .030, .004, 1, z0=-.030).move(rot=(-38, 0, 0)).move(loc=(0, -.007, -.004)).look('metal', fn=steel))        # bent out from the rock, the ring goes through it
    t = ring_of(.0145, .0165, .0056, 10, 5, 1.0).move(rot=(-20, 0, 0)).move(loc=(0, -.0265, -.034)).look('metal', fn=steel)
    g.add(t).add(bolt((0, -.010, .004), .0125))
    g.mat = ['M_ToyShiny'] * len(g.mat)
    return g


def tape(z0, z1, w, col, y=0.0):
    """a sewn sling, a little narrower in the middle"""
    g = rbox(w, .010, z0 - z1, .0045, 1, z0=0, skip='').move(loc=(0, y, z1))
    m = (z0 + z1) / 2
    g.deform(lambda p: (p.x * (1 - .22 * math.exp(-((p.z - m) / .03) ** 2)), p.y, p.z))
    return g.look(col, fn=lambda p, n, h, d: (col, .5 + .25 * n.z, d))


def quickdraw(col):
    g = hanger()
    g.add(karabiner('metal', .82).move(rot=(0, 0, 62)).move(loc=(0, -.030, -.041)))
    g.add(tape(-.118, -.262, .024, col, -.030))
    g.add(karabiner(col, .92).move(rot=(0, 0, 14)).move(loc=(0, -.030, -.262)))
    return g


def anchor():
    """what the rope hangs in at a ledge: two bolts, a sling to each, one big karabiner; the rope lies at (0, -.055, -.245)"""
    g = Geo()
    for s in (-1, 1):
        g.add(hanger().move(loc=(s * .11, 0, 0)))
        a, b = V3((s * .11, -.030, -.044)), V3((s * .006, -.046, -.142))
        for k in (-1, 1):
            off = V3((k * .0065, -.001 * k, 0))
            g.add(tube([a + off, a.lerp(b, .5) + off * 1.1, b + off * .6], .0062, 6).look('teal', fn=grad('teal', -.15, 0, .3, .9)))
    g.add(ring_of(.016, .016, .0062, 14, 6).move(rot=(8, 0, 0)).move(loc=(0, -.047, -.142)).look('metal', fn=steel, mat='M_ToyShiny'))
    g.add(karabiner('orange', 1.0).move(rot=(0, 0, 16)).move(loc=(0, -.049, -.152)))
    return g


def knot(r=.0115):
    """the figure of eight he is tied in with: the rope comes from above (0, 0, .15), the loop goes through the harness at (0, 0, -.10)"""
    def line(o):
        P = [(0, .000, .150), (.001, -.004, .085), (.018, -.016, .058), (.030, -.004, .036), (.014, .013, .016), (-.014, .012, -.002), (-.030, -.004, -.024), (-.012, -.018, -.044), (.016, -.016, -.036), (.028, .000, -.018), (.012, .017, .002), (-.012, .014, .020), (-.028, -.002, .042), (-.012, -.016, .058), (.004, .004, .040), (.003, .008, .0), (.002, .004, -.050), (.004, .000, -.074)]
        return [V3(p) + V3(o) for p in P]
    g = Geo()
    a, b = line((.0062, -.0035, 0)), line((-.0062, .0035, 0))
    b[0] = V3((-.026, .010, .098))
    b[1] = V3((-.016, .006, .078))
    full = smooth_path(a, 3) + smooth_path([a[-1], (.014, -.002, -.094), (0, -.004, -.108), (-.014, .002, -.094), b[-1]], 3)[1:-1] + smooth_path(b[::-1], 3)
    g.add(rope(full, r, 'rope', 6, .075))
    return g


def chalkbag(col='teal'):
    n = 14
    g = lathe([(0, -.150), (.030, -.150), (.047, -.140), (.054, -.110), (.056, -.045), (.052, -.020)], n).look(col, fn=lambda p, nn, h, d: ('yellow' if -.088 < p.z < -.066 else col, .35 + 3.4 * (p.z + .14) + .1 * nn.z, d))
    g.add(lathe([(.050, -.026), (.060, -.018), (.063, -.004), (.056, .008), (.044, .004), (.041, -.020)], n).look('cream', fn=lambda p, nn, h, d: ('cream', .5 + .4 * nn.z, d * .8)))
    g.add(lathe([(.0425, -.018), (.024, -.011), (0, -.008)], n).look('white', h=.95, ao=.5))
    g.move(scale=(1.0, .78, 1.0))
    a = smooth_path([(-.050, .010, -.004), (-.032, .034, .040), (0, .040, .056), (.032, .034, .040), (.050, .010, -.004)], 3)
    g.add(tube(a, .0050, 6).look('ink', fn=lambda p, nn, h, d: ('ink', .7, d)))
    g.add(tube([(.020, -.044, -.024), (.028, -.052, -.058)], .0042, 5).look('ink', h=.7)).add(rbox(.013, .013, .018, .004, 1, z0=-.074).move(loc=(.029, -.053, 0)).look('orange', h=.7))
    return g


def icetool_far(grip=False):
    """the rivals' axe, seen from 5 m and more: the same lines and points as icetool, 80 and 100 triangles"""
    bow = smooth_path([(0, .004, -.080), (0, .000, 0), (0, .013, .075), (0, .034, .160), (0, .040, .245), (0, .024, .322)], 1)
    if grip:
        g = tube([(0, .0035, -.070), (0, .0012, -.012), (0, .009, .058)], [.0190, .0186, .0182], 6).look('hold', fn=lambda p, n, h, d: ('hold', .55 + .3 * max(0, -n.y) + .1 * n.z, d))
        for O, t in (([(.018, -.090), (-.050, -.080), (-.055, -.066), (.018, -.064)], .026), ([(.014, .062), (-.043, .071), (-.043, .081), (.010, .084)], .022)):
            g.add(flat_plate(O, t).move(rot=(0, 0, 90)).look('hold', h=.45))
        return g.add(tube([bow[2].lerp(bow[3], .25), bow[3], bow[3].lerp(bow[4], .65)], .0162, 6).look('hold', fn=lambda p, n, h, d: ('hold', .62 + .3 * max(0, -n.y), d)))
    g = tube(bow[1:], .0128, 5, False).look('dark', fn=lambda p, n, h, d: ('dark', .45 + .5 * max(0, -n.y) + .1 * n.z, d))
    m = flat_plate([(-.012, .352), (.048, .355), (.102, .336), (.132, .3165), (.1905, .2505), (.128, .286), (.108, .300), (.070, .313), (-.020, .302)], .012)
    m.deform(lambda p: (p.x, p.y * (1 - .55 * sst(.06, .19, p.x)), p.z))
    m.deform(lambda p: (p.x - .022 * (1 - sst(.02, .15, p.x)), p.y, p.z))
    g.add(m.move(rot=(0, 0, -90)).look('metal', fn=lambda p, n, h, d: ('dark', .25 + .45 * max(0, n.z), d) if p.y > -.120 else ('metal', .55 + .40 * max(0, n.z), d), mat='M_ToyShiny'))
    return g.add(cub(.034, .046, .038, .314, '').move(loc=(0, .052, 0)).look('metal', fn=lambda p, n, h, d: ('metal', .60 + .40 * max(0, n.z), d), mat='M_ToyShiny'))


def flat_plate(O, t):
    """an outline (u, v), clockwise, as a plate t thick round y = 0: two faces and its edge, nothing rounded"""
    o, g = round_outline(O[::-1], 0), Geo()
    for s in (-1, 1):
        g.poly([g.v((u, s * t / 2, v), (nu * .25, s, nv * .25)) for u, v, nu, nv in o])
    for i, (u, v, nu, nv) in enumerate(o):
        u1, v1, mu, mv = o[(i + 1) % len(o)]
        n = V3((v1 - v, 0, -(u1 - u))).normalized()
        g.quad(*[g.v(p, n) for p in ((u, -t / 2, v), (u1, -t / 2, v1), (u1, t / 2, v1), (u, t / 2, v))])
    return g


def icetool(grip=False):
    """a steep-ice axe with today's size and points: hand at (0, 0, 0), point of the pick at (0, -.19, .252). Eight are in the picture: shaft and head 250, grip 264 triangles"""
    S = [(0, .000, 0), (0, .013, .075), (0, .034, .160), (0, .040, .245), (0, .024, .322)]      # bowed away from the ice, as real ones are: the shaft stays out of it
    bow = smooth_path([(0, .004, -.080)] + S, 2)
    if grip:
        g = tube([(0, .0035, -.070), (0, .0028, -.045), (0, .0012, -.012), (0, .002, .022), (0, .009, .058)], [.0188, .0174, .0186, .0174, .0182], 8).look('hold', fn=lambda p, n, h, d: ('hold', .55 + .3 * max(0, -n.y) + .1 * n.z, d))
        for O, t, r in (([(.018, -.090), (-.050, -.080), (-.055, -.068), (-.018, -.061), (.018, -.066)], .026, .006), ([(.014, .062), (-.040, .070), (-.045, .080), (.010, .084)], .022, .003)):      # the rest for the little finger, and one more for the upper hand
            g.add(extrude(round_outline(O[::-1], r, 1), t, .004, True, tilt=.2).move(rot=(0, 0, 90)).move(loc=(t / 2, .0, 0)).look('hold', h=.45))
        T = [bow[4].lerp(bow[5], .5), bow[6], bow[7].lerp(bow[8], .3)]      # the taped part over the hand: it is what the lens sees from behind
        return g.add(tube(T, [.0158, .0166, .0158], 8).look('hold', fn=lambda p, n, h, d: ('hold', .62 + .3 * max(0, -n.y), d)))
    g = tube(bow[3:], [.0128] * (len(bow) - 3), 7, False).look('dark', fn=lambda p, n, h, d: ('dark', .45 + .5 * max(0, -n.y) + .1 * n.z, d))
    # the head: one flat steel piece, pick in front (toward the rock = the lens' -y here), hammer behind. (u = toward the rock, v = up)
    P = [(-.012, .352), (.048, .355), (.102, .336), (.150, .301), (.1905, .2505), (.170, .262), (.163, .258), (.146, .280), (.138, .276), (.118, .296), (.070, .313), (.024, .318), (.018, .300), (-.020, .302)]
    m = extrude(round_outline(P[::-1], 0), .013, .0032, True, tilt=.25)
    m.deform(lambda p: (p.x, (p.y - .0065) * (1 - .55 * sst(.06, .19, p.x)) + .0065, p.z))
    m.deform(lambda p: (p.x - .022 * (1 - sst(.02, .15, p.x)), p.y, p.z))
    m.move(loc=(0, -.0065, 0)).move(rot=(0, 0, -90))
    g.add(m.look('metal', fn=lambda p, n, h, d: ('dark', .25 + .45 * max(0, n.z), d) if p.y > -.120 else ('metal', .55 + .40 * max(0, n.z), d), mat='M_ToyShiny'))      # dark: it reads on light ice; the ground point is bright
    g.add(rbox(.036, .046, .038, .007, 1, z0=.314).move(loc=(0, .052, 0)).look('metal', fn=lambda p, n, h, d: ('metal', .60 + .40 * max(0, n.z), d), mat='M_ToyShiny'))
    return g


def stone(i, ice=False):
    R = random.Random(20 + i)
    A = [(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.70, .84)) for _ in range(11)]
    a, b, c = (.19, .16, .15) if i == 0 else (.13, .11, .10) if i == 1 else (.085, .075, .07)

    def f(x, y, z):
        d = (np.sqrt((x / a) ** 2 + (y / b) ** 2 + (z / c) ** 2) - 1) * c
        return planes(d, x / a, y / b, z / c, [(p, q, s, o) for p, q, s, o in A], .06) * 1.0 if False else np.maximum(d, np.maximum.reduce([((p * x / a + q * y / b + s * z / c) / math.sqrt(p * p + q * q + s * s) - o) * c for p, q, s, o in A]))
    g = vol(f, (-a - .02, -b - .02, -c - .02), (a + .02, b + .02, c + .02), a / 22, (150, 120, 90)[i], blur=2)
    nm = 'ice' if ice else 'stone'
    return g.look(nm, fn=lambda p, n, h, d: (nm, .5 + .45 * n.z, d))


def build(node):
    N, E = [], {}
    for n, (f, box, at, chalk, hi, lo) in HOLDS.items():
        N += [node('Hold_' + n, hold(f, box, hi, at, chalk), reach=.10), node('Hold_%s_Far' % n, hold(f, box, lo, at, chalk, True), reach=.10)]
        E['Grip_' + n] = GRIP[n]
    N += [node('Hold_Wide', hold(f_wide, ((-.345, .345), (-.012, .118), -.092), 480, (0, -.0835, .058), (0, -.030, .100, .26)), reach=.10)]
    for k in range(3):
        N += [node('Answer_%d' % k, answer(k), reach=.06), node('AnswerRim_%d' % k, rim(k), gain=1), node('IceAnswer_%d' % k, answer(k, True), reach=.06), node('IceHole_%d' % k, icehole(k), reach=.06)]
        for i, (g, c) in enumerate(pieces(k)):
            N.append(node('Break_%d_%d' % (k, i), g.move(loc=tuple(-v for v in c)), at=c, reach=.06))
        for i, (g, c) in enumerate(pieces(k, True)):
            N.append(node('IceBreak_%d_%d' % (k, i), g.move(loc=tuple(-v for v in c)), at=c, reach=.06))
    E.update(Grip_Answer=(0, -.048, .086), Word_Answer=(0, -.066, .004), Axe_Answer=(0, -.056, .052), WaterOut=(0, -.040, -.050))
    N += [node('IceCrack', crack(), gain=1), node('Karabiner', karabiner(), reach=.03), node('Quickdraw_0', quickdraw('orange'), reach=.05), node('Quickdraw_1', quickdraw('teal'), reach=.05), node('Anchor', anchor(), reach=.05),
          node('Knot', knot(), reach=.03), node('ChalkBag', chalkbag(), reach=.06), node('IceTool', icetool(), reach=.05), node('IceToolGrip', icetool(True), reach=.05), node('IceTool_Far', icetool_far(), reach=.05), node('IceToolGrip_Far', icetool_far(True), reach=.05)]
    E.update(PickTip=(0, -.1905, .2505), Rope_Quickdraw=(0, -.030, -.365), Rope_Anchor=(0, -.049, -.262))
    N += [node('Stone_%d' % i, stone(i), reach=.05) for i in range(3)] + [node('IceChunk_%d' % i, stone(i, True), reach=.05) for i in range(3)]
    return N, E
