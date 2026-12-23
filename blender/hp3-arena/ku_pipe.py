"""ULTRA: the pipe itself. The surface he rides on is the one of kit.py (its corners lie 1 cm in the snow, here every step is finer, so it is nearer to the true circle);
new are the cuts of the machine as real grooves (they go INTO the snow), the ice edge with frozen drops, crusts at the foot of the walls, a roll of snow and a low net on the deck.
Every piece begins and ends with the very same cross-section as High's, so any two pieces fit together."""
from ku_lib import *
import kit_lib

FLAT, R_, H_ = PI['flat'], PI['R'], PI['H']
PX, R0, BAND, PL, LAP = CO.PX, .11, .18, 10.0, .02
VB, V0, VC = kit_lib.V_BOT, kit_lib.V_NONE, kit_lib.V_CUT
SNOW, HOLLOW, BLUE, BLUED = L('#E9F1FC'), L('#CBD9F2'), L('#2E9BFF'), L('#1D66E6')
_r = np.random.default_rng(5)                                      # the same cuts as in the picture (kit_lib.cut_picture)
_g = 1 + _r.uniform(-.10, .10, kit_lib.CUTS)
CUT = np.cumsum(_g) / _g.sum() * 2.5


def shade(d, a, blue):
    k = .5 + .5 * math.sin(d * .9 + 1.7 * math.sin(a * tau / 10)) * math.cos(a * tau / 10 + d * .4)
    return SNOW * (1 - .22 * k) + HOLLOW * .22 * k if not blue else BLUED + (BLUE - BLUED) * (blue - .7) / .3


def corner(i):                                                     # High's cross-section: ten steps
    t = pi / 2 * i / 10
    r = R_ + (.010 if 0 < i < 10 else 0)
    return (FLAT + r * math.sin(t), R_ - r * math.cos(t)) if i else (FLAT, 0.0)


def arcs(n):
    """the round of the wall in n steps: dict(d, h fine; dc, hc on High's straight pieces; normal; place in the picture; how deep the cuts are)"""
    out = []
    for i in range(1, n + 1):
        x = 10 * i / n
        t = pi / 2 * i / n
        k = min(9, int(x + 1e-9))
        (d0, h0), (d1, h1) = corner(k), corner(k + 1)
        u = x - k
        r = R_ + (.0012 if i < n else 0)
        v = lerp((V0, .50, .36, VC)[min(3, k)], (V0, .50, .36, VC)[min(3, k + 1)], u)
        out.append(dict(d=FLAT + r * math.sin(t), h=R_ - r * math.cos(t), dc=lerp(d0, d1, u), hc=lerp(h0, h1, u), nd=-math.sin(t), nh=math.cos(t), blue=0, v=v, k=clamp((.40 - v) / .26)))
    return out


def col_(d, h, nd, nh, blue, v, k=0, wob=0):
    return dict(d=d, h=h, dc=d, hc=h, nd=nd, nh=nh, blue=blue, v=v, k=k, wob=wob)


def grid(cols, rows, sd, at, colour, flip=False):
    """one sheet of snow for one side; at(c, sd, a) -> (d, a, h), normal in course directions"""
    V, N, C, U, F = [], [], [], [], []
    for a in rows:
        for c in cols:
            p, n = at(c, sd, a)
            V.append((-p[0], -p[1], p[2])), N.append(V3((-n[0], -n[1], n[2])).normalized())
            C.append(colour(c, p[0], a)), U.append(((a / 10.0), c['v'][sd > 0]) if isinstance(c['v'], tuple) else (a / 2.5, c['v']))
    m = len(cols)
    for j in range(len(rows) - 1):
        for i in range(m - 1):
            q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                A = np.cross(np.array(V[t[1]]) - V[t[0]], np.array(V[t[2]]) - V[t[0]])
                if np.linalg.norm(A) > 1e-7:
                    F.append(t if A @ np.array(N[t[0]] + N[t[1]] + N[t[2]]) > 0 else (t[0], t[2], t[1]))
    return V, N, F, C, U


