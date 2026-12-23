"""what stands on and behind the bowl: score board, floodlights, pennants, trees, hills, and Christmas: garlands, snow, snowman. l = 0 near, 1 light. All sizes for Coder 3's SIZES.md, version 1"""
from tn_lib import *
import tn_arena as TA
from tn_props import bulb, spark

SCREEN = (5.0, 1.9)


# ------------------------------------------------------------------ score board: looks to -y, 0 = middle of its foot on the deck
FOOT_Z = .62                                                        # from the deck to the frame's lower edge


def board(l=0):
    b = Bag()
    w, h = SCREEN[0] / 2, SCREEN[1] / 2
    e = .26
    zc = FOOT_Z + e + h
    f = lambda p, n=None: mix(mix('ink', 'ink2', clamp((p.z - FOOT_Z) / 2.4)), 'vio', .30 * clamp(n.z) + .16 * clamp(-n.y) if n is not None else 0)
    if l == 0:
        for sx in (-1, 1):
            rbox(b, (sx * (w + e / 2), 0, zc), X, Y, Z, (-e / 2, e / 2), (-.16, .26), (-h - e, h + e), .08, f)
        for sz in (-1, 1):
            rbox(b, (0, 0, zc + sz * (h + e / 2)), X, Y, Z, (-w - .06, w + .06), (-.12, .24), (-e / 2, e / 2), .07, f, skip='LR')
        b.quad([(-w - .05, .20, zc - h - .05), (w + .05, .20, zc - h - .05), (w + .05, .20, zc + h + .05), (-w - .05, .20, zc + h + .05)], 'ink', Y)
        b.quad([(-w - .05, .0, zc - h - .05), (w + .05, .0, zc - h - .05), (w + .05, .0, zc + h + .05), (-w - .05, .0, zc + h + .05)], 'ink', -Y)      # behind the picture
        # an orange line all round the picture, laid into the frame's inner side
        for a, c, d in (((-w, -h), (w, -h), Z), ((w, -h), (w, h), -X), ((w, h), (-w, h), -Z), ((-w, h), (-w, -h), X)):
            y0 = -.105 if abs(d.z) else -.145
            b.quad([(a[0] + d.x * .002, y0, zc + a[1] + d.z * .002), (c[0] + d.x * .002, y0, zc + c[1] + d.z * .002), (c[0] + d.x * .002, .015, zc + c[1] + d.z * .002), (a[0] + d.x * .002, .015, zc + a[1] + d.z * .002)], 'orange', d)
        for i in range(13):                                         # lamps all round
            for sz in (-1, 1):
                bulb(b, (-w + 2 * w * i / 12, -.12, zc + sz * (h + e / 2)), -Y, .055, i + (sz > 0))
        for sx in (-1, 1):
            for i in range(5):
                bulb(b, (sx * (w + e / 2), -.16, zc - h + .1 + (2 * h - .2) * i / 4), -Y, .055, i)
        for sx in (-1, 1):                                          # two feet
            tube(b, [(sx * 1.7, .06, -.02), (sx * 1.7, .06, FOOT_Z + .06)], .11, 10, grad('lilac', 'vio', 'wall', 0, FOOT_Z), ends='oo')
            b.lathe([(.24, 0), (.24, .05), (.12, .12)], 12, grad('lilac', 'vio', 'wall', 0, .2), (sx * 1.7, .06, 0))
    else:
        b.box((0, 0, zc), X, Y, Z, (-w - e, w + e), (.0, .26), (-h - e, h + e), 'ink2', tone=(1.7, 1, .7))
        for sx in (-1, 1):
            b.box((sx * 1.7, .1, 0), X, Y, Z, (-.1, .1), (-.1, .1), (0, FOOT_Z), 'vio', 'DT')
            for i in range(5):
                spark(b, (sx * (w + e / 2), -.012, zc - h + .1 + (2 * h - .2) * i / 4), -Y, .058, i)
        for i in range(13):
            for sz in (-1, 1):
                spark(b, (-w + 2 * w * i / 12, -.012, zc + sz * (h + e / 2)), -Y, .058, i + (sz > 0))
    return b


def screen_quad():
    """(points, uv) of the picture, in the board's own axes, 1.4 cm in front of the light board's face"""
    w, h, zc = SCREEN[0] / 2, SCREEN[1] / 2, FOOT_Z + .26 + SCREEN[1] / 2
    return [(-w, -.014, zc - h), (w, -.014, zc - h), (w, -.014, zc + h), (-w, -.014, zc + h)], [(0, 0), (1, 0), (1, 1), (0, 1)]


