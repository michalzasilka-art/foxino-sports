"""the arena of the tennis centre court: a bowl round the court, all of it swept along one line (the foot of the purple wall), so no part can miss another.
Sizes: Coder 3's SIZES.md, version 1. Wall straight at x +-6.2, half circles of 6.2 m round (0, +-5.8) at both ends. A place on a half circle is named by its angle: 0 = the far point, 90 = where the straight side begins."""
from tn_lib import *

HALF_L, HALF_W, SINGLE, SERVICE, LINE = 8.6, 4.0, 3.0, 4.6, .08     # outer edges of the lines
A, C0, R = 6.2, 5.8, 6.2
WALL, ROW0, RISE, DEEP, ROWS, IN = 1.1, .90, .48, .80, 9, .36       # wall height; first floor, step up, depth, how many, distance from the wall
BH, BF = .33, .34                                                   # bench: height, where its front begins
RIM = ROW0 + (ROWS - 1) * RISE
BACK = IN + ROWS * DEEP
AISLE = .95
TERR = RIM + BH + .06                                               # floor of the deck behind the far rail
ORANGE = 3                                                          # the orange row
FULL = R * math.pi + 2 * C0                                         # half way round, from behind Rob to behind Foxino
WING = 48                                                           # so far round the near end the side stands go; the rest is Stand_Near


class St:                                                       # one place on the line: a point and the way outwards
    def __init__(s, x, y, nx, ny, w, far=0.0):                  # w = metres along its own piece, far = metres along the wall from the point behind Rob
        L = math.hypot(nx, ny)
        s.p, s.n, s.w, s.far = V3((x, y, 0)), V3((nx / L, ny / L, 0)), w, far

    def at(s, o, z):
        return s.p + s.n * o + Z * z


def bend(sign, a0, a1, step, aisles=()):
    """a piece of a half circle from angle a0 to a1 (degrees, minus = his left); sign 1 = Rob's end, -1 = Foxino's: [(stations, is it stairs)]. Stairs have parallel sides"""
    h = math.asin(AISLE / 2 / R)
    r = math.radians
    cuts = []
    t = r(a0)
    for q in [r(v) for v in aisles]:
        cuts += [(t, q - h, 0), (q - h, q + h, q)]
        t = q + h
    cuts.append((t, r(a1), 0))
    cuts = [c for c in cuts if c[1] - c[0] > 1e-4]
    out = []
    for k, (t0, t1, q) in enumerate(cuts):
        L = []
        n = 1 if q else max(1, round((t1 - t0) * R / step))
        for i in range(n + 1):
            t = t0 + (t1 - t0) * i / n
            d = q or t
            if not q and i == 0 and k and cuts[k - 1][2]:
                d = cuts[k - 1][2]
            if not q and i == n and k < len(cuts) - 1 and cuts[k + 1][2]:
                d = cuts[k + 1][2]
            L.append(St(R * math.sin(t), sign * (C0 + R * math.cos(t)), math.sin(d), sign * math.cos(d), R * t, R * abs(t) if sign > 0 else FULL - R * abs(t)))
        out.append((L, 1 if q else 0))
    return out


def side(sx, step, aisles=(0,), y0=-C0, y1=C0):
    """a long side from Foxino's end to Rob's"""
    out, y = [], y0
    for q in list(aisles) + [None]:
        e = y1 if q is None else q - AISLE / 2
        n = max(1, round((e - y) / step))
        out.append(([St(sx * A, y + (e - y) * i / n, sx, 0, y + (e - y) * i / n, R * math.pi / 2 + C0 - y - (e - y) * i / n) for i in range(n + 1)], 0))
        if q is not None:
            y = q + AISLE / 2
            out.append(([St(sx * A, e, sx, 0, e), St(sx * A, y, sx, 0, y)], 1))
    return out


def flat(blocks):
    out = []
    for L, _ in blocks:
        out += L if not out else L[1:]
    return out