def sheets(name, L_):
    V, N, F, C, U = [], [], [], [], []
    for v, n, f, c, u in L_:
        k = len(V)
        V += v; N += n; C += c; U += u; F += [tuple(i + k for i in t) for t in f]
    return mesh(name, V, N, F, C, U, mats=('M_ToySnow',))


BOT = [col_(0, 0, 0, 1, 0, VB), col_(FLAT, 0, 0, 1, 0, VB)]
LIP = lambda n: [col_(PX, H_ - BAND, -1, 0, .7, V0), col_(PX, H_, -1, 0, 1, V0)] + [col_(PX + R0 * (1 - math.cos(a)), H_ + R0 * math.sin(a), -math.cos(a), math.sin(a), 1, V0) for a in [pi / 2 * i / n for i in range(1, n + 1)]] + [col_(PX + .19, H_ + R0, 0, 1, 1, V0)]
DECKC = [col_(PX + .19, H_ + R0, 0, 1, 0, V0), col_(PX + .8, H_ + R0 - .002, 0, 1, 0, V0, wob=1), col_(PX + 1.6, H_ + R0 - .006, 0, 1, 0, V0, wob=1), col_(PX + 2.4, H_ + R0 - .01, 0, 1, 0, V0), col_(PX + 2.95, H_ - .22, .35, .94, 0, V0)]


def straight(ends=True):
    def at(c, sd, a, dep=0.0, tilt=0.0):
        e = not (.2 < a < PL - .2)
        d, h = (c['dc'], c['hc']) if e else (c['d'], c['h'])
        if c.get('wob') and not e:
            h += .022 * math.sin(a * tau / 5 + d * 3.1 + sd) * math.sin(pi * a / PL)
        d, h = d - c['nd'] * dep, h - c['nh'] * dep                # into the snow
        n = V3((sd * c['nd'], S * c['nh'] + tilt, c['nh']))
        return (sd * d, a, h - S * a), n
    return at


def tile(l):
    """10 m of pipe: l = 0 with real cuts, 1 without"""
    at, G = straight(), []
    c_ = lambda c, d, a: shade(d, a, c['blue'])
    ARC = arcs(15)
    ends = [0, .25, 5, PL - .25, PL, PL + LAP]
    top = [col_(PX, H_ - BAND - .10, -1, 0, 0, VC, 1), col_(PX, H_ - BAND, -1, 0, 0, VC, 0)]
    wall = [ARC[-1]] + top
    first = next(i for i, c in enumerate(ARC) if c['k'] > 0)       # up to here there are no cuts
    for sd in (-1, 1):
        G.append(grid(BOT, ends, sd, at, c_))
        G.append(grid([col_(FLAT, 0, 0, 1, 0, V0)] + (ARC[:first] if l == 0 else ARC + top), ends, sd, at, c_))
        G.append(grid(LIP(4 if l == 0 else 2), ends, sd, at, c_))
        G.append(grid(DECKC, [0, .25, 1.6, 3.3, 5, 6.7, 8.4, PL - .25, PL, PL + LAP] if l == 0 else ends, sd, at, c_))
        if l == 0:
            rows = [(0, 0, 0), (.25, 0, 0)]
            for q in range(4):
                for x in CUT:
                    a = x + 2.5 * q
                    if .42 < a < PL - .42:
                        rows += [(a - .050, 0, 0), (a, .017, 0), (a + .050, 0, 0)]
            rows += [(PL - .25, 0, 0), (PL, 0, 0), (PL + LAP, 0, 0)]
            K_ = {round(a, 5): d for a, d, _ in rows}
            cols = [ARC[first - 1]] + ARC[first:] + top

            def groove(c, s, a):
                i = K_[round(a, 5)]
                return at(c, s, a, i * c['k'])
            g = list(grid(cols, [r[0] for r in rows], sd, groove, lambda c, d, a: shade(d, a, 0) * (1 - (.13 if K_[round(a, 5)] else 0) * c['k'])))
            m = len(cols)                                          # the normals of the cuts: their two flanks
            for j, (a, dep, _) in enumerate(rows):
                nx = rows[j + 1][1] if j + 1 < len(rows) else 0
                pv = rows[j - 1][1] if j else 0
                if not dep and (nx or pv):
                    for i, c in enumerate(cols):
                        n = g[1][j * m + i]
                        g[1][j * m + i] = (n + V3((0, -1 if nx else 1, 0)) * .30 * c['k']).normalized()
            G.append(tuple(g))
    return sheets('tmp', G)


