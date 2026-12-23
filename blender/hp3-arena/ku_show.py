"""ULTRA: masts, stand ends, stilts, scaffold, kicker, the crowd's bridge, the landing's edge, the finish, the screens, the podium. Same places, sizes and points as in kit.py / kit_big.py.
Pieces of kit_big are built in Blender's own directions through at(s, d, height) (kit_big.frame_at); at.y0 = the height of the piece's origin in the world."""
from ku_lib import *
from ku_steel import snowpath
import ku_stand as KS


def rp(a, b, r, n=5, ramp='steel', **kw):
    return rod(a, b, r, n, ramp, ao=0, **kw)


def lattice(g, P, n, r, joints=(), t0=0.0, t1=1.0, cross=True, ledger='iron2', nb=5):
    """a square tower: P(corner, 0 .. 1) -> its legs' points; n bays with (crossed) braces, sleeves at joints"""
    for i in range(4):
        g.add(bar([P(i, 0), P(i, 1)], r, 9, 'iron2', .40, .34, dome=False, ao=0))
        for t in joints:
            g.add(collar(P(i, t), P(i, 1) - P(i, 0), r * 1.42, r * 1.7, 8, 'zinc', .42, 0, r))
    for i in range(4):
        for k in range(n):
            a, b = lerp(t0, t1, k / n), lerp(t0, t1, (k + 1) / n)
            if cross or k % 2 == i % 2:
                g.add(rp(P(i, a), P(i + 1, b), r * .36, nb))
            if cross or k % 2 != i % 2:
                g.add(rp(P(i + 1, a), P(i, b), r * .36, nb))
            g.add(rp(P(i, b), P(i + 1, b), r * .46, nb, ledger))
    return g


def heap(c, r, h, n=11, seed=0, lay=None, light=.45, long=1.0):
    """snow blown up against a foot: flat and wide, at its edge as dark as the ground. lay = fn(x, y) -> (point, slope x, slope y): it lies on the hillside. light = its tone at the edge (.45 on the lit run-out, .06 in the shade of the pit)"""
    k = random.Random(seed)
    n, w0, w1 = max(12 if long == 1 else 30, n), k.uniform(0, tau), k.uniform(0, tau)
    m = lathe([(r * 1.75, -.10), (r * 1.45, h * .04), (r * 1.02, h * .30), (r * .60, h * .58), (r * .24, h * .74), (0, h * .78)], n)
    f = lambda v: (lambda t: .97 + .13 * math.sin(2 * t + w0) + .06 * math.sin(3 * t + w1))(math.atan2(v.y, v.x))
    m.V = [V3((v.x * f(v) * long, v.y * f(v), v.z)) for v in m.V]
    m.N = [V3((q.x / long, q.y, q.z)).normalized() for q in m.N]
    H = [clamp(v.z / (h * .78)) for v in m.V]
    if lay:
        L_ = [lay(v.x, v.y) for v in m.V]
        m.N = [V3((q.x - q.z * b, q.y - q.z * c_, q.z)).normalized() for q, (_, b, c_) in zip(m.N, L_)]
        m.V = [V3((p.x, p.y, p.z + v.z)) for v, (p, _, _) in zip(m.V, L_)]
    else:
        m = m.move(V3(c))
    it = iter(H)
    return m.look('pack', ao=0, fn=lambda p, n_, _, q: ('pack', clamp(light + .13 * n_.z + .22 * next(it)), 0))


def drift(at, s, d, r, h, n=11, seed=0, light=.06, long=1.0):
    """such a heap on the ground of the course"""
    G = CO.ground

    def lay(x, y):                                                 # (Blender: -X = his right, -Y = ahead)
        u, v = s - y, d - x
        return at(u, v, G(u, v)), -(G(u, v + .2) - G(u, v - .2)) / .4, -(G(u + .2, v) - G(u - .2, v)) / .4
    return heap(None, r, h, n, seed, lay, light, long)


def bowl_u(g, lp, o, R, r, w=20):
    """a fire bowl with a thick rim and glowing coals; the flame is the game's. o, R as kit_big.bowl(c, r)"""
    o = V3(o)
    P = [(.14, 0), (.45, .085), (.78, .31), (.98, .585), (1.02, .64), (.975, .685), (.885, .65), (.63, .40), (0, .30)]
    g.add(lathe([(a * R, b * R) for a, b in P], w).move(o).look('iron2', ao=0, fn=lambda p, m, _, d: ('iron2', clamp(.34 + .42 * m.z + (.10 if p.z > o.z + .60 * R else 0)), 0)))
    g.add(collar(o + U3 * .45 * R, U3, .935 * R, .08 * R, w, 'rail', .44, 0, .87 * R))
    for i in range(9):
        t = tau * i / 9 + r.uniform(-.2, .2)
        a = (.45 if i % 3 else .14) * R
        s = r.uniform(.15, .22) * R
        z = o.z + .435 * R
        lights(lp, lathe([(0, -s * .6), (s, -s * .1), (s * .7, s * .55), (0, s * .75)], 5).move((o.x + a * math.cos(t), o.y + a * math.sin(t), z)), lambda p, m, a_=L('#FFC24A'), b_=L('#F0502A'), z=z: a_ if p.z > z + .04 * R else b_)
    return g


def lamp_u(g, lp, c, ax, R, n=12, col='#FFFFFF', edge='#FFF0C8', deep=.85, up=(0, 0, 1)):
    """a round lamp with a housing and a curved glass; c = the middle of its glass"""
    ax = V3(ax).normalized()
    Rm = X.frame(ax, up)
    g.add(tone(X.aim(lathe([(0, -deep * R), (.42 * R, -deep * R * .92), (.92 * R, -deep * R * .25), (1.08 * R, .02 * R), (1.08 * R, .16 * R), (.96 * R, .16 * R), (.94 * R, .0)], n), V3(c), Rm), 'iron2', .32, .36, ao=0))
    A, B = L(col), L(edge)
    lights(lp, X.aim(lathe([(.945 * R, .02 * R), (.60 * R, .11 * R), (0, .15 * R)], n), V3(c), Rm), lambda p, m: A if ((p - V3(c)) - ax * (p - V3(c)).dot(ax)).length < .8 * R else B)
    return Rm


def railing(g, K, h=.62, r=.026, mids=(.34,), post=.030, ramp='zinc'):
    n = len(K)
    for i in range(n):
        a, b = V3(K[i]), V3(K[(i + 1) % n])
        g.add(rp(a, a + U3 * h, post, 5, ramp))
        for z in (*mids, h):
            g.add(rp(a + U3 * z, b + U3 * z, r, 5, ramp))