def band(b, st, prof, co, hint, m='T', hard=False):
    """a profile [(outwards, up), ...] swept along the stations; co = colour per profile point or f(station, j); hint = roughly where its front looks (outwards, up).
    hard = every strip has its own normals; else the profile shades round"""
    P = [[prof(q, j) if callable(prof) else prof[j] for j in range(len(prof(q, None)) if callable(prof) else len(prof))] for q in st]
    k = len(P[0])
    f = co if callable(co) else (lambda q, j: co[j])
    dr = []
    for r in P:
        d = [(r[j + 1][1] - r[j][1], -(r[j + 1][0] - r[j][0])) for j in range(k - 1)]
        dr.append([(x / (math.hypot(x, y) + 1e-9), y / (math.hypot(x, y) + 1e-9)) for x, y in d])
    s = sum(d[0] * hint[0] + d[1] * hint[1] for d in dr[0])
    s = 1 if s > 0 else -1
    N = lambda q, d: (q.n * d[0] + Z * d[1]) * s
    if hard:
        for j in range(k - 1):
            for i in range(len(st) - 1):
                a, c = st[i], st[i + 1]
                b.quad([a.at(*P[i][j]), c.at(*P[i + 1][j]), c.at(*P[i + 1][j + 1]), a.at(*P[i][j + 1])], [f(a, j), f(c, j), f(c, j + 1), f(a, j + 1)], N(a, dr[i][j]) + N(c, dr[i + 1][j]), m,
                       [N(a, dr[i][j]), N(c, dr[i + 1][j]), N(c, dr[i + 1][j]), N(a, dr[i][j])])
        return b
    nn = []
    for d in dr:
        r = [d[0]] + [(d[j - 1][0] + d[j][0], d[j - 1][1] + d[j][1]) for j in range(1, k - 1)] + [d[-1]]
        nn.append(r)
    for i in range(len(st) - 1):
        a, c = st[i], st[i + 1]
        for j in range(k - 1):
            b.quad([a.at(*P[i][j]), c.at(*P[i + 1][j]), c.at(*P[i + 1][j + 1]), a.at(*P[i][j + 1])], [f(a, j), f(c, j), f(c, j + 1), f(a, j + 1)], N(a, dr[i][j]) + N(c, dr[i + 1][j]), m,
                   [N(a, nn[i][j]), N(c, nn[i + 1][j]), N(c, nn[i + 1][j + 1]), N(a, nn[i][j + 1])])
    return b


def close_end(b, s, poly, co, way):
    """the cut face of a swept body at a station"""
    f = co if callable(co) else (lambda j: co)
    P = [s.at(*q) for q in poly]
    c = sum(P, V3()) / len(P)
    for i in range(1, len(P) - 1):
        b.tri([P[0], P[i], P[i + 1]], [f(0), f(i), f(i + 1)], way)
    del c
    return b


# ------------------------------------------------------------------ the wall: purple, with two wide ribbons laid INTO it (never on top of it)
def keys(x, K):
    """a soft line through (place, value) points"""
    if x <= K[0][0] or x >= K[-1][0]:
        return K[0][1] if x <= K[0][0] else K[-1][1]
    i = next(i for i in range(len(K) - 1) if x <= K[i + 1][0])
    return K[i][1] + (K[i + 1][1] - K[i][1]) * sst(K[i][0], K[i + 1][0], x)


def ribbons(d):
    """heights (from, to) of the orange and of the lilac ribbon at d metres along the wall from the point behind Rob: two waves that run once round the court; behind Rob it stays plain violet"""
    z0, H = .13, WALL - .13 - .14
    c = keys(d, [(1.9, .0), (7.6, .60), (14.6, .10), (21.8, .62), (28.4, .0)])
    w = keys(d, [(1.9, .0), (5.4, .31), (10.8, .20), (14.6, .30), (18.4, .20), (22.4, .32), (28.4, .0)])
    lo2, w2 = c * .40, max(0, c - .08) * .42 * min(1, w / .15)
    lo1 = max(c, lo2 + w2 + min(.07, w * .4))
    f = lambda v: z0 + H * min(1, v)
    return (f(lo1), f(lo1 + w)), (f(lo2), f(lo2 + w2))


LEAN = .07
FOOT = -.05                                                         # the wall begins in the ground