def things(l):
    """what lies and stands on 10 m of pipe, both sides"""
    g = Geo()
    r = random.Random(77)
    ice = lambda p, m, _, d: ('lip', clamp(.34 + .42 * m.z + .20 * abs(m.y)), 0)
    for sd in (-1, 1):
        if l == 0:                                                 # frozen drops under the ice edge, flat on the wall
            a = .1
            while a < PL - .22:
                w, h = r.uniform(.09, .24), r.uniform(.05, .24)
                q = Geo()
                x = PX + .002
                P = [(a, H_ - BAND + .03, 0), (a + w, H_ - BAND + .03, 0), (a + w * r.uniform(.5, .62), H_ - BAND - h, 0), (a + w * .5, H_ - BAND + .02, .014), (a + w * .52, H_ - BAND - h * .45, .013)]
                v = [q.v((sd * (x - o), y, z), (-sd, (y - a - w / 2) / w * 1.2, .1)) for y, z, o in P]
                for t in ((0, 3, 4), (0, 4, 2), (3, 1, 4), (1, 2, 4)):
                    q.tri(*(v[i] for i in t))
                g.add(q.look('lip', ao=0, fn=ice))
                a += w + r.choice((.02, .05, .16, .30))
            for i in range(30):                                    # crusts and crumbs at the foot of the wall and on the deck
                t = math.radians(r.uniform(4, 30))
                on = i % 4 == 0
                p = V3((sd * (PX + r.uniform(.35, 2.2)), r.uniform(.3, PL - .3), H_ + R0 - .005)) if on else V3((sd * (FLAT + R_ * math.sin(t)), r.uniform(.3, PL - .3), R_ - R_ * math.cos(t)))
                k = r.uniform(.03, .075) * (1.5 if on else 1)
                n = r.choice((4, 5))
                b = lathe([(k * .9, -k * .3), (k, k * .25), (k * .55, k * .85), (0, k * .95)], n, r.uniform(0, 1.5))
                b.V = [V3((v.x * r.uniform(.8, 1.25), v.y * r.uniform(.8, 1.25), v.z)) for v in b.V]
                g.add(b.move(p).look('pack', ao=0, fn=lambda q, m, _, d: ('pack', clamp(.34 + .62 * m.z), 0)))
        n = 10 if l == 0 else 4                                    # a roll of snow along the net
        rows = []
        for i in range(n + 1):
            a = PL * i / n
            f = 1 + .30 * math.sin(a * 2.1 + sd) * math.sin(pi * i / n) + .18 * math.sin(a * 5.3)* math.sin(pi * i / n)
            rows.append([(sd * (PX + 1.92 + x * .40 * f), a, H_ + R0 - .03 + z * .17 * f) for x, z in ((-1, 0), (-.62, .72), (0, 1), (.62, .72), (1, 0))][::1 if l == 0 else 2])
        g.add(skin(rows, out=lambda p: (0, 0, 1)).look('pack', ao=0, fn=lambda p, m, _, d: ('pack', clamp(.30 + .60 * m.z), 0)))
        x, z0 = sd * (PX + 1.95), H_ + R0
        for i in range(4):                                         # the net: posts with round heads, two ropes, the meshes
            a0, a1 = PL * i / 4, PL * (i + 1) / 4
            a = a0 + 1.25
            g.add(bar([(x, a, z0 - .1), (x, a, z0 + 1.05)], .030 if l == 0 else .036, 6 if l == 0 else 3, 'rail', .44, .3, dome=False, ao=0))
            if l == 0:
                g.add(lathe([(.030, 0), (.062, .035), (.050, .10), (0, .125)], 7).move((x, a, z0 + 1.03)).look('white', ao=0, fn=lambda p, m, _, d: ('white', clamp(.45 + .45 * m.z), 0)))
            b0, b1 = a - 2.5 if i else 0.0, a
            for b0, b1 in ([(0.0, 1.25)] if i == 0 else [(a - 2.5, a)]) + ([(a, PL)] if i == 3 else []):
                sag = lambda u: .10 * math.sin(pi * ((u - 1.25) % 2.5) / 2.5)
                for z in (.18, .88):
                    k = max(1, round((b1 - b0) / (.63 if l == 0 else 1.25)))
                    g.add(tube([V3((x, lerp(b0, b1, j / k), z0 + z - sag(lerp(b0, b1, j / k)))) for j in range(k + 1)], .014, 3, dome=False).look('rail', ao=0, fn=lambda p, m, _, d: ('rail', clamp(.42 + .4 * m.z), 0)))
                st = .3125 if l == 0 else .625
                m = round((b1 - b0) / st)
                for j in range(m):
                    for up in (0, 1):
                        ya, yb = b0 + st * j, b0 + st * (j + 1)
                        za, zb = ((.18, .88) if up else (.88, .18)) if (j % 2) else ((.18, .53) if up else (.88, .53))
                        za, zb = (.18, .88) if up else (.88, .18)
                        A, B = V3((x, ya, z0 + za - sag(ya))), V3((x, yb, z0 + zb - sag(yb)))
                        e = (B - A).normalized()
                        o = V3((0, -e.z, e.y)) * (.009 if l == 0 else .013)
                        for f in (-1, 1):
                            q = Geo()
                            q.poly([q.v(p, (f, 0, .4)) for p in (A - o, A + o, B + o, B - o)])
                            g.add(q.look('rail', h=.62, ao=0))
    return g