# ------------------------------------------------------------------ floodlight: looks to -y, foot at 0, 12 m to the middle of the head
def flood(l=0, H=12.0):
    b = Bag()
    f = grad('cap', 'lilac', 'wall', 4, H)
    b.lathe([(.27, 0), (.19, H * .55), (.13, H + .3)], (12, 7)[l], f)
    if l == 0:
        b.lathe([(.50, 0), (.47, .35), (.32, .5), (.24, .9)], 12, grad('lilac', 'vio', 'wall_d', 0, .9))
        for z in (H * .52, H * .56):                                # two orange rings
            b.lathe([(.185, z - .07), (.215, z - .05), (.215, z + .05), (.18, z + .07)], 12, ['orange_d', 'orange', 'orange', 'orange_l'])
    d = V3((0, -math.cos(.40), -math.sin(.40)))
    u = X.cross(d)
    u = -u if u.z < 0 else u
    c = V3((0, -.26, H))
    W_, H_ = 1.80, 1.36
    fr = lambda p, n=None: mix('steel_dd', 'steel', clamp(.40 + .55 * n.z + .15 * clamp(n.dot(d))))
    rbox(b, c, X, -d, u, (-W_, W_), (0, .30), (-H_, H_), .12, fr)
    if l == 0:
        rbox(b, c, X, -d, u, (-.45, .45), (.27, .56), (-.6, .6), .08, 'steel_dd', skip='F')
    n = (12, 9)[l]
    for i in range(4):
        for j in range(3):
            o = c + X * (-1.29 + .86 * i) + u * (-.85 + .85 * j)
            ring = lambda r, z: [o + X * math.cos(math.tau * k / n) * r + u * math.sin(math.tau * k / n) * r + d * z for k in range(n)]
            if l == 0:
                b.sheet([ring(.385, -.01), ring(.39, .09), ring(.355, .12), ring(.325, .05)], lambda p, nn, q, jj: ('steel_d', 'cap_d', 'cap', 'orange')[q], None, close=True)
                R1, R2 = ring(.325, .05), ring(.16, .02)
                b.sheet([R1, R2], lambda p, nn, q, jj: ('lampg', 'lamp')[q], d, 'G', close=True)
                fan(b, R2, 'white', d, 'G')
            else:
                b.sheet([ring(.39, -.01), ring(.36, .10), ring(.325, .05)], lambda p, nn, q, jj: ('steel_d', 'cap', 'orange')[q], None, close=True)
                fan(b, ring(.325, .05), 'lamp', d, 'G')
    return b


# ------------------------------------------------------------------ pennant: pole and cloth apart. The cloth hangs at the pole's axis (its origin), so it can swing round y; it flies to +x
POLE = 3.1


def pole(l=0):
    b = Bag()
    b.lathe([(.05, 0), (.036, POLE)], 8 if l == 0 else 5, grad('white', 'cap', 'cap_d', 0, POLE))
    if l == 0:
        b.lathe([(.13, -.03), (.13, .05), (.047, .13)], 10, grad('cap', 'cap_d', 'lilac', 0, .2))
        ball(b, (0, 0, POLE + .03), .075, 10, 6, grad('orange_l', 'orange', 'orange_d', POLE - .05, POLE + .1))
    else:
        ball(b, (0, 0, POLE + .03), .075, 5, 3, 'orange')
    return b


def cloth(c='vio', c2='lilac', l=0):
    """0 = the pole's axis at the pennant's middle height"""
    b = Bag()
    n, m = (9, 2) if l == 0 else (4, 1)
    L, H = 1.55, .86
    P = [[V3((.03 + L * i / n, .085 * math.sin(i / n * 6.2) * (i / n) ** .7, H * (j / m - .5) * (1 - .90 * i / n) - .11 * (i / n) ** 2)) for j in range(m + 1)] for i in range(n + 1)]
    f = lambda p, nn, i, j: mix(c, c2, clamp(.10 + .45 * i / n + .30 * j / m))
    b.sheet(P, f, Y, 'F')
    b.sheet([[p - Y * .006 for p in r] for r in P], lambda p, nn, i, j: tuple(x * .90 for x in f(p, nn, i, j)), -Y, 'F')
    return b