def wall(b, st, l=0):
    zt = WALL - .11
    o = lambda z: LEAN * z / zt
    pur = lambda z: mix('wall_d', 'wall', sst(-.1, .7, z)) if z < .7 else mix('wall', 'wall_l', .45 * sst(.7, zt, z))
    zk = (FOOT, .09, .13)
    for i in range(len(st) - 1):
        a, c = st[i], st[i + 1]
        ra, rc = ribbons(a.far), ribbons(c.far)
        za = [*zk, ra[1][0], ra[1][1], ra[0][0], ra[0][1], zt]
        zc = [*zk, rc[1][0], rc[1][1], rc[0][0], rc[0][1], zt]
        if l == 1:
            za, zc = [FOOT, .13] + za[3:], [FOOT, .13] + zc[3:]
        za, zc = [max(za[:j + 1]) for j in range(len(za))], [max(zc[:j + 1]) for j in range(len(zc))]
        na, nc = -a.n + Z * .06, -c.n + Z * .06
        kick = 2 if l == 0 else 1
        for j in range(len(za) - 1):
            def cc(z, j=j - kick):
                if j < 0:
                    return col('ink2', .8 + .5 * clamp(z / .13))
                if j == 1:
                    return mix('vio', 'lilac', .15 + .55 * z / WALL)
                if j == 3:
                    return mix('orange_d', 'orange', clamp(.35 + z * 1.1)) if z < .6 else mix('orange', 'orange_l', clamp((z - .6) * 1.5))
                return pur(z)
            oo = (lambda z: o(z) - .035 * (1 - clamp((z - .09) / .04))) if l == 0 and j < 2 else o
            b.quad([a.at(oo(za[j]), za[j]), c.at(oo(zc[j]), zc[j]), c.at(oo(zc[j + 1]), zc[j + 1]), a.at(oo(za[j + 1]), za[j + 1])], [cc(za[j]), cc(zc[j]), cc(zc[j + 1]), cc(za[j + 1])], na + nc, 'T', [na, nc, nc, na])
    # its round top edge, pale: the crispest line round the court
    e = LEAN
    pr, cs = coping(e, zt, l)
    band(b, st, pr, cs, (-.3, 1))
    band(b, st, [pr[-1], (pr[-1][0], ROW0 - .02)], ['wall', 'wall_d'], (1, 0))
    return b


def coping(e, zt, l):
    if l == 0:
        return [(e, zt), (e - .045, zt + .012), (e - .062, zt + .06), (e - .025, zt + .105), (e + .05, zt + .12), (e + .17, zt + .11), (e + .22, zt + .05), (e + .21, zt - .08)], ['cap_d', 'cap_d', 'cap', 'cap', 'cap', 'cap', 'cap_d', 'cap_d']
    return [(e, zt), (e - .055, zt + .05), (e + .02, zt + .115), (e + .19, zt + .10), (e + .21, zt - .08)], ['cap_d', 'cap', 'cap', 'cap', 'cap_d']


# ------------------------------------------------------------------ the rows
def tiers(b, blocks, l=0):
    way = lambda L: (L[1].p - L[0].p).normalized()
    N = len(blocks)
    for k, (L, stairs) in enumerate(blocks):
        for r in range(ROWS):
            o, z = IN + r * DEEP, ROW0 + r * RISE
            zu = z + RISE if r < ROWS - 1 else z + BH
            if stairs and l == 0:
                for i in range(2):                                  # two steps to every row, pale so the way up can be seen
                    oa, za, zb = o + DEEP * i / 2, z + RISE * i / 2, min(z + RISE * (i + 1) / 2, RIM + BH - .02)
                    band(b, L, [(oa, za), (oa + DEEP / 2, za)], ['stair', 'stair_d'], (0, 1))
                    band(b, L, [(oa + DEEP / 2, za), (oa + DEEP / 2, zb)], ['stair_d', 'stair'], (-1, 0))
                continue
            c = col('orange') if r == ORANGE else col(('seat', 'seat2')[r % 2])
            dk = 'orange_d' if r == ORANGE else 'seat_d'
            hi = mix(c, 'orange_l', .55) if r == ORANGE else mix(c, 'lilac', .35)
            if stairs:                                              # far away: the way up is a pale stripe on the same shape
                c, dk, hi = col('stair_d'), 'stair_d', col('stair')
            if l == 0:
                band(b, L, [(o, z), (o + BF, z)], [col('step', .95), 'step_d'], (0, 1))
                band(b, L, [(o + BF, z), (o + BF + .03, z + BH - .05), (o + BF + .08, z + BH)], [mix(c, 'seat_d', .75), mix(c, dk, .35), hi], (-1, .3))
                band(b, L, [(o + BF + .08, z + BH), (o + DEEP, z + BH)], [hi, mix(c, dk, .5)], (0, 1))
                if r < ROWS - 1:
                    band(b, L, [(o + DEEP, z + BH), (o + DEEP, zu)], ['step_d', 'step'], (-1, 0))
                for q, s in ((L[0], -way(L)), (L[-1], way(L[-2:]))):       # where the bench ends at the stairs
                    if (q is L[0] and k > 0 and blocks[k - 1][1]) or (q is L[-1] and k < N - 1 and blocks[k + 1][1]):
                        close_end(b, q, [(o + BF, z), (o + DEEP, z), (o + DEEP, z + BH), (o + BF + .08, z + BH), (o + BF + .03, z + BH - .05)], mix(c, dk, .45), s)
            else:
                band(b, L, [(o, z), (o + BF, z)], ['step', 'step_d'], (0, 1))
                band(b, L, [(o + BF, z), (o + BF + .05, z + BH)], [mix(c, 'seat_d', .3 if stairs else .7), hi], (-1, .3))
                band(b, L, [(o + BF + .05, z + BH), (o + DEEP, z + BH)], [hi, mix(c, dk, .5)], (0, 1))
                if r < ROWS - 1:
                    band(b, L, [(o + DEEP, z + BH), (o + DEEP, zu)], ['step_d', 'step'], (-1, 0))
    return b