def slab(K, t, ramp='zinc', a=.36):
    """a flat plate with these corners (any way round), t thick; its top is at the corners"""
    q = Geo()
    c = sum((V3(p) for p in K), V3()) / len(K)
    n = (V3(K[1]) - V3(K[0])).cross(V3(K[2]) - V3(K[1])).normalized()
    n = n if n.z >= 0 else -n
    q.poly([q.v(p, n) for p in K]), q.poly([q.v(V3(p) - n * t, -n) for p in K])
    for i in range(len(K)):
        p0, p1 = V3(K[i]), V3(K[(i + 1) % len(K)])
        m = (p1 - p0).cross(n)
        m = m if m.dot((p0 + p1) / 2 - c) > 0 else -m
        q.quad(*(q.v(p, m) for p in (p0 - n * t, p1 - n * t, p1, p0)))
    return tone(q, ramp, a, .32, ao=0)


def slack(a, b, sag, k=6, r=.018, n=3, ramp='tar'):
    a, b = V3(a), V3(b)
    return bar([a.lerp(b, i / k) - U3 * (sag * 4 * i / k * (1 - i / k)) for i in range(k + 1)], r, n, ramp, .4, .3, dome=False, ao=0)


def face_out(q):
    """turns every face to the side its normals look to"""
    q.F = [t if (q.V[t[1]] - q.V[t[0]]).cross(q.V[t[2]] - q.V[t[0]]).dot(q.N[t[0]] + q.N[t[1]] + q.N[t[2]]) > 0 else (t[0], t[2], t[1]) for t in q.F]
    return q


def knob(c, r):
    return lathe([(0, -r), (r * .72, -r * .72), (r, 0), (r * .72, r * .72), (0, r)], 8).move(c).look('rail', ao=0, fn=lambda p, m, _, q: ('rail', clamp(.46 + .4 * m.z), 0))


# ================================================================ the floodlight mast (kit.py's numbers)
def mast_u(MH, FOOT, TILT):
    g, lp = Geo(), Geo()
    top, w0, w1 = MH - 1.5, 1.0, .42
    w = lambda z: lerp(w0, w1, (z + FOOT) / (top + FOOT))
    P = lambda i, t: V3(((1, 1, -1, -1)[i % 4] * w(lerp(-FOOT, top, t)), (-1, 1, 1, -1)[i % 4] * w(lerp(-FOOT, top, t)), lerp(-FOOT, top, t)))
    z_ = lambda z: (z + FOOT) / (top + FOOT)
    lattice(g, P, 12, .075, (z_(9.5), z_(16.5), z_(23)), z_(5.0), 1.0, cross=False)
    a = math.radians(TILT)
    way = V3((0, -math.cos(a), -math.sin(a)))
    Rm, at = X.frame(way, (0, 0, 1)), V3((0, -.95, MH))
    W_ = lambda x, y, z: Rm @ V3((x, y, z)) + at
    WW, HH = 3.9, 2.5
    for y in (-1.13, -.40, .40, 1.13):                             # the head: a frame of round pipes, not a box
        g.add(bar([W_(-WW / 2, y, -.36), W_(WW / 2, y, -.36)], .055, 7, 'iron2', .42, .34, ao=0))
    for x in (-1.93, -.65, .65, 1.93):
        g.add(bar([W_(x, -HH / 2, -.44), W_(x, HH / 2, -.44)], .050, 7, 'iron2', .42, .34, ao=0))
    for i in range(4):
        for j in range(3):
            lamp_u(g, lp, W_((i - 1.5) * WW / 4, (j - 1) * HH / 3, -.03), way, .378, 11, '#FFFFFF', '#F2F6FF', .80, U3)
    for m in (-1, 1):                                              # what holds it
        g.add(rp((m * w1, 0, top - .1), W_(m * 1.1, .3, -.42), .062, 6, 'iron2')), g.add(rp((m * w1, 0, top - 1.6), W_(m * 1.1, -.9, -.42), .050, 6, 'iron2'))
        g.add(slack(W_(m * .65, .9, -.40), (m * w(top - 3), .1, top - 3.0), .5, 6, .022))
    K = [(-.85, -.65, top), (.85, -.65, top), (.85, .85, top), (-.85, .85, top)]      # where the technician stands
    g.add(slab(K, .08)), railing(g, K, .95, .024, (.48,), .028)
    for m in (-.17, .17):                                          # the ladder up its back
        g.add(rp((m, w(6) + .10, 6.0), (m, w(top) + .10, top + .9), .022, 4, 'zinc'))
    n = 34
    for k in range(n):
        z = lerp(6.4, top, k / n)
        y = lerp(w(6), w(top), (z - 6) / (top + .9 - 6)) + .10
        g.add(rp((-.17, y, z), (.17, y, z), .014, 3, 'zinc'))
    g.add(snowpath([W_(lerp(-1.9, 1.9, k / 9), HH / 2 + .02, -.40) for k in range(10)], .30, .15, (0, 1, 0), 5))
    r = random.Random(6)
    for i in range(6):
        g.add(icicle(W_(-1.7 + .66 * i + r.uniform(-.2, .2), HH / 2 - .02, -.42), r.uniform(.15, .40), r.uniform(.018, .030)))
    return g, lp