# ------------------------------------------------------------------ trees and hills behind the far end
def crown(b, c, r, l, g0, g1, eye=(0, -2, 3), n=None, sq=1.0):
    """a round crown as the court sees it: rings round the way it looks (so its outline is truly round), closed a little past its edge, no back. Light from the left above, blue in its shade"""
    c, e = V3(c), V3(eye)
    d = (e - c).normalized()
    u = X.cross(d).normalized() * -1
    u = u if u.z > 0 else -u
    v = d.cross(u)
    n = n or (16, 10)[l]
    T = ((.52, 1.10, 1.72), (.70, 1.70))[l]
    sun = V3((-.62, -.28, .73)).normalized()

    def f(p, nn, i, j):
        k = clamp(.36 + .64 * nn.dot(sun))
        low = clamp(.52 + .52 * (p.z - c.z) / r)
        return mix(mix('treeb', g0, clamp(low * 1.25 + .05)), g1, k * low ** .8)
    rows = [[c + d * r * math.cos(t) + (u * math.cos(a) * sq + v * math.sin(a)) * r * math.sin(t) for a in [math.tau * (j + .5) / n for j in range(n)]] for t in T]
    k0 = len(b.V)
    b.sheet(rows, f, None, 'T', close=True)
    fan(b, rows[0], lambda p, nn=None, i=0, j=0: f(p, (p - c).normalized(), 0, 0), d)
    for i in range(k0, len(b.V)):
        b.N[i] = (b.V[i] - c).normalized()
    return b


def trees(l=0, part='C'):
    """two rows of round crowns behind the deck. Only what is above the stands. part: C the middle, L and R the rest (upright only the middle is in the picture)"""
    B = dict(C=Bag(), L=Bag(), R=Bag())
    rnd = random.Random(8)
    for row, (rad, n, z, size) in enumerate(((19.4, 12, 5.7, 1.75), (24.0, 13, 7.2, 2.35))):
        for i in range(n):
            a = math.radians(-68 + 136 * (i + .5 * row - .25 * row) / (n - 1)) + rnd.uniform(-.03, .03)
            r = size * rnd.uniform(.86, 1.14)
            p = V3((rad * math.sin(a) * 1.02, TA.C0 + rad * math.cos(a), z + rnd.uniform(-.35, .45)))
            g = (('tree1', 'tree2'), ('tree3', 'tree4'))[(i + row) % 2]
            b = B['C' if abs(a) < math.radians(28) else 'L' if a < 0 else 'R']
            t = V3((math.cos(a), -math.sin(a), 0))
            crown(b, p, r, l, *g, n=(18, 15)[l])
            if row == 0:                                            # smaller crowns lean on it
                for q in (-1, 1) if l == 0 else (rnd.choice((-1, 1)),):
                    crown(b, p + t * q * r * rnd.uniform(.72, .86) + Z * -r * rnd.uniform(.22, .42) - V3((math.sin(a), math.cos(a), 0)) * r * .30, r * rnd.uniform(.56, .68), l, *g, n=(14, 11)[l])
    return B[part]


def hills(l=0):
    """far soft hills: one skin with a soft crest, pale and bluish so that it stays back"""
    b = Bag()
    n = (44, 26)[l]
    for q, (rad, h0, h1, ca, cb) in enumerate(((78, 8.5, 5.0, 'hill1', 'hill2'), (112, 15, 8.0, 'hill3', 'hill4'))):
        P = []
        for i in range(n + 1):
            a = math.radians(-100 + 200 * i / n)
            h = h0 + h1 * (.5 + .5 * math.sin(a * 5.3 + q * 2.1)) * (.6 + .4 * math.sin(a * 2.2 + 1 + q))
            P.append([V3((math.sin(a) * (rad + dr), TA.C0 + math.cos(a) * (rad + dr), z * h)) for dr, z in (((-50, 0),) if q == 0 else ()) + ((0, .22), (2.5, .74), (8, 1), (16, .96))])
        b.sheet(P, lambda p, nn, i, j, ca=ca, cb=cb, h=h0 + h1: mix(ca, cb, clamp(p.z / h * .9 + .10 * math.sin(i * 1.3))), (0, -.6, .8) if q < 9 else None)
    return b