def cheek(b, q, way):
    """the closed end of a stand where it is cut: a violet side wall with an orange ribbon under its pale sloping top"""
    t = V3(way).normalized()
    top = lambda o: keys2(o, [(-.06, WALL + .02), (LEAN + .20, WALL + .03), (IN + .14, ROW0 + BH + .20), (BACK - .30, RIM + BH + .44), (BACK + .12, RIM + BH + .44)])
    O = [-.06, LEAN + .20, IN + .14, 2.2, 4.0, 5.8, BACK - .30, BACK + .12]
    lev = lambda o: (FOOT, .16, top(o) - .60, top(o) - .36, top(o))
    for s, d in ((0, -t), (.14, t)):
        for a, c in zip(O, O[1:]):
            la, lc = lev(a), lev(c)
            for i in range(4):
                g = (lambda z: col('ink2', 1.2)) if i == 0 else (lambda z: mix('orange_d', 'orange', clamp(.35 + z / 5))) if i == 2 else (lambda z: mix('wall_d', 'wall', clamp(.15 + z / 3)))
                b.quad([q.at(a, la[i]) + t * s, q.at(c, lc[i]) + t * s, q.at(c, lc[i + 1]) + t * s, q.at(a, la[i + 1]) + t * s], [g(la[i]), g(lc[i]), g(lc[i + 1]), g(la[i + 1])], d)
    P = [(o, top(o)) for o in (O[0], O[1], O[2], O[-2], O[-1])]
    pr = [(-.03, -.02), (-.045, .035), (0, .075), (.14, .075), (.185, .035), (.17, -.02)]
    rows = [[q.at(o, z + h) + t * w for w, h in pr] for o, z in P]
    b.sheet(rows, lambda p, nn, i, j: 'cap_d' if j in (0, 5) else 'cap', Z)
    for r, d in ((rows[0], -q.n), (rows[-1], q.n)):
        fan(b, r, 'cap_d', d)
    return b


def keys2(x, K):
    """a straight line through (place, value) points"""
    i = next((i for i in range(len(K) - 1) if x <= K[i + 1][0]), len(K) - 2)
    return K[i][1] + (K[i + 1][1] - K[i][1]) * clamp((x - K[i][0]) / (K[i + 1][0] - K[i][0]))


def rim(b, st, l=0):
    """behind the last row: a low wall, its round pale rail, and the outside of the bowl down to the ground"""
    z0, zt = RIM + BH, RIM + BH + .52
    o = BACK
    band(b, st, [(o, z0 - .02), (o + .02, zt)], ['wall_d', 'wall_l'], (-1, 0))
    pr = [(o + .02, zt), (o - .04, zt + .03), (o - .03, zt + .10), (o + .05, zt + .13), (o + .20, zt + .11), (o + .23, zt + .01)] if l == 0 else [(o + .02, zt), (o - .03, zt + .08), (o + .06, zt + .13), (o + .22, zt + .04)]
    band(b, st, pr, ['cap_d', 'cap', 'cap', 'cap', 'cap', 'cap_d'] if l == 0 else ['cap_d', 'cap', 'cap', 'cap_d'], (-.2, 1))
    band(b, st, [pr[-1], (o + .05, 2.4), (o - .3, FOOT)], ['wall_l', 'wall', 'wall_d'], (1, 0))
    return b


