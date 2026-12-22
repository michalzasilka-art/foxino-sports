"""the things round the court: net, chair, benches, baskets, score frame, floodlights, flags, Christmas tree, lights. l = 0 near, 1 middle, 2 far
(rackets, ball and cup: tn_hand.py)"""
from tn_lib import *

NET_X, POST = 4.6, .86                                             # posts; height of a post
NET_M, NET_P = .70, .78                                             # the band's top in the middle and at the posts


def topline(x):
    return NET_M + (NET_P - NET_M) * (abs(x) / NET_X) ** 1.3


def net_tape(l=0):
    """the white band over the cord: thick, round on top, with a soft sag (own node: it shakes)"""
    b = Bag()
    n = 18 if l == 0 else 8
    e = NET_X - .10
    xs = [-e + 2 * e * i / n for i in range(n + 1)]
    pr = [(-.012, -.100), (-.029, -.086), (-.033, -.022), (-.019, .006), (.019, .006), (.033, -.022), (.029, -.086), (.012, -.100)] if l == 0 else [(-.030, -.095), (-.030, 0), (.030, 0), (.030, -.095)]
    rows = [[V3((x, y, topline(x) + z)) for y, z in pr] for x in xs]
    b.sheet(rows, lambda p, nn, i, j: mix('cap_d', 'white', clamp(.45 + 9 * (p.z - topline(p.x) + .075))), None, close=True)
    for r, d in ((rows[0], -X), (rows[-1], X)):
        fan(b, r, 'cap', d)
    return b


def net(l=0, cell=.145, w=.0085):
    """posts, strings, side tapes, bottom rope, strap"""
    b = Bag()
    e = NET_X - .13
    zb = .035
    top = lambda x: topline(x) - .085
    n = round(2 * e / cell / (1 if l == 0 else 2))
    sag = lambda x, z: .022 * math.cos(math.pi * x / (2 * NET_X)) * clamp(min(z - zb, 2 * .36 - z) / (.36 - zb))      # hangs a little towards Rob
    for i in range(1, n):
        x = -e + 2 * e * i / n
        k = w if l == 0 else w * 1.6
        zs = [zb, .36, top(x)] if l == 0 else [zb, top(x)]
        for z0, z1 in zip(zs, zs[1:]):
            for s in (-1, 1):
                b.quad([(x - k, sag(x, z0), z0), (x + k, sag(x, z0), z0), (x + k, sag(x, z1), z1), (x - k, sag(x, z1), z1)], 'net', (0, s, 0))
    m = 5 if l == 0 else 2
    q = 12 if l == 0 else 6
    for j in range(1, m):
        for i in range(q):
            x0, x1 = -e + 2 * e * i / q, -e + 2 * e * (i + 1) / q
            z0, z1 = [zb + (top(x) - zb) * j / m for x in (x0, x1)]
            k = w if l == 0 else w * 1.6
            for s in (-1, 1):
                b.quad([(x0, sag(x0, z0) + s * .004, z0 - k), (x1, sag(x1, z1) + s * .004, z1 - k), (x1, sag(x1, z1) + s * .004, z1 + k), (x0, sag(x0, z0) + s * .004, z0 + k)], 'net', (0, s, 0))
    b.box((0, 0, 0), X, Y, Z, (-e, e), (-.012, .012), (zb - .012, zb + .014), 'cap_d', 'LRD')                           # bottom rope
    for sx in (-1, 1):
        b.box((sx * e, 0, 0), X, Y, Z, (-.026, .026), (-.014, .014), (.02, topline(e) - .07), 'cap', 'D', tone=(1, .92, .7))
        p = V3((sx * NET_X, 0, 0))
        k = 14 if l == 0 else 6
        f = grad('lilac', 'vio', 'wall', 0, POST)
        b.lathe([(.085, .02), (.082, POST - .05), (.098, POST - .04), (.102, POST - .005), (.085, POST + .035), (.045, POST + .058), (.0, POST + .064)] if l == 0 else [(.09, 0), (.085, POST), (0, POST + .06)], k, f, p)
        if l == 0:
            b.lathe([(.18, 0), (.18, .022), (.155, .040), (.0, .042)], 16, grad('steel', 'steel_d', 'steel_dd', 0, .05), p)
            b.lathe([(.080, POST - .185), (.098, POST - .172), (.098, POST - .108), (.080, POST - .095)], 14, ['orange_d', 'orange', 'orange', 'orange_l'], p)
            tube(b, [(sx * (NET_X - .11), 0, topline(NET_X) - .035), (sx * (NET_X - .03), 0, topline(NET_X) - .03)], .014, 6, 'steel', ends='oo')
    b.box((0, 0, 0), X, Y, Z, (-.036, .036), (-.037, .037), (.015, topline(0) + .012), 'white', 'D', tone=(1, .93, .7))      # the strap
    b.lathe([(.080, 0), (.080, .015), (.055, .028), (.0, .030)], 10, 'steel_d')
    return b