# ------------------------------------------------------------------ Christmas
def garland(b, pts, r=.12, n=6, seed=1, bulbs=6, front=-Y, snow=.0):
    """fir, a little bumpy, with small warm lamps in it"""
    P = [V3(p) for p in pts]
    k = len(P)
    R = [r * (.84 + .32 * h2(i, seed)) for i in range(k)]
    R[0] = R[-1] = r * .55
    tube(b, P, R, n, lambda p, nn, i, j: mix(mix('green_d', 'green_l', clamp(.42 + .60 * nn.z + .25 * (h2(i, j + seed) - .5))), 'snow', snow * sst(.35, .85, nn.z)), 'C', ends='oo')
    f = front
    for i in range(bulbs):
        t = .4 + (k - 1.8) * (i + .5) / bulbs
        a = min(int(t), k - 2)
        p = P[a].lerp(P[a + 1], t - a)
        g = f(p) if callable(f) else V3(f)
        c = p + g * r * (.82 if n > 3 else .60) + Z * r * (1 if n > 3 else .5) * (-.45 + .8 * h2(i, seed + 3))
        spark(b, c + g * .012, g + Z * .15, .050, i)
    return b


def garland_ring(l=0, part='far'):
    """swags along the far rail (part far) or a side rail (L, R): hung from post to post, every second lamp warm"""
    b = Bag()
    o, z = TA.BACK - (.07, .16)[l], TA.RIM + TA.BH + .60
    m = (5, 4)[l]

    def swags(at, n, seed):
        for i in range(n):
            pts = []
            for j in range(m + 1):
                t = j / m
                q = at((i + t) / n)
                pts.append(q.at(o, z - .34 * 4 * t * (1 - t) - .02))
            q = at((i + .5) / n)
            garland(b, pts, .105, (5, 3)[l], seed + i, (5, 3)[l], -q.n)
            q = at(i / n)                                           # a bauble where two swags meet
            ball(b, q.at(o - .05, z), .105, (7, 5)[l], (4, 2)[l], lambda p, nn, i, j, z=z: mix(col('coral', .70), 'coral', clamp(.5 + 5 * (p.z - z))), 'S')
    R_ = TA.R
    bow = lambda a: TA.St(R_ * math.sin(a), TA.C0 + R_ * math.cos(a), math.sin(a), math.cos(a), 0)
    if part == 'far':
        swags(lambda t: bow(math.radians(-90 + 180 * t)), 22, 1)
    else:
        sx = -1 if part == 'L' else 1
        swags(lambda t, sx=sx: TA.St(sx * TA.A, -TA.C0 + 2 * TA.C0 * t, sx, 0, 0), 6, 40 + sx * 9)
    return b


def snow_all(l=0):
    """thin soft cushions on the wall's top, the far rail and the roof's edge: they come and go, no straight line. Own material M_ToySnow"""
    b = Bag()
    rnd = random.Random(21)

    def cushion(q_at, L0, L1, o0, o1, z, h, step):
        n = max(3, round((L1 - L0) / step))
        P = []
        for i in range(n + 1):
            t = i / n
            q = q_at(L0 + (L1 - L0) * t)
            e = math.sin(math.pi * t) ** .55 if 0 < i < n else 0
            hh = h * e * (.8 + .4 * h2(i, L0))
            c, hw = (o0 + o1) / 2 + .02 * (h2(i, L0 + 7) - .5), (o1 - o0) / 2 * (.45 + .55 * e)
            P.append([q.at(c + hw * u, z(c + hw * u) - .012 + hh * v) for u, v in (((-1, -.35), (-.86, .52), (-.30, 1), (.35, .96), (.88, .46), (1, -.35)) if l == 0 else ((-1, -.35), (-.6, .85), (.5, .92), (1, -.35)))])
        b.sheet(P, lambda p, nn, i, j: mix('snow_d', 'snow', clamp(.35 + .75 * nn.z)), Z, 'W')
    full = TA.loop(.30)
    full += full[:1]
    D = [0.0]
    for a, c in zip(full, full[1:]):
        D.append(D[-1] + (c.p - a.p).length)

    def walk(d):                                                    # a place on the wall's foot at d metres from the first station (far end, his left)
        i = max(0, min(len(D) - 2, next((k for k in range(len(D) - 1) if D[k + 1] >= d), len(D) - 2)))
        t = clamp((d - D[i]) / (D[i + 1] - D[i]))
        a, c = full[i], full[i + 1]
        return TA.St(*(a.p.lerp(c.p, t).xy), *(a.n.lerp(c.n, t).xy), 0)
    e = TA.LEAN
    wt = TA.WALL - .11
    top = lambda o: wt + .118 - .9 * max(0, abs(o - e - .07) - .06) ** 1.5
    d, end = .4, math.pi * TA.R + 2 * TA.C0 + math.radians(88 - TA.WING) * TA.R                          # wall: the far bend and his right side; then the left side
    while d < end - 1:
        L = rnd.uniform(1.0, 3.0)
        cushion(walk, d, min(d + L, end), e - .035, e + .185, top, .050, (.32, 1.0)[l])
        d += L + rnd.uniform(.25, 1.3)
    d = D[-1] - 2 * TA.C0 - math.radians(86 - TA.WING) * TA.R
    while d < D[-1] - 1:
        L = rnd.uniform(1.0, 2.6)
        cushion(walk, d, min(d + L, D[-1] - .1), e - .035, e + .185, top, .050, (.32, 1.0)[l])
        d += L + rnd.uniform(.3, 1.3)
    o, zt = TA.BACK, TA.RIM + TA.BH + .52                            # the far rail
    d = .3
    while d < math.pi * TA.R - .6:
        L = rnd.uniform(.7, 1.7)
        cushion(walk, d, min(d + L, math.pi * TA.R - .1), o - .02, o + .21, lambda x: zt + .124 - .5 * max(0, abs(x - o - .09) - .05) ** 1.4, .060, (.25, .8)[l])
        d += L + rnd.uniform(.12, .6)
    return b