# ------------------------------------------------------------------ the roof: a light slim ring over the last rows, at the sides and behind Foxino; it runs out in two soft points towards Rob's end
ROOF_F, ROOF_B, RZF, RZB = 4.1, BACK + 1.1, 9.05, 8.55              # front and back edge outwards from the wall, their heights


def tip(q):
    """0 = full width, 1 = the point at the open end"""
    return clamp((R * math.pi / 2 + 4.6 - q.far) / 4.6) if q.far < FULL / 2 else 0


def roof(b, st, l=0):
    def at(q):
        t = tip(q)
        return ROOF_F + (BACK - .6 - ROOF_F) * t ** 1.8, ROOF_B - .55 * t ** 2, 1 - .45 * t

    def prof(q, j):
        f, k, h = at(q)
        zf = RZF + (RZB - RZF) * (f - ROOF_F) / (ROOF_B - ROOF_F)
        if l == 0:
            P = [(f + .30, zf - .20 * h), (f + .08, zf - .17 * h), (f - .07, zf - .06 * h), (f - .07, zf + .07 * h), (f + .06, zf + .17 * h), (f + .32, zf + .20 * h), (k - .20, RZB + .16 * h), (k, RZB + .06 * h), (k, RZB - .06 * h), (k - .20, RZB - .14 * h)]
        else:
            P = [(f + .30, zf - .20 * h), (f - .06, zf - .05 * h), (f + .30, zf + .20 * h), (k, RZB + .10 * h), (k - .1, RZB - .12 * h)]
        return P if j is None else P[j]
    cs = ['roof_u', 'orange', 'orange', 'cap', 'white', 'white', 'cap', 'cap_d', 'roof_ud', 'roof_ud'] if l == 0 else ['roof_u', 'orange', 'white', 'cap', 'roof_ud']
    n = len(cs)
    # the closed ring: over the top, then the underside as its own flat strip
    band(b, st, prof, cs, (0, 1))
    under = lambda q, j: [prof(q, n - 1), prof(q, 0)] if j is None else [prof(q, n - 1), prof(q, 0)][j]
    band(b, st, under, ['roof_ud', 'roof_u'], (0, -1))
    for q in (st[0], st[-1]):
        if q.far < FULL / 2:                                        # the point: a closed little face
            other = st[1] if q is st[0] else st[-2]
            P = [prof(q, j) for j in range(n)]
            way = (q.p - other.p).normalized()
            m = n // 2
            for i in range(m):
                a_, b_, c_, d_ = P[i], P[i + 1], P[n - 2 - i], P[n - 1 - i]
                if n - 2 - i > i + 1:
                    b.quad([q.at(*a_), q.at(*b_), q.at(*c_), q.at(*d_)], ['cap_d', 'cap', 'cap', 'cap_d'], way)
                elif n - 2 - i == i + 1:
                    b.tri([q.at(*a_), q.at(*b_), q.at(*d_)], ['cap_d', 'cap', 'cap_d'], way)
    return b