# ================================================================ the side of a stand (course directions; m = the side that is seen)
def stand_end_u(m):
    BACK, H1, ROWN, DH = KS.BACK, KS.H1, KS.ROWN, KS.DH
    top = H1 + ROWN * DH
    sl = lambda x: lerp(1.95, top + .45, x / (BACK + .06))
    g = Geo()
    q = Geo()
    q.poly([q.v((x, 0, z), (0, m, 0)) for x, z in ((-.02, -.7), (BACK + .06, -.7), (BACK + .06, top + .45), (0, 1.95))])
    q.poly([q.v((x, -m * .02, z), (0, -m, 0)) for x, z in ((0, 1.5), (BACK + .06, top - 1.2), (BACK + .06, top + .45), (0, 1.95))])
    g.add(q.look('ink', ao=0, fn=lambda p, n, _, k: ('ink', clamp(.10 + .055 * p.z + .02 * p.x), 0)))
    A, B = V3((-.0, m * .05, 1.95)), V3((BACK + .06, m * .05, top + .45))      # the coral rail over it, with sleeves
    g.add(bar([A, B], .10, 10, 'rail', .44, .40, ao=0))
    for t in (.02, .34, .67, .98):
        g.add(collar(A.lerp(B, t), B - A, .118, .10, 10, 'iron2', .5, 0, .10))
    XS = (.12, 1.55, 3.05, 4.55, BACK)                             # scaffold pipes: posts, ledgers, braces, feet
    y = m * .10
    for x in XS:
        g.add(rp((x, y, -.7), (x, y, sl(x) - .05), .050, 7, 'iron2'))
        g.add(heap((x, y + m * .02, -.68), .10, .18, 8, int(x * 10)))
    Z_ = [-.2, 1.75, 3.7, 5.65, 7.6, 9.4]
    for z in Z_:
        i0 = next((i for i, x in enumerate(XS) if sl(x) > z + .15), None)
        if i0 is not None and i0 < len(XS) - 1:
            g.add(rp((XS[i0] - .1, y + m * .055, z), (BACK + .1, y + m * .055, z), .040, 6, 'steel'))
            for x in XS[i0:]:
                g.add(box(.13, .12, .13, (x, y + m * .035, z - .065), .02, 1, 'zinc', .42, .34, 'b', ao=0))
    for i, (xa, xb) in enumerate(zip(XS, XS[1:])):
        for j, (za, zb) in enumerate(zip(Z_, Z_[1:])):
            if zb < sl(xa) + .1:
                a, b = ((xa, za), (xb, zb)) if (i + j) % 2 else ((xa, zb), (xb, za))
                g.add(rp((a[0], y + m * .02, a[1]), (b[0], y + m * .02, b[1]), .032, 5, 'steel'))
    d = (B - A).normalized()
    for t0, t1, s in ((.06, .30, 1), (.42, .60, 2), (.72, .95, 3)):
        g.add(snowpath([A.lerp(B, lerp(t0, t1, k / 6)) + V3((-d.z, 0, d.x)) * .085 for k in range(7)], .17, .07, (0, 1, 0), s))
    return g


def stilts_u():
    """what a stand on the hillside stands on (Blender directions)"""
    g = Geo()
    YS, ZS = (-3.9, 0, 3.9), (-.6, -4.4, -8.6, -12.8)
    for y in YS:
        g.add(rp((-.10, y, -16), (-.10, y, -.55), .12, 8, 'iron2'))
        for z in ZS[1:]:
            g.add(collar((-.10, y, z), U3, .17, .24, 7, 'zinc', .42, 0, .12))
    for z in ZS:
        g.add(rp((-.10, -3.9, z), (-.10, 3.9, z), .075, 6, 'iron2'))
    for z0, z1 in zip(ZS, (*ZS[1:], -16)):
        for a, b in zip(YS, YS[1:]):
            g.add(rp((-.06, a, z0), (-.06, b, z1), .048, 5)), g.add(rp((-.14, b, z0), (-.14, a, z1), .048, 5))
    return g


# ================================================================ the scaffold under the in-run
def scaffold_u(at, SS, W0, UND, BENT, ZZ):
    g, lp = Geo(), Geo()
    r = random.Random(31)
    leg = [(s, CO.y(s) - UND - .42, min(CO.ground(s, 4.6), CO.ground(s, -4.6)) - .6) for s in BENT]
    P = lambda i, sd, z: at(leg[i][0], sd * (W0 + .055 * (leg[i][1] - z)), z)
    lv = lambda i, u: lerp(leg[i][2] + .6, leg[i][1], u)
    N = [max(1, round((t - f) / 3.1)) for _, t, f in leg]
    fw = (at(SS + 1, 0, 0) - at(SS, 0, 0)).normalized()
    for i, (s, t, f) in enumerate(leg):
        for sd in (-1, 1):
            g.add(rp(P(i, sd, f), P(i, sd, t), .135, 8, 'iron2'))
            gz = CO.ground(s, sd * 4.6)
            g.add(drift(at, s, sd * (W0 + .055 * (t - gz)), .62, .40, 10, i * 2 + sd))
            for k in range(N[i]):
                g.add(collar(P(i, sd, lv(i, (k + 1) / N[i]) - (.12 if k == N[i] - 1 else 0)), U3, .19, .24, 6, 'zinc', .42, 0, .135))
        for k in range(N[i]):
            a, b = lv(i, k / N[i]), lv(i, (k + 1) / N[i])
            g.add(rp(P(i, -1, b), P(i, 1, b), .075, 6, 'iron2'))
            g.add(rp(P(i, -1, a) + fw * .06, P(i, 1, b) + fw * .06, .048, 5)), g.add(rp(P(i, 1, a) - fw * .06, P(i, -1, b) - fw * .06, .048, 5))
        if i + 1 < len(leg):
            n = N[i]
            for sd in (-1, 1):
                o = at(s, sd, t) - at(s, 0, t)
                for k in range(n):
                    u, v = k / n, (k + 1) / n
                    if k < n - 1:
                        g.add(rp(P(i, sd, lv(i, v)), P(i + 1, sd, lv(i + 1, v)), .062, 6))
                    g.add(rp(P(i, sd, lv(i, u)) + o * .07, P(i + 1, sd, lv(i + 1, v)) + o * .07, .048, 5)), g.add(rp(P(i, sd, lv(i, v)) - o * .07, P(i + 1, sd, lv(i + 1, u)) - o * .07, .048, 5))
    y_ = lambda s: CO.y(s)
    st = [s for s in (ZZ + 20.5 + 1.5 * i for i in range(40)) if s < ZZ + 79.4] + [ZZ + 79.6]
    for j, (s, q) in enumerate(zip(st, st[1:])):                   # the deck from below: a tray, its sides of two planks, cross beams
        y0, y1 = y_(s) - .46, y_(q) - .46
        for sd in (-1, 1):
            for lo, hi, x, h in ((-.55, -.29, 4.06, .34), (-.27, 0, 4.075, .52)):
                V = [at(s, sd * x, y0 + lo), at(q, sd * x, y1 + lo), at(q, sd * x, y1 + hi), at(s, sd * x, y0 + hi)]
                strip4(g, V, tuple(at(s, sd, 0) - at(s, 0, 0)), 'ink', h - (.06 if j % 4 == 0 else 0), ao=0)
        strip4(g, [at(s, -4.06, y0 - .55), at(q, -4.06, y1 - .55), at(q, 4.06, y1 - .55), at(s, 4.06, y0 - .55)], (0, 0, -1), 'ink', .16, ao=0)
        g.add(rp(at(s, -4.2, y0 - .62), at(s, 4.2, y0 - .62), .075, 5, 'iron2'))
        if s < ZZ + 22.8:
            continue
        for sd in (-1, 1):                                         # the rail: posts, a round coral pipe, a coral band that is really thick, a cable
            a, b = at(s, sd * 4.32, y_(s)), at(q, sd * 4.32, y_(q))
            o = (at(s, sd, 0) - at(s, 0, 0)) * .035
            g.add(rp(a - U3 * .80, a + U3 * 1.12, .040, 6, 'iron2')), g.add(rp(at(s, sd * 4.08, y_(s) - .62), a - U3 * .30, .032, 5, 'iron2'))
            g.add(rp(a + U3 * 1.12, b + U3 * 1.12, .055, 8, 'rail'))
            C = [(-1, .56), (-1, .94), (1, .94), (1, .56)]
            nn = [-o, U3, o, -U3]
            for e in range(4):
                (u0, z0), (u1, z1) = C[e], C[(e + 1) % 4]
                strip4(g, [a + o * u0 + U3 * z0, b + o * u0 + U3 * z0, b + o * u1 + U3 * z1, a + o * u1 + U3 * z1], tuple(nn[e].normalized()), 'rail', .50 if e != 1 else .72, ao=0)
            g.add(rp(a + U3 * .26, b + U3 * .26, .014, 3, 'zinc'))
            if j % 2 == 0:                                         # small warm lamps on every second post
                g.add(disc(a + U3 * 1.12, U3, .060, .07, 6, 'iron2', .4, .3, ao=0))
                lights(lp, bulb(a + U3 * 1.225, .062, 10), '#FFD489')
            if j % 5 == 1:
                g.add(snowpath([a.lerp(b, k / 5) + U3 * 1.165 for k in range(6)], .15, .07, tuple(o.normalized()), j + (sd > 0) * 50))
            if j % 3 == 1:
                for k in range(2):
                    u = r.uniform(.05, .95)
                    g.add(icicle(at(lerp(s, q, u), sd * 4.062, lerp(y0, y1, u) - .52), r.uniform(.2, .6), r.uniform(.022, .036)))
    for s in (ZZ + 30.4, ZZ + 43.9, ZZ + 57.3):                    # fire all the way down
        for sd in (-1, 1):
            c = at(s, sd * 5.15, y_(s) + 1.0)
            b = at(s, sd * 4.06, y_(s) - .9)
            g.add(rp(b, c + U3 * .05, .065, 7, 'iron2')), g.add(rp(at(s, sd * 4.10, y_(s) - .1), b.lerp(c, .55), .040, 5, 'iron2'))
            bowl_u(g, lp, c, .52, r, 16)
    return g, lp