# ------------------------------------------------------------------ umpire's chair: looks to -y
def chair(l=0):
    b = Bag()
    n = (10, 6, 4)[l]
    fr = grad('cap', 'cap_d', 'vio', 0, 1.8)
    H = 1.80
    for sx in (-1, 1):
        for y0, y1 in ((-.72, -.30), (.62, .26)):
            tube(b, [(sx * .46, y0, .03), (sx * .33, y1, H)], .046, n, fr, ends='oo')
            if l < 2:                                               # rubber feet
                rbox(b, (sx * .46, y0, 0), X, Y, Z, (-.075, .075), (-.075, .075), (0, .07), .02, 'ink2', skip='D')
        if l < 2:
            tube(b, [(sx * .425, -.60, .52), (sx * .385, .42, 1.0)], .026, 6, 'cap_d', ends='oo')
    q = lambda z: (.46 - .13 * z / H, -.72 + .42 * z / H)
    for i in range((5, 5, 3)[l]):
        z = .28 + i * .32 * (1 if l < 2 else 1.7)
        x, y = q(z)
        if l == 0:
            rbox(b, (0, y, z), X, Y, Z, (-x, x), (-.075, .045), (-.022, .022), .016, grad('orange_l', 'orange', 'orange_d', z - .03, z + .03), skip='LR')
        else:
            b.box((0, y, z), X, Y, Z, (-x, x), (-.07, .045), (-.022, .022), 'orange', 'LR')
    if l < 2:
        tube(b, [(-.41, .48, .62), (.41, .48, .62)], .026, 6, 'cap_d', ends='oo')
        tube(b, [(-.36, .33, 1.38), (.36, .33, 1.38)], .026, 6, 'cap_d', ends='oo')
    if l == 0:
        rbox(b, (0, 0, 0), X, Y, Z, (-.46, .46), (-.44, .42), (1.78, 1.88), .035, grad('vio', 'wall', 'wall_d', 1.76, 1.90))
        rbox(b, (0, 0, 0), X, Y, Z, (-.33, .33), (-.34, .22), (1.86, 2.06), .06, grad('lilac', 'vio', 'wall', 1.86, 2.07), skip='D')
        u = V3((0, .16, 1)).normalized()
        v = (Y - u * u.y).normalized()
        o = V3((0, .24, 2.02))
        rbox(b, o, X, v, u, (-.35, .35), (-.055, .075), (-.02, .80), .055, grad('lilac', 'vio', 'wall_d', 1.95, 2.85))
        rbox(b, o, X, v, u, (-.36, .36), (-.075, .085), (.56, .68), .03, grad('orange_l', 'orange', 'orange_d', o.z + .53, o.z + .70))      # an orange belt round its back
        for sx in (-1, 1):
            tube(b, [(sx * .37, .24, 2.34), (sx * .41, -.12, 2.36), (sx * .41, -.30, 2.32), (sx * .41, -.36, 2.20), (sx * .40, -.35, 1.86)], .036, 8, grad('cap', 'cap_d', 'lilac', 1.9, 2.4), ends='oo')
            tube(b, [(sx * .392, .06, 2.352), (sx * .415, -.24, 2.345)], .056, 8, 'orange')
        # a small shelf with a bottle
        rbox(b, (.60, -.12, 2.24), X, Y, Z, (-.17, .15), (-.20, .20), (-.02, .02), .018, 'cap')
        b.lathe([(.05, 0), (.052, .13), (.03, .17), (.024, .18), (.024, .215), (0, .218)], 10, grad('sky', 'teal', 'teal_d', 2.24, 2.44), (.62, -.10, 2.255))
    else:
        b.box((0, 0, 0), X, Y, Z, (-.46, .46), (-.44, .42), (1.78, 1.88), 'wall')
        b.box((0, 0, 0), X, Y, Z, (-.33, .33), (-.34, .20), (1.88, 2.06), 'vio', 'D')
        b.box((0, .26, 2.02), X, Y, V3((0, .16, 1)).normalized(), (-.35, .35), (-.05, .07), (-.02, .80), 'vio', 'D')
        if l == 1:
            for sx in (-1, 1):
                b.box((sx * .40, 0, 0), X, Y, Z, (-.045, .045), (-.34, .22), (2.30, 2.38), 'orange')
    # the parasol: eight fields, violet and cream, hanging a little between its ribs
    parasol(b, V3((0, .10, 0)), 3.78, 3.34, 1.22, l)
    tube(b, [(0, .37, 1.86), (0, .37, 2.9), (0, .10, 3.40), (0, .10, 3.76)], .030, (8, 5, 4)[l], 'cap_d', ends='oo')
    return b