def ribs(b, q, l=0):
    """one white rib under the roof and the post that carries it"""
    t = V3((-q.n.y, q.n.x, 0))
    f0 = ROOF_F + (BACK - .6 - ROOF_F) * tip(q) ** 1.8
    zt, o = RIM + BH + .60, BACK + .10
    under = lambda x: RZF - .20 + (RZB - .14 - RZF + .20) * (x - ROOF_F - .3) / (ROOF_B - .2 - ROOF_F - .3)
    x0, x3 = f0 + .45, ROOF_B - .35
    P = [(x0, .05), (x0 + (o - x0) * .55, .17), (o - .12, .34), (o + .12, .34), (x3, .08)]
    w = .075
    for sg in (-1, 1):
        for a, c in zip(P, P[1:]):
            b.quad([q.at(a[0], under(a[0]) + .03) + t * sg * w, q.at(c[0], under(c[0]) + .03) + t * sg * w, q.at(c[0], under(c[0]) - c[1]) + t * sg * w, q.at(a[0], under(a[0]) - a[1]) + t * sg * w], ['cap_d', 'cap_d', 'cap', 'cap'], t * sg)
    for a, c in zip(P, P[1:]):
        b.quad([q.at(a[0], under(a[0]) - a[1]) + t * w, q.at(c[0], under(c[0]) - c[1]) + t * w, q.at(c[0], under(c[0]) - c[1]) - t * w, q.at(a[0], under(a[0]) - a[1]) - t * w], 'white', -Z)
    for (x, h), d in ((P[0], -q.n), (P[-1], q.n)):
        b.quad([q.at(x, under(x) + .03) + t * w, q.at(x, under(x) + .03) - t * w, q.at(x, under(x) - h) - t * w, q.at(x, under(x) - h) + t * w], 'cap', d)
    tube(b, [q.at(o, zt - .06), q.at(o, under(o) - .30)], [.11, .085], (8, 5)[l], grad('white', 'cap', 'cap_d', zt, RZB), ends='oo')
    return b


def lamps(b, q, l=0):
    """a pair of small lamps under the front edge, looking at the court"""
    if tip(q) > .1:
        return b
    t = V3((-q.n.y, q.n.x, 0))
    d = (-q.n * .55 - Z * .84).normalized()
    u = t.cross(d)
    c = q.at(ROOF_F + .50, RZF - .33)
    rbox(b, c, t, u, d, (-.36, .36), (-.12, .12), (-.10, .10), .045, lambda p, n: mix('steel_dd', 'steel', clamp(.4 + n.z * .6))) if l == 0 else b.box(c, t, u, d, (-.36, .36), (-.12, .12), (-.10, .10), 'steel_dd')
    for s in (-.18, .18):
        n = 8 if l == 0 else 4
        fan(b, [c + t * (s + math.cos(math.tau * (i + .5) / n) * .125) + u * math.sin(math.tau * (i + .5) / n) * .09 + d * .115 for i in range(n)], 'lamp', d, 'G')
    return b


# ------------------------------------------------------------------ the ground
def zipper(b, P, Q, cp, cq, out=Z, m='T'):
    """fills between two closed rings with different numbers of points (both the same way round)"""
    ang = lambda p: math.atan2(p.x, p.y)
    n, k = len(P), len(Q)
    j0 = min(range(k), key=lambda j: (Q[j].normalized() - P[0].normalized()).length)
    Q, cq = Q[j0:] + Q[:j0], cq[j0:] + cq[:j0]
    del ang
    i = j = 0
    while i < n or j < k:
        a, c = P[i % n], Q[j % k]
        a2, c2 = P[(i + 1) % n], Q[(j + 1) % k]
        if j >= k or (i < n and (a2 - c).length <= (c2 - a).length):
            b.tri([a, a2, c], [cp[i % n], cp[(i + 1) % n], cq[j % k]], out, m)
            i += 1
        else:
            b.tri([a, c2, c], [cp[i % n], cq[(j + 1) % k], cq[j % k]], out, m)
            j += 1
    return b


EDGE = -.42                                                         # the blue ends here (from the wall); then the green strip