# ================================================================ the steel round the big kicker
def kicker_u(at, KS_, ZZ):
    g, lp = Geo(), Geo()
    r = random.Random(17)
    prof = lambda s: 5.4 * max(0, (s - (ZZ + 64)) / 16) ** 1.5
    line = lambda s: CO.y(min(s, ZZ + 79.99))
    n = 26
    ss = [lerp(ZZ + 64.4, ZZ + 80, k / n) for k in range(n + 1)]
    for sd in (-1, 1):
        E = [at(s, sd * 3.56, line(s) + prof(s)) for s in ss]
        o = (at(KS_, sd, 0) - at(KS_, 0, 0))
        g.add(bar([p - U3 * .10 + o * .02 for p in E], .125, 9, 'rail', .44, .40, ao=0))       # the coral edge: a thick round pad with sleeves
        for k in range(2, n, 4):
            g.add(collar(E[k] - U3 * .10 + o * .02, E[k + 1] - E[k - 1], .145, .11, 9, 'iron2', .5, 0, .125))
        for k in range(1, n, 2):                                   # lamps along it, outside
            c = E[k] + o * .19 - U3 * .02
            g.add(rp(E[k] - U3 * .12 + o * .10, c - U3 * .03, .026, 4, 'iron2'))
            lights(lp, bulb(c, .055, 11), '#FFD489')
        g.add(bar([p + o * .185 - U3 * .055 for p in E], .016, 3, 'tar', .4, .3, dome=False, ao=0))
        st = [4, 7, 10, 13, 16, 19, 22, 25]                        # the frame: posts, two ledgers, crossed braces, plates
        lo = lambda k: at(ss[k], sd * 3.72, line(ss[k]) - .5)
        for i, k in enumerate(st):
            a, b = lo(k), E[k] - U3 * .22 + o * .03
            g.add(rp(a, b, .085, 8, 'iron2')), g.add(collar(a.lerp(b, .5), b - a, .125, .16, 7, 'zinc', .42, 0, .085))
            if i:
                a0, b0 = lo(st[i - 1]), E[st[i - 1]] - U3 * .22 + o * .03
                g.add(rp(a0.lerp(b0, .1), a.lerp(b, .9), .046, 5)), g.add(rp(a0.lerp(b0, .9), a.lerp(b, .1), .046, 5))
                g.add(rp(a0.lerp(b0, .5), a.lerp(b, .5), .052, 5, 'iron2'))
        for k0, k1, s in ((5, 10, 1), (13, 17, 2), (20, 25, 3)):
            g.add(snowpath([E[k] + U3 * .018 + o * .03 for k in range(k0, k1 + 1)], .19, .075, tuple(o), s + 9))
        c = at(ZZ + 79.2, sd * 5.5, line(ZZ + 79) + 4.6)           # the two big fires beside the lip, on lattice arms
        T0 = [at(ZZ + 79.2 + a, sd * 3.75, line(ZZ + 79) + z) for a, z in ((-.35, 2.6), (.35, 2.6), (-.35, -.4), (.35, -.4))]
        for p in T0:
            g.add(rp(p, c + (p - T0[0]) * .06, .062, 7, 'iron2'))
        for a, b in ((0, 2), (1, 3), (0, 3), (1, 2), (0, 1), (2, 3)):
            for t in ((.0, .28), (.28, .56), (.56, .84)):
                g.add(rp(T0[a].lerp(c, t[0]), T0[b].lerp(c, t[1]), .032, 4))
        bowl_u(g, lp, c, .85, r, 20)
    y = CO.y(ZZ + 79.9)                                            # under the lip: a lattice before the snow's front
    F = lambda d, z, a=0.0: at(ZZ + 80.22 + a, d, y + z)
    for z in (.3, 1.4, 2.5, 3.6, 4.7):
        g.add(rp(F(-3.5, z), F(3.5, z), .078, 7, 'iron2'))
    for k in range(8):
        d = -3.5 + k
        g.add(rp(F(d, .1), F(d, 4.8), .058, 6, 'iron2'))
        if k < 7:
            for z0, z1 in ((.3, 2.5), (2.5, 4.7)):
                g.add(rp(F(d, z0, .05), F(d + 1, z1, .05), .036, 4)), g.add(rp(F(d + 1, z0, -.05), F(d, z1, -.05), .036, 4))
    g.add(snowpath([F(lerp(-3.4, 3.4, k / 16), 4.78) for k in range(17)], .34, .13, tuple((at(KS_ + 1, 0, 0) - at(KS_, 0, 0)).normalized()), 4))
    for i in range(16):
        g.add(icicle(F(-3.3 + 6.6 * i / 15 + r.uniform(-.15, .15), 4.70, .07), r.uniform(.2, .75), r.uniform(.024, .042)))
    return g, lp


