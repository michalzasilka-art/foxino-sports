"""what the camera sees from very near: the rackets, the ball, the cup. l = 0 near, 1 middle, 2 far"""
from tn_lib import *


RK = dict(end=-.092, neck=.108, C=.367, ax=.1165, az=.146, top=.62 - .092 - .092)


def racket(l=0):
    """handle down, head up (+z), its face looks along y. 0 = the hand. 0.62 long, head 0.26 x 0.32 (Coder 3's numbers).
    Frame in two materials (A, B) with white corners: light and shade only, the game gives the colour"""
    b = Bag()
    C, ax, az = RK['C'], RK['ax'], RK['az']
    n = (28, 16)[l]
    k = (6, 4)[l]
    ang = [math.tau * (i + .5) / n for i in range(n)]
    deg = lambda a: abs(math.degrees((a + math.pi) % math.tau - math.pi))
    field = lambda a: 'B' if 50 < deg(a) < 91 or 141 < deg(a) < 168 else 'A'      # orange fields left and right and at the throat, as on the poster
    r0, r1 = (.0140, .0185) if l == 0 else (.0155, .0200)
    P = []
    for a in ang:
        p = V3((math.sin(a) * ax, 0, C + math.cos(a) * az))
        q = V3((math.sin(a) / ax, 0, math.cos(a) / az)).normalized()
        P.append([(p + q * math.cos(t) * r0 + Y * math.sin(t) * r1, (q * math.cos(t) / r0 + Y * math.sin(t) / r1).normalized()) for t in [math.tau * (j + .5) / k for j in range(k)]])
    tone = lambda nn: tuple(clamp(.74 + .26 * nn.z) * v for v in ((1, 1, 1) if nn.z > 0 else (1 + .10 * nn.z, 1 + .16 * nn.z, 1)))
    for i in range(n):                                              # one colour per piece of the frame: the fields end with a clean line
        o = P[(i + 1) % n]
        m = field(ang[i] + math.pi / n)
        for j in range(k):
            w = (j + 1) % k
            q = [P[i][j], o[j], o[w], P[i][w]]
            b.quad([v[0] for v in q], [tone(v[1]) for v in q], q[0][1] + q[2][1], m, [v[1] for v in q])
    zn = RK['neck']
    for sx in (-1, 1):                                              # the throat: two arms into the handle
        a = math.radians(149)
        p1 = V3((sx * math.sin(a) * (ax + .0005), 0, C + math.cos(a) * (az + .0005)))
        pts = [p1, V3((sx * .037, 0, .188)), V3((sx * .018, 0, .148)), V3((sx * .009, 0, zn + .005))]
        tube(b, pts if l == 0 else [pts[0], pts[3]], [.0108, .0122, .0122, .0130] if l == 0 else .0120, (6, 4)[l], lambda p, nn, i, j: tone(nn), 'A', ends='oo', up=Y)
    N = (8, 6)[l]                                                  # the handle: a collar, the wound grip, a thick round end
    ze = RK['end']
    if l == 0:
        b.lathe([(.019, zn - .010), (.0245, zn), (.0245, zn + .020), (.016, zn + .032), (.0, zn + .034)], N, lambda p, nn, i, j: tone(nn), m='B')
        b.lathe([(0, ze), (.021, ze + .001), (.0262, ze + .008), (.0262, ze + .020), (.0195, ze + .029)], N, lambda p, nn, i, j: tone(nn), m='B')
        pr, cs = [(.0195, ze + .027)], ['ink2']
        t = (zn - ze - .034) / 4
        for i in range(4):                                          # four turns of tape
            z = ze + .027 + i * t
            pr += [(.0222, z + t * .40), (.0200, z + t)]
            cs += ['steel_dd', 'ink']
        b.lathe(pr, N, cs, m='C')
    else:
        b.lathe([(0, ze), (.025, ze + .006), (.024, ze + .024), (.021, ze + .03)], N, lambda p, nn, i, j: tone(nn), m='B')
        b.lathe([(.0205, ze + .028), (.0205, zn + .012), (0, zn + .024)], N, 'ink2', m='C')
    mx, mz = ((8, 10), (5, 6))[l]
    w = (.0021, .0036)[l]
    for i in range(mx):
        x = -ax + 2 * ax * (i + 1) / (mx + 1)
        h = az * math.sqrt(1 - (x / ax) ** 2) * .985
        string(b, V3((x, .0014, C - h)), V3((x, .0014, C + h)), w, X)
    for i in range(mz):
        z = -az + 2 * az * (i + 1) / (mz + 1)
        h = ax * math.sqrt(1 - (z / az) ** 2) * .985
        string(b, V3((-h, -.0014, C + z)), V3((h, -.0014, C + z)), w, Z)
    return b


def string(b, p, q, w, u):
    for s in (-1, 1):
        t = Y * s * .0008
        b.quad([p - u * w + t, q - u * w + t, q + u * w + t, p + u * w + t], 'white', Y * s)
    return b