def snowman(l=0):
    """1.25 m, with a head band and a small racket: the third fan"""
    b = Bag()
    n, k = ((18, 11), (10, 6))[l]
    f = lambda z0, r: (lambda p, nn, i, j: mix('snow_d', 'snow', clamp(.50 + .62 * nn.z + .12 * (p.z - z0) / r)))
    ball(b, (0, 0, .33), .40, n, k, f(.33, .4), 'W', .88)
    ball(b, (0, 0, .86), .285, n, k, f(.86, .28), 'W', .95)
    b.lathe([(.255, .940), (.279, .950), (.272, .996), (.255, 1.016), (.225, 1.016)] if l == 0 else [(.268, .945), (.268, 1.0), (.20, 1.03)], n, ['lilac', 'white', 'white', 'lilac', 'lilac'] if l == 0 else 'white')          # head band
    if l == 0:
        b.lathe([(.272, .962), (.283, .966), (.281, .980), (.268, .985)], n, 'vio')
    nose = V3((0, -.27, .86))
    b.lathe([(.045, 0), (.040, .05), (.022, .16), (.004, .21)] if l == 0 else [(.045, 0), (.004, .21)], 10 if l == 0 else 5, ['orange_d', 'orange', 'orange', 'orange_l'] if l == 0 else 'orange', nose, V3((0, -1, -.06)))
    for sx in (-1, 1):                                              # eyes, smile, buttons
        ball(b, (sx * .098, -.255, .915), .030, (8, 5)[l], (6, 3)[l], 'ink', 'S')
    if l == 0:
        for i in range(5):
            a = -.62 + 1.24 * i / 4
            ball(b, (math.sin(a) * .165, -.268 * math.cos(a * .75) + .012, .775 - .040 * math.cos(a * 1.6)), .0165, 6, 4, 'ink', 'S')
    for z, r in ((.52, .345), (.36, .395)):
        ball(b, (0, -r + .012, z), .032, (8, 5)[l], (6, 3)[l], 'vio', 'S')
    # a scarf
    b.lathe([(.20, .575), (.265, .585), (.285, .625), (.265, .665), (.20, .672)] if l == 0 else [(.20, .57), (.275, .59), (.275, .65), (.20, .675)], n, ['orange_d', 'orange', 'orange', 'orange_l', 'orange'] if l == 0 else 'orange', m='C')
    rbox(b, (.13, -.262, .62), V3((1, .35, 0)).normalized(), V3((-.35, 1, -.10)).normalized(), V3((0, .10, 1)).normalized(), (-.055, .055), (-.075, .035), (-.27, .030), .02, grad('orange', 'orange', 'orange_d', .3, .64), 'C')
    # arms of wood; the right one holds a racket up
    tube(b, [(-.25, 0, .55), (-.42, -.05, .66), (-.55, -.08, .80)], [.028, .022, .018], (6, 4)[l], 'wood_d', ends='or')
    tube(b, [(.27, 0, .52), (.44, -.06, .50), (.58, -.10, .62)], [.028, .022, .018], (6, 4)[l], 'wood_d', ends='or')
    M = Matrix.Translation((-.55, -.08, .80)) @ Matrix.Rotation(-.30, 4, 'Y')
    if l == 0:
        import tn_hand as TH
        b.add(TH.racket(1), M)
    else:                                                           # far away: a hoop and a stick
        r = Bag()
        P = [V3((.118 * math.sin(math.tau * i / 9), 0, .367 + .148 * math.cos(math.tau * i / 9))) for i in range(9)]
        tube(r, P, .018, 3, 'vio', close=True)
        r.beam((0, 0, -.09), (0, 0, .23), .035, .035, 'orange', up=Y, skip='FB')
        b.add(r, M)
    return b