# ================================================================ the crowd's bridge across the gap
def bridge_u(at, BR, FLOOR):
    g, lp = Geo(), Geo()
    r = random.Random(23)
    y = CO.y(BR['s'])
    s, z, W, f = BR['s'], y + BR['up'] - 3.55, 20.5, 1.75
    fw, rt = (at(s + 1, 0, 0) - at(s, 0, 0)).normalized(), (at(s, 1, 0) - at(s, 0, 0)).normalized()
    n = 16
    w = 2 * W / n
    for e in (-1, 1):
        nn = fw * e
        F_ = lambda d, h, o=0.0: at(s + e * (f + o), d, z + h)
        strip4(g, [F_(-W, -.75, -.03), F_(W, -.75, -.03), F_(W, .34, -.03), F_(-W, .34, -.03)], tuple(nn), 'tar', .22, ao=0)
        for i in range(n):                                         # padded boards with quiet signs
            d = -W + w * (i + .5)
            b = rbox(w - .07, .11, .74, .045, seg=1)
            b.V = [at(s + e * (f + p.y), d + p.x, z - .72 + p.z) for p in b.V]
            b.N = [(rt * m.x + fw * (e * m.y) + U3 * m.z).normalized() for m in b.N]
            g.add(tone(face_out(b), 'pad2' if i % 2 else 'pad', .26, .30, ao=0))
            m = KS.mark(('peak', 'star', 'flake', 'star')[i % 4], 0, 0, 0, .23, .010)          # (built in the stand's directions: out of the board = -x, along = y)
            m.V = [at(s + e * (f + .055 - p.x), d + p.y, z - .35 + p.z) for p in m.V]
            m.N = [(fw * (e * -q.x) + rt * q.y + U3 * q.z).normalized() for q in m.N]
            g.add(face_out(m))
        for i in range(n):                                         # the coral edge
            g.add(bar([F_(-W + w * i + .03, .16, .0), F_(-W + w * (i + 1) - .03, .16, .0)], .105, 9, 'rail', .44, .40, ao=0))
            g.add(collar(F_(-W + w * i, .16, .0), rt, .118, .10, 9, 'iron2', .5, 0, .06))
        for i in range(21):                                        # posts, rail, cables
            d = -W + 2 * W * i / 20
            g.add(rp(F_(d, .0, -.04), F_(d, 1.08, -.04), .026, 5, 'zinc'))
        g.add(bar([F_(-W, 1.08, -.04), F_(W, 1.08, -.04)], .038, 8, 'zinc', .52, .4, ao=0))
        for h in (.50, .80):
            g.add(rp(F_(-W, h, -.04), F_(W, h, -.04), .012, 3, 'zinc'))
        m = 26                                                     # warm lamps on a wire that hangs in bows
        for i in range(m):
            d0, d1 = -W + .6 + (2 * W - 1.2) * i / m, -W + .6 + (2 * W - 1.2) * (i + 1) / m
            g.add(slack(F_(d0, -.80, .06), F_(d1, -.80, .06), .16, 4, .012))
            for u in (.0, .5):
                lights(lp, bulb(F_(lerp(d0, d1, u), -.80 - .16 * 4 * u * (1 - u) - .07, .06), .066, 6), '#FFC46A')
        for d0, d1, k in ((-19.8, -16.6, 1), (-14.4, -10.8, 2), (-8.2, -5.6, 3), (-3.4, .9, 4), (3.2, 5.7, 5), (7.8, 12.0, 6), (14.2, 16.1, 7), (17.4, 20.0, 8)):
            g.add(snowpath([F_(lerp(d0, d1, j / 9), .245, .0) for j in range(10)], .22, .085, tuple(fw), k + (e > 0) * 20))
            for j in range(4):
                g.add(icicle(F_(lerp(d0, d1, (j + r.uniform(.1, .9)) / 4), .10, .085), r.uniform(.12, .32), r.uniform(.016, .026)))
    Q = lambda a, d, h: at(s + a, d, z + h)
    strip4(g, [Q(-f, -W, 0), Q(-f, W, 0), Q(f, W, 0), Q(f, -W, 0)], (0, 0, 1), 'step', .5, ao=0)
    strip4(g, [Q(-.75, -W, .38), Q(-.75, W, .38), Q(-.05, W, .38), Q(-.05, -W, .38)], (0, 0, 1), 'step', .6, ao=0)
    strip4(g, [Q(-.75, -W, 0), Q(-.75, W, 0), Q(-.75, W, .38), Q(-.75, -W, .38)], tuple(-fw), 'step', .3, ao=0)
    strip4(g, [Q(-.05, -W, 0), Q(-.05, W, 0), Q(-.05, W, .38), Q(-.05, -W, .38)], tuple(fw), 'step', .3, ao=0)
    strip4(g, [Q(-.755, -W, .335), Q(-.755, W, .335), Q(-.755, W, .38), Q(-.755, -W, .38)], tuple(-fw), 'sun', .5, ao=0)
    for e in (-1, 1):                                              # its ends
        U = [Q(-f, e * W, -.75), Q(f, e * W, -.75), Q(f, e * W, 1.0), Q(-f, e * W, 1.0)]
        strip4(g, U, tuple(rt * e), 'ink', .36, ao=0), strip4(g, [p - rt * (e * .02) for p in U], tuple(-rt * e), 'ink', .36, ao=0)
        g.add(bar([Q(-f, e * W, 1.0), Q(f, e * W, 1.0)], .06, 7, 'rail', .44, .4, ao=0))
    strip4(g, [Q(f, -W, -.75), Q(f, W, -.75), Q(-f, W, -.75), Q(-f, -W, -.75)], (0, 0, -1), 'ink', .14, ao=0)
    for i in range(28):                                            # beams under it
        d = -W + .4 + (2 * W - .8) * i / 27
        g.add(rp(Q(-f + .05, d, -.80), Q(f - .05, d, -.80), .065, 5, 'iron2'))
    for a in (-1.2, 1.2):
        g.add(rp(Q(a, -W + .2, -.92), Q(a, W - .2, -.92), .11, 7, 'iron2'))
    for k, d in enumerate((-19, -9.5, 9.5, 19)):                   # lattice legs down to the pit
        lo, hi = FLOOR - .6, z - .7
        P = lambda i, t: at(s + (-1.2, 1.2, 1.2, -1.2)[i % 4], d + (-.38, -.38, .38, .38)[i % 4], lerp(lo, hi, t))
        lattice(g, P, 5, .105, (.35, .70), .06, 1.0, cross=False)
        for a in (-1.2, 1.2):
            g.add(drift(at, s + a, d, .85, .50, 12, k + (a > 0) * 9))
    return g, lp