def parasol(b, c, top, low, rad, l):
    m, k2 = ((4, 4), (2, 2), (1, 1))[l]
    def pt(a, t, f, dz=0.0):                                       # a = angle, t = place between two ribs, f = from the middle to the hem
        s = math.sin(math.pi * t) * f
        r = .02 + (rad - .02) * f * (1 - .055 * math.sin(math.pi * t))
        return c + V3((math.cos(a) * r, math.sin(a) * r, top - (top - low) * f ** 1.7 - .045 * s + dz))
    for k in range(8):
        cc = 'vio' if k % 2 == 0 else 'cream'
        for up in (1, 0):
            rows = [[pt(math.tau * (k + j / k2) / 8, j / k2, i / m, 0 if up else -.02 * (i / m)) for j in range(k2 + 1)] for i in range(m + 1)]
            g = (lambda p, nn, i, j, cc=cc: col(cc, .90 + .16 * clamp((p.z - low) / .4))) if up else (lambda p, nn, i, j, cc=cc: mix(cc, 'wall_d', .50))
            b.sheet(rows, g, Z if up else -Z, 'C')
        hem = [pt(math.tau * (k + j / k2) / 8, j / k2, 1) for j in range(k2 + 1)]
        hc = 'orange' if k % 2 == 0 else 'orange_l'
        for p, q in zip(hem, hem[1:]):
            out = (p + q) / 2 - c
            out.z = 0
            out.normalize()
            d = Z * -.12
            i_ = out * -.02
            b.quad([p, q, q + d, p + d], [col(hc), col(hc), col(hc, .8), col(hc, .8)], out, 'C')
            b.quad([p + i_ - Z * .02, q + i_ - Z * .02, q + d + i_, p + d + i_], 'orange_d', -out, 'C')
            b.quad([p + d, q + d, q + d + i_, p + d + i_], 'orange_d', -Z, 'C')
    if l < 2:
        ball(b, c + Z * (top + .04), .07, 10 if l == 0 else 6, 6 if l == 0 else 4, grad('orange_l', 'orange', 'orange_d', top, top + .12))


# ------------------------------------------------------------------ bench (looks to -y), bag, basket
def bench(l=0):
    b = Bag()
    L = .95
    if l == 2:
        b.box((0, 0, 0), X, Y, Z, (-L, L), (-.3, .2), (.40, .51), 'vio')
        b.box((0, .22, 0), X, Y, Z, (-L, L), (-.03, .06), (.51, .95), 'vio', 'D')
        for sx in (-1, 1):
            b.box((sx * .72, 0, 0), X, Y, Z, (-.04, .04), (-.25, .2), (0, .40), 'cap_d', 'DT')
        return b
    u = V3((0, .26, 1)).normalized()
    v = (Y - u * u.y).normalized()
    for sx in (-1, 1):
        if l == 0:
            g = grad('cap', 'cap_d', 'lilac', 0, .9)
            tube(b, [(sx * .72, -.29, .02), (sx * .72, -.27, .36), (sx * .72, -.20, .425), (sx * .72, .10, .43), (sx * .72, .175, .50), (sx * .72, .275, .92)], .032, 8, g, ends='or')
            tube(b, [(sx * .72, .33, .02), (sx * .72, .10, .43)], .032, 8, g, ends='oo')
            for y in (-.29, .33):
                b.lathe([(.055, 0), (.055, .03), (.036, .045)], 8, 'ink2', (sx * .72, y, 0))
        else:
            for p, q in (((-.29, 0), (-.27, .43)), ((.33, 0), (.10, .43)), ((.13, .43), (.27, .94))):
                b.beam((sx * .72, *p), (sx * .72, *q), .06, .06, 'cap_d', up=X, skip='FB')
    for i in range(3):
        y = -.24 + i * .17
        f = grad('lilac', 'vio', 'wall', .43, .53)
        rbox(b, (0, y, 0), X, Y, Z, (-L, L), (-.075, .075), (.450, .515), .025, f) if l == 0 else b.box((0, y, 0), X, Y, Z, (-L, L), (-.075, .075), (.450, .515), 'vio')
    for i in range(2):
        o = V3((0, .125, .48)) + u * (.16 + i * .19)
        f = grad('lilac', 'vio', 'wall', o.z - .08, o.z + .1)
        rbox(b, o, X, v, u, (-L, L), (-.050, .015), (-.075, .075), .022, f) if l == 0 else b.box(o, X, v, u, (-L, L), (-.05, .015), (-.075, .075), 'vio')
    if l == 0:                                                      # a towel over its back
        A_ = [V3((0, .112, .60)), V3((0, .150, .78)), V3((0, .182, .91)), V3((0, .218, .945)), V3((0, .262, .93)), V3((0, .275, .86)), V3((0, .262, .70))]
        towel(b, A_, .34, .82)
    return b