def tball(l=0, r=.11):
    """felt ball; its white seam is a low rib that follows the real curve"""
    b = Bag()
    n, k = ((20, 13), (8, 5))[l]
    ball(b, (0, 0, 0), r, n, k, lambda p, nn, i, j: mix('lime_d', 'lime', clamp(.74 + .5 * p.z / r)), 'C')
    if l == 0:
        m = 40
        a_, b_, c_ = .75, .25, 2 * math.sqrt(.1875)
        P = [V3((a_ * math.cos(t) + b_ * math.cos(3 * t), a_ * math.sin(t) - b_ * math.sin(3 * t), c_ * math.sin(2 * t))).normalized() for t in [math.tau * i / m for i in range(m)]]
        w, h = .105, 1.024
        rows = []
        for i in range(m):
            p, t = P[i], (P[(i + 1) % m] - P[(i - 1) % m]).normalized()
            s = p.cross(t).normalized()
            rows.append([(p + s * w).normalized() * r * 1.003, p * r * h, (p - s * w).normalized() * r * 1.003])
        for i in range(m):
            o = rows[(i + 1) % m]
            for j in range(2):
                q = [rows[i][j], o[j], o[j + 1], rows[i][j + 1]]
                b.quad(q, 'cap', q[0] + q[2], 'C', [v.normalized() for v in q])
    return b


def curve(P, k):
    """k points for each piece of a soft line through P"""
    Q = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for j in range(k):
            t = j / k
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def cup(l=0):
    """the trophy"""
    b = Bag()
    n = (28, 14, 8)[l]
    g = lambda z0, z1: (lambda p, nn, i, j: mix(mix('gold_dd', 'gold_d', clamp(.55 + nn.z)), mix('gold', 'gold_l', clamp(nn.z)), clamp((p.z - z0) / (z1 - z0) * .75 + .30 + .35 * nn.z)))
    P = grad('vio', 'wall', 'wall_d', 0, .26)
    if l == 0:
        b.lathe([(0, 0), (.200, 0), (.212, .012), (.212, .055), (.200, .068), (.172, .074), (.165, .088), (.158, .205), (.166, .216), (.166, .236), (.156, .246), (0, .246)], n, P)
        b.lathe([(.160, .114), (.176, .122), (.173, .172), (.157, .180)], n, ['orange_d', 'orange', 'orange', 'orange_l'])
        body = [(.114, .240), (.120, .250), (.120, .262), (.108, .280), (.060, .302), (.036, .335), (.034, .372), (.058, .388), (.062, .402), (.050, .416), (.046, .424), (.090, .446), (.150, .492), (.190, .560), (.208, .640), (.214, .720), (.222, .760), (.236, .782), (.240, .796), (.232, .806), (.218, .802), (.206, .780), (.196, .70), (.170, .57), (.10, .48), (0, .452)]
    else:
        b.lathe([(0, 0), (.205, 0), (.205, .06), (.16, .08), (.16, .24), (0, .246)] if l == 1 else [(0, 0), (.19, 0), (.16, .24), (0, .246)], n, P)
        body = [(.118, .240), (.045, .32), (.045, .42), (.15, .49), (.205, .62), (.235, .79), (.215, .80), (.17, .57), (0, .46)] if l == 1 else [(.10, .240), (.04, .34), (.05, .42), (.18, .54), (.235, .80), (0, .70)]
    b.lathe(body, n, g(.25, .80), m='L')
    for sx in (-1, 1):
        pts = [(sx * .205, 0, .715), (sx * .265, 0, .742), (sx * .325, 0, .715), (sx * .345, 0, .645), (sx * .318, 0, .565), (sx * .262, 0, .515), (sx * .205, 0, .505), (sx * .165, 0, .530)]
        if l == 0:                                                  # a round bow, no corners
            pts = curve([V3(p) for p in pts], 2)
        tube(b, pts if l == 0 else pts[::2] + pts[-1:] if l == 1 else [pts[0], pts[3], pts[7]], [.017, .0185, .020] + [.022] * 7 + [.021, .020, .019, .018, .017] if l == 0 else .021, (9, 6, 4)[l], g(.45, .78), 'L', ends='oo')
        if l == 0:
            ball(b, (sx * .325, 0, .735), .027, 10, 6, g(.70, .76), 'L')
    if l < 2:                                                       # a ball in relief on both sides of the bowl
        for sg in (-1, 1):
            c = V3((0, sg * .205, .655))
            d = V3((0, sg, -.142)).normalized()                     # it follows the bowl's wall and never looks through it
            v = d.cross(X) * sg
            prof = [(.078, -.0115), (.078, .004), (.062, .018), (.034, .028), (0, .031)] if l == 0 else [(.075, -.011), (.06, .018), (0, .031)]
            b.lathe(prof, 18 if l == 0 else 8, lambda p, nn, i, j: mix('lime_d', 'lime', clamp(.75 + 4 * (p.z - .655))), c, d, 'S')
            if l == 0:
                for s2 in (-1, 1):
                    R_ = []
                    for t in range(9):
                        a = -.80 + 1.6 * t / 8
                        x, z = s2 * (.098 - .070 * math.cos(a)), .080 * math.sin(a)
                        rr = math.hypot(x, z)
                        y = .004 + .027 * max(0, 1 - (rr / .078) ** 2) ** .5
                        R_.append(c + X * x + v * z + d * y)
                    tube(b, R_, .0055, 5, 'cap', 'S', ends='rr')
    return b