# ================================================================ the front of the landing
def landing_u(at, LS, FLOOR, ZZ):
    g = Geo()
    r = random.Random(41)
    y, lo = CO.y(ZZ + 112.2), FLOOR - .5
    fw = (at(LS + 1, 0, 0) - at(LS, 0, 0)).normalized()
    PR = [(-.22, -.95), (-.22, -.12), (-.19, -.01), (-.10, .055), (.04, .07), (.20, .06), (.50, .035)]      # the edge: a thick coral pad, round in front
    n = 8
    rows = [[at(LS - .12 + a, lerp(-4, 4, k / n), y + h) for a, h in PR] for k in range(n + 1)]
    g.add(skin(rows, out=lambda p: tuple(-fw * .6 + U3)).look('rail', ao=0, fn=lambda p, m, _, k: ('rail', clamp(.42 + .38 * max(0, m.z) - .16 * clamp((y - at.y0 - p.z) / .9)), 0)))
    back = [(-.22, -.95), (-.12, -.95), (-.08, -.16), (.50, -.06), (.50, .035)]      # and its own back: a lens can pass under it
    g.add(skin([[at(LS - .12 + a, lerp(-4, 4, k / 2), y + h) for a, h in back] for k in range(3)], out=lambda p: tuple(fw * .5 - U3)).look('rail', h=.2, ao=0))
    for k in range(1, 8):
        g.add(tube([at(LS - .12 + a - .008 * (a < .1), -4 + k, y + h + (.008 if a > -.1 else 0)) for a, h in PR[:5]], .022, 4, dome=False).look('iron2', h=.5, ao=0))
    g.add(snowpath([at(LS + .06, lerp(-3.95, 3.95, k / 18), y + .055) for k in range(19)], .36, .05, tuple(fw), 3))
    for i in range(20):
        g.add(icicle(at(LS - .335, -3.9 + 7.8 * i / 19 + r.uniform(-.14, .14), y - .90), r.uniform(.2, .8), r.uniform(.024, .044)))
    X5 = (-4.0, -2.0, 0, 2.0, 4.0)
    H5 = [FLOOR + .3, FLOOR + 2.7, FLOOR + 5.1, FLOOR + 7.5, y - .8]
    a_ = lambda h: LS - .55 + .25 * clamp((h - lo) / (y - .5 - lo))
    for d in X5:
        g.add(rp(at(a_(lo), d, lo), at(a_(y - .5), d, y - .5), .125, 8, 'iron2'))
        for h in H5[:-1]:
            g.add(collar(at(a_(h), d, h), U3, .175, .22, 7, 'zinc', .42, 0, .125))
    g.add(drift(at, LS - .55, 0, .50, .42, 30, 57, .0, 6.2))              # (one long drift along the foot of the wall)
    for i, h in enumerate(H5):
        g.add(rp(at(a_(h), -4.0, h), at(a_(h), 4.0, h), .078, 7, 'iron2'))
        if i:
            h0 = H5[i - 1]
            for a, b in zip(X5, X5[1:]):
                g.add(rp(at(a_(h0) - .07, a, h0), at(a_(h) - .07, b, h), .046, 5)), g.add(rp(at(a_(h0) + .07, b, h0), at(a_(h) + .07, a, h), .046, 5))
    for sd in (-1, 1):                                             # its sides run back into the hill
        st = [LS - .5, ZZ + 114, ZZ + 116.3, ZZ + 118.7, ZZ + 121]
        T_ = lambda s: CO.y(max(s, ZZ + 112.2)) - .7
        G_ = lambda s: CO.ground(max(s, ZZ + 112.2), sd * 4.8) - .4
        for a, b in zip(st, st[1:]):
            g.add(rp(at(b, sd * 4.45, G_(b)), at(b, sd * 4.35, T_(b)), .11, 8, 'iron2')), g.add(rp(at(a, sd * 4.35, T_(a)), at(b, sd * 4.35, T_(b)), .085, 7, 'iron2'))
            g.add(drift(at, b, sd * 4.55, .50, .36, 10, int(b)))
            m = 2 if T_(b) - G_(b) > 4 else 1
            for k in range(m):
                u, v = k / m, (k + 1) / m
                g.add(rp(at(a, sd * 4.38, lerp(G_(a), T_(a), u)), at(b, sd * 4.38, lerp(G_(b), T_(b), v)), .046, 5)), g.add(rp(at(a, sd * 4.48, lerp(G_(a), T_(a), v)), at(b, sd * 4.48, lerp(G_(b), T_(b), u)), .046, 5))
    return g