def court(b, l=0):
    """one skin without a seam: the lines are cut into it, nothing lies on top of anything"""
    w = LINE
    xs = [-HALF_W, -HALF_W + w, -SINGLE, -SINGLE + w, -w / 2, w / 2, SINGLE - w, SINGLE, HALF_W - w, HALF_W]
    ys = [-HALF_L, -HALF_L + w, -HALF_L + w + .14, -SERVICE, -SERVICE + w, 0, SERVICE - w, SERVICE, HALF_L - w - .14, HALF_L - w, HALF_L]
    fine = lambda L, s: sorted({round(a + (c - a) * i / max(1, round((c - a) / s)), 5) for a, c in zip(L, L[1:]) for i in range(max(1, round((c - a) / s)) + 1)}) if s else L
    X_, Y_ = fine(xs, 1.5 if l == 0 else 0), fine(ys, 1.3 if l == 0 else 0)

    def white(x, y):
        ax, ay = abs(x), abs(y)
        return ax > HALF_W - w or ay > HALF_L - w or SINGLE - w < ax < SINGLE or (SERVICE - w < ay < SERVICE and ax < SINGLE) or (ax < w / 2 and (ay < SERVICE or ay > HALF_L - w - .14))

    def blue(x, y):                                                 # a little paler where they run, a little deeper at the net
        run = math.exp(-((abs(y) - 7.6) / 1.9) ** 2 - (x / 3.0) ** 2)
        return mix(mix('court', 'courtn', .50 * math.exp(-(y / 1.6) ** 2)), 'courtr', .55 * run)
    for x0, x1 in zip(X_, X_[1:]):
        for y0, y1 in zip(Y_, Y_[1:]):
            wh = white((x0 + x1) / 2, (y0 + y1) / 2)
            P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
            b.quad([(*p, 0) for p in P], [('line' if wh else blue(*p)) for p in P], Z)
    # the darker blue round it, its round edge, the green strip along the wall
    st = loop(.75 if l == 0 else 1.8)
    n = len(st)
    field = [V3((x, -HALF_L, 0)) for x in X_] + [V3((HALF_W, y, 0)) for y in Y_[1:]] + [V3((x, HALF_L, 0)) for x in X_[::-1][1:]] + [V3((-HALF_W, y, 0)) for y in Y_[::-1][1:-1]]
    field = field[::-1]                                             # clockwise, as the loop
    ring = [s.at(EDGE - .45, 0) for s in st]
    zipper(b, field, ring, [col('court2')] * len(field), [col('court2')] * n)
    S = st + st[:1]
    band(b, S, [(EDGE - .45, 0), (EDGE - .06, 0)], ['court2', 'court3'], (0, 1))
    band(b, S, [(EDGE - .06, 0), (EDGE - .02, -.008), (EDGE, -.035)] if l == 0 else [(EDGE - .06, 0), (EDGE, -.035)], ['court3', 'court2', 'clay'] if l == 0 else ['court3', 'clay'], (-.0, 1))
    band(b, S, [(EDGE, -.035), (-.16, -.035), (.06, -.035)], [mix('grass', 'green_d', .25), 'grass', mix('grass', 'green_d', .75)], (0, 1))
    return b


def loop(step):
    """the whole foot of the wall, once round, clockwise from above"""
    L = flat(bend(1, -90, 90, step))
    r = side(1, 99, ())[0][0]
    n = flat(bend(-1, -90, 90, step))
    l_ = side(-1, 99, ())[0][0]
    return L + r[::-1][1:] + n[::-1][1:] + l_[1:-1]


# ------------------------------------------------------------------ the pieces as the game gets them
FAR_AISLES, NEAR_AISLES = (-67, -23, 23, 67), (-24, 24)