def towel(b, A, x0, x1, th=.016):
    xs = [x0, x0 + .07, x0 + .13, x1 - .13, x1 - .07, x1]
    stripe = ['cream', 'orange', 'cream', 'orange', 'cream']
    nn = []
    for i in range(len(A)):
        t = (A[min(i + 1, len(A) - 1)] - A[max(i - 1, 0)]).normalized()
        nn.append(V3((0, -t.z, t.y)))                              # outwards from the bench's back
    if nn[len(nn) // 2].z < 0:
        nn = [-q for q in nn]
    for i in range(len(A) - 1):
        for j in range(5):
            q = [A[i] + X * xs[j], A[i] + X * xs[j + 1], A[i + 1] + X * xs[j + 1], A[i + 1] + X * xs[j]]
            n4 = [nn[i], nn[i], nn[i + 1], nn[i + 1]]
            b.quad([p + n * th for p, n in zip(q, n4)], stripe[j], nn[i] + nn[i + 1], 'C', n4)
            b.quad(q, mix(stripe[j], 'wall_d', .3), -(nn[i] + nn[i + 1]), 'C', [-n for n in n4])
        for x, d in ((x0, -X), (x1, X)):
            b.quad([A[i] + X * x, A[i + 1] + X * x, A[i + 1] + nn[i + 1] * th + X * x, A[i] + nn[i] * th + X * x], 'cap_d', d, 'C')
    for i in (0, -1):
        b.quad([A[i] + X * x0, A[i] + X * x1, A[i] + nn[i] * th + X * x1, A[i] + nn[i] * th + X * x0], 'cap_d', -Z, 'C')
    return b


def bag(l=0):
    """a round sports bag with two orange straps that become its handles"""
    b = Bag()
    n, L = (16, 8, 6)[l], .46
    f = lambda p, nn=None, i=0, j=0: mix(mix('wall_d', 'vio', clamp((p.z - .02) / .30)), 'lilac', .35 * clamp((p.z - .26) / .1))
    sq = lambda a, k: V3((0, math.cos(a) * .19 * k, .172 + math.sin(a) * .170 * k))
    xs = [(-L, .50), (-L + .025, .82), (-L + .08, .98), (-.20, 1.0), (.20, 1.0), (L - .08, .98), (L - .025, .82), (L, .50)] if l == 0 else [(-L, .8), (L, .8)] if l == 2 else [(-L, .6), (-L + .06, 1), (L - .06, 1), (L, .6)]
    rows = [[V3((x, 0, 0)) + sq(math.tau * j / n, k) for j in range(n)] for x, k in xs]
    b.sheet(rows, f, None, close=True)
    fan(b, rows[0], 'wall', -X), fan(b, rows[-1], 'wall', X)
    if l < 2:
        for x in (-.20, .20):
            m = 14 if l == 0 else 6
            for i in range(m):
                a0, a1 = [-.55 + (math.pi + 1.10) * k / m for k in (i, i + 1)]
                k_ = 1.05 if l == 0 else 1.10
                q0, q1 = sq(a0, k_), sq(a1, k_)
                n0, n1 = [(sq(a, 1) - V3((0, 0, .172))).normalized() for a in (a0, a1)]
                b.quad([q0 + X * (x - .035), q0 + X * (x + .035), q1 + X * (x + .035), q1 + X * (x - .035)], 'orange', n0 + n1, 'T', [n0, n0, n1, n1])
                for s in (-1, 1):
                    b.quad([q0 + X * (x + s * .035), q1 + X * (x + s * .035), sq(a1, .96) + X * (x + s * .035), sq(a0, .96) + X * (x + s * .035)], 'orange_d', X * s)
        for y in (-.07, .07):
            tube(b, [(-.20, y, .325), (-.18, y * .8, .41), (-.08, y * .6, .455), (.08, y * .6, .455), (.18, y * .8, .41), (.20, y, .325)] if l == 0 else [(-.20, y, .325), (-.12, y * .7, .44), (.12, y * .7, .44), (.20, y, .325)], .015, 6 if l == 0 else 4, 'orange', ends='oo')
        b.box((0, 0, 0), X, Y, Z, (-.16, .16), (-.012, .012), (.330, .350), 'cap', 'D')              # the zip
    return b


def basket(l=0):
    """a basket on wheels full of balls"""
    b = Bag()
    n = (18, 10, 6)[l]
    f = grad('lilac', 'vio', 'wall_d', .30, .80)
    if l == 2:
        b.lathe([(.25, .05), (.36, .80), (.2, .92), (0, .98)], n, ['wall', 'vio', 'lime', 'lime'])
        return b
    b.lathe([(.0, .30), (.23, .30), (.25, .33), (.335, .75)], n, f)
    b.lathe([(.328, .742), (.372, .745), (.385, .775), (.372, .805), (.335, .81), (.315, .79), (.30, .70)], n, ['cap_d', 'cap_d', 'cap', 'cap', 'cap', 'cap_d', 'wall'])
    for z, r in ((.45, .273), (.60, .305)):                        # two orange hoops laid round it
        b.lathe([(r - .010, z - .030), (r + .013, z - .018), (r + .018, z + .018), (r + .000, z + .032)], n, ['orange_d', 'orange', 'orange', 'orange_l'])
    for i in range(3):
        a = math.tau * (i + .25) / 3
        d = V3((math.cos(a), math.sin(a), 0))
        tube(b, [d * .20 + Z * .32, d * .30 + Z * .07], .026, 6, 'cap_d', ends='oo')
        t = Z.cross(d)
        c = d * .30 + Z * .066
        b.lathe([(0, -.04), (.055, -.036), (.066, -.022), (.066, .022), (.055, .036), (0, .04)] if l == 0 else [(0, -.035), (.066, -.02), (.066, .02), (0, .035)], 12 if l == 0 else 6, ['orange', 'ink2', 'ink2', 'ink2', 'ink2', 'orange'] if l == 0 else 'ink2', c, t)
    r = .10                                                         # the balls: a hill, only what looks out
    R1 = [(0, 0, .935)] + [(.172 * math.cos(a), .172 * math.sin(a), .87) for a in [math.tau * i / 6 + .2 for i in range(6)]]
    if l == 0:
        R1 += [(.235 * math.cos(a), .235 * math.sin(a), .775) for a in [math.tau * i / 9 for i in range(9)]]
    for x, y, z in R1:
        hemi(b, (x, y, z), r if l == 0 else .125, 9 if l == 0 else 6, 4 if l == 0 else 2)
    b.lathe([(.318, .765), (.20, .80), (0, .86)], n, 'lime_d')
    return b


def hemi(b, c, r, n, k):
    c = V3(c)
    pr = [(max(1e-4, r * math.sin(t)), r * math.cos(t)) for t in [math.pi * .62 * (1 - i / k) for i in range(k + 1)]]
    b.lathe(pr, n, lambda p, nn, i, j: mix('lime_d', 'lime', clamp(.55 + (p.z - c.z) / r * .7)), c)
    return b


# ------------------------------------------------------------------ score frame: looks to -y, 0 = the middle of the picture
SCREEN = (8.4, 2.625)


def board(l=0):
    b = Bag()
    w, h = SCREEN[0] / 2, SCREEN[1] / 2
    e = .34
    f = lambda p, n=None: mix('ink', 'ink2', clamp(.5 + p.z / 3.3)) if n is None else mix(mix('ink', 'ink2', clamp(.5 + p.z / 3)), 'vio', .22 * clamp(n.z) + .12 * clamp(-n.y))
    if l == 0:
        for sx in (-1, 1):
            rbox(b, (sx * (w + e / 2), 0, 0), X, Y, Z, (-e / 2, e / 2), (-.17, .34), (-h - e, h + e), .09, f)
        for sz in (-1, 1):
            rbox(b, (0, 0, sz * (h + e / 2)), X, Y, Z, (-w - .1, w + .1), (-.13, .32), (-e / 2, e / 2), .08, f, skip='LR')
        for y, s in ((.02, -1), (.30, 1)):
            b.quad([(-w - .05, y, -h - .05), (w + .05, y, -h - .05), (w + .05, y, h + .05), (-w - .05, y, h + .05)], 'ink', Y * s)
        for i in range(17):                                         # lamps all round
            for sz in (-1, 1):
                bulb(b, (-w + 2 * w * i / 16, -.13, sz * (h + e / 2)), -Y, .066, i + (sz > 0))
        for sx in (-1, 1):
            for i in range(5):
                bulb(b, (sx * (w + e / 2), -.17, -h + .1 + (2 * h - .2) * i / 4), -Y, .066, i)
        for sx in (-1, 1):                                          # two arms up to the roof
            tube(b, [(sx * 2.9, .10, h + e - .08), (sx * 2.9, .16, h + e + .10), (sx * 2.9, .40, h + e + .20), (sx * 2.9, .95, h + e + .22)], .085, 8, grad('lilac', 'vio', 'wall', 1.5, 2.0), ends='oo')
    else:
        b.box((0, 0, 0), X, Y, Z, (-w - e, w + e), (-.02, .34), (-h - e, h + e), 'ink2', 'B' if l == 2 else '', tone=(1.5, 1, .7))
    return b


def bulb(b, p, n, r, k=0, m=5):
    """a small lamp: a low pyramid that glows, white and warm by turns"""
    p, n = V3(p), V3(n)
    u = n.orthogonal().normalized()
    v = n.cross(u)
    R = [p + u * math.cos(math.tau * i / m) * r + v * math.sin(math.tau * i / m) * r - n * .004 for i in range(m)]
    t = p + n * r * .9
    c = ('lamp', 'lampg')[k % 2]
    for i in range(m):
        b.tri([R[i], R[(i + 1) % m], t], [c, c, 'lamp'], (R[i] + R[(i + 1) % m]) / 2 - p + n * r, 'G')
    return b


def fir(b, pts, r=.17, n=7, seed=1, snow=True, bulbs=0):
    """a garland of fir along points: thick, a little bumpy, snow on top, small lamps in it"""
    P = [V3(p) for p in pts]
    R = [r * (.86 + .30 * h2(i, seed)) for i in range(len(P))]
    R[0], R[-1] = r * .6, r * .6
    tube(b, P, R, n, lambda p, nn, i, j: mix(mix('green_d', 'green', clamp(.5 + .7 * nn.z)), 'snow', (sst(.35, .8, nn.z) if snow else 0)), 'C', ends='rr')
    for i in range(bulbs):
        k = 1 + (len(P) - 3) * (i + .5) / bulbs
        a = int(k)
        p = P[a].lerp(P[a + 1], k - a)
        bulb(b, p + V3((0, -r * .90, (-.35 + .7 * h2(i, seed + 3)) * r)), -Y, .055, i)
    return b


# ------------------------------------------------------------------ floodlight: looks to -y, foot at 0
def flood(l=0, H=14.2):
    b = Bag()
    f = grad('cap', 'lilac', 'wall', 5, H)
    b.lathe([(.30, 0), (.20, H * .55), (.15, H)], (12, 6, 4)[l], f)
    if l == 0:
        b.lathe([(.55, 0), (.52, .35), (.34, .5), (.27, .9)], 12, grad('lilac', 'vio', 'wall_d', 0, .9))
    d = V3((0, -math.cos(.42), -math.sin(.42)))
    u = X.cross(d)
    if u.z < 0:
        u = -u
    c = V3((0, -.30, H))
    W_, H_ = 1.95, 1.40
    fr = lambda p, n=None: mix('steel_dd', 'steel', clamp(.35 + .5 * (n.z if n is not None else 0)))
    if l == 0:
        rbox(b, c, X, -d, u, (-W_, W_), (0, .34), (-H_, H_), .11, fr)
        rbox(b, c, X, -d, u, (-.5, .5), (.32, .62), (-.6, .6), .08, 'steel_dd', skip='F')
    else:
        b.box(c, X, -d, u, (-W_, W_), (0, .3), (-H_, H_), 'steel_dd', '' if l == 1 else 'B')
    n = (12, 8, 5)[l]
    for i in range(4):
        for j in range(3):
            o = c + X * (-1.42 + .947 * i) + u * (-.90 + .90 * j)
            if l == 0:
                ring = lambda r, z: [o + X * math.cos(math.tau * k / n) * r + u * math.sin(math.tau * k / n) * r + d * z for k in range(n)]
                b.sheet([ring(.415, -.01), ring(.42, .10), ring(.385, .13), ring(.355, .06)], lambda p, nn, q, jj: ('steel_d', 'cap_d', 'cap', 'orange')[q], None, close=True)
                R1, R2 = ring(.355, .06), ring(.18, .02)
                b.sheet([R1, R2], lambda p, nn, q, jj: ('lampg', 'lamp')[q], d, 'G', close=True)
                fan(b, R2, 'white', d, 'G')
            else:
                fan(b, [o + X * math.cos(math.tau * (k + .5) / n) * .40 + u * math.sin(math.tau * (k + .5) / n) * .40 + d * .02 for k in range(n)], 'lamp', d, 'G')
    b.lamps.append((c + d * .4, 60, 1.6))
    return b


# ------------------------------------------------------------------ flag: pole and cloth apart (the cloth moves); the cloth flies to +x
def flagpole(l=0):
    b = Bag()
    b.lathe([(.055, 0), (.04, 2.92)], 8 if l == 0 else 4, grad('white', 'cap', 'cap_d', 0, 2.9))
    if l == 0:
        b.lathe([(.16, -.02), (.15, .08), (.052, .16)], 10, grad('cap', 'cap_d', 'lilac', 0, .2))
        ball(b, (0, 0, 2.95), .085, 10, 6, grad('orange_l', 'orange', 'orange_d', 2.87, 3.03))
    return b


def flag(c='vio', c2='lilac', l=0):
    b = Bag()
    n, m = (8, 2) if l == 0 else (3, 1)
    L, H = 1.75, .98
    P = [[V3((L * i / n, .075 * math.sin(i / n * 6.0) * (i / n) ** .6, 2.30 + H * (j / m - .5) * (1 - .86 * i / n) - .10 * (i / n) ** 2)) for j in range(m + 1)] for i in range(n + 1)]
    f = lambda p, nn, i, j: mix(c, c2, clamp(.15 + .45 * i / n + (.25 if j == m else 0)))
    b.sheet(P, f, Y, 'C')
    b.sheet([[p - Y * .006 for p in r] for r in P], lambda p, nn, i, j: tuple(x * .88 for x in f(p, nn, i, j)), -Y, 'C')
    return b


# ------------------------------------------------------------------ Christmas tree
def tree(l=0, H=4.6):
    b = Bag()
    T = (5, 5, 3)[l]
    n = (12, 8, 6)[l]
    if l < 2:                                                       # its tub
        b.lathe([(.40, 0), (.44, .03), (.52, .42), (.56, .43), (.57, .52), (.50, .54), (.46, .47), (0, .47)] if l == 0 else [(.42, 0), (.55, .5), (0, .5)], 16 if l == 0 else 8, grad('lilac', 'vio', 'wall_d', 0, .55))
        if l == 0:
            b.lathe([(.472, .19), (.492, .20), (.507, .30), (.492, .31)], 16, 'orange')
        b.lathe([(.12, .45), (.10, 1.0)], 8 if l == 0 else 5, 'wood_d')
    z0 = .72
    for t in range(T):
        f0, f1 = t / T, (t + 1.55) / T
        zl = z0 + (H - z0) * f0 * .98
        zh = min(H + .02 * t, z0 + (H - z0) * f1)
        r = 1.36 * (1 - f0) ** .92 + .10
        ph = .5 * (t % 2)
        dz = zh - zl

        def ring(rr, z, droop):                                     # long and short tips by turns, hanging
            out = []
            for j in range(2 * n):
                a = math.tau * (j / 2 + ph) / n
                tip = j % 2 == 0
                q = rr * (1 if tip else .80)
                out.append(V3((math.cos(a) * q, math.sin(a) * q, z - (droop if tip else -.02) + .03 * (h2(j, t) - .5))))
            return out
        small = lambda k: [V3((math.cos(math.tau * (j / (2 if l == 0 else 1) + ph) / n) * .012, math.sin(math.tau * (j / (2 if l == 0 else 1) + ph) / n) * .012, zh)) for j in range(k)]
        if l == 0:
            k_ = 2 * n
            rows = [ring(r, zl, .13), ring(r * .78, zl + dz * .20, .03), ring(r * .42, zl + dz * .55, 0), small(k_)]
        else:
            k_ = n
            rows = [[V3((math.cos(math.tau * (j + ph) / n) * r * .94, math.sin(math.tau * (j + ph) / n) * r * .94, zl - .06)) for j in range(n)], small(k_)]

        def g(p, nn, i, j):
            tip = j % 2 == 0
            if l:
                return mix('green_l', 'snow', .55) if i == 0 else 'green'
            if i == 0:
                return mix('green_l', 'snow', .92 if tip else .12)
            if i == 1:
                return mix('green', 'snow', .80 if tip and h2(j, t + 5) > .25 else 0)
            return mix('green', 'green_d', .55 if i == 2 else .3)
        b.sheet(rows, g, None, 'C', close=True)
        if l < 2:                                                   # its underside
            q = 2 if l == 0 else 1
            in_ = [V3((math.cos(math.tau * (j / q + ph) / n) * r * .30, math.sin(math.tau * (j / q + ph) / n) * r * .30, zl + .16)) for j in range(k_)]
            b.sheet([[p.copy() for p in rows[0]], in_], lambda p, nn, i, j: ('green_d', col('green_d', .55))[i], -Z, 'C', close=True)
            if t == 0:
                fan(b, in_, col('green_d', .45), -Z, 'C')
            m = max(3, round((7 if l == 0 else 4) * (1 - f0) + 1))   # balls and lamps on it
            for j in range(m):
                a = math.tau * (j + .37 * t) / m
                c = ('orange', 'coral', 'lilac', 'cap')[(j + t) % 4]
                p = V3((math.cos(a) * r * .84, math.sin(a) * r * .84, zl + dz * .06))
                if l == 0:
                    ball(b, p, .098 - .006 * t, 8, 5, lambda v, nn, i_, j_, c=c, p=p: mix(col(c, .72), c, clamp(.5 + 5 * (v.z - p.z))), 'S')
                    a2 = a + math.pi / m
                    ball(b, (math.cos(a2) * r * .70, math.sin(a2) * r * .70, zl + dz * .27), .046, 5, 3, 'lampg', 'G')
                else:
                    ball(b, p, .11, 5, 3, c)
    s, c = .34, V3((0, 0, H + .18))                                 # the star: thick, five points, both sides
    P = [c + V3((math.sin(math.tau * i / 10), 0, math.cos(math.tau * i / 10))) * (s if i % 2 == 0 else s * .46) for i in range(10)]
    for sg in (-1, 1):
        for i in range(10):
            b.tri([P[i], P[(i + 1) % 10], c + Y * sg * .10], ['orange_l', 'orange_l', 'lamp'], (P[i] + P[(i + 1) % 10]) / 2 - c + Y * sg * .3, 'G')
    b.lamps.append((V3((0, -1.4, 1.8)), 5, .5))
    return b


def gift(c='coral', c2='cream', l=0, s=(.42, .36, .34)):
    b = Bag()
    x, y, z = s[0] / 2, s[1] / 2, s[2]
    if l:
        b.box((0, 0, 0), X, Y, Z, (-x, x), (-y, y), (0, z), c, 'D')
        b.box((0, 0, 0), X, Y, Z, (-.04, .04), (-y - .008, y + .008), (0, z + .008), c2, 'D')
        return b
    f = grad(mix(c, 'white', .15), c, mix(c, 'wall_d', .45), 0, z)
    rbox(b, (0, 0, 0), X, Y, Z, (-x, x), (-y, y), (0, z - .05), .03, f, skip='D')
    rbox(b, (0, 0, 0), X, Y, Z, (-x - .018, x + .018), (-y - .018, y + .018), (z - .10, z), .03, f)
    b.box((0, 0, 0), X, Y, Z, (-.035, .035), (-y - .028, y + .028), (0, z + .010), c2, 'D')          # ribbons round it, a little proud
    b.box((0, 0, 0), X, Y, Z, (-x - .028, x + .028), (-.035, .035), (0, z + .014), c2, 'D')
    for sg in (-1, 1):                                             # the bow
        tube(b, [(sg * .012, 0, z + .025), (sg * .07, .02, z + .085), (sg * .135, .01, z + .085), (sg * .14, -.02, z + .045), (sg * .07, -.02, z + .028), (sg * .012, 0, z + .03)], .017, 6, c2, ends='oo')
    ball(b, (0, 0, z + .03), .030, 8, 5, c2)
    return b