# ================================================================ the finish gate
def finish_u(at, FS):
    g, lp = Geo(), Geo()
    r = random.Random(19)
    y = CO.y(FS)
    x0, x1, top = 8.1, 9.5, 11.6
    fw = (at(FS + 1, 0, 0) - at(FS, 0, 0)).normalized()
    rt = (at(FS, 1, 0) - at(FS, 0, 0)).normalized()
    for sd in (-1, 1):
        C = [(-.7, x0), (-.7, x1), (.7, x1), (.7, x0)]
        P = lambda i, t: at(FS + C[i % 4][0], sd * C[i % 4][1], y + lerp(-.8, top, t))
        lattice(g, P, 8, .115, (.36, .68), .07, 1.0)
        for i in range(4):
            a, d = C[i]
            g.add(drift(at, FS + a, sd * (d + (.34 if d == x0 else .1)), .40, .30, 12, i + 3 * sd + 9, .45))
        c = at(FS, sd * (x0 + x1) / 2, y + top)
        K = [P(i, 1) + (P(i, 1) - c) * .22 + U3 * .05 for i in range(4)]
        g.add(slab(K, .10)), railing(g, [c + (p - c) * .95 for p in K], .60)
        bowl_u(g, lp, c + U3 * .02, .95, r, 20)
        d = at(FS + 1.6, sd * 10.6, y - .1)                        # the searchlight: a foot, a fork, a drum with a glass
        g.add(tone(lathe([(.62, 0), (.62, .10), (.55, .17), (.30, .20), (.26, .30)], 18).move(d), 'iron2', .42, .34, ao=0))
        g.add(tone(lathe([(.20, .26), (.40, .34), (.47, .46), (.47, .86), (.51, .88), (.51, .95), (.45, .95), (.44, .86)], 18).move(d), 'iron2', .36, .36, ao=0))
        lights(lp, lathe([(.445, .86), (.28, .90), (0, .92)], 18).move(d), '#EAF3FF')
        for m in (-1, 1):
            g.add(rp(d + rt * (m * .50) + U3 * .12, d + rt * (m * .56) + U3 * .66, .045, 6, 'zinc')), g.add(disc(d + rt * (m * .44) + U3 * .64, rt * m, .08, .16, 8, 'zinc', .5, .3, ao=0))
        g.add(slack(d + U3 * .1 + fw * .4, at(FS + .7, sd * x1, y + .1), .02, 4, .025))
    G = lambda a, d, h: at(FS + a, d, y + h)                       # the girder behind the plate
    n = 14
    for h in (8.3, 10.9):
        for a in (-.7, .7):
            g.add(rp(G(a, -x0, h), G(a, x0, h), .090, 8, 'iron2'))
    for k in range(n):
        d0, d1 = -x0 + 2 * x0 * k / n, -x0 + 2 * x0 * (k + 1) / n
        q = (8.3, 10.9) if k % 2 else (10.9, 8.3)
        for a in (-.7, .7):
            g.add(rp(G(a, d0, q[0]), G(a, d1, q[1]), .046, 5))
        for h in (8.3, 10.9):
            g.add(rp(G(-.7, d0, h), G(.7, d1, h), .036, 4))
    pw, p0, p1 = 7.3, 8.5, 10.7                                    # the plate for the word, on both sides, in a thick round coral frame
    for e in (-1, 1):
        nn = fw * e
        A = lambda d, h, o=0.0: at(FS + e * (.86 + o), d, y + h)
        strip4(g, [A(-pw, p0), A(pw, p0), A(pw, p1), A(-pw, p1)], tuple(nn), 'ink', lambda p, m, _, q, z0=A(0, p0).z: ('ink', clamp(.22 + .16 * (p.z - z0)), 0), ao=0)
        R_ = .11
        c = [(-pw - R_, p0 - R_), (pw + R_, p0 - R_), (pw + R_, p1 + R_), (-pw - R_, p1 + R_)]
        for (a, b), (a2, b2) in zip(c, c[1:] + c[:1]):
            g.add(bar([A(a, b, -.04), A(a2, b2, -.04)], R_ * 1.02, 10, 'rail', .46, .40, ao=0))
        for a, b in c:                                             # corners and bolts
            g.add(knob(A(a, b, -.04), .125))
        for i in range(1, 6):
            for h in (p0 - R_, p1 + R_):
                g.add(collar(A(-pw + 2 * pw * i / 6, h, -.04), rt, .128, .12, 9, 'iron2', .5, 0, .11))
        g.add(rp(A(-x0, p0 - .5, -.05), A(x0, p0 - .5, -.05), .050, 7, 'iron2'))
        for i in range(12):                                        # round lamps under it, on brackets
            d = -pw + .5 + (2 * pw - 1) * i / 11
            lamp_u(g, lp, A(d, p0 - .50, .055), nn, .155, 12, '#FFFFFF', '#FFE9B8', .7)
        for d0, d1, k in ((-7.2, -4.4, 1), (-3.2, .8, 2), (2.2, 4.1, 3), (5.0, 7.3, 4)):
            g.add(snowpath([A(lerp(d0, d1, j / 9), p1 + .19, -.04) for j in range(10)], .24, .11, tuple(fw), k + 30 * (e > 0)))
            for j in range(4):
                g.add(icicle(A(lerp(d0, d1, (j + r.uniform(.1, .9)) / 4), p1 + .06, .06), r.uniform(.14, .36), r.uniform(.018, .028)))
    for h, m in ((p0 - .20, -1), (p1 + .20, 1)):                   # shut between the two plates
        strip4(g, [G(-.84, -pw - .2, h), G(-.84, pw + .2, h), G(.84, pw + .2, h), G(.84, -pw - .2, h)], (0, 0, m), 'ink' if m < 0 else 'pack', .2 if m < 0 else .8, ao=0)
    for m in (-1, 1):
        strip4(g, [G(-.84, m * (pw + .2), p0 - .2), G(.84, m * (pw + .2), p0 - .2), G(.84, m * (pw + .2), p1 + .2), G(-.84, m * (pw + .2), p1 + .2)], tuple(rt * m), 'ink', .3, ao=0)
    return g, lp


# ================================================================ a big screen (its own directions: it looks to Blender's +Y)
def screen_u(SW, SH, SZ):
    g, lp = Geo(), Geo()
    r = random.Random(8)
    for x in (-3.2, 3.2):
        P = lambda i, t: V3((x + (-.32, -.32, .32, .32)[i % 4], (-.45, -1.35, -1.35, -.45)[i % 4], lerp(-.8, SZ + 1.6, t)))
        lattice(g, P, 9, .085, (.34, .66), .08, 1.0, cross=False)
        g.add(heap((x, -.9, -.02), 1.05, .5, 12, int(x) + 9))
    for k in range(4):
        a, b = (-2.88, -.9, 1 + 2.4 * k), (2.88, -.9, 3.4 + 2.4 * k)
        g.add(rp(a, b, .055, 6)), g.add(rp((-a[0], a[1], a[2]), (-b[0], b[1], b[2]), .055, 6))
        g.add(rp((-2.88, -.9, 1 + 2.4 * k), (2.88, -.9, 1 + 2.4 * k), .06, 6, 'iron2'))
    g.add(tone(rbox(2 * SW + .5, .40, 2 * SH + .5, .10, seg=3).move((0, -.02, SZ - SH - .25)), 'ink', .30, .30, ao=0))
    c = [(-SW - .13, SZ - SH - .13), (SW + .13, SZ - SH - .13), (SW + .13, SZ + SH + .13), (-SW - .13, SZ + SH + .13)]
    for (a, b), (a2, b2) in zip(c, c[1:] + c[:1]):                 # a round coral frame before the picture
        g.add(bar([(a, .20, b), (a2, .20, b2)], .085, 9, 'rail', .46, .40, ao=0))
    for a, b in c:
        g.add(knob((a, .20, b), .10))
    for x in range(-4, 5, 2):                                      # ribs on its back
        g.add(box(.12, .14, 2 * SH + .3, (x, -.28, SZ - SH - .15), .03, 1, 'iron2', .36, .3, ao=0))
    for m in (-1, 1):                                              # loudspeakers beside it
        for k in range(4):
            g.add(box(.62, .55, .58, (m * (SW + .72), -.02, SZ + .85 - .64 * k), .06, 1, 'tar', .34, .3, ao=0))
            for u in (-.13, .13):
                g.add(tone(X.aim(lathe([(.115, 0), (.105, .02), (.06, -.02), (0, .0)], 10), V3((m * (SW + .72) + u, .262, SZ + 1.14 - .64 * k)), X.frame(V3((0, 1, 0)), (0, 0, 1))), 'iron2', .5, .3, ao=0))
        g.add(rp((m * (SW + .2), -.05, SZ + 1.52), (m * (SW + 1.0), -.05, SZ + 1.52), .05, 6, 'iron2'))
        g.add(rp((m * (SW + .2), -.05, SZ - 1.0), (m * (SW + .75), -.05, SZ - 1.0), .05, 6, 'iron2'))
    C3_ = [L('#2A3BE0'), L('#7A2FF0'), L('#FF4FA0'), L('#FF9A3C')]
    N_ = 12
    q = Geo()
    X_ = lambda t, z: clamp(-SW + 2 * SW * t + .55 * z, -SW, SW)
    for i in range(N_):                                            # the slanting beams of colour, as in High
        a, b = i / N_, (i + 1) / N_
        P = [(X_(a, -1), -1), (X_(b, -1), -1), (X_(b, 1), 1), (X_(a, 1), 1)]
        if i == 0:
            P[3] = (-SW, 1)
        if i == N_ - 1:
            P[1] = (SW, -1)
        q.poly([q.v((px, .245, SZ + SH * pz), (0, 1, 0)) for px, pz in P])
    lights(lp, face_out(q), lambda p, n: (lambda u: C3_[int(u)] + (C3_[min(3, int(u) + 1)] - C3_[int(u)]) * (u - int(u)))(clamp((p.x + SW) / (2 * SW), 0, .999) * 3) * (.55 + .35 * abs(math.sin(p.x * 2.1 + p.z * .8))))
    zt = SZ + SH + .24
    for a, b, k in ((-4.7, -1.9, 1), (-.9, 1.6, 2), (2.5, 4.6, 3)):
        g.add(snowpath([(lerp(a, b, j / 9), .0, zt) for j in range(10)], .46, .17, (0, 1, 0), k + 60, 7))
        for j in range(4):
            g.add(icicle((lerp(a, b, (j + r.uniform(.1, .9)) / 4), .19, zt - .06), r.uniform(.15, .42), r.uniform(.020, .032)))
    return g, lp