# ------------------------------------------------------------------ where everything stands: Blender axes, turn about z (0 = looks to -y, towards Foxino)
def bow(a, o):
    """a place on the far half circle: angle in degrees, metres outwards from the wall's foot"""
    r = math.radians(a)
    return TA.St(TA.R * math.sin(r), TA.C0 + TA.R * math.cos(r), math.sin(r), math.cos(r), 0), o


def places():
    rail = TA.RIM + TA.BH + .60
    P = dict(Board=[(0, TA.C0 + TA.R + TA.BACK + 1.25, TA.TERR, 0)])
    P['Tree'] = [(sx * 4.30, 20.05, TA.TERR, sx * .4) for sx in (-1, 1)]
    P['Flood'] = [(sx * 9.4, 17.4, 0, -sx * .50) for sx in (-1, 1)] + [(sx * 9.4, -17.4, 0, math.pi + sx * .50) for sx in (-1, 1)]
    pen = []
    for i, a in enumerate((-60, -46, -33, 33, 46, 60)):
        q, o = bow(a, TA.BACK + .10)
        p = q.at(o, rail)
        pen.append((p.x, p.y, p.z, 0, ('Violet', 'Orange', 'Turquoise')[(i if i < 3 else 5 - i) % 3]))
    P['Pennant'] = pen
    P['Chair'] = [(-5.32, 0, 0, math.pi / 2)]
    P['Bench'] = [(5.28, 2.35, 0, -math.pi / 2), (5.28, -2.35, 0, -math.pi / 2)]
    P['BallBasket'] = [(5.35, .55, 0, .3), (5.30, 6.60, 0, 1.2)]
    P['Snowman'] = [(-4.55, 8.95, 0, .42)]
    P['Gift'] = [(-5.12, 8.05, 0, .5)]
    return P


def seat_group(l=0):
    """one player's place at the side: bench with towel, bag, two bottles, parasol. Looks to -y"""
    from tn_props import bench, bag, parasol
    b = Bag()
    S = Matrix.Scale(.86, 4)
    b.add(bench(l), S)
    b.add(bag(l), Matrix.Translation((-1.22, .02, 0)) @ Matrix.Rotation(.35, 4, 'Z') @ Matrix.Scale(.80, 4))
    for x, y, c, d in ((-.34, -.05, 'sky', 'teal_d'), (-.20, -.09, 'orange_l', 'orange_d')):
        z = .443
        if l == 0:
            b.lathe([(.034, z), (.036, z + .012), (.036, z + .11), (.020, z + .145), (.020, z + .175), (0, z + .178)], 8, grad('white', c, d, z, z + .18), (x, y, 0))
        else:
            b.lathe([(.034, z), (.034, z + .11), (0, z + .178)], 5, c, (x, y, 0))
    c = V3((.10, .44, 0))
    parasol(b, c, 2.52, 2.24, .86, l)
    tube(b, [c + Z * .03, c + Z * 2.50], .026, (8, 4)[l], grad('white', 'cap', 'cap_d', 0, 2.5), ends='oo')
    b.lathe([(.17, 0), (.17, .05), (.06, .10), (.03, .16)] if l == 0 else [(.17, 0), (.03, .10)], (12, 6)[l], grad('lilac', 'vio', 'wall_d', 0, .16), c)
    return b


def poles(l=0):
    """all pennant poles at their places on the far rail"""
    b = Bag()
    for q in places()['Pennant']:
        b.add(pole(l), Matrix.Translation(q[:3]))
    return b
