"""The question's board: a calm wooden frame round a smooth cream face, held by two ropes from steel in the rock. Two widths (the word's field 2.3 and 1.6 m wide, like today's slab), a snow cap for the cold worlds.
Its back is flat at y = 0, its middle at (0, 0, 0)."""
from set_lib import *

SIZES = {'Board': (2.3, .66), 'Board_S': (1.6, .66)}
INFO = {'face': {k: dict(face_w=w, face_h=h, face_z=.112) for k, (w, h) in SIZES.items()}}


def beam(a, b, w, h, r=.030, step=.26, ramp='board', seed=0, end=.018, tone=.5):
    """a hewn beam from a to b, w = its depth, h = its height; a little uneven, soft edges, light end grain"""
    a, b = V3(a), V3(b)
    L = (b - a).length
    t = (b - a) / L
    y = V3((0, 1, 0))
    u = y.cross(t).normalized()
    O = round_outline([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 1)
    n = max(3, round(L / step))
    S = [0, end] + [end + (L - 2 * end) * i / n for i in range(1, n)] + [L - end, L]
    g, R = Geo(), []
    for i, s in enumerate(S):
        cap = i in (0, len(S) - 1)
        k = 1 - (end * .8 / h if cap else 0)
        e = 0 if cap else .007
        row = []
        for j, (p, q, nu, nv) in enumerate(O):
            m = 1 + e / h * 2 * float(noise(s * 3.1 + seed, j * .9, seed)) if e else 1
            row.append(g.v(a + t * s + (y * p + u * q) * k * m, (y * nu + u * nv) + t * ((-.8 if i == 0 else .8) if cap else 0)))
        R.append(row)
    for p, q in zip(R, R[1:]):
        g.strip(p, q)
    for row, d in ((R[0], -t), (R[-1], t)):
        g.poly([g.v(g.V[i], d) for i in row])

    def look(p, nn, hh, d):
        s = (p - a).dot(t)
        v = float(noise(s * 1.3 + seed * 7, p.z * 6, p.y * 6, 3))
        if abs(nn.dot(t)) > .9:
            return ('plank', .62, d)
        return (ramp, tone + .22 * nn.z + .12 * max(0, -nn.y) + .13 * v, d)
    return g.look(ramp, fn=look)


def wrap(x, z, w, h, turns, r=.0145):
    """the rope wound round the upper beam, then up in one line"""
    P, n = [], 8
    for i in range(turns * n + 1):
        a = math.tau * i / n + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        e = .45
        P.append((x + (i / (turns * n) - .5) * turns * r * 2.05, -.080 + math.copysign(abs(c) ** e, c) * (w / 2 + r * .7), z + math.copysign(abs(s) ** e, s) * (h / 2 + r * .7)))
    return P


def board(W, H):
    F, D = .125, .150
    ox, oz = W / 2 + F * .5, H / 2 + F * .5
    g = Geo()
    for s in (-1, 1):
        g.add(beam((s * ox, -.068, -oz + .03), (s * ox, -.068, oz - .03), .136, F, seed=3 + s, tone=.46))
    g.add(beam((-ox - .125, -.080, oz), (ox + .125, -.080, oz), .160, F + .015, seed=8))
    g.add(beam((-ox - .125, -.080, -oz), (ox + .125, -.080, -oz), .160, F + .015, seed=12))
    # the face: slightly bowed at its edge, so it looks set in
    o = round_outline([(-W / 2 - .012, -H / 2 - .012), (W / 2 + .012, -H / 2 - .012), (W / 2 + .012, H / 2 + .012), (-W / 2 - .012, H / 2 + .012)], .05, 3)
    f = Geo()
    f.poly([f.v((u - nu * .030, -.110, v - nv * .030), (0, -1, 0)) for u, v, nu, nv in o])
    A = [f.v((u - nu * .030, -.110, v - nv * .030), (0, -1, 0)) for u, v, nu, nv in o]
    B = [f.v((u, -.098, v), (nu * .5, -1, nv * .5)) for u, v, nu, nv in o]
    f.strip(A, B)
    g.add(f.look('cream', fn=lambda p, n, h, d: ('cream', .80 + .12 * p.z, d * .5), mat='M_ToyFace'))
    for s in (-1, 1):
        x = s * (ox - .20)
        g.add(rope(wrap(x, oz, .160, F + .015, 3), .0150, 'rope', 5, .07))
        # steel corners
        for q in (-1, 1):
            g.add(bolt3((s * ox, -.158, q * oz)))
    return g


def bolt3(at):
    g = lathe([(.034, -.004), (.031, .006), (0, .013)], 10).look('metal', fn=lambda p, n, h, d: ('metal', .35 + .5 * max(0, n.z) + .2 * max(0, -n.y), d))
    return g.move(rot=(90, 0, 0)).move(loc=at)


def ropes(W, H, up=1.0):
    """two ropes from the beam to two steels in the rock, `up` metres higher"""
    import gear
    g = Geo()
    ox, oz = W / 2 + .0625, H / 2 + .0625
    for s in (-1, 1):
        x = s * (ox - .20)
        top = V3((x - s * .10, -.034, oz + up))
        P = smooth_path([(x, -.092, oz + .066), (x - s * .012, -.088, oz + .16), (x - s * .05, -.060, oz + up * .55), top], 2)
        for k in (-1, 1):
            g.add(rope([p + V3((k * .0145, 0, 0)) for p in P], .0135, 'rope', 5, .07))
        g.add(lathe([(.030, -.024), (.034, 0), (.030, .024)], 8).look('rope', fn=lambda p, n, h, d: ('rope', .25 + .2 * n.z, d)).move(loc=(x - s * .010, -.089, oz + .145)))
        g.add(gear.karabiner('metal', .95, 2, 4).move(loc=(top.x, -.034, top.z + .108)))
        g.add(gear.hanger(True).move(loc=(top.x, 0, top.z + .150)))
    return g


def snowcap(W, H):
    """snow that lies on the upper beam: soft lumps, thick in the middle, hanging a little over the front; ice under the lower beam"""
    ox, oz = W / 2 + .0625, H / 2 + .0625
    L, z0 = ox + .11, oz + .0725

    def f(x, y, z):
        t = .060 + .022 * noise(x * 2.6, 0, 0, 5) + .018 * noise(x * 6.1, 0, 0, 6)
        e = sst(L, L - .16, np.abs(x))
        d = box3(x, y + .084, z - z0 + .012, L, .096, .012 + t * e, .035)
        hang = .035 * np.clip(noise(x * 4.3, 0, 0, 8), 0, 1) * e
        return smin(d, box3(x, y + .166, z - z0 + .010 + hang * .5, L * .96, .014, .018 + hang, .013), .03)
    g = vol(f, (-L - .04, -.22, z0 - .11), (L + .04, .04, z0 + .16), .016, 330 if W > 2 else 250, blur=1)
    g.look('snow', fn=lambda p, n, h, d: ('snow', .62 + .3 * n.z, d), mat='M_ToySnow')
    R = random.Random(3)
    for i in range(7 if W > 2 else 5):
        x = -L * .9 + 1.8 * L * (i + .5) / (7 if W > 2 else 5) + R.uniform(-.07, .07)
        l = R.uniform(.05, .13)
        g.add(lathe([(0, -l), (.013, -l * .25), (.019, .004)], 5).look('ice', fn=lambda p, n, h, d: ('ice', .75 + .2 * n.z, 0), mat='M_ToyShiny').move(loc=(x, -.10, -oz - .066)))
    return g


def shadow():
    """a soft dark spot, 2 x 2 m: its alpha is how dark (the game lays it on the rock behind holds, plates and the board)"""
    g, n = Geo(), 20
    R = []
    for r, a in ((.55, 1), (.78, .5), (1.0, 0)):
        R.append([g.v((r * math.cos(math.tau * i / n), 0, r * math.sin(math.tau * i / n)), (0, -1, 0)) for i in range(n)])
    g.poly(R[0])
    g.strip(R[0], R[1]), g.strip(R[1], R[2])
    return g.look('white', h=.9, ao=0)


def build(node):
    N, E = [], {}
    for k, (w, h) in SIZES.items():
        N += [node(k, board(w, h), reach=.12), node(k + '_Ropes', ropes(w, h), reach=.10), node(k + '_Snow', snowcap(w, h), reach=.12)]
        E['Text_' + k] = (0, -.112, 0)
    seen(N, around((-7, -8, 1.6), (7, 8, 5), 60) + around((-6, -6, 5), (6, 6, 13), 20), alone=True, proof=around((-6, -7, 1.7), (6, 7, 9), 36, 5))      # (the lens is always in front of the rock)
    s = node('Shadow', shadow())
    for m, (P, _, C, _) in s['mesh']:
        r = np.hypot(P[:, 0], P[:, 1])
        C[:, 3] = np.interp(r, [.55, .78, 1.0], [1, .42, 0])
    N.append(s)
    return N, E