def pieces(l=0):
    """name -> Bag, all of them at their place"""
    sb, sw = ((.80, .62), (1.75, 1.2))[l]                          # step round the bends: rows, wall
    out = {}
    out['Court'] = court(Bag(), l)
    cut = out['Cut'] = Bag()                                        # closes the side stands and the wall when the near end is hidden
    w = wall(Bag(), flat(bend(1, -90, 90, sw)), l)
    for sx in (-1, 1):
        wall(w, flat(side(sx, sw * 1.1, ())), l)
        q = flat(bend(-1, sx * WING, sx * 90, sw)) if sx > 0 else flat(bend(-1, -90, -WING, sw))
        wall(w, q, l)
    out['Wall'] = w
    f = bend(1, -90, 90, sb, FAR_AISLES)
    out['Stand_Far'] = rim(tiers(Bag(), f, l), flat(f), l)
    terrace(out['Stand_Far'], flat(bend(1, -27, 27, 1.2 if l == 0 else 2.4)))
    for sx, nm in ((-1, 'L'), (1, 'R')):
        s = side(sx, 99, (0,))
        v = bend(-1, WING, 90, sb, (WING + 21,)) if sx > 0 else bend(-1, -90, -WING, sb, (-WING - 21,))
        b = Bag()
        for q in (s, v):
            rim(tiers(b, q, l), flat(q), l)
        e = v[0][0][0] if sx > 0 else v[-1][0][-1]
        cheek(cut, e, along(e, sx))
        out['Stand_Side' + nm] = b
    v = bend(-1, -WING, WING, sb, NEAR_AISLES)
    out['Stand_Near'] = rim(tiers(Bag(), v, l), flat(v), l)
    ro, rn = Bag(), Bag()
    for sx in (-1, 1):
        q = flat(bend(-1, WING, 90, sb * 1.2)) if sx > 0 else flat(bend(-1, -90, -WING, sb * 1.2))
        s = side(sx, (1.0, 2.0)[l], ())[0][0]
        L = q + s[1:] if sx > 0 else s[::-1][:-1] + q
        roof(ro, L, l)
        g = flat(side(sx, 2.3, ()))[:-1] + [q[len(q) // 2]]
        for i, e in enumerate(g):
            ribs(ro, e, l)
            if i % 2 == 0:
                lamps(ro, e, l)
    q = flat(bend(-1, -WING, WING, sb * 1.2))
    roof(rn, q, l)
    for i, e in enumerate(flat(bend(-1, -WING + 9, WING - 9, 2.1))):
        ribs(rn, e, l)
        if i % 2 == 0:
            lamps(rn, e, l)
    out['Roof'], out['Roof_Near'] = ro, rn
    out['Wall_Near'] = wall(Bag(), flat(bend(-1, -WING, WING, sw)), l)
    return out


def terrace(b, st):
    """the deck behind the far rail: the score board and the two Christmas trees stand on it"""
    o = BACK + .16
    band(b, st, [(o, TERR), (o + 2.9, TERR), (o + 2.95, TERR - .10), (o + 2.9, TERR - .22)], ['step', 'step_l', 'cap_d', 'cap_d'], (0, 1))
    band(b, st, [(o + 2.9, TERR - .22), (o, TERR - .5)], ['step_d', 'wall_d'], (0, -1))
    for q, w in ((st[0], st[0].p - st[1].p), (st[-1], st[-1].p - st[-2].p)):
        close_end(b, q, [(o, TERR - .5), (o + 2.9, TERR - .22), (o + 2.9, TERR), (o, TERR)], 'step_d', w)
    return b


def along(q, sx):
    """the way along the wall at a station: towards his right (1) or left (-1)"""
    t = V3((-q.n.y, q.n.x, 0))
    return t if t.x * sx > 0 else -t


def seats(gap=.90, seed=5):
    """places for the crowd, game axes: piece -> [[x, y, z, face, along]]: y = the floor, face = rotation about y (0 = looks to +z), along = 0 .. 1 once round the bowl"""
    out = {}
    tot = 4 * C0 + math.tau * R

    def put(name, blocks, u0, sg):
        L = out.setdefault(name, [])
        for st, stairs in blocks:
            if stairs:
                continue
            for r in range(ROWS):
                o, z = IN + r * DEEP + .30, ROW0 + r * RISE
                P = [q.at(o, z) for q in st]
                d = [0]
                for a, c in zip(P, P[1:]):
                    d.append(d[-1] + (c - a).length)
                n = int((d[-1] - .30) / gap)
                if n < 1:
                    continue
                for i in range(n):
                    t = (d[-1] - (n - 1) * gap) / 2 + i * gap + (h2(i + r * 31, seed + len(L)) - .5) * .12
                    k = max(j for j in range(len(d) - 1) if d[j] <= t)
                    f = (t - d[k]) / (d[k + 1] - d[k])
                    p, nn = P[k].lerp(P[k + 1], f), st[k].n.lerp(st[k + 1].n, f)
                    w = st[k].w + (st[k + 1].w - st[k].w) * f
                    L.append([round(p.x, 2), round(p.z, 2), round(-p.y, 2), round(math.atan2(-nn.x, nn.y), 2), round(((u0 + sg * w) / tot) % 1, 3)])
    half = math.pi / 2 * R
    put('Stand_Far', bend(1, -90, 90, .95, FAR_AISLES), 0, 1)
    put('Stand_SideR', side(1, 99, (0,)), half + C0, -1)
    put('Stand_SideL', side(-1, 99, (0,)), -half - C0, 1)
    put('Stand_SideR', bend(-1, WING, 90, .95, (WING + 21,)), 2 * half + 2 * C0, -1)
    put('Stand_SideL', bend(-1, -90, -WING, .95, (-WING - 21,)), 2 * half + 2 * C0, -1)
    put('Stand_Near', bend(-1, -WING, WING, .95, NEAR_AISLES), 2 * half + 2 * C0, -1)
    return out