def pipe_u(l):
    T.RAMPS['lip'] = ('#CFE9FF', '#5AB4FF', '#2E9BFF', '#1D66E6')
    T.LAB['lip'] = [T.oklab(T.s2l(T.hexrgb(h))) for h in T.RAMPS['lip']]
    return merge('tmp', [tile(l), solid('tmp2', course(things(l), S))])


# ================================================================ where the walls grow, and where they end
s0, s1 = PI['s0'], PI['full']
inside = lambda s: min(max(s, s0 + 1e-3), PI['s1'] - 1e-3)


def pipe_in_u():
    LEN = s1 - s0
    cols = [col_(FLAT, 0, 0, 1, 0, V0)] + arcs(20) + [col_(PX, H_ - BAND, -1, 0, 0, VC)]

    def raw(c, s, coarse):
        g, hw = CO.grow(inside(s)), CO.hw(inside(s))
        d, h = (c['dc'], c['hc']) if coarse else (c['d'], c['h'])
        return min(d, PX) * hw / PX + max(0, d - PX), CO.y(s) + (g * h if d <= PX else g * H_ + (h - H_) * T.sstep(0, .25, g)), g

    def at(c, sd, a):
        s = s0 + a
        coarse = a > LEN - .2 or a < .05
        (d, h, g), a0, a1 = raw(c, s, coarse), max(s0, s - .4), min(s1, s + .4)
        g = max(.02, g)
        q = math.hypot(g * c['nd'], c['nh'])
        nd, nh = g * c['nd'] / q, c['nh'] / q
        fall = -(raw(c, a1, 0)[1] - raw(c, a0, 0)[1]) / (a1 - a0) if c['nh'] > .05 else 0
        return (sd * d, a, h - CO.y(s0)), V3((sd * nd, max(-.9, min(.9, fall)) * nh, max(nh, .02)))

    def colour(c, d, a):
        k = T.sstep(.05, .45, CO.grow(inside(s0 + a)))
        return shade(d, a, 0) * (1 - k) + shade(d, a, c['blue']) * k
    rows = [0, .5, 1, 1.6, 2.3, 3.1, 4, 4.8, 5.5, 6.2, 7, 7.8, 8.51, 9.1, 9.7, 10.4, 11.2, 12.2, 13.2, 14.2, 15.2, 16.3, 17.4, 18.5, 19.6, 20.8, LEN - .25, LEN, LEN + LAP]
    G = []
    dk = [{**c, 'wob': 0} for c in DECKC]
    for sd in (-1, 1):
        for cc in (BOT, cols, LIP(4), dk):
            v, n, f, c, u = grid(cc, rows, sd, at, colour)
            G.append((v, n, f, c, [((a_[0] * 2.5 - LEN) / 2.5, a_[1]) if not isinstance(cc[0]['v'], tuple) else ((a_[0] * 10 - LEN) / 10, a_[1]) for a_ in u]))
    o = sheets('tmp', G)
    g = Geo()                                                      # crumbs, thicker where the wall begins
    r = random.Random(9)
    for i in range(90):
        a, t, sd = r.uniform(3, LEN - .5), math.radians(r.uniform(3, 30)), r.choice((-1, 1))
        c = col_(FLAT + R_ * math.sin(t), R_ - R_ * math.cos(t), -math.sin(t), math.cos(t), 0, 0)
        (d, _, h), _n = at(c, sd, a)
        k = r.uniform(.03, .08)
        g.add(lathe([(k * .9, -k * .3), (k, k * .25), (k * .55, k * .85), (0, k * .95)], r.choice((4, 5)), r.uniform(0, 1.5)).move((d, a, h)).look('pack', ao=0, fn=lambda q, m, _, e: ('pack', clamp(.34 + .62 * m.z), 0)))
    return merge('tmp', [o, solid('tmp2', course(g))])