# ================================================================ the podium
def podium_u(STUMPS):
    g, lp = Geo(), Geo()
    r = random.Random(14)
    for x, h, r_, c in STUMPS:
        w, dp = r_ * 2.02, r_ * 1.86
        g.add(rbox(w, dp, h, .11, seg=4, skip='b').move((x, 0, 0)).look('pack', ao=.25, fn=lambda p, n, _, q, h=h: ('pack', clamp(.42 + .45 * n.z + .12 * p.z / h), 0)))
        for z in (.10, h - .22):                                   # two steel bands with rolled edges and bolts
            K = []
            for sx, sy, t0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)):
                for j in range(4):
                    t = t0 + pi / 2 * j / 3
                    K.append((sx * (w / 2 - .11), sy * (dp / 2 - .11), math.cos(t), math.sin(t)))
            rows = [[(x + a + ca * o, d + sa * o, z + u) for a, d, ca, sa in K] for u, o in ((-.012, .112), (.0, .130), (.09, .130), (.102, .112))]
            g.add(tone(skin(rows, closed=True, out=lambda p, x=x: (p[0] - x, p[1], 0)), 'zinc', .44, .30, ao=0))
            for a in (-.36, .36):
                g.add(disc((x + a * w, -dp / 2 - .016, z + .045), (0, -1, 0), .030, .020, 7, 'iron2', .5, .3, ao=0))
        dz, hh, m = h * .5 - .02, min(.17, h * .16), .33           # the light in the medal's colour, in a frame
        P = [(-w * m, -hh), (w * m, -hh), (w * m + .10, 0), (w * m, hh), (-w * m, hh), (-w * m - .10, 0)]
        q = Geo()
        q.poly([q.v((x + a, -dp / 2 - .012, dz + b), (0, -1, 0)) for a, b in P])
        lights(lp, face_out(q), c)
        for (a, b), (a2, b2) in zip(P, P[1:] + P[:1]):
            g.add(bar([(x + a, -dp / 2 - .008, dz + b), (x + a2, -dp / 2 - .008, dz + b2)], .026, 6, 'zinc', .5, .3, ao=0))
        for k in range(5):                                         # loose snow round its foot
            t = r.uniform(0, tau)
            g.add(heap((x + math.cos(t) * w * .52, abs(math.sin(t)) * dp * .52, -.02), r.uniform(.12, .22), r.uniform(.10, .18), 9, k + int(h * 100)))
    A, N_ = 4.7, 44                                                # the arch of light behind them
    arc = lambda i, r_, y=0.0: V3((-math.cos(pi * i / N_) * r_, 1.75 + y, math.sin(pi * i / N_) * r_ * .98 - .1))
    g.add(bar([arc(i, A) for i in range(N_ + 1)], .085, 8, 'iron2', .44, .34, ao=0))
    for y in (.0, .5):
        g.add(bar([arc(i, A + .55, y) for i in range(N_ + 1)], .055, 7, 'iron2', .44, .34, ao=0))
    for i in range(0, N_, 2):
        g.add(rp(arc(i, A), arc(i + 1, A + .55, 0), .028, 4)), g.add(rp(arc(i + 1, A + .55, 0), arc(i + 2, A), .028, 4))
        g.add(rp(arc(i, A), arc(i + 1, A + .55, .5), .028, 4)), g.add(rp(arc(i, A + .55, 0), arc(i + 2, A + .55, .5), .024, 4))
    for i in (0, 11, 22, 33, 44):
        g.add(collar(arc(i, A), arc(min(N_, i + 1), A) - arc(max(0, i - 1), A), .125, .16, 9, 'zinc', .46, 0, .085))
    q = skin([[arc(i, A + a, y) for a, y in ((-.20, -.04), (-.20, -.12), (-.13, -.17), (-.02, -.17), (.05, -.12), (.05, -.04), (-.20, -.04))] for i in range(N_ + 1)], out=lambda p: (0, -1, 0))
    lights(lp, q, lambda p, m, a=L('#E6F6FF'), b=L('#8FD0FF'): b if abs(m.y) < .6 else a)
    for m in (-1, 1):
        g.add(heap((m * (A + .25), 1.95, -.06), .55, .50, 12, 5 + m)), g.add(heap((m * (A - .35), 1.75, -.06), .38, .30, 11, 9 + m))
    g.add(snowpath([arc(i, A + .60, .25) for i in range(17, 28)], .66, .13, (0, 1, 0), 2, 7))
    for i in (18, 20, 23, 25, 26):
        g.add(icicle(arc(i, A + .52, -.03), r.uniform(.12, .30), r.uniform(.018, .028)))
    return g, lp