def pipe_out_u():
    yo = CO.y(PI['s1'] - .01)
    cols = [col_(FLAT, 0, 0, 1, 0, V0)] + arcs(20) + [col_(PX, H_ - BAND, -1, 0, 0, VC)]
    far = [{**c, 'wob': 0} for c in DECKC[:3]] + [col_(d, H_ + u, 0, 1, 0, V0) for d, u in ((PX + 2.4, .10), (12.0, .07), (13.0, .06), (15, .18), (17, .3), (19.5, .5), (22, .7), (25, .97), (28, 1.2), (31, 1.12), (34, 1.0))]

    def h_(c, sd, a):
        if a <= 0:
            return c['hc'] - S * a
        out = max(0, c['d'] - PX)
        run = 8.0 + 1.1 * math.sin(sd * 2 + c['d'] * .5) * min(1, out / 5) + out * .12
        k = 1 - T.sstep(-.12, 1, a / run)
        return CO.y(PI['s1'] + a) - yo + (.16 + .03 * out) * min(1, out) * (1 - k) - .30 * T.sstep(.86, 1, a / run) * min(1, out / 2 + .1) + k / (1 - T.sstep(-.12, 1, 0)) * (c['hc'] if a < .02 else c['h'])

    def at(c, sd, a):
        if a < .01:
            return (sd * c['dc'], a, c['hc']), V3((sd * c['nd'], S * c['nh'], c['nh']))
        fall = -(h_(c, sd, a + .3) - h_(c, sd, a - .3)) / .6
        q = max(c['nh'], .15)
        return (sd * c['d'], a, h_(c, sd, a)), V3((sd * c['nd'], fall * q, q))

    def colour(c, d, a):
        k = 1 - T.sstep(1.5, 6.5, a)
        return shade(d, a, 0) * (1 - k) + shade(d, a, c['blue']) * k
    rows = [0, .25, .7, 1.2, 1.9, 2.6, 3.3, 4, 4.7, 5.4, 6.1, 6.8, 7.6, 8.4, 9.4, 10.5, 11.6, 12.6]
    o = sheets('tmp', [grid(cc, rows, sd, at, colour) for sd in (-1, 1) for cc in (BOT, cols, LIP(4), far)])
    g = Geo()                                                      # lumps the machine left where the walls run out
    r = random.Random(21)
    for i in range(70):
        sd = r.choice((-1, 1))
        d, a = r.uniform(5.5, 12), r.uniform(4.5, 9.5)
        c = col_(d, 0, 0, 1, 0, 0)
        if d < PX:
            t = math.asin(clamp((d - FLAT) / R_))
            c = col_(d, R_ - R_ * math.cos(t), -math.sin(t), math.cos(t), 0, 0)
        else:
            c = col_(d, H_ + R0, 0, 1, 0, 0)
        k = r.uniform(.04, .16) * (.5 if d < 7.5 else 1)
        g.add(lathe([(k * .95, -k * .4), (k, k * .2), (k * .62, k * .7), (0, k * .85)], r.choice((5, 6)), r.uniform(0, 1.5)).move((sd * d, a, h_(c, sd, a))).look('pack', ao=0, fn=lambda q, m, _, e: ('pack', clamp(.34 + .62 * m.z), 0)))
    return merge('tmp', [o, solid('tmp2', course(g))])


def track_u(qa, ya, qb, yb, w):
    """an old cut of a board from wall to wall: a groove with a pressed bottom and a raised, broken edge. It lies on the true round"""
    AM = FLAT + R_ * pi / 2 + (H_ - BAND - R_)

    def on(q, up):
        sd, q = (1 if q >= 0 else -1), min(abs(q), AM)
        if q <= FLAT:
            d, h, nd, nh = q, 0, 0, 1
        elif q <= FLAT + R_ * pi / 2:
            t = (q - FLAT) / R_
            d, h, nd, nh = FLAT + R_ * math.sin(t), R_ - R_ * math.cos(t), -math.sin(t), math.cos(t)
        else:
            d, h, nd, nh = PX, R_ + q - FLAT - R_ * pi / 2, -1, 0
        return V3((sd * (d + nd * up), 0, h + nh * up)), V3((sd * nd, 0, nh))
    f = lambda t: (lerp(qa, qb, t * .85 + .15 * (.5 - .5 * math.cos(pi * t))), lerp(ya, yb, t - .10 * math.sin(tau * t)))
    r = random.Random(int(abs(ya) * 10))
    n = 44
    V, N, C, F = [], [], [], []
    A_, B_, W_ = L('#B4C3F0'), L('#C9D5F6'), L('#FFFFFF')
    for i in range(n + 1):
        t = i / n
        q, y = f(t)
        (q0, y0), (q1, y1) = f(max(0, t - .01)), f(min(1, t + .01))
        e = V3((-(y1 - y0), q1 - q0, 0)).normalized()
        e = -e if e.y < 0 else e
        k = max(.10, math.sin(pi * t)) ** .35
        rough = r.uniform(.6, 1.5)
        for o, up, tl, c in ((-.62, .012, -.5, W_ * .97), (-.42, .013, .3, A_), (.12, .013, 0, B_), (.38, .030 * rough * k + .010, -.7, W_), (.66 + .10 * (rough - 1), .012, .8, W_ * .98)):
            p, m = on(q + e.x * o * w * k, up)
            a = y + e.y * o * w * k
            m = V3((m.x + e.x * tl * .4 * m.z, e.y * tl * .5, m.z))
            V.append((-p.x, -a, p.z - S * a)), N.append(V3((-m.x, -(m.y + S * m.z), m.z)).normalized()), C.append(c)
    for i in range(n):
        for j in range(4):
            a = i * 5 + j
            for t in ((a, a + 1, a + 6), (a, a + 6, a + 5)):
                A = np.cross(np.array(V[t[1]]) - V[t[0]], np.array(V[t[2]]) - V[t[0]])
                if np.linalg.norm(A) > 1e-8:
                    F.append(t if A @ np.array(N[t[0]] + N[t[1]] + N[t[2]]) > 0 else (t[0], t[2], t[1]))
    return mesh('tmp', V, N, F, C, [(.1, V0)] * len(V), mats=('M_ToySnow',)), AM
